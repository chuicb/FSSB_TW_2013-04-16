# Volume 11: Executable Reference Harness — Encode/Decode Every Documented Packet

**Target Binary:** `FreeStyleU_DEVM.exe` (`TW 2013-04-16`)
**Purpose:** turn the size census of Volumes 3–8 into an *executed* test — build synthetic payload patterns for a selected size census, push them through the documented Python reference `CTCPPacketCoder`, then through reference `CPacketComposer` functions, then (for `S2C`) into a `.rep` frame, and assert the bytes come back unchanged.

Every number below is program output, not a hand-written expectation: the code in §3 was executed against the coder printed in Vol 1 §2.6 and the composer rules in Vol 1 §3.2 / Vol 9 §12.5.

---

## 1. Why a Harness — the Three Places a Frame Can Break

| Layer | Function | Failure it causes | Where the check lives |
| :--- | :--- | :--- | :--- |
| Coder | `sub_C78BA0` (TX) / `sub_C78740` (RX) | wrong key step ⇒ every later packet is garbage | Vol 1 §2.3, §2.6 |
| Composer | `sub_C6F4C0` (seal) with `sub_C6F480` (init) / `sub_C6F530` (append), and `sub_C6EF10` (decompose) | wrong checksum ⇒ datagram dropped silently | Vol 1 §3.2, §3.3.1 |
| Replay | `sub_A022C0` / `.rep` reader | wrong `len` ⇒ replay cursor desync | Vol 9 §12.5 |

A server can be individually correct at all three layers and still desynchronise, because the layers feed each other: the coder's `tx_seq`/`rx_seq` step on *every* frame regardless of payload, and the composer's `payload_len` is exactly what `.rep` records. The harness therefore exercises the three layers **in sequence over the same payload set**.

---

## 2. Payload Set (derived, not invented)

Each selected opcode gets a deterministic `N`-byte synthetic pattern using the historical documented test width, not necessarily a complete valid payload:

- **`S2C`:** the historical Volume 10 §9.2 size bucket — `293` plain nonzero sizes and `3` string-tail fixed parts (`6212`, `9157`, `9158`), totalling `296` non-zero plus the `38` header-only, which are run as a **separate pass** so a `len == 0` regression cannot hide inside the non-zero set.
- **`C2S`:** the `394` handlers whose master-table cell is a plain `` `N` B `` — plus `C2S 9156`, carried in the executed `395` (its cell is `20 + msgLen` B since Pass 105 and now classifies formula/variant, see §3.2).

Two properties make this a real test rather than a tautology:

1. The widths are derived from the documented tables, but this test does **not** execute client handlers or check string terminators, branches, counts, or payload legality. For three string-tail entries the selected width omits the variable tail; round-trip success is only framing evidence.
2. The pattern varies with `op`, so a coder that ignores the opcode — or a composer that mis-orders `op`/`len` — fails immediately.

---

## 3. Harness (executed)

```python
import struct

#(Vol 1 sec 2.6)  class FSSBTCPCoder  - printed verbatim there, 168 lines
#(Vol 1 sec 3.2)  CPacketComposer helpers compose() / decompose()
#(Vol 9 sec 12.5)  .rep writer / reader  write_record() / read_record()

SK, CK = 0xDEADBEEF, 0x12345678

def arm_pair():
    srv, cli = FSSBTCPCoder(), FSSBTCPCoder()
    hs = srv.build_s2c_11_handshake(SK, CK)   # S2C 11: uncoded, >=16-byte body
    cli.parse_s2c_11_payload(hs[8:])          # strip the 8-byte uncoded header
    return srv, cli

# (Corrected Pass 128: this was labelled sub_C6F3E0, which is only the
#  CPacketComposer ctor: it sets the vftable and calls sub_C6F480, and never
#  touches the checksum. The seal is sub_C6F4C0 -- len = cursor - 5, zero the
#  checksum byte, then sum bytes 1..len+5 -- fed by sub_C6F480 (init, cursor=5)
#  and sub_C6F530 (append at this+4+cursor, cursor += size).)
def compose(op, payload):                     # sub_C6F4C0 + sub_C6F480 + sub_C6F530
    body = struct.pack("<HH", op, len(payload)) + payload
    return bytes([sum(body) & 0xFF]) + body   # checksum covers op+len+payload

def decompose(f):                             # sub_C6EF10
    if not (5 <= len(f) <= 0x4000):
        return None
    op, ln = struct.unpack_from("<HH", f, 1)
    if len(f) < 5 + ln or (sum(f[1:5 + ln]) & 0xFF) != f[0]:
        return None
    return op, f[5:5 + ln]

def write_record(op, payload, ms):            # sub_A022C0
    blob = compose(op, payload)
    return struct.pack("<HII", op, len(blob), ms) + blob

def read_record(buf, off=0):                  # -> (op, payload, ms, next_off)
    op, ln, ms = struct.unpack_from("<HII", buf, off)
    got = decompose(buf[off + 10: off + 10 + ln])
    assert got is not None and got[0] == op, "corrupt .rep frame"
    return got[0], got[1], ms, off + 10 + ln
```

### 3.1 `S2C` through the coder (server → client)

```python
srv, cli = arm_pair()
ok = 0
for op, n in S2C_SIZES:                       # 296 entries, Vol 10 sec 9.2
    pl = bytes((i * 7 + op) & 0xFF for i in range(n))
    fr = srv.encode_s2c(op, pl)               # 8-byte coded header + body
    ok += cli.decode_s2c(fr) == (op, pl)
```

| Metric | Result |
| :--- | ---: |
| Non-zero opcodes exercised | `296` |
| Round-trips exact (`op` + payload) | **`296 / 296`** |
| Header-only opcodes exercised | `38` |
| Round-trips exact (`op` + empty payload) | **`38 / 38`** |
| Frame growth | `+8` B always: `0` B ⇒ `8` B, `9` B ⇒ `17` B, `487` B ⇒ `495` B |

### 3.2 `C2S` through the coder (client → server)

```python
srv, cli = arm_pair()
for op, n in C2S_SIZES:                       # 395 entries as executed (Vol 3-4 sec 1 at the time; see sec 3.2)
    pl = bytes((i * 13 + op) & 0xFF for i in range(n))
    srv.decode_c2s(cli.encode_c2s(op, pl)) == (op, pl)
```

| Metric | Result |
| :--- | ---: |
| Opcodes exercised | `395` |
| Round-trips exact | **`395 / 395`** |
| Largest payload in the set | `2,049` B (`C2S 20002` error-log upload) ⇒ `2,057` B frame |
| `0`-payload frame size | `8` B (`C2S 2` / `C2S 10` / `C2S 12`) |

**The excluded `C2S` senders.** The `19` senders whose cell is `K + ΣM_i·count_i` (`5001`, `5509`, `6035`, `6143`, `6147`, `6211`, `6310`, `6382`, `7900`, `8019`, `9302`, `10021`, `32107`, `32109`, … — the census pins the set) are not skipped out of caution: their length is a function of runtime counts, so the meaningful test is the boundary `count = 0 / 1 / MAX`, which is exactly what a server must clamp. They are covered structurally in Vol 3–4 §2 and arithmetically in the same section's formula cells. **`C2S 9156`** joined this set in Pass 105: its master-table cell described fixed `15` / `19` B sizes — the `+0x0F` and `+0x13` byte offsets misread as lengths; the sender emits `20 + msgLen` B (`1 <= msgLen <= 1023`), matching the section body, Vol 10 and the row's own short description. The run's own premise (plain cells) carried it; the recorded `395 / 395` is retained as the executed record, and the enforced classification is now `394` plain + `19` formula/variant cells (census-checked).

### 3.3 Every `S2C` payload as a `.rep` frame

Feeding all `334` sized `S2C` bodies (`296` non-zero + `38` header-only) through the `.rep` writer — the format is opcode-agnostic (Vol 9 §12) — yields:

| Metric | Result |
| :--- | ---: |
| Records written | `334` |
| Synthetic `.rep` size | `8,960` B (= `334 × 15` B framing + `3,950` B summed payloads) |
| Cursor desynchronisations on read-back | **`0`** |

`len` in each record is `payloadLen + 5`, and the embedded blob is byte-identical to a live `CPacketComposer` frame, so the same buffer feeds straight back into `sub_C6EF10` with no translation.

---

## 4. Interop Contract Extracted From the Run

1. **`S2C 11` must be built by `build_s2c_11_handshake`, never re-framed.** Its body is `[3 pad][u32 skey^0x453AB2F9][u32 ckey^0x177EEA12][5 pad]` and it travels **uncoded** (`[u32 0][u16 11][u16 len]`). Running those 16+ bytes through `encode_s2c` produces a frame the client rejects *before* it can derive keys, because RX is armed only after this packet parses.
2. **The coder is stateless per frame, stateful per session.** `tx_seq`/`rx_seq` step on every frame, so a server that skips a frame (a dropped heartbeat) desynchronises the **tag**, not the payload. The harness serves `334` `S2C` frames from a single armed pair with no reset (and a second pair for `395` `C2S` frames) — the only usage pattern the client supports.
3. **`0`-byte payloads are first-class on both planes.** `C2S 2/10/12` and the `38` header-only `S2C` encode to a bare header; there is no "empty means absent" convention anywhere in the coder, the composer or the `.rep` writer.

---

## 5. Reproducing

| Input | Source of truth |
| :--- | :--- |
| Coder class | Vol 1 §2.6 (`168` lines, itself executed over payloads `0..300` B) |
| Composer rules | Vol 1 §3.3.1 table (`6/6` boundary cases) |
| `S2C` sizes | Vol 5–7 §1 `Payload` column; census in Vol 10 §9.2 |
| `C2S` sizes | Vol 3–4 §1 `Payload Size` column |
| `.rep` framing | Vol 9 §12 / §12.5 |

The one thing the harness cannot check is the handshake against the **real** server: both `skey`/`ckey` masks are compile-time constants (Vol 1 §2.3.2) that client and server share without negotiation, so a synthetic key pair is indistinguishable from a live one at the frame layer.

---

## 7. `.rep` Container Round-Trip Proof (Pass 59)

Volume 9 §12 derives the `.rep` layout from the **writer**, because no sample file exists in the tree. Volume 9 §12.5 exercises only the *frame* layer (`u16 op, u32 deltaMs, u32 len, payload`). The **header and both containers were never round-tripped.** This section closes that gap with an executed proof.

### 7.1 What is proved, and what is not

**Proved:** the encoder and decoder described in Volume 9 §12 are exact inverses. A stream produced by the encoder, consumed by the decoder, returns the original structure — for every container combination including the empty and `countA == 0` cases that Audit §28 shows are normal.

**Not proved:** that a *real shipping* `.rep` matches. A self-consistency proof cannot catch a case where both sides were misread in a mutually cancelling way. It is strictly stronger than prose — every byte count must agree in both directions — but it is not equivalent to having a sample.

### 7.2 The layer the document already tested vs. the layer added

| Layer | Status before | This pass |
| :--- | :--- | :--- |
| Frame record (`sub_A022C0`) | tested (§12.5, `334` records, `8,960` B, `0` desyncs) | re-exercised inside the new harness |
| **Scalar header + container A + container B** | **never round-tripped** | **proved (8 cases)** |
| **Element-A 45-write / 138-byte layout** | asserted from the writer | **re-derived part-by-part and asserted in code** |

### 7.3 The element-A accounting, checked two ways

`sub_A037F0` issues `45` vtable-`+4` calls totalling `138` B. The part sum is the check that matters, because every failing parse produces a wrong total:

| Part | Writes | Bytes |
| :--- | ---: | ---: |
| `for i<14` — `1` B each (struct `+0`..`+13`) | `14` | `14` |
| singles before the second loop (`+16, +20, +188, +204, +180, +28, +184`) | `7` | `28` |
| `for j<20` — `4` B each (`+36 + 4j`) | `20` | `80` |
| singles after it (`+32, +24, +116, +200`) | `4` | `16` |
| **total** | **`45`** | **`138`** |

Two earlier hand counts in this pass produced `146` and `143`, and a third produced `142` — each from a different parsing bug (double-counting a `for` line, missing that the trailing group has `4` singles not `5`). **Only the part-by-part sum is trustworthy**, which is why it is asserted in code rather than left to prose. The document's `45` / `138` was correct all along.

### 7.4 The harness

`docs/protocol/tools/rep-roundtrip-verify.py` — exit `0`, `8/8` container round-trips:

```
  ok   countA=0, countB=0  (empty match)                 24 B
  ok   countA=0, countB=3  (sec.28 normal)               98 B
  ok   countA=1, countB=0                               162 B
  ok   countA=1, countB=1                               178 B
  ok   countA=2, countB=2                               385 B
  ok   countA=5, countB=0  (full roster)                714 B
  ok   countB element L=0                                36 B
  ok   countB element L=255                             291 B
  ok   empty file = 16 + countA + countB                 24 B
```

All nine sizes re-verified by hand against `16 + 4 + countA*138 + 4 + Σ(12 + L_k)`. The `countA == 0` cases are first-class: Audit §28 established that a valid `.rep` frequently has none, so the empty and B-only shapes must round-trip, and they do.

### 7.5 Traps the tool encodes

- **In-memory stride ≠ wire stride.** Container A allocates a `256` B slot and writes `138` B of it. A reader that advances `256` per element desynchronises immediately.
- **Container order is A then B**, matching `sub_A012D0`'s call order (`sub_A03670` before `sub_A039F0`) — the struct offsets (`+0x14`, `+0x08`) are *not* monotonic and would imply the opposite order.
- **Container B's `L` is read back off the wire**, so a wrong `L` corrupts every subsequent element rather than just its own. The encoder must emit the true length, not a slot size.
- **Trailing bytes are an error.** The decoder rejects a stream with bytes left after container B, so a mis-sized element cannot hide.

The live doubt in `AUDIT-inventory.md` §4 is narrowed accordingly: the layout is now **proved self-consistent in both directions**, and only observation of a real file would add anything.
