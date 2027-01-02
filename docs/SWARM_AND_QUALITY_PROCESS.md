# BlackWhite2_DecompResearch swarm execution and quality gates

This is the operating procedure for the BW2W120 pilot and subsequent AWS runs. The [engineering charter](../AGENTS.md) governs source and evidence. [Carbon readiness findings](carbon_readiness_review.md) and the Wave 3/4 reports describe the research inputs. The execution waves below use those inputs.

**Scale remains conditional.** Record the 50-function calibration pilot's actual spend, attempts, compile failures, strict matches and elapsed time. Before renting the fleet, demonstrate the compiler path, checkpoint recovery, escalation, header and review gates on the pinned worker image. A missing gate blocks promotion. The plan describes worker and Coordinator requirements. Running the local build alone does not certify the AWS image, AST checks or pilot.

## Entry and worker image

**M1 — Close both module gates.** For Gate 1 require all six pilot C++ exports and the twelve verbatim zlib 1.1.3 units in `ScriptLibraryR`. For Gate 2 apply the Wave 4 ABI exclusions and `section_map_v12.tsv` relocation blocks to the canonical six-section `white` view. Run each split twice and require identical symbols, splits and object manifests. Compare both final SHA-1s.

| Image | SHA-1 |
|---|---|
| ScriptLibraryR.dll | `d0209b5d94ffcf0d343be52f83276488609728a5` |
| white-merged.exe | `086b6f2fc65f8638d029365f5ce774990cae7126` |

A hash can pass with extracted objects. Record which units actually linked from source. The initial build links only the twelve zlib replacements.

**M2 — Prove source paths and compiler identity.** On x86-64 Spot hosts (c7i/c7a), verify `CONFIG_IA32_EMULATION=y`. Pin a patched wibo that maps `WIBO_DRIVE_E=<sandbox>/e_root` per job. Stage the file under that root and pass the literal `E:\builds\1448.0.63122\white\…` source token to the compiler. For a relative token such as `.\LHGenLog.cpp`, set the recorded `cl_dir` and preserve the spelling. Teach `CompileJob` and staging to carry both fields. Reject a generic `work.cpp`, `/FC`, and any emitted file string that differs from the target.

Pin VC 7.1 RTM `cl 13.10.3077`, `c1.dll`, `c1xx.dll`, `c2.dll`, `mspdb71.dll`, `MSVCR71.dll` and `MSVCP71.dll` in the private worker image and `Toolchain.stamp` (see [`infra/worker-image/`](../infra/worker-image/README.md) for the `Dockerfile`, `patch_wibo_drive_e.py`, and `verify-m2.sh` certification harness). Include VC6 SP5 for the proven islands. Give each concurrent compile a private `/Fd<tmp>\vc71.pdb`. Verify both literal path modes and concurrent compiles before accepting the image.

## Three execution waves

**M3 — Wave 0, Tier 0 only.** Preserve archive members or compile authorized verbatim inputs for CRT/UUID, zlib 1.1.3, TbIME/TbIMEImpl and libjpeg 6b. The last two families use VC6. Keep excluded libraries as binary spans. Drop trivial virtual synthesis entirely. A short shared ICF body cannot establish a virtual's owner, return type or source location.

**M4 — Wave 1, shared headers and leaf closure.** Generate the 119 L0–L4 headers and the transitive L5 dependencies of all 53 strict leaves from `header_dag_v12.tsv`, the clean-room layouts and Wave 4 overlays. Follow the platform, enums, forward declarations, core, engine and domain order. Enforce downward includes, zero cycles, no dynamic header statics and an empty default PCH. Keep eight member-pointer tables in isolated headers including only L2 forwards. Assert only proven or strong sizes and offsets. Freeze the snapshot. Route small mid-wave changes (at most 15 headers) through a `HeaderChangeRequest`, a separate header review and a consumer canary. Regenerate and revalidate larger changes as a new snapshot.

**M5 — Wave 1 exit.** Require 100% of the header syntax (`cl /Zs`) and layout (`/Z7`) probes to pass. Compile starters for the full 53-leaf cohort using the actual wibo image and VC 7.1. At least 48 of 53 must compile (≥90%). Record the failures and hold those units. Use `/MT /O2 /G7 /arch:SSE /GR` for white with `/Zc:wchar_t-` and `/Zc:forScope-` semantics. Preserve the separate DLL x87 profile in the charter. Keep failed probes in the denominator.

**M6 — Wave 2, barriered TU work.** Dispatch only disjoint units and serialize neighbors in link or split order. Wait for Coordinator verification, integration and a fresh snapshot before crossing each barrier.

| Batch | Eligible work | Condition |
|---|---|---|
| 2A | 53 two-hard-edge Tier 1 leaves | Use `leaf_hardening_v12.tsv` and remove every overlap with the 26 reconstructed spans |
| 2B | 37 corroborated soft-edge leaves | Pin each missing boundary from compiled extents |
| 2C | Hardened L5 Tier 2 single-core units | Require settled headers and ownership |

Keep all 300 Tier 3 magnets (including 118 mixed pools), 19 separated multi-core paths and 26 Deviance spans quarantined. Never join noncontiguous ranges across intervening units. Carry unresolved spans as coarse envelopes.

## Scheduling, recovery and resource limits

- **M7** — Run `dp.py prepare` once centrally per frozen header snapshot. Lease one complete TU to each stateless worker in local tmpfs. Use no shared NFS locks. Checkpoint to private S3 after each function and on SIGTERM. Key state by revision, module, header and toolchain stamps, TU, function and technique. Save attempts, candidate source changes, verification outcomes and remaining work. Resume from the last complete compatible checkpoint. A single Coordinator owns configuration, integration and linking between batches.
- **M8** — Escalate stalled work with a changed `FunctionTask.technique_stamp` so `exhausted_6c` cannot suppress the new attempt. Route functions **over 800 bytes** to a reasoning model with `output_token_cap >= 24000`. Preserve earlier failures and record the new stamp.
- **M9** — Limit `compile_many` to one concurrent batch per 2 GB of RAM. Keep tmpfs below 40% of host RAM and total usage below 80%, leaving headroom before the 85% RamBrake threshold. Stop dispatch when a bound is reached. After each function or timeout reclaim only that job's `/tmp/dp-*` scratch, including on termination after checkpointing.

## Four-layer bwrsandman review

Every handoff identifies the same source revision, compiler and header snapshot. A failed gate returns the unit to its owner. Preserve the last verified baseline and keep unresolved work NonMatching.

### Layer 1 — Host-side soundness

Validate provenance and host-side candidate constraints before compilation. Apply the BW2 clean-room bans in the pipeline's `cleanroom.py`. Exclude Mod Tools and derived fields, unofficial RenderWare sources, external decompilation seeds and lifted register-machine code. Use only authorized evidence. Remove `intrinsic`, `pack`, `vtordisp` and `pointers_to_members` from worker `PLAIN_PRAGMAS`. Reject fabricated layout or ABI changes and unapproved side effects. A function match admits the candidate to whole-unit verification.

### Layer 1.5 — Whole-TU unfolded strict object gate

Build the complete TU with its recorded flags. Run `label-objects.py` against the extracted target. Compare the **unfolded** base object with `decomp-diff.py --unit <U> --strict` and inspect `--sections`. Require exact comparison of every present section including `.text`, `.text$x`, `.text$yc`, `.text$yd`, `.rdata`, `.xdata$x`, `.data`, `.bss` and `.CRT$XCU`. Verify relocation identities and addends and use `decomp-relocs.py --verify` with the correct image to verify resolved bytes. Require zero extra non-COMDAT symbols. Account for inline COMDAT copies by ownership. Report ordinary scores, strict objects and resolved bytes separately. Rounded percentages and folded outputs cannot establish strict equality.

### Layer 2 — Lexer, addresses and Clang AST

Run whole-file clang-format 22 checks, `tools/review-lint.py origin/main --fail`, `tools/check_addr_comments.py` and `tools/minmax-scan.py --verify` on each touched file. Inspect tracked changes and untracked sources. Reject commentary, placeholder names, cast-based layout access, magic constants, backward jumps and unapproved pragmas or externs. Validate each image independently. Shared declarations stack white before ScriptLibraryR.

The Mac oracle retains the 195,744 defined section symbols from the [verified 1.0.1 member](wave4/report_4_3_g26_g27_closure.md). Read the i386 Mach-O LC_SYMTAB in nlist order, keep N_SECT rows with a section and VA, and stable-sort by VA. The uniform .text tag is a lookup convention. Preserve duplicate internal spellings at distinct addresses. Omit undefined and absolute entries and all image bytes. The 67 tab-separated exclusion rows come from the discrepancy group in `abi_reconciliation_v12.tsv`. Each contains white VA, Mac VA and withdrawn signature. Reject those pairs and suppress the prior name at generation even when a comment omits a numeric Mac VA. Preserve independently proven replacement identities.

Run `tools/clang-ast-lint.py origin/main --fail` (32-bit MS-compatible Clang AST pass with C++03 and `/Zc:wchar_t-` semantics over `compile_commands.json`). It checks actual bool and enum types, casts, member and parameter naming, anonymous layout access, newly introduced helpers, include DAG and C5 virtual ownership (requiring `mac_is_weak=1`, COMDAT ANY emission before `??_G` in the owner, known return type, named fields and zero consumer regressions for inline virtuals). The lexer cannot certify these semantic checks.

Public CI (`.github/workflows/lint.yml`) repeats the parts of Layer 2 that need no game files or compiler, plus the symbol, table and `split-gaps.py --check --units` checks. It has no VC 7.1 or DirectX SDK headers, so it reports files that include them as skipped by the AST lint. `minmax-scan.py --verify`, the AST lint of those files and Layers 1.5, 3 and 4 run only on a host with the toolchain.

### Layer 3 — Readability reviewer, then repeat Layer 2

Give the reviewer write access only to the owned implementation. Keep `include/`, configuration and shared files read-only. Snapshot before editing and compare afterwards with `tools/codegen-check.py snapshot review --source <file>` and `tools/codegen-check.py compare review`. Never pass `--ignore-comdat-order` for Matching work. Reject any code, relocation, RTTI or COMDAT order change. Rerun **all of Layer 2** on the resulting revision before integration.

### Layer 4 — Serialized integrator

Recheck quarantine and neighbor ownership on current main. Capture `ninja baseline` and a strict unit snapshot before applying the candidate. Integrate one TU at a time, with header changes landed separately. Run symbol and table ordering, `split-gaps.py --check`, unit-scoped `funclets.py relabel --unit <U> --check` and a second idempotent split. Repeat strict verification on the integrated revision. Fold only link inputs with `dtk coff fold`, link with `lld-link /OPT:NOICF`, then apply the approved PE container normalization. Never patch section-interior discrepancies.

Run `decomp-verify.py --changed --run --baseline build/BW2W120/baseline.json` for affected consumers, verify both module hashes and refresh the report. Require zero unexplained broken matches. Record which source units linked and all three comparison results. Only the Coordinator may promote a unit to Matching after the replacement actually passes the link and hash gates.

### Metadata-only passes (pre-wave & consolidation)

Land whole-program `config.yml`, `splits.txt`, and `symbols.txt` updates in dedicated metadata-only PRs *before* fanning out parallel C++ matching PRs so unit PRs do not collide on shared tables (lesson from `bw1-decomp` PR #2504). Every metadata-only pass must enforce four invariants:

1. **Link-safety on matched units:** Never rename or drop a symbol or label referenced by an already-`Matching` unit in a metadata-only pass.
2. **Zero address overlaps:** Reject overlapping or duplicate symbol/split addresses across units or PRs.
3. **Second-split idempotency:** Run `dtk coff split` twice and confirm zero recreated or dropped labels.
4. **Separate report/diff tuning:** Keep `configure.py` `objdiff` / report-option changes out of symbol/split metadata passes.
