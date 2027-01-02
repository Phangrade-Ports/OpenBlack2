#!/usr/bin/env python3
r"""Patch decompals/wibo's pathFromWindows() to support WIBO_DRIVE_<X> drive roots.

When WIBO_DRIVE_E=/tmp/sandbox/e_root is set, Windows paths beginning with
`E:\...` or `e:/...` resolve to `/tmp/sandbox/e_root/...` on the host while
preserving the literal Windows path string passed to cl.exe (for exact __FILE__
emission without /FC).
"""

from __future__ import annotations

import pathlib
import re
import sys

SNIPPET = r"""
	// BlackWhite2_DecompResearch M2: map explicit Windows drive letters via WIBO_DRIVE_<LETTER>.
	if (inStr && ((inStr[0] >= 'A' && inStr[0] <= 'Z') || (inStr[0] >= 'a' && inStr[0] <= 'z')) && inStr[1] == ':') {
		char envName[16] = "WIBO_DRIVE_A";
		envName[11] = (inStr[0] >= 'a' && inStr[0] <= 'z') ? (char)(inStr[0] - 'a' + 'A') : inStr[0];
		const char *driveRoot = getenv(envName);
		if (driveRoot && driveRoot[0] != '\0') {
			std::filesystem::path mapped(driveRoot);
			std::string tail(inStr + 2);
			for (char &ch : tail) {
				if (ch == '\\') {
					ch = '/';
				}
			}
			while (!tail.empty() && tail.front() == '/') {
				tail.erase(tail.begin());
			}
			if (!tail.empty()) {
				mapped /= tail;
			}
			return mapped;
		}
	}
"""


def patch_tree(wibo_dir: pathlib.Path) -> pathlib.Path:
    candidates = sorted(
        p for p in wibo_dir.rglob("*")
        if p.is_file() and p.suffix in (".cpp", ".cc", ".c") and p.name in ("files.cpp", "file.cpp", "path.cpp")
    )
    if not candidates:
        candidates = sorted(p for p in wibo_dir.rglob("*.cpp") if p.is_file())

    pattern = re.compile(r"(std::filesystem::path\s+pathFromWindows\s*\(\s*const\s+char\s*\*\s*inStr\s*\)\s*\{)")
    for path in candidates:
        text = path.read_text(encoding="utf-8", errors="replace")
        if "WIBO_DRIVE_A" in text:
            print(f"Already patched: {path}")
            return path
        m = pattern.search(text)
        if m:
            if "<cstdlib>" not in text and "<stdlib.h>" not in text:
                text = "#include <cstdlib>\n" + text
                m = pattern.search(text)
                assert m is not None
            patched = text[: m.end()] + SNIPPET + text[m.end() :]
            path.write_text(patched, encoding="utf-8", newline="\n")
            print(f"Patched WIBO_DRIVE_<X> support into {path}")
            return path

    raise RuntimeError(f"Could not locate pathFromWindows(const char *inStr) in {wibo_dir}")


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <wibo-source-dir>", file=sys.stderr)
        return 2
    patch_tree(pathlib.Path(sys.argv[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
