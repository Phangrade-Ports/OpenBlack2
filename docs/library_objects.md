# Library signatures and library objects

Both features read the VC 7.1 (13.10.3077) static libraries from the toolchain. `tools/lib_archive.py` pins each
library's SHA-256. Signatures also cover the open-source libraries, which are compiled from source. No `.lib`, `.obj`
or signature is committed.

## Signatures

`tools/gen_x86_signatures.py` runs `dtk coff sigs-lib` on each library and writes one flat directory,
`build/signatures/x86/` (dtk does not read subdirectories). Ninja runs it before the first split.

| Library | Compiler | Flags | Sources |
|---|---|---|---|
| `libcmt`, `libcpmt`, `oldnames`, `uuid` | - | - | the toolchain's `.lib` files; the last two hold no code |
| zlib 1.1.3 | VC 7.1 | `/O2 /G7 /GS /MT` | `src/zlib` |
| libjpeg 6b | VC 6.0 SP5 | `/O2 /Gy /MT` | third-party sources |
| TbIME | VC 6.0 SP5 | `/O2 /Og /Ob1 /MT /GR /GX`, `TbIMEImpl.cpp` with `/GR-` | bw1-decomp checkout |
| libogg 1.1 | VC 7.1 | `/O2 /Gr /Ob1 /MT` | third-party sources |
| libvorbis 1.0.1 | VC 7.1 | `/O2 /Gr /arch:SSE /Ob1 /MT` | third-party sources |
| qhull 2002.1 | VC 7.1 | `/O2 /GS /MT`, `REALfloat` 1 | third-party sources |

`tools/oss_libraries.py` holds the recipes and finds the inputs:

| Input | Option | Variable | Looked for in |
|---|---|---|---|
| Third-party sources | `--sources` | `BW2_THIRD_PARTY` | `build/third-party-sources`, then the bundle's archive |
| VC 6.0 SP5 | `--vc6` | `VC6_ROOT` | `build/compilers/msvc6.0-sp5/6.5`, the bw1-decomp checkout, then the bundle's archive |
| bw1-decomp | `--bw1` | `BW1_DECOMP` | the directory beside this repository |

A library whose input is missing is left out with a message, and `manifest.json` lists it under `skipped`. The build
does not need it: `symbols.txt` has the names already. After adding an input, delete `build/signatures/x86` to
generate the pack again. Use `--require-all` when `symbols.txt` is to be updated, since a smaller pack finds fewer
collisions.

A signature holds every byte of its function that no relocation covers: the pack is a copy of the library's code.
Commit the generator, never the pack.

dtk tests a signature only against functions of the same size, so each function gets one of its exact extent, switch
tables included, and one padded to 16 bytes. dtk's raw output also gives wrong names and makes the second split
differ from the first. `tools/signature_curation.py` therefore drops:

- a pattern that functions with different names share, over all libraries together;
- a pattern with fewer than 8 bytes that no relocation covers;
- a relocation with an addend, or one to a label, a nameless or a compiler-numbered symbol (`$T`, `$L`);
- a relocation the object does not have (dtk guesses one for a call to a `__finally` block);
- a relocation from open-source code to a CRT function: qhull's `fprintf` and `fputs` are Lionhead's own in `white`;
- a relocation from open-source code to a trivial function: `/OPT:ICF` may have kept another library's copy.

The first split after a change to the pack renames symbols, and the next one or two still add names. Split until
`symbols.txt` stops changing, then commit it.

A function keeps the size it had as `fn_<address>`, which can include the padding after it. In a unit that is compiled,
set the size to the function's own extent, or objdiff counts the padding as a difference. Then run
`tools/decomp-regress.py --refresh`: Ninja does not regenerate the report when only the split objects change.

## Open-source units

`white` links 40 units of three unmodified releases, compiled from `src/`. `configure.py` takes their compiler and
flags from the recipes in `tools/oss_libraries.py`, not from the module's own flags.

| Library | Directory | Units | Rule | Release archive (SHA-256) |
|---|---|---|---|---|
| libogg 1.1 | `src/ogg` | 2 | `cl` | `libogg-1.1.tar.gz` (`01453d561255b5fcb361997904752860e4f8c6b9742f290578a44615fcc94356`) |
| zlib 1.1.3 | `src/zlib` | 12 | `cl` | `src/zlib/zlib-1.1.3.tar.gz` |
| libjpeg 6b | `src/jpeg` | 26 | `cl6` | `jpegsrc.v6b.tar.gz` (`75c3ec241e9996504fe02a9ed4d12f16b74ade713972f3db9e65ce95cd27e35d`) |

- `src/jpeg` holds the library's `j*.c` and `j*.h`, `jconfig.vc` and `README`. The build copies `jconfig.vc` to
  `build/<version>/include/jconfig.h`, as IJG's `install.doc` directs.
- zlib's `crc32.c` and `gzio.c` are not in `white`: the image holds neither their code nor the CRC table.
- **Dropped functions.** The original link dropped unused functions (`/OPT:REF`), and the build links with
  `/OPT:NOREF`. `tools/strip_dead_comdats.py` takes them out of each folded object before the link, by the names the
  unit's split object has. objdiff reads the object from before the fold, where they still show as extras.
- **Switch tables.** A function's size covers its jump tables. VC 7.1 functions also need a `type:label` row at each
  switch target and table, or objdiff stops at the jump; VC 6.0 functions must not have them, since objdiff then cuts
  the function at each one. `_read_markers` counts one trailing `nop`, which objdiff reads as part of its byte table.
- **Folded functions.** `/OPT:ICF` merged identical functions of libjpeg and other code. `symbols.txt` names the copy
  the image kept after the function there, and the other names are `alias` labels. A static function folded onto
  another unit's copy is also listed in `WHITE_STATIC_FOLDS` of `configure.py`.

## Library objects

`config/<version>/[<module>/]lib_objects.json` lists the archive members a module links. For each one, the build:

1. extracts it with `llvm-ar p` to `build/lib/<library>/`;
2. adds it to `lib_objects:` in the generated `build/<version>/<module>/config.yml`, which is the file dtk splits;
3. folds it with `dtk coff fold`, so COMDATs the image keeps in another unit become references to that copy;
4. links it in place of the split unit `lib/<library>/<member>.obj`.

The members are not in `objdiff.json` or the progress report: they are not decompiled code, and the module's SHA-1
proves them.

Folding also gives a member's empty sections byte alignment. MASM members have an empty 16-aligned `.data`, and the
linker would pad for it a second time: the original padding is already in the split data.

### Adding members

```bash
python tools/place-lib-objects.py --module white --vc71 <toolchain>            # report
python tools/place-lib-objects.py --module white --vc71 <toolchain> --apply    # write splits, symbols, list
```

The tool accepts a member only if its functions are back to back in object order, every byte outside a relocated
field equals the image, and every relocation leads to the same address for the same name in all accepted members.
It prints the reason for each member it skips:

| Reason | Meaning |
|---|---|
| ambiguous | The same bytes are in the image or in the library more than once, and no accepted member calls it by name. |
| has .bss | The module's `.bss` start has to be moved first. |
| not reached by any relocation | Initializer tables or data that only the linker's section order can place. |
| disagrees | A name would be at two addresses: usually a member the original link took from elsewhere. |

Members of which `/OPT:REF` kept only a part are not reported: the modules link with `/OPT:NOREF`, so the dropped
functions would come back.

After `--apply`, an undefined symbol in the link has one of these causes:

- `__fltused` is referenced without a relocation. If `fpinit.obj` is not listed, name the data word `0x9875`.
- Code compares with the end of a table, and a library object's data starts there. Add an `add_relocations:` entry
  that names the table and the addend.
