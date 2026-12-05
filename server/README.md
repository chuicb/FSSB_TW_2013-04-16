# FSSB Server

**Bun 1.4.5 · TypeScript（目標 7.1.x）· SQLite**

目前提供可執行的 TCP／session MVP、獨立帳號驗證後端與離線登入封包工具。
**尚未啟用網路登入、角色、大廳或比賽，也尚未與原版客戶端互通。**
未知業務 opcode 仍會終止連線；這不是可公開部署的完整遊戲 Server。

## 快速開始

在本目錄、使用 Bun 1.4.5：

```sh
bun install --frozen-lockfile
bun run check:runtime
bun run start
```

預設監聽 `127.0.0.1:21000`。Ctrl+C／SIGTERM 會先關閉 session，再關閉 SQLite。
這是原始 TCP，不是 HTTP 網站，不能以瀏覽器預覽判斷遊戲協定是否可用。

| 設定          | 預設                 | 說明                                                                |
| ------------- | -------------------- | ------------------------------------------------------------------- |
| `SERVER_HOST` | `127.0.0.1`          | 只有受控測試網路需要時才改成 `0.0.0.0`                              |
| `SERVER_PORT` | `21000`              | 0–65535；0 由 OS 指派，實際值見 listening log；不是已證實的原版埠號 |
| `SERVER_DB`   | `data/server.sqlite` | 相對工作目錄；CLI 建立父目錄；可用 `:memory:` 測試                  |

```sh
SERVER_HOST=127.0.0.1 SERVER_PORT=21000 SERVER_DB=data/server.sqlite bun run start
```

沙盒工具安裝在被忽略的 `.tools/`。從 `server/` 執行時先設定
`export PATH="$PWD/../.tools/node_modules/.bin:$PATH"`，讓巢狀 script 也能找到 Bun；此工具目錄不隨 Git 提交。

## 工具鏈與品質檢查

| 指令                     | 用途                                               |
| ------------------------ | -------------------------------------------------- |
| `bun run start`          | 啟動 TCP listener（拒絕非 Bun 1.4.5）              |
| `bun test`               | 單元、SQLite、TCP、CLI 子程序測試                  |
| `bun run format`         | 依固定的 Prettier 3.6.2 規則整理 Server 程式與文件 |
| `bun run format:check`   | 只檢查，不改檔                                     |
| `bun run check:runtime`  | 格式檢查 + 全部執行測試                            |
| `bun run typecheck`      | 僅接受 TypeScript 7.1.x 的正式型別檢查             |
| `bun run check`          | runtime 檢查 + 正式型別檢查；工具鏈未齊時必須失敗  |
| `bun run account:create` | 從 stdin 離線建立測試帳號，使用方式見帳號文件      |

**版本阻擋仍保留**：Bun 1.4.5 已實測；TypeScript 7.1.x 最近查詢 npm 無可安裝版本，尚未完成指定版本驗收。
7.0.2 的 strict／noUncheckedIndexedAccess／exactOptionalPropertyTypes 診斷通過，但只算補充診斷。
Bun 可以執行 TypeScript **不表示完成型別檢查**。待 7.1.x 可用時再安裝確切版本並更新 lockfile，不會默默改用其他版本。

## 模組分工

```text
src/
  main.ts                   啟動、環境與關閉順序
  config.ts                 Server 的保守資源政策
  server.ts                 Bun socket adapter，只依賴 SessionRepository
  session.ts                hello → key-reply → ready → closed
  protocol/
    codec.ts                已核對演算法的邊界檢查
    error.ts                固定錯誤代碼
    login.ts                未註冊的 15001／1004 封包工具
  transport/
    frame-buffer.ts         有界輸入緩衝
    peer-address.ts         來源 IP 正規化與 IPv4-mapped 合併
    send-queue.ts           已編碼 bytes 的部分送出
  auth/
    policy.ts               帳號長度、hash、併發與期限政策
    accounts.ts             Repository 介面與 credentials 政策
    attempt-limiter.ts      有界來源／帳號限流（尚未接入路由）
    login-attempt.ts        每連線驗證協調：單一 pending、期限、關閉取消
    password.ts             Bun Argon2id adapter
    service.ts              有限併發的建帳／驗證協調
    provision-input.ts      stdin 大小與期限限制
  storage/
    store.ts                ServerStore：唯一 DB／鎖的擁有者
    ownership.ts            跨 process 所有權保護
    migrations.ts           順序式、交易化 migration（目前 v2）
    sessions.ts             連線紀錄、重啟復原與保留上限
    accounts.ts             帳號參數化查詢
```

`SessionStore` 已改名為 `ServerStore`，明確表達它同時管理 session 與 accounts。
Listener 接受 `sessions: store.sessions`，不再取得整份 DB 或帳號權限。
詳細依賴、資源生命週期與擴充規則見 **[架構與維護](docs/architecture.md)**。

## 操作與資料安全

- 主協定演算法直接引用 `../.rev/ref/codec.ts`；**不可只搬 `server/` 而漏掉此檔**。
- `ready` 只代表 transport 交握完成，不代表帳號已登入。XOR／tag 不是現代認證加密。
- 一份 DB 只能由一個 process 擁有；停止 Server 後才能使用同 DB 的離線建帳工具。
- 不可在執行中刪除、搬動或替換 DB／`.owner.sqlite` sidecar。鎖檔可留在磁碟，不用手動清除。
- 新建檔案採 umask 077；既有 DB 與備份權限仍須自行檢查。不要提交 DB、WAL、logs 或憑證。
- Session 紀錄最多保留最近 10,000 筆已關閉列；accounts 不受此規則刪除。
- DB 太新會拒絕啟動；版本不明、結構衝突不會偷偷補表或重設版本。升級前備份。
- 可選 log sink 丟出例外不會中斷 transport 清理；持久保存／輪替與 sink 故障告警仍由部署端負責。

管理員建帳與 ASCII／Argon2id 政策見 **[帳號驗證](docs/authentication.md)**。
不要把密碼放 argv、環境變數或 shell history；文件提供隱藏輸入後透過 stdin 傳送的範例。

## 已驗證與仍待完成

目前 **78 個測試通過、1195 個斷言**，涵蓋：

- 分段、黏包、peek、邊界、狀態、逾時、背壓佇列、限流與排程取消。
- 非整數 take 不破壞 buffer cursor；空 output push 不新增佇列項目；異常 write 回傳不破壞 byte 計數。
- 真實本機 socket 交握、多連線隔離、128+1 admission 與釋放後重新接入。
- CLI SIGINT／SIGTERM、SIGKILL 復原、同 DB 多 process、bind／啟動公告失敗與鎖釋放。
- 真實 Argon2id、競爭建帳、驗證期間停用／換 hash、取消與晚到結果、敏感輸入限制與 CLI 輸出。
- stdin 來源不完成 cancel、輸入串流失敗與非法期限：不阻塞清理、不傳出原始錯誤。
- Migration 重跑、失敗 rollback、不誤做 session 復原，以及 repository／logger 故障清理。
- 離線登入封包與合成案例；明確測試 15001 **仍未接入網路路由**。

仍待完成：TypeScript 7.1 正式驗收、原版客戶端互通、中文編碼、網路登入流程，以及長時間高負載／真實 OS 壅塞測試。
128+1 連線測試不是效能壓測；背壓以可控制 write 回傳值驗證，不宣稱已做網路壅塞測試。

## 文件與開發入口

- [Channel 6100 分支](docs/channel-6100-evidence.md)：詳細／短分支、線上位移與再次送6099的條件。

- [Channel 候選接收](docs/channel-receive-evidence.md)：6135→6099、5202 分支與 8311 狀態。

- [登入成功後轉場](docs/login-transition-evidence.md)：命令消費、EXE vtable 與 Channel 初始化送點。

- [登入接收鏈](docs/login-receive-evidence.md)：1004 共同處理與 Login layer 的順序、錯誤副作用。

- [原始逆向文件複核](docs/reverse-review.md)：文件矛盾修正、既有證據與 M2 優先順序。

- [架構與維護](docs/architecture.md)：模組依賴、關閉順序、migration 規則、測試位置。
- [帳號驗證](docs/authentication.md)：Server 政策、離線工具與安全限制。
- [登入送點證據](docs/login-send-evidence.md)：1003／1023 三組長度、啟動分支與來源指紋。
- [登入來源追蹤](docs/login-trace.md)：已核對 byte 位移與未確認的請求／回應配對。
- [Server 交接](../SERVER_HANDOFF.md)：整體里程碑與驗收門檻。
- [協定索引](../PROTOCOL.md)：靜態來源與既有疑慮，不可直接當作完整業務規格。

研究基準另外從 repo root 執行：

```sh
python3 .rev/audit_handoff.py --report .rev/ref/handoff_audit.md
```

新增功能前先確認方向與狀態，不從 C2H 客戶端分派表自動產生 Server 入站 handler。
後端已由 LoginAttempt 整合 AbortSignal、AttemptLimiter 與驗證期限；來源 IP key 已統一正規化；接入帳號驗證前仍需從 socket 取得可信來源 IP、將 Session 關閉連到 coordinator.close()、在套用結果前檢查 session，並確認可信的 wire 回應，不能直接將 backend 的成功值編成 1004。
