#!/usr/bin/env python3
"""Drop the functions of a compiled unit that the original link's /OPT:REF discarded.

link.exe 7.10 left out every function-level COMDAT (/Gy) that nothing reached. The modules link with
/OPT:NOREF, because the split objects hold no such sections, so a whole library unit would bring its unused
functions back. This runs on the folded object, never on the one objdiff reads: there an unused function
still shows as an extra, and a wrong one as a mismatch.

The split object says what the image kept:

- a code COMDAT is dead when the split object defines none of its names;
- a data COMDAT is dead when the split object does not define it and only dead sections refer to it;
- a section that is not a COMDAT always stays, as it did for link.exe.

Names decide, so they have to be complete. It is an error when

- a section that stays refers to a dead function;
- the split object has a named function the unit does not define;
- the split object has code between its functions that no symbol names, which could be the "dead" function.

Then the code or the symbols are wrong, not unused.

A dead section is retired the way `dtk coff fold` retires a folded one: IMAGE_SCN_LNK_REMOVE, no COMDAT, and
its symbols absolute statics. So are the undefined symbols only dead sections refer to, or the link would look
for them. No other byte of the object changes.

    python tools/strip_dead_comdats.py <folded object> <split object>
"""

import argparse
from pathlib import Path
import re

from decomp_binary import Coff
from lib_archive import CLASS_EXTERNAL, SCN_CODE, SCN_COMDAT, SCN_REMOVE, TYPE_FUNCTION

SELECT_ASSOCIATIVE = 5
CLASS_STATIC = 3
SYMBOL_ABSOLUTE = -1
FILL = b"\xCC\x90\x00"  # between functions
GENERATED = re.compile(r"(?:fn|lbl|gap|pad)_")  # dtk's names for what symbols.txt leaves unnamed


def definitions(coff):
    """Section index -> symbols it defines, its own section symbol and the labels inside it excluded."""
    found = {s.index: [] for s in coff.sections}
    for symbol in coff.symbols.values():
        if (symbol.section > 0 and symbol.name != coff.section(symbol.section).name
                and symbol.storage in (CLASS_EXTERNAL, CLASS_STATIC)):
            found[symbol.section].append(symbol)
    return found


def associations(coff):
    """Section index -> section it is kept or dropped with."""
    parents = {}
    for symbol in coff.symbols.values():
        if symbol.section > 0 and symbol.aux and symbol.name == coff.section(symbol.section).name:
            if symbol.aux[0][14] == SELECT_ASSOCIATIVE:
                parents[symbol.section] = int.from_bytes(symbol.aux[0][12:14], "little")
    return parents


def unnamed_code(split):
    """Names dtk gave to bytes between functions that are more than the linker's fill."""
    found = []
    for section in split.sections:
        if not section.flags & SCN_CODE or not section.size:
            continue
        here = sorted((s.value, s.name) for s in split.symbols.values()
                      if s.section == section.index and s.name != section.name)
        ends = [value for value, _ in here[1:]] + [section.size]
        for (start, name), end in zip(here, ends):
            if name.startswith("gap_") and split.bytes(section.index, start, end - start).strip(FILL):
                found.append(name)
    return found


def dead_sections(coff, split):
    """Indices of the sections /OPT:REF dropped."""
    unnamed = unnamed_code(split)
    if unnamed:
        raise SystemExit(f"code without a symbol, name it in symbols.txt first: {', '.join(unnamed)}")
    kept_names = {s.name for symbols in definitions(split).values() for s in symbols}
    defined, parents = definitions(coff), associations(coff)
    own_names = {s.name for symbols in defined.values() for s in symbols}
    missing = sorted(s.name for s in split.symbols.values()
                     if s.section > 0 and s.type == TYPE_FUNCTION and s.name not in own_names
                     and not GENERATED.match(s.name))
    if missing:
        raise SystemExit(f"the image has functions the unit does not define: {', '.join(missing)}")

    candidates = {s.index for s in coff.sections
                  if s.flags & SCN_COMDAT and not s.flags & SCN_REMOVE and s.index not in parents
                  and not kept_names.intersection(d.name for d in defined[s.index])}
    code = {i for i in candidates if coff.section(i).flags & SCN_CODE}

    def targets(section):
        return {coff.symbols[r.symbol_index].section for r in section.relocations} - {0, SYMBOL_ABSOLUTE}

    live = [s for s in coff.sections
            if s.index not in candidates and s.index not in parents and not s.flags & SCN_REMOVE]
    reached = {s.index for s in live}
    while live:
        section = live.pop()
        for index in sorted(targets(section) - reached):
            if index in code:
                names = ", ".join(d.name for d in defined[index])
                raise SystemExit(f"{names}: not in the image, but a section that is refers to it")
            reached.add(index)
            live.append(coff.section(index))
    dead = candidates - reached
    return dead | {child for child, parent in parents.items() if parent in dead}


def retire(data, coff, dead):
    """The object's bytes with the sections taken out of the link."""
    data = bytearray(data)
    for index in dead:
        at = 20 + (index - 1) * 40 + 36
        flags = int.from_bytes(data[at:at + 4], "little") & ~SCN_COMDAT | SCN_REMOVE
        data[at:at + 4] = flags.to_bytes(4, "little")
    table = int.from_bytes(data[8:12], "little")
    used = {alive: {r.symbol_index for s in coff.sections if (s.index not in dead) == alive for r in s.relocations}
            for alive in (False, True)}
    unused = used[False] - used[True]
    for symbol in coff.symbols.values():
        own = symbol.section in dead and symbol.name != coff.section(symbol.section).name
        if own or symbol.section == 0 and symbol.storage == CLASS_EXTERNAL and symbol.index in unused:
            at = table + symbol.index * 18
            data[at + 12:at + 14] = SYMBOL_ABSOLUTE.to_bytes(2, "little", signed=True)
            data[at + 16] = CLASS_STATIC
    return bytes(data)


def strip(folded, split):
    """Strip the folded object in place. Returns the names of the functions dropped."""
    folded = Path(folded)
    data = folded.read_bytes()
    coff = Coff(data)
    dead = dead_sections(coff, Coff.read(split))
    if dead:
        folded.write_bytes(retire(data, coff, dead))
    defined = definitions(coff)
    return [s.name for i in sorted(dead) if coff.section(i).flags & SCN_CODE for s in defined[i]
            if s.type == TYPE_FUNCTION]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folded", type=Path)
    parser.add_argument("split", type=Path)
    args = parser.parse_args()
    for name in strip(args.folded, args.split):
        print(name)


if __name__ == "__main__":
    main()
