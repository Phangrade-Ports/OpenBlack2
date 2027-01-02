"""Turn `dtk coff sigs-lib` output into signatures that can only name what they came from.

dtk tests a signature against functions of exactly its size, and names whatever a matched function's
relocations reach. Its raw output therefore misses functions and names others wrongly:

- A function in an image may count the padding after it, and dtk leaves an embedded switch table out
  of a signature. Each function gets a signature of its exact extent and one padded to 16 bytes.
- A byte pattern several different functions share names none of them (toupper and tolower differ
  only in what they call), in whichever library they are. Two names of one address are not a
  collision: the first external name stays.
- A signature does not record a relocation's addend, so `_table+4` would also be called `_table`.
  Such relocations are dropped, as are those to symbols without a name or with a compiler-numbered
  one ($L1234, _$E2, $T5678), which mean nothing outside their object.
- A pattern with fewer than 8 fixed bytes, such as a jump to another function, proves nothing.
- Open-source code reaches two kinds of function that are not what the object calls them. Lionhead
  gave qhull its own fprintf and fputs, so only names those libraries define themselves are kept.
  /OPT:ICF also left one copy of trivial COMDATs (`return 0;`), often another library's.
"""

import base64
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import re

from decomp_binary import BinaryError, RELOCATIONS
from lib_archive import CLASS_EXTERNAL, SCN_CODE, SCN_COMDAT, TYPE_FUNCTION

NUMBERED = re.compile(r"\$|_\$(?:[ES]|L\d|T\d|SG\d|\$\$)|_?\?\$S\d|fn_|lbl_|(?:data|gap|jumptable)_[0-9A-Fa-fx_]+$")
CLASS_STATIC = 3
PADDING = (0x90, 0xCC)
ALIGNMENT = 16
MINIMUM_FIXED = 8


@dataclass(frozen=True, eq=False)
class Site:
    """A function in a library object."""
    member: object
    section: object
    symbol: object
    fill: int
    defined: dict  # symbol name -> fixed bytes of a COMDAT (MINIMUM_FIXED for non-COMDAT)
    allow_external: bool  # True for CRT (allows Win32/external targets), False for OSS (own symbols only)

    @property
    def key(self):
        return self.member.library, self.member.name, self.section.index, self.symbol.value

    @property
    def fixed(self):
        """Number of bytes no relocation covers."""
        return sum(self.masked()[1::2]) // 0xFF

    def masked(self):
        """(byte, mask) pairs of the function's exact extent: no trailing padding, switch tables included."""
        start = self.symbol.value
        end = min((s.value for s in self.member.definitions.values()
                   if s.section == self.section.index and s.value > start and s.type == TYPE_FUNCTION
                   and s.storage in (CLASS_EXTERNAL, CLASS_STATIC)), default=self.section.size)
        code = self.member.coff.bytes(self.section.index, start, end - start)
        relocated = {at for r in self.section.relocations for at in range(r.offset, r.offset + r.width)}
        while end > start and end - 1 not in relocated and code[end - 1 - start] in PADDING:
            end -= 1
        return bytes(value for i, byte in enumerate(code[:end - start])
                     for value in ((0, 0) if start + i in relocated else (byte, 0xFF)))


def function_sites(members, fill, defined, allow_external):
    """Function name -> [Site] over every code section. `defined` records COMDAT fixed-byte counts."""
    sites = defaultdict(list)
    for member in members:
        try:
            symbols = member.definitions.values()
        except BinaryError:
            continue  # import stub: no code
        for symbol in symbols:
            section = member.coff.section(symbol.section)
            fixed = MINIMUM_FIXED
            if section.flags & SCN_CODE:
                site = Site(member, section, symbol, fill, defined, allow_external)
                sites[symbol.name].append(site)
                fixed = site.fixed if section.flags & SCN_COMDAT else MINIMUM_FIXED
            defined[symbol.name] = max(fixed, defined.get(symbol.name, 0))
    return sites


def exact_relocation(target, reloc, site):
    """Whether the object's relocation reaches the start of the symbol the signature names."""
    if not target["name"] or NUMBERED.match(target["name"]):
        return False
    default = MINIMUM_FIXED if site.allow_external else 0
    if site.defined.get(target["name"], default) < MINIMUM_FIXED:
        return False
    member, section = site.member, site.section
    at = next((r for r in section.relocations if r.offset == site.symbol.value + reloc["offset"]), None)
    if at is None:
        return False  # dtk's guess at a call to a label of the same function, a __finally block
    symbol, index, offset = member.relocation_target(section, at)
    if index:
        named = member.definitions.get(target["name"])
        if named is None or (named.section, named.value) != (index, offset):
            return False
        # Otherwise a label inside an assembly function.
        return not member.coff.section(index).flags & SCN_CODE or named.type == TYPE_FUNCTION
    if symbol.name != target["name"] or offset:
        return False
    return RELOCATIONS[at.type][0] != "REL32" or symbol.type == TYPE_FUNCTION


def compatible(left, right):
    """Whether two patterns agree where both have a fixed byte. dtk masks some bytes that no relocation covers."""
    return all(a == b or not m or not n for a, m, b, n in zip(left[::2], left[1::2], right[::2], right[1::2]))


def variants(exact, raw, fill):
    """The patterns to look for: dtk's own extent, the exact one and the padded one."""
    missing = -(len(exact) // 2) % ALIGNMENT
    return {raw, exact, exact + bytes((fill, 0xFF)) * missing}


def expand(name, signatures, sites, stats):
    """[(pattern, site, signature)] for every site whose code dtk made a signature of."""
    result = []
    raw = [(base64.b64decode(s["signature"]), s) for s in signatures]
    for site in sites:
        exact = site.masked()
        common = [(data, s) for data, s in raw if compatible(data, exact)]
        if not common:
            stats["sites_without_signature"] += 1
            continue
        if site.fixed < MINIMUM_FIXED:
            stats["weak_functions_dropped"] += 1
            continue
        data, signature = common[0]
        result += [(pattern, site, signature) for pattern in sorted(variants(exact, data, site.fill))]
    return result


def curate(found, sites, stats):
    """Drop what cannot name a function unambiguously. Returns name -> signatures."""
    expanded, by_pattern = {}, defaultdict(lambda: defaultdict(set))
    for name, signatures in found.items():
        expanded[name] = expand(name, signatures, sites[name], stats)
        for pattern, site, _ in expanded[name]:
            by_pattern[pattern][name].add(site)
    dropped = set()
    for pattern, names in by_pattern.items():
        if len(names) == 1:
            continue
        if set.intersection(*({s.key for s in where} for where in names.values())):
            external = {n for n, where in names.items() if any(s.symbol.storage == CLASS_EXTERNAL for s in where)}
            keep = min(external or names, key=lambda n: (bool(NUMBERED.match(n)), n))
            dropped.update((name, pattern) for name in names if name != keep)
            stats["alias_signatures_dropped"] += len(names) - 1
        else:
            dropped.update((name, pattern) for name in names)
            stats["colliding_patterns"] += 1
            stats["colliding_signatures_dropped"] += len(names)
    result = {}
    for name, entries in sorted(expanded.items()):
        if not name or NUMBERED.match(name):
            continue
        kept = {}
        for pattern, site, signature in entries:
            if (name, pattern) not in dropped:
                kept.setdefault(pattern, []).append((site, signature))
        if kept:
            result[name] = [render(pattern, where, stats) for pattern, where in
                            sorted(kept.items(), key=lambda item: (len(item[0]), item[0]))]
    return result


def render(pattern, where, stats):
    """One signature, with the relocations every function of this name and pattern agrees on."""
    targets = None
    for site, signature in where:
        here = {}
        for reloc in signature["relocations"]:
            target = signature["symbols"][reloc["symbol"]]
            if reloc["offset"] < len(pattern) // 2 and exact_relocation(target, reloc, site):
                here[reloc["offset"], target["name"]] = (reloc, target)
            else:
                stats["relocations_dropped"] += 1
        targets = here if targets is None else {k: v for k, v in targets.items() if k in here}
    function = where[0][1]["symbols"][where[0][1]["symbol"]]
    symbols = [{**function, "size": len(pattern) // 2}]
    relocations = []
    for reloc, target in sorted(targets.values(), key=lambda item: item[0]["offset"]):
        if target["name"] == function["name"]:
            index = 0
        else:
            index = next((i for i, s in enumerate(symbols) if s["name"] == target["name"]), len(symbols))
        if index == len(symbols):
            symbols.append(target)
        relocations.append({**reloc, "symbol": index})
    return {
        "symbol": 0,
        "hash": hashlib.sha1(pattern).hexdigest(),
        "signature": base64.b64encode(pattern).decode(),
        "symbols": symbols,
        "relocations": relocations,
    }
