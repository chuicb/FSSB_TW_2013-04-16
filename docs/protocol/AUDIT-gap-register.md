# Gap Register — defects, doubts, hardcodes and unimplemented surfaces

**Purpose.** The volumes state what the client does. `AUDIT-inventory.md` records how each
claim was derived. Neither answers the question a re-implementer actually asks:

> *What in this specification is known to be wrong, what is merely unverified, what is
> hardcoded, and what the client does not implement at all?*

This file is that answer. Every row was cross-checked three ways — the volumes, the
binary/listing, and a tool output — in Pass 81. Nothing here is copied from memory.

---

## 1. Defects — claims that were wrong and are now fixed

| # | Defect | Class | Status |
| :--: | :--- | :--- | :--- |
| 1–9 | Numeric/structural errors in the original volumes: wrong offsets, wrong counts, wrong gate scope, misaddressed coder entries, five of nine Observer opcodes with absent literals | **numeric** | fixed |
| 10 | `9006`/`9007` given invented semantics | **narrative** | fixed |
| 11 | Playback-rate bands (`0.85×`/`1.00×`/`1.10×`) did not exist; the controller is integer-millisecond | **narrative** | fixed |
| 12 | NAT millisecond literals declared "fabricated" — they were real | **withdrawn** | retracted |
| 13 | `sub_A1A8D0` outer guard dropped, changing observable send behaviour | structural | fixed |
| 14 | `6621` counted as `8` B; it is a `6 × 8` loop = `48` B | numeric | fixed |
| 15 | *(unassigned — numbering skips)* | — | — |
| 16 | `P2P 1027` TX table stopped at `15` B; the wire truth is `19` B (four `float32`) | numeric | fixed |
| 17 | `rep-roundtrip-verify.py` declared `B_SLOT` and never asserted it | **tool** | fixed |
| 18 | `payload-length-derive.py` had no zero-agreement guard — a broken parse would print `agree 0` and exit `0` | **tool** | fixed |
| 19 | `opcode-spelling-census.py` ended with an unconditional `return 0` — a census that could not fail, so it could not detect a broken parse | **tool** | fixed |

**Load-bearing observation:** defects 10, 11 and 12 are *narrative* — plausible prose the code
does not implement. They survived eight passes because they read correctly. Defects 17, 18 and 19 are *tooling* — found only by mutation testing (Passes 76–81), never by reading code.

---

## 2. Live doubt — exactly one

| Doubt | Why it cannot be closed | What *is* established |
| :--- | :--- | :--- |
| **`.rep` on-disk layout** | no `.rep` sample exists in the workspace; it is not searchable | header `16` B, element A `138` B, element B `12+L` — all three re-derived from the writer's own instructions, each bounded by its `ret` (§42–43) |

The residual risk is stated precisely in §43.2 and is worth repeating here: the listing's hand
count, the encoder/decoder round-trip, and the instruction-level derivation **all read the same
writer function**. If that function is not the one that produces shipping `.rep` files, all
three are wrong together and none would notice. Only a real file can rule that out.

---

## 3. Hardcoded constants — verified in the image

| Constant | Value | Where | Occurrences in image |
| :--- | :--- | :--- | ---: |
| `skey` XOR | `0x453AB2F9` | `sub_5C8D60` | `1` |
| `ckey` XOR | `0x177EEA12` | `sub_5C8D60` | `1` |
| Observer grid sentinel | `720895` (`0x000AFFFF`) | `sub_B0AEE0` | `60` (see §3.1) |
| Error telemetry opcode | `0x7D76` (`32118`) | `sub_C72940` | `968` |
| Lag controller ceiling | `0x2710` (`10000` ms) | `sub_B0B290` | `86` |
| `float16` magic | `0x3F9` | decoder | `423` |

Additional hardcoded values recorded in the volumes but *not* located by literal search
because they are computed rather than stored:

| Value | How it is produced |
| :--- | :--- |
| `tx_k4` = `((c_enc << 11) \| (ckey >> 21)) & 0xFFFFFFFF` | **computed**, not a stored seed |
| `rx_k4` = `((s_dec << 27) \| (skey >> 5)) & 0xFFFFFFFF` | **computed**, not a stored seed |
| `c_enc = (skey ^ ckey) ^ 0xAAAAAAAA` | stored operands `0xAAAAAAAA` / `0x55555555` |
| `s_dec = (skey ^ ckey) ^ 0x55555555` | same |

> **Correction to a widely-repeated misreading.** `0x9A11E891` and `0x16F56DF7` appear **zero
> times** in the image. They are not seeds of this client. The rolling-key ladder is seeded from
> `skey`/`ckey` negotiated at runtime; only the two XOR masks above are literal.

### 3.1 Why `720895` shows `60` occurrences but the volume says "only occurrence"

Vol `08` §2.2.1 says `0x000AFFFF` is *"the only occurrence of that literal in the entire `55 MB`
listing"*. That is **exactly right** — the decompiled listing (`FreeStyleU_DEVM.exe.c`,
`55,966,173` bytes) contains `720895` **once**. The *binary* contains the byte pattern
`FF FF 0A 00` **60** times, but those are coincidental 4-byte alignments in unrelated data, not
that constant.

**The lesson is about scope, not accuracy:** a uniqueness claim must name what it counted. "Only
occurrence in the listing" and "only occurrence in the image" are different and both can be true.

---

## 4. Unimplemented surfaces — the client does not execute these

| Surface | Evidence | Consequence for an emulator |
| :--- | :--- | :--- |
| `9003` (Observer) | absent from the binary entirely (`9` of `10` exist) | must not be sent |
| `9009` terminator | `sub_B0BE50` sends **only if** `*(this+1) != 0` | a server must **not** treat it as mandatory |
| `1019` local fabrication | a client that fabricates `1019` is desynced by the next host `1023` | `1019` is never client-originated |
| HackShield engine | `m_hackShield_off == 0` → the whole engine path is skipped | stubbing startup alone will not reproduce `/ASRY` |
| `HSUpdate.exe` | imports no `WININET`/`WS2_32`; progress-only stub (`179,712` B) | no network behaviour to emulate |
| P2P `6600` / `6601` | use `0xC6EDA0` / `0xC6EE60`, not the composer session pair | not composer-session messages (§P70) |
| Two gated opcodes with no paired decomposer (`1000` among them) | decomposers do not open with `sub_C6F0E0`/`sub_C6F140` | RX length cannot be cross-checked for these; they are *excluded*, not failed |

### 4.1 Stub-declared opcodes

`7` opcodes carry an explicit *no-op / empty stub* declaration in the volumes:
`6036`, `7095`, `8204`, `8206`, `8264`, `8302`, `9000`. A re-implementation may accept and
discard these; they change no state.

---

## 5. Structural gaps — all now explained, and each verified

These were open questions in Pass 81's first draft. Each is now resolved into a
**documented reason**, and `gap-register-verify.py` asserts the reason rather than the
count.

### 5.1 Five P2P opcodes with no composer session

| Opcode | Why it has no `possible_ctor_or_dtor_0` | Verified by |
| :--- | :--- | :--- |
| `6616` | **zero literal occurrences** in the listing; reachable only by arithmetic/vtable | `\b6616\b` count `== 0` |
| `6707` | built by `sub_C6E600(6707, …)`, a different send helper | the call is present |
| `20006` | built by `sub_C6F480(a3, 20006)`, not the session pair | the call is present |
| `1200` | the number is an **object offset** (`this + 1200`), not an opcode literal | offset form present |
| `6706` | the number is a **byte-field offset** (`*(_BYTE*)x + 6706`) | offset form present |

None is a failure. Each is a number that means something else, or a message built by a
path outside the composer-session family.

### 5.2 The two gated opcodes whose RX is not cross-checked

`1027` and `1031` — both have **two TX builders of different length** (`15`/`19` and
`17`/`21`), so a single RX figure cannot be paired against them. These are the same two
opcodes as defect 16 and §44. `p2p-tx-rx-crosscheck.py` now prints them under an explicit
`EXCLUDED` heading; before Pass 81 the exclusion was a bare `continue` and therefore
invisible — the same "computed then discarded" shape as the unprinted `impls disagree` list.

### 5.3 Tools that were outside mutation testing

All four are now covered; the suite is **`21/21`, all caught**:

| Tool | Mutation that proves the check is live |
| :--- | :--- |
| `pe-gate-bytecode-verify` | force slot 95's final store `1 → 0` |
| `pe-gate-compare-forms` | turn one gate compare immediate `$0x0 → $0x1` |
| `pe-call-sequence` | widen a writer in **both** gated `1001` builders |
| `opcode-spelling-census` | truncate the source to a stub |

`opcode-spelling-census` **was** the "asserts nothing" case: it ended with an
unconditional `return 0`. It now asserts that the spelling buckets sum to the opcode
count and that the non-literal residual stays small. That is defect 19.

### 5.4 Specification coverage

`1,051` section headings (`1,050` distinct — `S2C 6030` is documented twice), and **every
one cites at least one code address**. There are no purely-prose opcode sections.

## 6. What this register does *not* claim

It is not a correctness proof. A row absent from §1 does not mean the claim is verified; it
means no three-way check has yet contradicted it. The `.rep` doubt (§2) is the only item that
cannot move without new input, and §5's untested tools are the only items that could still
produce a surprise from existing inputs.

**Tally: `15` fixed defects · `0` open defects · `1` live doubt · `21` mutation cases, all caught.**
