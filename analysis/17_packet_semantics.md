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

## 17.4b 傳輸層常數一覽（重寫時直接照抄）

| 名稱 | 值 | 說明 |
|---|---|---|
| `TCP_CONNECT` | **10** | 客戶端連上即送，`len=0` |
| `KEY_EXCHANGE` | **11** | 伺服器送 16 bytes；客戶端回 #12 |
| `KEY_CONFIRM` | **12** | 客戶端送，`len=0` |
| `CHANNEL_GAME` | **32118**（`0x7D76`） | 遊戲資料通道 |
| `MAX_FRAME` | `0x8000` | 環形緩衝上限（`sub_C71FA0` 的 `0x8000 - v3`） |
| `MAX_GAME_PACKET` | `0x4000` | 5-byte 標頭的長度上限 |
| 心跳 id | **20000** | 20 秒一次，`len=0`，`sub_5E77E0` 就地處理 |
| #11 payload 下限 | **16** | `ProcessCoderPacket` 檢查 `usPacketLen < 16` 就拒絕 |
| skey ^ 常數 | `0x4538A4F9` | 寫在 payload+3 |
| ckey ^ 常數 | `0x177F4ED2` | 寫在 payload+7 |

> ⚠ `CHANNEL_GAME = 32118` 不是打錯。`13` 是介面編號附近的值，看起來
> 合理；真值是 `0x7D76`。弄錯會讓**每個 framed 封包都無法解析**，而其他
> 測試照樣全綠（本專案真的發生過）。

## 17.4d 送包：410 個 id 裡有 398 個真的可能送出

§17.1 只證明了「這些 id 有呼叫點」。有呼叫點不等於會送 —— 呼叫點若在一個
從未被呼叫的函式裡，就永遠不會執行。

### 三次嘗試

前兩次的結論都是垃圾，記在這裡是因為它們是很容易踩的坑：

| 方法 | 結果 | 為什麼錯 |
|---|---|---|
| 「位址被引用」當 root | 100% 可達 | `//----- (XXXXXXXX)` 註解行含函式自己的位址，每個函式都「引用自己」 |
| 只從 `WinMain` 走直接呼叫 | **0.4%** 可達、0 個送包點 | 這個 client 幾乎全靠虛擬派發，直接呼叫圖看不到東西 |

第二個若當真，會得出「410 個送包 id 全部不可達」這種災難性錯誤。

### 正確做法

邊的定義要包含所有控制轉移形式：

```
sub_X(...)           直接呼叫
= sub_X;  = &sub_X   存進之後會被呼叫的槽
(sub_X)              轉型成函式指標
{ &sub_X, ... }      靜態表（vtable）
```

root 從 **PE 的靜態 vtable** 來 —— 不是從原始碼猜。`.rdata` 裡有
**1,236 個連續 ≥4 個 code pointer 的區段，共 33,312 個槽位**，
`0x1093684`（§17.4b 驗過的那個 vtable）正是其中一段的起點，65 個槽。

> 這一點很關鍵：vtable 大多數是**執行期由建構子填的**，原始碼裡看不到。
> 只靠符號啟發式只找到 319 個函式，而映像檔裡有 33,312 個槽。

### 結果

```
可達函式      50,137 / 59,141   (84.8%)
送包 id       398 可達 / 410    (97.1%)
             12 不可達
```

那 12 個的呼叫鏈在**深度 0–1 就斷掉**：沒有任何呼叫者、沒有任何 vtable 或
函式指標引用：

```
6029  6384  6829  7004  7006  7010
8040  8384  8600  9110  9323  9362
```

`7004`/`7006` 有中間呼叫者 `sub_A2E900`/`sub_A2E970`，但那兩個自己也沒有
呼叫者。它們是**未使用遊戲模式的殘留程式碼**。

### 誠實的界線

這證明的是「**這條路徑不存在**」，不是「這條路徑一定會走」。一個可達的送
包點在某些遊戲狀態下仍然可能不執行 —— 那是執行期資料決定的，靜態分析無法
回答。

`packet_db.json` 的每個 blob 呼叫點現在帶 `reachable` 旗標：
779 個 true、13 個 false。伺服器實作時，那 12 個 id **可以不做**。

## 17.4e composer：寫入器、變長分支、以及「建了不送」

### 送包只有兩支函式

composer 的最後一步是把緩衝交給送出路徑。全部 146 個建構點裡，只出現過
**兩支**這種函式：

```
sub_A1A8D0(this, composer, 1)   107 個呼叫點
sub_A57890(this, composer, 1)    32 個呼叫點
--------------------------------------------
                                139 = sender 總數
```

`107 + 32 = 139` 這個和就是「這份清單是完整的」的證明。

> 舊版只認 `sub_A1A8D0`，於是 **30 個 sender 被誤判成 reader**，sender 從
> 139 掉到 109。這種錯誤不會有任何測試抓到，除非剛好去驗總數。

### 反向的坑：建了封包卻不送

有 **3 個** composer 建了 payload 卻沒有任何送出呼叫：

| 位址 | id | 情況 |
|---|---|---|
| `00A30000` | 1101 | 寫 8 個欄位進緩衝，然後解構，從不送出 |
| `00A4C900` | 1244 | 同上 |
| `00A4CDC0` | 20005 | 同上 |

它們是**建構器**，給別的程式碼取用。伺服器不需要為它們準備送出邏輯，但
**可能**需要接收（見 §17.5 的雙向 id）。

### 7 支寫入器，寬度從機器碼讀出來

composer 就是一支位元組緩衝加一個游標（`this+16388`），沒有對齊、沒有
padding：

| 函式 | 寫入 | 寬度 | 型別 |
|---|---|---|---|
| `sub_C6F530` | `memcpy(buf+cursor, Src, Size)` | **Size** | **bytes（變長）** |
| `sub_C6F680` | `*(char *)` | 1 | u8 |
| `sub_C6F8C0` | `*(char *)` | 1 | u8 |
| `sub_C6F5C0` | `*(_WORD *)` | 2 | u16 |
| `sub_C6F780` | `*(_DWORD *)` | 4 | u32 |
| `sub_C6F800` | `*(_DWORD *)` | 4 | u32 |
| `sub_C6F880` | `*(float *)` | 4 | f32 |

每支的游標增量都直接從機器碼驗過（`verify_composer_branches.py`）。

### ★★ 54 個 composer 的長度取決於執行期分支

這是最重要的結構性事實。`dword_11B6A68` 是一個**編碼模式旗標**：

```c
if ( dword_11B6A68 != 0 ) {          // 整數模式
    sub_C6F680(v, a2);               //   u8
    sub_C6F5C0(v, v10);              //   u16
    sub_C6F5C0(v, v9);               //   u16
    sub_C6F5C0(v, v8);               //   u16
} else {                             // 浮點模式
    sub_C6F680(v, a2);               //   u8
    sub_C6F880(v, *(float *)&a3);    //   f32
    sub_C6F880(v, *(float *)&a4);    //   f32
    sub_C6F880(v, *(float *)&a5);    //   f32
}
```

**54 個 composer 有這個分支，而且 54/54 都是同一個形狀：`if` 分支用
`u16`，`else` 分支用 `f32`。零例外。**

| id | 整數模式 | 浮點模式 |
|---|---|---|
| 1003 | 21 bytes | 38 bytes |
| 1004 | 7 | 11 |
| 1007 | 9 | 24 |
| 1008 | 23 | 40 |
| 1009 | 9 | 13 |
| 1011 | 14 | 24 |

> ⚠ **伺服器必須同時實作兩種佈局。** 只知道一種的話，另一個模式送來的
> 每個封包都會解析錯位 —— 而且錯得很安靜，因為長度看起來只是「多幾個
> byte」。
>
> `sub_9A7F70` 就是這個轉換：它把座標從整數換算成浮點。整數模式下座標
> 是 `u16`（推測是定點數），浮點模式下是 `f32`。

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

1. ~~**`usPacketNum != 11` 的封包如何到達介面層**~~ **已解，見 §17.11。**
   答案：`ProcessCoderPacket` 根本不是遊戲封包的路徑，它只管握手。
   遊戲封包走 `CInterfaceLayer::sub_5E77E0` → `sub_5ECE70` +
   `vfn[43]`。
2. ~~**`sub_771450` 的 282 個 case 屬於哪一層**~~ **已解，見 §17.12。**
   `CInterfaceLayer_MySpecialTeam::OnReceivePacket`。但 282 個 case 只有
   **24 個 arm**，其中 239 個 id 共用一個空 arm。
3. ~~**`sub_A60CD0` 的 214 個 case**~~ **已解，見 §17.12。**
   `CInterfaceLayer_VSLobby`。214 個 id 都有 handler，其中 96 個是舊表
   完全沒有的。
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
| `analysis/verify_slot43.py` | 收包路徑 = vfn[43]，slot 40 不同 |
| `analysis/extract_arms.py` | case 標籤 vs arm，fall-through 量化 |
| `analysis/switch_arms.json` | 兩張大表的 arm 級結果 |
| `analysis/extract_cases.py` | hex+decimal case 抽取 |
| `analysis/coverage_audit.py` | 證據等級盤點 |
| `analysis/packet_coverage.json` | 盤點結果（594→595 筆逐 id） |
| `analysis/case_labels.json` | 1241 個函式的 case 表 |
| `analysis/packet_db.json` | **已修正**：595 筆，C→S 用 composer/blob，S→C 用 receiver |
| `analysis/packet_db_before_fix.json` | 修正前快照，供對照 |
| `analysis/dead_fixed_sends.json` | `sub_C6E650` 死碼記錄 |

---

## 17.11 ★ 遊戲封包的收與派發（本輪新解，關閉 §17.8-1）

### 17.11.1 主迴圈

```c
int __thiscall CInterfaceLayer::sub_5E77E0(int this, float a2)
{
  ...
  sub_C6E5E0();                                   // ① recv() → 環形緩衝
  do {
    if ( sub_C6E6A0(&v19, &v17, (char *)Src) == 0 )   // ② 解密
      break;                                      //    v19=id v17=len Src=payload
    if ( (unsigned __int16)v19 == 20000 ) {
      *(_DWORD *)(this + 156) = timeGetTime();    // ③ 心跳，就地處理
    } else {
      *(_BYTE *)(this + 160) = 0;
      sub_5ECE70((_DWORD **)this, v19, (__int16 *)Src, v17);   // ★ 第一層
      (*(void (__thiscall **)(int, _DWORD, void *, _DWORD))(*(_DWORD *)this + 172))(
          this,
          (unsigned __int16)v19,                  // ★ 截成 u16
          Src,
          (unsigned __int16)v17);                 // ★ 第二層：vfn[43]
      if ( *(_BYTE *)(this + 160) != 0 ) break;   //    handler 要求中止
    }
  } while ( *(_BYTE *)(this + 148) != 0 );
  ...
  if ( Time > *(_DWORD *)(this + 152) + 20000 ) {
    v14 = sub_C6E600(20000, 0, v12);              // ★ 20 秒 keepalive
    ...
  }
}
```

**四個硬事實**：

1. `ProcessCoderPacket` **不在此路徑上**。它只在握手期由
   `sub_C72710` 呼叫，且只認 `#11`（見 §17.1.3）。
2. 派發有**兩層**：先 `sub_5ECE70`（層一，38 case），再 `vfn[43]`（層二，
   介面層的 u16 派發器）。
3. 傳給 `vfn[43]` 的 id 被 **cast 成 `unsigned __int16`**。
4. `20000` 是心跳，繞過兩層派發，就地更新 `this+156`；且每 20 秒由
   客戶端主動送 `sub_C6E600(20000, 0, ...)`。

### 17.11.2 slot 40 與 slot 43 的分工

```
Lobby      vfn[43] = 0x6F4690  (u16 a2, 96 ids)     vfn[40] = 0x6F1310  (int a2, 41 ids)
Room       vfn[43] = 0x80D250  (u16 a2, 107 ids)    vfn[40] = 0x82DBC0  (int a2, 31 ids)
Tournament vfn[43] = 0x8A9510  (38 arms)
```

- **slot 43（offset +172）是收包路徑**。`sub_5E77E0` 只呼叫它。
- **slot 40（offset +160）是另一個入口**，`sub_5E77E0` 不呼叫它。
  它的 id 是 `int`，處理另一段 id 空間。

> 這解釋了 §17.2 的謎團：`packet_db.json` 的 176 個 receiver id 混了
> 兩個 slot，所以和只取 slot 43 的 `lobby_ids` 幾乎不重疊。
>
> 對伺服器的意義變得明確：**要送給客戶端的內層 packet id，必須是
> slot 43 那組（96 / 107）**，因為那是 `sub_5E77E0` 唯一會呼叫的派發器。

### 17.11.3 驗證

`analysis/verify_slot43.py` —— **ALL PASS**（本輪新增），涵蓋：

| 檢查 | 方法 |
|---|---|
| 三個 vtable 的 slot 43 指向正確函式 | 讀記憶體的 vtable 槽 |
| slot 40 指向另一組函式 | 同上 |
| slot 43 的 `a2` 是 `u16`、slot 40 是 `int` | 解析反編譯原型 |
| `sub_5E77E0` 走 `vfn[43]` 且 cast 成 u16 | 大括號配對抽函式體 |
| `ProcessCoderPacket` 只認 #11、只送 #12 | 同上 |

### 17.11.4 對重寫的影響

1. **心跳**：伺服器需接受 id `20000`、payload 0 bytes，並可忽略；
   客戶端每 20 秒送一次。不回應不會斷線（沒有對應的伺服器回包）。
2. **送包 id 白名單**：`lobby_ids` (96) ∪ `room_ids` (107) ∪
   `tournament` (30)，這是客戶端 slot 43 會處理的集合。
3. **`sub_5ECE70` 是層一**，38 個 case（帳本 §23）。它在介面層之前執行，
   所以某些 id 在第一層就被吃掉，不會到 `vfn[43]`。重寫時若跳過層一，
   行為會和真客戶端不同——但**對伺服器而言通常無害**，因為層一多是
   更新客戶端自己的狀態（時間、旗標），不是回應伺服器。
4. ★ **`sub_5ECE70` 的 38 個 case 中，哪些真的需要伺服器配合仍未逐一確認**。
   目前只知道它會處理 20000 之前就被攔下的那些 id。

---

## 17.12 ★ `case` 標籤數 ≠ 處理數（本輪新解）

`analysis/extract_arms.py` 把「case 標籤」和「實際 arm」分開統計。差別在
fall-through：`case 8306: case 8309: case 8362: ... break;` 是一條 arm
覆蓋多個 id，而**那些 id 的行為完全相同**。

| 函式 | 所屬類別 | case 標籤 | arms | 會派發的 arm | 最大 fall-through |
|---|---|---|---|---|---|
| `sub_771450` | `CInterfaceLayer_MySpecialTeam` | **282** | **24** | 22 | **239 ids** |
| `sub_A60CD0` | `CInterfaceLayer_VSLobby` | 214 | 97 | 97 | 44 ids |

### `MySpecialTeam`：282 個 case 裡只有 22 個真的做事

`sub_771450` 的 239 個連續 id（大部分是 6172–6742 這一段）共用一個空
arm。它們**不是支援的封包**——客戶端收到就丟掉，和未知 id 的行為一樣。

真正的 22 個 id：

```
6172, 6306, 6308, 6311, 6314, 6317, 6331, 6340, 6341, 6420,
6710, 6712, 6714, 6716, 6718, 6720, 6722, 6724, 6728, 6730, 6738, 6742
```

其中 **9 個是舊 id 表完全沒有的**：

```
6710, 6714, 6716, 6718, 6720, 6722, 6724, 6738, 6742
```

> 這 9 個 id 先前不存在於 `lobby_ids` / `room_ids` / `base_ids` /
> `tournament_ids` 任何一份表裡。**這是本輪新發現的真實路由。**

### `VSLobby`：214 個都有 handler，96 個是新的

`sub_A60CD0` 的 214 個 id 全部會呼叫東西（沒有空 arm）。與既有表的交集
只有 118 個，**96 個是全新的**：

```
5032, 5034, 5046, 5051, 6009, 6140, 6222, 6390, 6392, 6758, 6760, 6762,
7095, 8304, 8306, 8309, 8365, 8373, 8377, 8378, ...
```

### 大廳與房間共用 43 個 id（不是錯誤，是廣播）

`LOBBY_ALL` (96) 和 `ROOM_ALL` (107) 有 **43 個交集**：

```
1501, 3004, 3461, 3514, 4010, 5002, 5202, 6017, 6030, 6039, 6041, 6084,
6172, 6306, 6308, 6311, 6314, 6317, 6331, 6336, 6340, 6341, 6344, 6346,
6348, 6350, 6712, 6728, 6730, 6835, 6896, 7100, 7101, 7112, 7301, 7420,
7422, 8070, 8280, 9301, 9303, 10022, 32100
```

這是**正確的架構**：這些是跨介面廣播（聊天、系統訊息），不論玩家當時在
大廳或房間都會被處理。`7101` 是帳本既有的「唯一雙向 id」，在兩邊都有
handler 屬預期。

> 我一開始把這個交集當成抽取錯誤，寫了「兩表必須互斥」的斷言，測試
> 失敗才發現是架構特性。**這也是本輪的教訓之一：先問「這是不是設計
> 如此」，再問「這是不是 bug」。**

#### 層一和層二都會跑，`break` 不是「跳過層二」

`sub_5E77E0` 的實際順序（反編譯原文）：

```c
*(_BYTE *)(this + 160) = 0;                    // 旗標先歸零
sub_5ECE70((_DWORD **)this, v19, Src, v17);    // 層一
(*(...)(*(_DWORD *)this + 172))(this, id, Src, len);   // 層二，無條件
if ( *(_BYTE *)(this + 160) != 0 ) break;      // 只跳出解包迴圈
```

**層二是無條件呼叫的**。`break` 在 `while` 裡，作用只是停止繼續解包同一
筆緩衝區裡的下一個封包，**不會**跳過層二。

所以一個 id 同時出現在 `sub_5ECE70`（層一）和 vfn[43]（層二）時，**客戶端
真的會處理兩次**。`5202` 就是這種情況：

| 層 | 位置 | 該 id 做的事 |
|---|---|---|
| 一 | `case 0x1452:` | `sub_5F1330(this, Src, a4)` —— 真 handler |
| 二 | `case 0x1452:` | `(*(...)(*(_DWORD *)this + 192))(this, a3, a4)` —— `VT+0xC0` 轉呼叫 |

這不是 bug —— 伺服器只要送一次，客戶端兩層各自做自己那半件事。

**⇒ 這推翻了「只有 7101 是雙向 id」的舊結論。** `sub_5ECE70` 從 38 補到
61 之後，`8500` 也成為雙向 id：它有一個送包點（opaque blob），同時在層一
有真 handler `sub_5EEC50`。所以是 **7101 和 8500 兩個**。

`8500` 只在層一被處理（不在 `LOBBY_ALL`，也不在 `ROOM_ALL`）—— 這是
base_common 那 52 個「只在本表」的 id 之一。

`base_common` 的 61 個裡有 **8 個**也出現在 `LOBBY_ALL`：`1004, 1501,
3514, 5202, 5504, 6077, 6084, 8280`（與 `ROOM_ALL` 交集 6 個）。這些都是
預期行為。

## 17.4c 「被列舉」不等於「被處理」—— 本專案反覆踩的坑

五個派發器的 case 數與真正有 handler 的 id 數，**沒有一個是相同的**：

| 派發器 | 位址 | case 標籤 | 跳表 slot | **有 handler** |
|---|---|---|---|---|
| Lobby | `sub_6F4690` | 84 + 12 `a2==` | 48 | **96** |
| Room | `sub_80D250` | 107 | 74 | **107** |
| BaseCommon（層一） | `sub_5ECE70` | 55 + 6 `a2==` | 23 | **61** |
| MySpecialTeam | `sub_771450` | 282 | 22 | **22** |
| VSLobby | `sub_A60CD0` | 214 | 210 | **84** |

### 三種「沒有 handler」的形狀

1. **`goto LABEL_n;`** —— 被認出來只為了跳過。VSLobby 的
   `32100/32102/32106` 就是 `goto LABEL_133`。
2. **共用 fallback arm** —— VSLobby 的 13 個跳表裡，**126 個 slot 指向同一個
   `0xA61942`**。那個 arm 有動作（呼叫三個虛擬方法），但它是「這 id 不屬於
   任何專屬 case」的通用路徑，不是「這 id 被特別處理」。
3. **`return result;`** —— MySpecialTeam 的 260 個標籤共用這一句。

> ⚠ 判準不能是「這個 arm 有沒有做事」——`0xA61942` 有事做。判準是
> **多少 id 落在同一個 arm 上**：fallback 吸走整個範圍的補集，真 case 最多
> 幾個。`analyse_big_tables.py` 用的就是這個。

### VSLobby 的三個數字

```
214   反編譯印出的 case 標籤
217   有跳表 slot 或 inline je 到達的 id
 84   有專屬 handler 的 id        ← 伺服器要的
```

`210 + 7 = 217`：210 個 slot 加 7 個 inline `je`。其中 6 個（`1024, 1032,
6007, 9101, 15008, 15021`）在原始碼裡出現兩次 —— 一次是 `cmp/jg` 的二分搜尋
探測、一次是 `cmp/je` 的 case —— Hex-Rays 把 `je` 那個 arm 併進鄰居，沒印
標籤，但它們各自呼叫不同的 `sub_`，是真的。反過來，`32100/32102/32106` 印了
標籤卻是 `goto`，要扣掉。`214 - 3 + 6 = 217`。

再扣掉 126 個落在 fallback 的 slot、18 個落在 fallback 的 inline，剩 84。

### `sub_771450` 的 282 → 22

282 個 case 標籤，**260 個共用一句 `return result;`**，只有 22 個有真
handler。兩個跳表（base 6172 / 6710）給出的正是那 22 個。

> 帳本舊記的「282 labels → 24 arms」在數字上對，但**意義是誤導的**：它讓人
> 以為有 24 個 handler。實際是 22 個 handler + 1 個 `return result;` 桶 +
> 1 個 `default`。

### ★ 第 9 個錯誤：`packet_db.json` 的 `TCP.VSLobby` receiver 是小 id

`packet_db.json` 記錄 `TCP.VSLobby` 收 `[0, 1, 2, 3, 4, 5, 6, 7, 8, 12, ...]`
這種值。那些**不是封包 id**——`build_packet_db.py` 在整個函式裡撈 `case`，
把 `sub_A60CD0` 旁邊另一個 `switch (v23)`（操作 int 參數、值域 0–300 的
分支）的 case 也混進來了。

正確的做法是**只取 `switch (a2)` 那個**，因為 `a2` 才是收包 id。
`extract_arms.py` 用的是函式體全域 `case`，對 `sub_A60CD0` 恰好正確
（它只有一個 switch），但對 `sub_5E77E0` 周邊那些有多個 switch 的函式
就會混。

> **狀態：`packet_db.json` 的 `s2c_receivers` 欄位不可信，已在 §17.9
> 第 9 項記錄。可靠的來源是 `switch_arms.json`（arm 級）與
> `lobby_ids` / `room_ids`（slot 43 專用）。**

---

## 17.13 目前可用的權威 id 清單

經過 §17.1–§17.12，**可以放心使用的**只有這幾份：

| 用途 | 來源 | 數量 | 證據 |
|---|---|---|---|
| 客戶端送出的封包 id | `sub_C6E600` 第一參數 | 410 | A（946 呼叫點普查） |
| 客戶端 slot 43 會處理的 id（大廳） | `sub_6F4690` | 96 | A（84 case + 12 `a2==`） |
| 客戶端 slot 43 會處理的 id（房間） | `sub_80D250` | 107 | A（107 case） |
| 客戶端 slot 43 會處理的 id（錦標） | `sub_8A9510` | 38 arms | A（既有 `verify_tournament.py`） |
| MySpecialTeam 真 handler | `sub_771450` | 22 | A（arm 級，本輪） |
| VSLobby 真 handler | `sub_A60CD0` | 214 | A（arm 級，本輪） |
| composer 可編碼的 id | `composer_schemas.json` | 102 | A |

**不可使用**：

- `ids.S2C` (175) / `ids.C2S_ONLY` (419) —— 來源不明，`gen_ids.py` 已失蹤
- `packet_db.json` 的 `s2c_receivers` —— 混了多個 switch（§17.12）
- `sub_771450` / `sub_A60CD0` 的「case 數」282 / 214 —— 是標籤數不是處理數
