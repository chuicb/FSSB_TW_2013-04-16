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

---

## 5.5 自動化：schema 驅動的編解碼

有了 §5.1/§5.2 的慣例，加上第 3/4 章的欄位表，可以讓伺服器**不需要手寫每個封包**。

### 產生 schema

```sh
python3 analysis/find_pairs.py        # 找 composer/reader 配對 → pairs.json
python3 server/tools/gen_schemas.py   # 產生 server/fssb/schemas.py
```

`gen_schemas.py` 把抽取器的「平鋪型別序列」轉成無歧義的 **field script**：

| token | 意義 | 位元組 |
|---|---|---|
| `u8` `i8` | 純量 | 1 |
| `u16` | 純量 | 2 |
| `u32` `f32` | 純量 | 4 |
| `bytes` | 一個長度前綴字串 | `4 + strlen+1` |
| `nbytes` | `[count]` 後接 count 個 `bytes` | 變動 |

為什麼需要轉換：抽取器把「長度 + 內容」拆成兩個槽（`u32` 然後 `bytes`），
重複區塊則每個迭代各出現一次。`to_script()` 把連續的 `(u32, bytes)` 對
收斂成單一 `bytes` 或 `nbytes`，讓編碼器不必猜。

### 結果

| 項目 | 數量 |
|---|---|
| `OUTGOING`（伺服器要送的） | 149 個 ID |
| `INCOMING`（客戶端會送的） | 102 個 ID |
| `PAIRS`（雙向都確認一致） | 71 個 ID |
| **定長可自動編碼** | **141 個 ID，141/141 往返一致** |

### 用法

```python
from fssb.codec import encode, decode

# 1004 = u8,u8,u8,f32,f32
payload = encode(1004, [1, 2, 3, 1.5, -2.0])

# 1101 = 玩家資訊
payload = encode(1101, [7, ['TestPlayer'], 11, 22, 33, 44, 1.5, 2,
                        ['Fire', 'Ice'], 99])
fields = decode(1101_simple_payload)      # 定長封包才保證 round-trip
```

> **限制**：一個 ID 有兩個以上連續 `bytes` 欄位時，`decode()` 會回傳 `None`，
> 因為 schema 無法區分「一個字串」與「重複區塊」。這種封包請用專用手寫模型
> （如 `fssb/player_info.py` 的 1101）。

### 驗證

```sh
python3 server/tests/test_codec.py
#   141 fixed-width ids                  OK
#   1101 codec output == captured client bytes   OK
```

---

## 5.6 里程碑總結

| 層 | 狀態 | 驗證方式 |
|---|---|---|
| TCP 框架 + 加密 | ✅ | 真實 exe 60/60 |
| 握手 #10→#11→#12 | ✅ | 真實 sub_C78BA0 + 狀態機測試 |
| 5-byte 遊戲標頭 | ✅ | 真實 decomposer 60/60 |
| **欄位自動編碼（141 ID）** | ✅ | 往返一致 141/141 |
| **玩家資訊 1101** | ✅ | 真實 composer 4/4 位元組相同 |
| 大廳／房間語意 | ⬜ | 尚未開始 |
