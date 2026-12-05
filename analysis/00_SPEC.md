# 協議規格總結（第一階段完成）

> 本文是**實作伺服器時的單一入口文件**。把第 1～4 章的結論收斂成一頁可操作的規格。
> 細節與逆向證據在 `01_transport.md`～`04_incoming_packets.md`。

---

## 一、連線建立

```
Client                                              Server
  │                                                   │
  │──── TCP connect 203.73.22.71:10001 ──────────────►│
  │                                                   │
  │──── #10 連線請求（未編碼，8-byte 框架）──────────►│
  │◄─── #11 金鑰交換（未編碼，≥16 bytes）─────────────│
  │──── #12 金鑰確認（未編碼）───────────────────────►│
  │                                                   │
  │════ 之後所有封包都經 CTCPPacketCoder 編碼 ════════│
```

### 握手封包格式

| 封包 | num | 內容 |
|---|---|---|
| #10 連線請求 | `10` | 8-byte 框架（num=10, len=0） |
| #11 金鑰交換 | `11` | `[3..6] = skey ^ 0x4538A4F9`、`[7..10] = ckey ^ 0x177F4ED2` |
| #12 金鑰確認 | `12` | 空 |

握手階段**不經過編碼器**（`coder[+4]/[+8]` 尚未設為 1）。
收到 #12 後 `ProcessCoderPacket` 把兩個旗標設為 1，之後才開始編碼。

**⇒ 伺服器必須在 #11 回送金鑰，並用同一組金鑰初始化 `ServerCoder`。**
現成實作：`analysis/tcp_coder.py`（已與真實 exe 對跑 600/600 通過）。

---

## 二、封包框架（兩層）

### 第一層：CTCPPacketCoder（加密層）

握手後每個 TCP 段都是：**8-byte 編碼標頭 + 已編碼的 payload**

```
offset 0..7 : 8-byte 標頭（num / len 都經過金鑰編碼）
offset 8..  : payload（Encode/Decode 逐 byte 處理）
```

`num` 是通道編號（客戶端固定 32118），`len` 是 payload 長度。
**這一層與遊戲封包 ID 無關。**

出向與入向的編碼**不互逆**（不同金鑰、不同排列、各自滾動），
`tcp_coder.py` 內 `srv_encode` / `srv_decode` 已分別實作。

### 第二層：遊戲封包（5-byte 標頭）

第一層的 payload 就是：

```
[0]      checksum = Σ bytes[1 .. 4+payloadLen] & 0xFF
[1..2]   封包 ID  (u16 LE)      ← 分派依據
[3..4]   payloadLen (u16 LE)
[5..]    payload
```

總長度 = payloadLen + 5，合法範圍 `5 ≤ 總長 ≤ 0x4000`。

**伺服器送包時 payloadLen 必須等於實際長度**（客戶端有越界讀 bug，
見 `02_game_packet.md` §2.1.1，不要依賴它）。

### 完整送出流程（伺服器視角）

```python
payload = game_payload(id, fields)          # 第 3/4 章的欄位表
pkt     = build_game_header(id, payload)    # 5-byte 標頭 + checksum
frame   = srv_encode(32118, pkt)            # 8-byte 標頭 + 編碼
sock.sendall(frame)
```

---

## 三、封包 ID 總覽（594 個）

| 分類 | 數量 |
|---|---|
| 總 ID 數 | **594** |
| C→S 專用 | 419 |
| S→C 專用 | 89 |
| 雙向 | 87 |
| C→S 有型別欄位（Composer） | 102 |
| C→S 不透明 blob（`sub_C6E600`） | 410 |
| S→C 有欄位表（handler） | 149 |

**格式已知率：576 / 594 = 97%。** 剩下 20 個是控制碼或未實作的預留 ID。

### 伺服器要處理的三種情況

1. **雙向 + 兩邊都有欄位表（49 個 ID）** → 格式完全確定，直接實作
2. **只有 Composer（C→S）** → 客戶端會送，伺服器只需解析
3. **只有 handler（S→C）** → 伺服器要主動送，欄位表在 `incoming_packets.json`

---

## 四、封包分派器（客戶端收到封包後去哪）

| 分派器 | 場景 | case 數 |
|---|---|---|
| `sub_A25300` | 遊戲中 | 80 |
| `sub_A4BE60` | P2P | 72 |
| `sub_979E30` | 遊戲廣場 | 63 |
| `sub_6F1310` | 大廳 | 39 |
| `sub_A91D30` | VS 大廳 | 35 |
| `sub_82DBC0` | 房間 | 29 |
| `sub_6C9C10` | 商城 | 14 |

分派依據是 5-byte 標頭的 `[1..2]`；呼叫形式
`(*(*(this)+252))(this, id, pkt, len)`。

---

## 五、實作狀態

傳輸層已完成並**用真實 exe 機器碼驗證**（`server/tests/test_vs_real_client.py`）：
伺服器產生的位元組餵給原版 `GetPacketLen` / `DecodePacket` / decomposer，
60/60 全部接受。

| 層 | 狀態 |
|---|---|
| TCP 框架 + 加密 | ✅ `fssb/coder.py`、`fssb/tcp_coder.py` |
| 握手 #10→#11→#12 | ✅ `fssb/transport.py` |
| 5-byte 遊戲標頭 | ✅ `fssb/packet.py` |
| payload 欄位讀寫 | ✅ `fssb/fields.py`（含座標壓縮） |
| 大廳／房間 handler | ⬜ 僅骨架，回 echo/log |
| 遊戲中／P2P | ⬜ 未實作 |

跑起來：

```sh
python3 server/main.py -v          # 0.0.0.0:10001
./server/run_tests.sh              # 三組測試
```

## 六、實作優先順序建議

| 階段 | 內容 | 依據 |
|---|---|---|
| 1 | TCP  listen、握手 #10→#11→#12、`tcp_coder.py` | 第一章 |
| 2 | 5-byte 標頭組包／解包 + checksum | 第二章 |
| 3 | 大廳階段（`sub_6F1310` 的 39 個 case） | `dispatchers.json` |
| 4 | 房間階段（29 個） | 同上 |
| 5 | 遊戲中（80 + 63 個） | 同上 |
| 6 | P2P（72 個，RakNet/ENet 雙棧） | 尚未分析 |

**認證與資料庫目前不在範圍內** —— 第 6 章會說明登入流程在哪裡被略過
（`Option.ini` 直接寫死 IP，沒有帳密輸入的封包）。

---

## 六、檔案清單

| 檔案 | 內容 |
|---|---|
| `01_transport.md` | TCP 框架、CTCPPacketCoder 編碼表、握手 |
| `02_game_packet.md` | 5-byte 遊戲層、checksum、OOB 漏洞 |
| `03_composer_fields.md` | 145 個 Composer 欄位表（C→S） |
| `04_incoming_packets.md` | 119 個 handler 欄位表（S→C）+ 交叉驗證 |
| `CORRECTION_02.md` | 送包 API 的正確解讀（推翻早期結論） |
| `tcp_coder.py` | **可直接使用的編解碼器**（600/600 驗證） |
| `packet_db.json` | 594 個 ID 的總表（JSON） |
| `composer_schemas.json` | Composer 欄位表（JSON） |
| `incoming_packets.json` | Handler 欄位表（JSON） |
| `dispatchers.json` | 7 個分派器的完整 case 表 |
| `server/` | **可執行的伺服器**（傳輸層已完成） |
