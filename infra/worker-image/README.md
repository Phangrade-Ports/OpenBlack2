# BlackWhite2_DecompResearch Linux `wibo` + VC 7.1 Worker Image (`M2`)

Builds and certifies the private x86-64 Linux Spot worker container (`c7i` / `c7a`) required by [SWARM_AND_QUALITY_PROCESS.md](../../docs/SWARM_AND_QUALITY_PROCESS.md) (`M2`).

No copyrighted Microsoft, DirectX, or game binaries are stored in this repository. Build the private image locally or in a private CI runner by staging the verified `.tar.zst` archives from the contributor bundle (`msvc7.1-3077.tar.zst`, `msvc6.0-sp5.tar.zst`, `directx9.0c-apr2005.tar.zst`, `SHA256SUMS`) into a temporary build context directory and pushing the resulting image only to a **private** registry (e.g. AWS ECR or private GHCR).

## Contents

- `Dockerfile` — Ubuntu 24.04 x86-64 image with 32-bit `wibo` built from source with `WIBO_DRIVE_E` support, `clang-20` + `lld` + `clang-format-22` (or pinned LLVM toolchain), Python 3.12, `ninja`, and private toolchain unpack + `Toolchain.stamp` generation.
- `patch_wibo_drive_e.py` — Applies the `WIBO_DRIVE_E` drive-letter mapping patch cleanly to pinned `decompals/wibo` source during image build and verifies the patched function compiles.
- `verify-m2.sh` — Runs the full `M2` certification suite inside the built image:
  1. Verifies 32-bit x86 emulation (`CONFIG_IA32_EMULATION` / live `wibo --version`).
  2. Verifies `/opt/bw2/Toolchain.stamp` hashes all 7 VC 7.1 binaries (`cl.exe`, `c1.dll`, `c1xx.dll`, `c2.dll`, `mspdb71.dll`, `MSVCR71.dll`, `MSVCP71.dll`) plus VC 6.0 SP5.
  3. Compiles literal `E:\builds\1448.0.63122\white\M2Probe.cpp` via `WIBO_DRIVE_E` (no `/FC`) and asserts `.obj` contains exact `E:\builds\1448.0.63122\white\M2Probe.cpp` with zero `/tmp/` path leakage.
  4. Compiles relative `.\LHGenLog.cpp` from `cl_dir` and asserts `.obj` contains exact `.\LHGenLog.cpp`.
  5. Runs 8 concurrent `cl 13.10.3077` compiles with per-job `/Fd<tmp>\vc71.pdb` and asserts 8/8 succeed with zero PDB lock contention.

## Build & Certify (Linux host with Docker)

```bash
mkdir -p /tmp/bw2-img-ctx/bundle
cp /path/to/BW2-Decomp/{msvc7.1-3077.tar.zst,msvc6.0-sp5.tar.zst,directx9.0c-apr2005.tar.zst,SHA256SUMS} /tmp/bw2-img-ctx/bundle/
cp infra/worker-image/* /tmp/bw2-img-ctx/

docker build -t bw2-worker:m2 /tmp/bw2-img-ctx
docker run --rm bw2-worker:m2 /opt/bw2/verify-m2.sh
rm -rf /tmp/bw2-img-ctx
```
