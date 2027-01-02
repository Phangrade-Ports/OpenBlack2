"""Microsoft static libraries the original link used: where they are and what their members hold.

The libraries are never committed. They are read from the VC 7.1 toolchain the developer supplies
(build/compilers/msvc7.1-3077, or `configure.py --vc71`), and their hashes pin the exact release.
"""

from functools import cached_property
import hashlib
from pathlib import Path

from decomp_binary import BinaryError, Coff

# Library id -> (path under the toolchain root, SHA-256).
VC71_LIBRARIES = {
    "libcmt": ("lib/libcmt.lib", "6e2b3742e58245de52149137f64281b73db1487a07a31e165fff269fbf9b2ee8"),
    "libcpmt": ("lib/libcpmt.lib", "c887292bc98d87ab18d151289c68ade30fa078f680b042911312a42a34d659f5"),
    "oldnames": ("lib/oldnames.lib", "ace6ebf2ef319936a64b7e1a27f508a2c03c4838908f12e790b6c198845cc6cb"),
    "uuid": ("PlatformSDK/Lib/Uuid.Lib", "91e2caa3832f1574ee317ca53fe3db8b389856d2da5e138a20805ac1399b4bab"),
}

SCN_CODE = 0x20
SCN_COMDAT = 0x1000
SCN_REMOVE = 0x800
SCN_DISCARDABLE = 0x02000000
CLASS_EXTERNAL = 2
TYPE_FUNCTION = 0x20


def library_path(root, lib_id):
    """Path of a toolchain library, verified against its pinned hash."""
    relative, expected = VC71_LIBRARIES[lib_id]
    path = Path(root) / relative
    if not path.is_file():
        raise SystemExit(f"{lib_id}: {path} not found (see README.md, Toolchain Requirements)")
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise SystemExit(f"{lib_id}: {path} is not the 13.10.3077 library (SHA-256 {actual})")
    return path


def archive_members(path):
    """Yield (member name, object bytes) in archive order, skipping the index and name tables."""
    data = Path(path).read_bytes()
    if data[:8] != b"!<arch>\n":
        raise BinaryError(f"{path}: not a COFF archive")
    offset, names = 8, b""
    while offset + 60 <= len(data):
        name = data[offset:offset + 16].rstrip()
        size = int(data[offset + 48:offset + 58])
        body = data[offset + 60:offset + 60 + size]
        offset += 60 + size + (size & 1)
        if name == b"//":
            names = body
        elif name.startswith(b"/") and name[1:].isdigit():
            start = int(name[1:])
            yield names[start:names.index(b"\0", start)].decode("latin-1"), body
        elif name != b"/":
            yield name.rstrip(b"/").decode("latin-1"), body


class Member:
    """One archive member. Import stubs and anonymous objects raise BinaryError on access."""

    def __init__(self, library, name, data):
        self.library, self.name, self.data = library, name, data

    @property
    def basename(self):
        return self.name.replace("\\", "/").rsplit("/", 1)[-1]

    @cached_property
    def coff(self):
        return Coff(self.data)

    @cached_property
    def definitions(self):
        """Symbol name -> Symbol for every symbol defined in a section (section symbols excluded)."""
        return {s.name: s for s in self.coff.symbols.values()
                if s.section > 0 and s.name != self.coff.section(s.section).name}

    def relocation_target(self, section, reloc):
        """(symbol, section index or 0 if undefined, offset or addend) a relocation refers to."""
        symbol = self.coff.symbols[reloc.symbol_index]
        addend = self.coff.addend(section.index, reloc)
        if symbol.section > 0:
            return symbol, symbol.section, symbol.value + addend
        return symbol, 0, addend


def library_members(root, lib_id):
    return [Member(lib_id, name, data) for name, data in archive_members(library_path(root, lib_id))]
