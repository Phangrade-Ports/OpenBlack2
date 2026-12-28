# Wave 3A-3 | VC 7.1 placement, compiler evidence and image integrity

The 30 cleared intervals all have clean archive evidence. **29 have proven placements.** The remaining 31-byte interval begins with a unique 20-byte `__purecall` containing 12 fixed bytes. Its evidence stays strong. The toolchain probes rule out treating COMDAT selection, EH magic or initializer order as standalone switch detectors. A project-wide flag lock and a global PCH boundary remain unproved.

All comparisons used static files. No target or probe executable ran. Addresses are preferred-base VAs unless a column says RVA or file offset. Ends are exclusive. The tables separate start confidence from symbol attribution. Only proven placements count as hard boundaries.

## COFF placements

[measured_v12_pe] `crt_sdk_placements_v12.tsv` has 1,186 rows. White uses the low address range, ScriptLibraryR uses the `0x10000000` image base. Every row names its image in notes. Counts below cover code alone.

| Image | libcmt | libcpmt | Distinct members | Code bytes | Placed symbol checks | Disagreements |
|---|---:|---:|---:|---:|---:|---:|
| White | 581 | 34 | 272 | 117,775 | 2,102 | 0 |
| ScriptLibraryR | 458 | 4 | 187 | 84,368 | 1,280 | 0 |

[measured_v12_pe] White has 606 functions and 116,201 bytes in `[0x00ad34b9,0x00af0ac0)`, plus 9 and 1,574 bytes in `[0x00b52282,0x00b53040)`. Clipping to the 30 unlabeled skeleton rows gives 99,583 of 103,339 bytes. The remaining 3,756 bytes include padding, small bodies and unresolved aliases. `cleared` numbers the blank rows in input order from 1. Zero denotes a start outside those intervals. Never cut a matched section at a provisional skeleton edge.

[measured_v12_pe] One further proven 16-byte SDK object is `uuid.lib`, `unknwn_i.obj`, `_IID_IClassFactory` at `0x00d061f8`. White totals 616 proven, 2 strong and 62 candidate rows. The DLL totals 462 proven, 1 strong and 43 candidate rows. `_c_rgodfDIMouse` at `0x00ad42d0` is 112 bytes of data in code. Three relocations agree with X/Y/Z axis GUIDs. Four copies of `dilib1.obj` match across dinput and dinput8 in the two SDKs. Archive choice remains open. The other strong White row is `purevirt.obj` at `0x00ad4b01`, ending at `0x00ad4b15` before 11 fill bytes. Its call agrees with `__amsg_exit` at `0x00ad8f5a`. The DLL counterpart is `0x1003e263`.

[measured_v12_pe] The search used both 3077 CRT archives, 209 top-level Platform SDK libraries and 15 April 2005 x86 libraries. Across 21,097 members the `obj_match.py` parser yielded 9,827 eligible code patterns. An index of the first four bytes of each longest fixed run accelerated the full-image search. Every unmasked run had to match after trimming unrelocated trailing CC/90. The only extra short-pattern test was `__purecall`. A separate GUID scan checked aligned, relocation-free 16-byte initialized SDK sections against raw-backed rdata and data, excluding string COMDATs. It does not inventory arbitrary SDK data. Generic D3DX template and codec coincidences outside the runtime regions do not establish archive ownership.

[measured_v12_pe] Initial one-site, one-member CRT sets were 578 and 436. For each DIR32 subtract the object addend, and for REL32 also add the VA after the operand, modulo 2^32. Constrain external names globally per image and local symbols by member, section, name and value. Prune contradictions against established destinations, direct named imports and referenced string bytes. Accept only surviving unique assignments. The final `obj_match.check` counted 5,054 and 3,429 relocations overall, with 951 and 703 other symbol keys and zero split resolutions. `reloc_checks_passed` counts references to placed definitions, so zero is possible. Single unresolved references do not count as checks. All proven rows passed fixed-byte, uniqueness, interval disjointness and skeleton `cpp_operands` exclusion checks. Candidate names separated by pipes are alternatives with representative extents. Their ambiguity count records the larger of surviving choices at the site and competing sites for a choice. Stamps are COFF `@comp.id` values.

[measured_v12_pe] Identical 829-byte copies are distinguishable by independent call references. White has 7 references to `_memmove` at `0x00ad43d0` and 12 to `_memcpy` at `0x00ad8700`. DLL counts are 7 at `0x1003b060` and 13 at `0x1003eca0`. At `0x00ad4f7d` the narrow COMSPEC, /c, command.com and cmd.exe strings resolve the system/wsystem tie.

## Synthetic findings and target tests

[verified_vc71_probe] Compiler and c1xx file versions were 13.10.3077, linker 7.10.3077. Four non-game tests used x86 `/c /MT`, COFF symbols, auxiliary records, relocations, nonincremental link maps and static PE reads. No executable behavior was inferred from running a test.

### A. COMDAT folding

[verified_vc71_probe] Two unrelated classes each supplied an out-of-line virtual, an inline virtual, a deleting destructor and an addressed template specialization. Six zero-return bodies were exactly `33 c0 c3`. Results with `/GR- /OPT:REF` follow.

| Test | Out-of-line pair | Inline and template quartet |
|---|---|---|
| [verified_vc71_probe] /O2 /OPT:ICF | selection 1, both at `0x00401000` | selection 2, same VA |
| [verified_vc71_probe] /O2 /Gy- /OPT:ICF | D4002 ignored the minus, same as /O2 | same VA |
| [verified_vc71_probe] /Ox /OPT:ICF | plain .text at `0x00401070` and `0x00401080` | folded at `0x00401000` |
| [verified_vc71_probe] /O2 /OPT:NOICF | `0x00401080` and `0x00401090` | four distinct VAs |

[verified_vc71_probe] ICF folds both NODUPLICATES and ANY. In the ICF runs `??_GX` and `??_GY` were 42-byte ANY bodies at `0x00401010` and `0x00401040` with different vftable relocations. Preserve i386 COFF machine `0x014c`, 40-byte section headers, 18-byte symbols, 10-byte relocations and section-definition auxiliary selection at `+0x0e`. Packaged .text had flags `0x60501020`, ordinary .text `0x60500020`. Preserve the COMDAT key, association index for selection 5, addends and relocation targets. A fold pass must compare relocation-equivalent bodies and retain aliases to a representative. Ordinary section interiors remain separate. This is the required input contract for `dtk coff fold`. No dtk link was run.

[measured_v12_pe] Of 358 proven three-byte zero-return starts, 339 are vtable targets and 19 lack that evidence. Another 54 starts are candidates. Ordinary .text plus selectively packaged inlines under /Ox reproduces survival alongside folding. Final bytes cannot distinguish that model from disabled ICF with ordinary same-name COMDAT coalescing. Selection 1 alone cannot explain survival.

### B. PCH

[verified_vc71_probe] With `/O2 /GR /GX` the six dynamic statics were initialized amber, blue, zinc, lime, red, gray in XCU order under every mode. Without a PCH, during /Yc and on both initial and repeated named /YX builds, increasing .bss addresses were zinc, lime, gray, blue, red, amber, ignoring one intervening global. /Yu yielded amber, blue, zinc, lime, red, gray. The order was forward. Base a,b preceded Child c without a PCH. Child c preceded Base a,b with /Yc, /Yu and /YX. Base a,b preceded `??_GChild` in every case. The VC6 reverse-order and post-destructor tests do not transfer unchanged.

[measured_v12_pe] For White, 636 of 1,154 XC slots yielded one candidate zero-fill destination from a direct store or leading ECX constructor argument. For the DLL, 19 of 25 slots in `[0x1006100c,0x10061070)` did. Adjacent distinct destinations within 4,096 bytes rose/fell 395/40 and 9/6 respectively. The DLL uses the zero tail after the last nonzero raw data byte, which includes alignment. Among structurally validated RTTI tables, shared base targets within 512 bytes of a possible deleting destructor occurred before/after it in 183/65 distinct pairs for White and 3/0 for the DLL. The destructor proxy requires a flag test and ret 4 within 150 bytes. Inlining, unit boundaries and discarded duplicates confound both measures. White is compatible with /Yu. The DLL shows mixed ordering. Neither establishes a PCH or its contents.

### C. Source paths and member pointers

[verified_vc71_probe] A six-class multiple-inheritance test under /O2 /GR produced 35 RTTI records, with R0 through R4 counts 6, 9, 6, 6, 8. Section order was unchanged across 17 CLI variants with lengths 11 through 190, including 12 directory lengths also tested as actual working directories. Without /FC, `.\toyCASE.cpp` and an absolute mixed-case argument survived verbatim in `__FILE__`. /FC expanded both to lowercase absolute paths. The test found no RTTI-order need for a `cl71_paths.py` shim. It cannot exclude sensitivity in larger units.

[measured_v12_pe] White contains `E:\builds\1448.0.63122\white\Abode.cpp` and relative audio names. The DLL has `.\LHGenLog.cpp` and `.\LHAssert.cpp`. Reproduce literal argument spelling per unit. A checkout that cannot present the original path needs path mapping for those strings. Global /FC changes their case.

[verified_vc71_probe] The same test's member-pointer sizes for complete single, multiple, virtual and incomplete types were 4, 8, 12 and 16 bytes by default. /vmg yielded 16 for all four. /vmg /vms rejected incompatible inheritance with C2287. A 16-byte entry alone cannot establish /vmg.

### D. Object labels, EH and cookies

[verified_vc71_probe] With /O2 /GS /GX, two globals, a local static, try/catch and a six-way switch gave the following exact symbol families.

| Role | Measured symbols |
|---|---|
| [verified_vc71_probe] .CRT$XCU | `_$S3` and `_$S6` point at `_$E1` and `_$E4` in .text$yc |
| [verified_vc71_probe] .text$yd | `_$E2` and `_$E5` for globals, `_$E8` for the local static |
| [verified_vc71_probe] .bss | `?$S7@?1??test@@YAHH@Z@4IA`, unsigned guard, no leading underscore |
| [verified_vc71_probe] .text$x and .xdata$x | `$L400`, `__ehhandler$?test@@YAHH@Z`, `$T446`, `$T448`, `$T447`, `$T436` |
| [verified_vc71_probe] inline switch | static `$L445` at `+0x184` with DIR32 entries to `$L323`, `$L325`, `$L328`, `$L331`, `$L338` and `$L341` |

[verified_vc71_probe] Pair slots by order, bodies and exits by relocation edges, then guards by unique scope. Extend the BW1 scoped guard regex to `^_?\?\$S\d+(@.+)$`. Use address-keyed initializer names. Pair EH labels through owner and matching table structure. Reclassify internal static .text jump labels from storage class 3 to 6 without splitting the containing function. Leave associated .text$x funclets intact. Normalization belongs on comparison objects.

[verified_vc71_probe] /GX, /EHsc and /EHa all emitted `0x19930520` in a 28-byte FuncInfo. The first two had 3 unwind states and 18 bytes of .text$x, /EHa had 4 and 32. This invalidates a binary /GX versus /EHa test based on `0x19930521`. /GS referenced `___security_cookie` and `@__security_check_cookie@4`. The object had 4 bytes of .sxdata. /SAFESEH produced a 72-byte load configuration with 5 handler RVAs in the linked test.

[measured_v12_pe] White and DLL each show one cookie check pattern, at `0x00ad91a9` and `0x1003af5a`, referencing `0x01789e68` and `0x10093010`. Direct E8 counts are 219 and 89 across entire code sections. There are 1,892 and 113 mov-eax/jump stubs pointing to `0x19930520` records, with no `0x19930521` in either rdata. The DLL load configuration at `0x1005d740` points to 117 SafeSEH RVAs at `0x1005da90` including all 113 stubs. White has an empty load-configuration directory. SafeSEH cannot be established there.

## Reading the 31 subsystem rows

[measured_v12_pe] Intervals are sampling envelopes, with first listed band winning overlaps. The game subdivisions are geographic. Named clusters and exported library spans guide boundaries. 43,003 proven White function starts plus 180 separately identified JPEG-region candidates were decoded with x86-32 Capstone. Three of those candidates fall in the gaps row. The DLL sample uses 614 approximate pre-CRT spans from aligned direct-call destinations, RTTI targets and the section start, capped at 4,096 bytes and stopped at INT3, plus 462 proven CRT spans and 25 short initializer samples. DLL intervals can include several functions. Grades describe confidence in attribution and switch interpretation. No start was promoted.

[measured_v12_pe] N counts spans, A16 aligned starts, CC/90 uniform padding bytes up to the next alignment in White or trailing fill in DLL samples. The FPO proxy counts spans of at least 16 bytes lacking `55 8b ec` in the first 16. ret and retN count plain and immediate returns. cleanup counts direct calls immediately followed by `83 c4`. Member calls, stdcall and optimized cleanup prevent global /Gr classification. SS and SD count scalar XMM forms, packed collects other XMM operations including moves, MMX uses mm-register operands. x87 counts f-prefixed mnemonics. ftol2 counts decoded calls. ftolRaw and band E8 hits scan raw direct-call encodings by site. FS counts decoded fs:[0] references. EH counts push/mov references to identified stubs. RTTI counts sampled targets from validated Complete Object Locator tables. File counts are references to path-shaped literals, including possible non-macro strings. p4/p8/p12/p16 count aligned three-pointer windows by stride in data and rdata, grouped by first code target, allowing signed small intermediate fields. Vtables and ordinary callback arrays also satisfy this filter. No typed member-pointer table has been established.

[measured_v12_pe] In `[0x00401000,0x00852e30)`, 26,300 of 26,327 starts were 16-aligned, 20,216 of 20,641 long spans lacked a canonical frame, and 9,248 starts were RTTI slot targets. There were no cookie calls or C++ stub references in that sample. Scalar evidence includes 62,172 movss, 6,382 addss and 438 cvttss2si alongside 36,028 x87-family instructions. The isolated DSP interval `[0x008f1bc0,0x008fc1a0)` had 2,529 MMX and 5,836 other XMM instructions, zero scalar SS. It supplies no general /arch:SSE2 evidence. The DLL pre-CRT sample had 110 x87-family instructions, 9 ftol2 calls and no scalar XMM hits. /O1, /O2, /Ox, inline depth and processor scheduling cannot be identified from alignment or frame counts alone. Specific codec, zlib, IME, JPEG and qhull controls in the table come from the clean library ranges. They apply only to the tested subsets.

## Integrity audit

[measured_v12_pe] The InstallShield demo member was decoded statically and verified against the header size of 20,656,128 bytes and MD5 `58dfe1289a8c64e9994511ed7d8dc5f2`. Controls used SHA-256 `65130510233cfc9e53758bab8480a3cfeeb6b1043de9774ab6e066191b2bb433` and `15d959fd955a904d9990b96fe0a30ae2ea1d8de82d8ddf2e1519d25df03c710e`. The installed and Deviance comparison inputs had SHA-256 `3fea18e0a55e5c7aef18b315264c448f075c52828bafbe553f0118e61a87480d` and `773a0bf599b06654c89bd066bce250b544d303b8ca3272f7ea6cf86cbc9bc032`.

[measured_v12_pe] Merged .text equals Deviance .text. Against the installed copy, all differences fall in 26 maximal changed CC runs of at least 10 bytes and 46 changed E8 operands calling 18 distinct merged targets. Of 5,388 bytes inside the runs, 5,329 differ. The other 184 differing bytes are the 46 operands. The runs begin at varying offsets within functions. Audit VAs denote run starts. Per-row SHA-256 covers that exact span.

[measured_v12_pe] Whole function and block searches masked decoded four-byte relative control transfers and four-byte image-range immediate/displacement fields. This is a cross-build similarity test, independent of the COFF placement proof. Both controls gave 20 single-site block hits and 6 two-site hits. Two single-site rows share a counterpart, leaving 18 strong and 8 candidate attributions. Alternative addresses appear in notes. The block beginning `0x00518c59` matches in both controls even though its entire enclosing function does not. No control proves retail byte identity. The six import lists agree exactly by spelling and order across all 84 named slots. Import notes list names in slot order. Code rows give Demo first and BOTG second.

## Reversible pre-split view

[measured_v12_pe] The following deterministic, non-executed analysis view was tested in memory. Input SHA-256 must equal `960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821`. All offsets below are file offsets unless marked RVA. Record the old bytes for each write and retain the original suffix by reference to the verified input. All integer fields are little endian.

1. Keep `[0x00000000,0x013b3000)`. The removed suffix ends at `0x013dd000`. Write u16 6 at `0x014e` and u16 `0x010f` at `0x015e`. Write u32 `0x00811000` at `0x0164` and u32 `0x02028000` at `0x0198`. Keep the entry RVA `0x006d8fa3`, image base, file alignment, initialized size, checksum and surviving directory values.
2. Clear 8 bytes at `0x01e8` and 120 bytes at `0x0330`. This excludes stxt774, .name0 and .name1 and removes the 528-byte directory in .name1. It describes wrapper relocations. The canonical image carries RELOCS_STRIPPED and has no .reloc section, matching the fixed-base control model.
3. Write `2e 74 65 78 74 00 00 00` at `0x0240` and u32 `0x60000020` at `0x0264`. At `0x0250 + 0x28*i` for i from 0 through 5 write the six raw sizes 8,458,240, 1,429,504, 10,608,640, 118,784, 4,096 and 32,768 bytes respectively. These are the next raw file pointer minus the current one, using the truncation point for the last. All intervening fill was zero. Preserve virtual sizes and raw pointers.
4. For each row below require zero original lookup pointer and zero destination including terminator. Verify the existing FirstThunk RVA and ordered names. Copy exactly 4 times (slots + 1) bytes from FirstThunk to lookup, including the zero DWORD. Write the lookup RVA to the descriptor's first DWORD. File offset equals RVA in this range. Preserve the original IAT, import hints, descriptor order and zero IAT data directory.

| Module | Descriptor RVA | FirstThunk RVA | Lookup RVA | Slots |
|---|---|---|---|---:|
| ADVAPI32 | 0x0096baec | 0x00812000 | 0x0096bbb4 | 12 |
| COMCTL32 | 0x0096bb28 | 0x00812034 | 0x0096bbe8 | 1 |
| GDI32 | 0x0096bac4 | 0x00812050 | 0x0096bc04 | 4 |
| SHELL32 | 0x0096bb00 | 0x00812358 | 0x0096bf0c | 3 |
| USER32 | 0x0096bab0 | 0x00812370 | 0x0096bf24 | 59 |
| ole32 | 0x0096bb14 | 0x008126a4 | 0x0096c258 | 5 |

[measured_v12_pe] Parsing the resulting 20,656,128 bytes yielded 6 sections, 19 descriptors and 412 imports. SHA-256 was `dcb6393bc48e95819fa258475d1a8a640614725feb4653104eedde9baaef2890`. Reversing all 26 writes and appending the retained suffix restored the input byte for byte. The post-link comparison must first match the canonical view before applying that inverse. Never replace differing code from a saved input.

Split-only synthetic relocation contract, untested with dtk. Use an independent view only when validated absolute operand sites are available. Deduplicate and sort verified HIGHLOW field RVAs, group by 4,096-byte page, emit u32 page RVA and u32 block size followed by u16 `0x3000 | (site & 0x0fff)` entries and one zero ABSOLUTE entry for odd counts. Exclude relative branches, IAT name RVAs and guessed address-like integers. For a nonempty stream of N bytes append at raw `0x013b3000`, zero-pad to 4,096, and write a seventh zero-initialized 40-byte header at `0x0330` with name `2e 72 65 6c 6f 63 00 00`, virtual size N, RVA `0x02028000`, padded raw size, raw pointer `0x013b3000` and flags `0x42000040`. Set section count 7, characteristics `0x010e`, directory 5 to that RVA and N. Add padded length to SizeOfImage and SizeOfInitializedData. Remove this temporary section and restore canonical fields before hashing. No complete relocation-site inventory was established here.
