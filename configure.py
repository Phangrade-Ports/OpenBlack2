#!/usr/bin/env python3
"""Generate build.ninja for OpenBlack2 (BW2W120).

Modules:
  - ScriptLibraryR (Gate 1): splits orig/BW2W120/ScriptLibraryR.dll, compiles and
    folds Matching units (12 verbatim zlib 1.1.3 TUs) with cl 13.10.3077, links with
    lld-link, normalizes PE container metadata, and verifies SHA-1.
  - white (Gate 2): canonicalizes orig/BW2W120/white-merged.exe via pre_dtk_patch.py,
    splits with dtk coff split, links with lld-link, normalizes PE container metadata
    and reverses the 26 SafeDisc wrapper metadata edits + suffix, and verifies SHA-1.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import ninja_syntax  # noqa: E402

DEFAULT_VERSION = "BW2W120"
EXE = ".exe" if sys.platform == "win32" else ""

SCRIPTLIB_ZLIB_UNITS = [
    "zlib/uncompr.c",
    "zlib/compress.c",
    "zlib/inflate.c",
    "zlib/deflate.c",
    "zlib/infblock.c",
    "zlib/adler32.c",
    "zlib/zutil.c",
    "zlib/trees.c",
    "zlib/infcodes.c",
    "zlib/inftrees.c",
    "zlib/infutil.c",
    "zlib/inffast.c",
]


def find_tool(explicit: str | None, name: str, fallbacks: list[Path]) -> Path:
    if explicit:
        return Path(explicit)
    for p in fallbacks:
        if p.is_file():
            return p
    found = shutil.which(name)
    if found:
        return Path(found)
    return fallbacks[0]


def find_vc71_root(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit)
    for p in [
        ROOT / "build" / "compilers" / "msvc7.1-3077",
        Path(r"D:\BW2\Toolchain\VC71_3077"),
    ]:
        if (p / "bin" / f"cl{EXE}").is_file():
            return p
    return ROOT / "build" / "compilers" / "msvc7.1-3077"


def run_cl(vc71_root: Path, cflags: list[str], src: Path, out: Path) -> None:
    vc_bin = vc71_root / "bin"
    env = os.environ.copy()
    env["INCLUDE"] = f"{vc71_root / 'include'};{vc71_root / 'PlatformSDK' / 'Include'}"
    env["PATH"] = f"{vc_bin};{env.get('PATH', '')}"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(vc_bin / f"cl{EXE}"), *cflags, f"/Fo{out}", str(src)]
    subprocess.check_call(cmd, env=env, cwd=ROOT)


def run_fold(dtk: Path, unit: str, config_json_path: Path, config_yml: Path, compiled: Path, folded: Path) -> None:
    cfg = json.loads(config_json_path.read_text(encoding="utf-8"))
    split_obj = next(u["object"] for u in cfg["units"] if u["name"] == unit)
    folded.parent.mkdir(parents=True, exist_ok=True)
    subprocess.check_call(
        [
            str(dtk),
            "coff",
            "fold",
            "--unit",
            unit,
            "--needs",
            split_obj,
            "-o",
            str(folded),
            str(compiled),
            str(config_yml),
        ],
        cwd=ROOT,
    )


def verify_sha1(file_path: Path, sha1_file: Path, stamp_path: Path) -> None:
    expected = None
    for line in sha1_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        expected = line.split()[0].lower()
        break
    if not expected:
        raise SystemExit(f"No SHA-1 found in {sha1_file}")
    actual = hashlib.sha1(file_path.read_bytes()).hexdigest().lower()
    if actual != expected:
        raise SystemExit(f"SHA-1 mismatch for {file_path}:\n  expected: {expected}\n  actual  : {actual}")
    stamp_path.parent.mkdir(parents=True, exist_ok=True)
    stamp_path.write_text(f"OK {actual}\n", encoding="utf-8")
    print(f"OK {file_path} ({actual})")


def write_link_rsp(config_json_path: Path, rsp_out: Path, replacements: list[str]) -> None:
    cfg = json.loads(config_json_path.read_text(encoding="utf-8"))
    rep_map = {}
    for item in replacements:
        unit, obj = item.split("=", 1)
        rep_map[unit] = obj
    objs = [rep_map.get(u["name"], u["object"]) for u in cfg["units"]]
    rsp_out.parent.mkdir(parents=True, exist_ok=True)
    rsp_out.write_text("\n".join(objs) + "\n", encoding="utf-8")


def generate_ninja(args) -> None:
    dtk = find_tool(
        args.dtk,
        f"dtk{EXE}",
        [
            ROOT / "build" / "tools" / f"dtk{EXE}",
            Path(r"D:\bw1-decomp\build\tools") / f"dtk{EXE}",
        ],
    )
    lld_link = find_tool(
        args.lld_link,
        f"lld-link{EXE}",
        [
            ROOT / "build" / "tools" / "llvm" / "bin" / f"lld-link{EXE}",
            Path(r"D:\bw1-decomp\build\tools\llvm\bin") / f"lld-link{EXE}",
        ],
    )
    vc71 = find_vc71_root(args.vc71)

    version = args.version
    py = sys.executable

    # ScriptLibraryR paths
    sl_cfg = f"config/{version}/ScriptLibraryR/config.yml"
    sl_syms = f"config/{version}/ScriptLibraryR/symbols.txt"
    sl_splits = f"config/{version}/ScriptLibraryR/splits.txt"
    sl_sha1 = f"config/{version}/ScriptLibraryR/build.sha1"
    sl_orig = f"orig/{version}/ScriptLibraryR.dll"
    sl_dir = f"build/{version}/ScriptLibraryR"
    sl_json = f"{sl_dir}/config.json"
    sl_args = f"{sl_dir}/args.rsp"
    sl_rsp = f"{sl_dir}/link.rsp"
    sl_linked = f"{sl_dir}/ScriptLibraryR-linked.dll"
    sl_out = f"{sl_dir}/ScriptLibraryR.dll"
    sl_ok = f"{sl_dir}/ok"

    # white paths
    w_cfg = f"config/{version}/config.yml"
    w_syms = f"config/{version}/symbols.txt"
    w_splits = f"config/{version}/splits.txt"
    w_sha1 = f"config/{version}/build.sha1"
    w_orig = f"orig/{version}/white-merged.exe"
    w_pre = f"build/{version}/white-preprocessed.exe"
    w_dir = f"build/{version}/white"
    w_json = f"{w_dir}/config.json"
    w_args = f"{w_dir}/args.rsp"
    w_rsp = f"{w_dir}/link.rsp"
    w_linked = f"{w_dir}/white-linked.exe"
    w_out = f"{w_dir}/white-merged.exe"
    w_ok = f"{w_dir}/ok"

    with (ROOT / "build.ninja").open("w", encoding="utf-8", newline="\n") as f:
        n = ninja_syntax.Writer(f)
        n.comment("Generated by configure.py — do not edit by hand")
        n.variable("ninja_required_version", "1.7")
        n.variable("python", py)
        n.variable("dtk", str(dtk))
        n.variable("lld_link", str(lld_link))
        n.variable("vc71", str(vc71))
        n.newline()

        n.rule(
            name="pre_dtk_patch",
            command="$python tools/pre_dtk_patch.py $in $out --module $module",
            description="PREPATCH $out",
        )
        n.rule(
            name="dtk_split",
            command="$dtk coff split $in $out_dir",
            description="SPLIT $in",
        )
        n.rule(
            name="cl_vc71",
            command='$python configure.py --run-cl "$vc71" "$in" "$out" -- $cflags',
            description="CL $in",
        )
        n.rule(
            name="dtk_fold",
            command='$python configure.py --run-fold "$dtk" "$unit" "$config_json" "$config_yml" "$in" "$out"',
            description="FOLD $unit",
        )
        n.rule(
            name="link_rsp",
            command="$python configure.py --write-link-rsp $in $out $replacements",
            description="RSP $out",
        )
        n.rule(
            name="lld_link",
            command="$lld_link @$args_rsp /OPT:NOLLDTAILMERGE /OUT:$out @$in",
            description="LINK $out",
        )
        n.rule(
            name="post_link_patch",
            command="$python tools/post_link_patch.py $in $out --module $module --config-json $config_json $extra_args",
            description="PATCH $out",
        )
        n.rule(
            name="check_sha1",
            command="$python configure.py --verify-sha1 $in $sha1_file $out",
            description="VERIFY $in",
        )
        n.newline()

        # --- ScriptLibraryR.dll ---
        n.build(
            outputs=[sl_json, sl_args],
            rule="dtk_split",
            inputs=[sl_cfg],
            implicit=[sl_orig, sl_syms, sl_splits],
            variables={"out_dir": sl_dir},
        )
        sl_folded_objs = []
        sl_replacements = []
        for unit in SCRIPTLIB_ZLIB_UNITS:
            src_rel = f"src/{unit}"
            stem = Path(unit).stem
            compiled = f"{sl_dir}/src/zlib/{stem}.o"
            folded = f"{sl_dir}/src/zlib/{stem}.fold.o"
            n.build(
                outputs=[compiled],
                rule="cl_vc71",
                inputs=[src_rel],
                variables={"cflags": "/nologo /c /MT /O2 /G7 /GS"},
            )
            n.build(
                outputs=[folded],
                rule="dtk_fold",
                inputs=[compiled],
                implicit=[sl_json, sl_cfg, sl_syms, sl_splits],
                variables={"unit": unit, "config_json": sl_json, "config_yml": sl_cfg},
            )
            sl_folded_objs.append(folded)
            sl_replacements.append(f"{unit}={folded}")

        n.build(
            outputs=[sl_rsp],
            rule="link_rsp",
            inputs=[sl_json],
            variables={"replacements": " ".join(sl_replacements)},
        )
        n.build(
            outputs=[sl_linked],
            rule="lld_link",
            inputs=[sl_rsp],
            implicit=[sl_args, *sl_folded_objs],
            variables={"args_rsp": sl_args},
        )
        n.build(
            outputs=[sl_out],
            rule="post_link_patch",
            inputs=[sl_linked],
            implicit=[sl_json, "tools/post_link_patch.py"],
            variables={"module": "ScriptLibraryR", "config_json": sl_json, "extra_args": ""},
        )
        n.build(
            outputs=[sl_ok],
            rule="check_sha1",
            inputs=[sl_out],
            implicit=[sl_sha1],
            variables={"sha1_file": sl_sha1},
        )
        n.build(outputs=["ScriptLibraryR"], rule="phony", inputs=[sl_ok])
        n.newline()

        # --- white-merged.exe ---
        n.build(
            outputs=[w_pre],
            rule="pre_dtk_patch",
            inputs=[w_orig],
            implicit=["tools/pre_dtk_patch.py"],
            variables={"module": "white"},
        )
        n.build(
            outputs=[w_json, w_args],
            rule="dtk_split",
            inputs=[w_cfg],
            implicit=[w_pre, w_syms, w_splits],
            variables={"out_dir": w_dir},
        )
        n.build(
            outputs=[w_rsp],
            rule="link_rsp",
            inputs=[w_json],
            variables={"replacements": ""},
        )
        n.build(
            outputs=[w_linked],
            rule="lld_link",
            inputs=[w_rsp],
            implicit=[w_args],
            variables={"args_rsp": w_args},
        )
        n.build(
            outputs=[w_out],
            rule="post_link_patch",
            inputs=[w_linked],
            implicit=[w_json, w_orig, "tools/post_link_patch.py"],
            variables={"module": "white", "config_json": w_json, "extra_args": f"--orig {w_orig}"},
        )
        n.build(
            outputs=[w_ok],
            rule="check_sha1",
            inputs=[w_out],
            implicit=[w_sha1],
            variables={"sha1_file": w_sha1},
        )
        n.build(outputs=["white"], rule="phony", inputs=[w_ok])
        n.newline()

        defaults = []
        if args.module in ("all", "ScriptLibraryR"):
            defaults.append(sl_ok)
        if args.module in ("all", "white"):
            defaults.append(w_ok)
        n.default(defaults)

    print(f"Wrote build.ninja (version={version}, module={args.module}, dtk={dtk}, lld-link={lld_link}, vc71={vc71})")


def main() -> int:
    if "--run-cl" in sys.argv:
        idx = sys.argv.index("--run-cl")
        vc71_root = Path(sys.argv[idx + 1])
        src = Path(sys.argv[idx + 2])
        out = Path(sys.argv[idx + 3])
        sep = sys.argv.index("--")
        cflags = sys.argv[sep + 1 :]
        run_cl(vc71_root, cflags, src, out)
        return 0

    if "--run-fold" in sys.argv:
        idx = sys.argv.index("--run-fold")
        run_fold(
            Path(sys.argv[idx + 1]),
            sys.argv[idx + 2],
            Path(sys.argv[idx + 3]),
            Path(sys.argv[idx + 4]),
            Path(sys.argv[idx + 5]),
            Path(sys.argv[idx + 6]),
        )
        return 0

    if "--write-link-rsp" in sys.argv:
        idx = sys.argv.index("--write-link-rsp")
        write_link_rsp(Path(sys.argv[idx + 1]), Path(sys.argv[idx + 2]), sys.argv[idx + 3 :])
        return 0

    if "--verify-sha1" in sys.argv:
        idx = sys.argv.index("--verify-sha1")
        verify_sha1(Path(sys.argv[idx + 1]), Path(sys.argv[idx + 2]), Path(sys.argv[idx + 3]))
        return 0

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("-v", "--version", default=DEFAULT_VERSION)
    p.add_argument("-m", "--module", choices=("all", "ScriptLibraryR", "white"), default="all")
    p.add_argument("--dtk", default=None, help="Path to dtk executable")
    p.add_argument("--lld-link", default=None, help="Path to lld-link executable")
    p.add_argument("--vc71", default=None, help="Path to MSVC 7.1 (13.10.3077) root")
    args = p.parse_args()
    generate_ninja(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
