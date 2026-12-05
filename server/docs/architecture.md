# Server 架構與維護

## 1. 設計原則

1. **所有權明確**：只有 `ServerStore` 關閉 SQLite；只有 session 管理自己的 coder 與輸入／輸出狀態。
2. **依賴最小化**：listener 只看到 `SessionRepository`；auth service 只看到 `AccountRepository` 與 `PasswordHasher`。
3. **來源與政策分開**：已核對的 byte 演算法引用研究模組；限流、帳號字元與長度上限明確標成 Server 政策。
4. **不以抽象掩蓋狀態**：保留可直接追蹤的同步 session 狀態機，不加入通用插件框架或隱式事件匯流排。
5. **不擴大驗證結論**：執行測試、靜態型別診斷、來源核對與實機互通是不同門檻。

## 2. 依賴與資料流

```text
main ── ServerStore ── ownership / migrations
  │         ├── SqliteSessions ── SQLite
  │         └── SqliteAccounts ── SQLite
  └── startServer(SessionRepository)
          └── Session ── FrameBuffer / SendQueue / ServerCodec
                                            └── .rev/ref/codec.ts

LoginAttempt（每連線，尚未接入 Session）
  ├── AttemptLimiter（全 Server 共用）── peerAddressKey
  └── AuthenticationService（全 Server 共用）

create-account ── AuthenticationService(AccountRepository, PasswordHasher)
                         ├── SQLite accounts
                         └── Bun Argon2id

protocol/login.ts ── 已核對的離線封包工具（尚未接入 Session）
```

- `ServerOptions.sessions` 不包含 accounts、migration 或 DB close；修改 listener 不需要接觸帳號儲存。
- `AuthenticationService` 不認識 socket、Session 或 wire opcode；驗證成功不等於 transport／遊戲狀態改變。
- `auth/policy.ts` 集中帳號長度、hash、併發與期限；`attemptPolicy` 保留在限流元件，transport 限制保留在 `config.ts`。Wire 欄位寬度不從可調政策推導。
- `LoginAttempt` 僅要求 auth 的 `authenticate` 與 limiter 的 `take`；不取得建帳或管理權限。正式路徑必須使用既有支援 AbortSignal 的 AuthenticationService。
- 新功能優先增加明確的資料型別與小型函式；只有真的需要替換／隔離測試的邊界才新增介面。
- 測試中的 repository／hash stub 只能控制故障與時間，不得成為正式路徑的預設實作。

## 3. 資源生命週期

### 啟動

1. CLI 驗證 Bun 版本與環境，設定新檔 umask，建立 DB 父目錄。
2. `ServerStore` 開啟 SQLite，先取得 canonical DB 的 sidecar exclusive transaction 鎖。
3. 套用尚未執行的 migration；成功後才建立 repositories、復原未正常關閉的 sessions。
4. listener 啟動後才接受連線。

`main.ts` 啟動失敗與 SIGINT／SIGTERM 共用 shutdown，依序停止 listener、關閉 DB；不再以兩套清理分支維護。
啟動公告 log 失敗會中止啟動並清理；listener 的可選事件 log 例外則隔離，不干擾既有連線。

任何失敗都應釋放已取得的 DB 與 owner 鎖。migration 失敗不能把活躍紀錄標成重啟復原。
鎖在 process 死亡後由 OS 釋放；不要用「檔案存在」推論鎖仍有效，也不要手動刪除使用中的 sidecar。
這不是 NFS／分散式租約；hard link 被拒絕，symlink 以 canonical path 處理。

### 關閉

1. 停止新連線／timer。
2. 逐 session 清理佇列、continuation 與 coder，終止 socket，保存固定 close reason。
3. 即使個別清理發生錯誤，也繼續處理其他 session 並停止 listener。
4. 呼叫方在 `finally` 關閉 `ServerStore`：先 DB、再 owner 鎖。

`stop()`／`close()` 必須可重複呼叫。可選 telemetry callback 的例外不應影響此順序。
Repository 的 open／ready 失敗採拒絕／關閉策略；close 記錄失敗仍移除記憶體 session，不保留殭屍 socket。
若記錄未成功持久化，下一次啟動可能只能標成 `process-restarted`，不能宣稱所有錯誤情況均有完美 audit log。

## 4. SQLite migration 契約

`storage/migrations.ts` 是 schema 的唯一來源，目前 v1 為 sessions、v2 為 accounts。

- 只追加新版本，不改寫已部署 migration。
- `PRAGMA user_version` 指示下一個待套用版本；所有待套用版本在同一個 transaction 內更新。
- migration 失敗會 rollback schema 與 user_version；session recovery 是成功後的獨立步驟。
- 版本比程式新時拒絕啟動；沒有版本或結構矛盾的 DB 不會以 `CREATE IF NOT EXISTS` 默默認領。
- 原有已標 v1／v2 且結構正確的 DB 不需要重建，也不需要提升到 v3。
- migration 不代表完整損毀檢測；非預期人工改表需由操作人員檢查、備份與修復，不提供自動降版。
- Repositories 不自行開 DB，也不控制 owner 鎖；不能讓 auth 與 session 各開一個 owner。

## 5. Session 必須維持的規則

| 項目        | 規則                                                                        |
| ----------- | --------------------------------------------------------------------------- |
| 狀態        | `hello → key-reply → ready → closed`；ready 不是已登入                      |
| 入站        | 至少 8 bytes 才 peek；完整且合法長度才 decode 一次                          |
| 出站        | encode 一次後排隊；partial write 只送剩餘 bytes，不再編碼                   |
| 錯誤        | tag／狀態／長度錯誤丟棄整條連線，不猜測重新同步                             |
| 公平性      | 每次最多處理 64 幀，再以 setImmediate 讓出事件迴圈                          |
| 控制 opcode | hello、key reply、keepalive 長度明確檢查；32118 只接受 10-byte 控制 payload |
| 未知業務    | 仍拒絕；未註冊的 login codec 不會自動啟用                                   |

保守政策集中於 `config.ts`，不是宣稱原版客戶端的全部限制：

| 資源                     | 上限      |
| ------------------------ | --------- |
| 單幀含標頭               | 32 KiB    |
| 每連線輸入／輸出等待     | 各 64 KiB |
| 連線數                   | 128       |
| 每連線固定 1 秒視窗      | 256 幀    |
| 交握／不完整幀／阻塞輸出 | 各 10 秒  |
| 收不到完整幀             | 120 秒    |
| Server keepalive         | 20 秒     |

每 250ms 檢查期限。新 bytes 不延長既有半包期限；超過 input 上限的 coalesced chunk 也會被拒絕。
未知文字編碼、負計數與非標準長度不可在重構時默默放寬。

### Transport 容器契約

- FrameBuffer／SendQueue 的容量由可信程式設定提供，必須是正的安全整數；正式上限仍由 `config.ts` 決定，不接受封包指定容量。
- `FrameBuffer.take(n)` 只接受 0 到現有 byte 數之間的安全整數；非法值在改動 cursor 前拒絕，`take(0)` 不消耗資料。
- `SendQueue.push(empty)` 是 no-op，不新增項目，也不觸發 write；恢復背壓明確呼叫 `flush()`。
  這使每個保留項目至少占用一個 byte，避免空項目繞過 byte budget 無限增長。
- push 已編碼幀代表移交 bytes 的使用權，呼叫端不可在排隊期間修改內容；不為省複製而重複 encode。
- write 的回傳必須是 0 到本次剩餘長度之間的整數，通過檢查後才更新 offset／queued 計數。
  write 失敗由 Session 關閉連線並 clear，不嘗試猜測 socket 實際送出多少 bytes。

## 6. 測試導航

| 測試檔                  | 重點                                                        |
| ----------------------- | ----------------------------------------------------------- |
| `transport.test.ts`     | buffer、send queue、codec adapter 與 config                 |
| `session.test.ts`       | 分段／黏包、狀態、逾時、限流、背壓與取消                    |
| `integration.test.ts`   | 真實 TCP 與 SQLite 整合                                     |
| `lifecycle.test.ts`     | CLI、訊號、多 process、owner 與 admission                   |
| `storage.test.ts`       | migration rollback／重跑／所有權清理／紀錄不可覆寫          |
| `server-errors.test.ts` | repository 與 telemetry 例外，不洩漏錯誤內容、不洩漏 socket |
| `login.test.ts`         | 離線 byte 契約，未註冊路由的反向確認                        |
| `auth.test.ts`          | Argon2id、有限併發、政策與儲存                              |
| `provision-cli.test.ts` | stdin 管理工具、權限與敏感資料不輸出                        |

新增 bug 修正先增加會失敗的 regression case，再修改程式；不要只讓 mock 與實作共用同一錯誤假設。
密碼、JSON 字串與 native hash buffer 的清除只能是 best effort，不可把測試的 buffer 歸零當作程序記憶體保密證明。

`attempt-limiter.test.ts` 另外驗證來源／帳號配額、追蹤表容量、固定視窗交界與時鐘倒退；元件尚未接入 Session。

`login-attempt.test.ts` 使用實際 AuthenticationService／AttemptLimiter 與受控 hasher，驗證共用額度、每連線 pending、期限與關閉取消；不代表 Session 已接入登入。

`peer-address.test.ts` 驗證 IP 正規化、IPv4-mapped 合併、非法表示拒絕，以及等價來源共用額度／容量；尚未做雙棧實機部署驗證。

`startup.test.ts` 注入啟動公告失敗，確認埠與 DB owner 均釋放；`provision-input.test.ts` 檢查不合作的 cancel、來源錯誤與期限驗證。

## 7. 維護流程

```sh
bun run format
bun run check:runtime
bun run typecheck
```

Prettier 固定為 3.6.2，範圍只在 `server/`；不格式化 `.rev/` 的大型來源或生成表。
正式 TypeScript 7.1 尚未齊備時，`typecheck`／完整 `check` **仍應失敗**，不能以補充診斷掩蓋。
修改協定文件產生器後，另外從 repo root 跑文件重建與 `.rev/audit_handoff.py`。

下一階段仍是完成登入配對與非同步路由的生命週期：限流、期限、關閉後結果丟棄、已驗證的 wire response。
這輪重構不改變上述尚未完成的業務範圍。
