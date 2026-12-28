# BW2 v1.2 split generator and repository contract

**Design only.** The first proposed link is `ScriptLibraryR.dll`. The White link stays closed until the gates in `report_3b3_repo_architecture_and_gates.md` pass. No repo, target code, compiler run or dtk round trip is implied. Evidence labels below refer to the frozen reports by agent number. Addresses are preferred-base VAs except where explicitly marked RVA or file offset. All intervals are half-open. Sizes and counts are decimal bytes and integers.

## Input and ownership model

Use project key `BW2W120`, main link `white` (base `0x00400000`) and independent module `ScriptLibraryR` (base `0x10000000`). Keep the pilot build selectable without White. A module owns its own symbols, splits, relocations, original hash, compiler settings and export list. The module name must be identical in link steps, ICF keys and objdiff prefixes. Do not resolve one image's addresses against the other.

| Logical record | Required fields and constraints |
|---|---|
| Image | version, module, input SHA-256, canonical SHA-256, base, machine, ordered PE sections with RVA, virtual size, file offset, raw size, flags, directories, alignment, original and canonical length. Bind tool and archive identities to the input set. |
| Unit | module, unique unit key, source or archive/member or preserved span, status, tier, link index, exact source token, working directory, compiler build, ordered flags, PCH group or none, evidence IDs. Keep repeated source cores distinct. |
| Section slice | module, role, start VA, end VA, alignment, owner, physical section, link index, selection, leader, associative parent, grade, evidence. Require positive size, bounds, disjoint physical ownership and one emitter for each shared range. |
| Symbol | module, section, VA, size, spelling, type, scope, alignment, optional COMDAT, alias group, start grade, name grade, evidence. Keep aliases separately from the one canonical definition. Never promote a candidate start by naming it. |
| Relocation | module, site VA of field, width, kind, target symbol, signed addend, source bytes, evidence, action (retain, block or add). Require unique site and consistent resolved bytes. |
| Metadata edit | input hash, stage, file offset, length, old bytes, new bytes, reason. Include original suffix offset, length and hash. Reject out-of-bounds, overlapping or unexpected old bytes within each stage. |

These are future generator records. The root config belongs to White, with a module directory for the DLL. Per module the generator owns config.yml settings, symbols.txt and splits.txt. Keep one module-qualified build record per objdiff unit. Emit address-ordered relocation groups and per-module symbol lines using dtk's `name = .section:0x…; // type:… size:0x… scope:… align:…` grammar. Preserve dtk order and stable tie order. Produce a section directory then ordered unit blocks with `start`, exclusive `end` and `align` for each section. Do not join non-contiguous ranges by stretching a TU. Repeated basenames, archive members and locally numbered labels require module and owner identity. Keep uncertain symbols auto-named. Alternative names and grades stay in evidence.

For White consume the **frozen** 3B-2 skeleton and coupled slices only after their checks pass. Overlay 3A-2 physical boundaries, 3A-1 locator chains, approved CRT records and EH owners. Use 3B-1 signatures solely to annotate accepted starts. Cross-check the anchors before emitting a split. An unresolved cut remains inside one `auto_*` envelope. Select a proven `LibObject` only with exact archive, member, section, fixed bytes and relocation evidence. Preserve unresolved runtime and middleware bytes in Tier 0. Never substitute an entire archive for the ordered members of an ICF link.

- Treat `.CRT$XCU` as a physical subrange of initialized data. Preserve all sentinels, alignments and slot order. Each live slot belongs to its initializer owner. Follow registrations to teardown code, including local guards and bit masks. The full XC census exceeds the narrower XCU band.
- Place the preceding locator word with its vftable when validated. Assign `.rdata$r` R4 to its table emitter and R3/R2/R1 to the earliest actual chain emitter. R0 descriptors live separately. Name all RTTI needed for folding. Never infer a locator on an RTTI-less table. Apply 3A-1 slot extents over 3A-2 pointer runs before COMDAT sizing. End the five tables at `0x00c3f848`, `0x00c48200`, `0x00c6f514`, `0x00c84a48` and `0x00cdbc6c`. Preserve respectively 4, 4, 4, 4 and 8 adjacent string bytes as separate data, with no relocation or padding claim. Preserve secondary subobjects and adjusting thunks.
- Couple host, handler stub, `.text$x` actions, `.xdata$x` maps and catch tables by relocations. One physical owner plus aliases for folded multi-host EH. Derive the host set from all verified references, independent of the first hit. Preserve `.text$yc` and `.text$yd` initialization and termination roles, even where merged into PE text.
- White `.bss` is the virtual tail of data. Preserve 480 implicit zero bytes before `0x0178d000`. Keep `_PDATA` as 1111 audio pairs of 104 bytes, including the last two implicit zero bytes. TLS has nine virtual bytes, two originally raw. Do not manufacture initialized storage from virtual bytes. Model alignment fill separately, never as a larger object.

## White pre-split view

[measured_v12_pe, 3A-3] Reject any source SHA-256 other than `960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821` or length other than 20828160 bytes. Keep the original immutable. Validate the audit's 26 run hashes and lengths (5388 bytes, 5329 differing), 46 changed call operands (184 bytes, 18 targets), and six ordered import lists. Both controls yield 20 single-site and six two-site block hits. Shared counterparts leave 18 strong and eight candidate rows. These are comparison controls only. No code bytes come from either control.

**Canonicalization.** Little-endian writes to a copy. Retain the suffix `[0x013b3000,0x013dd000)` by verified reference, then truncate at its start. Log these 26 reversible writes.

1. File offsets `0x014e` and `0x015e` receive 16-bit values 6 and `0x010f`. At `0x0164` and `0x0198` write 32-bit `0x00811000` and `0x02028000`. Keep entry RVA `0x006d8fa3`, image base, alignments, initialized size, checksum and surviving directory values.
2. Clear 8 bytes at `0x01e8` and 120 bytes at `0x0330`. This removes wrapper directory 5 (528 bytes in `.name1`) and headers for `stxt774`, `.name0` and `.name1`. The canonical image has `RELOCS_STRIPPED` and no relocation section.
3. Replace the malformed `.text\0\x14` name with `2e 74 65 78 74 00 00 00` at `0x0240`. Change `0xe0000020` to `0x60000020` at `0x0264`. At `0x0250 + 0x28*i`, for i from 0 through 5, write 32-bit raw sizes 8458240, 1429504, 10608640, 118784, 4096 and 32768 in order. Check each against the next raw pointer or truncation point and verify zero fill. Keep raw pointers and virtual sizes.
4. Apply the six entries below by descriptor identity, preserving descriptor order. File offset equals RVA here. Require null OriginalFirstThunk and zero lookup destination including terminator. Verify FirstThunk, names in audit order, hints and zero terminator. Copy exactly `4 × (slots + 1)` bytes including terminator to the lookup RVA. Set the first descriptor DWORD to that RVA. Preserve the original IAT and the zero IAT directory. Each row is two writes.

| DLL | Descriptor RVA | FirstThunk RVA | Lookup RVA | Slots |
|---|---|---|---|---:|
| ADVAPI32 | 0x0096baec | 0x00812000 | 0x0096bbb4 | 12 |
| COMCTL32 | 0x0096bb28 | 0x00812034 | 0x0096bbe8 | 1 |
| GDI32 | 0x0096bac4 | 0x00812050 | 0x0096bc04 | 4 |
| SHELL32 | 0x0096bb00 | 0x00812358 | 0x0096bf0c | 3 |
| USER32 | 0x0096bab0 | 0x00812370 | 0x0096bf24 | 59 |
| ole32 | 0x0096bb14 | 0x008126a4 | 0x0096c258 | 5 |

Require 20656128 bytes, six sections, 19 descriptors, 412 imports, 84 restored lookup slots and SHA-256 `dcb6393bc48e95819fa258475d1a8a640614725feb4653104eedde9baaef2890`. 3A-3 verified this transform and its inverse in memory.

**Split-only synthetic `.reloc`.** This contract remains untested with dtk. Use a separate copy. Accept only individually validated absolute 32-bit VA field sites in canonical sections with resolved-target evidence. Exclude REL32, import lookup RVAs, scalar coincidences and wrapper fixups. Sort and deduplicate field RVAs, rejecting conflicting or overlapping fields. Group by 4096-byte page. Each block contains a 32-bit page RVA, 32-bit block size including header and padding, ascending 16-bit `0x3000 | (site & 0x0fff)` entries, then a zero ABSOLUTE entry if odd. Decode the result and require exact set equality.

For nonempty stream length N, append at raw offset `0x013b3000` and zero-pad to P, the next multiple of 4096 including N if already aligned. At `0x0330` initialize a zeroed 40-byte seventh header with name `2e 72 65 6c 6f 63 00 00`, virtual size N, RVA `0x02028000`, raw size P, raw pointer `0x013b3000`, flags `0x42000040`. Set count 7, characteristics `0x010e`, directory 5 at `0x01e8` to that RVA and N. Increase SizeOfImage and SizeOfInitializedData by P. An empty or incomplete inventory cannot certify a relocation-complete split. No full site inventory was established in 3A.

**Post-link contract.** Remove split-only metadata and payload if present, restoring exactly its logged fields. Emit only predeclared, checked linker metadata differences. Before any inverse wrapper edits require byte equality to the canonical view, including content, section gaps and file length. Reverse the 26 writes in reverse order after checking new bytes, append the verified suffix, then demand original length, hash and byte equality. Any unexplained difference fails the link. `post_link_patch.py` may never transplant missing code, tables, pointers or differing TU output. The DLL bypasses both White transforms.

## ScriptLibraryR pilot

[3A-3, 3A-4] Target SHA-256 `f9670f04b8d4cf435cf71397927a17fa6dba0351a2596fdeb8723453600e84b3`. Use x86 PE32 DLL at `0x10000000`, real base relocations and original section order. Require exactly 10182 HIGHLOW sites, preserving original RVA set, blocks and padding. Preserve all 58 EAT ordinals, exact spellings, export directory and targets. Code occupies 57 entries. Ordinal 10 is data `?nSCRIPT_LIBRARY@@3HA` at RVA `0x00094494`. Keep the EXE's 43 GetProcAddress bindings dynamic. `SCRIPT_LIBRARY_EXPORTS` selects public DLL exports, imports only for a link-time client. Do not decorate private LH types.

Verify load config RVA `0x0005d740`, SafeSEH table RVA `0x0005da90` with 117 ordered handler RVAs including all 113 C++ stubs, cookie RVA `0x00093010` and check RVA `0x0003af5a`. Carry object `.sxdata` through link. Preserve 25 XC slots at RVAs `[0x0006100c,0x00061070)`. Retain the full 48-opcode dispatch order, 36 direct and 12 startup entries. Log TLS, string pools, managers and text state have separate image owners. VM lists, task state, six list registrations and VMScript identifier RVA `0x000944ac` belong to the DLL.

Own all 328859 text bytes at RVAs `[0x00001000,0x0005149b)`, 59939 rdata bytes and 248580 combined data and zero-fill bytes. Derive section bounds from the pilot PE. Use 462 proven CRT placements (458 libcmt, four libcpmt), original ranges for unproved members, separate named pilot cores and coarse generated Flex/Bison envelopes. The 12 zlib modules occupy RVAs `[0x000333e0,0x00039170)`. Start deflate.c at `0x00033c70`. Keep the tentative single RET at `0x000363c0` unresolved. Do not treat function spans as section coverage.

| Retail RVA | Debug body RVA | Entry and ABI | Direct targets in DLL RVAs |
|---|---|---|---|
| 0x00004420 | 0x00074bd0 | Version, no arguments, integer 12, plain return | none |
| 0x00007350 | 0x0007c840 | GetTaskInformation, bool, unsigned long and VMTaskInformation pointer, pop 8 | 0x0000ac50 |
| 0x000073c0 | 0x0007ca60 | GetNumTasks, long, pop 0 | tail 0x00007b80 |
| 0x000073d0 | 0x0007cab0 | GetTaskIDFromIndex, long, unsigned long, pop 4 | 0x00007b80, 0x0000aae0 |
| 0x00007450 | 0x0007cb20 | GetNumVariables, long, long, pop 4 | 0x00008ab0, 0x0000ac50 |
| 0x00007500 | 0x0007c930 | GetVariableInformation, bool, unsigned long, VMVariableInformation pointer and long, pop 12 | 0x0000ac50 |

The five decorated QAE methods are instance calls with ECX this. A plain zero-argument return alone leaves Version's convention open. Check exact exports, debug joins, call versus tail transfer, resolved operands, replacement object participation, then byte equality for the full linked DLL. First prove the all-split control. Repeat with all six replacements linked. Neither an objdiff percentage nor a link using original copies proves this smoke test.

## Compiler, object normalization and linking

Use VC 7.1 x86 `cl` and `c1xx` 13.10.3077, probe linker 7.10.3077 and static multithreaded CRT. Candidate profiles are starting points for later compiler replay. Keep the 31 subsystem records separate.

| Scope | Initial profile and constraint |
|---|---|
| White game | `/c /MT /Ox /arch:SSE /GR`, ordinary out-of-line text plus packaged inlines. The early sample has 62172 movss and 438 cvttss2si. No general SSE2 inference. Keep EH, GS, /Gr, /Ob, /Oy, /G6 versus /G7 and PCH per unit. |
| DLL Lionhead | `/c /MT /Ox /GR-` with default x87, no forced scalar SSE. The pre-CRT sample has 110 x87-family instructions and zero scalar XMM. Preserve separate runtime RTTI and per-unit EH/cookies. |
| Exception and cookie users | Test `/GX` and `/GS` where supported. `/GX`, `/EHsc` and `/EHa` all yielded 28-byte `0x19930520` FuncInfo. Compare actual unwind states and action extents. Probe D measured 3 states and 18 bytes versus 4 and 32 under /EHa. Preserve `___security_cookie` and `@__security_check_cookie@4`. White has 1892 stubs, cookie VA `0x01789e68` and no validated SafeSEH directory. |

[verified_vc71_probe A] Model shipped `/OPT:REF /OPT:ICF` behavior explicitly. `/O2` packaged the out-of-line pair as selection 1 and folded it along with selection 2 inlines. `/O2 /Gy-` ignored the minus with D4002. `/Ox` retained two plain-text addresses while the inline quartet folded. Different vftable relocations kept two otherwise similar 42-byte destructors apart. White's 358 surviving zero-return starts are compatible with this model. The final bytes do not prove the original linker flags.

[verified_vc71_probe B/C] Default PCH group is empty. /Yu gave forward BSS order in the probe. /Yc, /YX and no PCH did not show that same ordering. XC order was constant. White is compatible with /Yu and the DLL mixed. No verified boundary admits any global PCH. No Villager, Creature or Town umbrella. Use each literal source token and working directory without /FC, preserving `E:\builds\1448.0.63122\white\Abode.cpp`, `.\LHGenLog.cpp`, `.\LHAssert.cpp` and relative audio tokens. Provide the original path via the build filesystem when necessary. /FC lowercased and expanded paths. Probe C found no RTTI order change across 17 variants and 35 records. No `cl71_paths.py` RTTI shim.

1. Run `dtk coff split` on the appropriate view. Validate extracted target sections, symbols and relocations against the image. Preserve each raw compiler output separately from a comparison copy. Set `config.label_objects` for paired units.
2. [verified_vc71_probe D] Pair `.CRT$XCU` by compatible order, named initializer or equal resolved body. Follow relocations to `.text$yc`, `.text$yd` and local atexit thunks. Assign `_$E_<va>` to bodies, stubs and teardown, `_$S_<va>` to XC slots, `$S_<va>` to scoped guard words and `$L_<va>` to identified EH actions. Here `<va>` is eight lowercase hexadecimal digits of preferred VA, without a prefix inside the identifier. Keep the original scope suffix keyed by module, unit and guard VA before the address rename. Pair a unique compiled scope only to its unique target scope. Reject collisions and ambiguous permutations. Keep `$T` tables paired by host, state count, shape, bytes and relocation identities. Preserve unresolved compiler names.
3. Only internal switch symbols matching `^\$L\d+$`, section `.text`, no auxiliaries, storage class 3 and validated table or case destination inside the same function become class 6. Preserve the containing function extent, `.text$x` actions and real COMDAT leaders. Rewrite symbol strings and storage class only. Check unchanged code, data, section ownership, relocation indices and addends.
4. Use `config.icf_links` for the pilot and White independently. The unfolded, label-normalized `.o` (or extracted archive member) remains objdiff base, split object its target. For selected replacement units run `dtk coff fold <input> <config> --unit <unit> -o <unit>.fold.o`, adding `--module ScriptLibraryR` for the DLL, `--needs <split-object>` for library extraction order and individually quoted `--fold-static <name>` only for confirmed cross-unit static aliases in `config.icf_static_folds`. Use module-scoped symbols and splits as dependencies. The base link omits --module.
5. Validate i386 `0x014c` COFF, 40-byte section headers, 18-byte symbols, 10-byte relocations, section auxiliary selection at `+0x0e` and COMDAT flag. Compare selection 2 ANY by leader, length, fixed bytes, relocation kinds, offsets, resolved destinations and addends. Permit proven selection 1 NODUPLICATES aliases only when the image proves folding and the tool reproduces it. Keep selection 5 ASSOCIATIVE children with their parent. Respect LARGEST and weak-external winners. Never coalesce ordinary section interiors or infer folding from zero-return bytes alone. If an observed fold cannot be reproduced, keep the split owner and leave the unit unlinked.
6. Send only the selected `.fold.o` replacements plus preserved split owners to `lld-link`, in original link order, with independent ICF disabled (`/OPT:NOICF`). Disable unintended tail merging where supported, preserve roots including gap/pad holders, exports and XC, and audit /OPT:REF retention against the image. One representative per target VA, preserve alias references and compare map, sections, relocation identities and resolved bytes before the image hash. No double folding.

## Header contract

`header_dag_v12.tsv` is an ownership proposal. IDs are path stems with slashes replaced by underscores. Lists use semicolons and empty means none. Numeric layers map as follows.

| Layer | Boundary |
|---|---|
| 0 · L0_Platform_SDK_Types | fixed widths, bool32, Win32, DX9, opaque RenderWare C tags, external runtime, Boost and zlib boundaries |
| 1 · L1_Enums_And_Constants | enum names, path macros, file modes, script indices and enum views only. No object storage or classes |
| 2 · L2_Forward_Decls | WhiteFwd, LH3DFwd, LHFwd and ScriptFwd. Declarations are listed in notes, never definitions |
| 3 · L3_Lionhead_Core_Libs | LHLib, LHFile, LHLog, LHSerialiser, LHMultiplayer, LHAudio, LHDLL and script interfaces |
| 4 · L4_Engine_3D_And_InfoBase | LH3DLib, BW3DCore, Base, GBaseInfo, GObjectInfo and MapCoords |
| 5 · L5_Game_Domain_Headers | White game types, AI, UI, text, client and dispatch micro-headers |

Map each 3A-1 R0 to `template_family` if present, otherwise `cpp_name`. Template R0 VAs in notes preserve the specialization join. This places the generic definition once. Instantiate concrete arguments only at use sites. Keep nested declarations with their owner unless a separate contract supplies a boundary. Deduplicate internal edges, retaining the base-before-derived and member-before-owner order within a header. Runtime and external nodes denote existing providers. `by_value_header_deps` covers complete definitions and other direct prerequisites, including enums, platform and API dependencies. Include every direct base including PMDs, occupied base span and named value or array element. Keep nested enums scoped. Prefer RTTI over a CDAT segment parent, including GDYKInfo. Unknown gaps and scalar pattern labels create no inferred class.

`ptr_ref_fwd_deps` targets L2 only. Decode pointer arrays and .PAV spellings, strip scalar array extents, keep pointer container elements incomplete and require complete container templates. A nested type name requires the enclosing declaration. Value elements of standard containers use their complete provider. Intrusive list element access and dependent template bodies are deferred to implementation. FlockOrder is a static callback, distinct from a member pointer. The six pointer-only names without type owners remain declarations. Cross-image sharing is a proposed interface property, including consumer APIs and their prerequisites. Preserve each original contract row and grade via the 1-based row references. No independent EXE VM implementation follows.

`has_static_members=yes` permits declarations only. One definition per owning image. All header-initialized dynamic objects, function-local dynamic header statics, registration side effects and inline virtual definitions are excluded from this plan. That is a design choice, without a claim about the original inline bodies. `in_pch_candidate=no` everywhere. The eight conditional dispatch headers include only L2 declarations. Form any required 16-byte general member-pointer type before the complete class is visible, then define storage in the owning TU. Check include order and stride at each consumer. Probe C measured 4, 8, 12 and 16 for complete single, multiple, virtual and incomplete classes. /vmg forced 16 throughout. The three requested boundaries and five related agenda boundaries are precautions. 3A-3 established no typed table or project-wide /vmg. Apply this boundary to any subsequently attested member-pointer table.

## BW1 tool reuse and VC 7.1 delta matrix

Reference checkout `3bf9ef9488c90455d0471b1e5597d6da0f49b60a`. Line numbers below refer to the inspected BW1 files. Classifications describe a future port. `reuse_verbatim` means zero source edits for the stated use, `minor_vc71_patch` identifies a local change, `new_for_bw2` means a replacement contract without inherited behavior. No tools were ported or run.

| Inspected tool under tools/ | Disposition | Exact delta or unchanged interface |
|---|---|---|
| project.py | minor_vc71_patch | 73, 93 add per-object literal source token beside compiler and cl_dir. 327, 843–852, 1138–1142, 1625–1642 keep VC71 outside cl6_map and avoid compiler patch dependencies for this profile. 1701, 1723 preserve token through cl_dir instead of stripping to basename. 1728–1740 add funclets and EH parser as implicit label inputs. 2649–2651, 2731–2742 only map an installed verified VC71 scratch ID. Preserve 236–243, 1176–1179, 1414–1420, 1960–2005 and 2688–2701 for folding and unfolded diffs. |
| label-objects.py | minor_vc71_patch | 55 change `^_\?\$S\d+(@.+)$` to `^_?\?\$S\d+(@.+)$`. 58–71 resolve address-keyed guard scopes through the pre-rename map. 98–106 retain unique inverse EH mapping. 177–196 replace all-code test with exact .text and validated internal switch membership, keep static 3 to label 6. 206–225 operate on comparison copy. |
| relabel-initializers.py | minor_vc71_patch | 52–66 retain numbered `^_?\$[ES]\d+$` and .text, .text$yc, .text$yd. Accept `[0-9A-Fa-f]{8}` in placeholder and address patterns. 82–84 change `08X` to `08x` for address labels. 170–171 restrict ctype guard heuristic to verified identities. 487–531 preserve target addresses, separate scoped guard map from XC labels. |
| funclets.py | minor_vc71_patch | 53–57 retain compiled numbered regexes, extend target RENAMEABLE with `\$L_[0-9a-f]{8}`. 106–143 require 28-byte VC71 maps. 163–199 require owner, shape, unique bytes and relocations. 248–270 write target `$L_<va>` instead of the compiler number. 61, 303–308, 332–353, 382–417 use module PE base, selected input and module config, collect every host instead of first push. |
| mark-shared-comdats.py | minor_vc71_patch | 66–83 retain ANY/LARGEST reader. 89, 116, 141, 153 select module image, BW2W120 and white key. 129–131 currently skip folded links. Resolve each fold input back to its unfolded producer in read-only audit mode. Apply only verified surviving occurrences for the selected unit. No automatic duplicate marking on folded aliases. |
| rdata-r-ranges.py | minor_vc71_patch | 108 replace decrypted EXE glob with selected canonical image. 198, 327, 384–393 use module root and version, limit to validated .rdata$r extents and skip absent chains. 215, 299 retain locator cut and earliest-emitter checks. Whole-range edits only in dedicated sync. |
| merge-symbols.py | minor_vc71_patch | 81–103 keep module parsing. Replace default `runblack/` with `white/` and emit scoped check hints for affected units. Keep real conflicts for resolution. Address-keyed identifiers are stable symbols. |
| setup-merge-drivers.py | reuse_verbatim | 20–39 keep dtk-symbols and symbols_txt support copy. Install in the new repo only and verify with --check. |
| split-gaps.py | reuse_verbatim | 89–129 require literal Object/LibObject records for --units. 133–136 keep alignment test. 148–158 always pass -v BW2W120 and -m ScriptLibraryR for the DLL. Check XC without --allow-padding. Verify actual fill separately. |
| comdat-scan.py | minor_vc71_patch | 201–202, 229, 238 treat VC6 ctype markers as optional evidence. 388–403, 427 report increasing, decreasing, mixed or insufficient order against XC. Remove reverse-order PCH inference. |
| cl6_paths.py | reuse_verbatim | 585, 603–623, 642–667 retain VC6-only support where required and argument helpers for existing tooling. No apply step on 13.10.3077. No VC71 shim. |
| decomp-diff.py | reuse_verbatim | 455–462 select module-qualified unit, --strict and --sections against unfolded objects. Preserve data_value report mode separately. |
| decomp-regress.py | reuse_verbatim | 379, 583, 680–685 use configured report and --strict snapshots. Keep BSS as reserved extent. |
| decomp-verify.py | minor_vc71_patch | 155–167 translate literal original source paths through the unit map for consumer discovery only. 189–191 require explicit /Fd on debug edges or account for vc71.pdb instead of vc60.pdb. Replay original spellings. |
| codegen-check.py | minor_vc71_patch | 41 retain numeric-local filter, normalize compiler-only scoped counters using the line-55 guard pattern with captured scope preserved. Never mask stable address keys. 77–127 preserve literal command, cwd, private /Fo, /Fd and label step. |
| review-lint.py | minor_vc71_patch | 64 replace `BW1[WM]\d{3}\b` with `BW2[WM]\d{3}\b`. 71 replace `BW1_DECOMP_` with `BW2_DECOMP_`. |
| check-tables.py | minor_vc71_patch | 26–28 retain relocation-group grammar. 184 enumerate module-level config and padding as well as version-level files, with no duplicate paths. |
| check-symbols-order.py | reuse_verbatim | 23–45 keep recursive config/**/symbols.txt traversal, section/address ordering and stable ties. |

**Directly reviewed total** — 18 scripts, six unchanged and 12 targeted adaptations. `configure.py` is a separate `new_for_bw2` composition root. Replace BW1 version, archive and link lists at 143, 198, 525–606, 615–668, 1058 onward with the module records above. Retain the no-second-ICF policy at 529–533 and label switch at 1058. Do not inherit BW1 source lists, import order or compiler defaults.

### Remaining inventory by interface

The directory contains 49 top-level Python names. The 31 below were inventoried by filename only, outside the source-read list. These are port decisions, without a source compatibility claim. For unchanged candidates the proposed line delta is empty. For replacements the boundary is the whole script, with no inherited line or regex assumptions. A parked tool adds nothing to the build.

| Names | Disposition | Boundary |
|---|---|---|
| __init__.py, ninja_syntax.py, transform_dep.py, changes_fmt.py | reuse_verbatim | Packaging, Ninja emission, dependency and report formatting interfaces. |
| decomp_binary.py, decomp_common.py, decomp-relocs.py, decompctx.py | reuse_verbatim | PE32/COFF, project selection, resolved-byte audit and context interfaces, subject to fixture verification. |
| symbols_txt.py | reuse_verbatim | Stable per-symbol merge interface. Test that address-keyed names survive unchanged and scoped counters pair uniquely. Scope normalization occurs before merge. |
| asm-dupe-scan.py, decl-order.py, minmax-scan.py, variant-sweep.py, tiebreak-probe.py | reuse_verbatim | Parked diagnostic interfaces with no gating role. |
| pre_dtk_patch.py, post_link_patch.py | new_for_bw2 | Replace entire transforms with the guarded White view and inverse above. DLL path is identity. |
| ehtables.py | new_for_bw2 | Require 28-byte FuncInfo through IP-map pointer, real associations, no assumed ESTypeList, full unwind/catch validation and shared ownership. Supply the reader interface used by funclets. |
| download_tool.py, patch_compiler_headers.py, msvc_probe.py | new_for_bw2 | Select verified local VC71/SDK packages and synthetic fixtures. Exclude inherited compiler or header patches. |
| c2_patch.py, c2-il.py, c2-inline-log.py, c2-sched-log.py, inline-budget.py | new_for_bw2 | Park VC6 internals. No transfer of compiler offsets, hooks, IL thresholds or scheduler rules. |
| mac-disasm.py, port_version.py, unit-evidence.py | new_for_bw2 | Use i386 Mac identities, BW2 image IDs and per-module evidence joins. No automatic BW1 version projection. |
| check_addr_comments.py, check_stub_addrs.py, split-guard-only.py | new_for_bw2 | Replace target-specific validation with BW2 VA, start-grade and scoped-guard checks above. |

Overall design inventory including filename-only dispositions totals 20 reuse_verbatim, 12 minor_vc71_patch and 17 new_for_bw2. The future split generator and readiness checker are new specifications outside that count.

## Library and module reuse

Use BW1's directory boundaries and names. Verbatim below describes source selection. Byte identity still requires compiled section, relocation and link evidence. Pin original third-party releases and keep them unmodified. Preserve any unverified span in its original image.

| BW1 source or interface | BW2 disposition and verification boundary |
|---|---|
| Lionhead/LHLib/ver5.0/TbIME and TbIMEImpl | Verbatim slim VC6 source pair. BW1 configure 2055–2056 uses /GX and /GR- on Impl. Test VC6 /O2 /GX for `[0x00af0ac0,0x00af3a50)`. Reconcile target-specific flags before linking. |
| jpeg, IJG libjpeg 6b | Verbatim upstream release. BW1 656–660 copies jconfig.vc to build includes, 2178 onward lists members. Use just the measured VC6 spans, /Gy with /O2 or /Ox unresolved. |
| zlib 1.1.3 | Verbatim upstream module set at BW1 1721–1734. Separate archive order per image. uncompr, compress, inflate, deflate, infblock, adler32, zutil, trees, infcodes, inftrees, infutil, inffast. White /O2 /G7 is a comparison profile. DLL identity is incomplete. |
| LHLib/ver5.0 | Evolutionary reuse of list, pooled allocator, coordinates and ref-string interfaces. Confirm list head offset `0x8` and each image's pool ownership. |
| LHFile/ver3.0 | Evolutionary reuse. Separate LHFile, LHOSFile and four 14-slot core tables. Retail IsZlibCore at 11, GetFileData at 12, Dump at 13. MM pointer moved from `0x28` to `0x128` across eras. |
| LHLog/ver4.0 | Evolutionary reuse of logging, assertions, TLS and properties. RawLogT line 535 agrees across retail images. No extrapolation to other sites. |
| LHMultiplayer/ver4.0 | Evolutionary connection/session types. Check LHSession base and packet ABI before reusing any layout. |
| LH3DLib/development | Evolutionary point, matrix, rendering and animation contracts. BW3DCORE and DX9 have independent ownership. Keep RenderWare opaque. |
| LHAudio/ver7.0 | Evolutionary LHA event and audio interfaces only. Revalidate DSP, MMX, codecs and HRTF data. No assumption of the BW1 DLL boundary. |
| LHDLL/ver1.0 | Evolutionary loader interface, separate from the public script export ABI. |
| LHDialogLib/version_1.0, LHRedirectFileAccess | No proved BW2 module transfer. Keep BW1 MFC PCH, incremental padding and Creature Isle redirection out of the build. |
| include/re_common, stdint, uchar, assert, ddraw, d3dtypes, chlasm | Reuse width and convention checks only. Bind the target SDK and validated BW2 enum/native IDs separately. No inherited DX or CHL layout. |
| mpg123, bink, IFC | BW1 reference-only boundaries. No confirmed BW2 source or link substitution. |
| ScriptLibraryR, LHVM, GameText, LHSerialiser, BW3DCore, White | New module and ownership plan from 3A-1 and 3A-4. Keep public exports separate from per-image storage. No BW1 Black TU substitution. |
| VC71 libcmt/libcpmt, Platform SDK, DXSDK, libogg 1.1, libvorbis 1.0.1, qhull 2002.1, RenderWare | Tier 0 archive extraction or original binary preservation only. Distinguish VC6 and VC71 bands. No inferred SDK layouts. |

## Integration discipline

Use `merge=dtk-symbols` for module and root symbol files. Claim shared types and globals once. One TU per PR, no concurrent adjacent split ranges or neighboring config entries. Scope both relabel passes and COMDAT marking with --unit. Whole-file RTTI sync and label-renumbering changes land separately. Rebase onto current main, rebuild the baseline after a base change and resolve competing names by evidence. Never demote a linked unit to hide a regression.

Before source edits take a baseline and strict unit snapshot. Check all changed header consumers with actual compiler commands, section deltas, objdiff report, strict relocations, resolved-byte comparison and the linked image hash. Format changed C++ with clang-format 22. Use codegen snapshots for readability changes. A Matching flip requires linked proof for the configured targets. NonMatching objects remain comparison-only. The readiness report defines the entry conditions for this future workflow.
