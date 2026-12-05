# 第 15 章：派發表的重大修正 —— byte 重映射表

> 這一章推翻第 7、12 章的**派發數量**，並找出一個會讓整個封包帳本失真的解碼錯誤。

---

## 15.1 舊解碼錯在哪

第 7、12 章把跳表當成「索引 = id」來讀。實際上 `sub_6F4690` 的每個
switch block 都長這樣：

```asm
mov  edx, dword ptr [ebp - 0x20]      ; id
sub  edx, 0x1781                      ; 扣掉基準
mov  dword ptr [ebp - 0x20], edx
cmp  dword ptr [ebp - 0x20], 0xCB     ; 範圍閘門
ja   0x6F5469                         ; 超出 → default
mov  eax, dword ptr [ebp - 0x20]
movzx ecx, byte ptr [eax + 0x6F54AC]  ; ★ BYTE 重映射表
jmp  dword ptr [ecx*4 + 0x6F5470]     ; 指標表
```

**關鍵**：`ecx` **不是 id**，而是從 `0x6F54AC + (id - 基準)` 讀出的
**一個 byte**。

而 byte table 裡有很多項等於 **10**，指向 `0x6F5469` —— 那是函式尾端，
意思是**「這個 id 根本沒有 case」**。

舊解碼直接拿指標表的第 N 項當 id N 的 arm，於是**把空隙當成了 case**。

---

## 15.2 四個 block 的完整參數

| 指標表 | byte 表 | 閘門 | 基準 id | 實際 id 數 |
|---|---|---|---|---|
| `0x6F5470` | `0x6F54AC` | `0xCB` | **6017** | 14 |
| `0x6F5578` | `0x6F55C4` | `0x77` | **6302** | 18 |
| `0x6F563C` | `0x6F5668` | `0xAA` | **6726** | 10 |
| `0x6F5714` | `0x6F5730` | `0x4F` | **8002** | 6 |
| | | | **合計** | **48** |

以 `0x6F563C` 為例，前 12 個索引的 byte 值：

```
idx 0  -> byte 0  -> arm 0x6F4FA9      (id 6726)
idx 1  -> byte 10 -> DEFAULT           ← 6727 沒有 case
idx 2  -> byte 1  -> arm 0x6F4FBF      (id 6728)
idx 3  -> byte 10 -> DEFAULT           ← 6729 沒有 case
idx 4  -> byte 2  -> arm 0x6F4FD5      (id 6730)
idx 5..9 -> byte 10 -> DEFAULT
idx 10 -> byte 3  -> arm 0x6F4F67      (id 6736)
idx 11 -> byte 10 -> DEFAULT
```

⇒ 這個 block 的閘門是 0xAA（171），但**只有 10 個 id 真的有 case**。
剩下 161 個都是空隙。

---

## 15.3 修正後的數字

| 項目 | 舊（第 7/12 章） | **新（正確）** |
|---|---|---|
| `sub_6F4690` 跳表 id | 48 | **48** |
| `sub_6F4690` 內聯 id | 52 | **48** |
| `sub_6F4690` 合計 | 100 | **96** |
| 幽靈 id | 79、119、170、203（不存在） | **已排除** |

**79 / 119 / 170 / 203 是假的**：
- 沒有任何 block 的範圍包含它們（最小基準是 6017）
- 也沒有任何 `cmp` 比較它們
- 舊解碼把它們標成「內聯 arm」，但它們的 arm 位址 `0x6F5358`
  實際屬於 base `0x1781` block 的某個索引

---

## 15.4 6077 vs 7077 —— 一個容易混淆的案例

| 封包 | 十六進位 | 路徑 | handler |
|---|---|---|---|
| **6077** | `0x17BD` | **跳表**（base 6017，第 60 項） | **`sub_71A0B0`** |
| **7077** | `0x1BA5` | **內聯** `cmp 0x1BA5 / je 0x6F51E5` | **`sub_6F7270`** |

> **注意**：`0x1BA5` = 7077，**不是** 6077。這兩個 id 很容易在
> 人工核對時搞混。

6077 在整支函式裡**找不到任何 `cmp ...,0x17BD`**，純粹靠跳表；
7077 則相反，純粹靠內聯 `je`。

第 8 章早已記錄「6077 → `sub_71A0B0`」並用 unicorn 驗證過，
與新解碼**一致**。

---

## 15.5 內聯 arm 的兩個陷阱

### (1) 比較會出現兩次

```
6F4716  cmp [ebp-0x20], 0xBBA
6F471D  jg  0x6F474B          ← 範圍分支
6F471F  cmp [ebp-0x20], 0xBBA  ← 同一 id 再比較一次
6F4726  je  0x6F4B29
```

找 `je` 的視窗必須跨越中間的 `jg`，否則會漏掉。

### (2) 線性反組譯必須從函式入口起跑

從 `0x6F4728` 這種位址起跑會落在指令中間（`std` / `add eax,[eax]`），
之後每個 `cmp` 都解錯。`dispatch_precise.py` 用
`linear(0x6F4690, 0x6F58BA)` 從入口一次掃完 1588 條指令，沒有壞解碼。

---

## 15.6 8 個透過 vtable 呼叫的 arm

96 個 id 裡有 8 個**不是直接呼叫函式**，而是從 layer 物件取方法指標：

```asm
mov edx, dword ptr [ebp - 0x1C]   ; this
mov eax, dword ptr [edx]          ; vtable
mov edx, dword ptr [eax + 0xC0]   ; slot
call edx
```

| id | vtable slot |
|---|---|
| 5202 | `+0xC0` |
| 6030 | `+0x5C`（`this+0x90` 物件） |
| 6084 | `+0xC4` |
| 6420 | `+0xB0` |
| 6421 | `+0xB4` |
| 6835 | `+0x5C`（`this+0x90` 物件） |
| 7112 | `+0x2C`（`this+0x90` 物件） |
| 8281 | `+0xE0` |

⇒ 這 8 個的實際處理函式**要等解出物件的 vtable** 才能確定。

---

## 15.7 `sub_5ECE70` 仍未解

它有 3 張跳表（`0x5ED760`、`0x5ED830`、`0x5ED8D8`），但
**沒有 byte 重映射表** —— 我的掃描器找不到 `movzx ecx, byte [eax+...]`。

可能是：
1. 用不同的表格形式（例如 `cmp` 階梯）
2. 或根本沒被呼叫（疑似死碼）

⬜ **未解**。不影響目前帳本，因為所有已解封包都在 `sub_6F4690`。

---

## 15.8 對帳本的影響

| 影響 | 說明 |
|---|---|
| **總數 158 → 96** | 少了 62 個幽靈 id |
| **79/119/170/203 移除** | 從來不存在 |
| **6077 不變** | 仍是 `sub_71A0B0` ✅ |
| **已解封包全部不受影響** | 3002/3004/3006/3008/3012/3451/3461/6011 都是內聯，位置與 handler 都沒變 |
| **`lobby_ids.py` 重寫** | 改由 `build_precise_ids.py` 產生 |

**重要**：已經實作進伺服器的封包（6011、6077、3002、6167、7415、3450）
**完全沒有受到這個錯誤影響**，因為它們的 handler 位址是靠獨立途徑
確認的（unicorn 執行驗證）。

---

## 15.9 工具

```bash
python3 analysis/dispatch_precise.py    # 解出 96 個 id + 4 個 block 參數
python3 analysis/build_precise_ids.py   # 重新產生 lobby_ids.py
```

| 檔案 | 內容 |
|---|---|
| `analysis/dispatch_precise.py` | byte 重映射表的正確解碼器 |
| `analysis/dispatch_precise.json` | 96 個 id 的 arm / handler / vslot |
| `analysis/build_precise_ids.py` | 產生 `server/fssb/lobby_ids.py` |

**舊工具**（`dispatch_table.py`、`inline_cases.py`）的跳表部分**已作廢**，
但 `case_arms()`（從反編譯碼抓 `case N:`）仍有參考價值。
