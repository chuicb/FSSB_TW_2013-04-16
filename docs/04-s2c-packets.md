# 04 — S2C 封包欄位解析（伺服器 → 客戶端）

> 由 `CInterfaceLayer::sub_5ECE70` / `CLogicLayer_VSLobby::sub_A60CD0` /
> `CLogicLayer_Game::sub_A25300` 三個分發器及其 handler 逆向。
> 上限：**大部分 handler 的 payload 欄位沒有型別資訊**（客戶端用 `memcpy` + 指標算術），
> 因此只能靠「它把哪些 offset 丟給哪個物件欄位」來推語意。本文件會明確區分
> 「已確定 offset」與「只知長度」。

---

## 1. 讀取原語（payload 解析工具）

客戶端解析封包一律用下列函式，**順序即欄位順序**（**[A]**，`tools/xref` 驗證）：

| 函式 | 大小 | 讀出型別 | 備註 |
|---|---|---|---|
| `sub_C6F0E0(decomp, &dst)` | 1 | u8 | |
| `sub_C6F140(decomp, &dst)` | 2 | u16 | |
| `sub_C6F1A0(decomp, &dst)` | 4 | u32 | |
| `sub_C6F200(decomp, &dst)` | 4 | u32 | 別名 |
| `sub_C6F260(decomp, &dst)` | 4 | f32 | |
| `sub_C6F2C0(decomp, &dst)` | 4 | f32 | 別名 |
| `sub_C6F320(decomp, &dst)` | 1 | u8 | 別名 |
| `sub_C6F080(decomp, dst, n)` | n | 任意 | `memcpy` |

**沒有**「跳過 N bytes」的原語 → 客戶端**不會**跳欄位，所以只要知道 handler
讀了哪些原語、順序如何，就能還原欄位表。

> **端序**：全部 **little-endian**（x86）。

---

## 2. `opcode 1024` — UserCertResult（登入認證結果）

**handler**：`sub_A71AC0`（**[B]**）

```c
int result = *(i32*)payload;       // payload[0..3]
if (result == 0)        → 成功：關閉等待 UI、切到選角
else if (result == -2)  → 版本/認證失敗：顯示 T_MSG_NET_003、斷線
else                    → 其它錯誤：檢查 (LogicLayer+6604)==1 且 (+4828)==3 時寫 LogOut.log
```

| Offset | Size | 型別 | 欄位 | 說明 |
|---|---|---|---|---|
| 0 | 4 | i32 | `result` | `0` 成功；`-2` 認證/版本失敗；其他為錯誤碼 **[?]** |

**伺服器回傳**：`payload = i32 result`。成功填 `0`。

---

## 3. `opcode 5002` — 角色/名稱資訊

**handler**：`sub_A68840(this, payload, len)`（**[B]**）

```c
int  type   = *(i32*)(p+0);      p += 4;
u8   flag   = *(u8*)(p+0);       p += 1;
int  extra  = 0;
if (type == 5) { extra = *(i32*)p; p += 4; }
char name[15]; memcpy(name, p, 15); p += 15;
int  value  = *(i32*)p;          p += 4;
char text[1000] = {0};
if (type != 6) { strcpy(text, p); p += strlen(text)+1; }
sub_A8E660(obj, text, name, type, flag);   // 更新 UI
```

| Offset | Size | 型別 | 欄位 | 說明 |
|---|---|---|---|---|
| 0 | 4 | i32 | `type` | `5` / `6` 為特例（**[?]** 待確認語意） |
| 4 | 1 | u8 | `flag` | 顯示旗標（`dword_11B6ADC != 0` 才保留） |
| 5 | 4 or 0 | i32 | `extra` | **僅當 `type == 5`** 才存在 |
| var | 15 | char[15] | `name` | 固定 15 bytes（非 NUL 終止，需自行補） |
| var | 4 | i32 | `value` | |
| var | 可變 | char[] | `text` | **僅當 `type != 6`**，NUL 終止字串 |

> **重要**：`type` 會改變 payload 長度（`5` 多 4 bytes、`6` 少字串）。
> 伺服器產生時必須與 `type` 嚴格一致，否則整個後續解析位移。

---

## 4. `opcode 6007` — 頻道清單（Channel List）★ 已完整還原

**入口 handler**：`sub_A6C920`（只有 21 行，是**純轉發器**）

```c
if ( sub_633310(channel_ui) != 0 )          // channel_ui+277 == 0 ?
    return sub_6321D0(channel_ui, a2, a3);  // 頻道清單正常路徑
else
    return sub_A996D0(tournament_ui, a2, a3); // 錦標賽路徑（同樣格式）
```

> `sub_633310` = `return *(this+277);`（**[A]**）。所以 **`+277 == 0` 走 `sub_6321D0`**，
> 非 0 走 `sub_A996D0`。兩者的 payload 格式**完全相同**，只差寫進哪個 UI 的 list。

**大小**：`8 + 78 × count` bytes（`count = 0` 時 8 B；每筆 78 B，非 82）

### 4.1 欄位表（**[A]**，`tools/walker.py 0x006321D0`）

| Offset | Size | 型別 | 欄位 | 說明 |
|---:|---:|---|---|---|
| 0 | 4 | i32 | `currentTab` | 目前分頁（0/1/2/3）；`sub_633330` 拿它跟**按鈕目前分頁**比對，相同才刷新清單 |
| 4 | 4 | i32 | `count` | 頻道筆數 |
| 8 | 78×count | struct[] | `channels` | 見下 |

**單筆頻道（78 B，**[A]**）**：

| 筆內 offset | Size | 型別 | 欄位 | 說明 |
|---:|---:|---|---|---|
| 0 | 4 | u32 | `channelID` | 頻道 ID |
| 4 | 41 | char[41] | `name` | 頻道名稱（`memcpy` 固定 41 B） |
| 45 | 4 | u32 | `levelMin` | 等級下限（`"%d - %d"` 的第一個參數） |
| 49 | 4 | u32 | `levelMax` | 等級上限 |
| 53 | 4 | u32 | `userCount` | 目前人數 |
| 57 | 4 | u32 | `userMax` | 人數上限 |
| 61 | 2 | u16 | `flags` | 頻道旗標（滿員 / 關閉 / 導師頻道…） |
| 63 | 1 | u8 | `stateA` | 狀態 A |
| 64 | 1 | u8 | `stateB` | 狀態 B |
| 65 | 1 | u8 | `stateC` | 狀態 C |
| 66 | 4 | u32 | `v11` | 未知（**[?]**，但**必須存在**） |
| 70 | 4 | u32 | `v8` | 未知（**[?]**） |
| 74 | 4 | u32 | `v12` | 未知（**[?]**） |
| **合計** | **78** | | | |

> `41` 這個長度不是猜的：`memcpy(&v6[2], Src, 0x29u)` 的 `0x29 = 41`（**[A]**）。
> 後面 3 個 dword 語意未定，但**位移已確定**（總長 78），填 0 即可。

**一個容易誤判的陷阱（**[A]**）**：迴圈裡還有一個 `v18`，
看起來像第 4 個未知 dword，但它 **`= 0` … `=-1` 首尾成對**，
是 C++ 解構子作用域的編譯器產物（scope guard），**不是封包欄位**。
`tools/walker.py 0x006321D0` 的輸出到 offset 74 就結束，正好 78 B。

另外，`v6` 在**堆疊上的結構體**因為對齊而有 padding
（`v7` 在 +66、`v8` 在 +68、`v11` 在 +76），
但**線路上的封包是緊密排列的**（63/64/65 三個 u8 之後直接 66）。
文件表格用的是**線路位移**，不要拿堆疊位移去對。

### 4.2 收尾動作（**[A]**）

```c
scroll = sub_C3B7F0(this, "scroll_channel_list");
if (scroll) {
    sub_C3EF00(scroll, count);   // 設定列數
    sub_C3F730(scroll);          // 重排
    if (sub_633330(this, currentTab))   // 分頁比對
        sub_6324E0(this);               // 刷新目前分頁
}
```

相關 UI 資源字串（**[C]** 佐證）：`ui_pop_channel_list.bml`、`bar_channel%d`、
`button_channel_list_tab`、`textgroup_channel_level`、`textgroup_channel_name`、
`vartexgroup_mentor_channel`、`vartexgroup_channel_closed`、`"%d - %d"`。

### 4.3 `sub_A996D0`（錦標賽路徑）與 `sub_6321D0` 的差異

`sub_A996D0`（**[A]**）**逐欄位完全相同**（同樣 8 B 標頭 + 78 B/筆），
只有三處不同：

| | `sub_6321D0`（頻道） | `sub_A996D0`（錦標賽） |
|---|---|---|
| 清單容器 | `this+228` | `this+1156`（偏移 +1156） |
| 捲軸控制 | `sub_C3B7F0("scroll_channel_list")` | `*(this+1136)` |
| 分頁比對 | `sub_633330` → `sub_6324E0` | `sub_AB30D0` → `sub_A99DD0` |

**伺服器只要送同一份格式**，客戶端自己會挑路徑。

### 4.4 實作範例

```ts
export interface Channel {
  id: number; name: string; levelMin: number; levelMax: number;
  userCount: number; userMax: number; flags: number;
  stateA: number; stateB: number; stateC: number;
}

export function build6007(currentTab: number, list: Channel[]): Uint8Array {
  const b = new Uint8Array(8 + 78 * list.length);
  const v = new DataView(b.buffer);
  v.setInt32(0, currentTab, true);
  v.setInt32(4, list.length, true);
  let o = 8;
  for (const c of list) {
    v.setUint32(o, c.id, true); o += 4;
    writeFixed(b, o, c.name, 41); o += 41;
    v.setUint32(o, c.levelMin, true); o += 4;
    v.setUint32(o, c.levelMax, true); o += 4;
    v.setUint32(o, c.userCount, true); o += 4;
    v.setUint32(o, c.userMax, true); o += 4;
    v.setUint16(o, c.flags, true); o += 2;
    b[o++] = c.stateA; b[o++] = c.stateB; b[o++] = c.stateC;
    o += 12;                        // 3 個未知 dword，填 0
  }
  return b;
}
```

---

## 5. `opcode 6009` — League / 錦標賽（League）★ 已還原到「可直接實作」程度

**handler**：`sub_A72440(_DWORD **this, int *a2, u16 a3)`
**大小**：`35 + 201`（僅當 `result == -41`）或 **35 B**

### 5.1 固定前綴 35 B（**[A]**，`tools/walker.py 0x00A72440`）

| Offset | Size | 型別 | 欄位 |
|---:|---:|---|---|
| 0 | 1 | u8 | `type`（讀入 `v100`；**注意 `if (v100 != 0)` 判斷**） |
| 1 | 15 | char[15] | 名稱 / 賽事 ID（`Source[16]`，見下註） |
| 16 | 3 | — | **對齊填充**（`memcpy` 只寫 15 B，但 `Source` 是 16 B 的槽） |
| 19 | 16 | 16 bytes | `*(_OWORD*)Source` — 一段 16 B 的二進位資料 |
| 35 | 4 | i32 | `v101` — 「成功」分支要用的值 |

> 指標推進是 `a2+1 → a2+19 → a2+35`，所以 `1+15 = 16`，但 `Source` 的
> 第 16 byte（索引 15）**未被寫入**；下一段從 **19** 開始，中間 16–18 三個
> byte **完全沒被讀取**（純對齊）。伺服器照填 0 即可。

### 5.2 `type` 的兩個分支（**[A]**）

```c
v100 = a2[0];  // type
// 前置：Src 已推進到 a2+39
if ( v100 != 0 ) {
    if ( v100 == -41 ) {                      // 0xFFD7
        memset(v89, 0, 201);
        memcpy(v89, Src, 0xC9u);              // 201-byte blob
        Src += 201;
        // 整塊丟給 UI：sub_784FF0(ui, v89, 0,0,0) → 然後開一個 19 號對話框
        ... sub_784FF0(v90, v89, ...); sub_784EB0(v90, 2, 1); sub_788350(v90);
        CInterfaceLayerCommand::possible_ctor_or_dtor(v91, 1, v90);
        return sub_6331E0(dlg51, 1u);
    }
    // 其他非零 type → 純錯誤訊息對話框（switch (v100)，見 5.3）
} else {
    v9 = (char *)v101;
    sub_5A7D80(layer, Source, (int)v101);     // 「成功」：把賽事資料套進流程
    // 然後送 C2S 6121（見註）
    result = sub_C6E600(6121, 0, v95);
    if (v96 != 0) return sub_C6E650(32118, 6121, result, v96);
}
```

**結論**：

* `type == 0` → **成功**：`Source`（16 B）+ `v101` 被使用，客戶端自動回送 `6121`。
  → 伺服器送 `35 B`，前 35 B 按 5.1 填，`type = 0`。
* `type == -41`（`0xFFD7`）→ **顯示 201-byte 的 League 資料面板**：
  → 伺服器送 `236 B`（`35 + 201`）。
* 其他 `type` → **錯誤對話框**，只看 `type` 本身，**payload 長度只需 35 B**（後面的位元組完全不被讀）。

### 5.3 `switch (v100)` 的完整錯誤碼對照（**[A]**）

| `type` | 字串 key | 語意 **[C]** |
|---:|---|---|
| -38 | `T_MSG_LEAGUE_012` | |
| -37 | `T_MSG_LEAGUE_020` | |
| -36 | `T_MSG_LEAGUE_019` | |
| -35 | `T_MSG_LEAGUE_018` | |
| -34 | `T_MSG_LEAGUE_017` | |
| -32 | `T_MSG_LEAGUE_016` | |
| -31 | `T_MSG_LEAGUE_015` | |
| -30 | `T_MSG_CLUB_041` | 公會相關 |
| -28 | `T_MSG_LEAGUE_014` | |
| -27 | `T_MSG_LEAGUE_013` | |
| -26 | `T_MSG_LEAGUE_012` | （與 -38 共用字串） |
| -25 | `T_MSG_LEAGUE_007` | |
| -24 | `T_MSG_LEAGUE_005` | |
| -23 | `T_MSG_MATCH_018` | 對戰相關 |
| -22 | `T_MSG_LEAGUE_006` | |
| -21 | `T_MSG_LEAGUE_001` | |
| -6 | `T_MSG_CHAR_010` | 角色相關 |
| -5 | `T_TOUR_ENTER_ERROR_02` | **多讀 4 B `u32`** 當 `%d` 參數 |
| -4 | `T_TOUR_ENTER_ERROR_01` | **多讀 4 B `u32`** 當 `%d` 參數 |
| -3 | `T_MSG_CLUB_022` | 公會相關 |
| -1 | `T_MSG_MATCH_034` | 對戰相關 |
| 其他 | —（`default: break`） | 靜默 |

> **只有 `-5` 和 `-4` 會額外讀 4 B**（`Src += 4`），其餘 case 完全不碰
> payload。這點對「伺服器送錯誤碼」很重要：若要送 -5/-4，長度必須是 `39 B`。

### 5.4 201-byte 區塊的性質（**[A]** 可確定 + **[C]** 推論）

它被 `memset(0, 201)` 清零後整塊 `memcpy`，接著**原封不動**交給
`sub_784FF0(ui, blob, 0,0,0)`——那是 UI 層的「把字串塞進元件」函式，
**不對內容做任何欄位解析**。所以：

* **[A]** 客戶端不會因為 201 B 內容不合法而崩潰（只會被當字串/點陣顯示）。
* **[C]** 實務上它就是「League 資訊面板的文字區塊」（可能含數個 `0x00` 分隔的
  欄位）。伺服器要顯示正確內容必須逆向 UI 版面，**與連線協定無關**。
* **建議**：第一版直接送全 0（或全空白）的 201 B，客戶端只會顯示空面板。

## 6. 好友系統（`6039 / 6331 / 6336 / 6344 / 6346 / 6348 / 6350`）★ 全部已還原

### 6.1 共同基礎：好友記錄結構

所有 7 個 handler 都靠兩個東西：**15-byte 好友 ID**，以及一個 **44-byte 的好友記錄**
（前 20 B 是索引鍵與 5 個狀態位元組，後 24 B 是兩個 dword 與保留區）。

**容器操作（**[A]**，`0x5B71C0` / `0x5B7530` / `0x5B7840` / `0x5B7610`）**：

| 函式 | 語意 | 說明 |
|---|---|---|
| `sub_5B7840(list, id)` | **新增/確保存在** | `sub_5B71C0` 的第一句就是它 |
| `sub_5B71C0(list, ext)` | **更新** | 先 `sub_5B7840`，再逐欄位覆寫 |
| `sub_5B7530(list, id)` | **刪除** | 找到就 `sub_5BE390` 移除 |
| `sub_5B7610(list, ext)` | 另一條更新路徑（`6346` 用） | |

**好友記錄（`sub_5B71C0` 的 `ext` 參數，**[A]** 逐欄位反推）**：

```c
listnode[+8]  = ext[0..14]       // strcmp 主鍵
listnode[+23] = ext[15];
listnode[+24] = ext[16];
listnode[+25] = ext[17];
listnode[+26] = ext[18];
listnode[+27] = ext[19];
listnode[+32] = *(u32*)(ext+24);
listnode[+48] = *(u32*)(ext+40);
```

| 記錄偏移 | 型別 | 意義 | 由誰填 |
|---:|---|---|---|
| 0 | `char[15]` | 好友 ID（`strcmp` 識別鍵） | 全部 |
| 15 | `u8` | **類別**：`2`=`6331`、`5`=`6344`、`4`=`6346` | 各 handler 寫死 |
| 16 | `u8` | 恆 `0` | |
| 17 | `u8` | 恆 `0`（只有 `6331` 例外） | |
| 18 | `u8` | **狀態碼**（由線路帶入） | `v59` / `v36` |
| 19 | `u8` | 附加狀態（由線路帶入） | `v54`（其他人填 0） |
| 24 | `u32` | 等級 | `6331` 的 `v58` |
| 40 | `u32` | 位置 / 頻道 | `6331` 的 `v61` |

> 記錄是 **44 bytes**（20 B 標頭 + 24 B 的 `_DWORD v48[6]` 區）；
> `sub_5B71C0` 只碰得到 `ext[0..19]`、`ext+24`、`ext+40` 這幾個位置，其餘是保留區。
>
> 注意：**offset 15 是「類別」不是「線上狀態」**。`6331` 送 `2`、`6344` 送 `5`、`6346` 送 `4`，
> 對應三種不同的好友清單 UI 分頁／來源；狀態碼在 offset 18。

### 6.2 逐個 handler

#### `6039` — 好友清單請求的回應（**`T_MSG_FRIEND_007`**）

```text
0  u8   subType         0 → 顯示「好友不存在」對話框（T_MSG_FRIEND_007）
                        1 → 開啟好友清單 UI
1  u16  ???             （只有 subType == 1 時讀）
3  …    其餘整包        直接交給 UI 元件：vtbl+160(comp, 0, a2, a3)
```

**[A]** `subType == 1` 時：
```c
v17 = *(u16*)Src;                       // 讀 2 B，但之後沒用到
comp = GetInterfaceLayer(1)->child(32); // 好友清單元件
if (!sub_87BE80(comp)) cmd(comp);
comp->vtbl[160](comp, 0, a2, a3);       // ← 把「整個 payload」原樣交給元件
sub_86DE20(comp, friendTab, 6);
```

> **這代表 `6039` 的清單內容格式不在此函式裡** —— 它把 `a2/a3`（含前面 3 B）
> 整包丟給 UI 元件自己去解。伺服器實作時最安全的作法是：
> 送 `u8 1` + 一段「與 `6331` 好友記錄相同」的序列，或先只送 `u8 0` 走「沒有好友」。
> **[?]** UI 元件內部的清單格式未還原（在 `sub_87BE80` 一族）。

#### `6331` — 好友事件（**最複雜，`T_MSG_FRIEND_002/004/024/035`**）

**固定前 16 B（**[A]**）**：

| Offset | Size | 欄位 |
|---:|---:|---|
| 0 | 1 | `eventType` |
| 1 | 15 | `friendID[15]` |

**`eventType == 0`** → 只用到 `friendID`：

```c
sprintf(Buffer, T_MSG_FRIEND_004, friendID);
comp62[732] = friendID;                       // 記住「最後互動的好友」
dialog->vtbl[160](dialog, 10, friendID, …);
sub_78C890(dialog, friendID);
```
⇒ **`004` 會帶好友名字**（`sprintf` 有一個 `%s` 參數）。**payload = 16 B**。

**`eventType == 1`** → 需要額外 11 B（**[A]**，`Src` 推進量）：

| Offset | Size | 欄位 |
|---:|---:|---|
| 16 | 1 | `v55`：**子動作**（0 = 新增/更新；1 = 移除；2 = 無作為；3/4 = 顯示 `002`；5 = `024`；6 = `035`） |
| 17 | 1 | `v59` → 記錄 offset **18**（狀態碼） |
| 18 | 1 | `v54` → 記錄 offset **19**（附加狀態） |
| 19 | 4 | `v58` → 記錄 offset **24**（等級） |
| 23 | 4 | `v61` → 記錄 offset **40**（位置/頻道） |

**`v55 == 0`（新增/更新）**：

```c
strcpy(Destination, Source);     // Destination[0..14] = friendID
Destination[15] = 2;             // 類別 = 2
Destination[16] = 0;
Destination[17] = 0;
Destination[18] = v59;
Destination[19] = v54;
v48[1] = v58;   // 記錄 +24
v48[5] = v61;   // 記錄 +40
sub_5B71C0(friendList, Destination);
child(28)->vtbl[160](child, 2, &one, 8195);   // 重建清單
```

**`v55 == 1`（移除）**：`sub_5B7530(friendList, friendID)` → 重建清單，**不顯示訊息**。
**`v55 == 2`**：`return`，什麼都不做。
**`v55 == 3 / 4`**：顯示 `T_MSG_FRIEND_002`。
**`v55 == 5`**：`T_MSG_FRIEND_024`。**`v55 == 6`**：`T_MSG_FRIEND_035`。

⇒ **payload = 27 B**。

**`eventType == 2`** → **payload = 16 B，什麼都不做**（`return`）。

**`eventType == 3 / 4`** → 顯示 `T_MSG_FRIEND_002`，**payload = 16 B**
（`sprintf` 的第 2 個參數是**自己**的 `szGameID`，即 `LogicLayer+4057`）。

**`eventType == 5`** → `T_MSG_FRIEND_024`，**payload = 16 B**。
**`eventType == 6`** → `T_MSG_FRIEND_035`，**payload = 16 B**。
其他值 → 靜默。

#### `6336` — 好友刪除確認（**`T_MSG_FRIEND_005`**）

```text
0   char[15] friendID
15  …        不讀
```
**[A]**：`sub_5B7530(friendList, friendID)` 移除 → 顯示 `005` →
重設目前好友清單元件（`vtbl+160(comp, 2, &1, 8195)`）。
⇒ **payload = 15 B**。

#### `6344` — 好友上線通知（**`T_MSG_FRIEND_028`**）

| Offset | Size | 欄位 |
|---:|---:|---|
| 0 | 15 | `friendID[15]` |
| 15 | 1 | **`isOn`**（`2` = 狀態更新；其他值只顯示訊息） |
| 16 | 1 | `state`（**只有 `isOn == 2` 時才讀**，寫進記錄 offset 18） |

```c
if (isOn == 2) {
    memset(rec, 0, 20);
    strcpy(rec, friendID);
    rec[15] = 5;                      // 類別 = 5
    rec[16] = 0;
    rec[18] = state;
    sub_5B71C0(friendList, rec);
    child(28)->vtbl[160](child, 2, &one, 8195);
    // 顯示 T_MSG_FRIEND_028
} else if (isOn == 3 || isOn == 4 || isOn == 5) {
    顯示 Buffer（預先組好的 T_MSG_FRIEND_028 字串，無額外參數）
}
```
⇒ **`isOn == 2` 時 payload = 17 B**，其他情況 **16 B**。

#### `6346` — 好友下線通知（**`T_MSG_FRIEND_030`**）

**與 `6344` 逐欄位相同**，只有兩處不同（**[A]**）：

| | `6344` | `6346` |
|---|---|---|
| `rec[15]`（類別） | `5` | **`4`** |
| `rec[17]` | 未寫 | **明確寫 `0`** |
| 更新函式 | `sub_5B71C0` | **`sub_5B7610`** |

⇒ **`isOn == 2` 時 17 B**，其他 16 B。

#### `6348` — 好友阻擋（**`T_MSG_FRIEND_032`**）

```text
0   char[15] friendID
15  …        不讀
```
**[A]** `sub_5B7530` 移除 → 顯示 `032` → 重設清單元件。⇒ **15 B**。

#### `6350` — 好友解除阻擋（**`T_MSG_FRIEND_034`**）

```text
0   char[15] friendID
```
**[A]** `sub_5B7840(friendList, friendID)`（**不加前綴、不刪除，只確保存在**）→
顯示 `034` → 重設清單元件。⇒ **15 B**。

### 6.3 長度總表

| opcode | 訊息 | 長度 | 副作用 |
|---|---|---:|---|
| 6039 | `T_MSG_FRIEND_007` | `1 + 2 + n` | 開好友清單 UI（`n` 由 UI 元件解） |
| 6331 | `002/004/024/035` | 16（type 0,2–6）／**27**（type 1） | type 1 會重建好友清單 |
| 6336 | `005` | **15** | 從清單移除 |
| 6344 | `028` | 16（`isOn≠2`）／**17**（`isOn=2`） | 更新好友狀態 |
| 6346 | `030` | 16／**17** | 同 `6344`，標記 `4` |
| 6348 | `032` | **15** | 從清單移除 |
| 6350 | `034` | **15** | 確保存在（解除阻擋） |

> **[A]** 長度全部由 `src` 推進量確定，非估計。
> 伺服器若送錯長度，`6331 type 1` 會讀到堆疊殘值（不 crash，但好友狀態會亂）。

### 6.4 實作範例

```ts
const FID = 15;                       // 好友 ID 固定 15 B

export function buildFriendshipEvent(e: {
  eventType: number; friendID: string;
  subAction?: number; state?: number; subState?: number;
  level?: number; location?: number;
}): Uint8Array {
  const extra = e.eventType === 1 ? 11 : 0;
  const b = new Uint8Array(1 + FID + extra);
  b[0] = e.eventType;
  writeFixed(b, 1, e.friendID, FID);
  if (extra) {
    b[16] = e.subAction!;        // v55: 0=更新 1=移除 2=無 3/4/5/6=訊息
    b[17] = e.state!;            // v59 → 記錄 +18
    b[18] = e.subState!;         // v54 → 記錄 +19
    new DataView(b.buffer).setUint32(19, e.level!, true);
    new DataView(b.buffer).setUint32(23, e.location!, true);
  }
  return b;
}

export function buildFriendStatus(op: 6344 | 6346,
                                  friendID: string, isOn: number, state = 0) {
  const b = new Uint8Array(isOn === 2 ? 17 : 16);
  writeFixed(b, 0, friendID, FID);
  b[15] = isOn;
  if (isOn === 2) b[16] = state;
  return b;
}

export function buildFriendByID(friendID: string): Uint8Array {   // 6336/6348/6350
  const b = new Uint8Array(FID);
  writeFixed(b, 0, friendID, FID);
  return b;
}
```

---

## 7. `opcode 6082` — EnterChannel 確認（**零 payload**）★ 已完整還原

**handler**：`sub_A72F90(_DWORD **this, int a2, int a3)`

### 7.1 最重要的結論：**`a2` / `a3` 完全沒被使用**

`grep -n "a2\|a3"` 在整支 176 行偽碼裡**只找到函式簽章那一行**（**[A]**）。
伺服器送 `6082` 時 **payload 長度必須是 0**，內容隨便（空）。

### 7.2 這支函式實際做的事：**依序連線到下一台伺服器**

```
v40 = tournamentObj[187];        // 0 / 1 / 2 = 三段式連線的「第幾段」
switch (v40) {
  case 1:  goto 下一台 → 連上 → sub_A735D0(this, 1)   // 進遊戲伺服器
  case 2:  goto 下一台 → 連上 → sub_A71F70(...)        // 進錦標賽
  default: goto 下一台 → 連上 → sub_A735D0(this, 0)   // 回大廳
}
```

每段的位址來源與「哪裡取得 host/port」：

| `v40` | host/port 來源 | 連線成功後 | 失敗時 |
|---:|---|---|---|
| **0** | `sub_5A7CF0(LogicLayer, name, &port)` | `sub_A735D0(this, 0)` | **靜默 return**（不顯示訊息） |
| **1** | `sub_5A7D50(LogicLayer, Destination, &port)` | `sub_A735D0(this, 1)`；若 `dword_11B6844`(=`m_Hsserverinterlock`) 非 0 | 顯示 `T_MSG_NET_009` |
| **2** | `sub_5A7E10(LogicLayer, cp, &port)` | `sub_A71F70(tournamentTab)`；需 `dword_11B6844 != 0` | `sub_5F7DB0(obj, 1, "T_MSG_NET_009")` |

**連線前一定先做**（**[A]**，三段都一樣）：

```c
memset(&name[260], 0, 0x10);                 // 清空尾端 16 B
h = gethostbyname(name);                     // 若是網域 → 解析
if (h) *(u32*)&name[264] = **h->h_addr_list; // 取第一個 IPv4
strcpy(name, inet_ntoa(*(in_addr*)&name[264]));  // 轉回點分十進位
sub_C6E5C0(); sub_C6E540(); sub_C6E450();    // 重置 socket / 收發緩衝
ok = sub_C6E590(name, port);                 // ← 真正建立 TCP 連線
```

> 也就是說：**`6082` 的意義是「請客戶端自己連到 5A7CF0/5A7D50/5A7E10 給的位址」**。
> 那三個函式讀的是客戶端本機設定（`Option.ini` 的 `[GAME] IP/PORT` 與
> 頻道/遊戲伺服器清單），**不是伺服器在封包裡告訴它的**。

### 7.3 對伺服器實作的影響（重要）

* **[A]** 伺服器**無法**用 `6082` 指定下一台伺服器的位址 —— 位址在客戶端設定裡。
* 因此「大廳伺服器 → 遊戲伺服器」的切換，**必須靠客戶端自己的 `Option.ini` /
  頻道清單指向同一台**，否則客戶端會連到你沒控制的地方。
* **實務做法**：把 `Option.ini` 的 `[GAME] IP/PORT` 指到你的伺服器，
  並且讓大廳與遊戲用**同一個 port**（或至少兩個都由你控制）。
* 送 `6082` 時 payload 給 0 B，客戶端就會自己去連。

### 7.4 `v40 == 0` 時的斷線診斷日誌（**[B]**）

當 `LogicLayer+6604 == 1` 且 `LogicLayer+4828 == 3` 時，會寫出

```
"%04u_%02u_%02u_%02u_%02u_%02u_LogOut.log"
"%s : Process_EnterChannel TCPClientDisconnected!"
```

> 伺服器端若看到客戶端在「進頻道」階段斷線，這就是那條路徑。
> **這是客戶端本機行為，伺服器不需回應任何東西。**

---

## 8. `opcode 6140` — ChangeItemInfoApply（換裝）★ 已完整還原

**handler**：`sub_A65D30(void *this, int a2, u16 a3)`
**大小**：`12 + 4×count + 8` bytes（**沒有 count 也是 20 B**）

### 8.1 欄位表（**[A]**，逐條對 `a2 + K`）

| Offset | Size | 型別 | 欄位 | 說明 |
|---:|---:|---|---|---|
| 0 | 4 | u32 | `charID` | 主角色 ID → `sub_57B2B0(world, charID)` |
| 4 | 4 | u32 | `charID2` | 次角色 ID → `sub_57B400(world, charID2)`，取 `[v57+4]` |
| 8 | 15 | char[15] | `szGameID` | 與 `LogicLayer+4057` 比對 → `v63 = 1`（**這是我自己**） |
| 23 | 4 | u32 | `bodyID` | → `char[1]`（`v60[1]`）與 `sub_53A4F0`（體型） |
| 27 | 4 | u32 | `itemSetID` | → `char[167]`（`v60[167]`），傳給 `sub_53A4F0` |
| 31 | 4 | u32 | `height` | 公分；`sub_53A0C0(f, v, (float)height)`、`height/100.0` |
| 35 | 4 | u32 | `count` | 下面清單的元素個數 |
| 39 | 4×count | u32[] | `items` | 逐筆 `sub_557630(ui, itemID, buf)` 查名稱 |
| 39+4c | 4 | u32 | `count2` | 第二段數量 |
| 43+4c | 4 | u32 | `id2` | `sub_8F5E60(count2, id2)`（**只有 `count2 > 0` 且全域非 0 時才用**） |

> 注意 offset 8 是 **15 B** 的 `szGameID`（與 `9111` 同位址、同長度），
> 之後接 `23`，中間 **沒有** padding。

### 8.2 客戶端行為（**[A]**）

```text
1. char = sub_57B2B0(world, charID)
2. 若 char == NULL:
      若是自己 → sub_5806E0(world, {charID, szGameID})   廣播「加入」
      char = sub_579380(world, charID2, charID, 64, 0)   建立角色
      設血條/體型/身高（sub_53A4F0 / sub_53A0C0 / sub_917350 / sub_904100 / sub_904140）
3. char[1] = bodyID;  char[167] = itemSetID;  char+20 = szGameID
4. for (i < count) sub_557630(ui, items[i], …)            載入道具圖示
5. if (count2 > 0 && 全域)  id2' = sub_8F5E60(count2, id2); 再查一次名稱
6. if (dword_11B6A3C != 0) 走「錄製/回放」分支（sub_A790E0）
   else                    sub_90DB40 / sub_90CC30 套用到角色（log 行號 2627/2629）
7. sub_A85F30(tab62, char)                                 刷新角色資訊面板
```

### 8.3 與 `9111` 的關係（**伺服器實作要點**）

`6140` 與 `9111` 的**前 35 B 幾乎同構**（`charID` / `charID2` / `szGameID[15]` /
`bodyID` / 一個 ID / `height`），差別只在：

| | `9111` | `6140` |
|---|---|---|
| `charID` 後 | `charID2` @5 | `charID2` @4 |
| `szGameID` | @9 | @8 |
| 道具清單 | `count2`,`id2`, 座標, 動作 | `count`, `count2`,`id2` |

> **兩者都是「角色完整狀態」的載體**。第一次進場用 `9111`，
> 之後只換裝備就送 `6140`（少 60 幾 B，且不帶座標）。
> 若只實作 `9111`，換裝備時客戶端不會更新外觀 —— 這是最常見的「穿新衣沒效果」原因。

### 8.4 實作範例

```ts
export function build6140(c: {
  charID: number; charID2: number; gameID: string;
  bodyID: number; itemSetID: number; height: number;
  items: number[]; count2?: number; id2?: number;
}): Uint8Array {
  const b = new Uint8Array(20 + 4 * c.items.length);
  const v = new DataView(b.buffer);
  let o = 0;
  v.setUint32(o, c.charID, true);  o += 4;
  v.setUint32(o, c.charID2, true); o += 4;
  writeFixed(b, o, c.gameID, 15);  o += 15;
  v.setUint32(o, c.bodyID, true);    o += 4;
  v.setUint32(o, c.itemSetID, true); o += 4;
  v.setUint32(o, c.height, true);    o += 4;
  v.setUint32(o, c.items.length, true); o += 4;
  for (const id of c.items) { v.setUint32(o, id, true); o += 4; }
  v.setUint32(o, c.count2 ?? 0, true); o += 4;
  v.setUint32(o, c.id2 ?? 0, true);    o += 4;
  return b;
}
```

---

## 9. `opcode 8304` — 位置/頻道同步（**已還原，最完整的一個**）

**handler**：`sub_A73FE0`（**[A]** 與 `sub_5B89D0` 的參數對照）

```c
int v5 = *(i32*)(p+0);
int v6 = *(i32*)(p+4);
int v7 = *(i32*)(p+8);
sub_5B89D0(obj, v5, v6, v7, 0, 0, 0);
```

| Offset | Size | 型別 | 欄位 |
|---|---|---|---|
| 0 | 4 | i32 | `arg0`（**[?]** 可能是 charID 或 channelID） |
| 4 | 4 | i32 | `arg1` |
| 8 | 4 | i32 | `arg2` |

**payload 長度：12 bytes。**

---

## 10. `opcode 9101` — 賽季/賽程切換

**handler**：`sub_A65B80`（**[A]**）

```c
int id = *(i32*)(p+4);          // 注意：從 offset 4 讀（offset 0 未使用）
*(i32*)(sub_A74C80() + 4) = id;
if (id != 0) { sub_ADFC40(sub_A74BF0(), id - 1); sub_AB0190(obj, 1, id); }
```

| Offset | Size | 型別 | 欄位 |
|---|---|---|---|
| 0 | 4 | i32 | `unused`（**[?]**） |
| 4 | 4 | i32 | `seasonId`（`0` = 無賽季，非 0 時內部轉成 `id-1`） |

---

## 11. `opcode 9111` — 角色資訊（VSLobby）★ 最重要・**已完整還原**

**handler**：`sub_A6A040(void *this, char *a2, u16 a3)`
**大小**：`92 + 4 × count` bytes（`count == 0` 時剛好 92）
**產生方式**：`tools/walker.py 0x00A6A040`（**[A]** 機器抽出，逐條對應 667 行偽碼）

### 11.1 完整欄位表

| Offset | Size | 型別 | 欄位 | 客戶端寫到 | 說明 |
|---:|---:|---|---|---|---|
| 0 | 1 | u8 | `type` | — | **`2` 時改走 `sub_A70990`（完全不同的格式）** |
| 1 | 4 | u32 | `charID` | `char+4` (`v142[1]`) | 主要角色 ID |
| 5 | 4 | u32 | `charID2` | — | 第二個 ID；`sub_579380(world, charID2, charID, 64, 0)` 的**第 1 個**參數 |
| 9 | 15 | char[15] | `szGameID` | `char+20` (`v142+5`) | 與 `LogicLayer+4057` 比對 → 判斷是否為「自己」 |
| 24 | 4 | u32 | `bodyID` | `char+668` (`v142[167]`) | 傳給 `sub_53A4F0` → **體型 / 外觀組** |
| 28 | 4 | u32 | `charType` | `char+668` 同上區 | 角色類型（後衛/前鋒/中鋒） |
| 32 | 4 | u32 | `height` | `(float)height`、`height/100.0` | **身高（公分）**，除以 100 得公尺 |
| 36 | 4 | u32 | `v145` | `char+952` (`v142[238]`) | 裝備/道具摘要 A |
| 40 | 4 | u32 | `v162` | `char+956` (`v142[239]`) | 裝備/道具摘要 B |
| 44 | 4 | i32 | `iMiniGameAvatarState` | `char+2624` | 迷你遊戲角色狀態 |
| 48 | 4 | i32 | `iTeamIDNumber` | `char+2628` | 隊伍編號；**`-1` = 不在任何隊伍**（觀戰/單人） |
| 52 | 4 | u32 | `count` | — | 下面清單的元素個數 |
| 56 | 4×count | u32[] | `itemList` | `sub_557630(char, id, buf)` | **裝備中的道具 ID 清單** |
| 56+4c | 4 | u32 | `count2` | — | 第二份清單的數量 |
| 60+4c | 4 | u32 | `id2` | `sub_8F5E60(count2, id2)` | 第二份清單的代表 ID |
| 64+4c | 4 | f32 | `x` | `vtbl+72(&xyz)` | 座標 X |
| 68+4c | 4 | f32 | `y` | 同上 | 座標 Y |
| 72+4c | 4 | f32 | `z` | 同上 | 座標 Z |
| 76+4c | 4 | u32 | `dir` | 記在 log **`%d`** | **朝向（整數度數，0–359）**，不是 float |
| 80+4c | 4 | f32 | `rotate` | `sub_925270`、`vtbl+268` | 旋轉（弧度） |
| 84+4c | 4 | u32 | `animID` | `if (animID == 45) vtbl+504(...,1)` | 動作 ID；**45 = 坐下/待機特例** |
| 88+4c | 4 | u32 | `animFlag` | `vtbl+504(..., (u8)animFlag, 1)` | 動作子狀態（0/1） |

> `c = count`。**伺服器最小要送 92 bytes**（`count = 0`）。
> 多數情況下 `count` 是 0 或 3–8（視裝備格數）。

### 11.2 客戶端的完整處理流程（**[A]**）

```text
1. type == 2 → sub_A70990(this, Src, len)                      ← 另一套格式
2. 讀完前 52 bytes
3. log "szGameID: %s" / "iMiniGameAvatarState: %d" / "iTeamIDNumber: %d"
4. v139 = sub_57B400(world, charID2)          ← 先找「第二個」角色
5. v142 = sub_57B2B0(world, charID)           ← 再找主要角色
6. if (strcmp(LogicLayer+4057, szGameID) == 0) v148 = 1   ← 這是我自己
7. if (v142 == NULL) {                        ← 新角色
       if (v148) { 廣播事件 (sub_5499F0)：LODWORD[0]=11, [1]=10 }
       v142 = sub_579380(world, charID2, charID, 64, 0)
       char+1808 = (iMiniGameAvatarState==0 && !isSelf && ...) ? 0 : 1
       sub_4459C0(char+20, szGameID)
       char+4=charID, char+668=bodyID, char+952=v145, char+956=v162
   }
8. if (iTeamIDNumber != -1 && gameMode == 1 && …)  → 走「有隊伍」分支
   else                                            → 走「無隊伍」分支（sub_90DB40 / sub_90CC30）
9. log "PosXYZ:%f %f %f dir:%d rotate:%f"
10. vtbl+268(t, 1, 101, rotate, …, x, y, z)    ← 一次餵 9 個位置/朝向參數
    vtbl+72(&xyz)                               ← 設定座標
    char+1765 = 1                               ← 「已初始化」
11. if (animID == 45) vtbl+504(c, animID, (u8)animFlag, 1)
```

> **`type`/`count` 之外的順序完全固定**，所以伺服器只要照上表填即可。
> 唯一要注意的是 **`dir` 是整數、`rotate` 是 float** —— 兩者都是 4 bytes，
> 寫反了客戶端只會「轉向怪」而不會崩潰，**非常難除錯**。

### 11.3 實作範例（TypeScript）

```ts
export interface CharInfo {
  type: number; charID: number; charID2: number; gameID: string;
  bodyID: number; charType: number; height: number;
  v145: number; v162: number;
  miniGameState: number; teamID: number;      // -1 = 無隊伍
  items: number[];
  count2: number; id2: number;
  x: number; y: number; z: number;
  dir: number; rotate: number; anim: number; animFlag: number;
}

export function build9111(c: CharInfo): Uint8Array {
  const size = 92 + 4 * c.items.length;
  const b = new Uint8Array(size);
  const v = new DataView(b.buffer);
  let o = 0;
  b[o] = c.type; o += 1;
  v.setUint32(o, c.charID, true); o += 4;
  v.setUint32(o, c.charID2, true); o += 4;
  writeFixed(b, o, c.gameID, 15); o += 15;
  v.setUint32(o, c.bodyID, true); o += 4;
  v.setUint32(o, c.charType, true); o += 4;
  v.setUint32(o, c.height, true); o += 4;
  v.setUint32(o, c.v145, true); o += 4;
  v.setUint32(o, c.v162, true); o += 4;
  v.setInt32(o, c.miniGameState, true); o += 4;
  v.setInt32(o, c.teamID, true); o += 4;
  v.setUint32(o, c.items.length, true); o += 4;
  for (const id of c.items) { v.setUint32(o, id, true); o += 4; }
  v.setUint32(o, c.count2, true); o += 4;
  v.setUint32(o, c.id2, true); o += 4;
  v.setFloat32(o, c.x, true); o += 4;
  v.setFloat32(o, c.y, true); o += 4;
  v.setFloat32(o, c.z, true); o += 4;
  v.setUint32(o, c.dir, true); o += 4;          // 整數度數
  v.setFloat32(o, c.rotate, true); o += 4;
  v.setUint32(o, c.anim, true); o += 4;
  v.setUint32(o, c.animFlag, true); o += 4;
  return b;
}
```

### 11.4 `type == 2` 的另一套格式（`sub_A70990`）

`type == 2` 時整個 payload 交給 `sub_A70990`，那是迷你遊戲的「角色加入」封包，
欄位完全不同（**[?]** 尚未還原）。**伺服器請永遠送 `type = 0` 或 `1`。**

## 12. `opcode 9143` — NPCMoveEnd

**handler**：`sub_A71550`
字串：`ProcessTCPPacket_NPCMoveEnd  iNPCID:%d Rotate:%f`

```text
i32 iNPCID; f32 rotate;
```
**[C]**（由 log 格式推得，未驗證 offset）。

## 13. `opcode 9142` — NPCMove

**handler**：`sub_A71950`
字串：`ProcessTCPPacket_NPCMove  iDir:%d Rotate:%f`
```text
i32 iNPCID?; i32 iDir; f32 rotate;
```
**[C]**

---

## 14. 聊天（S2C）：`opcode 9157` / `9158`

**handler**：`sub_A68BA0` / `sub_A68E50`
字串：`T_MSG_CHAT_001`、格式 `(%s>%s:) %s`

```text
(%s>%s:) %s  →  (俱樂部>暱稱:) 訊息
```
**[C]** payload 應為 3 個 NUL 終止字串（公會名、角色名、訊息）。

---

## 15. `opcode 15008–15021` — 任務（Quest）

| opcode | handler | 語意 |
|---|---|---|
| 15008 | `sub_A6F3E0` | 任務清單/狀態 **[?]** |
| 15010 | `sub_A70070`（與 9450、12002 共用） | → `sub_5ECE70` 轉發 |
| 15012 | `sub_A6FAA0` | `T_MSG_QUEST_12` |
| 15014 | `sub_A6EDE0` | |
| 15016 | `sub_A6EBF0` | |
| 15021 | `sub_A701B0` | **[cheat] Quest Cheat Failed/OK** — 客戶端會驗證任務進度是否被作弊 |

> **15021 是伺服器必須正確計算的封包**：客戶端有反作弊檢查，
> 若伺服器亂填任務進度，客戶端會顯示 `[cheat] Quest Cheat Failed!!`（**[B]** 字串）。

---

## 16. `opcode 32108 / 32110 / 32112 / 32114` — 系統訊息

全部「轉發」到 InterfaceLayer。**[?]** 語意未確認。
`32114` 與 `40001`（C2S）號碼接近，可能是成對的請求/回應。

---

## 17. 迷你遊戲群（`9230–9362`）★ 本輪全部還原

迷你遊戲全部走 `CInterfaceLayer_VSLobbyMiniGame`（UI 層常常是 child **65**），
`sub_A74C80()` 回傳一個含「目前迷你遊戲編號」的單例（`+4` = gameID、`+8` = state）。

### 17.1 還原方法（重要 —— 給後續維護者）

這一群 handler 的 Hex-Rays 輸出**完全看不出欄位**（`Src = a2` 之後幾乎都被摺疊掉），
唯一可靠的方式是讀 **`call 0xFE0CC4`（`CPacketDecomposer::Read`）的呼叫點**。
每個讀取都長這樣：

```asm
push  $0x4              ; ← 讀幾個 byte
mov   -0x4(%ebp),%ecx   ; Src
push  %ecx
lea   -0x10(%ebp),%edx  ; 目的地
push  %edx
call  0xFE0CC4
add   $0xc,%esp
mov   -0x4(%ebp),%eax
add   $0x4,%eax         ; ← 游標推進（位元組）
mov   %eax,-0x4(%ebp)
```

工具：`python3 tools/mg_fields.py`（全表）、`python3 tools/mg_fields.py 0x00A64670`（單一）、
`python3 tools/mg_fields.py --check`（把工具結果對照下表的人工確認值，不一致就 exit 1）。

> **[A] 陷阱**：`add $0xN` 是**位元組**加法，不是指標縮放。
> `tools/walker.py` 會把 `a2 + 4`（`int *`）算成 +16，對這一群完全失效。
> 反過來，**沒有 `add` 的讀取要特別小心**：它可能落在不被執行的分支裡。

### 17.2 長度總表

| opcode | handler | 長度 | 讀取序列 |
|---|---|---:|---|
| **9230** | `sub_A64E90` | **6** | `u32 gameID`(0) + `u16`(4) |
| **9233** | `sub_A64710` | **12** | `u32`(0) `u16`(4) `u32`(6) `u16`(10) |
| **9235** | `sub_A65900` | **6** | `u32`(0) + `u16`(4) |
| **9237** | `sub_A65600` | **6** | `u32`(0) + `u16`(4) |
| **9239** | `sub_A65220` | **4** | `u32`(0) |
| **9240** | `sub_A65470` | **4** | `u32`(0) |
| **9242** | `sub_A64670` | **2** | `u16`(0) |
| **9250** | `sub_A652C0` | **4** | `u32`(0) |
| **9254** | `sub_A64480` | **4** | `u32`(0) |
| **9256** | `sub_A65B60` | **0** | 只設 `this+100 = 1` |
| **9259** | `sub_A642D0` | **12** | `u32`(0) `u32`(4) `u32`(8) |
| **9261** | `sub_A62C20` | **4 + 27×count** | `u32 count`；每筆 `u32`(0) `u32`(4) `u32`(8) `char[15]`(12) |
| **9263** | `sub_A62DB0` | **34** | `char[15]`(0) `char[15]`(15) `u32`(30) |
| **9265** | `sub_A62D50` | **4** | `u32`(0) |
| **9267** | `sub_A6DB20` | **8** | `u32`(0) `u32`(4) |
| **9269** | `sub_A62B70` | **4** | `u32`(0) |
| **9271** | `sub_A63450` | **8** | `u32`(0) `u32`(4) |
| **9273** | `sub_A63410` | **4** | `u32`(0)（`a1 + 4` 直接當游標，沒有第二個欄位） |
| **9310** | `sub_A63EB0` | **4** | `u32`(0) |
| **9311** | `sub_A64160` | **305** | `u32`(0) + `char[301]`(4) |
| **9312** | `sub_A63D90` | **1** | `u8`(0) |
| **9313** | `sub_A64010` | **8** | `u32`(0) `u32`(4) |
| **9314** | `sub_A63F70` | **4** | `u32`(0) |
| **9316** | `sub_A63880` | **4** | `u32`(0) |
| **9317** | `sub_A63930` | **8** | `u32`(0) `u32`(4) |
| **9318** | `sub_A635B0` | **16** | `u32`(0..12) ×4 |
| **9322** | `sub_A6D930` | **0** | 純 UI |
| **9326** | `sub_A6DC20` | **4** | `u32`(0) |
| **9327** | `sub_A6D6C0` | **8** | `u32`(0) `u32`(4) |
| **9330** | `sub_A62EB0` | **8** | `u32`(0) `u32`(4) |
| **9332** | `sub_A63340` | **12** | `u32`(0) `u32`(4) `u32`(8) |
| **9334** | `sub_A62F60` | **8** | `u32`(0) `u32`(4) |
| **9338** | `sub_A6DD90` | **8** | `u32`(0) `u32`(4) |
| **9346** | `sub_A639D0` | **8** | `u32`(0) `u32`(4) |
| **9348** | `sub_A63C70` | **4** | `u32`(0) |
| **9350** | `sub_A62A40` | **4** | `u32`(0) |
| **9351** | `sub_A62AC0` | **12** | `u32`(0..8) ×3 |
| **9352** | `sub_A625E0` | **4 + 15×n + 8** | `u32 n`；`n` 個 `char[15]`；再 `u32` `u32` |

> 總計 **39 個** handler。`9256` / `9322` **payload 完全不讀**（`a2`/`a3` 未使用）。

### 17.3 語意（**[A]** 只到「哪個欄位」為止，**[C]** 才是猜的）

已由程式內字串或 UI 呼叫確定：

| opcode | 語意 [A] | 證據 |
|---|---|---|
| 9230 | 設定 **gameID**（`*(A74C80()+4) = v`）並呼叫 `sub_ADFC40(.,gameID-1)` | 直接寫入單例 |
| 9233 | `u32` 是 **stage/結果類型**；`u16@4`、`u32@6`、`u16@10` 走 `T_MSG_VL_MINIGAME_004/007/009/012/013/014/016/017/054` 的訊息分支 | `switch` 對 `u32` |
| 9235 / 9237 | 依 `u32` + `u16` 挑訊息（`005/009/012/014` 與 `004/007/009/012/014`） | 同上 |
| 9239 | `u32 != 1` 時顯示 `T_MSG_VL_MINIGAME_010` | 條件式 |
| 9250 | **ChangeState: %d**；指派給 `sub_A74D10()+24` 前的狀態機 | 除錯字串 |
| 9254 | `u32 0` → 清畫面；`1` → `T_MSG_VL_MINIGAME_002`；`2` → 顯示 `byte_10B116C` | 分支 |
| 9259 | **StageInfo**：`iMyMiniGameState`(0)、`iCurUserNum`(8)、`u32`(4) | `"StageInfo:iMyMiniGameState %d iCurUserNum %d"` |
| 9261 | **名單**：`count` 筆 `{u32, u32, u32, char[15]}` → `sub_AE6440(...)` | 迴圈 |
| 9263 | **Touch/Caught**：兩個 `char[15]` 名字 + `u32` → `sub_AE65A0` | `"Touch: %s, Caught: %s"` |
| 9267 | `u32 charID` + `u32 毫秒`（`/1000.0` 轉秒）→ `sub_ADF140` | 除以 1000 |
| 9269 | **Runaway_Result: %d** → `sub_AE1710(.,v)` | 除錯字串 |
| 9310 | **RoundDetailState: %d** → `sub_A74D10()+24`、`sub_AE2EF0` | 除錯字串 |
| 9311 | `u32` + **`char[301]`**（題目字串，`"%d.%s"` 組成）→ `sub_AE3C90` | `memcpy 0x12D` |
| 9312 | **Answer O / Answer X**：`u8 0` = X、`1` = O → `sub_AE4210/3D40/3120` | 除錯字串 |
| 9313 | **QuestionResult**：`iResult`(0)、`iResultType`(4) → `sub_AE3D40` | 除錯字串 |
| 9314 | `u32 <= 5` → `sub_AE49C0`，並 `sub_55F230(.,47,0)` | 條件式 |
| 9316 | `u32` 0…2 → 設定 `A74D10()+24 = 4`、`sub_AE2A80(8/9)`、`sub_AE46B0` | 分支 |
| 9317 | `u32`(0) `u32`(4) → `sub_AE4650` | |
| 9318 | 4 個 `u32` → 依 `@4` 選 `T_MSG_VL_MINIGAME_016/017/018` | `switch` |
| 9327 | `u32`(0) `u32`(4) → `sub_AE0BF0(A74C80(), v4, v0)` | |
| 9330 / 9332 | `u32` 旗標 → `sub_AE4650(.,v0,v1,1/2)` | 分支 |
| 9334 | **CaughtCount total/now**：`u32`(0) `u32`(4) | 除錯字串 |
| 9338 | `u32 charID`(0) + `u32`(4) → 寫入 `player+2628` | |
| 9346 | **獎勵**：`u32 類型`(0) `u32 數量`(4)；`1`→`REWORD_02`+`[624]`、`2`→`REWORD_03`+`[625]`、`4`→`REWORD_01` | 字串 + 累加 |
| 9348 | `u32` → `T_MSG_VL_MINIGAME_REWORD_04` | 字串 |
| 9350 | `u32 == 1` → `sub_AB0D90(.,0/1,1)`（開關面版） | 分支 |
| 9351 | 3 個 `u32` → `sub_AE2370` | |
| 9352 | **玩家清單**：`u32 n`（>5 夾到 5）+ `n×char[15]` + 2 個 `u32` | 迴圈 + `strcat` |

### 17.4 實作建議

伺服器重寫迷你遊戲時，**不必 39 個都實作**。真正會讓客戶端動起來的是：

```text
9230 (gameID) → 9259 (StageInfo) → 9261 (名單) → 9250 (ChangeState)
   → 9310 (RoundDetail) → 9312 (Answer O/X) → 9313 (QuestionResult)
   → 9334 (CaughtCount) → 9263 (Touch/Caught) → 9346/9348 (獎勵) → 9254 (結束)
```

其餘多為 UI 細節或除錯同步。**[?]** 各 `u32` 的**數值列舉**（例如 `9250` 的 state 有幾種）
尚未從 UI 層反推，這是本節唯一未解的部分；長度與欄位型別都已確定。

### 17.5 C2S 對應（**[A]**）

| opcode | 發送點 | 長度 | 觸發 |
|---|---|---:|---|
| **9232** | `CInterfaceLayer_VSLobbyMiniGame::sub_AE59F0` | **0** | `button_minigame_join` |
| **9315** | 同上 | **0** | `button_giveup` |
| **9257** | `CLogicLayer_VSLobby::sub_A5E4E0` | **0** | 每 frame，`this+100` 為 1 時送一次然後清零（＝**「我準備好了」**，對應 S2C `9256`） |
| 9236 / 9238 | `sub_AE57C0` / `sub_AE5710` | 0 | |
| 9234 / 9270 | `sub_AE5870` / `sub_A634E0` | 4 | `u32` |
| 9320 / 9323 / 9362 | `sub_A6D880` / `sub_A6DA70` / `sub_AB20C0` | 0 | |
| 9340 | `sub_A6D360` | 4 | `float`（`*(this+29) * 1000`） |
| 9300 | `sub_5FCAE0` | 4 | `char[15]` 名稱解析出的 id |

> **[A]** 全部由 `sub_C6E600(op, size, buf)` 的 `size` 引數確定。
> `size` 用「`&buf_end - &buf_start`」形式表示的已逐一換算。

---

## 18. 一覽：已確定 payload 長度的 S2C 封包

| opcode | 長度 | 說明 |
|---|---|---|
| 1024 | 4 | `i32 result` |
| 6007 | `8 + 78×count` | 見 §4 |
| 6336 / 6348 / 6350 | 15 | 好友：只有 ID，見 §6 |
| 6331 | 16（`eventType≠1`）／ **27**（`eventType==1`） | 好友事件，見 §6 |
| 6344 / 6346 | 16（`isOn≠2`）／ **17**（`isOn==2`） | 好友狀態，見 §6 |
| 6039 | `1 + 2 + n` | `n` 由 UI 元件決定，見 §6 |
| 6009 | 35（`type==0` 或一般錯誤）/ 39（`type` 為 -5 或 -4）/ 236（`type==-41`） | 見 §5 |
| 6082 | **0**（payload 完全不被讀取） | 見 §7 |
| 6140 | `20 + 4×count` | 見 §8 |
| 9111 | `92 + 4×count` | 見 §11 |
| 9132 | 38 | 見 `10-lobby-s2c.md` §2.2 |
| 8304 | 12 | 3 × `i32` |
| 9101 | 8 | `i32 unused, i32 seasonId` |
| 9230–9362（39 個） | 見 §17 | 迷你遊戲，長度 0–305 |
| 12 | 0 | 金鑰確認 |
| 5 | 0 | 內部斷線事件 |

其餘皆為**可變長度**，格式見各節。

---

## 19. 尚未還原的 S2C handler（依重要性排序）

實作伺服器前**必須**優先補齊：

1. `6039` 好友清單的「清單本體」格式（在 UI 元件 `sub_87BE80` 一族內）★
2. Quest 群 (15008–15021) ★
3. `9132` 的 `type == 2` 分支（`sub_A71630`）★
4. `9111` 的 `type == 2` 分支（`sub_A70990`）★

> 已完整還原、不再列於此：`9111`（§11）、`9132`（`10` §2.2）、`6009`（§5）、
> **`6007`（§4）**、**`6082`（§7）**、**`6140`（§8）**、**好友 7 個（§6）**、
> **迷你遊戲 39 個（§17）**。

工具：`python3 tools/callers.py sub_XXXXXX 30` 可列出某函式內所有 `sub_C6F0E0` 等讀取呼叫的上下文。
