# Login 成功後：命令佇列、layer 啟用與後續送點

本輪延續原始 H2C 索引與 [1004 接收鏈](login-receive-evidence.md)，核對 **靜態呼叫關係**。
沒有原版客戶端連線／抓包，因此不宣稱已得到完整的實機後續封包序列。

## 1. 72B9F0 是排入內部命令，不是立即送包

`72AF20` 成功尾端以 manager byte +4842 選擇 layer：非零選 1（Channel），零選 106（PopupFrameCheck）。
`72B9F0` 取得 frame command 物件後，依序排入：

1. command 3，目標目前 Login 物件。
2. command 1，目標 layer 14（BackGround）。
3. 若目標物件非 null，再排 command 1，目標 layer 1／106。

`00596190` 配置 12-byte command，+4 存命令碼、+8 存目標物件；
只有 frame 物件 DWORD[47] < 8 才放進 DWORD[39..] 佇列。
所以不能把上述三次呼叫無條件解讀為三個成功執行的命令；容量與物件存在性仍是前提。

## 2. 命令消費與 vtable 證據

`005955F0` 先呼叫 `005969A0` 消費 interface commands，再迭代 active interface 物件呼叫 slot 50。
`005969A0` 使用的佇列位置與 `00596190` 相符：

| 命令 | 消費端的可見操作                                                                                                  |
| ---- | ----------------------------------------------------------------------------------------------------------------- |
| 1    | active 列表未達 8 時，加入或重排目標；frame 的 DWORD[15] 非零才呼叫目標 vtable byte +164（slot 41）               |
| 3    | 在 active 列表找到目標才移除並呼叫 byte +168（slot 42）；若仍有 active layer，呼叫最後物件的 byte +216（slot 54） |

因此 command 1 不只是改旗標，也可能重新執行已存在物件的啟用函式；不能假設它只會在整個程序中執行一次。
command 消費時機是 frame loop，並非 `72B9F0` 同步呼叫目標 slot 41。

直接以 PE32 section／image base 換算 EXE 檔案位移，讀取下列 DWORD，與反編譯函式交叉核對：

| vtable VA                  | slot | EXE 中的 target VA |
| -------------------------- | ---- | ------------------ |
| Channel `01089BC4`         | 41   | `006125F0`         |
| PopupFrameCheck `01079EEC` | 41   | `004481B0`         |
| PopupFrameCheck `01079EEC` | 50   | `00448D80`         |

這三個 entry 已加入可重跑檢查，不只依 PyClassInformer 的名稱推斷。

## 3. Channel 啟用中已定位的送點

`006125F0` 是大型 UI／狀態初始化函式。以下四個明確 call site 在該函式中的可見順序為：

| 呼叫位置  | callee     | 主 TCP 請求 | payload          |
| --------- | ---------- | ----------- | ---------------- |
| 行 275600 | `0061E480` | 6134        | 0 bytes          |
| 行 275961 | `006245F0` | 5201        | 0 bytes          |
| 行 276037 | `00623CA0` | 8310        | 0 bytes          |
| 行 276038 | `005F5210` | 6078        | 4 bytes，DWORD 0 |

這些 callee 都呼叫 `sub_C6E600`；原 `.rev/h2c_raw_walk2.txt` 已列出送點與長度。
`623CA0` 的 M+6702／M+6704 判斷控制 UI 隱藏，不包住最後的 8310 send，不能將其誤認為送包守衛。

**不要過度解讀：**

- 這是四個已核對 call site 的相對順序，不保證它們是唯一送包，也不保證它們之間沒有其他 callee 的送包。
- 同一函式還有 UI 載入、虛擬呼叫與其他 helper；其完整副作用未窮盡。
- 尚未為 6134／5201／8310／6078 證實唯一回應配對，不能只因數值相鄰而自動回覆下一號 opcode。
- 目前 Server 收到這些業務 opcode 仍會依既有策略拒絕，不新增假的空回應。

## 4. PopupFrameCheck 分支可再排入 Channel

可見路徑如下：

```text
slot 41：4481B0
  → base 初始化、448250
  → 僅當 448250 回傳非零：448560 清樣本並設 +256=0、+260=0；4483B0
slot 50：448D80
  → 448DB0
      +256 == 5：448790
      否則：448DF0
  → 448650
```

`448DF0` 在 unsigned +256 <= 4 時累加 float +260；大於 1.0 才讀取一個 render 物件 +268 的值，
寫入 +236 起的樣本槽，增加 +256 並將 +260 歸零。這不是 wall-clock 精確五秒保證。

`448790` 先呼叫 `4488C0`，再 `448CD0(this, 1)`，最後處理 `T_MSG_FRAME_CHECK_02` 訊息。
`448CD0` 只有在 layer 1 物件存在時，排入 command 3 移除自己、command 1 加入 Channel。
`4488C0 → 448BB0` 可見將 manager byte +4842 設為 1，並修改其他顯示相關狀態。

這說明選 106 不等於後續永遠不進 Channel；但 `448250`、UI 資產、樣本值與 frame loop 是否實際成功執行仍需驗證。
本輪沒有宣稱 PopupFrameCheck 整條 callee tree 完全不送網路封包。

## 5. 下一步與驗證界線

1. 對上述 Channel 請求逐個核對候選接收 handler、狀態依賴與初始化資料來源，不先猜回應。
2. 補查 Channel 初始化其他 helper／虛擬呼叫，區分必要與條件式請求。
3. 完整成功流程仍需合法測試環境中的實機封包；靜態鏈無法證明 15001 ↔ 1004 唯一配對。

本輪新增 18 個函式來源指紋；與原送／收鏈合計 43 個，並增加 3 個 PE vtable entry 檢查。
既有 `.rev/login_send_evidence.json`／`check_login_send_evidence.py` 持續承載證據，避免另建重複索引。

```sh
python3 .rev/check_login_send_evidence.py
python3 .rev/audit_handoff.py --report .rev/ref/handoff_audit.md
```

未修改自動提取表、Server codec 或業務路由。
