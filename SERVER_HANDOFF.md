# Server 開工交接與驗收清單

## 1. 結論先行

**可以開始 Server 傳輸層與測試骨架；不能宣稱全協定完整、無誤、無疑慮。**

目前另有 **`server/` TCP／session MVP**（Bun 1.4.5 + SQLite），可運行交握與 keepalive；
詳見 [server/README.md](server/README.md)。TypeScript 7.1.x 尚無可安裝版本，正式工具鏈驗收仍阻擋中。
已有真實本機 socket 的合成客戶端整合測試，但尚無原版客戶端登入成功、真實遊戲封包或實機互通證據。下輪不必先解完所有商店／比賽結果欄位，
但每個啟用的功能都必須有自己的已核對封包、狀態轉移與測試，不能直接啟用整張自動表。

本次原始文件複核與方向校正見 [reverse-review.md](server/docs/reverse-review.md)：已修正文案矛盾，後續應聚焦 M2 逐包證據。

### 閱讀順序與唯一來源

| 目的 | 檔案 | 使用方式 |
|---|---|---|
| 開工與驗收 | 本文件 | 手動維護的開發交接，不是封包規格 |
| 協定來源與索引 | [PROTOCOL.md](PROTOCOL.md) | 由 `.rev/make_doc.py` 產生；要改產生器，不要只改輸出 |
| 最新可重跑基準 | [.rev/ref/handoff_audit.md](.rev/ref/handoff_audit.md) | 由 `.rev/audit_handoff.py` 產生，含版本與檔案指紋 |
| 位元組編解碼參考 | `.rev/ref/codec.ts`、`.rev/coder_ref.py` | 演算法參考，缺少完整網路輸入驗證 |
| S→C 客戶端行為 | `.rev/c2h_opcodes.json`、`dispatch_all.json` | 回應 payload 的候選規格；不是 C→S handler 註冊表 |
| C→S 請求來源 | `.rev/h2c_raw_walk2.json`、`h2c_composer.txt` | 依送點、連線與狀態逐一核對；不能只以 opcode 合併 |
| 人工修正 | `.rev/verified_layouts.json`、`verified_layout_notes.md` | 獨立參考、不會自動套用；保留分支 selector 與來源指紋 |
| 未決疑慮 | `PROTOCOL.md` §10、§12.6–12.8；`.rev/ref/sem_struct.json` | 警示清單，不是可忽略的雜訊 |

**證據優先順序**：反編譯／反組譯來源與具體讀寫點 → 有來源的人工修正 → 自動表 → 語意角色推測。
即使工具一致，也可能共享錯誤假設；實機互通是另一個尚未完成的驗證層級。

## 2. 本輪核對與更正

- 重新比對 TypeScript／Python codec 的輸出，並加入 40,004 個合成方向幀測試：四組金鑰、連續狀態步進、空 payload、不同 XOR 尾數、最大參考幀長，以及重複 peek 不改狀態。
- layout 與人工修正測試通過；26 組人工修正 payload 的所有截短前綴都應失敗，尾隨資料會產生警示。
- 全表 layout 稽核、語意異常文字及 JSON 清單重新產生後與基準一致；文件重建逐 byte 一致。
- 主表 4,295 項，其中 3,096 項有 layout；語意表 13,042 列、392 個未對應事件。已核對兩表項目鍵一致且無重複鍵。
- 修正 §9.2：`keyRequest(skey, ckey)` 已是 24-byte 完整明文幀，**禁止再包 `plainFrame(11, ...)`**。
- 修正 §9.2：Server 收到的是 C→S 請求；`sub_5ECE70`、slot 40/43 與 C2H 主表描述的是客戶端行為，不能直接拿來分派 Server 入站請求。
- 修正 §10：同層多群組警示為 68 筆；先前錯用多目標轉送統計而寫成 4 筆。
- 收斂字串結論：`bytes[15]` 等寬度不保證內容是文字或含 NUL；文字編碼仍未確認。

以上不代表重跑全部反編譯提取流程，也沒有消除既有警示。完整執行結果與基準指紋見稽核報告。

## 3. Server 必須遵守的介面契約

### 3.1 方向與狀態

- 專案慣用 **H2C = client → server**、**C2H = server → client**；命名容易混淆，Server API 建議用 `clientRequest`／`serverResponse`。
- `decodeFromClient` 解 C→S；`encodeToClient` 編 S→C。`Coder` 的 tx/rx 是以**客戶端**視角命名，不要顛倒。
- 每條連線有獨立 coder 與緩衝；不要跨連線共用金鑰、序號或佇列。
- `peekFromClient` 只在至少 8 bytes 時呼叫，不推進狀態；拿到完整且長度合法的單一幀才 decode 一次。
- 交握為 `10/明文/空` → `11/明文/key request` → `12/編碼/空`。等待 key reply 時不接受應用層指令。
- 本參考 decoder 的 tag 錯誤會推進序號；失敗後直接終止並丟棄 session，**不要重試或跳幀續解**。
- XOR／tag 不是現代認證加密；不能把可解碼當成身分驗證，也不能把序號當防作弊憑證。

### 3.2 幀與資源限制

下列是 Server 的實作要求，不宣稱原客戶端已具備等價安全防護：

- 在解碼前檢查至少 8-byte 標頭、`8 <= total <= 0x8000`、幀長與標頭宣告一致。
- 對輸出 opcode 做 u16 範圍驗證；payload 上限以 `0x8000 - 8` 作為初期保守限制，實機後再核對。
- 對連線累積緩衝、每次處理幀數、輸出佇列、最大連線數、逾時與速率設定明確上限。
- 控制幀按狀態與 payload 長度驗證，保留 opcode 不可落入一般業務 handler。
- 所有錯誤有可定位原因，但 log 不記明文密碼、完整金鑰或使用者敏感 payload。
- 寫入背壓不得造成重複 encode：編碼會推進狀態；應把已編碼 bytes 排入佇列，再處理未送出的部分。
- 第一階段僅供受控本機／測試環境，不公開暴露尚未驗證的服務。

### 3.3 Layout 不是正式 schema

- `layout.ts` 是分析輔助工具，不是可以不加限制就接收不可信 payload 的通用 parser。
- 不可直接發送 union 的所有欄位；先確認實際 selector、客戶端狀態與唯一分支。
- `str`／定長 bytes 的文字編碼需追蹤客戶端 API 或實機驗證；不要預設 UTF-8，也不要未經證實就改用 Big5。
- 命名 count、signedness、最大筆數、每筆內層長度、缺 NUL 與尾隨 bytes 都要有功能別契約。
- 先核對 Rename／PCBang 的人工修正表再啟用該功能；不要只覆寫一條 layout 字串而丟掉 selector。
- 未知或尚未驗證的 opcode 不猜回應、不補零湊長度；在測試環境記錄後按明確策略拒絕或忽略。
- slot 40 常是客戶端內部命令；不是所有表中項目都能直接作為網路 opcode 發送。

## 4. 尚未解決的疑慮與開發影響

| 優先級 | 問題 | 對下輪的影響／解除條件 |
|---|---|---|
| P0：基礎層 | 已實作且有單元／socket 整合測試；CLI 訊號、128+1 admission 與跨 process DB 所有權已補測；尚未做長期壓測／壅塞 | 詳見 server/README.md，完成剩餘防護驗收再擴充業務 |
| P0：環境 | Bun 1.4.5 已實測；TypeScript 7.1 尚無可安裝版本 | 不擅自替換正式目標；7.0.2 僅為補充型別診斷，待 7.1.x 可用後鎖版驗收 |
| P0：第一條互通流程 | 登入請求、回應、成功／失敗狀態轉移尚未形成已驗證最小流程 | 傳輸骨架完成後，只追一條登入路徑；逐送點核對 H2C 與對應 C2H |
| P1：基本文字 | 客戶端文字編碼、長度以 byte 或字元計算的規則 | 第一個含文字的功能前確認；先測 ASCII 不代表中文已相容 |
| P1：封包判讀 | 254 個 `bounds` 警示群組（154 個項目）；69 筆 count 角色警示 | 不是全部錯誤，也不是全部已驗證；每個啟用功能回查來源 |
| P1：未映射 | 392 個讀取事件、475 列推測映射；3 個文字位移矛盾 | 原表保留基準；Rename 的兩個矛盾已有人工修正，但尚未整合提取器 |
| P1：分支 | VSLobby 5002 的 3 個分支欄位警示、1 個公式警示；另有 8 個旗標差異 | 啟用相關功能前核對，不能把 else 歸屬推論當事實 |
| P2：功能別 | Result s40 1/2 各 85 個未對應事件，其中各 75 個來自子分派 | 不阻擋交握骨架，但阻擋把結算視為已可用 |
| P2：覆蓋 | 49 個語意表項目無欄位；H2C 44 個送點長度未知 | 需依功能追蹤，空表不可視為零長 payload 證明 |
| P2：其他通道 | P2P／plugin、第二條連線 9004、比賽同步與反作弊 | 不納入第一輪 transport MVP；不能因此宣稱完整遊戲已互通 |

`bounds` 的 254 與獨立檢查的 167 採不同彙整範圍，不可混用。詳細解讀見 `PROTOCOL.md` §12.7。

## 5. 工作順序與目前進度

目前已有可運行 transport 與未註冊的登入封包工具，共 78 個測試，以下保留原驗收契約；實際已測／未測範圍以 `server/README.md` 為準。
M0 的 TypeScript 指定版本仍受阻，M1 的 CLI 訊號與 admission 測試已完成，長時間負載驗收仍未完成。

### M0：工具鏈與專案骨架

1. 保持 `.rev/` 為來源與研究基準；在 `server/` 建立獨立應用目錄，不搬動或覆蓋客戶端資產。
2. 確認實際 Bun／TypeScript／SQLite API 與版本，建立 `package.json`、型別檢查、測試命令、lockfile。
3. 從已驗證 codec 建立受控依賴或 adapter，保留來源與回歸測試，不另寫一套未比對的位元演算法。
4. `.gitignore` 排除執行期 DB、logs、capture、依賴與 build 產物；測試 fixture 必須是去識別資料或合成資料。

### M1：TCP transport + session（本輪後第一個主要交付）

建議模組：`protocol/codec`、`transport/frame-buffer`、`transport/send-queue`、`session`、`config`、`logger`。
只實作受控測試 listener、交握與 keepalive，不急著建立帳號／商城資料表。

驗收清單：

- [ ] 同一完整幀的每個切割點、逐 byte 到達、兩幀黏包、完整幀加下一幀半包，均不丟失或重複解碼。
- [ ] hello 與 key reply 正常流、重複 hello、錯誤順序、非空 key reply、未知控制幀都有確定結果。
- [ ] 短標頭、錯誤宣告長度、超大幀、錯 tag、截斷連線不破壞其他 session。
- [ ] 連續多幀 key/sequence 正確；peek 不動狀態；兩條連線互不干擾。
- [ ] 輸出部分寫入／背壓不重新編碼同一幀、不無限制累積記憶體。
- [ ] 使用可控制時鐘測試握手逾時、閒置、keepalive；將實驗政策與客戶端觀察值分開標註。
- [ ] teardown 釋放佇列、timer、socket 與 coder；錯誤 log 不含敏感資料。
- [ ] CLI 可啟動／關閉，整合測試以合成客戶端完成實際 socket 往返。

TCP 不是 HTTP：不要用瀏覽器預覽可開啟與否判定遊戲連線成功。需確認測試客戶端與 listener 間的實際 TCP 可達性。

### M2：單一路徑登入／大廳

來源與 callee 追蹤見 [server/docs/login-trace.md](server/docs/login-trace.md)。
`server/src/protocol/login.ts` 已有離線 packet codec 與測試；15001 的 UI 帳號／密碼來源已定位。
`server/src/auth/` 與 SQLite v2 已有獨立帳號驗證服務及離線建帳工具，但**尚未接網路回應**；
政策見 [server/docs/authentication.md](server/docs/authentication.md)，不能把 backend 驗證成功當作客戶端 wire 互通成功。
**Login s43 1004 的自動表漏掉 `status == 0` 成功臂**：其非負計數分支涵蓋長度為 `77 + 8*n`。
在來源配對與業務語意確認前，Server 不得只回 u32 0，也不得假定 15001／1003 的唯一回應就是 1004。


- 先選一個明確流程，新增逐包追蹤表：方向、連線、opcode、狀態、來源函式、byte layout、預期回應。
- 只註冊該流程的 allowlist，保留其他 opcode 未支援；不要從 4,295 筆 C2H 表自動產生全部 handler。
- 同時測正常／錯誤／重送流程；成功後才定義所需 SQLite 遷移、交易與持久化。
- 資料庫的「逆向索引表」與真正的帳號／角色／房間業務 schema 分開；`PROTOCOL.md` §9.3 不是完整 Server 資料模型。
- 取得合法測試環境中的原版客戶端互通證據，核對第一個中文欄位、狀態切換與重連。

### M3：逐功能擴充

角色 → 大廳／頻道 → 房間 → 後續遊戲功能；實際順序依 M2 的客戶端依賴調整。
每個功能都要追加來源、分支、邊界測試與互通證據；無證據的填充值不能升格成協定規格。

## 6. 一鍵交接稽核

需要 Python 3、Node 22（本輪實測版本詳見報告）；不需 Bun、pefile 或 `idx.pkl`：

```sh
python3 .rev/audit_handoff.py --report .rev/ref/handoff_audit.md
```

此命令在暫存目錄重跑結構檢查與文件產生，比對既有基準，不重建大型反編譯提取表，也不覆寫 `PROTOCOL.md`。
成功只表示基準可重現。**不得把 exit 0 寫成「全協定沒有問題」。**

文件內容更新後先執行 `python3 .rev/make_doc.py`，再跑稽核並檢查 `git diff --check`。
若要改動提取器，另需重跑受影響的提取／語意流程及回歸比較，不能只更新報告來消除差異。

## 7. 下輪開始時的任務摘要

> 先跑交接稽核與 `cd server && bun test`，維護現有 transport/session；不要重建另一份骨架。
> 使用已核對 codec，但在前後加入明確長度與資源限制；修正後的交握只發一次 `keyRequest()` 完整幀。
> Server 入站使用 H2C 證據與 session 狀態，不把 C2H 客戶端分派表當作 Server handler。
> 下一步解除 TypeScript 7.1 阻擋、補剩餘負載驗收，並依 `server/docs/login-trace.md` 推進 M2 單一登入流程；不宣稱原版客戶端已互通。

## 8. Server 結構整理紀錄

- `ServerStore` 統一擁有 DB／owner 鎖；`SqliteSessions`、`SqliteAccounts` 分別負責資料存取。
- Listener 只依賴 `SessionRepository`，不持有帳號權限或 DB close。
- `migrations.ts` 依 user_version 執行，失敗 rollback，成功後才 recovery。
- 可選 telemetry 失敗不阻斷 socket 清理；已加入 repository／logger 故障注入測試。
- 已固定 Prettier 與 `format:check`／`check:runtime`／`check` 指令；完整 check 仍受 TypeScript 7.1 阻擋。
- 維護規則與測試導航見 [server/docs/architecture.md](server/docs/architecture.md)，不代表登入業務已完成。

- 帳號後端支援 AbortSignal：取消等待不釋放尚未完成的 hash 額度；晚到結果不讀 DB，且會清理密碼副本。尚未接入網路路由。

- 新增獨立 AttemptLimiter：固定視窗來源／帳號配額與有界追蹤表；尚未接入 Session，不能宣稱網路登入已有防暴力破解能力。

- LoginAttempt 已組合共用限流／驗證服務與每連線 pending、10 秒期限、關閉取消；尚未在 Session 建立或註冊登入 opcode。

- AttemptLimiter 已使用 peerAddressKey 統一 IPv6 表示及 IPv4-mapped 來源；拒絕 scoped IP／hostname／port。尚未從實際登入路由取得 socket peer，亦非代理信任機制。

- 第二輪登入來源核對：九個直接 1003／1023 送點分三組，不是單一 layout；+190 初始化／命令列分支已定位但有反編譯警告。詳見 [送點證據](server/docs/login-send-evidence.md)。新增 15 個來源指紋與送點清單稽核，不改自動提取表或 wire 行為。

- Server 整理：auth 政策集中、LoginAttempt 最小依賴、main 共用 shutdown；修正 stdin 不合作 cancel 導致逾時後清理卡住。新增啟動公告失敗／輸入清理回歸，74 tests／1134 assertions，wire 範圍不變。

- Transport 邊界補強：take 拒絕小數且不改 cursor；空送出項目不占佇列；容器容量與 write 計數驗證。78 tests／1195 assertions，wire 行為不變。

- 1004 接收鏈已補核：pre-dispatcher 後仍呼叫 Login slot 43，再檢查 +160；-18／-19 與 -2 有不同斷線／狀態副作用。見 [接收鏈證據](server/docs/login-receive-evidence.md)，不代表請求／回應配對已完成。

- 成功轉場續追：command 1 經 5969A0 呼叫 slot 41，EXE vtable 確認 Channel→6125F0；已定位 6134／5201／8310／6078 初始化送點及 PopupFrameCheck 再轉 Channel 路徑。見 [轉場證據](server/docs/login-transition-evidence.md)，非完整實機封包序列。

- Channel 接收續追：6135 首欄位 >0 會送 6099(-1)；5202 兩層 selector 的最小讀取範圍為8／12／26 bytes；6079 在原 H2C 表是請求，未當成6078回應。見 [Channel 證據](server/docs/channel-receive-evidence.md)，網路路由未開放。

- 6100 分支續追：非零狀態4 bytes、成功短分支16 bytes、詳細分支83+4*n；成功可再送6099，但函式結尾仍清+7736。見 [6100 證據](server/docs/channel-6100-evidence.md)，不將原旗標當成可靠等待鎖。
