# BW2 v1.2 · Translation-unit closure and COMDAT quarantine

## Gate G2.7

**The numerical targets are met for proposed cores. Full object boundaries remain unverified.** Counts refer to contiguous physical skeleton ranges. Scope clusters, physical pools and deferred envelopes do not establish original object filenames.

| Check | Observed | Assessment |
|---|---|---|
| Unassigned .text | 4,782,700 B (56.5692%) → 1,572,734 B (18.6021%) | ≤ 20% |
| Unique leaf file cores with independent support | 90 | ≥ 80 |
| Leaves with two hard edges | 53 | 37 others have ordered private EH support |
| Tier 3 off-limits in Wave 1 | 300 of 300 | All listed |
| .text [0x00401000,0x00c111cb) | 8,454,603 B in 6,003 adjacent intervals | 100% |
| Function cuts / external Sandman attributions / likely-name votes | 0 / 0 / 0 | Pass |

The gate counts distinct independently supported file cores. Requiring two hard edges would leave **53**, below 80. The Wave 2 unassigned measure counts the unassigned category over the entire virtual .text. Named bodies and physical pools can have open source edges. Treating every remaining single-proven-start scope range without an accepted structural step as unresolved adds 169,330 B and gives **20.6049%**.

| Tier | Ranges | Bytes | Disposition |
|---|---:|---:|---|
| 0 · Verbatim library | 507 | 662,567 | Preserve, including runtime gaps |
| 1 · Leaf | 90 | 303,120 | Unique .cpp core, no detected foreign or untyped emission or crossing static component |
| 2 · Standard / held | 5,106 | 6,763,026 | Includes unplaced ranges and physical pools. Deferred ranges stay unsplit |
| 3 · Magnet | 300 | 725,890 | Wave 1 off-limits, match last |

## Boundary evidence

Addresses are image VAs with half-open ranges. Skeleton sizes include fill. The split table leaves identified fill unowned. Of 6,004 unique edges, 378 are hard proven, 158 hard strong, 1,536 soft and 3,932 deferred. Safe COFF or equivalent byte-proved assembler/IME endpoints qualify as proven. A file core plus an ordered R4/vftable, XCU or isolated storage step qualifies as hard strong. Shared edges inherit the strongest support. Private EH alone does not harden edges.

The 48,448 proven and 9,520 candidate starts are counted separately. The running maximum function end protects nested extents, including 314 overlapping adjacent pairs. Only non-ICF proven starts with proven or strong names vote for scopes. All 188 distinct shared slot targets are excluded. EH counts include local EH records and funclets, with out-of-line stub counts in notes.

The 229 file cores use 1,779 file operands from file_lines and the frozen skeleton checked against the containing host. Soft scope runs bridge equal successive scopes in one subsystem, limiting gaps to 24 cells unless paired Mac frame indices differ by at most 24. Competing file, library and mixed-pool claims block bridging. 538 unsupported strong singleton names stay deferred.

The Mac 1.0.1 i386 image yielded 108,166 distinct frame starts and 1,233 initializer slots. Exact eligible spellings supplied 13,903 frame indices and 250 initializer indices. Notes give first and last frame indices in Windows order, which can reverse. Initializer sequence is cross-check context only.

## Structural coupling

The 1,712 isolated storage candidates form 603 frozen components. 487 retain multiple eligible accessors. 384 fit a single unopposed interval. Mixed islands remain separate. Competing file, archive and transitive claims stay open. Every component ID appears in the storage evidence. Candidate storage does not establish private linkage.

The first eligible exact-address reference supplies a vftable candidate. 105 more tables have an XC vptr store and same-class nonfolded slots confined to one interval. PE pointers lead through R4, R3 and R2 to R1. Shared records use the first accepted hierarchy. Five differences between slot and section extents stop at the last validated slot. Non-RTTI slot runs without class identity cannot establish a class name.

The XCU window [0x00d6f01c,0x00d70328) contains 1,219 slots, 57 null. Non-null values agree with tail sites. Five other startup thunks refer to earlier CRT slots. There are 279 coupled .data and 1,633 coupled .bss records. The ownership map is sparse outside .text.

Link indices are one-based skeleton positions. Blank indices preserve unresolved, external, null, shared or padding records without inventing owners. Each stream uses a longest nondecreasing subsequence of candidate indices.

| Stream | Raw candidates | Adjacent inversions | Retained | Held for order conflicts | Retained inversions |
|---|---:|---:|---:|---:|---:|
| .text main and final candidate | 5,998 | 0 | 5,998 | 0 | 0 |
| .rdata slot runs | 3,000 | 332 | 2,561 | 439 | 0 |
| .rdata$r R4–R1 | 7,660 | 43 | 7,586 | 74 | 0 |
| .CRT$XCU | 772 | 77 | 667 | 105 | 0 |

Rejected references retain their physical addresses and candidate names. A first reference can be a later consumer. Weak external overrides, LARGEST selection and ICF are possible explanations. The merged image cannot distinguish them for individual rejected records. The retained order check cannot prove rejected owners. COMDAT_ANY is an emission policy hint.

## Runtime, tail and audio reconciliation

All 30 cleared intervals (103,339 B) have explicit categories. The 615 proven .text COFF placements cover 117,775 B, including 99,583 B in 29 cleared intervals. The remaining interval [0x00ad4b01,0x00ad4b20) contains the strong-only __purecall through 0x00ad4b15 and 11 B fill. DirectInput data remains strong. The SDK GUID at 0x00d061f8 retains all 16 bytes. Seven internal archive boundaries fall inside function extents and remain annotations at 0x00ad4a20, 0x00ad4b9b, 0x00ad4ea0, 0x00ad9737, 0x00ad9d0c, 0x00adfb80, 0x00ae00a9. RenderWare region hints carry no object proof.

The tail [0x00b550a0,0x00c111cb) spans 770,347 B. Its 7,828 linked records contain 744,053 payload bytes and 26,270 fill bytes. The last 24 B at 0x00c111b3 lack registration evidence and stay deferred. The 408 role corrections comprise 274 unwind entries and 134 EH stubs. All 1,892 stubs load the recorded FuncInfo and each FuncInfo points to its unwind map. The 184 multi-host stubs and 225 unwind entries are shared_eh_comdat. XC and atexit links express structural associations.

All 5,257 audio rows are joined by function start. Raw lengths total 683,487 B, with 682,675 distinct bytes after nested records. In previously unassigned rows, strong subsystem labels cover 141,077 B and proven/strong function labels cover 150,107 B. These overlap. No input column uniquely identifies the blueprint's 147,807 B subtotal, so that figure is unverified. The physical audio-band category spans 216,304 B including fill and members of supported bands. A non-prior band requires an eligible strong subsystem or proven/strong role or symbol anchor. Other band observations remain annotations. None becomes a filename claim.

## Magnet screen and BW1 correspondence

The 304 screened .text intervals include 300 Tier 3 holds and four Tier 0 archive holds. All 118 mixed pools are included. Tier 3 rows report 766 foreign vftables and 92 distinct foreign weak virtual bodies. The map adds 977 related .rdata slices and 21 unplaced .rdata hazards. Count .text rows for totals because the related .rdata rows detail the same observations.

The screen compares primary file or P/S scope with raw first-reference classes and non-ICF Mac weak virtual bodies aligned at proven or strong grade. Foreign base classes, at least three external scopes and mixed template pools trigger quarantine. Order-rejected references remain hazards. Header names are proposed prerequisites derived from classes, direct bases and serializer arguments. Missing class identity and shared pointers limit attribution.

BW1 Matching carry-overs are src/Lionhead/LHLib/ver5.0/TbIME.cpp [0x00af0ac0,0x00af1200) and TbIMEImpl.cpp [0x00af1200,0x00af3a50). Both have frozen source-build byte proof and corresponding BW1 splits. Another 28 Matching LH paths are scope or filename analogues only, including LHFile, LHMem, LHConnectionServer and LH3DRender. The skeleton notes identify them. No BW2 linking status is implied.

## Separated paths

Repeated operands establish a common path. Mixed gaps can contain ANY islands. Named intervening files support separate contributions. In other gaps the data cannot distinguish an include from a different object. Each core retains a separate suffix.

| Source | Original core starts | Evidence in successive gaps |
|---|---|---|
| ArmyUtils.cpp | 0x0040d710, 0x0040f420 | unresolved |
| Platoon.cpp | 0x00420e60, 0x00426ae0, 0x0042a050 | unresolved / unresolved |
| Creature.cpp | 0x00457820, 0x00459be0, 0x0045b220, 0x0045edf0, 0x00460610 | unresolved / unresolved / unresolved / unresolved |
| Creature3DAction.cpp | 0x00467e90, 0x00469800 | unresolved |
| CreatureAction.cpp | 0x00475440, 0x00477560, 0x00478c80, 0x0047d090, 0x004847b0, 0x00487100 | unresolved / unresolved / unresolved / unresolved / unresolved |
| CreatureSubActions.cpp | 0x004c6120, 0x004c8e10 | unresolved |
| Villager.cpp | 0x00691da0, 0x00694080 | unresolved |
| VillagerArmySubStates.cpp | 0x006977c0, 0x0069a9e0, 0x0069bd70, 0x006a0040 | unresolved / unresolved / unresolved |
| VillagerDomesticSubStates.cpp | 0x006a6ee0, 0x006a87b0, 0x006ab740 | unresolved / unresolved |
| VillagerMainSubStates.cpp | 0x006b28f0, 0x006b5950 | unresolved |
| VillagerPlaytimeSubStates.cpp | 0x006bd100, 0x006c0f00 | unresolved |
| VillagerReactionSubStates.cpp | 0x006c2e80, 0x006c4ee0 | unresolved |
| EpicObject.cpp | 0x007613e0, 0x00762e40 | unresolved |
| Town.cpp | 0x007791f0, 0x0077b320, 0x007805e0, 0x00784130 | unresolved / unresolved / unresolved |
| Utils.cpp | 0x007a2160, 0x007a4e60, 0x007a69f0 | unresolved / unresolved |
| VisualEffectBase.cpp | 0x007d70b0, 0x007d8e70 | 1 mixed |
| Abode.cpp | 0x0080e020, 0x0080ff60, 0x00811b70, 0x008133b0 | unresolved / unresolved / unresolved |
| MiracleEffect.cpp | 0x00844c70, 0x008461d0 | unresolved |
| MiracleLightningBehaviour.cpp | 0x00848270, 0x0084a1d0 | unresolved |

## Verification scope

Independent UTF-8 LF table readback checked coverage, start totals, adjacency, sizes, edge agreement, index-to-unit identity, ordered assigned streams and quarantine inclusion. No split overlaps another. Identified alignment fill is unowned. Only the permitted clean-room TSVs, frozen Wave 3A inputs, Windows image, Mac 1.0.1 image and BW1 path/status references were used. All results are static preparation.
