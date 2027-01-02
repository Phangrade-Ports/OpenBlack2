#!/usr/bin/env python3
"""Generate the library signature pack `dtk coff split` names library code from.

The pack covers the VC 7.1 (13.10.3077) CRT, whose libraries the toolchain holds, and the open-source
libraries of tools/oss_libraries.py, which are compiled here. `dtk coff sigs-lib` runs over each one,
and tools/signature_curation.py curates the output of all of them together, so that no signature can
name another library's function. dtk reads only the directory itself: every signature goes into one.

A signature holds every byte of the function that no relocation covers, which makes the pack a copy
of the library's code. It is a build artifact like the libraries themselves: never commit it.

A library whose compiler or sources are not at hand is left out with a message. symbols.txt already
has the names, so a build without it is the same. --require-all makes it an error.

    python tools/gen_x86_signatures.py --vc71 <toolchain> --dtk <dtk> -o build/signatures/x86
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

from lib_archive import VC71_LIBRARIES, Member, archive_members, library_members, library_path
from oss_libraries import OSS_LIBRARIES, build_library, find_roots, missing
from signature_curation import curate, function_sites

CRT_FILL = 0xCC
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
DUMPER = getattr(yaml, "CSafeDumper", yaml.SafeDumper)


def raw_signatures(dtk, name, library, out):
    """Function name -> signatures, straight from dtk."""
    command = [str(dtk), "--no-color", "coff", "sigs-lib", "-o", str(out), str(library)]
    result = subprocess.run(command, capture_output=True, text=True, timeout=600)
    log = result.stdout + result.stderr
    if result.returncode:
        raise SystemExit(f"{name}: dtk coff sigs-lib failed:\n{log[-2000:]}")
    files = sorted(out.glob("*.yml"))
    written = re.search(r"Wrote (\d+) \.yml", log)
    if written is None or int(written[1]) != len(files):
        # dtk names each file after its symbol: names that differ only in case overwrite each other
        # on Windows. No library has such a pair by itself, which is why each gets its own run.
        raise SystemExit(f"{name}: dtk reports {written and written[1]} signature files, {len(files)} exist")
    found = defaultdict(list)
    for path in files:
        for signature in yaml.load(path.read_text(encoding="utf-8"), Loader=LOADER):
            found[signature["symbols"][signature["symbol"]]["name"]].append(signature)
    return found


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


def libraries(args, roots, scratch, skipped):
    """Yield (library id, archive, members, padding byte, whether it is open source)."""
    for library in VC71_LIBRARIES:
        yield library, library_path(args.vc71, library), library_members(args.vc71, library), CRT_FILL, False
    for library in [] if args.crt_only else OSS_LIBRARIES:
        absent = missing(library, roots)
        if absent:
            skipped[library.id] = f"{absent} not found"
            print(f"{library.id}: left out, {absent} not found")
            continue
        archive = build_library(library, roots, scratch / library.id)
        members = [Member(library.id, name, data) for name, data in archive_members(archive)]
        yield library.id, archive, members, library.fill, True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--vc71", type=Path, required=True, help="MSVC 7.1 (13.10.3077) root")
    parser.add_argument("--dtk", type=Path, required=True, help="dtk executable")
    parser.add_argument("--vc6", type=Path, help="MSVC 6.0 SP5 directory with cl.exe (or VC6_ROOT)")
    parser.add_argument("--sources", type=Path, help="unpacked third-party sources (or BW2_THIRD_PARTY)")
    parser.add_argument("--bw1", type=Path, help="bw1-decomp checkout, for TbIME (or BW1_DECOMP)")
    parser.add_argument("--crt-only", action="store_true", help="leave the open-source libraries out")
    parser.add_argument("--require-all", action="store_true", help="fail if a library cannot be built")
    parser.add_argument("-o", "--out", type=Path, default=Path("build/signatures/x86"))
    args = parser.parse_args()

    roots = {} if args.crt_only else {**find_roots(args.sources, args.vc6, args.bw1), "vc71": args.vc71.resolve()}
    found, sites, stats, per_library, skipped = defaultdict(list), defaultdict(list), Counter(), {}, {}
    oss_defined, crt_defined = {}, {}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent.resolve()) as directory:
        scratch = Path(directory)
        for library, archive, members, fill, open_source in libraries(args, roots, scratch, skipped):
            raw = raw_signatures(args.dtk, library, archive, scratch / f"{library}.sigs")
            per_library[library] = {"members": len(members), "symbols": len(raw)}
            for name, signatures in raw.items():
                found[name].extend(signatures)
            defined = oss_defined if open_source else crt_defined
            for name, where in function_sites(members, fill, defined, allow_external=not open_source).items():
                sites[name].extend(where)
    if skipped and args.require_all:
        raise SystemExit(f"cannot build {', '.join(skipped)}")
    stats["raw_symbols"] = len(found)
    pack = curate(found, sites, stats)
    stats["symbols"] = len(pack)
    stats["signatures"] = sum(map(len, pack.values()))
    digest = hashlib.sha256(json.dumps(pack, sort_keys=True).encode())
    manifest = {"libraries": per_library, "skipped": skipped, **dict(sorted(stats.items())),
                "sha256": digest.hexdigest()}
    write_pack(args.out, pack, manifest)
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
