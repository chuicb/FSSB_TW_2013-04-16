# Login 1004：共同處理與 layer 處理順序

**範圍：反編譯來源的靜態核對，不是請求／回應配對或實機 UI 行為驗證。**
延續原始 `PROTOCOL.md` §3.2／§4.3 與 [登入追蹤](login-trace.md)，不新增 Server handler。

## 1. 同一份 payload 會依序經過兩層

```text
Login slot 50：0072A910
  → CInterfaceLayer::005E77E0（基底 pump）
      → 取出解碼後 opcode／payload／length
      → 非 keepalive：layer byte +160 = 0
      → 005ECE70（pre-dispatcher）
          → opcode 1004：005F0CD0
      → 呼叫目前物件的 slot 43（vtable byte +172）
          → Login 0072AE20
              → opcode 1004：0072AF20
      → 此時才檢查 layer byte +160，決定是否停止本輪取包
```

| 來源                         | 可見證據                                         |
| ---------------------------- | ------------------------------------------------ |
| `0072A910`，行 396251        | 開頭呼叫基底 pump `005E77E0`                     |
| `005E77E0`，行 254639–254647 | 清 +160、pre-dispatch、slot 43、檢查 +160 的順序 |
| `005ECE70`，行 257744–257746 | `case 0x3EC` → `005F0CD0`                        |
| `0072AE20`，行 396400–396402 | `case 0x3EC` → `0072AF20`                        |

兩次分派都傳原始 Src 與 length；`005F0CD0` 推進的是函式內的 local Src，不是替 Login 消耗掉前四 bytes。
slot 43 前沒有檢查 connected／+148／+160，也不使用共同 handler 的回傳值作為「已處理、跳過 layer」的依據。
因此不能在 Server 規格中把 common 與 Login 的 layout 串接成兩段，也不能把共同處理的 return 當作整個 pump return。
這描述的是可見呼叫順序；callee 引發的 UI／物件生命週期副作用仍不能只憑文字順序宣稱已完整驗證。

## 2. 共同 handler 005F0CD0

函式只直接讀取 payload 起始 signed int 狀態碼（+0，4 bytes）；原自動表的 `u32` 是讀取寬度，不表示只存在非負狀態。
它會取得 command／Popup 物件，然後按狀態處理：

| 狀態                              | 可見操作                                                                                                   |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| -18、-19                          | manager byte +6593 = 1；呼叫 `C6E5C0`；分別選 `T_MSG_ENTH_001`／`002`，然後呼叫 `5F7DB0(this, 1, nullptr)` |
| -41                               | `T_MSG_MENTOR_003` → 共用 Popup 設定                                                                       |
| -38、-37、-36、-35、-34、-32、-31 | 分別使用 `T_MSG_LEAGUE_012`／020／019／018／017／016／015 → 共用 Popup 設定                                |
| -28、-27、-26、-25、-24           | 分別使用 `T_MSG_LEAGUE_014`／013／012／007／005 → 共用 Popup 設定                                          |
| -23、-22、-21                     | `T_MSG_MATCH_018`／`T_MSG_LEAGUE_006`／`T_MSG_LEAGUE_001` → 共用 Popup 設定                                |
| -40、-39、-33、-30、-29           | 直接 return，不進共用 Popup 設定                                                                           |
| 其餘（包括 0、-50）               | switch default；沒有該分支專屬的 payload 讀取或直接 manager 寫入                                           |

共用 Popup 設定是 `784EB0(...,2,1)`、`7855F0(...,0,0,0,0)` 與 command 1。
不根據訊息資源名稱推定完整業務錯誤碼名稱。

### -18／-19 的斷線與 helper

- `00C6E5C0` 使用主連線單例 `11FAA60`，呼叫 `00C728F0`。
- `00C728F0` 在 connected 非零時關閉 socket、清 connected，並推入 status 5。
- `005F7DB0` 遇 null 訊息參數會改用 `T_MSG_MATCH_013`，並再次取得 Popup、設定文字與 command；另寫 Popup byte +868、DWORD +872，callback 命令為 999。
- 因此不能只看到前面的 ENTH 資源選擇，就宣稱使用者最後一定看到該訊息；helper 與後續 Login handler 都可能再次設定同一 UI。

## 3. Login handler 0072AF20

此函式重新從原始 +0 讀狀態。非零一律進錯誤 UI 路徑：

| 狀態     | Login 分支                                                |
| -------- | --------------------------------------------------------- |
| -51      | `T_MSG_NET_044`                                           |
| -50      | 額外複製 +4 起 128 bytes，交給字串處理函式                |
| -31      | `T_MSG_NET_048`（共同 handler 此前已選 LEAGUE_015）       |
| -11      | `T_MSG_NET_005`                                           |
| -3       | `T_MSG_NET_008`                                           |
| -2       | `T_MSG_NET_003`；另呼叫主連線斷線並設 Login byte +440 = 1 |
| 其他非零 | `T_MSG_NET_004`，包括 -18／-19 在此 switch 沒有專屬 case  |

錯誤路徑前段雖依全域 `11B6948`、狀態 -1 與物件 DWORD +432 選 callback 2／3，
但行 396581 又無條件設定 callback 3。不能僅截取前段就宣稱 -1 最終一定走 callback 2；完整 callback／UI 消費行為仍需續追。

成功路徑仍需完整的 `77 + 8*n` 最小讀取範圍，見 `login-trace.md`；本輪另補核：

- `005A7FB0(manager, 1)` 僅直接寫 manager byte +328 = 1，不能據此命名成完整的「已登入」狀態。
- 37-byte 尾欄寫入 manager +1527，與部分 1003／1023 送點讀取的位置相同；這是欄位資料流線索，不是請求／回應唯一配對證明。
- 成功路徑也有其他 callee、內部 slot 40 命令與 `72B9F0` 轉場，不可用四 bytes 成功碼替代。

## 4. 對 Server 的約束

1. backend 的 `invalid-credentials`／`busy`／`timeout` 不可任意映成 -2、-18 或其他原版狀態碼；有些會造成斷線及 UI 副作用。
2. `1004` 的共同 `u32` layout 不是完整 Login 回應，更不是額外的包頭。
3. 目前仍沒有證明 15001、各種 1003／1023 分別如何對應 1004 或其他回應。
4. 下一步應追成功轉場的啟用／命令消費路徑與下一個實際送點；不能因以上靜態核對就啟用網路登入。

## 5. 證據保存

新增核對的 10 個函式已加入 `.rev/login_send_evidence.json`，與既有送點證據合計 25 個來源指紋；
另記錄 receive_chain 供人工閱讀。名稱保留以免產生平行重複索引。

```sh
python3 .rev/check_login_send_evidence.py
python3 .rev/audit_handoff.py --report .rev/ref/handoff_audit.md
```

檢查只偵測來源漂移與直接送點清單變化，不會自動證明呼叫語意或 UI 顯示結果。
自動提取表、人工 layout 與 Server wire 行為均未改動。

後續：成功轉場的命令消費、slot 41 與已定位 Channel 請求，見 [轉場證據](login-transition-evidence.md)；該階段證據庫擴充為 43 個來源指紋與 3 個 PE vtable entry；最新數量見 [稽核報告](../../.rev/ref/handoff_audit.md)。
