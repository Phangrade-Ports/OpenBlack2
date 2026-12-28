# Wave 3B-1 · Windows v1.2 ABI and naming

## Gate G2.6

**Record coverage and observed holdout thresholds pass. Full ABI recovery remains open.** Every proven ordinary start has a record. The accepted overlay has zero known pop contradictions after explicit exclusions. Applying those exclusions is essential. The frozen baseline alone still contains 24 strong conflicts. An unobserved return or an unsized prototype is not a verified match.

| Check | Result |
|---|---:|
| Proven ordinary starts with records | 42,792 / 42,792 |
| Named candidate starts with records | 2,152 / 2,152 |
| Signature rows | 44,944 |
| Proven starts with a numeric pop and classified return, including hypotheses | 38,508 / 42,792 |
| Proven starts with unobserved pop | 670 |
| Proven starts with unknown return kind | 4,152 |
| Both fields unresolved | 538 |
| Baseline rows audited | 27,539 / 27,539 |
| Exclusions by prior grade | 0 proven, 24 strong, 43 likely |
| Known unresolved proven or strong pop contradictions retained after exclusions | 0 |
| New rows with abi_check equal to pass | 2,421 / 2,421 |
| New rows with abi_check equal to contradicts | 0 |

The EH pool contains 408 reclassified function starts. The tail table assigns 211 proven starts to unwind code, 63 candidates to unwind code and 134 candidates to EH stubs. Subtracting 211 from 43,003 leaves 42,792. Subtracting all 408 from the proven count would remove 197 starts twice. XC, dispatch, table and registered atexit bodies remain ordinary. The signature table includes the 2,089 previously named candidates and 63 new candidates. All joins use numeric VA. No baseline name or start grade was overwritten.

## Holdout

| Prediction grade | Correct / predicted | Errors / predicted | Observed precision | Error ceiling |
|---|---:|---:|---:|---:|
| strong | 432 / 432 | 0 / 432 | 100% | 0.5% |
| likely | 151 / 151 | 0 / 151 | 100% | 3.0% |
| combined | 583 / 583 | 0 / 583 | 100% | — |

The test masked 1,067 / 10,674 proven identities, the nearest whole number to 10%. It recovered 583 and abstained on 484. The unit of scoring is an address with an exact Mac symbol prediction. Abstentions are outside the precision denominators. These are empirical results, not population error bounds.

| Seed channel | Under 32 bytes | 32–127 | 128–511 | 512 or more | Held / total |
|---|---:|---:|---:|---:|---:|
| Vtable | 515 | 268 | 121 | 29 | 933 / 9,332 |
| Script native | 15 | 39 | 53 | 2 | 109 / 1,078 |
| Static string table | 5 | 11 | 5 | 0 | 21 / 216 |
| RenderWare | 1 | 2 | 1 | 0 | 4 / 48 |

Within each channel and size band, sort by ascending SHA-256 of the ASCII string 3B-1/ followed by the lowercase zero-padded VA including 0x. Assign floor counts and distribute remaining places by largest fractional remainder, breaking ties by channel and band in lexical order. Mask all selected addresses together before constructing anchors. No likely or strong baseline names were training seeds. No aligned Mac target field served as a held-out answer. Exclude flagged multi-identity bodies, purecall, the two RenderWare folds and the specified hub addresses from both sides of propagation. Refit on the full proven set for production.

The slot rule reads Mach-O i386 pointers and external relocations directly around each primary ZTV, using the PE table and Mac table bases. Search relative slot shifts from -4 through +5. Require two distinct surrounding known targets, at least one adjacent, no conflicting known anchor inside the bracket, a unique unused Mac identity and compatible cleanup. Strong requires both immediate neighbors and at least four anchors within three slots. Omit adjacent overload ambiguities. Reject duplicate predictions for the same Mac identity.

The graph rule compares ordered direct calls at equal-length caller sites and intersections of known callees. It checks unique Mac symbols, FDE membership, span ratio strictly between 0.4 and 3, parameter width and Windows exits. Support counts shared member displacements and constants, with two points for an identical literal. Require two graph anchors and two support points, three anchors and one point, or an aligned caller and literal. Four anchors with three support points qualify as strong. Only strong predictions enter the second pass. Second-pass-only additions stay likely. A conflicting graph and slot vote is discarded.

**Scope of validation.** Slot brackets account for 432 strong and 150 likely successes. The second graph pass accounts for one likely success. No first-pass-only graph prediction was scored. The aggregate precision is dominated by vtables. The seven production graph additions have limited independent validation. The precision field carries the pooled grade result for propagation. Independent rows use the word independent for evidence outside this masked prediction test, including archive matches, frozen alignments, registrations and data associations. Their precision was not estimated separately. The approved input list did not include the earlier holdout script or standalone Movies executables. This is a fresh stratified test. Movies evidence is limited to the frozen audio crossmatches.

## Additive names and roles

| Channel | Addresses |
|---|---:|
| Proven CRT/SDK identities and one strong purecall | 551 |
| Primary or inherited functions | 108 |
| Deleting destructors from slots | 65 |
| MI adjustor thunks | 10 |
| Vector iterators and vector deleting role | 3 |
| Mac function-local static owners | 268 |
| XC initializers including four dispatchers and one table initializer | 597 |
| Registered atexit destructors | 720 |
| ScriptLibrary crossmatches | 64 |
| Audio symbol matches | 25 |
| Graph additions | 7 |
| RenderWare closures | 3 |
| Total | 2,421 |

The delta contains 551 proven, 260 strong and 1,610 likely rows. Of these, 2,358 have proven starts and 63 have candidate starts. There are 1,317 storage-associated role labels. The remaining 1,104 include compiler and device roles. The total counts addresses, not distinct linker exports. Of 42,792 proven starts, 25,450 had baseline labels and 14,984 still have neither a baseline nor a new label before exclusions.

Only main-image archive placements intersecting listed ordinary starts qualify. Of 1,078 proven placements, 462 belong to the DLL. The EXE has 616, of which 603 intersect the ordinary list. Those include 47 baseline addresses, six compiler-numbered labels withheld and 550 new identities. The strong purecall at 0x00ad4b01 is a single runtime handler, not 1,312 aliases. C library COFF names may lack parameter lists. Repeated archive-private spellings at different addresses retain their object members.

For storage roles the symbol column identifies the associated data, and the demangled column names the action. The evidence requires a registration link plus a matching PE operand or access edge. Function-local ownership requires a recoverable enclosing Itanium symbol and a unique ordinary accessor. Global grades bound these labels. Neither type of data association enters graph training. The audio and DLL channels retain their source grades. No new label replaces a baseline address.

There are 164 shared rows with semicolon-delimited aliases. The 3A-1 sets include only accepted slot grades. They need not exhaust low-confidence or unaligned slots. The pre-existing shared baseline address 0x00750ed0 is excluded from propagation, and the signature does not select a single prototype. The three specified hubs 0x0051d7a0, 0x00517ab0 and 0x0061cab0 retain 138, 174 and 58 aligned identities respectively.

The reverse iterator 0x00401000 computes the array end, subtracts stride before invoking the ECX callback and pops 16 bytes. The forward iterator 0x00401040 calls before adding stride and pops 16. Their ??_I and ??_H signatures match BW1W120 spellings. The separate EH variants ??_M and ??_L are archive-backed at 0x00ad98b8 and 0x00ad9918. The ??_E role at 0x009e0630 tests the array flag, reads the count at -0x4, walks a 12-byte stride backwards, invokes ??_I at 0x009e066d and conditionally deallocates. The class is unresolved. Scalar ??_G forms at 0x005a2040 and 0x005a39a0 test bit 0 without an array branch. Mac D0 names identify corresponding deleting roles. The Windows flags word remains explicit in the ABI.

## ABI evidence and limits

Static i386 decoding followed reachable conditional branches, local jump tables where bounded, and direct tail targets. A bounded continuation scan recovered 99 additional exit sets across split ranges without changing the inventory. Indirect tail consensus uses same-object virtual dispatch with a consistent destination pop. The separately inspected 0x004febd0 tail loads the info pointer at 0x40 and dispatches through 0x38, matching GObjectInfo slot 14 at 0x00402b00. An unobserved pop means no trustworthy numeric exit, including unresolved indirect jumps, imports and non-returning paths. It never means ret 0.

The stack column is the greatest aligned end of an observed argument read relative to entry ESP plus 4. It measures extent, not a count of distinct bytes or a complete parameter list. Register flags describe observed use before overwrite. Stack allocation pushes, alignment instructions, indirect calls, partial registers, joins and frame changes can obscure a live-in. The decoder keeps a first state per instruction. ECX evidence, virtual dispatch, register use and cleanup shape inform convention selection. An unused this pointer can resemble a static routine. Custom includes optimized register helpers and indeterminate cases. VM pops are separate from native stack cleanup. Subsystem defaults do not override individual evidence.

| Baseline comparison | Rows |
|---|---:|
| Equal explicit width including recognized deleting wrappers | 22,761 |
| Caller cleanup, including stack corroboration | 2,879 |
| Varargs with caller cleanup | 24 |
| Register-adjusted layouts | 140 |
| Hidden return with Windows output write and EAX alias | 230 |
| Additional hidden returns supported by Mac ret 4 and Windows extra word | 151 |
| Additional deleting flags | 5 |
| No sized list or unresolved by-value type | 1,050 |
| Sized list, no resolved return during audit | 232 |
| Pop conflicts quarantined | 67 |

Pointer and reference arguments occupy one word. Small integral parameters use aligned words. Double and long long use eight bytes. Named aggregates use exact strong 3A-1 sizes when available, including 12 for MapCoords and LHPoint and 48 for LHMatrix. The serialization table independently records LHPoint and LHMatrix widths. LP3D occupies 12 bytes at 0x00a801e0. Three consecutive scalar loads at 0x00a802a2, 0x00a802b0 and 0x00a802be precede the separate float in a 16-byte layout. Unresolved aggregates stay unsized. C spellings without a parameter list cannot be fully compared. The unsized group includes 116 proven, 570 strong and 364 likely names. The no-return group includes 187 proven, 17 strong and 28 likely.

Apply the discrepancy table as an exclusion by VA and prior name before using the baseline for Windows declarations. Each row retains its original grade. The candidate disposition suppresses the proposed signature. It does not establish a replacement name. The expected columns model callee-popped explicit arguments, caller-cleaned static calls and an extra hidden word. Register checks precede exclusion. A single extra word alone does not prove SRET. At 0x0048e440 the stack input feeds an object load and EAX returns an index. At 0x0092a070, 0x0092bad0 and 0x0092e070 related serialiser signatures consistently lose a word against the Mac long long layout. The precise platform type remains open. The DLL comparison also flagged 0x00928420, deduplicated by address and prior name.

There are 830 hidden-output classifications across all records, including 345 candidate-grade cases. Output-buffer helpers can mimic structure returns. Caller result use, return-site definitions, direct tails, related Mac epilogues and compatible BW1 evidence inform the other return channels. 2,026 rows mark BW1-corroborated return evidence, including the two vector helpers. The cross-check uses normalized Windows decorated signatures and matching Mac class and method names. It is corroboration only. Last-call residue can represent a forwarded result or void. The 3,653 weak void hints are explicitly candidate grade. Unknown returns remain unknown where evidence is insufficient. Width-only words, uintptr_t, aggregate, float_or_double and bracketed roles are analytical placeholders. No field is a ready-to-compile declaration. A pass on a new name means no observed ABI conflict under the recorded evidence. Fourteen archive rows and one DLL import have identity evidence without measured cleanup. The holdout propagation rules require numeric cleanup.

## RenderWare closures

**0x00b01b40** · RwStreamReadInt16;RwStreamReadInt32;RwStreamReadReal. The 80-byte body reads three stack arguments, calls 0x00b011f0 at 0x00b01b53, and returns the stream or zero with caller cleanup. There are 125 direct sites in 19 Windows owners. Paired calls distinguish the Int32 tag from the payload. The three payload matches below establish the alias set. XyanideD.map lists separate babinary.obj implementations at 0x005959c0, 0x00595db0 and 0x00595bd0 respectively.

| Windows caller | Tag site | Payload site | Payload bytes | Mac 1.0 payload | Mac 1.0.1 payload | Alias |
|---|---|---|---:|---|---|---|
| RwpDeserializeUInt16 | 0x00b5317f | 0x00b531ad | 2 | 0x002481f3 | 0x00248283 | RwStreamReadInt16 |
| RwpDeserializeUInt32 | 0x00b5306f | 0x00b5309d | 4 | 0x00247fad | 0x0024803d | RwStreamReadInt32 |
| RwpDeserializeReal | 0x00b531df | 0x00b5320d | 4 | 0x002482c1 | 0x00248351 | RwStreamReadReal |

**0x00b027a0** · _rwNullDeviceSystem is a descriptive name for the NullSystem fpSystem role. RwEngineOpen calls _rwDeviceGetHandle at 0x00b005ab. The getter at 0x00b02a00 returns 0x0178cc8c. Its field at 0x4, cell 0x0178cc90, holds 0x00b027a0. The callback has four observed argument words and a 17-entry request switch at 0x00b029b4. Its operand at 0x00b02839 references “Invalid subsystem number” at 0x0178ccc4. XyanideD.map places __rwDeviceGetHandle at 0x0059c820 and the same diagnostic at 0x0099e2dc in rwcore:xbdevice.obj. That supports the device-system role, without proving the private null-driver spelling.

**0x00b509c0** · The bytes 66 33 c0 c3 encode xor ax, ax followed by ret. The upper half of EAX is untouched. EraseLPBodyObj calls it at 0x00abb8f1 and zero-extends AX at 0x00abb901. The corresponding calls at 0x005a4b3b and 0x005882f7 target RwpBodyGetTypeId in Mac 1.0 and 1.0.1. An independent literal-pointer scan over all raw PE sections equals the 24 cells listed below. No other literal callback cell was found. Physical cell membership is exact. The four aligned StateDriven spellings retain likely grade. The direct alias is strong.

| Owner | 759 GetInDanceStateID | 760 GetInScriptStateID | 761 GetInNavigatingScriptStateID | 762 GetInFlockStateID |
|---|---|---|---|---|
| SiegeWeapon | 0x00c21cc8 | 0x00c21ccc | 0x00c21cd0 | 0x00c21cd4 |
| SiegeWeaponCatapult | 0x00c24128 | 0x00c2412c | 0x00c24130 | 0x00c24134 |
| Ship | 0x00c93770 | 0x00c93774 | 0x00c93778 | 0x00c9377c |
| StateDriven | 0x00c943a8 | 0x00c943ac | 0x00c943b0 | 0x00c943b4 |
| TransportShip | 0x00c97928 | 0x00c9792c | 0x00c97930 | 0x00c97934 |
| AmbientAnimal | 0x00cd18d8 | 0x00cd18dc | 0x00cd18e0 | 0x00cd18e4 |

All evidence was obtained statically. The final checks re-read the three tables, verified unique addresses, original sizes and start grades, complete eligible coverage, no overlap between new and baseline addresses, exact discrepancy dispositions, holdout counts, alias membership and LF endings.
