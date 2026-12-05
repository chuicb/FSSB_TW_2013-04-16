# FreeStyleU 最小伺服器骨架

本目錄是 [`PROTOCOL_SPEC.md`](../PROTOCOL_SPEC.md) 的可執行實作。
**不需要 Bun**，Node ≥ 22 直接可跑（用 `--experimental-strip-types`）。

## 快速開始

```bash
# 全套測試（8 項）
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
| `src/gamedata.ts` | 最小記憶體資料層（帳號／角色） |
| `src/session.ts` | 握手狀態機（kind 10 → 11 → 12） |
| `src/handlers.ts` | opcode → handler 表，以及 `Reader` / `Writer` 序列化原語 |
| `src/server.ts` | node:net TCP 伺服器 |
| `test/vectors.json` | 由原版二進位產生的固定向量（`python3 ../tools/gen_vectors.py` 重生） |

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

`node --experimental-strip-types server/test/e2e_login.ts` 會跑完整登入鏈。

## 下一步

在 `src/handlers.ts` 增加 handler 即可。欄位順序查 `PROTOCOL_SPEC.md` §5，
每個 opcode 都有 C2S/S2C 的型別序列；命名語意尚未完全逆完（§8）。
