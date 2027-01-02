"""Compile private variants of a unit with its exact Ninja command and compare functions.

Used by minmax-scan.py. Flags, include paths and the compiler always match the real build; only the
source, object and PDB paths change. Function bytes are compared with relocation fields masked.
"""

import hashlib
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess

from decomp_binary import Coff
from decomp_common import ROOT, resolve_unit

TREES = ("src", "include")


def _command_words(command):
    spec = importlib.util.spec_from_file_location("decomp_verify", ROOT / "tools" / "decomp-verify.py")
    verify = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verify)
    return verify.command_words(command)


def compile_command(unit):
    """Return (argv, source, obj) for the unit's base object: the compiler step of Ninja's command.

    A `cl_label` command is `cmd /c cd /d . && cl ... && python tools/label-objects.py ...`; the label step
    only renames compiler-numbered symbols, which functions() leaves out.
    """
    obj = unit["base_path"]
    out = subprocess.run(["ninja", "-t", "commands", "-s", obj], cwd=ROOT, capture_output=True, text=True, check=True)
    steps = [[]]
    for word in _command_words(out.stdout.strip().splitlines()[-1]):
        if word == "&&":
            steps.append([])
        else:
            steps[-1].append(word)
    argv = next((s for s in steps if any(w.replace("\\", "/").lower().endswith("/cl.exe") for w in s[:2])), None)
    if argv is None:
        raise ValueError(f"no compiler step in the command of {obj}")
    if any(word.startswith(("/Yu", "-Yu")) for word in argv):
        raise ValueError(f"{obj} uses a precompiled header, which probes do not support")
    source = next(a for a in argv if a.endswith((".cpp", ".c")) and not a.startswith("/"))
    return argv, source, obj


def retarget(argv, source, new_source, new_obj, src_root):
    """The command compiling new_source into new_obj, with src/ and include/ read from src_root."""
    result = []
    for arg in argv:
        if arg == source:
            arg = new_source
        elif arg.startswith("/Fo"):
            arg = "/Fo" + new_obj
        elif arg.startswith("/Fd"):
            arg = "/Fd" + new_obj + ".pdb"
        elif arg.startswith("/I") and arg[2:].replace("\\", "/").split("/")[0] in TREES:
            arg = "/I" + os.path.join(src_root, arg[2:])
        result.append(arg)
    return result


def run_compile(argv):
    proc = subprocess.run(argv, cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
    errors = [line for line in (proc.stdout + proc.stderr).splitlines() if " error " in line or "fatal error" in line]
    return proc.returncode == 0, errors


def functions(path):
    """Map function symbol name -> (bytes with relocation fields zeroed,)."""
    coff = Coff.read(path)
    syms = [s for s in coff.symbols.values()
            if s.section > 0 and s.type & 0x20 and not s.name.startswith(("$", "gap_"))]
    result = {}
    for sym in syms:
        sec = coff.section(sym.section)
        if sec.bss:
            continue
        end = min((s.value for s in syms if s.section == sym.section and s.value > sym.value), default=sec.size)
        data = bytearray(coff.bytes(sym.section, sym.value, end - sym.value))
        for reloc in sec.relocations:
            if sym.value <= reloc.offset < end:
                for at in range(reloc.offset - sym.value, min(reloc.offset - sym.value + reloc.width, len(data))):
                    data[at] = 0
        result[sym.name] = (bytes(data),)
    return result


def same_code(target, ours):
    """True when our bytes equal the target's leading bytes, whose extent can run into padding."""
    ours = ours.rstrip(b"\x90\xcc")
    return bool(ours) and target[:len(ours)] == ours


def digest(data):
    return hashlib.sha1(data.rstrip(b"\x90\xcc")).hexdigest()[:8]


def make_workdir(path):
    """A private copy of src/ and include/ at path."""
    path = Path(ROOT) / path
    for tree in TREES:
        if not (path / tree).exists():
            shutil.copytree(Path(ROOT) / tree, path / tree)
    return path


def unit_for(source=None, unit=None):
    return resolve_unit(unit=unit, source=source)
