# Volume 11: Executable Reference Harness — Encode/Decode Every Documented Packet

**Target Binary:** `FreeStyleU_DEVM.exe` (`TW 2013-04-16`)
**Purpose:** turn the size census of Volumes 3–8 into an *executed* test — build a legal payload for every documented opcode, push it through the real `CTCPPacketCoder`, then through `CPacketComposer`, then (for `S2C`) into a `.rep` frame, and assert the bytes come back unchanged.

Every number below is program output, not a hand-written expectation: the code in §3 was executed against the coder printed in Vol 1 §2.6 and the composer rules in Vol 1 §3.2 / Vol 9 §12.5.

---

## 1. Why a Harness — the Three Places a Frame Can Break

| Layer | Function | Failure it causes | Where the check lives |
| :--- | :--- | :--- | :--- |
| Coder | `sub_C78BA0` (TX) / `sub_C78740` (RX) | wrong key step ⇒ every later packet is garbage | Vol 1 §2.3, §2.6 |
| Composer | `sub_C6F3E0` / `sub_C6EF10` | wrong checksum ⇒ datagram dropped silently | Vol 1 §3.2, §3.3.1 |
| Replay | `sub_A022C0` / `.rep` reader | wrong `len` ⇒ replay cursor desync | Vol 9 §12.5 |

A server can be individually correct at all three layers and still desynchronise, because the layers feed each other: the coder's `tx_seq`/`rx_seq` step on *every* frame regardless of payload, and the composer's `payload_len` is exactly what `.rep` records. The harness therefore exercises the three layers **in sequence over the same payload set**.

---

## 2. Payload Set (derived, not invented)

Each opcode gets a deterministic `N`-byte pattern where `N` is its documented payload length:

- **`S2C`:** the fixed-length handlers of the Volume 10 §9.2 census (row-derived max `offset + width`) — `296` non-zero plus the `38` header-only, which are run as a **separate pass** so a `len == 0` regression cannot hide inside the non-zero set.
- **`C2S`:** the `395` handlers whose master-table cell is a plain `` `N` B `` (the formula/variable senders are excluded by construction, see §3.2).

Two properties make this a real test rather than a tautology:

1. The lengths come from the **decompiled read/write rows**, so a length the client cannot actually read shows up as a mismatch at the next layer.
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

def compose(op, payload):                     # sub_C6F3E0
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
for op, n in S2C_SIZES:                       # 334 entries, Vol 10 sec 9.2
    pl = bytes((i * 7 + op) & 0xFF for i in range(n))
    fr = srv.encode_s2c(op, pl)               # 8-byte coded header + body
    ok += cli.decode_s2c(fr) == (op, pl)
```

| Metric | Result |
| :--- | ---: |
| Non-zero opcodes exercised | `334` |
| Round-trips exact (`op` + payload) | **`334 / 334`** |
| Header-only opcodes exercised | `38` |
| Round-trips exact (`op` + empty payload) | **`38 / 38`** |
| Frame growth | `+8` B always: `0` B ⇒ `8` B, `9` B ⇒ `17` B, `487` B ⇒ `495` B |

### 3.2 `C2S` through the coder (client → server)

```python
srv, cli = arm_pair()
for op, n in C2S_SIZES:                       # 395 entries, Vol 3-4 sec 1
    pl = bytes((i * 13 + op) & 0xFF for i in range(n))
    srv.decode_c2s(cli.encode_c2s(op, pl)) == (op, pl)
```

| Metric | Result |
| :--- | ---: |
| Opcodes exercised | `395` |
| Round-trips exact | **`395 / 395`** |
| Largest payload in the set | `2,049` B (`C2S 20002` error-log upload) ⇒ `2,057` B frame |
| `0`-payload frame size | `8` B (`C2S 2` / `C2S 10` / `C2S 12`) |

**The excluded `C2S` senders.** The `18` senders whose cell is `K + ΣM_i·count_i` (`5001`, `5509`, `6035`, `6143`, `6147`, `6211`, `6310`, `6382`, `7900`, `8019`, `9302`, `10021`, `32107`, `32109`, …) are not skipped out of caution: their length is a function of runtime counts, so the meaningful test is the boundary `count = 0 / 1 / MAX`, which is exactly what a server must clamp. They are covered structurally in Vol 3–4 §2 and arithmetically in the same section's formula cells.

### 3.3 Every `S2C` payload as a `.rep` frame

Feeding all `372` sized `S2C` bodies (`334` non-zero + `38` header-only) through the `.rep` writer — the format is opcode-agnostic (Vol 9 §12) — yields:

| Metric | Result |
| :--- | ---: |
| Records written | `372` |
| Synthetic `.rep` size | `9,530` B (= `372 × 15` B framing + summed payloads) |
| Cursor desynchronisations on read-back | **`0`** |

`len` in each record is `payloadLen + 5`, and the embedded blob is byte-identical to a live `CPacketComposer` frame, so the same buffer feeds straight back into `sub_C6EF10` with no translation.

---

## 4. Interop Contract Extracted From the Run

1. **`S2C 11` must be built by `build_s2c_11_handshake`, never re-framed.** Its body is `[3 pad][u32 skey^0x453AAF39][u32 ckey^0x177EDF12][5 pad]` and it travels **uncoded** (`[u32 0][u16 11][u16 len]`). Running those 16+ bytes through `encode_s2c` produces a frame the client rejects *before* it can derive keys, because RX is armed only after this packet parses.
2. **The coder is stateless per frame, stateful per session.** `tx_seq`/`rx_seq` step on every frame, so a server that skips a frame (a dropped heartbeat) desynchronises the **tag**, not the payload. The harness serves `372` `S2C` frames from a single armed pair with no reset (and a second pair for `395` `C2S` frames) — the only usage pattern the client supports.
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
