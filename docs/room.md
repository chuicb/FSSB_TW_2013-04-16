# 房內流程：四人名單、準備鍵、載入與開局

[總覽與重跑](../README.md) · [上一站：大廳選房](lobby.md) · [主線分派](flows.md#3-lobby房間與開局) · [選場](ui.md#1-room從一個箭頭走到換圖) · [場上與 Host](peer.md) · [比賽及結果頁](match.md) · [服務設計的邊界](server-design.md#411-房內準備與載入) · [下一站：開場與復位](opening.md)

**四個名字都在，四個狀態都是 1，為什麼「遊戲開始」還是沒啟用？** 在 Room 的一條重畫路徑，算準備數時看畫面有名字的格子，算人數時卻只看名單裡**沒標記**的節點。在下方四人例中，兩隊各有一人被標記，程式就會拿 4 跟 2 比。把這兩人的狀態改為 0，這次比較反而通過。

載入時也有類似的落差：自己的 `0` 和 `100` 都能走到同一個進度送點；別人那列存 `30`，卻可以顯示 `30%`、`100%` 或只剩名字。下面分開看**讀到的欄、留在本機的值、畫面的要求、實際走到的呼叫點**。各例都是本版指令和資源支持的條件推演，不是一場比賽的封包紀錄。

| 想查什麼 | 本文實例 | 從原檔重算的明細 |
|---|---|---|
| 四人都準備了？開始鍵可以啟用卻不顯示嗎？ | [四人狀態都是 1](#四人狀態都是-1) · [一次重畫後還會改](#一次重畫後還會改) | [按下、放開和兩個開關](generated/room-buttons.md) · [81 個設定點](generated/room-gates.md) · [18 組準備例](generated/room-ready.md) |
| 大廳何時改模式？同一個選值會換到哪個版面？ | [從大廳到房間](#從大廳到房間) · [同一個選值兩種版面](#同一個選值兩種版面) | [進房與重新查詢](generated/room-entry.md) · [4010、8024、6033](generated/room-settings.md) |
| 剛換隊，為什麼還會消失？同一列如何進比賽？ | [換隊後還在刪除名單上](#換隊後還在刪除名單上) | [6017、6030 的讀取位置](generated/room-roster.md) · [查名、標記、刪除與計數](generated/room-members.md) |
| 位置 7 是 All 嗎？房長和隊長能同時亮嗎？ | [四個名字三種排法](#四個名字三種排法) · [位置圖和選單值](#位置圖和選單值) | [排格、畫框和姿勢](generated/room-slots.md) · [兩版面板與三條選圖路徑](generated/room-panel.md) · [下拉選單](generated/room-dropdown.md) |
| 右鍵選誰？等待圖消失就能開始嗎？ | [右鍵和房長](#右鍵和房長) · [等待圖和整房等待](#等待圖和整房等待) | [選區、給權與退場](generated/room-chief.md) · [6199 即時與暫存](generated/room-wait.md) |
| 哪兩鍵送出相同的內容？左右箭頭一定反向嗎？ | [準備、開始與取消](#準備開始與取消) · [人數箭頭和練習選項](#人數箭頭和練習選項) | [動作與確認視窗](generated/room-actions.md) · [人數、地圖、觀戰](generated/room-options.md) · [FreeCourt 的練習鍵](generated/room-practice.md) |
| 倒數到 5 就開始嗎？為何同樣說「其他玩家沒有回應」？ | [倒數的五和更新的五](#倒數的五和更新的五) · [同一段文字兩條分支](#同一段文字兩條分支) | [7025 和兩組計時](generated/room-counter.md) · [6021、6047、6025、8070](generated/room-replies.md) |
| 同一頁載兩次？進度為什麼會倒退？ | [載入畫面怎麼選](#載入畫面怎麼選) · [進度零也會送出](#進度零也會送出) · [同樣存 30 的三種畫法](#同樣存-30-的三種畫法) | [6076 與 23 個載入點](generated/room-loading.md) · [本機圖號與他人文字](generated/room-progress.md) |
| 進度 100 後通知誰？移掉 Loading 就回房嗎？ | [三處 6031](#三處-6031) · [移除載入層之後](#移除載入層之後) | [首次工作與返回](generated/room-complete.md) · [ReplayRoom、Room_AI 與 VSLobby](generated/room-handoff.md) |
| 房長會成為 Host 嗎？開始鍵送的是 6024 嗎？ | [房長和 Host](#房長和-host) · [同一批命令兩個次序](#同一批命令兩個次序) · [誰呼叫 6024](#誰呼叫-6024) | [四張資源表與三條命令列](generated/room-layers.md) · [32112、狀態欄與 Logic 的三個分支](generated/room-transition.md) |
| 怎麼驗算？ | [重跑與驗收](#重跑與驗收) · [重算準備鍵與載入進度](#重算準備鍵與載入進度) · [查表時要帶哪些鍵](#查表時要帶哪些鍵) | [逐表查詢](../README.md#房內與載入的查詢) · [合成測試](../tools/audit/test_room.py) |

**記號。** `S` 是畫面工廠 3 Room，`M` 是 S+1228；`D` 是工廠 4 Loading。`I` 是[系統 v23 回傳的共用資訊物件](ui.md#先核對物件才有資格比位移)（[大廳篇](lobby.md)的 G），`R` 是其名單節點 +8 的角色資料。`R+16` 是隊，`R+696` 是槽，`R+736` 是日誌字串中的 `iChief`。`Q` 是 `11B5ED8` 物件 +268 的另一個狀態。位移以 byte 計，格號、陣列、虛表槽都從 0 起；`#84` 則是指定 BML 根下的子項序號，從 0 算，包含 version 和 type。TWN、FreeCourt 分別指 `ui_room_2e_twn.bml`、`ui_room_freecourt_2e.bml`。

`829260` 等為十六進位 VA，`L589542` 是反編譯 C 行。`6017` 等應用 ID 用十進位；方向從客戶端看。讀取量只算同一條路的輸入，不含外層標頭或本機複製。`Room.v40(1)` 是對特定物件的本機命令，跟主線 ID、Task 的畫面命令 1 都不同。[版本與證據界線](../README.md#輸入指紋與引用方式)適用於全篇。

## 四人狀態都是 1

取 `M=0`，格數欄 `I+4752=6`，版型 `I+4760=0`。本機是 A、chief=1。名單依次為 A、B、C、D，隊號 `0,1,0,1`。兩隊各自從外往內放，名字落在格 **0、7、1、6**。以控制項齊全、沒有等待、各次查名結果相同為基準。下表每列只改明列的條件。

這個例子還要開 `11B690C`，以下稱 **Ready 旗**。`AE8E10` 的直線初始化只見 `AE914A` 寫 0，沒有證據說這版運行時一定會開。`ui_room_ready.bml` 有六張圖和兩顆鍵；它們指的 `ui_room/ready.png` 在本批包索引**未見**。下表的「圖格」指要求顯示，並非看到圖案。

| `room-ready` 例 | 有標記 | R+704 恰為 1 | 未標人數（隊 0:1） | 準備計數 | 要求顯示的圖格 | 開始鍵：內層 → 外層 |
|---|---|---|---|---:|---|---|
| `all` | 無 | ABCD | 2:2 | 4 | 0,1,6,7 | 0/1 → **1/1** |
| `marked` | CD | ABCD | 1:1 | 4 | 0,1,6,7 | 0/1 → **0/1** |
| `onlyAB` | CD | AB | 1:1 | 2 | 0,7 | 0/1 → **1/1** |
| `oneMark` | D | ABC | 2:1 | 3 | 0,1,7 | 0/1 → 0/1 |
| `noSprites` | 無 | ABCD | 2:2 | 4 | 無 | 0/1 → 1/1 |
| `waiting` | 無 | ABCD | 2:2 | 4 | 0,1,6,7 | 0/1 → 0/1 |
| `hidden` | 無 | ABCD | 2:2 | 4 | 0,1,6,7 | 0/0 → **1/0** |

最後一欄每一對是**啟用 / 顯示**。這兩個值來自按鈕自己的 v8、v9，能從 BML 的 `enable / visible` 讀取點追到物件 +64、+68。開始和暫停都是 anim 按鈕，兩者在 normal 狀態的目標矩形都是 `923 621 70 58`。知道座標、某次設圖或其中一個開關，還不能判定按下、放開都會命中。

1. **算格。** `829260` 用各格名字回查 R。Ready 旗開、M≠5、版型≠2，R+704 恰為 1 才對計數 `v142` 加一，值 2 也不算。`noSprites` 只把 I+5708 改成 1，就略過顯示，仍算四格。改為版型 2 則連這次計數也沒有。
2. **算人。** `834A00` 分隊計算首 byte 為 0 的 R。`marked` 的 C、D 都有名字，卻不在這兩個數裡。判斷要求兩隊人數相等，且**兩隊人數和等於計數**。`oneMark` 雖有 2+1=3，仍因隊數不等而不過。
3. **看誰最後寫。** `82B48A` 先呼 `831840` 設按鈕。回來後，這個房長分支還要 S+1853=0，才會在 `82B5BE` 對開始呼 v8(1)。`waiting` 改的是 S+1853；`hidden` 改的是 I+6604=1，內層已關掉兩個開關，外層只補啟用，留下 **1/0**。

本機另有 S+1852。`6017` 操作 1、2 讀到 R+704 時，還要旗開、名字同 `11B1920`，才把「恰為 1」寫進去。M=0、旗開、chief=0 的人依此值交替開 Ready 或取消準備；chief=2 不走這一支。M=4、旗開、版型≠2 還有尾段六次增量，四人例的最後計數可以是 10，不表示有十人。見[重畫與末次要求](generated/room-ready.md)。

### 一次重畫後還會改

如果是從 `4010` 進來，取 `all` 條件不變：`81306F` 呼 `82BA60`，`81307A` 呼 `829260`。後者內部的 `831840` 留下 **0/1**，返回後改為 **1/1**。回到 `4010`，`81319C` 又呼一次 `831840`，這次回到 **0/1**。只在 `829260` 的尾端記一次，會少看最後一次變化。

`room-setters` 保留 `831840` 的 81 個實體呼叫；`room-button-writes` 另列其他函式對五個按鈕指標的 80 個呼叫。前者有 75 處經查名後的暫存、6 處用 S 上的指標；後者都依 S 上的欄位。`room-gates` 的 `blocks` 是套用次序；同一顆鍵要分 v8、v9 各取最後一次，**沒寫的保留舊值**。這個讀法也適用於[倒數和復原](#倒數的五和更新的五)。

## 從大廳到房間

[大廳篇](lobby.md#三種滑鼠操作)追到取鍵、檢查和參加。換到 Lobby 收件端，四個讀取器都有提案把背景與 Room 放上畫面的分支。用 a、b、c、d 表該支依次讀的欄位，只有 `8006` 的 d 是 1 B，表中其他欄各 4 B。

| Lobby 收 | 條件 | 交給 `805F10` 的 M | 在兩個畫面命令之前或之後 |
|---|---|---|---|
| `3006` | c=0，a=0 / 1 | 0 / 5 | 後 |
| `8020` | a=0 | 1 | 後 |
| `3008` | d=0，a=0 / 1 | 0 / 5 | 前 |
| `3008` | d=0，a 不是 0、1 | 此處未設 | 仍提兩個命令 |
| `8006` | b=0 | 1 | 前 |

**先提命令並非先執行。** `596190` 只在命令數小於 8 時把指標放進畫面命令列。處理端 `5969A0` 的命令 5 只留指定者（這裡是 14 BackGround），命令 1 才追加或把既有者移到最後（這裡是 3 Room）。還得看空間和 Task+60 才能走到 Room.v41 `806050`。這也解釋了為什麼不能拿 `3006` 呼叫的先後決定 v41 看到舊 M 還是新 M。

`805F10` 有 25 個直接呼叫，取值只有 0、1、2、4、5。`831840` 有 M=3 的分支，不等於已找到設 3 的入口。M=5 主版用 FreeCourt，其他用 TWN。v41 的一段會把 I+4057 複製到 `11B1920`，再走下表。**每個查詢都是 4 B 零**，不是空本文。

| M | 這一段的查詢次序 | 這一段寫 I+4752 |
|---|---|---|
| 0 | 6018、6034 | 4 |
| 5 | 6018、6034 | 6 |
| 1 | 6018、8023 | 0 |
| 2 | 6018 | 未寫 |
| 4 | 6018、7302、6034 | 未寫 |

同樣看見查詢也可能是刷新。例 `8014` 次值 0，首值 1 和 2 都設 M=2；只有前者在這裡查 `8023、6018`。`842C80` 則先 `6018` 再 `8023`。各點、命令與例外見[進房分支](generated/room-entry.md)。

## 同一個選值兩種版面

`M`、`4010` 第一欄 S+1232、房型 I+4740、格數 I+4752、版型 I+4760、標籤 byte I+4828 有各自的來源。先用 [Room 的三支讀取器](generated/room-settings.md)算輸入位置：

| 收 | 算到哪裡 | 可辨的寫入 |
|---|---|---|
| `4010` | 前 91 B，每列 `4,2,4`，尾 20 B；`11B6A99` 非零再 4 B | +54 才是房號，+58 是列數 n。輸入列步長 10、本機步長 12。+99+10n 寫格數，+103+10n 是選值 |
| `8024` | `62 + 5×4 + 23 = 105` B | 房號在 +0。五對短值後另讀一個 DWORD，+86 的格數不同才改；+90 的短值只取低 byte 寫標籤 |
| `6033` | 首兩個 DWORD 不是 `1,0` 也要讀第三欄，合計 12 B；命中才讀到 24 B | 命中時 +12 是格數、+16 是選值、+20 寫 I+4768 |

`4010` 取 n=3，旗關讀 141 B、旗開 145 B。兩者的格數都從 +129 開始，選值都從 +133 開始。`812E73` 的 4 B 複製在反編譯 C 只剩游標前進，漏掉它會把這兩個位置都提早 4 B。

- **同樣選值 1。** 標籤 0、S+1296=6，`4010` 寫版型 0，`6033` 卻寫 1。改為標籤 6、S+1296=10，前者寫 1、後者寫 2。原因是 `4010` 這支先比標籤 6，`6033` 直接比 S+1296。空欄和寫 0 也要分開。
- **同一個房型欄。** `4010` 在 +91+10n 把 4 B 放進 I+4740，馬上又用 M 和標籤覆寫。`82BA60` 畫設定時再判一次。M=5、標籤 4 得 **16 → 128**，標籤 6 則為 **16 → 沿用 16**。差別會一路影響[選哪個 Logic](#誰呼叫-6024)。
- **同樣六格。** 房型 0、I+6604=0 時，M=0 取 `3on3`；M=1、標籤 0 取 `3 on 3`，標籤 3、6 則可取「錦標賽」、「ShowTime」。文字表用 CP950、按原 CRLF 行號定位，匯出的字串依 `text_index` 去掉頭尾空白。

## 換隊後還在刪除名單上

`6017 → 813C60` 先讀操作和隊號兩個 DWORD。下表每行**包含**這 8 B，是一次獨立輸入。`5A8980` 比的是節點 +9 的名字，回傳節點 +8 的 R；`R+0` 才是標記。查名不會自動忽略有標記的人。

| 操作 | 本次讀取 | 名單行為 |
|---|---:|---|
| 0 | 8 B | 全部標成 1，節點還在 |
| 1 | `150+4n` B | 依名新增或更新，舊列清標。n 是查物品目錄的圈數；另有固定六次 Mission，已含在 150 裡 |
| 2 | 27 或 43 B | 讀完名字和 chief 暫值才看是否命中。命中才再讀 16 B，可改隊、槽和 chief，沒看到清標 |
| 3 | 23 B | 取名字，命中可處理畫框並逐名刪除 |
| 4 | 8 B | 先收集仍有標記的名字，第二圈依名刪除 |

**照 `room-mark-example` 走前五步。** 初始 A 在隊 0、B 在隊 1。操作 0 標記兩人，操作 1 只更新 A。接著操作 2 將 B 改到隊 0、chief=2。現在 `5A8C50()` 回 2，依名 `834880("B")` 回 2，按隊 `834A00(0)` 卻只回 1。再對 C 做操作 2，找不到名字，止於 27 B。操作 4 只刪 B。若更新 B 用的是操作 1，這個結論就不成立。

同一支共用尾段可到 `7096`（另有條件）和 `6200`，再呼 `829260 → 82BA60`。這和 `4010` 重畫順序相反。`room-log-fields` 的 18 個名稱取自格式字串和實際取值點，沒有把 R+704、+708、+710 合稱為一個「準備」欄。見[標記和兩種計數](generated/room-members.md)。

**另一支 `6030 → 816B00` 才有 14 欄。** 假定 n 個名字都對到物件，每人 113 B，末段 m 對；首尾另有三個 DWORD，合計 `12+113n+8m`。n=6、m=3 為 **714 B**。這裡的 n 不是上表的物品數。

1. 按名取得 R，先拿**原有的** R+16 和有號短值 R+710 判分組，`816E0F` 才把這一列的新隊號寫到 R+16。不能把查名不成當成已證實的另一種短列。
2. `816E9A` 寫 `R+52+4j`，j=0…13。本機同名還會寫 `I+4056+40+4j`。再來五個 DWORD 的讀序是 `3,4,0,1,2`，展開技能時卻先處理 `0,1,2`。`817233 / 81724E` 是本機複製，不另加 24 B。
3. [逐欄表](generated/room-roster.md)對到[能力與技能](gameplay.md#名單與面板)；物品碼另看[查表與第二個值](appearance.md#實例同一碼的兩個查詢值)，球衣看[兩次取號](appearance.md#背號-23-在哪一張圖)。Room 的長度不套到 Lobby 或 GameLogic。

`816B00` 還在 `817298` 寫[量表物件的 +84](gauge.md#從另一個物件找到量表)。場上若再重置，這一欄會清零；不能把房間所寫的值直接代入比賽時的分格。

**R+108 接的是另一塊。** `6835 → 8168C0` 命中名字後，清 560 B 再按兩層索引累加。例 `R+288` 和 `R+448` 分別在[六人傳球例](passing.md#兩個加值分屬兩位球員)影響傳者的分母與對手的權重。這些值不是 `6030` 的第 15、16 個基本能力；也不能把兩次收件的長度相加。

## 四個名字三種排法

沿用 A、B、C、D，補上各自的**隊、槽**：`A(0,1) B(1,0) C(0,0) D(1,1)`。看 `829260` 最後把名字放到 S+264+72k 的哪個 k。下表只列有名字的格。

| M | 版型 | 定位依據 | 按格號遞增列出名字 |
|---|---|---|---|
| 0 | 0 | 各隊出現的順序 | 0:A、1:C、6:D、7:B |
| 1、4 | 0 | 槽號，右隊用 7 減槽號 | 0:C、1:A、6:D、7:B |
| 1 | 2 | 槽號，右隊用 9 減槽號 | 0:C、1:A、8:D、9:B |
| 5 | 0 | 全表順序，最多看六格 | 0:A、1:B、2:C、3:D |

把四人的順序整個倒過來，M=0 就換成 `0:C、1:A、6:B、7:D`，M=1 的這兩例卻都不動。反過來，若只留 A、C 並給相同的槽 1，M=1 時 C 會蓋過 A 的格名，名單仍有兩個節點。

- **空格也有隊。** M=0、格數 6 的原例，放完四人後兩隊人數相等，先在格 5 填右隊，再在格 2 填左隊。只寫隊，不寫名字。空格的 `slotwait` 可選 1 或 2（紅、藍的「正在等待其他玩家」），跟 `wait` 的 `WAITING...` 不同。隊欄 −1 才是此例的 `slot` 圖 2（CLOSED）。
- **角色框不是名字框。** `S+280+72k` 是畫框，`S+312+72k` 才存名字元件。寬版格 9 給 `B91380` 的參數是 `(642,86,1)`，不是 BML 的文字矩形。`837170` 有用槽號選姿勢的路，`829260` 另有用 k 的後備路。例 M=4、B 的槽 0、格 7，兩表分別給 `ROOM_B_H_3`、`ROOM_A_A_5`，不代表播了兩段。見[排格與姿勢](generated/room-slots.md)。

## 位置圖和選單值

**一個 7，兩張圖。** 在 TWN、M=1、I+5714=0，`8024` 每對的第一個有號 short 若為 7，給位置圖 1（All）。把另一處的 R+688 也設為 7，`829260` 找到 R 時卻要求圖 9（−）。兩者不是同一個欄。旗開後，`829260` 這一段只寫暫值，不按換算結果選圖。

還有第三個入口 `6186`：兩個 short 分別是格號和鍵。它直接查跳表；32 個鍵對應的選圖與略過結果和 `8024` **換算後**的表相同。例如鍵 20 在 `6186` 要求圖 10（SG/SF），而 `8024` 取 20、旗開時換為鍵 4、圖 6（SF）。見[同一位置組的三條路](generated/room-panel.md)。

### 下拉選單的 21

TWN #38…42 是五個 `button_combo_position_` 加尾碼的鍵。分別把尾碼 0…4 存到工廠 50 Dropdown；類型 6、10 由版型決定。`11B6840` 分出一般 9 鍵和 ex 11 鍵；I+4248=0 時還有一組關閉要求。回傳時是 Room.v40 **命令 20**，兩個 DWORD 為尾碼和按鈕值。找本機名時卻只掃格 0…2，未命中沿用 0。

以 ex #11 `button_pf_c` 為例，圖左是 `PF/C`，右邊的字卻是「控衛&大前鋒」。按鈕值是 **21**。用回傳後的判斷區分它到底和哪些位置相配：

| 該格的舊值 | 這條分支的送點 | 原因 |
|---|---|---|
| −1，空名 | 6185 | 只送格和新值兩個 short |
| 0（C）或 3（PF） | 未到 | 舊位置符合 21 的比較 |
| 5（PG），有名字 | 6185、4005 | 先送兩個 short，再送 15 B 名字 |

`button_close` 也有值 8；舊值 0…2 和 3…6 走法不同。不能只按圖字把它當作無動作。詳見[88 組新舊值](generated/room-dropdown.md)。

## 右鍵和房長

`chief` 不是圖號。M=1 的 chief=1 可以同時要求「房長」和「隊長」兩張圖 1。chief=2 只要求隊長圖 1，不是房長圖 2。M=5 的主面板沒有這個隊長組。按鈕條件有的要恰為 1，有的只要求非零。

右鍵 `0x204` 進 `82F9B0`：

1. 先看當時的 `selectzone` 四界，**不含邊界**；左鍵按鈕的命中測試則含邊界。取格中畫框的角色，回名單比 R+720。命中時 R+710 或等待格旗非零就返回。
2. 若進工廠 29（P），這裡用類型 3。M 為 0、1 或 5，且本機 chief 非零、異名、不忙（S+188、189 都不等於 1），才見 P+1271 置 1。P+1272=2 可以只關「給予室長權限」，保留「驅逐」。這是兩顆鍵的啟用要求，非權限裁定。
3. 回 Room.v40 命令 2，首值 5 的給權分支可到 `6131`，首值 4 的驅逐分支可到 `4005`。後者和位置選單共用同一送點。收到 `4006` 時則取兩段各 15 B，拿**後一段**和 I+4057 比；同名時 M=0、5 可到 `4001`，M=1 可到 `8007`。

另看 `6132`：名字留在 S+1703，工廠 19 提示是否接受。若回到 Room 命令 26，首 byte 非零才取這個名字送 `6133`。沒看到這些按鈕或送點直接把 R+736 改成 1。`6134` 在這版是 **Channel 的送點**。詳見[右鍵與確認視窗](generated/room-chief.md)。

## 等待圖和整房等待

`6199` 在 Room、GameLogic 都先取 4 B 的 n，完整圈每次取名字 15 B、旗 1 B。n=2 時一般例讀 36 B，但 **Room 的 M=5 只取 4 B**，這條路不清格、不寫 S+1853。GameLogic 的同號處理器則可把兩欄留到之後取用。

**同一格寫兩次。** 設 A 在格 0、B 在格 1，群組和名字都找得到。A0 表 A 的輸入旗為 0。下表只到 `829260` 重排之前。

| 依序輸入 | 最後仍顯示等待的格 | S+1853 |
|---|---|---:|
| A1、B1 | 無 | 0 |
| A0、B1 | 0 | 1 |
| A0、A1 | 無 | **1** |
| A1、A0 | 0 | **1** |

旗 0 選 `WAITING...` 並置格旗 1，非零改圖 0、格旗 0。**格旗看最後一次；整房旗只要這一輪遇過符合條件的 0 就為 1。** 這也不是本機準備欄 S+1852。

**同一份暫存寫兩次。** 假定 GameLogic 先存 A0、B1，再存 B0，中間沒有清範圍。第二次把 I+7308 改為 1，卻是把 B0 加到後面。此時 Room.v41 若從頭取一筆，取到的是 **A0**。M=5 不套用這些列，返回後仍可到 `80896C` 清範圍。詳見[兩條 6199 路徑](generated/room-wait.md)；這不是連續收件的實測紀錄。

## 準備、開始與取消

左鍵放開經 `C3A6A0`，名稱與按下時相符後，normal 到 Room.v10 `81BD40`，anim 到 Room.v11 `823C60`。下表從各自的名稱分支往下追，**不表示畫面當時允許點擊**。

| 入口 | 直接作用或條件 | 可能到的主線送點 |
|---|---|---|
| Ready / ReadyCancel | 旗開時各自先要求自己 v8(0)，兩路隨後都呼 `812190` | **同為 15301，空本文** |
| 遊戲開始 | M=0、4、5；改開始和暫停鍵，關選項、寫 S+1853=1，呼 `812240(1)` | 6022，4 B 零 |
| 暫停 | 累加 S+1880；另有 M=4 的按鈕寫入，呼 `812240(0)` | 6046，4 B 零 |
| 換到另一隊 | 查本機，取 `1−原隊`，對面未標人數要小於 3 | 6020，4 B 隊號 |
| 取消隊伍賽 | 依序看 I+5708、房型和標籤、開關和模式等 | 可直接到 8702 或 8011，也可能先提命令 21 或 32 |

- `15301` 的本文沒有 S+1852。從這個送點看不出按的是準備還是取消，更不能當作收到名單已更新。`6022` 也不是[Logic 的 6024](#誰呼叫-6024)。
- 換隊鍵在 Ready 旗開時還先查「S+1852=0，或 chief=1 且 S+1853=0」。`6021` 首值 −6 的文案卻是「各隊成員數限制為5人。」兩個數字都不能單獨定義實際容量。
- 工廠 19 的相同文字不一定對應相同命令。`T_MSG_MATCH_076` 可設 22 或 32；首 byte 非零回到 32 才有 `6046 → 8011`。22 則依當時 M 選 `4001` 或 `8007`，都在 `836C74` 送 4 B 零。另一路直接呼 `8123D0` 的 `4001` 是 **8 B**。`send.tsv` 的 `836C74` 記為 `arg`，要接 `room-actions` 才有這些常數。見[按鍵和送點](generated/room-actions.md)。

### 人數箭頭和練習選項

**人數左右鍵可以同向。** M=0、房型 0，在同一初始值分別按左右，`82D530` 兩次都算 `2 → 4 → 6 → 2`；原值 10 也到 2。格數 4 時兩邊 `6032` 都是 `1,0,0,6`。TWN #68、69 的四個目的矩形卻全為零，不能從這兩段程式斷言台版能用它換人數。

- M=1 另有 `6089 / 8710`。收 `8711` 的 6 寫 I+4828、清 **I+4748**、改版型 1，沒在這一支把 I+4740 或格數改成 6。
- M=5 的 FreeCourt #27、28 有面積，分支交 `1−原隊` 給 `6020`，未見換隊鍵的 `<3`。`observer` 兩箭頭則重看 S+224，送 `8750` 的一個反向 byte。和[地圖鍵的 −1、+1](ui.md#1-room從一個箭頭走到換圖)不同。詳見[四排箭頭](generated/room-options.md)。
- FreeCourt #40…43 和 [time_score 的 #29…32](generated/clock-hud.md) 目標重合。練習鍵用 S+1392、1396 算出方法、細項的提案。例本機 chief=1，從「籃板」`(1,−1)` 按方法右，得到「封阻／灌籃」`(2,0)`。若 I+7348、7352 已是 `(2,0)` 就不送；若仍是 `(1,−1)` 則到 `8804`。在 `(2,0)` 按細項左，提案是「封阻／跳投」`(2,2)`。

`8805` 要查 **Common → v36**。三個讀者都讀 12 B；Room 取後兩欄寫兩對位置，再 `831840 → 82BA60`。GamePlayGround 的首值 −1、另有檢查的提示不能套給 Room。見[練習開關與寫入](generated/room-practice.md)。

## 倒數的五和更新的五

「遊戲正在開始，倒數 5 秒」的數字取自 `7025`。另外兩個比較在 Room.v50，累加後先寫回單精度再比；不是拿那個 5 繼續倒數。

| 來源 | 條件例 | 這次會做什麼 |
|---|---|---|
| `7025 → 817990` | 首值 2，次值 5 | 依身分改按鈕。1…5 都有聊天文字和 `55F230(47)`；0 不出這行，改傳 48 |
| v50，S+2108 | `4.75+0.25=5.0` | 還沒過 **>5**，S+2124 保留 |
| 同上 | `5+0.25=5.25`，其他條件齊 | 清 S+2124；chief=1 才設 S+1853 並嘗試開始，chief=2 只清前者 |
| v50，S+1888 | `2.75+0.25=3.0`，S+1884 非零 | 已過 **≥3**，清 S+1884。有條件對開始呼 v8(1)，沒有送開始 |

S+2108 的開始分支還要 M=4、I+5708≠1、版型 0 或 1、S+2252 與 S+2124 都是 1、`11B6B24=1`。`4010` 能啟動累加的分支看的是另一個 **`11B6B20`**。兩者在初始化末次寫入都為 0。S+1888 達標後重新查本機，仍為 chief=1 才往下走。M=5 另走六格處理，其他 M 比的是**含標記的節點數為偶數**，不是比兩隊未標人數。詳見[三個來源](generated/room-counter.md)。

### 同一段文字兩條分支

`6047` 的首值 0、1 按兩側選字，不是成敗碼。另兩個 ID `6025 / 8070` 在 Room **共用** `80D696 → 818590`。先讀一個 DWORD，M=4 且值不是 −8，會先清 S+2252 並出「即使取消隊伍戰，也不會遭受處罰。」再存到 S+2136，分零與非零。

| M=4 首值 | 先出上述文字 | 嘗試 Loading.v40(2) | Popup 鍵尾 | `7855F0` 次數 | 切層支 |
|---:|---|---|---|---:|---|
| −10 | 是 | 是 | NET_025 | 2 | 否 |
| −8 | 否 | 是 | 無 | 0 | 否 |
| −2 | 是 | 是 | NET_025 | 1 | 否 |
| 0 | 是 | 否 | 無 | 0 | 是 |

`NET_025` 都是「其他玩家沒有回應」。−10 設兩次但只到一次 `788350`。−8 雖沒有這些彈窗，仍走非零復原。對 chief=1，這個復原段和 `6047` 都能啟動上面的三秒比較；只有 `6047` 在 `819990` 另呼 `831840`。`host` 例的開始鍵於 `6047` 返回時已為 1/1，非零復原則停在 0/1。見[四個 ID、三個讀者](generated/room-replies.md)。

## 載入畫面怎麼選

`6076` 在[主線未辨識複製的 42 個 ID](generated/receive-gaps.md)中。Room `80D6C2 → 817690` 雖沒找到直接讀欄，卻能改 I+4812，並在 Task 1、畫面 4 都取得時提 **Interface 命令 1**。這是要求加入 Loading，不是給 Loading.v40(1) 的進度，也不證明 `6076` 的本文為空。

`I+5708=1` 保留舊的 I+4812，仍提命令。其餘先看 `11B6A18` 是否為 1，再看 `44AF40()` 結果的 +4、+16、+20 等。`room-6076` 的 `six` 例會寫 11。若走到 `Loading.v41 → 6E76A0`，先清 D+248、249，設 I+6760=1，**不是拿 11 直接拼檔名**。

取 `room-loading` 的條件，除明列外為非 club、房型 0、版型 0、I+4736=0、活動值 −1、三個載入開關關閉：

| 例 | 原 I+4812 | 條件變化 | 依序要求的 `ui_loading` 版面 |
|---|---:|---|---|
| `six` | 11 | 無 | `ui_loading_3.bml`（預設臂） |
| `double` | 4 | `11B6958` 開 | **5、5**，兩處呼叫同一檔 |
| `random` | 4 | 上一開關和 `11B6A1C` 開，I+4736=2、版型 1 | 5、**14…17 之一**、premiumslot |
| `event` | 4 | `11B6A1C` 開，I+4736=2、活動值 7 | 活動模板、premiumslot，未改成 10 |
| `vs` | 4 | `11B6A1C` 開，房型 64 | vslobby，沒有 premiumslot |

先分 club、另一套開關 `11B6980` 和 VS。上述關閉是試算的輸入；在 `AE8E10` 的直線初始化，`11B6A1C` 反而先寫 0 再寫 1。走到數字表前，活動模板優先，沒有活動且 I+4736=2 才先改為 10。數字表的 10 還得版型 1 才取 `rand()%4+14`，否則取 12。`ui_loading_13.bml` 有檔也不屬於這四個亂數候選。另有 `ui_loading_4.bml`、`ui_loading_club_4.bml` 和活動模板在這批定義中未見命中。詳見[23 個載入點](generated/room-loading.md)，沒有假定後一檔會覆蓋前一檔。

## 進度零也會送出

**畫自己的進度，走 Loading.v40(1)。** 在 D+144 非空的分支，兩個本機欄位各 4 B。第一欄按 float 轉整數，先將百、十、個三格設圖 0，再補數字。`loading_01.png` 的圖 0 是零面積；圖 1 才是數字 0，圖 10 是 9。19 份含 `vartexgroup_progress` 的定義各有三個目標，11 個圖源則逐一相同。

| 轉換後 | 百、十、個圖號 | 看到的數字候選 | `7303` 本文 |
|---:|---|---:|---|
| 0 | 0,0,1 | 0 | 4 B 整數 0 |
| 9 | 0,0,10 | 9 | 這次不送 |
| 10 | 0,2,1 | 10 | 4 B 整數 10 |
| 99 | 0,10,10 | 99 | 這次不送 |
| 100 | 2,1,1 | 100 | 4 B 整數 100 |

`6EB8E4` 看除以 10 的餘數，為零才到送點 `6EB955`。**沒有拿上次的值比較。** 所以 0…100 這 101 個試值中有 11 個符合，並不意味一局必有 11 次，也沒有據此推定上下限。

- v41 中 `6E92EC → 6EBF30` 清 D+252 的進度串列。房型不等於 64 才依名單補非本機名字和 0，並在 `6EC2B4` 呼本機 `(0.0,3)`。首次載入的 `6EA55F` 則有 `(100.0,0)`。
- 兩處都可送 `7303`，兩處都不由第二欄改 `text_loading`。這段只對第二欄 1 選「正在下載遊戲角色...」，2 選「正在下載遊戲介面...」。這裡的 3 不是命令 3。

### 同樣存 30 的三種畫法

**畫別人的進度，走 Loading.v40(3)。** `7304` 的 Room `835F40` 和 VSLobby `AAB1D0` 都有這條轉交。`6EBC2A / 6EBC51` 取 15 B 名字和 4 B 值，共 19 B，不加命令 1 的 8 B。不能用這兩支推論 `7303` 一定引出 `7304`。

設本機名為 Me，初始列 `A:0,B:0`。照 `room-7304` 的五步看：

| 送入命令 3 的名和值 | D+148 | D+252 內各列 | 呼重畫 |
|---|---:|---|---|
| A:40 | 0 | A:40,B:0 | 否 |
| Me:90 | 1 | A:40,B:0 | 是 |
| C:20 | 1 | A:40,B:0,C:20 | 是 |
| A:10 | 1 | A:10,B:0,C:20 | 是 |
| B:100 | 2 | A:10,B:100,C:20 | 否 |

非本機才按名改第一筆命中的節點 +24，找不到就追加。是否重畫則另比 **D+148 恰為 1**。所以能改列不畫、能沒改就畫，A 的 40 也可以降到 10。多了一筆 C 不代表 Room 名單多了一個成員。

再獨立給 `6EC2D0` 的首列一個值 30。假定名字唯一、查得到 R、兩種元件齊，`11B687C` 或 `11B69A8` 非零（`flags=1`），I+6744=0。**這不是 Ready 旗**。

| 版型 | 房型 | Q | R+710 | 格 | 名字旁的文字 |
|---:|---:|---:|---:|---:|---|
| 0 | 128 | 0 | 0 | 4 | `30%` |
| 0 | 128 | 0 | 1 | 4 | **`100%`** |
| 0 | 128 | 2 | 1 | 4 | 空，名字保留 |
| 2 | 128 | 0 | 1 | 8 | `30%` |
| 0 | 32 | 0 | 0 | 5 | 空，名字保留 |
| 2 | 32 | 0 | 0 | 8 | `30%` |

旗開且（I+6744=1 或 Q=2）時優先隱藏百分比，精確寫法是 `flags && (I+6744 == 1 || Q == 2)`。否則版型 2 用 full 組的 `8−k`，直接按值顯示。一般組通常用 `4−k`，房型含 `0x20` 改 `5−k`，與 `0x27` 相交時不寫百分比數字。房型 128 才另查同名 R+710 的 short，非零用固定 `100%`。**這裡換的是字串，沒有把節點值改成 100。** 見[進度讀寫與圖格](generated/room-progress.md)。

## 三處 6031

Loading.v50 `6EAD60` 看到 D+248 為 0，才會先呼 `6E9BA0`。工作次序是 Logic、Render、Interface。Logic 後、Render 後各看一次 D+249，兩次都為 0 才能走到 UI 段、呼自己的 `(100.0,0)`，再選要通知誰。**即使提前返回，外層仍寫 D+248=1**；這一個 byte 不能證明做完三段。

| 本次 I+4740 | 首次工作查 Logic / UI | 未走直接送件時的通知對象 |
|---|---|---|
| 0 | 1 / 5 | Q=2 到 ReplayRoom 80，否則 Room 3 |
| 16 | 3 / 60 | Room 3，不查上面的 Q 條件 |
| 64 | 4 / 62 | Room_AI 53；UI 62 查到後跳過該段呼叫 |
| 128 | 2 / 52 | Q=2 到 ReplayRoom 80，否則 Room 3 |
| 其他 | 2 / 52 | Room_AI 53 |

這裡的 Logic 1、2、3 走 **v6**，不是[切層時的 v1](#同一批命令兩個次序)。通知與送點要分開查，主線有三個直接送 `6031` 的位置，都可核到 **4 B、值 1**：

1. **Loading 直接。** I+5708=2 且房型≠64，在 `6EA6E8` 直接送，不是先到上表的房間。
2. **交給 Room。** 上表選到 3，呼 Room.v40(1)，`82DCF6 → 8125D0 → 812654`。這個本機命令沒有進度的兩欄。選到 53 或 80 給的則是命令 0；Room_AI 和共用處都不處理 0，ReplayRoom 要**再讀 Q 仍為 2**才會另提切層命令。
3. **VSLobby 的獨立入口。** VSLobby.v40(2) 在 `A91E79 → AAE300 → AAE384` 送，然後接命令 3 的入口讀 1 B。單從命令 3 進來不經送點。這一支不在上表的通知目標裡。

`6E9BA0` 後段還能寫「正在等待其他玩家連線...」。I+6744 非零另見 `B0B0A0`，否則有房型位元條件下的另一批命令。詳見[首次工作和出口](generated/room-complete.md)、[三個寫者及兩個命令 0](generated/room-handoff.md)。

### 移除載入層之後

`6025 / 8070` 非零時，Room 嘗試給 **Loading.v40(2)**。這條路在 Loading 內可設 D+249=1，沒有在此處移除畫面。到 D.v50 的後段，假設欄位重讀不變：

- I+7280 非零優先，對工廠 62 直呼 `AAB260`。若 I+7280=0、D+249=1、I+5708=2，會先寫 I+7280=1，也到 `AAB260`。它不是上面送 `6031` 的 VSLobby.v40(2)。
- I+7280=0、D+249=1、I+5708≠2，處理各層後才對 Interface 提命令 3，對象是 D，寫 D+160=1 並清 D+249。
- I+7280=0、D+249≠1、房型 64，則是另一組清畫面、加 UI 62、Logic 4、Render 1；I+5708=2 且 D+250 非零才另送 `9210` 並清 D+250。

**只追命令 3。** 入列且獲處理時，`5969A0` 逐格比指標，把留下的往前移。命中才在 `596D8D` 呼被移除者的 v42 一次，清尾、扣數量；有剩才在 `596E19` 呼最後者 v54。下面名稱代表不同指標：

| 原畫面列 | D.v42 | 剩下的列 | 收 v54 的是誰 |
|---|---|---|---|
| Room、D | 有 | Room | Room |
| Room、D、Popup | 有 | Room、Popup | **Popup** |
| Room | 沒有 | Room | 無，沒命中 D |
| D | 有 | 空 | 無，沒有剩下的層 |

D.v42 `6EACC0` 在 I+4812 不等於 1 時改為 2，另清 I+6760。只有第一個例子回到 Room.v54 `830870 → 5E77D0、C3BCF0`，不是再跑一次進房 v41。比賽後按按鈕回房，則是[結果頁的另一條路](match.md#回房回大廳與逾時)。

## 房長和 Host

在 `6025 / 8070` 的**零**分支，`818952` 看的是 **S+1644**，不是 R+736，也不是房長圖。若非零，另外提 Logic 0 Host。可以從另一個獨立讀者追到這一欄：

- `32112 → 83E120` 依序讀 `4,4,2,16,2,4,4,4,4`，合計 **44 B** 才比第一欄。第一欄與 `11B1930` 物件 +276 相同且第二欄為零，才在 `83E505` 寫 S+1644=1。
- 相同但第二欄非零另到 `AEECC0`，不相同則見 `32113` 送點。兩者都不是在這裡寫 0。舊值若為 1、到開局時仍未變，仍可要求加 Host。

這只能指出一個寫入者和一個讀取者，沒有證明兩條路必按這個順序執行，或房長必定是[場上的 Host](peer.md)。

### 同一批命令兩個次序

資源系統 v7、v9、v10、v11 查 Render、Task、Logic、Interface 四張表。**Logic 3 是 GamePlayGround，Interface 3 才是 Room。** 在下列命令縮寫中，`L/R/I` 是 Logic、Render、Interface，後面是鍵，不是前文的物件位移。`I×` 是畫面命令 4，清的是畫面，沒有一併清 Logic 或 Render。

例 `818590` 首值 0、房型 0、S+1644=1，查找與配置成功，三條命令列原為空、Task+60 非空，假設回呼不動佇列：

| 觀察點 | 先後次序 |
|---|---|
| 在 Room 內提交 | `I×,L0,R1,L1,I5` |
| Task.v3 `5955F0` 分列處理 | **`L0,L1,R1,I×,I5`** |
| 三類起初都空，僅列加層虛呼 | `A452F0,A0C6D0,5E13B0,6894B0` |
| 原有一個 Logic、Render 已滿 | 只剩 `A452F0,6894B0` |

原因是每條**命令列**都以 8 為限，**現有層**上限卻分別為 2、1、8。先檢查哪張表，再看提了哪些命令、以何順序處理、有沒有空位。見[登錄、暫存和容量算例](generated/room-layers.md)。

房型 16 的 Room 零分支選 `L3,I60`，跳過 S+160 的寫點。把同一個 16 代入 VSLobby（下稱 V）的 `AAB260`，卻選 `L1,I5` 並寫 V+160=1。後者的額外 Host 取決於 V+1608。**呼工廠 62 的方法與要求顯示 62 也不同。**

### 誰呼叫 6024

Room 提完上述命令後，若 `11B69A8` 開，才按 I+4830 非零、版型 0、I+6744=0、M≠5 是否全數成立，把 Q 寫 1 或 0；旗關時不寫。再讀 Q=1 且 I+6744=0 才有把[地圖欄 I+4756](ui.md#先核對物件才有資格比位移)交 `A02D90` 的路。在 `A00C90` 的 12 個直接呼叫點中，唯一明列 2 的是 ReplayRoom.v41 `7EC419`。

假定加層到達 Logic.v1，接著在該物件上查 v13。`A2AF90 → A2AFF0` 才是 `6024` 的空本文送點：

| Room 零分支讀到的房型 | Logic / UI | v1 → v13 | 可到 6024 的局部條件 |
|---|---|---|---|
| 16 | 3 / 60 | `A0C6D0 → 978BD0` | 先呼 `A2AF90`，才再比 16 |
| 128 | 2 / 52 | `985E80 → 985160` | v13 另讀房型，仍須為 128 |
| 其餘 | 1 / 5 | `A0C6D0 → A0B870` | `11B6C74=0` 且這次讀 Q≠2 |

Game 和 GamePlayGround 的 **v1 相同，v13 卻不同**。例 M=5、標籤 4，若前述房型從 16 改為 128 並保持到切層，就選 Logic 2。若到 v13 時又讀到 16，已經選的還是 Logic 2，但這個 `6024` 不再呼叫。

Game.v13 另有兩次 `32117` 的例子：第二引數先 1，再依 `11B6C74` 和 Q 取 2、3 或 4。例 Q=2、`11B6C74=0` 取 `1,3`，無 `6024`；Q=0 則取 `1,4`，可再到 `6024`。這是[兩個時點的條件對照](generated/room-transition.md)，不是已證明的開局握手順序。

### 從 Loading 接到開場

`A0B870` 也是[開場站位與播放](generated/opening-player.md)的入口。要分人選和鏡頭兩條路：Room 收 `6026` 取得[跳球鍵](generated/opening-pairs.md)，`7018` 則選[場景鍵](generated/opening-selection.md)。兩個讀者各取兩個 4 B，欄位用途不同。另一路 Game.v1 的 `6704` 呼叫點在 v13 **之前**。接著可用[三段鏡頭和兩組等待值](opening.md#第-5759-和-69-輪)重算 Host 的放行與 Game 的停片。

## 重跑與驗收

依 [README](../README.md#重跑與驗證) 安裝 Capstone。從儲存庫根目錄執行：

```sh
python3 -m unittest discover -s tools/audit -p 'test_room.py' -v
.venv/bin/python tools/audit/gameplay.py --check --export
```

第一行的 [118 個合成測試](../tools/audit/test_room.py)只需標準庫。第二行重新讀取本版原檔，比對 `gameplay.py` 的 **359 份報告**並輸出 **1,426 份 TSV**。其中本文可按下列六組分查：

| 內容 | 報告 | 表 | 資料列 |
|---|---:|---:|---:|
| 進房、設定、兩支名單讀者與成員狀態 | 4 | 21 | 441 |
| 排格、畫面、下拉選單、右鍵、等待 | 5 | 27 | 1,319 |
| 按鈕、開關、準備 | 3 | 12 | 382 |
| 按鍵動作、選項、練習、倒數、回覆 | 5 | 24 | 608 |
| 載入、進度、完成、交接 | 4 | 19 | 449 |
| 資源表、命令列、開局 | 2 | 10 | 135 |
| 合計 | **23** | **113** | **3,334** |

若列舉 `room-*.tsv` 會有 **114** 份。另有一份 `room-controls.tsv`（22 列）已計入[比賽篇](match.md#房間裡的分)。要重查 FreeCourt 的重疊鍵，取 `room-practice-panel.timeChild` 對該表 `child`，並限 `source=ui_room/ui_room_freecourt_2e.bml`。

### 重算準備鍵與載入進度

下面只用這次 `gameplay.py` 的輸出。先用成員表另算兩隊未標人數、格數與顯示，對回重畫表。再用圖號反查 0…100，獨立核對他人進度的 128 個條件例，最後從移除前的畫面列重算 v54 對象。三段是獨立驗算，不把第一個例子的四人帶入第二個例子。

```sh
python3 - <<'PY'
import csv
from collections import Counter, defaultdict
from pathlib import Path

def rows(name):
    with (Path('.cache/audit') / f'room-{name}.tsv').open(encoding='utf-8', newline='') as f:
        yield from csv.DictReader(f, delimiter='\t')

members = defaultdict(list)
for x in rows('ready-members'):
    members[x['sample']].append(x)
icons = {r['cell'] for r in rows('ready-panel') if r['cell']}
for r in rows('ready'):
    if (r['mode'], r['chief'], r['flag690C']) != ('0', '1', '1'):
        continue
    people = members[r['sample']]
    assert len({x['cell'] for x in people}) == len(people) == 4
    teams = Counter(x['team'] for x in people if x['marked'] == '0')
    a, b = teams['0'], teams['1']
    active = {x['cell'] for x in people if r['layout4760'] != '2' and x['status704'] == '1'}
    visible = active & icons if r['flag5708'] != '1' else set()
    shown = ','.join(sorted(visible, key=int))
    ok = a == b and a + b == len(active) and r['wait1853'] == '0'
    pair = ('1' if ok else r['start8']) + '/' + r['start9']
    assert (a, b, len(active)) == tuple(int(r[k]) for k in ('unmarked0', 'unmarked1', 'count142'))
    assert shown == r['showCells'] and pair == r['after8'] + '/' + r['after9']
    if r['sample'] in ('all', 'noSprites', 'hidden', 'marked', 'onlyAB'):
        print(r['sample'], f'{a}:{b}', len(active), shown or '-', pair)

digits = {r['image']: r['label'] for r in rows('progress-digits')}
sends = []
for n, r in enumerate(rows('progress')):
    images = [r[k] for k in ('hundreds', 'tens', 'ones')]
    assert ''.join(digits[i] if i != '0' else ' ' for i in images) == f'{n:3}'
    assert int(r['integer']) == n
    assert (r['id'], r['bytes']) == (('7303', '4') if n % 10 == 0 else ('', ''))
    if r['id']:
        sends.append(n)
assert sends == list(range(0, 101, 10))
print('7303', sends)

texts = Counter()
for r in rows('progress-rows'):
    wide = r['layout4760'] == '2'
    kind = int(r['type4740'])
    hide = r['flags'] == '1' and (r['field6744'] == '1' or r['state268'] == '2')
    first = 8 if wide else 4
    if not wide and not hide and kind & 0x20:
        first = 5
    assert int(r['slot']) == first - int(r['index']) and r['value'] == '30'
    text = r['value'] + '%'
    if hide or (not wide and kind & 0x27):
        text = ''
    elif not wide and kind == 128 and int(r['short710']) != 0:
        text = '100%'
    assert text == r['text']
    texts[text or '-'] += 1
assert sum(texts.values()) == 128
print('30', sorted(texts.items()))

for r in rows('loading-remove'):
    before = r['before'].split(',')
    after = [p for p in before if p != 'D']
    target = after[-1] if 'D' in before and after else ''
    assert r['after'] == ','.join(after) and r['top54'] == target
    assert int(r['call42']) == int('D' in before)
    print(r['before'], 'v54', target or '-')
PY
```

前五行依次是例名、兩隊未標人數、準備計數、要求顯示的格、開始鍵啟用/顯示。`-` 表無要求、空字串或沒有接手者。預期輸出：

```text
all 2:2 4 0,1,6,7 1/1
noSprites 2:2 4 - 1/1
hidden 2:2 4 0,1,6,7 1/0
marked 1:1 4 0,1,6,7 0/1
onlyAB 1:1 2 0,7 1/1
7303 [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
30 [('-', 58), ('100%', 5), ('30%', 65)]
Room,D v54 Room
Room,D,Popup v54 Popup
Room v54 -
D v54 -
```

`58 + 5 + 65 = 128` 是固定首列、存值 30 的**條件組合數**，不是三種畫法的出現機率。五個 `100%` 都在一般組、房型 128、R+710 非零、未隱藏的分支。

### 查表時要帶哪些鍵

下表 `+` 指一起篩選。`callVA` 可能是上游呼叫；同時列出 `sendVA` 時用後者對 `send.callVA`。例如 `room-chief` 沒有 `sendVA`，須先選 `direction=送` 才拿 `callVA` 對送點。同一 `dispatchVA` 可能對應好幾個收件 ID，需帶作用範圍和讀者。畫面按 `source + child` 對回 BML，圖號和格號不是一個索引。若要交叉查 `entries`、`send / receive`、`ui-*`，依序對 `assets.py`、`packets.py`、`ui.py` 加 `--check --export`。另有 [README 的 58 條查詢](../README.md#房內與載入的查詢)。

| `.cache/audit/` 表名（省 `.tsv`） | 關聯方式與常見誤接 |
|---|---|
| `room-entry`、`room-mode-sites`、`room-queue` | `id + condition` 查入房支，`modeCall` 接設定者的 `callVA`；命令用 `command` 對處理器，不把工廠鍵當命令 |
| `room-bootstrap`、`room-queries`、`room-refresh` | v41 帶 `mode + tag4828 + flag5713`，重查另看 `id + condition`。`callVAs` 保留順序，逐一對 `callVA`，不要先按 ID 去重 |
| `room-settings`、`room-settings-sizes`、`room-settings-layout` | `id + index` 查讀點。`step` 是輸入步長、`stride` 是目的步長。版型另比 `selector + tag4828 + limit1296`，非該次寫入時留空 |
| `room-types`、`room-labels` | `before4740` 空才串連兩次判斷；`after4740` 用來查房型，查文字還帶格數、M、標籤和隊 |
| `room-6017`、`room-log-fields`、`room-6017-sizes` | 共用 `all` 只加本次 `arm`。日誌按 R 的 `offset` 查，不用輸入位置；操作 2 必須分 `matched` |
| `room-6030`、`room-6030-sizes` | `index` 是實體點，`expression` 分人、欄和末對。總量依 `n` 人、`m` 對計算，只取物件齊全的分支 |
| `room-members`、`room-member-ops`、`room-mark-example` | `function` 查名單方法，`operation` 查修改；`step` 含初始列，`found` 空與 0 不同。看 `marked` 再對隊數 |
| `room-team-flag`、`room-roster-tail` | `layout4760 + nodes + flag6970 + flag6B20` 查 S+1632。共用尾另以 `callVA` 分送點和重畫 |
| `room-slot-rules`、`room-slot-members`、`room-slots` | `sample + listIndex` 為節點序。`slotOrOrdinal` 要先選模式。結果另帶 `mode + layout4760 + count4752 + cell`，`memberTeam` 不一定是 `shownTeam` |
| `room-frames`、`room-poses` | 寬版座標按 `cell`，姿勢按 `function + key + mode`。`key` 可能是槽也可能是格 |
| `room-groups`、`room-targets`、`room-icons` | `source + child` 查綁定，再加 `cell` 查目標，或加 `image` 查來源。`field` 空的 ping 沒在該處存；wait 存整組 |
| `room-badges`、`room-position-cases`、`room-positions` | 徽記另帶身分、本機與上限。用 `id + key` 查兩張跳表；`input` 是分開代入兩段的整數，不主張同一來源 |
| `room-combos`、`room-dropdowns`、`room-dropdown` | `cell` 是點下的尾碼。用 `type196 + flag6840` 選 `source`，再按 `child` 查 `commandValue` 和 `position` |
| `room-combo-fields`、`room-position-choice` | `localCell + cell` 分掃到的本機格和要改的格。`old + new` 才看要不要送，`firstCall / secondCall` 是呼叫者的位置 |
| `room-zones`、`room-right-click`、`room-menu`、`room-notices` | 選區帶 `source + child + cell`，比較選單開關時另帶 `role1272`。`arg` 給命令 2；文字按 `keyVA` 查，勿用文案當唯一鍵 |
| `room-chief`、`room-confirm`、`room-dismiss` | 先選 `direction + id + scope`。確認資料的寫入欄與顯示欄分開。退場看 `self + mode`，不是用第一段名字 |
| `room-6199`、`room-wait-ops`、`room-wait`、`room-wait-cache` | 讀點帶 `scope + index`。`liveVA / storedVA` 是兩條套用路徑；按 `input` 或暫存的 `step` 比 `stored / consumed` 和重畫前的旗 |
| `room-button-kinds`、`room-mouse`、`room-buttons` | `message` 用十進位 513、514。按鈕 `type` 接按下、放開與 `screenSlot`，`compareVA` 依畫面處理器查同名控制項 |
| `room-flags`、`room-reset-sites`、`room-setters`、`room-gates` | `global` 查初始寫序。重設表的 `Cline` 是呼叫者起行。`blocks` 按序接 `block`，分 `id + slot` 取最後要求 |
| `room-ready-panel`、`room-ready-local`、`room-button-writes` | `source + child + image` 查矩形。取本機值必分操作、旗、同名、狀態。五個 `field` 接按鈕的 `storeField`，不可併成 `831840` 內的寫點 |
| `room-ready-members`、`room-ready` | 依 `sample` 對四個 `ordinal`，分 `marked` 和 `status704`。`showCells` 不含 `extraCells`；`start8/9` 和 `after8/9` 是兩個時點 |
| `room-actions`、`room-change`、`room-action-popups` | `callVA` 查一個呼叫；各分支可共用 `sendVA`。換隊分 `passLocal` 和 `change6020`。確認以 `setupVA` 找命令 |
| `room-cancel`、`room-back` | 前者按 `sample`，後者另帶按鈕、兩旗、M 和 `special2252`。區分立即送、提出命令、之後若首值非零 |
| `room-arrows`、`room-players`、`room-option3` | `sample + direction` 接箭頭 `callVA`。第三選項另用 `current4768`，不與人數共用環繞方向 |
| `room-option-reads`、`room-8711` | `id` 查實際取值欄，`8711` 用 `tag4828` 比跳表、哪個位置有寫和文字行 |
| `room-practice-panel`、`room-practice-labels`、`room-practice-keys` | FreeCourt `child` 比 `timeChild`；方法和細項以 `field + index` 查字，另看四鍵的 `calls833E60` 先後 |
| `room-practice`、`room-8805` | 比 `proposedMethod / proposedDetail` 和 `saved7348 / saved7352`。收件按 `route` 分 v36，別把首欄當方法 |
| `room-counter`、`room-counter-close`、`room-counter5` | `type + counter` 查分支。命令 3 的候選另按 `counter + factory`。次值 5 的 `blocks` 接 `room-button-writes` |
| `room-auto`、`room-resume` | 前者用 `sample`，後者帶 M、chief、總節點、旗、起值與步長。`start6022` 是呼叫，`writeStart8` 只是啟用要求 |
| `room-replies`、`room-reply-text`、`room-start-values`、`room-returns` | `id` 選讀者；文字按 `keyVA` 查。首值例用 `mode + first`，復原例按 `sample + path` 比 `reset831840` 前後 |
| `room-6076`、`room-loading-flags`、`room-loading-sites` | `case` 是代入情境。`entry4812` 還不是檔名。按 `loadVA` 接 `ui-loads.callVA`，模板要看 `alternatives`，`present` 是檔數 |
| `room-loading-switch`、`room-loading` | 用 `key + field4760` 查數字表。`loads` 依次接 `loadVA`，`effective4812` 和 `after42` 分別是選版與退出 |
| `room-progress-panels`、`room-progress-digits`、`room-progress`、`room-progress-text` | `source + child` 查組；三格各用 `image` 查圖。`integer` 是已轉好的值；`second` 是另一個文字選鍵 |
| `room-7304`、`room-progress-rows` | 更新例依 `step` 看串列與 `refresh`。顯示例依版型、房型、`flags`、6744、Q、710 查 `slot / text`，空字串保留 |
| `room-loading-phases`、`room-loading-checks`、`room-notify` | 先看 `roomType` 對 Logic 和 UI；兩次 `249` 各自可中止。通知另帶 `group5708 + state268 + field6744`；`target` 空要再看 `send6031` |
| `room-loading-end`、`room-loading-remove` | `field7280` 優先於 `byte249`，分 `path` 再查 `callVA`。只有 `remove` 再用 `before` 對命中、v42 和 `top54` |
| `room-6031`、`room-handoff-requests`、`room-handoff` | 按 `sendVA` 查三個直接送點，只有 VS 列有 `followReadVA`。另按 `function + condition` 選提交，用 `path` 區分命令 0 與直呼 62 |
| `room-layer-registry`、`room-layer-queues`、`room-layer-requests`、`room-layers` | 以 `map + key` 查虛表，以 `map` 查處理器。`submitVA` 是提交，`processOrder` 是處理序，`entryCalls` 還要看空間和系統 |
| `room-32112`、`room-host` | `index` 查九個取值點；首欄是否相符、次欄和 `prior1644` 一起看。末欄是假設另到一般切層的條件例 |
| `room-start-selectors`、`room-start-modes`、`room-6024`、`room-transition` | `callVA` 查 Q 的寫入呼叫者，另用旗和房間條件看有沒有寫。`logic` 接自己的 v13，`atV13` 和 `read268` 不能用早先的值代替 |

本次只做離線靜態核對，未啟動遊戲、連線、擷取流量或實作服務。房內圖示、按鍵送點、進度、切層和結果頁都不能替代成員資格、權威開賽或結算的證據。
