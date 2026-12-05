## 2026-12-05 (6) — 迷你遊戲 39 個 opcode 全部還原（Q7 結案）

### ✅ `9230–9362` 全部 **[A]**（`04-s2c-packets.md` §17）

| 長度 | opcode |
|---:|---|
| 0 | 9256, 9322 |
| 1 / 2 / 4 | 9312 / 9242 / 9239,9240,9250,9254,9265,9269,9273,9310,9314,9316,9326,9348,9350 |
| 6 / 8 / 12 | 9230,9235,9237 / 9267,9271,9313,9317,9327,9330,9334,9338,9346 / 9233,9259,9332,9351 |
| 16 / 34 / 305 | 9318 / 9263 / 9311 |
| 可變 | 9261 `4+27×count`、9352 `4+15×n+8` |

### 🔧 新工具 `tools/mg_fields.py`

Hex-Rays 對這一群的輸出**完全沒有欄位資訊**（`Src = a2` 之後全被摺疊），
而 `tools/walker.py` 因為把 `a2 + 4`（`int *`）當成 +16，**在這一群全部失效**。

新工具直接掃 `call 0xFE0CC4`（`CPacketDecomposer::Read`）的呼叫點：

```asm
push  $0x4          ; ← 欄位大小
push  %ecx          ; Src
lea   -0x10(%ebp),%edx
push  %edx
call  0xFE0CC4
add   $0x4,%eax     ; ← 游標推進（位元組，不是指標縮放）
```

### ⚠️ 本輪修正的錯誤

1. 一開始用 `add $0xN,%eax` 取「推進量」，但有些分支的讀取只做 `add $0xc,%esp`
   收堆疊，沒有 `add $N,%eax`，導致後面的讀取被算進前面欄位 → 長度偏大。
   現在改為「以 `ret` 為函式邊界、只在邊界內計數」，並以 `push $size` 為準。
2. `9311` 的 `char[301]` 一度被後面函式的 `push $4` 蓋掉，實際是 `0x12D`。
3. `9310`/`9311`/`9313`/`9314`/`9348` 這些相鄰函式很容易互相污染 ——
   已改用 `--stop-address` 逐函式掃描。

### 📝 同步更新

`07-systems.md` §7 重寫（狀態機 + C2S 表）、`03-opcode-map.md`（§3.3 與 2 列 `[B]`→`[A]`）、
`12-open-questions.md` Q7 結案、`README.md` 狀態表 + 工具表、`04` §18 長度表。

---

## 2026-12-05 (5) — 好友系統 7 個 opcode 全部還原

### ✅ 全部 **[A]**（`04-s2c-packets.md` §6）

| opcode | handler | 長度 | 動作 |
|---|---|---:|---|
| **6039** | `sub_A6C560` | `1 + 2 + n` | 好友清單回應；`subType==1` 時整包交給 UI 元件 |
| **6331** | `sub_A66810` | 16 / **27** | 好友事件（7 種 `eventType`） |
| **6336** | `sub_A665F0` | **15** | 移除好友（`005`） |
| **6344** | `sub_A672D0` | 16 / **17** | 上線/狀態（`028`） |
| **6346** | `sub_A679D0` | 16 / **17** | 下線/狀態（`030`） |
| **6348** | `sub_A670C0` | **15** | 阻擋（`032`） |
| **6350** | `sub_A677C0` | **15** | 解除阻擋（`034`） |

### 🔑 修正的舊結論

舊 `10-lobby-s2c.md` §2.4 寫「共同結構是 `char[15] name` + `u8 status`」——
**錯**。實際主鍵是 **`char[15] friendID`**，而「`u8 status`」只在
`6331 type 1` / `6344` / `6346` 出現，且位置在 **offset 15/16/17**，不在每個 opcode 都有。

### 🧩 新還原：好友容器（`0x5B71C0` 一族）

| 函式 | 語意 |
|---|---|
| `sub_5B7840(list, id)` | 確保存在（`5B71C0` 的第一句） |
| `sub_5B71C0(list, rec)` | 更新（`rec[15..19]` → node`+23..27`，`rec[6]`→`+32`，`rec[10]`→`+48`） |
| `sub_5B7530(list, id)` | 刪除 |
| `sub_5B7610(list, rec)` | `6346` 專用更新路徑 |

因此可以確定：`6336`/`6348` = **移除**、`6350` = **確保存在**、
`6331 type1`/`6344`/`6346` = **更新**。以前只能靠訊息文字猜。

### ⚠️ 已知殘留（已列入 `04` §18 第 1 項）

`6039 subType==1` 把 payload **整包** 丟給 UI 元件
（`comp->vtbl[160](comp, 0, a2, a3)`），清單本體格式在 `sub_87BE80` 一族內，
不在這個 handler。伺服器可先只送 `u8 0`。

### 📝 同步更新

`03-opcode-map.md`（4 列 `[B]`→`[A]`）、`10-lobby-s2c.md` §2.4 重寫、
`12-open-questions.md` Q4 結案、`README.md` 狀態表。

---

## 2026-12-05 (4) — 大廳 6007 / 6082 / 6140 全部還原 + `walker.py` 指標縮放修正

### ✅ 三個 handler 全部 **[A]**

| opcode | handler | 大小 | 關鍵發現 |
|---|---|---|---|
| **6007** | `sub_6321D0`（`sub_A6C920` 轉發） | `8 + 78×count` | 頻道清單；`41` 來自 `memcpy(…,0x29)` |
| **6082** | `sub_A72F90` | **0 B** | **`a2`/`a3` 完全沒被使用**；功能是「請客戶端自己 TCP 重連」 |
| **6140** | `sub_A65D30` | `20 + 4×count` | 換裝；與 `9111` 前 35 B 同構 |

### 🔴 工具修正：`tools/walker.py` 的指標縮放

`Src = a2 + 2` 在 `a2` 是 `int *` 時，C 的指標算術是 **+8**，不是 +2。
舊版把它當位元組位移，導致所有「用 `int*` 走訪」的 handler 偏移全部偏小。
修正後 `6007` 的迴圈起點從 **2 → 8**，與人工讀出的 78 B 完全吻合。

同時補上 `Src = a2;`（無 offset 形式）的辨識。

### 🪤 本輪發現的兩個「假欄位」陷阱（已寫進 `04` §4.1）

1. **`v18`**：迴圈裡有一個 `v18 = 0` … `v18 = -1` 的首尾成對變數，
   看起來像第 4 個未知 dword，其實是 **C++ 解構子 scope guard**。
   單筆長度因此是 **78**，不是 82。
2. **堆疊 padding**：`v6` 在堆疊上有對齊 padding（`v7@+66`、`v8@+68`、`v11@+76`），
   但**線路上是緊密排列**。文件一律用線路位移。

### 📌 6082 的實作結論（會影響整體架構）

伺服器**無法**用 `6082` 指定下一台伺服器的位址 —— 位址來自客戶端本機
（`sub_5A7CF0` / `sub_5A7D50` / `sub_5A7E10`，即 `Option.ini` 與頻道清單）。
所以大廳 → 遊戲的切換必須靠**客戶端設定指到你控制的伺服器**，
`6082` 本身只要送 0 B。

### 📝 同步修正

`03-opcode-map.md`、`10-lobby-s2c.md`、`04` §18 未解清單、`04` §17 長度表、
`README.md`、`09-server-design.md` §5 階段表。

## 2026-12-05 (3) — Q5 破解：座標壓縮的真相 + `CLIENTOPTION` 全表

### ✅ Q5 完全解出（結論：客戶端**不會**告知伺服器）

| 項目 | 原本 | 現在（**[A]**） |
|---|---|---|
| 座標開關 | 兩個：`11B6A68`(C2S) + `11B696C`(S2C) | **只有 `11B696C`**，名為 `CLIENTOPTION/m_Udpsizepacking` |
| `11B6A68` | C2S 壓縮旗標 | **恆為 0**：objdump 全檔 0 個 `mov ds:0x11b6a68,reg` |
| 來源 | `TestCharData.xml` / `LoadLogicTestMode` | 本機檔案 **`.\clientoption.opt`**（`CLIENTOPTION` 節，用 `GetPrivateProfileIntA` 讀） |
| 告知方式 | 「客戶端會在握手時告知」 | **沒有這種封包**——檔案不存在 ⇒ 全 0 ⇒ 本版客戶端就是 f32 |
| `1001/1013/1018/1021/1028` | 假設也吃開關 | 檢查的是恆 0 的 `11B6A68` ⇒ **永遠 f32** |

**推導關鍵**：`objdump -d | grep 0x11b6a68 | grep -v cmp` 完全沒有輸出，而
`0x11b696c` 有 `5c9a87`(讀) / `5c9a9e`(寫) 兩條。再往下挖 `0x5C9A9E` 所在的
`0x5C8FB0`，就得到整張 `CLIENTOPTION` 表。

### ✅ 新增：`CLIENTOPTION` 119 個選項全表（`05` §2.5）

從 `0x5C8FB9`–`0x5C9E73` 的
`push key; push "CLIENTOPTION"; call GetPrivateProfileIntA; mov ds:全域,eax`
序列機器抽出，**119/119 一致**（含 `m_Udpsizepacking`、`m_LogicTestMode`、
`m_hackShield_off`、`m_bIsEchoPacketEnabled` 等）。
這是判斷「版本 / 地區差異」的唯一權威來源。

### 📝 同步修正的章節

* `05-c2s-packets.md` §2 整章重寫（2.1–2.5）
* `12-open-questions.md` **Q5 與 Q9 一併關閉**，優先順序表劃線
* 新增 `tools/clientoption.py`（可重現全表 + 驗證 `11B6A68` 恆為 0）→ `clientoption.json`
* `08-objects.md` §9 全域旗標表、`appendix-a-addresses.md` A.9
* `06-game-sync.md` 實作建議、`09-server-design.md` §3.1 與 §7 風險表
* `README.md` 狀態表

### 🧰 工具補充

`tools/walker.py` 本輪修正（前一次 commit 內容）之外，本輪另外確認：
`sub_A432C0()` 被 Hex-Rays 誤判為函式，實際只有 `mov eax,0x400; ret`
（常數 1024），所以 `sub_A424B0` 的 `(2*1024-1) & u` 化簡為 `0x7FF & u`。

## 2026-12-05 (2) — 大廳三大封包完整還原 + `tools/walker.py` 重大修正

### 🔴 工具修正：`tools/walker.py` 的雙重計數 bug

`Src` 游標走訪器把 `memcpy(dst, Src, 0xFu)` **和** 緊接的
`Src = (char *)Src + 15;` 各算了一次，導致之後所有偏移固定多 15 B；
再加上 `*(int ***)Src` 這種多星號轉型沒被辨識（直接跳過）、
`for` 迴圈沒有標記，所以早期版本對 `9111` 給出「108 B、offset 52+ 未知」的
錯誤結論。

**修正後的三件事**：

1. `pending` 旗標 — `memcpy` 之後緊接的 `Src += N` 不再重複計入。
2. 多星號轉型 — `\*(\s*(?:const\s+)?(TYPE)\s*\*+\s*\)\s*Src`。
3. 迴圈感知 — 讀完 `count` 後若出現 `for (i = 0; i < count; ++i)`，
   游標直接作廢（之後的讀取屬於迴圈體，長度為 `N × count`）。

修正後 `9111` 的偏移 **0 → 92 完全連續，零缺口**。

### ✅ 本章新增（全部 **[A]**）

| opcode | handler | 大小 | 內容 |
|---|---|---|---|
| **9111** | `sub_A6A040` | `92 + 4×count` | 22 個欄位全解，含 `dir`(u32) vs `rotate`(f32) 的陷阱 |
| **9132** | `sub_A6C9E0` | **38** | 10 欄位 + `switch (v25)` 的 5 個 case（1/2/47/48/49/50）全解 |
| **6009** | `sub_A72440` | 35 / 39 / 236 | 35 B 前綴 + `type` 分支 + 22 個錯誤碼 → 字串對照表 |

* `10-lobby-s2c.md` §2.2 的 `9132` 由「37 B、case 未列完」改寫為完整表。
* `04-s2c-packets.md` §5（`6009`）由「[?] 未解析」改寫為可實作規格。
* `04-s2c-packets.md` §11（`9111`）新增 §11.3 TypeScript 產生器與 §11.4 `type==2` 說明。
* `12-open-questions.md`：**Q3 關閉**；Q6 降級為 P4（伺服器不送 `type=2` 即永不觸發）。

## 2026-12-05 — 加密章重大修正 + 大廳 S2C 補齊

### 🔴 錯誤修正（會導致實作失敗）

| # | 位置 | 原本（錯） | 現在（[A] asm 驗證） |
|---|---|---|---|
| 1 | `02` §4.2 C2S 標頭 | `[0]=seq>>24, [2]=seq>>16, [3]=seq>>8, [5]=seq, [6]=len lo, [7]=len hi` | `[0]=seq.b0, [2]=seq.b2, [3]=seq.b1, [5]=seq.b3, [4]=len.b1, [7]=len.b0` |
| 2 | `02` 全文 | `len = payload_len + 8` | `len = payload_len`（`+8` 只用在 buffer 大小，`sub_C72AF0` 從不寫進封包） |
| 3 | `02` §2 | `enable`（`+0x08`）是**單一**旗標 | `send_enable`(`+0x04`) 與 `recv_enable`(`+0x08`) 是**兩個** |
| 4 | `02` §3 | `c2s_k32 = (E<<11) \| (skey>>21)` | `(E<<11) \| (ckey>>21)`（asm 0xC73547 讀 `[ecx+0x34]`=ckey） |
| 5 | `02` §3 | `s2c_k32 = (D<<27) \| (ckey>>5)` | `(D<<27) \| (skey>>5)`（asm 0xC735D4 讀 `[ecx+0x3C]`=skey） |
| 6 | `02` §6 / `12` Q1 | 「opcode 11 的 framing 未解，三個矛盾」 | **op 10/11/12 都是明文 8-byte 標頭**：客戶端送出時 `send_enable==0`，`sub_C78BA0` 直接 return，`op@[4..5]`、`len@[6..7]` 不被 XOR。完整推導見 `02` §6 |
| 7 | `03` | 「217 個中 145 個轉發」 | **129** 個轉發 + **88** 個自有 |

**根因**：Hex-Rays 把 `EncodePacket` 裡 8 個獨立的位元組 move 合成了一個
「QWORD 建構式」，pseudocode 看起來像是先組 qword 再 memcpy，
於是「每個 byte 來自哪裡」的資訊被壓縮成 `(_DWORD*)&q[k]` 的形式，
照抄就會把 `[0]/[6]/[7]` 解讀錯。

**修正方法**：直接讀 `objdump -d --start-address=0xC78BA0` 的 asm，
逐條記錄 `mov BYTE PTR [ebp-N],reg` 的 N 對應，重建排列。已寫成 `tools/wire.py`，
並用 payload 長度 0–39（涵蓋 8/4/1/2/3 全部尾端分支）雙向 round-trip 驗證通過。

`tools/sched.py` 已標記 **DEPRECATED**，請勿使用。

### ✅ 目前狀態

`tools/wire.py` 的輸出**完全可重現**文件中的兩組測試向量：

```text
C2S #1  op 6704 len 41 → cd47 444c 7744 6d5e
C2S #2  op 1003 len 20 → ce93 444c 7744 746c
S2C #1  op 6030 len 41 → 3544 0a01 2244 ad40
```

也就是**標頭排列、長度語意、`K/E/D` 推導、金鑰演化**這四件事都已經與 asm 一致。
握手段的 framing 也已經自洽（`02` §6），**沒有殘留矛盾**。

### 🟢 新增

- `docs/10-lobby-s2c.md` — 大廳 88 個自有 opcode 的欄位表（`tools/walker.py` 機器產出）
- `docs/09-server-design.md` — TS/Bun/SQLite 架構對照
- `docs/12-open-questions.md` — Q1–Q10（Q1/Q2/Q4/Q10 已結案）
- `docs/appendix-a-addresses.md` — 位址↔語意（含 coder 全部 setter）
- `docs/appendix-b-opcode-handlers.md` — `sub_A60CD0` 全 handler 表
- `tools/wire.py` — **asm 級**加解密參考模型（權威）
- `tools/walker.py` — `Src` 走訪重放器（大廳 S2C 欄位還原）
- `tools/s2c_survey.py` — 統計 S2C handler 的消費形態（decomposer / 指標 / 轉發）
- `tools/decls.json` — 59,141 筆位址→簽章索引

### 📌 已結案

- Q1 握手 framing（op 10/11/12 明文）
- Q2 死常數（含 `hdr_key_seed` 也是死的）
- Q4 好友封包（`char[15] name` + `u8 status`）
- Q10 加密模式長度上限
