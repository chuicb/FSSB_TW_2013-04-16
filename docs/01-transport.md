# 01 — TCP 傳輸層

本章說明客戶端與伺服器之間的 TCP 連線建立、握手與封包框架（framing）。
**加解密本身見 `02-crypto.md`。**

---

## 1. 類別與職責

| 類別 | 位址 | 職責 |
|---|---|---|
| `CTCPClient` | `sub_C71CC0` (ctor) | 一般 TCP 連線（遊戲伺服器） |
| `CTCPPacketCoder` | `sub_C73070` / `sub_C78BA0` / `sub_C78740` | 加解密 |
| `CWSASocket` | `sub_C78ED0` | socket 包裝 |
| `CLogicLayer` 各子類 | — | 業務層 opcode 分派 |

### `CTCPClient` 記憶體佈局（**[A]** 由 `sub_C71CC0`/`sub_C71E90`/`sub_C72AF0` 等交叉推得）

| Offset | 型別 | 意義 |
|---|---|---|
| `+0x00` | vftable | |
| `+0x04` | `int` | **連線中旗標**（`1` = connected，`sub_C728F0` 關閉時清 0） |
| `+0x08` | `CWSASocket*` | socket 物件（`+0x04` 內是 SOCKET handle） |
| `+0x1E` … `+0x801E` | `BYTE[0x8000]` | **32 KB 環形接收緩衝區**（`this+30`） |
| `+0x801E` (`32798`) | `WORD` | 環形緩衝區 read offset（`m_rd`） |
| `+0x8020` (`32800`) | `WORD` | 環形緩衝區 可用位元數（`m_avail`） |
| `+0x8024` | | 加密旗標區（見 `02-crypto.md`；`+0x24` 是 `coder.enable`） |
| `+0x805C` (`32860`) | `CTCPPacketCoder` | 加解密器（`.enable` = `32868` = `+0x24`） |
| `+0x81A4` | `CLockCritical` | recv 鎖 |
| `+0x81C0` | `CLockCritical` | send 鎖 |
| `+0x8200` | `deque<WORD>` | 收件佇列（`sub_C72DB0` pop、`sub_C72E70` push） |

### `CTCPPacketCoder` 佈局

完整欄位表見 `02-crypto.md` §2（那是全文件最精確的一張表）。

---

## 2. 連線流程

```text
                                 CTCPClient
  使用者/系統呼叫 ────────────►  sub_C72710(ip, port)   ← 建立
                                  │
                                  ├─ WSASocketA(AF_INET, SOCK_STREAM)  (sub_C790A0)
                                  │    setsockopt(SO_RCVBUF=81960, SO_SNDBUF=245880)
                                  ├─ memset 環形緩衝區 0x8000
                                  ├─ m_rd = m_avail = 0
                                  ├─ sub_C72D20(): 取得本機 IP（gethostname/gethostbyname）
                                  ├─ connect()
                                  └─ m_connected = 1
                                     sub_C72AF0(this, /*opcode*/10, /*len*/0, NULL)  ← 【送 opcode 10】
                                         while (m_connected) {
                                             sub_C71FA0(this);                    ← recv loop
                                             while (sub_C72330(...)) {            ← 取出一個完整封包
                                                 CTCPClient::ProcessCoderPacket(…) ← 見 §5
                                                 …交給上層…
                                             }
                                         }
```

### 2.1 `sub_C71FA0` — 接收

**[A]** `select()` 非阻塞輪詢 → `recv()` 至環形緩衝區。
錯誤處理（會寫 `%04u_%02u_.._LogOut_*.log` 並呼叫 `sub_C728F0` 斷線）：

| 條件 | 動作 |
|---|---|
| `recv() == 0` | 對端關閉 → 斷線 |
| `WSAGetLastError() == 10035` (`WSAEWOULDBLOCK`) | 正常，忽略 |
| `WSAGetLastError() == 10054` (`WSAECONNRESET`) | 靜默斷線 |
| 其他錯誤 | 寫 log + 斷線 |

### 2.2 `sub_C72330` — 拆包（framing）

**[A]** 參數：`(out_opcode, out_len, out_buf)`

```c
len = sub_C78660(coder, ringbuf, m_rd, m_avail);   // 見 02-crypto.md §3
if (len < 0) return 0;                    // 資料不足 / 長度不合法
*out_len = len;
memcpy(out_buf, ringbuf + m_rd + 8, len - 8);       // 扣掉 8 位元組加密標頭
if (m_avail >= 8 && m_avail <= 0x8000) {
    if (sub_C78740(coder, ringbuf, m_rd, out_buf, len-8, out_opcode) >= 0) {
        m_rd = (m_rd + len) & 0x7FFF;
        m_avail -= len;
        *out_len -= 8;
    }
}
```

> **關鍵事實**：`sub_C78660` 只用來「探測」長度（不推進狀態），
> 真正解密與消耗狀態是在 `sub_C78740`。**若在探測階段就推進金鑰，會整個錯亂。**

### 2.3 `sub_C72AF0` — 送包

**[A]** 參數：`(opcode, payload_len, payload_ptr, out_err)`

```c
total = payload_len + 8;
buf   = malloc(total);  memset 0;
*(WORD*)(buf+4) = opcode;      // 佔位，等下被加密覆蓋
*(WORD*)(buf+6) = payload_len; // 佔位
memcpy(buf+8, payload, payload_len);
sub_C78BA0(coder, buf, total);         // ← 加密（就地）
send(sock, buf, total);                // 若沒送完會續送
```

逾 2048 bytes 的封包會改走 `WSASend` 動態緩衝（`v15 = len > 0x800`）。

### 2.4 `sub_C728F0` — 斷線

```c
if (m_connected) { shutdown(sock, 2); closesocket(sock); m_connected = 0; sub_C72E70(this, 5); }
```

`sub_C72E70(5)` 把 **opcode 5** 推入收件佇列，讓上層以「假封包」得知斷線。

### 2.5 其他控制 opcode（連線層保留）

| opcode | 方向 | 意義 | 依據 |
|---|---|---|---|
| `10` | C→S | **上線通知**（connect 後立即送，0 payload） | [A] `sub_C72710` |
| `11` | C→S | **C2S_KEY 金鑰交換**（見 §3） | [A] `CTCPClient::ProcessCoderPacket` |
| `12` | S→C | **金鑰確認**（0 payload） | [A] `sub_C72F40` 內 `sub_C72AF0(this,12,0,0,0)` |
| `5` | 內部 | 斷線事件注入 | [A] `sub_C728F0` |
| `32118` | C→S | 「封包送失敗」上報（`sub_C6E650(32118, failed_op, ret, wsaerr)`） | [A] |

---

## 3. 握手：opcode 11（C2S_KEY）

### 3.1 客戶端解析（`CTCPClient::ProcessCoderPacket`, `0x00C72F40`，**[A]** 有組語複驗）

```c
int CTCPClient::ProcessCoderPacket(int this, __int16 usPacketNum, unsigned __int16 usPacketLen, int a4)
{
  if (usPacketLen < 16 || usPacketNum != 11)     // ← 注意：len 是「扣掉 8 標頭後」的長度
      return 0;                                  //   所以實際封包 = 8 + 16 = 24 bytes
  int skey = *(DWORD*)(a4 + 3);                  // payload[3..6]
  int ckey = *(DWORD*)(a4 + 7);                  // payload[7..10]
  int k1, k2;
  sub_5C8D60(&k1, &k2);                          // k1 = 1161474809 (0x453AB2F9)
                                                 // k2 =  394193426 (0x177EEA12)
  skey ^= k1;
  CTCPPacketCoder::InitializeInstance(this + 32860, skey, k2 ^ ckey);
  coder.enable = 1;                              // streambuf::unbuffered(coder,1) → [+0x08]=1
  sub_C72AF0(this, 12, 0, NULL, NULL);           // 回 opcode 12
  coder.seq_counter = 1;                         // SchedulingRing::SetOwningNode(coder,1) → [+0x04]=1
  return 1;
}
```

### 3.2 payload 佈局（16 bytes）

| Offset | Size | 型別 | 欄位 | 說明 |
|---|---|---|---|---|
| 0 | 1 | u8 | `unknown0` | 未使用（客戶端不讀） |
| 1 | 2 | u8[2] | `unknown1` | 未使用 |
| 3 | 4 | u32 | `skey_raw` | 經 `^0x453AB2F9` 後為 `skey`（→ coder+0x3C） |
| 7 | 4 | u32 | `ckey_raw` | 經 `^0x177EEA12` 後為 `ckey`（→ coder+0x34） |
| 11 | 5 | u8[5] | `unknown2` | 未使用（可能為版本/雜湊，**[?]**） |
| — | 8 | — | *(加密標頭)* | 封包本身的 8 bytes 標頭，在 payload 之外 |

> **[?] 尚未確認**：offset 0–2 與 11–15 的用途。客戶端 `ProcessCoderPacket` 完全不讀，
> 但**伺服器可能驗證**。開發期先填 0；若客戶端/伺服器版本有簽章驗證需再查。
> **[A] 2026-12 完全釐清**：**op 10 / 11 / 12 都是明文 8-byte 標頭**。
> 客戶端**送出** op 11 時 `send_enable`（`coder+0x04`）仍為 0，
> `sub_C78BA0` 開頭就 return，所以 `op@[4..5]`、`len@[6..7]` 沒有被 XOR，`[0..3]` 是 0。
> 接收端走 `recv_enable==0` 分支讀同樣的欄位。
> `sub_C72F40` 的順序是 `InitializeInstance` → `recv_enable=1` → 送 op 12 → `send_enable=1`。
> 完整推導見 `02-crypto.md` §6。
>
> **[A] 修正**：`sub_C73070(skey, ckey)` 的第 1 個參數存進 `coder+0x3C`、
> 第 2 個存進 `coder+0x34`。而 `K = coder[0x34] ^ coder[0x3C]`，
> 所以 `K = skey ^ ckey`（順序不影響 XOR，但欄位語意要對）。

### 3.3 `skey` / `ckey` 產生方式（客戶端側，**[B]**）

`sub_C6E650(32118, 11, skey, ckey)` 的呼叫端決定。金鑰來源是**時間 + 進程/機器資訊**的組合，
但因為伺服器只需要「收到什麼就用什麼」，**重寫伺服器不需要複製金鑰產生邏輯**，只要能正確解析即可。
（客戶端會在 `sub_C5…`/`sub_BE26B0` 一帶取 `GetTickCount` 等值混合，**[C]**。）

---

## 4. 封包框架（framing）總覽

```text
 0        1        2        3        4        5        6        7
 +--------+--------+--------+--------+--------+--------+--------+--------+
 | B0     | B1     | B2     | B3     | B4     | B5     | B6     | B7     |
 +--------+--------+--------+--------+--------+--------+--------+--------+
 |<----------------- 4 bytes: 序號/標籤 (seq / tag) -------------->|
 |                  |<--------------- 4 bytes: (opcode, length) ---->|
 +--------+--------+--------+--------+--------+--------+--------+--------+
 |  payload (length - 8 bytes)，以 XOR 金鑰流加密                        |
 +-----------------------------------------------------------------------+
```

實際 byte 位置是**打散**的（防護措施），精確定義**只能**看 `02-crypto.md` §3/§4，
那裡有逐 byte 的擺放表與可執行程式碼。**不要憑這張圖實作。**

### 4.1 長度上限

| 限制 | 值 | 出處 |
|---|---|---|
| 單一封包總長上限 | `0x8000` (32768) | `CPacketComposer` 內部緩衝 `0x4000` payload + 8 |
| `CPacketComposer` payload 上限 | `0x4000` (16384)，`sub_C6F940()` 回傳 `0x4000` | [A] |
| `CPacketDecomposer` 緩衝 | `0x4000` | [A] |
| 加密器接收環形緩衝 | `0x8000` | [A] |
| 送出時的堆疊最佳化門檻 | `0x800` (2048) | [A] `sub_C72AF0` |
| 合法封包最小長度 | 8 (僅標頭) | [A] `sub_C6EF10` 檢查 `5 ≤ n ≤ 0x4000`（明文） |

### 4.2 `CPacketComposer` / `CPacketDecomposer` 物件佈局（**[A]** `sub_C6EDA0`/`sub_C6F480`/`sub_C6EF10`）

**CPacketComposer**（大小 ≈ 0x4004，實際配置 0x4004 對齊）

| Offset | 型別 | 說明 |
|---|---|---|
| `+0x00` | vftable | |
| `+0x04` | u8 | **checksum**（`sub_C6F4C0` 計算） |
| `+0x05` | u16 | **opcode** |
| `+0x07` | u16 | **payload 長度**（不含 checksum/opcode/長度本身） |
| `+0x09` … `+0x4008` | u8[0x4000] | 資料本體 |
| `+0x4004` (`16388`) | u16 | **寫入游標** `m_pos`，初始 5 |
| `+0x400C` (`16396`) | u8[16] | 16 byte 附加欄位（`sub_C6F380`/`sub_C6F3B0` 存取） |

**CPacketDecomposer**

| Offset | 型別 | 說明 |
|---|---|---|
| `+0x00` | vftable | |
| `+0x04` | u8 | checksum（驗證用） |
| `+0x05` | u16 | opcode |
| `+0x07` | u16 | payload 長度 |
| `+0x09` … | u8[0x4000] | 資料 |
| `+0x4004` | u16 | 讀取游標 `m_pos`，初始化為 5 |
| `+0x4008` | int | **valid 旗標**（`sub_C6EEB0`=1 / `sub_C6EED0`=0） |
| `+0x400C` | u8[16] | 16 byte 附加欄位 |

### 4.3 明文模式（未加密）下的 framing

`CPacketComposer::sub_C6F4C0()`（封包 finalize）產生**明文** 5 bytes 標頭：

```c
*(WORD*)(this+7) = *(WORD*)(this+16388) - 5;   // payload_len = m_pos - 5
*(BYTE*)(this+4) = 0;                          // checksum 歸零
BYTE sum = 0;
for (i = 1; i < payload_len + 5; ++i)
    sum += ((BYTE*)this)[i+4];                 // 累加 [1 .. 4+payload_len]
*(BYTE*)(this+4) = sum;                        // 存回 offset 4
```

→ 明文封包 = `[sum:u8][opcode:u16][len:u16][payload:len]`，**共 5+len bytes**。

`CPacketDecomposer::sub_C6EF10(buf, len)` 驗證相同規則（`5 ≤ len ≤ 0x4000`，checksum 相符才設 valid）。

**使用時機**（**[A]**）：
- `dword_11B69B0 == 1`（`TestCharData.xml` 的 `TestMode = 1`，單機測試）
- 或 `(LogicLayer+4740 & 0x2F) != 0`（**非** 一般線上模式；`4740` 是「目前連線型別」）

一般線上（`Option.ini` 正常啟動）**一律走 8-byte 加密標頭**，走的是 `sub_C78BA0` 路徑。

---

## 5. 封包收送的狀態機（重點）

```text
  ┌──────────────┐  connect()   ┌─────────────────┐ 收到 op11   ┌──────────────────┐
  │ DISCONNECTED │─────────────►│ send_en=0       │────────────►│ send_en=1        │
  │  (無 coder)  │  送 op10     │ recv_en=1(?)    │  回 op12    │ recv_en=1        │
  └──────────────┘              └─────────────────┘             └──────────────────┘
```

> **[A] 2026-12 修正**：舊版把 `enable` 當成**單一**旗標，那是錯的。
> `CTCPPacketCoder` 有**兩個**互不相干的旗標：
>
> | 旗標 | 位置 | setter | 控制 |
> |---|---|---|---|
> | `send_enable` | `+0x04` | `sub_C733E0` | `sub_C78BA0`（Encode）開頭就 `cmp [eax+4],0 / je ret` |
> | `recv_enable` | `+0x08` | `sub_C73400` | `sub_C78660` 選分支、`sub_C78740` 選分支 |
>
> `sub_C73070`（`InitializeInstance`）把**兩個都設 0**，
> 然後 `sub_C72F40` 依序 `recv_enable=1` → 送 op 12 → `send_enable=1`。

- `recv_enable == 0`：長度讀 `buf[rd+6..7]`，opcode 讀 `buf[rd+4..5]`（offset 0 是 checksum）
  → 對應上面 §4.3 的 5-byte 明文標頭。
- `recv_enable == 1`：走加密分支（長度讀 `[2]/[4]`，opcode 讀 `[6]/[0]`）。

> **[A] 明文模式的長度語意**：`sub_C78660` 的兩條分支**都**回傳 `v + 8`
> （加密分支是 `(raw ^ k16) + 8`，明文分支是 `(buf[rd+6] | buf[rd+7]<<8) + 8`）。
> 明文封包的 `len` 欄位本來就是 payload 長度，所以 `+8` 得到的「總長」會比實際長 3 bytes；
> 但 `sub_C72330` 之後又把 `*a3`（總長）減 8 才 `memcpy`，兩次誤差**正好抵銷**，
> 因此明文路徑也能正確運作。這種「兩個 bug 互相抵消」的寫法很容易在重寫時被破壞。

> **建議**：伺服器**只支援加密 8-byte 標頭**。明文模式只在單機 `TestMode=1` 出現。

---

## 6. 其他傳輸層事實

| 事實 | 依據 |
|---|---|
| `WSAStartup(0x101, …)`，要求 Winsock 2.1 | [A] `sub_C77C30` |
| `timeBeginPeriod(1)` 提高計時器精度 | [A] |
| socket 選項 `SO_RCVBUF=81960`、`SO_SNDBUF=245880` | [A] `sub_C790A0` |
| TCP（`SOCK_STREAM`），不做 Nagle 關閉 | [A] |
| 逾時：`sub_C781E0(fd, &flags, ms)` 是 `select()` 包裝 | [A] |
| 另有 **RakNet** P2P 通道（`FSP2PNetRaknet`、`FSP2PNetPacketQueue`）用於球賽同步 | [A] 類名 |
| `BroadCast/FS.txt` 為公告文字檔快取（非網路格式） | [B] |
