#!/usr/bin/env python3
"""Find where the original link put the members of a static library, and give them their splits.

A member is accepted only when every section it loads is found and every relocated field agrees:
its functions lie back to back in object order, each relocation leads to the same address for the
same name in every accepted member, and each section's other bytes equal the image. Twins such as
fopen and wfopen hold the same bytes, so they need another member that calls one of them by name.

Skipped, with the reason printed: members the original /OPT:REF left only partly in the image, and
those with initializer-table sections (.CRT$X*, .rtc$*) or .bss, which need their own split layout.

    python tools/place-lib-objects.py --module ScriptLibraryR --vc71 <toolchain>            # report
    python tools/place-lib-objects.py --module ScriptLibraryR --vc71 <toolchain> --apply    # write
"""

import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys

from decomp_binary import BinaryError, PE, Unresolved
from lib_archive import SCN_CODE, SCN_COMDAT, SCN_DISCARDABLE, SCN_REMOVE, TYPE_FUNCTION, library_members
from lib_objects import LibObject, write_objects
from lib_symbols import apply_symbols

ROOT = Path(__file__).resolve().parents[1]
MODULES = {
    "ScriptLibraryR": ("config/BW2W120/ScriptLibraryR", "orig/BW2W120/ScriptLibraryR.dll"),
    "white": ("config/BW2W120", "build/BW2W120/white-preprocessed.exe"),
}
REL32 = 20
SUPPORTED = (".text", ".rdata", ".data")


def loaded(section):
    """Whether the section takes space in the image (.sxdata only feeds the linker's /SAFESEH table)."""
    return bool(section.size) and not section.flags & (SCN_REMOVE | SCN_DISCARDABLE) and section.name != ".sxdata"


def alignment(section):
    field = section.flags >> 20 & 0xF
    return 1 << field - 1 if field else 16


def align_up(value, to):
    return (value + to - 1) & ~(to - 1)


class Image:
    def __init__(self, path):
        self.pe = PE.read(path)
        text = self.pe.sections[0]
        self.text_base = text.address
        self.text = self.pe.bytes(text.address, min(text.size, text.virtual_size))

    def matches(self, member, section, address):
        """Whether the section's bytes, relocated fields aside, are at the address."""
        try:
            image = self.pe.bytes(address, section.size)
        except (Unresolved, BinaryError):
            return False
        data, at = member.coff.bytes(section.index, 0, section.size), 0
        for reloc in sorted(section.relocations, key=lambda r: r.offset):
            if image[at:reloc.offset] != data[at:reloc.offset]:
                return False
            at = reloc.offset + reloc.width
        return image[at:] == data[at:]

    def find(self, member, section):
        data, at, pattern = member.coff.bytes(section.index, 0, section.size), 0, []
        for reloc in sorted(section.relocations, key=lambda r: r.offset):
            pattern += [re.escape(data[at:reloc.offset]), b"." * reloc.width]
            at = reloc.offset + reloc.width
        pattern = b"(?s)(?=" + b"".join(pattern) + re.escape(data[at:]) + b")"
        return [self.text_base + m.start() for m in re.finditer(pattern, self.text)]

    def operand(self, address, reloc):
        """Address a relocated field refers to, addend included."""
        value = int.from_bytes(self.pe.bytes(address + reloc.offset, 4), "little")
        return (value + address + reloc.offset + 4) & 0xFFFFFFFF if reloc.type == REL32 else value


class Placement:
    """A member at a proposed address: where its sections and the names it uses are."""

    def __init__(self, image, member, sections):
        self.image, self.member = image, member
        self.sections = dict(sections)  # section index -> address
        self.names = {}  # external name -> address, defined here or not
        self.called = set()  # addresses the member calls or defines as functions
        self.statics = {}  # static function -> address
        self.error = None
        self.follow()

    @property
    def start(self):
        return min(a for i, a in self.sections.items() if self.member.coff.section(i).flags & SCN_CODE)

    def put(self, table, key, address):
        if table.setdefault(key, address) != address:
            self.error = f"{key} at both {table[key]:#x} and {address:#x}"
            return False
        return True

    def follow(self):
        coff, queue, seen = self.member.coff, list(self.sections), set()
        while queue and not self.error:
            index = queue.pop()
            if index in seen:
                continue
            seen.add(index)
            section, address = coff.section(index), self.sections[index]
            if section.bss:
                continue
            if address % alignment(section) or not self.image.matches(self.member, section, address):
                self.error = f"section {index} {section.name} differs at {address:#x}"
                return
            for reloc in section.relocations:
                symbol, target, offset = self.member.relocation_target(section, reloc)
                where = self.image.operand(address, reloc)
                if symbol.section < 0:
                    if where != symbol.value + offset:
                        self.error = f"absolute {symbol.name} is {where:#x}"
                elif target:
                    if self.put(self.sections, target, where - offset):
                        queue.append(target)
                elif where - offset:  # exsup.obj's __except_list is the absolute 0
                    self.put(self.names, symbol.name, where - offset)
                    if symbol.type == TYPE_FUNCTION or reloc.type == REL32:
                        self.called.add(where - offset)
        for name, symbol in self.member.definitions.items():
            if (symbol.storage != 2 and symbol.type == TYPE_FUNCTION and symbol.section in self.sections
                    and symbol.value < coff.section(symbol.section).size):
                self.statics[name] = self.sections[symbol.section] + symbol.value
            if symbol.storage == 2 and symbol.section in self.sections:
                address = self.sections[symbol.section] + symbol.value
                self.put(self.names, name, address)
                if coff.section(symbol.section).flags & SCN_CODE:
                    self.called.add(address)

    @property
    def missing(self):
        return [s for s in self.member.coff.sections if loaded(s) and s.index not in self.sections]


def candidates(image, member):
    """Placements where the member's code sections follow each other in object order."""
    code = [s for s in member.coff.sections if s.flags & SCN_CODE and loaded(s)]
    if not code:
        return []
    found = []
    for address in image.find(member, code[0]):
        sections, at = {}, address
        for section in code:
            at = align_up(at, alignment(section))
            if not image.matches(member, section, at):
                break
            sections[section.index] = at
            at += section.size
        else:
            placement = Placement(image, member, sections)
            if not placement.error:
                found.append(placement)
    return found


def choose(image, members):
    """Accept placements until nothing more is certain. Returns (accepted, {member: reason})."""
    options, reasons, names, accepted = {}, {}, {}, []
    for member in members:
        try:
            options[member] = candidates(image, member)
        except BinaryError:
            continue  # import stub
        if not options[member]:
            del options[member]
    taken = defaultdict(list)
    for member, found in options.items():
        for placement in found:
            taken[placement.start].append(placement)

    def agrees(placement):
        return all(names.get(n, a) == a for n, a in placement.names.items())

    def called(placement):
        return any(names.get(n) == a for n, a in placement.names.items() if n in placement.member.definitions)

    progress = True
    while progress:
        progress = False
        for member, found in list(options.items()):
            valid = [p for p in found if agrees(p)]
            if len(valid) > 1:
                valid = [p for p in valid if called(p)]
            if len(valid) != 1:
                continue
            placement = valid[0]
            rivals = [p for p in taken[placement.start] if p.member is not member and agrees(p)]
            if rivals and (not called(placement) or any(called(p) for p in rivals)):
                continue
            names.update(placement.names)
            accepted.append(placement)
            del options[member]
            progress = True
    for member, found in options.items():
        reasons[member] = "disagrees with the accepted members" if not any(map(agrees, found)) else "ambiguous"
    return sorted(accepted, key=lambda p: p.start), reasons


def own_sections(accepted):
    """Give each shared COMDAT to the first member in link order. Returns placement -> [section]."""
    owner, owned = {}, {}
    for placement in accepted:
        keep = []
        for index, address in sorted(placement.sections.items()):
            section = placement.member.coff.section(index)
            if section.flags & SCN_COMDAT and not section.flags & SCN_CODE and address in owner:
                continue
            owner.setdefault(address, placement)
            keep.append(section)
        owned[placement] = keep
    return owned


def ranges(placement, sections):
    """Output section -> (start, end), or the reason the sections do not form one run each."""
    runs = defaultdict(list)
    for section in sections:
        runs[section.name].append((placement.sections[section.index], section))
    result = {}
    for name, parts in runs.items():
        if name not in SUPPORTED:
            return f"has {name}"
        at = None
        for address, section in parts:  # object order
            if at is not None and align_up(at, alignment(section)) != address:
                return f"{name} is not contiguous at {address:#x}"
            at = address + section.size
        result[name] = (parts[0][0], at)
    return result


def select(accepted, reasons):
    """Members whose sections all have a place in link order: [(placement, sections, ranges)]."""
    owned, last, result = own_sections(accepted), defaultdict(int), []
    for placement in accepted:
        # A COMDAT below the previous member's data belongs to code linked before this member.
        sections = [s for s in owned[placement]
                    if not (s.flags & SCN_COMDAT and placement.sections[s.index] < last[s.name])]
        spans = ranges(placement, sections)
        if placement.missing:
            spans = f"{placement.missing[0].name} is not reached by any relocation"
        for section in sections:
            last[section.name] = max(last[section.name], placement.sections[section.index] + section.size)
        if isinstance(spans, str):
            reasons[placement.member] = spans
        else:
            result.append((placement, sections, spans))
    return result


def unit_name(member):
    return f"lib/{member.library}/{member.basename}"


def write_splits(path, selected):
    text = path.read_text(encoding="utf-8").rstrip("\n")
    text = re.sub(r"\n\nlib/[^\n]+:(?:\n\t[^\n]*)*", "", text)
    for placement, _, spans in selected:
        text += f"\n\n{unit_name(placement.member)}:"
        for name in SUPPORTED:
            if name in spans:
                start, end = spans[name]
                align = " align:1" if name == ".text" and start % 4 else ""
                text += f"\n\t{name:<11} start:0x{start:08X} end:0x{end:08X}{align}"
    path.write_text(text + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--module", choices=MODULES, required=True)
    parser.add_argument("--vc71", type=Path, required=True, help="MSVC 7.1 (13.10.3077) root")
    parser.add_argument("--library", nargs="+", default=["libcmt", "libcpmt"])
    parser.add_argument("--exclude", nargs="*", default=[], help="member basenames to leave extracted")
    parser.add_argument("--apply", action="store_true", help="write splits.txt and symbols.txt")
    args = parser.parse_args()

    config, path = MODULES[args.module]
    image = Image(ROOT / path)
    members = [m for library in args.library for m in library_members(args.vc71, library)]
    accepted, reasons = choose(image, members)
    selected = select(accepted, reasons)
    for item in [s for s in selected if s[0].member.basename in args.exclude]:
        selected.remove(item)
        reasons[item[0].member] = "excluded"
    for placement, _, spans in selected:
        where = " ".join(f"{name}:{start:08X}-{end:08X}" for name, (start, end) in spans.items())
        print(f"place {unit_name(placement.member)} {where}")
    for member, reason in sorted(reasons.items(), key=lambda r: (r[1], r[0].basename)):
        print(f"skip  {unit_name(member)}: {reason}")
    print(f"{len(selected)} members placed, {len(reasons)} skipped")
    if args.apply:
        write_objects(ROOT / config / "lib_objects.json", [LibObject(p.member.library, p.member.name)
                                                           for p, _, _ in selected])
        write_splits(ROOT / config / "splits.txt", selected)
        apply_symbols(ROOT / config / "symbols.txt", selected, lambda a: image.pe.section_at(a).name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
