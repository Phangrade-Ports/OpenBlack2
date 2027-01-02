# Library signatures and library objects

Both features read the VC 7.1 (13.10.3077) static libraries from the toolchain. `tools/lib_archive.py` pins each
library's SHA-256. No `.lib`, `.obj` or signature is committed.

## Signatures

`tools/gen_x86_signatures.py` runs `dtk coff sigs-lib` on `libcmt`, `libcpmt`, `oldnames` and `uuid`, and writes
`build/signatures/vc71_crt/`. Ninja runs it before the first split. The last two libraries hold no code, so they
give no signatures.

A signature holds every byte of its function that no relocation covers: the pack is a copy of Microsoft's code.
Commit the generator, never the pack.

dtk's raw output gives wrong names and makes the second split differ from the first. The generator therefore drops:

- a pattern that functions with different names share;
- a relocation with an addend, or one to a label or a compiler-numbered symbol (`$T`, `$L`);
- a relocation the object does not have (dtk guesses one for a call to a `__finally` block).

The first split after a change to the pack renames symbols, and the next one or two still add names. Split until
`symbols.txt` stops changing, then commit it.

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
