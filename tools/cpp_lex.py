"""C++03 lexical regions shared by the source review and address gates."""

from bisect import bisect_right
from pathlib import Path
import re

SOURCE_EXTENSIONS = {".c", ".cc", ".cp", ".cpp", ".cxx", ".c++",
                     ".h", ".hh", ".hp", ".hpp", ".hxx", ".h++", ".inl", ".inc", ".ipp", ".tpp"}
VENDORS = {"zlib", "jpeg", "ogg", "vorbis", "qhull", "bink", "boost"}


def is_source(path):
    parts = Path(path).parts
    return Path(path).suffix.lower() in SOURCE_EXTENSIONS and not (
        len(parts) > 1 and parts[0] == "src" and parts[1] in VENDORS
    )


# Phase 2 joins physical lines before either // or quotes have meaning. Consume
# each quoted region as a unit, including escaped quotes and backslashes.
REGION = re.compile(
    r'//[^\n]*|/\*[\s\S]*?(?:\*/|\Z)|"(?:\\.|[^"\\\n])*"?|'
    r"'(?:\\.|[^'\\\n])*'?"
)


class Source:
    def __init__(self, text):
        self.lines = text.split("\n")
        self.starts = []
        chunks = []
        offset = 0
        for line in text.splitlines(keepends=True):
            self.starts.append(offset)
            chunk = line.removesuffix("\\\n")
            chunks.append(chunk)
            offset += len(chunk)
        joined = "".join(chunks)
        self.comments = []

        def mask(match):
            token = match.group()
            if token.startswith("/"):
                self.comments.append((self.line(match.start()), self.line(match.end() - 1), token))
                return re.sub(r"[^\n]", " ", token)
            # A literal still separates tokens and counts as an operand.
            return "@" + " " * (len(token) - 1)

        self.code = REGION.sub(mask, joined)

    def line(self, offset):
        return bisect_right(self.starts, offset)
