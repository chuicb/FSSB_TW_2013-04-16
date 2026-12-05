# 第 13 章：房間畫面的三支封包 —— 3006、3008、3012

> 第 12 章給出四個 handler 的位址，但沒解內容。
> 這一章把 `3006`、`3008`、`3012` 三支解完（`3004` 見 13.5）。

---

## 13.1 3006（`sub_707E00`）：房間狀態，12 bytes

機器碼前段三次 `push 4` + `add ≤,4`：

```
0x707E23  push 4 / call memcpy / add 4      -> v30
0x707E3E  push 4 / call memcpy / add 4      -> v32
0x707E59  push 4 / call memcpy / add 4      -> v31
```

| 位移 | 大小 | 名稱 | handler 變數 |
|---|---|---|---|
| 0 | 4 | mode | `v30` |
| 4 | 4 | arg | `v32` |
| 8 | 4 | **code** | `v31` |

`code` 是主角，被檢查三次：

```c
if ( v30 != 0 ) {
    if ( v30 == 1 && v31 == 0 )  view = 5;       // sub_805F10(v24, 5)
}
else if ( v31 == 0 ) {
    *(this + 4824) = 1;
    view = 0;                                    // sub_805F10(v24, 0)
}
switch ( v31 ) {
  case -20:  訊息 "T_MSG_TOURNAMENT_014"
  case -21:  訊息 "T_MSG_MATCH_072"
  case -31:  訊息 sub_5E0D90(sub_603800(), 0)
}
```

**`-20` / `-21` / `-31` 這三個 arm 直接 `return`** ⇒ 它們是終止分支：
payload 只是一組錯誤碼，客戶端顯示訊息就結束，不會去切畫面。

其餘的落到上面那段 `sub_805F10`。

### `sub_805F10` 是什麼

```c
*(_DWORD *)(this + 1228) = a2;          // ← 畫面 id
if (... && *(this + 1228) == 4) {
    sub_835EC0(this, "button_change_pass", 0);
    sub_835EC0(this, "textinput_roompass", 0);
}
if (1228 > 0 && 1228 <= 2) *(this + 1853) = 0;
```

它把 `a2` 存進 `this+1228`，並用它決定要不要顯示
**「變更密碼」按鈕**和**「房間密碼」輸入框**。

⇒ **`3006` 的 `mode`/`code` 決定房間畫面要切到哪個子畫面。**

---

## 13.2 3008（`sub_7083E0`）：房間錯誤／狀態，16 bytes

機器碼四次 `push 4`：

| 位移 | 大小 | 名稱 | handler 變數 |
|---|---|---|---|
| 0 | 4 | mode | `v48` |
| 4 | 4 | arg | `v49` |
| 8 | 4 | **code** | `v51` |
| 12 | 4 | **status** | `v50` |

比 3006 多一個 dword，因為多了一層衛哨。

### 五個終止訊息碼（`status != 0` 才顯示）

| code | 訊息 |
|---|---|
| -2 | `T_MSG_MATCH_027` |
| -5 | `T_MSG_MATCH_037` |
| -6 | `T_MSG_MATCH_053` |
| -20 | `T_MSG_TOURNAMENT_014` |
| -21 | `T_MSG_MATCH_072` |
| -31 | `sub_5E0D90(sub_603800(), 0)` |

⇒ **`-20`/`-21`/`-31` 和 3006 共用**，這是同一組錯誤碼的兩個入口。

### 進入房間的成功路徑

```c
if ( v51 == 1 && v50 == -1 )
```

⇒ **`status == 1 && code == -1`** 就是「你進到房間了」。
它依 `mode` 取介面槽 18 或 19，並叫 `sub_784EB0(slot, 41, 1)`。

### 其餘：切換房間列表的篩選

```c
if (this+161 == 1) -> sub_714170(this, 5, 0, 1);  radio 0
if (this+161 == 2) -> sub_713560(this, 9, 0, 1);  radio 2
otherwise          -> sub_713B10(this, 1, 0, 1);  radio 1
```

涉及的 widget 名字直接寫在程式裡：`button_Filter_new`、
`button_roomview_radio`。

---

## 13.3 3012（`sub_70CD10`）：單一房間的詳情，三種 layout

### 先檢查兩個旗標

```c
0x70CD33  movzx ecx, byte [eax + 0x298]
0x70CD3A  test  ecx, ecx
0x70CD3C  je    0x70CD4E              ; 0 才繼續
0x70CD44  call  sub_5E9130            ; 否則直接跳過整個 body

0x70CD54  movzx eax, byte [edx + 0x299]
0x70CD5B  test  eax, eax
0x70CD5D  je    0x70CD64
0x70CD5F  jmp   0x70D186              ; 也是跳過
```

⇒ **`3012` 的內容會依大廳狀態被完全忽略**，這在別的封包沒見過。

### 三個 layout

`v21`（offset 0）是判別子：

| v21 | 結構 | 長度 |
|---|---|---|
| **0** | 8B 標頭 + 15B 區塊 + 4B dword | **23** |
| **1** | 8B 標頭 + 33B 名稱 + 4B dword + 2B word + 5×(2B+2B) | **63** |
| **2** | 同 v21=0（只差判別子） | **23** |

長度全部從 `push` 常數直接讀出：

```
v21==0:  push 0xF (15)  -> v24  ;  push 4 -> v22[0]
v21==1:  push 0x21(33)  -> v24[10] ; push 4 -> v23 ; push 2 -> v24[8]
         迴圈 5 次：push 2 -> v24[i+28] ; push 2 -> v22[1] 的低/高半
v21==2:  push 0xF (15)  -> v24  ;  push 4 -> v22[0]     （同 0）
```

**v21=1 的完整 layout**

| 位移 | 大小 | 意義 |
|---|---|---|
| 0 | 4 | v21 = 1 |
| 4 | **33** | **房間名稱** |
| 37 | 4 | `v23` |
| 41 | 2 | `v24[8]`（word） |
| 43 | 4 | `i=0` 的 (word, word) |
| 47 | 4 | `i=1` |
| 51 | 4 | `i=2` |
| 55 | 4 | `i=3` |
| 59 | 4 | `i=4` |

### 收尾的兩個分支

```c
if ( byte_11B13FF == 0 ) {
    slot = 介面(22);
    組 39 bytes：名稱(33) + dword + word
    再補 5 組 (word, word) 10 bytes
    slot->vtable[160](slot, 0, record, 長度);
} else {
    slot = 介面(19);
    sprintf(Buffer, T_MSG_MATCH_003, ...);
    sub_784FF0(slot, Buffer, 0,0,0);
    sub_784EB0(slot, 6, 1);
    sub_7855F0(slot, this, 3, v22[0], v21);
}
```

注意 `vtable[160]` 收到的是 **39 + 20 = 59 bytes**，
比 payload 的 63 小 —— 因為它是**組好的 UI 記錄**，不是 wire 格式。

---

## 13.4 三者的角色

| 封包 | 大小 | 角色 | 關鍵證據 |
|---|---|---|---|
| **3006** | 12 | 切換房間子畫面 | `sub_805F10` 寫 `this+1228`，控制「變更密碼」按鈕 |
| **3008** | 16 | 房間錯誤／進入成功／篩選 | `status==1 && code==-1` 是進房；其餘切 radio |
| **3012** | 23 / 63 | 單一房間的詳情 | 33B 名稱 + 5 組配對 |

`3006` 和 `3008` 共用 `-20`/`-21`/`-31` 三個訊息碼 ⇒ 它們是
**同一組伺服器回應的兩種粒度**：`3006` 只帶狀態，`3008` 額外帶一個
`status` 來決定要不要顯示訊息。

---

## 13.5 仍然未解

1. **`3004`（`sub_5FFB60`）** —— 結構完全不同：它先讀 **4 bytes
   `v9`** 當判別子，然後把**整個 payload**（含 4 bytes 標頭）轉發給
   `vtable[160]`：

   ```c
   v3 = memcpy(&v9, a2, sizeof(v9));       // 前 4 bytes
   Src = a2 + 4;
   switch (v9) {
     case 0: case 1: case 4: case 10: case 11:
       v11->vtable[160](v11, 1, a2, a3);   // ← a2 是原始指標！
     case 14:
       if (...) v11->vtable[160](v11, 1, a2, a3);
   }
   ```

   ⇒ **`3004` 是「透傳」封包**，格式由介面 23 決定。
   判別子值域：`{0,1,4,10,11,14}` 轉發，`{2,3,5,6,7,8,9,12,13}` 忽略。

2. `3012` 的 15 bytes 區塊（`v21=0/2`）和 5 組配對的語意。
3. `byte_11B13FF` 是什麼開關（決定 `3012` 走介面 22 還是 19）。
4. `sub_719430`（送 3460 的那個 handler）對應哪個封包 id ——
   它是 `sub_709E00` 的孿生函式，還沒找到 `cmp`。

---

## 13.6 檔案

| 路徑 | 內容 |
|---|---|
| `server/fssb/room_status.py` | 3006 / 3008 的模型 |
| `server/fssb/room_detail.py` | 3012 的三種 layout |
| `analysis/13_room_status.md` | 本章 |
