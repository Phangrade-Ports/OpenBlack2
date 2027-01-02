# BlackWhite2_DecompResearch

A matching decompilation of **Black & White 2** (Lionhead Studios, 2005) targeting Windows v1.2 (build `1448`, `BW2W120`), with Mac Intel v1.0.1 (`BW2M101`) used as the primary symbol oracle. Battle of the Gods (`BW2WBG`) may follow later.

## Targets

| Module | Binary | Base | Target SHA-256 | Status |
|---|---|---|---|---|
| `ScriptLibraryR` | `ScriptLibraryR.dll` | `0x10000000` | `f9670f04b8d4cf435cf71397927a17fa6dba0351a2596fdeb8723453600e84b3` | Gate 1 pilot bringup |
| `white` | `white-merged.exe` | `0x00400000` | `960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821` | Gate 2 bringup |

## Toolchain Requirements (Not Included)

Place copyrighted game binaries and SDK/compiler files in gitignored local directories before configuring:

- `orig/BW2W120/ScriptLibraryR.dll` and `orig/BW2W120/white-merged.exe`
- **Primary compiler:** Microsoft Visual C++ .NET 2003 RTM (`cl.exe` `13.10.3077`, `link.exe` `7.10.3077`, Platform SDK build 3668)
- **Graphics SDK:** DirectX 9.0c SDK (April 2005)
- **VC 6.0 SP5 island compiler:** MSVC 6.0 SP5 (for `TbIME` and `libjpeg 6b`); `configure.py` takes it from `--vc6` or `VC6_ROOT`
- **Build tools:** `dtk` (`v0.0.39+`, `dtk coff split` / `dtk coff fold`), `lld-link` (`openblack` fork), `objdiff-cli`, `ninja`, `clang-format` 22, Python 3.10+

## Repository Layout

- `AGENTS.md` — Engineering standards, clean-room firewall, VC 7.1 rules, and PR checklist.
- [Swarm and quality process](docs/SWARM_AND_QUALITY_PROCESS.md) — AWS execution waves, promotion criteria and review gates.
- `config/BW2W120/` — Module configs (`config.yml`, `splits.txt`, `symbols.txt`, `build.sha1`).
- `docs/` — Clean-room architectural specs, Wave 3–4 readiness reports, and retail v1.2 OEP verification.
- `src/` / `include/` — Reconstructed C++ source and headers (plus unmodified open-source libraries: `src/zlib/`, `src/jpeg/`, `src/ogg/`).
- `tools/` — Build, splitting, relabeling, folding, diffing, and verification scripts.

## Setup

With the prerequisite bundle (`BW2-Decomp` folder or `.zip` from Google Drive):

```bash
python tools/setup_from_bundle.py "<path-to-BW2-Decomp-or-zip>"
ninja
```

`setup_from_bundle.py` verifies `SHA256SUMS`, unpacks `orig/BW2W120/`, `build/compilers/`, `build/tools/`, and `.work/reference/`, configures git's `dtk-symbols` merge driver, generates `build.ninja`, and verifies `ScriptLibraryR.dll`. Run `ninja` to also build and verify `white-merged.exe`.

Manual setup (if binaries/tools are already placed locally):

```bash
python tools/setup-merge-drivers.py
python configure.py
ninja
```

## Microsoft Libraries

The VC 7.1 CRT (`libcmt.lib`, `libcpmt.lib`) is used in two ways. Both read the libraries from the toolchain (`--vc71` or `VC71_ROOT`) and write only to the gitignored `build/`. [docs/library_objects.md](docs/library_objects.md) has the details.

- **Signatures** (`x86_signatures:` in `config.yml`): `tools/gen_x86_signatures.py` makes dtk's function signatures, so a split names CRT functions by itself. It also compiles the open-source libraries (zlib, libjpeg, TbIME, libogg, libvorbis, qhull) for theirs, where their sources and VC 6.0 are at hand. Signatures hold the library's code bytes, so they are never committed.
- **Library objects** (`lib_objects.json`): the listed members are extracted from the `.lib` and linked in place of the split code. `tools/place-lib-objects.py` finds them.

## Related Project

This repository follows the decompilation methodology and tooling architecture of [openblack/bw1-decomp](https://github.com/openblack/bw1-decomp).
## Legal

This repository contains no game files, proprietary SDKs, or copyrighted compilers. Black & White 2 belongs to its respective owners, and this project is not affiliated with or endorsed by them.
