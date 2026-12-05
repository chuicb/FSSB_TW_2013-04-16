# FSSB TW server

Protocol server for `FreeStyleU_DEVM.exe` (FSSB TW 2013-04-16).

The transport layer is **verified against the shipping binary**: the bytes this
server emits are fed to the real client machine code running under unicorn, and
the client's own `GetPacketLen` / `DecodePacket` / decomposer accept them
(60/60, see `tests/test_vs_real_client.py`).

## Run

```sh
python3 server/main.py                 # listens on 0.0.0.0:10001
python3 server/main.py -v              # + per-connection logging
python3 server/main.py --skey 0x1234 --ckey 0x5678
```

Point the game client at the host by editing `Option.ini`:

```ini
[GAME]
IP=<your host>
PORT=10001
```

## Test

```sh
./server/run_tests.sh
```

| test | what it proves |
|---|---|
| `test_protocol.py` | handshake state machine, 200 packet round-trips, bad input rejected |
| `test_socket.py` | the same over a real TCP socket, 100 pipelined packets |
| `test_lobby.py` | lobby handler 1101 over TCP: the record round-trips |
| `test_codec.py` | 141 fixed-width ids encode/decode; 1101 matches the real composer |
| `test_vs_real_client.py` | **the real exe decodes our bytes** (needs `unicorn`, `pefile`) |
| `test_player_info.py` | **the real composer produces our 1101 bytes** |

## Layout

```
server/
  main.py              entry point
  fssb/
    coder.py           8-byte frame coders (bare + framed)
    tcp_coder.py       CTCPPacketCoder port, validated 600/600
    packet.py          5-byte game header + checksum
    transport.py       TCP listener, handshake, StrictFramer
    fields.py          typed payload reader/writer
    codec.py           schema-driven encode/decode
    schemas.py         field scripts for 149 out / 102 in (generated)
    player_info.py     packet 1101 model, byte-verified
    ids.py             packet id constants (generated)
  tools/gen_schemas.py regenerates schemas.py from analysis/
  lobby/handlers.py    first-pass lobby + room handlers
```

## Status

Working:
- TCP accept, `#10 → #11 → #12` handshake, key agreement
- framed encode/decode, game-packet framing
- schema-driven payloads: **141 fixed-width ids** encode and round-trip, 149 out
  / 102 in catalogued, 71 confirmed identical both ways
- packet **1101 (player info)** modelled and byte-verified against the real
  composer
- lobby handlers for 1101 / 999 / 1021 / 3107 / 3108

Not done yet: real lobby and room semantics. The remaining ~145 lobby/room ids
have field tables but no behaviour — they are logged and ignored. P2P is not
started.

## Regenerating the tables

```sh
python3 analysis/find_pairs.py        # composer/reader pairs -> analysis/pairs.json
python3 server/tools/gen_schemas.py   # -> server/fssb/schemas.py
```
