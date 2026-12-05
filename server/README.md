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

---

## 目前狀態（第 7 章之後）

| 能力 | 狀態 |
|---|---|
| TCP 握手 #10 → #11 → #12 | ✅ 與真實客戶端雙向驗證 |
| 3005 登入包（74 bytes、兩個變體） | ✅ 與真實機器碼逐位元組相同 |
| 1101 玩家記錄（P2P 格式） | ✅ 與真實 composer 相同 |
| 大廳派發 id 表 | ✅ 151 個，由機器碼跳表解出 |
| 6077 大廳 SP/BP 更新 | ✅ 格式由 unicorn 跑真實 `sub_71A0B0` 驗證 |
| 客戶端 108 個 UI 介面 → 類別名 | ✅ `fssb/interfaces.py`（生成檔） |
| 玩家**名字** / 玩家列表同步 | ⬜ 尚未定位 |

### 為什麼伺服器現在「握手完就不說話」

第 6 章假設可以送 `10007`（就緒）與 `10032`（進大廳）把客戶端推進大廳。
第 7 章把兩層大廳派發器（`sub_5ECE70` / `sub_6F4690`）的跳表解出來後發現
**這兩個 id 都不在表裡**——它們在客戶端只是本地 UI 事件，不是網路封包。

所以 `lobby/session.py` 現在做三件事：
1. 握手完成後把狀態設成 `AWAIT_LOGIN`
2. 收到 3005 後記錄帳號，狀態設成 `LOGGED_IN`
3. **送 6077**（`sp` / `bp`）——這是唯一有機器碼驗證過語意的大廳封包

```python
# 6077 payload：3 個 u32
u32 pad   # 沒人讀
u32 sp    # -> text_lobby_userinfo_sp
u32 bp    # -> text_lobby_userinfo_bp
```

其他一律不送。`analysis/08_part7_ui_interfaces.md` 有完整推導，
`analysis/verify_6077.py` 可以重跑驗證。

### 新增的檔案

| 路徑 | 內容 |
|---|---|
| `fssb/login.py` | 3005 的 build / parse / describe |
| `fssb/lobby_ids.py` | 151 個大廳可派發 id（生成檔） |
| `lobby/session.py` | 連線生命週期 |
| `tests/test_login.py` | 真實 socket 走完握手 → 3005 |
| `tests/test_login_flow.py` | unicorn 跑真實機器碼比對 3005 |
| `fssb/player_stats.py` | 6077 的 build / parse / describe |
| `fssb/interfaces.py` | 108 個 UI 介面 id → 類別名（生成檔） |

### 重新生成生成檔

```sh
python3 analysis/dispatch_table.py 5ECE70      # -> lobby_ids.py 的一半
python3 analysis/dispatch_table.py 6F4690
python3 analysis/interface_factory.py          # -> interface_factory.json
python3 analysis/verify_6077.py                # -> 6077 格式驗證
```

> `interface_factory.json` → `server/fssb/interfaces.py` 目前是手動貼上的；
> 若要重生成，改欄位後執行 `analysis/interface_factory.py` 再同步 `LAYERS`。
