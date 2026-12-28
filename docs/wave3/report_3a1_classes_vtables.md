# 3A-1 • Windows v1.2 RTTI, virtual dispatch and class layout

Static analysis only. All addresses are virtual addresses. Ranges use [start, end). Sizes are bytes. The Mac columns refer to patch 1.0.1. Retail was parsed independently for comparison.

## Gate results

| Gate | Measured result | Verdict |
|---|---|---|
| G2.2 | All 2,726 expected descriptors covered, plus 55 longer names. All 2,286 RTTI tables parsed. 2,245/2,286 (98.21%) aligned to Mac, plus 25 MSVC runtime tables. | Pass on structure and alignment. Slot count discrepancy below. |
| G2.3 | 484 single-size and 7 tightly bounded serialized classes out of 491. All 111 unique Info classes have single sizes. 10/12 named core types found and sized. 33/35 non-template polymorphic LH3D types closed. | Incomplete for core types. |

Tight means a finite inclusive range at most 8 bytes wide for this audit. A single size is an evidence-based estimate at the recorded grade. The numbers do not establish source linkage or compiled equivalence.

## Windows hierarchy and slot audit

The .data scan requires a 0x00d11910 type_info vptr, zero cache, a complete NUL-terminated .?AV or .?AU name and successful undecoration. Limiting names to 138 bytes reproduces both blueprint counts, 2,726 records and 758 templates. Including all 55 longer names gives 2,781 unique R0s, 813 specializations in 53 families. Of the longer names, 46 own RTTI tables. The length comparison reproduces the baseline without establishing its original filtering rule.

2,273 owner R3s link 2,273 R2 arrays and 2,509 distinct R1 records. A further 225 types occur only as bases and 283 have no hierarchy reference. A blank R3 means no standalone hierarchy was located. For base-only types, child PMDs are relative to the observed containing base where displacement is static. No virtual-base placement was guessed. All 2,286 R4s dereference from the preceding table word, have signature zero, point to the owner R0 and R3 and have zero cdOffset. The R3 flags are 0 for 2,238, 1 for 33 and 3 for 2.

The class notes encode R1 entries in R2 order as R1 VA / R0 VA / descendants / mdisp / pdisp / vdisp / attributes. R4 tuples are VA / subobject offset / cdOffset. MacBases tuples are symbol @ offset / flags. A virtual base offset in Mac typeinfo indexes the vtable. The alignment candidate of 4 reflects i386 vptr and member placement where available. It does not establish packing of every type.

There are 2,268 zero-offset tables and 18 at nonzero offsets. Thirteen nonzero groups align by Mac offset-to-top and five are MSVC virtual basic_ios bases. Twelve RTTI slot occurrences use explicit ECX adjustment followed by a tail jump. Five CRT destructors recover the complete object inline. A blank adjustment means no separate adjustment established. A primary slot group identifies its base where recoverable, otherwise its owner.

The PE text-range scan sees 146,475 words. Six trailing words are adjacent strings. This leaves **146,469 validated RTTI slots**, four below the requested 146,473. All are proven function starts, including 340 references to _purecall at 0x00ad4b01. The five affected tables agree with their Mac lengths after destructor normalization.

| Adjacent cell | Apparent target | Bytes |
|---|---|---|
| 0x00c3f848 | 0x006a626f | 6f 62 6a 00 |
| 0x00c48200 | 0x00640025 | 25 00 64 00 |
| 0x00c6f514 | 0x0074694c | 4c 69 74 00 |
| 0x00c84a48 | 0x00730025 | 25 00 73 00 |
| 0x00cdbc6c | 0x006f0074 | 74 00 6f 00 |
| 0x00cdbc70 | 0x006f0064 | 64 00 6f 00 |

The constructor and destructor store scan found 787 additional candidate table starts and 6,080 listed cells. Boundaries use observed starts and pointer runs. Unreferenced neighboring tables could remain joined. There is no R4 requirement for these candidates. Of these groups, 39 have tentative Mac links from unique equal-length groups with matching pure masks and multiple name anchors or the direct LHSerialiserBase constructor store. Unknown ownership is blank. Four non-RTTI targets retain candidate start grade.

**Boundary diagnostic.** Table 0x00cf8fe8 slot 10 at 0x00cf9010 points to 0x0089a4e0, missing from the allowed function list. This follows four jump-table words at 0x0089a4d0 and resembles the next entry at 0x0089a500. The cell is quarantined here. Slots 11–27 retain their physical indices. Other rejected trailing words at 0x00cf4838, 0x00cf50b8, 0x00cf6d4c, 0x00d07658 and 0x00d0a8ec begin strings. All 152,549 emitted targets pass the function-list test. No cell address repeats.

## Mac type and slot audit

Both Mach-O files have identical normalized type edges and ordered target symbols across 3,799 ZTVs, 3,899 address points and 4,514 ZTIs. Each has 139,583 direct function words and 30,130 external fixups, comprising 24,927 named targets, 3,586 pure targets and 1,617 typeinfo references. The 4,514 records comprise 772 class, 3,179 single-base, 275 multiple/virtual-base, 164 enum, 89 pointer, 34 pointer-to-member and one function type. All type references resolved. There are 2,731 unique cross-platform R0 to ZTI joins.

Alignment retains 145,874 RTTI slot pairs. The 25 runtime tables account for 79 more Windows slots and 16 unresolved tables for 516. The Mac index is zero-based after each typeinfo word. The physical Mac cell VA and storage kind are in align_evidence. The weak flag uses the target symbol definition. A paired D1/D0 gives the D0 index for the MSVC deleting destructor. Pure-only destructor positions remain candidates. Non-virtual thunks are preserved. No separate covariant thunk was required by the aligned symbols.

Overload grouping follows declaring-base order and reverses overloads within a Windows group. Menu extensions and duplicated primary MI methods are excluded. Object::GetImpressiveValue moves from normalized ordinal 581 to 470, supported by a float read at 0x198 in 0x004ff040 and Mac 0x00c3850e. VisualEffectBase, EditorIconShow and ArmyMemberInterface use the corresponding named slot permutations. Fixed maps to Fixed_ on Mac. Template normalization includes tooltip enum casts, integral suffixes and the StateDriven function-pointer argument.

The ICF flag identifies 188 distinct non-pure addresses shared by different normalized Mac function symbols across 14,672 cells. It identifies possible folding, not linker history. Ordinary reuse of one inherited symbol alone does not set it. All users remain listed. The one differing supplied name at 0x00750ed0 is shared between map specializations (table 0x00c431a4, slot 5). The conflicting join remains candidate. Name and start grades are independent. Supplied vtable-derived labels are not an independent holdout.

Unresolved owner types follow. Absence of a Mac spelling alone does not prove Windows exclusivity.

- `BoidFlock`
- `CPUCheck`
- `CWhiteGraphicsInterface`
- `CameraModeFree`
- `CameraModeFree::Serialiser`
- `CreatureSelectMenuPanePopup`
- `EditorIconGraph`
- `GPacketPlayerCheat`
- `LHLinkedList<EditorIconGraph *>`
- `LHSerialiserSTLAssociative<stdext::hash_map<LHRefString,GameThing *,stdext::hash_compare<LHRefString,std::less<LHRefString>>,std::allocator<std::pair<LHRefString const ,GameThing *>>>,LHSerialiserSTLPair<std::pair<LHRefString const ,GameThing *>,LHSerialiserLHRefString,GameThing::Serialiser>>`
- `LevelOfDetail`
- `ObjectDamageClipper`
- `ObjectDamageClipper::Serialiser`
- `PlayerMessage`
- `VortexSave`
- `WallGhostPlace`

## Layout audit

Of all 2,781 R0 records, 2,063 have one size, 18 have finite intervals and 700 retain only a minimum. A minimum of 1 for an otherwise unknown type is only the language floor. Layout rows cover 654 classes and 8,891 spans. All 643 single-size maps sum exactly. All other maps end at the supported minimum. Zero overlaps, holes between spans, zero-length spans or negative gaps were found.

For 462 serialized types, a size push feeds the registration allocation before a direct (437) or indirect (25) registration call. 381 are in the tail region. The other cases use allocations, by-value sizes, constructor stores, parent extents and first child fields. The 0x00401000 vector destructor iterator has seven direct callers. No stride was assigned to an owner solely because it contains the array. For example, the 96-byte stride at 0x005d3943 is internal to BuildingPlacementGatehouse.

The 114 Info orders represent 111 classes. There are 88 directly corroborating Windows array increments. Six placeholder sizes of 4 conflict with the data ranges. GMagicInfo ends at 0x3c, also the first own byte of five children with matching allocation pushes. GDYKInfo uses the direct GSingleMapFixedInfo R1 edge. The export labels GObjectInfo as its segment parent.

All 3,657 serialized declarations are represented, including 3,409 corroborated by matching class, offset and name in save_class_table. The 3,058 Info rows yield 370 accessor spans, 2,516 unnamed CDAT spans and 172 unnamed gaps. Fields take precedence over enclosing base ranges. Constructor stores fill only uncovered bytes and have no invented field names. The 320 exported serialization base edges and 110 Info own starts pass after the two inherited registrations below are distinguished. GMinorSettlementInfo has no own segment. Empty LHPooledAllocator subobjects sharing an offset with data have no separate occupied span.

| Raw exception | Parent evidence | First later own byte |
|---|---|---|
| BuildingPlacementWall::TechLevel at 0xe4, address formation 0x005e13b5 | BuildingPlacementSpline spans 420–424 bytes. BuildingPlacement has later members at 0xec and 0xf0, and the spline has CollisionPoint at 0x1a0. | 0x1b0 |
| VisualEffectEmitter::IsInstanced at 0x15, address formation 0x007da379 | VisualEffectBase allocation is 44 bytes at 0x00c05b1b. It has later members at 0x18 and 0x28. | 0x2c |

Both raw minima violate the first-own inequality. Both offsets lie inside an inherited gap, ruling out ordinary base tail reuse. The registering class is observable. Physical declaration ownership remains unresolved. The layouts split the base span around each byte and keep both registrations visible. After separating them, no other occupied base exceeds a known first own byte.

Named core sizes in bytes are GameThing 16, GameThingWithPos 64, Object 212, Fixed 220, MultiMapFixed 384, Villager 1812, Abode 564, Creature 3336, Platoon 712, Town 5620. Neither Windows nor Mac provides the literal MobileWallHug or Living class. The Villager path runs through StateDriven and Reactable. GMobileWallHugInfo and GLivingInfo are distinct data classes.

The 35 non-template LH3D polymorphic names include base-only RTTI. There are 31 single-size estimates and two tight ranges. LH3DHairySkinShadowRenderStyle has a minimum of 8 and LH3DTextureUniformMorpher a minimum of 16. Their Mac accesses agree with Windows but give no independent upper limit. Six additional LH3D templates and the non-polymorphic LH3DColor also have maps.

## SHA-256 provenance

Only the specified binary images and eight cleanroom_export tables supplied game data. The ZIP digest below covers its in-memory Mach-O member. The output hashes cover the LF-terminated bytes submitted to the writer.

~~~
960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821  white-merged.exe
d6fcb451884015d5aaccca267e094cbd2d1081b647b87983b5a813bba7899400  Mac 1.0.1 ZIP member
ec25e7e0cfb6ef4bc2e1dfb9e77e22b29f4398955b16c1cea3f190472c86f31d  Mac retail
d67991510af43d089fbcbb82a78b74df7dcf40b8c7bcde9f03538c165d77a92c  function_list_v12.tsv
831b5724b647e5934993b3352acd763ba3626b66bcd60665b592f104f7316a9e  function_names_v12.tsv
1dc7db59514272113cf7d8cf8458428fc15d20e2736a09716915a9f447adfff5  class_members.tsv
6a5255c7f2a5c71036f9f83b4765d6b2fe19d74adae2f071dcf0d690acbd1fa6  class_bases.tsv
1eca91bef22ce25a85c4f3652bcbff435715a13acd7f07d6920b79b32240eaaa  save_class_table.tsv
2511b54b39ec1282de43deeb2d82e5030cfdaa2cf48d864c7e04db1b16d8741d  info_layout.tsv
88c221ca0e2b2187b2786eba6d33637e460be148bf167c0ffe0dd8170457ed4e  info_fields_cleanroom.tsv
20732201a4740128b53b1468a06a787814b77dd8888ad7b2c573130990e51cf6  tail_ownership_v12.tsv
8a5877fc53d415a612350567c1b678e8dd41228ab05cb0eeae3b25df7a093236  rtti_classes_v12.tsv
5dbba6a9f009f35fb2e53adba3fbde8c1b6330b8c7524f2f70cce21eb0053c88  class_layout_gaps_v12.tsv
6c8802fc6d1d6e23e728742cb47c2269900a4b0f6f418bf5f9754e0970e1c2f2  vtable_slots_v12.tsv
~~~
