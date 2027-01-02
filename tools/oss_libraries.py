"""Open-source libraries Lionhead linked statically: where their sources are and how to compile them.

zlib comes from src/zlib and the others from the third-party source bundle. TbIME is Lionhead code
that Black & White 1 already matches, so it is compiled from a bw1-decomp checkout. The flags are
the ones whose output is in white-merged.exe and ScriptLibraryR.dll byte for byte. Sources are
copied to a scratch directory, and every object stays under the gitignored build/.
"""

from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BW1_ROOTS = [ROOT.parent / "bw1-decomp", Path(r"D:\bw1-decomp")]
BUNDLES = [Path(r"J:\My Drive\BW2-Decomp")]
SOURCE_ROOTS = [ROOT / "build/third-party-sources", Path(r"D:\BW2\Toolchain\sources")]
VC6_ROOTS = [ROOT / "build/compilers/msvc6.0-sp5/6.5",
             *(p / "build/compilers/MSVC/6.5" for p in BW1_ROOTS),
             Path(r"D:\BW2\Toolchain\msvc6.0-sp5\6.5")]


@dataclass(frozen=True)
class OssLibrary:
    id: str
    source: str  # directory under the third-party sources, or under the root `origin` names
    units: tuple  # globs under `source`
    flags: tuple
    compiler: str = "vc71"
    origin: str = "sources"
    excluded: tuple = ()
    includes: tuple = ()  # under the same root as `source`
    copies: tuple = ()  # (file, copy) under `source`
    edits: tuple = ()  # (file, old, new) under `source`

    @property
    def fill(self):
        """What the compiler and linker pad functions with."""
        return 0x90 if self.compiler == "vc6" else 0xCC


def c_files(directory, names):
    return tuple(f"{directory}{name}.c" for name in names.split())


OSS_LIBRARIES = (
    OssLibrary(
        "zlib-1.1.3", "src/zlib", origin="repo", flags=("/O2", "/G7", "/GS", "/MT"),
        units=c_files("", "adler32 compress crc32 gzio uncompr deflate trees zutil inflate infblock inftrees infcodes "
                          "infutil inffast"),
    ),
    OssLibrary(
        "libjpeg-6b", "libjpeg-6b", compiler="vc6", flags=("/O2", "/Gy", "/MT"), units=("j*.c",),
        excluded=("jmemansi.c", "jmemdos.c", "jmemmac.c", "jmemname.c", "jpegtran.c"),
        copies=(("jconfig.vc", "jconfig.h"),),
    ),
    OssLibrary(
        "TbIME", "src/Lionhead/LHLib/ver5.0", compiler="vc6", origin="bw1",
        flags=("/O2", "/Og", "/Ob1", "/MT", "/GR", "/GX", "/DBUILD_VERSION=2", "/DVERSION_BW1W120", "/DNDEBUG=1",
               "/D_GOLD", "/D_GOLD_", '/DSOURCE_DIRECTORY="C:\\\\Dev\\\\Libs\\\\LIONHEAD\\\\lhlib\\\\VER5.0\\\\"'),
        units=("TbIME.cpp", "TbIMEImpl.cpp"),
        includes=("include", "orig/directx7.0/include", "src", "src/LHALL/Released/Headers",
                  "src/Lionhead/LH3DLib/development"),
    ),
    OssLibrary(
        "libogg-1.1", "libogg-1.1", flags=("/O2", "/Gr", "/Ob1", "/MT"), units=("src/*.c",),
        includes=("libogg-1.1/include",),
    ),
    OssLibrary(
        "libvorbis-1.0.1", "libvorbis-1.0.1", flags=("/O2", "/Gr", "/arch:SSE", "/Ob1", "/MT"),
        units=c_files("lib/", "analysis bitrate block codebook envelope floor0 floor1 info lookup lpc lsp mapping0 "
                              "mdct psy registry res0 sharedbook smallft synthesis window vorbisfile vorbisenc"),
        includes=("libogg-1.1/include", "libvorbis-1.0.1/include", "libvorbis-1.0.1/lib"),
        edits=tuple((f"lib/{file}.c", f"static int {name}(", f"static int __cdecl {name}(")  # qsort callbacks
                    for file, name in (("psy", "apsort"), ("floor1", "icomp"), ("sharedbook", "sort32a"),
                                       ("lsp", "comp"))),
    ),
    OssLibrary(
        "qhull-2002.1", "qhull-2002.1/src", flags=("/O2", "/GS", "/MT"),
        units=c_files("", "user global stat io geom2 poly2 merge qhull geom poly qset mem"),
        edits=(("user.h", "#define REALfloat 0", "#define REALfloat 1"),),
    ),
)

# TbIMEImpl.cpp alone was built without RTTI.
UNIT_FLAGS = {"TbIMEImpl.cpp": ("/GR-",)}


def first_with(probe, candidates):
    return next((p for p in candidates if (p / probe).exists()), None)


def unpack(archive_name, destination):
    """Unpack an archive of the prerequisite bundle under build/, if the bundle is at hand."""
    archive = first_with(archive_name, BUNDLES)
    if archive is None:
        return
    from setup_from_bundle import extract_zst, verify_sha256sums

    # Git's tar, often first in PATH, has no zstd. Windows' own does.
    system = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32"
    path = os.environ["PATH"]
    try:
        if os.name == "nt":
            os.environ["PATH"] = f"{system}{os.pathsep}{path}"
        verify_sha256sums(archive, [archive_name])
        extract_zst(archive / archive_name, destination)
    except (subprocess.CalledProcessError, OSError) as error:
        print(f"{archive_name}: cannot unpack ({error})")
    finally:
        os.environ["PATH"] = path


def find_roots(sources=None, vc6=None, bw1=None):
    """Roots by name. An explicit path or environment variable wins, and a missing root is None."""
    def find(explicit, variable, probe, candidates, archive=None, destination=None):
        given = explicit or os.environ.get(variable)
        if given:
            if not (Path(given) / probe).exists():
                raise SystemExit(f"{variable}: {Path(given) / probe} not found")
            return Path(given).resolve()
        found = first_with(probe, candidates)
        if found is None and archive:
            unpack(archive, destination)
            found = first_with(probe, candidates)
        return found

    return {
        "repo": ROOT,
        "sources": find(sources, "BW2_THIRD_PARTY", "libjpeg-6b/jdapimin.c", SOURCE_ROOTS,
                        "third-party-sources.tar.zst", ROOT / "build"),
        "vc6": find(vc6, "VC6_ROOT", "cl.exe", VC6_ROOTS,
                    "msvc6.0-sp5.tar.zst", ROOT / "build/compilers/msvc6.0-sp5"),
        "bw1": find(bw1, "BW1_DECOMP", "src/Lionhead/LHLib/ver5.0/TbIME.cpp", BW1_ROOTS),
    }


def missing(library, roots):
    """What the library cannot be compiled without, or None."""
    for name in (library.origin, library.compiler):
        if roots.get(name) is None:
            return {"sources": "third-party sources", "vc6": "VC 6.0 SP5", "bw1": "bw1-decomp checkout",
                    "vc71": "VC 7.1"}[name]
    absent = [d for d in library.includes if not (roots[library.origin] / d).is_dir()]
    return f"{roots[library.origin] / absent[0]}" if absent else None


def prepare(library, roots, scratch):
    """Copy the sources and apply the library's edits. Returns the directory."""
    source = scratch / "source"
    shutil.copytree(roots[library.origin] / library.source, source)
    for old, new in library.copies:
        shutil.copyfile(source / old, source / new)
    for name, old, new in library.edits:
        text = (source / name).read_bytes()
        if text.count(old.encode()) != 1:
            raise SystemExit(f"{library.id}: {name} does not have {old!r} once")
        (source / name).write_bytes(text.replace(old.encode(), new.encode()))
    return source


def run(command, scratch):
    (scratch / "tmp").mkdir(exist_ok=True)
    environment = {**os.environ, "TEMP": str(scratch / "tmp"), "TMP": str(scratch / "tmp")}
    for name in ("CL", "_CL_", "INCLUDE", "LIB"):
        environment.pop(name, None)
    command = [str(c) for c in command] if os.name == "nt" else ["wibo", *map(str, command)]
    result = subprocess.run(command, cwd=scratch, env=environment, capture_output=True, text=True, timeout=600)
    if result.returncode:
        raise SystemExit(f"{Path(command[0]).name} failed:\n{(result.stdout + result.stderr)[-3000:]}")


def build_library(library, roots, scratch):
    """Compile the library's units and pack them. Returns the archive's path."""
    scratch.mkdir(parents=True)
    source = prepare(library, roots, scratch)
    units = sorted({p for pattern in library.units for p in source.glob(pattern)} -
                   {source / name for name in library.excluded})
    cl = roots["vc6"] / "cl.exe" if library.compiler == "vc6" else roots["vc71"] / "bin/cl.exe"
    system = [cl.parent / "include"] if library.compiler == "vc6" else [
        roots["vc71"] / "include", roots["vc71"] / "PlatformSDK/Include"]
    includes = [source, *(roots[library.origin] / d for d in library.includes), *system]
    objects = scratch / "obj"
    objects.mkdir()
    for flags in sorted({UNIT_FLAGS.get(u.name, ()) for u in units}):
        batch = [u for u in units if UNIT_FLAGS.get(u.name, ()) == flags]
        run([cl, "/nologo", "/c", "/W0", "/X", *(f"/I{d}" for d in includes), *library.flags, *flags,
             f"/Fo{objects}{os.sep}", *batch], scratch)
    archive = scratch / f"{library.id}.lib"
    run([roots["vc71"] / "bin/lib.exe", "/nologo", f"/OUT:{archive}", *sorted(objects.glob("*.obj"))], scratch)
    return archive
