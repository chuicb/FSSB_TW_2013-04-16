# FSSB TW server

Protocol server for `FreeStyleU_DEVM.exe` (FSSB TW 2013-04-16).

The transport layer is **verified against the shipping binary**: the bytes this
server emits are fed to the real client machine code running under unicorn, and
the client's own `GetPacketLen` / `DecodePacket` / decomposer accept them
(60/60, see `tests/test_vs_real_client.py`).


## 跑測試

```sh
python3 -m venv .venv && .venv/bin/pip install pefile capstone unicorn
PATH="$PWD/.venv/bin:$PATH" ./server/run_tests.sh
```

`run_tests.sh` 有 **14 節**。前 5 節是純 Python；後 9 節要在真實機器碼上跑
（unicorn/pefile）。**沒裝依賴時後半段整段被跳過，只印一行 `SKIPPED`** ——
只看「全綠」會誤以為驗證過了，要確認輸出裡真的有 `vs real machine code`
這幾節。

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
| 大廳派發 id 表 | ✅ **158 個**（跳表落點 102 + 內聯 case 63，有重疊） |
| **6011 完整玩家面板**（名字/SP/BP/道具） | ✅ 格式由 unicorn 跑真實 `sub_70D5E0` 驗證 |
| 6077 大廳 SP/BP 更新 | ✅ 格式由 unicorn 跑真實 `sub_71A0B0` 驗證 |
| 客戶端 108 個 UI 介面 → 類別名 | ✅ `fssb/interfaces.py`（生成檔） |
| 6167 / 7415 進入大廳（客戶端主動送） | ✅ 由 `sub_6EE640` 的機器碼確認 |
| **3002 房間／頻道列表（4 種 kind）** | ✅ 用 unicorn 跑真實 `sub_709E00` 驗證 8 種組合 |
| **3450 3002 的單 byte 回應** | ✅ `sub_709BA0` 唯一呼叫者在 3002 尾端 |
| **3451 / 3461 查詢答案（5 bytes）** | ✅ `sub_709B10` / `sub_709C90` |
| **96 個派發 id 全解（修正）** | ✅ byte 重映射表，見 `analysis/15` |
| **3006 / 3008 房間狀態與錯誤** | ✅ `sub_707E00` / `sub_7083E0` |
| **3012 單一房間詳情（3 種 layout）** | ✅ `sub_70CD10` |
| **4010 房間內玩家列表（介面 28）** | ✅ unicorn 跑真實 `sub_812930`，95+10N bytes |
| **房間層 107 個派發 id** | ✅ `fssb/room_ids.py`，見 `analysis/room_dispatch.json` |

### 為什麼伺服器現在「握手完就不說話」

第 6 章假設可以送 `10007`（就緒）與 `10032`（進大廳）把客戶端推進大廳。
第 7 章把兩層大廳派發器（`sub_5ECE70` / `sub_6F4690`）的跳表解出來後發現
**這兩個 id 都不在表裡**——它們在客戶端只是本地 UI 事件，不是網路封包。

所以 `lobby/session.py` 現在做三件事：
1. 握手完成後把狀態設成 `AWAIT_LOGIN`
2. 收到 3005 後記錄帳號，狀態設成 `LOGGED_IN`
3. **依序送 6011 與 6077**——這兩個是唯二有機器碼驗證過語意的大廳封包

```python
# 6011：完整玩家面板，95 + 4n + 8 bytes
u32  variant        # 必須是 1
...
15B  name           # offset 20，固定寬度，NUL 補滿
u32  ...            # offset 35..51
u32  bp             # offset 51 -> player+2496
u32  sp             # offset 55 -> player+2500
...
u32  count          # offset 75
u32  items[count]   # offset 79
u32  trailer[2]

# 6077：SP/BP 輕量刷新，固定 12 bytes
u32 pad   # 沒人讀
u32 sp    # -> text_lobby_userinfo_sp
u32 bp    # -> text_lobby_userinfo_bp
```

其他一律不送。推導見 `analysis/09_player_info_6011.md`（6011）與
`analysis/08_part7_ui_interfaces.md`（6077）；
`analysis/verify_6011.py` / `verify_6077.py` 可重跑驗證。

### 客戶端進來時會自己送兩個封包

`CInterfaceLayer_Lobby::sub_6EE640`（vtable[41]）在填完面板之後送出：

| id | 長度 | payload | 說明 |
|---|---|---|---|
| **6167** | 0 | 空 | 「我進大廳了」 |
| **7415** | 4 | `FF FF FF FF` | 附帶資料 |

兩者在**兩個派發器裡都沒有 case**，所以是單向的——伺服器只接受、不回覆，
並把狀態推進到 `IN_LOBBY`。**收到 6167 之後才是開始推送大廳內容的時機。**

**收到 6167 之後送 3002**（頻道列表），這是第一個「回應式推送」。

```
#10 -> #11         連線
#12                確認
        <- 3005    帳密
6011, 6077 ->      玩家資料
        <- 6167    我進大廳了
3002 ->            頻道列表（view 10）
3450 ->            確認（1 byte：mode+1）
        <- 7415
```

3002 的 payload 有兩個選擇器（`kind` 在外、`mode` 在內）：

```
u32 mode      # 只在 kind==0 用
u32 kind      # 0=頻道, 1/2=房間, 3=刪房, 4=重畫
u32 sub       # kind==0 時：mode 0 -> view 1..4，mode 1 -> view 9..12
u32 field     # view 2 / 10 時不存在

kind 3:  12 B = header + room_id     (按 id 清掉一間房)
kind 4:   8 B = header only          (純重畫，不讀 payload)
```

**每個處理過的 3002，客戶端都會回一個 1 byte 的 3450**（`mode+1`）。
`sub_709BA0` 在整個 binary 只有一個呼叫者，就在 `sub_709E00` 的尾端。

**而且 3002 的 `field` 是查詢協定的請求欄位**：它被寫進 `this+572`，
之後 3451（頻道）或 3461（房間）把答案寫進 `this+576` / `this+584`，
兩者一起交給 UI（`sub_7186F0`）。

```
伺服器 -> 3002  field = 請求標記
客戶端 -> 3451  頻道查詢答案（1B 前綴 + u32）
客戶端 -> 3461  房間查詢答案（1B 前綴 + u32）
客戶端 -> 3450  已處理確認（1 byte）
```

第 7 章漏掉的 **45 個內聯 arm** 現在全解（`analysis/12_inline_dispatch.md`）：
`sub_6F4690` 的 case 本體直接接在 `cmp [ebp-0x20], imm` → `je` 之後，
跳表裡沒有格子。掃描必須用遞迴下降，線性反組譯會在 `0x6F4728` 起落偏。

view state 2 / 6 / 10 會隱藏 `button_room_prev` / `button_room_next`——
它們是「沒有下一頁」的狀態。

房間模式（kind 1/2）是 `room_id + 33B 名稱 + 17B 密碼 + 固定欄位 + 10n 項目`，
按 `room_id` 排序、上限 10 間。推導見 `analysis/11_room_list_3002.md`。

推導見 `analysis/10_lobby_entry.md`。

### 新增的檔案

| 路徑 | 內容 |
|---|---|
| `fssb/login.py` | 3005 的 build / parse / describe |
| `fssb/lobby_ids.py` | 158 個大廳可派發 id，分層（生成檔） |
| `lobby/session.py` | 連線生命週期 |
| `tests/test_login.py` | 真實 socket 走完握手 → 3005 |
| `tests/test_login_flow.py` | unicorn 跑真實機器碼比對 3005 |
| `fssb/player_record.py` | 6011 的 build / parse / describe |
| `fssb/lobby_entry.py` | 6167 / 7415 的模型 |
| `fssb/room_list.py` | 3002 的 build / parse / describe |
| `fssb/room_status.py` | 3006 / 3008 的狀態與錯誤碼 |
| `fssb/room_detail.py` | 3012 的三種 layout |
| `fssb/player_stats.py` | 6077 的 build / parse / describe |
| `fssb/interfaces.py` | 108 個 UI 介面 id → 類別名（生成檔） |

### 重新生成生成檔

```sh
python3 analysis/dispatch_table.py 5ECE70   # 跳表
python3 analysis/dispatch_table.py 6F4690
python3 analysis/build_lobby_ids.py         # 補上內聯 case + 生成 lobby_ids.py
python3 analysis/interface_factory.py       # -> interface_factory.json
python3 analysis/verify_6077.py             # -> 6077 格式驗證
python3 analysis/verify_6011.py             # -> 6011 格式驗證
python3 analysis/verify_3002.py             # -> 3002 選擇器驗證
python3 analysis/dispatch_precise.py        # -> 96 個 id（權威）
python3 analysis/build_precise_ids.py       # -> 重新產生 lobby_ids.py
python3 analysis/verify_4010.py             # -> 4010 格式驗證
```

> **⚠ 派發數是 96，不是 158。** `sub_6F4690` 的跳表是 **byte 重映射**：
> `ecx` 是從 `BYTETAB + (id - BASE)` 讀出的 byte，值 10 = 「沒有 case」。
> 舊解碼按索引直接讀，憑空生出 62 個不存在的 id（79/119/170/203 等）。
> 詳見 `analysis/15_dispatch_correction.md`。
>
> 已實作的封包（6011/6077/3002/6167/7415/3450）**不受影響**，
> 因為它們的 handler 都是靠 unicorn 執行驗證獨立確認的。

### ⚠ 派發其實有三層

封包進來的真正入口是 **基類** `CInterfaceLayer::sub_5EB290`（66 個 id）。
它自己處理 36 個，另外 30 個轉給**介面 76 = `CInterfaceLayer_Tournament`**
（`sub_5EB9C0`，用 `push 0x4C` 取，檢查 `iface+148` 是否存活）。

`sub_6F4690` **只是大廳層**。房間層是另一個 switch：
`CInterfaceLayer_Room::sub_80D250`，**107 個 id**。

**43 個 id 同時出現在兩層，其中 40 個在兩層指向不同的 handler。**
例如 4010 在大廳層是 `sub_B0CDE0`、在房間層是 `sub_812930`（房間內玩家列表）。
所以路由不能只看 id，必須知道玩家目前在哪一層。

| 層 | 模組 | id 數 |
|---|---|---|
| 基類 | `fssb/base_ids.py` | 66（36 本地＋30 轉錦標賽） |
| 大廳 | `fssb/lobby_ids.py` | 96 |
| 房間 | `fssb/room_ids.py` | 107 |
| 錦標賽 | `fssb/tournament_ids.py` | 30（全為伺服器→客戶端） |

**58 個 id 只存在於基類層**，兩個下層表都沒有。

### 錦標賽層是單向的

`fssb/tournament_ids.py` 的 30 個 id **客戶端一個都不發**；它只送 22 個
請求 id（`REQUESTS`，8360→8362 之類的配對），伺服器回對應的回應。

⇒ **這一層只需要「構造」封包，不需要「解析」**。另外 `8365` 雖然被基類層
轉發，但錦標賽層沒有對應的 case，客戶端會**靜默丟棄**，不必實作。

> 順帶解掉一個長期懸案：帳本說的「8 個 vtable arm」裡，有 5 個
> （5202/6030/6084/6835/7112）**在房間層是普通 case**，handler 就在表上，
> 根本不用解 vtable；另外 3 個（6420/6421/8281）屬於基類層，`VT[n]`
> 就是 `(*this)[n]`。見帳本 §5b。
>
> 另外修掉一個舊錯誤：`lobby_ids.py` 曾有 5 個 id（4010/6017/6896/7301/8070）
> 的 handler 被寫成 `sub_68E9F0`。那是**單例 getter**，不是 handler——
> 舊掃描取了 arm 裡第一個 `call`，而這 5 個 arm 都是先取單例再呼叫。
> 現已跳過 getter，改取它之後的 `call`。

房間畫面的三支封包：

```
3006  12 B   mode, arg, code           code 決定子畫面（this+1228）
3008  16 B   mode, arg, code, status   status!=0 才顯示訊息
             status==1 && code==-1     = 進入房間
3012  23/63B v21=0/2 短版, v21=1 完整房間記錄（33B 名稱 + 5 組配對）
```

`3006` 和 `3008` 共用 `-20` / `-21` / `-31` 三個訊息碼。推導見
`analysis/13_room_status.md`。

> `dispatch_table.py` 只解跳表；`sub_6F4690` / `sub_5ECE70` 還有一批
> 內聯 `case 0xNNNNu:` arm（分別 21 / 43 個），由
> `build_lobby_ids.py` 透過 `merge_into()` 補進 `inline_cases`，
> 否則像 6011 這種 id 會被漏掉。
