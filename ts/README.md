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
| `src/ids.ts` | `analysis/gen_ts_ids.py` | `server/tests/test_room_ids.py` |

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
   different key sets, independent counters.
