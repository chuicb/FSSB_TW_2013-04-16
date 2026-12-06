# Cross-Checked Inventory: Defects, Doubts, and Hardcoded Constants

**Target:** `FreeStyleU_DEVM.exe` (`TW 2013-04-16`) + `10` companion PE modules (`1,074` opcodes, `38` rules)
**Method:** three independent sweeps — documentation markers, binary string provenance, and address/constant type-checking — then hand-verification of every disagreement.
**Scope note:** this file records *what is known, what is doubtful, and what is hardcoded*. It is not a correctness claim. Each entry states the evidence and its strength.

---

## 1. Summary

| Class | Count | Status |
| :--- | ---: | :--- |
| **Confirmed defects** (fixed) | `12` | closed, listed §2; rows 12 **withdrawn** (Pass 48), 13 **added** (Pass 54), 16 **added** (Pass 63) |
| **Open documentation defects** (wrong or misleading as written) | **`0`** | §3 — `3.1` closed (fixed in Vol 09), `3.2` **withdrawn as a false positive** (Pass 55) |
| **Genuinely doubtful** (evidence insufficient or absent) | `1` live — `6` rows listed, `5` struck through as resolved | §4 |
| **Hardcoded constants verified in-binary** | `244` string literals + `29` code-site VAs | §5 |
| **Hardcoded values that are NOT compiled literals** | `6` | §6 — the most misread category |
| **Field-semantics ambiguities** (right data, unclear notation) | `3` | §7 |
| **Undocumented evidence routes** (opcodes with no literal; dispatch by table/arithmetic) | `3` | §11 — all three legitimate, annotated in place |
| **`CInterfaceLayer` vtable dispatchers** (all `108`, beyond the six named) | `108` | §24 — `30` carry a `switch`; `217` undocumented values are all empty-handler swallow range |
| **`DIST_*` constants** | `28` | §26.1 — float distance scalars, not a bitmask; `28/28` named in spec, no gap |
| **`& 0x2F` P2P loopback mask** | decoded | §26.2 — bits `0`–`2` = single-play variants; deliberately excludes `0x40`/`0x80` |

---

## 2. Confirmed defects — found and fixed

| # | Location | Defect | Found by | Status |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `S2C 11` prose | Detail table said the payload ended at `+0x0B`; it is `16` B with a lower-bounded trailing pad | hand-read, Pass 30 | fixed; stated `16` B was correct |
| 2 | `S2C 6212` payload cell | `4` B stated; handler does `strcpy(Destination, a2+4)` then advances `strlen+1` | Pass 30 tail scan | fixed → `4` B + NUL-terminated string |
| 3 | `S2C 9157` payload cell | `20` B stated; trailing string unbounded | Pass 30 | fixed |
| 4 | `S2C 9158` payload cell | `20` B stated; trailing string unbounded | Pass 30, by hand | fixed |
| 8 | **`float16` gate scope** (Vol 01 §4.2) | Claimed `opt_idx_158` covered "`1002`,`1003`,`1004`,`1005`,`1006`,`1009`,`1011`,`1014` etc."; the census shows **`29` opcodes**, with `1005`/`1006`/`1014` **not** gated and `1019`/`1024`/`1031`/`1041`/`1042`/`1242` **omitted** | Pass 40, census of all `109` converter-calling functions / `416` call sites, split by gate | fixed; §4.2 rewritten with the exact `11`-vs-`98` split and a new §4.2.1 |
| 7 | **Observer opcode sweep** (Vol 08 §2.1 note) | The Pass-27 "five of nine opcodes absent" claim searched **hex literals only**, missing every decimal argument and every `case 0x232Du:` (`u`-suffixed) label. Truth: **`9` of `10` exist**, only `9003` absent | Pass 37, re-swept in decimal + `u`-suffix form, cross-checked against the send/receive primitives | fixed; §2.1 note marked WITHDRAWN, per-opcode rows given real sites |
| 6 | **`float16` overflow row** (Vol 01 §4.1) | `512.0` shown as `0x0000`→`0.0` with a "`e4` mask-and-wrap" that does not exist; truth is `0x8000`→`-0.0078125`, a sign flip | Pass 37, re-derived from `sub_9A7F70`/`sub_A424B0` | fixed; table now shows `512.0`/`600.0`/`8191.0` |
| 5 | **`S2C 8012` offset** | `+0x01` stated for a `char[33]` field; handler declares `const void **a2` so `a2 + 1` is **`+4`** | **Pass 33** cursor chain | fixed → `+0x04`; chain now `4 + 33 = 37 = +0x25` |
| 9 | **`CClientOption` mutability count** (Vol 02 §2) | Claimed `207` immutable fields and "only slot `96`" mutable. Measured: **`206` immutable, `2` mutable** — slot `112` (`m_LogicTestMode`, `dword_11B69B0`) is written `= 1` at `0x00727290` line `394949`. Worse, slot `112` is read by the **P2P send function `0x00A1A8D0`** and selects between `sub_A4BDA0` and the normal `sub_AEEFE0` transmit path, so the "every packet handler branch is deterministic" conclusion was load-bearing and wrong. Also: `sub_AE8040`, cited as a mutator since an early revision, has **`0` call sites** | Pass 43, mechanical verify of all `199` documented rows against the branch-free constructor `0x00AE8E10`, plus a whole-listing mutator sweep | fixed; Vol 02 §2 prose and row `112` corrected |

| 10 | **`9006` / `9007` semantics** (Vol 08 2.2) | `9006` was "Stream Ready / Start Playback"; `9007` was "Stream Error / Unavailable, aborts viewer connection". Their handlers are one line each: `9006` does `*(this + 16) = 1`, `9007` does `*(this + 16) = 0`. They are a single **enable/disable pair on one dword**, not a ready signal and an error signal. A server sending `9007` to report failure would merely pause playback; there is no error path, disconnect, or state reset | Pass 45, read both `case` bodies in `sub_B0B290` after the VA column was re-verified | fixed; both rows corrected, `9008` null-guard added |
| 11 | **Observer playback-rate bands** (Vol 08 2.3) | Described three bands (`<2.0` s -> `0.85x`, `2.0`-`12.0` s -> `1.00x`, `>12.0` s -> `1.10x`-`1.25x`). `sub_B0B290` contains **`0`** occurrences of `2.0`, `12.0`, `0.85`, `1.1`, `1.25`, or the token `float`; so does `sub_B35720`, its only output call. There is no floating-point arithmetic and no rate multiplier anywhere | Pass 45, literal census over both functions | fixed; 2.3 replaced with the actual integer-millisecond algorithm and its six state dwords |
| 13 | **`sub_A1A8D0` P2P gate** (Vol 02 §2) | The excerpt showed only the inner `& 0x2F` test, implying a two-way choice (loopback vs transmit). The real code has an **outer guard** `sub_A01000(...) != 2 && (m_Observer == 0 || *(state+6744) == 0)`; when it fails the function **returns without sending**. Vol 08 §3.2 quotes it correctly, Vol 02 §2 does not. Also prints `state` for two different objects (`dword_11B5ED8` vs the `CLogicLayer` at `this+884`), and labels `+6744` `bIsReplayPlayback` when it is a spectator-view flag set after `C2S 8065`. | **Pass 54** | fixed → full three-state guard, `0x2F` decoded, `+6744` renamed |
| 16 | **`P2P 1027` TX length** (Vol 08) | Stated a flat `15` B and the `0x00A225E0` table stopped at `+0x0B`. `sub_A225E0` writes **four** `float32` (`a5, a7, a8, a9`) = `19` B; both RX decomposers read four, ending `+0x0F`. | Pass 63, corrected length tool | **fixed** — `19` B for that builder, `15` B for `sub_993AA0`, row `14` added |

| ~~12~~ | ~~**NAT state-machine timeouts** (Vol 08 §1)~~ **WITHDRAWN (Pass 48) — FALSE POSITIVE** | *Pass 46 declared the four millisecond values fabricated because none appears in the consumer functions. They all appear in the **setup** functions, which write them into `this[536]`/`this[540]` at state entry: `8000`/`300` in `0x00AEE230` and `0x00AEE7D0`, `1500` in `0x00AEE8E0`, `5000` in `0x00AEEB40`. Every value in the original diagram was correct. See §20.* | Pass 48, setup-site enumeration after a consumer-only search failed twice | **reverted — not a defect** |

**Defect 5 is the only wrong numeric offset found in `939` detail sections across seven audit passes.** Its evidence is decisive and independent of the checker: the following row's `Src = (char *)a2 + 37` only closes if the field starts at `+4`.

---

## 3. Open documentation defects

### 3.1 `"23514"` — **CLOSED (fixed in Vol 09)**

The inventory carried this as open long after the document was corrected. `docs/protocol/09` line `745` now states: **`"23514"` — NOT a compiled literal; `0` occurrences in every binary**, and line `736` opens the section by naming all six non-compiled values up front. The `Patch Manifest Master Key` row retains only `"JCEntertainment"` → `MD5 = 92dbde952a9b3a38cd874ed79652c4b6`, which *is* compiled (`.rdata` `0x1004E52C`).

The runtime derivation is documented in the row itself: `P = RC4(MD5("JCEntertainment"), hex[0:64])` over the `64`-hex header of `Fullfileinfo.patch` yields `P[0..4] = "23514"`. Verified independently in Pass 37.

**No action outstanding.** Struck from the open list.

### 3.2 `"/ASRY"` — **WITHDRAWN (Pass 55) — FALSE POSITIVE**

This inventory previously claimed `ASRY` occurs `0` times in `FreeStyleU_DEVM.exe` and that `0x00CCD686` was merely a function prologue, and recommended dropping the claim. **That was wrong, and the original specification was right on every point.**

`ASRY` occurs exactly once, at `FreeStyleU_DEVM.exe.c` line `1076352`:

```c
strcpy(v33, "/ASRY");
```

and it lives inside the function whose entry is **precisely `0x00CCD686`** — the address the specification cited:

```c
int __stdcall sub_CCD686(const char *lpCurrentDirectory, int a2, int a3)
```

The surrounding control flow is a textbook self-recovery relaunch, in this order:

| Line | Evidence |
| :--- | :--- |
| `1076215` | `CreateProcessA(nullptr, CommandLine, …)` — first launch attempt |
| `1076238` | `TerminateProcess(ProcessInformation.hProcess, 1u)` — on failure (`LastError == 0x30000090`) |
| `1076352` | `strcpy(v33, "/ASRY");` — the recovery switch |
| `1076355` | `sub_C6DA30(v24, 0x104u, "\"%s\" %s", FileName, v25)` — reassembles the command line |
| `1076363` | `CreateProcessA(…)` — relaunch with `/ASRY` appended |

The function also carries the AhnLab error-code vocabulary — `AU_MLWT`, `AU_RV`, `CE_SEHF`, `CE_SEHF_EAE`, `CF_AU`, `CM_SMS`, `CM_SMS_EAE`, `CP_AU`, `GECP_EC`, `GECP_EC_WHILE` — which is what identifies it as HackShield's recovery/relaunch path rather than generic process management. Two callers exist (`sub_CCD018`, `sub_CCFEE1`), so it is live code, not a dead function.

**Why the earlier scan missed it — RESOLVED (Pass 57).** A raw byte scan for `ASRY`, `/ASR`, `YRSA`, their UTF-16 and little-endian dword forms returns `-1` across every section of `FreeStyleU_DEVM.exe` and across all `848` files in the tree, yet the listing plainly contains `strcpy(v33, "/ASRY");`. The explanation is that the string **never exists as contiguous bytes in the file at all** — it is assembled on the stack one `movb $imm8` at a time:

| Address | Instruction | Byte |
| :--- | :--- | :---: |
| `0x00CCEF45` | `movb $0x2f,-0x534(%ebp)` | `/` |
| `0x00CCEF4C` | `movb $0x41,-0x533(%ebp)` | `A` |
| `0x00CCEF53` | `movb $0x53,-0x532(%ebp)` | `S` |
| `0x00CCEF5A` | `movb $0x52,-0x531(%ebp)` | `R` |
| `0x00CCEF61` | `movb $0x59,-0x530(%ebp)` | `Y` |
| `0x00CCEF68` | `movb $0x0,-0x52f(%ebp)` | NUL |

then `lea -0x534(%ebp),%ecx; push %ecx; push $0x104` — the string is handed to the formatter at `0x00CCEF6F`. Consecutive stack slots, one byte per instruction, no `.rdata` footprint whatsoever.

**This is not a quirk of one string.** Thirteen string literals in this function are constructed the same way and are therefore equally invisible to any byte scan:

| Reconstructed value | Purpose |
| :--- | :--- |
| `[AHNHSUPDA]` | update-script section tag |
| `Software\AhnLab\Autoup\TemporarySettings` | AhnLab auto-update registry key |
| `AlwaysShowRebootMsg` | reboot-prompt policy name |
| `HSUpdate.exe` | updater binary name |
| `%s Start ` | progress log |
| `%s CM_SMS 0x%x in 0x%x`, `%s CM_SMS_EAE …`, `%s CE_SEHF …`, `%s CE_SEHF_EAE …`, `%s 0x%x in 0x%x` | AhnLab diagnostic formats |

**Correction to Pass 56.** That pass asserted the `movb` construction, then withdrew it after failing to find the sequence — because the search window ended at `0x00CD2000` while the bytes are at `0x00CCEF45`, **just past it**. The original assertion was right; the withdrawal was wrong. Restored here with the exact addresses. Recorded because a wrong *withdrawal* is as damaging as a wrong claim: it discards a true result.

**Standing rule (now fully earned):** a literal present in `FreeStyleU_DEVM.exe.c` is compiled into the binary, but may exist **only as instruction immediates**, never as data. Byte-scanning sections, or scanning the raw file, cannot find it. **Scan the disassembly for `movb`/`movl` immediate runs** before concluding a listing literal is not compiled. This is a scan-scope error, not a decompiler error: **`find(b"ASRY")` over `.rdata` or over the raw PE returns `-1` even though the string is present in the listing.**

**Standing rule (added Pass 55):** a literal that appears in `FreeStyleU_DEVM.exe.c` is compiled into the binary *somewhere*; if a byte scan of one section does not find it, scan the decompiled listing instead. Absence from `.rdata` is not absence from the executable. `strcpy`/`memcpy`-materialised immediates are the common case.

**Conclusion:** the row's citation of `"/ASRY"` at `0x00CCD686` as "AhnLab's self-recovery relaunch switch" is **accurate and verifiable**. The `HackShield QA Bypass File` table entry needs no change. No defect; the spec text stands as written.

**Refinement (Pass 56).** Reading the branch that emits the switch shows the relaunch target precisely: on `LastError == 0x30000090` the code formats `%s\Update` and `%s\autoup.exe`, probes it with `CreateFileA`, and **only if `autoup.exe` exists** appends `/ASRY` and relaunches `<ExeDir>\Update\autoup.exe /ASRY`. If it is absent the `CF_AU` branch logs and does not relaunch. So the switch belongs to the **standalone auto-updater**, not to a relaunch of the game client.

---

## 4. Genuinely doubtful

| # | Item | Why doubtful | What would settle it |
| :---: | :--- | :--- | :--- |
| 1 | **`.rep` on-disk layout** (Vol 09 §12) | **NARROWED TWICE (Pass 58, 59).** `countA` behaviour resolved from code (§28). Writer/reader **mutual inverse proved by executed round-trip** (Vol 11 §7, `8/8`, exit `0`). What remains is only that no real file has been *observed* — a self-consistency proof cannot catch a mutually cancelling misread. | one real `.rep` file, purely as confirmation. Nothing in the format is now unstated or internally contradictory. |
| 2 | ~~Observer opcodes `9000`-`9008` and the VA column~~ **FULLY RESOLVED (Pass 45)** | *The Pass-27 "absent from the binary" finding was a regex artefact, and the residual VA doubt is now closed too.* Re-sweeping in **decimal** form - `sub_C6E8E0` takes the opcode as an `__int16` argument and `u_short` labels print as `case 0x232Du:` with a `u` suffix - locates **`9` of `10`** opcodes; only `9003` is genuinely absent. Direction is settled by the send primitive: `9000/9002/9004/9009` are **C2S**, `9001/9005/9006/9007/9008` are **S2C**. Pass 45 verified all nine cited VAs are genuine function entries whose bodies contain the claimed opcode literal - **9/9**. | - (no longer doubtful) |
| 3 | ~~`float16` overflow behaviour~~ **RESOLVED (Pass 37)** | *Corrected, not merely confirmed.* Overflow is a **sign flip, not a wrap to zero**: `512.0 → 0x8000 → -0.0078125`. The encoder shifts `e16 = e8 - 7` left by `11` with **no `& 0x0F`**, so `e16 >= 16` sets bit 15 (the sign bit), and the decoder reads the exponent only from bits `11..14` (`(a1 & 0x7FFF) >> 11`, where `sub_A432C0()` returns a hardcoded `1024` making the `0x7FF` source mask compile-time constant). Vol 01 §4.1 previously showed `512.0 → 0x0000 → 0.0` and described a mask-and-wrap that does not exist in the code; `8191.0 → 0x9FFF → -0.124969` was right by the wrong mechanism. | resolved by re-deriving from `sub_9A7F70` / `sub_A424B0` |
| 4 | ~~`9100–9399` handler mapping~~ **RESOLVED (Pass 37)** | *Withdrawn.* Audited: `65` opcodes, `208` `READ` rows, **`0` sections with an unresolvable handler VA**. Only `2` of `65` forward through `vtable+160`, and `9142` is the one genuine multi-schema dispatcher (`194` unique `case` labels) whose `5` offsets all match. Mapping here is as strong as anywhere else in Vol 07. | — (no longer doubtful) |
| 5 | ~~**`S2C 32118` telemetry**~~ **NOT A DOUBT — recorded for safety only** | *This was never an evidence gap.* Documented and proven **dead** (`949/949` call sites dead, `0` live). It is listed here only so nobody builds server handling for it; there is nothing unresolved about it, so it is not counted in the live tally. | — (keep dead) |
| 6 | ~~Runtime value of `dword_11B6A68` / `dword_11B696C`~~ **RESOLVED (Pass 42)** | *Withdrawn — both values are constructor-set facts.* `CClientOption::CClientOption` (`0x00AE8E10`) zero-fills the block then sets `*(this + 95) = 1` (`m_Udpsizepacking`) and leaves `*(this + 158) = 0` (`opt_idx_158`) unreferenced thereafter. The earlier "never assigned" finding was a **unit error**: the constructor indexes a `_DWORD *`, so slot `158` is byte `632`; searching `+632` finds only unrelated per-object fields. | resolved by the `× 4` correction; see Vol 01 §4.2.1 |

---

## 5. Hardcoded constants — verified present in the binary

### 5.1 String literals: `274` distinct documented, `244` located verbatim in `FreeStyleU_DEVM.exe`

Provenance of the `30` not found in the main executable:

| Where it actually lives | Count | Examples |
| :--- | ---: | :--- |
| Another PE or `HackShield.hsb` | `12` | `MEMCRC`/`FILEHASH`/`SVRCONF`/`TOOLINFO`/`HSBGen` → `HackShield.hsb`; `"JCEntertainment"` → `FSLauncher.exe`, `JCPatchLib.dll`; `"SUCI"` is the reversal note for `"ICUS"`, not a literal |
| `HackShield/HSUpdate.exe` | `2` | `"mtx_hsupdate"`, `"Global\\EF81BA4B-4163-44f5-90E2-F05C1E49C12D"` — both present `1×` |
| External config (`Option.ini` / `.vck`) | `3` | `203.73.22.71`, `http://patch2k8.fsonline.com.tw`, `http://fs.wasabii.com.tw` |
| Runtime-derived | `3` | `23514`, `4.12`, `Ver4.12` |
| Present but written differently in the doc | `10` | `OneManTeam On!!/Off!!`, `GameENDPacket-----…`, `GoldenBall`, `Loading GameModeInfo 2`, `gateway.fsbb.jp` — all confirmed present as fragments; the doc concatenates format strings that the binary stores split |
| **Unresolved** | **`0`** | — |

**Net: `0` documented string literals are fabricated.** Every one is either in a binary, in a shipped config, or derived at runtime. The earlier "`30` missing" figure is fully explained.

### 5.2 Code-site VAs: `29` of `34` cited addresses are inside `.text`

The `5` that are not are **not errors** — they are constants, not addresses:

| Cited value | What it is |
| :--- | :--- |
| `0x02883D5E`, `0x00083DBE` | `dwOption` bitmasks (constants) |
| `0x010B1A90` | `.rdata` — the SNSD emote string table |
| `0x01191100`, `0x011FA61C` | `.data` — runtime-loaded config/`QuickConnection.bml` blobs |

### 5.3 Security-relevant literals, each independently confirmed

| Constant | Value | Confirmed at |
| :--- | :--- | :--- |
| Protocol build token | `"A187FC0631150D53"` | `13`× in `.data` `0x0108822C`, and `13`× in the decompiled source |
| HackShield TW IP | `"203.73.22.88"` | `1`× `.data` `0x01084174` |
| HackShield license key | `"8AC69DCB2DC90E845A573344"` | `1`× |
| Crash-report host | `"report.fsonline.com.tw"` | `1`× `.data` `0x010B9F20` |
| Crash-report app | `"FSB_TWN"` | `1`× `.data` `0x010B9F38` |
| Patch master key | `"JCEntertainment"` | `JCPatchLib.dll` `.rdata` `0x1004E52C` — **VA verified exact** |
| Patch master MD5 | `92dbde952a9b3a38cd874ed79652c4b6` | recomputed = documented |
| `CTCPPacketCoder` masks | `0x453AB2F9`, `0x177EEA12`, `0xAAAAAAAA`, `0x55555555`, `0x0FFF`, `0x0CCC` | schedule chain reproduced in Vol 01 |
| Coder header seed | `tx_seq = rx_seq ^ 0xCCC`, `rx_seq = x & 0xFFF` | round-trip `44 9E 22 33 FB 11 A9 BE` |
| IGA signing salt | `"2mad"` … `"w0cdam"` | both present; `"madc0w"` is `"w0cdam"` reversed |
| Single-instance mutex | `"ghdtjddlf"` | present |
| Dev cheat gate path | `"C:\\WINDOWS\\system32\\CheatSetting.txt"` | present |
| QA tournament bypass | `"c:\\windows\\fsbtest\\fsbtest.txt"`, `"FSBTOURNAMETTEST"` | present |
| `HSUpdate.env` key | `key32 = v1 ^ ((v1 ^ v2) & 0xFF)` | `18/18` records + `348/348` bytes round-trip |

---

## 6. Values that look hardcoded but are **not** compiled literals

This is the category most likely to mislead a re-implementation. All six were checked byte-by-byte.

| Value | Not a literal because | Where it really comes from |
| :--- | :--- | :--- |
| `23514` (patch build key) | absent from every binary | `RC4(MD5("JCEntertainment"), patch[0:64])` — §3.1 |
| `203.73.22.71` (login server) | absent from `FreeStyleU_DEVM.exe` **and** `FSLauncher.exe` | `Option.ini` → `[GAME] IP=` ; launcher references `Option.ini` `15`× |
| `patch2k8.fsonline.com.tw`, `fs.wasabii.com.tw`, member URLs | absent from both PEs | `Option.ini` `[PATCH]` / `[LINK]` / `[CLUBLINK]` |
| `5.7.6.502`, `1.0.5.8`, `1.0.11.0`, `Ver4.12`, `4.12` | absent as strings | `HSUpdate.exe` version resources / `hshield.dat`; `"4.12"` only as a fragment in `camera.pak`/`skill2.pak` |
| `"/ASRY"` | `0` occurrences anywhere | unresolved — §3.2 |
| `rx_seq`/`tx_seq` initial values (`0x897`, `0x45B`) | not stored; derived | computed from the key-schedule chain |

**`Option.ini` is the single most important omission risk:** a re-implementation that hardcodes `203.73.22.71` will work against this exact build and fail for anyone whose `Option.ini` differs — and the login endpoint is the first message exchanged.

---

## 7. Field-semantics ambiguities (data right, notation unclear)

| # | Ambiguity | Measured split | Where recorded |
| :---: | :--- | :--- | :--- |
| 1 | `a2 + N` is **scaled** by `sizeof(*a2)`; `(char *)a2 + N` is not | `6` opcodes found with non-byte `a2` | rule `38`; Vol 3–7 headers |
| 2 | `→ +0xNN` in an `ADV` row means **absolute position** when the target is the byte cursor, but a **relative step** when it is a second variable (`v197`, `v153`, `Source`) | `1,078` absolute vs `568` stepping | Vol 3–7 headers |
| 3 | Offsets inside a `switch`/`case` arm are relative to **that arm's start**, not to the section | `548` of `789` handler sub-sections contain branch rows | Vol 3–7 headers |

These three caused **every** phantom discrepancy in audit Passes 32–36 (roughly `3,500` false positives in total, all eventually traced to one of these three). No offset was actually wrong except §2 defect 5.

---

## 8. Verification coverage — what stands behind each claim

| Axis | Coverage | Confidence |
| :--- | :--- | :--- |
| Payload lengths (`526` S2C) | `482` re-derived from detail rows; `480` exact, `1` variable, `1` known-special | **high** |
| C2S lengths (`413`) | stated vs master table, `0` conflicts | high |
| Straight-line cursor chains | `241` sub-sections, `0` discontinuities | **high** |
| Offsets vs handler bodies | `1,794 / 1,849` (`97.0 %`); residual `55` behind runtime-dependent starts, `0` shown wrong | high for the `97 %` |
| Type vs stated width | `2,776 / 2,776` consistent | high |
| Cross-volume consistency | `0` length/hex/handler-VA/label conflicts; each opcode detailed in exactly one volume | high |
| Header permutations + key schedule | round-trip on `3` vectors; `767/767` harness frames | **high** |
| `HSUpdate.env` cipher | `18/18` records, `348/348` bytes | **high** |
| `.rep` layout | read from writer only, **no sample** | **low** → §4.1 |
| Observer `9000`–`9009` | `9 / 10` opcodes located (only `9003` absent); direction settled by `sub_C6E8E0` / `sub_B0B290` | **high** (was **low**) |
| Branching / multi-schema offset arms | `9142` spot-checked (`194` `case` labels, `5` offsets all match); rest not verified per-arm | medium |
| P2P payload lengths (derived) | `83` opcodes re-derived from composer writes; **`71` match the documented length exactly**; `4` are variable/header-only or resolved path differences; `5` have no documented length; `3` have builders of differing length. All `30` gated opcodes with a decomposer are **independently confirmed by the RX reader path** (`60/60` pairs, `0` disagreements) | **high** — `tools/payload-length-derive.py` + `tools/p2p-tx-rx-crosscheck.py` |
| Opcode literal presence (`939`) | `335` both spellings, `180` hex-only, `421` **decimal-only**, `3` non-literal; `0` unexplained | **high** — reproducible via `tools/opcode-spelling-census.py` |

---

## 9. What this inventory does not claim

1. That the specification is complete. `42` opcodes still have at least one offset not located in a handler body; `886` of `939` sections have no mechanically re-derived offset.
2. That the doubtful items are wrong. §4 lists items whose evidence is *insufficient*, which is a different and weaker statement than "incorrect".
3. That "present in the binary" means "reached at runtime". `S2C 32118` is compiled-in and proven dead; `sub_5A4BE0` holds HackShield credentials with `0` callers. Presence validates transcription, not execution.

---

## 10. Pass 37b — doubtful items eliminated by re-derivation

Three of the five §4 doubts were re-opened and closed in Pass 37b. Each was closed by **re-deriving from the decompiled function bodies**, not by new captures; the two that remain are the ones where no amount of further local reading can help.

### 10.1 `float16` overflow — the *documentation* was wrong, not just unverified

Vol 01 §4.1 carried two `⚠` rows marked as model predictions. Executing both converter functions (`sub_9A7F70` encode, `sub_A424B0` decode; the decode's `sub_A432C0()` returns a hardcoded `1024`, making its `0x7FF` source mask a compile-time constant) gives:

| Input | Encoded | Decoded (actual) | Vol 01 previously said |
| ---: | :---: | ---: | :--- |
| `511.875` | `0x7FFF` | `511.875` | same — correct |
| `512.0` | **`0x8000`** | **`-0.0078125`** | ~~`0x0000` → `0.0`~~ |
| `600.0` | `0x8160` | `-0.00915527` | not listed |
| `8191.0` | `0x9FFF` | `-0.124969` | same value, wrong reason |

The mechanism is **not** a masked four-bit exponent wrap. The encoder shifts `e16 = e8 − 7` left by `11` with **no `& 0x0F`**, so any `e16 ≥ 16` sets **bit 15 — the sign bit**. The decoder takes the sign from `(a1 & 0x8000) >> 15` and the exponent only from bits `11..14`, because it masks with `0x7FFF`. A positive `512` therefore decodes as a **small negative number**, which is worse for a reimplementation than the documented `0.0`: a clamp-to-zero guard would not catch it. Every other row in the table (`12.0`, `-6.5`, `7.2`, `2.425`, `1.7`, `-9.8`) was verified bit-exact and is unchanged.

### 10.2 Observer `9000`–`9009` — the Pass-27 "absent" finding was a regex artefact

The Pass-27 note claimed five of nine Observer opcodes have "zero occurrences". That sweep searched **hexadecimal** literals only. Re-sweeping in decimal, and allowing the `u` suffix the decompiler appends to `u_short` switch labels, locates **`9` of `10`** — only `9003` is genuinely absent. Two independent mechanisms had hidden them:

1. `sub_C6E8E0(__int16 opcode, unsigned __int16 len, void *payload)` takes the opcode as a plain `__int16` **argument**, printed in decimal: `sub_C6E8E0(9000, 0, v8)`, `sub_C6E8E0(9002, …)`, `sub_C6E8E0(9004, v5 + 5, &v8)`, `sub_C6E8E0(9009, 0, nullptr)`.
2. Comparisons on a `u_short` print as `case 0x232Du:` — a `\b`-anchored hex pattern rejects the trailing `u`.

This also **settles the direction question** the Pass-27 note left open: `sub_C6E8E0` is an outbound send, so `9000/9002/9004/9009` are **C2S**; `sub_B0B290` is the inbound loop (`sub_C6E920` pulls a frame, `switch ((unsigned __int16)v24)` handles `0x2329`/`0x232D`/`0x232E`/`0x232F`, `default:` tests `v24 == 9008`), so `9001/9005/9006/9007/9008` are **S2C** — exactly what Vol 08 §2.1 originally said. Only the **VA attribution** (`0x00B0C1xx` vs the correct `0x00B0B290`) remains wrong, and `9006`/`9007` are now known to be one-flag packets (`*(this + 16) = 1` / `= 0`) with no payload read.

### 10.3 `9100`–`9399` — withdrawn; the band is not weaker than the rest

Audited all `65` opcodes in the band: `208` `READ` rows, **`0` sections with an unresolvable handler VA**, only `2` of `65` forwarding through `vtable+160`, and one genuine multi-schema dispatcher (`9142`, `194` unique `case` labels) whose `5` offsets all match. There was no deficiency to record.

### 10.4 Two doubts that remain, and why

| # | Item | Why no further reading helps |
| :---: | :--- | :--- |
| 1 | **`.rep` on-disk layout** (Vol 09 §12) | Derived entirely from the writer. A struct read from the code that writes it can be wrong only in ways a sample would reveal — stride padding, endianness of the group slots, whether `stageId` is at `+0x04` or `+0x08`. `replay/` contains only an empty `FS.txt`; no `.rep` exists anywhere in the tree. **Needs an artifact, not more analysis.** |
| 2 | **Observer VA column** (`0x00B0C1xx` family) | The opcodes and directions are now settled (§10.2), but the cited VAs sit *inside* `sub_B0BE80` (`S2C 6017`), which is a decompiler mis-decomposition of a larger function. Resolving it means manually re-splitting a `5,220`-line `sub_B0B290` region; the payload layouts are already evidenced from `sub_B0B290` itself, so the VA column is cosmetic rather than load-bearing. |

---

## 11. Pass 38 — the spelling-scope test, generalised to all `939` opcodes

Pass 37 ended on a methodological lesson worth stating as a rule: **a negative finding ("this literal does not exist in the binary") is only as trustworthy as the set of spellings the search covered.** The Observer opcodes `9000`–`9009` were briefly mis-reported as absent because the sweep looked only for hexadecimal literals, while the decompiler emits those opcodes as decimal arguments and as `u`-suffixed `case 0x232Du:` labels.

This pass applies that lesson to the whole suite rather than to one band.

### 11.1 Method — five spellings, not two

Every documented opcode (`939`: `413` C2S + `526` S2C) was tested against the decompiled source for the forms the decompiler can actually emit:

| # | Spelling | Example | How it was matched |
| :---: | :--- | :--- | :--- |
| 1 | hex literal | `0x17C6` | `0x[0-9A-Fa-f]{1,6}` with optional `u`/`l` suffix |
| 2 | decimal literal | `6086` | `\d` run with non-word boundaries — **this is the form a hex-only sweep misses** |
| 3 | decimal **argument** | `sub_C6E8E0(9000, …)` | covered by (2) but a separate mechanism: `__int16` params print in decimal |
| 4 | `u`-suffixed hex case label | `case 0x232Du:` | covered only if the `u` suffix is allowed; `\b`-anchored `0x232D` fails here |
| 5 | **no literal at all** | `case 69: /* 6017 + 69 */` | **not reachable by any literal search** |

Spellings 1–4 are all handled by the census below. Spelling 5 is the residual, and is exactly the class that a literal census cannot decide — so it was resolved by reading, one opcode at a time.

### 11.2 Result

| Category | Count | Meaning |
| :--- | ---: | :--- |
| found as **both** hex and decimal | `335` | unambiguous |
| found as **hex only** | `180` | fine; a decimal-only sweep would miss these |
| found as **decimal only** | **`421`** | **a hex-only sweep would call all `421` "absent"** |
| found in **neither** | **`3`** | require a non-literal dispatch path |

The `421` figure is the headline: **`44.8 %` of the documented opcodes are invisible to a hexadecimal-only search.** Pass 27's Observer error was not an isolated slip — it was one instance of a failure mode that covers nearly half the protocol surface. Any future "opcode X is absent" claim must state which spellings were searched.

### 11.3 The three non-literal opcodes — all three are legitimate

| Opcode | Vol | Why no literal exists | Evidence |
| :--- | :---: | :--- | :--- |
| `S2C 6086` (`0x17C6`) | 05 | Reached via `case 69:` in the `0x00A28430` switch; the case position is the arithmetic `6017 + 69` | `case 69:` present; `6017` occurs `2×` in that dispatcher; `0` occurrences of either `6086` or `0x17C6` |
| `S2C 8206` (`0x200E`) | 07 | Reached via the `vtable+316` slot (base `0x00978B00` no-op, overridden by `0x009A7750`) | both handler VAs resolve in the function index |
| `S2C 8433` (`0x20F1`) | 07 | Handler `0x00A29B20` is registered by vtable/table, not by a `case` label | `0x00A29B20` resolves (`36` lines), reads `v6 = *a1` at `+0x00` |

Each was annotated in place with a **⚠ Non-literal dispatch** note, so a future reader running a literal sweep and finding nothing does not repeat the Pass-27 mistake. This is the more valuable repair: the opcodes were always correctly documented, but the *evidence route* was undocumented, which is what made them look fabricated.

### 11.4 What this changes in the inventory

- §4 (genuinely doubtful) is **unchanged at `2` items** — this pass found no new defect and no new doubt, only three undocumented *routes*.
- Defect count remains **`7`**; no specification claim proved wrong.
- A reusable tool is now in the tree: **`docs/protocol/tools/opcode-spelling-census.py`**, which reproduces the table above and lists the non-literal opcodes. Run it before asserting any opcode is absent.

### 11.5 The rule, stated for future passes

> Before writing "X does not exist in the binary", enumerate the spellings the decompiler could emit for X and verify the search covers each. For opcodes that means **six** forms: hex literal, decimal literal, decimal function argument, `u`-suffixed case label, dispatch by table index or vtable slot, and **arithmetic case offset** (`v14 -= BASE; switch (v14)` — where the `case` labels are `0`, `1`, `2`, … and the opcode number appears *only* in the assignment above the `switch`). See §12.6 for the `17` instances of the last form and why it defeats reading as well as searching.

Two consecutive passes have now produced confident negative findings that were artefacts of the search rather than facts about the binary (RVA/VA conflation in Pass 37, hex-only spelling here). **Neither time was the specification wrong.** The failure mode is in the checking, not the checked.

---

## 12. Pass 39 — four checking errors in a row, and none of them was a specification defect

This pass set out to test the Pass-38 headline (`421` opcodes exist only in decimal form) by asking whether those decimal matches could be coincidental. The answer is no — but getting there required correcting **four** separate flaws in my own tooling, and the final verdict is that **the specification was right every time**. Recording the sequence matters more than recording the conclusion: each flaw produced a confident, plausible, wrong number.

### 12.1 Error 1 — a context window that could never match

The first refinement tried to classify each decimal hit by the code preceding it, but built the window as `src[start-60 : end+40]` and then anchored the patterns with `$`. The digit is necessarily in the *middle* of such a window, so nothing matched and **`411` of `424` opcodes were reported as "false positives"**. A bug that fails closed on every input is easy to spot in hindsight and nearly invisible when the output looks like a substantive finding.

### 12.2 Error 2 — a broken function index

`/tmp/fnpos2.json` was found corrupt in Pass 37 and rebuilt as `fnpos3.json`. The rebuilt index was used without re-validating its bounds in this pass; it is correct, but the check was repeated deliberately and is worth stating: all `59,141` entries bind within the `1,898,268`-line file and match the `//----- (VA)` markers one-for-one.

### 12.3 Error 3 — an "undocumented opcode" test that could not see documented opcodes

Having found `17` arithmetic-dispatch bases (`v14 -= N; switch (v14)`), the obvious next question is how many of the resulting opcodes are documented. My first answer was **`133` undocumented**. That was wrong: the documentation test looked for `### C2S`/`### S2C` headings, but P2P opcodes are documented as `P2P 1001`, `P2P 1018` etc. Every one of the `66` network-dispatcher cases in the `00A25300` band turned out to be documented — `1001`, `1007`, `1008`, `1009`, `1011`–`1022`, `1025`, `1026`, `6600`–`6661` all appear in Vol 08 and elsewhere.

### 12.4 Error 4 — a scope error, wrongly assigning UI switch tables to the wire protocol

Of the `17` arithmetic bases, only **`5` sit inside real network dispatchers** (`00A25300`, `00A28430`). The other `12` live in UI and virtual-method functions (`00944320`, `00946A10`, `00998DE0`, `0072CB10`, `005A4310`, …) and their `case` arms are **UI message ids, not wire opcodes**. Counting them inflates any "undocumented" figure by `69` cases. This is the same class of mistake as the `5.7.6.502` dotted quad: a numeric match that has nothing to do with the protocol.

### 12.5 What actually holds

| Claim | Status |
| :--- | :--- |
| `421` documented opcodes appear only in decimal form | **holds** (`424` after correcting the counter; `412` of them in an opcode-taking context) |
| Any of them is a coincidental numeric match | **no** — the `9` non-opcode-context hits were each read and all `9` are genuine opcodes (`6059`, `6060`, `7019`, `7043`, `7052`, `7063`, `7071`, `8204`, `8264`) |
| `17` arithmetic dispatch bases exist | **holds** |
| `5` of them are network dispatchers | **holds** (`00A25300`, `00A28430`) |
| `133` wire opcodes are undocumented | **FALSE** — no wire opcode found documented-missing; the P2P band is fully covered in Vol 08 |

### 12.6 The refinement this pass does contribute

The `17` arithmetic bases are a **sixth spelling** worth adding to §11.5, and it is the one that defeats reading entirely:

> A `switch` on `v14` after `v14 -= BASE;` encodes opcode `BASE + case_value`. The `case` labels contain `0`, `1`, `2`, … and **never contain the opcode**. No literal search, no decimal search, and no amount of reading the `case` bodies will yield the opcode number — only the assignment above the `switch` does.

Within the network dispatchers this affects `00A25300` (bases `1001` and `6501`) and `00A28430` (bases `6017`, `6199`, `7019`, `8204`). The Vol 05–07 volumes already document the resulting opcodes correctly; what they did not previously state is *how* those opcodes are reached, which is the same class of gap repaired for `6086`/`8206`/`8433` in Pass 38.

### 12.7 Standing tally

No specification claim was found wrong in this pass. The count remains **`7` fixed defects**, **`2` live doubts**, **`0` new defects**. The four errors above were all in the checking apparatus.

That is now three consecutive passes in which confident negative findings were artefacts — RVA/VA conflation (Pass 37), hex-only spelling (Pass 38), window-and-anchor plus documentation-format and scope errors (Pass 39). The pattern is consistent enough to be stated as a rule:

> **A negative finding from a search is a statement about the search, not about the binary. Before reporting "absent", re-derive it a second way and confirm the two methods agree.**

---

## 13. Pass 40 — the `float16` scope claim, tested by census instead of by eye

Passes 37–39 chased errors in the checking apparatus. This pass went looking for a defect in the specification instead, and found one — in a claim that had survived since the first volume was written.

### 13.1 What the documentation said

Vol 01 §4.2 stated that `m_Udpsizepacking` (`dword_11B696C`) gates `float16` packing in **"ONLY three P2P opcodes"** (`1001`, `1018`, `1021`) — a claim verified in Pass 37 by reading the converters directly — and that the second flag `opt_idx_158` (`dword_11B6A68`) is "checked in `P2P 1002`, `1003`, `1004`, `1005`, `1006`, `1009`, `1011`, `1014`, etc." The "etc." was doing a lot of work: it was an eyeball list, never enumerated.

### 13.2 Census

Every call site of the two converters in the decompiled listing: **`241`** encode calls and **`175`** decode calls, **`416`** sites across **`109` distinct functions**. Each function was then classified by which gate it actually tests:

| Gate | Functions | Opcodes emitted |
| :--- | ---: | :--- |
| `dword_11B696C` (`m_Udpsizepacking`) | **`11`** | **exactly `1001`, `1018`, `1021`** — no others |
| `dword_11B6A68` (`opt_idx_158`) | **`98`** | **`29` distinct**: `1003`, `1004`, `1007`–`1009`, `1011`–`1013`, `1015`–`1017`, `1019`, `1020`, `1022`–`1028`, `1031`, `1033`, `1034`, `1040`–`1044`, `1242` |
| both | `0` | — |
| neither | `0` | — |

The split is clean and disjoint. **The headline claim was right** — `m_Udpsizepacking` really does gate exactly three opcodes, and no function mixes the two gates.

### 13.3 The defect

The `opt_idx_158` list was **wrong in both directions**:

- **Falsely included:** `1005`, `1006`, `1014` — these are **not** gated on `dword_11B6A68`; they do not call the converters at all.
- **Falsely omitted:** `1019`, `1024`, `1031`, `1041`, `1042`, `1242` — `1019` in particular is the opcode Vol 08 §5.3 names as the **authoritative** desync verdict channel.

A re-implementation built from the old list would pack the wrong set of packets in both directions. This is the first specification defect found since `S2C 8012`, and unlike that one it was hiding behind an honest-looking "etc." rather than a wrong number.

### 13.4 A second, larger finding: neither gate has a compile-time value

While confirming which branch TW takes, the more important fact surfaced:

| | `dword_11B696C` | `dword_11B6A68` |
| :--- | ---: | ---: |
| textual references | `13` | `238` |
| **direct assignments** | **`0`** | **`0`** |
| `game.cfg` entry | none | none |

Neither flag is ever written by an assignment the decompiler recovered, and `game.cfg` (decoded as GB2312, `3,462` B) contains only UI, key-binding and audio settings — no UDP packing option. The `== 0` / `== 1` annotations throughout Vol 01 and Vol 08 are therefore **inferences about observed behaviour, not reads of a stored constant**. Both values arrive from a server-side option push after login.

This is now recorded as a **live doubt** (§4 row 6), because it changes the advice: an emulator must implement **both** branches of all `98` `opt_idx_158` functions and select on the option the server actually pushes, rather than assuming full `float32`.

### 13.5 Method note

This pass differs from 37–39 in where the error was found. Those three passes produced four checking errors and zero specification errors; this one produced **one specification error and zero checking errors**, because the census was built from an enumeration (every call site of a named function) rather than from a pattern match over possible spellings. When the exhaustive enumeration is cheap, prefer it to the clever pattern — it cannot be defeated by a spelling nobody thought of.

Tally: **`8` fixed defects**, **`3` live doubts**, `0` new doubts resolved.

---

## 14. Pass 41 — deriving every P2P payload length from the composer writes

The lesson from Pass 40 was that an **exhaustive enumeration** beats a clever pattern. This pass applied it to payload lengths: every `CPacketComposer::possible_ctor_or_dtor_0(v, N)` construction site was located, the writer calls between it and the hand-off were summed by byte width, and the result was compared with the length each volume documents.

### 14.1 The writer widths

The composer has two disjoint families. All widths were read from the function bodies, not assumed:

| Family | Cursor field | Functions | Widths |
| :--- | :--- | ---: | :--- |
| **write** | `this + 16388` | `14` | `sub_C6F640`/`sub_C6F680`/`sub_C6F8C0` = `1` B; `sub_C6F580`/`sub_C6F5C0`/`sub_C6F600` = `2` B; `sub_C6F6C0`…`sub_C6F880` = `4` B |
| **read** | `*(this + 4097)` | `7` | `sub_C6F0E0`/`sub_C6F320` = `1` B; `sub_C6F140` = `2` B; `sub_C6F1A0`…`sub_C6F2C0` = `4` B |

The write family initialises at `v5 = 0` right after construction and the terminator `possible_ctor_or_dtor_2` finalises, so summing writer widths gives the payload length directly.

### 14.2 Result

| Category | Count |
| :--- | ---: |
| opcodes with a mechanically derived length | **`83`** |
| construction sites covered | **`118`** |
| **matches the documented length** | **`44`** |
| differs | `31` |
| no documented length to compare | `5` |
| two implementations of the same opcode disagree | `3` |

A useful by-product: the same opcode usually has **two implementations** (`0099xxxx` Practice, `00A1xxxxx` Game). In the `44` matching cases the two independently produce the **same** byte count, which is a cross-check neither implementation could pass by accident.

### 14.3 Five tooling errors before any number was trustworthy

This pass needed **five** corrections before its output meant anything. They are recorded because each one produced a plausible wrong answer:

| # | Error | Symptom |
| :---: | :--- | :--- |
| 1 | Function index built only from `//----- (VA)` markers | `5,782` `[PyClassInformer]` functions (including most Practice-mode handlers) were invisible — `00990FD0` "not found" |
| 2 | `name[4:].upper()` without `zfill(8)` | `sub_C6F800` → `C6F800` never matched key `00C6F800`; every length came out `0` |
| 3 | counted **both** arms of the `if ( dword_11B6xxx )` gate | `1018` derived `26` B instead of `22` — `26` is the two arms added together |
| 4 | omitted the **unconditional writes before the gate** | `1001` derived `6` instead of `9` — missed the `3 × uint8` written before the branch |
| 5 | writer table missing `00C6F880` | `1000` derived `8` instead of `20`; the `3 × float32` at the end contributed `0` |

Only after all five were fixed did the agreement reach `44`. **Every one of them made the tool under-report**, which is why the first results looked like wholesale documentation failure.

### 14.4 The `28` "gated differences" were all a bug in my own tool

> **Fully resolved in Pass 63.** Pass 62 corrected this section's counts from `31`/`27` to `32`/`28` and then failed to explain the residue, because **the residue did not exist**: all `28` were artefacts of two bugs in `payload-length-derive.py`. After the fix, `differ by gate` is **`{'none': 4}`** — not one gated opcode differs. See §33.

The old text is kept below only to show what was believed and why it looked plausible.

**The two bugs, both in `derive()`:**

1. **The wrong arm was counted.** The tool always summed the `if` body. The two gates have *opposite* live arms, because the constructor sets them to opposite values: `m_Udpsizepacking` (`dword_11B696C`) to `1`, so `if (dword_11B696C != 0)` is **TRUE** and the `if` body is the live one; `opt_idx_158` (`dword_11B6A68`) to `0`, so `if (dword_11B6A68 != 0)` is **FALSE** and the **`else`** body is the live one. The `else` bodies are the `float32` (wider) arms, which is exactly why every `6A68`-gated opcode reported `derived < doc`.
2. **The tail was parsed and thrown away.** Writes after the entire `if`/`else` were captured into a `tail` variable and then never counted, so unconditional trailing fields vanished from every gated length.

**This explains the arithmetic that killed the old `float16`-swap story.** Pass 62 found only `8` of `28` gaps divisible by `4` and concluded the swap explanation was incomplete. The correct reading is stronger: a dropped tail is a mixture of `1`-byte and `4`-byte writes, so the gap need not be divisible by `4` at all. `1031` is the textbook case:

| Component | Bytes | Note |
| :--- | ---: | :--- |
| `if` arm, what the tool used to count | `7` | `3×1 + 2×2` — float16, the *inactive* TW arm |
| `else` arm difference | `+4` | 2 extra bytes × 2 floats, the live `float32` arm |
| dropped tail | `+6` | `sub_C6F8C0` ×2 (`1` B each) + `sub_C6F780` (`4` B) |
| **correct `else` + tail** | **`17`** | **matches the documented `17` exactly** |

**Result of the fix:** `agree` `44 → 71`, `differ` `32 → 4`, and every one of the four survivors is a known variable-length or multi-builder case (§14.1), not a documentation error.

### 14.5 What this establishes

For the `44` opcodes it covers, **the documented payload length is re-derivable from the composer writes alone, by two independent implementations, and agrees**. That is the strongest form of confirmation this suite has for a length claim — stronger than the Pass-36 offset work, because the two implementations are separate functions.

The `28` gated opcodes cannot be confirmed or refuted in the workspace: their length is a function of a value nobody has observed. That is not a gap in the documentation, it is a gap in the evidence, and it is now recorded as such in three places rather than implied to be settled.

Tally unchanged: **`8` fixed defects**, **`3` live doubts**. No new defect in this pass.

### 14.6 Pass 42 — the gates are constructor constants, and one of them was a unit error

The `28` conditional lengths above were recorded as unresolvable because the two gates appeared to have no assignment anywhere in the decompiled listing. **That was a unit error, and the values are known.**

`CClientOption` is based at `0x011B67F0` and is an array of `int32` slots. The static constructor `CClientOption::CClientOption` (`0x00AE8E10`) first zero-fills every slot (`*(this + N) = 0`, `N = 1..206`), then applies the `TWN` / `country == 2` non-zero set. Both gates are covered by that pass:

| Gate | Global | Byte offset | **Slot** | Constructor | Value |
| :--- | :--- | :---: | :---: | :--- | :---: |
| `m_Udpsizepacking` | `dword_11B696C` | `+380` | `95` | `*(this + 95) = 1`, line `833977` | **`1`** |
| `opt_idx_158` | `dword_11B6A68` | `+632` | `158` | `*(this + 158) = 0`, line `833838`, no later write | **`0`** |

The constructor indexes a **`_DWORD *`**, so `*(this + 158)` is byte `632 = 158 × 4`. Searching the listing for `+632` — which is what earlier passes did — finds only unrelated **per-object struct fields** with a coincidental offset of `632`. This is the same coincidence trap that nearly disqualified `7063` (§14.3 error list) and it produced a false negative here for two full passes.

Two conclusions follow:

1. **`m_Udpsizepacking == 1` is confirmed.** The "only three opcodes" claim for `1001`/`1018`/`1021` is live, and those three **do** transmit packed `float16`. Vol 01 §4.2 stands unchanged.
2. **`opt_idx_158 == 0` is confirmed.** All `98` gated functions take the `else` (full `float32`) arm. The lengths documented in Vol 08 are correct, and the `27` differences this pass measured are **the tool counting the packed arm that the build never executes** — not documentation cost.

The §4 row 6 doubt is therefore **withdrawn**. Vol 02's opt_idx_158 row and Vol 08's wire-offset note, both marked *inferred* in Pass 40, have been restored to stated fact with the constructor evidence attached.

**The lesson, which is different from the previous four passes:** the earlier conclusion was not a bad search pattern but a **missing unit conversion**. `+632` and `this + 158` are the same field, and no amount of additional searching would have bridged them — only dividing by `4` would. When a global is claimed to have "no assignment", check the indexing width before concluding it is unreachable.

---

## 15. Pass 43 — the `CClientOption` table, verified field by field

Pass 42 established that `CClientOption` (`0x011B67F0`) is a flat array of `int32` slots initialised by a single static constructor, `0x00AE8E10`. That constructor turns out to be **completely branch-free** — `0` `if`, `0` `switch`, `0` comparison operators in `313` lines — so its assignments execute linearly and **the last write to a slot is that slot's final value**. That makes the entire `199`-row table in Vol 02 mechanically checkable, which is what this pass does.

### 15.1 Result

| field type | documented | constructor stores | agree | mismatch |
| :--- | :---: | :---: | :---: | :---: |
| `int32` slots | `199` | `199` (indices `0`..`206`) | **`199`** | `0` |
| `uint8` byte flags | `7` | `7` (`+680, +681, +692, +693, +740, +808, +809`) | **`7`** | `0` |
| `float32` scalars | `2` | `2` (`+796`, `+800`) | **`2`** | `0` |
| **total** | **`208`** | **`208`** | **`208`** | **`0`** |

The `208`-field total closes exactly: `199 + 7 + 2 = 208`, which is the documented size of the struct (`828` bytes, `208` fields). No documented field lacks a constructor store, and no constructor store lacks a documented field.

Every value in the table is confirmed by the code that sets it, not by inference. This is the strongest verification result in the suite: `199` independent comparisons, two-sided (no undocumented slots, no unbacked rows), all clean.

The constructor uses **three different store forms**, and a regex covering only one of them under-counts:

| Source form | Meaning | Fields reached |
| :--- | :--- | :--- |
| `*this = V` | slot `0` | `m_Client_pak_use` |
| `*(this + N) = V` | `int32` slot `N` (byte `4·N`) | `199` slots |
| `*((_BYTE *)this + B) = V` | byte flag at byte `B` | `7` flags |
| `*((float *)this + N) = V` | `float32` at byte `4·N` | `2` floats |

Successive tooling bugs each hid one form: matching only `*(this + N)` dropped slot `0` (the `*this` form, reported as `198` agree / `1` unverified); and matching only `_DWORD` stores dropped all `9` non-`int32` fields, so the first run appeared to account for `199` of `208` fields with no explanation. Both are the same class of error — **the regex encoded an assumption about how a store looks instead of enumerating the forms the compiler emits.**

### 15.2 The mutability claim was wrong, and it mattered

Vol 02 §2 stated that `207` of `208` fields are immutable after construction and that **only slot `96`** (`m_Onemanteam`) has runtime mutators. A sweep of every slot's global symbol for assignments outside the constructor finds **two**:

| Slot | Symbol | Writes | Effect |
| :---: | :--- | :--- | :--- |
| `96` | `dword_11B6970` | `2` (lines `833356`, `833360`) | `sub_AE80A0` sets `= 1` / `= 0` from `C2S 40001` GM command `11` — One-Man-Team toggle |
| **`112`** | **`dword_11B69B0`** | **`1` (line `394949`)** | **`0x00727290` sets `= 1` when the `LoadLogicTestMode` XML element parses to `1`** |

Two further corrections fell out of this:

1. **`sub_AE8040` does not exist in the TW build.** It has been cited as the "set" mutator for slot `96` since an early revision; it has **`0` call sites**. The actual setter is `sub_AE80A0`, which both sends `C2S 40001` and writes the global.
2. **The determinism conclusion was load-bearing and wrong.** Vol 02 asserted that "every packet handler branch gated on `dword_11B6xxx` / `byte_11B6xxx` is therefore completely deterministic". Slot `112` breaks that: it is read by **`sub_A1A8D0` (`0x00A1A8D0`), the P2P send function every P2P packet routes through**, and it selects between two different transmit paths:

```c
if ( ((*(_DWORD *)(state + 4740) & 0x2F) != 0) || dword_11B69B0 == 1 )
    sub_A4BDA0(a2);                    /* test-mode path */
else
{
    sub_C6F4C0((int)a2);
    v5 = sub_C6F920(a2);
    sub_AEEFE0((int)sub_808D30(), buf, v5, 1u);   /* normal path */
}
```

`m_LogicTestMode` is `0` by construction in a clean install, so the normal path is the default. But it is **not** guaranteed by construction the way the other `206` slots are, and it gates *transmission*, not a UI or physics branch. An emulator that hardens every option value from Vol 02 as a compile-time constant is correct for `206` slots and **wrong for this one**.

### 15.3 A tooling bug worth recording

The first mutator sweep returned **`0` mutable slots**, contradicting the documentation's `1`. The cause was the symbol-name formula:

```python
'11B%04X' % (0x011B67F0 + 4*n)      # -> '11B11B6970'   WRONG
'11B%04X' % ((0x011B67F0+4*n) & 0xFFFF)   # -> '11B6970'   right
```

`dword_11B6970` is the literal prefix `11B` followed by the **low 16 bits** of the address, not `11B` + the whole address. The wrong form matched nothing, so the sweep produced a confident zero — and a confident zero is exactly the kind of result that passes unnoticed. This is the sixth distinct tooling error across Passes 37–43, and like the others it made the tool under-report.

### 15.4 What this pass establishes

- **All `208` documented option fields are confirmed** by the constructor, two-sided — `199` `int32` + `7` `uint8` + `2` `float32`, no gaps in either direction.
- **`206` fields are genuinely immutable**; `2` are mutable, and the documentation named only one.
- **The mutation that matters is slot `112`** (`m_LogicTestMode`), because it changes the P2P transmit path in `0x00A1A8D0` rather than just a UI or physics branch.
- **The two `float32` fields now have a stated purpose**, not merely a value: `+796`/`+800` are the lower/upper clamp bounds applied to the position vector at `*(this + 368)` in `sub_A76DA0`. Both are read-only (`3` refs each, `0` writes).
- `sub_AE8040` should not be cited anywhere; it has `0` call sites.

### 15.5 Method note

This pass is the first in the suite where the verification was **total rather than sampled**: because the constructor is branch-free, its final value per slot is well-defined, and every documented row can be compared mechanically. The payoff was real — it found one genuine documentation defect (slot `112`) that `42` earlier passes of reading handlers individually had missed, precisely because that defect was **not** in a packet handler. A branch-free initialiser is a closed system; sweeping it exhaustively is cheap and leaves no room for a sampling gap.

Tally: **`9` fixed defects**, **`2` live doubts**.

---

## 16. Pass 44 — closing the Pass 43 claim, and the loopback semantics of slot `112`

### 16.1 The `206`-immutable claim is now actually verified

Pass 43 asserted that `206` of `208` `CClientOption` fields are immutable, but its mutation sweep only covered the `199` `int32` slots and the `2` `float32` scalars — **the `7` `uint8` byte flags were never checked.** That is a gap in my own verification, not in the spec, and it is closed here:

| Offset | Symbol | References | Runtime writes |
| :---: | :--- | :---: | :---: |
| `+680` | `byte_11B6A98` | `10` | **`0`** |
| `+681` | `byte_11B6A99` | `37` | **`0`** |
| `+692` | `byte_11B6AA4` | `12` | **`0`** |
| `+693` | `byte_11B6AA5` | `3` | **`0`** |
| `+740` | `byte_11B6AD4` | `34` | **`0`** |
| `+808` | `byte_11B6B18` | `44` | **`0`** |
| `+809` | `byte_11B6B19` | `2` | **`0`** |

All `7` are read exclusively through the `byte_` symbol, so there is no wider-load aliasing risk (a `word_`/`dword_` load over an adjacent flag would have hidden a shared write). `208` fields, `208` verified: `2` mutable, `206` immutable.

### 16.2 What the test-mode path actually does

Following `sub_A4BDA0` (`0x00A4BDA0`) — the branch taken when `m_LogicTestMode == 1` — through to its end:

- Body is **`15` lines**, containing **zero** network calls (`send`, `sendto`, `WSASend`, `socket`, `recv` all absent).
- It builds a `CPacketDecomposer` over the outgoing packet and calls **`sub_A4BE60` (`0x00A4BE60`)** — the **Host dispatcher** documented in Vol `03`, handling `72` opcodes.
- `sub_A4BE60` (re-counted this pass: **`72` `case` labels**, range `1000`..`20005`, `default:` present) contains **`0`** occurrences of `sendto`, `WSASend`, `sub_AEEFE0`, `sub_A1A8D0`.

So `m_LogicTestMode == 1` is a **fully local loopback**: every outgoing P2P packet is parsed as a received packet and dispatched into the sender's own Host handler, with no datagram leaving the process. This is now documented in **Vol `08` §3.2** (new section, placed before §4.0 so a reader sees the gate before the layouts) and in **Vol `02` §2**.

**Operational consequence:** a client in logic-test mode emits no P2P traffic at all. A validator or emulator must treat silence as *possibly a client-side mode* rather than automatically as a stall or desync. This is the only `CClientOption` field whose mutation changes whether bytes reach the wire.

### 16.3 Two independent-number cross-checks, both clean

These numbers had been carried forward by citation since early passes; this pass re-derived them directly.

| Claim | Documented at | Re-derived | Result |
| :--- | :--- | :--- | :--- |
| Host dispatcher handles `72` opcodes | Vol `03`, `08` §4.0 | `72` `case` labels in `sub_A4BE60` | **exact** |
| Replay state `2` (playback) set in exactly one place | Vol `09` §12.2 | `sub_A00C90` callers: `0`×`4`, `1`×`3`, **`2`×`1`** — the `2` is in `0x007EC390` | **exact** |

`sub_A00C90` is the one-line setter `*(this + 67) = a2`; `sub_A01000` is the matching getter. The documented three-state model (`0` off / `1` recording / `2` playback) is confirmed by the literal distribution across all nine call sites.

### 16.4 A dead end worth recording

Attempting to find who sets recorder state `2` by scanning for `*(? + 67) = V` across the whole listing returns **`23` distinct written values** (`0`, `0.0`, `4.0`, `-9.8f * v51 + *(this + 67)`, `"F13"`, `0x7FFFFFFF`, …). This is meaningless: `(this + 67)` is *four-byte* arithmetic on `int *this`, so it denotes byte `268` of whichever object is at hand, and dozens of unrelated structs have a field there. The `dword_11B5ED8[67] = V` form also matches **nothing**, because the real writer goes through the `sub_A00C90` helper. The correct approach was to enumerate the setter's call sites and read the arguments — the same method rule recorded in Pass `40`.

Tally unchanged: **`9` fixed defects**, **`2` live doubts** (this pass found no new defect; it closed a verification gap and documented a behavioural branch).

---

## 17. Pass 45 — the Observer volume, checked row by row instead of cited

The Observer section (Vol `08` §2) had carried a permanent caveat since Pass 27: *"this table's Function VA column is unreliable."* Pass 37 corrected the opcode absence claim and narrowed the doubt to the VA column — and there it sat for eight passes. This pass closes it and finds two real defects behind it.

### 17.1 The VA column is correct, `9` of `9`

Each cited VA was checked twice: is it a **genuine function entry** (does a `//----- (XXXXXXXX)` marker exist with that exact number), and does that function's body contain the **claimed opcode literal**?

| Opcode | Cited VA | Is an entry | Literal found in that body |
| :---: | :--- | :---: | :--- |
| `9000` | `0x00B0AEE0` | yes | `sub_C6E8E0(9000)` |
| `9001` | `0x00B0B290` | yes | `0x2329u` |
| `9002` | `0x00B0B0A0` | yes | `sub_C6E8E0(9002)` |
| `9004` | `0x00B0BD80` | yes | `sub_C6E8E0(9004)` |
| `9005` | `0x00B0B290` | yes | `0x232Du` |
| `9006` | `0x00B0B290` | yes | `0x232Eu` |
| `9007` | `0x00B0B290` | yes | `0x232Fu` |
| `9008` | `0x00B0B290` | yes | `== 9008` (`default:` arm) |
| `9009` | `0x00B0BE50` | yes | `sub_C6E8E0(9009)` |

**`9/9`. The caveat is withdrawn** — see §4 row 2, now fully resolved.

### 17.2 Defect 10 — `9006` and `9007` were given invented semantics

Both case bodies are a single statement:

```c
case 0x232Eu:  *(_DWORD *)(this + 16) = 1;  break;   /* 9006 */
case 0x232Fu:  *(_DWORD *)(this + 16) = 0;  break;   /* 9007 */
```

The spec called `9006` *"Stream Ready / Start Playback: marks viewer stream synchronized and begins playback clock"* and `9007` *"Stream Error / Unavailable: match stream not found or expired; aborts viewer connection"*. Neither is supportable. There is **no clock start, no buffer flush, no timer reset, no error path, no disconnect** — `9006` and `9007` set and clear **one dword at `+16`**. They are an enable/disable pair.

This matters operationally: a server that sends `9007` intending to report a failure will merely tell the viewer to stop playing, leaving the connection open and the state untouched. The two opcodes are not a state machine; they are a boolean.

### 17.3 Defect 11 — the playback-rate bands did not exist

Vol `08` §2.3 described three bands keyed on buffered seconds (`<2.0` s → `0.85×`, `2.0`–`12.0` s → `1.00×`, `>12.0` s → `1.10×`–`1.25×`). A literal census of `sub_B0B290` and of `sub_B35720` (the only function it calls to change speed) finds:

| Literal searched | `sub_B0B290` | `sub_B35720` |
| :--- | :---: | :---: |
| `2.0` / `12.0` / `0.85` / `1.1` / `1.25` | `0` | `0` |
| the token `float` | **`0`** | **`0`** |

There is no floating-point arithmetic anywhere in the controller. The real algorithm is pure integer milliseconds over six dwords (`+76` lastArrivalTick, `+80` lastRelTickMs, `+84` targetBufferMs, `+88` accumulatedLagMs, `+92` lagSampleCount, `+96` lastAdjustTick), with hardcoded constants **`100` ms** per-frame lag floor, **`1500` ms** recalibration period, **`20`** minimum samples, **`200`** percent-per-lag scale, **`90`** percent floor, **`2000`** ms ceiling. `sub_B35720` is **`6` lines** and takes no rate argument — the *target buffer size* is the entire control surface, and there is no multiplier to report.

### 17.4 A new hardcoded constant

`sub_B0AEE0` (`9000`, broadcaster register) ends with a fixed nested loop, previously undocumented anywhere:

```c
for ( i = 0; i < 12; ++i )
  for ( j = 0; j < 12; ++j )
    *(this + 12 * i + j + 25) = 720895;   /* 0x000AFFFF */
```

`720895` = `0x000AFFFF`, bytes `FF FF 0A 00` (BGRA `255,255,10,0`). It is the **only occurrence of that literal in the entire listing**. It fills a contiguous `144`-dword grid at `+100`..`+676`, indexed `[i][j]` with stride `12`. Geometry and value are certain; the consuming code was not located, so no semantic label is asserted. Recorded in Vol `08` §2.2.1.

### 17.5 `9009` sends conditionally

`sub_B0BE50` is **`11` lines** and its entire body is:

```c
if ( *(this + 1) != 0 ) return sub_C6E8E0(9009, 0, nullptr);
return this;
```

`this[1]` is the connected word set to `1` by the register (`sub_B0AEE0`) and subscribe (`sub_B0B0A0`) paths and cleared on teardown. **A broadcaster that never registered sends no `9009`**, so a server must not treat it as a mandatory terminator. This guard was previously undocumented.

### 17.6 Note on where these defects came from

Defects 10 and 11 are of a different character from defects 1–9. Defects 1–9 were all *numeric or structural* errors — a wrong offset, a wrong count, a wrong gate scope — and each was catchable by comparing a derived number against the binary. These two are **narrative** errors: plausible, well-written descriptions of behaviour that the code does not implement. They survived eight passes precisely because they read correctly. The lesson is that a section carrying a standing *"unreliable"* caveat invites readers to stop deriving from it, and the caveat then protects the errors underneath instead of exposing them. Removing the caveat required actually re-reading every row.

Tally: **`11` fixed defects**, **`1` live doubt** (`.rep` on-disk layout only).

---

## 18. Pass 46 — hunting the *class* of error Pass 45 found, not just its instance

Pass 45 found that two Observer descriptions were **narrative fabrications** — plausible prose the code does not implement. One instance is an accident; three would be a pattern. This pass went looking for the pattern, and found it.

### 18.1 The sweep

Every millisecond or second figure in the specification was extracted and checked against the function named beside it:

```
grep -nE '[0-9]{3,5}\s*ms|ms (timeout|window|interval|period|timer)' PROTOCOL_SPECIFICATION.md docs/protocol/*.md
```

That returned one live cluster: the NAT traversal state machine in Vol `08` §1. All five state functions were then read and their numeric literals enumerated.

### 18.2 All four windows were fabricated

| State | Function | Stated | Present in code? |
| :---: | :--- | :--- | :--- |
| 1 | `sub_AEC030` (`130` lines) | `8000` ms timeout, `300` ms interval | **no** — neither literal |
| 2/3 | `sub_AEC6B0` (`250` lines) | `8000` ms timeout, `300` ms interval | **no** — neither literal |
| 4 | `sub_AED470` (`133` lines) | `1500` ms window | **no** — actual values are `0x1F4` = `500` and `0x514` = `1300` |
| 6 | `sub_AEDD10` (`25` lines) | `5000` ms connect step | **no time constant at all**, and not a connect step |

The `8000`/`300` pair is claimed **twice**, for two different functions, and neither contains either number. `sub_AEC030`'s entire set of hex literals above `0x20` is `{0xFFFFFFFF}`.

### 18.3 The actual mechanism — and why the numbers were invented

Every state function reads the same three dwords off the **network-layer singleton returned by `sub_808D30()`**:

```c
if ( GetTickCount() - *(_DWORD *)(this + 544) <= *(_DWORD *)(this + 536) )   /* still within budget */
if ( GetTickCount() - *(_DWORD *)(this + 288) >  *(_DWORD *)(this + 540) )   /* poll interval elapsed */
```

`this` is `v1` from `sub_AEBF00` (`v1 = (int *)sub_808D30()`), so `this + 536` is `v1[134]` and so on. Tracing the writes:

| Field | Role | Written by |
| :--- | :--- | :--- |
| `v1[134]` (`+536`) | timeout budget | **`0x00AFE610` sets it to `0`** (line `843183`), with `v1[133]` and `v1[135]`, on connection reset |
| `v1[135]` (`+540`) | poll interval | same site, line `843185` |
| `v1[136]` (`+544`) | start timestamp | the state machine itself (`= GetTickCount()`) |

**The timeouts are runtime-configured.** They are zeroed on teardown and populated elsewhere, so there is no compiled constant to read — which is very likely why someone wrote plausible round numbers instead. That is the mechanism by which this class of defect gets created: when a value genuinely is not in the code, inventing a nice-looking one feels like filling a gap rather than fabricating.

### 18.4 Defect 12 also fixed a behavioural error

`sub_AEDD10` was described as *"State 6: Connect `FSP2PNet*Client` directly to `(hostIp, hostPort)`"*. The function is `25` lines and does not connect anything:

```c
if ( GetTickCount() - *(_DWORD *)(this + 544) <= *(_DWORD *)(this + 536) )
{
    if ( *(_DWORD *)(a2 + 12) != 0 ) { /* transport alive? vtable+4 then vtable+20 */
        *(_DWORD *)(this + 284) = 0;  sub_AEFE90((_DWORD *)this, 0);  }
}
else { *(_DWORD *)(this + 284) = 0;  sub_AEFE90((_DWORD *)this, -1);  *(_WORD *)(this + 404) = 0; }
```

It is a **watchdog**: within budget it checks liveness and reports success; past budget it calls `sub_AEFE90(this, -1)` (failure) and clears the `u16` at `+404`. The connect described in the diagram happens on the `S2C 32114` path.

### 18.5 The same trap, three times

`+536` is not unique to this object. This pass hit the name-collision trap **three separate times** before resolving it:

1. A broad `+536` sweep returned `64` hits, almost all unrelated (button handles `"button_cancel"`, texture names `"s_vartexture_stat_pass_10"`).
2. The most promising hit, `0x00A014E0`, turned out to be a **`CReplayDataHandle`** method storing `float 1.1f` at its `+536` — a completely different object with a completely different field type.
3. Only scoping the search to the `sub_808D30()` singleton (`v107[134]` inside `0x00AFE610`) produced the real writer.

This is the same class of error as the Pass-42 `+632` unit bug and the Pass-44 `*(? + 67)` trap: **a byte offset is not an identity.** Any sweep for a struct field must first establish which object is being indexed and how wide the index unit is. Three confirmed instances now make it worth stating as a standing rule: *before searching for a field, name the object and the index type; if the search returns more than a handful of hits, the scoping is wrong.*

### 18.6 Status

Tally: **`12` fixed defects**, **`1` live doubt** (`.rep` on-disk layout only). The single remaining doubt is genuinely irreducible without a sample file; everything else in the suite is now either verified against the binary or explicitly labelled with its evidence strength.

---

## 19. Pass 47 — the shipped Lua as an independent witness

Every previous pass compared the spec against `FreeStyleU_DEVM.exe.c`. This one used a second, independent artifact: **`work_dreamAI/Script/system_const.lua`** (`2,785` lines, CP949), which ships with the client and duplicates the court constants. Two artifacts that must agree is a stronger test than one that must be read correctly.

### 19.1 The quoted block is correct, `20` of `20`

Vol `08` §3.1 quotes a `lua` block of court constants and asserts the C++ constants mirror it. Every value was compared against the real file: **`20` match, `0` mismatch, `0` absent.** The block is a faithful copy.

### 19.2 `STATE_*` coverage in Vol 02 is complete, `42` of `42`

`system_const.lua` defines `42` uppercase `STATE_*` constants; Vol `02` documents all `42` with identical values — no omissions, no extras, no value disagreements.

### 19.3 A real ambiguity fixed: two namespaces share the `STATE_` prefix

The Lua file defines **two independent** state enumerations that both use the `STATE_` prefix and **overlap in integer value**:

| Value | Uppercase namespace (wire) | CamelCase namespace (Lua-only) |
| :---: | :--- | :--- |
| `0` | `STATE_NONE` | `STATE_Start` |
| `5` | `STATE_TURN` | `STATE_Shoot` |
| `10` | `STATE_PASSOUT2` | `STATE_Block` |
| `11` | `STATE_SHOOT` | `STATE_StealIn` |

Vol `02` previously printed both blocks back-to-back with no boundary marker. A reader could reasonably serialise `STATE_Block` (`10`, AI behaviour) into a P2P `1001` `charState` field and be wrong — the wire expects uppercase `STATE_PASSOUT2` (`10`). A separator paragraph now states that the camelCase block is AI-internal and must never be serialised. `INPUT_SIGNAL = 41` is also annotated as a signal parked inside the block rather than a state.

### 19.4 Undocumented geometry: the court is three nested zones

The spec quoted only `X_ForeBound` / `X_BackBound` / `Z_LeftBound` / `Z_RightBound`. The Lua defines **twelve** zone bounds (`lines 2774`–`2785`), now documented in Vol `08` §3.1:

| Zone | `MinX` | `MaxX` | `MinZ` | `MaxZ` |
| :--- | :---: | :---: | :---: | :---: |
| `GZ` | `9.5` | `11` | `-2` | `2` |
| `MZ` | `6` | `11` | `-4` | `4` |
| `TZ` | `4` | `11` | `-6.5` | `6.5` |

`TZMinZ` / `TZMaxZ` being exactly `-6.5` / `6.5` **confirms** `Z_LeftBound` / `Z_RightBound` are genuine lateral court bounds.

### 19.5 A false lead I pursued and then refuted

`6.5` appears `22` times in the C++ as an *assignment* and only `5` times as a comparison, and `CLogicLayer_Game::sub_A32A90` (`500` lines) sets `v36 = ±6.5` inside an arm-action `switch` next to heights `0.21f` / `4.13f`. I initially concluded that `Z_LeftBound`/`Z_RightBound` were **action offsets misdocumented as court bounds** — a defect.

That was wrong. The Lua names them `TZMinZ` / `TZMaxZ` inside an explicit `-- 게임 플레이 영역(코트 위치좌표)` ("game-play area, court position coordinates") block. **Both readings are locally true**: the same numeric value legitimately serves as a court bound *and* as an arm-reach offset. Numeric identity is not semantic identity — the mirror of the byte-offset trap in §18.5.

This is recorded because it is the one place this pass nearly produced a false defect report, and the check that saved it (consulting the second artifact) is the pass's whole method.

### 19.6 `float16` round-trip re-derived — and the spec was right

All quoted constants were encoded and decoded with the real `[1s|4e(bias 7)|11m]` layout:

- **`12 of 16` exactly representable**, including `12.0`, `11.0`, `-6.5`, `6.5`, `3.0`, `2.0`, `2.5`, `9.5`, `6.0`, `4.0`.
- Four are not: `1.7` (`0x3D99`, err `0.000293`), `2.425` (`0x41B3`, err `0.000195`), `7.2` (`0x4E66`, err `0.000781`), `-9.8` (`0xD1CC`, err `0.003125`).
- The spec's claim that **`-9.8 → 0xD1CC = -9.796875` is confirmed correct.**

Getting there took **three attempts**, and the first two produced a false defect ("the spec says `0xD1CC`, but it should be `0xD1CC`… computed as `0xD0E6`"). The cause is a trap worth recording: the `[1s|4e|11m]` layout has **eleven** mantissa bits, but the far more familiar IEEE `binary16` layout has **ten**. An encoder written from memory as `(u >> 13) & 0x3FF` yields `0xD0E6` for `-9.8` (decoding to `-8.898438`, a `0.9 m/s²` error) and `0x5200` for `12.0` (decoding to `10.0`). **A one-line sanity gate catches it instantly: if `12.0`, `-6.5` and `3.0` do not round-trip exactly, the mantissa width is wrong.** That gate is now the last check in the tool.

### 19.7 New tool

`docs/protocol/tools/lua-const-verify.py` — checks all three properties above and exits non-zero on any disagreement. It reads the Lua as **CP949** (UTF-8 raises or produces mojibake on the Korean comments) and keeps the two `STATE_` namespaces distinct.

Tally: **`12` fixed defects**, **`1` live doubt** (`.rep` on-disk layout only). This pass found no new defect in the specification; it closed two documentation gaps (namespace ambiguity, zone geometry) and confirmed one previously-unverified numeric claim.

---

## 20. Pass 48 — reverting a defect I reported wrongly

This pass exists to undo a mistake from Pass 46. It is recorded in full because the mistake was the same *kind* as the ones the audit is meant to catch, and because leaving it in place would have been worse than having made it.

### 20.1 What Pass 46 claimed

§18 of this file states, as defect 12, that the four NAT traversal millisecond values (`8000`/`300`, `1500`, `5000`) were **fabricated**, that none of the six literals exists in the binary, and that the timeouts are "runtime-configured, not compiled in".

### 20.2 What is actually true

Every one of those literals is present, and every value in the original diagram was correct:

| Setup function | `this[536]` (timeout) | `this[540]` (poll) | Diagram label |
| :--- | :---: | :---: | :--- |
| `0x00AEE230` (line `835835`) | `8000` | `300` | state 1 |
| `0x00AEE7D0` (line `835940`) | `8000` | `300` | states 2/3 |
| `0x00AEE8E0` (line `835976`) | `1500` | `0` | state 4 |
| `0x00AEEA20` (line `836032`) | `8000` | `0` | transition |
| `0x00AEEB40` (line `836052`) | `5000` | `0` | state 6 |
| `0x00AEECC0` (line `836111`) | `8000` | `700` | relay path |
| `0x00AEDDB0` (line `835803`) | `5000` | `0` | states 7/8 relay |

Each site writes the pair immediately after `this[288] = GetTickCount() - this[540]`, which is what made them findable: the reset pattern `this[288] = GetTickCount() - this[540]` appears at all seven sites and nowhere else in the relevant range.

### 20.3 How the error happened

Pass 46 searched the **consumer** functions — `sub_AEC030`, `sub_AEC6B0`, `sub_AED470`, `sub_AEDD10` — for the literals, found none, and concluded they did not exist. That is correct **for those functions**: they read `this[536]`/`this[540]` instead of embedding constants. The numbers are written by **setup** functions at state entry.

So the design genuinely separates the two, and a per-function literal search is genuinely blind to the split. But the inference "not in the consumer ⇒ not in the binary ⇒ fabricated" does not follow, and Pass 46 asserted it without enumerating the writers. **The correct move — which this pass performed in one search — was to find all non-zero writes to `+536`/`+540` across the listing.** That search returns `98` hits, of which `7` are the NAT setup sites.

This is precisely the failure mode §18.5 warned about one level down. §18.5 says: *before searching for a field, name the object and the index type.* The analogous rule, which Pass 46 violated, is: **before declaring a value absent, search the writers as well as the readers.** A consumer/setter split is as effective at hiding a constant as a unit error is at hiding an assignment — and Pass 42's `×4` bug was exactly this too, an assignment that existed but was looked for in the wrong form.

### 20.4 What Pass 46 got right, and what survives

Only the "fabricated" conclusion is withdrawn. The rest of Pass 46 stands and is retained in the specification:

- The consumer functions really do read `this[536]`/`this[540]`, and the timeouts really are **per-state**, chosen at entry. That is a genuine design fact, and it is why the values are not visible at the call site.
- Several states use `this[540] = 0`, meaning **event-driven rather than polled**, with the budget acting as a pure deadline. This distinction was absent from the original document and is worth keeping.
- `sub_AEDD10` is a **watchdog**, not the connect action. Correct, and independent of the timeout question.
- `sub_AED470`'s `>= 0x1F4` (`500`) and `<= 0x514` (`1300`) are real in-function literals governing its own per-peer loop.
- The `float16` work, the `9006`/`9007` semantics, and the playback-rate algorithm are all untouched.

### 20.5 Consequence for the record

The defect tally goes **down**, not up:

| | Pass 47 | Pass 48 |
| :--- | :---: | :---: |
| Confirmed defects (fixed) | `12` | **`10`** |
| Withdrawn as false positives | `1` (§4 row 6) | **`3`** (§4 row 6, §2 row 12, and the `32118` doubt) |
| Live doubts | `1` | `1` |

Defect 12 is struck from §2 and the Vol `08` §1 text is rewritten with a block that supersedes Pass 46's. The audit trail is deliberately left showing both the wrong claim and its retraction, because an inventory that only records its successes is not an audit.

### 20.6 Note on the pattern across Passes 42–48

Four of the eight most recent tooling errors — the `+632` unit bug, the `*(? + 67)` sweep, the `+536` object scoping, and now the consumer/setter split — are all instances of one root cause: **assuming where a value must be written instead of enumerating the writes.** Each was found only by searching the writer side. This is now stated as the operational rule for the remaining work: *to verify a field, find its writers; to verify a value, find the function that sets it; never infer absence from a failed search of the readers.*

Tally: **`10` confirmed fixed defects**, **`1` live doubt** (`.rep` on-disk layout only).

---

## 21. Pass 49 — the `SKILL_*` block is a four-channel bitmask, not a list

The `196` undocumented constants found in Pass 47 include `22` `SKILL_*` names. Pass 47 noted that Volume 02 records them; this pass established what they *are*, which changes how a re-implementation must treat them.

### 21.1 They are powers of two — a bitmask, not an enumeration

All `22` values are exact powers of two (`1, 2, 4, … 134217728 = 2^27`), verified mechanically. The client tests them with bitwise AND, not equality:

```c
if ( (a2 & 0x8000000) != 0 )    /* SKILL_HOOKUP, 2^27 */
```

`0x8000000` appears in **`25`** places in the listing, `0x4000000` in **`23`**, `0x2000000` in **`26`**. Volume 02 had listed the values without stating that they are mask bits, so a reader could reasonably validate a field against the `22` values as if it were an enum. It is not: **any combination of bits is legal.**

This is in direct contrast to `BALLSTATE_*` (`0`–`4`, mutually exclusive), which really is an enumeration — both blocks sit in the same section, which is exactly where the confusion would arise.

### 21.2 The decoder is four channels wide, and the widths differ

`sub_5B9560` (`0x005B9560`, `258` lines) takes `(out, mask, channel)` and does a straight `bit i -> out[i] = 1` expansion. The `channel` argument selects a **different bit width**:

| Channel | Bits decoded | Width |
| :---: | :--- | :---: |
| `0` | `0` – `31` (bit 31 via `if ( a2 < 0 )`) | `32` |
| `1` | `0` – `30` + sign test | `31`+ |
| `2` | `0` – `19` | **`20`** |
| `3` | `0` – `31` + sign test | `32` |
| `4` | `0` – `30` + sign test | `31`+ |

Two consequences a naive reader would miss:

1. **Channel 2 is 20 bits.** Bits `20`–`31` of the mask can never arrive through it. "Bit N is set" is only meaningful once the channel is known.
2. **Bit 31 is tested as `a2 < 0`,** so a mask with bit 31 set arrives as a **negative `int32`**. Code that treats the mask as unsigned will see it as a huge positive; code that treats a `uint32` as signed will see bit-31-only as "no bits set". Either mistake silently drops the highest skill flag.

### 21.3 The bits go into two 32-bit words, and the Lua names only 22 of them

The destination reveals the real shape:

| Channels | Destination |
| :--- | :--- |
| `0`, `1`, `2` | `obj + 808` |
| `3`, `4` | `obj + 744` |

So the applicant's skill set is **two 32-bit words**, `+744` and `+808`, each a mask. Callers always invoke a group together (`0x0064CA30`, `0x009515D0`, `0x009822F0`, `0x00B0D6D0`, `0x00A8BEE0`), and `0x0098C5F0` passes a literal `1` with channels `1`/`3`/`4`, confirming those paths set a single bit at a time rather than a whole mask.

Critically, **the client decodes bits the Lua never names.** Bits `12`, `20`, `21`, `22`, `23`, `26` have no `SKILL_*` constant, and bits `28`, `29`, `30`, `31` appear only in the decode chain — yet all of them are live outputs. `0x4000000` (bit 26) is tested in `23` places, always adjacent to the bit-27 test. **Treat every decoded bit as a possible server-set flag**; absence from the Lua list means only that no Lua code names it.

### 21.4 What this pass did not establish

The semantic meaning of the unnamed bits is unknown. The Korean comments on the `22` named ones describe precise gameplay actions (shot fake, fadeaway, hook shot, tip-in, alley-oop…), but nothing in the binary or the Lua labels bits `12`, `20`–`23`, `26`, or `28`–`31`. They are documented as **live but unnamed**, which is the honest state.

Tally: **`10` fixed defects**, **`1` live doubt** (`.rep` on-disk layout). No defect found; this pass reclassified a data table as a protocol structure and corrected the width and channel count.

---

## 22. Pass 50 — `S2C 6030` was missing entirely

Pass 49 documented the `SKILL_*` bitmask and its four-channel decoder but stopped at the client-side arrays (`+744`, `+808`). This pass asked the obvious next question — *where do those masks come from on the wire?* — and found an opcode the specification never contained.

### 22.1 The finding

`S2C 6030` (`0x178E`) is a real frame handled by `sub_64CA30` (`0x0064CA30`, `144` lines), dispatched from `CInterfaceLayer_ClubLobby@0x00642EC0`, `case 0x178Eu:`. Its log tag is `"CInterfaceLayer_ClubLobby::Process_LoadGame"` (assertion `3210`). It was **absent from the specification in every previous pass** — a plain documentation gap, not a mis-statement.

It carries five 32-bit skill masks per member, which is precisely what feeds the decoder documented in Pass 49.

### 22.2 Why a composer search missed it

`sub_64CA30` contains **no `sub_C6E600` / `sub_C6F4C0` call and no reference to `+744`/`+808`** — a search for those offsets near a `CPacketComposer` writer returns `0` hits. The frame is not composed; it is parsed by reading `*(_DWORD *)Src` and advancing a raw pointer. The masks reach `+744`/`+808` only *after* passing through `sub_5B9560`. So both of the obvious searches fail, and the only way in was to trace the decoder's **callers** upward.

That is the Pass 48 rule applied in the opposite direction: Pass 48 said *find the writers to verify a value*; here the useful move was *find the readers, then walk up to the frame that feeds them*.

### 22.3 Layout, derived twice

Frame header is `22` bytes: `__int128` (`16`) + `uint16` (`2`) + `int32 memberCount` (`4`). Each member record is **`113` bytes**:

| Record offset | Size | Field |
| :---: | :---: | :--- |
| `+0x00` | `15` | `memberId` (`char[15]`) |
| `+0x0F` | `1` | `flagA` → `obj+712` |
| `+0x10` | `1` | `flagB` → `obj+713` |
| `+0x11` | `4` | `stat179` → `v18[179]` |
| `+0x15` | `4` | `stat5` → `v18[5]` |
| `+0x19` | `4` | `stat4` → `v18[4]` |
| `+0x1D` | `4` | `stat8` → `v18[8]` |
| `+0x21` | `4` | **skipped, never stored** |
| `+0x25` | `56` | `memberStats[14]` |
| `+0x5D` | `20` | five skill masks |
| **`+0x71`** | | **`113` total** |

This layout was derived **twice and the first derivation was wrong** (Pass 50 reported `96`, then `101`, both from mis-adding the advance sequence). The correct value came from summing the parts explicitly: `15 + 1 + 1 + 16 + 4 + 56 + 20 = 113`. A raw "sum every `Src +=` in the loop body" script undercounts to `65`-ish because the `j`-loop body appears once in the source but executes `14` times — **a static scan cannot measure a loop; multiply by the trip count.**

### 22.4 The wire order is not the destination order

| Wire offset | Decoder channel | Destination |
| :---: | :---: | :--- |
| `+0x5D` (`v14`) | `3` | `obj + 744` |
| `+0x61` (`v16`) | `4` | `obj + 744` |
| `+0x65` (`v15`) | `0` | `obj + 808` |
| `+0x69` (`v13`) | `1` | `obj + 808` |
| `+0x6D` (`v17`) | `2` | `obj + 808` |

The two dwords destined for `+744` arrive **first**; the three destined for `+808` arrive **last**. An implementation that assumes wire order matches destination order swaps the two masks silently. `skillMaskE` (`+0x6D`) uses channel `2`, which is only `20` bits wide, so bits `20`–`31` of that dword are discarded by the client.

### 22.5 A parse hazard worth flagging

The decode is gated on a member lookup:

```c
memcpy(Str1, Src, 0xF); Src += 15;
v18 = sub_5A8980(v4, (char *)Str1);
if ( v18 != nullptr ) { /* ...decode the remaining 98 bytes... */ }
```

If the 15-byte id does not resolve, **the remaining `98` bytes of that record are not consumed at all**, and every subsequent record is misaligned. Sending an unknown id therefore does not drop one member — it corrupts the parse of all members after it. A sender must only emit ids the client already knows; a receiver must bound `memberCount × 113 + 22` against the payload length, since `memberCount` is attacker-controlled and the `memcpy` has no visible bound.

### 22.6 Status

New section added to Vol `06` (§`S2C 6030`), placed before `S2C 6302` to keep opcode order. Volume `02` §2 cross-references it as the wire source of the mask arrays.

Tally: **`10` fixed defects**, **`1` live doubt** (`.rep` on-disk layout). This pass adds an opcode rather than correcting one — the inventory's defect count is unchanged, but the specification's opcode coverage grew by one real S2C frame.

---

## 23. Pass 51 — exhaustive two-way dispatch reconciliation

Pass 50 found `S2C 6030` completely absent. One missing opcode raises the question the standing request has been asking since Pass 37: **how many more are missing?** This pass answers it by reconciling the binary's dispatchers against the documentation in both directions.

### 23.1 Method

Rather than searching for opcode literals (which the Pass 37–38 work already proved unreliable — `421` of `939` opcodes appear only in decimal), this pass enumerated the **`switch` statements themselves** in every known dispatcher function and resolved each `case` label back to its real opcode.

The arithmetic-biased dispatchers need care. `0x00A25300` contains **three** switches and two biases:

| Segment | Bias | Cases | Real opcodes |
| :--- | :---: | :---: | :--- |
| A | `v32 -= 6501;` | `29` | `6501 + case` |
| B | **none** | `4` | `case` used as-is (`6500`, `1305`, `5011`, `5013`) |
| C | `v32 -= 1001;` | `47` | `1001 + case` |
| — | `if ( v32 == 20005/20006 )` ladder before A | `2` | as-is |
| — | `else if ( v32 == 1300 )` between B and C | `1` | as-is |

**My first three attempts at this all produced wrong answers** — `82`, then `82` again, then a union of `183` containing `29` spurious values in `0..207`. Each failure had the same cause: the bias segment boundaries were computed from a `k > b6501` predicate that selected the *same* switch header, so segment A was scanned as nearly empty and its `case` values leaked through unbucketed. The fix was to locate all three `switch` headers first (`[148, 246, 274]`) and slice between them, rather than to search for the bias lines independently.

### 23.2 Result — `168` dispatched, `0` undocumented

| Dispatcher | Function | Opcodes | Documented |
| :--- | :--- | :---: | :---: |
| Host | `0x00A4BE60` | `72` | `72` |
| Game | `0x00A25300` | `83` | `83` |
| PlayGround | `0x00979E30` | `63` | `63` |
| Practice | `0x00989D30` | `58` | `58` |
| Club Lobby | `0x00642EC0` | `58` | `58` |
| Observer | `0x00B0B290` | `4` | `4` |
| **union** | — | **`168`** | **`168`** |

**`0` opcodes that the client dispatches are absent from the specification.** §24 extends the census to all `108` `CInterfaceLayer` `ProcessTCPPacket` dispatchers and confirms it: the `217` values with no spec section are all inside an empty `return result;` handler — a forward-compatibility swallow range, not missing documentation. Every count also reproduces the documented figure exactly — including the previously-recorded `72`/`83`/`63`/`58`, which were arrived at independently in earlier passes. With Pass 50's `S2C 6030` now in place, the coverage gap that motivated this pass is closed.

### 23.3 What this does and does not prove

**Proves:** every opcode the client can *receive and dispatch* is documented. There is no second `S2C 6030`.

**Does not prove:** the converse. The documentation contains `1,079` numeric opcode rows against `168` dispatched ones, because the bulk of the specification describes **`C2S` frames the client *sends*** and `P2P` frames relayed between peers, neither of which appears as a `case` in a receive dispatcher. So `168 ⊂ 1,079` is the expected shape, and a large document-to-binary surplus is normal rather than suspicious.

The remaining asymmetry worth noting: `S2C 6030` was found not by this reconciliation but by tracing a decoder's callers. That means the `168` figure bounds only those frames that reach a `switch` — a handler reached through a **vtable slot** or a **function-pointer table** would not appear, and Pass 27 already recorded that the Practice handlers (most of `5,782` functions, `0x00990FD0`) are reached via `PyClassInformer`-prefixed virtuals rather than a literal switch. That is the one route this census cannot see, and it is stated here as a known limit rather than a clean bill of health.

### 23.4 Two process failures recorded

1. **Four wrong answers before the right one.** Every failure came from the same shortcut — deriving segment boundaries by searching for the bias expressions instead of enumerating the `switch` headers. This is the same family as Passes 42/44/46/48: *assuming the shape of a structure instead of enumerating it.*
2. **A false defect was nearly filed.** Intermediate output claimed `13` Game opcodes (`6613`, `6620`, `6621`, `6622`, `6627`, `6628`, `6632`, `6633`, `6660`, `6702`–`6705`) were "documented as Game but actually Host". They are indeed Host-only — but the document never claimed them as Game. Volume `08` §4.0's formula `47 + 29 + 4 + 1300 + 20005 + 20006 = 83` was correct throughout, and my `82` was the error. **Checked before reporting, which is why it is a §23 note and not a defect row.**

Tally: **`10` fixed defects**, **`1` live doubt** (`.rep` on-disk layout). No defect found; this pass establishes coverage completeness for the dispatch-visible surface.

---

## 24. Pass 52–53 — the vtable census, and a `217`-opcode false alarm that corrected itself

Pass 51 closed with the caveat that a handler reached through a vtable slot would be invisible to its census. This entry records walking into that blind spot, finding a large apparent gap, and then **disproving it**. The final result is that Pass 51's claim stands.

### 24.1 The census, done properly

`docs/protocol/01` §6 already contains the authoritative map: **`108` `CInterfaceLayer` singletons**, each with a `vtable + 172` (`slot 43`) `ProcessTCPPacket(uint16 usPacketNum, char *pBuffer, uint16 usLen)` VA. That table is the correct denominator — not the six dispatchers, and not the `25` mentioned loosely in §2.

All `108` bodies resolve in the binary. Union of their `case` labels, with the opcode decoded from **both** label forms (`case 0x181Cu:` hex-suffixed, and bare decimal) plus `if`-ladder equality tests:

| Measure | Value |
| :--- | :---: |
| `CInterfaceLayer` layers in `docs/protocol/01` §6 table | `108` |
| Layers whose `ProcessTCPPacket` body resolves in the exe | **`108`** |
| Layers containing a `switch` | `30` |
| Distinct case values across all `108` | `644` |
| Values with **no** spec section (table-row ∪ heading) | **`217`** |
| Range of those values | `6177` … `6725` |

Three independent parses (3-function slice `216`; full `108`-layer `217`; `108`-layer plus `if`-ladders `217`) converge, and the only disagreement is `6299`, which appears in one function and not the others. The arithmetic is sound.

### 24.2 Why the `217` are NOT a gap

The census was then audited case by case, and the result inverted:

- In `CInterfaceLayer_MySpecialTeam` (`0x00771450`) the labels `0x1821u … 0x1913u` — `235` consecutive values, `6177`–`6419` — **fall through to a single handler whose entire body is `return result;`.**
- `CInterfaceLayer_SpecialTeamList` (`0x00867CB0`): largest run `153` labels, `6173`–`6330`, same empty handler.
- `CInterfaceLayer_ClubManage` (`0x0065AD90`): run of `83` labels, `6430`–`6514`, same empty handler.

Every one of the `217` undocumented values lies inside one of those runs. They are not `217` frames with undocumented payloads — they are `217` numbers the client **deliberately swallows**. The base router agrees: `sub_5EB290` (called first by every `ProcessTCPPacket`) contains no case for `0x1821` and ends in `default: break;`. Two dispatch layers, no payload read, no state change.

So the correct reading of `6177`–`6725` on these particular layers is *"received, decoded as a frame header, and discarded"* — a **forward-compatibility tolerance range**, not missing documentation. A spec section per value would document nothing: there is no field to describe and no length to declare.

### 24.3 The near-miss, recorded in full

The intermediate conclusion in this pass was *"`216` S2C opcodes have no specification section — the largest gap found in 52 passes."* It was written to this file and committed before being disproved. What caught it was insisting on reading the **handler body** rather than trusting the **label count**, which is the same discipline that produced defects 10–12 and the withdrawn defect 12 of Pass 48. **A count of `case` labels is a count of numbers, not of behaviours.** Four separate numbers were claimed and discarded on the way (`377`, `4`, `216`, `217`) before the semantics were checked.

### 24.4 Standing correction to Pass 51

Pass 51's `168 / 168` is correct, and after this census it is also **complete for the `ProcessTCPPacket` layer**, because the `108`-layer union adds no new documented opcodes — it only adds the empty-handler run. The residual `25 layer dispatchers` figure in `PROTOCOL_SPECIFICATION.md` §2 is loose: the authoritative count in `docs/protocol/01` §6 is `108`, of which `30` carry a `switch`. **Corrected in §25 below.**

### 24.5 What remains genuinely unverified

- `CInterfaceLayer::Command` (`vtable + 160`, slot 40) is a **separate** binary bytecode bus with `798` distinct `(LayerID, cmdId)` switch targets and is *not* a TCP dispatcher. It was not audited here and is out of scope for opcode coverage.
- The `Command` layers and `ProcessTCPPacket` layers share layer IDs; assuming one implies the other would be an error.

**No defect, no coverage gap.** The tally is unchanged.

---

## 25. Pass 53 — the `25`-dispatcher figure in the summary table does not reproduce

`PROTOCOL_SPECIFICATION.md` §2 stated `25` layer `ProcessTCPPacket` dispatchers, while `docs/protocol/01` §6 documents **`108`** `CInterfaceLayer` singletons each with a resolved `ProcessTCPPacket` VA. Both numbers appeared in the same specification, so one of them is wrong.

Measured against the binary, over all `108` bodies:

| Classification | Count |
| :--- | :---: |
| Total `CInterfaceLayer` layers in `docs/protocol/01` §6 | `108` |
| `ProcessTCPPacket` bodies that resolve in the exe | `108` (no gaps) |
| Layers containing a real `switch` on the opcode | **`30`** |
| Layers with an `if`-ladder but no `switch` | `1` |
| Layers that forward to the base with no local dispatch (stub) | `77` |
| Layers with more than five `case` labels | `26` |

`25` reproduces under no natural threshold: it is neither the stub count, nor the `if`-ladder-plus-switch count, nor the `>5`-case count. It is simply stale, most likely a count taken before the `docs/protocol/01` §6 map was completed.

**Corrected in `PROTOCOL_SPECIFICATION.md` §2 to `30` of `108`**, with a pointer to the authoritative map. This is a summary-table arithmetic slip, not a protocol error: no opcode, offset, or payload size changes, and no downstream statement depended on `25`.

Recorded here rather than as a defect row because nothing a reader would act on differs — the per-layer table in `docs/protocol/01` §6 was right all along and is the document anyone routing a packet would open.

Tally remains **`10` fixed defects**, **`1` live doubt**.

---

## 26. Pass 54 — `DIST_*` closed, `& 0x2F` decoded, and one genuine three-state gate

### 26.1 `DIST_*` (`28`, not `16`) — enumerated scalars, not masks

The outstanding question was whether `DIST_*` were an enum or a bitmask. Neither: they are **`28` floating-point distance constants in world units**, and the earlier tally of `16` was a prefix-match undercount.

| Evidence | Result |
| :--- | :--- |
| Definitions in `system_const.lua` | **`28`** |
| Value range | `0.02` … `7.5` — all positive non-integers |
| Any power-of-two value | **none** |
| Bitwise operator applied anywhere in Lua | **`0` hits** |
| Constants referenced by at least one script | `28 / 28` |
| Reproduced as float literals in the executable | `28 / 28` (e.g. `7.2` ×`3`, `2.425` ×`4`) |
| Already named in the specification | `28 / 28` |

`DIST_3Point = 7.2` and `DIST_LayUp = 2.425` match the court geometry recorded in §1 (3-point `7.2`, layup `2.425`), which confirms the unit is metres and that these are engine-consumed thresholds rather than dead defines. **No gap, no defect.** The `16` figure in §1 is corrected to `28`.

### 26.2 `& 0x2F` — previously unexplained, now decoded

`sub_A1A8D0` gates every P2P transmission on `(*(state + 4740) & 0x2F) != 0 || dword_11B69B0 == 1`. The spec quoted that expression but never said what `0x2F` meant. Enumerating every store to `+4740` and intersecting with the mask resolves it:

`0x2F` = `0b00101111` — bits `0`, `1`, `2`, `3`, `5`. Of those, only bits `0`–`2` are ever written, and each has an identified origin:

| Stored value | Bits inside `0x2F` | Writing function | Meaning |
| :--- | :---: | :--- | :--- |
| `1048577` (`0x100001`) | `0x01` (bit `0`) | single-play setup (`0x006FE7A0`) | general single-play mode |
| `2` | `0x02` (bit `1`) | `CInterfaceLayer_Lobby::Singleplay_Mission` (`0x006FE4B0`) | single-play mission |
| `1028` (`0x404`) | `0x04` (bit `2`) | `CInterfaceLayer_Lobby::Singleplay_VsCom` (`0x006FE1C0`) | single-play vs COM |

Bits `3` and `5` of the mask are **never set by any writer in this build**; they are defensive width, not live flags.

**The informative part is what the mask excludes.** `64` (`0x40`, written by three sites) and `128` (`0x80`, the Practice/Tutorial flag already documented in §1's struct table) both yield `0` under `& 0x2F`. So **Practice does not take the local-loopback path** — it goes to the real network. That is semantically coherent: a practice court is still a networked court, whereas single-play genuinely has no peer. Anyone assuming "Practice is offline hence loopback" would be wrong, and the mask is precisely where that assumption fails.

### 26.3 The genuine finding: a three-state gate documented as two-state

`sub_A1A8D0` has **three** outcomes, not two. `docs/protocol/08` §3.2 quotes the full guard correctly; **`docs/protocol/02` §2 does not** — its excerpt omits the outer `if` and presents only the inner `0x2F` test, implying a choice between *loopback* and *transmit*. The actual structure is:

```c
if ( sub_A01000(dword_11B5ED8) != 2                                  /* not replaying   */
  && ( dword_11B687C /* m_Observer */ == 0 || *(state + 6744) == 0 ) )  /* not viewing   */
{
    if ( ((*(state + 4740) & 0x2F) != 0) || dword_11B69B0 == 1 )  loopback
    else                                                          transmit
}
/* else: return — NOTHING is sent */
```

The third outcome is **silence**. It fires when the replay status is `2` (playback), or when `m_Observer == 1` together with `*(state + 6744) == 1`. Since `m_Observer` is `1` in the TW build (slot `35`, §2 table), the second condition reduces to `+6744`.

Two corrections follow:

1. **Naming.** §1's struct table labels `+6744` `bIsReplayPlayback` with the note that it "suppresses live replay recording." That is too narrow. Its five `= 1` writers are `sub_8AD9A0` (which sets it **immediately after successfully sending `C2S 8065`**, the observer-mode request), `sub_8ADB50`, `sub_8C0F50`, `sub_8CFD80`, and `sub_709670`; its four `= 0` writers sit in `CInterfaceLayer_Channel::sub_6125F0`, `CInterfaceLayer_ClubLobby::sub_641790`, `CInterfaceLayer_Lobby::sub_6EE640`, and `sub_709670`'s other arm. So it is a **spectator/replay-viewing active flag** — set on entering observer view, cleared on screen change — that does *both* suppress recording *and* suppress P2P transmission. The replay status proper is `dword_11B5ED8 + 67` (`sub_A01000`), a `70`-dword singleton, which is a **separate object** from the `CLogicLayer` instance carrying `+6744` and `+4740`. A reader who conflated the two would conclude that entering playback is what silences P2P, when in fact the flag is set by an outbound observer-mode request.

2. **The `state` placeholder.** Both §2 and §8 print `*(_BYTE *)(state + 6744)` and `*(_DWORD *)(state + 4740)` with an undefined `state`. In code these are `(*(... **)(**(this + 221) + 92))(*(this + 221))` — a virtual call on the interface object at `this + 884`, whose result is the `CLogicLayer` instance. It is not the same object as `dword_11B5ED8`.

**Recorded as defect 13** — a documentation omission (outer guard dropped in §2) that changes the observable behaviour a re-implementation would produce: it would transmit during playback and during observer view, where the shipped client sends nothing.

### 26.4 Verified while here, no change needed

- `docs/protocol/07` §8024 already documents the `+67` field of `sub_AA8140` completely as an `int32` `READ` from the wire, and identifies both callers (`CInterfaceLayer_VSLobby` `0x00A879E0` `case 0x1F58`, and `CLogicLayer_VSLobby`). No gap.
- `sub_AA8140` initialises `v9[67] = 0` before reading, so the status word is well-defined for packets that carry it.

Tally: **`11` fixed defects**, **`1` live doubt** (`.rep` layout only).

---

## 27. Pass 56 — the "not compiled" list re-audited: one real error, one honest admission

Pass 55 established that `/ASRY` was a false negative caused by scanning only `.rdata`. That raises the obvious follow-up: **the other entries on the same "not compiled anywhere" list carry the same risk.** All were re-tested against three surfaces — the decompiled listing, raw bytes of every section of `FreeStyleU_DEVM.exe`, and raw bytes of all `848` files in the tree. The scan was first validated against a known positive (`FSBTOURNAMETTEST`, found in `.rdata`).

| Value | Listing | `.exe` sections | Whole tree | Verdict |
| :--- | :---: | :---: | :---: | :--- |
| `23514` | `0` | `0` | `0` | **correctly** runtime-derived — `RC4-MD5` of the patch header |
| `203.73.22.71` | `0` | `0` | `0` | **correctly** external — `Option.ini` line `12`, `IP=203.73.22.71` |
| `patch2k8.fsonline.com.tw` | `0` | `0` | `0` | **correctly** external |
| `HSUpdate` version strings | `0` | `0` | `0` | **correctly** external |
| **`wasabii.com.tw`** | `0` | `0` | **`4` in `text_data.pak`** | ❌ **the claim was wrong** |
| `/ASRY` | **`1`** | `0` | `0` | compiled, encoding unresolved (§3.2) |

### 27.1 The real error — `wasabii.com.tw` IS shipped

Volume 09's notice listed "the `wasabii.com.tw` URLs" among values **not compiled into any binary**. They are not in the executable, but they are shipped, as `text_data.pak` string resources:

| Resource key | Value |
| :--- | :--- |
| `T_URL_VSLOBBY_NOTICE1/2/3` | `http://fs.wasabii.com.tw/01_Notice/inGame/list.aspx` |
| `T_URL_CLUB_002` | `http://www.wasabii.com.tw/freestyle/go.aspx?to=clubhome&clubid=%d` |

`4` occurrences total. This matters for an emulator: these are **live client-facing endpoints resolved from the data layer**, not dead constants — the client can and will navigate to them. "Not compiled" was true of the `.exe` and false of the distribution, and the notice's framing ("NOT compiled into any binary") invited the wrong conclusion. Corrected in Vol 09 to distinguish *executable* from *corpus*, with both keys cited.

### 27.2 The `/ASRY` mechanism — RESOLVED in Pass 57, and the withdrawal was my error

Pass 55's entry asserted the string is built by `movb` immediates. Pass 56 withdrew that assertion after failing to reproduce it. **Pass 56 was wrong; Pass 55 was right.** The bytes are at `0x00CCEF45`, six consecutive `movb $imm8,-0x534..-0x52f(%ebp)` instructions spelling `/ASRY\0`. The Pass 56 search window ended at `0x00CD2000` — the target sits at `0x00CCEF45`, **just outside it**. A 4 KB window was mistaken for the whole function.

Full detail, including the thirteen sibling strings constructed the same way, is in §3.2.

### 27.3 Refinement to §3.2 — what `/ASRY` actually relaunches

Reading the emitting branch rather than just the literal changes the sentence-level meaning:

1. `LastError == 0x30000090` → `TerminateProcess(…, 1)`.
2. Format `%s\Update` → `v29`; format `%s\autoup.exe` → `FileName`.
3. `CreateFileA(FileName, …)`; **if it fails**, log `CF_AU 0x%x in 0x%x` and do **not** relaunch.
4. **If it succeeds**: `strcpy(v33, "/ASRY")`, format `"%s" %s` → `v24`, `CreateProcessA`.

So the relaunch target is **`<ExeDir>\Update\autoup.exe /ASRY`** — the standalone auto-updater, not the game client. The switch is therefore the auto-updater's recovery flag, which is consistent with the AhnLab error-code vocabulary in the surrounding format strings. §3.2 and Vol 02 §1.1 both updated to say this precisely.

### 27.4 Standing rule extended

The Pass 55 rule was *"a literal in the listing is compiled somewhere; absence from `.rdata` is not absence from the executable."* Add the converse, learned here: **absence from the executable is not absence from the distribution.** Check the `.pak` archives and data files before declaring a value fabricated or external; `text_data.pak` alone carries the client's URL table.

Tally unchanged: **`11` fixed defects**, **`0` open**, **`1` live doubt** (`.rep`). No open micro-questions remain.

---

## 28. Pass 58 — `countA` in the `.rep` header: answered from the code, not from a sample

`docs/protocol/AUDIT-inventory.md` §4 carried one live doubt: the `.rep` layout is derived from the writer because **no sample file exists**, and the open sub-question was *"whether `countA` is non-zero in practice, i.e. whether `S2C 6025` reliably precedes court entry on every recording path."* That sub-question is decidable from the binary, and this pass decides it. **No sample was needed and none was searched for.**

### 28.1 Where container A actually gets filled

The chain, all verified:

| Step | Function | Role |
| :---: | :--- | :--- |
| 1 | `sub_AAB260` (`0x00AAB260`) | recording **decision** function — sets the handle state, then fills |
| 2 | `sub_A00C90(dword_11B5ED8, 0\|1)` | writes replay status: `0` = off, `1` = recording |
| 3 | `sub_A01000(dword_11B5ED8)` | reads it back; `== 1` gate |
| 4 | `sub_A023C0` (`0x00A023C0`) | **appends exactly one container-A element** (`sub_A03320` allocates the slot, `sub_A025B0` fills `138` B) |
| 5 | `sub_5A8B70` / `sub_5A8BC0` | iteration over the element list |

### 28.2 The gate — three conditions, and one loop

```c
if ( *(state + 4830) == 0            /* A */
  || *(state + 4760) != 0            /* B: dwSelectedCourtID / dwActiveRoomState, Vol 02 §1 */
  || *(state + 6744) != 0 )          /* C: spectator-view flag, Vol 02 §1.1 / §26.3 */
    sub_A00C90(dword_11B5ED8, 0);    /* recording OFF */
else
    sub_A00C90(dword_11B5ED8, 1);    /* recording ON  */

if ( sub_A01000(dword_11B5ED8) == 1 && *(state + 6744) == 0 )
    for ( i = sub_5A8B70(v18, &v20); i != 0; i = sub_5A8BC0(v18, &v20) )
        sub_A023C0(sub_A01020(dword_11B5ED8), i);   /* one container-A element per iteration */
```

Note the **redundancy**: `+6744` is tested inside the gate that sets the status *and* again in the loop condition, so even a status of `1` will skip the fill when the spectator flag is set. The two tests cannot disagree.

### 28.3 The answer

**`countA` is conditional, not universal.**

- `countA > 0` **iff** recording is ON **and** the element list yields at least one entry.
- `countA == 0` when **any** of: `*(state+4830) == 0`; `*(state+4760) != 0` (a court/room is already selected); `*(state+6744) != 0` (spectator view); or the list is empty.
- `sub_5A8B70` returns `0` immediately when `*(this + 4496) == 0`, so an **empty list short-circuits before the loop body** and leaves `countA` at `0` rather than writing a partial record.

So the honest statement for the format section is: **container A is `4 + countA × 138` and `countA` is frequently `0`.** A reader must handle `countA == 0` as a normal case, not an edge case — that is the practical consequence, and it was previously unstated. The header is then `16` B + `4` B (countA zero) + container B.

### 28.4 What is still genuinely unverified

The **byte layout of a real file**. Everything above is the writer's behaviour; nothing confirms that a shipped `.rep`, once produced, round-trips through the reader without the `+36`/`+116` padding arithmetic drifting. That still needs a sample. The distance is now small and precisely stated: *layout verified from the writer on both sides (write `sub_A012D0`/`sub_A037F0`/`sub_A03B80`, read `sub_A03670`/`sub_A039F0`), and the one behavioural input — `countA` — is now known to be conditional.*

### 28.5 What was checked and explicitly NOT claimed

- No attempt was made to find a `.rep` sample; `replay/` holds only an empty `FS.txt` and the standing instruction not to re-search is respected.
- `*(state + 4830)` and `*(state + 4760)` were used as the spec's §1 struct table defines them (`dwSelectedCourtID` / `dwActiveRoomState` for `+4760`); `+4830` is not separately named in that table and is referred to here only by offset. **No semantic name is invented for it.**
- The `S2C 6025` relationship guessed at in §4 (`6025` precedes court entry) turned out **not** to be the mechanism — the gate is local state, not packet arrival order. Recorded so the earlier hypothesis is not silently retained.

Tally: **`11` fixed defects**, **`0` open**, **`1` live doubt** — now narrowed to the byte layout of a real file only.

---

## 29. Pass 59 — `.rep` round-trip proof, and three wrong hand counts on the way

Volume 9 §12 derived the `.rep` layout from the writer; Volume 9 §12.5 exercised only the frame layer. The **header and both containers had never been round-tripped.** This pass built the decoder from the reader branch and proved the two are inverses.

### 29.1 What was added

`docs/protocol/tools/rep-roundtrip-verify.py`, exit `0`, `8/8` round-trips, sizes re-verified by hand:

| Case | Size | Hand check |
| :--- | ---: | :--- |
| `countA=0, countB=0` | `24` B | `16 + 4 + 4` |
| `countA=0, countB=3` (L = `0,7,31`) | `98` B | `16+4+4+(12+0)+(12+7)+(12+31)` |
| `countA=1, countB=0` | `162` B | `16+4+138+4` |
| `countA=1, countB=1` | `178` B | `16+4+138+4+4+12+4` |
| `countA=2, countB=2` (L = `1,60`) | `385` B | `16+4+276+4+13+72` |
| `countA=5, countB=0` | `714` B | `16+4+690+4` |
| `countB L=0` | `36` B | `16+4+4+12` |
| `countB L=255` | `291` B | `16+4+4+267` |

The two `countA == 0` cases matter: §28 established that a valid `.rep` frequently has no container-A elements, so the empty and B-only shapes are **first-class**, not edge cases.

### 29.2 Three wrong counts, all from my own parsing

Re-deriving the element-A accounting produced **`146`**, then **`143`**, then **`142`** before `138` came out right. Each had a different cause:

1. **`146`** — the `for i<14` line was counted both as a `1`-byte write **and** as a loop whose body wrote `1` byte, so the branch ran twice (`28` instead of `14`).
2. **`143`** — the multi-line `for` header was parsed as a separate single-field write, and the loop body was dropped.
3. **`142`** — the group after the `for j<20` loop has **four** singles (`+32`, `+24`, `+116`, `+200`), but was reconstructed with **five**.

The executable harness caught the third one itself (`FAIL: sequential reconstruction of A gives 142 B, expected 138`) — which is precisely why the check belongs in code. The document's `45` fields / `138` B was correct throughout; **three separate mechanical parses disagreed with it and were wrong.**

The correct part sum, now asserted in the tool:

| Part | Writes | Bytes |
| :--- | ---: | ---: |
| `for i<14`, `1` B each (`+0`..`+13`) | `14` | `14` |
| 7 singles (`+16,+20,+188,+204,+180,+28,+184`) | `7` | `28` |
| `for j<20`, `4` B each (`+36+4j`) | `20` | `80` |
| 4 singles (`+32,+24,+116,+200`) | `4` | `16` |
| **total** | **`45`** | **`138`** |

### 29.3 What the proof does and does not establish

**Does:** the encoder and decoder are exact inverses across every container combination, including zero-element containers; a wrong per-element stride (`256` vs `138`) desynchronises and would be caught; a wrong container-B `L` corrupts every later element, so the decoder rejects trailing bytes rather than silently accepting them.

**Does not:** confirm any real shipping `.rep`. A self-consistency proof cannot catch both sides being misread in a mutually cancelling way. The doubt therefore reduces to *"no file has been observed"* — **not** *"the format contains something unstated or contradictory."* Those are different doubts, and only the first survives.

Tally: **`11` fixed defects**, **`0` open**, **`1` live doubt** — now observation-only, with the format proved internally consistent.

---

## 30. Pass 60 — the grand total did not equal its own parts, and a Pass 50 overclaim

### 30.1 `1,070` was five short of its own enumeration

The front page of `PROTOCOL_SPECIFICATION.md` stated a grand total and, in the same sentence, enumerated the per-plane figures it consists of. Nobody had added the sentence up. Measured independently, one part at a time:

| Plane | Opcodes | Measured from |
| :--- | ---: | :--- |
| Primary TCP `C2S` | `413` | stated in the summary; Vol 03–04 headings corroborate |
| Primary TCP `S2C` | **`526`** distinct | Vol 05 `139` + Vol 06 `153` + Vol 07 `235` = `527` **headings**, minus `6030` (§30.2) |
| local disconnect event | `1` | Vol 05 internal event `5` |
| Observer TCP `900x` | `9` | `9000, 9001, 9002, 9004–9009` — distinct `9xxx` rows in Vol 08 |
| `errorreport.dll` TCP | `6` | `10001, 10004, 24000–24003` (`19001` is the default **port**, not an opcode) |
| P2P/UDP | `111` | `### P2P` headings in Vol 08 — **these exclude the `9xxx` observer rows**, verified by intersection |
| `CTricodClient` IGA STATUS | `4` | `{2, 4, 5, 6}` |
| `FSGameStartProcessMgr` probes | `4` | `{0x30, 0x31, 0x61, 0x35}` |
| **total** | **`1,074`** | |

The headline said `1,070`. It was **`4` short of its own parts** once the S2C double heading is resolved. Corrected to `1,074` in both the spec front page and this file's header.

Two traps had to be cleared to get there:

- **`19001` is a port.** Counting it as an `errorreport` opcode inflates that plane to `7`. The six real opcodes are `10001, 10004, 24000, 24001, 24002, 24003`.
- **`9xxx` must not be counted twice.** Vol 08 holds `118` distinct four-digit opcode rows: `111` P2P headings **plus** `9` observer rows, which are *not* among the P2P headings (verified by set intersection — the observed overlap is empty). Adding "`111` P2P" to "`4` Observer C2S + `5` Observer S2C" without checking would double-count `9`, and not counting observer at all would under-count by `9`.

`docs/protocol/tools/totals-reconcile.py` now asserts the invariant: **the stated headline must equal the sum of the measured parts**, and the audit header must equal the headline. Exit `0`.

### 30.2 Pass 50 added a second `S2C 6030` section under a false premise

Pass 50's commit message and the new Vol 06 section both claimed **`6030` was "entirely absent from the specification until now."** That was wrong. **Volume 05 already documented `6030` in full**, at its own `### S2C 6030 (0x178E)` heading, with the same handler `sub_64CA30` and the same layout:

| Field | Vol 05 | Vol 06 |
| :--- | :--- | :--- |
| `+0x00` | `char[16] / uint8[16]` via `memcpy(&v22, a2, 16)` | `__int128` via `v22 = *a2;` |
| `+0x10` | `int16/uint16` via `*((_WORD *)a2 + 8)` | `uint16` |
| `+0x12` | `int32`, `memberCount` | `int32` |

**They agree.** The Pass 50 census searched Volumes `06`–`08` only, found no `6030`, and concluded total absence without checking Volume `05` — the volume whose declared range (`11`–`6299`) actually contains the opcode. The result was a duplicate section, and `527` became `526` distinct opcodes with `527` headings.

Both sections are retained — Vol 06's is more detailed — with **Vol 05 marked authoritative** and Vol 06's provenance banner corrected to say so. The layout, stride `113`, and handler are unaffected; only the "was missing" claim was false.

### 30.3 What this says about the earlier tallies

Three separate totals were asserted across passes (`1,069`, then `1,070`, now `1,074`). Each change came from a real correction — `6030` added (twice, wrongly), then the double heading removed, then the arithmetic reconciled. **The lesson is that a grand total is a derived quantity and must be recomputed from its parts every time a part changes**, which is exactly what `totals-reconcile.py` now enforces mechanically rather than by memory.

Tally: **`11` fixed defects**, **`0` open**, **`1` live doubt** (`.rep` observation only).

---

## 31. Pass 61 — every remaining part of the total independently measured

§30 corrected the grand total by measuring most of its parts. Two parts were still taken on trust: `C2S 413`, asserted in prose and never counted, and the possibility that other opcodes were documented twice the way `6030` was. Both are now measured.

### 31.1 `C2S 413` reproduces exactly

| Volume | `### C2S` headings |
| :--- | ---: |
| `03` | `247` |
| `04` | `166` |
| **union** | **`413`** |

No duplicates, and the union equals the sum, so no `C2S` opcode is documented twice. The stated `413` ("`412` literal + `32118`") is confirmed by counting rather than by assertion — and `32118` is the one opcode that has no composer literal, which is why the phrase says `412` literal.

### 31.2 The duplicate-heading class has exactly one member

Every `### S2C|C2S|P2P \`N\`` heading across Volumes `03`–`08` was indexed by `(kind, opcode)`:

| Measure | Count |
| :--- | ---: |
| Distinct `(kind, opcode)` headings | **`1,050`** |
| Appearing under more than one heading | **`1`** — `S2C 6030` (`05` + `06`) |

So the Pass 50 duplicate was **the only one**. `6030` remains the single whitelisted duplicate, because Volume `05` is authoritative and Volume `06` keeps the more detailed layout table, and both are cross-linked (§30.2). Every other `1,049` headings are unique.

### 31.3 The invariant is now enforced, not remembered

`docs/protocol/tools/totals-reconcile.py` was extended to:

1. **Measure `C2S` from headings** instead of trusting the prose `413`, and fail if it drifts.
2. **Index every opcode heading by `(kind, opcode)`** and fail on any duplicate that is not on a one-entry whitelist.

Exit `0`:

```
  Primary TCP C2S                  413
  Primary TCP S2C                  526
  local disconnect event             1
  Observer TCP                       9
  errorreport TCP                    6
  P2P/UDP                          111
  IGA STATUS                         4
  FSGameStart probes                 4
  SUM                             1074
  stated total    1074   sum of parts  1074   audit target  1074
```

Every part of the grand total is now derived from a document count, not from a hand-maintained constant. A future edit that adds, removes, or duplicates an opcode section will break the tool rather than silently desynchronise the headline.

### 31.4 The complete measured breakdown

For the record, with all eight parts now counted:

| Plane | Count | How measured |
| :--- | ---: | :--- |
| Primary TCP `C2S` | `413` | Vol `03` `247` + Vol `04` `166`, union |
| Primary TCP `S2C` | `526` | Vol `05` `139` + Vol `06` `153` + Vol `07` `235` = `527` headings, minus the `6030` duplicate |
| Local disconnect event | `1` | Vol `05` internal event `5` |
| Observer TCP | `9` | distinct `9xxx` rows in Vol `08` |
| `errorreport.dll` TCP | `6` | `10001, 10004, 24000–24003` |
| P2P/UDP | `111` | `### P2P` headings in Vol `08` |
| IGA `STATUS` | `4` | `{2, 4, 5, 6}` |
| `FSGameStartProcessMgr` | `4` | `{0x30, 0x31, 0x61, 0x35}` |
| **total** | **`1,074`** | |

Tally: **`11` fixed defects**, **`0` open**, **`1` live doubt** (`.rep` observation only).

---

## 32. Pass 62 — the `31`/`27` split in §14 was arithmetically impossible

§14.4 was titled *"The `31` remaining differences"* and its body said *"`27` are gated on `opt_idx_158`"*. Re-running the tool reports **`32`** differing opcodes, of which **`28`** carry the gate. The tool was right and the prose was wrong, and the arithmetic proves it without appeal to either:

```
agree 44 + differ 32 + no-doc 5 + impls-disagree 2 = 83
```

The tool derives `83` opcodes. Substituting `31` gives `82`, which contradicts the tool's own header. **`32` is the only value that satisfies the identity**, and `32 = 28 gated + 4 non-gated` is the only split that sums correctly.

### 32.1 The full gated set, counted rather than estimated

`28` opcodes, all in the `C2S`/P2P `1000`-band:

`1003, 1004, 1007, 1008, 1009, 1011, 1012, 1013, 1015, 1016, 1017, 1019, 1020, 1022, 1023, 1024, 1025, 1026, 1028, 1031, 1033, 1034, 1040, 1041, 1042, 1043, 1044, 1242`

Every one shows `derived < documented`, consistent with the documented lengths taking the `float32` arm while the tool counts the `float16` arm.

### 32.2 A `4`-byte-swap assumption that the data refused

The first instinct was that every gap should be a multiple of `4`, because swapping `float16` (`2` B) for `float32` (`4` B) costs `2` B per value and such swaps come in pairs. **Checking it killed the assumption:** gaps include `5`, `6`, `7`, `15`, `17` — not multiples of `4`. So a clean "N pairs of float16→float32" story does **not** explain these opcodes, and none is offered here. What is established is narrower and safe: these are the gated ones, the count is `28`, and the documented length is the `opt_idx_158 == 0` arm (Pass 42, §14.6).

### 32.3 Guard added

`payload-length-derive.py` now asserts:

1. **`44 + differ + no-doc + impls-disagree == derived`** — the four buckets must exhaust the opcode set, failing otherwise.
2. **`gated + non-gated == differ`** — the split must sum to the difference count.

Both print on every run:

```
  buckets sum to 83 derived opcodes (identity holds)
  documented split: 28 gated + 4 non-gated = 32
```

This is the check that would have caught the `31`/`27` mismatch mechanically instead of leaving it in prose for several passes.

Tally: **`11` fixed defects**, **`0` open**, **`1` live doubt** (`.rep` observation only).

---

## 33. Pass 63 — the `28` "documentation length defects" were two bugs in the checker

Pass 62 spent its whole run trying to explain why `28` gated P2P opcodes had documented lengths larger than the derived ones, and correctly refused to publish the convenient `float16`↔`float32` story because only `8` of the `28` gaps were divisible by `4`. The right answer turned out to be that **there was nothing to explain**. Tracing a single case end-to-end, as Pass 62's own hand-off note proposed, exposed both bugs within minutes.

### 33.1 One opcode, traced by hand

`1031` *ScreenCollisionResult*, builder `0x00993C60`:

```c
CPacketComposer::possible_ctor_or_dtor_0(v13, 1031);
if ( dword_11B6A68 != 0 ) {          /* FALSE in TW -- opt_idx_158 == 0 */
    ... 3x sub_C6F680, 2x sub_C6F5C0     /* float16 arm:  3*1 + 2*2 =  7 B */
} else {
    ... 3x sub_C6F680, 2x sub_C6F880     /* float32 arm:  3*1 + 2*4 = 11 B */
}
sub_C6F8C0((int)v13, a8);            /* +1 */
sub_C6F8C0((int)v13, a9);            /* +1 */
sub_C6F780((int)v13, 0);             /* +4  -> tail = 6 B */
```

`11 + 6 = 17`, and the volume says `17`. The tool said `7` — it had counted the **inactive** `if` arm and stopped at the closing brace.

### 33.2 The two bugs

| # | Bug | Effect |
| :---: | :--- | :--- |
| 1 | **Wrong arm.** The tool always summed the `if` body, but the gates have opposite live arms: `m_Udpsizepacking` (`dword_11B696C`) is `1` so its `if` is TRUE; `opt_idx_158` (`dword_11B6A68`) is `0` so its `else` is the live one. | Every `6A68`-gated opcode under-counted by the float16→float32 widening, i.e. `derived < doc` — precisely the observed signature. |
| 2 | **Tail discarded.** `tail` was computed, then the next line overwrote `seq` with the `if` body only; the tail was never added to the total. | Every gated length lost its trailing unconditional fields, producing gaps of `1`, `4`, `6`, `10`, `17` … — **which is why they were not multiples of `4`.** |

Bug 2 is the direct refutation of the §14.4 story. A pure width swap moves a length by `2` per field and `4` per pair; a dropped tail moves it by whatever the trailing fields are, and those are `1`- and `4`-byte writes. The `8`-of-`28` divisibility result was the clue, and it pointed at the tool, not the volumes.

**Both gates occur only as `!= 0`** `121` sites for `dword_11B6A68` and `13` for `dword_11B696C`, every one written `!= 0`, so the arm rule is unambiguous — there are no comparator variants to handle.

### 33.3 Before and after

| Bucket | Before (Pass 38–62) | After (Pass 63) |
| :--- | ---: | ---: |
| agree with doc | `44` | **`71`** |
| differ | `32` | **`4`** |
| no documented length | `5` | `5` |
| implementations disagree | `2` | `3` |
| **gated differences** | **`28`** | **`0`** |

`differ by gate` now prints `{'none': 4}`. The four survivors are the already-documented variable-length cases: `6619`, `6621` (the `6 × 8` loop), `6704`, `6708` (header-only). The `impls disagree` bucket went `2 → 3` because `1027` now *correctly* reports a disagreement once the tail is counted — see defect 16.

The bucket identity still holds: `71 + 4 + 5 + 3 = 83`.

### 33.4 Defect 16 found by the corrected tool

`P2P 1027` *DirectPassTarget* has two TX builders. `sub_A993AA0` (`0x00993AA0`) takes three floats and is `15` B. `sub_A225E0` (`0x00A225E0`) declares **`a9`** and its live `else` arm writes **four** `float32`:

```c
sub_C6F880((int)v18, *(float *)&a5);
sub_C6F880((int)v18, *(float *)&a7);
sub_C6F880((int)v18, *(float *)&a8);
sub_C6F880((int)v18, *(float *)&a9);   /* <- missing from the doc's TX table */
```

`3×1 + 4×4 = 19` B. Volume 08 stated a flat `15` B and its `0x00A225E0` table stopped at `+0x0B`.

**The RX side decides it, and the RX side was already correct.** Both decomposers for `1027` — `sub_A22860` (Game path) and `sub_A542D0` (Host path) — read **four** `float32` in their `else` arm, ending at `+0x0F`. A receiver that reads `19` B cannot be fed a `15` B frame by the same layer, so `19` is the wire truth for that builder and the **TX table was the transcription error**. Fixed: header now gives both lengths, the `0x00A225E0` table carries `14 | +0x0F | float32 | 4 | …&a9`, and the correction note is inline.

`20005` was checked the same way and is **not** a defect: it is documented as `4` B (Ping) / `8` B (Pong), and the two builders are those two messages.

### 33.5 What this run corrects about my own method

Pass 62 wrote: *"a gap pattern that doesn't fit the explanation invalidates the explanation."* That was right about §14.4 and still not enough. The correct version, earned here:

> **A mismatch class that appears only through one code path is a suspect in the checker.** All `28` failures shared one signature (`derived < doc`, all `6A68`-gated, all in one band). A signature that clean across `28` independent cases is more likely one bug than `28` document errors. Tracing **one** case by hand — which Pass 62 listed as step 1 of its own hand-off and did not do — would have found it immediately.

Tool changes: `derive()` now takes the constructor-consistent arm and counts the tail; the docstring's "count ONE arm" wording (wrong on both counts: wrong arm *and* missing tail) is replaced with the explicit rule; the bucket identity and gate split are asserted on every run.

Tally: **`12` fixed defects** (`11` → `12`, defect 16 added), **`0` open**, **`1` live doubt** (`.rep` observation only).

---

## 34. Pass 64 — the TX lengths are confirmed by the RX side, which shares no code with them

Pass 63 fixed the length tool and got `71` opcodes agreeing with the volumes. That is still a **TX → document** comparison, and it has a blind spot: if a TX table and the prose length above it were wrong *in the same direction*, the check would pass. Defect 16 was caught only because the RX decomposers happened to disagree with the TX table, which suggested removing the document from the loop entirely.

### 34.1 Two independent code paths

The composer has two disjoint families of functions:

| Side | Family | Cursor | Width learned from |
| :--- | :--- | :--- | :--- |
| TX | `sub_C6F580` … `sub_C6F8C0` (`14` functions) | `this + 16388` | the byte count added to the write cursor |
| RX | `sub_C6F0E0` … `sub_C6F320` (`7` functions) | `this + 4097` | the increment `*(this + 4097) += N` **inside the reader** |

The RX widths are read out of the reader bodies, not copied from the writer table:

| Reader | Bytes consumed | Body evidence |
| :--- | ---: | :--- |
| `sub_C6F0E0` | `1` | `*a2 = *((_BYTE *)this + (*(this + 4097))++ + 4)` |
| `sub_C6F140` | `2` | `*(this + 4097) += 2` — reads a `_WORD`, then `sub_A424B0` unpacks the `float16` |
| `sub_C6F1A0` | `4` | `*(this + 4097) += 4` |
| `sub_C6F200` | `4` | `*(this + 4097) += 4` |
| `sub_C6F260` | `4` | `*(this + 4097) += 4` |
| `sub_C6F2C0` | `4` | `*(this + 4097) += 4` |
| `sub_C6F320` | `1` | `*a2 = *((_BYTE *)this + (*(this + 4097))++ + 4)` |

**`float16` really is `2` B on the wire.** `sub_C6F140` consumes `2` and hands the `uint16` to `sub_A424B0`, which returns a float; the `float32` alternative (`sub_C6F2C0`) consumes `4`. This is the fact the old §14.4 story got directionally right and arithmetically wrong.

### 34.2 Result

`docs/protocol/tools/p2p-tx-rx-crosscheck.py`, exit `0`:

```
reader functions          : 7
writer functions          : 14
gated TX opcodes          : 32
TX/RX pairs compared      : 60
  TX length == RX length  : 60
  TX length != RX length  : 0
opcodes with a decomposer : 30
  opcode confirmed by RX  : 30
```

**`60` pairs, `0` disagreements.** Every gated opcode that has a decomposer is confirmed by a code path the writer table does not touch. Since the volumes already agree with TX on `71` opcodes, the chain is now **TX = RX = document** for all `30` comparable gated opcodes, with three independent sources.

The `32 → 30` gap is explained and is not a loss: exactly two gated opcodes have two TX builders of *different* length, `1027` (`15` / `19`) and `1031` (`17` / `21`), so a single TX figure cannot be compared to a decomposer that serves a specific path. Both are already documented as Game/Host-path differences; `1027` is defect 16.

### 34.3 Three bugs in my own cross-check, and the guard that stops the fourth

The first three runs produced no usable number, and each failure was mine:

1. **Table crossed.** The TX total was tallied with the *reader* table, so every TX length came out `0` and the tool printed `0` pairs — **and exited `0`**. Fixed by passing the table explicitly.
2. **Bounded section regex.** `### P2P \`1009\`(.{0,8000})?(?=\n###)` looks correct and is not: the bounded quantifier is satisfied *before* the lookahead is ever tried, so when the section is shorter than `8000` characters the match runs on into the next heading. That is exactly why `1009` reported `1011`'s decomposer (`13` against `24`), which read like a documentation error. Replaced with `(?:(?!\n###)[\s\S])*`.
3. **Off-by-one slice.** `L[b-1:e]` includes the next function's marker line; it must be `L[b-1:e-1]`.

The guard: **if the tool compares zero pairs it returns `1`.** A zero from a sweep is not evidence — the first two versions printed `All 0 gated opcodes confirmed` and exited `0`, which is the most dangerous possible output. That case is now a hard failure with an explicit message.

### 34.4 What is still not proven

The RX path is independent of the TX path, but both were read by the same parser, in the same session, using the same gate rule. A misread of the gate *rule* would corrupt both sides equally, and this cross-check would not see it. The gate rule itself rests on the Pass-42 constructor constants (`11B696C = 1`, `11B6A68 = 0`), which were established from `CClientOption`'s constructor — a genuinely separate piece of evidence, which is why the chain is worth stating as three links rather than two.

Tally: **`12` fixed defects**, **`0` open**, **`1` live doubt** (`.rep` observation only).

---

## 35. Pass 65 — the gate premise, re-verified by singleton identity rather than slot arithmetic

§34.4 named the one remaining weak link honestly: the TX path, the RX path and the volumes could all be wrong together, because all three interpret the same gate rule. This pass attacks that premise directly.

### 35.1 The naive re-audit "refutes" Pass 42, and the refutation is wrong

Searching for writes to `this + 158` returns **eleven** sites outside the constructor, which reads like a flat contradiction of "no later write":

| Function | Write | What it actually is |
| :--- | :--- | :--- |
| `sub_B5B2F0` | `*(this + 158) = nullptr` | teardown, deleting a **pointer** member |
| `sub_B5B400` | `*(this + 158) = nullptr` | same |
| `sub_E5BCE0` | `*(this + 158) = 79` | **a different class**, table-driven init |
| `sub_DD6BF0` | `*(this + 158) = 0.0` | **a `float`** field |
| `sub_E04A20` | `*(this + 158) = *(float *)(a2 + 632)` | a `float`, copied |

`int *this` indexing means slot `158` is byte `+632` on *whatever object the function owns*. **The slot number is not an identity** — the standing rule from Pass 46, earning its keep again.

### 35.2 Two heuristics that both failed

I tried to decide class identity mechanically, twice, and both attempts were wrong in an instructive way.

**Slot-overlap ratio.** Flag `sub_E5BCE0` if it writes most of the same slots. It overlaps the constructor on **`190/198`** slots — and it is a completely different class: it installs vtable `off_10D4D78`, then runs a lookup-table init whose values are small integers and strings:

```c
sub_E5BCE0(_DWORD *this, _DWORD *a2) {
  sub_F53880(this, a2);
  *this = &off_10D4D78;          /* its own vtable */
  *(this + 10) = 65;  *(this + 11) = 18;  *(this + 12) = 66;  ...
  *(this + 53) = "Begin";
  *(this + 95)  = "F7";          /* a STRING, not an integer gate */
  *(this + 158) = 79;            /* a constant from its table */
}
```

Overlap measures class **size**, not identity. Two large classes collide in slot count while meaning different things.

**Vtable equality.** Compare the vtable each function installs. `CClientOption` installs **none** — it is a plain data object — so there is nothing to compare. A first version matched `*this = 0` and cheerfully reported "vtable `0`", which is a field store, not a vtable install.

### 35.3 What actually settles it: the singleton

`CClientOption` is a **singleton**, and the constructor has exactly **one** call site:

```c
_DWORD *sub_105CE60() { return sub_AE8E10(&dword_11B67F0); }
```

So the object's identity is the storage at `dword_11B67F0`. To change a gate, something must write a slot **through that address**. It cannot. All **`75`** references to `dword_11B67F0` are reads or address-ofs — `&dword_11B67F0`, `dword_11B67F0 == 1`, `dword_11B67F0 != 0` — and there are **zero** writes through it.

That is a fact about the program, not about slot numbering, which is exactly what the two failed heuristics lacked.

### 35.4 The tool

`docs/protocol/tools/p2p-gate-verify.py`, exit `0`:

```
constructor 00AE8E10
  occurrences of the symbol: 2 (1 definition + 1 call site(s))
  call sites passing the singleton address: 1
  references to dword_11B67F0: 75
  writes through the singleton storage: 0

opt_idx_158  (slot 158)
  constructor assignment(s): ['0'] -> integer(s) [0]
  final value: 0   expected: 0   OK

m_Udpsizepacking  (slot 95)
  constructor assignment(s): ['0', '1'] -> integer(s) [0, 1]
  final value: 1   expected: 1   OK
```

The `slot 95` line shows why **last-write-wins** matters and is worth asserting: the constructor writes `0` and then `1`. Reading the *first* assignment would give the wrong gate value and silently invert every `m_Udpsizepacking` length.

It also refuses to guess: the tool returns `1` if the singleton premise fails (`!= 1` address-passing call site), rather than reporting success from an unproven identity.

### 35.5 The chain, restated with its weakest link named

| Link | Evidence | Independent of |
| :--- | :--- | :--- |
| Gate values `11B696C=1`, `11B6A68=0` | constructor `0x00AE8E10`, singleton, `0` writes through it | the length tool, the volumes |
| TX lengths | composer write widths, cursor `+16388` | the documents |
| RX lengths | reader increments, cursor `+4097` | the TX table |
| Documented lengths | Volume 08 | both code paths |

Three of the four links are now measured from code that shares nothing with the others. **The remaining shared assumption is my parser**: all three extractions come from the same decompiler listing, read by the same regexes in the same session. A listing-level misread would still propagate. That is stated rather than papered over.

Tool-defect note: this pass produced three broken versions of its own tool before a correct one — a slot-overlap false positive, a vtable match on `*this = 0`, and `sub_00AE8E10` (the symbol is `sub_AE8E10`, using the low six hex digits). Each printed a confident answer; only the last is right.

Tally: **`12` fixed defects**, **`0` open**, **`1` live doubt** (`.rep` observation only).

---

## 36. Pass 66 — the gate constants read out of machine code, with the decompiler out of the loop

§35.5 named the one assumption still shared by every length claim: the TX path, the RX path and the volumes all come from the **same IDA listing**, read by my own regexes. §35 verified the gates *within* that listing. This pass leaves the listing entirely and reads the gate stores from the bytes of `FreeStyleU_DEVM.exe`.

### 36.1 What the machine code says

`docs/protocol/tools/pe-gate-bytecode-verify.py` parses the PE headers, maps the constructor's VA to a file offset, and disassembles the region:

```
constructor 0x00AE8E10 -> file offset 0x006E8E10
  first bytes at that file offset: 558bec  push ebp; mov ebp,esp -- function prologue

opt_idx_158  (slot 158, displacement 0x278, expected 0)
  0x00AE9567  = 0    c7 81 78 02 00 00 00   movl $0x0,0x278(%ecx)
  final store (highest address): 0        OK

m_Udpsizepacking  (slot 95, displacement 0x17c, expected 1)
  0x00AE9282  = 0    c7 81 7c 01 00 00 00   movl $0x0,0x17c(%ecx)
  0x00AE995B  = 1    c7 82 7c 01 00 00 01   movl $0x1,0x17c(%edx)
  NOTE: 2 stores -- last-write-wins decides the value
  final store (highest address): 1        OK
```

`0x278 = 632 = 158 × 4` and `0x17c = 380 = 95 × 4`. Both values match the Pass-42 constants, now from the binary rather than from the decompiler's rendering of it.

### 36.2 Two things machine code showed that the listing did not

**The second store uses a different base register.** The listing shows two assignments to slot 95 and nothing else; the machine code shows why a naive scan misses one: the first is `0x17c(%ecx)`, the second `0x17c(%edx)`. A regex pinned to `(%ecx)` finds one store and silently misses the one that decides the value — and the value it would then report, `0`, is the *wrong* gate state. Keying on the displacement and ignoring the base register is the fix.

**Order is real, not editorial.** `0x00AE995B` is a higher address than `0x00AE9282`, so the `1` is the final state. This is now confirmed at the instruction level rather than inferred from line order in the listing.

### 36.3 A PE trap that cost this pass an hour

`objdump -h` prints **VirtualSize** in its `Size` column, and for `.data` that is misleading:

| `.data` | Value |
| :--- | :--- |
| VirtualSize | `0x88000` |
| SizeOfRawData | `0x28000` |

Reading `0x28000` as the raw size makes `.data` appear to end at `0x011A9000`, which puts the `CClientOption` singleton storage `0x011B67F0` **outside every section** — it printed `NO SECTION CONTAINS 0x011B67F0`, which reads like the singleton does not exist and would overturn §35. It does not: the section simply has a `0x60000` **BSS tail**, present in VirtualSize and absent from the file, which is exactly the `vsize > rsize ⇒ BSS` case recorded in Pass 54. Use `SizeOfRawData` for file mapping, `VirtualSize` for address containment.

The same pass also nearly recorded a wrong result from the mirror-image mistake: mapping the absolute VA `0x00AE8E10` as if it were an RVA lands `0x400000` bytes too far along and yields `4d fc 33` where the real prologue `55 8b ec` lives at `0x006E8E10`. **Section headers store RVAs.** The tool now verifies the `55 8b ec` prologue at the computed offset and **refuses to proceed** if it is absent — a mapping bug can no longer pass silently as a data result.

### 36.4 Where the chain now stands

| Link | Source | Independent of |
| :--- | :--- | :--- |
| Gate values | **machine code** (`movl` immediates to `0x278`/`0x17c`) | the listing, the volumes |
| TX lengths | composer write widths, cursor `+16388` | the documents |
| RX lengths | reader increments, cursor `+4097` | the TX table |
| Documented lengths | Volume 08 | both code paths |

The gate premise is no longer shared with the length extraction. Two residual caveats, stated rather than buried:

- The **values** are now independent, but the **arm mapping** still assumes `!= 0` is the only comparison form. That was checked against the listing (`121` + `13` sites, all `!= 0`) and is not verified in machine code.
- The TX and RX figures still come from my parser on one listing. A listing-level misread would move both.

Tally: **`12` fixed defects**, **`0` open**, **`1` live doubt** (`.rep` observation only).

---

## 37. Pass 67 — the arm rule itself, confirmed in machine code

§36.4 closed the gate **values** in machine code but left one caveat open: the *arm mapping* still assumed every test is written `!= 0`, which had only been checked in the listing (`121` + `13` sites). If any site compared a gate to something else — `== 1`, say — the rule would need per-site reasoning instead of a single constructor fact.

`docs/protocol/tools/pe-gate-compare-forms.py` settles it from the binary. It locates the two gates' absolute addresses as 32-bit immediates in `.text`, disassembles around each, and reports the compare immediate and the conditional jump that follows.

### 37.1 Result

```
dword_11B696C  imm32 occurrences in .text: 15
dword_11B6A68  imm32 occurrences in .text: 125

references classified:
  dword_11B696C  cmp                  13
  dword_11B696C  mov (address load)   3
  dword_11B6A68  cmp                  122

compare immediate / following jump:
  dword_11B696C  imm=$0x0    next=je       x13
  dword_11B6A68  imm=$0x0    next=je       x122

compared against 0    : 135
compared against not-0: 0
jump senses observed: ['je']
```

**`135` comparisons, every one against `0`, every one followed by `je`.** There is no other comparison form anywhere in the binary, so the arm rule really does reduce to a single constructor value per gate.

The `je` sense is the important half. `if (gate != 0) { A } else { B }` compiles to `cmp $0, gate; je <B>` — the jump is taken when the gate **is** zero, landing in the else body. So:

| Gate | Constructor value | `je` taken? | Live arm |
| :--- | ---: | :---: | :--- |
| `dword_11B696C` | `1` | no | **`if`** body — float16 |
| `dword_11B6A68` | `0` | yes | **`else`** body — float32 |

This is the same conclusion §35 and §36 reached, now with the branch encoding seen directly rather than inferred from `!= 0` source text.

### 37.2 A count discrepancy worth stating

The listing has **`13`** `dword_11B696C != 0` sites; the binary has **`15`** occurrences of the address, of which **`13`** are `cmpl` and **`2`–`3`** are address loads (`mov`), the exact figure depending on how the 20-byte disassembly window splits instructions at a boundary. The `cmp` count matching at `13` is the figure that matters, and the loads are the address being taken, not a test. **`121` + `13` in the listing against `122` + `13` `cmp` in the binary** — the `11B6A68` side is one higher in machine code, which is consistent with the listing merging two adjacent tests, but I have not chased that single-site difference and so do not claim the two counts are identical.

### 37.3 The evidence chain, complete

| Link | Verified from | Independent of |
| :--- | :--- | :--- |
| Gate **values** (`11B696C=1`, `11B6A68=0`) | machine code `movl` immediates at `0x00AE9282/0x00AE995B/0x00AE9567` | listing, volumes |
| Gate **comparison form** (`!= 0`, branch `je`) | machine code, `135/135` sites | listing, volumes |
| Arm → length mapping | TX writer widths, cursor `+16388`; RX reader increments, cursor `+4097` | documents, each other |
| Documented lengths | Volume 08 | both code paths |

The gate premise now rests entirely on the binary. What remains shared is narrower than before and should be said plainly: **the TX and RX length extraction still comes from my parser on one IDA listing.** A misread at that layer would move both TX and RX together and this chain would not notice. The gate facts would survive it, but the lengths would not.

Tally: **`12` fixed defects**, **`0` open**, **`1` live doubt** (`.rep` observation only).
