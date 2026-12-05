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
| `test_vs_real_client.py` | **the real exe decodes our bytes** (needs `unicorn`, `pefile`) |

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
    ids.py             packet id constants (generated)
  lobby/handlers.py    first-pass lobby + room handlers
```

## Status

Working: TCP accept, `#10 → #11 → #12` handshake, key agreement, framed
encode/decode, game-packet framing, connection survives unknown ids.

Not done yet: real lobby/room semantics. Handlers currently acknowledge and log;
they do not implement the game's state machine. Field layouts for ~150 inbound
and ~500 outbound ids are catalogued in `analysis/` (see `00_SPEC.md`).
