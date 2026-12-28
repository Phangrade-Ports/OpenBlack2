#!/usr/bin/env python3
"""Check per-symbol address comments in src/ and include/ (BW2 C1 contract).

Every comment that starts with a BW2 version tag must be on a line of its own in one of:

    // BW2W120 <white_va_or_word> [BW2M101 <mac_va_or_word>]
    // BW2W120 <dll_va_or_word> (ScriptLibraryR) [BW2M101 <mac_va_or_word>]

where:
  <va_or_word> is 8 lowercase hex digits or one of: inlined purecall null
  (never `icf`: ICF-folded functions write their actual shipped BW2W120 hex VA).

Shared L3 declarations present in both `white` and `ScriptLibraryR.dll` stack two lines.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDORED_DIRS = {
    os.path.join(ROOT, "src", name)
    for name in ("zlib", "jpeg", "ogg", "vorbis", "qhull", "bink", "boost")
}

WORDS = ("inlined", "purecall", "null")
TAGGED = re.compile(r"//\s*BW2(?:W\d{3}|WBG|M\d{3}|MBG)\b")
SYM = re.compile(r"^\S+\s*=\s*\.[A-Za-z0-9_$.]+:0x([0-9A-Fa-f]+);")
WORD_RE = r"(?:[0-9a-f]{8}|" + "|".join(map(re.escape, WORDS)) + r")"


def load_addresses(path):
    out = set()
    if not os.path.isfile(path):
        return out
    with open(path, errors="ignore") as f:
        for line in f:
            m = SYM.match(line)
            if m:
                out.add(int(m.group(1), 16))
    return out


def win_modules(version):
    base = os.path.join(ROOT, "config", version)
    if not os.path.isdir(base):
        return []
    return sorted(d for d in os.listdir(base) if os.path.isfile(os.path.join(base, d, "symbols.txt")))


def source_files():
    for top in ("src", "include"):
        top_dir = os.path.join(ROOT, top)
        if not os.path.isdir(top_dir):
            continue
        for dirpath, dirs, files in os.walk(top_dir):
            if dirpath in VENDORED_DIRS:
                dirs[:] = []
                continue
            for name in files:
                if name.endswith((".h", ".hpp", ".cpp", ".c", ".inl")):
                    yield os.path.join(dirpath, name)


def main(argv):
    mods = win_modules("BW2W120")
    mod_part = (r"(?: \((?P<mod>" + "|".join(map(re.escape, mods)) + r")\))?") if mods else ""
    form = re.compile(
        r"^\s*// BW2W120 (?P<win>"
        + WORD_RE
        + r")"
        + mod_part
        + r"(?: BW2M101 (?P<mac>"
        + WORD_RE
        + r"))?$"
    )

    win_addrs = {None: load_addresses(os.path.join(ROOT, "config", "BW2W120", "symbols.txt"))}
    for mod in mods:
        win_addrs[mod] = load_addresses(os.path.join(ROOT, "config", "BW2W120", mod, "symbols.txt"))
    mac_addrs = load_addresses(os.path.join(ROOT, "config", "BW2M101", "symbols.txt"))

    errors = 0
    files = [os.path.abspath(a) for a in argv] or sorted(source_files())
    for path in files:
        if any(path.startswith(v + os.sep) for v in VENDORED_DIRS):
            continue
        rel = os.path.relpath(path, ROOT)
        with open(path, errors="ignore") as f:
            lines = f.read().split("\n")
        for no, line in enumerate(lines, 1):
            tag = TAGGED.search(line)
            if not tag:
                continue
            m = form.match(line)
            if not m:
                why = "trailing a line of code" if line[: tag.start()].strip() else "not in the canonical form"
                print(f"{rel}:{no}: error: {why}: {line.strip()}")
                errors += 1
                continue
            win = m.group("win")
            mod = m.group("mod") if mods else None
            mac = m.group("mac")
            if win not in WORDS and win_addrs.get(mod) and int(win, 16) not in win_addrs[mod]:
                where = f"config/BW2W120/{mod}/symbols.txt" if mod else "config/BW2W120/symbols.txt"
                print(f"{rel}:{no}: error: BW2W120 {win} is not a symbol in {where}")
                errors += 1
            if mac and mac not in WORDS and mac_addrs and int(mac, 16) not in mac_addrs:
                print(f"{rel}:{no}: error: BW2M101 {mac} is not a symbol in config/BW2M101/symbols.txt")
                errors += 1

    if errors:
        print(
            f"\n{errors} address comment problem(s). Format: "
            "// BW2W120 <w> [(ScriptLibraryR)] [BW2M101 <m>]"
        )
        return 1
    print(f"address comments OK ({len(files)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
