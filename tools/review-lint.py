#!/usr/bin/env python3

"""Check added C++ lines and untracked sources against the BW2 review charter."""

import argparse
from pathlib import Path
import re
import subprocess
import sys

from check_addr_comments import FORM
from cpp_lex import Source, is_source

STYLE = "AGENTS.md Style"
RULES = "AGENTS.md Rules from maintainer review"

CAST_TYPES = r"(?:const\s+)?(?:unsigned\s+|signed\s+)?(?:u?int(?:8|16|32|64)_t|int|long|short|char|float|double|bool32_t)"

# Applied to the masked file so a cast or expression can cross physical lines.
CODE_CHECKS = [
    (r"(?:==|!=)\s*[01]\b(?!\.)", f"compare with 0/1: a bool32_t compares with true/false, an enum with its enumerators ({STYLE})"),
    (r"\breturn\s+[01]\s*;", f"return 0/1: a bool32_t function returns true/false; otherwise name the value ({STYLE})"),
    (r"\b(?:TRUE|FALSE)\b", f"TRUE/FALSE: use true/false ({STYLE})"),
    (r"\bToBeDeleted\s*\(\s*int\b", f"ToBeDeleted takes bool32_t delete_now ({RULES}: Name parameters)"),
    (r"(?<!&)&=?\s*(?:0x[0-9a-fA-F]+|\d+)\b(?!\.)", f"literal bit mask: use a named flag ({STYLE}: No magic numbers)"),
    (r"(?:<<|>>)=?\s*\d+", f"shift by a literal: usually a bit field or flag that needs a name ({STYLE}: No magic numbers)"),
    (
        r"\b(?:0x7fffffff|0xffffffff|0x80000000|2147483647|4294967295|0xff|0xffff)\b",
        f"sentinel/max literal: name it and check the signedness callers expect ({STYLE}: Declare each value as what it holds)",
    ),
    (
        r"\b(?:0\.78539|1\.57079|3\.14159|6\.28318|0\.01745|57\.2957|0\.31830|0\.15915)\d*",
        f"pi-derived literal: write it from the existing pi constants ({STYLE}: No magic numbers)",
    ),
    (r"\bfield_0x|\bparam_\d|\bfn_[0-9A-Fa-f]{6,}|\b(?:lbl|data)_[0-9A-Fa-f]{6,}", f"placeholder name used by new code: rename it ({RULES})"),
    (r"\b(?:FUN|DAT|PTR|LAB|sub|unk|loc|off|byte|word|dword|flt)_[0-9a-fA-F]{4,}\b", f"disassembler placeholder name ({RULES})"),
    (r"\b[a-z]Var\d+\b|\b(?:local|in|stack)_[0-9a-fA-F]+\b", f"Hex-Rays/Ghidra local placeholder ({RULES}: Name parameters)"),
    (r"\b[A-Za-z]\w*_(?:0x)?[0-9a-fA-F]{6,8}\b", f"address-suffixed name: find the real or a clear name ({RULES})"),
    (r"\b(?!field_)[A-Za-z_]\w*0x[0-9a-fA-F]{2,}\b", f"offset in a name: name the member by its role ({RULES})"),
    (rf"\(\s*{CAST_TYPES}\s*\)\s*(?!const\b)[\w(]", f"C cast: often hides a wrong declaration; keep only if codegen needs it ({STYLE})"),
    (r"\(\s*(?:[\w:]+\s+)*[\w:]+(?:\s*<[^;{}()]*>)?\s*(?:\*\s*(?:(?:const|volatile)\s*)?)+\)\s*[\w(*&@]",
     "pointer C cast"),
    (r"\b(?:reinterpret|const|static|dynamic)_cast\s*<", "C++ cast"),
    (r"\b(?:u?int(?:8|16|32|64)_t|int|long|short|char|float|double|bool32_t)\s*\(", "functional cast"),
    (r"\bthis\s*-\s*(?:this\s*->\s*)?GetInfo\s*\(|\bthis\s*[+-]\s*(?:0[xX])?\d",
     "raw this arithmetic"),
    (r"(?:\*\s*\)|\b(?:reinterpret|const|static)_cast\s*<[^;{}]*\*>)[^;{}]*?[+-]\s*0[xX][\da-fA-F]+",
     "raw cast pointer offset"),
    (r"\b(?:[av]\d+|result|(?:UNKNOWN|DUMMY)_\d+|(?i:unk|pad|gap)\w*|arg\d\w*|[mg]_\w+)\b",
     "placeholder or prefixed name"),
    (r"\b(?:auto|nullptr|__LINE__|__FILE__)\b|^[ \t]*#[ \t]*line\b", "forbidden language feature or source macro"),
    (r"^[ \t]*#[ \t]*define[ \t]+(?:(?:\w+_)?SHIFT\b|\w+[ \t]+[^\n]*?(?:\b\d|\.\d|<<|>>))",
     "magic value or shift constant in #define"),
]

# Exact (repository path, declaration) pairs, only for proven single-user free globals.
EXTERN_ALLOWLIST = set()


def changed_files(base, paths):
    def git(*args):
        return subprocess.check_output(["git", *args]).decode("utf-8", "surrogateescape")

    merge_base = git("merge-base", base, "HEAD").strip()
    tracked = git("diff", "--name-only", "-z", "--diff-filter=ACMRT", merge_base, "--", *paths)
    untracked = git("ls-files", "--others", "--exclude-standard", "-z", "--", *paths)
    for path in tracked.split("\0"):
        if not path or not is_source(path):
            continue
        # Request one diff per file to keep Git's quoting of filenames out of the parser.
        diff = git("--literal-pathspecs", "diff", "--no-ext-diff", "--no-color", "-U0", merge_base, "--", path)
        added = set()
        for first, count in re.findall(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", diff, re.M):
            added.update(range(int(first), int(first) + int(count or 1)))
        if added:
            yield path, added
    for path in untracked.split("\0"):
        if path and is_source(path):
            yield path, None


def check(path, source, added):
    def changed(first, last):
        return next((n for n in range(first, last + 1) if added is None or n in added), None)

    for first, last, token in source.comments:
        line = changed(first, last)
        if not line:
            continue
        original = source.lines[first - 1].strip()
        if first == last and (
            FORM.fullmatch(original)
            or token.strip() in ("// clang-format on", "// clang-format off")
            or (token.strip() == "//" and original != "//")
            or re.fullmatch(r"#endif\s+/\* BW2_DECOMP_\w+_INCLUDED_H \*/", original)
        ):
            continue
        yield line, "forbidden source commentary"

    checks = CODE_CHECKS.copy()
    if Path(path).suffix.lower() in (".cpp", ".cc", ".cp", ".cxx", ".c++"):
        checks.extend([(r"^[ \t]*#[ \t]*pragma\b", "#pragma in implementation"),
                       (r"\bextern\b", "extern in implementation")])
    for pattern, message in checks:
        for match in re.finditer(pattern, source.code, re.M):
            line = changed(source.line(match.start()), source.line(match.end() - 1))
            if not line:
                continue
            if match.group() == "extern" and (path, source.lines[line - 1].strip()) in EXTERN_ALLOWLIST:
                continue
            yield line, message

    labels = {}
    for match in re.finditer(r"(?:^|[;{}:])\s*([A-Za-z_]\w*)\s*:(?!:)", source.code, re.M):
        labels.setdefault(match[1], source.line(match.start(1)))
    for match in re.finditer(r"\bgoto\s+(\w+)\s*;", source.code):
        first = source.line(match.start())
        last = source.line(match.end() - 1)
        target = labels.get(match[1])
        if target is not None and target <= first and (changed(first, last) or changed(target, target)):
            yield first, "backward goto"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("base", nargs="?", default="origin/main", help="ref to compare with (default origin/main)")
    parser.add_argument("paths", nargs="*", default=["src", "include"], help="paths to scan (default src include)")
    parser.add_argument("--fail", action="store_true", help="exit with status 1 when there are hits")
    args = parser.parse_args()

    hits = 0
    for path, added in changed_files(args.base, args.paths):
        source = Source(Path(path).read_text(encoding="utf-8-sig", errors="surrogateescape"))
        for line_no, message in sorted(set(check(path, source, added))):
            code = source.lines[line_no - 1]
            print(f"{path}:{line_no}: {message}\n    {code.strip()}")
            hits += 1
    print(f"{hits} hit(s)")
    return 1 if hits and args.fail else 0


if __name__ == "__main__":
    sys.exit(main())
