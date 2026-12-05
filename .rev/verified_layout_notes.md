### 12.8 人工核對修正表（v20 起，持續補充）

本節包含 Rename、PCBang 與後續補核的 Login 三個案例。**自動產生的 v17c 主表與 v19 語意表尚未覆寫**，因此上節統計仍是原始分析結果，警示數不會因本節而減少。
機器可讀版本為 `.rev/verified_layouts.json`；它是獨立參考，現有 reader 不會自動套用。
先依 `(class, slot, opcode)` 選項，再依 payload 子命令選分支，不可把所有分支串起來。

#### A. PopupRenameConfirm s40 0：互斥分支，不是連續六段名稱

來源：`007C4500`。函式參數 `a3` 是 `_DWORD *`，故 `a3 + 1` = byte +4、`a3 + 2` = byte +8；
只有 `(char *)a3 + N` 才直接表示 byte +N。先前筆記混用 C 指標位移與 byte 位移，已更正。

`*a3` 是 +0 的 u32 子命令。`Src = a3 + 1`，接著 switch 只會執行其中一組：

| 子命令 | 讀取欄位（皆為 payload byte 位移） | 修正 layout | 最小涵蓋長度 |
|---|---|---|---|
| 0、1 | +0 u32；+4 u32；+8 bytes[15]；+23 bytes[15] | `u32 subop u32 bytes[15] bytes[15]` | 38 bytes |
| 2、3 | +0 u32；+4 bytes[17]；+21 bytes[17] | `u32 subop bytes[17] bytes[17]` | 38 bytes |
| 4、5 | +0 u32；+4 bytes[15]；+19 bytes[15] | `u32 subop bytes[15] bytes[15]` | 34 bytes |

- 0/1 額外的 u32 寫到物件 byte +740（`this + 185`）；此處不猜它的業務名稱。
- 每組複製的目的地都是物件 byte +704 與 +721；目的地位移不可當作 payload 位移。
- 其他子命令只讀取並儲存 +0 的 u32，隨即 return；內部命令 `a2 != 0` 則不進入此段。
- 38／34 是**涵蓋已觀察讀取的最小長度**，不是宣稱實際封包必須剛好這麼長。
- `memcpy` 本身不檢查 NUL；修正表保留 `bytes[n]`，不憑這個函式宣稱字串一定有終止字元。

**已確認的錯誤**：舊表把不同 case 串成 `u32 u32 bytes[15] bytes[15] bytes[17] bytes[17] bytes[15] bytes[15]`。
它不能直接當作任何單一分支的 payload 規格。21→55、19→87 的兩個文字位移矛盾由此產生。
通用提取器如何保留這種巢狀 switch 的分支，仍待修正；本節不代表通用問題已解決。

#### B. CreateChar_PCBang s43 8503：界限在可變長度陣列之後

來源：`008996E0`。前四個 u32 位於 +0、+4、+8、+12；`v18 = a2[4]` 位於 +16。
`Src = a2 + 5` 從 byte +20 開始，每次讀取 u32 都推進 4 bytes：

1. 讀取 `v18` 個道具值 `v19`；第 i 筆位於 `20 + 4*i`（從 0 起算）。
2. 迴圈結束才讀 `v16`，位於 **`20 + 4*v18`**，不是固定 +24。
3. 每筆外層記錄讀兩個 u32，再讀本筆的 `v17`，最後讀 `v17` 個 u32。

明確命名計數欄位後的 layout：

```text
u32 u32 u32 u32 u32 v18 {u32}xv18 u32 v16 {u32 u32 u32 v17 {u32}xv17}xv16
```

若第 j 筆記錄起點為 `R[j]`：

```text
R[0] = 24 + 4*v18
R[j] = 24 + 4*v18 + sum(k < j, 12 + 4*v17[k])
v17[j] 的位移 = R[j] + 8
全部讀取後的游標 = 24 + 4*v18 + sum(j < v16, 12 + 4*v17[j])
```

**重要修正**：目前語意表的 `off=20` 是公式常數，不一定是絕對位移。`v19` 與 `v16` 即使常數相同，
前者在迴圈內、後者在迴圈後，不能合併。同理，+24 的列是第一筆記錄的起點常數，不是 `v16`。
更深層的長度依每筆 `v17[j]` 而變，不能把不同筆的 `v17` 當成同一常數做乘法。
`unused in handler` 也不代表沒有消耗該 u32：此處確實讀取並寫入配置的物件陣列，只是工具未辨識後續用途。

本公式與測試以**非負計數**為前提。原碼以 signed 計數比較，負值還會傳入配置函式；
目前沒有證據可把負計數當成合法封包，也沒有驗證所有極端值的客戶端行為。

#### C. 可重跑的驗證與限制

```sh
python3 .rev/check_verified_layouts.py
node --experimental-strip-types .rev/ref/verified_layout_test.ts
```

- 來源檢查不依賴 `idx.pkl`，以函式內容指紋偵測來源變更；**指紋一致不等於語意已自動證明**。
- 26 組合成 payload：Rename 的 6 個子命令、PCBang 的 15 組計數情形，以及 Login 的 5 組成功／失敗分支。
- 按 handler 的讀取順序直接組 bytes，再用修正 layout 解析，逐值檢查並回寫比對。
- 每組 payload 的所有截短前綴都應解析失敗；多一 byte 應報告尾隨資料；未知 Rename 子命令不可選到既有分支。
- PCBang 的通用 parser 仍會提示「同層多群組」；測試明確保留這項警示，未全域關閉它。
- 以上是靜態來源核對與合成資料測試，**沒有實機封包、沒有客戶端互通驗證**。

#### D. Login s43 1004：補上成功臂（Server 開發階段確認）

來源 `0072AF20`；原表只有 `u32 | v77: {-50: bytes[128]}`，漏了 `v77 == 0` 分支。
人工修正表現在以 +0 的 **signed i32** 選擇分支：

| 狀態 | layout | 最小涵蓋長度 |
|---|---|---|
| 0 | `u32 status bytes[21] u32 u32 u8 u8 u32 count {u32 u32}xcount bytes[37] u8` | count 非負時 `77 + 8*count` |
| -50 | `u32 status bytes[128]` | 132 bytes |
| 其他非零 | `u32 status` | 4 bytes |

count 位於 +35，第一筆記錄在 +39；兩個尾欄位在 `39+8*count` 與 `76+8*count`。
DSL 的 u32 不表達全部 signedness：+25 及每筆第二個值按 signed int 使用；詳見
[server/docs/login-trace.md](server/docs/login-trace.md)。

`server/src/protocol/login.ts` 是未註冊的封包工具，**不是已完成的登入服務**。
來源指紋包含 dispatcher、UI 帳號／密碼來源、15001 送點與相關 callee；
15001 與 1004 的唯一配對、launcher 語意及後續狀態仍未驗證，不能僅據此啟用網路回應。
合成測試額外把人工 DSL、直接組 bytes 的 fixture 與 Server codec 互相比對。
