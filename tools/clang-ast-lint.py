#!/usr/bin/env python3
"""32-bit MS-compatible Clang AST Layer 2 gate for BlackWhite2_DecompResearch.

Invokes Clang with VC 7.1 compatibility semantics (--target=i686-pc-windows-msvc,
-fms-compatibility -fms-compatibility-version=13.10 -std=c++03 -Xclang -fno-wchar)
and checks semantic rules the lexer cannot certify:
  1. Actual bool / bool32_t and enum types (comparisons and return statements).
  2. Explicit casts and anonymous layout / raw `this` pointer-offset access.
  3. AST-level member, parameter, local, and record naming.
  4. Newly introduced unbacked helper definitions in implementation files.
  5. Header include DAG cycles and downward layer order (L0 -> L5).
  6. C5 inline virtual ownership (return type, named fields/params, mac_is_weak=1,
     and COMDAT ANY emission before ??_G when --object is supplied).
  7. Semantic ABI exclusion checks against config/BW2W120/abi_exclusions.txt.

Without a VC 7.1 toolchain (public CI) only Clang's own headers are available. A file that fails to parse
solely because a compiler or SDK header is missing is then reported as skipped; any other parse error fails.
"""

from __future__ import annotations

import argparse
import csv
import functools
import json
import os
from pathlib import Path
import re
import shlex
import struct
import subprocess
import sys

from cpp_lex import is_source

ROOT = Path(__file__).resolve().parents[1]
HEADER_EXTS = {".h", ".hh", ".hpp", ".hxx", ".inl"}
IMPL_EXTS = {".cpp", ".cc", ".cp", ".cxx", ".c++"}

PLACEHOLDER_NAME_RE = re.compile(
    r"^(?:"
    r"field_0x[0-9A-Fa-f]+"
    r"|param_\d+"
    r"|(?:fn|lbl|data)_[0-9A-Fa-f]{6,}"
    r"|(?:FUN|DAT|PTR|LAB|sub|unk|loc|off|byte|word|dword|flt)_[0-9A-Fa-f]{4,}"
    r"|[a-z]Var\d+"
    r"|(?:local|in|stack)_[0-9A-Fa-f]+"
    r"|[A-Za-z]\w*_(?:0x)?[0-9A-Fa-f]{6,8}"
    r"|(?!field_)[A-Za-z_]\w*0x[0-9A-Fa-f]{2,}"
    r"|[av]\d+"
    r"|result"
    r"|(?:UNKNOWN|DUMMY)_\d+"
    r"|(?i:unk|pad|gap)\w*"
    r"|arg\d\w*"
    r"|[mg]_\w+"
    r")$"
)

BYTE_PTR_TYPES = frozenset({
    "char *",
    "const char *",
    "unsigned char *",
    "const unsigned char *",
    "signed char *",
    "const signed char *",
    "uint8_t *",
    "const uint8_t *",
    "int8_t *",
    "const int8_t *",
    "BYTE *",
    "const BYTE *",
    "void *",
    "const void *",
})

CAST_KINDS = {
    "CStyleCastExpr": "C-style cast",
    "CXXReinterpretCastExpr": "reinterpret_cast",
    "CXXConstCastExpr": "const_cast",
    "CXXStaticCastExpr": "static_cast",
    "CXXDynamicCastExpr": "dynamic_cast",
    "CXXFunctionalCastExpr": "functional cast",
}

INCLUDE_RE = re.compile(r'^\s*#\s*include\s+"([^"]+)"', re.M)
ADDR_COMMENT_RE = re.compile(r"//\s*BW2W120\s+([0-9a-f]{8})\b")
FUNC_DECL_KINDS = ("FunctionDecl", "CXXMethodDecl", "CXXConstructorDecl", "CXXDestructorDecl")


# Headers that only the VC 7.1 toolchain and the DirectX SDK provide.
TOOLCHAIN_HEADERS = frozenset(
    """
    assert.h conio.h crtdbg.h ctype.h direct.h errno.h excpt.h fcntl.h io.h locale.h malloc.h math.h memory.h
    minmax.h new.h process.h search.h setjmp.h share.h signal.h stdio.h stdlib.h string.h tchar.h time.h typeinfo.h
    wchar.h wctype.h sys/stat.h sys/timeb.h sys/types.h sys/utime.h
    algorithm bitset cassert cctype cerrno cfloat ciso646 climits clocale cmath complex csetjmp csignal cstdarg
    cstddef cstdio cstdlib cstring ctime cwchar cwctype deque exception fstream functional hash_map hash_set iomanip
    ios iosfwd iostream istream iterator limits list locale map memory new numeric ostream queue set sstream stack
    stdexcept streambuf string strstream typeinfo utility valarray vector
    basetsd.h commctrl.h commdlg.h dbghelp.h imm.h mmreg.h mmsystem.h msacm.h objbase.h ole2.h oleauto.h process.h
    psapi.h richedit.h shellapi.h shlobj.h shlwapi.h tlhelp32.h unknwn.h vfw.h winbase.h windef.h windows.h
    windowsx.h wingdi.h wininet.h winnls.h winnt.h winreg.h winsock.h winsock2.h winuser.h winver.h ws2tcpip.h
    d3d9.h d3d9caps.h d3d9types.h d3dx9.h d3dx9core.h d3dx9effect.h d3dx9math.h d3dx9mesh.h d3dx9shader.h
    d3dx9tex.h ddraw.h dinput.h dmusicc.h dmusici.h dplay8.h dshow.h dsound.h dxdiag.h dxerr9.h dxfile.h strmif.h
    xinput.h
    """.split()
)
CLANG_ERROR_RE = re.compile(r"^(?:(.*?)(?:\(|:)\d+(?::\d+|,\d+\))?: )?(fatal )?error: (.*)$", re.M)
MISSING_HEADER_RE = re.compile(r"'([^']+)' file not found")


class ToolchainHeaderMissing(Exception):
    """The file needs a header of the VC 7.1 toolchain or DirectX SDK, and there is none."""


def find_clang(override: str | None = None) -> Path:
    exe = ".exe" if os.name == "nt" else ""
    candidates: list[Path] = []
    if override:
        candidates.append(Path(override))
    if env := os.environ.get("CLANG"):
        candidates.append(Path(env))
    candidates.extend([
        ROOT / "build/tools/llvm/bin" / f"clang{exe}",
        ROOT.parent / "bw1-decomp/build/tools/llvm/bin" / f"clang{exe}",
    ])
    for path in candidates:
        if path.is_file():
            return path
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        if not directory:
            continue
        candidate = Path(directory) / f"clang{exe}"
        if candidate.is_file():
            return candidate
    raise FileNotFoundError("clang executable not found (pass --clang or set CLANG)")


def find_vc71() -> Path | None:
    for candidate in (
        os.environ.get("VC71_ROOT"),
        str(ROOT / "build/compilers/msvc7.1-3077"),
        str(ROOT / "build/compilers/vc71"),
        str(ROOT / "build/compilers/VC71_3077"),
        str(ROOT / "build/tools/VC71_3077"),
        r"D:\BW2\Toolchain\VC71_3077",
    ):
        if candidate and Path(candidate).is_dir():
            return Path(candidate)
    return None


def translate_msvc_flags(command: str) -> list[str]:
    """Extract include paths and preprocessor defines from a compile_commands.json cl.exe command."""
    tokens = shlex.split(command, posix=(os.name != "nt"))
    flags: list[str] = []
    i = 0
    while i < len(tokens):
        tok = tokens[i].strip('"')
        if tok.startswith(("/I", "-I")):
            val = tok[2:] if len(tok) > 2 else (tokens[i + 1].strip('"') if i + 1 < len(tokens) else "")
            if len(tok) == 2:
                i += 1
            if val:
                is_sys = "PlatformSDK" in val or "VC71" in val or "DXSDK" in val or "msvc7.1" in val
                flags.extend(["-isystem" if is_sys else "-I", val])
        elif tok.startswith(("/D", "-D")):
            val = tok[2:] if len(tok) > 2 else (tokens[i + 1].strip('"') if i + 1 < len(tokens) else "")
            if len(tok) == 2:
                i += 1
            if val:
                flags.extend(["-D", val])
        elif tok.startswith(("/FI", "-FI")):
            val = tok[3:] if len(tok) > 3 else (tokens[i + 1].strip('"') if i + 1 < len(tokens) else "")
            if len(tok) == 3:
                i += 1
            if val:
                flags.extend(["-include", val])
        i += 1
    return flags


def load_compile_db(path: Path) -> dict[Path, list[str]]:
    if not path.is_file():
        return {}
    entries = json.loads(path.read_text(encoding="utf-8"))
    db: dict[Path, list[str]] = {}
    for entry in entries:
        src = Path(entry["file"])
        if not src.is_absolute():
            src = (Path(entry.get("directory", ROOT)) / src).resolve()
        else:
            src = src.resolve()
        db[src] = translate_msvc_flags(entry.get("command", ""))
    return db


@functools.lru_cache(maxsize=None)
def clang_builtin_includes(clang: Path) -> Path:
    """Clang's own headers (stddef.h, stdarg.h, stdint.h, ...), which -cc1 does not search by itself."""
    out = subprocess.run(
        [str(clang), "-print-resource-dir"], stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True
    )
    include = Path(out.stdout.strip()) / "include"
    if not include.is_dir():
        raise RuntimeError(f"clang has no builtin include directory: {include}")
    return include


def check_parse(source: Path, returncode: int, stderr: str, system_dirs: list[Path], have_toolchain: bool) -> None:
    """Raise unless clang parsed the file's own code: after an error in it the AST is partial.

    Clang recovers from the few constructs of the VC 7.1 STL headers it rejects, so an error inside a
    system header is no failure unless it is fatal.
    """
    if returncode == 0:
        return
    errors = CLANG_ERROR_RE.findall(stderr)
    if not have_toolchain:
        missing = [MISSING_HEADER_RE.fullmatch(text.strip()) for _, _, text in errors]
        if errors and all(m and m[1].replace("\\", "/").lower() in TOOLCHAIN_HEADERS for m in missing):
            raise ToolchainHeaderMissing(", ".join(dict.fromkeys(m[1] for m in missing)))
    if errors and all(
        not fatal and file and any(Path(file).resolve().is_relative_to(d) for d in system_dirs)
        for file, fatal, _ in errors
    ):
        return
    lines = stderr.strip().splitlines()
    shown = "\n".join(lines[:20] + lines[-1:] if len(lines) > 20 else lines)
    raise RuntimeError(f"clang AST dump failed for {source} (rc={returncode}): {shown}")


def run_clang_ast(
    clang: Path, source: Path, extra_flags: list[str], extra_includes: list[str], vc71: Path | None
) -> dict:
    cmd = [
        str(clang),
        "-cc1",
        "-triple",
        "i686-pc-windows-msvc13.10.0",
        "-fsyntax-only",
        "-fms-extensions",
        "-fms-compatibility",
        "-fms-compatibility-version=13.10",
        "-std=c++03",
        "-fno-wchar",
        "-ast-dump=json",
        "-w",
        "-I",
        str(ROOT / "include"),
        "-I",
        str(ROOT / "src"),
    ]
    if source.suffix.lower() in HEADER_EXTS:
        cmd.extend(["-x", "c++"])
    if vc71 is None:
        cmd.extend(["-isystem", str(clang_builtin_includes(clang))])
    elif not any(f == "-isystem" for f in extra_flags):
        for sub in ("include", "PlatformSDK/Include"):
            inc = vc71 / sub
            if inc.is_dir():
                cmd.extend(["-isystem", str(inc)])
    for inc in extra_includes:
        cmd.extend(["-I", inc])
    cmd.extend(extra_flags)
    cmd.append(str(source))

    proc = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, cwd=ROOT)
    system_dirs = [Path(value).resolve() for flag, value in zip(cmd, cmd[1:]) if flag == "-isystem"]
    check_parse(source, proc.returncode, proc.stderr, system_dirs, vc71 is not None)
    if not proc.stdout.strip().startswith("{"):
        raise RuntimeError(f"clang AST dump failed for {source} (rc={proc.returncode}): {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def load_known_symbol_names() -> set[str]:
    names: set[str] = set()
    sym_files = [
        ROOT / "config/BW2W120/symbols.txt",
        ROOT / "config/BW2W120/ScriptLibraryR/symbols.txt",
        ROOT / "config/BW2M101/symbols.txt",
    ]
    for sym_file in sym_files:
        if not sym_file.is_file():
            continue
        with sym_file.open(encoding="utf-8", errors="replace") as f:
            for line in f:
                eq = line.find(" = ")
                if eq > 0:
                    names.add(line[:eq].strip())
    return names


def load_abi_exclusions() -> list[tuple[int, int, str]]:
    path = ROOT / "config/BW2W120/abi_exclusions.txt"
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        win, mac, sig = line.split("\t")
        rows.append((int(win, 16), int(mac, 16), sig))
    return rows


def load_mac_weak_map(path: Path | None) -> dict[str, bool]:
    if not path or not path.is_file():
        return {}
    result: dict[str, bool] = {}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            name = (row.get("demangled") or row.get("name") or row.get("symbol") or "").strip()
            weak_val = row.get("mac_is_weak")
            if name and weak_val is not None:
                result[name] = weak_val.strip() in ("1", "true", "True")
    return result


def parse_coff_comdats(obj_path: Path) -> tuple[dict[str, tuple[int, int]], dict[str, int]]:
    """Return (symbol -> (section_index, comdat_selection), symbol -> section_index) from a COFF .obj."""
    data = obj_path.read_bytes()
    if len(data) < 20:
        raise ValueError(f"truncated COFF object: {obj_path}")
    _machine, num_sections, _ts, sym_off, num_syms, opt_sz, _chars = struct.unpack_from("<HHIIIHH", data, 0)
    str_off = sym_off + num_syms * 18
    sec_comdat: dict[int, int] = {}
    sym_sec: dict[str, int] = {}

    def read_name(raw_name: bytes) -> str:
        zero, offset = struct.unpack_from("<II", raw_name, 0)
        if zero == 0:
            end = data.find(b"\x00", str_off + offset)
            return data[str_off + offset : end].decode("ascii", errors="replace")
        return raw_name.split(b"\x00", 1)[0].decode("ascii", errors="replace")

    idx = 0
    while idx < num_syms:
        off = sym_off + idx * 18
        raw_name = data[off : off + 8]
        _val, sec_num, _stype, sclass, num_aux = struct.unpack_from("<IhHBB", data, off + 8)
        name = read_name(raw_name)
        if sec_num > 0:
            sym_sec[name] = sec_num
            if sclass == 3 and num_aux >= 1:
                aux_off = off + 18
                selection = data[aux_off + 14]
                if selection:
                    sec_comdat[sec_num] = selection
        idx += 1 + num_aux

    comdats = {name: (sec, sec_comdat.get(sec, 0)) for name, sec in sym_sec.items()}
    return comdats, sym_sec


def _node_qual_type(node: dict) -> str:
    return node.get("type", {}).get("qualType", "")


def _is_bool_type(qual: str) -> bool:
    base = qual.replace("const ", "").replace("volatile ", "").strip()
    return base in ("bool", "bool32_t")


def _strip_casts(node: dict) -> dict:
    cur = node
    while cur.get("kind") in ("ImplicitCastExpr", "ParenExpr", "ExprWithCleanups"):
        inner = cur.get("inner") or []
        if not inner:
            break
        cur = inner[0]
    return cur


def _contains_kind(node: dict, kinds: set[str]) -> bool:
    if node.get("kind") in kinds:
        return True
    return any(_contains_kind(c, kinds) for c in node.get("inner") or ())


def _is_int_literal(node: dict, values: set[str] | None = None) -> bool:
    cur = _strip_casts(node)
    if cur.get("kind") != "IntegerLiteral":
        return False
    if values is None:
        return True
    return str(cur.get("value", "")) in values


def _is_enum_expr(node: dict, enum_names: set[str]) -> tuple[bool, str]:
    """Return (is_enum, enum_type_name) if the expression has enum type before integer promotion."""
    cur = node
    while cur.get("kind") in ("ImplicitCastExpr", "ParenExpr"):
        q = _node_qual_type(cur).replace("const ", "").replace("enum ", "").strip()
        if q in enum_names:
            return True, q
        inner = cur.get("inner") or []
        if not inner:
            break
        cur = inner[0]
    q = _node_qual_type(cur).replace("const ", "").replace("enum ", "").strip()
    if q in enum_names:
        return True, q
    return False, ""


def _is_enum_constant(node: dict) -> bool:
    cur = _strip_casts(node)
    return (
        cur.get("kind") == "DeclRefExpr"
        and cur.get("referencedDecl", {}).get("kind") == "EnumConstantDecl"
    )


def _return_type_from_func_qual(qual: str) -> str:
    paren = qual.find("(")
    return qual[:paren].strip() if paren != -1 else qual.strip()


def _has_body(node: dict) -> bool:
    return any(c.get("kind") == "CompoundStmt" for c in node.get("inner") or ())


def _split_top_level_args(args_str: str) -> list[str]:
    """Split a C++ parameter list on top-level commas outside <...> and (...)."""
    s = args_str.strip()
    if not s or s == "void":
        return []
    parts: list[str] = []
    depth_angle = 0
    depth_paren = 0
    start = 0
    for idx, ch in enumerate(s):
        if ch == "<":
            depth_angle += 1
        elif ch == ">" and depth_angle > 0:
            depth_angle -= 1
        elif ch == "(":
            depth_paren += 1
        elif ch == ")" and depth_paren > 0:
            depth_paren -= 1
        elif ch == "," and depth_angle == 0 and depth_paren == 0:
            parts.append(s[start:idx].strip())
            start = idx + 1
    parts.append(s[start:].strip())
    return parts


def _normalize_param_type(type_str: str) -> str:
    """Normalize a C++ parameter type string for semantic ABI comparison."""
    s = type_str.strip()
    s = re.sub(r"\b(?:struct|class|enum)\s+", "", s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*([*&,<>( )])\s*", r"\1", s)
    # Collapse trailing parameter name if present in a signature string (e.g. 'int count').
    return s


def _params_match_signature(params: list[dict], sig_args: str) -> bool:
    expected = [_normalize_param_type(a) for a in _split_top_level_args(sig_args)]
    if len(params) != len(expected):
        return False
    for p, exp in zip(params, expected):
        tinfo = p.get("type") or {}
        candidates = {
            _normalize_param_type(tinfo.get("qualType", "")),
            _normalize_param_type(tinfo.get("desugaredQualType", "")),
        }
        candidates.discard("")
        if exp not in candidates:
            return False
    return True


def _normalize_path(p: str | None) -> Path | None:
    if not p:
        return None
    try:
        return Path(p).resolve()
    except OSError:
        return Path(p)


def analyze_ast(
    ast: dict,
    target_path: Path,
    source_lines: list[str],
    known_symbols: set[str],
    abi_exclusions: list[tuple[int, int, str]],
    mac_weak_map: dict[str, bool],
    obj_comdats: dict[str, tuple[int, int]] | None,
) -> list[tuple[int, str]]:
    hits: list[tuple[int, str]] = []
    target_resolved = target_path.resolve()
    is_impl = target_path.suffix.lower() in IMPL_EXTS
    is_header = target_path.suffix.lower() in HEADER_EXTS

    # First pass: collect all EnumDecl names and header-declared function IDs.
    enum_names: set[str] = set()
    header_decl_names: set[str] = set()
    cur_file_p1: Path | None = None

    def collect(node: dict, record_stack: list[str]) -> None:
        nonlocal cur_file_p1
        loc = node.get("loc") or {}
        if "file" in loc:
            cur_file_p1 = _normalize_path(loc["file"])
        kind = node.get("kind", "")
        name = node.get("name", "")
        if kind == "EnumDecl" and name:
            enum_names.add(name)
            if record_stack:
                enum_names.add("::".join(record_stack + [name]))
        if kind in FUNC_DECL_KINDS and name and cur_file_p1 and cur_file_p1 != target_resolved:
            qname = "::".join(record_stack + [name]) if record_stack else name
            header_decl_names.add(qname)
            header_decl_names.add(name)
        next_stack = record_stack + [name] if kind in ("CXXRecordDecl", "RecordDecl", "NamespaceDecl") and name else record_stack
        for child in node.get("inner") or ():
            collect(child, next_stack)

    collect(ast, [])

    # Build quick lookup for withdrawn ABI exclusions keyed by Windows VA.
    excluded_by_win: dict[int, tuple[int, str]] = {win: (mac, sig) for win, mac, sig in abi_exclusions}
    excluded_sigs = [sig for _, _, sig in abi_exclusions]

    # Second pass: semantic checks on nodes located in target_resolved.
    cur_file: Path | None = None
    cur_line: int = 1

    def update_loc(node: dict) -> tuple[Path | None, int]:
        nonlocal cur_file, cur_line
        for loc_key in ("loc",):
            loc = node.get(loc_key) or {}
            if "file" in loc:
                cur_file = _normalize_path(loc["file"])
            if "line" in loc:
                cur_line = int(loc["line"])
        rng = node.get("range") or {}
        begin = rng.get("begin") or {}
        if "file" in begin:
            cur_file = _normalize_path(begin["file"])
        if "line" in begin:
            cur_line = int(begin["line"])
        return cur_file, cur_line

    def win_va_above(line_no: int) -> int | None:
        for idx in range(max(0, line_no - 3), min(len(source_lines), line_no)):
            m = ADDR_COMMENT_RE.search(source_lines[idx])
            if m:
                return int(m.group(1), 16)
        return None

    def symbol_is_backed(kind: str, name: str, qname: str, line_no: int) -> bool:
        if win_va_above(line_no) is not None:
            return True
        if name in known_symbols or f"_{name}" in known_symbols:
            return True
        # Check demangled/mangled prefixes for C++ methods, ctors, and dtors in BW2W120 / BW2M101.
        parts = qname.split("::")
        if len(parts) >= 2:
            cls, meth = parts[-2], parts[-1]
            if kind == "CXXConstructorDecl" or meth == cls:
                msvc_prefixes = (f"??0{cls}@",)
                itanium_frags = (f"{len(cls)}{cls}C1", f"{len(cls)}{cls}C2")
            elif kind == "CXXDestructorDecl" or meth.startswith("~"):
                msvc_prefixes = (f"??1{cls}@",)
                itanium_frags = (f"{len(cls)}{cls}D0", f"{len(cls)}{cls}D1", f"{len(cls)}{cls}D2")
            else:
                msvc_prefixes = (f"?{meth}@{cls}@",)
                itanium_frags = (f"{len(cls)}{cls}{len(meth)}{meth}",)
            for sym in known_symbols:
                if sym.startswith(msvc_prefixes) or any(frag in sym for frag in itanium_frags):
                    return True
        return False

    def walk(node: dict, record_stack: list[str], fn_ret_type: str | None) -> None:
        node_file, line_no = update_loc(node)
        in_target = node_file == target_resolved
        kind = node.get("kind", "")
        name = node.get("name", "")
        is_implicit = bool(node.get("isImplicit"))

        # 1. Naming checks (AST-level, ignoring compiler-generated implicit decls).
        if in_target and not is_implicit and kind in (
            "FieldDecl",
            "ParmVarDecl",
            "VarDecl",
            "FunctionDecl",
            "CXXMethodDecl",
            "CXXRecordDecl",
            "RecordDecl",
        ):
            if name and PLACEHOLDER_NAME_RE.match(name):
                hits.append((line_no, f"AST placeholder/prefixed {kind} name '{name}'"))

        # 2. Newly introduced unbacked helper definitions in .cpp.
        if (
            in_target
            and is_impl
            and not is_implicit
            and kind in FUNC_DECL_KINDS
            and _has_body(node)
            and name not in ("main", "WinMain", "DllMain")
        ):
            qname = "::".join(record_stack + [name]) if record_stack else name
            if (
                not node.get("previousDecl")
                and qname not in header_decl_names
                and not symbol_is_backed(kind, name, qname, line_no)
            ):
                hits.append((line_no, f"newly introduced unbacked helper '{qname}' in implementation"))

        # 3. C5 inline virtual ownership check in headers.
        if (
            in_target
            and is_header
            and not is_implicit
            and kind == "CXXMethodDecl"
            and node.get("virtual")
            and _has_body(node)
        ):
            qname = "::".join(record_stack + [name]) if record_stack else name
            ret_t = _return_type_from_func_qual(_node_qual_type(node))
            if ret_t in ("void *", "const void *", "") or PLACEHOLDER_NAME_RE.match(ret_t):
                hits.append((line_no, f"C5 inline virtual '{qname}' has unknown/placeholder return type '{ret_t}'"))
            for child in node.get("inner") or ():
                if child.get("kind") == "ParmVarDecl" and not child.get("name"):
                    hits.append((line_no, f"C5 inline virtual '{qname}' has unnamed parameter"))
            if mac_weak_map and qname in mac_weak_map and not mac_weak_map[qname]:
                hits.append((line_no, f"C5 inline virtual '{qname}' violates mac_is_weak=1"))
            if obj_comdats is not None and len(record_stack) >= 1:
                cls = record_stack[-1]
                meth_sym = next((s for s in obj_comdats if s.startswith(f"?{name}@{cls}@")), None)
                sdel_sym = next((s for s in obj_comdats if s.startswith(f"??_G{cls}@")), None)
                if meth_sym is None:
                    hits.append((line_no, f"C5 inline virtual '{qname}' not emitted in --object"))
                else:
                    m_sec, m_sel = obj_comdats[meth_sym]
                    if m_sel != 2:
                        hits.append((line_no, f"C5 inline virtual '{qname}' COMDAT selection={m_sel}, expected 2 (ANY)"))
                    if sdel_sym is not None and m_sec > obj_comdats[sdel_sym][0]:
                        hits.append((line_no, f"C5 inline virtual '{qname}' emitted after ??_G{cls}"))

        # 4. Semantic ABI exclusion check (catches withdrawn methods regardless of typedefs,
        # without falsely rejecting non-withdrawn overloads of the same arity).
        if in_target and not is_implicit and kind in FUNC_DECL_KINDS and name:
            qname = "::".join(record_stack + [name]) if record_stack else name
            win_va = win_va_above(line_no)
            if win_va is not None and win_va not in excluded_by_win:
                candidates_sigs: list[str] = []
            elif win_va is not None and win_va in excluded_by_win:
                candidates_sigs = [excluded_by_win[win_va][1]]
            else:
                candidates_sigs = excluded_sigs
            params = [c for c in node.get("inner") or () if c.get("kind") == "ParmVarDecl"]
            for sig in candidates_sigs:
                sig_head, _, sig_rest = sig.partition("(")
                if not sig_rest or "::" not in qname:
                    continue
                if sig_head.strip().endswith(qname):
                    sig_args = sig_rest.rsplit(")", 1)[0]
                    if _params_match_signature(params, sig_args):
                        hits.append((line_no, f"AST signature matches withdrawn ABI exclusion '{sig}'"))
                        break

        # 5. Bool and Enum return-type checks.
        if in_target and kind == "ReturnStmt" and fn_ret_type:
            inner = node.get("inner") or []
            if inner:
                expr = inner[0]
                if _is_bool_type(fn_ret_type) and _is_int_literal(expr, {"0", "1"}):
                    hits.append((line_no, f"return integer literal from {fn_ret_type} function (use true/false)"))
                ret_clean = fn_ret_type.replace("const ", "").replace("enum ", "").strip()
                if ret_clean in enum_names and _is_int_literal(expr) and not _is_enum_constant(expr):
                    hits.append((line_no, f"return raw integer literal from enum '{ret_clean}' function"))

        # 6. Bool and Enum comparison checks + anonymous layout pointer arithmetic.
        if in_target and kind == "BinaryOperator":
            op = node.get("opcode", "")
            inner = node.get("inner") or []
            if len(inner) == 2:
                lhs, rhs = inner
                if op in ("==", "!="):
                    lhs_q = _node_qual_type(_strip_casts(lhs))
                    rhs_q = _node_qual_type(_strip_casts(rhs))
                    if (_is_bool_type(lhs_q) and _is_int_literal(rhs, {"0", "1"})) or (
                        _is_bool_type(rhs_q) and _is_int_literal(lhs, {"0", "1"})
                    ):
                        hits.append((line_no, "compare bool/bool32_t with 0/1 (use true/false)"))
                if op in ("==", "!=", "<", "<=", ">", ">="):
                    l_enum, l_name = _is_enum_expr(lhs, enum_names)
                    r_enum, r_name = _is_enum_expr(rhs, enum_names)
                    if (l_enum and _is_int_literal(rhs) and not _is_enum_constant(rhs)) or (
                        r_enum and _is_int_literal(lhs) and not _is_enum_constant(lhs)
                    ):
                        ename = l_name or r_name
                        hits.append((line_no, f"compare enum '{ename}' against raw integer literal"))
                if op in ("+", "-"):
                    if _contains_kind(lhs, {"CXXThisExpr"}) and (
                        _node_qual_type(lhs) in BYTE_PTR_TYPES or _strip_casts(lhs).get("kind") == "CXXThisExpr"
                    ):
                        hits.append((line_no, "anonymous layout access: raw pointer arithmetic on `this`"))

        # 7. Explicit cast checks (distinguishing anonymous layout byte-pointer casts).
        if in_target and kind in CAST_KINDS:
            dst_q = _node_qual_type(node)
            inner = node.get("inner") or []
            src_q = _node_qual_type(inner[0]) if inner else ""
            if dst_q in BYTE_PTR_TYPES and inner and _contains_kind(inner[0], {"CXXThisExpr"}):
                hits.append((line_no, f"anonymous layout access: {CAST_KINDS[kind]} of `this` to '{dst_q}'"))
            else:
                hits.append((line_no, f"AST {CAST_KINDS[kind]} ({src_q} -> {dst_q})"))

        next_stack = record_stack + [name] if kind in ("CXXRecordDecl", "RecordDecl", "NamespaceDecl") and name else record_stack
        next_ret = _return_type_from_func_qual(_node_qual_type(node)) if kind in ("FunctionDecl", "CXXMethodDecl") else fn_ret_type
        for child in node.get("inner") or ():
            walk(child, next_stack, next_ret)

    walk(ast, [], None)
    return sorted(set(hits))


def check_include_dag(files: list[Path], dag_tsv: Path | None) -> list[tuple[Path, int, str]]:
    """Detect #include cycles and upward layer includes (L0 -> L5) if header_dag_v12.tsv is provided."""
    layer_rank: dict[str, int] = {}
    if dag_tsv and dag_tsv.is_file():
        with dag_tsv.open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f, delimiter="\t")
            for row in reader:
                hdr = (row.get("header") or row.get("path") or "").replace("\\", "/").lstrip("./")
                layer = (row.get("layer") or "").strip().upper()
                if hdr and layer.startswith("L") and layer[1:].isdigit():
                    layer_rank[hdr] = int(layer[1:])
                    layer_rank[Path(hdr).name] = int(layer[1:])

    inc_root = ROOT / "include"
    graph: dict[Path, list[tuple[int, Path]]] = {}
    all_headers = {p.resolve() for p in files if p.is_file()}
    if inc_root.is_dir():
        all_headers.update(p.resolve() for p in inc_root.rglob("*") if p.is_file() and p.suffix.lower() in HEADER_EXTS)

    for src in sorted(all_headers):
        edges: list[tuple[int, Path]] = []
        for idx, line in enumerate(src.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
            m = INCLUDE_RE.match(line)
            if not m:
                continue
            inc = m.group(1)
            target = (src.parent / inc).resolve()
            if not target.is_file():
                target = (inc_root / inc).resolve()
            if target.is_file():
                edges.append((idx, target))
        graph[src] = edges

    hits: list[tuple[Path, int, str]] = []
    # Layer order check (downward only: higher layer may include lower or equal layer, never vice versa).
    if layer_rank:
        for src, edges in graph.items():
            src_key = src.relative_to(inc_root).as_posix() if src.is_relative_to(inc_root) else src.name
            s_rank = layer_rank.get(src_key, layer_rank.get(src.name))
            if s_rank is None:
                continue
            for line_no, dst in edges:
                dst_key = dst.relative_to(inc_root).as_posix() if dst.is_relative_to(inc_root) else dst.name
                d_rank = layer_rank.get(dst_key, layer_rank.get(dst.name))
                if d_rank is not None and d_rank > s_rank:
                    hits.append((src, line_no, f"include DAG upward edge: {src_key} (L{s_rank}) includes {dst_key} (L{d_rank})"))

    # Cycle detection via DFS.
    state: dict[Path, int] = {}
    stack: list[Path] = []

    def dfs(u: Path) -> None:
        state[u] = 1
        stack.append(u)
        for line_no, v in graph.get(u, ()):
            st = state.get(v, 0)
            if st == 1:
                cycle = " -> ".join(p.name for p in stack[stack.index(v) :] + [v])
                hits.append((u, line_no, f"include DAG cycle: {cycle}"))
            elif st == 0 and v in graph:
                dfs(v)
        stack.pop()
        state[u] = 2

    for node in sorted(graph):
        if state.get(node, 0) == 0:
            dfs(node)
    return hits


def changed_files(base: str, paths: list[str]) -> list[Path]:
    def git(*args: str) -> str:
        return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8", "surrogateescape")

    merge_base = git("merge-base", base, "HEAD").strip()
    tracked = git("diff", "--name-only", "-z", "--diff-filter=ACMRT", merge_base, "--", *paths)
    untracked = git("ls-files", "--others", "--exclude-standard", "-z", "--", *paths)
    found: list[Path] = []
    for raw in tracked.split("\0") + untracked.split("\0"):
        if raw and is_source(raw):
            p = (ROOT / raw).resolve()
            if p.is_file() and p not in found:
                found.append(p)
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("base", nargs="?", default="origin/main", help="git ref for changed-file discovery")
    parser.add_argument("paths", nargs="*", default=["src", "include"], help="paths to scan when --source is omitted")
    parser.add_argument("--source", action="append", default=[], help="explicit source/header file to analyze (repeatable)")
    parser.add_argument("--compile-db", default="compile_commands.json", help="path to compile_commands.json")
    parser.add_argument("-I", "--include", action="append", default=[], help="extra include directory")
    parser.add_argument("--header-dag", default=None, help="optional header_dag_v12.tsv for L0..L5 layer checks")
    parser.add_argument("--mac-weak-tsv", default=None, help="optional TSV with demangled + mac_is_weak columns")
    parser.add_argument("--object", default=None, help="optional compiled .o/.obj for C5 COMDAT ANY & ??_G order check")
    parser.add_argument("--clang", default=None, help="explicit path to clang executable")
    parser.add_argument("--no-vc71", action="store_true", help="ignore any VC 7.1 toolchain, as on public CI")
    parser.add_argument("--fail", action="store_true", help="exit with status 1 when any hit is reported")
    args = parser.parse_args(argv)

    clang = find_clang(args.clang)
    vc71 = None if args.no_vc71 else find_vc71()
    # The compile commands name the toolchain's include directories.
    compile_db = load_compile_db(ROOT / args.compile_db) if vc71 else {}
    known_symbols = load_known_symbol_names()
    abi_exclusions = load_abi_exclusions()
    mac_weak_map = load_mac_weak_map(Path(args.mac_weak_tsv)) if args.mac_weak_tsv else {}
    obj_comdats = parse_coff_comdats(Path(args.object))[0] if args.object else None

    targets = [Path(s).resolve() for s in args.source] if args.source else changed_files(args.base, args.paths)
    # Skip third-party C libraries (zlib) under C++03 AST lint.
    targets = [p for p in targets if not p.is_relative_to(ROOT / "src/zlib")]

    total_hits = 0
    skipped = 0
    for path in targets:
        extra_flags = compile_db.get(path, [])
        try:
            ast = run_clang_ast(clang, path, extra_flags, args.include, vc71)
        except ToolchainHeaderMissing as missing:
            rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
            print(f"{rel}: SKIPPED on public CI: needs {missing}, which only the VC 7.1/DirectX SDK provides")
            skipped += 1
            continue
        lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        for line_no, msg in analyze_ast(ast, path, lines, known_symbols, abi_exclusions, mac_weak_map, obj_comdats):
            rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
            snippet = lines[line_no - 1].strip() if 0 < line_no <= len(lines) else ""
            print(f"{rel}:{line_no}: {msg}\n    {snippet}")
            total_hits += 1

    dag_path = Path(args.header_dag) if args.header_dag else None
    for src, line_no, msg in check_include_dag(targets, dag_path):
        rel = src.relative_to(ROOT) if src.is_relative_to(ROOT) else src
        print(f"{rel}:{line_no}: {msg}")
        total_hits += 1

    print(f"{total_hits} AST hit(s) across {len(targets) - skipped} file(s), {skipped} skipped")
    return 1 if total_hits and args.fail else 0


if __name__ == "__main__":
    sys.exit(main())
