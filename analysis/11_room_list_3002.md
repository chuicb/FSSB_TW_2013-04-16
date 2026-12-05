# 第 11 章：3002 —— 房間列表，6167 之後第一個該送的東西

> 第 10 章找到 6167（客戶端說「我進大廳了」）。
> 這一章解開**收到 6167 之後該送什麼**：3002。

---

## 11.1 定位

`sub_6F4690` 裡的機器碼：

```
0x6F4716  cmp  dword ptr [ebp-0x20], 0xBBA
0x6F471D  jg   0x6F474B
0x6F471F  cmp  dword ptr [ebp-0x20], 0xBBA
0x6F4726  je   0x6F4B29
...
0x6F4B29  mov  ecx, [ebp-0x1C]
0x6F4B35  call 0x709E00
0x6F4B3A  jmp  0x6F5469        ; -> default / return
```

`0xBB8` = **3002**，handler 是 **`sub_709E00`**。
它是**內聯 case**（body 就在 `cmp` 之後），所以第 7 章的跳表沒解到它。

---

## 11.2 兩個選擇器（第一次寫錯的地方）

payload 開頭是兩個 dword，反編譯器叫它們 `v110` 和 `v111`：

```c
v110 = *a2;          // offset 0
Src  = a2 + 1;
v111 = a2[1];        // offset 4
Src  = a2 + 2;
switch ( v111 )      // ← 外層：kind
{
  case 0:            // 頻道列表
    v112 = *(_DWORD *)Src;    // offset 8
    Src += 4;
    if ( v110 == 1 ) { switch (v112) { 1→10, 2→11, 3→12 } ... }
    else if ( v110 == 0 ) { switch (v112) { 1→2, 2→3, 3→4 } ... }
    break;
  case 1:            // 房間列表
  case 2:            // 房間列表（另一種）
    ...
  case 3: ...
  case 4: ...
}
```

**我第一次把 `v110` 當成 mode、`v111` 當成 kind，方向對了；但把 `kind` 的兩種映射
寫成「同一個表格」，結果 `kind=1` 的 EMU 驗證全 0。**

真正的結構是：

| 位置 | 名稱 | 角色 |
|---|---|---|
| offset 0 | `v110` = **mode** | 只在 kind==0 時使用 |
| offset 4 | `v111` = **kind** | 外層選擇器 |
| offset 8 | `v112` = **sub** | 只在 kind==0 時使用 |

`mode` 決定走哪組映射：

| mode | sub=0 | sub=1 | sub=2 | sub=3 |
|---|---|---|---|---|
| **0** | 1 | 2 | 3 | 4 |
| **1** | 9 | 10 | 11 | 12 |

數字是 `this+648`（**view state**）。

而且有一個額外規則：

```c
if ( *(_DWORD *)(this + 648) != 10 )     // mode==1 那組
{
  *(_DWORD *)(this + 572) = *(_DWORD *)Src;   // field
  Src += 4;
}
```

⇒ **view state 2 和 10 會跳過 `field` dword。** 所以同一個 payload 長度會是
16 或 12 bytes，取決於 mode/sub。

---

## 11.3 kind 0（頻道）：完整 payload

| 位移 | 大小 | 意義 |
|---|---|---|
| 0 | 4 | mode（0 或 1） |
| 4 | 4 | kind = **0** |
| 8 | 4 | sub（0..3） |
| 12 | 4 | field → `this+572`（view 2/10 時**不存在**） |

長度：16 bytes（正常）或 12 bytes（view 2/10）。

---

## 11.4 kind 1/2（房間）：完整 payload

`case 1:` 和 `case 2:` 共用同一段：

```c
case 1:
case 2:
  sub_5A5F90(v109);
  v109[0]  = *(_DWORD *)Src;  Src += 4;          // room_id
  memcpy(&v109[1],   Src, 0x21u); Src += 33;     // name, 固定 33
  memcpy(&v109[9]+1, Src, 0x11u); Src += 17;     // password, 固定 17
  v109[14] = *(_DWORD *)Src;  Src += 4;
  v109[15] = *(_DWORD *)Src;  Src += 4;
  v109[16] = *(_DWORD *)Src;  Src += 4;
  v109[17] = *(_DWORD *)Src;  Src += 4;
  v109[42] = *(_DWORD *)Src;  Src += 4;
  LOBYTE(v109[39]) = *(_BYTE *)Src; Src += 1;
  v109[40] = *(_DWORD *)Src;  Src += 4;
  v109[41] = *(_DWORD *)Src;  Src += 4;
  v109[19] = *(_DWORD *)Src;  Src += 4;
  LOWORD(v109[18]) = *(_WORD *)Src; Src += 2;
  HIWORD(v109[18]) = *(_WORD *)Src; Src += 2;
  for ( i = 0; i < v109[15]; ++i )               // ← n 來自 v109[15]
  {
    v109[3*i+20] = *(_DWORD *)Src;  Src += 4;    // u32
    LOWORD(v109[3*i+21]) = *(_WORD *)Src; Src += 2;  // u16
    v109[3*i+22] = *(_DWORD *)Src;  Src += 4;    // u32
  }
```

`0x21`（33）與 `0x11`（17）在機器碼裡也對得上：
`push 0x21` 在 `0x70A073`、`push 0x11` 在 `0x70A091`。

| 位移 | 大小 | 意義 |
|---|---|---|
| 0 | 4 | mode（1 或 2 都行，未驗證差異） |
| 4 | 4 | kind = **1 或 2** |
| 8 | 4 | **room_id**（`v109[14]`，排序/比對用的鍵） |
| 12 | **33** | **房間名稱**（固定寬度，NUL 補） |
| 45 | **17** | **密碼**（固定寬度，NUL 補） |
| 62 | 4 | `v109[15]` = **也是項目數 n** |
| 66 | 4 | `v109[16]` |
| 70 | 4 | `v109[17]` |
| 74 | 4 | `v109[42]` |
| 78 | 1 | `v109[39]` |
| 79 | 4 | `v109[40]` |
| 83 | 4 | `v109[41]` |
| 87 | 4 | `v109[19]` |
| 91 | 2 | `v109[18]` 低半 |
| 93 | 2 | `v109[18]` 高半 |
| 95 | 10n | n × (u32, u16, u32) |

固定部分 **95 bytes**，之後是 `10n`。

### 內部記錄

`v109` 宣告成 `_DWORD v109[45]` = 180 bytes，但實際塞進容器的是
**172 bytes**：

```c
qmemcpy(v108 + 2, v109, 172);
```

⇒ 客戶端內部的房間結構是 172 bytes，比 payload 的 95+10n 多，
多出來的是本地欄位（指標、時間戳等）。

### 排序與上限

```c
if ( v109[14] == v108[16] )  { qmemcpy(v108+2, v109, 172); ... }   // 同 id → 更新
if ( v109[14] < v108[16] && v109[14] > v106 ) { sub_726D20(...); } // 否則插入
...
v47 = *(_DWORD *)(this + 396);
if ( v47 > 0xA ) sub_726300((int **)(this + 392));   // 上限 10 間
```

⇒ **列表按 `room_id` 排序，最多 10 間。**

---

## 11.5 機器碼驗證（`analysis/verify_3002.py`）

`sub_709E00` 也有 SEH 前導（`mov eax, fs:[0]`）。跟第 9 章一樣，
手工搭 frame 從 **`0x709E4B`** 進入：

```
    [ebp-0x8484]  this
    [ebp+8]       a2  (payload)
    [ebp+12]      a3  (len)
```

八種組合全部符合：

```
real sub_709E00, kind-0 payload (mode, sub) -> this+648 / this+572
  mode=0 sub=0 -> view 1   (want 1  )  field 0xcafe  model OK
  mode=0 sub=1 -> view 2   (want 2  )  field skipped  model OK
  mode=0 sub=2 -> view 3   (want 3  )  field 0xcafe  model OK
  mode=0 sub=3 -> view 4   (want 4  )  field 0xcafe  model OK
  mode=1 sub=0 -> view 9   (want 9  )  field 0xcafe  model OK
  mode=1 sub=1 -> view 10  (want 10 )  field skipped  model OK
  mode=1 sub=2 -> view 11  (want 11 )  field 0xcafe  model OK
  mode=1 sub=3 -> view 12  (want 12 )  field 0xcafe  model OK
```

---

## 11.6 伺服器現在送什麼

`handle_hello`（收到 6167）之後送 3002：

```python
chan = room_list.ChannelList(kind=0, mode=1, sub=1)   # -> view 10
conn.send_packet(3002, room_list.build(chan))         # 12 bytes
```

選 `mode=1, sub=1` 的理由：view state 10 是**唯一會跳過 field dword** 的那個，
在還沒有真實頻道資料時是最保守的形狀。

端到端測試：

```
=== client enters the lobby: 6167 then 7415 ===
  6167 triggers a 3002                             OK 3002
  3002 decodes                                     OK 16
  3002 asks for the public channel list            OK ChannelList(kind=0, mode=1, sub=1, field=0)
  and 7415 gets no reply                           OK None
```

---

## 11.7 完整的大廳流程（更新）

```
#10 -> #11            連線
#12                   確認
          <- 3005     帳密
6011, 6077 ->         玩家資料
          <- 6167     我進大廳了（空包）
3002 ->               頻道列表（view 10）
          <- 7415     （FF FF FF FF）
```

**⇒ 3002 是第一個「回應式推送」，之前推 6011/6077 都是主動的。**

---

## 11.8 仍然未解

1. **kind 3 和 kind 4** 的分支（`case 3:` / `case 4:`）—— 各自有
   `v110==1` / `v110==0` 的子分支，格式沒展開。
2. **多房間**怎麼送：`case 1/2` 只解析**一間**房間。列表要用多個 3002，
   還是有一個 count 欄位？目前看程式碼是每個封包一間
   （`sub_7266F0` 插入單筆）。
3. `v109[16]`、`v109[17]`、`v109[42]`、`v109[39]`、`v109[40]`、`v109[41]`、
   `v109[19]`、`v109[18]` 的語意。
4. `v109[15]` 同時是「項目數」又是房間的某個欄位——需要確認是不是巧合。

---

## 11.9 檔案

| 路徑 | 內容 |
|---|---|
| `server/fssb/room_list.py` | 3002 的 build / parse / describe（兩種 kind） |
| `analysis/verify_3002.py` | 跑真實 `sub_709E00`，驗證 8 種頻道組合 |
| `analysis/11_room_list_3002.md` | 本章 |
