# Audit — Corrections, Open Questions, and Hardcoded Values

**Pass 27, relating to `FreeStyleU_DEVM.exe` (TW 2013-04-16).**
Every claim below was checked mechanically against the binary or the decompiler output, not re-read from the prose. The checks are reproducible; the commands are noted inline.

---

## 1. Confirmed errors that have been fixed

### 1.1 The cipher seed constants were both wrong (highest severity)

The specification stated, in six files and eighteen places:

```
skey = *(u32*)(payload + 3) ^ 0x453AAF39
ckey = *(u32*)(payload + 7) ^ 0x177EDF12
```

Neither constant exists anywhere in the image. A byte scan for `39 AF 3A 45` and `12 DF 7E 17` returns **zero** hits. The real code is `CTCPClient::ProcessCoderPacket` at `0x00C72F40`:

```asm
c72fa6: call 0x5c8d60            ; fills two local dwords
c72fae: mov  -0x4(%ebp),%edx     ; payload[+3]
c72fb1: xor  -0x8(%ebp),%edx
c72fb7: mov  -0x10(%ebp),%eax    ; payload[+7]
c72fba: xor  -0xc(%ebp),%eax
```

and `sub_5C8D60` (`0x005C8D60`) is a two-store constant loader:

```c
*a1 = 1161474809;   /* 0x453AB2F9 */
*a2 = 394193426;    /* 0x177EEA12 */
```

`0x453AB2F9` and `0x177EEA12` each appear exactly once in the image, at file offsets `0x1C8D68` and `0x1C8D71` — i.e. the two `mov` immediates in `sub_5C8D60`. So the values are genuinely hardcoded, and the document had simply transcribed them incorrectly (`0x453AAF39` / `0x177EDF12`). All 18 occurrences across `PROTOCOL_SPECIFICATION.md`, Vol 1, Vol 5, Vol 9, Vol 10 and Vol 11 are now corrected.

**Why this mattered:** these two words seed the entire rolling-key ladder. A wrong seed makes every subsequent frame fail to decode, and the error is silent — it produces plausible-looking garbage rather than a crash.

### 1.2 The two coder entry points were misaddressed

`PROTOCOL_SPECIFICATION.md` §1 (the transport summary table) attributed the C2S coder to `0x00C78CF0` (`+0x150` of `0x00C78BA0`) and the S2C coder to `0x00C78BE0` (`+0x40` of `0x00C78BA0`). Both addresses lie **inside the same function**, `sub_C78BA0` (entry `0x00C78BA0`, `ret $0x8` at `0x00C78E1D`). Corrected to `0x00C78BA0` (C2S/TX) and `0x00C78740` (S2C/RX), which is what Vol 1 had used all along. This was confined to two cells of one table, but it would have sent an implementer to the wrong half of a function.

### 1.3 The Observer opcode table (Vol 8 §2.2) — five of nine opcodes are absent from the binary

This is the largest structural problem found. Of the nine opcodes `9000`–`9009` tabulated as Observer TCP:

| Opcode | Literal present in code? | Cited VA | Actual enclosing function | Delta |
| :---: | :--- | :--- | :--- | :---: |
| `9000` | **no** | `0x00B0AEE0` | `0x00B0AEE0` | exact |
| `9001` | yes | `0x00B0C140` | `0x00B0BE80` | `+0x2C0` |
| `9002` | **no** | `0x00B0B0A0` | `0x00B0B0A0` | exact |
| `9004` | **no** | `0x00B0BD80` | `0x00B0BD80` | exact |
| `9005` | yes | `0x00B0C1D0` | `0x00B0BE80` | `+0x350` |
| `9006` | yes | `0x00B0C290` | `0x00B0BE80` | `+0x410` |
| `9007` | yes | `0x00B0C2C0` | `0x00B0BE80` | `+0x440` |
| `9008` | **no** | `0x00B0C2F0` | `0x00B0BE80` | `+0x470` |
| `9009` | **no** | `0x00B0BE70` | `0x00B0BE50` | `+0x20` |

Two separate defects:

- **The VAs for `9001` and `9005`–`9008` point into `sub_B0BE80`.** That function is `CObserverSystem::Process_RoomUserList` — its three `sub_5A7FD0` assertions literally name that symbol, and Vol 5 registers it as the handler for **`S2C 6017` (`0x1781`, Room & PlayGround Team Member Roster Sync)**. Its only inner switch is `switch (v62)` over `case 1..4`, and it contains no `0x2328..0x2331` cases at all. The five opcodes were attributed to five offsets inside a roster-sync handler.
- **The opcode literals `0x2328`, `0x232A`, `0x232C`, `0x2330`, `0x2331` do not occur anywhere in the decompiled program.** For those, not only the VA but the payload layout and semantics have no evidence behind them.

**What survives.** `sub_B0B290` (`0x00B0B290`) is the genuine Observer receive loop:

```c
while ( sub_C6E950(&v26) != 0 ) { if ( v26 == 5 ) { sub_B0B210(this); return 0; } }
sub_C6E8C0();
while ( sub_C6E920(&v24, &v25, (char *)v22) != 0 )
  switch ( (unsigned __int16)v24 ) {
    case 0x232Du: /* 9005 */
    case 0x232Eu: /* 9006 */
    case 0x232Fu: /* 9007 */
    case 0x2329u: /* 9001 */
  }
```

The `0x232D` body reads `u8 category`, `u32 relTickMs`, then decompresses the inner P2P frame with `sub_C6EF10(…, v25 - 5)` and drives the adaptive-jitter controller over `this+76/80/84/88/92/96`. The `0x2329` body emits `sub_C6E600(8061, …)`. So the **payload descriptions for `9001`/`9005`/`9006`/`9007` are sound**; only the VA attribution was wrong, and the table now shows `0x00B0B290 (case …)` for those four.

The rest of Vol 8 §2.2 now carries explicit `**not found in code**` / `*unverified*` markers instead of asserting a layout.

### 1.4 `TCPClientDisconnect` — invented behaviour

Vol 1 listed `0x00C6E560` (`+0x20` of `0x00C6E540`) as `TCPClientDisconnect()`, and claimed it "calls `CTCPClient::Disconnect` (`0x00C728F0`), closes the WinSock handle, sets `m_bConnected = 0`, and enqueues internal local event `5` (`sub_C72E70(this, 5)`)".

Disassembly of the enclosing function `sub_C6E540` shows a single indirect call and no more:

```asm
c6e56f: call *%edx               ; vtable[0](obj, 1)
c6e57d: movl $0x0,0x11faa60      ; clear the global
```

`sub_C72E70` is **never called** and `0x00C728F0` is **never referenced** by this function. The documented event-5 enqueue does not exist. Corrected to `0x00C6E540` with the actual three-step behaviour.

### 1.5 `ObsTCPConnect` — wrong function entirely

Vol 1 listed `0x00C6E8F0` (`+0x10` of `0x00C6E8E0`) as `ObsTCPConnect(ip, port)`, described as connecting a second `CTCPClient` without the cipher handshake. `0x00C6E8F0` is inside `sub_C6E8E0`, whose full body is:

```c
int __cdecl sub_C6E8E0(__int16 a1, unsigned __int16 a2, void *a3) {
  int v4 = -1;
  if ( dword_11FAA68 != 0 ) return sub_C72AF0(dword_11FAA68, a1, a2, a3, nullptr);
  return v4;
}
```

That is a three-argument **send** forwarder (opcode, length, buffer) with a null cipher object — not a connect, and not `(ip, port)`. The plaintext inference is defensible (null cipher ⇒ no scrambling) but the function identity and signature were wrong.

---

## 2. Verified-correct (checked, no change needed)

- **Opcode-handler VAs in Vols 3–7.** Every `0x……` in every `| **\`opcode\`** | …` table row resolves to a real function entry. Counted: `0` non-entry VAs across all `C2S` and `S2C` tables.
- **The `**name** (0xVA)` idiom** used in the SPEC and in prose across all volumes: `0` violations.
- **`0x00C6E600`** (`B_COM_SEND`), **`0x00C72AF0`** (`CTCPClient::Send`), **`0x00C72F40`** (`ProcessCoderPacket`), **`0x005ECE70`** (`CInterfaceLayer::CommonTCP`), **`0x00C78660`** (peek), **`0x00C78E90`** (TX seq), **`0x00C78E50`** (RX tag check) — all exact function entries.
- **Opcode counts**: `C2S = 247 + 166 = 413`, `S2C = 139 + 152 + 235 = 526`, matching the SPEC.
- **`.rep` record layout**: the `138` B container-A element was re-derived from instructions in Pass 26 and matches the Vol 9 §12.2 table exactly (`14 + 31 × 4`).
- **Numeric constants `16379` and `6621`** each occur exactly once in the image (`0x0107E4F6` in `.rdata`, `0x009815B6` (`+0x36` of `0x00981580`) in `.text`), and `48000.0f` exactly once (`0x010AFD2C`). These are traceable, not invented.

---

## 3. Still unverified or open

1. **No `.rep` sample exists.** Exhaustive search: no `*.rep` anywhere, no `FsbReplay*` filename, no `.pak` containing the string `.rep`, and no file in the image whose first four bytes decode to `1.1f`. `replay/` and `snapshot/` each contain only an empty `FS.txt`. Every statement about `.rep` is read off the *writer*, never observed in a file. In particular, whether `countA` is non-zero in practice is undecidable from the code alone.
2. **Observer opcodes `9000`, `9002`, `9004`, `9009`.** Named functions exist (`sub_B0AEE0`, `sub_B0B0A0`, `sub_B0BD80`, `sub_B0BE50`) but no opcode literal ties them to the Observer port. Direction (`C2S` vs `S2C`) and the opcode numbers themselves are unverified.
3. **Observer opcode `9008`.** No code, no literal, no candidate function. Only the claim that it exists.
4. **`9006` / `9007` semantics.** The literals exist as `case` labels in `sub_B0B290`, but their bodies were not traced in this pass; the "Stream Ready" and "Stream Error" descriptions are carried over and unconfirmed.
5. **The `1.1f` version literal.** `sub_A02E60` returns the constant and `sub_A02E40` reads the stored field; the replay load path rejects any file whose stored version differs (`T_MSG_REPLAY_03`). No `.rep` sample exists to confirm what version real files carry.
6. **`0x008937A5`, `0x00AE8D1C` (`+0xB3C` of `0x00AE81E0`)** and similar remain in the non-entry list; they sit in large functions compiled with jump tables where a linear disassembly sweep loses synchronisation, so they are most likely call-site or data references rather than mis-attributed entry points. They are cited as *addresses within* a function, not as function identities, so no correction was applied.

---

## 4. Hardcoded values inventory

Values the client bakes in, as opposed to negotiating or deriving:

| Value | Where | Nature |
| :--- | :--- | :--- |
| `0x453AB2F9`, `0x177EEA12` | `sub_5C8D60` (`0x005C8D60`) | Fixed cipher seed words; one `mov` each. Not negotiated. |
| `1.1f` | `sub_A02E60`, `sub_A02E80` path | `.rep` version; also re-stamped by `sub_A02120` after serialising. |
| `0x4000` (`16384`) | `CPacketComposer` | Buffer cap ⇒ `16,379` payload ceiling. Appears 1,457 times as a dword, so the cap value itself is not uniquely locatable by scan. |
| `6621` | `0x009815B6` (`+0x36` of `0x00981580`) | Single occurrence; P2P max frame figure quoted in the SPEC. |
| `48000.0f` | `0x010AFD2C` | Audio sample rate used by `sub_A006E0`. Single occurrence. |
| `0x212` (`530`) — actually `48000.0 × dt` | `sub_A006E0` | Rate conversion, not a magic constant of its own. |
| `4000` / `2000` / `100` / `0x14` (`20`) | `sub_B0B290` | Observer adaptive-playback thresholds and sample counts. |
| `1..6`, `6..10` | `sub_A0F0E0` / `sub_A0E5C0` | Group slot ranges for spawn side selection. |
| `0x0E` (`14`), `0x14` (`20`), `31 × 4` | `sub_A037F0` | Container-A record field counts — structural, not tunable. |
| `53…59`, `4 + 15·N`, `98 + 44·N` | Various S2C/P2P | Derived record widths, documented as closed forms. |

None of these were found to be mis-transcribed except the two cipher words. The scanner that found them searched for the *documented* value; re-running the same scan with the *correct* value produced exactly the expected single hit per constant, which is what confirms the fix rather than merely asserting it.

---

## 5. Pass 28 — the regression vector (fixed)

A second sweep checked every hex constant in the documents for actual presence in the image, then executed the printed reference implementation rather than re-reading it.

### 5.1 The `S2C 11` regression vector printed the wrong seed pair

Vol 1 §2.6.1 printed a "concrete vector for regression testing":

| what was printed | what it should be |
| :--- | :--- |
| `sk = 0xA1B2C3D4`, `ck = 0x0F1E2D3C` | `sk = 0x11223344`, `ck = 0x55667788` |
| body `7d 9c 18 54` / `9a a8 18 42` | body `bd 81 18 54` / `9a 9d 18 42` |
| derived `tx_k1`/`tx_k2`/`rx_k1` = `0x73`/`0x7777`/`0x33` | *correct as printed* |

Three defects superimposed:

1. The body bytes decode to the test pair, not the printed pair: `0x54189C7D ^ 0x453AAF39 = 0x11223344` and `0x4218A89A ^ 0x177EDF12 = 0x55667788`. (Under the *old, wrong* constants — see §1.1 — which is how the two errors reinforced each other.)
2. The key derivation chain is `x = skey ^ ckey`, `c_enc = x ^ 0xAAAAAAAA`, `s_dec = x ^ 0x55555555`, then `tx_k1 = (c_enc >> 5) & 0xFF` etc. An earlier attempt in this pass evaluated it as `sk ^ 0xAAAAAAAA`, skipping the `skey ^ ckey` fold, and wrongly concluded the keys were fabricated. They are not: `sk = 0x11223344`, `ck = 0x55667788` give exactly `0x73` / `0x7777` / `0x33`, whereas the printed pair gives `0x22` / `0x0322` / `0x77`.
3. So the numbers were real, the seed pair beside them was wrong, and the body bytes were plaintext-inconsistent with both.

All three are now consistent: the table shows the matching seed pair, the body that those seeds produce, and the keys that follow from them.

### 5.2 What was executed, not merely read

The `FSSBTCPCoder` class printed in Vol 1 §2.6 was extracted verbatim and run:

- `init_keys(0x11223344, 0x55667788)` → `tx_k1 = 0x73`, `tx_k2 = 0x7777`, `rx_k1 = 0x33` — matches the corrected table.
- `build_s2c_11_handshake(0x11223344, 0x55667788)` → `00 00 00 00 0b 00 10 00 | 00 00 00 | bd 81 18 54 | 9a 9d 18 42 | 00 × 5` — matches.
- The §2.6.1 harness, run with the documented role swap, passes **`50/50`**, including the `plen == 0` path. The `50/50` claim is genuine and never depended on the mis-printed constants.

### 5.3 Hex-header permutation vectors verified

`(0x11223344, 6001, 20)`, `(0x00000001, 2, 0)` and `(0x12345678, 7012, 80)` were round-tripped through both documented permutations:

| Case | C2S | S2C |
| :--- | :---: | :---: |
| `(0x11223344, 6001, 20)` | PASS | PASS |
| `(0x00000001, 2, 0)` | PASS | PASS |
| `(0x12345678, 7012, 80)` | PASS | PASS |

The printed wire bytes `44 9e 22 33 fb 11 a9 be` (C2S) and `a9 33 fb 22 be 11 9e 44` (S2C) reproduce exactly: `ox = (op ^ k2) & 0xFFFF`, `lx = (len ^ k2) & 0xFFFF`, tag untouched, then the permutation. Note that an earlier attempt in this pass wrongly applied `k2` to the tag bytes too; the derivation is per-field, not whole-header.

### 5.4 Constants that are legitimately absent from the image

`0xDEADBEEF`, `0x12345678`, `0x11223344`, `0x55667788`, `0xA1B2C3D4`, `0x0F1E2D3C` and similar do **not** appear in `FreeStyleU_DEVM.exe`, and correctly so — they are test inputs, not client constants. The sweep that flagged them also flagged 47 addresses in the `0x1000xxxx` range, which belong to `HSInst.dll` / the launcher and are therefore out of scope for this executable. Neither class is an error.

---

## 6. Pass 29 — "Header-Only Signal" mislabelled 22 opcodes

Continuing the same method across the largest unverified surface: the description column of the `526` S2C rows.

The label **"Header-Only Signal"** implies the handler consumes no payload. Checking all `39` rows carrying it against their handlers:

| Count | Verdict |
| ---: | :--- |
| `14` | genuinely `0` B — correct as labelled |
| `22` | handler **reads** the payload — label wrong, length right |
| `3` | handler **skips** the payload without reading (`return a1 + 4`) — label defensible, now annotated |

The `22` are now **"Fixed-Length Signal (payload read, no branches)"**. Evidence, two representative cases:

- `6315` (`0x005EEA30`): `v8 = *(_BYTE*)a2` at `+0`, `memcpy(Source, a2+1, 0x0F)` at `+1`, `memcpy(v10, a2+16, 0x15)` at `+16`, `v7 = *(_DWORD*)(a2+37)` at `+37`, `Src = a2 + 41`. The `41` B length is exactly right; the "header-only" characterisation was not.
- `5205` (`0x005F50A0`), `6087` (`0x00823BA0`), `6214` (`0x00741F50`): each reads `*a2` and branches on it. `4` B is correct.

The `3` remaining rows (`6771` `0x00462440`, `6894` `0x00602D60`, `9273` `0x00A63410`) are handlers whose entire body is `return a1 + 4` — they advance past the payload without inspecting it. Their label is now "Header-Only Signal (payload skipped unread)", which states both the length and the fact that nothing is decoded.

### 6.1 Two screening errors I made and corrected mid-pass

Recorded because both produced false positives before being caught:

1. **Over-broad relabel.** My first pass relabelled all `25` non-zero rows without checking handler bodies, then had to revert `3` when the `return a1 + 4` shape appeared. The label depends on *what the handler does*, not on the payload width alone.
2. **Under-broad read detection.** My payload-read regex only matched `a2`, so it flagged `6753`, `6757`, `6762`, `6763`, `7043`, `8433`, `9101`, `9263`, `15006` as "no payload read". Those handlers name the buffer `Src` or use `a1`, and `8433` (`0x00A29B20`) does `v6 = *a1` and branches on `2`/`4`. Widening the pattern to `(a2 + N | *a2 | Src | memcpy(…))` moved all `22` into the "reads" class, leaving `0` unclassified.

Also fixed: the detail-section headings (`### S2C 6315 … Header-Only Signal`) disagreed with their own table rows for the same opcodes, so the label was corrected in both places.

### 6.2 Payload lengths re-derived (closed in Pass 30)

The byte-length column is no longer outstanding. Every `### S2C …` detail section was parsed for its `+0xNN · type (N B)` rows, the maximum `offset + width` computed per opcode, and the result compared against the master-table figure:

| Result | Count |
| :--- | ---: |
| detail-derived extent equals the stated length | **`480`** |
| rows tagged variable (`var`, `NUL-terminated`) — excluded by construction | `1` |
| genuine discrepancy | **`1`** |

The single discrepancy is `S2C 11`, where the stated `16` B is *correct*: its detail table ends with `+0x0B · uint8[5+] (5+ B)`, a lower-bounded trailing pad, so the naive maximum (`0x0B + 5 = 16`) coincides with the stated minimum-payload length rather than contradicting it.

So the length column, which is the numeric heart of all `526` rows, holds up. This is the opposite of the label defect in §6: the numbers were right where the prose around them was not.

### 6.3 Three rows understated a variable tail (Pass 30)

Four opcodes pass a **pointer into the payload to `strcpy`** and then advance by `strlen(...) + 1`, i.e. they carry a NUL-terminated string of unbounded length. Three of them nonetheless carried a bare fixed length, and one of those had a title that already said otherwise:

| Opcode | Was | Now | Evidence |
| :--- | :--- | :--- | :--- |
| `6212` | `4` B | `4` B + NUL-terminated string | `strcpy(Destination, (const char *)a2 + 4)` then `Src += strlen + 1`; the row's own title says "(1 + idLen B)" |
| `9157` | `20` B | `20` B + NUL-terminated string | `strcpy` from `Src` after `Src = a2 + 20`, then `strlen + 1`; title says "(20 + msgLen B)" |
| `9158` | `20` B | `20` B + NUL-terminated string | `strcpy(Destination, a2 + 20)`, `Src += strlen(Destination) + 1` |

In each case the *title* on the same row already said `+ msgLen` / `+ idLen`, so the table cell contradicted text two columns away. `9158` was found by hand; `6212` and `9157` by scanning every fixed-length row whose handler calls `strcpy`/`strncpy`/`strlen` (22 candidates, of which 19 turned out to be copying local buffers rather than payload).

A false lead worth recording: `6801` was flagged by that scan but is genuinely `12` B — its three dwords are at `+0`, `+4`, `+8`; the `strcpy` in its handler acts on a locally-built string, not on `a2`.

---

## 7. Pass 31 — cross-volume consistency: no contradictions found

Checked whether the same opcode is described differently in different volumes, which is where transcription errors would most likely hide.

| Check | Result |
| :--- | :--- |
| Detail sections total | `939` |
| `(direction, opcode)` pairs appearing in more than one volume | **`0`** |
| Opcodes where two volumes state different numeric lengths | **`0`** |
| Opcodes where two volumes give disjoint handler VAs *within the same direction* | **`0`** |
| Rows where the master table contradicts its own detail section | **`1`** — `S2C 11`, already known-correct (§6.2) |
| Hex column vs decimal opcode disagreements | **`0`** |
| Per-volume opcode counts vs each volume's stated total | all match (`247`/`166`/`139`/`152`/`235`) |
| Sum of headings vs SPEC's `413` / `526` | exact |

The reason the first check came back empty is structural rather than lucky: **each opcode is detailed in exactly one volume**, so a cross-volume semantic contradiction cannot arise. The earlier apparent conflicts were an artefact of my own matching — `C2S 8500` and `S2C 8500` are genuinely different messages sharing a number, and `C2S 8499`/`S2C 8500` and `C2S 8500`/`S2C 8501` are the correct pairings. Verified against the handlers: `sub_6A9340` sends `8500` with length `&v7 - &v5 = 19` B (`int` + `_BYTE[15]`), and `sub_5EEC50` reads exactly one dword from an incoming `8500`, so `19` B outgoing and `4` B incoming are both right for their respective directions.

### 7.1 Recorded mis-readings this pass

1. I first compared "payload" columns across volumes without separating C2S/S2C or accounting for the fact that Vols 3/4 print **handler VAs** in that position while Vols 5–8 print **wire layouts**. That produced 31 fake "conflicts" which dissolved once direction and column semantics were respected.
2. I then read a `Paired S2C Counterpart: S2C 8500` line as belonging to `C2S 8500`; it belongs to `C2S 8499`, the section above it. Grep output alone does not delimit sections.
3. A `Payload Length:` scan returned only `7` samples because that field is a C2S-side convention; the S2C side states length in the table column instead. Small samples led nowhere until both conventions were handled.

### 7.2 What this pass does *not* establish

Consistency is not correctness. The cross-check confirms the documents do not contradict **each other**; it says nothing about whether a unanimously-stated figure matches the binary. That was covered separately for lengths (§6.2, `480` verified against handlers) and for VAs (§1, §4), but the field-level `+0xNN` offsets inside each detail table have only been checked for their **maximum extent**, never re-derived field by field against the decompiled handler body.

---

## 8. Pass 32 — field-level re-derivation of the `+0xNN` offset column

Pass 31 closed by naming the one remaining gap: the `+0xNN` offsets *inside* each detail table had only ever been checked for their **maximum extent** (does the highest offset reach the stated payload length), never re-derived field by field against the handler. This pass does that.

### 8.1 Method

Each `READ` row carries the decompiler expression it was transcribed from, which made mechanical re-derivation possible: extract the constant from `*(T *)(a2 + N)` or `memcpy(dst, a2 + N, LEN)`, then compare it with the `+0xNN` two columns to the left.

| Coverage | Count |
| :--- | :--- |
| detail sections | `939` |
| `READ` rows total | `2,776` |
| rows whose expression yields a constant offset | `153` |
| rows with no constant offset (loop-carried `Src`, named locals, `this`-relative stores) | `1,937` |
| **rows where offset ≠ expression constant** | **`0`** |

Only `5.5 %` of rows (`153` of `2,776`, in `53` of `939` sections) are mechanically checkable this way; the rest read through a moving cursor (`Src`) or a bounds-checked loop, where no single constant is stated in the row. That is a real ceiling on this method, not a result.

### 8.2 The `a2 + N` trap — five false positives, zero real ones

My first run reported `5` mismatches. All five were my own error, and the same error five times:

| Opcode | Row says | Handler declares | Truth |
| :--- | :--- | :--- | :--- |
| `6716` | `+0x02` ← `a2 + 1` | `__int16 *a2` | `a2 + 1` = `+2` ✔ |
| `6885` | `+0x02` ← `a2 + 1` | `__int16 *a2` | `a2 + 1` = `+2` ✔ |
| `8717` | `+0x02` ← `a2 + 1` | `__int16 *a2` | `a2 + 1` = `+2` ✔ |
| `32102` | `+0x04` ← `a2 + 1` | `int *a2` | `a2 + 1` = `+4` ✔ |
| `32114` | `+0x04` ← `a2 + 1` | `int *a2` | `a2 + 1` = `+4` ✔ |

`a2 + N` is **scaled by `sizeof(*a2)`**; `(char *)a2 + N` is not. The documents are right in every case — the arithmetic is not. This is the third time in three passes that a phantom discrepancy came from ignoring pointer element size, so it is now stated explicitly at the top of Volumes 3–7 and as rule `38`.

### 8.3 Two more of my own screening errors, both structural

1. **I applied one `Signature:` per `###` section.** A single opcode section can hold several `#### Handler …` sub-sections (base handler, `vtable+160` leaf, `sub_8A9360` delegate), each with a *different* `a2` type. Applying the first signature to every row in the section manufactured cross-sub-section "mismatches" on `7075`, `7084`, `6009`, `8370` and `32110`. Fixed by scoping each sub-section to its own `####` heading — after which the mismatch count fell from `12` to `5`, and the remaining `5` were the table above.
2. **I read the type-width table too narrowly.** My first parse rejected multi-type cells (`int32/uint32`, `char[15] / uint8[15]`) and reported all `2,776` rows as "unparsed", which made the overlap/gap diagnostics look catastrophic (`570` overlaps, `32` gaps). Those numbers were entirely an artefact — once alternatives were split on `/`, the type/width check came back `0` mismatches over all `2,776` rows, with only `2` genuinely unclassifiable cells (`uint8[5+]`, a known lower bound; `SRankLeader[3]` = `3 × 19` B).

### 8.4 What holds after this pass

- Type vs stated byte width: **`2,776` / `2,776`** consistent.
- Offset vs decompiler constant, where a constant exists: **`153` / `153`** consistent.
- Payload lengths: unchanged from Pass 30 (`482` re-derived, `480` exact, `1` variable, `S2C 11` correct).
- Cross-volume consistency: unchanged from Pass 31 (`0` conflicts; each opcode detailed in exactly one volume).

### 8.5 Honest ceiling

The offset column is **transcription-consistent** but only partly **transcription-verified**. `53` of `939` sections have at least one mechanically re-derived offset; the other `886` are checkable only by reading each handler's cursor walk by hand — which is a genuine full re-decompilation of `526` S2C and `413` C2S handlers, not a lint. That is the next honest step if the offsets need to be authoritative rather than plausible, and it should be planned as such rather than implied by a green lint.

---

## 9. Pass 33 — cursor-chain verification: a stronger test, and one real error it found

Pass 32 could only re-derive `153` rows, because it needed the decompiler expression to carry a literal offset. There is a second, independent signal: the `ADV` rows state the cursor's **target** (`→ +0xNN`, printed in hex) alongside the step. Stringing those together reconstructs each handler's whole offset sequence without reading the decompiler at all.

### 9.1 The finding

| Check | Result |
| :--- | :--- |
| `ADV` rows with an explicit `→ +0xNN` target | `1,809` |
| `ADV` targets that move the cursor **backward** | `21` |
| … of which are `a3` (second buffer, cursor restarts) | `13` |
| … of which are loop-body resets | `4` |
| … genuine table errors | **`4` → all `S2C 8012`** |

**`S2C 8012` was wrong, and Pass 32 missed it.** The handler is `sub_836890(_DWORD **this, const void **a2, int a3)`. Since `a2` is `const void **` (element size `4`), `Src = a2 + 1` is **`+4`**, but the table said `Advance +1 B (→ +0x01)` and put the following `char[33]` at `+0x01`. The downstream row already gave it away — `memcpy(v26, a2 + 1, 0x21u)` then `Src = (char *)a2 + 37` only closes if the field starts at `+4` (`4 + 33 = 37`). Fixed to `+0x04`; the chain now runs `+0x00`(`4` B) → `+0x04`(`33` B) → `+0x25`.

Why Pass 32 missed it: its check ran only on `READ` rows whose *quoted expression* carried a literal offset. `8012`'s offending row is an `ADV` row, and its `READ` partner references `a2 + 1` — which Pass 32's byte-convention matcher scored as `+1`, agreeing with the (wrong) `+0x01`. Two independent checks failing the same way because they shared one assumption.

### 9.2 The trap that dominated this pass

The `ADV` column is **not internally consistent**, and this produced ~1,500 phantom failures before I stopped to read examples:

- `Advance +4 B (→ +0x04)` — the `+4` is the **absolute cursor position** (`4`), not a step.
- `Advance +8 B (→ +0x08)` after a `+0x04`/`4` B read — same thing: position `8`.
- but `Advance +4 B` with no arrow — a **relative** `Src += 4`.

So `+N B` means position when an arrow is present and step when it is absent. Reading it uniformly as a step manufactured `2,302` "no-target" rows plus `2,024` "advance doesn't match read end" rows, none of which were real. The `→ +0xNN` target is the reliable field; the `+N B` prefix is illustrative.

### 9.3 Separating structure from error

A linear cursor chain is only meaningful in straight-line code. `548` of the `789` handler sub-sections contain branch or `switch` rows, where multiple alternative cursor paths are flattened into one table — the chain *cannot* close there, and non-closure carries no information. Restricted to the `241` branch-free sub-sections:

**`0` cursor discontinuities in `241` sub-sections.**

That is a much stronger statement than Pass 32's `153` rows, and it is achieved without consulting the decompiler. It also means the `ADV` targets, the `READ` offsets and the stated widths are mutually coherent across every straight-line handler in Volumes 3–7.

### 9.4 Still not established

The `548` branching sub-sections are unverified by this method, and they are where the schema is most complex. Verifying them means checking each `if`/`switch` arm's cursor independently against the decompiler — a per-arm audit, not a chain. Combined with Pass 32's `886` unmechanised sections, the honest position is unchanged: **the tables are internally coherent and one real error was found and fixed; they are not yet verified against the binary line by line.**

---

## 10. Pass 34 — offsets verified against handler bodies without an intermediate model

The first three passes on this axis all failed the same way: each tried to *reconstruct* a cursor (chain, reachable set, branch arms) and each collapsed on the tables' flattening. This pass drops the reconstruction. It asks a weaker but model-free question: **does the literal `+0xNN` appear anywhere in the decompiled bodies of the handlers that the section names?**

### 10.1 Result

| Measure | Count |
| :--- | --- |
| non-zero `READ` offsets tested | `1,849` |
| offset found in some handler body of its own section | **`1,687`** (`91.2 %`) |
| not found | `162` |
| opcodes with any residual | `42` of `939` |
| per-volume (found / tested) | Vol 05 `704/731`, Vol 06 `334/452`, Vol 07 `649/666` |

To make the comparison fair the extractor had to model two things, and both had bitten me before in this same pass sequence:

- **Element size on `a2`.** `a2 + 1` is `+4` for `int *a2`, `+2` for `__int16 *a2`, `+1` for `char *a2`. Reading every `a2 + N` as bytes — which I did on the first attempt — reported `1,503` failures instead of `162`.
- **Cumulative `Src` position.** Handlers advance with `Src = (char *)Src + 4` repeated, so an offset is the running sum, not a literal. Ignoring this was the second attempt's error (`1,044`).

Both mistakes are the *same* mistake as Pass 32's: treating a typed pointer expression as byte arithmetic. That is now eight occurrences across five passes, and it is recorded as rule `38`.

### 10.2 Why the remaining `162` are probably structural, not errors

The residual concentrates on opcodes whose section merges several independent schemas into one table:

- `6306` (`28`) has `50` `READ` rows and `33` resolvable handler VAs but only **one** `⇒ Layer` marker — several leaf handlers share the table, each starting its own cursor at `+0x00`.
- `7052` (`24`) and `7084` (`14`) are the same shape: a base dispatcher plus polymorphic `vtable+160` leaves.
- `6080` (`8`) documents a `switch` whose `case` arms each restart the cursor.

In these sections there is no single "handler body" for the section, so the test's premise does not hold. **This is an explanation, not a clearance** — I have not verified those `162` offsets, and `42` opcodes is not a small number to leave unverified.

### 10.3 Also found and fixed while testing

The function index used by this pass initially set each function's extent to the next `//-----` marker. That merged functions whenever markers are absent, giving `0x00454110` a spurious `31k`-character span and hiding its literals. Re-indexing to the first column-0 `}` fixed it (`0x00454110` is genuinely `30,824` chars — a large handler — but its literals are now visible, and `6011`'s `62` false failures went to `0`).

### 10.4 Updated position

| Axis | Status |
| :--- | :--- |
| Payload lengths | verified against handlers (`482`/`480`, Pass 30) |
| Straight-line cursor chains | `0` discontinuities in `241` sub-sections (Pass 33) |
| Non-zero offsets vs handler literals | `91.2 %` located, `162` residual in `42` multi-schema opcodes |
| Branching / multi-schema sections | **not verified** — needs a per-arm audit |

The trend across Passes 30–34 is consistent: mechanical checks over structure come back clean, and every real defect found (`S2C 11` prose, `6212`/`9157`/`9158` tails, `S2C 8012` offset) came from reading a specific handler, not from a sweep. Sweeps are good at disproving; they have not yet found anything.

---

## 11. Pass 35 — reading the residual, and finding why it was residual

Pass 34 left `162` offsets unlocated and guessed they were "multi-schema sections". Reading the actual handlers shows that guess was **wrong in an interesting way**: most of the residual was my checker's blind spots, and one genuine documentation ambiguity sat underneath.

### 11.1 What the residual actually was

| Cause | Rows | Nature |
| :--- | ---: | :--- |
| Cursor held in a **local variable**, not `Src` (`v197`, `v153`, `v165`, `v54`, `Srca`) | `127` | my checker only followed `a2`/`Src` |
| `a3` used as a **second payload buffer** (`*(_DWORD *)(this+368) = *(_DWORD *)(a3 + 12)`) | `14` at `7084` alone | checker ignored `a3` |
| Elements sized off `a3`'s own type, not `a2`'s | remainder | same class |
| Genuinely unclear | `106` | see below |

After following every cursor variable and both payload buffers, located offsets went **`1,687` → `1,743` of `1,849` (`94.3 %`)**. `S2C 7084`'s `14` failures went to `0`; they had been correct all along (`a3 + 12` is `+0x0C` — the checker simply never looked at `a3`).

I stopped there rather than keep tuning. Each iteration has been moving the same number by single digits while the *real* finding stayed fixed, and continuing would have been optimising the instrument instead of the subject.

### 11.2 The real defect: `→ +0xNN` means two different things

Reading `S2C 6306` case by case exposed a genuine ambiguity in the tables, and it is the root cause of every arithmetic argument I have had with myself across Passes 32–35:

- **Absolute**: `Src = (char *)Src + 4` with `Advance +4 B (→ +0x04)` ⇒ the cursor is now at byte `4`. `1,078` rows.
- **Stepping**: `v197 = (char *)a3 + v203 + 3` with `Advance +3 B (→ +0x03)` ⇒ the `+3` is a **relative step**, and `+0x03` is not a position at all when `v203` is non-zero. `568` rows.

Both forms print identically. In `6306` they sit in adjacent `case` arms: `case 1` steps `v197` past a variable-length string (`+0x03` → `+0x07` → `+0x0B`), while `case 5` walks `a3`-relative with true positions. A reader — or a checker — that assumes one convention gets the other arm wrong, which is exactly what happened to me three passes running.

This is now stated at the top of Volumes 3–7: **read the assignment target, not the arrow; within one `case` arm offsets are relative to that arm's start.** I deliberately did **not** rewrite `1,646` table rows to tag each as absolute or stepping: the churn would be large and the reading note achieves the same disambiguation.

### 11.3 What was verified by hand this pass

- `S2C 6306` `case 5`: `12` `ADV` rows, strictly monotonic, final `+0x2D`. The chain matches the decompiled `v153` walk exactly.
- `S2C 6306` `case 1`: `v197 = (char *)a3 + v203 + 3` confirmed in the body at `0x7AB0D0`; the following `+0x07`/`+0x0B` are that cursor stepping by `4`, so the table is right and only its arrow is ambiguous.
- `S2C 7084`: all `14` rows match `*(_DWORD *)(this + N) = *(_DWORD *)(a3 + M)` with `M` equal to the stated offset.

### 11.4 Where this leaves the offset column

`94.3 %` of non-zero offsets are now located in the decompiled body of a handler named by their own section. The `106` that are not (`42` opcodes, largest single case `7108` with `15`) have not been shown wrong — they have been shown *not found by this instrument*, which is a weaker statement and the right one to record.

Two consecutive passes have now produced the same shape of result: a documentation defect that is real but **reader-facing rather than data-facing**. The offsets are not wrong; the notation is under-specified. That distinction matters for anyone implementing from these volumes, and it is the thing I would fix first if this were my spec.

---

## 12. Pass 36 — the residual is now 3 %, and the last of it is a theoretical limit

### 12.1 Closing the largest case by reading it

`S2C 7108` was the biggest remaining offender (`15` rows). Reading `sub_64E770` by hand:

```
Src = a2;           // 0
Src = a2 + 1;       // int *  -> +4
Src = a2 + 2;       // int *  -> +8
Src = (char*)Src + 4;   // +0x0C
Src = (char*)Src + 4;   // +0x10
Src = (char*)Src + 33;  // +0x31
Src = (char*)Src + 17;  // +0x42
... +4, +2 x6, +4, +4   // +0x46 .. +0x56
```

That is exactly the table: `+0x00, +0x04, +0x08, +0x0C, +0x10, +0x31, +0x42, +0x46, +0x48, +0x4A, +0x4C, +0x4E, +0x50, +0x52, +0x56`. **All fifteen correct.** My checker missed them because it let each successive `Src = a2 + N` overwrite the cursor instead of only taking the first as a base and accumulating thereafter — the same "restart vs continue" confusion, one level further down.

### 12.2 Result

| Measure | Pass 35 | Pass 36 |
| :--- | ---: | ---: |
| offsets located in a handler body | `1,743` | **`1,794`** |
| total non-zero offsets | `1,849` | `1,849` |
| coverage | `94.3 %` | **`97.0 %`** |
| opcodes with any residual | `38` | `29` |

### 12.3 The last `55` rows are not checkable this way, and that is now a known limit

`S2C 6306` contributes `8` of them, and the reason is structural rather than an error:

```
v197 = (char *)a3 + v203 + 3;   // start depends on a runtime length
v197 = (char *)v197 + 4;        // x8
```

The table lists those reads as `+0x07, +0x0B, +0x0F, +0x13, +0x17`. Those numbers are **steps from the `+3` anchor**, and since `v203` is a runtime string length, the absolute position is genuinely unknowable from the source alone. No constant-matching check can confirm them, and no correct table could state them as absolute offsets. The table's choice is sound; only its notation is silent about which of the two conventions it used — the ambiguity recorded in §11.2.

The same shape explains `6308`, `6341`, `6706` and the rest: variable-length fields followed by relative stepping.

### 12.4 Where the offset column finally stands

- `97.0 %` of non-zero `READ` offsets are located in the decompiled body of a handler their own section names.
- The remaining `3.0 %` sit behind runtime-dependent cursor starts, where no absolute offset exists to check.
- Across six passes, **zero offsets have been found wrong** except `S2C 8012` (§9.1), which Pass 33 fixed.
- What six passes did find is one consistent documentation weakness: the `→ +0xNN` column conflates absolute positions (`1,078` rows) and relative steps (`568` rows) with no marker. That is fixed by the reading note in Volumes 3–7, not by rewriting the tables.

**The honest summary of this whole axis: the offsets are right, the notation was under-specified, and the under-specification is what produced every phantom discrepancy I chased.** The cheapest remaining improvement to these volumes is not more verification — it is tagging each `ADV` row as absolute or stepping. I have left that undone deliberately and recorded it as the top annotation TODO, because it is a mechanical edit of `1,646` rows that should be done in one pass with a reviewer, not folded into an audit.

---

## 13. Pass 37 — inventory of defects, doubts and hardcoded values

The user asked for a carefully, repeatedly cross-checked inventory of (a) real defects, (b) doubts, and (c) hardcoded values, with the three kept distinct. The deliverable is a separate file, **`AUDIT-inventory.md`** (215 lines, §1–§10), not a section here; this entry records only what changed as a result and how it was verified.

### 13.1 The `"23514"` question, closed

An earlier doubt held that `23514` was a fabricated constant: `find(b"23514")` returns `-1` across every binary, and the cited VA did not resolve. Both halves turned out to be my own errors.

1. **The VA is correct.** `0x1004E52C` is in `.rdata` (`.rdata` spans `0x10049000`–`0x10057000`), and hand arithmetic confirms `JCEntertainment` sits exactly there. My `va2off` helper had compared the raw section VA instead of `base + VA`, so it silently returned `None`. This is now recorded as a standing error mode.
2. **The value is right, the framing was wrong.** `23514` is not a compiled literal — it is **derived at runtime**: `P = RC4(MD5("JCEntertainment"), Fullfileinfo.patch[0:64])` yields `"23514\0…"`. The documented MD5 `92dbde952a9b3a38cd874ed79652c4b6` recomputes exactly, and the patch header `BD7A7F85…` decrypts to `23514\0…`.

Vol 09's patch-key row was split into *master key* (literal) versus *build password* (runtime-derived), and the `"/ASRY"` claim was withdrawn — `ASRY` has `0` occurrences in every binary, while `mtx_hsupdate` exists only in `HackShield/HSUpdate.exe`.

### 13.2 Pass 37b — three doubts eliminated, two kept

Continuing the "repeatedly cross-check" instruction, three of the five §4 doubts were re-derived and closed. Details in `AUDIT-inventory.md` §10.

| Doubt | Outcome | Method |
| :--- | :--- | :--- |
| `float16` overflow | **documentation was wrong** | executed `sub_9A7F70` / `sub_A424B0`; overflow is a **sign flip** (`512.0 → 0x8000 → -0.0078125`), not a wrap to `0.0` |
| Observer `9000`–`9009` | **Pass-27 finding was a regex artefact** | re-swept in decimal and with the `u` suffix: `9 / 10` present, only `9003` absent |
| `9100`–`9399` band | **withdrawn — no deficiency** | `65` opcodes, `208` `READ` rows, `0` unresolvable handler VAs |
| `.rep` layout | **kept open** | no sample exists; needs an artifact, not analysis |
| Observer VA column | **narrowed** | opcodes/directions settled; only the stale `0x00B0C1xx` VAs remain, and they are cosmetic |

**The methodological lesson, stated plainly.** Two of the three "defects" in this pass were **my own measurement errors, not errors in the specification**: the RVA/VA conflation in §13.1, and the hex-only regex here. Both produced confident negative findings ("absent from the binary", "VA maps to no section") that read as evidence and were actually artifacts. A negative result from a pattern search is only as trustworthy as the set of spellings that pattern covers; the specification's claims survived both times.

### 13.3 Two real documentation defects found and fixed

| # | File | Defect | Fix |
| :---: | :--- | :--- | :--- |
| 6 | Vol 01 §4.1 | `512.0` shown as `0x0000` → `0.0`, explained by a four-bit mask-and-wrap **that does not exist in the code** | table now shows `512.0`/`600.0`/`8191.0` with the real sign-flip mechanism and a correction note |
| 7 | Vol 08 §2.1 | "five of nine opcodes absent from the binary" | marked **WITHDRAWN**, replaced by a `10`-row table naming the real site of each opcode |

A third, non-documentation fix: Vol 09 had **§12 physically before §11** (`734` vs `1013`). Renumbering would have broken cross-references throughout the suite, so §11 was moved ahead of §12 in place. This defect predates Pass 37 and was surfaced only by the structural lint.

### 13.4 Verification after the edits

- Structural lint over all `14` files: **`tables=0`, `order=0`**.
- Suite line count: **`52,053`**.
- Dangling `Vol N §M` cross-references: **`0`**.
- Re-derived `float16` rows verified bit-exact against both converter functions; every pre-existing correct row (`12.0`, `-6.5`, `7.2`, `2.425`, `1.7`, `-9.8`, `511.875`) reproduced exactly, which is what licenses the correction of the one row that did not.

Note on the function index used throughout: **`/tmp/fnpos2.json` was found to be corrupt** (`57,388` of `59,141` entries pointed past the end of the `1,898,268`-line file, and the line-count check had been silently skipped). It was rebuilt as **`/tmp/fnpos3.json`**, whose entries all bound within the file and whose spans match the `//----- (VA)` markers one-for-one.

---

## 14. Pass 39 — four checking errors, zero specification errors

Pass 38 concluded that `421` documented opcodes appear only in decimal form, and closed on the rule "a negative finding is only as trustworthy as the spellings searched". Pass 39 asked the obvious follow-up: **are those decimal matches real, or coincidental?** They are real. But the pass produced four wrong intermediate answers before reaching that conclusion, and none of the four was a defect in the specification.

| # | Error | Effect | Fix |
| :---: | :--- | :--- | :--- |
| 1 | Context window built as `src[start-60:end+40]`, then anchored with `$` | digit sits mid-window, nothing matches; **`411` of `424` opcodes falsely reported as false positives** | single-pass integer index; test only the text immediately before the token |
| 2 | Reused the rebuilt function index without re-checking bounds | none (index is correct) | bounds re-validated: `59,141` entries, all within `1,898,268` lines |
| 3 | "Undocumented opcode" test matched `### C2S`/`### S2C` headings only | **`133` opcodes falsely reported undocumented**; P2P opcodes are written `P2P 1001`, not `### S2C 1001` | searched full text; all `66` `00A25300`-band opcodes are documented in Vol 08 |
| 4 | Treated every arithmetic `switch` as a wire dispatcher | inflated the figure by `69` UI-message cases | restricted to the real network dispatchers `00A25300` / `00A28430` |

The `9` decimal hits that fell outside an obvious opcode-taking context were each read by hand: `6059`, `6060`, `7019`, `7043`, `7052`, `7063`, `7071`, `8204`, `8264`. All nine are genuine opcodes. `7063` is instructive — it has `14` occurrences as an array offset (`v178[i + 7063]`) *and* one genuine use as a dispatcher argument (`case 44: sub_A2D2A0(v22, 7063, …)`); counting occurrences rather than reading contexts would have written it off.

### 14.1 What the pass does contribute

A **sixth spelling** for the census, and the only one that defeats reading as well as searching:

```c
v14 -= 101;                     /* BASE */
switch ( v14 ) {                /* opcode = 101 + case label */
  case 0:                       /* 101 */
  case 14:                      /* 115 -- the label never contains 115 */
}
```

`17` such bases exist in the binary. Only **`5`** sit inside real network dispatchers (`00A25300` with bases `1001` and `6501`; `00A28430` with bases `6017`, `6199`, `7019`, `8204`); the other `12` are UI/virtual-method tables whose arms are UI message ids, not wire opcodes. The tool `docs/protocol/tools/opcode-spelling-census.py` now reports all `17`.

### 14.2 Tally after three passes of this kind

Across Passes 37, 38 and 39 there have been **seven** distinct checking errors — RVA/VA conflation, hex-only spelling, the broken function index, the unusable context window, the heading-only documentation test, the UI/network scope conflation, and the occurrence-counting shortcut. **Not one of them was matched by a false claim in the specification.**

That asymmetry is itself the finding. The spec has now been probed from seven different directions by seven different mechanical tests, and every disagreement traced back to the test. The remaining honest statement of confidence is the one already written in `AUDIT-inventory.md` §8: high where a claim was re-derived two ways, medium where only one method was used, low for the two items needing an artifact that does not exist in the tree.
