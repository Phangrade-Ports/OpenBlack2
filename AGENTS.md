# Black & White 2 Decompilation — Engineering Standards & Review Charter

Canonical repository, coding, clean-room, and PR-review standards for `bw2-decomp`, locked prior to decompilation start (amended per Carbon readiness review `C1`–`C8`). Carries forward `openblack/bw1-decomp`'s code style, `AGENTS.md` discipline, and `bwrsandman`'s review requirements while adapting build, COMDAT/ICF, label, PE normalization, and header rules for MSVC .NET 2003 RTM (`13.10.3077`) and Black & White 2 (`BW2W120`).

---

## 1. Scope, Targets & Clean-Room Firewall

### Targets & Symbol Oracles
- **Primary target:** Black & White 2 Windows v1.2, build `1448` (`BW2W120`), split into two independent modules:
  - `ScriptLibraryR` (`ScriptLibraryR.dll`, base `0x10000000`, pilot module, SHA-256 `f9670f04...`).
  - `white` (`white-merged.exe`, base `0x00400000`, main executable, SHA-256 `960cf904...`, canonical 6-section pre-split view `dcb6393b...`).
- **Primary symbol oracle:** Mac Intel base game v1.0.1 (`BW2M101`, i386 Mach-O, `197,420` symbols, `3,799` vtables, `10,603` nested statics), corroborated by Mac v1.0 (`BW2M100`) and prototype debug `ScriptLibraryD.dll`.
- **Verification controls (read-only):** Windows `BW2Demo.exe` (build `1475`) and `BattleOfTheGods.exe` (build `1530`, Mac `White` BOTG). Where BW2 and BOTG differ, BW2 decides.

### Hard Clean-Room Boundaries (Non-Negotiable)
1. **No Mod Tools contamination:** Never copy headers, struct field names, enumerators, or comments from `bw2modtools.zip` (`license.rtf` forbids redistribution/RE) or derived `info_fields.tsv`. All `Info` / `GameBalance*` layouts come strictly from `cleanroom_export/info_fields_cleanroom.tsv` (binary + shipped `info.cdat` + Mac accessors).
2. **No unofficial RenderWare 3.7 SDK or GPL RenderWare decomps:** Never download, copy, or link unofficial RW 3.7 SDK copies or GPL projects (`gtasa-windows-matching`, `sa_modern`). Keep RenderWare 3.7.0.2 (`0x00aff7b0..0x00b2b670`, `0x00b506a0..0x00b550a0`) as preserved Tier 0 binary spans labelled from Mac BW2 and cross-checked against authorized `XyanideD.map`.
3. **No external RE name seeding:** Public repositories such as `GeneralEtho/black-and-white-decomp-verified` may be used only for post-hoc discrepancy checks, never as symbol seeds or copied code.
4. **Strict third-party exclusion:** Never decompile, edit, format, or open PRs for third-party/vendor code (`VC71 libcmt/libcpmt`, Platform SDK, DXSDK April 2005, `libjpeg 6b`, `zlib 1.1.3`, `libogg 1.1`, `libvorbis 1.0.1`, `qhull 2002.1`, `Boost 1.31.0`, `RenderWare 3.7.0.2`, `bink`). Preserve unmodified upstream sources or Tier 0 binary/archive spans.

---

## 2. Mindset & Evidence Rules

- **Evidence over guesses:** Commit only what the binary, Mac symbols, RTTI, debug strings, and compiler output prove. When evidence is weak, **leave the function `NonMatching` and move on**.
- **Goal is human-readable, modifiable Lionhead C++**, not just a byte-matching binary. Never commit decompiler artifacts, pointer arithmetic (`this - GetInfo()`), backward control flow, raw decompiler shifts/masks, or fakematches.
- **Classify every assembly diff before experimenting:**
  - Inlined on one side only -> inline-budget / helper structure difference.
  - Same x87/SSE ops, different operand order inside inlined bodies -> compiler tie-break; bound search and escalate rather than planting fakematches.
  - Registers or store order shift when unrelated declarations move -> symbol-numbering tie-break.
  - Anything else -> real source difference.
- **Never hide regressions:** If a header, PCH, or merge change breaks a linked `Matching` unit, find and fix the breaking change. Never flip a `Matching` unit back to `NonMatching` to mask a regression.

---

## 3. Coding Style & Naming (Carried Directly from `bw1-decomp`)

### Formatting & Language Level
- **Formatter:** `clang-format` 22 using the BW1 `.clang-format` profile (Microsoft-based, 120 columns, tabs for indent, spaces for alignment). Format every touched C++ file before verification and commit; never reformat untouched lines/files.
- **C++ standard & VC 7.1 ABI defaults (`C2`):** Pre-C++11 MSVC .NET 2003 (`c++03`): no `auto`, range-for, lambdas, or `nullptr` (use `NULL` or `0`). Lock **both `/Zc:wchar_t` OFF and `/Zc:forScope` OFF** (VC 7.1 defaults) project-wide unless a specific TU proves otherwise in `symbols.txt` / `objdiff`:
  - With `/Zc:wchar_t` OFF, `wchar_t` is `unsigned short` (mangled as `G`, matching `libcpmt` `?$basic_filebuf@G...`); never enable `/Zc:wchar_t` (`_W` mangling breaks CRT/wide-string linkage).
  - With `/Zc:forScope` OFF, `for (int i = ...)` variables leak into enclosing scope (extending destructor lifetime); reuse distinct names or hoist declarations where needed.
- **Header guards:** `#ifndef BW2_DECOMP_<NAME>_INCLUDED_H` / `#define BW2_DECOMP_<NAME>_INCLUDED_H` / `#endif`.

### Naming Rules
- **Original names first:** Always check Mac (`BW2M101`) symbols and Windows RTTI before naming anything. Mac symbol class/namespace/const-ness/argument list cannot be contradicted without hard Windows binary proof.
- **Casing:**
  - Classes, structs, methods, and data members: `PascalCase` (`Abode`, `MapCoords`, `AttachedThing`). No `m_`, `snake_case`, or `camelCase` on Lionhead class members.
  - Function parameters: `snake_case` (`food_amount`, `max_dist`).
  - Local variables: `camelCase` (`abodeType`).
  - Enums: `SCREAMING_SNAKE_CASE` type name, enumerators prefixed with it (`TOWN_STATUS` -> `TOWN_STATUS_DEFAULT`).
- **No placeholders in touched/matched code (`bwrsandman` hard rule):**
  - Setting a TU to `Matching` means finished: every member, bitfield, parameter, enumerator, and local that the unit reads **or writes** must have a real name and exact type (`bool32_t`, enum, typedef — not raw `int` or `uint8_t[4]` cast).
  - Never leave `field_0x...`, `param_N`, `UNKNOWN_N`, or address-suffixed names (`Foo_0074cd50`) in touched code; `tools/review-lint.py origin/main --fail` must report **0** placeholder hits.
  - Unread/unwritten layout gaps outside touched code stay `field_0xNN` (never invent speculative names for unaccessed gaps).
- **Unnamed functions:**
  - A function with a real body in a touched unit must be named (from Mac symbols, sibling classes, neighbors, or body role; list any invented name in the PR description).
  - Only an empty/unreferenced body with zero evidence keeps `fn_<address>`. Never invent names like `UnreferencedEmptyFunction` or `UnknownFunc`.
  - Never invent a class member for an unreferenced non-member function ("this would show up in the Mac version").

### Macros, Constants, Types & Helpers
- **No `#define` for enum values:** Add missing enumerators directly to the owning `enum`.
- **Minimal `#define`s:** Never `#define` string/buffer lengths (use literal at declaration + `sizeof` after, or Win32 `MAX_PATH` for `260`), obvious counts (`4`), or shift amounts (`*_SHIFT`).
- **Name real magic values:** File paths (`<OWNER>_<WHAT>_PATH` with byte-exact casing), flags, angles, meaningful constants, and related property sets as named enums in the owning header.
- **Types:** Use `bool32_t` (`true`/`false`) for 32-bit booleans, `wchar_t` for wide strings (mangled as `G` under default `/Zc:wchar_t` OFF), exact mangling-preserving integer types (`unsigned long` vs `uint32_t` differ in MSVC mangling — never swap). Compare pointers to `NULL`, enums to enumerators, booleans directly.
- **`min`/`max`/clamp & inline math:** Use `min`/`max` macros (`tools/minmax-scan.py --verify --apply`) and existing `LHPoint`/`LHMatrix`/`LH3DMath` inline helpers instead of hand-expanded arithmetic.
- **No new `.cpp` helpers & inline virtual rule (`C5`):**
  - Reusable non-virtual helpers belong in their shared header (`#441`), never duplicated in `.cpp`. Header code (`scope:weak` inlines/templates) stays in headers.
  - Keep virtual declarations body-less in shared `L3`–`L4` headers by default. Define a virtual inline inside its class header **iff** `vtable_slots_v12.tsv` (`mac_is_weak=1` + `COMDAT ANY` body emitted before `??_G` in the vftable-emitting unit) proves inline emission and `decomp-verify.py --changed` confirms zero consumer regressions.
- **Line/file macros (`C7`):** Never use raw `__LINE__` or `#line`. Pass original base-10 line numbers through the project's `NEW(line)`, `GAME_RAND(line, ...)`, `GAME_FLOAT_RAND(line, ...)`, `LH_ASSERT(line, ...)`, and `LH_LOG_*` macros (via `ORIGINAL_LINE(line)`), preserving exact literal `__FILE__` paths via `configure.py` source tokens (`E:\builds\1448.0.63122\white\...`, `.\LHGenLog.cpp`, etc.) without `/FC`.
- **Simple returns:** Keep simple one-line returns as one line.

### Comments (Strict Zero-Commentary Policy, `C1` & `C6`)
Only three comment types are permitted in source:
1. **Address comments** above header declarations (and above file-static/callback forward declarations and `.cpp` static data definitions):
   ```cpp
   // BW2W120 00401230 BW2M101 001a2b40
   // BW2W120 10007350 (ScriptLibraryR) BW2M101 null
   // BW2W120 0051f180 BW2M101 inlined
   ```
   - Valid tokens in place of a hex address: `inlined`, `null`, `purecall` only. **Never** use `icf` in place of a hex address — ICF-folded functions write their actual shipped `BW2W120` hex VA (validated against `symbols.txt` primary/alias entries).
   - Declarations in shared `L3` headers present in **both** `white` and `ScriptLibraryR.dll` stack two lines (`white` line + `(ScriptLibraryR)` line). Nothing else appears on an address-comment line; validated by `check_addr_comments.py`.
2. **Trailing `//`** on initializer-table rows solely to keep `clang-format` at one entry per line.
3. **Plausible original Lionhead comments** (prefer none).

**Forbidden in source:** TODOs, "fabricated"/"invented", match %, VC6 `Inliner IL size:` comments, register/scheduler/inliner notes, Mac/IDA/Ghidra references, layout prose, or section dividers (`// Static methods`, `// Members`). Enforce via `tools/review-lint.py origin/main --fail` (removing BW1's VC6 `Inliner IL size:`, section-divider, and multi-version `VERSION_` comment whitelists). Put all evidence and doubts in the PR description or external investigation notes.

### Globals & Statics
- **Never `extern`:** Globals belong to their owning class as `static` members (declared in the owning header, defined in one owning `.cpp` with an address comment). Exception: proven true free globals outside any class (`extern` at top of `.cpp` while single-consumer, moved to owner header when shared).
- If a global's owning header is not ready, leave the consumer `NonMatching` rather than adding `extern`.
- **Never invent library-only `#ifdef` guards** (like BW1's forbidden `_LH_3D_LIB_`) to hide members or inline bodies from other TUs. Only genuine DLL export boundaries (`SCRIPT_LIBRARY_EXPORTS`) may guard public DLL ABI exports, keeping private `LH*` types undecorated and per-image static state isolated.

---

## 4. BW2 VC 7.1 Architecture & Long-Tail Prevention Rules

Derived from sealed Waves 3–4 (`plan_wave3_prep_blueprint.md`, `wave3/`, `wave4/`, `carbon_readiness_review.md`):

### 4.1 Per-Module Baseline Compiler & Linker Matrix (`C3`)

| Module / Band | Compiler | Baseline Flags | Linker & Container Rules |
|---|---|---|---|
| **`ScriptLibraryR.dll` (Lionhead / VM / zlib)** | `cl 13.10.3077` | `/nologo /c /MT /O2 /G7 /GS /EHsc /GR-` (default x87 — **no `/arch:SSE`**, `/Zc:wchar_t` OFF, `/Zc:forScope` OFF, no PCH) | `dtk coff fold --module ScriptLibraryR` -> `lld-link /DLL /BASE:0x10000000 /OPT:REF /OPT:NOICF /OPT:NOLLDTAILMERGE /SAFESEH` + `post_link_patch.py` PE metadata/Rich/tail-zero normalization |
| **`white` (Main Game & `LH*` Core)** | `cl 13.10.3077` | `/nologo /c /MT /O2 /G7 /arch:SSE /GR` (**never `/arch:SSE2`**, `/Zc:wchar_t` OFF, `/Zc:forScope` OFF, no PCH; per-unit `/EHsc`, `/GS`, `/Oy`, or `/Ox` where plain-`.text` non-folding of `33 c0 c3` virtuals is proven) | `dtk coff fold` -> `lld-link /BASE:0x00400000 /OPT:REF /OPT:NOICF /OPT:NOLLDTAILMERGE` + `post_link_patch.py` PE metadata/Rich/tail-zero + 26 inverse SafeDisc edits + verified suffix |
| **VC 6.0 Islands (`TbIME`, `libjpeg 6b`)** | `cl 6.0 SP5` | Match proven BW1 VC6 profile (`/O2 /GX` for `TbIME`, `/Gy` + `/O2` or `/Ox` for `libjpeg 6b`) | Preserved/compiled as Tier 0 verbatim objects |

### 4.2 6-Layer Acyclic Header DAG & Wave 4 Overlays (`C8`)
- Enforce strict downward-only includes across `L0` (Platform/SDK/opaque RW) -> `L1` (Enums/Constants) -> `L2` (Forward Decls: `WhiteFwd`, `LH3DFwd`, `LHFwd`, `ScriptFwd`) -> `L3` (Lionhead Core) -> `L4` (Engine 3D & `GBaseInfo`/`GObjectInfo`) -> `L5` (Game Domain) per `wave3/header_dag_v12.tsv`.
- **Zero include cycles**, zero upward dependencies, zero dynamic header statics.
- Keep the `8` member-pointer dispatch tables in isolated micro-headers including only `L2` forward declarations (preserving MSVC's 16-byte general member-pointer width without global `/vmg`).
- Default PCH group is **empty** (`in_pch_candidate=no` everywhere until proven; no giant umbrella PCH).
- **Wave 4 authoritative overlays:** Apply `wave4/abi_reconciliation_v12.tsv` (`67` suppressed baseline bindings) as a hard exclusion filter over `cleanroom_export/function_names_v12.tsv` during initial `symbols.txt`/header generation; consume `wave4/lh3d_core_layout_closure_v12.tsv`, `wave4/mac_statics_disambiguation_v12.tsv`, `wave4/leaf_hardening_v12.tsv`, `wave4/scriptlibrary_section_map_v12.tsv`, and `wave4/scriptlibrary_zlib_and_flags_v12.tsv` as binding overlays over Wave 2B/3 baselines.

### 4.3 Wave-1 Ordering, Quarantines & Multi-Core Split Discipline (`C8`)
- Start with `ScriptLibraryR.dll` pilot (`6` exports + `12` `zlib 1.1.3` TUs), then `white` `Tier 0` + the **`53` strict two-hard-edge `Tier 1_Leaf_TU` units** (`wave4/leaf_hardening_v12.tsv`), expanding to the remaining `37` corroborated `Tier 1` leaves as compiled extents pin their soft edges.
- **Quarantined out of Wave 1:**
  - All `300` `Tier 3_Magnet_Quarantine` ranges (`wave3/comdat_magnets_v12.tsv`, incl. all `118` mixed template/Serialiser pools) — match last.
  - All `19` separated multi-core `.cpp` paths (`Creature.cpp`, `Abode.cpp`, `Town.cpp`, `Villager*.cpp`, `Platoon.cpp`, etc.) — **never merge across intervening TUs in `splits.txt`**.
  - All `<= 26` functions overlapping the `26` Deviance-reconstructed spans (`5,388` B, `wave3/demo_integrity_audit_v12.tsv`).
- Leave unresolved multi-TU spans as `deferred_coarse_envelope` (`auto_*`) rather than guessing internal `splits.txt` cuts.

### 4.4 VC 7.1 `/OPT:ICF`, `dtk coff fold`, Labels & `__FILE__` Mapping (`C7`)
- Never link with second-pass linker ICF (`/OPT:NOICF` in `lld-link`); fold compiled replacement objects deterministically via `dtk coff fold` using module-scoped symbols/splits, while keeping unfolded label-normalized `.o` files as the `objdiff` comparison base.
- Preserve multi-role ICF hubs (`icf_shared=yes`) as alias groups, never collapsing them to arbitrary single winners.
- Address-key compiler-numbered symbols from commit #1 (`_$E_<va>`, `_$S_<va>`, `$S_<va>`, `$L_<va>`) using VC 7.1-updated `label-objects.py` (`^_?\?\$S\d+(@.+)$` scoped-guard regex, `.text` internal switch `$L<n>` class `3 -> 6` only) and 28-byte VC 7.1 `FuncInfo` EH pairing — eliminating BW1's `symbols.txt` label-renumbering conflicts.
- **Two-mechanism `__FILE__` contract (no `/FC`, no VC6 `cl6_paths.py` RTTI shim):**
  1. Relative-path units (`.\LHGenLog.cpp`, `.\LHAssert.cpp`, relative audio tokens): execute `cl` in `cl_dir` with literal relative token.
  2. Absolute-path units (`E:\builds\1448.0.63122\white\*.cpp`): provide deterministic cross-platform virtual path mapping (`wibo` drive mapping on Linux CI; Windows `subst` / build junction or path shim when `E:\` is unavailable) so `cl 13.10.3077` reads source while emitting exact mixed-case `__FILE__`.

### 4.5 Pre-Split View & `post_link_patch.py` Container Normalization (`C4`)
- **`ScriptLibraryR.dll`:** Split directly on the unmodified retail DLL (`f9670f04...`). `post_link_patch.py` applies verified `lld-link` -> `link.exe 7.10.3077` PE container normalization only (Rich header, DOS stub, `7.10` linker version, `TimeDateStamp`, `zero_code_section_padding` for `0x90 -> 0x00` `.text` raw slack, `.reloc` `VirtualSize`/padding, data directories, EOF trailer).
- **`white-merged.exe`:** Split directly on the 6-section `RELOCS_STRIPPED` canonical view (`dcb6393b...`, `20,656,128` B) using native `dtk coff split` linear sweep + `block_relocations` seeded from `wave3/section_map_v12.tsv` (no incomplete synthetic `.reloc`). `post_link_patch.py` applies the same verified PE container normalization to match `dcb6393b...`, then reverses the 26 logged SafeDisc wrapper metadata edits + verified suffix to reproduce `960cf904...`.
- **Absolute ban:** `post_link_patch.py` may **never** transplant or patch section-interior code, data tables, pointers, or differing TU output in either module. Any localized Deviance-span divergence discovered later requires explicit maintainer sign-off (`Equivalent` or documented table, never silent patching).

---

## 5. BW1 -> BW2 Reuse Policy (No Need to Wait for BW1 100%)

- **Tooling (`tools/`, from the `3B-3` 49-script matrix + `C1`/`C4`/`C6` updates):**
  - `20` scripts reuse verbatim (`setup-merge-drivers.py`, `split-gaps.py`, `decomp-diff.py`, `decomp-regress.py`, `check-symbols-order.py`, `symbols_txt.py`, `decomp_binary.py`, `decomp-relocs.py`, etc.).
  - `11` scripts port with targeted VC 7.1 patches (`label-objects.py`, `relabel-initializers.py`, `funclets.py`, `mark-shared-comdats.py`, `rdata-r-ranges.py`, `merge-symbols.py`, `comdat-scan.py`, `decomp-verify.py`, `codegen-check.py`, `review-lint.py` [with `C6` strict comment rules], `check-tables.py`).
  - `17` scripts are `new_for_bw2` (`configure.py`, `pre_dtk_patch.py`, `post_link_patch.py` [with `C4` dual-module container normalization], `ehtables.py` for 28-byte VC 7.1 `FuncInfo`, VC 7.1 package downloader, BW2 validators incl. `C1` `check_addr_comments.py`, parking VC6 `c2_*` internals).
- **Source & Libraries:**
  - Verbatim upstream/BW1 carry-overs: `TbIME.cpp` + `TbIMEImpl.cpp` (VC6), `libjpeg 6b` (VC6), `zlib 1.1.3` (VC 7.1, `69/69` byte-matched in `ScriptLibraryR.dll`, separate archive order per image).
  - Evolutionary interface carry-overs (never blind copies; verify every layout/vtable against BW2 Wave 3–4 tables): `LHLib/ver5.0`, `LHFile/ver3.0` (14-slot retail vtable), `LHLog/ver4.0`, `LHMultiplayer/ver4.0`, `LH3DLib/development`, `LHAudio/ver7.0`, `LHDLL/ver1.0`.
  - No BW1 `src/Black/` TU substitution — BW2 `White` units are reconstructed strictly from BW2 evidence.

---

## 6. PR Discipline, Verification & Disk Hygiene (`bwrsandman` Standard + `C8`)

### Branch & PR Isolation
- **One TU per PR.** Shared header/enum changes land in their own small PR first.
- **No concurrent PRs on neighboring units** (adjacent `configure.py` lines, touching `splits.txt` ranges, or overlapping `symbols.txt` entries).
- **Scope all maintenance scripts to `--unit <U>`:** never run whole-file `relabel-initializers`, `funclets`, `mark-shared-comdats`, or `rdata-r-ranges` inside a unit PR (those go in dedicated sync PRs).
- **Enable `merge=dtk-symbols`** (`setup-merge-drivers.py --check`) in every clone; keep PRs short-lived and rebased on latest `main`.

### Pre-PR Mandatory Checks (All Must Pass)
1. **Baseline & 3-tier match verification (`C8`):** Capture `ninja baseline` and `decomp-regress.py --unit <U> --strict --snapshot` before edits. Explicitly distinguish and report:
   - **Report match** (`data_value` mode),
   - **Strict object match** (`decomp-diff.py --strict` — relocation identities & addends), and
   - **Resolved-byte match** (`decomp-relocs.py --verify`).
   Never cite rounded `100.0%` `data_value` alone as proof of exactness; verify **0 unexplained broken matches** (item-level new/broken table).
2. **Build & byte-identical link:** `ninja` and linked target hash (`build/BW2W120/ok` for the active module) pass; `dtk coff split` idempotency passes.
3. **Zero extra `.cpp` functions:** `decomp-diff.py --unit <U> -s extra -t function` shows zero non-COMDAT functions defined in touched `.cpp` files.
4. **Mac cross-check:** Every touched/named function and global matches `BW2M101` (or has explicit Windows binary proof if inlined/divergent).
5. **Code hygiene:**
   - `clang-format` 22 clean on all touched files.
   - `tools/minmax-scan.py --verify <file>` clean for every touched `.cpp` (`--unit <consumer>` for a header).
   - `tools/review-lint.py origin/main --fail` exits `0` (0 placeholder hits, 0 forbidden comments).
   - `tools/check_addr_comments.py`, `tools/check-tables.py`, `tools/check-symbols-order.py`, `tools/split-gaps.py --check --units` all pass.
   - Readability-only passes verified with `tools/codegen-check.py snapshot`/`compare`.
   - Zero `extern`, zero new `.cpp` helpers, zero source commentary, zero clean-room violations.
6. **CI vs. local gates:** `.github/workflows/lint.yml` runs the checks that need no game files or compiler (`clang-format`, `py_compile`, `check_addr_comments.py`, `check-symbols-order.py`, `check-tables.py`, `split-gaps.py --check --units`, `review-lint.py`, `clang-ast-lint.py`). Everything that needs `orig/`, VC 7.1 or built objects (items 1–3, `minmax-scan.py --verify`, `codegen-check.py`) runs locally only. CI also skips, with a notice, the AST lint of any file that includes a VC 7.1 or DirectX SDK header: run `clang-ast-lint.py origin/main --fail` locally for those. Green CI alone never certifies a PR.
7. **Disk & scratch hygiene (`C8`):** Keep investigation notes outside the repository; delete `build/probe-*`, scratch `.obj`/`.pdb`/`.exe` outputs, and finished/merged git worktrees immediately after verification.

### PR Description & Review Etiquette
- **Max 15 lines, direct and technical** (no evidence essays, no attempt history):
  1. One sentence stating what the PR does.
  2. Compact `main` vs PR table (functions, data, broken matches).
  3. Invented names: one line each (`Name` + 4–5 words); omit section if none.
  4. Decisions needed: one line each; omit if none.
  5. Checks run: one line.
- **Review replies:** One recap comment per review round (`<= 1` line per reviewer comment). Never `@`-mention or ping for re-review.
- **Maintainer questions:** At most **one** yes/no question per PR/reply, on one line, with our default stated so silence blocks nothing.
