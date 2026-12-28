# Wave 3A-2 · Windows v1.2 sections and globals

**G2.4 remains open for Mac identity.** Structural coverage is 25,209,994 of 25,209,994 bytes (100.0%) in 101,956 disjoint intervals. All 1,170 nonzero XC entries and 1,163 callback addresses are linked to their registrations. The executable does not expose a storage target for 19 initializers. A Mac symbol link is a hypothesis at its stated grade. Of 1,230 nested symbols found through eligible shared functions, 767 have a Windows link and 463 remain ambiguous.

## Section audit

| Section | Half-open VA range | Bytes | Intervals | Unmatched bytes |
|---|---|---:|---:|---:|
| `.rdata` | `[0x00c12000, 0x00d6e095)` | 1,425,557 | 61,401 | 73,335 |
| `.data` | `[0x00d6f000, 0x0178d000)` | 10,608,640 | 20,073 | 541,841 |
| `.bss` | `[0x0178d000, 0x02401894)` | 13,060,244 | 19,369 | 7,985,777 |
| `_PDATA` | `[0x02402000, 0x0241e358)` | 115,544 | 1,111 | 0 |
| `.tls` | `[0x0241f000, 0x0241f009)` | 9 | 2 | 0 |

The serialized rows pass the first and last address, adjacency, positive size and size-sum checks for every section. Missing bytes, overlapping bytes and invalid sizes are all zero. Unmatched bytes total 8,600,953. Raw intervals preserve unknown object boundaries. Zero runs record byte values and carry no assumption of linker padding. Section grades describe the interpretation in that row. COMDAT hints are provisional. Windows folds the requested BSS into the virtual tail of .data. Its raw bytes end at 0x0178ce20, leaving 480 implicit zeros before the requested split.

- The common type_info vftable at 0x00d11910, zero spare and terminated decorated names identify 3,079 `??_R0` records at exact starts. These include 2,723 class and 58 struct encodings plus other type encodings. The blueprint gives 2,726 without a reference VA list. The map retains the full signature set, so membership of a specific 2,726-row subset cannot be certified separately. Record extents exclude trailing alignment.
- The locator chains give 2,509 R1 records, 2,273 R2 arrays, 2,273 R3 records, 10 R4 locators and 2,286 `??_7` tables. Slot runs end at the first non-code pointer. Offset and secondary labels serve as identifiers where the full decorated name is uncertain.
- The 1,892 EH stubs point to 1,892 28-byte VC7 FuncInfo records, 1,892 unwind maps, 138 try maps and 192 handlers. Each header ends at the IP map pointer. This 0x19930520 layout has no ESTypeList field. No independent exception-specification list was established. The extra magic at 0x00d11cf8 has invalid map fields and no corresponding stub. Throw chains contain 10 _TI, 10 _CTA and 12 _CT records.
- Import descriptors resolve 19 IAT runs and 13 ILTs. Six zero OriginalFirstThunk fields use their IAT for lookup. Their corresponding zero-filled spans are tagged separately. TLS contains eight template bytes and a one-byte end marker. The raw file supplies two bytes.
- Typed memory operands identify 2,231 single, 284 double and 16 SIMD constants. The map has 15,623 ASCII and 189 UTF-16LE runs, with pattern-only rows graded candidate. Five payloads cover 9,456,532 bytes, bounded by the pointer array at 0x016a4af0 and lengths at 0x016a4b04 read by 0x0051f530.

## _PDATA audio layout

The 115,544 bytes form a directional binaural filter bank. The PE exception directory is empty. At 0x00889a1f the audio initialization path calls 0x008b02a0, which installs 0x02402000 in both bank pointers at 0x01d6840c and 0x01d68410. The audio system name in the input is likely. The bank layout and access pattern come directly from the PE.

The 121 by 31 little-endian uint16 grid at 0x00cfaa58 maps angle bins to every even index from 0 through 2,220. At 0x008b8fe2 the index is loaded after an azimuth-bin multiplication by 31 and addition of the elevation bin. Elevation spans −90 to +90 degrees in 6 degree steps. Azimuth quantization changes across ±33 and ±63 degrees. At 0x008b906e the selected index is multiplied by 52. The selector returns adjacent records in alternate order according to angle sign.

Each of 1,111 pairs occupies 104 bytes. Each ear has 25 little-endian signed 16-bit coefficients at offsets 0x0 through 0x30 and a separate unsigned 16-bit value at 0x32, read at 0x008d5cb8 and 0x008d5cc4. This value ranges from 0 to 29. At least one ear has zero in every pair. HRTF and relative sample delay are strong functional interpretations. The final two zero bytes are implicit in the PE virtual extent. No audio was rendered.

## Globals and registrations

All 1,228 four-byte XC slots from 0x00d6f000 through 0x00d7032c are present, including 58 zero entries. Of 1,170 distinct nonzero functions, 1,167 are tail XC rows and three are runtime entries at 0x00ae6dcc, 0x00af11d0 and 0x00af3980. Storage operands or destructor evidence identify targets for 1,151. Seventeen register a single RET callback without a data operand. The two remaining initializers at 0x00b84d50 and 0x00b84d60 only touch a stack local. Slot rows preserve those registrations without inventing a global.

All 1,163 callbacks have an exact registration link (1,150 proven and 13 strong in the input). Of these, 426 have XC registrars and 737 have non-XC registrars. There are 29 RET-only callbacks, including seven linked through guarded stores at their registration sites. For 111 reverse loops, count times stride recovers the start from an end pointer. For example, 0x00c0ecd0 walks five elements of four bytes backwards from 0x01aba034 to 0x01aba020. The neighbouring object at 0x01aba034 has its own callback. The map identifies 750 guard words with 808 observed word/mask combinations. Per-object evidence records the controlling bit.

All 106 save registrations have their exact base, stride and count. The 114 Info layout rows contain 108 named Mac arrays and six rows without an array symbol. XC vptr stores resolve 108 named sites across 105 vtables, correcting reused input addresses. Six additional array sites have independent matching class vptrs and named Mac Info symbols, giving 114 entries, above the requested 111. Singleton extents use the available layout or symbol span. Equal-sized arrays sharing a vptr retain an order-based likely grade. All 41 enum views pass all 1,513 name-pointer checks. Three interleaved views start four bytes into another table. The section map gives their physical union and globals retains both views. The script data checks cover 1,106 native names and handlers and 339 command names.

## Mac census and link quality

| Mac 1.0.1 data | Entries | Proven | Strong | Likely | Candidate | Unmatched |
|---|---:|---:|---:|---:|---:|---:|
| Nested `__ZN` | 10,603 | 0 | 226 | 665 | 418 | 9,294 |
| Other free or internal data | 18,974 | 0 | 58 | 137 | 102 | 18,677 |
| Function locals | 4,614 | 0 | 0 | 1,020 | 706 | 2,888 |
| Guard symbols | 1,142 | 0 | 0 | 566 | 0 | 576 |

The 10,603 nested entries represent 3,394 different spellings. 1,309 site links cover 1,307 spellings. Of 10,603, 7,394 have internal binding and 3,209 external binding. The retail Mac binary confirms 10,579 spellings counted by 1.0.1 occurrence. Repeated header-local data stays distinct. Of the other free or internal symbols, 1,055 have external binding. The scan uses defined nlist section symbols in __data, __const, __datacoal_nt, __common and __bss, excluding compiler RTTI and vtable families.

Paired functions require proven Windows starts and proven or strong Mac names. PIC call/pop bases recover references. Matching uses shared exact-base readers and writers, one-to-one best scores, distinctive initial bytes, indexed widths, XC sequences and known vptrs. Relative spacing only yields candidates. Of the 463 unresolved nested entries seen through eligible shared functions, 366 have just one eligible accessor. Tied co-access patterns, different layouts, inlining and platform-specific data prevent full closure. A missing match does not establish Windows absence. Nested mangling establishes qualification. Class versus namespace relies on type names, constructors and owner context and can remain uncertain. Unqualified registered names were also checked against unique nested terminal names.

## Graph and file conventions

The scan visited all 57,968 input function ranges, comprising 48,448 proven and 9,520 candidate starts. Capstone decoded x86-32 memory displacements and immediate operands. 1,199 undecodable byte positions in 424 ranges were skipped during linear scanning. In-function indirect jump-table suffixes were excluded where their first two targets point back into the function. The merged PE lacks complete relocation coverage. Section bounds, instruction context, payload exclusions, explicit mask rejection and corroborating references filter scalar values. Neither 0x00c0c0c0 nor 0x01010101 appears as a target. Residual heuristic addresses carry uncertainty. No independent ground truth proves every scalar absent.

The graph contains 174,512 edges, including 64,921 reads, 34,956 writes, 2,974 read-modify-writes and 71,661 address materializations. Operand widths are bytes. The addend is target minus base, with one-past pointers attributed to a verified reverse-walk array. Function kind is copied from the input. Edge grade is capped at the original start grade independently of name confidence. Read-modify-write contributes to both counts. Address-only uses count for span and clustering.

There are 1,712 TU-isolated candidates across 603 connected components and 2,592 distinct accessing functions. Each candidate has at least two accessors, no matched Mac external symbol and maximum start-to-start span of 32,768 bytes. Guard words and identified function-local statics are excluded. The component key is the smallest member function VA. The span bound applies to each global. The flag alone does not prove internal linkage.

The globals table starts with 46,143 Windows rows. Filter for nonempty global_va before doing PE arithmetic. The remaining 31,435 unmatched rows preserve the Mac-only census, with blank Windows fields and Mac VA in evidence. An XC slot row identifies the initializer and first target. Target rows give the primary XC link and additional slots in evidence when shared. The callback column identifies each distinct callback once. Unknown storage uses provisional extents and a candidate TU scope where linkage is unresolved. Section boundaries remain authoritative for the physical partition. Grades stay separate from registration and underlying symbol evidence.

## Input identity and validation

Static analysis only, using the three approved binaries and ten allowlisted clean-room exports. SHA-256 values follow.

- Windows v1.2 `960cf90443e6f03602f3ba94cb7a3563529ce0cc974cabc488808b5fcde22821`
- Mac 1.0.1 `d6fcb451884015d5aaccca267e094cbd2d1081b647b87983b5a813bba7899400`
- Mac 1.0 `ec25e7e0cfb6ef4bc2e1dfb9e77e22b29f4398955b16c1cea3f190472c86f31d`

The serialized TSV streams were checked in memory for row widths, lowercase hex addresses and addends, decimal sizes, LF, section adjacency, XC values, callback and symbol uniqueness, and edge arithmetic. File sizes were checked after writing.
