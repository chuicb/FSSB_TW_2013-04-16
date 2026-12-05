# 第 17 章：封包層完整語意（權威版）

> 本章的最終目的：作為 TypeScript + Bun + SQLite 重寫的**唯一封包規格來源**。
>
> 寫作原則：**每一個數字都要能追溯到一支可執行的腳本**。凡是只有推論
> 而沒有機器碼證據的，一律標 `B`（靜態推導）或 `C`（推測），不寫成事實。
>
> 本章同時記錄**這一輪推翻的八項既有結論**。前面 16 章有若干地方是錯的，
> 錯誤清單見 §17.9。

---

## 17.0 這一輪為什麼要重做

前 16 章是在「一個假設」上累積的：假設 `analysis/packet_db.json` 的
594 筆 id 就是客戶端的封包全集，而 `ids.py` 的 S→C 175 / C→S 419 是
它的分類。這個假設**從來沒有被驗證過**。

一驗證就發現三組 id 幾乎互斥：

| 集合 | 來源 | 數量 | 與 dispatcher 可達集的重疊 |
|---|---|---|---|
| composer 建構子 id | `CPacketComposer::possible_ctor_or_dtor_0(v, N)` | 102 | — |
| `sub_C6E600` 第一參數 | 946 個呼叫點 | 410 | 極少 |
| dispatcher 路由 id | `sub_5EB290` + 介面層 | 232 | — |

`packet_db.json` 的 594 筆裡有 590 筆無法從任何已解 dispatcher 到達。
這不是漏解，是**兩份清單根本不是同一個 id 空間**。原因見 §17.2。

---

## 17.1 傳輸層：完整鏈條（A 級，機器碼 + 反編譯對照）

### 17.1.1 連線起點

`CTCPClient::sub_C72710`（`0xC72710`）是連線主迴圈：

```c
int __thiscall sub_C72710(int this, char *cp, u_short a3)
{
  ...
  sub_C79200(*(SOCKET **)(this + 8), cp, a3);   // connect()
  *(_DWORD *)(this + 4) = 1;
  sub_C72AF0(this, 10, 0, nullptr, nullptr);    // ★ 客戶端送 #10
  while ( *(_DWORD *)(this + 4) != 0 )
  {
    if ( sub_C71FA0(this) != 0 && sub_C72330(this, &v10, &v8, v9) != 0 )
    {
      if ( CTCPClient::ProcessCoderPacket(this, v10, v8, (int)v9) != 0 )
        return *(_DWORD *)(this + 4);
      ...
    }
  }
}
```

**要點**：`#10` 是客戶端**主動送出**的，`len=0`、`payload=NULL`。
伺服器不需要、也不應該主動送 `#10`。

> 這修正了一個常見誤解：不是「等客戶端送 #10 才回 #11」的對稱握手，
> 而是客戶端連上就先送。

### 17.1.2 收包與解密

```c
sub_C71FA0(this)   // select() + recv() → 環形緩衝 0x8000 bytes (this+30)
sub_C72330(this, &num, &len, buf)
{
  v11 = sub_C78660(this + 32860, this + 30, *(WORD*)(this+32798), *(WORD*)(this+32800));
  if (v11 >= 0) {
    *a3 = v11;                                    // 總 frame 長度
    memcpy(a4, this + ring_off + 38, *a3 - 8);    // ★ 扣掉 8-byte 外層標頭
    if (*(WORD*)(this+32800) >= 8) {
      sub_C78740(this + 32860, ...);              // DecodePacket → *a2 = usPacketNum
      *a3 -= 8;
    }
  }
}
```

- `sub_C78660` = **量長度**（用 C→S 的 B7/B4 佈局 + `k_dec['w2']` mask）
- `sub_C78740` = **DecodePacket**，輸出 `usPacketNum`（= 外層 channel）
- `sub_C78BA0` = **EncodePacket**（S→C）

### 17.1.3 握手封包 #11 的唯一處理點

```c
int __thiscall CTCPClient::ProcessCoderPacket(int this, __int16 usPacketNum,
                                              unsigned __int16 usPacketLen, int a4)
{
  if ( usPacketLen < 16u || usPacketNum != 11 )   // ★ 只認 #11
    return 0;
  v9 = *(_DWORD *)(a4 + 3);                       // skey 在 payload+3
  v6 = *(_DWORD *)(a4 + 7);                       // ckey 在 payload+7
  sub_5C8D60(&v8, &v7);                           // 常數對
  v9 ^= v8;
  CTCPPacketCoder::InitializeInstance(this + 32860, v9, v7 ^ v6);
  streambuf::unbuffered((streambuf *)(this + 32860), 1);   // ★ 切到 framed
  sub_C72AF0(this, 12, 0, nullptr, nullptr);      // ★ 送 #12，空 payload
  SetOwningNode((SchedulingRing *)(this + 32860), (SchedulingNode *)1);
  return 1;
}
```

**三個硬事實**：

1. `usPacketLen < 16` 直接拒絕 → **#11 的 payload 至少 16 bytes**
2. skey 在 payload **+3**、ckey 在 payload **+7**（不是 +4/+8）
3. 收到後送出的 `#12` 是**空 payload**（`len=0`）

常數對由 `sub_5C8D60(&v8, &v7)` 提供，反編譯註解記錄為
`0x4538A4F9` / `0x177F4ED2`（見 `analysis/01_transport.md` §1）。

伺服器**送** #11 時用 `skey ^ 0x4538A4F9`、`ckey ^ 0x177F4ED2` 寫在
payload+3 / +7，總長 **16 bytes**（`server/fssb/transport.py` 已依此實作，
`ts/src/connection.ts` 已對拍）。

### 17.1.4 兩支送包 API 與它們的常見誤解

```c
int __cdecl sub_C6E600(__int16 a1, unsigned __int16 a2, void *a3)
  → sub_C72AF0(client, Src=a1, len=a2, data=a3)
  → frame[4..5] = a1     ← ★ 這是 packet id
     frame[6..7] = a2     ← 這就是 payload 的 byte 數
     frame[8..]  = a3     ← 呼叫者自己組好的「5-byte 遊戲標頭 + payload」

int __cdecl sub_C6E650(__int16 a1, __int16 a2, int a3, int a4)
  → sub_C72940(client, Src=a1, a3=a2, a4=a3, a5=a4)
  → 固定 18-byte coder frame：
       [4..5] = a1      ← 在全部 944 個呼叫點都是 32118
       [6..7] = 10      ← ★ 硬編碼的長度，不是 id
       [8..9] = a2      ← 一個 16-bit 欄位值
       [10..13] = a3
       [14..17] = a4
```

**A 級證據**（`analysis/verify_send_api.py`）：直接跑 `sub_C72940`
`(32118, 5318, 0xAABBCCDD, 0x11223344)` → 得到 18 bytes，內容為
`0000 2001 7D76 0000 14C6 0000 ddccbbaa 44332211`（含前後 pad），
`a2=5318` 落在 `[8..9]`、`a1=32118` 落在 `[4..5]`。

#### 兩個必須記住的結論

**(a) `sub_C6E650` 不能表達 packet id。** 它從不組 5-byte 遊戲標頭，
所以這 944 個呼叫點**沒有一個**能拿來推 packet id。而且全部被
`if (v2 != 0)`（編譯器證明 `v2 == 0`）包住，是**死碼**。

**(b) `sub_C6E600` 的第一參數是 packet id。** 946 個呼叫點、410 個
不同值，全部落在真實 id 區段；最常見的是 6069 / 6038 / 6330 / 6343。

> ⚠ 唯一的例外：`sub_44AD60` 呼叫 `sub_C6E600(5318, 0, buf)`，
> `len=0` 且後面接一個恆假分支。`5318` 看起來像 id，但什麼都送不出去。
> `build_packet_db.py` 把它標為 `dead`。

---

## 17.2 ★ 為什麼三組 id 互斥：介面層有兩個不同簽名的虛擬方法

這是本章最重要的結構發現，也是前 16 章所有混淆的根源。

`CInterfaceLayer` 的每個子類都有**兩個**形狀相似但**簽名不同**的
虛擬方法：

```c
// 第一個：a2 是 unsigned __int16
void __thiscall CInterfaceLayer_Room::sub_80D250(int this, unsigned __int16 a2, int *a3, unsigned __int16 a4)
void __thiscall CInterfaceLayer_Lobby::sub_6F4690(int this, unsigned __int16 a2, int *a3, unsigned __int16 a4)

// 第二個：a2 是 int
void __thiscall CInterfaceLayer_Room::sub_82DBC0(_DWORD **this, int a2, char *a3, unsigned __int16 a4)
void __thiscall CInterfaceLayer_Lobby::sub_6F1310(char *this, int a2, char *a3, unsigned __int16 a4)
```

兩者是**不同的 vtable slot**，互不引用（`sub_6F1310` 的函式體裡
`sub_6F4690` 一次都沒出現，反之亦然）。

它們接收**不同的 id 空間**：

| 方法 | `a2` 型別 | switch-case | `a2 == N` | 合計 | id 區間 |
|---|---|---|---|---|---|
| `Lobby::sub_6F4690` | `u16` | 84 | 12 | **96** | 1004 … 10030 |
| `Room::sub_80D250` | `u16` | 107 | 0 | **107** | 3002 … 32117 |
| `Lobby::sub_6F1310` | `int` | 39 | 2 | 41 | 0 … 10032 |
| `Room::sub_82DBC0` | `int` | 29 | 2 | 31 | 0 … 900 |

（推導腳本：`analysis/extract_cases.py`；`u16` 組的 96 與 107 已由
`analysis/verify_table_sizes.py` 守護。）

**這就是為什麼 `packet_db.json` 的 176 個 receiver id 和 `lobby_ids`
的 96 個幾乎不重疊**：前者從**所有** `case` 抽取（混了 `int` 和
`u16` 兩個 slot），後者只從 `sub_6F4690` 抽。兩份清單都是真的，
但它們描述的是不同的派發入口。

### 為什麼 96 是「84 + 12」而不是 84

`sub_6F4690` 混用兩種派發形狀：

```c
switch ( a2 ) { case 0x1452u: ... case 0x14C5u: ... }   // 84 個
if ( a2 == 6301 ) { ... }                               // binary search
if ( a2 == 5504 ) { ... }                               // 12 個這種
```

只數 `case` 會得到 84，只數 `a2 ==` 會得到 12。**可達 id 是兩者的聯集
= 96**。`Room::sub_80D250` 則全部用 `case`（107 個），沒有 binary-search
比較，所以它的 107 就是 107。

`analysis/extract_cases.py --check` 對這兩個函式同時驗證
`cases`、`a2==N`、`union` 三個數字，任何一個形狀改變都會被抓到。

### 對伺服器的意義

伺服器**送出的**封包只需要一個 id：`sub_C6E600` 的第一參數。
伺服器**若要模擬客戶端行為**（測試用），才需要知道客戶端收哪個 slot。

---

## 17.3 ★ `case 0x…` vs `case 123`：一個漏了三輪的抽取錯誤

Hex-Rays 對 `switch` 的 case 標籤有**兩種寫法**：

```c
switch (a2) {
  case 0x14C5u:      // ← hex，5317
  case 5504:         // ← decimal
```

舊的抽取正則只匹配 `case (\d+):`，**hex 形式全部漏掉**。實測：

```
case labels written in hex  : 5185
case labels written decimal : 14001
```

**5185 個 case 標籤（佔 27%）從來沒被抽取過。**

最大的幾張表（`analysis/extract_cases.py` 輸出）：

| 函式 | case 數 | id 範圍 |
|---|---|---|
| `sub_771450` | **282** | 6172 … 6742 |
| `sub_41CB00` | 247 | 0 … 246 |
| `sub_A60CD0` | **214** | 5002 … 32114 |
| `sub_A64710` | 204 | 1 … 204 |
| `sub_A65600` | 203 | 1 … 203 |

`sub_771450` 的 282 個 case 全部是 hex 形式，**在舊抽取裡完全不存在**。
這是一個 6172–6742 的連續派發表，規模比任何已知介面層都大。

> **狀態：未分類（B 級以下）。** 只知道它有 282 個 case 和 id 範圍，
> 不知道是哪一層的哪個方法。**不要**把它當成已知表使用。

---

## 17.4 派發鏈的完整形狀

每一層的 `OnReceivePacket` 形狀都是**兩段式**：

```c
void CInterfaceLayer_X::sub_XXXXXXXX(int this, __int16 id, void *buf, __int16 len)
{
  sub_5EB290(this, id, buf, len);      // ① 先轉發給 base 層（19 case）
  switch (id) {                        // ② 再處理自己這段
    case ...: this->handler(...); break;
  }
  // 或是 binary search：if (id > N) ... else if (id == M) ...
}
```

`sub_5EB290` 是 base 層的 22-case 派發器（帳本 §23 的
「19 個讀 payload 的 case + 3 個轉發」）。

**驗證**：`sub_80D250`、`sub_6F4690`、`sub_82DBC0`、`sub_6F1310`
四個函式的函式體裡都有 `sub_5EB290(this, a2, a3, a4);` 這一行。

> ⚠ 這意味著：**base 層的 22 個 case 會從每一個介面層被呼叫**。
> 伺服器若要完整重現派發，base 層的行為必須先實作。

---

## 17.5 三層 id 空間的正式定義

| 名稱 | 定義 | 數量 | 用途 |
|---|---|---|---|
| **外層 channel** | coder frame `[4..5]` | 見下 | 只有 10/11/12 有特殊意義 |
| **內層 packet id** | 5-byte 遊戲標頭 `[1..2]` | 410（`sub_C6E600`） | 真正的封包類型 |
| **介面路由 id** | 各 `OnReceivePacket` 的 `a2` | 96 / 107 / 41 / 31 | 客戶端內部派發 |

### 外層 channel

`sub_C72AF0(this, a1, ...)` 的 `a1`。已觀察到的值：

- `10` = `TCP_CONNECT`（客戶端連上就送）
- `11` = `KEY_EXCHANGE`（伺服器送，客戶端回 `#12`）
- `12` = `KEY_CONFIRM`
- `32118` = `0x7D76` = 遊戲資料通道（`sub_C6E650` 全部 944 處都用它，
  但那是死碼；`sub_C6E600` 的 946 處用的是 packet id 本身）

> ⚠ **未解**：`sub_C6E600` 直接把 packet id 當外層 channel 用，
> 而伺服器解出來的 `usPacketNum` 就是它。但 `ProcessCoderPacket` 只認
> `11`。**其餘 id 在客戶端是怎麼被派發到介面層的，這條鏈還沒接上。**
> （`ProcessCoderPacket` 對非 11 回傳 0，主迴圈看到非 0 就 `return`，
> 邏輯上會斷線——但實際上不會，所以中間必有另一條路徑。）
> **這是本章最大的未解問題，列為 §17.8 第 1 項。**

---

## 17.6 已驗證的生成器與守護腳本

| 腳本 | 守護什麼 | 狀態 |
|---|---|---|
| `analysis/verify_init_constants.py` | `InitializeInstance` 的 59 個常量 vs Python 模型 | **ALL PASS**（本輪新增） |
| `analysis/verify_send_api.py` | `sub_C72940` 的 18-byte 佈局 + 944/946 呼叫點普查 | **ALL PASS**（本輪新增） |
| `analysis/extract_cases.py` | hex/decimal case 標籤都抽；96=84+12 與 107 可複現 | **--check ALL PASS**（本輪新增） |
| `analysis/coverage_audit.py` | 每個 id 的證據等級盤點 | **可執行**（本輪新增） |
| `analysis/verify_table_sizes.py` | 96 / 107 | ALL PASS |
| `analysis/verify_coder.py` | coder 兩方向 | ALL PASS |
| `analysis/verify_3002_len.py` | 16-byte channel | ALL PASS |
| `analysis/verify_ts_ids.py` | TS id 表 vs Python | ALL PASS |

`server/run_tests.sh` 目前 **28 節**，全數通過
（其中 §26–§28 是本輪新增的三支）。

---

## 17.7 對 TypeScript + Bun + SQLite 重寫的直接含義

1. **只需要一份 id 表**：`sub_C6E600` 的 410 個值。`ids.py` 的
   S→C 175 / C→S 419 是**舊的、未經驗證的分類**，不要直接用。
2. **封包格式以 composer 為準**（102 個建構子 id，`schemas.OUTGOING`
   149 筆），因為那是唯一有型別欄位表的來源。
3. **接收側**：伺服器解出內層 id 後，用 `lobby_ids` (96) /
   `room_ids` (107) 決定行為——這是客戶端會**接受**的 id 集合。
4. **SQLite 的角色**：玩家帳號、角色、公會、房間狀態。封包層本身
   不需要資料庫，但 `3005` 登入驗證需要。
5. **Bun 的 `socket` / `node:net`**：`server/fssb/transport.py` 的
   `StrictFramer` 邏輯可直接對應，已移植到 `ts/src/connection.ts`。

---

## 17.8 仍未解的問題（誠實清單）

1. ★ **`usPacketNum != 11` 的封包如何到達介面層**。這是最大的缺口。
   `ProcessCoderPacket` 只處理 11 並對其他回傳 0，但客戶端實際能收
   遊戲封包。中間那條路徑尚未找到。（§17.5）
2. **`sub_771450` 的 282 個 case 屬於哪一層**（§17.3）。
3. **`sub_A60CD0` 的 214 個 case**（5002–32114）同樣未分類。
4. **`sub_C6E600` 410 個 id 中，哪些真的會被送出**。有 946 個呼叫點，
   但不知道執行期實際觸發哪些。
5. **`ids.S2C` (175) 的來源不明**。`server/tools/gen_ids.py` 已不存在，
   `ids.py` 是孤兒產物。在釐清前不應作為規格。

---

## 17.9 這一輪推翻或修正的既有結論

> 前 16 章的文件**沒有**隨之更新。閱讀舊章節時請對照此表。

| # | 舊結論 | 修正後 | 影響 |
|---|---|---|---|
| 1 | `packet_db.json` 594 筆 = 封包全集 | 595 筆中 591 筆不可達任何 dispatcher；三組 id 互斥 | 覆蓋率統計全部失效 |
| 2 | `sub_C6E650` 第一參數是 packet id | 第一參數恆為 32118（channel），**第二參數**才是欄位值；且全是死碼 | `build_packet_db.py` 已修 |
| 3 | `sub_C6E600` 第一參數是 channel | **就是 packet id**（946 點 / 410 值） | 送包路徑理解顛倒 |
| 4 | 派發 id 抽取只看 `case (\d+)` | 漏掉 5185 個 hex 形式 case | 三輪未發現 |
| 5 | `lobby_ids` 96 個 = `sub_6F4690` 的表 | 84 switch-case + 12 `a2 == N` = 96 | 推導方式首度明確 |
| 6 | 每個介面層一個 `OnReceivePacket` | 每個介面層**兩個**，`a2` 分別是 `int` / `u16`，id 空間不同 | 解釋了交集為 4 |
| 7 | `+0x88` / `+0x94` 在 `init_instance` 是常量 | 是每封包計數器，寫入後立刻歸零 | `verify_init_constants.py` 用表比對而非執行後狀態 |
| 8 | 3002 channel 在 view 2/10 送 12 bytes | handler 不檢查長度；短送會**靜默歸零**。一律送 16 | 帳本已修 |

---

## 17.10 檔案

| 檔案 | 內容 |
|---|---|
| `analysis/17_packet_semantics.md` | 本章 |
| `analysis/packet_db.json` | **已修正**（595 筆） |
| `analysis/packet_coverage.json` | 逐 id 證據盤點 |
| `analysis/verify_init_constants.py` | 59 個 coder 常量對拍 |
| `analysis/verify_send_api.py` | 送包 API 佈局對拍 |
| `analysis/extract_cases.py` | hex+decimal case 抽取 |
| `analysis/coverage_audit.py` | 證據等級盤點 |
| `analysis/packet_coverage.json` | 盤點結果（594→595 筆逐 id） |
| `analysis/case_labels.json` | 1241 個函式的 case 表 |
| `analysis/packet_db.json` | **已修正**：595 筆，C→S 用 composer/blob，S→C 用 receiver |
| `analysis/packet_db_before_fix.json` | 修正前快照，供對照 |
| `analysis/dead_fixed_sends.json` | `sub_C6E650` 死碼記錄 |
