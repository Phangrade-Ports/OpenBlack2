#!/usr/bin/env python3
"""Link members of the VC 7.1 static libraries verbatim.

`config/<version>/[<module>/]lib_objects.json` lists them as {library: [member names]}; tools/place-lib-objects.py
writes it with the units' splits and symbols. configure.py extracts each listed member from the toolchain
to build/lib/<library>/ and links it, folded, in place of the split unit `lib/<library>/<name>.obj`. No
library, member or signature is committed.

As a build step this writes the module's split config: the committed config.yml plus a `lib_objects:` entry
per member, from which `dtk coff split` reads the members' .bss sizes and __except_list references.

    python tools/lib_objects.py <config.yml> <lib_objects.json> <output config.yml>
"""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys

from lib_archive import VC71_LIBRARIES


@dataclass(frozen=True)
class LibObject:
    library: str
    member: str  # the archive's own name for it, Windows path included

    @property
    def path(self):
        return self.member.replace("\\", "/")

    @property
    def unit(self):
        return f"lib/{self.library}/{self.path.rsplit('/', 1)[-1]}"

    @property
    def extracted(self):
        return f"build/lib/{self.library}/{self.path.lstrip('./')}"


def read_objects(path):
    path = Path(path)
    if not path.is_file():
        return []
    return [LibObject(library, member)
            for library, members in json.loads(path.read_text(encoding="utf-8")).items() for member in members]


def write_objects(path, objects):
    table = {}
    for o in sorted(objects, key=lambda o: (o.library, o.member)):
        table.setdefault(o.library, []).append(o.member)
    Path(path).write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8", newline="\n")


def split_config(text, objects):
    if objects:
        text = text.rstrip("\n") + "\n\nlib_objects:\n"
        text += "".join(f"- unit: {o.unit}\n  object: {o.extracted}\n" for o in objects)
    return text


def add_rules(n, llvm_ar, windows):
    """Ninja runs commands without a shell on Windows, so the redirection needs cmd."""
    extract = f'"{llvm_ar}" p "$in" "$member" > "$out"'
    n.rule("extract_lib_obj", f'cmd /c "{extract}"' if windows else extract, description="AR $out")
    n.rule("lib_config", "$python tools/lib_objects.py $in $out", description="CONFIG $out", restat=True)


def build_extracted(n, vc71, objects):
    """Extract every member once, however many modules link it."""
    for library, member, output in sorted({(o.library, o.member, o.extracted) for o in objects}):
        source = (Path(vc71) / VC71_LIBRARIES[library][0]).as_posix()
        n.build(output, "extract_lib_obj", source, variables={"member": member})


def build_folded(n, directory, objects, config, listing, output, inputs):
    """Write the split config and fold each member to its unit. Returns (folded, replacements).

    The members stay out of objdiff.json: they are not decompiled, and the module's SHA-1 covers them.
    """
    n.build(output, "lib_config", [config, listing], implicit=["tools/lib_objects.py", "tools/lib_archive.py"])
    folded, replacements = [], []
    for o in objects:
        fold = f"{directory}/src/{o.unit.removesuffix('.obj')}.fold.o"
        n.build(fold, "dtk_fold", o.extracted, implicit=[f"{directory}/config.json", *inputs],
                variables={"unit": o.unit, "config_json": f"{directory}/config.json", "config_yml": config})
        folded.append(fold)
        replacements.append(f"{o.unit}={fold}")
    return folded, replacements


def unalign_empty_sections(path):
    """Give a folded member's empty sections byte alignment.

    MASM members carry an empty 16-aligned .data, which lld-link pads for. The original's padding is
    already in the split data units.
    """
    data = bytearray(Path(path).read_bytes())
    count, optional = int.from_bytes(data[2:4], "little"), int.from_bytes(data[16:18], "little")
    for header in range(20 + optional, 20 + optional + 40 * count, 40):
        size, flags = (int.from_bytes(data[header + at:header + at + 4], "little") for at in (16, 36))
        if not size:
            data[header + 36:header + 40] = (flags & ~0xF00000 | 0x100000).to_bytes(4, "little")
    Path(path).write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("config", "listing", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    config, listing, output = args.config, args.listing, args.output
    text = split_config(config.read_text(encoding="utf-8"), read_objects(listing))
    if not output.is_file() or output.read_text(encoding="utf-8") != text:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
