# Cross-Checked Inventory: Defects, Doubts, and Hardcoded Constants

**Target:** `FreeStyleU_DEVM.exe` (`TW 2013-04-16`) + `10` companion PE modules (`1,068` opcodes, `38` rules)
**Method:** three independent sweeps — documentation markers, binary string provenance, and address/constant type-checking — then hand-verification of every disagreement.
**Scope note:** this file records *what is known, what is doubtful, and what is hardcoded*. It is not a correctness claim. Each entry states the evidence and its strength.

---

## 1. Summary

| Class | Count | Status |
| :--- | ---: | :--- |
| **Confirmed defects** (fixed) | `5` | closed, listed §2 |
| **Open documentation defects** (wrong or misleading as written) | `2` | §3 |
| **Genuinely doubtful** (evidence insufficient or absent) | `5` | §4 |
| **Hardcoded constants verified in-binary** | `244` string literals + `29` code-site VAs | §5 |
| **Hardcoded values that are NOT compiled literals** | `6` | §6 — the most misread category |
| **Field-semantics ambiguities** (right data, unclear notation) | `3` | §7 |

---

## 2. Confirmed defects — found and fixed

| # | Location | Defect | Found by | Status |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `S2C 11` prose | Detail table said the payload ended at `+0x0B`; it is `16` B with a lower-bounded trailing pad | hand-read, Pass 30 | fixed; stated `16` B was correct |
| 2 | `S2C 6212` payload cell | `4` B stated; handler does `strcpy(Destination, a2+4)` then advances `strlen+1` | Pass 30 tail scan | fixed → `4` B + NUL-terminated string |
| 3 | `S2C 9157` payload cell | `20` B stated; trailing string unbounded | Pass 30 | fixed |
| 4 | `S2C 9158` payload cell | `20` B stated; trailing string unbounded | Pass 30, by hand | fixed |
| 5 | **`S2C 8012` offset** | `+0x01` stated for a `char[33]` field; handler declares `const void **a2` so `a2 + 1` is **`+4`** | **Pass 33** cursor chain | fixed → `+0x04`; chain now `4 + 33 = 37 = +0x25` |

**Defect 5 is the only wrong numeric offset found in `939` detail sections across seven audit passes.** Its evidence is decisive and independent of the checker: the following row's `Src = (char *)a2 + 37` only closes if the field starts at `+4`.

---

## 3. Open documentation defects

### 3.1 `"23514"` is described as a compiled literal; it is runtime-derived

- **Spec text:** `Build key "23514"` listed beside `"JCEntertainment"` in the *Patch Manifest Master Key* row, under a Binary & Virtual Address column, in a table introduced as "every hardcoded constant compiled into … its companion PE binaries".
- **Reality:** `23514` appears in **no binary**. `JCPatchLib.dll` contains no `23514` at all.
- **What is actually true — and it is better:** `23514` is the **plaintext recovered at runtime** from the `64`-hex header of `Fullfileinfo.patch`. Verified this pass:

  ```
  H  = bytes.fromhex(patch[0:64])            # "BD7A7F85…B95CE94712811E35"
  K1 = MD5("JCEntertainment") = 92dbde952a9b3a38cd874ed79652c4b6
  P  = RC4(K1, H) = 32 33 35 31 34 00 00 …   # "23514\0\0…"
  ```

  The `MD5` matches the documented value exactly. The build key is a **protocol input**, not a compiled constant.
- **Impact:** an implementer looking for a `23514` literal in the DLL will not find one and may conclude the spec is wrong. It is the value drawn from the patch header that matters.
- **Fix:** reclassify the row; drop `"23514"` from the compiled-literal column and cite it as a runtime field of `Fullfileinfo.patch`.

### 3.2 `"/ASRY"` is attributed to a binary that does not contain it

- **Spec text:** `HackShield QA Bypass File` row cites Recovery switch `"/ASRY"`, address `0x00CCD686`, and calls it "AhnLab's self-recovery relaunch switch".
- **Reality:** the byte string `ASRY` occurs **`0` times** in `FreeStyleU_DEVM.exe`, in `HackShield/HSUpdate.exe`, and in every other PE in the tree. `0x00CCD686` is inside `.text` and is the **function prologue** `55 8b ec 6a ff 68 70 69 0c 01 …` (`push ebp; mov ebp,esp; push -1; push …`) — a code address, not a string, and not a switch literal.
- **What survives:** the QA bypass itself is real — `"c:\\windows\\fsbtest\\fsbtest.txt"` beginning `"FSBTOURNAMETTEST"` **is** present, and the `dwOption` downgrade `0x02883D5E → 0x00083DBE` is documented from `0x005A4F80` under `dword_11B69E4 == 1`.
- **Impact:** low but real — the switch name cannot be verified and should not be relied on by an emulator. Either cite the string that carries it, or drop the claim.

---

## 4. Genuinely doubtful

| # | Item | Why doubtful | What would settle it |
| :---: | :--- | :--- | :--- |
| 1 | **`.rep` on-disk layout** (Vol 09 §12) | No `.rep` sample exists anywhere in the tree (`replay/` holds an empty `FS.txt`). The entire layout is read from the **writer**, never observed in a file. Specifically unverified: whether `countA` is non-zero in practice, i.e. whether `S2C 6025` reliably precedes court entry on every recording path. | one real `.rep` file, or a run capturing `sub_A03670` output |
| 2 | **Observer opcodes `9000/9002/9004/9008/9009`** (Vol 08 §2.2) | Only `0x2329` (`9001`), `0x232D` (`9005`), `0x232E` (`9006`), `0x232F` (`9007`) appear as literals. The other five have **no literal in the binary**; their rows carry `unverified` VAs (`0x00B0AEE0`, `0x00B0B0A0`, `0x00B0BD80`, `0x00B0BE50`). The spec's own `⚠ Correction (Pass 27)` states the claim that a viewer sends `9002` is **not supported by the code**. | a second Observer build, or traffic |
| 3 | **`float16` overflow behaviour (`[1s \|4e \|11m]`)** | Two rows marked `⚠`: `512.0` wraps to `0.0` (`e4 = 15 → 16 & 0x0F = 0`), `8191.0` → `0.124969`. These are *model* predictions of the `[1s \|4e \|11m]` packing, not observations; no wire capture exercises them. | a captured packet with a large coordinate |
| 4 | **`9100–9399` sibling opcodes beyond `9101/9103`** | Vol 07 documents `235` S2C opcodes; the `9xxx` VSLobby band is the largest underexercised group, and several handlers are reached only through `vtable+160` dispatch, which makes the section-to-handler mapping weaker there. | per-handler read of the band |
| 5 | **`S2C 32118` telemetry** | Documented and proven **dead** (`949/949` call sites dead, `0` live). Correctly labelled; listed here so nobody builds server handling for it. | — (no action; keep dead) |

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
| Observer `9000/9002/9004/9008/9009` | **no opcode literals exist** | **low** → §4.2 |
| Branching / multi-schema offset arms | not verified per-arm | medium |

---

## 9. What this inventory does not claim

1. That the specification is complete. `42` opcodes still have at least one offset not located in a handler body; `886` of `939` sections have no mechanically re-derived offset.
2. That the doubtful items are wrong. §4 lists items whose evidence is *insufficient*, which is a different and weaker statement than "incorrect".
3. That "present in the binary" means "reached at runtime". `S2C 32118` is compiled-in and proven dead; `sub_5A4BE0` holds HackShield credentials with `0` callers. Presence validates transcription, not execution.
