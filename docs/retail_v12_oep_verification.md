# Black & White 2 v1.2 Retail SafeDisc 4.00.02 OEP Verification

Independent retail ground-truth verification of `white-merged.exe` (`BW2W120`, build `1448`, SHA-256 `960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821`) against a live OEP memory capture of official patched retail v1.2 `white-encrypted.exe` (`22,173,827` B, SHA-256 `08f08c1339b6824bbfa14b5c121bf08e17f7b41b915eb71efb779e9c4751de4e`), captured via REA 7.2.0 (Frida backend) at OEP `0x00AD8FA3` prior to first-instruction execution.

## Summary

Prior to this capture, `91.52%` of `white-merged.exe` (`.text` and `.data`) could not be compared directly against encrypted retail `white-encrypted.exe` and relied on agreement between two third-party unwrapped copies (`Deviance` and `Game\white.exe`). Diffing the genuine retail OEP memory image against `white-merged.exe` closes that gap with **zero unaccounted bytes**:

| Section | Virtual Range (VA) | Virtual Size | Differing Bytes vs `white-merged.exe` | Retail Match Rate | Cause of Differences |
|---|---|---:|---:|---:|---|
| `.text` | `0x00401000`–`0x00C111CB` | `8,454,603` B | `5,716` B (`161` sites) | **99.93239%** (`8,448,887` B; `3,637/3,637` raw slack B match) | 100% SafeDisc 4.00.02 runtime hooks/traps (`0` residual bytes) |
| `.rdata` | `0x00C12000`–`0x00D6E095` | `1,425,557` B | `2,869` B | **99.79875%** (`0` diffs outside IAT/imports) | Live Win32 DLL VAs in 13 IATs + SafeDisc heap thunks in 6 protected IATs |
| `.data` | `0x00D6F000`–`0x02401894` | `23,668,884` B | `3,248` B (`1` table) | **99.98628%** (`0` diffs across `23,665,636` B) | Pre-OEP SafeDisc mutation of `DeadLetterBox::CDeadDropSDTPlugin` (`0x01755AFC`–`0x0175BC20`) |
| `_PDATA` | `0x02402000`–`0x0241E358` | `115,544` B | `0` B | **100.00000%** | Exact match |
| `.tls` | `0x0241F000`–`0x0241F009` | `9` B | `0` B | **100.00000%** | Exact match |
| `.rsrc` | `0x02420000`–`0x0242741E` | `29,726` B | `0` B | **100.00000%** | Exact match (confirms `0x0242741C` = `'s'`) |

Captured section digests:
- `.text` (`0x00401000`–`0x00C12000`, `8,458,240` B raw): SHA-256 `382a5a1d9f336c6c91c762425019ebc4b52b2ef0fd1b810207776a7db321f36e`
- `.data` (`0x00D6F000`–`0x02401894`, `23,668,884` B virtual): SHA-256 `6f03ff6f33f0cf593dd0aa3f8ce2c2a51a964342c83b581726901317d3e85874`

## Complete `.text` Difference Breakdown (`5,716` B, `0` Residual Bytes)

Every differing byte in `.text` is a SafeDisc 4.00.02 post-link protection mechanism that never exists in plaintext inside `.text` at OEP:

| # | SafeDisc 4 Mechanism | Sites | Diff Bytes | OEP Memory Bytes | `white-merged.exe` Bytes | Verification |
|---|---|---:|---:|---|---|---|
| 1 | `Sdt` secured function interiors | `26` | `5,329` B (`5,388` span B) | `0xCC` (`INT 3`) fill between VC 7.1 prologue and 27-byte `END_SECURED_SECTION` trailer | `/Od`-compiled `START_SECURED_SECTION` (`50 B8 CC CD CE CF ...`) + `DeadLetterBox` SDK body | OEP prologues & 27-byte `END` trailers match 100% and embed exact start-marker VAs; all `26` bodies cross-checked against unprotected `BW2Demo.exe` (`1475`) and `BattleOfTheGods.exe` (`1530`) (`18` strong + `8` candidate). |
| 2 | Spliced / stolen instructions | `43` runs (`45` insns) | `209` B | `E8 <rel32>` (`call 0x004020D9`, `+ 0xCC` on 6-byte insns) | Original 5- or 6-byte `cl 13.10.3077` instruction | `43/43` identical across both independent unwraps; directly re-verified by `cl 13.10.3077` when matching owning TUs. |
| 3 | Shuffled protected-IAT operands | `79` | `102` B | Randomized slot VA in `0x00C12000`–`0x00C126B5` | Original `link 7.10.3077` slot VA | `79/79` identical across both independent unwraps; 84-slot ordering across the 6 protected DLLs verified against unprotected `BW2Demo.exe` and `BattleOfTheGods.exe`. |
| 4 | Direct `E9 -> stxt774` import jumps | `13` | `76` B | `E9 <rel32 into stxt774> <tag>` | Original 6-byte `FF 15 <IAT slot>` | `13/13` identical across both independent unwraps; slot targets verified against `BW2Demo.exe` / `BattleOfTheGods.exe`. |

Additional corrections established by the retail OEP capture:
1. **Direct callsites (`46/46`):** All `46` callsites targeting the `26` `Sdt` functions call `.text` directly in genuine retail OEP memory, matching `white-merged.exe` (`Deviance`) 100% (the `call stxt774` redirects in `Game\white.exe` were third-party unpacker edits).
2. **Pre-OEP `.data` mutation (`0x01755AFC`–`0x0175BC20`, `3,248` B):** `SecServ.dll` mutates the `DeadLetterBox::CDeadDropSDTPlugin` table *before* transferring to OEP `0x00AD8FA3` (replacing static `c5 5a ac 5c ...` key blocks with zeros and `66` live heap pointers). `white-merged.exe` preserves the original linker-emitted static table confirmed by unprotected `BW2Demo.exe`.
3. **Target selection:** `white-merged.exe` (`960cf904...` -> canonical 6-section pre-split view `dcb6393b...`) remains the sole matching target for `BlackWhite2_DecompResearch`; the OEP dump serves exclusively as a retail verification oracle.
