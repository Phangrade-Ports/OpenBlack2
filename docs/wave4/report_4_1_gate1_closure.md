# ScriptLibraryR.dll · retail 1.2 · Gate 1

**Two gates pass, two remain on hold and one is partial.** The binary supports a precise pilot ABI and a reproducible zlib profile. It does not uniquely identify all historical project settings or all shared template types. Static PE, Mach-O and COFF analysis only. Only compiler and linker tools ran. No game image was executed, no game source or build setup was created and no game relink was attempted.

| Gate | Result | Basis |
|---|---|---|
| G1.1 Toolchain | HOLD | Verified VC 7.1 controls, EH graph, SafeSEH, GS and RTTI ownership. Unique LH optimization, exception model, PCH and link settings remain open. |
| G1.2 Archives | PASS | 69 of 69 zlib functions, 43 of 43 allocated data contributions, 12 of 12 modules, 293 of 293 relocations. Existing 462 proven CRT placements exceed 436. |
| G1.3 Shared ABI | HOLD | 68 Mac positions and 60 EXE joins from wave 3. Eight positions still lack a class-specific retail join. Missing paired line deltas remain unknown. |
| G1.4 Section coverage | PASS | 637,378 virtual bytes tiled exactly once. Coverage is a byte accounting result. Some ownership is provisional. |
| G1.5 Pilot | PARTIAL | All six exports and all transfer destinations verified. Plain Version strongly supports default C cdecl. Source-level aliasing leaves the precise declaration undecidable. |

Addresses below are hex DLL RVAs unless marked EXE VA or Mac VA. Ends are exclusive. Sizes are decimal. Raw offsets equal RVAs in the three sections. Image base 10000000.

## G1.4 · Section readback

| Region | Virtual interval | Raw interval | Bytes | Gaps / overlaps |
|---|---|---|---:|---|
| .text | 1000–5149B | 1000–52000 | 328,859 | 0 / 0 |
| .rdata | 52000–60A23 | 52000–61000 | 59,939 | 0 / 0 |
| .data file-backed | 61000–95000 | 61000–95000 | 212,992 | 0 / 0 |
| .bss logical tail | 95000–9DB04 | none | 35,588 | 0 / 0 |

The PE .data section is 248,580 bytes. File-backed zeros after the last nonzero byte at 942EB include static storage such as ordinal 10 at 94494. They stay in .data. File alignment beyond the virtual .text and .rdata ends, resources and relocations are outside this tiling.

The 3,379 primaries cover 315,124 bytes using next_rva. Union with proven CRT spans reproduces 58 gaps. Each gap has a numbered notes prefix in the map. Child labels, catch maps and SEH scopes give 3,433 bytes of function continuations and 94 bytes of CRT glue. CC accounts for the remaining 336 bytes. No unresolved bytes in those gaps. Outside them, 5018E–50196 reads the dword at argument +10h and returns, with no confirmed owner. The 22 pointer tables in .text occupy 9,340 bytes, including 1,392 parser and 805 scanner destinations. Two byte selectors add 117 bytes. No separate switch destination array was established in .rdata. The apparent pair at 563E4/8 belongs to an SEH scope.

The map separates directories, IAT and lookup arrays, RTTI, EH, literals, CRT numerical tables, zlib, startup slots and VM dispatch. The six 12-byte lists have distinct constructor stores. Parser and scanner roles use indexed accesses and adjacent anchors. Names and boundaries within these bands remain inferred. Four 1840h-stride records at 61270–67370 have no proven owner. The map retains 1,451 bytes of unassigned read-only constants and marks unresolved storage separately. Primary spans and runs to the next reference need not be original object extents.

## G1.2 · Whole-member result

VC 13.10.3077 compiled the 12 unmodified C files with /MT /O2 /G7 /GS. All 23,376 code bytes match including local switch data. Allocated data totals 8,635 input bytes and 8,551 unique image bytes after pooling. There are 38 .rdata and five .data contributions. Debug and directive records are outside the image comparison. The DLL code interval 333E0–39170 contains alignment between functions. Deflate begins at 33C70.

For each contribution, resolve the COFF symbol plus its addend. For DIR32 compare base + target and require a HIGHLOW at the same field. For REL32 compare target minus the end of the field. Shared definitions must agree on a single placement. Validate the full bytes and the complete HIGHLOW set, including local labels, callbacks, CRT calloc 3E7E4, free 3A7A7 and cookie references. The flag TSV records hex offset, A for DIR32 or R for REL32, then target RVA. Totals are 166 absolute and 127 relative sites. This proves resolved image contributions, not identical timestamps, debug records or historical object files.

At 363C0, trees.obj section 5 defines static _tr_static_init as C3. It follows zcfree and precedes init_block at 363D0 with 15 CC bytes. The full ordered member identifies the otherwise nondiscriminating return. No independent incoming reference was needed. The only /O2 /G7 difference without /GS is gen_codes at 37700. The protected version reads 93010 and checks at 37785. /Ox /G7 /GS alone misses inflateInit2_. Adding /GF /Gy also resolves all 112 contributions. Plain /O2 and /Ox each match only 21 fixed-byte bodies. The two successful profiles preclude a unique command-line claim.

The allowed wave 3 placement ledger supplies 458 libcmt and four libcpmt spans, 187 members and 84,368 bytes. These counts were recomputed from proven DLL rows. The CRT archives were not independently recompiled.

## G1.1 · Compiler evidence

The PE load configuration at 5D740 points to cookie 93010, initial BB40E64E, and 117 SafeSEH entries at 5DA90. Four runtime handlers are 3B4F0, 3B5F2, 3B82C and 3DAD4. Each of the other 113 stubs loads a separate 28-byte 19930520 FuncInfo. There are 206 states, 120 non-null action references to 118 distinct action bodies, 32 functions with tries, 43 try records and 43 catch records. State counts 1 through 8 occur 71, 16, 12, 9, 2, 1, 1 and 1 times. The TSV gives previous states, action ranges excluding trailing CC, try bounds and catch handler addresses. The EH magic alone cannot identify a switch.

| Band | Primaries | Canonical EBP | Cookie operands | Calls to 3AF5A | FuncInfo |
|---|---:|---:|---:|---:|---:|
| LH game / VM | 968 | 7 | 9 | 10 | 35 |
| generated parser / scanner | 23 | 0 | 4 | 4 | 0 |
| LH files / log including thunks | 1210 | 27 | 21 | 30 | 72 |
| zlib | 69 | 0 | 1 | 1 | 0 |
| LHLib | 120 | 2 | 1 | 2 | 4 |
| CRT / C++ runtime | 611 | 167 | 51 | 42 | 2 |
| glue / startup | 378 | 0 | 0 | 0 | 0 |

The frame count tests only leading 55 8B EC. Naked, leaf and custom prologues confound /Oy inference. The 89 direct checks include multiple exits and do not count protected functions. All four generated-band checks are parser-side. Scanner silence cannot establish a switch. The 43 TU rows retain the research bands with the corrected deflate boundary.

The four early distinct targets are 27C0, 2D20, 2C820 and shared 27B0. Their three locator-backed tables at 5780C, 57818 and 57824 identify std::logic_error, std::length_error and std::out_of_range. The other six identify std::bad_alloc, exception, bad_cast, bad_typeid, __non_rtti_object and type_info. All nine are standard library or runtime classes. None establishes RTTI for Lionhead or generated code. The nine non-COL regions are consistent with an LH /GR- profile.

Tiny VC71 controls used a polymorphic local with destructor, extern C calls, try/catch, an escaping 48-byte buffer and repeated literal. /GX and /EHsc produced the same section and relocation digest. /EHa retained three records with 1, 3 and 1 states where synchronous controls eliminated them. /GR added one COL. /GS added a cookie load. This build warns D4002 on /GS- and retains protection, so omission was the actual negative control. /Oy- introduced three canonical frames. /O2 and /Ox differed in code grouping and literal pooling, while /Ox /GF /Gy reproduced /O2. Wave 3 observed mixed PCH ordering. A no-PCH pilot with /MT /O2 /G7 /GS /EHsc /GR- is a test profile only. Neither a forced PCH nor historical folding and label choices follow from the sample.

## G1.3 · Class identity

The ABI_slot records re-read the nine focus positions from retail and 1087, following incremental jumps, and the Mac 1.0.1 i386 nlist, pointers and external relocations. The Mac 1.0 symbol set corroborates the methods. The two Mac deleting destructors at 1AD2A0 and 1AFE2A occupy Itanium slot 1. The six head accessors resolve by external relocation. DLL 57804 is already paired with EXE VA D0A9C8, with _purecall at AD4B01 and stores at 9A81E4 and 9A81F2. It is outside the unresolved eight.

Masking HIGHLOW and five-byte call/jump fields across EXE .text finds no full constructors for 72C0 or DF00 and no BC70 derived destructor. Both scalar deleting wrappers have 612 generic hits. The sole 7300 destructor hit, VA 865090, installs CF50E4 with multiple pure slots. It fails the one-slot layout. No EXE type spelling for ScriptCompileInfo, VMScript, LHVM, VMTask, ArgumentTypeCheck or VariableTypeCheck was found.

The six DLL list constructors share a 21-fixed-byte pattern. EXE VA 60BE10 installs C7D9E8, whose locator names LHLinkedList<LHPlayer*>. VA 862730 installs CF50E0 without a locator. Both slots point to 86E960. The four-byte accessor pattern occurs 13 times. No unique VM identity follows, including for unsigned long. The six corresponding use bodies A880, B6D0, AB80, A5A0, A500 and AC50 have zero full masked hits. The eight types are observed in the DLL and Mac, with no proven EXE mapping or proof of absence. RawLogT remains the only paired retail line, delta zero. Keep public exports separate from image-local VM state.

## G1.5 · Pilot ABI

Version is plain ordinal 58, B8 0C000000 C3. The debug EAT has plain ordinal 57 via 594E4 to 74BD0, no ECX input, result 12 and bare RET. EXE VA 735D43 loads GetProcAddress from C1216C. The name CAD3D0 is pushed at 735FE0, looked up at 735FE6 and stored in +B4 at 735FEA. Calls at 7361C3 and 7361C9 pass no arguments and do not restore ECX. VA 736480 tail-jumps through that slot. This supports a free function with no required this pointer. A VC71 /DLL /NOENTRY /NODEFAULTLIB /OPT:REF /OPT:ICF /SAFESEH control exports cdecl Alpha as Alpha and stdcall Beta as _Beta@0, both at RVA 1000. Default naming therefore selects cdecl for a pilot. A DEF alias can erase the difference. The zero-argument machine ABI cannot prove a unique source convention.

All five decorated QAE methods are __thiscall. In RVA order the cleanup widths are 8, 0, 4, 4 and 12. Rel32 decoding gives 7355→AC50, 73C0→7B80 (tail), 73D0→7B80, 73E4→AAE0, 7459→8AB0, 7462→AC50 and 750A→AC50. The sole HIGHLOW is 756A→945FC. The TSV records both EAT ordinals, debug jump targets and body sizes, excluding alignment. No synthetic game implementation was compiled.

## SHA-256

Inputs are listed by path, with compiler include files from /showIncludes. The Mac ZIP member is read in memory. Generated control sources are identified by digest. TSVs are hashed after UTF-8, LF, ten-column and interval readback. The final report hash is supplied separately to avoid self-reference.

```text
f9670f04b8d4cf435cf71397927a17fa6dba0351a2596fdeb8723453600e84b3  D:/BW2/Game/PlugIns/ScriptLibraryR.dll
1d288628d070cff4d53881cef00bfc3ea419f678213f8a3fa4792a4500c713d0  D:/BW2/Research/Windows_Prototype_1087/ScriptLibraryD.dll
960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821  D:/BW2/Research/Windows_v12_Merged/white-merged.exe
ec25e7e0cfb6ef4bc2e1dfb9e77e22b29f4398955b16c1cea3f190472c86f31d  D:/BW2/Research/Mac_Retail_Extracted/Black & White 2/Black & White 2 Loader.app/Contents/Resources/Black & White 2.app/Contents/MacOS/Black & White 2
ccea8f3e78e099682727fad5c374f63fc393a1a9056b281796811484f0927f9b  D:/BW2/Research/Black_White_2_v_1.0.1.zip
6a535c664f839e5c8f451f6d727ebc1f51d48b7724cc683bc04841fce16fbaf8  D:/BW2/Analysis/analysis_scriptlibrary_prep.md
b29004f53bf40fd620088e05487533ed19192598600500559f7816138326e63f  D:/BW2/Analysis/cleanroom_export/scriptlibrary_functions.tsv
e1caec8e6a554f02944baf94952a3b2af73639a19526cda6debabeb4c9e1c54d  D:/BW2/Analysis/cleanroom_export/scriptlibrary_tu_map.tsv
858d7a58ca1f334cb28a96f197617de7164aa649bfaf1ebee43491fe01639a17  D:/BW2/Analysis/wave3/crt_sdk_placements_v12.tsv
304eb509d75e3d160542489f2d5d4531ca2cf8653360c4d4b70970b4fd143b44  D:/BW2/Analysis/wave3/subsystem_flags_v12.tsv
7ae38fd0c807a12d6a2ca3bffe7b4dd50c1703578dbed53256e93b44315b8f00  D:/BW2/Analysis/wave3/scriptlibrary_crossmatch_v12.tsv
9c079ba554a9312550818182fa51fb072cec7ee24e80b813715f00874010615c  D:/BW2/Analysis/wave3/shared_lh_headers_contract_v12.tsv
9b95c9540bdcddc2da8c89b409683235ea5a14ee8dd77307d77d69c7b8735805  D:/BW2/Analysis/wave3/report_3a3_vc71_flags_icf_pch_spec.md
d638d669b3563b06ec84045af6500678e3105642260b365fc7fd641e0504aceb  D:/BW2/Analysis/wave3/report_3a4_scriptlibrary_shared_contract.md
5cf4275d02e9a213685f505f7d0a1fae8b908e8a2363cc2d9fbc5f648be0b56d  D:/BW2/Analysis/wave3/report_3b3_repo_architecture_and_gates.md
cc1d576d131bd30077faee75ff994da2fc051a54de77684eef475c2d6099a69f  D:/BW2/Analysis/wave3/split_generator_spec_v12.md
2ecf86a3edfd3deae498e08298e210e984537ce9e11759930561e43f40bd2515  D:/BW2/Toolchain/VC71_3077/bin/cl.exe
11f452af93f8e686b36b348763b33d32ae2766f1b0c360a447053bf44ec50fcc  D:/BW2/Toolchain/VC71_3077/bin/c1.dll
353f3d5dcd050b876e1c044b99c4bf47958d255f395a4919f406a19921be4dfa  D:/BW2/Toolchain/VC71_3077/bin/c1xx.dll
bcd28f39b1798b07989c30a1df471cf87fc20e3802d130901a08f83800e6b81e  D:/BW2/Toolchain/VC71_3077/bin/c2.dll
0d5f9712d0da843d787bf4ce4e678abc6b737940996706b2c86101eac9df3e3c  D:/BW2/Toolchain/VC71_3077/bin/link.exe
8094af5ee310714caebccaeee7769ffb08048503ba478b879edfef5f1a24fefe  D:/BW2/Toolchain/VC71_3077/bin/msvcr71.dll
df96156f6a548fd6fe5672918de5ae4509d3c810a57bffd2a91de45a3ed5b23b  D:/BW2/Toolchain/VC71_3077/bin/msvcp71.dll
85ebd7dcbe1b9fa756f23e5f811d7dfeccdac0de14271f2c18affbf918d8cb79  D:/BW2/Toolchain/VC71_3077/bin/mspdb71.dll
3532292dedef8e54cd1d4e897ddc51cf98e1ebbcec09035707ab538d15a42bad  D:/bw1-decomp/src/zlib/uncompr.c
7d9d3260797d86223ebff944ac3d3459fd84eb4086d6ed849b3dc97405c56f1e  D:/bw1-decomp/src/zlib/compress.c
cd401ddd3422846a923429eba83df7677a0cb6c6ad2e94596100c5134923f215  D:/bw1-decomp/src/zlib/inflate.c
5b0d9590eaa17f44ddf32d9b4fe7af754aa7015555f450401f0e9997b98ec5ed  D:/bw1-decomp/src/zlib/deflate.c
84ae93605531edd26357e39bb30e130f79c226e17754236b65f2dafa27f85133  D:/bw1-decomp/src/zlib/infblock.c
ee7f59dfcf9fe1fc2441f2ada7d22656333810cba2493d5868ec98206de0bb36  D:/bw1-decomp/src/zlib/adler32.c
32d9ef769e323d48927fd2c790b3e2036079cf9d511897b49e74eca0874c10b5  D:/bw1-decomp/src/zlib/zutil.c
61badeae4440d0d28e71309ed9c0850daaf8e99da3dab46ccf34770a788322f0  D:/bw1-decomp/src/zlib/trees.c
165b28451c944c28bf43e2ba76649ba7ca47d510c68c9f5c8c2b599ee21850f1  D:/bw1-decomp/src/zlib/infcodes.c
c46274fda54343b87c1dfb840de27641240e20a6a5afb694b1ac796383cf4940  D:/bw1-decomp/src/zlib/inftrees.c
3b470739e9b068ce62c3e91f23d2f6128249dad6aa60866993c6beb828651327  D:/bw1-decomp/src/zlib/infutil.c
a289635ee4f104c7d892568de24cee00cd658503608b3ade4173fa313ad62440  D:/bw1-decomp/src/zlib/inffast.c
034cbef025a0b9f0376bd403e7265cfc8e48524a61a1d8558a50896bb5bf2a17  d:/bw1-decomp/src/zlib/deflate.h
106568d39deab46ce948b43b5d644e08ae5a6a5a448907de0fe79586cc8713d9  d:/bw1-decomp/src/zlib/infblock.h
d653348f280e5dd744a041b647670d67304f511fce0e8a35df66c55f15083bb9  d:/bw1-decomp/src/zlib/infcodes.h
995356c2998fe7a178f17e420494b2457a3beed9dae68c2962fa97727e5ca3f4  d:/bw1-decomp/src/zlib/inffast.h
cc65861871b1552d5769cea8b6eb5dcdd4b5e151b32aa6a7d376cacce9268c83  d:/bw1-decomp/src/zlib/inffixed.h
49ca85bb211bfeb5183d05cfe3bbb53a6e8709fa0b67545dcc6d1f5987455c87  d:/bw1-decomp/src/zlib/inftrees.h
0a7cf77514ba641e679327874a8e38a59a7f57406c3420d0448ffd245c0d25c6  d:/bw1-decomp/src/zlib/infutil.h
4272f38a89ac7cc668ade59847fc1061b55c4f738d809c29cda0949d5bb06414  d:/bw1-decomp/src/zlib/trees.h
3e5b326d96e5549e075d1cb50ebc07aba95348fa84b312f163e52afac35e199f  d:/bw1-decomp/src/zlib/zconf.h
7a13097001709cf69d7f1b7649fb6e93672164d92672b6f7b25fd43d3f220e49  d:/bw1-decomp/src/zlib/zlib.h
90463dc0b6613745904e430fd127e8af942f81ba55d325ce266ca65ca7738e82  d:/bw1-decomp/src/zlib/zutil.h
a9bf2d226c4f33948b72c8eb65a4ec16a08275c25c8aa1a0dd61fc0eb3893774  D:/BW2/Toolchain/VC71_3077/include/errno.h
491ce357cd01c533b07664fb9a97403a172e277096ee58a924696c0046a96afe  D:/BW2/Toolchain/VC71_3077/include/stddef.h
64ff5e0893b39638f7f8e510b7992f8f9c9bb09c046c9747072c44b3348cf946  D:/BW2/Toolchain/VC71_3077/include/stdlib.h
b68e9db97d695655abe65dd36d9fc0f92e5bc304371eb9c8a9d2144e55eb8c37  D:/BW2/Toolchain/VC71_3077/include/string.h
68067e744d1c8ac06f9c464fb5db698025a6b9bdb3f2cc2338b00cd4373bbd35  tiny.cpp
891286861c906c1e673678b28a471bae5a95571519978479962ede0178b9fd67  names.cpp
d030dc7e3fc4c8ca4d57e2772bfc272ea286c8d1c49a50767a59905d89e94b83  D:/BW2/Analysis/wave4/scriptlibrary_section_map_v12.tsv
18f89a2d3699aff2f43539a1e5ff6a5dd1eaf359a2a29734991c02b2cf6f8d36  D:/BW2/Analysis/wave4/scriptlibrary_zlib_and_flags_v12.tsv
d6fcb451884015d5aaccca267e094cbd2d1081b647b87983b5a813bba7899400  Mac 1.0.1 zip member Contents/MacOS/Black & White 2
```
