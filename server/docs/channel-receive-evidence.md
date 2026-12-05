# Channel 初始化：候選接收與明確的後續送包

延續 [登入轉場證據](login-transition-evidence.md)，本輪回查原始 C2H／H2C 索引及 handler。
**「候選接收」不是已證實的請求／回應配對；以下不會啟用 Server 路由。**

## 1. 方向與配對狀態

| 已定位 C→S 初始化請求 | 本輪檢查的 S→C handler                                | 可以確認／不能確認                                                             |
| --------------------- | ----------------------------------------------------- | ------------------------------------------------------------------------------ |
| 6134，0 bytes         | 6135 → `0061E530`                                     | Channel 有此接收入口；唯一配對尚未證實                                         |
| 5201，0 bytes         | 5202 → common `005F1330` + Channel slot 48 `00622D10` | 同一 payload 依序經兩層，布局由 selector 決定；不能只取 Channel 的 8-byte base |
| 8310，0 bytes         | 8311 → `00617DA0`                                     | 8311 寫入與 8310 helper 讀取相同的 UI 旗標，提供資料流線索；仍非唯一配對證明   |
| 6078，DWORD 0         | 尚未確認                                              | **6079 在原始 H2C 表是客戶端請求，不可直接當回應**                             |

原始 `.rev/h2c_raw_walk2.txt` 的 6079 送點包含 `006CA430`、`006DCC60`、`00AF27B0`，長度有 8／12 bytes。
目前 C2H 主表未列 6079；「表中沒有」也不等於完整客戶端必無該接收路徑。

## 2. 6135 的四欄位與 6099

`00617160` 的 `case 0x17F7` 呼叫 `0061E530`，直接讀取四個 DWORD：

| payload 位移 | 讀取後的可見用途                                                                                       |
| ------------ | ------------------------------------------------------------------------------------------------------ |
| +0           | 寫 Channel +252，按 signed int 是否 <=0 分支                                                           |
| +4           | 寫 Channel +240；大於零時啟用 `button_create_character`                                                |
| +8           | signed local，與 16／27／41 比較；設定 Channel +277／278／279，再寫 manager +6688／6689／6690 與 +6692 |
| +12          | 寫 Channel +332                                                                                        |

直接讀取最小涵蓋長度為 16 bytes；沒有從本函式證明原版要求 exact length。
不直接將這些欄位命名成角色數、欄位數或等級，除非後續 callee／實機證據支持。

- 首 DWORD <=0：迴圈三次呼叫 `905640`／`905660` 處理三個物件。
- 首 DWORD >0：Channel +248 = -1、+7740 = 0，呼叫 `61E7A0(this, -1)`。
- `61E7A0` 設 Channel DWORD +7736 = 1，送 **C→S 6099、4-byte 值 -1（FF FF FF FF）**。
- 接著仍有 `61F960`、`616910` 等 helper；本輪不宣稱全部副作用已追完。

因此隨意以全零回覆 6135 不只是「空資料」：它會選不同狀態分支，也不會走上述直接 6099 送點。

## 3. 5202 的兩層分支讀取

Channel pump `00614670` 呼叫基底 `005E77E0`；其 pre-dispatcher `005ECE70` 的 0x1452 → `005F1330`。
之後 Channel dispatcher `00617160` 的同一 opcode 呼叫 vtable byte +192（slot 48）。
EXE 的 Channel vtable `01089BC4` slot 48 實際指向 `00622D10`，已加入 PE entry 檢查。

令首 DWORD 為 selector，第二個 DWORD 為 value：

| selector | common handler 讀取            | Channel handler 讀取 | 兩者直接讀取的最小涵蓋長度 |
| -------- | ------------------------------ | -------------------- | -------------------------- |
| 2        | +0／+4                         | +0／+4／+8           | 12 bytes                   |
| 3        | +0／+4                         | +0／+4／+8           | 12 bytes                   |
| 26       | +0／+4；+8 起16 bytes；+24 u16 | +0／+4               | 26 bytes                   |
| 其他     | +0／+4                         | +0／+4               | 8 bytes                    |

這是同一份 payload 的重複讀取，不是先後串接兩個結構。
原 common 自動表 `u32 u32 u128 u16` 是分支上限，不能要求所有 selector 都有 26 bytes。
原 Channel 表的 base total=8 也不能被當成所有 selector 的完整最小長度。

可見副作用：

- common selector 51：選 `T_MSG_CLUB_064`。value==1 且 selector!=26 時，設定 Popup 訊息。
- common selector 26：將 16-byte 區域及 u16 傳給 `5A7CB0`，另呼叫 `A750F0`／`A75180`／`A75060`。
- `5A7CB0` 使用 **`sprintf(destination, Format)`**，並把 u16 寫到 manager +320；不能只滿足長度就傳任意 bytes。
  這裡看到的是格式字串使用需求，不是已確認該欄位業務名稱或完整安全編碼規格。本輪不新增 encoder。
- Channel selector 2：value==3 時排入 layer 46，依第三 DWORD 1／2 寫該物件 +188 為 0／1。
- Channel selector 3：第三 DWORD 交給 `5B8800`／`5B9200` 等處理，並影響 UI；值為2時設 manager byte +5601=1。

## 4. 8311 的 count 與 UI 狀態

`00617160` 的 `case 0x2077` → `00617DA0`：

- 先清 manager WORD +270。
- +0 讀 signed count n；非負時逐筆讀兩個 DWORD，最小涵蓋長度為 **4 + 8\*n**。
- 第一欄為 selector，第二欄等於0時才觸發以下分支：
  - 50：顯示 notifyplaycount UI。
  - 160：清 +270，設 byte +6702=1，顯示 dormancyevent UI。
  - 170：設 byte +6703=1，顯示 avatarsupply UI。
  - 180：設 byte +6704=1，顯示 vipsupply UI。
- 未知 selector 仍消耗該筆兩個 DWORD，再繼續。

負 count 的迴圈會立即結束，但這不等於負值是合法協定。本輪不以它作為可接受 payload 的政策。
8310 helper `623CA0` 會讀 +6702／+6704 以控制 UI，再送請求，形成一條可定位的狀態關聯。

## 5. 本輪的實際進展與下一步

- 新確認可見鏈：`6135 → 首欄位 >0 → 6099(-1)`。
- 確認 5202 必須同時看 common 與 Channel selector，避免將 base／union 上限當完整 schema。
- 將 6078／6079 的方向混淆明確排除，未假定新回應。
- 下一步優先追 `6099` 送點上下文及候選 `6100` 的分支／資料來源，並檢查 6078 的其他上下文。

新增8個函式指紋後，該階段證據庫合計 **51 個來源指紋、4 個 PE vtable entry**；最新數量見 [稽核報告](../../.rev/ref/handoff_audit.md)。
可重跑 `.rev/check_login_send_evidence.py` 與 `.rev/audit_handoff.py`。
所有長度結論都是指定 handler 的靜態最小讀取範圍，不是實機 exact-length 或請求／回應認證。

後續：6099 caller、6100 的4／16／83+4\*n分支及旗標清除順序，見 [6100 證據](channel-6100-evidence.md)。
