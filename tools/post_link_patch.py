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
# Key bytes on disk: c1 3f de ce -> little-endian u32 0xCEDE3FC1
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

SCRIPTLIB_SHA256 = "f9670f04b8d4cf435cf71397927a17fa6dba0351a2596fdeb8723453600e84b3"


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

    # Shift NT headers + section headers forward within SizeOfHeaders
    nt_and_secs = bytes(raw[old_lfanew:soh - delta])
    raw[new_lfanew:soh] = nt_and_secs
    raw[LLDLINK_STUB_SIZE:new_lfanew] = rich

    # Restore MSVC DOS stub header fields directly in IMAGE_DOS_HEADER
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


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path, help="Linked PE produced by lld-link")
    p.add_argument("output", type=Path, help="Patched PE output path")
    p.add_argument("--module", choices=("ScriptLibraryR",), required=True)
    p.add_argument("--config-json", type=Path, required=True, help="dtk config.json with pe_metadata")
    args = p.parse_args()

    if args.module == "ScriptLibraryR":
        patch_scriptlibrary(args.input, args.output, args.config_json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
