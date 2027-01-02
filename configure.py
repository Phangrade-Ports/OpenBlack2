#!/usr/bin/env python3
"""Generate build.ninja for BlackWhite2_DecompResearch (BW2W120).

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
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import lib_objects  # noqa: E402
import ninja_syntax  # noqa: E402
import oss_libraries  # noqa: E402
import strip_dead_comdats  # noqa: E402

DEFAULT_VERSION = "BW2W120"
EXE = ".exe" if sys.platform == "win32" else ""

SCRIPTLIB_MATCHING_UNITS = [
    "ScriptLibrary/ScriptLibraryExports.cpp",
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

WHITE_MATCHING_UNITS = [
    "ogg/src/framing.c",
    "ogg/src/bitwise.c",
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
    "jpeg/jdapimin.c",
    "jpeg/jdapistd.c",
    "jpeg/jdatasrc.c",
    "jpeg/jerror.c",
    "jpeg/jdinput.c",
    "jpeg/jdmarker.c",
    "jpeg/jmemmgr.c",
    "jpeg/jcomapi.c",
    "jpeg/jdmaster.c",
    "jpeg/jutils.c",
    "jpeg/jmemnobs.c",
    "jpeg/jdmainct.c",
    "jpeg/jdcoefct.c",
    "jpeg/jdhuff.c",
    "jpeg/jdphuff.c",
    "jpeg/jddctmgr.c",
    "jpeg/jdpostct.c",
    "jpeg/jdsample.c",
    "jpeg/jdcolor.c",
    "jpeg/jdmerge.c",
    "jpeg/jquant2.c",
    "jpeg/jquant1.c",
    "jpeg/jidctint.c",
    "jpeg/jidctfst.c",
    "jpeg/jidctflt.c",
    "jpeg/jidctred.c",
]

# Static functions /OPT:ICF folded onto an identical function of another unit. symbols.txt names that copy
# after them too, as an alias.
WHITE_STATIC_FOLDS = {
    "jpeg/jdcoefct.c": ["_dummy_consume_data"],
    "jpeg/jdcolor.c": ["_start_pass_dcolor"],
    "jpeg/jquant1.c": ["_finish_pass_1_quant"],
    "jpeg/jquant2.c": ["_finish_pass2"],
}

# Open-source units by directory: the recipe of tools/oss_libraries.py that gives their compiler and flags.
UNIT_LIBRARIES = {"zlib": "zlib-1.1.3", "ogg": "libogg-1.1", "jpeg": "libjpeg-6b"}
OSS_RECIPES = {library.id: library for library in oss_libraries.OSS_LIBRARIES}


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
    override = explicit or os.environ.get("VC71_ROOT")
    if override:
        return Path(override).resolve()
    for p in [
        ROOT / "build" / "compilers" / "msvc7.1-3077",
        ROOT / "build" / "compilers" / "vc71",
        ROOT / "build" / "compilers" / "VC71_3077",
        Path(r"D:\BW2\Toolchain\VC71_3077"),
    ]:
        if (p / "bin/cl.exe").is_file():
            return p
    return ROOT / "build" / "compilers" / "msvc7.1-3077"


def find_vc6_root(explicit: str | None) -> Path:
    override = explicit or os.environ.get("VC6_ROOT")
    if override:
        return Path(override).resolve()
    return oss_libraries.first_with("cl.exe", oss_libraries.VC6_ROOTS) or oss_libraries.VC6_ROOTS[0]


def unit_compiler(unit, module, include):
    """(Ninja rule, flags, implicit inputs) that compile a unit."""
    library = UNIT_LIBRARIES.get(unit.split("/")[0])
    if library:
        recipe = OSS_RECIPES[library]
        flags = " ".join(["/nologo /c", *recipe.flags])
        if library == "libogg-1.1":
            flags += " /Isrc/ogg/include"
        if library == "libjpeg-6b":
            return "cl6", f"{flags} /I{include}", [f"{include}/jconfig.h"]
        return "cl", flags, []
    flags = "/nologo /c /MT /O2 /G7"
    flags += " /arch:SSE /GR" if module == "white" else " /GS"
    if not unit.endswith(".cpp"):
        return "cl", flags, []
    flags += " /Iinclude /Isrc"
    if module == "ScriptLibraryR":
        flags += " /EHsc /GR-"
    return "cl_label", flags, []


def compile_units(n, project, module, directory, splits, matching, static_folds):
    """Only explicit Matching units enter the fold/link chain. Split C++ is comparison-only."""
    config = ROOT / directory / "config.json"
    cfg = Path(splits).with_name("config.yml").as_posix()
    symbols = Path(splits).with_name("symbols.txt").as_posix()
    targets = {}
    if config.is_file():
        targets = {u["name"]: u["object"] for u in json.loads(config.read_text(encoding="utf-8"))["units"]}
    cpp = re.findall(r"^(\S.*\.cpp):$", (ROOT / splits).read_text(encoding="utf-8"), re.M)
    # The original link dropped unused functions of white's library units; ScriptLibraryR's are complete.
    options = ["--strip-dead"] if module == "white" else []
    folded, replacements = [], []
    for unit in dict.fromkeys([*matching, *cpp]):
        src = f"src/{unit}"
        if unit not in matching and not (ROOT / src).is_file():
            continue
        stem = Path(unit).with_suffix("").as_posix()
        obj = f"{directory}/src/{stem}.o"
        target = targets.get(unit, f"{directory}/obj/{stem}.o")
        rule, flags, implicit = unit_compiler(unit, module, Path(directory).with_name("include").as_posix())
        label_inputs = [f"{directory}/config.json", "tools/label-objects.py", "tools/relabel-initializers.py",
                        "tools/funclets.py", "tools/ehtables.py", "tools/decomp_binary.py"]
        n.build(
            obj, rule, src,
            implicit=label_inputs if rule == "cl_label" else implicit or None,
            variables={"cflags": flags, "target": target},
        )
        project.append({
            "name": f"{module}/{stem}", "target_path": target, "base_path": obj,
            "metadata": {"source_path": src, "complete": unit in matching},
        })
        if unit in matching:
            fold = f"{directory}/src/{stem}.fold.o"
            n.build(
                fold, "dtk_fold", obj,
                implicit=[f"{directory}/config.json", cfg, splits, symbols, "tools/strip_dead_comdats.py"],
                variables={"unit": unit, "config_json": f"{directory}/config.json", "config_yml": cfg,
                           "options": " ".join(options + static_folds.get(unit, []))},
            )
            folded.append(fold)
            replacements.append(f"{unit}={fold}")
    return folded, replacements


def run_fold(dtk: Path, unit: str, config_json_path: Path, config_yml: Path, compiled: Path, folded: Path,
             options: list[str]) -> None:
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
            *(arg for name in options if name != "--strip-dead" for arg in ("--fold-static", name)),
            "--needs",
            split_obj,
            "-o",
            str(folded),
            str(compiled),
            str(config_yml),
        ],
        cwd=ROOT,
    )
    if unit.startswith("lib/"):
        lib_objects.unalign_empty_sections(folded)
    if "--strip-dead" in options:
        strip_dead_comdats.strip(folded, ROOT / split_obj)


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
    vc6 = find_vc6_root(args.vc6)

    objdiff = find_tool(os.environ.get("OBJDIFF_CLI"), f"objdiff-cli{EXE}",
                        [ROOT / "build/tools" / f"objdiff-cli{EXE}", dtk.with_name(f"objdiff-cli{EXE}")])
    llvm_ar = lld_link.with_name(f"llvm-ar{EXE}")
    project = []
    version = args.version
    py = sys.executable

    # ScriptLibraryR paths
    sl_cfg = f"config/{version}/ScriptLibraryR/config.yml"
    sl_syms = f"config/{version}/ScriptLibraryR/symbols.txt"
    sl_splits = f"config/{version}/ScriptLibraryR/splits.txt"
    sl_sha1 = f"config/{version}/ScriptLibraryR/build.sha1"
    sl_orig = f"orig/{version}/ScriptLibraryR.dll"
    sl_dir = f"build/{version}/ScriptLibraryR"
    sl_libs = f"config/{version}/ScriptLibraryR/lib_objects.json"
    sl_split_cfg = f"{sl_dir}/config.yml"
    sl_json = f"{sl_dir}/config.json"
    sl_args = f"{sl_dir}/args.rsp"
    sl_rsp = f"{sl_dir}/link.rsp"
    sl_lib = f"{sl_dir}/link.a"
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
    w_libs = f"config/{version}/lib_objects.json"
    w_split_cfg = f"{w_dir}/config.yml"
    w_json = f"{w_dir}/config.json"
    w_args = f"{w_dir}/args.rsp"
    w_rsp = f"{w_dir}/link.rsp"
    w_lib = f"{w_dir}/link.a"
    w_linked = f"{w_dir}/white-linked.exe"
    w_out = f"{w_dir}/white-merged.exe"
    w_ok = f"{w_dir}/ok"

    sl_objects = lib_objects.read_objects(ROOT / sl_libs)
    w_objects = lib_objects.read_objects(ROOT / w_libs)
    signatures = "build/signatures/x86/manifest.json"  # the directory both config.yml files name

    with (ROOT / "build.ninja").open("w", encoding="utf-8", newline="\n") as f:
        n = ninja_syntax.Writer(f)
        n.comment("Generated by configure.py — do not edit by hand")
        n.variable("ninja_required_version", "1.7")
        n.variable("python", py)
        n.variable("dtk", str(dtk))
        n.variable("lld_link", str(lld_link))
        n.variable("llvm_ar", str(llvm_ar))
        n.variable("vc71", str(vc71))
        n.variable("vc6", str(vc6))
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
            restat=True,
        )
        n.rule(
            name="x86_signatures",
            command='$python tools/gen_x86_signatures.py --vc71 "$vc71" --dtk "$dtk" -o build/signatures/x86',
            description="SIGNATURES $out",
        )
        lib_objects.add_rules(n, llvm_ar, os.name == "nt")
        # Keep the compiler invocation visible to Ninja compdb and both replay tools.
        cl = ('"$vc71/bin/cl.exe" /X /I"$vc71/include" /I"$vc71/PlatformSDK/Include" '
              '$cflags /Fo$out /Fd$out.pdb $in')
        cl6 = '"$vc6/cl.exe" /X /I"$vc6/include" $cflags /Fo$out /Fd$out.pdb $in'
        if os.name != "nt":
            cl, cl6 = "wibo " + cl, "wibo " + cl6
        n.rule("cl", cl, description="CL $in")
        n.rule("cl6", cl6, description="CL6 $in")
        chain = "cmd /c cd /d . && " if os.name == "nt" else ""
        n.rule("cl_label", chain + cl + ' && "$python" tools/label-objects.py "$target" $out',
               description="CL + LABEL $in")
        n.rule("copy", '$python -c "import shutil, sys; shutil.copyfile(*sys.argv[1:])" $in $out',
               description="COPY $out")
        n.rule("report", f'"{objdiff}" report generate --format json -o $out', description="REPORT $out")
        n.rule(
            name="dtk_fold",
            command='$python configure.py --run-fold "$dtk" "$unit" "$config_json" "$config_yml" "$in" "$out" $options',
            description="FOLD $unit",
        )
        n.rule(
            name="link_rsp",
            command="$python configure.py --write-link-rsp $in $out $replacements",
            description="RSP $out",
        )
        n.rule(
            name="thin_archive",
            command='$python configure.py --thin-archive "$llvm_ar" $in $out',
            description="AR $out",
        )
        n.rule(
            name="lld_link",
            command="$lld_link @$args_rsp /OPT:NOLLDTAILMERGE /OUT:$out /WHOLEARCHIVE:$in",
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

        n.build(signatures, "x86_signatures",
                implicit=[f"tools/{name}.py" for name in ("gen_x86_signatures", "signature_curation", "oss_libraries",
                                                          "lib_archive", "decomp_binary")])
        lib_objects.build_extracted(n, vc71, sl_objects + w_objects)
        # IJG's install.doc: "copy jconfig.vc jconfig.h" for Visual C++. src/jpeg stays the unmodified release.
        n.build(f"build/{version}/include/jconfig.h", "copy", "src/jpeg/jconfig.vc")
        n.newline()

        # --- ScriptLibraryR.dll ---
        n.build(
            outputs=[sl_json, sl_args],
            rule="dtk_split",
            inputs=[sl_split_cfg],
            implicit=[sl_orig, sl_syms, sl_splits, signatures, *(o.extracted for o in sl_objects)],
            variables={"out_dir": sl_dir},
        )
        sl_folded_objs, sl_replacements = compile_units(
            n, project, "ScriptLibraryR", sl_dir, sl_splits, SCRIPTLIB_MATCHING_UNITS, {}
        )
        lib_folded, lib_replacements = lib_objects.build_folded(
            n, sl_dir, sl_objects, sl_cfg, sl_libs, sl_split_cfg, [sl_cfg, sl_syms, sl_splits]
        )
        sl_folded_objs += lib_folded
        sl_replacements += lib_replacements

        n.build(
            outputs=[sl_rsp],
            rule="link_rsp",
            inputs=[sl_json],
            variables={"replacements": " ".join(sl_replacements)},
        )
        n.build(
            outputs=[sl_lib],
            rule="thin_archive",
            inputs=[sl_rsp],
            implicit=[sl_json, *sl_folded_objs],
        )
        n.build(
            outputs=[sl_linked],
            rule="lld_link",
            inputs=[sl_lib],
            implicit=[sl_args],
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
            inputs=[w_split_cfg],
            implicit=[w_pre, w_syms, w_splits, signatures, *(o.extracted for o in w_objects)],
            variables={"out_dir": w_dir},
        )
        w_folded, w_replacements = compile_units(
            n, project, "white", w_dir, w_splits, WHITE_MATCHING_UNITS, WHITE_STATIC_FOLDS
        )
        lib_folded, lib_replacements = lib_objects.build_folded(
            n, w_dir, w_objects, w_cfg, w_libs, w_split_cfg, [w_cfg, w_syms, w_splits]
        )
        w_folded += lib_folded
        w_replacements += lib_replacements
        n.build(
            outputs=[w_rsp],
            rule="link_rsp",
            inputs=[w_json],
            variables={"replacements": " ".join(w_replacements)},
        )
        n.build(
            outputs=[w_lib],
            rule="thin_archive",
            inputs=[w_rsp],
            implicit=[w_json, *w_folded],
        )
        n.build(
            outputs=[w_linked],
            rule="lld_link",
            inputs=[w_lib],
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

        report_inputs = ["objdiff.json", *(u["base_path"] for u in project)]
        modules = {u["name"].split("/")[0] for u in project}
        report_inputs.extend(f"build/{version}/{module}/config.json" for module in sorted(modules))
        n.build(f"build/{version}/report.json", "report", implicit=report_inputs)
        n.build("always", "phony")
        baseline = f"build/{version}/baseline.json"
        n.build(baseline, "report", implicit=[*report_inputs, "always"])
        n.build("baseline", "phony", baseline)
        defaults = []
        if args.module in ("all", "ScriptLibraryR"):
            defaults.append(sl_ok)
        if args.module in ("all", "white"):
            defaults.append(w_ok)
        n.default(defaults)

    objdiff_config = {"custom_make": "ninja", "build_target": False, "units": project}
    (ROOT / "objdiff.json").write_text(json.dumps(objdiff_config, indent=2) + "\n", encoding="utf-8")
    commands = json.loads(subprocess.check_output(["ninja", "-t", "compdb", "cl", "cl6", "cl_label"], cwd=ROOT))
    # Tooling that consumes a compilation database expects just the compiler.
    # Replay tools read Ninja's full command including the post-compile label step.
    for record in commands:
        command = record["command"].removeprefix("cmd /c cd /d . && ")
        record["command"] = command.split(" && ", 1)[0]
    (ROOT / "compile_commands.json").write_text(json.dumps(commands, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote build.ninja (version={version}, module={args.module}, dtk={dtk}, lld-link={lld_link}, vc71={vc71}, "
          f"vc6={vc6})")


def main() -> int:
    if "--run-fold" in sys.argv:
        idx = sys.argv.index("--run-fold")
        run_fold(
            Path(sys.argv[idx + 1]),
            sys.argv[idx + 2],
            Path(sys.argv[idx + 3]),
            Path(sys.argv[idx + 4]),
            Path(sys.argv[idx + 5]),
            Path(sys.argv[idx + 6]),
            sys.argv[idx + 7 :],
        )
        return 0

    if "--write-link-rsp" in sys.argv:
        idx = sys.argv.index("--write-link-rsp")
        write_link_rsp(Path(sys.argv[idx + 1]), Path(sys.argv[idx + 2]), sys.argv[idx + 3 :])
        return 0

    if "--thin-archive" in sys.argv:
        idx = sys.argv.index("--thin-archive")
        out = Path(sys.argv[idx + 3])
        out.unlink(missing_ok=True)
        subprocess.run([sys.argv[idx + 1], "rcST", str(out), f"@{sys.argv[idx + 2]}"], check=True)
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
    p.add_argument("--vc6", default=None, help="Path to MSVC 6.0 SP5 root (the directory holding cl.exe)")
    args = p.parse_args()
    generate_ninja(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
