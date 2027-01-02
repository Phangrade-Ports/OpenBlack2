#!/usr/bin/env python3
"""Bootstrap a fresh BlackWhite2_DecompResearch clone from the BW2-Decomp prerequisite bundle.

Accepts either:
  - A directory containing the `.tar.zst` archives and `SHA256SUMS` (e.g. `J:\\My Drive\\BW2-Decomp`), or
  - A `.zip` archive downloaded from Google Drive containing those files.

Usage:
    python tools/setup_from_bundle.py <path-to-folder-or-zip>
    python tools/setup_from_bundle.py <path> --all-versions
    python tools/setup_from_bundle.py <path> --verify-only
"""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_ARCHIVES = [
    "BW2W120.tar.zst",
    "msvc7.1-3077.tar.zst",
    "msvc6.0-sp5.tar.zst",
    "directx9.0c-apr2005.tar.zst",
    "tools-win64.tar.zst",
    "dp-x86-interp-win64.tar.zst",
    "wave3-wave4-tables.tar.zst",
    "third-party-sources.tar.zst",
]

EXTRA_VERSION_ARCHIVES = [
    "BW2M101.tar.zst",
    "BW2M100.tar.zst",
    "BW2MBG.tar.zst",
    "BW2WDEMO.tar.zst",
    "BW2WPROTO.tar.zst",
    "BW2WBG.tar.zst",
    "BW2W100.tar.zst",
    "BW2W110.tar.zst",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def verify_sha256sums(bundle_dir: Path, required: list[str]) -> None:
    sums_path = bundle_dir / "SHA256SUMS"
    if not sums_path.is_file():
        raise SystemExit(f"Missing SHA256SUMS in {bundle_dir}")

    expected = {}
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2:
            expected[parts[1].lstrip("*")] = parts[0].lower()

    for name in required:
        p = bundle_dir / name
        if not p.is_file():
            raise SystemExit(f"Missing required archive: {p}")
        if name not in expected:
            raise SystemExit(f"{name} missing from SHA256SUMS")
        actual = sha256_file(p)
        if actual != expected[name]:
            raise SystemExit(f"SHA-256 mismatch for {name}:\n  expected: {expected[name]}\n  actual  : {actual}")
        print(f"OK {name}")


def tar_executable() -> str:
    """Prefer Windows System32 tar.exe (has zstd) over Git's usr/bin/tar.exe."""
    if os.name == "nt":
        system_tar = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tar.exe"
        if system_tar.is_file():
            return str(system_tar)
    return "tar"


def extract_zst(archive: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    subprocess.check_call([tar_executable(), "--zstd", "-xf", str(archive), "-C", str(dest)])


def resolve_bundle_dir(bundle_path: Path, tmp_ctx: tempfile.TemporaryDirectory | None) -> Path:
    if bundle_path.is_dir():
        if (bundle_path / "SHA256SUMS").is_file():
            return bundle_path
        # Google Drive zips often wrap contents in a single subfolder
        subs = [p for p in bundle_path.iterdir() if p.is_dir() and (p / "SHA256SUMS").is_file()]
        if len(subs) == 1:
            return subs[0]
        raise SystemExit(f"Could not find SHA256SUMS inside {bundle_path}")

    if bundle_path.is_file() and bundle_path.suffix.lower() == ".zip":
        assert tmp_ctx is not None
        extract_dir = Path(tmp_ctx.name)
        print(f"Extracting zip {bundle_path.name}...")
        with zipfile.ZipFile(bundle_path, "r") as zf:
            zf.extractall(extract_dir)
        return resolve_bundle_dir(extract_dir, None)

    raise SystemExit(f"Bundle path must be a directory or .zip file: {bundle_path}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bundle", type=Path, help="Path to BW2-Decomp folder or Google Drive .zip")
    p.add_argument("--all-versions", action="store_true", help="Also unpack Mac & comparison Windows versions into orig/")
    p.add_argument("--verify-only", action="store_true", help="Only verify SHA256SUMS without extracting")
    p.add_argument("--no-build", action="store_true", help="Skip configure.py and ninja smoke build")
    args = p.parse_args()

    tmp_ctx = tempfile.TemporaryDirectory(prefix="bw2_bundle_") if args.bundle.is_file() else None
    try:
        bundle_dir = resolve_bundle_dir(args.bundle, tmp_ctx)
        wanted = list(REQUIRED_ARCHIVES) + (EXTRA_VERSION_ARCHIVES if args.all_versions else [])
        verify_sha256sums(bundle_dir, wanted)

        if args.verify_only:
            print("Verification complete.")
            return 0

        print("Unpacking orig/BW2W120/...")
        extract_zst(bundle_dir / "BW2W120.tar.zst", ROOT / "orig")
        white_dec = ROOT / "orig" / "BW2W120" / "white-decrypted.exe"
        white_mrg = ROOT / "orig" / "BW2W120" / "white-merged.exe"
        if white_dec.is_file() and not white_mrg.is_file():
            shutil.copy2(white_dec, white_mrg)

        if args.all_versions:
            for name in EXTRA_VERSION_ARCHIVES:
                print(f"Unpacking orig/{name}...")
                extract_zst(bundle_dir / name, ROOT / "orig")

        print("Unpacking compilers and DirectX SDK into build/compilers/...")
        extract_zst(bundle_dir / "msvc7.1-3077.tar.zst", ROOT / "build" / "compilers")
        extract_zst(bundle_dir / "directx9.0c-apr2005.tar.zst", ROOT / "build" / "compilers")
        extract_zst(bundle_dir / "msvc6.0-sp5.tar.zst", ROOT / "build" / "compilers" / "msvc6.0-sp5")

        print("Unpacking third-party sources into build/third-party-sources/...")
        extract_zst(bundle_dir / "third-party-sources.tar.zst", ROOT / "build")

        if sys.platform == "win32":
            print("Unpacking Windows build tools and Mode C x86 oracle into build/tools/...")
            extract_zst(bundle_dir / "tools-win64.tar.zst", ROOT / "build" / "tools")
            extract_zst(bundle_dir / "dp-x86-interp-win64.tar.zst", ROOT / "build" / "tools")

        print("Unpacking clean-room Wave 3 & Wave 4 reference tables into .work/reference/...")
        extract_zst(bundle_dir / "wave3-wave4-tables.tar.zst", ROOT / ".work" / "reference")

        print("Configuring git merge driver (dtk-symbols)...")
        subprocess.check_call([sys.executable, str(ROOT / "tools" / "setup-merge-drivers.py")], cwd=ROOT)

        if not args.no_build:
            print("Configuring build.ninja and running ScriptLibraryR smoke build...")
            subprocess.check_call([sys.executable, str(ROOT / "configure.py")], cwd=ROOT)
            subprocess.check_call(["ninja", "ScriptLibraryR"], cwd=ROOT)
            print("Setup complete. Run `ninja` to also build and verify white-merged.exe.")
        else:
            print("Extraction complete (--no-build). Run `python configure.py && ninja` when ready.")
        return 0
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()


if __name__ == "__main__":
    sys.exit(main())
