#!/usr/bin/env python3
"""Prepare BW2W120 original PE binaries for `dtk coff split`.

- `ScriptLibraryR.dll`: identity copy (verified SHA-256 f9670f04...).
- `white-merged.exe`: applies the 26 reversible metadata writes + suffix truncation
  specified in docs/split_generator_spec_v12.md, producing the canonical 6-section
  RELOCS_STRIPPED pre-split view (20,656,128 bytes, SHA-256 dcb6393b...).
"""

import argparse
import hashlib
from pathlib import Path
import struct
import sys

WHITE_ORIG_SHA256 = "960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821"
WHITE_ORIG_SIZE = 20828160
WHITE_CANON_SHA256 = "dcb6393bc48e95819fa258475d1a8a640614725feb4653104eedde9baaef2890"
WHITE_CANON_SIZE = 20656128  # 0x013b3000

SCRIPTLIB_SHA256 = "f9670f04b8d4cf435cf71397927a17fa6dba0351a2596fdeb8723453600e84b3"

# (dll_name, descriptor_rva, first_thunk_rva, lookup_rva, slots)
WHITE_IAT_RESTORES = [
    ("ADVAPI32", 0x0096BAEC, 0x00812000, 0x0096BBB4, 12),
    ("COMCTL32", 0x0096BB28, 0x00812034, 0x0096BBE8, 1),
    ("GDI32",    0x0096BAC4, 0x00812050, 0x0096BC04, 4),
    ("SHELL32",  0x0096BB00, 0x00812358, 0x0096BF0C, 3),
    ("USER32",   0x0096BAB0, 0x00812370, 0x0096BF24, 59),
    ("ole32",    0x0096BB14, 0x008126A4, 0x0096C258, 5),
]

WHITE_RAW_SIZES = [8458240, 1429504, 10608640, 118784, 4096, 32768]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonicalize_white(raw: bytes) -> bytes:
    if len(raw) != WHITE_ORIG_SIZE:
        raise SystemExit(f"white-merged.exe size mismatch: {len(raw)} != {WHITE_ORIG_SIZE}")
    actual = sha256_bytes(raw)
    if actual != WHITE_ORIG_SHA256:
        raise SystemExit(f"white-merged.exe SHA-256 mismatch: {actual} != {WHITE_ORIG_SHA256}")

    buf = bytearray(raw[:WHITE_CANON_SIZE])

    # 1. FileHeader.NumberOfSections=6, Characteristics=0x010f, SizeOfCode=0x811000, SizeOfImage=0x02028000
    struct.pack_into("<H", buf, 0x014E, 6)
    struct.pack_into("<H", buf, 0x015E, 0x010F)
    struct.pack_into("<I", buf, 0x0164, 0x00811000)
    struct.pack_into("<I", buf, 0x0198, 0x02028000)

    # 2. Clear wrapper directory 5 (8 bytes at 0x01e8) and headers for stxt774/.name0/.name1 (120 bytes at 0x0330)
    buf[0x01E8:0x01F0] = b"\x00" * 8
    buf[0x0330:0x03A8] = b"\x00" * 120

    # 3. Fix .text name & flags (0xe0000020 -> 0x60000020) and 6 section SizeOfRawData values
    buf[0x0240:0x0248] = b".text\x00\x00\x00"
    struct.pack_into("<I", buf, 0x0264, 0x60000020)
    for i, rsz in enumerate(WHITE_RAW_SIZES):
        struct.pack_into("<I", buf, 0x0250 + 0x28 * i, rsz)

    # 4. Restore 6 zeroed OriginalFirstThunk lookup tables (file offset == RVA in .rdata)
    for dll, desc_rva, ft_rva, lookup_rva, slots in WHITE_IAT_RESTORES:
        (oft,) = struct.unpack_from("<I", buf, desc_rva)
        if oft != 0:
            raise SystemExit(f"{dll}: expected OriginalFirstThunk == 0, got {oft:#x}")
        byte_len = 4 * (slots + 1)
        if any(buf[lookup_rva:lookup_rva + byte_len]):
            raise SystemExit(f"{dll}: expected zero lookup destination at {lookup_rva:#x}")
        buf[lookup_rva:lookup_rva + byte_len] = buf[ft_rva:ft_rva + byte_len]
        struct.pack_into("<I", buf, desc_rva, lookup_rva)

    out = bytes(buf)
    out_hash = sha256_bytes(out)
    if out_hash != WHITE_CANON_SHA256:
        raise SystemExit(f"Canonical white SHA-256 mismatch: {out_hash} != {WHITE_CANON_SHA256}")
    return out


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--module", choices=("white", "ScriptLibraryR"), default="white")
    args = p.parse_args()

    raw = args.input.read_bytes()
    if args.module == "ScriptLibraryR":
        actual = sha256_bytes(raw)
        if actual != SCRIPTLIB_SHA256:
            raise SystemExit(f"ScriptLibraryR.dll SHA-256 mismatch: {actual} != {SCRIPTLIB_SHA256}")
        out = raw
    else:
        out = canonicalize_white(raw)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
