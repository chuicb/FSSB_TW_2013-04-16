# FreeStyle Street Basketball (TW 2008/2013 客戶端) — 封包協定完整逆向文件

本目錄是從 `FreeStyleU_DEVM.exe`（TW 版本，2008 年 12 月線、含 2013 資料片資源）與其 Hex-Rays 反編譯輸出
`FreeStyleU_DEVM.exe.c`（1,898,268 行、59,141 個函式）逐位元組逆向出來的**伺服器端重寫規格書**。

目標：以 **TypeScript 7.1 + Bun 1.4.5 + SQLite** 重寫一個可與原始客戶端通訊的完整伺服器。

---

## 0. 這份文件的可信度標記

每個結論都標記了證據等級，請嚴格遵守：

| 標記 | 意義 |
|---|---|
| **[A]** | 由**組合語言**逐條驗證（`objdump -d` 原始 x86），並以 Python 模型跑過 round-trip 驗證。可信度最高。 |
| **[B]** | 由 Hex-Rays C 偽碼直接讀出（控制流、常數、欄位順序明確），未經組語複驗。 |
| **[C]** | 由字串、函式命名（`PyClassInformer`）、相鄰程式碼**推論**。可能是錯的。 |
| **[?]** | 已知未知（unknown），文件會明確寫出「尚未確認」而**不會**猜測填充。 |

**重要原則：本文件不會把 [C] 當成 [A] 寫。** 所有 `[?]` 條目在 §12「未解問題清單」集中列出。

### 目前已「可開工」的範圍

| 難關 | 狀態 |
|---|---|
| 封包加解密（含雙向 round-trip） | ✅ `[A]`，`tools/wire.py` |
| 握手 framing（op 10/11/12） | ✅ `[A]`，明文 8-byte 標頭 |
| 明文 / 加密 / C2S / S2C 四種標頭規格 | ✅ `[A]` |
| 座標編碼（`m_Udpsizepacking`） | ✅ `[A]` 客戶端不告知；預設 f32 |
| 球賽同步 1000–1060 | ✅ `[A]`，見 `06` |
| 大廳 S2C 88 個 opcode | 🟡 `[A]` 欄位偏移，語意部分 `[C]` |
| 大廳 9111 / 9132 / 6009 / 6007 / 6140 | ✅ `[A]` 全欄位 |
| 大廳 6082（進頻道） | ✅ `[A]` **零 payload**，觸發客戶端自行 TCP 重連 |
| 大廳好友 7 個（6039/6331/6336/6344/6346/6348/6350） | ✅ `[A]` 全欄位 + 容器語意（`04` §6） |
| 迷你遊戲 39 個（9230–9362） | ✅ `[A]` 全部長度 + 欄位（`04` §17） |

---

## 1. 章節索引

| 檔案 | 內容 |
|---|---|
| [`01-transport.md`](01-transport.md) | TCP 傳輸層：連線、**握手（op 10/11/12 明文）**、`C2S_KEY`、封包框架 |
| [`02-crypto.md`](02-crypto.md) | **封包加解密**：8 位元組加密標頭 + 內容 XOR 流、金鑰排程、`tools/wire.py` 可執行模型 |
| [`03-opcode-map.md`](03-opcode-map.md) | **全 opcode 對照表**（S2C 217 個、C2S 410 個）與分發表結構 |
| [`04-s2c-packets.md`](04-s2c-packets.md) | S2C（伺服器→客戶端）封包逐個欄位解析 |
| [`05-c2s-packets.md`](05-c2s-packets.md) | C2S（客戶端→伺服器）封包逐個欄位解析 |
| [`06-game-sync.md`](06-game-sync.md) | 球賽即時同步：1000–1047 系列、CLogicLayer_Game 位移/動作語意 |
| [`07-systems.md`](07-systems.md) | 各系統語意：大廳/房間/俱樂部/好友/轉蛋/教練卡/任務/小遊戲 |
| [`08-objects.md`](08-objects.md) | 關鍵 C++ 物件記憶體佈局（CInterfaceLayer、CLogicLayer、CTCPClient…） |
| [`09-server-design.md`](09-server-design.md) | TypeScript+Bun+SQLite 伺服器架構對應 |
| [`10-lobby-s2c.md`](10-lobby-s2c.md) | **大廳 S2C**：`sub_A60CD0` 88 個自有 opcode 的欄位表 |
| [`12-open-questions.md`](12-open-questions.md) | **未解問題清單**（Q1–Q10；Q1/Q2/Q4/Q5/Q7/Q9/Q10 已結案） |
| [`appendix-a-addresses.md`](appendix-a-addresses.md) | 函式位址 ↔ 語意對照表（逆向索引用） |
| [`appendix-b-opcode-handlers.md`](appendix-b-opcode-handlers.md) | `sub_A60CD0` 的 88 個自有 handler 全表（機器產出）+ 129 個轉發群組 |
| [`CHANGELOG.md`](CHANGELOG.md) | 文件修訂記錄（**先讀這個**，特別是 2026-12 的加密修正） |

附屬工具（可重現本文件所有資料）：

| 檔案 | 用途 |
|---|---|
| `tools/xr.py` | 由位址/正規式取出反編譯函式 |
| `tools/callers.py` | 找某函式的所有呼叫點與上下文 |
| `tools/dispatch2.py` | 抽出所有「opcode → handler」分發表 |
| `tools/pk2.py` | 抽出所有 `CPacketComposer` 建構點的欄位序列（S2C 線索） |
| `tools/c2s.py` | 抽出所有 `sub_C6E600(op,…)` 發送點（C2S 線索） |
| `tools/wire.py` | **加解密權威模型（依 asm 逐行，非 pseudocode）；已通過雙向 round-trip** |
| `tools/sched.py` | 舊版加解密模型 —— **已作廢**（C2S 標頭排列與 `len` 語意錯誤） |
| `tools/layout.py` | 抽出 **146 個 C2S 組包點**的完整欄位序列（含參數名與型別）→ `layout.json` |
| `tools/build_fields.py` | 同上但只保留壓縮分支 → `build_fields.json`（已交叉驗證） |
| `tools/s2c_game.py` | 抽出 **球賽 S2C** 47 個 handler 的讀取序列 → `s2c_game.json` |
| `tools/lobby_fields.py` | **已作廢**（產出 0 欄位，勿再執行） |
| `tools/s2c_survey.py` | 統計每個 S2C handler 的「消費方式」（decomposer / 指標 / 轉發）→ `s2c_survey.json` |
| `tools/walker.py` | 重放 `Src = a2; … Src += N` 走訪，還原大廳 S2C 欄位位移 → `walker.json` |
| `tools/mg_fields.py` | 讀 `call 0xFE0CC4` 的 `push $size`/`add $N` ，還原迷你遊戲欄位位移（walker 在此群失效） |
| `tools/clientoption.py` | 抽出 **119 個 `CLIENTOPTION` 鍵 ↔ 全域位址**，並證明 `11B6A68` 恆為 0 → `clientoption.json` |
| `tools/decls.json` | 59,141 筆「位址 → 函式簽章 + PyClassInformer 註解」索引 |
| `tools/c2s_owner.json` | 410 個 C2S opcode → 發送它的 C++ 類別（系統歸屬證據） |

---

## 2. 30 秒摘要（給趕時間的人）

```text
連線：TCP，Option.ini [GAME] IP=… PORT=10001（開發版預設）
      ↓
握手：客戶端送 opcode 11（C2S_KEY，18 bytes（含 8B 標頭）），帶兩組 32-bit 金鑰
      伺服器回 opcode 12（0 bytes payload）
      ↓
此後所有封包 = [8 bytes 加密標頭][XOR 流加密的 payload]
      標頭裡藏：opcode(2, XOR)、總長(2, XOR)、序號/標籤(4, 分散在各 byte)
      ↓
明文 opcode 分派：
      S2C：CInterfaceLayer::sub_A60CD0（217 個 opcode，含 forwarding table）
      C2S：CInterfaceLayer::sub_5ECE70（約 55 個 opcode）+ CLogicLayer 系列
      另有 4 個獨立分發表：A4BE60(AI)、A25300(in-game 260 個)、A65900、A64710/A65600(小遊戲 200+) 
```

加密細節（**[A] 已驗證可雙向 round-trip**）見 `02-crypto.md`，那是整個重寫案最關鍵、也最容易被寫錯的部分。

> ⚠️ **2026-12 修正**：`02-crypto.md` 的 C2S 標頭排列、`len` 語意、以及「opcode 11 未解」
> 三處原本是錯的（源自 Hex-Rays pseudocode 的合成假象）。已全部依 `objdump` 改正，
> 並改以 `tools/wire.py` 為權威模型。細節見 `CHANGELOG.md`。

---

## 3. 逆向方法與可重現性

1. `objdump -f FreeStyleU_DEVM.exe` → `pei-i386`，base `0x400000`。所有 `sub_XXXXXXXX` 即虛擬位址。
2. 以 `tools/*.py` 對 `FreeStyleU_DEVM.exe.c` 做線性掃描：
   - 封包**建構**一律是 `CPacketComposer::possible_ctor_or_dtor_0(buf, opcode)` 接著一連串
     `sub_C6F680/5C0/780/800/880/…`（見 `02-crypto.md` §2 的寫入器表）。
   - 封包**發送**一律是 `sub_C6E600(opcode, payload_size, payload_ptr)`。
   - 封包**解析**一律是 `CPacketDecomposer::possible_ctor_or_dtor_1(buf)` 接著 `sub_C6F0E0/140/1A0/260/2C0`。
3. 加解密函式（`sub_C78BA0`/`sub_C78740`/`sub_C78660`/`sub_C73070`/`sub_C73420`/`sub_C73480`）
   另外用 `objdump` 反組譯逐條核對，並在 `tools/wire.py` 建模型驗證。

> 所有行號引用格式 `L<行號>` 指向 `FreeStyleU_DEVM.exe.c`。

---

## 4. 版本與環境事實

| 項目 | 值 | 依據 |
|---|---|---|
| 執行檔 | `FreeStyleU_DEVM.exe`（14,745,600 bytes，PE32 i386，VC++ 2008 / 9.0 CRT、MFC71 動態連結） | [A] `objdump -f` |
| 反編譯器 | Hex-Rays 9.5.0.261026 | 檔案首行 |
| 遊戲伺服器位址 | `Option.ini [GAME] IP=203.73.22.71 PORT=10001` | [A] 檔案內容 |
| 開發/測試伺服器 | `Option.ini` 註解與程式內可見 `10.255.255.153`、`127.0.0.1` | [C] 字串 |
| 防作弊 | HackShield（AhnLab）`HackShield\*` | [A] 檔案 |
| 網路庫 | RakNet（P2P、`FSP2PNetRaknet*`）+ 自製 TCP（`CTCPClient`） | [A] `PyClassInformer` 類名 |
| 文字編碼 | GB2312（`game.cfg` 宣告 `encoding="GB2312"`）→ 實務上字串多為 Big5/GBK 混用，需逐封包確認 | [B] |

---

## 5. 名詞對照

| 縮寫 | 全名 | 說明 |
|---|---|---|
| C2S | Client → Server | 客戶端送往伺服器 |
| S2C | Server → Client | 伺服器送往客戶端 |
| C2H / H2C | Client↔Host | **P2P／本機對戰模式**的用語（Host 當權威） |
| PG | PlayGround | 街頭球場（3v3 休閒） |
| VL | VSLobby | 對手大廳／VS 模式 |
| HS | HackShield | 防作弊相關封包 |
| IML | Interface Layer | `CInterfaceLayer*` |
| LL | Logic Layer | `CLogicLayer*` |
