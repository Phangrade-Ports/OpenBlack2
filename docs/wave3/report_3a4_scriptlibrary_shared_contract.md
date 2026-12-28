# 3A-4 · ScriptLibrary shared ABI and symbol evidence

**279 of 2,157 previously unnamed primaries have supported name proposals** (69 strong, 210 likely). Another 3 have candidate names only. Of the remaining 1,875, 50 have a candidate EXE body without a safe name and 1,825 remain unmatched. The 282 proposals comprise 239 Lionhead and 43 zlib entries. Prior labels, including 48 VM handler roles, are outside this count. No new proposal is graded proven.

**The static evidence leaves the full pilot gate open.** All nine requested regions were tested. Six have retail EXE tables with 60 of 60 matching slots. The two script destructors and six VM list address points have Mac and debug evidence but no class-specific retail EXE table. Of 69 zlib entries, 55 have distinct EXE body matches. Compiler switches for the DLL cannot be uniquely inferred from the binaries.

## Coverage and comparison semantics

- `scriptlibrary_crossmatch_v12.tsv` has 3,379 unique rows in RVA order. Entries with a parent were excluded. Per-group counts agree with the clean-room TU map. Original roles and decimal spans are unchanged. Input grade `unnamed` is represented by `unmatched`. The last grade describes the cross-match or retained export/import identity. A blank proposal leaves the prior role intact. Evidence records DLL entry confidence and EXE start status separately.
- 585 rows select an EXE VA and 454 record an existing Mac symbol. These counts overlap. 573 EXE pairs pass the DLL fixed-byte comparison. The other 12 are GameText-family semantic comparisons. A VA is a counterpart or candidate, not an ownership claim. Folded or duplicated bodies can have several owners. Mac names describe counterparts, not Windows calling conventions.
- Comparisons use the DLL primary span with trailing breakpoint fill stripped. Ignore HIGHLOW relocation operands and external rel32 transfers to known entries. Index EXE starts by fixed runs, then compare every unmasked run. Prefer equal extents and local module context. Short stubs need independent evidence such as a slot, an import or a wrapper. An extent mismatch is marked. Zero fixed bytes means no accepted byte comparison. Absolute data addresses, IAT slots and relative calls are not implicitly proven by masked equality.
- Mac i386 nlist symbols, segment mappings, raw pointers and external relocations resolve the tables, including zero-filled on-disk entries. Mac vtable VAs denote the symbol base. Callable slot 0 follows two 4-byte words. Windows addresses denote the first callable pointer. The contract lists 24 interface rows, 11 diagnostic rows and 68 slot rows. Blank deltas indicate no paired retail site. `unobserved` means no verified counterpart in the allowed evidence.

## Slot reconciliation

| DLL RVA | Retail interpretation | Positions | EXE VA | 1087 RVA |
|---|---|---:|---|---|
| 0x00052790 | ScriptCompileInfo | 1 | unresolved | 0x0010a924 |
| 0x00052a30 | LHVM::VMScript | 1 | unresolved | 0x0010b3e8 |
| 0x00052920 | Six independent LHLinkedList specializations | 6 | unresolved | 0x0010bd50 |
| 0x00057804 | LHLinkedListBase | 1 | 0x00d0a9c8 | 0x001121b0 |
| 0x000563f0 | LHOSFile | 3 | 0x00d06208 | 0x00110e18 |
| 0x000566ec | LHFileCoreBase | 14 | 0x00d06268 | 0x001118f4 |
| 0x00056768 | LHFileCoreMM | 14 | 0x00d062b8 | 0x00111930 |
| 0x000567b4 | LHFileCoreNormal | 14 | 0x00d06304 | 0x0011196c |
| 0x000567ec | LHFileCoreZlib | 14 | 0x00d0633c | unobserved |

Each of 68 DLL targets matches the corresponding v1.0 target on fixed bytes. The 60 EXE slot comparisons cover 44 distinct DLL targets because pure and inherited methods recur. The EXE has RTTI for LHFile at 0x00c67b9c, a separate one-slot interface. None of the six paired tables has an immediately preceding valid class locator. Their evidence comes from constructor stores, slot order, Mac symbols, shared callees and body comparisons. For example, 0x009a81e4 and 0x009a81f2 reference the base list table. The word before the Zlib table is the Normal table's final target. Treating the two as a 28-slot class would erase a constructor boundary.

Mac VMScript typeinfo identifies ScriptCompileInfo as its base. The two MSVC deleting destructors correspond to D0, with D1 also present on Mac. Six constructors independently store pointers at 4-byte intervals in [0x00052920, 0x00052938). Each returns the address of the head field at 0x8 through its sole virtual method. The same split occurs in 1087. The specialization assignments use the six list globals and their callers. Their order is ScriptCompileInfo pointer, VMScript pointer, unsigned long, ArgumentTypeCheck pointer, VariableTypeCheck pointer, VMTask pointer.

1087 has 48 comparable positions after following incremental-link jumps. Base, MM and Normal each retain slots 0 through 10. Debug slot 11 is GetFileData. MM returns its pointer at 0x28 and Base returns a null pointer. Retail inserts IsZlibCore at 11, moves GetFileData to 12 and appends Dump at 13. MM GetFileData reads 0x128 in retail. IsMMFile remains slot 10. Mac relocations resolve both boolean predicates and Dump. The retail Zlib backend implements both predicates as true. Its OpenFromCore calls uncompress and Close calls compress. No Zlib table was established for 1087. These are build-era differences. A DLL-only layout guard would conflict with the two retail images.

## Exports, dispatch and storage

All 57 PE code exports retain verbatim names and ordinals. The sole data export **?nSCRIPT_LIBRARY@@3HA**, ordinal 10 at RVA 0x00094494, lives in the contract so the function table has no synthetic primary. Use SCRIPT_LIBRARY_EXPORTS only at the public boundary. It represents an export/import convention, not a recovered preprocessor spelling. The EXE's ScriptDLL::GetAPI uses GetProcAddress for 43 names. Lookup sites appear in evidence, never as copies of the exported code. No wholesale static import of the DLL's internal classes is established.

Keep shared declarations free of definitions that construct objects or register callbacks. Each image owns its log TLS and properties, string pool, file manager, and text state. The DLL owns its VM globals and list initialization. Preserve class-static qualification and one definition per image to avoid extra _$E initializers.

All 48 opcodes agree by position with Mac dispatch. The DLL stores 36 direct entries and fills the remaining 12 at startup. Slots 38 through 47 resolve to TAN, SIN, COS, ARCTAN, ARCSIN, ARCCOS, ARCTAN2, SQRT, ABS and FORCE_JUMP. Mac VPUSH, VPOP and VINTCAST distinguish handlers from public stack APIs.

| Retail RVA | Entry | Debug body RVA | Retail direct target RVAs or result |
|---|---|---|---|
| 0x00004420 | Version | 0x00074bd0 | returns 12 |
| 0x00007350 | GetTaskInformation | 0x0007c840 | 0x0000ac50 |
| 0x000073c0 | GetNumTasks | 0x0007ca60 | tail 0x00007b80 |
| 0x000073d0 | GetTaskIDFromIndex | 0x0007cab0 | 0x00007b80, 0x0000aae0 |
| 0x00007450 | GetNumVariables | 0x0007cb20 | 0x00008ab0, 0x0000ac50 |
| 0x00007500 | GetVariableInformation | 0x0007c930 | 0x0000ac50 |

The five interrogation exports are MSVC instance methods. In row order after Version, their results are bool, long, long, long and bool. Argument byte counts are 8, 0, 4, 4 and 12. Version returns an integer with a plain return. The x86 return sequence alone does not distinguish zero-argument caller and callee cleanup conventions.

## zlib 1.1.3

All 69 DLL spans in [0x000333e0, 0x00039170) were checked against the 12 allowlisted upstream modules and the EXE ranges within [0x00923ee0, 0x00929f84). The EXE gap [0x00924050, 0x00924bb0) includes file backends. The DLL's deflate.c starts at **0x00033c70**, one entry earlier than the prior TU grouping. The INIT_STATE check, dictionary pointer, Adler update and upstream deflate.c line 291 identify deflateSetDictionary.

| Module | DLL | EXE fixed matches | No distinct EXE match |
|---|---:|---:|---|
| uncompr.c | 1 | 1 |  |
| compress.c | 2 | 2 |  |
| inflate.c | 8 | 5 | inflateSetDictionary, inflateSync, inflateSyncPoint |
| deflate.c | 17 | 13 | deflateSetDictionary, deflateCopy, read_buf, deflateParams |
| infblock.c | 6 | 4 | inflate_set_dictionary, inflate_blocks_sync_point |
| adler32.c | 1 | 1 |  |
| zutil.c | 4 | 2 | zlibVersion, zError |
| trees.c | 21 | 18 | tr_static_init, _tr_tally, bi_reverse |
| infcodes.c | 3 | 3 |  |
| inftrees.c | 4 | 4 |  |
| infutil.c | 1 | 1 |  |
| inffast.c | 1 | 1 |  |

The 55 equal-length matches cover 20,416 fixed bytes of 21,364 body bytes. Of these, 24 bodies are identical without masking. All 111 internal direct transfers resolve to paired functions, five absolute callbacks point to paired functions and 42 local pointers retain their offsets. Three external direct targets match calloc, free and the security-cookie checker. The remaining masked data references were not used to claim full relocation identity. All 69 v1.0 bodies match at the corresponding RVA plus 0x1310. The single ret at 0x000363c0 is only a candidate for tr_static_init. Its position and the upstream empty STDC branch are compatible, but the byte is not distinctive.

The EXE range metadata specifies VC7.1 /O2 /G7, with zutil.c inferred there. The upstream version literal, 56-byte stream argument, normal longest_match implementation, default calloc/free path and compression strategies support that comparison. No compiler was run. The 14 entries without separate EXE matches have upstream source anchors and v1.0 comparisons only for Windows code. No independent flag proof or whole-archive identity follows.

## Source-line evidence

| Site | DLL 1.2 | DLL 1.0 | 1087 | EXE 1.2 | Mac |
|---|---|---|---|---|---|
| LHGenLog · RawLogT | 535 | 534 | 534 | 535 | 539 |
| LHGenLog · LogErrorCodeT | 337, 338 | 336, 337 | 336, 337 | — | 338, 339 |
| LHGenLog · LogWin32ErrorT | 616 | 615 | 615 | — | 620 |
| LHAssert · CallAssert | 486 | 486 | 486 | — | 493 |
| GameText · initialization | — | — | 483 | — | — |
| GameText · random symbol | — | — | — | 485 | 493 |
| LHOSFile | — | — | 463, 499 | — | — |
| LHParser | — | — | 21 sites | — | — |
| scriptmachine | — | — | 115 sites | — | — |

The contract records each recovered line and operand address. PE pairs use a pushed path plus immediate or a debug line-base load and add. Mac pairs use call/pop-relative path operands with outgoing stack arguments. The two error paths converge on one Mac path reference. A dash indicates no paired line recovered. The only directly comparable retail line delta is zero at RawLogT. The four log sites consistently moved by one line since 1.0 and 1087. The Mac offsets vary by site. Neither whole-file identity nor a general DLL-specific source guard is established. The parser's enum string anchors token dispatch, while the full enum parser is a caller.

## Static provenance

| Image | SHA-256 |
|---|---|
| DLL 1.2 | `f9670f04b8d4cf435cf71397927a17fa6dba0351a2596fdeb8723453600e84b3` |
| DLL 1.0 | `dcc9f306b3a4555d4ab9a8908434596e26182d67be5389f4a0df1a5f6b1f3107` |
| DLL 1087 | `1d288628d070cff4d53881cef00bfc3ea419f678213f8a3fa4792a4500c713d0` |
| EXE 1.2 | `960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821` |
| Mac 1.0.1 i386 member | `d6fcb451884015d5aaccca267e094cbd2d1081b647b87983b5a813bba7899400` |

The only TSV inputs were the clean-room exports scriptlibrary_functions, scriptlibrary_tu_map, function_list_v12, function_names_v12 and library_ranges. The Mac member was read in memory. No game code was run or produced.
