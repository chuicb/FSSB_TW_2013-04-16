# TypeScript server

Port of the verified Python model in `../server/`. The Python model is the
**oracle**: every wire format in it was pinned by running the real client
binary under unicorn. The TypeScript side is checked against it byte for byte.

```sh
npm install
npm test          # 30 tests
npx tsc -p tsconfig.json   # type check
```

## Why the fixtures are generated, not hand-written

A hand-typed offset or a transposed digit produces a server that silently
ignores a packet - and silent is the failure mode this client is worst at
reporting. So the expected bytes come from the Python model, which in turn was
checked against the machine code:

| fixture | generator | oracle check |
|---|---|---|
| `test/vectors/coder.json` | `analysis/dump_coder_vectors.py` | `analysis/verify_coder.py` 300/300 both directions |
| `test/vectors/room_list.json` | `analysis/dump_3002_vectors.py` | `analysis/verify_3002_rooms.py` 14 fields + cursor |
| `src/ids.ts` | `analysis/gen_ts_ids.py` | `analysis/verify_ts_ids.py` |
| `test/vectors/connection.json` | `analysis/dump_conn_vectors.py` | drives the real `transport.Connection` |
| `test/vectors/fields.json` | `analysis/dump_field_vectors.py` | Python `Writer`/`Reader` round-trip at type boundaries |
| `test/vectors/login.json` | `analysis/dump_login_vectors.py` | Python `login.build`/`login.parse` |

Regenerate after changing the Python model; the TS tests will then fail until
the port catches up, which is the point.

## Ported so far

- `src/coder.ts` - CTCPPacketCoder, both directions. Encoder and decoder are
  **not inverses**: they use different header layouts and different key sets.
- `src/packet.ts` - the 5-byte game packet (checksum, id, length).
- `src/framing.ts` - bare and framed framing, including the inbound length
  asymmetry (B7/B4 inbound vs B2/B4 outbound).
- `src/ids.ts` - generated id tables for all four dispatch layers.
- `src/packets/roomList.ts` - packet 3002, all four kinds, plus the 3450 ack.
- `src/connection.ts` - handshake state machine (#10 -> #11 -> #12) and the
  framed packet pump, ported from `server/fssb/transport.py`.
- `src/codec/fields.ts` - typed reader/writer mirroring the client decomposer
  and composer, including the compressed-coordinate layout.
- `src/codec/login.ts` - packet 3005, both variants, with the 66/67-length
  tolerance and the variant-0 trash dword handled explicitly.

## Traps recorded in the code

These are in the source comments, repeated here because each one cost a
debugging session:

1. **Inbound frame length reads B7/B4**, not B2/B4. The outbound encoder puts
   the length at B2/B4, and the client's own `GetPacketLen` mirrors *that*
   because it only ever measures inbound frames. A server that copies it reads
   the tag instead and fails the check.
2. **3002 room `roomId` is at offset 62**, after the name and password - not
   at 8. An earlier version of both the Python builder and parser had it at 8
   and agreed with each other, so round-trip tests passed while the wire
   layout was wrong.
3. **3002 channel payloads are always 16 bytes.** A 12-byte payload is
   accepted for views 2/10, but the handler never checks the length, so a
   short payload for a view that *does* read the field silently stores 0.
4. **`srvEncode` and `srvDecode` are not inverses.** Different layouts,
   different key sets, independent counters. Feeding an `srvEncode` result to
   `srvDecode` returns null - the Python oracle does the same, so a round-trip
   assertion here would be testing nothing. Compare against oracle frames.
5. **`CHANNEL_GAME` is 32118 (0x7D76), not 13.** 13 is the *interface* enum
   neighbourhood and looks plausible; the real frame number is 0x7D76. This
   was a literal in the id-table generator and made every framed packet
   unparseable while every other test still passed.
6. **The named handler tables are smaller than the reachable sets.** 8 lobby
   ids (5202, 6030, 6084, 6420, 6421, 6835, 7112, 8281) route through the
   dispatcher without a handler symbol. Dispatch from `LOBBY_ALL` (96), not
   `LOBBY_HANDLERS` (88).
7. **The framed counter advances per frame, per direction.** Fixtures for
   several frames must come from one client instance in order, or from fresh
   instances each; mixing them makes frames undecodable for reasons that look
   like an arithmetic bug.
8. **3005 variant 0 has an uninitialised dword at offset 4.** A reference
   client build leaves 0x1007DFD0 there. Code that reads it works locally and
   fails against a real client. The builder zeroes it; the parser ignores it.
9. **A fixed-width string field truncates.** 3005's account is 33 bytes and
   password 17, NUL padded; an over-long value is stored as `size - 1` bytes
   plus a terminator, so a parse does not return what was passed in.

## Not ported

**Big5 encoding.** Blocks 1-9 (ASCII) work; a non-ASCII account or password
throws `LoginEncodeError` instead of being written as UTF-8. UTF-8 would put
bytes on the wire that the client's Big5 reader turns into mojibake - a wrong
password that looks like a working login, which is worse than a refusal.
Decoding is real Big5 (`TextDecoder('big5')`), so a Big5 account sent by the
client reads back correctly; only our encoding side is limited. Worth doing
properly if non-ASCII credentials ever matter.
