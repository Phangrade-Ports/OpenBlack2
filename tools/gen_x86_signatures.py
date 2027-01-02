#!/usr/bin/env python3
"""Generate the VC 7.1 (13.10.3077) CRT signature pack `dtk coff split` names library code from.

Runs `dtk coff sigs-lib` over libcmt, libcpmt, oldnames and uuid, then curates its output:

- a byte pattern several different functions share names none of them (toupper and tolower differ
  only in what they call), so those signatures are dropped. Two names of one address are not a
  collision: the first external name stays.
- dtk names whatever a matched function's relocations reach, but a signature does not record the
  addend, so `_table+4` would also be called `_table`. Such relocations are dropped, as are those to
  compiler-numbered symbols ($L1234, _$E2, $T5678), which mean nothing outside their object.
- names that differ only in case would share a file on Windows; the later one gets a hashed name.

A signature holds every byte of the function that no relocation covers, which makes the pack a copy
of Microsoft's code. It is a build artifact like the libraries themselves: never commit it.

    python tools/gen_x86_signatures.py --vc71 <toolchain> --dtk <dtk> -o build/signatures/vc71_crt
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import yaml

from decomp_binary import BinaryError, RELOCATIONS
from lib_archive import CLASS_EXTERNAL, SCN_CODE, TYPE_FUNCTION, VC71_LIBRARIES, library_members, library_path

NUMBERED = re.compile(r"\$|_\$(?:[ES]|L\d|T\d|SG\d|\$\$)|_?\?\$S\d|fn_|lbl_")
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
DUMPER = getattr(yaml, "CSafeDumper", yaml.SafeDumper)


def function_sites(members):
    """Function name -> [(member, section, symbol)] over every code section."""
    sites = defaultdict(list)
    for member in members:
        try:
            symbols = member.definitions.values()
        except BinaryError:
            continue  # import stub: no code
        for symbol in symbols:
            section = member.coff.section(symbol.section)
            if section.flags & SCN_CODE:
                sites[symbol.name].append((member, section, symbol))
    return sites


def raw_signatures(dtk, root, library, scratch):
    """Function name -> signatures, straight from dtk."""
    out = scratch / library
    command = [str(dtk), "--no-color", "coff", "sigs-lib", "-o", str(out), str(library_path(root, library))]
    result = subprocess.run(command, capture_output=True, text=True, timeout=600)
    log = result.stdout + result.stderr
    if result.returncode:
        raise SystemExit(f"{library}: dtk coff sigs-lib failed:\n{log[-2000:]}")
    files = sorted(out.glob("*.yml"))
    written = re.search(r"Wrote (\d+) \.yml", log)
    if written is None or int(written[1]) != len(files):
        # dtk names each file after its symbol: names that differ only in case overwrite each other
        # on Windows. No library has such a pair by itself, which is why each gets its own run.
        raise SystemExit(f"{library}: dtk reports {written and written[1]} signature files, {len(files)} exist")
    found = defaultdict(list)
    for path in files:
        for signature in yaml.load(path.read_text(encoding="utf-8"), Loader=LOADER):
            found[signature["symbols"][signature["symbol"]]["name"]].append(signature)
    return found


def exact_relocation(signature, reloc, sites):
    """Whether the object's relocation reaches the start of the symbol the signature names."""
    target = signature["symbols"][reloc["symbol"]]
    if NUMBERED.match(target["name"]) or not sites:
        return False
    for member, section, function in sites:
        at = next((r for r in section.relocations if r.offset == function.value + reloc["offset"]), None)
        if at is None:
            return False  # dtk's guess at a call to a label of the same function, a __finally block
        symbol, index, offset = member.relocation_target(section, at)
        if index:
            named = member.definitions.get(target["name"])
            if named is None or (named.section, named.value) != (index, offset):
                return False
            if member.coff.section(index).flags & SCN_CODE and named.type != TYPE_FUNCTION:
                return False  # a label inside an assembly function
        elif symbol.name != target["name"] or offset:
            return False
        elif RELOCATIONS[at.type][0] == "REL32" and symbol.type != TYPE_FUNCTION:
            return False
    return True


def site_keys(sites):
    return {(m.library, m.name, section.index, symbol.value) for m, section, symbol in sites}


def curate(found, sites, stats):
    """Drop what cannot name a function unambiguously. Returns name -> signatures."""
    by_pattern = defaultdict(set)
    for name, signatures in found.items():
        for signature in signatures:
            by_pattern[signature["signature"]].add(name)
    dropped = set()
    for pattern, names in by_pattern.items():
        if len(names) == 1:
            continue
        keys = [site_keys(sites[name]) for name in names]
        if set.intersection(*keys):
            external = {n for n in names if any(s.storage == CLASS_EXTERNAL for _, _, s in sites[n])}
            keep = min(external or names, key=lambda n: (bool(NUMBERED.match(n)), n))
            dropped.update((name, pattern) for name in names if name != keep)
            stats["alias_names_dropped"] += len(names) - 1
        else:
            dropped.update((name, pattern) for name in names)
            stats["colliding_patterns"] += 1
            stats["colliding_signatures_dropped"] += len(names)
    result = {}
    for name, signatures in sorted(found.items()):
        kept = {}
        for signature in signatures:
            if NUMBERED.match(name) or (name, signature["signature"]) in dropped:
                continue
            relocations = [r for r in signature["relocations"] if exact_relocation(signature, r, sites[name])]
            stats["relocations_dropped"] += len(signature["relocations"]) - len(relocations)
            used = [signature["symbol"], *sorted({r["symbol"] for r in relocations} - {signature["symbol"]})]
            kept[signature["hash"]] = {
                **signature,
                "symbol": 0,
                "symbols": [signature["symbols"][i] for i in used],
                "relocations": [{**r, "symbol": used.index(r["symbol"])} for r in relocations],
            }
        if kept:
            result[name] = sorted(kept.values(), key=lambda s: (len(s["signature"]), s["hash"]))
    return result


def file_names(names):
    """A distinct file name for each symbol, also where case does not distinguish files."""
    taken = set()
    for name in names:
        stem = re.sub(r'[/\\:*?"<>|]', "_", name)
        if len(stem) > 112 or stem.lower() in taken:
            stem = f"{stem[:112]}{hashlib.sha256(name.encode()).hexdigest()[:16]}"
        taken.add(stem.lower())
        yield name, f"{stem}.yml"


def write_pack(out, pack, manifest):
    out.mkdir(parents=True, exist_ok=True)
    wanted = {}
    for name, file_name in file_names(pack):
        wanted[file_name] = yaml.dump(pack[name], Dumper=DUMPER, sort_keys=False, width=1 << 20)
    for stale in out.glob("*.yml"):
        if stale.name not in wanted:
            stale.unlink()
    for file_name, text in wanted.items():
        (out / file_name).write_text(text, encoding="utf-8", newline="\n")
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--vc71", type=Path, required=True, help="MSVC 7.1 (13.10.3077) root")
    parser.add_argument("--dtk", type=Path, required=True, help="dtk executable")
    parser.add_argument("-o", "--out", type=Path, default=Path("build/signatures/vc71_crt"))
    args = parser.parse_args()

    found, sites, stats, per_library = defaultdict(list), defaultdict(list), Counter(), {}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as scratch:
        for library in VC71_LIBRARIES:
            members = library_members(args.vc71, library)
            raw = raw_signatures(args.dtk, args.vc71, library, Path(scratch))
            per_library[library] = {"members": len(members), "symbols": len(raw)}
            for name, signatures in raw.items():
                found[name].extend(signatures)
            for name, where in function_sites(members).items():
                sites[name].extend(where)
    stats["raw_symbols"] = len(found)
    pack = curate(found, sites, stats)
    stats["symbols"] = len(pack)
    stats["signatures"] = sum(map(len, pack.values()))
    digest = hashlib.sha256(json.dumps(pack, sort_keys=True).encode())
    manifest = {"libraries": per_library, **dict(sorted(stats.items())), "sha256": digest.hexdigest()}
    write_pack(args.out, pack, manifest)
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
