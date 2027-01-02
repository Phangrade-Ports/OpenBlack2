#!/usr/bin/env python3
"""List address ranges that no unit in splits.txt claims.

Usage:
    python3 tools/split-gaps.py                          # BW2W120 white, every section
    python3 tools/split-gaps.py -s .text -s .rdata       # only these sections
    python3 tools/split-gaps.py -m ScriptLibraryR        # a DLL module's splits
    python3 tools/split-gaps.py --min-size 0x10          # hide tiny alignment holes
    python3 tools/split-gaps.py -s .text --range 0x401000-0x402000 --check
                                                         # fail if that range has a gap
    python3 tools/split-gaps.py --units --check          # fail on configured units no splits claim

A section that the header declares with vaddr/end is checked over that whole range.
A section declared only by align (.text, .rdata, ...) is checked between the first
and last range some unit claims, so a hole before the first or after the last unit
is not reported.

--range limits the report to gaps inside the given address ranges (clipped to them). With
--check the script exits with status 1 when it reports a gap; CI runs it over the ranges
that every version should cover completely.

--skip leaves the given address ranges out of the report instead: holes known to belong to no
unit yet, such as the linker's import thunks between a DLL's objects.

--allow-padding leaves out alignment padding: a gap shorter than 16 bytes and than the
alignment of the address it ends at, which the linker inserts to align the next object.

--units instead lists the configured units that their module's splits.txt does not claim: the
<MODULE>_MATCHING_UNITS lists of configure.py (read from its source, not by running it) and the library
members of every lib_objects.json. It needs no original files, and fails if it finds no units to check.
"""
import argparse
import ast
import glob
import os
import re
import sys

import lib_objects

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MATCHING_LISTS = {"SCRIPTLIB_MATCHING_UNITS": "ScriptLibraryR", "WHITE_MATCHING_UNITS": "white"}

SECTION = re.compile(r"^\s+(\S+)\s+type:\S+(?:\s+vaddr:0x([0-9A-Fa-f]+)\s+end:0x([0-9A-Fa-f]+))?")
RANGE = re.compile(r"^\s+(\S+)\s+start:0x([0-9A-Fa-f]+)\s+end:0x([0-9A-Fa-f]+)")


def parse(path):
    """Return (extents, claimed): extents[name] = (start, end) or None, claimed[name] = [(start, end, unit)]."""
    extents = {}
    claimed = {}
    unit = None
    in_sections = False
    for line in open(path):
        line = line.rstrip("\n")
        if line.startswith("Sections:"):
            in_sections = True
            continue
        if line and not line[0].isspace():
            in_sections = False
            unit = line.rstrip(":")
            continue
        if in_sections:
            m = SECTION.match(line)
            if m:
                extents[m[1]] = (int(m[2], 16), int(m[3], 16)) if m[2] else None
            continue
        m = RANGE.match(line)
        if m and unit:
            claimed.setdefault(m[1], []).append((int(m[2], 16), int(m[3], 16), unit))
    return extents, claimed


def gaps(extent, ranges):
    ranges = sorted(ranges)
    if extent is None:
        if not ranges:
            return []
        extent = (ranges[0][0], max(r[1] for r in ranges))
    pos = extent[0]
    out = []
    for start, end, unit in ranges:
        if start > pos:
            out.append((pos, start))
        pos = max(pos, end)
    if pos < extent[1]:
        out.append((pos, extent[1]))
    return out


def modules():
    """(directory, module) of every config directory with a splits.txt; the version directory itself is white."""
    for path in sorted(glob.glob(os.path.join(ROOT, "config", "*", "splits.txt"))):
        yield os.path.dirname(path), "white"
    for path in sorted(glob.glob(os.path.join(ROOT, "config", "*", "*", "splits.txt"))):
        yield os.path.dirname(path), os.path.basename(os.path.dirname(path))


def matching_units():
    """{module: units} of the MATCHING_UNITS lists in configure.py."""
    found = {}
    for node in ast.parse(open(os.path.join(ROOT, "configure.py"), encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, ast.AnnAssign) and node.value:
            targets = [node.target]
        else:
            continue
        for target in targets:
            name = getattr(target, "id", "")
            if name in MATCHING_LISTS:
                found[MATCHING_LISTS[name]] = set(ast.literal_eval(node.value))
            elif name.endswith("_MATCHING_UNITS"):
                sys.exit(f"configure.py: {name} belongs to no known module; add it to MATCHING_LISTS")
    return found


def unclaimed_units():
    """(number of configured units, [(splits.txt, unit)] the splits do not claim)."""
    matching = matching_units()
    checked, missing, seen = 0, [], set()
    for directory, module in modules():
        seen.add(module)
        path = os.path.join(directory, "splits.txt")
        with open(path, encoding="utf-8") as f:
            claimed = {line.rstrip()[:-1] for line in f if not line[0].isspace() and line.rstrip().endswith(":")}
        units = matching.get(module, set()) | {
            o.unit for o in lib_objects.read_objects(os.path.join(directory, "lib_objects.json"))}
        checked += len(units)
        missing += [(os.path.relpath(path, ROOT), unit) for unit in sorted(units - claimed)]
    for module in sorted(set(matching) - seen):
        checked += len(matching[module])
        missing += [(f"{module} (no splits.txt)", unit) for unit in sorted(matching[module])]
    return checked, missing


def is_padding(start, end):
    """A gap the linker leaves to align the object at `end`: shorter than that alignment, at most 15 bytes."""
    size = end - start
    return size < 16 and size < (end & -end)


def parse_range(text):
    start, sep, end = text.partition("-")
    if not sep or int(end, 16) <= int(start, 16):
        raise argparse.ArgumentTypeError(f"expected START-END in hex, got {text!r}")
    return int(start, 16), int(end, 16)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-v", "--version", default="BW2W120", help="config/<version> to read (default BW2W120)")
    ap.add_argument("-m", "--module", help="DLL module directory under the version (default: main executable)")
    ap.add_argument("-s", "--section", action="append", help="section to check, repeatable (default: all)")
    ap.add_argument("--min-size", type=lambda x: int(x, 0), default=1, help="skip gaps smaller than this")
    ap.add_argument("--range", action="append", type=parse_range, metavar="START-END",
                    help="only report gaps inside this address range, repeatable (default: everywhere)")
    ap.add_argument("--skip", action="append", type=parse_range, metavar="START-END",
                    help="leave gaps inside this address range out of the report, repeatable")
    ap.add_argument("--allow-padding", action="store_true",
                    help="leave out gaps that only align the next object (shorter than 16 bytes and its end's alignment)")
    ap.add_argument("--units", action="store_true", help="list configured units their module's splits.txt does not claim")
    ap.add_argument("--check", action="store_true", help="exit with status 1 if anything is reported")
    args = ap.parse_args()

    if args.units:
        checked, missing = unclaimed_units()
        if not checked:
            sys.exit("no configured units found: nothing was checked")
        for path, unit in missing:
            print(f"{unit}: configured, not claimed by {path}")
        print(f"configured units: {checked}, without splits: {len(missing)}")
        if args.check and missing:
            sys.exit(1)
        return

    cfg = os.path.join(ROOT, "config", args.version)
    if args.module:
        cfg = os.path.join(cfg, args.module)
    path = os.path.join(cfg, "splits.txt")
    if not os.path.isfile(path):
        sys.exit(f"no such file: {path}")

    extents, claimed = parse(path)
    names = list(extents) + [n for n in claimed if n not in extents]
    if args.section:
        unknown = [s for s in args.section if s not in names]
        if unknown:
            sys.exit(f"unknown section(s): {', '.join(unknown)}; have: {', '.join(names)}")
        names = args.section

    total = 0
    for name in names:
        found = gaps(extents.get(name), claimed.get(name, []))
        if args.range:
            found = [(max(s, lo), min(e, hi)) for s, e in found for lo, hi in args.range if s < hi and lo < e]
        for lo, hi in args.skip or []:
            found = [piece for s, e in found for piece in ((s, min(e, lo)), (max(s, hi), e)) if piece[0] < piece[1]]
        found = [g for g in found if g[1] - g[0] >= args.min_size]
        if args.allow_padding:
            found = [g for g in found if not is_padding(*g)]
        if not found:
            continue
        size = sum(e - s for s, e in found)
        total += size
        print(f"{name}: {len(found)} gaps, 0x{size:x} bytes")
        for s, e in found:
            print(f"  {s:08x}-{e:08x}  size 0x{e - s:x}")
    print(f"total unclaimed: 0x{total:x} bytes")
    if args.check and total:
        sys.exit(1)


if __name__ == "__main__":
    main()
