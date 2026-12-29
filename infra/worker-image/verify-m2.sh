#!/usr/bin/env bash
set -euo pipefail

VC71="${VC71_ROOT:-/opt/bw2/toolchain/VC71_3077}"
STAMP="${TOOLCHAIN_STAMP:-/opt/bw2/Toolchain.stamp}"
WIBO="${WIBO_BIN:-/usr/local/bin/wibo}"

echo "=== M2 Check 1: 32-bit emulation & wibo ==="
if [ -r /proc/config.gz ]; then
    zgrep -q "CONFIG_IA32_EMULATION=y" /proc/config.gz || echo "WARN: CONFIG_IA32_EMULATION not found in /proc/config.gz"
fi
"$WIBO" --version

echo "=== M2 Check 2: Toolchain.stamp (all 7 VC 7.1 binaries) ==="
test -f "$STAMP"
for bin in cl.exe c1.dll c1xx.dll c2.dll mspdb71.dll MSVCR71.dll MSVCP71.dll; do
    grep -iq "$bin" "$STAMP" || { echo "FAIL: $bin missing from $STAMP"; exit 1; }
done
sha256sum -c "$STAMP" >/dev/null
echo "Toolchain.stamp verified."

WORK="$(mktemp -d /tmp/m2-cert-XXXXXX)"
trap 'rm -rf "$WORK"' EXIT

echo "=== M2 Check 3: Literal E:\\builds\\1448.0.63122\\white\\__FILE__ via WIBO_DRIVE_E ==="
E_ROOT="$WORK/e_root"
mkdir -p "$E_ROOT/builds/1448.0.63122/white"
cat > "$E_ROOT/builds/1448.0.63122/white/M2Probe.cpp" <<'EOF'
const char* M2GetFile() { return __FILE__; }
EOF

WIBO_DRIVE_E="$E_ROOT" "$WIBO" "$VC71/bin/cl.exe" \
    /nologo /c /MT /O2 /G7 /arch:SSE /GR \
    /I"$VC71/include" /I"$VC71/PlatformSDK/Include" \
    /Fo"$WORK/m2_literal.obj" /Fd"$WORK/m2_literal.pdb" \
    'E:\builds\1448.0.63122\white\M2Probe.cpp'

python3 - "$WORK/m2_literal.obj" <<'PY'
import pathlib, sys
data = pathlib.Path(sys.argv[1]).read_bytes()
needle = b"E:\\builds\\1448.0.63122\\white\\M2Probe.cpp\x00"
assert needle in data, f"Exact __FILE__ not found in {sys.argv[1]}"
assert b"/tmp/" not in data, "Temp path leaked into compiled object"
print("Literal E:\\ __FILE__ verified:", needle[:-1].decode())
PY

echo "=== M2 Check 4: Relative .\\LHGenLog.cpp via cl_dir ==="
REL_DIR="$WORK/rel_dir"
mkdir -p "$REL_DIR"
cat > "$REL_DIR/LHGenLog.cpp" <<'EOF'
const char* M2GetRelFile() { return __FILE__; }
EOF

(
    cd "$REL_DIR"
    "$WIBO" "$VC71/bin/cl.exe" \
        /nologo /c /MT /O2 /G7 /arch:SSE /GR \
        /I"$VC71/include" /I"$VC71/PlatformSDK/Include" \
        /Fo"$WORK/m2_rel.obj" /Fd"$WORK/m2_rel.pdb" \
        '.\LHGenLog.cpp'
)

python3 - "$WORK/m2_rel.obj" <<'PY'
import pathlib, sys
data = pathlib.Path(sys.argv[1]).read_bytes()
needle = b".\\LHGenLog.cpp\x00"
assert needle in data, f"Exact relative __FILE__ not found in {sys.argv[1]}"
print("Relative .\\ __FILE__ verified:", needle[:-1].decode())
PY

echo "=== M2 Check 5: 8 concurrent VC 7.1 compiles with isolated /Fd ==="
PIDS=()
for i in 1 2 3 4 5 6 7 8; do
    JDIR="$WORK/par_$i"
    mkdir -p "$JDIR/e_root/builds/1448.0.63122/white"
    printf 'int par_fn_%d(int x) { return x + %d; }\n' "$i" "$i" > "$JDIR/e_root/builds/1448.0.63122/white/Par$i.cpp"
    (
        WIBO_DRIVE_E="$JDIR/e_root" "$WIBO" "$VC71/bin/cl.exe" \
            /nologo /c /MT /O2 /G7 /arch:SSE /GR \
            /I"$VC71/include" /I"$VC71/PlatformSDK/Include" \
            /Fo"$JDIR/par.obj" /Fd"$JDIR/vc71.pdb" \
            "E:\\builds\\1448.0.63122\\white\\Par$i.cpp"
    ) &
    PIDS+=($!)
done

for pid in "${PIDS[@]}"; do
    wait "$pid"
done
echo "8/8 concurrent VC 7.1 compiles succeeded with zero PDB contention."
echo "=== M2 CERTIFICATION PASSED ==="
