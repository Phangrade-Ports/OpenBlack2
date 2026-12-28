# BW2 v1.2 · Wave 4-2 · G2.3 and G2.4

**Both gates remain on hold under the Wave 3 criteria.** Four serialized base sizes and two field owners now have direct support. The five-image search found no complete-object construction for either open LH3D type. Static analysis recovered 278 additional Mac links, leaving 185 without an assignable Windows address and size.

| Measure | Wave 3 | After this audit |
|---|---:|---:|
| G2.3 serialized within eight bytes | 491/491 | 491/491 |
| Single sizes / tight ranges | 484 / 7 | 488 / 3 |
| Distinct Info single sizes | 111/111 | 111/111 |
| Core names present and sized | 10/12 | 10/12 requested, 10/10 observed |
| Non-template polymorphic LH3D with finite tight bounds | 33/35 | 33/35 plus two without observed instantiation |
| Physical owners identified for inherited registrations | 0/2 | 2/2 |
| G2.4 disjoint bytes | 25,209,994 | 25,209,994 |
| Nonzero XC slots / distinct callbacks | 1,170 / 1,163 | 1,170 / 1,163 |
| Eligible nested Mac entries linked | 767/1,230 | 1,045/1,230 (85.0%) |
| Eligible entries without a link | 463 | 185 |

The starting 767 links keep their original confidence levels. The new links comprise 170 strong and 108 likely. Counting only the strong additions yields 937 links including the original set. No Wave 3 assignment was edited. This is an evidence supplement to the existing layouts and section map.

## G2.3 · Type and placement evidence

The layout TSV gives per-class R0/R3, Mac type information, allocation or instruction sites and grades. The 2,781 v1.2 RTTI rows and exact class/struct descriptor scans of v1.2, Demo and Battle of the Gods give zero MobileWallHug or Living types. Neither Mac symbol string table has a corresponding standalone name or length-qualified type token (197,420 nlist entries in 1.0.1 and 199,397 in retail). GMobileWallHugInfo and GLivingInfo are data types. The absence finding covers emitted type evidence. It cannot rule out a source declaration discarded by both compilers.

The observed path is GameThing → GameThingWithPos → Object. Fixed → MultiMapFixed → Abode descends from Object. Its other branch is Object → Mobile, with MobileObject and Reactable as separate children. Reactable (R3 0x00d431fc, Mac ZTI 0x0153cecc) leads directly to Creature and to StateDriven → Villager. Platoon and Container → Town branch at GameThingWithPos. Mac spells the Fixed base Fixed_. Ten requested names are present and sized. No replacement class was counted for either missing BW1 name.

### LH3D reference census

H denotes LH3DHairySkinShadowRenderStyle and T denotes LH3DTextureUniformMorpher. Values below are hexadecimal VAs. Operand sites point to the address-bearing bytes. Each PE R0 appears in only its own base descriptor and complete-object locator.

| Image / type | R0 | R0 references | Constructor | Vftable | Vftable operands |
|---|---|---|---|---|---|
| v1.2 H | 017848e0 | 00d53d60, 00d53da0 | 00a1f3c0 | 00d0ca1c | 00a1f3eb, 00a1f44f |
| v1.2 T | 01785dcc | 00d54764, 00d547a4 | 00ab1a10 | 00d0fb20 | 00ab1a19 |
| Demo H | 01784970 | 00d540a8, 00d540e8 | 00a20180 | 00d0cc3c | 00a201ab, 00a2020f |
| Demo T | 01785e5c | 00d54aac, 00d54aec | 00ab2650 | 00d0fd40 | 00ab2659 |
| BotG H | 017ca878 | 00d91cec, 00d91d2c | 00a4af30 | 00d48ef4 | 00a4af5b, 00a4afbf |
| BotG T | 017cbd9c | 00d926f0, 00d92730 | 00ae0240 | 00d4bff8 | 00ae0249 |

| Mac / type | ZTI | ZTV | C1 → C2 | Address-point operands in C2, D2, D0 |
|---|---|---|---|---|
| 1.0.1 H | 0151a10c | 0151a400 | 004fd0e6 → 004fd090 | 004fd0ac, 004fd104, 004fd158 |
| 1.0.1 T | 0151aa6c | 0151aab8 | 00565d38 → 00565cfa | 00565d15, 00565d50, 00565d7d |
| 1.0 H | 015341ec | 015344e0 | 0051974a → 005196f4 | 00519710, 00519768, 005197bc |
| 1.0 T | 01534b4c | 01534b98 | 00582564 → 00582526 | 00582541, 0058257c, 005825a9 |

Direct E8/E9 and pointer scans show no outside PE constructor caller or constructor pointer. Each Mac ZTI has only its own ZTV+4 raw consumer. C1 tail-jumps to C2 with no external direct C1 call found. The call/pop PIC search checked displacements within 16 KiB of each base and rejected an unrelated frame displacement. No derived RTTI, separate vptr installation in stack or member storage, allocation of the enclosing object or array stride emerged. The v1.2 H call at 0x00a200b3 is teardown. Its 0x114 allocation belongs to the pointer at +4. Neither class has a pure slot. The evidence supports no observed construction, with minima 8 and 16. Indirect or transformed code remains possible, so neither a finite upper bound nor an exclusion from the 35-type denominator is certified.

### Serialized bases and inherited fields

All seven bases have pure slots. No standalone allocation or independent complete-object stack size was found. Four final dword accesses reach the prior upper bounds. Reactable at 0x0067f8bd gives 248, BuildingPlacementSpline at 0x005de955 gives 424, MissileParticle at 0x006f23d7 gives 1,720 and VisualEffectDrawable at 0x007d58c2 gives 228. The layout TSV records corroboration and child starts. BWMusicType is 121–124 (likely 124 after alignment), PlannedSplineBasedObject 172–176 (likely 172 from child initialization) and MissileGroup 132–136 (likely 136, store receiver is derived). Likely figures stay outside the single-size count.

BuildingPlacement owns TechLevel at +0xe4. The shared factory writes its byte argument before dispatch at 0x005d383d and four sibling paths read it. Mac uses that offset differently. VisualEffectBase owns IsInstanced at +0x15. The base clears it at 0x007db54f, separately sets +0x14 and has a matching Mac getter at 0x00ae5f82. Registration in a child does not imply child storage.

## G2.4 · Static identities

The section readback checked all 101,956 intervals for adjacency, size and exact endpoints across five sections. The XC array contains 1,170 nonzero slots and 58 nulls. Callback totals and the 19 initializers without an observable target carry forward from 3A-2. Matching used 46,143 PE anchors and 174,512 access edges.

The static TSV is the row-level proof ledger. Its key is the mangled spelling with the Mac 1.0.1 VA. There are 459 spellings for 463 entries because TerrainEngine::cRecipSpacing has five distinct internal copies. Each has a separate PE target. The original one-, two-, three- and four-accessor counts reproduce exactly at 366, 72, 16 and 9. Each shared_accessors pair runs from Mac start to Windows start. Evidence samples the first exact PIC use in each pair and the first PE operand in the proposed range where available.

* Reconstructed call/pop PIC bases for 19,582 original Mac function keys. Added 1,533 keys from 3B-1 with proven starts and no ICF sharing. Only BWTextSystem::GetRootData (0x0064f53e → 0x00861ab0, likely) added an exact-base hit, corroborating RootData. None came from the 268 local-static owners. Another 5,827 likely function keys supplied secondary checks for 126 entries.
* Compared operand widths, read/write/address roles, ordering, constants, strings, indexed strides, field addends and exclusive ends. The raw candidate lists exclude previously linked anchors, guard/local storage and incompatible section or literal kinds. Equal zero bytes alone provide no distinction. A loaded address can denote a field, sentinel or folded end. A Mac symbol gap includes possible padding.
* Of 1,233 Mac initialization entries, 65 wrappers lead to 65 routines with 116 relevant symbol uses, 64 now linked. Compared construction and ___cxa_atexit (0x00002975) against PE XC and teardown where available. No matching guard spelling among 1,142 Mac __ZGV names. The 750 PE guard anchors were excluded from ordinary identities.
* Strong links have distinctive code, payload or corroborating access evidence. Likely links retain uncertainty in identity or exact byte count, described per row. A proposed size may combine several 3A-2 operand anchors. All 278 new ranges fit one section each, with zero duplicate starts, mutual overlaps or intersections with the 3,898 earlier Mac-linked PE ranges. Unassigned rows leave all three Windows fields blank.

| Remaining cause | Entries |
|---|---:|
| Same roles and initial bytes | 125 |
| Different operand bases | 30 |
| Object extent uncertain | 14 |
| Multiple role matches | 8 |
| No corresponding access in paired code | 3 |
| Multiple names for one operand | 3 |
| Prior assignment conflict | 2 |

Of the 185, 182 are ambiguous. Candidate lists describe observations before this wave's assignments, with covered operands marked. Two especially strong conflicts are the indexed dispatch at 0x022e25b0 versus the prior motion-blur candidate, and PreviousPlacementAngle at 0x0194dd40 inside a provisional GWildlifeInfo::Info span. Neither was counted. A single plausible address with competing size or ownership interpretations also remains ambiguous.

The other three use unresolvable_inlined_or_eliminated only for the paired code. The flag test for g_b_need_tilling disappears, NumberShoot uses a stack address in Windows and mLocDisjointSetCropper has no corresponding writable operand there. These findings do not establish program-wide deletion. The remaining Windows identities keep G2.4 open.

## SHA-256 ledger

Mac hashes cover the executable members. The two output hashes cover the exact LF-terminated TSVs. The report digest is separate to avoid self-reference.

~~~text
960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821  white-merged.exe
65130510233cfc9e53758bab8480a3cfeeb6b1043de9774ab6e066191b2bb433  BW2Demo.exe
15d959fd955a904d9990b96fe0a30ae2ea1d8de82d8ddf2e1519d25df03c710e  BattleOfTheGods.exe
ec25e7e0cfb6ef4bc2e1dfb9e77e22b29f4398955b16c1cea3f190472c86f31d  Mac 1.0 / Black & White 2
d6fcb451884015d5aaccca267e094cbd2d1081b647b87983b5a813bba7899400  Mac 1.0.1 / Black & White 2 (ZIP member)
050883e572fe5348d103e11f32e22fa1773ca5e5b4b3771d438389755e038688  manifest.tsv
1dc7db59514272113cf7d8cf8458428fc15d20e2736a09716915a9f447adfff5  class_members.tsv
d67991510af43d089fbcbb82a78b74df7dcf40b8c7bcde9f03538c165d77a92c  function_list_v12.tsv
831b5724b647e5934993b3352acd763ba3626b66bcd60665b592f104f7316a9e  function_names_v12.tsv
8a5877fc53d415a612350567c1b678e8dd41228ab05cb0eeae3b25df7a093236  rtti_classes_v12.tsv
6c8802fc6d1d6e23e728742cb47c2269900a4b0f6f418bf5f9754e0970e1c2f2  vtable_slots_v12.tsv
5dbba6a9f009f35fb2e53adba3fbde8c1b6330b8c7524f2f70cce21eb0053c88  class_layout_gaps_v12.tsv
7e437af91bebd7cf1d2b067730fe342fc278b426f6e6bb5a1c86052d2b946490  section_map_v12.tsv
8b23bda9738f4f9374d598601143b56bb5da9a217a8fa170f883ca5d8f7ecaad  globals_v12.tsv
0b969170ee73fce23965e7d82927dc2804e8f23b909b244eeb007e9c82e55581  global_access_edges_v12.tsv
5a36b63c4bee981a462b02de1d6ea1610962c959acbd55ebcc678ae8a755b24a  function_names_wave3_v12.tsv
816a34a672f571db2e2b27ddad4ba37ad13ce82de86447a05cab12209262ef08  function_signatures_v12.tsv
13b9a3dd0a981471d586c7fbe40be1509ca16e4a25014a8851da213a43910ffb  report_3a1_classes_vtables.md
23af3e1aff3103c0668d1dd553d9d5c50901024ebe42532a32bf0c780f798829  report_3a2_globals_sections.md
5cf4275d02e9a213685f505f7d0a1fae8b908e8a2363cc2d9fbc5f648be0b56d  report_3b3_repo_architecture_and_gates.md
ea308ed8865768839151adfb86b63a68a7d3084dc5118d13246458451886231f  lh3d_core_layout_closure_v12.tsv
d0c24cdd3d62d30e514696147db1f0653bfbf52c180a603d07c6c3ac0446cb43  mac_statics_disambiguation_v12.tsv
~~~
