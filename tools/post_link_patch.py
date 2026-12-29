#!/usr/bin/env python3
"""Apply post-link PE container normalization to lld-link outputs for BW2W120.

Strictly limited to verified `lld-link` -> `link.exe 7.10.3077` PE container metadata
(DOS stub constants, Rich header, linker version, timestamps, data directories,
`.text` raw slack zeroing, `.reloc` sizing, trailing data) and — for `white` only —
reversing the 26 logged SafeDisc wrapper metadata edits + verified suffix from
docs/split_generator_spec_v12.md. Never patches section-interior code or data.
"""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

import pefile

LLDLINK_STUB_SIZE = 0x80
MSVC_E_CBLP = 0x0090
MSVC_E_CP = 0x0003
MSVC_E_MAXALLOC = 0xFFFF
MSVC_E_SP = 0x00B8

# ScriptLibraryR.dll Rich header (decoded from orig/BW2W120/ScriptLibraryR.dll)
SCRIPTLIB_RICH_KEY = 0xCEDE3FC1
SCRIPTLIB_RICH_RECORDS = [
    (6883347, 4),
    (986117, 36),
    (6096915, 2),
    (6097027, 9),
    (65536, 144),
    (6294533, 44),
    (6228997, 181),
    (6032389, 1),
    (6163436, 1),
    (0, 1),
    (5901317, 1),
]
SCRIPTLIB_RICH_SLOTS = 2

# white-merged.exe Rich header (decoded from canonical pre-split view)
WHITE_RICH_KEY = 0x3E2F7D45
WHITE_RICH_RECORDS = [
    (3154772, 75),
    (664326, 26),
    (729695, 2),
    (6883347, 14),
    (986117, 51),
    (6229955, 1),
    (6228099, 2),
    (6096915, 2),
    (1647610, 6),
    (6097925, 2),
    (6098883, 8),
    (6295491, 1),
    (6228997, 299),
    (6097027, 21),
    (65536, 425),
    (6294533, 1656),
    (6163436, 1),
    (0, 3),
    (5901317, 1),
]
WHITE_RICH_SLOTS = 3

WHITE_ORIG_SHA256 = "960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821"
WHITE_ORIG_SIZE = 20828160
WHITE_CANON_SHA256 = "dcb6393bc48e95819fa258475d1a8a640614725feb4653104eedde9baaef2890"
WHITE_CANON_SIZE = 20656128  # 0x013b3000

WHITE_IAT_RESTORES = [
    ("ADVAPI32", 0x0096BAEC, 0x00812000, 0x0096BBB4, 12),
    ("COMCTL32", 0x0096BB28, 0x00812034, 0x0096BBE8, 1),
    ("GDI32",    0x0096BAC4, 0x00812050, 0x0096BC04, 4),
    ("SHELL32",  0x0096BB00, 0x00812358, 0x0096BF0C, 3),
    ("USER32",   0x0096BAB0, 0x00812370, 0x0096BF24, 59),
    ("ole32",    0x0096BB14, 0x008126A4, 0x0096C258, 5),
]

WHITE_PE_METADATA = {
    "timestamp": 0x43E21F5F,
    "characteristics": 0x010F,
    "dll_characteristics": 0x0000,
    "base_of_data": 0x00812000,
    "size_of_code": 0x00811000,
    "size_of_initialized_data": 0x01816000,
    "size_of_image": 0x02028000,
    "data_directories": [
        (0, 0),
        (0x0096BA24, 0x00000190),
        (0x02020000, 0x000073D8),
        (0, 0),
        (0, 0),
        (0, 0),
        (0x008126C0, 0x0000001C),
        (0, 0),
        (0, 0),
        (0x00911DDC, 0x00000018),
        (0, 0),
        (0, 0),
        (0, 0),
        (0, 0),
        (0, 0),
        (0, 0),
    ],
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encode_rich_header(key: int, records, reserved_slots: int) -> bytes:
    dwords = [
        0x536E6144 ^ key,  # "DanS"
        0 ^ key,
        0 ^ key,
        0 ^ key,
    ]
    for comp_id, count in records:
        dwords.append(comp_id ^ key)
        dwords.append(count ^ key)
    raw = b"".join(struct.pack("<I", d) for d in dwords)
    raw += b"Rich" + struct.pack("<I", key)
    raw += b"\x00" * (reserved_slots * 8)
    return raw


def insert_rich_header(raw: bytearray, key: int, records, reserved_slots: int) -> pefile.PE:
    pe = pefile.PE(data=raw)
    rich = encode_rich_header(key, records, reserved_slots)
    new_lfanew = LLDLINK_STUB_SIZE + len(rich)
    old_lfanew = pe.DOS_HEADER.e_lfanew
    soh = pe.OPTIONAL_HEADER.SizeOfHeaders
    pe.close()

    delta = new_lfanew - old_lfanew
    if delta < 0:
        raise SystemExit(f"Negative Rich header shift ({delta}) not supported")

    nt_and_secs = bytes(raw[old_lfanew:soh - delta])
    raw[new_lfanew:soh] = nt_and_secs
    raw[LLDLINK_STUB_SIZE:new_lfanew] = rich

    struct.pack_into("<H", raw, 0x02, MSVC_E_CBLP)
    struct.pack_into("<H", raw, 0x04, MSVC_E_CP)
    struct.pack_into("<H", raw, 0x0C, MSVC_E_MAXALLOC)
    struct.pack_into("<H", raw, 0x10, MSVC_E_SP)
    struct.pack_into("<I", raw, 0x3C, new_lfanew)

    return pefile.PE(data=raw)


def zero_code_section_padding(pe: pefile.PE):
    for sec in pe.sections:
        if sec.Characteristics & 0x00000020:  # IMAGE_SCN_CNT_CODE
            vsz = sec.Misc_VirtualSize
            rsz = sec.SizeOfRawData
            if rsz > vsz:
                start = sec.PointerToRawData + vsz
                end = sec.PointerToRawData + rsz
                pe.__data__[start:end] = b"\x00" * (end - start)


def find_section(pe: pefile.PE, name: str):
    for sec in pe.sections:
        if sec.Name.rstrip(b"\x00").decode("latin-1") == name:
            return sec
    return None


def apply_pe_metadata(pe: pefile.PE, pe_metadata: dict, linker_version: str = "7.10"):
    major, minor = map(int, linker_version.split("."))
    pe.OPTIONAL_HEADER.MajorLinkerVersion = major
    pe.OPTIONAL_HEADER.MinorLinkerVersion = minor
    pe.FILE_HEADER.TimeDateStamp = pe_metadata["timestamp"]
    pe.FILE_HEADER.Characteristics = pe_metadata["characteristics"]
    pe.OPTIONAL_HEADER.DllCharacteristics = pe_metadata["dll_characteristics"]
    pe.OPTIONAL_HEADER.BaseOfData = pe_metadata["base_of_data"]
    pe.OPTIONAL_HEADER.SizeOfCode = pe_metadata["size_of_code"]
    pe.OPTIONAL_HEADER.SizeOfInitializedData = pe_metadata["size_of_initialized_data"]
    pe.OPTIONAL_HEADER.SizeOfImage = pe_metadata["size_of_image"]

    for i, (rva, size) in enumerate(pe_metadata["data_directories"]):
        pe.OPTIONAL_HEADER.DATA_DIRECTORY[i].VirtualAddress = rva
        pe.OPTIONAL_HEADER.DATA_DIRECTORY[i].Size = size

    reloc = find_section(pe, ".reloc")
    if reloc is not None and "reloc_virtual_size" in pe_metadata:
        reloc.Misc_VirtualSize = pe_metadata["reloc_virtual_size"]


def patch_scriptlibrary(linked_path: Path, out_path: Path, config_json_path: Path):
    build_cfg = json.loads(config_json_path.read_text(encoding="utf-8"))
    pe_metadata = build_cfg.get("pe_metadata")
    if not pe_metadata:
        raise SystemExit(f"Missing pe_metadata in {config_json_path}")

    raw = bytearray(linked_path.read_bytes())
    pe = insert_rich_header(raw, SCRIPTLIB_RICH_KEY, SCRIPTLIB_RICH_RECORDS, SCRIPTLIB_RICH_SLOTS)
    zero_code_section_padding(pe)
    apply_pe_metadata(pe, pe_metadata, linker_version="7.10")

    data = bytearray(pe.write())
    reloc = find_section(pe, ".reloc")
    if reloc is not None:
        needed = (pe_metadata["reloc_virtual_size"] + 0xFFF) & ~0xFFF
        if reloc.SizeOfRawData < needed:
            reloc.SizeOfRawData = needed
            data[:] = pe.write()
            data += b"\x00" * (reloc.PointerToRawData + needed - len(data))

    trailing = pe_metadata.get("trailing_data") or []
    if trailing:
        data += bytes(trailing)
    pe.close()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(bytes(data))


def reorder_white_pdata_before_tls(pe: pefile.PE) -> pefile.PE:
    """lld-link places `.tls` before custom `_PDATA`; link.exe 7.10 emitted `_PDATA`
    (0x02002000, 0x1D000 raw) before `.tls` (0x0201F000, 0x1000 raw). Swap those two
    adjacent PE section slots without touching any section-interior payload."""
    names = [s.Name.rstrip(b"\x00").decode("latin-1") for s in pe.sections]
    if names == [".text", ".rdata", ".data", "_PDATA", ".tls", ".rsrc"]:
        return pe
    if names != [".text", ".rdata", ".data", ".tls", "_PDATA", ".rsrc"]:
        raise SystemExit(f"Unexpected white section order: {names}")

    tls_sec, pdata_sec = pe.sections[3], pe.sections[4]
    tls_off, tls_rsz = tls_sec.PointerToRawData, tls_sec.SizeOfRawData
    pdata_off, pdata_rsz = pdata_sec.PointerToRawData, pdata_sec.SizeOfRawData
    if tls_off + tls_rsz != pdata_off:
        raise SystemExit("Expected .tls and _PDATA to be contiguous")

    base_va = tls_sec.VirtualAddress
    base_off = tls_off

    raw = bytearray(pe.write())
    tls_hdr_off = tls_sec.get_file_offset()
    pdata_hdr_off = pdata_sec.get_file_offset()
    pe.close()

    tls_bytes = bytes(raw[tls_off:tls_off + tls_rsz])
    pdata_bytes = bytes(raw[pdata_off:pdata_off + pdata_rsz])
    raw[base_off:base_off + pdata_rsz] = pdata_bytes
    raw[base_off + pdata_rsz:base_off + pdata_rsz + tls_rsz] = tls_bytes

    tls_hdr = bytearray(raw[tls_hdr_off:tls_hdr_off + 40])
    pdata_hdr = bytearray(raw[pdata_hdr_off:pdata_hdr_off + 40])
    # Update VirtualAddress (+12) and PointerToRawData (+20) in swapped section headers
    struct.pack_into("<I", pdata_hdr, 12, base_va)
    struct.pack_into("<I", pdata_hdr, 20, base_off)
    struct.pack_into("<I", tls_hdr, 12, base_va + pdata_rsz)
    struct.pack_into("<I", tls_hdr, 20, base_off + pdata_rsz)
    raw[tls_hdr_off:tls_hdr_off + 40] = pdata_hdr
    raw[pdata_hdr_off:pdata_hdr_off + 40] = tls_hdr

    return pefile.PE(data=raw)


def patch_white(linked_path: Path, out_path: Path, config_json_path: Path, orig_white_path: Path):
    build_cfg = json.loads(config_json_path.read_text(encoding="utf-8"))
    pe_metadata = build_cfg.get("pe_metadata") or WHITE_PE_METADATA

    orig = orig_white_path.read_bytes()
    if len(orig) != WHITE_ORIG_SIZE or sha256_bytes(orig) != WHITE_ORIG_SHA256:
        raise SystemExit(f"Original white-merged.exe verification failed: {orig_white_path}")

    raw = bytearray(linked_path.read_bytes())
    pe = insert_rich_header(raw, WHITE_RICH_KEY, WHITE_RICH_RECORDS, WHITE_RICH_SLOTS)
    pe = reorder_white_pdata_before_tls(pe)
    zero_code_section_padding(pe)
    apply_pe_metadata(pe, pe_metadata, linker_version="7.10")

    canon = bytearray(pe.write())
    pe.close()

    # Restore SafeDisc 4 PE-header-tail signature (`BoG_ *90.0&!!  Yy>` at 0x0FD4..0x1000)
    canon[0x0FD4:0x1000] = orig[0x0FD4:0x1000]

    # Enforce strict pre-wrapper canonical equality (docs/split_generator_spec_v12.md)
    if len(canon) != WHITE_CANON_SIZE or sha256_bytes(bytes(canon)) != WHITE_CANON_SHA256:
        raise SystemExit(
            f"Canonical white mismatch before inverse SafeDisc edits: "
            f"len={len(canon)} (expected {WHITE_CANON_SIZE}), "
            f"sha256={sha256_bytes(bytes(canon))} (expected {WHITE_CANON_SHA256})"
        )

    # Reverse the 26 logged SafeDisc wrapper metadata edits + verified suffix
    for _dll, desc_rva, _ft_rva, lookup_rva, slots in reversed(WHITE_IAT_RESTORES):
        byte_len = 4 * (slots + 1)
        struct.pack_into("<I", canon, desc_rva, 0)
        canon[lookup_rva:lookup_rva + byte_len] = b"\x00" * byte_len

    for i in range(6):
        off = 0x0250 + 0x28 * i
        canon[off:off + 4] = orig[off:off + 4]
    canon[0x0264:0x0268] = orig[0x0264:0x0268]
    canon[0x0240:0x0248] = orig[0x0240:0x0248]

    canon[0x0330:0x03A8] = orig[0x0330:0x03A8]
    canon[0x01E8:0x01F0] = orig[0x01E8:0x01F0]

    canon[0x0198:0x019C] = orig[0x0198:0x019C]
    canon[0x0164:0x0168] = orig[0x0164:0x0168]
    canon[0x015E:0x0160] = orig[0x015E:0x0160]
    canon[0x014E:0x0150] = orig[0x014E:0x0150]

    # Append verified wrapper suffix [0x013b3000, 0x013dd000)
    canon.extend(orig[WHITE_CANON_SIZE:])

    final = bytes(canon)
    if len(final) != WHITE_ORIG_SIZE or sha256_bytes(final) != WHITE_ORIG_SHA256:
        raise SystemExit(
            f"Final white-merged.exe SHA-256 mismatch: {sha256_bytes(final)} != {WHITE_ORIG_SHA256}"
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(final)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path, help="Linked PE produced by lld-link")
    p.add_argument("output", type=Path, help="Patched PE output path")
    p.add_argument("--module", choices=("ScriptLibraryR", "white"), required=True)
    p.add_argument("--config-json", type=Path, required=True, help="dtk config.json with pe_metadata")
    p.add_argument("--orig", type=Path, default=None, help="Original white-merged.exe (required for --module white)")
    args = p.parse_args()

    if args.module == "ScriptLibraryR":
        patch_scriptlibrary(args.input, args.output, args.config_json)
    else:
        if args.orig is None:
            raise SystemExit("--orig is required for --module white")
        patch_white(args.input, args.output, args.config_json, args.orig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
