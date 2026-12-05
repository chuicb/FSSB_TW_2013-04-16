# 帳號與密碼驗證後端

## 範圍與狀態

已提供 SQLite 帳號儲存、離線管理員建帳與非同步密碼驗證服務。
**這是新 Server 的明確政策，不是從客戶端還原出的原版帳號資料庫。**

- 尚未接入 `Session`，不提供自動註冊、不發送 `1004`，也不宣稱原版登入互通。
- 已驗證封包欄位與未知部分見 [login-trace.md](login-trace.md)。
- `AuthenticationService` 成功只回傳內部 account UUID 與 login，不會拿 UUID 猜測客戶端的數值 ID 欄位。

## 模組

| 檔案                          | 責任                                                          |
| ----------------------------- | ------------------------------------------------------------- |
| `src/auth/accounts.ts`        | Repository 介面、ASCII 測試政策、固定欄位 credentials adapter |
| `src/auth/service.ts`         | 有限併發、管理員建帳、驗證與等待後重新檢查                    |
| `src/auth/provision-input.ts` | 有大小／時間限制的管理輸入                                    |
| `src/storage/accounts.ts`     | SQLite 參數化查詢，不另開第二個 DB owner                      |
| `scripts/create-account.ts`   | 只接受 stdin 的離線管理工具                                   |

密碼 adapter 位於 `src/auth/password.ts`：集中 `PasswordHasher` 介面與 Bun Argon2id 實作；service 不直接耦合 hash API。

帳號長度、hash 參數、併發與期限的常數集中在 `src/auth/policy.ts`；改政策需一併核對此文件與測試，不能順便改 wire 的 41／33-byte 固定欄位。

## 初期帳號政策

- login：1–40 個 ASCII 英數或底線；**區分大小寫**，不 trim、不 case-fold、不做 Unicode normalization。
- password：1–32 個可列印 ASCII bytes（0x20–0x7E，包含空格）。這只是相容於已觀察 UI byte 長度的測試政策，**不是正式密碼強度標準**。
- 不猜測中文編碼，非 ASCII 會明確拒絕；正式服務需另外訂定強度、復原、變更與編碼規則。
- `credentialsFromFields` 只接受 41／33-byte 固定欄位，必須有非空 NUL 結尾內容；第一個 NUL 後的填充不視為憑證。
- 固定字串、reserved 欄位與其他未知 packet 欄位都不當作認證祕密。
- 所有網路端業務 opcode 仍未啟用；目前此政策不會改變原有 transport 行為。

## 儲存與 migration

SQLite schema 從 v1 升到 **v2**，migration 的唯一來源為 `src/storage/migrations.ts`；
`ServerStore` 先取得所有權，再依版本套用 migration，同一交易保留原 session 表並建立：

```text
accounts
  id             TEXT PRIMARY KEY       內部隨機 UUID
  login          TEXT UNIQUE COLLATE BINARY
  password_hash  TEXT NOT NULL          Argon2id 編碼字串（含 salt／參數）
  enabled        INTEGER CHECK 0/1
  created_at     INTEGER                建帳時間
```

- 不儲存明文密碼、原始登入 payload 或憑證歷史；帳號不受 session 的 10,000 筆保留規則刪除。
- 密碼雜湊採 Bun `argon2id`，`memoryCost=19456 KiB`、`timeCost=2`，每次建帳由函式庫產生 salt。
- 舊版程式應拒絕較新的 schema；升級前備份，沒有自動降版機制。
- 使用既有 DB owner 鎖，管理員建帳時必須先停止同 DB 的 Server。
- CLI 與 Server 入口設定 umask 077，**只影響新建檔案**；既有 DB、備份與目錄權限須由管理員檢查。
- 密碼雜湊也屬敏感資料，不能公開 DB／WAL／備份。此功能不提供磁碟加密。

## 有限併發與驗證行為

`src/auth/password.ts` 集中實作 Bun Argon2id adapter，`service.ts` 只依賴 `PasswordHasher` 介面。
每個服務實例預設同時最多 2 個 hash／verify，沒有等待佇列，超出直接回 `busy`。
將來接路由時應**共用單一服務實例**，不能每個請求各建一份來規避上限。
初始化會建立一次隨機 dummy hash；未知與停用帳號仍執行 dummy verify。

這只是消除明顯的「帳號不存在就立即返回」路徑，**不是固定耗時或抗帳號枚舉的完整保證**。
語法不合法的輸入仍會提前拒絕；DB／系統負載也會影響時間。

- 未知帳號、錯誤密碼、停用帳號皆回 `invalid-credentials`。
- hash／DB 失敗回 `unavailable`，不向呼叫方攜帶原始例外、密碼或 SQL 參數。
- 驗證 `await` 完成後重查帳號 ID、enabled 與 hash；等待期間停用或更換 hash，該次驗證失敗。
- 重複建帳依 SQLite unique constraint 保護，不覆寫既有 hash；競爭建帳只有一方成功。
- 複製呼叫方 password bytes，工作結束後清除自有 buffer；不修改呼叫方記憶體。
- 這不是記憶體保密保證：JS JSON 字串、native hashing 複本及 GC 行為不能保證立即清除。
- 併發上限不是登入嘗試速率限制；未接網路前仍需設計每來源／每帳號限流、等待期限與 session 關閉後的結果丟棄。

## 離線建立測試帳號

先停止使用同一份 DB 的 Server，從 `server/` 目錄執行。工具接受一份 JSON：`login`、`password`，
最多 1024 bytes，stdin 必須於 10 秒內結束；拒絕其他 key、命令列參數與直接 TTY 輸入。
不接受 `:memory:`，避免建立後立即遺失。

範例先以 Python 的隱藏密碼輸入讀取憑證，再啟動 Bun 並透過 stdin 傳入 JSON。
因此密碼不放 shell history、argv 或環境變數，也不會在使用者輸入期間耗掉 10 秒 stdin 期限：

```sh
python3 -c 'import getpass,json,subprocess; login=input("Account: "); password=getpass.getpass("Password: "); raise SystemExit(subprocess.run(["bun","run","account:create"], input=json.dumps({"login":login,"password":password}), text=True).returncode)'
```

如不使用預設 DB，可先 `export SERVER_DB=/受控路徑/server.sqlite`（不要把密碼放環境變數）。
成功只輸出 `account-created` 與 UUID；重複帳號回 `account-exists`。
`storage-unavailable` 請先檢查 Server 是否仍持有 DB、路徑權限及 schema 版本；不會印原始輸入。

## 驗證與未完成項目

測試涵蓋真實 Argon2id、重啟後驗證、停用／錯密碼／未知帳號、競爭建帳、忙碌上限、
呼叫方 Buffer 隔離、自有 buffer 清除、等待中停用／換 hash、DB 關閉後失敗、v1→v2 migration，
以及實際 CLI 子程序、stdin 限制、owner 鎖與輸出不洩漏憑證。

尚未完成：網路登入 handler、每帳號節流、密碼重設／變更 API、帳號復原、角色資料、
非 ASCII 政策、客戶端 wire 成功欄位與登入後狀態。不能把這個 backend 成功結果直接當作 wire 登入成功。

## 驗證取消與期限

`authenticate(login, password, signal?)` 接受可選 `AbortSignal`，維持未傳 signal 的既有行為。

- 已取消的請求不查 DB、不啟動 hash；進行中取消會讓呼叫端取得 `{ ok: false, reason: "cancelled" }`。
- 取消原因不會被回傳或寫入 log，以免洩漏呼叫端的敏感內容。
- **取消等待不等於中止 Argon2id**。底層工作真正完成／失敗之前，仍占用併發額度；不會因反覆取消而無限制啟動工作。
- 工作使用的密碼副本要等 hasher 不再讀取後才歸零；呼叫端 buffer 不會被改動。
- 已取消工作的晚到結果會被丟棄，晚到 rejection 會被處理；完成後不再重新讀取 repository，避免碰到已關閉的 DB。
- 正常成功／失敗與取消都會移除 abort listener。已回傳的成功結果不會被後續 abort 撤銷；路由仍須在套用結果前檢查 session 狀態。
- 驗證前保留帳號 id／hash 的快照，避免 repository 回傳的可變物件在 await 期間被原地修改而繞過重新檢查。

期限由呼叫端政策決定，例如傳入 `AbortSignal.timeout(milliseconds)`，或在連線關閉時呼叫 controller.abort()。
這裡不新增預設逾時，也不建立背景排隊機制。原生 hash 若永久不完成，其額度也不會自動釋放；需要操作層處理，不應假裝取消了原生工作。

此 API 尚未接入網路；每來源／帳號限流、session 狀態檢查與可信 wire 回應仍待實作。
管理員 `provision` 不支援取消，避免讓呼叫端誤以為取消就保證沒有建立帳號。

## 登入嘗試限流元件（尚未接線）

`src/auth/attempt-limiter.ts` 的 `AttemptLimiter.take(source, login)` 在 hash 之前決定是否允許嘗試。
不讀帳號 DB、不保存密碼、不建立 timer；**目前沒有由 Session 或 AuthenticationService 自動呼叫**，不能把它視為已生效的網路防護。

預設是新 Server 的保守測試政策，並非原版協定要求：

| 項目             | 預設                               |
| ---------------- | ---------------------------------- |
| 共用固定視窗     | 60 秒，使用 monotonic clock        |
| 每來源 IP        | 20 次／視窗                        |
| 每帳號           | 5 次／視窗；區分大小寫，與 DB 相同 |
| 來源／帳號追蹤表 | 各最多 4096 個 key                 |

- 每個 Server 共用一個 instance，不能每連線重建；重啟會清空，不是分散式或持久限流。
- source 必須由可信 socket adapter 提供 peer IP；不可使用封包欄位或任意代理標頭。AttemptLimiter 會先用 `peerAddressKey()` 正規化，再讀寫來源額度。
- 有效嘗試先消耗來源額度，再檢查帳號額度；帳號拒絕或帳號表滿仍消耗來源額度。來源表滿不新增 key。
- 帳號額度只計入獲准嘗試，後續 hash 失敗、busy 或取消均不退還；成功也不重設。
- 未知帳號同樣計數，不從拒絕結果推論帳號是否存在；對外如何映射仍需已核對的 wire 規格。
- 表滿採拒絕新 key，不踢掉舊 key，避免用大量新帳號刷新既有額度；下一個視窗清空後恢復。
- 無效 IP／帳號不建立紀錄；這類輸入仍需由 transport 的幀限流與輸入檢查處理。
- 視窗到期才在下一次有效 take 清空；無流量時記憶體仍有上界，不需背景 sweep。

固定視窗在交界附近可能形成接近兩倍額度的短時間突發，並非 sliding-window 保證。
共用 NAT 使用者會共享來源額度；攻擊者也可能耗盡某帳號額度或全表容量造成拒絕服務。
正式部署需依實測調整、監控與上游防護，不能只憑此元件宣稱防暴力破解完整。

## 每連線登入協調元件（尚未接入 Session）

`src/auth/login-attempt.ts` 的 `LoginAttempt` 將上述元件組合起來：

```text
一個 Server 共用：AuthenticationService + AttemptLimiter
每個連線各自建立：LoginAttempt(trustedPeerIP, auth, limiter)
  authenticate → 單一 pending 檢查 → 限流 → 有期限的驗證 → 再檢查關閉／期限
  close        → 永久拒絕新嘗試，取消目前等待
```

- 預設驗證期限 10 秒；建構時可指定 1–60000ms 整數。這是新 Server 政策，不是客戶端協定常數。
- 同一連線同時只允許一個 pending，重複呼叫回傳 `pending`，不排隊；transport 幀限流仍不可省略。
- 每次結束都清除 timer 與 pending 狀態；一般失敗／逾時後可重試，但限流不退款，未完成 hash 仍占用共用服務額度。
- `close()` 可重複呼叫，且不可重新開啟；回傳 `closed` 而非晚到的登入成功。
- `await` 後重新檢查關閉與 monotonic deadline，避免 timer 延遲執行時放行已逾期結果。
- 限流／backend 例外對外只回傳固定 `unavailable`，不附原始錯誤內容。
- 成功只回傳 account，不保存已登入狀態，不保證 session 在呼叫端取得結果後仍存活；真正路由仍須在套用結果前檢查 session。
- `close()` 應先於 shared store.close()；同一 Server 的 coordinator 必須共用 auth 與 limiter，否則會繞過全域額度。

目前沒有在 `server.ts`／`session.ts` 建立這個元件，也沒有傳送任何登入封包。
來源 key 正規化已完成；從 socket 取得可信 peer IP、session 狀態轉換、已核對的 wire 回應仍是接線門檻。

## 來源位址 key 契約

`transport/peer-address.ts` 僅處理 IP literal，不查 DNS、不讀代理標頭、不發送網路請求。

- IPv4 使用嚴格四段十進位；拒絕縮寫、前導零、整數與十六進位形式，避免 URL parser 的寬鬆 IPv4 轉換。
- IPv6 先以 `isIP` 驗證，再用本機 WHATWG URL serializer 產生小寫／零壓縮表示。
- `::ffff:192.0.2.1`、`::FFFF:C000:201` 與 `192.0.2.1` 使用同一來源 key；不能藉不同寫法取得額外配額或占用多份追蹤容量。
- 只合併 IPv4-mapped 範圍。IPv4-compatible、NAT64、6to4 不當成相同 IPv4；`::1` 也不等同 `127.0.0.1`。
- 拒絕主機名稱、空白、方括號、附帶 port、代理清單與 scoped IPv6（例如 `fe80::1%eth0`）。Scoped 位址需額外的介面識別政策，不能直接移除 zone 後混為同一來源。
- 正規化只合併文字別名，不驗證位址來源是否可信，也不把 IPv6 /64 合併為同一來源；輪替真實位址、共用 NAT 與分散式攻擊仍需部署層政策。

目前測試覆蓋純函式與限流使用路徑；未宣稱已驗證雙棧實機 socket 或代理部署。

## 管理輸入清理契約

`readProvisionInput` 在取得 reader 前驗證期限：必須為 1–2147483647ms 的安全整數，避免 timer 溢位或無效數值改變期限。
逾時／超量／讀取錯誤均清除 timer、歸零內部輸入 buffer、釋放 reader lock。
來源的 cancel promise 可能永不完成，因此清理只發起 cancel 並處理 rejection，不等待來源承諾；這不保證外部 producer 自己已停止。
來源拋出的原始錯誤不會直接傳出，統一轉成固定 `invalid-provision-input`。
