# 第 5 章：Payload 的兩條通用慣例

> 這一章解決一個會讓所有封包「差一兩個 byte」的陷阱。
> 內容由直接執行 `sub_A30000`（封包 1101 的 composer）驗證。

---

## 5.1 字串長度包含結尾的 `\0`

客戶端寫字串的標準樣式（`sub_A30000` 是典型）：

```c
if ( dword_11B6CF0 != 0 )  v2 = dword_11B6CF0 - 1;   // = strlen
else                       v2 = 0;
sub_C6F740((int)v4, v2);        // ！！注意：這裡寫的是 strlen，不是 strlen+1
sub_C6F530((int)v4, dword_11B6CEC, v2);
```

但記憶體裡 `dword_11B6CF0` 存的是 **`strlen + 1`**（C string 的實際佔用），
所以 `v2 = strlen`，而 `sub_C6F530(ptr, v2)` 又把它當長度……

**實測結果（`server/tests/test_player_info.py`）**：

```
name = "TestPlayer" (10 chars)

實際送出的位元組：
  07 00 00 00             a = 7
  0b 00 00 00             長度 = 11   ← strlen + 1
  54 65 73 74 50 6c 61 79 65 72 00   "TestPlayer\0"
  0b 00 00 00             b = 11
  ...
```

⇒ **線路上的字串長度欄位 = `strlen + 1`，並且一定帶著結尾的 `\0`。**

以「火影忍者」為例（Big5 = 8 bytes）：

```
09 00 00 00  a4 f5 bc 76 a7 d4 aa cc 00
└─ 9 ────┘  └──────── 8 bytes ──────┘ └ 結尾 \0
```

讀取端對應的做法是 `buf[pos:pos+len].split(b'\0')[0]`。

> **★ 陷阱**：若用 `strlen` 而非 `strlen+1` 寫入，之後每一個欄位都會錯位，
> 而 checksum 仍然是對的——症狀是「封包被接受但數值全錯」。

---

## 5.2 Composer 的 writer 寬度表（★ 重要更正）

`analysis/composer_fields.py` 的 WIDTH 表是對的，但很容易誤讀。
實際寬度由「游標增量」決定，可靠 capstone 反組譯確認：

| writer | 游標增量 | 型別 |
|---|---|---|
| `sub_C6F530` | 參數 | bytes |
| `sub_C6F580` / `C6F5C0` / `C6F600` | **2** | u16 |
| `sub_C6F640` / `C6F680` / `C6F8C0` | **1** | u8 |
| `sub_C6F6C0` / `C6F700` / **`C6F740`** / `C6F780` / `C6F7C0` / **`C6F800`** | **4** | u32 |
| `sub_C6F840` / `C6F880` | **4** | f32 |

**⇒ 名稱很有誤導性：`sub_C6F800` 是 u32，不是 u8。**
（早期我曾以為它是 u8，導致 1101 的模型偏移 3 bytes。）

驗證方式：

```python
# 反組譯後找 cursor 的 add 常數
add  dword ptr [eax + 0x4004], 4     # u32 / f32
add  dword ptr [eax + 0x4004], 2     # u16
add  dword ptr [eax + 0x4004], 1     # u8
```

---

## 5.3 雙向封包的對稱性驗證法

要確定一個封包 ID 的格式，最強的方法是找到**配對的 composer 與 reader**：

| 方向 | 函式 | 讀寫 API |
|---|---|---|
| C→S | composer `sub_A30000` | `sub_C6F780`(u32) `sub_C6F530`(bytes) … |
| S→C | reader `sub_A4DA90` | `sub_C6F1A0`(u32) `sub_C6F080`(bytes) … |

兩者由完全獨立的程式碼實作，但若型別序列一致，就幾乎可以確定格式。

封包 1101 的配對結果：

```
composer sub_A30000 : u32,u32,bytes,u32,u32,u32,u32,f32,u32,(u32,bytes)*n,u32
reader   sub_A4DA90 : u32,u32,bytes,u32,u32,u32,u32,f32,u32,(u32,bytes)*n,u32
                                    ↑ 完全一致
```

並且用真實機器碼比對 4 組樣本（含中文、空字串、多技能），**位元組完全相同**。

---

## 5.4 已完成的封包模型

| 封包 | 檔案 | 驗證 |
|---|---|---|
| 1101 玩家資訊 | `server/fssb/player_info.py` | ★ 真實 composer 4/4 位元組相同 |

`PlayerInfo` 欄位語意（由 `sub_A4DA90` 寫回的玩家結構反推）：

| 欄位 | 型別 | 寫回位置 | 推測語意 |
|---|---|---|---|
| `a` | u32 | `+0` | 玩家 ID |
| `name` | bytes | `+16` | 名稱（`%s`） |
| `b` | u32 | `+8` | 未知 |
| `c` | u32 | `+40` | SP / 經驗值 |
| `d` | u32 | `+44` | BP / 點數 |
| `e` | u32 | `+48`(f32) | 未知 |
| `f` | f32 | — | 未知 |
| `skills` | bytes[] | `+52+12i` | 技能名稱列表 |
| `g` | u32 | `+4` | 未知 |
