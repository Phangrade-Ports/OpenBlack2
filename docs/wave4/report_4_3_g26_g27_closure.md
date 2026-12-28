# BW2 Windows v1.2 · Wave 4-3 · G2.6 and G2.7

**Both gates remain partial.** No proven or strong pop contradiction survives in the accepted overlay. Cleanup is still open at 108 starts. The strict leaf count remains 53, short of 80 by 27.

This is a static delta against frozen Wave 3, with no edits to the source inventories. The Windows PE and Mac i386 images were read as data. The retail Mac binary is 1.0. The separately authorized 1.0.1 ZIP member matches the frozen digest and supplied the symbol and body comparisons.

## G2.6 · Signature coverage

| Metric | Wave 3 | With delta |
|---|---:|---:|
| Proven ordinary starts | 42,792 | 42,792 |
| Numeric cleanup | 42,122 | 42,619 |
| Newly verified nonreturn | — | 65 |
| Unobserved cleanup | 670 | 108 |
| Unknown return field | 4,152 | 3,941 |
| Both fields unknown | 538 | 103 |
| Numeric cleanup and classified return, including hypotheses | 38,508 | 38,819 |
| Strong baseline conflicts before dispositions / retained | 24 | 0 |

The denominator uses the frozen intersection of 211 proven starts with the 408 EH reclassifications. The other 197 were candidates. This differs from the earlier 42,595 planning figure. The 948 delta rows are keyed by group and VA. Among 211 return upgrades, 170 also received numeric cleanup. A verified nonreturn overrides any old result hint for ABI use. Of 65 such rows, 38 still have an unknown return field and 27 had an earlier result hint. No artificial void value was assigned to either group.

### All 67 conflicting bindings

| Disposition | Prior strong | Prior likely | Total |
|---|---:|---:|---:|
| withdraw_wrong_mac_match | 12 | 30 | 42 |
| register_or_custom_abi | 9 | 13 | 22 |
| platform_type_width_delta | 3 | 0 | 3 |
| hidden_sret_or_flags | 0 | 0 | 0 |

Join each discrepancy by VA **and** prior name. Suppress the original Windows prototype in all 67 cases. For the 25 layout cases retain only the recorded Windows cleanup and evidenced channels. A likely custom layout stays out of identity propagation. Withdrawal rejects a Windows binding, and does not prove that related source code never existed on Mac. Disposition grades refer to this decision. No replacement name was proven. All 27,539 baseline identities are preserved. The 67 exact Mac symbols have decoded 1.0.1 bodies and the Windows pops agree with the frozen observations. Four disputed starts were candidates. The overlay retains no conflicting proven or strong prototype, including after checking newly measurable explicit widths. At 0x00851330 the caller clears the argument. The likely Mac instance alias at 0x00b5235a yields to the four-word D3DXFilterTexture import. The 3B-1 holdout was not rescored.

* At 0x0092a070 and 0x0092bad0 the Mac mangling encodes long long with two words at EBP+24h/+28h. At 0x0092e070 the corresponding offsets are +28h/+2ch. The PE forwards or stores one word at that position and pops 36, 36 and 40 versus 40, 40 and 44 bytes. Both images are i386. The Windows typedef and signedness remain unknown.
* 0x00928420 passes state in EAX and length in ECX. Two stack words are cleared at 0x00928892 after the call. At 0x005f6950 Mac skips its third input and Windows overwrites EDX. The exact optimized source signature remains tentative.
* 0x005108d1 lies inside the store at 0x005108ce. 0x004ed97a is skipped alignment and 0x00a700b0 is reached inside an existing frame. These findings do not change the frozen start inventory. No extra word established both an output write and returned-address alias or a deleting-wrapper flag.

### Cleanup · 670 starts

| Evidence | Rows |
|---|---:|
| IAT stdcall / CRT cdecl / callback cdecl | 93 / 2 / 3 |
| Direct numeric tails / decoded CFG returns / EH adapter | 44 / 3 / 1 |
| Caller stack balance / reverse through sole tail | 62 / 2 |
| Virtual destinations / measured overrides / related override family | 84 / 18 / 36 |
| Reaction dispatch / registered serialiser callbacks | 93 / 56 |
| Verified nonreturn | 65 |
| Opaque tails / mixed slot cleanup / computed CRT jump | 96 / 11 / 1 |

**497 numeric results** comprise 5 proven and 492 strong. Strong results are inferences from Windows ABI evidence, including external import contracts. They are not all literal ret immediates. Follow reachable branches, bounded switches, continuations and direct tails. At 0x009ebef0 the eight-entry table reaches two plain returns. At 0x00ad6024 continuation code reaches four plain returns. The switches at 0x009e8350 and 0x009e8ca0 converge on opaque instance tails. A jump into the saved EH context is nonlocal. The 0x00ad91e7 adapter instead replaces two incoming words with the caller return address.

For virtual jumps, compare implementation cleanup across available receiver tables or a shared override contract. Exclude purecall as a returning implementation. In 36 image-wide consensus cases the receiver remains open and at least two concrete recorded destinations agree. This is conditional on table coverage. 0x0067b560 demonstrates the limit of identical code folding, with both 0 and 8 bytes at slot 3. No single pop is assigned. The TSV lists every remaining VA, terminal instruction and blocker.

The 0x00b7a700 initializer stores 93 dispatchers in a 64-byte Reaction table. The nine Reactable primary tables agree per slot, with 81 pops of 8 and 12 of 12. The 56 callback registrations pass through 0x0092a050. At 0x0092a0d0 the consumer pushes one argument, dereferences the EAX result and restores ESP itself.

Nonreturn evidence covers 55 throw paths through 0x00ad9b13, two ExitProcess endpoints, two CRT exit paths through 0x00ad794e, one exit/longjmp dispatcher, three direct tails, longjmp and _JumpToContinuation. The CRT exit wrappers pass zero as the return-to-caller flag to 0x00ad787a, reaching 0x00ad77b6. Nonreturn means no ordinary return to this caller.

### Return channels · 4,152 starts

| New channel | Proven | Strong | Likely | Total |
|---|---:|---:|---:|---:|
| int_or_ptr_eax | 1 | 111 | 6 | 118 |
| bool_al | 0 | 41 | 0 | 41 |
| void | 0 | 22 | 30 | 52 |
| Total | 1 | 174 | 36 | 211 |

Trace reaching EAX, AL, EDX, x87 and XMM0 definitions back from reachable returns, preserving calls, unresolved transfers and partial writes separately. Inspect first use or overwrite before another call or branch in a window up to 15 instructions. The Windows scan found 16,395 distinct direct sites for 2,146 starts. The other 2,006 require indirect or callee evidence. Mac register checks covered 1,656 exact proven or strong pairs, including 12 disputed pairs inspected separately and excluded as positive votes. The remaining 28 proven or strong labels had no exact Mac text pair. A Mac call or out-of-range transfer is inconclusive.

Evidence includes 56 callback result dereferences, 53 Reaction consumers, 56 terminal imports, two address-returning vtable targets, one CRT contract, two direct live-outs and 41 multi-caller void inferences. The Reaction consumers zero-extend AL at the 0x005c3435 call, compare EAX after 0x0067f08f or save EAX after 0x005c3edc. AL identifies the consumed byte channel, not a proven C++ bool. No new EDX:EAX, ST(0), XMM0 or hidden-result claim cleared the evidence threshold.

Overwrite-based void requires distinct sites in at least two distinct proven owners, no observed result use and compatible callee exits. Eleven also terminate in the COFF free path, while 30 are likely only. The other 11 void upgrades end at LeaveCriticalSection. Keep the 36 likely upgrades separate from the 175 proven or strong results. Excluding likely upgrades leaves 3,977 unknowns. Of the 3,941 unchanged fields, 3,150 lack a decisive consumer or forwarded result, 753 have insufficient local or mixed exit evidence and 38 are nonreturning.

## G2.7 · Independent boundary audit

| Frozen set | Checked | Two hard edges | Strictly qualified |
|---|---:|---:|---:|
| Tier 1 | 90 | 53 | 53 |
| Tier 2 distinct single-file cores | 75 | 10 | 0 |

The 165-row audit includes all single-file Tier 2 controls and excludes separated multicore paths. No grades changed. All 6,003 original intervals tile .text without cutting an inventoried function. The frozen unassigned subtotal was not reclassified. No proposed core is a proven original object.

The edge pass used no signature labels, spread predictions, likely names or inferred class-scope votes. It verified binary FILE operands and ordered coupled splits, replayed isolated-storage accessor membership, checked Tier 0 endpoints, adjacent files, unique string and float pools, private EH, magnet IDs and overlaps. Weak slots were screened by address against frozen hazard findings. A FILE core plus ordered R4/vftable, XCU or isolated storage support hardens the core under 3B-2. Among 53 strict leaves, 37 have R4/vftable support, 32 have XCU and 17 have isolated storage, with overlap. Six have additional candidate-inclusive component crossings, recorded explicitly. None splits a component between proven ordinary accessor sets. Foreign-emission clearance uses the frozen 3B-2 screen, not proof of complete compiler emission.

All 37 open leaves lack an ordered non-EH step at either cut. Of these, 32 have exclusive nonpath literals and five have none. Pool locality and private EH corroborate the file but do not pin the intervening code. Ten two-edge Tier 2 cores carry foreign or untyped emission holds. ScriptRelease has distinct neighboring FILE paths, yet the messages and paths feed the same 0x00735d20 logging sites. Counting those twice would break independence. The TSV gives each cut's neighboring interval and reason. The strict count remains **53 of 80**.

## SHA-256 ledger

Digests cover the binary inputs, verified clean-room inputs, frozen tables and reports used, and both output tables. The report digest is supplied separately to avoid self-reference.

| Artifact | SHA-256 |
|---|---|
| Windows v1.2 merged PE | `960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821` |
| Mac 1.0.1 i386 ZIP member | `d6fcb451884015d5aaccca267e094cbd2d1081b647b87983b5a813bba7899400` |
| Mac 1.0 retail control | `ec25e7e0cfb6ef4bc2e1dfb9e77e22b29f4398955b16c1cea3f190472c86f31d` |
| manifest.tsv | `050883e572fe5348d103e11f32e22fa1773ca5e5b4b3771d438389755e038688` |
| function_list_v12.tsv | `d67991510af43d089fbcbb82a78b74df7dcf40b8c7bcde9f03538c165d77a92c` |
| function_names_v12.tsv | `831b5724b647e5934993b3352acd763ba3626b66bcd60665b592f104f7316a9e` |
| file_lines.tsv | `222ff671d51413be49e2dc868203245d05aba87621085d9f34f725c9be99d21e` |
| function_signatures_v12.tsv | `816a34a672f571db2e2b27ddad4ba37ad13ce82de86447a05cab12209262ef08` |
| function_names_wave3_v12.tsv | `5a36b63c4bee981a462b02de1d6ea1610962c959acbd55ebcc678ae8a755b24a` |
| abi_discrepancies_v12.tsv | `4036108e35d7306729abdb2b3dd3015d4cdbc708ad3d8b35a5111f2bc68d0453` |
| tu_skeleton_v2_v12.tsv | `8baf080c75ca7f478d321ba020fb9d4abbd8716251cd611be3ab2704ed08d62b` |
| tu_section_splits_v12.tsv | `44de4adb0c19b91d714ae65767a93918709c7aebf777ae79f7ed33c2ac072742` |
| comdat_magnets_v12.tsv | `bd43181c6d27bedcdfec9386570214bb400a26f83c82d4e4b1d93620273876f6` |
| global_access_edges_v12.tsv | `0b969170ee73fce23965e7d82927dc2804e8f23b909b244eeb007e9c82e55581` |
| globals_v12.tsv | `8b23bda9738f4f9374d598601143b56bb5da9a217a8fa170f883ca5d8f7ecaad` |
| section_map_v12.tsv | `7e437af91bebd7cf1d2b067730fe342fc278b426f6e6bb5a1c86052d2b946490` |
| crt_sdk_placements_v12.tsv | `858d7a58ca1f334cb28a96f197617de7164aa649bfaf1ebee43491fe01639a17` |
| rtti_classes_v12.tsv | `8a5877fc53d415a612350567c1b678e8dd41228ab05cb0eeae3b25df7a093236` |
| vtable_slots_v12.tsv | `6c8802fc6d1d6e23e728742cb47c2269900a4b0f6f418bf5f9754e0970e1c2f2` |
| class_layout_gaps_v12.tsv | `5dbba6a9f009f35fb2e53adba3fbde8c1b6330b8c7524f2f70cce21eb0053c88` |
| report_3b1_signatures_and_naming.md | `2ca81e5297e56622c12980df7f26947e4e2facbc5331200bec79c557227b90ba` |
| report_3b2_tu_closure_and_magnets.md | `2324417f162700795489cb3b951b727b35cc19bcfaf18f92c1c83aabcb09142b` |
| report_3b3_repo_architecture_and_gates.md | `5cf4275d02e9a213685f505f7d0a1fae8b908e8a2363cc2d9fbc5f648be0b56d` |
| abi_reconciliation_v12.tsv | `7da12a9d3fd69840f3df0e11eeba823b9344b0d27f25465e2638bb84b64fe25e` |
| leaf_hardening_v12.tsv | `4c0345f1bc016956272a136410f4ab35935e564e84bfdf89f9cf57d06e10fce5` |
