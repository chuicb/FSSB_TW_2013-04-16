# 第 2 章：遊戲層封包結構（5-byte 內層標頭、Composer/Decomposer）

> 本章講的是「TCP 編碼層」裡面**再包一層**的遊戲封包結構。
> 上一章的 8-byte 標頭是傳輸偽裝；本章的 5-byte 標頭才是真正的「封包 ID + 長度」。

```
┌───────────────────────────────────────────────────────────────────┐
│ TCP 線路（第 1 章 CTCPPacketCoder 產生的 8-byte 混淆標頭 + 主體）    │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │  5-byte 遊戲標頭                                             │  │
│  │  [0] checksum (u8)                                          │  │
│  │  [1..2] packet number (u16 LE)   ← 真正的封包 ID             │  │
│  │  [3..4] payload length (u16 LE)  ← 不含這 5 bytes            │  │
│  ├─────────────────────────────────────────────────────────────┤  │
│  │  payload（各封包自己的欄位）                                  │  │
│  └─────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────────┘
```

---

### 2.1 5-byte 標頭的精確定義（★★★）

由 `sub_C6F480`（Composer 初始化）、`sub_C6F4C0`（Finalize）、`sub_C6EF10`（Decomposer 驗證）三支函式確定：

```c
// 建立：CPacketComposer::possible_ctor_or_dtor_0(this, packetId)
int sub_C6F480(int this, __int16 packetId)      // 0x00C6F480
{
    *(_WORD *)(this + 16388) = 5;               // write cursor = 5（跳過標頭）
    *(_BYTE  *)(this + 4)    = 0;               // [0] checksum 先歸零
    *(_WORD  *)(this + 5)    = packetId;        // [1..2] ★ 封包 ID（小端）
    *(_WORD  *)(this + 7)    = 0;               // [3..4] payload 長度，之後回填
}
```

**注意 Composer 物件佈局**：

| 位移 | 內容 |
|---|---|
| `+0` | vftable |
| `+4` | 封包緩衝區起點（`[0]` checksum、`[1..2]` id、`[3..4]` len）|
| `+16388` | write cursor（初始 5）|
| `+16390` | 16-byte GID（`sub_C6F380` / `sub_C6F3B0` 存取，`+16396`）|

`unknown_libname_827(this)` = `this + 4`（緩衝區指標）
`unknown_libname_828(this)` = `this + 4`（同上，IDA 分成兩個名字）

**Finalize**（送包前必呼叫）：

```c
unsigned int sub_C6F4C0(int this)               // 0x00C6F4C0
{
    *(_WORD *)(this + 7) = *(_WORD *)(this + 16388) - 5;   // payloadLen = cursor - 5
    *(_BYTE *)(this + 4) = 0;                              // checksum = 0
    for (i = 1; i < *(u16*)(this+7) + 5; ++i)              // i = 1 .. payloadLen+4
        *(_BYTE *)(this + 4) += *(_BYTE *)(i + this + 4);  // checksum += bytes[1..]
    // 即：checksum = sum(bytes[1 .. payloadLen+4]) & 0xFF
}
```

**⇒ checksum 定義：**

```
checksum = ( Σ bytes[i]  for i = 1 .. payloadLen+4 ) & 0xFF
```

也就是「**除了 checksum 自己以外的所有位元組（含 id 與 len）之總和 mod 256**」。

**驗證**（`sub_C6EF10`，Decomposer 收包時）：

```c
int sub_C6EF10(int this, void *Src, u16 a3)     // 0x00C6EF10
{
    if (a3 > 0x4000 || a3 < 5) return 0;        // ★ 長度範圍 [5, 16384]
    *(_DWORD *)(this + 16388) = 5;              // read cursor = 5
    memset(this + 4, 0, 0x4000);
    memcpy(this + 4, Src, a3);
    v6 = 0;
    for (i = 1; i < *(u16*)(this+7) + 5; ++i)   // i = 1 .. payloadLen+4
        v6 += *(_BYTE *)(i + this + 4);
    if (v6 != *(_BYTE *)(this + 4)) return 0;   // checksum 不符 → 丟棄
    sub_C6EEB0(this);                           // 標記「有效」
    return 1;
}
```

> **★ 重要：`sub_C6EF10` 的呼叫者全部忽略回傳值。**
> 例如 `sub_A58E70`（FSP2PNet 接收入口）：
> ```c
> sub_C6EF10((int)v10, Src, a4);      // 回傳值沒人用
> ...
> sub_A4BE60(v10, v6, v7, v8, v9);
> ```
> 而 `sub_A4BE60` 內的 handler 一律先呼叫 `sub_C6EFF0` / `sub_C6F050` 讀欄位；
> 若 checksum 不符，`sub_C6EEB0` 沒被呼叫 → `[+16392]`（valid flag）為 0
> → `sub_C6EFF0` 回傳 0 → **封包被靜默丟棄，錯誤 ID 也不會被發現**。
>
> **⇒ 伺服器送出的每個封包都必須算對 checksum，否則客戶端不會報錯，只會「沒反應」。**

### ⚠️ 2.1.1 客戶端的一個真實缺陷（伺服器可安全忽略，但要知道）

`sub_C6EF10` 只檢查 `a3 <= 0x4000`（**傳入長度**），
但迴圈的上界用的是**封包內的 `plen` 欄位**：

```c
for (i = 1; i < *(u16*)(this+7) + 5; ++i)        // ★ 上界是 plen，不是 a3
    v6 += *(_BYTE *)(i + this + 4);
```

如果攻擊者送來 `a3 = 10` 但 `plen = 0xFF04` 的封包，迴圈會讀到物件邊界之外
（`this+4 ... this+0xFF09`），而 Decomposer 物件只有 `0x4010` bytes。
實測：在 emulator 中餵入 `02 72 05 04 ff 5f 63 d2 f3` 會發生
「checksum 竟然通過」（讀到相鄰的零記憶體，湊出 `0x02`）→ **心跳/任意封包可被偽造**。

**伺服器實作建議**：
- 自己送出的封包永遠保持 `plen == 實際長度`，不要利用這個漏洞。
- **接收**客戶端封包時，仍要用 `plen == 收到的長度 - 5` 做嚴格校驗，
  避免把畸形封包當成合法指令。

（這個缺陷也解釋了為何 `CharacterLoadFlag.log` 之類的日誌偶爾會出現詭異條目。）

---

### 2.2 Composer 讀寫 API 完整表（★★★）

#### 寫入（Composer，`this` 為 composer 指標）

| 函式 | 位址 | 寫入型別 | 實作 |
|---|---|---|---|
| `sub_C6F530` | 0x00C6F530 | `bytes` | `memcpy(buf+cursor, src, size); cursor += size` |
| `sub_C6F580` | 0x00C6F580 | `u16` | `*(u16*)(buf+cursor) = *src; cursor += 2` |
| `sub_C6F5C0` | 0x00C6F5C0 | `u16` | 同上（值版） |
| `sub_C6F600` | 0x00C6F600 | `u16` | 同上（另一值版） |
| `sub_C6F680` | 0x00C6F680 | `u8` | `buf[cursor++] = value` |
| `sub_C6F6C0` | 0x00C6F6C0 | `u32` | `*(u32*)(buf+cursor) = *src; cursor += 4` |
| `sub_C6F740` | 0x00C6F740 | `u32` | 同上 |
| `sub_C6F780` | 0x00C6F780 | `u32` | 同上 |
| `sub_C6F7C0` | 0x00C6F7C0 | `u32` | 同上 |
| `sub_C6F800` | 0x00C6F800 | `u32` | 同上 |
| `sub_C6F880` | 0x00C6F880 | `float` | 寫 4 bytes IEEE754 |
| `sub_C6F4C0` | 0x00C6F4C0 | — | **Finalize：回填長度 + 算 checksum** |

#### 讀取（Decomposer）

| 函式 | 位址 | 讀取型別 |
|---|---|---|
| `sub_C6F0E0` | 0x00C6F0E0 | `u8` |
| `sub_C6F140` | 0x00C6F140 | `u16` |
| `sub_C6F1A0` | 0x00C6F1A0 | `u32`（指標版） |
| `sub_C6F260` | 0x00C6F260 | `u32`（值版） |
| `sub_C6F080` | 0x00C6F080 | `bytes`（給 dest + len） |
| `sub_C6F950` | 0x00C6F950 | 剩餘長度 |

#### 查詢

| 函式 | 位址 | 回傳 |
|---|---|---|
| `sub_C6EFF0` | 0x00C6EFF0 | 封包 ID（`u16 @ +5`），無效時回 0 |
| `sub_C6F020` | 0x00C6F020 | **總長度** = `payloadLen + 5` |
| `sub_C6F050` | 0x00C6F050 | payload 長度（`u16 @ +7`） |
| `sub_C6F920` | 0x00C6F920 | `*(u16*)(this+16388)` → 取「寫入游標」；**Finalize 後等於總長度** |
| `sub_C6F9D0` | 0x00C6F9D0 | 鎖定（critical section RAII） |
| `unknown_libname_828` | 0x00C6EE80 | 緩衝區指標 `this + 4` |

---

### 2.3 從 Composer 到線路：完整送包路徑（★★★）

```c
// 典型的「送出一個封包」寫法（以 1035 為例）
char v8[0x401C];                                   // 16388+ 的堆疊 composer
CPacketComposer::possible_ctor_or_dtor_0(v8, 1035);
v9 = 0;                                            // scope guard
...
sub_C6F680((int)v8, someByte);                     // 寫欄位
sub_C6F680((int)v8, otherByte);
sub_A1A8D0(this, v8, 1);                           // ★ 交給傳送層
v9 = -1;                                           // 釋放 guard
return CPacketComposer::possible_ctor_or_dtor_2(v8);
```

`sub_A1A8D0`（0x00A1A8D0）是**遊戲層的統一送包函式**：

```c
void __thiscall sub_A1A8D0(_DWORD **this, unsigned __int16 *composer, int a3)
{
    if (sub_A01000(dword_11B5ED8) != 2 && ...)     // 不在 replay 模式
    {
        if ((...flags & 0x2F) != 0 || dword_11B69B0 == 1)
        {
            sub_A4BDA0(composer);                   // → FSP2PNet（P2P 直送，對戰中）
        }
        else
        {
            sub_C6F4C0((int)composer);              // ★ Finalize：算 len + checksum
            v5 = sub_C6F920(composer);              // 總長度
            v4 = unknown_libname_828(composer);     // 緩衝區
            v3 = sub_808D30();                      // 取得送包佇列
            sub_AEEFE0((int)v3, v4, v5, 1);         // 推入佇列
        }
    }
}
```

**⇒ 兩條路線：**

1. **TCP 路線**（大廳、房間、登入、商店…）：
   `sub_A1A8D0` → `sub_C6F4C0`（finalize）→ 佇列 `sub_808D30()` →
   `sub_AEACE0` 出佇列（見 `sub_A28000`）→ `sub_C6E600(id, len, data)` →
   `sub_C72AF0`（第 1 章的 8-byte 編碼）→ `WSASend`

2. **FSP2PNet 路線**（對戰中的即時同步）：
   `sub_A1A8D0` → `sub_A4BDA0(composer)` → 直接交給 P2P 插件

**（重要）TCP 送包 API 的真正語意（★★★ 已用 unicorn 驗證）**

客戶端有兩個送出 API，實際使用情況如下：

| API | 簽章 | 線路上的 payload | 使用情況 |
|---|---|---|---|
| `sub_C6E600` | `(id, len, dataPtr)` | `data[0..len)`（原樣） | **946 個呼叫點，真正在用** |
| `sub_C6E650` | `(id, field16, a, b)` | `u16 field16, u32 a, u32 b`（固定 10 bytes） | 949 個呼叫點，**全部是死碼** |

`sub_C6E650` 為何是死碼？每個呼叫點長這樣：

```c
v9 = 0;                                    // 編譯器把它優化成常數 0
v10 = sub_C6E600(6357, (char *)&v8 - (char *)&v7, &v7);
if ( v9 != 0 )                             // ← 永遠不成立
    sub_C6E650(32118, 6357, v10, v9);
```

`v9` 是「錯誤碼」變數，而這版的程式碼從來不檢查錯誤，所以
`if (v9 != 0)` 恆假 → **`sub_C6E650` 從未執行**。
這是原版程式碼的殘留（可能是除錯版本留下的 fallback 路徑）。

**⇒ 伺服器只需要實作 `sub_C6E600` 的格式：**
```
5-byte 遊戲標頭（checksum, id, len）+ 呼叫者自組的 payload
```

`sub_C6E650` 的 10-byte 格式（`u16, u32, u32`）在實務上不會出現，
但伺服器仍可支援以防萬一（某些罕見路徑可能觸發）。

**⇒ 封包 ID 就在 5-byte 標頭的 `[1..2]`，只有一個 ID，沒有雙重 ID。**
```
5-byte 標頭：[0]=checksum  [1..2]=封包ID(u16 LE)  [3..4]=payload長度(u16 LE)
payload   ：呼叫者自組
```

**驗證**（`analysis/verify_send_api.py`）：

```
=== sub_C6E600 / sub_C72AF0(id, len, data) ===
  id=6069  body=ab cd 01 02          -> id=6069 len=4 payload_match=True  OK
  id=6038  body=(empty)              -> id=6038 len=0 payload_match=True  OK
  id=7103  body=00 01 ... 07         -> id=7103 len=8 payload_match=True  OK

=== sub_C6E650 / sub_C72940(id, f16, a, b) : fixed 10-byte payload ===
  id=6069  f16=0001 a=11223344 b=DEADBEEF
     -> frame: id=6069 len=10(fixed 10) f16=0001 a=11223344 b=DEADBEEF  OK
```

---

### 2.4 接收路徑（★★★）

```c
// sub_A28000（CTCPClient 的 +248 封包泵，0x00A28000）
sub_808D30()                     // 取得佇列
sub_AEACE0(...)                  // 取出下一筆，v12 = 事件種類
switch (v12) {
  case 6:                        // ★ 完整封包
    sub_C6EF10(v9, ...)          // 用 Decomposer 驗證（checksum）
    v10 = sub_C6EFF0(v9)         // 取封包 ID
    (*(*(this)+252))(this, v10, pkt, len)   // → sub_A25300 分派
    break;
  case 4:  sub_A31450(...); break;
  case 7:                        // 內嵌封包：u16 ID + payload，原樣轉發
    break;
}
```

FSP2PNet 側的入口是 `sub_A58E70`（介面 `IFSP2PNetEventHandler`）：

```c
_DWORD *__stdcall sub_A58E70(int a1, int a2, void *Src, u16 a4, int *a5)
{
    if (a2 == 6) {
        CPacketDecomposer::possible_ctor_or_dtor_0(v10);
        sub_C6EF10((int)v10, Src, a4);
        v6 = a5[0]; v7 = a5[1]; v8 = a5[2]; v9 = a5[3];   // 16-byte GID
        sub_A4BE60(v10, v6, v7, v8, v9);                  // → 事件分派
    }
}
```

**⇒ 兩條接收路徑都共用同一套 5-byte 標頭 + checksum。**

---

### 2.5 封包 ID 命名慣例（依觀察）

| 範圍 | 用途 | 證據 |
|---|---|---|
| **10xx** | 對戰中即時狀態（移動、動作、技能、擊球） | `sub_A25300` / `sub_979E30` / `sub_A4BE60` 三處都有 1000–1047 |
| **11xx** | 特殊玩法 / 練習模式 | 1101–1103 |
| **12xx** | 結果 / 計分 | 1230, 1231, 1240–1245 |
| **13xx** | 比賽流程（開始/結束） | 1300, 1301, 1304, 1305 |
| **30xx** | 房間內狀態 | 3003, 3007 |
| **40xx** | 俱樂部 | 40001 |
| **50xx** | FSP2PNet 控制 | 5011, 5013, 5014, 5015 |
| **60xx** | 商店 / 道具（購買、庫存） | 6038, 6061, 6069, 6073, 6095, 6101 |
| **61xx / 63xx / 64xx** | 角色 / 外觀 / 技能 | 6151, 6330, 6343, 6345, 6411, 6413 |
| **65xx** | 金幣 / 點數 | 6500, 6501 |
| **66xx** | 聊天 / 社交 / 廣播 | 6600–6662 |
| **67xx** | 好友 / 隊伍 | 6702–6708, 6766, 6774, 6778, 6780 |
| **68xx** | 排行 / 統計 | 6812 |
| **71xx / 72xx** | 投票 / 舉報 | 7103 |
| **80xx / 84xx / 88xx** | 任務 / 成就 / 活動 | 8005, 8027, 8043, 8405, 8802 |
| **10000+** | 系統 / 大廳管理 | 10007, 10025–10032, 15003 |
| **20005 / 20006** | 跨伺服器 / 公告 | — |

> 這些分組是從「哪個分派器處理它」與「呼叫它的 UI 類別」交叉推得的
> （★★），並非官方文件。第 4 章會給出完整的 ID → 處理函式 → payload 對照表。

---

### 2.6 封包 ID 的完整清單（來自 145 個 Composer）

自動化抽取（`analysis/extract_composers.py`）找到 **145 個明確帶 ID 的 Composer 函式**，
涵蓋 **106 個不同 ID**。詳見 `analysis/composer_schemas.json`。

```
1000 1001 1003 1004 1007 1008 1009 1011 1012 1013 1015 1016 1017 1018 1019
1020 1021 1022 1023 1024 1025 1026 1027 1028 1029 1030 1031 1032 1033 1034
1035 1036 1037 1038 1039 1040 1041 1042 1043 1044 1045 1046 1047 1060
1101 1102 1103 1230 1231 1240 1241 1242 1243 1244 1245 1300 1301 1304 1305
5011 5013 5014 5015 6500 6501
6600 6601 6602 6603 6604 6605 6606 6607 6608 6609 6610 6611 6612 6613 6614
6615 6617 6618 6619 6620 6621 6622 6623 6625 6627 6628 6629 6630 6631 6632
6633 6640 6660 6661 6662
6702 6703 6704 6705 6708 20005
```

**另外**，`sub_C6E650(id, a1, a2, a3)` / `sub_C6E600(id, len, data)` 的直呼型
送包共有 **944 個呼叫點**，其中出現但不在上表的 ID（表示該封包用「手組緩衝」而非 Composer）：

```
1003 1023 3003 3007 4001 5001 6038 6061 6069 6073 6101 6151 6330 6335 6343
6345 6347 6349 6411 6413 6428 6766 6774 6778 6780 6812 7093 7103 8005 8027
8043 8405 8802 15003
```

出現頻率最高（前 12）：

| ID | 呼叫點數 | 推定用途 |
|---|---|---|
| 6069 | 30 | 商店購買 / 道具操作 |
| 6038 | 27 | 商店查詢 |
| 6330 / 6343 / 6345 | 18 各 | 角色裝備 / 外觀 |
| 7103 | 17 | 檢舉 / 投票 |
| 6101 / 6061 | 16 各 | 商店 / 庫存 |
| 6151 | 14 | 角色資訊 |
| 40001 | 11 | 俱樂部 |
| 6411 / 6428 | 10 各 | 技能 / 道具 |
| 1003 / 1023 | 9 各 | 對戰即時 |

---

### 2.7 Composer 函式的欄位自動抽取結果（範例）

`analysis/composer_schemas.json` 的格式：

```json
{
  "addr": "00990EE0",
  "ids": [1000],
  "nfields": 5,
  "fields": [
    ["u32", "a2"],
    ["u32", "a6"],
    ["float", "a3"],
    ["float", "a4"],
    ["float", "a5"]
  ]
}
```

以 **ID 1000**（`sub_A1AFF0`，0x00A1AFF0）為例，對應的 C 簽章：

```c
_DWORD *__thiscall CLogicLayer_Game::sub_A1AFF0(
        _DWORD **this, int ExecutingProxy, float a3, float a4, float a5, int a6)
// 送出的 payload 依序為：
//   u32   playerID     (= GetExecutingProxy 或傳入的 ExecutingProxy)
//   u32   a6
//   float a3, a4, a5
```

而 **ID 1035**（`sub_A1AE70`，0x00A1AE70）的 payload 是：

```
u8  playerIndex   (a2)
u8  flag          (a3)
```

**⇒ ID 相同、payload 相同的 Composer 會有兩個實作**（例如 `00990EE0` 與 `00A1AFF0` 都是 ID 1000）：
一個在 `CLogicLayer_GamePractice`（練習模式），一個在 `CLogicLayer_Game`（正規對戰）。
`sub_979E30` 的 case 1001 直接呼叫 `sub_A1B370`（非 composer），
而 `sub_A25300` 的 case 1001 也是 `sub_A1B370`——**兩者共用同一個解包器**。

---

### 2.8 完整的 payload 欄位語意（逐封包）

> 完整的 145 筆資料在 `analysis/composer_schemas.json`。
> 下表列出**已人工確認語意**的高價值封包；其餘依自動抽取的型別序列列出。

#### 對戰即時（1000–1047）

| ID | 名稱（推定） | Payload | 來源 |
|---|---|---|---|
| 1000 | 玩家移動 / 位置同步 | `u32 id, u32 tick, f32 x, f32 y, f32 z` | `sub_A1AFF0` / `00990EE0` |
| 1001 | 球員建立 / 出生 | 見 `sub_A1B370`（9 參數） | `sub_A1B370` |
| 1003 | 動作 / 運球 | 25 欄位 | `009940A0` / `00A241D0` |
| 1004 | 投籃 / 出手 | 10 欄位 | `009943F0` / `00A24850` |
| 1007 | 技能觸發 | 18 欄位 | `00991450` / `00A1BDA0` |
| 1008 | 技能結果 / 特效 | 30 欄位 | `00991AE0` / `00A1D400` |
| 1035 | 玩家旗標 | `u8 idx, u8 flag` | `sub_A1AE70` |

> 註：表中「欄位數」是自動抽取的 writer 呼叫次數；
> 實際位元組數需按型別累加（u8=1, u16=2, u32/f32=4, bytes=變長）。

#### 聊天（66xx）

| ID | 用途 |
|---|---|
| 6600–6615 | 大廳 / 房間聊天（頻道 × 訊息類型） |
| 6617–6623 | 私訊 / 密語 |
| 6625–6633 | 系統訊息 / 廣播 |
| 6640 | 聊天選項 / 設定 |
| 6660–6662 | 表情 / 快捷訊息 |

#### 好友 / 隊伍（67xx）

| ID | 用途 |
|---|---|
| 6702 | 好友清單請求 |
| 6703 | 好友邀請 |
| 6704 | 好友接受 / 拒絕 |
| 6705 | 好友刪除 |
| 6708 | 好友上線通知 |
| 6766 / 6774 / 6778 / 6780 | 隊伍建立 / 邀請 / 離開 / 踢人 |

#### 商店（60xx）

| ID | 用途 | 證據 |
|---|---|---|
| 6038 | 商店清單請求（27 個呼叫點） | `45A560` / `469980` |
| 6061 | 商品詳情 | `457080`（RandomCardShop） |
| 6069 | 購買 / 裝備（30 個呼叫點） | `sub_6CA430`（`ItemShop` case 1） |
| 6101 | 庫存查詢 | `457080` |
| 6151 | 角色穿戴 | `457080` |

**`sub_6CA430`（0x006CA430）的購買流程**（已人工確認）：

```c
// ItemShop case 1 → sub_6CA430（14 個 case 之一）
// type 分支：0/1/2/3/7/8/9/-1
// 送 6069，訊息框顯示 T_MSG_WEBITEM_001 / ITEM_046 / ITEM_006 / ITEM_002
```

---

### 2.9 內嵌封包（v12 == 7 的特殊轉發）

`sub_A28000` 的 case 7 會把「u16 封包碼 + payload」**原樣轉發**，
不經過 `sub_C6EF10` 驗證。這條路徑用於：
- 轉送其他玩家送來的封包（P2P → TCP 橋接）
- replay / 觀戰模式

**⇒ 伺服器若要走 relay 模式（中央伺服器代轉），就必須實作這條路徑的封包格式。**

---

### 2.10 封包大小的硬限制

| 限制 | 值 | 來源 |
|---|---|---|
| 遊戲層封包總長 | ≤ `0x4000` (16384) | `sub_C6EF10` 的 `a3 > 0x4000` 檢查 |
| 遊戲層封包最小 | ≥ `5` | 同上 |
| Composer 緩衝區 | `0x4000` bytes | `memset(this+1, 0, 0x4000)` |
| Composer 物件大小 | `0x4010` bytes（含 vftable） | 堆疊宣告 `unsigned __int16 v[8198]` |
| TCP 環形緩衝區 | `0x8000` (32768) | `memset(this+30, 0, 0x8000)` |
| TCP 線路總長 | 由 8-byte 標頭的 16-bit len 決定（≤ 65535），但受環形緩衝區限制 |
| 送包堆疊緩衝 | ≤ `0x800` 用堆疊，超過則 `new[]` | `sub_C72AF0` 的 `v6 > 0x800` |

**⇒ 伺服器實作時：**
- 單一封包 payload 上限 **16379** bytes（16384 - 5）
- 建議 TCP 讀取緩衝 ≥ 32KB
- 送包時若 `len + 8 > 0x800` 客戶端會配堆積記憶體，功能正常
