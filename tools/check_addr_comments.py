#!/usr/bin/env python3
"""Validate BW2 address comments against the two Windows images and the Mac oracle."""

from pathlib import Path
import re
import sys

from cpp_lex import Source, is_source

ROOT = Path(__file__).resolve().parents[1]
WORDS = ("inlined", "purecall", "null")
TAGGED = re.compile(r"//\s*BW2(?:W\d{3}|WBG|M\d{3}|MBG)\b")
SYM = re.compile(r"^\S+\s*=\s*\.[A-Za-z0-9_$.]+:0x([0-9A-Fa-f]+);")
VALUE = r"(?:[0-9a-f]{8}|" + "|".join(WORDS) + r")"
FORM = re.compile(
    rf"// BW2W120 (?P<win>{VALUE})(?: \((?P<mod>ScriptLibraryR)\))?(?: BW2M101 (?P<mac>{VALUE}))?"
)


def load_addresses(directory):
    path = directory / "symbols.txt"
    with path.open(encoding="utf-8") as stream:
        addresses = {int(m[1], 16) for line in stream if (m := SYM.match(line))}
    if not addresses:
        raise ValueError(f"no symbols in {path}")
    return addresses


def load_exclusions(path):
    # Wave 4 withdraws the specific binding. The same Windows VA may later
    # acquire an independently verified identity.
    excluded = {}
    for row in path.read_text(encoding="utf-8").splitlines():
        win, mac, signature = row.split("\t")
        excluded[int(win, 16)] = (int(mac, 16), signature)
    if len(excluded) != 67:
        raise ValueError(f"expected 67 distinct Windows VAs in {path}")
    return excluded


def repeats_signature(source, line, signature):
    """Catch a literal withdrawn prototype even with a missing or symbolic Mac VA.

    Compare the method and argument types, allowing parameter names and the
    enclosing class to supply the qualification. Typedef resolution needs the AST.
    """
    start = source.starts[line] if line < len(source.starts) else len(source.code)
    declaration = re.split(r"[;{}]", source.code[start:], maxsplit=1)[0]
    # The final argument list follows any template and operator qualifiers.
    qualified, _, args = signature.rpartition("(")
    name = qualified.rsplit("::", 1)[-1].split()[-1]
    match = re.search(r"(?<!\w)" + re.escape(name) + r"\s*\(([^()]*)\)", declaration)
    if not match:
        return False
    qualifier = re.search(r"([\w:]+)::\s*$", declaration[:match.start()])
    if qualifier and not qualified.endswith(qualifier[1] + "::" + name):
        return False

    def tokens(text):
        return re.findall(r"\w+|::|\S", text)

    actual = tokens(match[1])
    expected = tokens(args.split(")", 1)[0])
    if not expected:
        return actual in ([], ["void"])
    # A declarator may add one identifier at the end of each parameter.
    pos = 0
    for token in expected:
        if token == "," and pos < len(actual) and actual[pos].isidentifier():
            pos += 1
        if pos == len(actual) or actual[pos] != token:
            return False
        pos += 1
    return pos == len(actual) or (pos + 1 == len(actual) and actual[pos].isidentifier())


def problems(source, windows, macs, excluded):
    previous = None
    for first, last, token in source.comments:
        if not TAGGED.match(token):
            continue
        match = FORM.fullmatch(source.lines[first - 1].strip())
        if not match or first != last:
            yield first, "expected // BW2W120 <w> [(ScriptLibraryR)] [BW2M101 <m>]"
            continue
        module = match["mod"] or "white"
        if previous and previous[0] == first - 1 and (previous[1], module) != ("white", "ScriptLibraryR"):
            yield first, "shared declarations stack white then ScriptLibraryR"
        previous = (first, module)
        win = None if match["win"] in WORDS else int(match["win"], 16)
        mac = None if not match["mac"] or match["mac"] in WORDS else int(match["mac"], 16)
        if win is not None and win not in windows[module]:
            yield first, f"BW2W120 {win:08x} is not a symbol in {module}"
        if mac is not None and mac not in macs:
            yield first, f"BW2M101 {mac:08x} is not a symbol"
        if module == "white" and win in excluded:
            suppressed, signature = excluded[win]
            if mac == suppressed or repeats_signature(source, last, signature):
                yield first, f"suppressed ABI binding {win:08x} / {suppressed:08x} ({signature})"


def main(argv):
    win = ROOT / "config/BW2W120"
    try:
        macs = load_addresses(ROOT / "config/BW2M101")
        windows = {"white": load_addresses(win), "ScriptLibraryR": load_addresses(win / "ScriptLibraryR")}
        excluded = load_exclusions(win / "abi_exclusions.txt")
    except (OSError, ValueError) as error:
        print(f"address tables: {error}", file=sys.stderr)
        return 1

    files = [Path(a).resolve() for a in argv] or sorted(
        p for top in ("src", "include") for p in (ROOT / top).rglob("*") if p.is_file()
    )
    errors = checked = 0
    for path in files:
        rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        if not is_source(rel):
            continue
        checked += 1
        source = Source(path.read_text(encoding="utf-8-sig", errors="surrogateescape"))
        for line, message in problems(source, windows, macs, excluded):
            print(f"{rel}:{line}: error: {message}")
            errors += 1
    if errors:
        print(f"{errors} address comment problem(s)")
        return 1
    print(f"address comments OK ({checked} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
