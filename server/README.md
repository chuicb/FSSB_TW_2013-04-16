# FreeStyleU 最小伺服器骨架

本目錄是 [`PROTOCOL_SPEC.md`](../PROTOCOL_SPEC.md) 的可執行實作。
**不需要 Bun**，Node ≥ 22 直接可跑（用 `--experimental-strip-types`）。

## 快速開始

```bash
# 全套測試（12 個測試段）
bash server/test/run_all.sh

# 起伺服器
PORT=10001 LOG=1 node --experimental-strip-types server/src/server.ts
# 或 bun run server/src/server.ts
```

客戶端指向本機：改 `Option.ini` 的 `[GAME] IP=127.0.0.1` / `PORT=10001`。

## 檔案

| 檔案 | 說明 |
|---|---|
| `src/coder.ts` | 密碼器。`createCoder(skey, ckey)` = 原版 `InitializeInstance`；`decodeC2S` / `encodeS2C` 是伺服器方向的兩支；`encodeC2S` / `decodeS2C` 是客戶端方向（測試用） |
| `src/framing.ts` | 外層取長度、內層 checksum 組包／拆包 |
| `src/codec.ts` | `Reader` / `Writer`，支援變長欄位與壓縮模式自動切 f32/half |
| `src/schemas.ts` | 各 opcode 的宣告式欄位表 |
| `src/half.ts` | 1-5-10 截斷式 half-float（bias 7，非 IEEE binary16） |
| `src/ops/login.ts` | 1101 / 1103 的組包與解析 |
| `src/ops/motion.ts` | 1027–1034 物件同步的組包與解析 |
| `src/rooms.ts` | 房間成員表與廣播（解析 → 重組 → 逐人送出） |
| `src/settings.ts` | 壓縮開關（原版 `dword_11B6A68` / `dword_11B696C`） |
| `src/gamedata.ts` | 最小記憶體資料層（帳號／角色） |
| `src/session.ts` | 握手狀態機（kind 10 → 11 → 12） |
| `src/handlers.ts` | opcode → handler 表，以及 `Reader` / `Writer` 序列化原語 |
| `src/server.ts` | node:net TCP 伺服器 |
| `test/vectors.json` | 由原版二進位產生的固定向量（`python3 ../tools/gen_vectors.py` 重生） |
| `test/schemas.ts` | 欄位表長度 + 與 `tools/spec_fields.json` 交叉比對 |
| `test/motion.ts` | 1027–1034 欄位往返與長度 |
| `test/rooms.ts` | 房間廣播、1027 格式升級、轉發清單一致性 |
| `test/e2e_room.ts` | 真 TCP：兩人房間的 1027 廣播 |

## 三個實作互為驗證

| 實作 | 用途 | 驗證方式 |
|---|---|---|
| 原版 `FreeStyleU_DEVM.exe` | 基準真相 | Unicorn 直接執行 |
| `tools/ref_coder.py` | Python 參考 | `python3 tools/coder_difftest.py` → 60 + 11 包位元相同 |
| `server/src/coder.ts` | 正式實作 | `test/coder_vectors.ts` → 7 組固定向量 |

## 目前可做到

- 完成握手（kind 10 → 11 → 12）
- 解出每個 C2S 封包的 opcode / payload
- **1001** 位置同步（含 half-float 座標）
- **1101** UserLogin → 回單一角色資料
- **1103** UserRequest → 回角色清單
- **1102** UserLogout
- **1027–1035** 物件同步封包：解析、組包與**房間內廣播**都已實作

### 廣播為什麼不是「原樣轉發」

原版每個轉發 handler（`00A4D190`、`00A572F0`…）都是同一個模板：取 opcode →
用**同一個 opcode 重建** → 逐欄位解析 → 逐欄位寫回 → `sub_A57890` 送給房間。
不是把收到的 bytes 直接丟出去。

原因是同一 opcode 的 C2S 可能不只一種長度，而 S2C 只有一種。以 1027 為例：

| 來源 | 座標數 | 長度（壓縮開 / 關） |
|---|---:|---|
| 練習版 C2S `00993AA0` | 3 | 9 / 15 |
| 對戰版 C2S `00A225E0` | 4 | 11 / 19 |
| S2C 讀取端 `sub_A22860` | 4 | 11 / 19 |

收到 15 bytes 卻原樣轉發，其他客戶端會少讀一個座標而整包錯位。
`relay()` 因此會用**接收端**的欄位表重組，缺的欄位補 0。

`server/test/e2e_room.ts` 就是驗這件事：A 送 15 bytes，B 收到 19 bytes。

### 哪些 opcode 轉發、哪些丟棄

不是「有欄位表就轉發」。`tools/gen_relay.py` 走訪 `00A4BE60`（收包派發表）
每個 case 的處理函式，看它有沒有呼叫 `sub_A57890`，結果在
`tools/relay_ops.json`：**57 轉發 / 15 不轉發**。

- **1029、1030 在派發表裡完全沒有 case** → 原版直接丟棄，本伺服器也不註冊
  handler。這兩個 opcode 只出現在客戶端的 S2C 派發表 `sub_A25300`，以及
  寫入端 `sub_A1D220` / `sub_9919E0`，是「伺服器→客戶端」方向的封包。
- **1035** 是物件同步家族的第九個成員（與 1032 同型的兩位元組封包），
  先前漏掉，已補上。
- 1000、1243–1245、1301、5014–5015、6613、6619、6627、6702–6705、20005
  有 handler 但**不轉發**（只改本機狀態或做判定）。

`server/test/rooms.ts` 會拿 `relay_ops.json` 驗證 handler 註冊情形，
所以清單一改，測試就會抓到不一致。

### 重組還是原樣轉發

`relayAuto()` 自動判斷，原則是「**兩個方向的所有變體長度集合都只有一個
元素且相等**」才原樣轉發，否則逐欄位重組。必須用「所有變體的集合」，
否則 1027（練習版 3 座標 / 對戰版 4 座標）會被誤判。

現況：**22 個可原樣轉發、35 個必須重組、0 個無法處理**。

### 轉發時會換號的 5 組

不是所有轉發都用原 opcode。這 5 個 handler 用 `CPacketComposer::ctor(v5, N)`
傳**數字常數**，所以房間裡其他人看到的是新號碼：

| 收到 | 送出 | handler | 欄位 |
|---|---|---|---|
| 1230 | 1231 | `sub_A4CEE0` | 1 × u8 |
| 1240 | 1241 | `sub_A4D080` | 3 × u8 |
| 1304 | 1305 | `sub_A4CFA0` | 2 × u8 |
| 6628 | 6629 | `sub_A4CAD0` | 空 |
| 6660 | 6661 | `sub_A4C9B0` | 空 |

每組兩邊欄位型別數量都相同，所以只換 opcode、payload 原樣。
`server/test/e2e_room.ts` 用真 TCP 驗 1304→1305 與 1230→1231。

### 110 個 opcode 的分類

`tools/unrouted_ops.json` 讓 110 完全對上：**72 派發 + 5 remap 目標 +
3 只在客戶端 S2C（5011/5013/6500）+ 30 無 case = 110**。

「無 case」包含 1029/1030（原版收到就丟棄）與 6600–6618、6706–6708 等。
這些 opcode 只有欄位表（給 S2C 用），伺服器不該處理——測試會驗證它們
沒有 handler。

### 欄位表的來源

74 個 opcode 全部有欄位表：

- 14 個**人工確認**（1001、1027–1035、1101–1103、6633），欄位有語意名稱
- 60 個由 `tools/gen_schemas_tail.py` 從 `tools/spec_fields.json` 自動產生，
  欄位名稱是 `f0, f1, …` 且標記 `name: '（自動抽取，語意未定）'`

自動產生的部分不要手改——重新跑產生器就會覆蓋。要修正抽取結果請改
`tools/gen_spec.py`，並在 `tools/check_fields.py` 加上定點核對。

### 測試房間

`ROOM=<id>` 環境變數會讓所有完成握手的連線自動加入同一個房間：

```bash
ROOM=1 PORT=10001 LOG=1 node --experimental-strip-types server/src/server.ts
```

**注意：反編譯碼裡找不到「建立／加入房間」的 opcode。** 1300 的 handler
`sub_A4D770` 有 `for` 迴圈 + 變長欄位，行為是「同步玩家清單」；1230/1240/1304
都是換號轉發；5011/6500 只在客戶端 S2C 派發。房間物件應該由大廳流程建立，
但那不在已反推的範圍內。所以目前仍是測試用的替代方案。

### 1027 / 1031 的雙格式要注意

- **1027**：練習版客戶端送 3 個座標（9 / 15 bytes），對戰版送 4 個
  （11 / 19 bytes）。伺服器送給客戶端請用 4 座標（`build1027` 帶 `w`）。
- **1031**：C2S 只有一個 `i32`（13 / 17 bytes），S2C 有兩個（17 / 21）。
  `build1031` 以是否提供 `n2` 決定。

`node --experimental-strip-types server/test/e2e_login.ts` 會跑完整登入鏈。

## 下一步

在 `src/handlers.ts` 增加 handler 即可。欄位順序查 `PROTOCOL_SPEC.md` §5，
每個 opcode 都有 C2S/S2C 的型別序列；命名語意尚未完全逆完（§8）。

下一步是房間鏈：1200 系列（建立／加入）→ 1300/1301（開始）。
目前房間是靠 `ROOM` 環境變數手動指定，正式流程要由這些 opcode 驅動。
