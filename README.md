# FSSB 台版 2013-04-16｜客戶端靜態分析

這份分析把 `FreeStyleU_DEVM.exe.c`、同目錄的 32 位元 Windows 執行檔和實際資源逐項對讀。**不必啟動遊戲就能查封包的收送位置、從按鈕或物品 ID 追到包內位移。** 也可以從場上技能追到出手、球軌跡、比分與結果頁，再查等級、餘額和背包在哪個畫面更新。

**版本提示**：本版使用 `c50e7db` 的反編譯 C。[對照前一份 C](docs/legacy.md#兩份-c-和一批舊檔)，執行檔沒換，函式起行差卻有 544 種。另附的 [`old_sourcefile/`](old_sourcefile) 只作歷史對照；查欄位要分清[同一位移與同一用途](docs/legacy.md#同樣的-1748)。

[選角與創角](docs/creation.md)從一個按鍵追到臉、髮型和預覽動作；[角色外觀](docs/appearance.md)則可按名單查模型、供圖槽和音效鍵。[頻道與大廳](docs/lobby.md)從選角後的多人按鈕查到房間清單，對照畫面、按格選取和直接輸入房號的差別。[房內流程](docs/room.md)以四個人為例，追蹤名單如何畫上格子、哪些條件會啟用開始鍵、為何看到 100% 仍不能判定載入完成。[開場與復位](docs/opening.md)接著比較鏡頭與 Host 的兩條時間線，從跳球追到球權，再用同一份六人名單查誰被選中、誰被標成同隊。

**[傳接球：按 Q 選到 2，為什麼最後是 7 拿球？](docs/passing.md)** 沿用六人的球員鍵，另設座標。從按鍵、方向和距離算出最後的目標，再把傳者、接者、球的更新放在[同一張時序表](docs/passing.md#同一張時序表)。[兩道算例](docs/passing.md#不用遊戲檔重算兩道題)只需 Python，不用遊戲檔。

**[移動與碰撞：7 已經掉球，為什麼還有拍球通知？](docs/movement.md)** 改從 7 的本機看，跟他走[五輪](docs/movement.md#五輪並排)。第 5 輪，邏輯球先改狀態，繪圖角色還在推上一段運球。可以[只用 Python 重算](docs/movement.md#不用遊戲檔重算三段)哪一步碰到人、哪種結果會掉球、拍球和循環分別在哪一輪。

**[掉球與爭搶：7 離球近，為什麼 2 也能先拿到？](docs/pickup.md)** 從剛才的第 5 輪接下去。2 第 7 輪能撲，保持卡位卻要第 8 輪才能撿。若球一直沒人取，到第 12 輪兩個人都過了各自的門檻，[只換處理次序](docs/pickup.md#只換兩筆的順序)，拿球的人就不同。可[用三段 Python 重算](docs/pickup.md#不用遊戲檔重算三段)球位、球權與撲接快傳。

**[主動抄截：回值是 0，為什麼 7 還能拿到球？](docs/steal.md)** 接 2 卡位撿回球的分支。7 第 12 輪按 S 就能提出抄截，第 25 輪恰好兩秒，卻要到第 26 輪才能進一般式。比較這三輪的[十三個獨立提案](docs/steal.md#十三個提案)：回 0 的例子中，只有「延取零」會在第 13 步授球。回 1 的「延取」若另給區 8 等條件，[交換這一步的更新順序](docs/steal.md#第-13-步只交換兩人)，2 的 D 可能先打斷，畫面仍能連向 7。可[只用 Python 重算四段](docs/steal.md#不用遊戲檔重算四段)。

**[被抄時的投籃：2 先按 D，為什麼還是 7 拿到球？](docs/jumper.md)** 回覆能在授球前先改量距的參考點。原位的 2 在讀鍵前就退出；[換到新側](docs/jumper.md#先換參考點後授球)後，2 能先打斷。兩球都在第 5 步離手，第 12 步回站姿，卻分別在[第 12、13 步到期](docs/jumper.md#新側的第-12-步與第-13-步)。另給參考點時，[畫面已有 `GoalIn`，比分還能是 8:7](docs/jumper.md#看到-goalin-卻沒加分)。可[獨立重算四段](docs/jumper.md#不用遊戲檔重算四段)。

**[投失搶板：7 離球更近，為什麼第 20 步是 2 拿到？](docs/rebound.md)** 接上一球投失，另給兩人近框的位置。第 18 步兩人各按 D，送出的都是 `16:7`、值 1。[只換 Host 處理兩筆的順序](docs/rebound.md#兩筆-1011-只換次序)，第 20 步就換成 7 拿到。若第 19 步放開再按，還要查[兩個 .2 秒與換側後的距離](docs/rebound.md#第二下-d-的兩個-02-秒)。另給不換側，才接著算[補籃、補灌和比分](docs/rebound.md#六條結果與兩個零)。可[獨立重算五段](docs/rebound.md#不用遊戲檔重算五段)。

**[火鍋與截球：第 6 步打掉的球，第 9 步還能接走嗎？](docs/block.md)** 先查上篇的 `11:3`，7 在第 13 步走火鍋卻找不到對手。另給 `11:1` 跳投，7 按兩次 D。只把[第二筆回覆從步 6 延到步 7 套用](docs/block.md#第二筆只晚一步)，就從「步 8 直接接」變成「步 6 封、步 9 接」。再換 `11:6` 灌籃，若先備了改投，[第二下改按 S](docs/block.md#改按-s-會留下哪三個數)可能讓球直接換人。可[獨立重算六段](docs/block.md#不用遊戲檔重算六段)。

**[被封後改投：2 還在播出手，7 就能拿到球嗎？](docs/retry.md)** 接 `11:6` 被封後的 `11:143`。同樣在第 11 步離手，只把改投資料的寫入[從步 11 移到步 12](docs/retry.md#晚到哪一步才會先退)，就從「報 0、排掉球」變成「沒報、仍是投籃」。有掉球的例子，7 [第 14 步按 D](docs/retry.md#第-14-步眼前球太高)，[第 16 步獲授球](docs/retry.md#第-16-步才換人)，比 2 的原定片尾早一步。可[獨立重算六段](docs/retry.md#不用遊戲檔重算六段)。

**[跨版與計次：封阻值是 7，為什麼 `7034` 帶的卻是 0？](docs/legacy.md)** 同一個 `BlockIn`，防守者 7 的本機找出第一個不同的計次值，投者 2 的本機若能計次，卻按**原號**加值，不是按稍後才換的 `11:143`。把原灌籃換成 `11:45` 或 `11:147` 並另開計次，[三端對照](docs/legacy.md#同一個-blockin-分三端)就能分清 0、4、5 和沒有呼叫。再接「七獨取」，[第 16 步已授球，第 24 步才可能問 `7028`](docs/legacy.md#第-16-步授球和第-24-步片尾)。可[獨立重算六段](docs/legacy.md#不用遊戲檔重算六段)。

**[投籃與助攻：接球後 2.375 秒按 D，為什麼還是錯過三秒？](docs/assist.md)** 這次 1 把球傳給 2。從 2 按下 D 到離手，球還要累計五步的持球時間。[恰好三秒](docs/assist.md#恰三的第-24-步)，投者這台不問 `7030`，Host 卻仍可把 8:7 加到 10:7。把[投者、傳者、第三人分開算](docs/assist.md#三台各看自己的鐘)，還能看到投者交了前鍵、傳者沒加 605，或剛好相反。可[獨立重算六段](docs/assist.md#不用遊戲檔重算六段)。

**[量表與加分：小字是 2+1，為什麼只加兩分？](docs/gauge.md)** 2 在按 D 前一步按 Space。把作用 1 的套用從第 1 步移到第 2 步，兩次都趕上離手，卻只有前例趕上[保存差額](docs/gauge.md#先記差額)。給 Host 通過，比分分別變成 **11:7 和 10:7**，連[對手是否跨格](docs/gauge.md#對手用的是哪個分差)也變了。另查[名牌 1、名字旁 X 2](docs/gauge.md#名牌-1-和乙-x-2)和[六片全滅後又亮起](docs/gauge.md#六片全滅還沒問清)；可[獨立重算六段](docs/gauge.md#不用遊戲檔重算六段)。

**[空中接力：第 14 步按 D，為什麼一球太晚，另一球剛好？](docs/alley.md)** 1 傳給 2。三分接力的 2 已持球，第 14 步才按，鍵雖然清掉，[通知已經過了](docs/alley.md#通知先到旗才立)。組 24 卻把球拋到框旁，2 第 13 步還離得太遠，[第 14 步才送 1](docs/alley.md#第-13-步和第-14-步的球位)。兩球各自起算，另查[同一人被授球兩次](docs/alley.md#前鍵為何從-1-變-2)、[沒有離手也能走灌籃音效](docs/alley.md#沒有離手也能走灌籃音效)和[六段獨立算例](docs/alley.md#不用遊戲檔重算六段)。

伺服器部分原僅有 [Bun 1.4.5 / TypeScript 7.0.2 設計](docs/server-design.md)；本倉已落實為 [server/](server/) 實作（[server-design §9](docs/server-design.md#9-實作工流typescript--bun--sqlite-伺服器r56-起)）。

[重跑與驗證](#重跑與驗證) · [查詢範例](#查詢範例) · [TSV 索引](#tsv-索引) · [輸入指紋與工具](#輸入指紋與引用方式)

## 從問題開始查

| 想知道什麼 | 先讀 | 可核對的資料 |
|---|---|---|
| 物品、技能或地圖要載哪個包？ | [資源格式與 ID 查找](docs/assets.md)，完整例子 `2112991` | [包與雜湊](docs/generated/packs.md) · [目錄、角色、技能及物品分冊](docs/generated/catalog.md) · [跨包缺口](docs/generated/references.md) · [相機、特效及散檔](docs/generated/media.md) |
| 同名資源該用哪一份？缺口是不是缺檔？ | [從呼叫點核對載入規則](docs/asset-loading.md)，含 `2710831`、`6041`、`minigame_ox_start` | [角色與貼圖](docs/generated/item-models.md) · [場景與籃框](docs/generated/stage-models.md) · [音效與 BGM](docs/generated/audio.md) |
| 畫面載了哪個 BML？地圖縮圖和場景用同一張表嗎？ | [從 Room 的左右箭頭到場景包](docs/ui.md)，含 Login、Lobby、賽程、創角與文案 | [108 個工廠編號與載入點](docs/generated/ui-calls.md) · [控制項與貼圖](docs/generated/ui-assets.md) · [地圖 9／17 對照](docs/generated/ui-maps.md) |
| 選角右移一格為何查兩格？基本運動髮型是贈品嗎？ | [四個鍵、三個位置](docs/creation.md#選角先查兩格只移一格) · [建立鍵與欄位鍵](docs/creation.md#建立鍵與欄位鍵) | [選角與占位角色](docs/generated/creation-roster.md) · [入口條件](docs/generated/creation-gates.md) · [槽位與轉頁](docs/generated/creation-menu.md) |
| 膚色6 是哪個檔？艾莉絲亮了卻不能繼續？ | [一般頁的游標與提案](docs/creation.md#一般創角的膚色與風格) · [卡片的三種畫法](docs/creation.md#艾莉絲亮了就能繼續嗎) | [一般創角](docs/generated/creation-normal.md) · [特殊清單](docs/generated/creation-list.md) · [卡片與隊徽](docs/generated/creation-cards.md) · [特殊頁按鈕與選項](docs/generated/creation-options.md) |
| 暱稱看字數還是 bytes？同樣 −2 為何提示不同？ | [建立、變更與彈窗](docs/creation.md#暱稱與變更確認) · [兩頁的結果碼](docs/creation.md#結果碼要先看畫面) · [網咖的兩組單選鈕](docs/creation.md#網咖的兩組選項) | [名稱與確認](docs/generated/creation-forms.md) · [結果與復原](docs/generated/creation-results.md) · [網咖創角](docs/generated/creation-pc.md) |
| 創角能直接選髮型嗎？有模型為何找不到預覽動作？ | [恐龍式髮型的四張圖](docs/creation.md#恐龍式髮型的四個碼) · [臉 9、91、99 對照](docs/creation.md#預覽先選名再找段) | [動作組與同名段](docs/generated/creation-preview.md) · [十八格的名稱與操作](docs/generated/creation-slots.md) · [臉與髮型模型](docs/generated/creation-hair.md) |
| 進頻道看哪一欄？球團排在最右，怎麼是第 2 頁？ | [選角之後的兩個入口](docs/lobby.md#選角之後的兩個入口) · [座標、頁號和送值](docs/lobby.md#球團是第幾頁) | [兩個多人按鈕、數字與稱號](docs/generated/lobby-entry.md) · [三種四格清單](docs/generated/lobby-channels.md) · [頁籤與捲軸](docs/generated/lobby-tabs.md) |
| 確認頻道時取誰的名字？同樣 −42 讀 39、205 還是 240 B？ | [三種選鍵](docs/lobby.md#三種頻道選鍵) · [同一個結果值](docs/lobby.md#同一個結果值) | [15402、提示與本機命令](docs/generated/lobby-choice.md) · [6009、9185、9199 結果分支](docs/generated/lobby-replies.md) |
| 第 0 格畫的是 24，「參加」為什麼會先查 20？ | [同一格的三個鍵](docs/lobby.md#同一格的三個鍵) · [鍵 21 的兩次消失](docs/lobby.md#鍵-21-的兩次消失) | [三張表的讀法](docs/generated/lobby-lists.md) · [覆寫與補位](docs/generated/lobby-updates.md) · [兩份面板和圖號](docs/generated/lobby-panel.md) · [畫列與六個位置](docs/generated/lobby-rows.md) |
| 練習頁的待機鍵和翻頁查同一張表嗎？ | [頁碼、首尾鍵和方向](docs/lobby.md#翻頁不一定用頁碼) | [65 處查詢呼叫](docs/generated/lobby-queries.md) · [捲軸與頁數](docs/generated/lobby-pages.md) · [按鈕與重新整理](docs/generated/lobby-actions.md) |
| 雙擊、右鍵和輸入 0024 一樣嗎？哪一個「直接開始」有面積？ | [三種滑鼠操作](docs/lobby.md#三種滑鼠操作) · [兩個直接開始](docs/lobby.md#兩個直接開始) · [同為 101 B](docs/lobby.md#同為-101-b) | [選單、參加與觀戰](docs/generated/lobby-selection.md) · [開設、設定與快速加入](docs/generated/lobby-quick.md) · [四碼輸入與 7108](docs/generated/lobby-shortcut.md) |
| 進房查什麼？同樣的四人為什麼換格，剛改過隊的 B 怎會消失？ | [入房命令](docs/room.md#從大廳到房間) · [標記與移除](docs/room.md#換隊後還在刪除名單上) · [排格算例](docs/room.md#四個名字三種排法) | [設定模式與查詢](docs/generated/room-entry.md) · [三支設定讀者](docs/generated/room-settings.md) · [6017 與 6030](docs/generated/room-roster.md) · [標記和計數](docs/generated/room-members.md) · [格號、座標和姿勢](docs/generated/room-slots.md) |
| 位置 7 是 All 還是橫線？PF/C 可以換掉 PG 嗎？ | [位置圖和選單值](docs/room.md#位置圖和選單值) · [右鍵和房長](docs/room.md#右鍵和房長) | [兩版面板](docs/generated/room-panel.md) · [下拉選單](docs/generated/room-dropdown.md) · [給權和驅逐](docs/generated/room-chief.md) |
| 等待圖都消失了，四人狀態也都是 1，為什麼還不能開始？ | [四人狀態都是 1](docs/room.md#四人狀態都是-1) · [格旗和整房旗](docs/room.md#等待圖和整房等待) | [兩處 6199](docs/generated/room-wait.md) · [按下和放開](docs/generated/room-buttons.md) · [啟用與顯示](docs/generated/room-gates.md) · [18 組準備例](docs/generated/room-ready.md) |
| 準備和取消都送 15301？倒數到 5 就會開始嗎？ | [兩鍵同送](docs/room.md#準備開始與取消) · [練習選項](docs/room.md#人數箭頭和練習選項) · [三個計時來源](docs/room.md#倒數的五和更新的五) | [按鍵與彈窗](docs/generated/room-actions.md) · [四排箭頭](docs/generated/room-options.md) · [FreeCourt](docs/generated/room-practice.md) · [倒數與計時](docs/generated/room-counter.md) · [同文案不同分支](docs/generated/room-replies.md) |
| 同一頁載兩次？進度 30 怎麼畫 100%？移掉 Loading 誰接手？ | [選檔](docs/room.md#載入畫面怎麼選) · [進度](docs/room.md#進度零也會送出) · [移除載入層](docs/room.md#移除載入層之後) | [6076 與 23 個載入點](docs/generated/room-loading.md) · [7303、7304](docs/generated/room-progress.md) · [通知和移除](docs/generated/room-complete.md) · [三處 6031](docs/generated/room-handoff.md) |
| 房長一定是 Host 嗎？按開始就送 6024 嗎？ | [兩個身分欄](docs/room.md#房長和-host) · [兩種次序](docs/room.md#同一批命令兩個次序) · [三個邏輯層](docs/room.md#誰呼叫-6024) | [四張資源表與三種容量](docs/generated/room-layers.md) · [32112 與開局](docs/generated/room-transition.md) |
| 開場估 5 秒，為什麼續播有 7 秒？鏡頭裡拿球的是誰？ | [五秒與七秒](docs/opening.md#五秒與七秒) · [第一輪與第二輪](docs/opening.md#第一輪與第二輪) | [場景與 CAM](docs/generated/opening-scenes.md) · [演出槽與替換](docs/generated/opening-cast.md) · [7018、7019 和續播](docs/generated/opening-selection.md) · [Game 播放與停片](docs/generated/opening-player.md) · [命令 7 與 Teamwork](docs/generated/opening-hud.md) |
| 房間第 2 格一定跳球？為何重排後兩個人都在序 1？ | [房間格、球員鍵和站位序](docs/opening.md#同一位球員的三個序號) | [名單與參照](docs/generated/opening-roster.md) · [6026 與 6708](docs/generated/opening-pairs.md) · [向量與 6707](docs/generated/opening-vectors.md) · [四套站位](docs/generated/opening-formation.md) |
| 場景還沒自然結束就能開球？暫停在等誰？ | [第 57、59 和 69 輪](docs/opening.md#第-5759-和-69-輪) · [三個等待值](docs/opening.md#暫停與三個等待值) · [兩次命令 2](docs/opening.md#兩次命令-2) | [6704 的門檻](docs/generated/opening-wait.md) · [Host 放行](docs/generated/opening-host.md) · [F8 與 501x](docs/generated/opening-rest.md) · [4132 和 UI72](docs/generated/opening-popup.md) · [6602 的四欄](docs/generated/opening-start.md) · [三組更新](docs/generated/opening-after.md) |
| 撥球半徑不到 3 為什麼能過？`TipIn` 是離手時刻嗎？ | [比較的是距離還是球高](docs/opening.md#能不能撥到球) · [從 TipIn 到球權](docs/opening.md#從-tipin-到球權) | [輸入與人選](docs/generated/opening-toss.md) · [x87 距離和高度](docs/generated/opening-reach.md) · [方向與視角](docs/generated/opening-angle.md) · [第 17 組的選名和時間](docs/generated/opening-tip.md) · [1017 來回](docs/generated/opening-touch.md) · [隊別與 1244](docs/generated/opening-control.md) |
| 六人復位是 132 B 還是 148 B？只有一個人被選中，為什麼三人取同一持球動作？ | [兩條復位](docs/opening.md#分開看-6600-和-6601) · [一人選中三人同隊](docs/opening.md#一人選中三人同隊) | [首碼和比分](docs/generated/opening-reset.md) · [6600 選隊](docs/generated/opening-full.md) · [6601 選人和分組](docs/generated/opening-half.md) · [座標與重排](docs/generated/opening-spots.md) · [Game 重列](docs/generated/opening-return.md) · [Render 和畫面球](docs/generated/opening-render.md) |
| Q 和 S 誰先找人？第三個隊友有輸入卻看不見圖？ | [先建四格再讀按鍵](docs/passing.md#先建四格再讀按鍵) | [設定與按鍵](docs/generated/passing-keys.md) · [列舉和圖號](docs/generated/passing-marks.md) · [四個指定入口](docs/generated/passing-inputs.md) · [角度、遠近與後備](docs/generated/passing-selection.md) |
| 為何略過 6，改傳給 7？同樣 14:8 結果會變嗎？ | [六人座標](docs/passing.md#六人座標與第一個過線的人) · [誰的加值](docs/passing.md#兩個加值分屬兩位球員) | [逐項代入](docs/generated/passing-example.md) · [幾何與順序](docs/generated/passing-intercept.md) · [六種權重與比分](docs/generated/passing-weights.md) · [6835 與兩個加值](docs/generated/passing-matrix.md) |
| 恰好 12 會選哪一路？0.4 秒怎麼算的？ | [先選型再按距離分路](docs/passing.md#先選型再按距離分路) | [LogicEdit 與四路](docs/generated/passing-ranges.md) · [技能和額外測試](docs/generated/passing-skills.md) · [分子與分母](docs/generated/passing-flight.md) · [結果欄與實傳值](docs/generated/passing-outcomes.md) |
| 目標換了，查方向也換人嗎？為何查 65 卻傳 66？ | [傳者的兩次查時](docs/passing.md#傳者的兩次查時) | [90 個呼叫點](docs/generated/passing-launch.md) · [近兩路](docs/generated/passing-short.md) · [遠兩路](docs/generated/passing-long.md) · [兩個事件的差](docs/generated/passing-timing.md) · [改碼與重算](docs/generated/passing-adjust.md) |
| 查入 10，接者卻問 51？兩個計時器都含等號嗎？ | [查入與待播](docs/passing.md#傳者查入接者查入接者待播) · [交付後的第幾輪](docs/passing.md#從哪一輪開始數) | [傳者三種模式](docs/generated/passing-sender.md) · [接者待播](docs/generated/passing-receiver.md) · [選名與首末段](docs/generated/passing-playback.md) · [播放更新與通知](docs/generated/passing-notices.md) |
| 球還在狀態 4，持球鍵就換了？什麼時候改排 2？ | [兩種消化次序](docs/passing.md#同一次傳球兩種消化次序) · [F 和兩個四秒](docs/passing.md#兩個四秒和第-24-組) | [持球、角色和球](docs/generated/passing-events.md) · [兩種向量](docs/generated/passing-loose.md) · [名字和特效](docs/generated/passing-hud.md) · [1304、1305 與氣泡](docs/generated/passing-signal.md) · [第 24 組](docs/generated/passing-special.md) |
| 同一筆 1003 為何先看 7 再看 1？寬度能改變等號嗎？ | [讀到不等於排入](docs/passing.md#讀到動作不等於排入動作) | [1003、1004、1018](docs/generated/passing-relay.md) · [短值讀回](docs/generated/passing-precision.md) · [接收與消化](docs/generated/passing-queue.md) · [本機判斷](docs/generated/passing-filter.md) · [三種紀錄](docs/generated/passing-records.md) |
| 接球後站還是跑？為何有技能仍接不到運球？ | [片尾](docs/passing.md#片尾才決定下一個動作嗎) · [接到原目標後的短窗](docs/passing.md#接到原目標後的短窗) | [AnimEnd 的三支](docs/generated/passing-finish.md) · [前鍵和 1035](docs/generated/passing-support.md) · [三組時限和 S62](docs/generated/passing-dribble.md) |
| 同一輪先動誰？放開 ↑ 怎麼反而按下 ←？ | [更新順序](docs/movement.md#一輪的順序) · [按放與輪詢](docs/movement.md#放開一鍵能排三筆) | [FrameTask 與登記表](docs/generated/step-frame.md) · [角色分組與兩次加秒](docs/generated/step-tick.md) · [設定、重排與斜向](docs/generated/step-keys.md) · [Game 與角色入口](docs/generated/step-dispatch.md) |
| ← 為何走向正 Z？接球片尾有時不用等半秒？ | [角度](docs/movement.md#左鍵為什麼朝正-z) · [7:10 到 2:16](docs/movement.md#從-710-接到-216) | [兩個角度函式](docs/generated/step-heading.md) · [起步和停步](docs/generated/step-start.md) · [先改組與延後列](docs/generated/step-apply.md) · [配對與轉身](docs/generated/step-turn.md) |
| 每一步走多遠？人物和畫面上的球會跟上嗎？ | [位移](docs/movement.md#移動量不是播放倍率) · [五輪對照](docs/movement.md#五輪並排) | [四路位移](docs/generated/step-speed.md) · [場界](docs/generated/step-bounds.md) · [向量與追趕量](docs/generated/step-spatial.md) · [繪圖角色和球的掛接](docs/generated/step-render.md) |
| 按 Space 哪一步才加速？動作和體力條為何晚一輪才對上？ | [兩種加速](docs/movement.md#兩種加速) | [版型 1 的累計與限幅](docs/generated/step-meter.md) · [體力初值和恢復](docs/generated/step-energy.md) · [版型 2 的兩個佇列](docs/generated/step-dash.md) |
| 2:16 跳過選名，怎麼還能拍球？片尾就回零嗎？ | [誰在播](docs/movement.md#誰在播-216) · [拍球與片尾](docs/movement.md#拍球片尾和歸零) | [倍率和 64 B 紀錄](docs/generated/step-rate.md) · [123 個組號](docs/generated/step-clips.md) · [循環和音效鍵](docs/generated/step-bounce.md) |
| 同隊也會碰？兩次都比 11，哪一次才掉球？ | [跑碰距離](docs/movement.md#先看哪個人) · [逐次抽樣](docs/movement.md#兩次都比-11) | [角門與退位](docs/generated/step-contact.md) · [18 個測試點](docs/generated/step-odds.md) · [六人走五條路](docs/generated/step-example.md) |
| 為何同一人排兩次 4:4？掉了球，鍵還是 7？ | [碰撞的三種號](docs/movement.md#同一次碰撞的三種號) · [球的四個快照](docs/movement.md#改角色排球和換鍵) | [寫入先後](docs/generated/step-result.md) · [掉球與旗標](docs/generated/step-drop.md) |
| 為何換人後仍跳過 25？讀回 30 也要重算碰撞嗎？ | [讀回 1021](docs/movement.md#讀回-1021-不重抽) | [共用計時和欄位](docs/generated/step-relay.md) · [組 4 的四處分派](docs/generated/step-receive.md) |
| 球掉下來多久才碰地？14 個碰點為何只呼叫 5 次音效？ | [每輪球位](docs/pickup.md#第-7-輪已經碰地為何還撿不到) · [新碰點和聲音](docs/pickup.md#十四個碰點和五次音效呼叫) | [物理物件與場界](docs/generated/pick-space.md) · [求根、反彈和折回](docs/generated/pick-flight.md) · [球更新和接觸列](docs/generated/pick-ground.md) |
| 站著等就能撿嗎？為何放開 W 才能撲？ | [先按鍵後看組](docs/pickup.md#先問按鍵再讀動作組) · [2 的兩種選擇](docs/pickup.md#第-7-輪放-w-再按-s) | [入口與片尾](docs/generated/pick-gates.md) · [卡位按放](docs/generated/pick-box.md) · [三維距離和身高](docs/generated/pick-normal.md) |
| 按 S 排 30，怎麼同一輪就能問到 12？太遠也會撲嗎？ | [通知和非零格](docs/pickup.md#先寫-128再排-30) · [兩種距離](docs/pickup.md#兩種距離的等號) | [按放與輪詢](docs/generated/pick-held.md) · [技能旗、四種分支與 32 個呼叫](docs/generated/pick-dive.md) |
| 2 和 7 都在範圍裡，誰先取得？鎖一定滿一秒？ | [第 12 輪](docs/pickup.md#等到-7-的片尾) · [受理順序](docs/pickup.md#只換兩筆的順序) | [先改組不改號](docs/generated/pick-request.md) · [1013 和 1041](docs/generated/pick-relay.md) · [Host 與兩種秒數](docs/generated/pick-host.md) · [六人走八條路](docs/generated/pick-example.md) |
| 回覆 0 仍會轉身？球掉過，前狀態為何不是 2？ | [三個佇列](docs/pickup.md#讀回後的三個佇列) · [換鍵和授球](docs/pickup.md#換鍵不等於換狀態) | [轉側與入列](docs/generated/pick-receive.md) · [七處取值](docs/generated/pick-pop.md) · [9 改 10](docs/generated/pick-apply.md) · [排入和備份](docs/generated/pick-award.md) |
| 畫面還連著 7，球為何不跟著他？歡呼能算球權嗎？ | [繪圖球先後](docs/pickup.md#畫面跟誰走) · [兩個命令 3](docs/pickup.md#聽到的是哪個-3) | [64 B 紀錄與重連](docs/generated/pick-history.md) · [取位與歷史](docs/generated/pick-view.md) · [聲音命令和載入](docs/generated/pick-render.md) |
| 同樣是 23:4 的第 6 幀，兩份清單有何不同？換動作仍有通知？ | [BallIn 和 CatchIn](docs/pickup.md#同一個-234兩個不同的-in) · [先推舊段再取列](docs/pickup.md#先推舊段再取新紀錄) | [選名與檔內順序](docs/generated/pick-clips.md) · [位置與缺鍵](docs/generated/pick-sample.md) · [兩種通知](docs/generated/pick-events.md) · [逐步進度](docs/generated/pick-notices.md) |
| 第二次 S 剛好隔 .2 秒能傳嗎？先選 1，怎麼傳給 3？ | [兩個時間窗](docs/pickup.md#第二次按-s) · [兩次選人](docs/pickup.md#第一次選-1第二次可以選-3) | [31 和讀回次序](docs/generated/pick-quick.md) · [距離與朝向](docs/generated/pick-targets.md) · [片尾的分路](docs/generated/pick-finish.md) |
| 撲接快傳查 5、再查 186，怎麼最後等 8？ | [專用傳球的出號與計時](docs/pickup.md#從-186-到-193) | [六對事件查時](docs/generated/pick-pass.md) · [傳者、接者和待播](docs/generated/pick-chain.md) |
| 7 按 S 哪一輪開始能抄？是兩秒還是三秒？ | [第 25 輪先讀關後開](docs/steal.md#第-25-輪先讀關後開) · [同一輪的兩個讀數](docs/steal.md#同一輪的-3-和-35) | [按下與兩次輪詢](docs/generated/steal-keys.md) · [兩個球時計](docs/generated/steal-clock.md) · [十三種提案](docs/generated/steal-example.md) |
| 看角色還是看手邊的球？抄截 50 對運球 50，能直接拿走嗎？ | [量到哪裡](docs/steal.md#15-量到哪裡) · [首值與次值](docs/steal.md#50-對-50-的兩關) | [首個角色 1 和兩張表](docs/generated/steal-targets.md) · [六次測距](docs/generated/steal-space.md) · [版型與第二格](docs/generated/steal-modes.md) · [九個算式](docs/generated/steal-odds.md) |
| 落後會加在哪裡？4.5、0 各怎麼抽？閃電抄截改哪一項？ | [限幅前後](docs/steal.md#三個加項和一個乘項) · [離散比較](docs/steal.md#0-仍會抽45-要補到-49) | [矩陣與 6604](docs/generated/steal-adjust.md) · [圈內倒數與清旗](docs/generated/steal-zone.md) · [七個測試點](docs/generated/steal-draw.md) · [64 個呼址與 F39](docs/generated/steal-calls.md) |
| 交 3 回 0 是太遠嗎？哪個 0 還能讓 7 拿到球？ | [兩次量距不同](docs/steal.md#三軸再量一次) · [先看號](docs/steal.md#套用先看號) | [1009 與三層欄位](docs/generated/steal-relay.md) · [Host 和兩個一秒](docs/generated/steal-host.md) · [四個佇列和兩次直呼](docs/generated/steal-pop.md) · [改號與重選](docs/generated/steal-apply.md) |
| 2 已經不是角色 1，為什麼球鍵還是 2？撥掉後往哪飛？ | [四種球權時序](docs/steal.md#四種球權時序) · [兩種撥球](docs/steal.md#撥掉與延撥) | [計次和通知](docs/generated/steal-effects.md) · [StealIn 是否授球](docs/generated/steal-event.md) · [起點、初速和碰地](docs/generated/steal-drop.md) |
| 同一個名稱卻沒有 StealIn？抄截欄能改通知落在哪一步嗎？ | [同名的兩段](docs/steal.md#同名與不同的-stealin) · [第 13 步和第 17 步](docs/steal.md#第-13-步和第-17-步) | [倍率和旗](docs/generated/steal-history.md) · [十二碼對](docs/generated/steal-clips.md) · [兩條骨軌](docs/generated/steal-track.md) · [逐步進度和換段](docs/generated/steal-notices.md) |
| 7 拿到球，畫面還連 2？沒抄到怎麼有聲音？ | [畫面取位](docs/steal.md#畫面還連著-2) · [聽到 28](docs/steal.md#未中也有抄截聲) | [兩次重連](docs/generated/steal-view.md) · [聲音與七個散檔](docs/generated/steal-sounds.md) · [片尾與下一筆](docs/generated/steal-finish.md) |
| 2 在 22:2 按 D 或 S 能打斷嗎？第 13 步誰先動？ | [區 8 和區 12](docs/steal.md#2-在-222-按-d) · [只換兩人先後](docs/steal.md#第-13-步只交換兩人) | [11:3 與兩次清零](docs/generated/steal-counter.md) · [9:50 的四個呼叫點與前驅](docs/generated/steal-pass.md) |
| 2 先按了 D，為什麼 7 還能拿球？要換到哪一側？ | [入列前先換參考點](docs/jumper.md#先換參考點後授球) · [第 13 步的八種排列](docs/jumper.md#第-13-步的八種排列) | [載入、兩隊和 6.25](docs/generated/jumper-side.md) · [三組位置與十四次出手](docs/generated/jumper-example.md) |
| 輸入 5 會變成 4.9 嗎？抽失敗能中斷嗎？ | [從按鍵到 5](docs/jumper.md#按下一次為什麼得到-5) · [先改號才選解](docs/jumper.md#打斷在離手之前) | [計次和三對呼叫](docs/generated/jumper-attempt.md) · [奇偶比較和再抽](docs/generated/jumper-draw.md) · [本機與他端的指令路徑](docs/generated/jumper-route.md) |
| 人在區 8，怎麼選到 13？旁邊有人還會抽 air 嗎？ | [兩種距離](docs/jumper.md#區-8-不等於-sector-8) · [原序號](docs/jumper.md#先問近人再取原序號) | [靜態鍵與世界點](docs/generated/jumper-origin.md) · [重查近人、候選和越界](docs/generated/jumper-pool.md) |
| 11:3 檔內第 15 鍵，何時真離手？1007 交的秒數給誰？ | [三份資料](docs/jumper.md#三份資料都提到這一球) · [通知步](docs/jumper.md#第-15-鍵不是第-15-步) | [選名、兩張清單與 J](docs/generated/jumper-play.md) · [十二欄與兩個時間格](docs/generated/jumper-relay.md) · [過渡、通知與片尾](docs/generated/jumper-notices.md) |
| 出手時球怎麼已經飛了 .625 秒？回 0 還有位置？ | [新側兩例](docs/jumper.md#新側的第-12-步與第-13-步) · [另給條件的第 18 步](docs/jumper.md#另給參考點的第-18-步) | [角色兩次起算](docs/generated/jumper-release.md) · [球的舊半秒和剛體](docs/generated/jumper-ball.md) · [411 解的校正與外推](docs/generated/jumper-curve.md) |
| 2 的通知怎麼取 7 的手位？兩邊會寫同一筆解嗎？ | [兩個方向的連結](docs/jumper.md#2-的-shootout-取-7-的-ball) · [最後的寫者](docs/jumper.md#air-的最後一個寫者) | [D 和 V 的條件](docs/generated/jumper-view.md) · [新建順序和讀矩陣](docs/generated/jumper-order.md) · [共用節點](docs/generated/jumper-shared.md) · [air 的兩份時間](docs/generated/jumper-flight.md) |
| 同一球碰框又進網？報了 GoalIn，為什麼仍是 8:7？ | [一窗三段](docs/jumper.md#一球同時問板框網) · [六個單項對照](docs/jumper.md#看到-goalin-卻沒加分) | [898 段與重報](docs/generated/jumper-edges.md) · [五個聲音鍵](docs/generated/jumper-sounds.md) · [兩處 6702](docs/generated/jumper-expiry.md) · [時鐘與三份比分](docs/generated/jumper-score.md) |
| 第 13 步投失，為何 2 送搶板、7 卻送火鍋？ | [先讀球 3，球 2 要等下一步](docs/rebound.md#第-13-步讀到的還是球-3) | [按下、放開和消耗](docs/generated/board-input.md) · [兩種角色與動作名單](docs/generated/board-gate.md) · [待傳、火鍋人選與組 24](docs/generated/board-context.md) |
| 球還有 2.7 高，換清單就搶不到？哪個 45 度含等號？ | [問 16:1，播 16:7](docs/rebound.md#問-161播-167) · [三個角](docs/rebound.md#三個角的頂點不同) | [查時與外推](docs/generated/board-predict.md) · [卡位和距高](docs/generated/board-reach.md) · [朝向與叉積](docs/generated/board-direction.md) · [強力籃板和改判](docs/generated/board-style.md) |
| 7 比較近，怎麼是 2 拿球？球已落地還會授球嗎？ | [兩筆 1011](docs/rebound.md#兩筆-1011-只換次序) · [早按晚收](docs/rebound.md#球先碰地仍會授球嗎) | [投失後逐步球位](docs/generated/board-live.md) · [一秒和六個阻擋欄](docs/generated/board-host.md) · [雙人十三例](docs/generated/board-example.md) |
| 回 0 也換段？為什麼前組號是沒有檔案的 16:19？ | [入列前換側](docs/rebound.md#入列前先換側) · [軌與縮放](docs/rebound.md#縮放用哪兩條軌) | [兩種第四值與兩份座標](docs/generated/board-relay.md) · [回到 Game 和歷史](docs/generated/board-apply.md) · [兩軸與兩條軌](docs/generated/board-shape.md) |
| `TipIn` 是補籃嗎？畫面球已跟著 7，邏輯球呢？ | [第 20 步才授球](docs/rebound.md#第-20-步才授球) · [畫面連結](docs/rebound.md#畫面球先連誰) | [三組 78 段](docs/generated/board-clips.md) · [按現組處理](docs/generated/board-touch.md) · [交換繪圖次序](docs/generated/board-render.md) |
| 搶板後第二下 D，怎麼按得到卻補不了？抽到灌就會進嗎？ | [兩個 .2 秒](docs/rebound.md#第二下-d-的兩個-02-秒) · [兩次比較](docs/rebound.md#補籃與補灌的兩次比較) | [改組、技能與時限](docs/generated/board-second.md) · [選號與第八值](docs/generated/board-finish.md) · [ShootOut 取點與選解](docs/generated/board-origin.md) |
| `1016` 第四值 0 也會換解？改哪一格才有三分？ | [節點是否留下 1](docs/rebound.md#哪個節點還留著-1) · [三次問舊解](docs/rebound.md#三次問的都是舊解) | [Host 與查詢秒](docs/generated/board-follow.md) · [換解、分值和 7028](docs/generated/board-return.md) |
| 先拿到再離手，同一步怎麼還會留下持球狀態？ | [兩件事同一步](docs/rebound.md#同一步先授球再離手) · [六條結果](docs/rebound.md#六條結果與兩個零) | [40 份末段與 7014](docs/generated/board-release.md) · [連按、授球與得分](docs/generated/board-chain.md) |
| 上一球若早點按 D，7 能在 2 離手前封嗎？ | [步 1…13 和另給站姿](docs/block.md#上一球第-13-步有沒有對手) | [按住或放開](docs/generated/block-prior.md) · [先選人再查類](docs/generated/block-route.md) |
| 相距一樣近，怎麼有一次沒抽？身高輸了仍能封？ | [另給 `11:1`](docs/block.md#另給-111哪兩步能判) · [候選 8 的四條路](docs/block.md#身高沒過仍能封) | [起投、離手與原解](docs/generated/block-start.md) · [近遠、方位與等號](docs/generated/block-range.md) · [兩次比較](docs/generated/block-draw.md) |
| 問 8、讀 3、送 8，向量又為何不像 `BlockOut` 的骨點？ | [從兩個 Q 到兩個向量](docs/block.md#查-8讀-3送-8) | [負秒和兩個查詢人](docs/generated/block-predict.md) · [取鍵與覆寫](docs/generated/block-vector.md) |
| 回來前就能連按？算出 40.25，怎會拿 100 去比？ | [兩個 .2 秒](docs/block.md#再按-d-的兩個-02-秒) · [第四格加多少](docs/block.md#比的是-100-加第四格) | [D 或 S 的技能與對象](docs/generated/block-second.md) · [九筆分差、保留與清零](docs/generated/block-adjust.md) |
| `1008` 回了 1，下一筆一定能回 3 嗎？回 5 能恢復嗎？ | [插 0 和換人](docs/block.md#先保留-1-才能保留-3-嗎) · [清值沒有換解](docs/block.md#清值沒有換解) | [Host、首鍵與節點](docs/generated/block-host.md) · [欄序、換側及精度](docs/generated/block-relay.md) · [套用與備份](docs/generated/block-apply.md) |
| 球已經連到 7，畫面為什麼還跟著掉球？ | [四個通知](docs/block.md#四個名字做四件不同的事) · [畫面用誰的手](docs/block.md#畫面球連到-7-就會用-7-的手嗎) | [36 段和兩種過渡](docs/generated/block-clips.md) · [當時的組號和值](docs/generated/block-notices.md) · [畫面取位](docs/generated/block-render.md) |
| 回覆晚一步，能先封再接？到期和封阻同時排 2 會加分嗎？ | [第 6 步](docs/block.md#第-6-步是封還是接) · [第 11 步](docs/block.md#第-11-步同時到期) | [23 例逐步](docs/generated/block-example.md) · [球待辦與接地](docs/generated/block-ball.md) · [420 組先後與 6702](docs/generated/block-race.md) |
| 舊解預測球在地下，7 還能自己搶板？ | [另一個第 13 步](docs/block.md#封完再按-d為什麼第-13-步才過) | [當下球位、重新提 1011 和第九訪](docs/generated/block-next.md) |
| 被封的灌籃誰改投？按 S 又是誰出手？ | [封灌時間](docs/block.md#灌籃看的不是離手那一刻) · [先備 `1242`](docs/block.md#先備-1242-再改投) · [S 後的四格](docs/block.md#改按-s-會留下哪三個數) | [衝撞力和五個抽值點](docs/generated/block-drive.md) · [兩種縮放與改段](docs/generated/block-contact.md) · [改投 `11:143` 與 1243](docs/generated/block-retry.md) |
| 灌籃被擋後，2 又按了投籃嗎？7 為什麼能替他選解？ | [改投的兩個位置](docs/retry.md#誰讓-2-改投) | [7 的位置和 2 的比較值](docs/generated/retry-select.md) · [兩份歷史和兩個播放槽](docs/generated/retry-play.md) |
| 標記已清還能取到舊解？哪幾步寫入，才連 0 都不報？ | [三個零](docs/retry.md#三個零有兩種來路) · [2,200 次寫入時序對照](docs/retry.md#晚到哪一步才會先退) | [初始化和五個時段](docs/generated/retry-cache.md) · [兩端的離手與片尾](docs/generated/retry-notices.md) · [逐步計時](docs/generated/retry-clock.md) |
| 同是 8:7，可能沒報、沒讀、讀了零，或已加分？ | [到期的三個出口](docs/retry.md#到期的三個出口) · [三份比分](docs/retry.md#從-87-到-107) | [逐指令到期分支](docs/generated/retry-due.md) · [Host 和時計](docs/generated/retry-host.md) · [總分和字圖](docs/generated/retry-score.md) |
| 畫面有 `GoalIn`，為什麼 2 沒報分？沒排掉球，球還會動嗎？ | [兩條球路](docs/retry.md#第-12-步之後球往哪裡走) · [同名段界](docs/retry.md#同樣的-goalin兩種比分) | [兩次重連](docs/generated/retry-view.md) · [剛體與外推](docs/generated/retry-ball.md) · [聲音鍵、段界與 IsNoGoal](docs/generated/retry-sounds.md) |
| 7 為何等眼前球比上限還高才提 1？2 在等什麼？ | [第 14 步](docs/retry.md#第-14-步眼前球太高) · [誰問到 D](docs/retry.md#第-17-步同一個-d-兩種提案) | [球更新前的按放與輪詢](docs/generated/retry-gate.md) · [高度、站位和重判](docs/generated/retry-reach.md) |
| 先提搶板也會回 0，為何第二人能回 1？哪一步真的換鍵？ | [兩筆之間多一件事](docs/retry.md#兩筆之間多一件事) · [球權早於片尾](docs/retry.md#第-16-步才換人) | [23 組競逐](docs/generated/retry-claim.md) · [逐筆回覆、逐員授球與延遲](docs/generated/retry-award.md) |
| 沒問、空本文、帶 0 怎麼分？為什麼開局後沒在計次仍能問？ | [三個開關](docs/legacy.md#三個不同的開關) · [十四格的比較順序](docs/legacy.md#7034-怎麼取碼) | [三層七槽](docs/generated/play-modes.md) · [查列、覆寫和十四格](docs/generated/playdata.md) |
| 哪一端在位移 8 加值？何時才是 540？整張表為零仍能回 6 嗎？ | [三端對照](docs/legacy.md#同一個-blockin-分三端) · [另給已是 143](docs/legacy.md#哪一次才讀到-143) | [17 個函式的 78 個寫點](docs/generated/play-writes.md) · [逐端加值與取碼](docs/generated/block-records.md) · [非零掃描與分段](docs/generated/play-totals.md) |
| `1011` 在哪一步授球或問 `7028`？`1016` 也等片尾嗎？ | [再看七獨取](docs/legacy.md#第-16-步授球和第-24-步片尾) · [另一個入口](docs/legacy.md#1016-又早在哪裡) | [搶板與補投的 5,760 種條件、82 列片尾](docs/generated/board-records.md) |
| `7030` 的 4 B 是次數嗎？為什麼第三人也會排提示？ | [前鍵與兩個區域變數](docs/assist.md#先看誰能問前鍵) · [離手和到期](docs/assist.md#離手與到期各查一次) | [兩個時點的呼叫](docs/generated/assist-records.md) · [加值指令與分支](docs/generated/assist-paths.md) · [兩種分類和 7070](docs/generated/assist-kind.md) |
| 2 已接球、回站姿，為什麼這一步還不能投？按一次 D 怎麼換了三段？ | [同輪接球](docs/assist.md#同輪接球還不能按-d) · [兩次問 20](docs/assist.md#站姿按-d-的兩次-20) · [再問 13](docs/assist.md#轉身後還要問-13) | [六人位置和四種先後](docs/generated/assist-pass.md) · [區 8 與兩張跳表](docs/generated/assist-shot.md) · [轉身、假投與配對](docs/generated/assist-turn.md) |
| 為什麼兩次選解卻只有一次離手？.3、1、3 秒各管什麼？ | [兩次取點](docs/assist.md#一個-d-兩次選解) · [持球秒怎麼算](docs/assist.md#哪一步剛好三秒) | [過渡、剩秒與通知](docs/generated/assist-clock.md) · [分區、重測與 1007](docs/generated/assist-aim.md) · [球更新和清旗](docs/generated/assist-ball.md) · [16 例逐步](docs/generated/assist-series.md) |
| 投者不問前鍵，傳者也能加 605？哪次授球竟把投者自己抄成前鍵？ | [三台各自的判斷](docs/assist.md#三台各看自己的鐘) · [組 18 另例](docs/assist.md#前鍵也能是自己) | [計次、主線和 Host](docs/generated/assist-sides.md) · [重授與前鍵](docs/generated/assist-board.md) · [另外一組加法](docs/generated/assist-extra.md) |
| 小字 2+1，大字卻是 2？離手前有作用也能沒加分？ | [同一球三次讀作用](docs/gauge.md#同一球三次讀作用) · [對手用舊分差](docs/gauge.md#對手用的是哪個分差) | [差額、作用和比分](docs/generated/gauge-points.md) · [90 例與另兩台](docs/generated/gauge-series.md) · [三條、提示與兩組大字](docs/generated/gauge-hud.md) |
| 一格多少？碰撞為何能查兩次？過三秒還會加嗎？ | [量表物件](docs/gauge.md#從另一個物件找到量表) · [索引 4、0、8](docs/gauge.md#前鍵不等於加值對象) | [重置與開關](docs/generated/gauge-start.md) · [45 項基值、64 個呼點](docs/generated/gauge-source.md) · [浮點數與整格](docs/generated/gauge-meter.md) · [按事件分人](docs/generated/gauge-events.md) |
| Space 亮了就能用？同一步扣掉又加回，會報幾格？ | [動作 43 的條件](docs/gauge.md#哪一關擋住了-43) · [步末報格](docs/gauge.md#扣掉又加回來怎麼報) | [按下和清鍵](docs/generated/gauge-space.md) · [1045 與 1046](docs/generated/gauge-relay.md) · [收、按、角色與球](docs/generated/gauge-order.md) |
| 作用 3 亮多久？名牌的數字為何與名字旁不同？ | [六十秒邊界](docs/gauge.md#六片全滅還沒問清) · [比較名字還是角色](docs/gauge.md#建立按角色更新按名字) | [五處問清和八個步長](docs/generated/gauge-clock.md) · [名牌與同名](docs/generated/gauge-tags.md) · [三張 BML 與圖塊](docs/generated/gauge-atlas.md) |
| 同一球也會乘 1.3？怎麼有助攻提示，卻沒有一級得分提示？ | [兩次乘法](docs/gauge.md#加分和乘-13-是兩回事) · [提示查誰](docs/gauge.md#提示查投者還是查自己) | [區 8 的門檻和偶比較](docs/generated/gauge-rate.md) · [15 個查鍵點](docs/generated/gauge-cues.md) · [兩種命令和直接啟動音](docs/generated/gauge-sound.md) |
| 空接按 F 查誰的技能？正面多一個對手怎麼反而傳得過？ | [兩個入口](docs/alley.md#按-f-走哪一支) · [只重查最近的人](docs/alley.md#近側多一個人) | [30 個號與 74 段](docs/generated/alley-catalog.md) · [技能與選人](docs/generated/alley-entry.md) · [角度、距離和抽款](docs/generated/alley-guard.md) |
| 有短跳卻沒走到？接球那步按住和放開差在哪裡？ | [六處查詢](docs/alley.md#六處短跳都沒留下) · [清鍵晚於通知](docs/alley.md#通知先到旗才立) | [14 個呼點與查時](docs/generated/alley-launch.md) · [兩次 v124 與 768 組排程](docs/generated/alley-link.md) · [70 個窗口與逐步讀鍵](docs/generated/alley-window.md) |
| 接力灌籃和投籃用同一式？正好 22.5° 反而沒扣？ | [先選號](docs/alley.md#先選動作再測這一投) · [三次防守取值](docs/alley.md#三分還要查三次人) | [7 的縮放和 11 的號](docs/generated/alley-finish.md) · [角度與倍率](docs/generated/alley-cover.md) · [底、限值與比較](docs/generated/alley-rate.md) |
| 框點解長 0 為何還要等六步？到期先問助攻還是空接？ | [交棒到離手](docs/alley.md#離手和到期同一步) · [6:19 和 6:20](docs/alley.md#到期先問-19-還是-20) | [舊尺度選解](docs/generated/alley-aim.md) · [換段與嚴格超時](docs/generated/alley-clock.md) · [12 球、三端提示與 Host](docs/generated/alley-score.md) |
| 組 24 為何改走搶板？第四值回 0 還能有聲音？ | [拋球折回](docs/alley.md#中間有兩步不行) · [三種 Alleyoop](docs/alley.md#三種-alleyoop) | [32 條球路](docs/generated/alley-lob.md) · [第二下前取 1011](docs/generated/alley-board.md) · [1016 與兩次授球](docs/generated/alley-follow.md) · [聲音鍵與清單](docs/generated/alley-sound.md) |
| 空接防守的第二下 D 為什麼還能提案？離手後還能算出截球嗎？ | [只有 142 再 D 送 3](docs/deny.md#只有-142-再-d-送-3) · [兩個視角](docs/deny.md#兩個視角) | [門與四個球](docs/generated/deny-entry.md) · [四種時間窗](docs/generated/deny-gate.md) · [計次與三台帳](docs/generated/deny-meter.md) · [取回覆步競逐](docs/generated/deny-race.md) |
| 封包在網路上長什麼樣？8-byte 框為什麼不是線上明文？ | [三層模型](docs/packet.md) · [兩個置換](docs/packet.md#2-tcp-線上層摘要) | [編碼、金鑰與置換](docs/generated/packet-wire.md) · [主線 ID 索引](docs/generated/opcodes.md) · [場上定義](docs/peer.md) · [缺檔結構復原](docs/missing-structures.md) |
| 能力條為何只有 12 排？技能、訓練和裝備如何顯示或使用？ | [角色名單、面板與場上體力](docs/gameplay.md)，含 `6030`、`6110`、`6106` 和兩種 `bar_str` | [能力欄位](docs/generated/abilities.md) · [技能位元](docs/generated/skill-flags.md) · [單人 NPC](docs/generated/npc.md) · [訓練與加成](docs/generated/bonuses.md) |
| 技能預覽和場上用同一個動畫嗎？ | [行進間快速傳球](docs/gameplay.md#實例行進間快速傳球)：`S24` 到 `9:51` 的條件、選名、出手和接球時間差 | [一般動作碼](docs/generated/motions.md) · [預覽與角色](docs/generated/previews.md) · [逐檔來源、事件與查詢](docs/generated/timelines.md) |
| 空中勾射看誰的時間？火鍋和籃板怎麼預測位置？ | [從 S34 到投籃者與防守者的兩份資料](docs/court.md#實例空中勾射投籃)，含 `12:21`、`19:8`、`16:1` | [運算式與實參](docs/generated/shot-inputs.md) · [出手、火鍋與籃板](docs/generated/court-events.md) · [球狀態與計時](docs/generated/ball-states.md) |
| `GoalIn` 就是得分嗎？球的第 0 筆是哪一條？ | [第 23 區的兩條軌跡](docs/court.md#實例第-23-區的兩條軌跡) · [Host 到 HUD：09 → 12](docs/court.md#實例從-09-到-12) | [分區與曲線](docs/generated/solutions.md) · [五種動作與佇列](docs/generated/court-queue.md) · [比分欄位與圖集](docs/generated/scoring.md) |
| 最後五秒為何有兩次相同提示？5:4 也會延長嗎？ | [從兩座鐘、得分後重新開球到節間與延長](docs/match.md) | [房內制式與 HUD](docs/generated/clock-hud.md) · [比賽鐘與進攻鐘](docs/generated/clocks.md) · [撲球與違例](docs/generated/restarts.md) · [節間與完場](docs/generated/periods.md) |
| `7052` 讀到哪裡？按回房和等倒數結束一樣嗎？ | [同樣讀過 532 B 的兩個分支](docs/match.md#實例兩條路都讀過-532-b) · [回房與逾時](docs/match.md#回房回大廳與逾時) | [主線與本機 Result 對讀](docs/generated/result-layouts.md) · [六份畫面、牌名、比較表與離開](docs/generated/result-ui.md) |
| 同樣從 43 升到 45 級，為什麼顯示不同？角色能力怎麼算？ | [結果頁兩個寫點](docs/economy.md#實例同樣升到-45-級) · [ALICE 與 MIKA_PF 的傳球值](docs/economy.md#本機成長與名單) | [Exp 與升級彈窗](docs/generated/advancement.md) · [位置起值與 Episode 名單](docs/generated/growth.md) |
| 點數是哪一欄？同為 68 B 的物品列有選項嗎？ | [大廳的四個數字](docs/economy.md#大廳的四個數字) · [頭飾試算](docs/economy.md#實例可愛乳牛頭飾) · [持有列與按鈕](docs/economy.md#實例同為-68-b-的持有列) | [角色欄與短更新](docs/generated/balances.md) · [單買和六支 6070](docs/generated/purchases.md) · [目錄與持有](docs/generated/inventory.md) |
| 技能槽是 15、20 還是 25？按套用傳的是遮罩嗎？ | [清單、分頁與剩餘技能點](docs/economy.md#技能槽是-1520-還是-25) · [閃電傳球的兩種 bit 與動作碼](docs/economy.md#實例閃電傳球) | [技能店、技能背包與場上旗標](docs/generated/skill-bag.md) |
| 物品碼旁邊的值從哪裡來？換了清單為何還用舊模型？ | [同碼查到兩個值](docs/appearance.md#實例同一碼的兩個查詢值) · [重複兩次也不重建](docs/appearance.md#只改第二值會重建嗎) · [第 3 格和第 4 格](docs/appearance.md#十八格和排序) | [本機目錄與外觀清單](docs/generated/wear-lists.md) · [重建和套裝分類](docs/generated/costumes.md) · [畫面格與排序表](docs/generated/channels.md) |
| 沒有圖示的衣服，模型會用哪一張圖？ | [從 2212383 查到基底的上身貼圖](docs/appearance.md#實例沒有圖示的-2212383) · [兩個模型、兩張圖](docs/appearance.md#實例兩個模型兩張圖) | [選包與角色分支](docs/generated/wardrobe.md) · [202 筆單人名單](docs/generated/appearances.md) · [合成順序與顏色](docs/generated/layers.md) |
| 背號 23 在哪張圖？找到人名卻沒找到音效，會換普通聲音嗎？ | [Room 的兩個入口](docs/appearance.md#背號-23-在哪一張圖) · [同一行的兩個音效鍵](docs/appearance.md#實例同一行的兩個音效鍵) | [圖案與數字格](docs/generated/uniforms.md) · [SnYell、SnGroaning 與音效清單](docs/generated/costume-sound.md) |
| 主 TCP 的某個 ID 在哪裡收送？ | [TCP 封裝、控制與分派方法](docs/tcp.md) | [ID 索引](docs/generated/opcodes.md) · [逐送點](docs/generated/primary-send.md) · [逐收點](docs/generated/primary-receive.md) · [工廠與虛表](docs/generated/dispatchers.md) |
| 舊檔的 `1013` 是登入還是接球？哪一份 C 的行號？ | [先分方向再對號](docs/legacy.md#先分方向再對號) · [短函式和 x87 回值](docs/legacy.md#短函式和浮點回值) | [舊檔指紋和 1,289 個方向鍵](docs/generated/legacy-ids.md) · [舊宣告與台版動作](docs/generated/legacy-court.md) · [33 欄與 69 個讀寫例](docs/generated/legacy-layout.md) |
| 登入、轉頻、進房、開局、結果有哪些分支？ | [從處理函式拆讀欄位](docs/flows.md)，含 `1004`、`6007/6009`、`6030`、`7052` | [可能回送的呼叫關係](docs/generated/edges.md) · [台版文案鍵](docs/generated/packet-text.md) |
| 何時是本機 Host，何時走觀戰？ | [場上內頭、四個分派器與不對稱案例](docs/peer.md) | [場上 C↔H 索引](docs/generated/peer.md) · [副 TCP 索引](docs/generated/secondary.md) |
| 表中空白、讀寫不一致或 XML 失敗，怎麼回查？ | 先看例外所屬的路徑、模式或包，再看個別證據 | [42 個主線接收 ID](docs/generated/receive-gaps.md) · [10 組場上差異](docs/generated/peer-differences.md) · [4 個標記例外](docs/generated/markup.md) |
| 若日後做服務，該從哪裡開始？ | [模組、狀態機、資料表、測試與分期驗收](docs/server-design.md) | 先做離線合約與狀態模型。未驗證的線上編碼、外層傳輸及交易規則不開放 |

### 這一版能確認到哪裡

- **資源**：811 個根目錄 PAK，加上三卷 ZIP 中唯一的 `res.pak`，共 812 包、55,363 筆。標記候選 11,074 份，有 4 份未解析；140,204 次可辨識的文字／路徑參照中，137,867 次精確命中、67 次依客戶端改尾碼命中、693 次只見異包同名、1,577 次未見。缺口不是執行失敗次數。
- **物品**：商店、數字 BML 與圖示的聯集 11,160 個 ID，9,218 個在預期位置同時有兩類檔。逐一核對 BML 中明列的角色分支，9,179 個按文字均命中，另 2 個要比對原始檔名位元組。`2216173` 的兩檔都在，標記卻不完整；隔離試讀有旁證，正式目錄仍標 `XML!`。存在不等於可裝備或交易。
- **場地與音效**：依 `B79090` 取檔名回場地包，模型與動畫共 2,158 / 2,160 次有檔，僅 `stage10/stage_10-.nsf` 兩筆 `rs.smd` 未見。音效表有 29 個重複的 album 鍵，其中 20 個的前後清單會改變路徑命中結果；172 份 `.wav` 實為 MPEG 幀。這些補查不改原始引用表。
- **介面**：986 份定義有 9,067 個控制項。323 份能對到固定包／檔名、另 3 份直接讀 DOM、602 份符合動態模板、58 份待查。`ui.texture` 的 182 次原始缺口逐一列明。**相同輸入下**，Room 的 `Stage.txt` 在 9／17 給 `stage52`／`stage51`，Game 的 `mapinfo.bml` 則相反；還不能據此斷言實際比賽載錯場地。
- **選角與建立**：Channel 左右鍵先查離中心兩格的鍵，刷新才移一格。固定四件裝扮用來畫占位角色，不能據此認定新角色會收到這四件。一般第二頁的介面檔有位置左右鍵，點擊函式卻沒比對這兩個名稱。`upper` 改的是風格，沒有找到獨立的髮型選擇鍵。
- **特殊角色**：47 組角色卡有 186 對 LV 圖；狀態 1 可以畫成選中，按確認卻只出提示。104 個 FaceID 有 71 個能在預測包找到臉部基底，其中 63 個按動作清單也能找到對應的段。沒有專名才退回通用名，選到專名後缺段不會因此重選。
- **臉與髮型**：按後備查詢規則，有 252 個物品碼能對到含「髮型」的單列品名，247 個能再查模型欄位。若改以兩個裝備格的遮罩篩選（`channel & 513` 非零），共有 2,789 碼，其中兩碼有檔卻沒有角色分支。`2213761` 另供一張臉部圖，配 c20 或 c38 各需混合一次，換成 c41 則沒有使用這張圖的網格。
- **頻道**：51、62、63 的清單都有四個選鍵。工廠 51 的球團在最右側，子項序 2，切頁和比較首值卻用 3。`6007` 的兩個讀取器先插入，再比首值決定這次要不要重畫。`6009` 首值 −42 在 Channel 讀 240 B，VSLogic 只讀 39 B。
- **大廳清單**：普通與練習分表卻共用頁欄，團體表另有頁欄。空列也可以保有節點。指定模式下，普通表首列 20 沒人、下一列 24 有人，格 0 會畫 24，按節點序取鍵卻先取到 20。取到鍵還有狀態檢查，不能斷言已進房。
- **進房入口**：選框、雙擊、右鍵選單各走不同的虛表槽。直接輸入號碼不從清單取鍵；`7108` 的練習分支一人例和 `8002` 團體表都能讀 101 B，前者 17 次複製，後者 21 次。Classic 和 ShowTime 各有兩個「直接開始」按鈕，其中有面積的不是同一個。
- **房內準備**：同一組四個人，兩隊各一人還帶刪除標記。條件例中，四人的狀態都為 1 反而不能開始，只有未標的兩個人為 1 才通過。原因是準備數看名字格，人數看未標節點。啟用、顯示、按鈕動作和實際開賽是四件事。
- **進度與交接**：本機的 0 和 100 都能到 `7303`。他人的進度列可從 40 降到 10，存 30 也可顯示 `100%`，不改存值。移除 Loading 後，若畫面列還有 Room、Popup，接 v54 的會是 Popup。`6024` 的送點則要從 Logic 的 v13 追。
- **開場計時**：48 列場景中，39 列在包內按原名找到 BML，9 列只有同名 XML，不能當成自動後備。代入對照檔，兩邊每輪各更新 0.125 秒。Game 若三段播完，第 59 輪才停；Host 可在第 57 或 69 輪建 `6602`。建構不代表已送達。
- **跳球和球權**：L225657 附近的浮點回值要對 PE 看。彈跳和籃板各 25 的例子，半徑約 1.39 仍可通過，3 是球高的下界。`17:6` 和 `17:7` 的 `TipIn` 都約在第 8 幀，`TipOut` 卻分別約在第 10、11 幀；`1017` 第四欄回來時還能改成 0。
- **六人復位**：在 `6601` 的一個條件例中，Host 給 `12+20×6`，Game **本機**另組 `4+24×6` 給 Render。前者標選中者，後者標同隊者。只改本機列舉順序，畫面球最後指回的人就能從鍵 3 變成鍵 2，沒有改邏輯球的持球鍵。
- **傳給誰**：六人例中，1 按預設 Q 查到隊友 2。對手 6 雖擋在中間，距離 2.7 卻不夠；到 7 的 4.05 才過幾何。若 7 的權重和狀態也過，目標鍵換成 7，選方向仍看 2。固定一次比較的輸入，只加傳者的值可讓原時間從 0.50 降到 0.45 秒，只加對手的值卻能改變目標。
- **何時拿球**：查 `PassIn` 的秒數不等於已收到通知。`7:1` 四幀的例子，若沒有過渡、每次推進 0.125 秒，第一輪就依序通知 `PassIn`、`SnCatch`、`AnimEnd`。接者處理 `PassIn` 可改持球鍵，球的更新才消化排入的狀態。兩個中間快照可以不同，最後結果相同。
- **何時走快**：速度欄 50、運球欄 50 的持球例，播放倍率是 1.04，位移卻是 `0.125 × 3.201`。版型 2 的加速在移動和碰撞之後才開啟。從第一輪就按住方向和 43，第二輪位移才加大，撞上 2 的時間由第 5 輪提早到第 4 輪。
- **碰撞與掉球**：設 7 朝 2 走、對方組 29、小角。首抽過可讓 7 退一步並排球狀態 2；第二抽才過不排。清旗的對照例交入號 9，7 卻能先後排兩筆 `4:4`，中間還給 2 一筆 `4:35`。兩筆相同不證明有兩次碰撞。
- **何時撿到**：2 第 7 輪到球的三維距離約 .9143，大於普通撿球的 .9。撲球另看高度與平面距離，能先過。這輪稍後球才碰地；第 8 輪角色讀到已往上彈的球，三維距離反而只剩 .8302。進入範圍還不是拿到球。
- **兩人爭搶**：第 12 輪另給 7 的位置。7 比 2 近，兩人卻都能交 1。階段 1、入口未鎖、沒有其他處理時，這支 Host 保留先處理的 1。另一人回 0 仍可有動作紀錄。2 先取和 7 先取，不只持球鍵不同，連進攻鐘有沒有重設也不同。
- **撲接快傳**：第二次 S 先查有沒有隊友，不把隊友鍵交給 `1041`。片尾重查才把人選交給傳球分支。型 18 的一例，傳者查 `7:5`，接者查 `7:186` 查空，待播卻是 `7:8`。查不到段的 .1 秒也不是接者的等待時間。
- **主動抄截**：一般支、角 90°、抄截與運球各 50，沿 Game 版型 2 初值且修正為零，首值約 7.5、次值卻是 0。首過仍抽第二次，結果只能撥掉。把 2 的動作換成 `11:73`，同樣兩抽可以直接取球。這是給定輸入的分支，不是實測成功率。
- **回值與授球**：`1009` 的號 3 先於第五值分派，回 0 仍可讓 7 到 `21:3`。若到 `StealIn` 時仍是這個號，邏輯可以授球；繪圖旗卻是 0，無方向到片尾還能寫 `1:19`。反過來，未中也有 `SnSteal`，不能用聲音算換手。
- **被抄時的 D 和 S**：2 在 `22:2`，D 那條路過區域、時間、輸入和球旗檢查，能用 `11:3` 讓首個 `21:3` 改成 `21:5`。S 的專支查到或查不到隊友都會退出，接不到同一函式裡的兩處 `9:50`。兩支都能在問鍵前就清計時。
- **先換側，後換手**：Game 收 `1009` 第五值 1，條件合時先把 7 的參考點給 L+356，還沒入列。原位的 2 距正、負兩側都約 12.48。即使一直有一路清秒，區 12 仍在讀 D 前退出。新側的 2 距 3.75，從區 8 進 `11:3`，卻用 `ORIGIN` 反 X 後的距離與方向選到軌跡區 13。
- **三個秒數**：每步 .125，帶入上次掉球留下的 .5。第 5 步 C 的 `ShootOut` 清秒再加 .125，B 已用 .625 查位置；D 寫起點後，V 才問第一個 .125。D2 的通知可以取 D7 的 `BALL`，共用同一解時下一步 B 才讀到這次改寫。
- **計分與畫面**：`11:3` 先選解，離手可交 `6703`，到期才可能交 `6702`。同一條成功解，畫面漏接離手仍能加分；反過來，聽到網聲的條件都成立，卻能在本機未送、Host 比較不合或畫面未抄分時看到舊分。三個原因要分開驗。
- **預測與授球**：第 18 步球高約 2.701。查 `16:1` 的 `TipIn`，M、F 只差一格，預測高度約 1.814、1.628，恰在 1.8 下限兩側。M 的兩人都過，先獲保留的那人到第 20 步才拿，這時球高約 1.531。改讓回覆晚兩步，球還能先落地再授球。
- **第二下 D**：輸入秒恰 .2f 可以交 21，角色秒恰 .2f 已不能補。兩欄都 .125 時，若 `1011` 已為 2 換側，他距框從 1.25 變 19.75；換 7 獲准，距 .75 卻是角色 3。能提搶板不表示能補籃。
- **同一步的兩筆寫入**：另給不換側的 `18:9`，第 21 步 `BallIn` 排球 1，`ShootOut` 直接寫 3，球更新才備份 3、寫 1。角色仍在計時，兩條解分別第 26、27 步到期。`1016` 第四值回 0 的例子則有這兩個通知，卻都不授球、不離手。
- **火鍋與截球**：`11:3` 在組 11 內屬類 0，選中投者也能送次鍵 0、值 0。另給 `11:1`，首判過而身高沒過只改送號。`BlockOut` 值 1 才排掉球，`CatchIn` 值 3 另授球。420 組時序中有 135 組先封再接，其中 120 組呼叫兩次紀錄函式，持球鍵卻都只換一次。
- **封完再搶**：`19:8` 的一例先外推得到 −3.723，仍能按當下球高 3.577 提 1；本機 Host 第九訪能清 +116，不能連 +232 一起清。能提出、回 1、收到 `TipIn` 和換人分開查。
- **灌籃改投**：`11:6` 用 `Block` 查窗，不是 `ShootOut`。一支先送 `1242` 備存，再送 `1008` 值 7。沒按 S，步 7 換 `11:143`，步 11 才再離手；S 回 8 先截走，會清對手標記，卻留下備存的三個數。
- **備存與到期**：新建會清標記、位置和三值，普通出手的 `4E306C` 只清標記。值 7 的 `BlockIn` 不等標記就取三值。只寫一次、在當步兩人之前寫入時，晚到而導致先退的範圍是「離手步之後，沿用舊解的到期步以前或當步」。2,200 次指定試算有 496 次先退，沒有據此估計實戰機率。
- **改投後搶板**：舊零解的例子，步 13 看見球 2，7 預測高約 3.548，仍不能提 1；步 14 眼前高約 3.528，預測卻降到 3.460，才過 3.5125 的上限。H 留 1 以後，還要等 `TipIn` 按當時的旗授球。
- **計次和取碼**：Game 的 `7034` 有 2 B，每次只更新十四格中第一個不同的舊值，回序號或 0；Practice 另有 0 B 的同號呼叫。`7900` 則只列當時非零格。給第 76 列首兩欄 1、255，第二下 D 走移欄時兩格都歸零；彙總能是空的，下一問卻能回 6。
- **授球和紀錄**：`1011` 非零，`TipIn` 可授球，另給原段一直推到片尾、球旗與解符合，才可到 v87。`1016` 則在套用時直接讀第四值，可在寫 `+1748` 前問 v87。這些呼叫都不算正式統計。
- **接球後投籃**：`PassIn` 可換鍵、排球 1，片尾回 `1:1`。若接球和片尾在同一步，檢查站姿輸入時球仍是 4。另一個例子在接球一秒按 D，分類仍用到 2，卻在兩次 `1007` 讀值前清掉；`11:2` 和 `11:1` 各能選解，只有後者離手。
- **前鍵與三秒**：`4E4270` 到期才查 B+1344 和 double B+1320 **<3**。`7030` 帶前鍵而非次數；T+605 另查前鍵在本端是否通過。`18:28` 同一人再獲授球，前鍵可由 1 變 2，不能把它直接當傳球紀錄或正式助攻。
- **量表與作用**：`549CA0()` 取得 `CGaugeSystem`。重置後一格 100，最多三格。作用靠 `1045` 套用，格數另由 `1046` 報。第 12 步裡先扣一格又加回來，雖然首尾都是 1 格，仍會報 1。作用 3 的計時則要**超過** 60 秒才問清，問了還不等於已清。
- **差額與小字**：`1007`、`1016` 都能覆寫 L+868。`6702` 第三欄取保存的差額，第四欄才另查作用。Host 通過時加第二、三欄；加分圖的小字看的是第二、四欄經 `6603` 帶回的值。作用 1、2、3 在另一個區 8 出手門檻上卻都能乘同一個 1.3。
- **接力與出手**：組 7 先推段再讀 D。`PassIn` 當下角色已換、球還沒換；到 `Alleyoop` 當下才立旗又太晚。`11:55` 取框點，該區四筆成功解全是 0 秒，仍等 `ShootOut`。第 24 步直接寫球 3、同輪到期再排 2，持球 .6875 秒，命中先問 `6:19`。
- **拋球與聲音**：組 24 傳出就能問 `6:20`，不等命中。`SnAlleyoop` 另查整數鍵 36、37，`24:7/8` 兩段都沒有這個鍵。接者能否走組 18 要看第一次 D 的再判和回覆時點；`1016` 第四值非零才會從 `ShootOut` 離手，第八值 0 也能投出去。
- **空接防守**：7 每步輪詢 D，四種時間窗配側距與重讀距，`11:142` 的接球窗 `[10-14]` 整窗平移。第二下 D 只有 142 再送 3；696 組兩筆回覆裡 552 組直接接、144 組先封再接，`Ok` 只記 v89 呼點。計次列號是 `T+2+7k+j`，`4E89B0` 空路由只落 j=5 的診斷列。
- **能力與加成**：Room 名單到 Game 有 14 欄，面板只用前 12 欄，另兩欄能追到體力與恢復區。兩個技能陣列共 148 槽，展開與回寫不是完全對稱。`TrainingShop.txt` 96 列中有 3 列名稱與說明的正項不同、1 列缺增量，不能當作數值規則表。
- **動作與事件**：一般選名有 1,160 個碼對；技能預覽另有 136 個鍵，和商店表的交集為 132。重讀 310 份 SAP、4,630 段、4,167 個事件。「行進間快速傳球」的同名人物片段，預覽為 64 幀無事件，場上兩份清單的候選都是 10 幀，`PassOut` 時點卻相差約 1 幀。
- **投籃與爭球**：追到 23 個運算函式的 171 個直接呼叫，`49D920` 的前兩欄在不同路徑會對調。核對 342 段出手的 `ORIGIN / BALL` 位置鍵。勾射火鍋的一支用防守者查時間、投籃者查位置；48 組時間對照不是實測成功窗。
- **球與比分**：`simulator.pak` 的索引有 31 區、411 筆解、898 段曲線。`GoalIn` 是繪圖端的段界字串；Host `A481F0` 另做加法，遊戲端讀 `6603` 的第 4、6 欄覆寫主客總分。這又不同於主 TCP 的 `7052` 結果頁。
- **計時與重新開球**：一般 Host 計時制在最後五秒，進攻提示查 `進攻鐘 < 比賽鐘`，稍後比賽提示查 `比賽鐘 ≤ 進攻鐘`。兩鐘從 6 跳到 5 可以連續兩次呼叫 `6605(5)`。結束判斷另有 288 組算例；指定節碼的計時分支在平手**或**合計未滿 10 分時可能延長，另一支只查平手與記號。
- **結果頁**：兩支讀取器共 156 個實體複製點，以 260 組條件驗算讀取進度。Host 本機陣列的 186 B 可逐次配對，不能套用到主線 `7052`。共用尾最後 40 B 對到台版四列紀錄與比較值；回房按鈕先到 `6200` 再到 `7012`，逾時的順序相反。
- **升級與成長**：結果頁讀取新等級的條件是開關 A 非零，寫回角色則要求 A 等於 1。兩種版面寫入的時機不同。另有七套位置起值，可按 Episode 的 166 次出場代算 14 欄，只表示走本機初始化分支時的值，不是線上升級公式。
- **商店與持有**：大廳 `6011` 和 `6077` 的兩種貨幣順序相反，單買視窗的 `mypoint` 對到 BP（遊戲貨幣）。持有物品 `6066` 的兩個例子同為 68 B、19 次複製，持有技能 `6116` 也有同為 38 B、11 次複製的不同讀法。
- **技能背包**：背包變更檢查與場上展開按同號比對，148 個槽有 126 個段內 bit 相同、17 個不同、5 個未見展開。例「閃電傳球」在背包是 bit 11，Room 是 bit 10。按鈕可關閉畫面，不能以此判定已保存。
- **外觀更新**：`6011` 的外觀對可由本機五碼查表補上第二值，不是直接沿用物品碼後的 byte。`90CC30` 查每個新碼能否在舊列找到，不按出現次數一對一配對。圖示、套用標記和貼圖排序另有三種用法，兩筆 4 可各選第 3 格，跨筆相加的標記卻指第 4 格。
- **模型與貼圖**：預測包有 BML 的 9,341 個物品碼各試五種角色型。另按 Episode、教學與單人比賽的 202 筆名單代入，722 次物品中有 14 次未見圖示；所選分支含基底的 3,055 次非空模型、貼圖路徑卻全中。同型有圖的槽不必自己有模型，重複路徑也不能先去重。
- **套裝與聲音**：兩個事件有 26 個 PE 呼叫、25 個反編譯 C 起行。讓設定 byte 等於 1，按 104 個 FaceID 試組 0，每個事件各有 35 個名字拼出的鍵查無同名節點，另有 19 個鍵的末清單有列卻全缺檔。這兩段不因選鍵後缺檔就再問普通聲音。
- **主 TCP**：954 個直接送出呼叫，825 個有單一長度候選，其中 821 個由 C 再算相符、4 個僅 PE 可見。數字直送 411 種 ID、接收候選 524 種、交集 2，合計 **933** 種應用 ID。接收中 482 種至少找到一條複製軌跡；另外 42 種已逐一核對，有些會改變本機狀態或觸發其他訊息，`7095`、`8365` 則只追到轉派。**未見複製不等於空包。**
- **副 TCP 與場上訊息**：副線 4 種送、5 種收；場上另有 111 種 ID、278 列接收候選。例 `1004` 在主線 Login 有結果分支，場上則按模式讀三個 byte 和兩個浮點或短值。兩張表不能相加當作同一個 opcode 空間。場上 `1042` 在不同邏輯層的讀函式呼叫次數也不同。
- **跨版對照**：五份舊標頭有 822 行方向巨集，去重後 510 個方向鍵。只取主線和場上四向，499 個舊鍵中有 323 個能在台表找到同向同號的證據，不表示同用途或同形狀。舊 `CLogicCharacter+1748` 註作搶板秒，台版 `+1748` 卻是結果值；秒在 `+1848`。

**證據分級**：原檔的 bytes、PE 指令及反編譯行是定位依據；條件化長度、名稱對應、間接呼叫和流程連接是有條件的推論；實際網路時序、狀態旗標、欄位語意和伺服器權威規則仍待授權樣本驗證。本次未執行客戶端或其腳本、連線到遊戲服務或擷取流量。`--check` 通過表示可重現，不是原客戶端相容性測試。

## 重跑與驗證

在完整的儲存庫根目錄執行。`packets.py` 和 `gameplay.py` 都要保留 `old_sourcefile/`；不必另取前一份反編譯 C。建議 Linux、區分大小寫的檔案系統、Python 3.11（本次 3.11.2）。請保持原始檔案及換行；不要額外把 `res.pak` 解到根目錄。資源、介面及 `gameplay.py` 掃描各需約 0.54 GB 暫存空間拼接和讀回 ZIP，建議預留至少 1 GiB，依序執行。稽核不用 Bun 或 Windows；封包、介面及 `gameplay.py` 的分析依賴 [Capstone 5.0.6](tools/audit/requirements.txt)。

```sh
# 合成資料的回歸測試、實際資源核對：只用 Python 標準庫
python3 -m unittest discover -s tools/audit -v
python3 tools/audit/assets.py --check

# 封包、介面、選角與創角、頻道與大廳、房內與載入、開場與復位、傳接球、移動與碰撞、掉球與爭搶、主動抄截、被抄時的投籃、投失搶板、火鍋與截球、被封後改投、跨版與計次、投籃與助攻、量表與加分、空中接力、空接防守、比賽、商店及外觀核對：首次安裝相依套件後即可離線執行
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/audit/requirements.txt
.venv/bin/python tools/audit/packets.py --check
.venv/bin/python tools/audit/ui.py --check
.venv/bin/python tools/audit/gameplay.py --check
```

- `--check` 重算並以 bytes 比對 [docs/generated/](docs/generated) 的產生檔，四支工具共 400 份 UTF-8 Markdown（資源 13、封包 11、介面 3、`gameplay.py` 373），不覆寫報告。指紋、邊界、交叉檢查或結果不符即非零結束；`Drift` 表示結果與存檔不同。已知的 4 個標記例外、未解 ID 及不同形狀都保留在報告中。隔離試讀不改原包或正式統計。
- 省略 `--check` 會**重建並覆寫**相應的產生檔，不變更原始客戶端檔案與手寫文件。要改產生檔請修改 [工具](tools/audit) 再產生，不要手修表格。
- 加 `--export` 可另存 TSV（四支工具共 1,503 份、611,224 筆資料：資源 11、封包 10、介面 10、`gameplay.py` 1,472）；可與 `--check` 同用，成功後寫到被 Git 忽略的 `.cache/audit/`，不匯出素材內容。每支工具同時至多開 32 張輸出表，先寫暫存檔，檢查失敗不發布這批表。目錄是暫存，刪除後可重建。每次掃描器都從原始輸入開始，不以 TSV 當真值。

### 查詢範例

先依序執行前四行，再挑想查的範例。這裡有 1,231 條 AWK 查詢，涵蓋 1,166 張表。輸出中的空欄與 0 不同。也可以跳到：

- [選角與創角的查詢](#選角與創角的查詢) · [用三張表重算髮型](docs/creation.md#用三張表重算髮型的分母)
- [頻道與大廳的查詢](#頻道與大廳的查詢) · [重算格號與兩種讀序](docs/lobby.md#重算格號與兩種讀序)
- [房內與載入的查詢](#房內與載入的查詢) · [重算準備鍵、進度與移除結果](docs/room.md#重算準備鍵與載入進度)
- [開場與復位的查詢](#開場與復位的查詢) · [重算開場輪次、撥球幀位與六人復位](docs/opening.md#重算時間與六人復位)
- [傳接球的查詢](#傳接球的查詢) · [重算目標、時間、持球鍵與球狀態](docs/passing.md#不用遊戲檔重算兩道題)
- [移動與碰撞的查詢](#移動與碰撞的查詢) · [重算碰撞輪、寫入次序和兩次拍球](docs/movement.md#不用遊戲檔重算三段)
- [掉球與爭搶的查詢](#掉球與爭搶的查詢) · [重算球位、兩人受理順序和撲接快傳](docs/pickup.md#不用遊戲檔重算三段)
- [主動抄截的查詢](#主動抄截的查詢) · [重算兩個球時計、兩關、回零後的球權和第 13 步](docs/steal.md#不用遊戲檔重算四段)
- [被抄時的投籃查詢](#被抄時的投籃查詢) · [重算兩種分區、奇偶抽值、三個時點與三份比分](docs/jumper.md#不用遊戲檔重算四段)
- [投失搶板查詢](#投失搶板查詢) · [重算預測點、兩筆先後、接地、連按與補投](docs/rebound.md#不用遊戲檔重算五段)
- [火鍋與截球查詢](#火鍋與截球查詢) · [重算抽值、取樣、通知、420 組先後、封完再搶與重投](docs/block.md#不用遊戲檔重算六段)
- [被封後改投查詢](#被封後改投查詢) · [重算兩槽、2,200 次時序、報分、球高、預測與授球](docs/retry.md#不用遊戲檔重算六段)
- [跨版與計次查詢](#跨版與計次查詢) · [重算計次、十四格、三個號、兩格歸零、分段和片尾](docs/legacy.md#不用遊戲檔重算六段)
- [投籃與助攻查詢](#投籃與助攻查詢) · [重算傳接、測試、換段、三秒、三端與同人再授](docs/assist.md#不用遊戲檔重算六段)
- [量表與加分查詢](#量表與加分查詢) · [重算差額、事件加值、跨格、六十秒、乘法和兩側計時](docs/gauge.md#不用遊戲檔重算六段)
- [空中接力查詢](#空中接力查詢) · [重算兩人排程、按鍵窗、選號、到期、空中球位與兩次授球](docs/alley.md#不用遊戲檔重算六段)
- [空接防守查詢](#空接防守查詢) · [重算接球窗平移、T+ 列號、24 探針與兩道距離](docs/deny.md#不用遊戲檔重算四段)

```sh
python3 tools/audit/assets.py --check --export
.venv/bin/python tools/audit/packets.py --check --export
.venv/bin/python tools/audit/ui.py --check --export
.venv/bin/python tools/audit/gameplay.py --check --export

# 在本機追同一個物品和同一個收包 ID；AWK 欄位從 1 起算
awk -F '\t' '$1==2112991 || $9=="可愛乳牛頭飾"' .cache/audit/items.tsv
awk -F '\t' 'tolower($4)=="i2112991.bml" || tolower($4)=="u2112991.png"' .cache/audit/entries.tsv
awk -F '\t' '$1=="item8/i2112991.bml"' .cache/audit/refs.tsv
awk -F '\t' '$1==1004 && $2=="Login"' .cache/audit/receive.tsv

# 查同一物品的各角色、場地同名檔，以及 C 播放鍵對到的兩個節點
awk -F '\t' 'NR==1 || ($2==2710831 && $3==1)' .cache/audit/item-objects.tsv
awk -F '\t' 'NR==1 || $6!=$7' .cache/audit/item-models.tsv
awk -F '\t' 'NR==1 || ($1=="stage01/stage.nsf" && $4==88)' .cache/audit/geometry.tsv
awk -F '\t' 'NR==1 || $3=="minigame_ox_start"' .cache/audit/audio-calls.tsv
awk -F '\t' 'NR==1 || $5=="minigame_ox_start"' .cache/audit/audio-refs.tsv
awk -F '\t' 'NR==1 || $1=="sound/minigame_ox_start.wav"' .cache/audit/audio-files.tsv

# 未見複製的例子、場上逐分支的例子（含表頭）
awk -F '\t' 'NR==1 || $1==3514' .cache/audit/receive-gaps.tsv
awk -F '\t' 'NR==1 || ($1==6601 && $2=="H→C")' .cache/audit/peer-branches.tsv

# Room 工廠 3 → v41 → 載入函式 → 台版左箭頭 → 圖集；另查兩套地圖來源不同或表外的列
awk -F '\t' 'NR==1 || ($1==3 && $3==41 && $8>0)' .cache/audit/ui-links.tsv
awk -F '\t' 'NR==1 || $2=="8056B0"' .cache/audit/ui-loads.tsv
awk -F '\t' 'NR==1 || ($1=="ui_room/ui_room_2e_twn.bml" && $4=="button_map_left")' .cache/audit/ui-widgets.tsv
awk -F '\t' 'NR==1 || ($1=="ui_room/ui_room_2e_twn.bml" && $2==76)' .cache/audit/ui-textures.tsv
awk -F '\t' 'NR==1 || $13!="相同"' .cache/audit/ui-maps.tsv

# 找貼圖兩種比法的交集、賽程分支缺少的 ID、Result 提示的文案鍵
awk -F '\t' '$8=="ui.texture" && $10!="" {n[$10 " → " $12]++} END {for(k in n) print k,n[k]}' .cache/audit/ui-textures.tsv
awk -F '\t' 'NR==1 || ($1=="8A4382" && $10=="未見")' .cache/audit/ui-groups.tsv
awk -F '\t' 'NR==1 || $6=="T_MSG_MATCH_030"' .cache/audit/ui-labels.tsv

# Game 5、GamePractice 52、PopAbility 61：由登錄到虛表。查兩個畫面的同名 ID、傳球欄與訓練文案異常
awk -F '\t' 'NR==1 || $1==5 || $1==52 || $1==61' .cache/audit/ui-registry.tsv
awk -F '\t' 'NR==1 || ($4=="bar_str" && ($1=="ui_game/ui_game_fullcourt.bml" || $1=="ui_lobby/ui_userinfo_ability.bml"))' .cache/audit/ui-widgets.tsv
awk -F '\t' 'NR==1 || $2=="pass"' .cache/audit/abilities.tsv
awk -F '\t' 'NR==1 || $10!=""' .cache/audit/training.tsv

# S24：技能位元與場上讀點 → 商店文案及兩種預覽 → 一組場上分支與 SAP 內事件
awk -F '\t' 'NR==1 || ($1=="S" && $2==24)' .cache/audit/skill-flags.tsv
awk -F '\t' 'NR==1 || ($1=="S" && $2==24)' .cache/audit/player-reads.tsv
awk -F '\t' 'NR==1 || ($2==2 && $3==24)' .cache/audit/skill-text.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==24)' .cache/audit/previews.tsv
awk -F '\t' 'NR==1 || ($1==9 && $2==51) || ($1==7 && $2==10)' .cache/audit/motions.tsv
awk -F '\t' 'NR==1 || $1=="4A84E0" || $1=="4A852E"' .cache/audit/event-calls.tsv
awk -F '\t' 'NR==1 || $4=="B_RUN_DRIBBLE_PASS_BACK_1"' .cache/audit/timelines.tsv
awk -F '\t' 'NR==1 || ($3=="B_RUN_DRIBBLE_PASS_BACK_1" && $6=="PassOut") || ($3=="N_STAND_INTERCEPT_LOW_1" && $6=="PassIn")' .cache/audit/events.tsv

# S34 勾射：兩個方向 → 場上段 → 第 29 鍵的 ORIGIN、BALL → 兩個查詢及火鍋取樣時間
awk -F '\t' 'NR==1 || ($1=="S" && $2==34)' .cache/audit/skill-flags.tsv
awk -F '\t' 'NR==1 || ($1==12 && ($2==21 || $2==22)) || ($1==19 && $2==8)' .cache/audit/court-events.tsv
awk -F '\t' 'NR==1 || $5=="12:21"' .cache/audit/shot-origins.tsv
awk -F '\t' 'NR==1 || ($2==21 && $3==8)' .cache/audit/hook-times.tsv
awk -F '\t' 'NR==1 || $3=="4B86C8" || $2=="53F730"' .cache/audit/shot-inputs.tsv

# 查 1007 的第 6 欄和兩個不同的 Q 位移、球狀態 3 的直接寫點
awk -F '\t' 'NR==1 || ($1==1007 && ($13==112 || $13==128))' .cache/audit/court-queue.tsv
awk -F '\t' 'NR==1 || $2==3' .cache/audit/ball-states.tsv

# 第 23 區：兩個第 0 筆、先碰板再進的 success #1；另查比分覆寫與主隊數字來源
awk -F '\t' 'NR==1 || $1==23' .cache/audit/sectors.tsv
awk -F '\t' 'NR==1 || ($1==23 && $3==0)' .cache/audit/solutions.tsv
awk -F '\t' 'NR==1 || ($1==23 && ($3==0 || ($2=="success" && $3==1)))' .cache/audit/curves.tsv
awk -F '\t' 'NR==1 || $1==6702 || ($1==6603 && $9=="Game" && ($2==4 || $2==6))' .cache/audit/score-fields.tsv
awk -F '\t' 'NR==1 || ($1=="ui_game/ui_game.bml" && ($2==15 || $2==16))' .cache/audit/score-widgets.tsv
awk -F '\t' 'NR==1 || ($1=="ui_game/ui_game.bml" && (($2==15 && ($4==0 || $4==1)) || ($2==16 && ($4==9 || $4==2))))' .cache/audit/ui-textures.tsv

# 台版 Room 的制式和細項，追到兩個 fullcourt 目標格、兩個警示。分開比待判寫點和兩鐘同時跳的次序
awk -F '\t' 'NR==1 || $5=="805842"' .cache/audit/room-controls.tsv
awk -F '\t' 'NR==1 || ($4=="68963A" && ($3~/target_score/ || $3~/timeoff/))' .cache/audit/clock-widgets.tsv
awk -F '\t' 'NR==1 || $1=="11B6081" || ($1=="1188620" && $6=="--")' .cache/audit/clock-stores.tsv
awk -F '\t' 'NR==1 || $1=="一般" || $1=="另臂" || $1=="兩鐘 1"' .cache/audit/clock-ticks.tsv

# 6619 的兩個方向、中場的兩個 ID，以及同一撲球動作末參數的差異；按相同條件比較 5:4、6:4、5:5
awk -F '\t' 'NR==1 || $1==6619 || $1==6610 || $1==6611' .cache/audit/match-routes.tsv
awk -F '\t' 'NR==1 || ($1=="4C8DF0" && $4==23 && $5==4)' .cache/audit/loose-ball.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==1 && !$4 && !$5 && !$8 && !$9)' .cache/audit/period-tests.tsv

# 同為 532 B，第 17 欄 secondGateOffset 分別是 435、443；查 B 的讀點與牌名值；另從本機位移 31 追到第 1 個實參
awk -F '\t' 'NR==1 || ($2==2 && $3==1 && $4==3 && $5==3 && $13==532)' .cache/audit/result-sizes.tsv
awk -F '\t' 'NR==1 || $7=="8011DE" || $7=="801264" || $7=="7FE524"' .cache/audit/result-copies.tsv
awk -F '\t' 'NR==1 || $2==31 || $2==172' .cache/audit/result-local.tsv
awk -F '\t' 'NR==1 || $3=="7FE644"' .cache/audit/result-stats.tsv

# 比較表第 13 格（從 0 起）、標題和紀錄兩個控制項、兩個離開按鈕；另查寬高都為 0 的目的格
awk -F '\t' 'NR==1 || $1==13' .cache/audit/result-mypage.tsv
awk -F '\t' 'NR==1 || $3~/^textgroup_mypage_/ || $3=="button_goroom" || $3=="button_golobby"' .cache/audit/result-widgets.tsv
awk -F '\t' 'NR==1 || length($13)>0' .cache/audit/result-widgets.tsv

# 43 → 45：讀點、更新時看到的級數與最後的寫入；x=3、y=9 的圖格請求。另查兩個位置的傳球起值及出場例
awk -F '\t' 'NR==1 || ($1=="7FF510" && $2>=58 && $2<=67)' .cache/audit/result-copies.tsv
awk -F '\t' 'NR==1 || ($2==1 && $4==45 && $6==0 && $8==150 && $9==3)' .cache/audit/level-tests.tsv
awk -F '\t' 'NR==1 || ($2==1 && $5=="vartexgroup_levelup_value")' .cache/audit/level-tiles.tsv
awk -F '\t' 'NR==1 || (($1==2 || $1==3) && $5=="pass")' .cache/audit/growth-bases.tsv
awk -F '\t' 'NR==1 || ($1==0 && ($2==0 || $2==5) && $7=="ALICE") || ($1==7 && ($2==0 || $2==3) && $7=="MIKA_PF")' .cache/audit/episode-stats.tsv

# 大廳：6011 的位移 51、55 和 6077 的位移 4、8；再看 6084 和四個控制項
awk -F '\t' 'NR==1 || ($1=="Lobby" && ($9==51 || $9==55))' .cache/audit/char-copies.tsv
awk -F '\t' 'NR==1 || ($2=="Lobby" && ($1==6077 || $1==6084))' .cache/audit/balance-copies.tsv
awk -F '\t' 'NR==1 || ($1==2 && $10>=200 && $10<=212)' .cache/audit/tag-bindings.tsv

# 單買命令的子列、選項型別和文字；兩個 t=3 的 36 B 算例中 next 的位置不同
awk -F '\t' 'NR==1 || $9=="choice" || $9=="leaf"' .cache/audit/offer-reads.tsv
awk -F '\t' 'NR==1 || ($1==2112991 && $2==0 && $4!="" && $5==7)' .cache/audit/price-tests.tsv
awk -F '\t' 'NR==1 || $1~/^17 / || $1~/^61(08|18) r=−2$/' .cache/audit/shop-labels.tsv
awk -F '\t' 'NR==1 || ($2==3 && ($3==11 || $3==0) && $7==36)' .cache/audit/receipt-tests.tsv

# 物品 68 B、技能 38 B 與 105 B：按 indices 查 id、scope、index；再看持有物第 1 格
awk -F '\t' 'NR==1 || ($1==6066 && $2=="MyItemShop" && $8==68)' .cache/audit/stock-tests.tsv
awk -F '\t' 'NR==1 || ($1==6066 && $2=="MyItemShop" && $5>=9 && $5<=20)' .cache/audit/shop-reads.tsv
awk -F '\t' 'NR==1 || $1==0' .cache/audit/stock-slots.tsv
awk -F '\t' 'NR==1 || ($1==6116 && $5==1 && $9==38) || ($1==6146 && $9==105)' .cache/audit/skill-tests.tsv

# 背包：第 10、20 格的個位，兩種末頁與前置檢查；閃電傳球的 bit、預覽和兩筆場上事件查詢
awk -F '\t' 'NR==1 || ($1==1 && $15!=$19)' .cache/audit/bag-slots.tsv
awk -F '\t' 'NR==1 || ($1==20 && $7==6 && $10==1)' .cache/audit/bag-tests.tsv
awk -F '\t' 'NR==1 || $2==24 || ($1==3 && $2==74)' .cache/audit/bag-masks.tsv
awk -F '\t' 'NR==1 || ($1=="F" && $2==74)' .cache/audit/player-reads.tsv
awk -F '\t' 'NR==1 || ($1==3 && $2==74 && $3=="D")' .cache/audit/previews.tsv
awk -F '\t' 'NR==1 || $1=="4A6A18" || $1=="4A6A66"' .cache/audit/event-calls.tsv
awk -F '\t' 'NR==1 || ($1==9 && ($2==88 || $2==90)) || ($1==7 && $2==5)' .cache/audit/motions.tsv

# ItemShop 的目錄、外觀對和刷新點；2112991 的兩表查詢和重複碼的重建差異
awk -F '\t' 'NR==1 || $1=="ItemShop"' .cache/audit/wear-catalog.tsv
awk -F '\t' 'NR==1 || $1=="ItemShop" || $1=="SkillShop"' .cache/audit/wear-lists.tsv
awk -F '\t' 'NR==1 || $13=="ItemShop" || $13=="SkillShop"' .cache/audit/wear-calls.tsv
awk -F '\t' 'NR==1 || $2==2112991 || ($1==0 && ($2==35 || $2==2112992))' .cache/audit/wear-tests.tsv
awk -F '\t' 'NR==1 || $1=="同碼兩次" || $1=="重建含重號" || $1=="重號再來"' .cache/audit/actor-tests.tsv

# 兩個 4：每筆圖示都選 3，標記看總和 8；同值作模型 channel 的排序則查 rank
awk -F '\t' 'NR==1 || ($1=="4,4" && $9==1)' .cache/audit/channel-tests.tsv
awk -F '\t' 'NR==1 || $1==3 || $1==4' .cache/audit/channel-slots.tsv
awk -F '\t' 'NR==1 || ($1=="6D57C0" && $3==4)' .cache/audit/channel-writes.tsv
awk -F '\t' 'NR==1 || $1==0 || $1==2 || $1==4 || $1==8 || $1==32' .cache/audit/channel-ranks.tsv

# 2212383：圖示缺口、五種角色、type 3 第 1 槽向 c1 取圖；同一出場換基底時要連 base 一起查
awk -F '\t' 'NR==1 || ($10=="0" && $2~/^c/)' .cache/audit/appearance-parts.tsv
awk -F '\t' 'NR==1 || $1==2212383' .cache/audit/part-choices.tsv
awk -F '\t' 'NR==1 || (($1=="item/i2212383.bml" || $1=="item/c1.bml") && $5==2 && $7==1)' .cache/audit/item-objects.tsv
awk -F '\t' 'NR==1 || $1=="E/0/3/3" || $1=="E/3/1/3"' .cache/audit/appearance-cases.tsv
awk -F '\t' 'NR==1 || ($1=="E/0/3/3" && $2=="c1") || ($1=="M/6/5" && $2=="c8" && $3=="lskin")' .cache/audit/appearance-planes.tsv

# 同 rank 和另給 512 的取圖次序；相同顏色在權重暫存前後的差別；Room 背號 23 的兩種圖集
awk -F '\t' 'NR==1 || $1=="同序值" || $1=="只改第二值"' .cache/audit/layer-tests.tsv
awk -F '\t' 'NR==1 || ($2=="00FF0000" && $3=="800000FF")' .cache/audit/pixel-tests.tsv
awk -F '\t' 'NR==1 || $1=="813C60"' .cache/audit/uniform-calls.tsv
awk -F '\t' 'NR==1 || $5==23' .cache/audit/uniform-tests.tsv

# 組 14、臉 27；另查無同鍵、末清單全缺、同一 C 行兩個實體呼叫，以及兩組 usb 重鍵
awk -F '\t' 'NR==1 || $1==14' .cache/audit/costume-groups.tsv
awk -F '\t' 'NR==1 || ($1=="SnYell" && ($2==27 || $2==35 || $2==121))' .cache/audit/sound-faces.tsv
awk -F '\t' 'NR==1 || $5==700658' .cache/audit/sound-sites.tsv
awk -F '\t' 'NR==1 || $1=="E/0/3/3"' .cache/audit/sound-cases.tsv
awk -F '\t' 'NR==1 || ($1=="sound/sound.bml" && ($5=="usb_yell" || $5=="usb_groaning"))' .cache/audit/audio-refs.tsv
```

#### 選角與創角的查詢

各例對應[創角指南](docs/creation.md)的同一組鍵。只跑 `gameplay.py --check --export` 也能查下列各表，唯獨 `entries.tsv` 的原檔雜湊要另跑 `assets.py --check --export`。

```sh
# 選角：四格先拿到 1、4、2，從 1 按左或右；另查 6100 型／臉、縮成 2 B 的欄、占位衣物與兩處 137
awk -F '\t' 'NR==1 || ($1==4 && $2==1)' .cache/audit/select-window.tsv
awk -F '\t' 'NR==1 || ($7=="D" && ($8==32 || $8==36 || $10==2))' .cache/audit/select-reads.tsv
awk -F '\t' 'NR==1 || $2>0' .cache/audit/select-dummy.tsv
awk -F '\t' 'NR==1 || $1=="" || $1==137' .cache/audit/select-motions.tsv

# KARA 的送點、沒有 5 的模式表、工廠 30 的四個 KARA 比較；一般頁的按鈕、游標與文字
awk -F '\t' 'NR==1 || $3~/^button_buy_slot_kara/' .cache/audit/create-channel.tsv
awk -F '\t' 'NR==1 || ($1>=4 && $1<=6)' .cache/audit/create-popup.tsv
awk -F '\t' 'NR==1 || ($1==30 && ($2==4 || $3=="button_extraslot_first" || $3=="button_specialchar_level_second"))' .cache/audit/create-menu.tsv
awk -F '\t' 'NR==1 || $7=="position" || $7=="skincolor"' .cache/audit/normal-buttons.tsv
awk -F '\t' 'NR==1 || ($1==5 && $2==1 && $3==1 && $6>=6 && $8==1)' .cache/audit/normal-skins.tsv
awk -F '\t' 'NR==1 || ($1=="skincolor" && ($4==0 || $4==7 || $4==8))' .cache/audit/normal-labels.tsv

# 艾莉絲 LV 16、狀態 1、三格中向下捲動；特殊頁有鍵沒比較和有比較沒鍵的兩個方向
awk -F '\t' 'NR==1 || ($2==9 && $4==16)' .cache/audit/special-paint.tsv
awk -F '\t' 'NR==1 || $1==1' .cache/audit/special-select.tsv
awk -F '\t' 'NR==1 || ($1==3 && $2==5 && $3==0 && $6==1)' .cache/audit/special-window.tsv
awk -F '\t' 'NR==1 || ($1=="ui_createchar_specialcharacter/group1.bml" && ($2=="" || $11==""))' .cache/audit/special-controls.tsv
awk -F '\t' 'NR==1 || $1==9 || $1==46 || $1==86 || $1==131' .cache/audit/special-options.tsv

# 兩次 OK 看不同欄；同長 51 B、同首值、同結果碼與網咖同矩形的例子
awk -F '\t' 'NR==1 || $1==11' .cache/audit/create-callbacks.tsv
awk -F '\t' 'NR==1 || ($3==8043 && $7==51)' .cache/audit/create-calls.tsv
awk -F '\t' 'NR==1 || $3==3 || $3==5' .cache/audit/create-replies.tsv
awk -F '\t' 'NR==1 || $2==-2 || $2==1 || $2==11' .cache/audit/create-status.tsv
awk -F '\t' 'NR==1 || $7!=""' .cache/audit/pcbang-radio.tsv

# 沒有選名、雙候選、有名無段和有卡無基底；SAP 清單對目的物件，臉 96、99 對模型引用
awk -F '\t' 'NR==1 || $1==9 || $1==86 || $1==91 || $1==99 || $1==125' .cache/audit/showroom-faces.tsv
awk -F '\t' 'NR==1 || $5=="sap_wondergirls/group.sap" || $5=="sap_f2/c_female_1.sap" || $1=="11B6A54"' .cache/audit/showroom-files.tsv
awk -F '\t' 'NR==1 || ($1==11 && ($2==96 || $2==99))' .cache/audit/face-branches.tsv

# 髮型與髮型裝飾：第 14 欄為 0 的四個碼、兩個雜湊相同的圖示、四張恐龍式貼圖、史柏的額外供圖槽
awk -F '\t' 'NR==1 || $3==2 || $3==9' .cache/audit/slot-titles.tsv
awk -F '\t' 'NR==1 || $14=="0" || $1==100001 || ($1>=100301 && $1<=100304) || $1==2113861 || $1==50112011' .cache/audit/slot-names.tsv
awk -F '\t' 'NR==1 || tolower($4)~/^([iu](100000|199999)\.(bml|png)|m_hair_a02_mp0[1-4]\.png)$/' .cache/audit/entries.tsv
awk -F '\t' 'NR==1 || $1==2213761' .cache/audit/hair-types.tsv
awk -F '\t' 'NR==1 || ($1==2 && $3>=100301 && $3<=100304) || $3==2113861 || $3==2213761' .cache/audit/hair-tests.tsv
```

#### 頻道與大廳的查詢

以下只需 `gameplay.py --check --export`。照[頻道與大廳指南](docs/lobby.md)的例子查表：工廠號與主線 ID 是十進位，訊息 `203` 則是十六進位。要從頭重算選列與讀取量，可直接跑[跨表驗算](docs/lobby.md#重算格號與兩種讀序)。

```sh
# 兩個按鈕、七格數字、能拼出的稱號名。從 6100 的輸入 +39、6011 的 +43 接到 G+4248
awk -F '\t' 'NR==1 || $11==51 || $11==63' .cache/audit/channel-buttons.tsv
awk -F '\t' 'NR==1 || $1==108' .cache/audit/channel-digits.tsv
awk -F '\t' 'NR==1 || $4==10017 || $4==110017' .cache/audit/channel-titles.tsv
awk -F '\t' 'NR==1 || $5==4248' .cache/audit/channel-profile.tsv
awk -F '\t' 'NR==1 || $1=="61EA01"' .cache/audit/select-reads.tsv
awk -F '\t' 'NR==1 || ($1=="Lobby" && $5=="70D79D")' .cache/audit/char-copies.tsv

# 51 和 62：同一個 6007 的轉交，頁 2 的圖與切頁值，G+4248=2 的開窗請求；63 另查有號排序
awk -F '\t' 'NR==1 || $1==6007' .cache/audit/channel-paths.tsv
awk -F '\t' 'NR==1 || $4==2 || $8=="ShowTime"' .cache/audit/channel-tabs.tsv
awk -F '\t' 'NR==1 || $3==2' .cache/audit/channel-open.tsv
awk -F '\t' 'NR==1 || ($5==-2 && $6==64)' .cache/audit/channel-order.tsv

# 選鍵尾號 2 和 51 的缺鍵；有名、等級 20、G+3888=102；三個讀者的 −42、兩個 9185 首 1 及不同結果用同一文字鍵
awk -F '\t' 'NR==1 || $3==2 || $4==""' .cache/audit/channel-picks.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==1 && $4==1 && $5==20 && $8==102 && $10==1 && $9!=1)' .cache/audit/channel-15402.tsv
awk -F '\t' 'NR==1 || $5==-42 || ($1==9185 && $5==1)' .cache/audit/channel-results.tsv
awk -F '\t' 'NR==1 || $8=="T_MSG_LEAGUE_012"' .cache/audit/channel-switch.tsv

# 三支 8002 的短值 A、B；普通、練習的移除和留空例；同樣的節點能不能畫到格 4
awk -F '\t' 'NR==1 || ($1==8002 && ($5==10 || $5==11))' .cache/audit/lobby-reads.tsv
awk -F '\t' 'NR==1 || ($1==8002 && $5==1 && $8==2 && $9==1)' .cache/audit/lobby-list-modes.tsv
awk -F '\t' 'NR==1 || (($1=="rooms" || $1=="held") && $2>=3 && $2<=5)' .cache/audit/lobby-traces.tsv
awk -F '\t' 'NR==1 || ($1==368 && $8==24)' .cache/audit/lobby-placement.tsv
awk -F '\t' 'NR==1 || ($6==4 && ($1==6 || $1==13))' .cache/audit/lobby-targets.tsv
awk -F '\t' 'NR==1 || $1=="team" || $1=="practice"' .cache/audit/lobby-cells.tsv

# 同樣代入模式 10，練習的待機鍵與翻頁看不同串列；另比 2 的六個方向例、游標到頂和滾輪六步計數
awk -F '\t' 'NR==1 || $3=="6FC20D"' .cache/audit/lobby-callers.tsv
awk -F '\t' 'NR==1 || ($2==3001 && $5==10 && $6==0 && $9==0 && $10==10 && $12==1 && $13==21)' .cache/audit/lobby-queries.tsv
awk -F '\t' 'NR==1 || ($1=="713B10" && $5==2 && $6==0 && $10==2 && $13==21)' .cache/audit/lobby-queries.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==0 && $9==7)' .cache/audit/lobby-pages.tsv
awk -F '\t' 'NR==1 || $9==1' .cache/audit/lobby-wheel.tsv

# 雙擊和右鍵、兩張選單、20 空時的畫列與取鍵；隊伍狀態 1、2 的參加和觀戰分支
awk -F '\t' 'NR==1 || $1==203 || $1==204' .cache/audit/lobby-events.tsv
awk -F '\t' 'NR==1 || $5=="button_enter"' .cache/audit/lobby-menu.tsv
awk -F '\t' 'NR==1 || ($1==0 && (($2==1 && $4==4) || ($2==2 && $4<=1) || ($2==3 && $4==1)))' .cache/audit/lobby-pick.tsv
awk -F '\t' 'NR==1 || $3==1 || $3==2' .cache/audit/lobby-team.tsv
awk -F '\t' 'NR==1 || ($2==3007 && $7==1) || ($5=="712D8E" && $13==1)' .cache/audit/lobby-join-sites.tsv

# 兩個直接開始的矩形、開關、取值；已清 +756 卻沒存入 41 的分支；同一對 7100 短值
awk -F '\t' 'NR==1 || $3==37 || $3==38' .cache/audit/lobby-panel.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==5 && $5==0 && $6==0)' .cache/audit/lobby-buttons.tsv
awk -F '\t' 'NR==1 || ($1>=37 && $2==1 && $3==0 && $4==1 && $5==1 && $6==0)' .cache/audit/lobby-quick.tsv
awk -F '\t' 'NR==1 || ($1==3008 && $8==1 && $12=="")' .cache/audit/lobby-notices.tsv
awk -F '\t' 'NR==1 || ($6==1 && $7==0)' .cache/audit/lobby-7100.tsv

# 0024 要保留前導零。8002 和 7108 同為 101 B；練習首 2、次 0 的等級邊界
awk -F '\t' 'NR==1 || ($2==0 && $4~/^0024$/)' .cache/audit/lobby-numbers.tsv
awk -F '\t' 'NR==1 || $8==101' .cache/audit/lobby-lengths.tsv
awk -F '\t' 'NR==1 || ($1==2 && $3==1 && $4==1 && $6==3)' .cache/audit/lobby-details.tsv
awk -F '\t' 'NR==1 || $8==10' .cache/audit/lobby-lookup.tsv
```

#### 房內與載入的查詢

只需 `gameplay.py --check --export`。沿[房內指南](docs/room.md)的例子，先看輸入分支與名單，再看按鈕交給誰、載入進度和畫面交接。不同 `sample` 是獨立條件，不是同一局的時間序列。`room-controls.tsv` 屬於[房內計時制式](docs/match.md#房間裡的分)，不重複計入[本節的 113 份表](docs/room.md#重跑與驗收)。

```sh
# Lobby 3008 的三個進房分支、Room.v41 的初始查詢與 8014 次值零；對照選值 1 和房型的兩次改寫
awk -F '\t' 'NR==1 || $1==3008' .cache/audit/room-entry.tsv
awk -F '\t' 'NR==1 || ($2==0 && $3==0)' .cache/audit/room-bootstrap.tsv
awk -F '\t' 'NR==1 || $1==8014' .cache/audit/room-refresh.tsv
awk -F '\t' 'NR==1 || ($1==4010 && $2==3)' .cache/audit/room-settings-sizes.tsv
awk -F '\t' 'NR==1 || ($1==1 && $3!=4)' .cache/audit/room-settings-layout.tsv
awk -F '\t' 'NR==1 || ($1==5 && $3=="")' .cache/audit/room-types.tsv

# 兩種操作共用的 R+704、+710、+736；命中與缺名讀取量；換隊後 B 仍被刪；六人三對的 6030
awk -F '\t' 'NR==1 || (($3==1 || $3==2) && ($7==23 || $7==27 || $7==33))' .cache/audit/room-6017.tsv
awk -F '\t' 'NR==1 || $1==2 || $1==4' .cache/audit/room-6017-sizes.tsv
awk -F '\t' 'NR==1 || ($1>=1 && $1<=5)' .cache/audit/room-mark-example.tsv
awk -F '\t' 'NR==1 || ($1==6 && $2==3)' .cache/audit/room-6030-sizes.tsv

# 依隊內序和槽號排 A、B，寬版格 9 的角色和名字；輸入 7、20 怎麼換圖；ex 的 PF/C 與四個舊值
awk -F '\t' 'NR==1 || ($1=="four" && ($7=="A" || $7=="B"))' .cache/audit/room-slots.tsv
awk -F '\t' 'NR==1 || $1==9' .cache/audit/room-frames.tsv
awk -F '\t' 'NR==1 || ($2==28 && $4==9)' .cache/audit/room-targets.tsv
awk -F '\t' 'NR==1 || ($1==1 && ($3==7 || $3==20))' .cache/audit/room-positions.tsv
awk -F '\t' 'NR==1 || $3==20' .cache/audit/room-position-cases.tsv
awk -F '\t' 'NR==1 || $3=="button_pf_c"' .cache/audit/room-dropdown.tsv
awk -F '\t' 'NR==1 || ($2==21 && ($1==-1 || $1==0 || $1==3 || $1==5))' .cache/audit/room-position-choice.tsv

# chief=2 時只擋給權的條件，6134 的畫面；等候格被寫兩次與重新進房時只套用一筆的例子
awk -F '\t' 'NR==1 || ($1==0 && $2==2 && $3==1 && $4==0)' .cache/audit/room-right-click.tsv
awk -F '\t' 'NR==1 || ($2>=6131 && $2<=6134)' .cache/audit/room-chief.tsv
awk -F '\t' 'NR==1 || $2=="A0,A1" || $2=="A1,A0"' .cache/audit/room-wait.tsv
awk -F '\t' 'NR==1 || $1<=2' .cache/audit/room-wait-cache.tsv

# 看開始鍵兩個開關：實體按鈕、初始化、內層 831840、外層和四人例。啟用為 1 可以不顯示
awk -F '\t' 'NR==1 || $3=="button_gamestart" || $3=="button_gamepause"' .cache/audit/room-buttons.tsv
awk -F '\t' 'NR==1 || $1=="11B690C" || $1=="11B6B20" || $1=="11B6B24"' .cache/audit/room-flags.tsv
awk -F '\t' 'NR==1 || $1=="M0c1" || $1=="ready" || $1=="wait"' .cache/audit/room-gates.tsv
awk -F '\t' 'NR==1 || ($1=="829260" && $5==1784)' .cache/audit/room-button-writes.tsv
awk -F '\t' 'NR==1 || $1=="marked" || $1=="onlyAB"' .cache/audit/room-ready-members.tsv
awk -F '\t' 'NR==1 || $1~/^(all|marked|onlyAB|noSprites|waiting|hidden)$/' .cache/audit/room-ready.tsv

# 兩鍵同送 15301、開始與暫停、共用 836C74；左右同向；練習鍵和 time_score 重疊，相同提案中只有一例會送
awk -F '\t' 'NR==1 || $7==15301 || $7==6022 || $7==6046 || $10=="836C74"' .cache/audit/room-actions.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1 && $3==1 && $5==0)' .cache/audit/room-change.tsv
awk -F '\t' 'NR==1 || $1=="special" || $1=="club" || $1=="kind"' .cache/audit/room-cancel.tsv
awk -F '\t' 'NR==1 || $1=="four" || $1=="free0"' .cache/audit/room-players.tsv
awk -F '\t' 'NR==1 || $1==4 || $1==6' .cache/audit/room-8711.tsv
awk -F '\t' 'NR==1 || $6!=""' .cache/audit/room-practice-panel.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==1 && $5=="method" && $6==1)' .cache/audit/room-practice.tsv

# 7025 次值 5 和 0、嚴格大於五的邊界、恰好三的奇偶節點。開局 −10 和 −2 同文案，6047 有不同恢復操作
awk -F '\t' 'NR==1 || $2==0 || $2==5' .cache/audit/room-counter.tsv
awk -F '\t' 'NR==1 || $1~/^(edge|pass|guest|off)$/' .cache/audit/room-auto.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==1 && $4==1 && $7==3)' .cache/audit/room-resume.tsv
awk -F '\t' 'NR==1 || ($1==4 && ($2==-10 || $2==-8 || $2==-2 || $2==0))' .cache/audit/room-start-values.tsv
awk -F '\t' 'NR==1 || $1=="host" || $1=="six"' .cache/audit/room-returns.tsv

# 6076 索引 11、兩次載 5、亂數與活動模板。自己是三個圖號，別人可以倒退，存 30 可以顯示 100%
awk -F '\t' 'NR==1 || $1=="club" || $1=="six"' .cache/audit/room-6076.tsv
awk -F '\t' 'NR==1 || $1~/^(six|double|random|event)$/' .cache/audit/room-loading.tsv
awk -F '\t' 'NR==1 || $1=="6E89E9" || $1=="6E824F"' .cache/audit/room-loading-sites.tsv
awk -F '\t' 'NR==1 || $1==0 || $1==1 || $1==2 || $1==10' .cache/audit/room-progress-digits.tsv
awk -F '\t' 'NR==1 || $1==0 || $1==9 || $1==10 || $1==99 || $1==100' .cache/audit/room-progress.tsv
awk -F '\t' 'NR==1 || $2=="A" || $2=="Me"' .cache/audit/room-7304.tsv
awk -F '\t' 'NR==1 || ($2==128 && $3==1 && $4==0 && ($5==0 || $6==1))' .cache/audit/room-progress-rows.tsv

# 兩次檢查 249；三個 6031 寫者；畫面列有 Room 時移除 D 的 v54；VSLobby 直呼與 Room 同為 16 的兩批命令
awk -F '\t' 'NR==1 || $1==0' .cache/audit/room-loading-checks.tsv
awk -F '\t' 'NR==1 || ($1==128 && $4==0)' .cache/audit/room-notify.tsv
awk -F '\t' 'NR==1 || $10==4' .cache/audit/room-6031.tsv
awk -F '\t' 'NR==1 || ($2==1 && $4==0 && $5==0)' .cache/audit/room-loading-end.tsv
awk -F '\t' 'NR==1 || $1~/^Room/' .cache/audit/room-loading-remove.tsv
awk -F '\t' 'NR==1 || $1=="80.v40(0)" || $2==16' .cache/audit/room-handoff.tsv

# 32112 可能留下舊值；Logic 容量和畫面分離；選值 2 的來源、三個 v13 與 M=5 標籤 4 在兩個時點的對照
awk -F '\t' 'NR==1 || $3==1' .cache/audit/room-host.tsv
awk -F '\t' 'NR==1 || $1=="Logic"' .cache/audit/room-layer-registry.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==1)' .cache/audit/room-layers.tsv
awk -F '\t' 'NR==1 || $6==2' .cache/audit/room-start-selectors.tsv
awk -F '\t' 'NR==1 || $9=="A2AF90"' .cache/audit/room-6024.tsv
awk -F '\t' 'NR==1 || ($1==5 && $2==4)' .cache/audit/room-transition.tsv
```

#### 開場與復位的查詢

只需 `gameplay.py --check --export`。可先[重算時間和六人例](docs/opening.md#重算時間與六人復位)，再依序查[欄位與關聯鍵](docs/opening.md#查表時要帶哪些鍵)。`layout4760` 是版型 K；`mode4740` 是 F。`opening-steps` 只節錄 K=1 的部分情境，`opening-sync` 另有其他步長和版型。這些不是實際連線的時序。

```sh
# 7018：改 K 或入口；查續接鍵、三段時間、同名 XML、兩份名單的槽 6，另查 7019
awk -F '\t' 'NR==1 || ($3==1 && $4==2)' .cache/audit/opening-7018.tsv
awk -F '\t' 'NR==1 || ($1==1 && $4==0 && (($2==0 && $3==7) || ($2==1 && $3==6)))' .cache/audit/opening-next.tsv
awk -F '\t' 'NR==1 || ($1==0 && ($2==6 || $2==7)) || ($1==1 && $2==6)' .cache/audit/opening-scenes.tsv
awk -F '\t' 'NR==1 || ($1==0 && ($2==6 || $2==7)) || ($1==1 && $2==6)' .cache/audit/opening-camera.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==6 && $5==6)' .cache/audit/opening-bindings.tsv
awk -F '\t' 'NR==1 || $7=="ST_end_all_3_1_M"' .cache/audit/opening-actors.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && $3==1 && $4==0 && $5==0)' .cache/audit/opening-7019.tsv

# 卡在同一個鏡頭；命令 7 的兩種長度；Teamwork 兩對圖的格號和時間
awk -F '\t' 'NR==1 || $1=="鏡頭慢"' .cache/audit/opening-ticks.tsv
awk -F '\t' 'NR==1 || (!$1 && $4==0 && $5==1 && $6==1 && $7==0 && $8==1 && $9==1)' .cache/audit/opening-ui7.tsv
awk -F '\t' 'NR==1 || $1==2' .cache/audit/opening-team.tsv
awk -F '\t' 'NR==1 || ($1==2 && ($2==0.3 || $2==0.6 || $2==0.9 || $2==20))' .cache/audit/opening-teamtime.tsv

# R 到 P，6026 的兩個讀者，換人時 P+960 可能沿用前值；6707 先寫 888 才寫 852
awk -F '\t' 'NR==1 || $2==20 || $2==24 || $2==52 || $2==688' .cache/audit/opening-roster.tsv
awk -F '\t' 'NR==1 || $2=="80DE34" || $1=="VSLobby"' .cache/audit/opening-6026.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==2)' .cache/audit/opening-sequence.tsv
awk -F '\t' 'NR==1 || ($5==2 && ($1=="新建" || $1=="再入" || $1=="改看 L"))' .cache/audit/opening-swaps.tsv
awk -F '\t' 'NR==1 || $8=="x"' .cache/audit/opening-6707.tsv
awk -F '\t' 'NR==1 || $4==2' .cache/audit/opening-placement.tsv
awk -F '\t' 'NR==1 || ($3>=6 && $5=="!=0")' .cache/audit/opening-formation.tsv

# 6704 的通常與額外路、三個計數讀者；不同 Δ，Host 提早或較晚建 6602
awk -F '\t' 'NR==1 || $1=="A378D0"' .cache/audit/opening-6704.tsv
awk -F '\t' 'NR==1 || ($1==128 && $2==1 && $4==1 && $5==2 && $6==1)' .cache/audit/opening-announcements.tsv
awk -F '\t' 'NR==1 || ($2==6 && $3==1 && $4==0)' .cache/audit/opening-thresholds.tsv
awk -F '\t' 'NR==1 || ($2==3 && $3>=2 && !$4)' .cache/audit/opening-counter.tsv
awk -F '\t' 'NR==1 || $1==0 || $1==16 || $1==17' .cache/audit/opening-host-entry.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1 && $3==2 && ($9==0 || $10==0.125))' .cache/audit/opening-sync.tsv
awk -F '\t' 'NR==1 || ($1=="0/0.125" && ($2==8 || $2==9 || $2==45 || $2==57))' .cache/audit/opening-steps.tsv

# 暫停的呼叫、兩人的 H+248、每列 35 B 搬到 64 B 步長、餘 1 跨到第 26 秒
awk -F '\t' 'NR==1 || $1==4130 || $1==5014 || $1==5013 || $1==5015' .cache/audit/opening-timeout.tsv
awk -F '\t' 'NR==1 || ($1==2 && ($3==5015 || $11!=""))' .cache/audit/opening-rest.tsv
awk -F '\t' 'NR==1 || $1=="home"' .cache/audit/opening-4132.tsv
awk -F '\t' 'NR==1 || $1==2' .cache/audit/opening-relax-rows.tsv
awk -F '\t' 'NR==1 || $1==24.75' .cache/audit/opening-countdown.tsv

# 6602 的四欄、停片前後、拋球人選；30 秒的等號與第 605 次更新
awk -F '\t' 'NR==1 || $1=="Game"' .cache/audit/opening-6602.tsv
awk -F '\t' 'NR==1 || ($1==1 && ($2==0 || $2==-1) && $4==1 && $5==1)' .cache/audit/opening-cutover.tsv
awk -F '\t' 'NR==1 || ($1 && $2)' .cache/audit/opening-starter.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2<=30 && $4==0 && $5==1 && $6==0)' .cache/audit/opening-7065.tsv
awk -F '\t' 'NR==1 || ($1=="run" && ($2==5 || $2==604 || $2==605))' .cache/audit/opening-samples.tsv
awk -F '\t' 'NR==1 || ($2 && $3 && $4==2 && $5 && !$6)' .cache/audit/opening-rate.tsv

# 參數 11 與 20、角色 4:25、彈跳與籃板各 25、x 邊界的等號、視角 7 的空欄
awk -F '\t' 'NR==1 || ($2==1 && $3==1)' .cache/audit/opening-inputs.tsv
awk -F '\t' 'NR==1 || ($3==4 && $4==25 && $9!="")' .cache/audit/opening-entrances.tsv
awk -F '\t' 'NR==1 || ($1==25 && $2==25)' .cache/audit/opening-reach.tsv
awk -F '\t' 'NR==1 || $4==0' .cache/audit/opening-x.tsv
awk -F '\t' 'NR==1 || ($2==7 && $3==1 && $4==1 && $5==1)' .cache/audit/opening-turn.tsv

# 17:6 與 17:7 的秒數；1017 改 H+132、比較剛到和超過 1 秒，對照 TipIn、TipOut
awk -F '\t' 'NR==1 || ($1 && $3 && $4==0 && $5==-1)' .cache/audit/opening-tip.tsv
awk -F '\t' 'NR==1 || $2==6 || $2==7' .cache/audit/opening-tip-clips.tsv
awk -F '\t' 'NR==1 || ($1==6 && $2=="M" && $3==0.125)' .cache/audit/opening-tip-prediction.tsv
awk -F '\t' 'NR==1 || $1==4 || $2=="補 0" || $1==10' .cache/audit/opening-1017.tsv
awk -F '\t' 'NR==1 || ($1==1 && !$2 && !$4 && !$5 && !$6)' .cache/audit/opening-touch.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==1 && $3==0.875)' .cache/audit/opening-touch-time.tsv
awk -F '\t' 'NR==1 || $1==6' .cache/audit/opening-touch-notices.tsv
awk -F '\t' 'NR==1 || ($2==1 && !$3 && $5==0 && $6==1 && $7==1)' .cache/audit/opening-control.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2 && $3 && $4)' .cache/audit/opening-award.tsv

# 復位：首碼不是階段；平手改用 256；同樣把鍵 2 移到 +912 取負，v40 的輸入卻不同
awk -F '\t' 'NR==1 || $1==8 || $1==12' .cache/audit/opening-resets.tsv
awk -F '\t' 'NR==1 || ($1==$2 && $3 && $4 && $5==1 && $7==0)' .cache/audit/opening-reset-compare.tsv
awk -F '\t' 'NR==1 || (($1==7 || $1==9) && $2==1 && $3==2)' .cache/audit/opening-full-example.tsv
awk -F '\t' 'NR==1 || $1==5 || $1==8' .cache/audit/opening-full-end.tsv
awk -F '\t' 'NR==1 || $1=="marked" || $1=="low" || $1=="missing"' .cache/audit/opening-half-key.tsv
awk -F '\t' 'NR==1 || $1=="six" || $1=="ten"' .cache/audit/opening-half-summary.tsv
awk -F '\t' 'NR==1 || ($1==5 && $3==1 && $4==0 && $5==6)' .cache/audit/opening-spot-plan.tsv

# 六人、首碼 6：第一次定位和第二次重列，132 與 148 的來源，兩種次序下的同隊者與最後一列
awk -F '\t' 'NR==1 || $1=="six"' .cache/audit/opening-half-rows.tsv
awk -F '\t' 'NR==1 || ($1=="six" && $2==1 && $3==6)' .cache/audit/opening-spot-rows.tsv
awk -F '\t' 'NR==1 || ($1==6 && $2==6 && $3==6)' .cache/audit/opening-return-size.tsv
awk -F '\t' 'NR==1 || ($2==0 && $3==0)' .cache/audit/opening-return-angle.tsv
awk -F '\t' 'NR==1 || $1==6601' .cache/audit/opening-render-dispatch.tsv
awk -F '\t' 'NR==1 || $3==24' .cache/audit/opening-render-fields.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==2 && ($9==1 || $4==6))' .cache/audit/opening-render-people.tsv
awk -F '\t' 'NR==1 || $2=="B_STAND_HOLD_1"' .cache/audit/opening-render-hold.tsv
```

#### 傳接球的查詢

這 80 條只要重跑 `gameplay.py --check --export`。想追[六人例](docs/passing.md#六人座標與第一個過線的人)，先看 `passing-choice` 的「通過」與「只改測試」，依 `launch`、型、結果和動作碼取 `passing-sender` 的 `id`，再查 `passing-steps` 與 `passing-receiver`。**id=67 不是球員鍵 67**。`passing-window` 查 S 鍵；`passing-notices` 和 `passing-ticks` 才查播放通知。另見[各表的關聯鍵](docs/passing.md#查表時要帶哪些鍵)。

```sh
# 從 Q、E 的設定格到通常號，四個目標和四塊裁切。S 在恰 0.2 按下和更新不同
awk -F '\t' 'NR==1 || ($1=="Q" || $1=="E")' .cache/audit/passing-keys.tsv
awk -F '\t' 'NR==1 || ($3!="")' .cache/audit/passing-down.tsv
awk -F '\t' 'NR==1 || ($1>=1)' .cache/audit/passing-cursors.tsv
awk -F '\t' 'NR==1 || ($2==20)' .cache/audit/passing-marks.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==1 && $3==0.2 && $4==1)' .cache/audit/passing-window.tsv

# 六人名單、保留舊格的下一輪，K2 更新順序；已消耗卻未量距離的幾例
awk -F '\t' 'NR==1 || ($1=="六人" && $2==1)' .cache/audit/passing-lists.tsv
awk -F '\t' 'NR==1 || ($1=="雙人")' .cache/audit/passing-refresh.tsv
awk -F '\t' 'NR==1 || ($1=="1082624" && $3==1)' .cache/audit/passing-order.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3!="量距離")' .cache/audit/passing-gates.tsv
awk -F '\t' 'NR==1 || ($1=="三人" || $1=="恰30")' .cache/audit/passing-choices.tsv
awk -F '\t' 'NR==1 || ($1=="三人" && $4==0 && $5==1)' .cache/audit/passing-select.tsv

# 設定角、長度、速度；兩個等號和相鄰單精度；技能位元與額外距離測試
awk -F '\t' 'NR==1 || ($7>=24)' .cache/audit/passing-config.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==50 && ($6==12 || $6==18))' .cache/audit/passing-ranges.tsv
awk -F '\t' 'NR==1 || ($2==19 || $2==24 || $2==37 || $2==74)' .cache/audit/passing-flags.tsv
awk -F '\t' 'NR==1 || ($1==17 && ($3==0 || $3==32767))' .cache/audit/passing-tests.tsv
awk -F '\t' 'NR==1 || ($2==0 && $3==1 && $4==12 && $5==0)' .cache/audit/passing-flash.tsv

# 六人例：看第一位過線者、失敗會不會換下一人，三次 14:8 的舊旗和新旗
awk -F '\t' 'NR==1 || ($1=="通過")' .cache/audit/passing-six.tsv
awk -F '\t' 'NR==1 || ($1=="先跳過" || $1=="測試失敗" || $1=="K1含高度")' .cache/audit/passing-intercept.tsv
awk -F '\t' 'NR==1 || ($1=="53D000" && $6==50 && $7==50 && $3==2 && $4==0 && $5==4.05)' .cache/audit/passing-weight.tsv
awk -F '\t' 'NR==1 || ($1>0)' .cache/audit/passing-thresholds.tsv
awk -F '\t' 'NR==1 || ($2=="2,3,0,0")' .cache/audit/passing-choice.tsv
awk -F '\t' 'NR==1 || ($1=="通過" || $1=="只改測試" || $1=="僅代式")' .cache/audit/passing-example.tsv

# 6835 的讀者、20×7 的兩格與四個條件例。固定 raw=5000，b 和 a 分屬不同人
awk -F '\t' 'NR==1 || ($1=="Lobby" || $1=="Room")' .cache/audit/passing-6835.tsv
awk -F '\t' 'NR==1 || ($4==288 || $4==448)' .cache/audit/passing-matrix.tsv
awk -F '\t' 'NR==1 || ($1==5000)' .cache/audit/passing-effect.tsv

# 比較同距離各臂，整除和暫寫；90 個呼叫按來源小計，另看變數、清型與先查入
awk -F '\t' 'NR==1 || ($1=="4A6430")' .cache/audit/passing-distance.tsv
awk -F '\t' 'NR==1 || ($1=="4A6430" && $2==2 && $3==50 && $4==6.75 && $7==0)' .cache/audit/passing-time.tsv
awk -F '\t' 'NR==1 || ($1==15 && $3==50 && ($2==49 || $2==50) && $7==0 && $8==5000)' .cache/audit/passing-quotients.tsv
awk -F '\t' 'NR==1 || ($1=="4AC950" && $4==-2)' .cache/audit/passing-local.tsv
awk -F '\t' 'NR==1 || ($2>0)' .cache/audit/passing-launches.tsv
awk -F '\t' 'NR==1 || ($3=="4A85CA" || $3=="4AA742" || $8==1)' .cache/audit/passing-pairs.tsv
awk -F '\t' 'NR==1 || ($2=="4ACFA5" || $2=="4AA742")' .cache/audit/passing-renumber.tsv

# 角度 135 與 180，型 2 短支；M、F 原始事件、同碼多段、相減和 0.3 的例外
awk -F '\t' 'NR==1 || ($1==135 || $1==180)' .cache/audit/passing-direction.tsv
awk -F '\t' 'NR==1 || ($1=="4A6430" && $2==2 && $4==2 && ($3==0 || $3==1))' .cache/audit/passing-near.tsv
awk -F '\t' 'NR==1 || (($1==9 && $2==51) || ($1==7 && ($2==1 || $2==10)))' .cache/audit/passing-clips.tsv
awk -F '\t' 'NR==1 || (($1==51 && ($2==1 || $2==10)) || ($1==70 && $2==26))' .cache/audit/passing-deltas.tsv
awk -F '\t' 'NR==1 || ($1=="4A85CA" || ($1=="4A81BC" && $3==1))' .cache/audit/passing-timing.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==6 && $3==1 && $4==1 && $5==40 && $7==0)' .cache/audit/passing-adjust.tsv

# id=67 換成 7、83 保留 2、9 是型 7 的兩次目標呼叫；兩個計時器的等號
awk -F '\t' 'NR==1 || ($1==67 || $1==83 || $1==9)' .cache/audit/passing-sender.tsv
awk -F '\t' 'NR==1 || ($1==67 || $1==83 || $1==9)' .cache/audit/passing-steps.tsv
awk -F '\t' 'NR==1 || ($2==1)' .cache/audit/passing-mode.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==0.125 && $3==0.125)' .cache/audit/passing-delay.tsv
awk -F '\t' 'NR==1 || ($1==51)' .cache/audit/passing-lookup.tsv
awk -F '\t' 'NR==1 || ($1==67 || $1==83 || $1==9)' .cache/audit/passing-receiver.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==0.125 && $3==0.125)' .cache/audit/passing-elapsed.tsv
awk -F '\t' 'NR==1 || ($1==10 && $2==0)' .cache/audit/passing-play.tsv

# 選名不等於交播放；同名首末段，兩個清單同一輪卻不同順序，四幀段的片尾
awk -F '\t' 'NR==1 || ($1==1 || $1==2 || $2==51 || ($1==7 && $2==10))' .cache/audit/passing-actor.tsv
awk -F '\t' 'NR==1 || ($4==2 && $3=="M")' .cache/audit/passing-banks.tsv
awk -F '\t' 'NR==1 || ($4==1 && $5==0.125 && (($1==7 && $2==10) || ($1==9 && $2==51)))' .cache/audit/passing-notices.tsv
awk -F '\t' 'NR==1 || ($1==7 && $2==10 && $4==1 && $5==0.125 && $6<=2)' .cache/audit/passing-ticks.tsv
awk -F '\t' 'NR==1 || ($1==7 && $2==1 && $3=="M" && $5==0.125)' .cache/audit/passing-ticks.tsv

# 兩種消化次序與階段 9 的反例；N=8 另取向量，命令 10 有兩種長度
awk -F '\t' 'NR==1 || (($1==0 || $1==1) && $2==0 && ($3==1 || $3==7 || $3==9))' .cache/audit/passing-award.tsv
awk -F '\t' 'NR==1 || ($1==7 && $2==0 && $3==1)' .cache/audit/passing-roles.tsv
awk -F '\t' 'NR==1 || ($1=="分開" || $1=="同批" || $1=="仍是1")' .cache/audit/passing-sequence.tsv
awk -F '\t' 'NR==1 || ($1==-10 || $1==-4)' .cache/audit/passing-negative.tsv
awk -F '\t' 'NR==1 || ($1>=6)' .cache/audit/passing-loose.tsv
awk -F '\t' 'NR==1 || ($1==10)' .cache/audit/passing-ui.tsv
awk -F '\t' 'NR==1 || ($5==2)' .cache/audit/passing-cast.tsv

# 角色與畫面的兩個四秒；特別動作的兩次距離 5；24:7、24:8 的 PassOut
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && $3==3.75 && $4==1)' .cache/audit/passing-signal.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==1 && $7==1)' .cache/audit/passing-balloon.tsv
awk -F '\t' 'NR==1 || ($1==50 && $2==50 && $3==10.87 && $4==5.35)' .cache/audit/passing-special.tsv
awk -F '\t' 'NR==1 || ($1==1 && $3>=4.99 && $3<=5.01)' .cache/audit/passing-aim.tsv
awk -F '\t' 'NR==1 || ($7==2)' .cache/audit/passing-24.tsv

# 三個場上動作：先看兩種寬度、第五欄的正負與 U 的比較，再分清鍵與入列測試
awk -F '\t' 'NR==1 || ($2==7 || $2==9 || $2==24)' .cache/audit/passing-relay.tsv
awk -F '\t' 'NR==1 || ($2==0 || $2==4 || $2==5 || $2==8 || $2==-10 || $2==-1)' .cache/audit/passing-signed.tsv
awk -F '\t' 'NR==1 || ($3=="U")' .cache/audit/passing-precision.tsv
awk -F '\t' 'NR==1 || ($2==0 && ($3==0 || $3==1))' .cache/audit/passing-shift.tsv
awk -F '\t' 'NR==1 || ($1=="Game" && $2==1)' .cache/audit/passing-enqueue.tsv
awk -F '\t' 'NR==1 || ($2=="Game")' .cache/audit/passing-layers.tsv
awk -F '\t' 'NR==1 || ($1==1003 && ($2==4 || $2==5 || $2==9 || $3=="zero"))' .cache/audit/passing-queue.tsv
awk -F '\t' 'NR==1 || ($2=="49E490" && ($5==20 || $5==24 || $5==44))' .cache/audit/passing-history.tsv
awk -F '\t' 'NR==1 || ($1==9 && $2>10)' .cache/audit/passing-copies.tsv

# 片尾重看狀態與角色；接回 2 時的前鍵、兩個角度、三種時限、快速運球的同名段
awk -F '\t' 'NR==1 || ($1==7 && ($2==4 || $2==10) && $3==1 && $4==4 && $5==1)' .cache/audit/passing-finish.tsv
awk -F '\t' 'NR==1 || ($1==1 || $1==7 || $1==9)' .cache/audit/passing-support.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==6.75 && $3==6.24 && $4==1)' .cache/audit/passing-cones.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==1 && $3==1 && $5==1 && $6==1 && $7==0)' .cache/audit/passing-bonus.tsv
awk -F '\t' 'NR==1 || ($1==1 && $5==7 && $7==1)' .cache/audit/passing-expiry.tsv
awk -F '\t' 'NR==1 || ($2==0)' .cache/audit/passing-zone.tsv
awk -F '\t' 'NR==1 || ($2==1)' .cache/audit/passing-quick.tsv
awk -F '\t' 'NR==1 || ($1==25 && $2==174)' .cache/audit/passing-dribble.tsv
```

#### 移動與碰撞的查詢

這 75 條只需 `gameplay.py --check --export`。第一組重現[第 5 輪的四個觀察點](docs/movement.md)。先查 `step-walk` 的候選位置，按 `sample + tick` 到 `step-scan` 找人，再看 `step-branches` 的結果。`step-scene` 只列基準例；**`tick` 從角色起步算，`Dage` 從掛上繪圖段後才算**。其他關聯見[98 張表的查法](docs/movement.md#查表時要帶哪些鍵)。

```sh
# 先看六人例：本機另設為 7。向 2 的五步、末輪只查兩個人；對照首過、再過、清旗和兩次未過
awk -F '\t' 'NR==1 || ($1>0)' .cache/audit/step-six.tsv
awk -F '\t' 'NR==1 || ($1=="向2")' .cache/audit/step-walk.tsv
awk -F '\t' 'NR==1 || ($1=="向2" && $2==5)' .cache/audit/step-scan.tsv
awk -F '\t' 'NR==1 || ($1=="向2" && $5==29)' .cache/audit/step-branches.tsv
awk -F '\t' 'NR==1 || ($1=="向2" && ($2==1 || $2>=4))' .cache/audit/step-scene.tsv

# 給 125 ms，暫停後還取 J 嗎？比較 P+40、邏輯球與繪圖角色的呼叫次序
awk -F '\t' 'NR==1 || ($5==62 || $5==23 || $7=="B39150")' .cache/audit/step-frame.tsv
awk -F '\t' 'NR==1 || ($1==125 && ($2=="" || $2==0.5))' .cache/audit/step-clock.tsv
awk -F '\t' 'NR==1 || ($1==1 && $3==0 && $4==0 && $6==0)' .cache/audit/step-visit.tsv
awk -F '\t' 'NR==1 || ($3==2 && $4==1)' .cache/audit/step-schedule.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1 && $3==0 && $4==1 && $5==1 && $6==2 && $7==0.125)' .cache/audit/step-elapsed.tsv

# ↑、← 與空白鍵；放 ↑ 也能排按下，另有三個方向一起按。階段 4 看普通方向和斜向
awk -F '\t' 'NR==1 || ($1==3 || $1==5 || $1==43)' .cache/audit/step-keys.tsv
awk -F '\t' 'NR==1 || ($1==3 && $3=="放")' .cache/audit/step-edges.tsv
awk -F '\t' 'NR==1 || ($1==15 && $4==0)' .cache/audit/step-chords.tsv
awk -F '\t' 'NR==1 || ($1=="斜向" || ($1=="三鍵" && $2==4))' .cache/audit/step-sequence.tsv
awk -F '\t' 'NR==1 || ($1==4 && ($2==3 || $2==7 || $2==43))' .cache/audit/step-phases.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==3 && $3==0 && $4==1 && $7==0)' .cache/audit/step-gates.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1)' .cache/audit/step-space.tsv

# 視角 2 的八個方向；角度表以 layout4760=1 代表非零。將 C+1384 改為 0，查視角 2、4 的兩個不同寫點
awk -F '\t' 'NR==1 || ($2==2 && $3==1 && $4==1 && $5==1)' .cache/audit/step-heading.tsv
awk -F '\t' 'NR==1 || ($11==1 && $4==1 && $5==1)' .cache/audit/step-heading.tsv
awk -F '\t' 'NR==1 || ($1==3 && $3=="2,4")' .cache/audit/step-angle.tsv
awk -F '\t' 'NR==1 || ($1==0 || $1==4 || $1==6)' .cache/audit/step-vector.tsv

# 接球片尾先寫 2:16 與直接帶 7:10，v108 看到的組號不同；並查停步側別、待處理號及半圈的兩側
awk -F '\t' 'NR==1 || ($1==7 && $3==1)' .cache/audit/step-handoff.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==1 && $3==1 && ($4==2 || $4==7) && $6==0)' .cache/audit/step-apply.tsv
awk -F '\t' 'NR==1 || ($1==4 && $2==1 && $3==0 && $6==1)' .cache/audit/step-start.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==16 && $3==1 && $7==0)' .cache/audit/step-stop.tsv
awk -F '\t' 'NR==1 || (($1==58 || $1==73 || $1==74) && $5==1)' .cache/audit/step-pending.tsv
awk -F '\t' 'NR==1 || ($1==180)' .cache/audit/step-turn-limits.tsv

# 動畫倍率、J+52 和兩次交付。站姿在同輪被換掉、先到期或重複選同一段，結果各不同
awk -F '\t' 'NR==1 || ($1==1 && $3==50)' .cache/audit/step-rate.tsv
awk -F '\t' 'NR==1 || ($3==13 || $3==52)' .cache/audit/step-history.tsv
awk -F '\t' 'NR==1 || ($2==0 && $3==1)' .cache/audit/step-enqueue.tsv
awk -F '\t' 'NR==1 || ($1=="同輪" || $1=="先到期" || $1=="重複")' .cache/audit/step-visual.tsv
awk -F '\t' 'NR==1 || (($1==1 && ($2==10 || $2==14 || $2==19)) || ($1==2 && ($2==16 || $2==25)))' .cache/audit/step-ball-link.tsv
awk -F '\t' 'NR==1 || ($1==2 && ($2==2 || $2==16 || $2==21))' .cache/audit/step-actors.tsv
awk -F '\t' 'NR==1 || ($1==2 && ($2==16 || $2==21))' .cache/audit/step-clips.tsv

# 槽 0 先掛再推。看拍球、片尾和歸零子步、音效鍵與同段續播；和空側的場上輪數差一輪
awk -F '\t' 'NR==1 || ($1==2 && $3=="M" && $4==50 && $5==0 && $8==0.125)' .cache/audit/step-loop.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==16 && $3=="M" && $4==50 && $5==0 && $6==1 && $7==0.125 && ($13!="" || $8==7))' .cache/audit/step-cycle.tsv
awk -F '\t' 'NR==1 || ($1==3 || $1==5)' .cache/audit/step-samples.tsv
awk -F '\t' 'NR==1 || ($1==1 && $4==1.25)' .cache/audit/step-replay.tsv
awk -F '\t' 'NR==1 || ($1=="空側" && ($10!="" || $2==8))' .cache/audit/step-scene.tsv

# K=1 的 .1 採樣、1.3 上限與角差 50。另比 K=2 體力初始化的讀值、開關與自動呼停後留給下一輪的命令
awk -F '\t' 'NR==1 || ($1==4 && $2==1 && $3==1 && $4==0 && $5==0.0625 && ($6<=4 || $6==24))' .cache/audit/step-meter.tsv
awk -F '\t' 'NR==1 || ($1==4 && $2==1)' .cache/audit/step-cap.tsv
awk -F '\t' 'NR==1 || ($1==2 && $3==16 && $4==1 && $6==1)' .cache/audit/step-penalty.tsv
awk -F '\t' 'NR==1 || ($1==4 && $3==10 && $4==1)' .cache/audit/step-reserve.tsv
awk -F '\t' 'NR==1 || ($1=="體力" || $1=="恢復")' .cache/audit/step-energy-edges.tsv
awk -F '\t' 'NR==1 || ($2==2 && $3==1 && $4==1 && $5==0 && $7==0 && $8==0)' .cache/audit/step-sprint.tsv
awk -F '\t' 'NR==1 || ($2==2 && $3==0 && $4==1 && $5==1 && $6==1 && $7==2)' .cache/audit/step-command.tsv
awk -F '\t' 'NR==1 || ($1=="耗盡" && $2<=4)' .cache/audit/step-dash.tsv

# 3.201 怎麼變成 .400125？P+68 影響位移，未必影響播放。查按住 43 的前兩步和碰撞輪，再查場界
awk -F '\t' 'NR==1 || ($7==17 && $8==3)' .cache/audit/step-pipeline.tsv
awk -F '\t' 'NR==1 || ($1=="持" && $2==2 && $3==1 && $4==4 && $5==4 && $7==50 && $8==40 && $10==0)' .cache/audit/step-speed.tsv
awk -F '\t' 'NR==1 || ($1==16 && $2==2 && $3==0.125 && $4==4)' .cache/audit/step-vector-sum.tsv
awk -F '\t' 'NR==1 || ($1=="加速" && ($2<=2 || $13!=""))' .cache/audit/step-walk.tsv
awk -F '\t' 'NR==1 || ($1==1)' .cache/audit/step-rect.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2<=1 && $3>=7.5)' .cache/audit/step-bounds.tsv

# 同隊的 6 會略過嗎？F=0 與 1 取哪個鍵。距參考點 8 的邊界、組 29 的角門、高差與重合
awk -F '\t' 'NR==1 || ($1=="向6" && $2==2)' .cache/audit/step-scan.tsv
awk -F '\t' 'NR==1 || (($1==0 || $1==1) && $2==0 && $4==1 && $6==0)' .cache/audit/step-skip.tsv
awk -F '\t' 'NR==1 || ($1==1 && $3==4)' .cache/audit/step-reach.tsv
awk -F '\t' 'NR==1 || ($1==29 && $4==1 && $5==0 && ($8==60 || $8==80))' .cache/audit/step-contact.tsv
awk -F '\t' 'NR==1 || ($5==0 || $5==0.9 || $2=="0.5,0.25,0")' .cache/audit/step-spacing.tsv

# 同為 50 的四項能力。7…9 三例看每次 raw 和通過與否；同號 11 比角參數。再看清旗後兩筆 C4 的來源
awk -F '\t' 'NR==1 || ($1=="C" || $1=="O")' .cache/audit/step-duel-flags.tsv
awk -F '\t' 'NR==1 || ($1==50 && $2==50 && $3==50 && $4==50)' .cache/audit/step-odds.tsv
awk -F '\t' 'NR==1 || ($1>=7 && $1<=9)' .cache/audit/step-trials.tsv
awk -F '\t' 'NR==1 || ($1>=7 && $1<=9)' .cache/audit/step-verdict.tsv
awk -F '\t' 'NR==1 || ($5==11)' .cache/audit/step-contacts.tsv
awk -F '\t' 'NR==1 || ($1==9 || ($1==10 && $2==1 && $3==2))' .cache/audit/step-result.tsv
awk -F '\t' 'NR==1 || ($1==9 && $2==0 && $3>0)' .cache/audit/step-hit-log.tsv

# 退位和分離是替代方案，只有部分號排球。比較鍵與球狀態、兩種初速度和距離 6.25
awk -F '\t' 'NR==1 || (($1=="向2" && ($2=="特例" || $5==53)) || $1=="向6")' .cache/audit/step-branches.tsv
awk -F '\t' 'NR==1 || ($1==7 || $1==10)' .cache/audit/step-release-sites.tsv
awk -F '\t' 'NR==1 || ($1==9 || $1==10)' .cache/audit/step-drop.tsv
awk -F '\t' 'NR==1 || ($1==3 && $2==10)' .cache/audit/step-loose.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==3 && $3==8 && $4==1 && $5==0)' .cache/audit/step-flag.tsv

# 25 和 30 共用計時，換人仍受限；看角欄、兩個補零欄，組 4 預設與特例分派，再對照四條路徑的末參數
awk -F '\t' 'NR==1 || ($1=="Game" && $2<=6)' .cache/audit/step-throttle.tsv
awk -F '\t' 'NR==1 || ($2>=9)' .cache/audit/step-1021.tsv
awk -F '\t' 'NR==1 || ($1=="A179A0" && ($5==10 || $5==25 || $5==30))' .cache/audit/step-consume.tsv
awk -F '\t' 'NR==1 || ($4==10)' .cache/audit/step-arguments.tsv
awk -F '\t' 'NR==1 || ($2==11 && $4==1.2345)' .cache/audit/step-tilt.tsv
```

#### 掉球與爭搶的查詢

這 105 條只需 `gameplay.py --check --export`。先跑前八條就能重現[六人例](docs/pickup.md)。`pick-rounds` 第一欄是寫球輪；要查第 12 輪**角色讀到的球**，請看 `nextCtick=12` 那列。再從兩筆 `等到片尾` 出發，用 `pick-contest` 的 `seq` 改看處理次序，最後查[八個結果](docs/pickup.md#把八個結果排在一起)。**提案輪不是收到回覆的輪次**，`pick-settle` 的 `step` 只排觀察先後。其他欄位見[124 張表的關聯鍵](docs/pickup.md#查表時要帶哪些鍵)。

```sh
# 先看六人例。B 第 5…11 輪寫、C 第 6…12 輪讀。2 連續三輪卡位、放 W 再按 S 和遠處的 6
awk -F '\t' 'NR==1 || ($1>0)' .cache/audit/pick-six.tsv
awk -F '\t' 'NR==1 || ($1<=11)' .cache/audit/pick-rounds.tsv
awk -F '\t' 'NR==1 || ($1=="卡位" || $1=="放W按S" || $1=="另開F30" || $1=="遠處")' .cache/audit/pick-attempts.tsv

# 7 在第 12 輪到片尾。較近的人不變，只改受理次序或入口鎖。再看每一筆和排空前後
awk -F '\t' 'NR==1 || ($6>=6)' .cache/audit/pick-recovery.tsv
awk -F '\t' 'NR==1 || ($3==12)' .cache/audit/pick-attempts.tsv
awk -F '\t' 'NR==1 || ($1=="2先" || $1=="7先" || $1=="都未過")' .cache/audit/pick-contest.tsv
awk -F '\t' 'NR==1 || ($1=="7先")' .cache/audit/pick-settle.tsv
awk -F '\t' 'NR==1 || ($2>0)' .cache/audit/pick-outcome.tsv

# 物理物件、兩次 5CE950 的來源和兩張場界。恰等 12 與越界、求根選哪個和停止門
awk -F '\t' 'NR==1 || ($3==32 || $3==17 || $3==23)' .cache/audit/pick-physics.tsv
awk -F '\t' 'NR==1 || ($1=="5CE950")' .cache/audit/pick-ball-calls.tsv
awk -F '\t' 'NR==1 || ($1>=0)' .cache/audit/pick-space.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2=="X" && $3>=12)' .cache/audit/pick-fold.tsv
awk -F '\t' 'NR==1 || ($1=="本例" || $1=="兩根" || $1=="恰大根" || $1=="略小")' .cache/audit/pick-roots.tsv
awk -F '\t' 'NR==1 || ($1=="略慢" || $1=="恰門" || $1=="略快")' .cache/audit/pick-terminal.tsv

# 第一碰、第五和第六碰、停止。newContacts 和 key3 是碰點序號清單，不是次數
awk -F '\t' 'NR==1 || ($1==1 || $1==5 || $1==6 || $1>=13)' .cache/audit/pick-impacts.tsv
awk -F '\t' 'NR==1 || (($1==125 && ($2==3 || $2==4 || $2>=13)) || $1==2000)' .cache/audit/pick-ground.tsv
awk -F '\t' 'NR==1 || ($1==125 && ($2==3 || $2==4 || ($2==13 && $3==5) || ($2==14 && $3==6)))' .cache/audit/pick-nodes.tsv
awk -F '\t' 'NR==1 || ($1=="Coll_Ground" && $3==1 && $4==1)' .cache/audit/pick-thumps.tsv

# 先撲再讀組號；跑動的 F=258 和卡位的差別。新按 W 要到哪裡？放開 W 又看哪一欄？
awk -F '\t' 'NR==1 || ($1>0)' .cache/audit/pick-switch.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==1 && $3==0 && $5==0 && $6==0 && ($7==1 || $7==2 || $7==23 || $7==30))' .cache/audit/pick-gates.tsv
awk -F '\t' 'NR==1 || ($2==2 && $3==258 && $4==0 && $5==2)' .cache/audit/pick-filters.tsv
awk -F '\t' 'NR==1 || ($4==1)' .cache/audit/pick-after-hit.tsv
awk -F '\t' 'NR==1 || ($1>=14)' .cache/audit/pick-w.tsv
awk -F '\t' 'NR==1 || ($3==2 && $4==3 && $5==1)' .cache/audit/pick-box.tsv
awk -F '\t' 'NR==1 || ($2==1)' .cache/audit/pick-sector.tsv
awk -F '\t' 'NR==1 || ($4==0.125 && $1<=21)' .cache/audit/pick-box-step.tsv
awk -F '\t' 'NR==1 || (($1==29 || $2==20) && $4==0)' .cache/audit/pick-release.tsv

# 高低分界：.5 真的相等，.6 卻未必。5 個普通撿球呼叫與抽樣兩側
awk -F '\t' 'NR==1 || ($1==150 || $1==180 || $1==209 || $1==400)' .cache/audit/pick-height.tsv
awk -F '\t' 'NR==1 || ($1=="150/300" || $1=="180/300")' .cache/audit/pick-thresholds.tsv
awk -F '\t' 'NR==1 || ($1=="半徑" || $1=="角色Y")' .cache/audit/pick-thresholds.tsv
awk -F '\t' 'NR==1 || ($1=="526CE0")' .cache/audit/pick-normal.tsv
awk -F '\t' 'NR==1 || ($1=="低" && $2==1 && $3>=16383 && $3<=16384)' .cache/audit/pick-choose.tsv

# S 排 30 先見 128；另一欄被清、面對和卡位都不問 12，待播 9:186…193 另擋下
awk -F '\t' 'NR==1 || ($1=="立刻取" || $1=="同批放" || $1=="二按")' .cache/audit/pick-press.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3<=0.2)' .cache/audit/pick-taps.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==1 && $5==128 && $6==1)' .cache/audit/pick-consume.tsv
awk -F '\t' 'NR==1 || ($2>0)' .cache/audit/pick-skills.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==3 && $3==1 && $6==0)' .cache/audit/pick-divers.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==3 && $3==1 && $4==1 && $6==9)' .cache/audit/pick-divers.tsv

# 5、6、4 與遠近無關。撲球平面距離 2.4 嚴格小於，高度含等號；另查抄截欄為 50 的對照例
awk -F '\t' 'NR==1 || ($1=="範圍內" && $2==1 && $3==1)' .cache/audit/pick-dive.tsv
awk -F '\t' 'NR==1 || ($2==0 && $3==0)' .cache/audit/pick-dive.tsv
awk -F '\t' 'NR==1 || ($3==0)' .cache/audit/pick-extent.tsv
awk -F '\t' 'NR==1 || ($1==50 && ($5==0 || $3==1.8))' .cache/audit/pick-alternate.tsv

# 暫存 23:25、角度與 ORIGIN；C+1880 又開始加。換鍵、兩個 v 槽、短值 XZ 和補零 Y
awk -F '\t' 'NR==1 || ($1==0 && $2==1 && $3==1 && $4==0 && $5==1)' .cache/audit/pick-request.tsv
awk -F '\t' 'NR==1 || ($1!="")' .cache/audit/pick-aim.tsv
awk -F '\t' 'NR==1 || (($1==4 || $1==25) && $2==1 && $6==0)' .cache/audit/pick-origin.tsv
awk -F '\t' 'NR==1 || ($3==0 && $4==1 && $5==1 && $6==0 && $7==7)' .cache/audit/pick-who.tsv
awk -F '\t' 'NR==1 || ($3>=26)' .cache/audit/pick-links.tsv
awk -F '\t' 'NR==1 || ($2==1 && ($4=="第四值" || $4=="X" || $4=="Z" || $5=="zero"))' .cache/audit/pick-fields.tsv
awk -F '\t' 'NR==1 || ($1=="7 取近似" || $1=="極小")' .cache/audit/pick-position.tsv

# Host：先 1、先 0、已鎖。階段 5 另看 H+1712。1021 清鎖後 .75 仍在，恰好 1 還沒解
awk -F '\t' 'NR==1 || ($2>0)' .cache/audit/pick-host-order.tsv
awk -F '\t' 'NR==1 || ($2==2 && $3==0 && $6==1 && $7==0 && $8==1)' .cache/audit/pick-host.tsv
awk -F '\t' 'NR==1 || ($7==1013 || $7==1021 || $3=="A48EB0")' .cache/audit/pick-latch-writes.tsv
awk -F '\t' 'NR==1 || ($1=="已有" && $2<=5)' .cache/audit/pick-latch.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && $3>0.9)' .cache/audit/pick-expire.tsv

# 1013 回 0 或 1041 都能排；轉側有時用舊 1017。看 9 的第三實參和取到與否
awk -F '\t' 'NR==1 || ($1=="Game" && $2==0)' .cache/audit/pick-receive.tsv
awk -F '\t' 'NR==1 || ($2==0 && $3==1 && $4==0)' .cache/audit/pick-side.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==1013 && $3==1 && $4==0 && $5==0 && $8==1)' .cache/audit/pick-signal.tsv
awk -F '\t' 'NR==1 || ($6==3)' .cache/audit/pick-stack.tsv
awk -F '\t' 'NR==1 || ($1=="Game" && $2<=4 && $3==0 && $4==1 && $6==1 && $7==0)' .cache/audit/pick-pop.tsv

# 9 有時改 10，零旗也能轉身。給 2 後 +1347 若仍開，哪些人還會改角色欄？
awk -F '\t' 'NR==1 || (($1==9 && $2==-1) || (($1==4 || $1==5) && $2>=0 && $3==0))' .cache/audit/pick-apply.tsv
awk -F '\t' 'NR==1 || ($1==4 && $2==0)' .cache/audit/pick-turn.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==1 && ($5==1 || $5==2 || $5==7))' .cache/audit/pick-roles.tsv
awk -F '\t' 'NR==1 || (($1==4 || $1==5) && $2==1 && $3==1 && $4==2 && $5>=2)' .cache/audit/pick-award.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2>=0.125)' .cache/audit/pick-shot-time.tsv

# 聲音的 3 有兩個來源；K=1 和 2 各取哪個鍵？再看碰地、SnCatch、SnDiving、空槽與 turnover
awk -F '\t' 'NR==1 || ($3!="")' .cache/audit/pick-cues.tsv
awk -F '\t' 'NR==1 || ($1>0 && $2==0 && $3==0)' .cache/audit/pick-sounds.tsv
awk -F '\t' 'NR==1 || ($3==3 || $3==8 || $3==25 || $3==31 || $3==43 || $3==44 || $3==53)' .cache/audit/pick-handles.tsv
awk -F '\t' 'NR==1 || ($8<2)' .cache/audit/pick-turnover.tsv

# 旗沿 J+20 到 D+6896，兩種 In 和特效；V 先或 D 先。兩秒、十秒的等號
awk -F '\t' 'NR==1 || ($1<=20)' .cache/audit/pick-history.tsv
awk -F '\t' 'NR==1 || ($3==0 && $4==7)' .cache/audit/pick-links-v.tsv
awk -F '\t' 'NR==1 || ($1=="FSB_eff_02")' .cache/audit/pick-effect.tsv
awk -F '\t' 'NR==1 || ($2!="")' .cache/audit/pick-pointers.tsv
awk -F '\t' 'NR==1 || ($2==1)' .cache/audit/pick-relink.tsv
awk -F '\t' 'NR==1 || ($1==0.125 && ($2==16 || $2==17 || $2==80 || $2==81))' .cache/audit/pick-retain.tsv

# 5 和 6 播自己的段，查位置卻用 4。哪一份 SAP 真的有 CatchIn，哪一筆沒有可取的 k？
awk -F '\t' 'NR==1 || (($1>=4 && $1<=6) || $1>=9)' .cache/audit/pick-motion.tsv
awk -F '\t' 'NR==1 || ($1==4 || $1>=8)' .cache/audit/pick-clips.tsv
awk -F '\t' 'NR==1 || ($1==4)' .cache/audit/pick-atoms.tsv
awk -F '\t' 'NR==1 || (($1==4 || $1==5 || $1==6 || $1==9) && $3==1)' .cache/audit/pick-lookups.tsv
awk -F '\t' 'NR==1 || ($1!="")' .cache/audit/pick-sample.tsv
awk -F '\t' 'NR==1 || ($3==4)' .cache/audit/pick-ratio.tsv

# 號 4 的 C 通知；有無前段以及讀 J 前後。第 4 輪 C 換成 9 時 D 還能出現 BallIn
awk -F '\t' 'NR==1 || ($2==4 && $4==0 && ($5==0 || $5==3) && $6==1 && $7==2)' .cache/audit/pick-events.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2=="AnimEnd" && $4==23)' .cache/audit/pick-ends.tsv
awk -F '\t' 'NR==1 || ($1==4 && $4==0.125)' .cache/audit/pick-notices.tsv
awk -F '\t' 'NR==1 || ($1==4 && $3==1 && $4==0.125 && ($5<=3 || $5==13))' .cache/audit/pick-ticks.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==1 && $3==1 && $4==4)' .cache/audit/pick-shift.tsv

# 兩個 .2 秒；9 用當前的旗。兩次重查人，等距、升高和回退選人不是一回事
awk -F '\t' 'NR==1 || ($1==23 && $3==3 && $4==1 && $5==0 && $6==0 && $8==1 && $9==1)' .cache/audit/pick-quick.tsv
awk -F '\t' 'NR==1 || ($1!="")' .cache/audit/pick-windows.tsv
awk -F '\t' 'NR==1 || ($1==0 || $2==0)' .cache/audit/pick-double.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==4 && $3==1)' .cache/audit/pick-order.tsv
awk -F '\t' 'NR==1 || (($1=="兩人" || $1=="換人" || $1=="升高") && ($3==1 || $3==3))' .cache/audit/pick-targets.tsv
awk -F '\t' 'NR==1 || ($3==1 || $3==3)' .cache/audit/pick-fallback.tsv
awk -F '\t' 'NR==1 || ($1!="關旗")' .cache/audit/pick-find.tsv
awk -F '\t' 'NR==1 || ($1=="兩人")' .cache/audit/pick-twice.tsv

# 片尾：查空、不可操作、可傳。三個距離邊界和兩支的真正差異，查時與方向分開
awk -F '\t' 'NR==1 || ($1==9 && $2==1 && $3==1 && ($5==0 || $6==0 || $8==12))' .cache/audit/pick-finish.tsv
awk -F '\t' 'NR==1 || ($3==0 || $2==12)' .cache/audit/pick-range.tsv
awk -F '\t' 'NR==1 || ($5!="例外處理")' .cache/audit/pick-comparison.tsv
awk -F '\t' 'NR==1 || ($2>0)' .cache/audit/pick-pass-pairs.tsv
awk -F '\t' 'NR==1 || ($2==0)' .cache/audit/pick-direction.tsv
awk -F '\t' 'NR==1 || (($2==186 || $2==190 || $2==16 || $2==5 || $2==2) && $5=="M")' .cache/audit/pick-pass-clips.tsv
awk -F '\t' 'NR==1 || ($3>=0 && $3<=1 && $4==1 && $7=="M")' .cache/audit/pick-pass.tsv

# 傳者查 5、接者查 186、待播 8；.125 秒步長，各自第幾次達標？PassIn 仍要重看 N
awk -F '\t' 'NR==1 || ($1==186 || $1==190)' .cache/audit/pick-lookup.tsv
awk -F '\t' 'NR==1 || ($1==186 && $2==18 && ($3==1 || $3==0 || ($3==8 && $7==4)))' .cache/audit/pick-chain.tsv
awk -F '\t' 'NR==1 || ($1==8)' .cache/audit/pick-play.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $8==0.125 && $14==1)' .cache/audit/pick-timers.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==1)' .cache/audit/pick-again.tsv
```

#### 主動抄截的查詢

這 105 條只需 `gameplay.py --check --export`。先跑前九條對照[六人例](docs/steal.md)。從 `pick-outcome` 的「卡位」接第 9 輪，挑 `case=延取零`：提號 3、值 1，Host 回 0，`StealIn` 到了還會換鍵。最後兩條例局查詢另取「延取」值 1，改看[第 2 步的 D](docs/steal.md#2-在-222-按-d)和[第 13 步兩人次序](docs/steal.md#第-13-步只交換兩人)。`step` 不是共用時鐘；詳見[103 張表的關聯鍵](docs/steal.md#查表時要帶哪些鍵)。

```sh
# 從卡位取球起。7 在第 12、25、26 輪看見誰、哪個旗？把三條基線與十三個獨立提案分開
awk -F '\t' 'NR==1 || $1=="卡位"' .cache/audit/pick-outcome.tsv
awk -F '\t' 'NR==1 || ($3==12 || $3==25 || $3==26)' .cache/audit/steal-six.tsv
awk -F '\t' 'NR==1 || $2>=12' .cache/audit/steal-proposals.tsv
awk -F '\t' 'NR==1 || ($1=="撥掉" || $1=="假動作" || $1=="延取" || $1=="延撥")' .cache/audit/steal-rolls.tsv

# 只改 Host 高度。注意 sequence 的第六欄是回值，outcome 的第三、四欄則是提值、回值
awk -F '\t' 'NR==1 || ($1=="撥掉" || $1=="驗距" || $1~/^延/)' .cache/audit/steal-handoff.tsv
awk -F '\t' 'NR==1 || ($1=="延取零" || $1=="延撥")' .cache/audit/steal-sequence.tsv
awk -F '\t' 'NR==1 || ($2==3 || $3==3 || $1=="再抽")' .cache/audit/steal-outcome.tsv

# 延取值 1。第 2 步改參考點；另在第 13 步交換兩人先後，對照 7 的舊繪圖槽有沒有過渡
awk -F '\t' 'NR==1 || $2==2' .cache/audit/steal-break.tsv
awk -F '\t' 'NR==1 || $2==1' .cache/audit/steal-race.tsv

# 新 S 排 30；同批再放、仍在 4:10、原組 26；若先查到 27:5 也不保證交 26:7
awk -F '\t' 'NR==1 || $1=="51B390"' .cache/audit/steal-entry-sites.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1 && $5==1)' .cache/audit/steal-entry.tsv
awk -F '\t' 'NR==1 || ($3==1 && $4==0 && $5==1 && (($1==1 && $2==19) || ($6=="按" && (($1==4 && $2==10) || ($1==26 && $2==7)))))' .cache/audit/steal-keys.tsv
awk -F '\t' 'NR==1 || ($1==3 && $2==5)' .cache/audit/steal-alternate.tsv

# 第 16 次 B 後恰 2；第 5 輪的六人各在上次加秒後才讀 +1332。另看兩道門檻的相鄰值
awk -F '\t' 'NR==1 || ($1==1343 || $5=="+dt" || $3=="4806A0")' .cache/audit/steal-timer-writes.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==0.125 && $3>=15)' .cache/audit/steal-open.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==6 && $3==0 && $4==5)' .cache/audit/steal-count.tsv
awk -F '\t' 'NR==1 || ($1==1328 || $1==1332)' .cache/audit/steal-time-edge.tsv

# 首個角色 1 不是看球鍵。對照 11 的 58、73，25 的 167…169，31:6 和還在 23 的人
awk -F '\t' 'NR==1 || $2!=""' .cache/audit/steal-holder.tsv
awk -F '\t' 'NR==1 || ($1==58 || $1==73 || ($1>=167 && $1<=169))' .cache/audit/steal-mask.tsv
awk -F '\t' 'NR==1 || (($1==11 && ($2==58 || $2==73)) || ($1==31 && ($2==5 || $2==6)) || ($1==23 && $2==1))' .cache/audit/steal-targets.tsv
awk -F '\t' 'NR==1 || ($1==11 || $1==23 || $1==25 || $1==31)' .cache/audit/steal-paths.tsv

# 看清 Y 的六次距離存值。人距 1.6、節點距 .6；另比向量角 30°、方位角 90°、半徑 1.5
awk -F '\t' 'NR==1 || $4!=""' .cache/audit/steal-distance.tsv
awk -F '\t' 'NR==1 || ($2=="0,0,1.6" && $11==0)' .cache/audit/steal-geometry.tsv
awk -F '\t' 'NR==1 || ($1==30 || $1==90)' .cache/audit/steal-angle.tsv
awk -F '\t' 'NR==1 || ($1=="一般" || ($1=="假動作" && $2==14 && $3==0))' .cache/audit/steal-reach.tsv

# K=2 如何寫 6049？看一般支兩個角的第二格，對照 698C 的讀者
awk -F '\t' 'NR==1 || ($3==2 || $3==$4)' .cache/audit/steal-init.tsv
awk -F '\t' 'NR==1 || (($1==0 || $1==2) && $3==0)' .cache/audit/steal-second.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/steal-mode-sites.tsv

# 三個矩陣欄，6604 的落後條件和三筆合成資料。第 4 次沒查、第 6 次查無
awk -F '\t' 'NR==1 || ($2=="A3D560" || $1=="545430" || $1=="5454A0")' .cache/audit/steal-adjust-sites.tsv
awk -F '\t' 'NR==1 || ($1==428 || $5=="51D862" || $5=="51D86B")' .cache/audit/steal-adjust.tsv
awk -F '\t' 'NR==1 || ($4==0 && $5==0 && $6==1 && $7==0 && $8==0)' .cache/audit/steal-trailing.tsv
awk -F '\t' 'NR==1 || $1>0' .cache/audit/steal-rules.tsv
awk -F '\t' 'NR==1 || ($1>=2 && $1<=6)' .cache/audit/steal-extra.tsv

# 圈內：首輪同距保留誰？第 36 步先設 +2240 再重設。圈距 3 和稍大於 3
awk -F '\t' 'NR==1 || ($1=="547FA0" || $2=="547FA0")' .cache/audit/steal-zone-sites.tsv
awk -F '\t' 'NR==1 || $1<=3' .cache/audit/steal-nearest.tsv
awk -F '\t' 'NR==1 || ($2==3 && $4==36)' .cache/audit/steal-zone.tsv
awk -F '\t' 'NR==1 || ($1==1 && $3==1 && $4==3 && $6==1 && $7==1 && $8==1 && $9==0)' .cache/audit/steal-zone-edge.tsv

# 7 抄截 50、2 運球 50。一般 1:6 查首值、次值；假動作和背框改看哪個式
awk -F '\t' 'NR==1 || ($1=="內6049" || $1=="外6049" || $1=="假動作")' .cache/audit/steal-formulas.tsv
awk -F '\t' 'NR==1 || $1=="51E810" || $1=="51E840"' .cache/audit/steal-formula-sites.tsv
awk -F '\t' 'NR==1 || ($1==1 && $3<=30 && $5==0 && $6==50 && $7==50 && $8==0 && $9==0 && $10==0 && $11==0)' .cache/audit/steal-odds.tsv
awk -F '\t' 'NR==1 || ($4==1 && $5==50 && $6==50 && $7==0 && $8==0)' .cache/audit/steal-other-odds.tsv

# 4.5 要補低，0 必敗卻仍取 raw；同向首敗與相反次敗的實際測試次數
awk -F '\t' 'NR==1 || $2==2' .cache/audit/steal-tests.tsv
awk -F '\t' 'NR==1 || ($1==0 || $1==4.5 || ($1>7 && $1<8))' .cache/audit/steal-boundaries.tsv
awk -F '\t' 'NR==1 || ($1==4.5 && $2==0 && ($3==1605 || $3==1606))' .cache/audit/steal-samples.tsv
awk -F '\t' 'NR==1 || ($1=="一般" && ($2=="同向00" || $2=="相反00"))' .cache/audit/steal-trials.tsv

# 一般首未過仍有對象，背框不同。51B693 共用呼址與兩個實參；F39 兩次選號和近時加值
awk -F '\t' 'NR==1 || ($2=="首未過" && ($1=="一般" || $1=="背框"))' .cache/audit/steal-sites.tsv
awk -F '\t' 'NR==1 || $3=="51B693"' .cache/audit/steal-defs.tsv
awk -F '\t' 'NR==1 || ($11=="51F4C2" || $11=="51B6C8")' .cache/audit/steal-skill.tsv
awk -F '\t' 'NR==1 || $1==589' .cache/audit/steal-increments.tsv

# 1009：三層首鍵選擇，欄 3…5、X 和補零 Y 的 Q 位移。F=0 回程不預設本機直呼
awk -F '\t' 'NR==1 || $2==1009' .cache/audit/steal-links.tsv
awk -F '\t' 'NR==1 || ($2==0 && ($3==3 || $3==4 || $3==5 || $3==6 || $3==8))' .cache/audit/steal-fields.tsv
awk -F '\t' 'NR==1 || ($5==2 && $3==0)' .cache/audit/steal-origin.tsv
awk -F '\t' 'NR==1 || ($1==0 || $1==1)' .cache/audit/steal-delivery.tsv

# 3、6 在距離 2 和略大於 2 有何不同？兩個一秒欄分開；第一筆留 1 或留 3，第二筆都問 1
awk -F '\t' 'NR==1 || ($1==2 && $2==1 && $3==0 && $4==1 && $5==1 && $6>=2 && ($7==3 || $7==6))' .cache/audit/steal-host.tsv
awk -F '\t' 'NR==1 || ($1=="對方抬高" || $1=="另給位置")' .cache/audit/steal-host-gap.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==0 && $4>=7)' .cache/audit/steal-host-time.tsv
awk -F '\t' 'NR==1 || ($1=="1,1" || $1=="3,1")' .cache/audit/steal-host-order.tsv

# 第五值 3 能排，但未必會轉側。Game 和 Practice 在階段 1 查空；六處套用中的四個隊首與兩個直呼
awk -F '\t' 'NR==1 || ($3==3 && ($2==0 || $1=="GamePractice"))' .cache/audit/steal-receive.tsv
awk -F '\t' 'NR==1 || ($1==2 && $3==1 && $4==1 && $5==0 && $6==0 && $7==1013 && $8==1)' .cache/audit/steal-side.tsv
awk -F '\t' 'NR==1 || ($3==1 && $4==0 && $1!="GamePlayGround")' .cache/audit/steal-pop.tsv
awk -F '\t' 'NR==1 || $1=="51E890"' .cache/audit/steal-apply-sites.tsv
awk -F '\t' 'NR==1 || ($5==84 || $5==88)' .cache/audit/steal-stack.tsv
awk -F '\t' 'NR==1 || ($3==3 && $4==3)' .cache/audit/steal-interrupt.tsv

# 號 3 值 0、直呼號 4 和號 9 值 0。舊號 +1508 不從 +1509 抄；未中再問 F39
awk -F '\t' 'NR==1 || ($2==0 && ($1==3 || $1==4 || $1==9))' .cache/audit/steal-apply.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1)' .cache/audit/steal-pairs.tsv
awk -F '\t' 'NR==1 || $1==6' .cache/audit/steal-zero.tsv

# 計次與兩個層呼叫。只給 7 本機、+591 有加不代表有 v91，組 31 另查當前號
awk -F '\t' 'NR==1 || ($4==1 && $5==0 && $6==1 && $7==1)' .cache/audit/steal-effects.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==0 && $3==7 && $5==12)' .cache/audit/steal-release.tsv
awk -F '\t' 'NR==1 || ($2==0 || $2==128)' .cache/audit/steal-local.tsv

# StealIn 與 SnSteal、現號 3 與 5。保留或中斷；固定 2，另看階段 9 和 +1347
awk -F '\t' 'NR==1 || ($1==1 && $3==21 && ($4==3 || $4==5) && $5==0)' .cache/audit/steal-event.tsv
awk -F '\t' 'NR==1 || ($1==3 && $2==1 && $4==1)' .cache/audit/steal-award.tsv
awk -F '\t' 'NR==1 || $5==2' .cache/audit/steal-role.tsv

# 普通撥連比 4、3、4，2 沿用舊速。比值 3、6 的起點與第一個新碰地步
awk -F '\t' 'NR==1 || ($1=="套用" && $8==55)' .cache/audit/steal-launches.tsv
awk -F '\t' 'NR==1 || ($2==2 || ($3=="基準" && ($2==3 || $2==6)))' .cache/audit/steal-drop.tsv
awk -F '\t' 'NR==1 || (($1==3 || $1==6) && $2=="基準" && ($3==1 || ($8>0 && $7==1)))' .cache/audit/steal-bounces.tsv

# v78 交 1 不等於用 1 播；J+20 帶的是快照。1、2 同選名，4、5 也同名
awk -F '\t' 'NR==1 || ($4==20 || $4==52)' .cache/audit/steal-history.tsv
awk -F '\t' 'NR==1 || $3!=""' .cache/audit/steal-play.tsv
awk -F '\t' 'NR==1 || ($2==50 && $3==0 && ($4==0 || $4==1))' .cache/audit/steal-rate.tsv
awk -F '\t' 'NR==1 || ($1==21 && $2<=5)' .cache/audit/steal-motion.tsv

# 21:9 同名候選；21:5 兩份清單的事件不同，M 第 35 鍵和 21:3 的第 45 鍵
awk -F '\t' 'NR==1 || ($1==21 && $2==9)' .cache/audit/steal-clips.tsv
awk -F '\t' 'NR==1 || ($1==21 && ($2==3 || $2==5))' .cache/audit/steal-atoms.tsv
awk -F '\t' 'NR==1 || ($1==21 && ($2==3 || $2==5))' .cache/audit/steal-lists.tsv
awk -F '\t' 'NR==1 || ($1==21 && $2==5 && $8=="BALL")' .cache/audit/steal-track.tsv
awk -F '\t' 'NR==1 || ($1=="M" && ($3==3 || $3==5))' .cache/audit/steal-joints.tsv

# 第 13 步還是第 12 步到 StealIn？同輪 C 先換 5、D 先推舊段
awk -F '\t' 'NR==1 || ($1==21 && $2==3 && $3=="M" && $5==0 && $7==0.125)' .cache/audit/steal-notices.tsv
awk -F '\t' 'NR==1 || ($1==21 && $2==3 && $3=="M" && $4==50 && $5==0 && $7==0.125 && ($8==12 || $8==13 || $13==1))' .cache/audit/steal-ticks.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==1 && $4==13 && ($5==13 || $5==14))' .cache/audit/steal-shift.tsv

# 讀 J、收事件與取位置三個時點，另比號 3 值 0 和號 6 值 1
awk -F '\t' 'NR==1 || ($1=="J" && $4==0 && $5==1 && $8!="")' .cache/audit/steal-link.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==3 && $7==1)' .cache/audit/steal-visual.tsv
awk -F '\t' 'NR==1 || (($1==3 && $2==0) || ($1==6 && $2==1))' .cache/audit/steal-diverge.tsv

# 名字、鍵和檔案。未中也有 28；21:9 雖有 SnTouch，旗 0 時不交 23
awk -F '\t' 'NR==1 || ($1=="SnSteal" || $1=="SnTouch" || $1=="SnCatch")' .cache/audit/steal-sounds.tsv
awk -F '\t' 'NR==1 || ($3==28 || $3==23 || $3==8)' .cache/audit/pick-handles.tsv
awk -F '\t' 'NR==1 || ($1==21 && $2==9 && $3=="M" && $6=="SnTouch")' .cache/audit/steal-listen.tsv
awk -F '\t' 'NR==1 || (($1==1 || $1==3) && $2<=1 && $5=="")' .cache/audit/steal-cues.tsv

# 無方向仍要看 +1752。有方向再看角色和 K；片尾從 C 而非 L 取隊首
awk -F '\t' 'NR==1 || ($2<=1 && $3==0)' .cache/audit/steal-finish.tsv
awk -F '\t' 'NR==1 || ($1==21 && $2==0 && $4==2 && $5==1 && $6==1)' .cache/audit/steal-resume.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2=="AnimEnd" && $3==0 && $4==21 && $5<=1 && $6==21)' .cache/audit/steal-end.tsv

# 22:2 的 D，恰一秒、兩種近距和兩次清零；有 11:3 不一定找到 21:3
awk -F '\t' 'NR==1 || ($2==2 && $3==8 && $4==0 && $5==1 && $6==1)' .cache/audit/steal-response.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==-0.3 && ($3==0.3 || $3==1.5 || $3==1.6))' .cache/audit/steal-near.tsv
awk -F '\t' 'NR==1 || ($2==8 || $2==9)' .cache/audit/steal-reset.tsv
awk -F '\t' 'NR==1 || ($1=="原位" || $1=="移參考點" || $1=="旗零" || $1=="已改號")' .cache/audit/steal-intervene.tsv

# 22:2 的 S，查空與找到都退出。4B1720 沒有前驅；另兩個 9:50 位置可從哪個函式內走到？
awk -F '\t' 'NR==1 || ($1==0 && $2==2 && $3==1)' .cache/audit/steal-pass.tsv
awk -F '\t' 'NR==1 || ($1=="4B14C0" && ($2=="4B1716" || $2=="4B171B" || $2=="4B1720" || $2=="4B1728"))' .cache/audit/steal-edges.tsv
awk -F '\t' 'NR==1 || $6==50' .cache/audit/steal-pass-sites.tsv
awk -F '\t' 'NR==1 || $4==50' .cache/audit/steal-pass50.tsv
```

#### 被抄時的投籃查詢

這 84 條只需 `gameplay.py --check --export`。先用前九條看[同一批六人](docs/jumper.md)。`steal-race` 先給區 8；`jumper-contest` 改為三組位置重算。**原位沒有後續出手**，新側中取 `13:success:0`，另給的「接續」取 `28:success:0`。先看 `choice` 的 `pose`，再用 `case + step` 對齊 `series` 和 `screen`，最後才查 `points`。第 0 步是原第 13 步。詳見[80 張表的關聯鍵](docs/jumper.md#查表時要帶哪些鍵)。

```sh
# 「延取」回 1。先查由 7 換側後，原位能否問 20；再按位置和兩人次序看 change，只有 1 接出手
awk -F '\t' 'NR==1 || ($1==1 && ($2==1 || $3==0))' .cache/audit/jumper-side.tsv
awk -F '\t' 'NR==1 || ($2==1 && ($1=="原位" || $3==1))' .cache/audit/jumper-gate.tsv
awk -F '\t' 'NR==1 || $2==1' .cache/audit/steal-race.tsv
awk -F '\t' 'NR==1 || ($2==1 && ($1=="2,7" || $3==0))' .cache/audit/jumper-contest.tsv
awk -F '\t' 'NR==1 || ($28=="新側" || $1=="接續" || $1=="不重連" || $1=="未中" || $1=="先乘" || $1=="漏通知")' .cache/audit/jumper-choice.tsv

# 原第 13 步改稱第 0 步；比較第 5 步讀到的 node88 和第 6 步。第 12 或 18 步 V 走哪一條？
awk -F '\t' 'NR==1 || (($1=="新側中" && ($2==5 || $2==6 || $2==8 || $2==12)) || ($1=="接續" && ($2==0 || $2==5 || $2==6 || $2==9 || $2==12 || $2==14 || $2>=17)))' .cache/audit/jumper-series.tsv
awk -F '\t' 'NR==1 || (($1=="新側中" && $2>=11) || ($1=="接續" && ($2==0 || $2==5 || $2==11 || $2==18)) || (($1=="早一拍" || $1=="漏通知") && $2>=17))' .cache/audit/jumper-screen.tsv
awk -F '\t' 'NR==1 || ($1=="新側中" || $1=="接續" || $1=="漏通知" || $1=="未中" || $12!="通過" || $20==1)' .cache/audit/jumper-points.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/jumper-outcome.tsv

# 角色賦值、按下 20 與下一次輪詢。−1 加到 0，6 加到 7 再夾回 6
awk -F '\t' 'NR==1 || $2=="4D6650"' .cache/audit/jumper-role-sites.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1 && $5==1)' .cache/audit/jumper-press.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==8 && ($3==-1 || $3==0 || $3==6))' .cache/audit/jumper-attempt.tsv

# 第一次 1606 和 1639、乘 .7、偶與奇、第二次取代而非選優
awk -F '\t' 'NR==1 || ($1==5 || ($1==4.5 && $2==0 && $3==0))' .cache/audit/jumper-limits.tsv
awk -F '\t' 'NR==1 || ($1==4.9 || $1==5 || $1==80)' .cache/audit/jumper-draw.tsv
awk -F '\t' 'NR==1 || (($1==4.9 || $1==5) && $3>0 && $3<32767)' .cache/audit/jumper-cut.tsv
awk -F '\t' 'NR==1 || ($1==10000 && ($4==1 || $3==1))' .cache/audit/jumper-again.tsv

# 同一個 11:3，本機走到 49CF59，再由 49D5B1 查一次；他端跳到 49CFF6
awk -F '\t' 'NR==1 || ($4=="4E2F27" || $4=="49C333" || $4=="49D6BD")' .cache/audit/jumper-branches.tsv
awk -F '\t' 'NR==1 || ($4=="4E36EC" || $4=="49CF59" || $4=="49CF71" || $4=="49CFF1" || $4=="49D5B1" || $4=="49D7A8")' .cache/audit/jumper-calls.tsv
awk -F '\t' 'NR==1 || $1==0' .cache/audit/jumper-setup.tsv

# C 和 D 播放點、J 的三格、真實名稱與兩個第 15 鍵
awk -F '\t' 'NR==1 || $3!=""' .cache/audit/jumper-play.tsv
awk -F '\t' 'NR==1 || ($2==13 || ($2>=32 && $2<=40))' .cache/audit/jumper-history.tsv
awk -F '\t' 'NR==1 || $3==3' .cache/audit/jumper-clip.tsv
awk -F '\t' 'NR==1 || $4==15' .cache/audit/jumper-track.tsv
awk -F '\t' 'NR==1 || ($1=="接續" || $1=="改參考" || $1=="同軸")' .cache/audit/jumper-turn.tsv
awk -F '\t' 'NR==1 || ($2==0 && ($1=="接續" || $1=="同軸"))' .cache/audit/jumper-sector.tsv

# 查人兩次，區 6 抽了仍可不用，28 沒有 air，20 的唯一 air 是 fail 串 index=10
awk -F '\t' 'NR==1 || ($1=="隊友近" || $1=="等距" || $1=="重讀" || $1=="等號")' .cache/audit/jumper-near.tsv
awk -F '\t' 'NR==1 || (($3==3.75 && ($4==3 || $4=="")) || ($3==8 && $2==0))' .cache/audit/jumper-preference.tsv
awk -F '\t' 'NR==1 || (($1==28 && !($2=="success" && $3==1)) || ($1==20 && $2=="fail" && $3==1))' .cache/audit/jumper-pool.tsv
awk -F '\t' 'NR==1 || (($1==26 && $2=="success") || ($1==20 && $2=="fail"))' .cache/audit/jumper-lookup.tsv
awk -F '\t' 'NR==1 || ($1==28 || ($1==13 && $3==0) || ($1==20 && $6==1))' .cache/audit/solutions.tsv

# 1007 實數、Q+128 和未寫的 Q+112；取列時再查人。子號 2 和 3 各清什麼？
awk -F '\t' 'NR==1 || ($1==1 && $2>=4 && $2<=10)' .cache/audit/jumper-hop.tsv
awk -F '\t' 'NR==1 || $1=="M"' .cache/audit/jumper-time.tsv
awk -F '\t' 'NR==1 || (($1==0 && $2==0 && $4!=4) || ($1==1 && $2==1 && $3==1 && $4==1 && $5==1))' .cache/audit/jumper-receive.tsv
awk -F '\t' 'NR==1 || ($1==2 || $1==3)' .cache/audit/jumper-reset.tsv

# 動作推進，第 4／5 步和片尾；用 lag 補 D 的起跑差
awk -F '\t' 'NR==1 || $3==0.125' .cache/audit/jumper-notices.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $3==0.125 && ($4==1 || $10!=""))' .cache/audit/jumper-ticks.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==0.125 && $3==1)' .cache/audit/jumper-shift.tsv
awk -F '\t' 'NR==1 || $2==1' .cache/audit/jumper-dispatch.tsv
awk -F '\t' 'NR==1 || $1==1' .cache/audit/jumper-end.tsv

# 1737 擋了誰？比較前後兩段時間，.5 恰等不過
awk -F '\t' 'NR==1 || ($2==1 && $4==1 && $5==0 && $6==1)' .cache/audit/jumper-release.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==8 && $5==0)' .cache/audit/jumper-confirm.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==1 && ($3==0 || $3==4 || $4!="" || $3>=17))' .cache/audit/jumper-clock.tsv
awk -F '\t' 'NR==1 || ($1==0.5 && $3==0.125 && $2<=0.5)' .cache/audit/jumper-boundary.tsv

# 正不正、等不等、送不送分開。16 條指令路徑之外，另查 C1395 和 3 秒前鍵
awk -F '\t' 'NR==1 || ($2==10000 && $3==0 && $4==0 && $5==1 && $6==1)' .cache/audit/jumper-expiry.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==1 && ($6=="4E4E20" || $6=="4E57BC" || $6=="4E59C6"))' .cache/audit/jumper-verdict.tsv
awk -F '\t' 'NR==1 || ($2==0 && $4==1 && $5<=3 && $6==1 && $7==1)' .cache/audit/jumper-labels.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/jumper-1395.tsv

# Host 先收到 6703？讀到 6702？修正 257 與 1、H101 與 G=0
awk -F '\t' 'NR==1 || ($1==0 && $2>=0 && $5==0)' .cache/audit/jumper-wait.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/jumper-second.tsv
awk -F '\t' 'NR==1 || ($1==1 && ($2==1 || $2==2 || $2==257) && $3==1 && $8==0)' .cache/audit/jumper-modifier.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==0 && $6==1 && $7==2 && $8==1)' .cache/audit/jumper-score.tsv
awk -F '\t' 'NR==1 || ($1==0 && $4==0 && ($2=="8,7" || $2=="255,7"))' .cache/audit/jumper-copy.tsv
awk -F '\t' 'NR==1 || ($2=="10,7" && $3>=0.11)' .cache/audit/jumper-digits.tsv

# 28 success 1 在 T 沒段，過 T 卻有座標。以原係數的累加和第 15 鍵對照
awk -F '\t' 'NR==1 || ($1==28 && $2=="success")' .cache/audit/curves.tsv
awk -F '\t' 'NR==1 || ($1==28 && $2=="success" && $3==1)' .cache/audit/jumper-sample.tsv
awk -F '\t' 'NR==1 || ($2==28 && $3=="success" && $5==0 && $8==0.125)' .cache/audit/jumper-correction.tsv
awk -F '\t' 'NR==1 || ($1==28 || ($1==20 && $3==10))' .cache/audit/jumper-seams.tsv

# 舊球 2 的 .5 接到新球 3。B 單獨查時的外推、發射向量和切球 2 後第一次接地
awk -F '\t' 'NR==1 || $1==0' .cache/audit/jumper-carry.tsv
awk -F '\t' 'NR==1 || ($1==28 && $2=="success" && $3==0 && ($5==5 || $5==14 || $5==17 || $9==1))' .cache/audit/jumper-ball.tsv
awk -F '\t' 'NR==1 || ($1==20 && $4==0)' .cache/audit/jumper-launch.tsv
awk -F '\t' 'NR==1 || ($1==28 && $2=="success" && $3==0 && ($5==0.125 || $11>0))' .cache/audit/jumper-loose.tsv

# 末段速度和標籤、接縫比較、.016 的重報；只數窗，不拿它算進球數
awk -F '\t' 'NR==1 || ($1==28 && $2=="success" && $3==1)' .cache/audit/jumper-edge.tsv
awk -F '\t' 'NR==1 || ($1==28 && $2=="success" && ($4=="到接縫" || $4=="從接縫" || $4=="從T"))' .cache/audit/jumper-window.tsv
awk -F '\t' 'NR==1 || (($1==1 && $2=="fail" && $3==4 && $4==0.016) || ($1==28 && $2=="success" && $4==0.125))' .cache/audit/jumper-cross.tsv
awk -F '\t' 'NR==1 || $1>0' .cache/audit/jumper-frequency.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/jumper-sounds.tsv
awk -F '\t' 'NR==1 || (($1=="CollRim" && $2>=0 && $3>=8) || ($1=="GoalIn" && $2==0 && $3==8))' .cache/audit/jumper-sign.tsv
awk -F '\t' 'NR==1 || $1==28' .cache/audit/jumper-cues.tsv

# 同一個 Task、同一套管理器、兩個節點結果。D 第 5 步改起點時，這一步的 B 看得到嗎？
awk -F '\t' 'NR==1 || ($3=="Task" || $3=="B" || $3=="V" || $3=="C" || $4==88)' .cache/audit/jumper-pointers.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==28 && $4==0 && $5==10000 && $6==28)' .cache/audit/jumper-alias.tsv
awk -F '\t' 'NR==1 || ($3==5 && $4<=6)' .cache/audit/jumper-sharing.tsv

# D2 發通知卻取 D7；片尾隔兩步清 D7。B 進 2 的標記另看 B+1348 與 air
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && $6==7)' .cache/audit/jumper-render.tsv
awk -F '\t' 'NR==1 || ($4==6872 || $4==2117 || $3=="ShootOut")' .cache/audit/jumper-lifetime.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==0 && $3==1 && $5==0)' .cache/audit/pick-mark.tsv
awk -F '\t' 'NR==1 || ($1==1 && $9!="")' .cache/audit/jumper-links.tsv
awk -F '\t' 'NR==1 || ($2==2 && $3==1 && $4==1.625)' .cache/audit/jumper-view.tsv
awk -F '\t' 'NR==1 || $2>=0' .cache/audit/jumper-offset.tsv
awk -F '\t' 'NR==1 || ($2==0 && $3==0 && $4>=17 && $4<=18)' .cache/audit/jumper-drawing.tsv

# 只給全新載入。D 的先後仍不固定，同名取第一個矩陣
awk -F '\t' 'NR==1 || ($3=="6E9FE1" || $3=="6EA20D" || $4=="B8F710" || $1=="共用")' .cache/audit/jumper-register.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==1 && $4==0)' .cache/audit/jumper-order.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/jumper-matrix.tsv

# 改到同軸的 20 fail 10。B 帶 .5，第 8 步 V 的 +76 能不能接到第 9 步？
awk -F '\t' 'NR==1 || ($3=="480CF7" || $3=="915D6F" || $3=="915605")' .cache/audit/jumper-access.tsv
awk -F '\t' 'NR==1 || ($1==0.5 && $2==1 && $3==5 && $4==0)' .cache/audit/jumper-joint.tsv
awk -F '\t' 'NR==1 || ($1==0.5 && ($3==5 || $3==""))' .cache/audit/jumper-cache.tsv
```

#### 投失搶板查詢

這 88 條只需 `gameplay.py --check --export`。先看前三組共 14 條：[第 13 步](docs/rebound.md#第-13-步讀到的還是球-3)的 `jumper-series` 是球更新後，對到 `board-live` 的 `pointAfter`。挑 `pose=近框`，第 18 步按一次就查 `board-contest` 的「2先」和「7先」。[連按](docs/rebound.md#第二下-d-的兩個-02-秒)從同一步分岔，以舊 `case` 接 `board-chain` 的 **`prior`**，再按新 `case` 看授球和離手。前四條補投結果都另給「不換側」。詳見 [84 張表的關聯鍵](docs/rebound.md#查表時要帶哪些鍵)。

```sh
# 先對「新側失」第 12、13 步。live 用逐員前讀數，pointAfter 才接上一張表的 B1212
awk -F '\t' 'NR==1 || $1=="新側失"' .cache/audit/jumper-choice.tsv
awk -F '\t' 'NR==1 || ($1=="新側失" && $2>=12)' .cache/audit/jumper-series.tsv
awk -F '\t' 'NR==1 || $1=="新側失"' .cache/audit/jumper-outcome.tsv
awk -F '\t' 'NR==1 || ($1<=14 || ($1>=18 && $1<=22))' .cache/audit/board-live.tsv
awk -F '\t' 'NR==1 || ($2=="近框" && ($1==18 || ($3=="M" && ($1==13 || $1==14 || $1==19))))' .cache/audit/board-trial.tsv
awk -F '\t' 'NR==1 || ($2=="近框" && $1>=18 && $1<=19)' .cache/audit/board-current.tsv

# 都提 1，只換 Host 次序和等待。pair 的 write1612 只記這次回覆，round 是不連按的那條線
awk -F '\t' 'NR==1 || $2==18' .cache/audit/board-contest.tsv
awk -F '\t' 'NR==1 || ($1=="2先" || $1=="7先" || $1=="短值")' .cache/audit/board-pair.tsv
awk -F '\t' 'NR==1 || ($1=="2先" || $1=="7先" || ($1=="晚兩步" && $2>=21))' .cache/audit/board-round.tsv
awk -F '\t' 'NR==1 || ($1==18 && $2=="M" && $3==2 && $4==1)' .cache/audit/board-arrival.tsv

# 第 19 步改按第二下，六個新例從 prior 接。looks 問舊解，continuation 看第 20 步後的 18
awk -F '\t' 'NR==1 || (($1=="2先" || $1=="7先" || $1=="不換側" || $1=="晚一步" || $1=="未退") && $3==1 && $4==1)' .cache/audit/board-again.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/board-chain.tsv
awk -F '\t' 'NR==1 || ($1=="補中" || $1=="搶先改組")' .cache/audit/board-looks.tsv
awk -F '\t' 'NR==1 || (($1=="補中" || $1=="灌中" || $1=="節點零") && ($2==21 || $6==1 || $20==1))' .cache/audit/board-continuation.tsv

# 16:1 查、16:7 播。以 source#index 找鍵，首段與末段另比 16:13 和 18:16
awk -F '\t' 'NR==1 || (($1==16 && ($2<=2 || $2==7 || $2==13)) || ($1==18 && ($2==9 || $2==16)))' .cache/audit/board-motion.tsv
awk -F '\t' 'NR==1 || (($1==16 && ($2==1 || $2==7 || $2==13)) || ($1==18 && $2==16 && $3=="M"))' .cache/audit/board-clips.tsv
awk -F '\t' 'NR==1 || ($1=="sap/c_common_3.sap#324" || ($1=="sap_f/c_female_1.sap#327" && $4=="TipIn"))' .cache/audit/board-events.tsv
awk -F '\t' 'NR==1 || (($1==16 && ($2==1 || $2==7 || $2==13) && $6=="TipIn") || ($1==18 && $2==16 && $3=="M"))' .cache/audit/board-choice.tsv
awk -F '\t' 'NR==1 || ($3==0.125 && ($1=="sap/c_common_3.sap#324" || $1=="sap_f/c_female_1.sap#327" || $1=="sap_f/c_female_1.sap#331"))' .cache/audit/board-notices.tsv
awk -F '\t' 'NR==1 || ($1=="sap/c_common_3.sap#324" && $3==0.125 && ($4<=2 || $9==1))' .cache/audit/board-ticks.tsv

# 同批按兩次、次步放再按、按住不放；先擋遮罩還是先讀到 20？
awk -F '\t' 'NR==1 || ($1=="同批再按" || $1=="次步再按" || $1=="按住")' .cache/audit/board-input.tsv
awk -F '\t' 'NR==1 || ($1==0 || $1==0.075)' .cache/audit/board-double.tsv
awk -F '\t' 'NR==1 || ($2=="484EC0" || $1=="50E260")' .cache/audit/board-entry-sites.tsv
awk -F '\t' 'NR==1 || (($1=="2/2" || $1=="2/3" || $1=="火鍋") && ($5==32 || $5==33 || $5==35))' .cache/audit/board-members.tsv
awk -F '\t' 'NR==1 || ($1>=2 && $3==1 && ($5=="普通" || ($1==2 && ($5=="保護" || $5=="改火鍋"))))' .cache/audit/board-entry.tsv
awk -F '\t' 'NR==1 || ($1==3 && $3==0 && $4==1 && $6==1 && $7==1)' .cache/audit/board-poll.tsv
awk -F '\t' 'NR==1 || ($1==2 && $3==1 && $4==0.125)' .cache/audit/board-delay.tsv
awk -F '\t' 'NR==1 || ($1==7 && $2==1 && $3==0 && $8==0 && ($6==1 || $6==11))' .cache/audit/board-v71.tsv
awk -F '\t' 'NR==1 || $1==24' .cache/audit/board-passout.tsv

# 50E260 的回值、固定問 16:1 的取樣狀態、交給 50ED70 的旗是三欄
awk -F '\t' 'NR==1 || ($3=="50E505" || $3=="50E52C" || $3=="50EC83" || $3=="50EC98")' .cache/audit/board-calls.tsv
awk -F '\t' 'NR==1 || ($1==13 && $2=="fail" && $3==0)' .cache/audit/board-plan.tsv
awk -F '\t' 'NR==1 || ($1=="早一輪" || $1=="普通" || $1=="遠" || $1=="他人" || $24=="當下")' .cache/audit/board-approach.tsv
awk -F '\t' 'NR==1 || ($4==3.8 || ($2==9.5 && $4<3.8))' .cache/audit/board-tipped.tsv
awk -F '\t' 'NR==1 || $2=="50E260"' .cache/audit/board-reach-sites.tsv
awk -F '\t' 'NR==1 || ($1==50 && $2==50)' .cache/audit/board-limits.tsv
awk -F '\t' 'NR==1 || ($2==0 || $1=="低" || $1=="距離")' .cache/audit/board-bounds.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/board-box.tsv
awk -F '\t' 'NR==1 || ($1==0 || $2==-1)' .cache/audit/board-box-edges.tsv

# 正後 180 是 3，不是 2。方向 4 還能換號；改旗與清 1340 的條件不全相同
awk -F '\t' 'NR==1 || ($2=="50E260" || $2=="511A80")' .cache/audit/board-facing-sites.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/board-facing.tsv
awk -F '\t' 'NR==1 || ($2==0 || ($1==180 && $3==0))' .cache/audit/board-direction.tsv
awk -F '\t' 'NR==1 || ($4==682 || $4==683 || $4==731 || $4==732 || $4==767 || $4==781)' .cache/audit/skill-flags.tsv
awk -F '\t' 'NR==1 || (($1==1 || $1==4) && $4<=1)' .cache/audit/board-style.tsv
awk -F '\t' 'NR==1 || (($1==1 || $1==4) && $2==1 && $3==1 && $4==2 && $6==0)' .cache/audit/board-retest.tsv
awk -F '\t' 'NR==1 || ($5!=$16 && ($1=="過" || $1=="距等" || $2==3))' .cache/audit/board-replace.tsv

# 先看 1009 的一秒是否退，再看 1011 擋哪一項，舊標記、換隊與兩筆的順序
awk -F '\t' 'NR==1 || ($1==0 && $2==0.125 && $3>=7)' .cache/audit/board-lock.tsv
awk -F '\t' 'NR==1 || ($1+$2+$3+$4+$5+$6<=1 && $7==1 && $8==1)' .cache/audit/board-host.tsv
awk -F '\t' 'NR==1 || ($1==0 && $3==1 && $5==2)' .cache/audit/board-clock.tsv
awk -F '\t' 'NR==1 || ($2==1 && ($1==1 || $3=="2,7"))' .cache/audit/board-order.tsv

# 兩個第四值都交 Q+88；1016 第七欄不是給 512230。補 Y 那列 field 留空
awk -F '\t' 'NR==1 || ($4==7 && $5==2)' .cache/audit/board-who.tsv
awk -F '\t' 'NR==1 || $2=="A179A0"' .cache/audit/board-links.tsv
awk -F '\t' 'NR==1 || ($2==0 && ($3==4 || $3==7 || $3==8 || $3==""))' .cache/audit/board-field.tsv
awk -F '\t' 'NR==1 || ($2==2 && $3==1 && $4==1)' .cache/audit/board-shift.tsv
awk -F '\t' 'NR==1 || $1>=0' .cache/audit/board-vectors.tsv
awk -F '\t' 'NR==1 || ($2<=1 && $3==0 && $4==1 && $5==1 && $6==1.5)' .cache/audit/board-apply.tsv
awk -F '\t' 'NR==1 || $2<=20' .cache/audit/board-history.tsv

# 16:1 與 16:9 的軸，16:7 兩條軌；這組縮放的 Q36 固定用第 14 步
awk -F '\t' 'NR==1 || ($1==1 || $1==2 || $1==7 || $1==9 || $1==13)' .cache/audit/board-axis.tsv
awk -F '\t' 'NR==1 || ($2=="M" && ($1==7 || $1==13))' .cache/audit/board-track.tsv
awk -F '\t' 'NR==1 || ($2=="M" && ($1==1 || $1==7 || $1==9) && ($3==0 || $4==1))' .cache/audit/board-shape.tsv

# C 看現組。17 直寫 1，16 沒有；片尾和繪圖端看到的名稱也要分開
awk -F '\t' 'NR==1 || ($3==1 && $4==1 && $5==0 && ($2=="TipIn" || ($1==18 && ($2=="BallIn" || $2=="ShootOut"))))' .cache/audit/board-touch.tsv
awk -F '\t' 'NR==1 || ($1==1 && $4==1 && $5==0 && $6==0 && $7==1)' .cache/audit/board-extra.tsv
awk -F '\t' 'NR==1 || ($1!=18 && $2==1 && $3==1 && $4==7)' .cache/audit/board-award.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==7)' .cache/audit/board-end.tsv
awk -F '\t' 'NR==1 || ($3=="M" && (($1==16 && $2==7) || ($1==18 && ($2==9 || $2==16))))' .cache/audit/board-draw.tsv
awk -F '\t' 'NR==1 || ($4==1 && $5==0 && (($1==16 && $6==1) || $1==18))' .cache/audit/board-d-event.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==1 && $3==1 && $4==1 && $5==0 && $9<=3)' .cache/audit/board-lag.tsv

# C+1848 與框距同為嚴格小於。先決定是否嘗試補灌，才另比命中
awk -F '\t' 'NR==1 || ($1==16 && $2==2 && $3==1 && $4==2 && $5==0 && $6==0)' .cache/audit/board-window.tsv
awk -F '\t' 'NR==1 || ($1==180 && $3==50 && $10==0)' .cache/audit/board-upgrade.tsv
awk -F '\t' 'NR==1 || ($2==0 && $3==0 && ($4==$5 || ($1==1 && $6==32767)))' .cache/audit/board-second.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==1 && $4==0 && $5==0 && $6==1 && $7==1 && $11==0)' .cache/audit/board-form.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1 && $3==1 && $4<2)' .cache/audit/board-rotation.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==1 && $4==1 && $5<4)' .cache/audit/board-alley.tsv
awk -F '\t' 'NR==1 || (($1==9 || $1==13) && $2==50 && $8==0 && $9==0 && $11==0)' .cache/audit/board-finish.tsv

# 24 M 有時間、沒有可配的兩個鍵。28 回播算縮放，但選解時沒有用 L+356
awk -F '\t' 'NR==1 || ($2=="M" && ($1==9 || $1==13 || $1==16 || $1==24 || $1==28))' .cache/audit/board-out.tsv
awk -F '\t' 'NR==1 || ($1==24 || ($2=="M" && ($1==13 || $1==28)))' .cache/audit/board-scale.tsv
awk -F '\t' 'NR==1 || ($2=="M" && $3==1 && ($1==9 || $1==13 || $1==24 || $1==28))' .cache/audit/board-origin.tsv
awk -F '\t' 'NR==1 || (($1==0 || $1==3 || $1==20) && $6==0)' .cache/audit/board-pool.tsv

# 1016 限已查到節點。擋下與原零、先寫與未先寫，逐一比秒數和換入的解
awk -F '\t' 'NR==1 || ($1==0 && $2==0 && $4==0 && $5==1 && $6==1)' .cache/audit/board-follow.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/board-repeat.tsv
awk -F '\t' 'NR==1 || (($1==9 || $1==13) && $2=="M")' .cache/audit/board-clock88.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3=="M" && $4==0.125 && $6==10000 && $7==0)' .cache/audit/board-return.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1 && $3!="" && $3==0 && $4==0 && $5==0 && $7==1 && $8==1)' .cache/audit/board-record.tsv
awk -F '\t' 'NR==1 || $5==1' .cache/audit/board-three.tsv

# 看 7014、6702 的入口和同窗。先授一例另給 1348，兩次 awardVA 不代表兩次換人
awk -F '\t' 'NR==1 || ($2==0 && $3==1 && $5==0 && $6==10000)' .cache/audit/board-release.tsv
awk -F '\t' 'NR==1 || ($3==1 && $4==1 && $5==1)' .cache/audit/board-expiry.tsv
awk -F '\t' 'NR==1 || ($2=="M" && ($1==9 || $1==13 || $1==16) && $5==0.125)' .cache/audit/board-joined.tsv
awk -F '\t' 'NR==1 || (($1==9 || $1==13) && $2=="M" && $3==1 && $4==0.125)' .cache/audit/board-rerun.tsv
awk -F '\t' 'NR==1 || (($1=="先授" || $1=="合併" || $1=="分開") && ($3<=2 || $8==1))' .cache/audit/board-replay.tsv
```

#### 火鍋與截球查詢

這 100 條只需 `gameplay.py --check --export`。先跑第一組 5 條，看[同一球只改回覆套用步](docs/block.md#第二筆只晚一步)。用 `case + step` 對齊 `round` 和 `possession`，比對第 6 步的 `C7clip`、`C7pair` 和 `pending`；到 `chain` 才看最後的主／備。第二組看[到期和加分](docs/block.md#第-11-步同時到期)。原 `11:3`、另給 `11:1` 和末尾 `11:6` 的步號分開。詳見 [99 張表的關聯鍵](docs/block.md#查表時要帶哪些鍵)。

```sh
# 同一人按兩次。orders 的 second 是套用步，replies 的 n 是第幾筆，round 的 v14 是值
awk -F '\t' 'NR==1 || $1=="封八" || $1=="連按" || $1=="換段前" || $1=="換段後"' .cache/audit/block-orders.tsv
awk -F '\t' 'NR==1 || $1=="未回先按" || $1=="換段前" || $1=="換段後"' .cache/audit/block-replies.tsv
awk -F '\t' 'NR==1 || (($1=="換段前" || $1=="換段後") && $2>=3 && $2<=9)' .cache/audit/block-round.tsv
awk -F '\t' 'NR==1 || (($1=="換段前" || $1=="換段後") && ($2==6 || $2==8 || $2==9))' .cache/audit/block-possession.tsv
awk -F '\t' 'NR==1 || $1=="封八" || $1=="封八F" || $1=="連按" || $1=="連按F" || $1=="換段前" || $1=="換段後"' .cache/audit/block-chain.tsv

# 第一筆步 3、8。看有沒有舊 Out、兩個 v89 和球更新前排 2,2。整表另查先封再接的組數（含先到期）和 v89 次數
awk -F '\t' 'NR==1 || ($1=="2,7" && $2=="M" && $3==8 && ($4==3 || $4==8))' .cache/audit/block-race.tsv
awk -F '\t' 'NR>1 && $16 ~ /封阻,截球$/ {both++; if ($11 ~ /,/) twice++; else once++} END {print "總數", NR-1, "先封再接", both, "一次 v89", once, "兩次 v89", twice}' .cache/audit/block-race.tsv
awk -F '\t' 'NR==1 || $2==11 || $1=="隔步封" || $1=="隔步接"' .cache/audit/block-jobs.tsv
awk -F '\t' 'NR==1 || $1=="封八" || $1=="先接" || $1=="到期封" || $1=="到期接" || $1=="初敗" || $1=="另給負一"' .cache/audit/block-goal.tsv

# 上篇 11:3。第 9 步回站姿，第 12 步先後有差，第 13 步的球待辦。held 才是連續按放
awk -F '\t' 'NR==1 || ($1=="另站" ? $2<=5 : $2>=8)' .cache/audit/block-prior.tsv
awk -F '\t' 'NR==1 || ($2==1 || $2==3 || $2==8 || $2==9 || $2==13)' .cache/audit/block-held.tsv
awk -F '\t' 'NR==1 || $1<=6 || $1==21 || $1==143' .cache/audit/block-classes.tsv
awk -F '\t' 'NR==1 || ($1==11 && ($2==1 || $2==3 || $2==6)) || ($1==12 && ($2==3 || $2==21)) || ($1==18 && $2==24)' .cache/audit/block-dispatch.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/block-first.tsv
awk -F '\t' 'NR==1 || $3==0 || $3==$4-1' .cache/audit/block-empty.tsv

# 改 11:1。查 2 的 1007、離手步、片尾和鐘，另換 7 先按。original、fresh、DfromJ 不一定相同
awk -F '\t' 'NR==1 || $4=="4E368B" || $4=="4E372A" || $4=="49D5B1" || $4=="4E850C" || $6=="0x553d10"' .cache/audit/block-branches.tsv
awk -F '\t' 'NR==1 || $1=="M" || $1=="F"' .cache/audit/block-jump.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==1 && $3==0)' .cache/audit/block-press.tsv
awk -F '\t' 'NR==1 || $1=="一" || $1=="一五" || $1=="二五" || $1=="另清"' .cache/audit/block-old.tsv

# 11:2 有映射、169 無段、115 和 151 的時間平移不同。比較內積、遠角及每個時間端點兩側
awk -F '\t' 'NR==1 || $1<=2 || $1==115 || $1==117 || $1==151 || $1==169' .cache/audit/block-window.tsv
awk -F '\t' 'NR==1 || ($2==40 && $3==40 && $4==0)' .cache/audit/block-band.tsv
awk -F '\t' 'NR==1 || ($4==0 && $1!="angle") || ($4==1 && $1=="angle")' .cache/audit/block-boundary.tsv
awk -F '\t' 'NR==1 || $1=="框間" || $1=="原位" || $1=="同線側" || $1=="遠背" || $1=="遠高"' .cache/audit/block-facing.tsv

# 第三參數 0 或 1。第一抽前後乘項；偶數時鐘 23100／23101、18087／18088；身高只改號
awk -F '\t' 'NR==1 || ($2==1 && $3==1 && $4<=1)' .cache/audit/block-pool.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==4 && $5==0 && $6==0 && $7==0)' .cache/audit/block-odds.tsv
awk -F '\t' 'NR==1 || $1=="近" || $1=="遠" || $1=="身高" || $1=="恰百"' .cache/audit/block-cut.tsv
awk -F '\t' 'NR==1 || (($1=="近" || $1=="身高") && $4==0 && $5!=0 && $5!=32767)' .cache/audit/block-roll.tsv
awk -F '\t' 'NR==1 || ($1==40 && ($2==180 || $2==220) && $3>=180)' .cache/audit/block-weight.tsv
awk -F '\t' 'NR==1 || ($1==8 && $2==1 && $5==0 && $6==0)' .cache/audit/block-style.tsv

# 九筆內建，四格各自的位移。時間 90 與 91，平手保留與查無才清；連按 −1 是額外反例
awk -F '\t' 'NR==1 || $1>=1' .cache/audit/block-defaults.tsv
awk -F '\t' 'NR==1 || $2=="4E8B50" || $2=="4F80F0" || $2=="4FFD50" || $6!=2180' .cache/audit/block-bonus.tsv
awk -F '\t' 'NR==1 || (($1==0 || $1==65536) && ($2==90 || $2==91) && ($3==5 || $3==8 || $3==12))' .cache/audit/block-margin.tsv
awk -F '\t' 'NR==1 || $1>=1' .cache/audit/block-keep.tsv
awk -F '\t' 'NR==1 || $3=="4E8D6E" || ($3=="4F9296" && $5==0)' .cache/audit/block-hundred.tsv

# M 投者，防守者分 M/F。14 的負秒、148 不刷新、142 換 XZ；門外與映射都可動，查秒不同
awk -F '\t' 'NR==1 || $1==1 || ($1==15 && $2=="F")' .cache/audit/block-key.tsv
awk -F '\t' 'NR==1 || (($1==1 || $1==14 || $1==148) && $3==8)' .cache/audit/block-query.tsv
awk -F '\t' 'NR==1 || ($2=="M" && $4==8 && $7=="success" && (($5==0.25 && ($1==1 || $1==14 || $1==142)) || ($1==148 && $5==0.3)))' .cache/audit/block-predict.tsv
awk -F '\t' 'NR==1 || $1=="近" || $1=="過近" || $1=="恰三"' .cache/audit/block-correct.tsv

# 區分查時的號、查 Out 的號與發送的號。比 4FBB80、4FBEF6 的覆寫和兩向量
awk -F '\t' 'NR==1 || ($1=="M" && ($2==3 || $2==8 || $2==9 || $2==18))' .cache/audit/block-out.tsv
awk -F '\t' 'NR==1 || $1==1' .cache/audit/block-read.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $3==1 && ($2==8 || ($2==9 && $4==1) || ($2==18 && $4==1 && $6==0)))' .cache/audit/block-vector.tsv

# 同批、恰好 .2 秒、第一筆先回才歸零。另查 S13 與 S51 的順序、自己 19／6 和對手 1／6
awk -F '\t' 'NR==1 || $1=="S" || $1=="F"' .cache/audit/block-skills.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==3 && $4==0 && $5==0 && $6==1)' .cache/audit/block-down.tsv
awk -F '\t' 'NR==1 || (($2==6 || $2==19) && (($1==21 && $3==1) || ($1==25 && $3==7)) && $6=="命中")' .cache/audit/block-second.tsv
awk -F '\t' 'NR==1 || (($2==1 || $2==3 || $2==6) && ($5==1 || $5==7))' .cache/audit/block-catch.tsv
awk -F '\t' 'NR==1 || ($1==21 && ($3==0 || $3==-1)) || ($1==25 && ($2=="首次" || ($3==40 && $4==40)))' .cache/audit/block-ratio.tsv
awk -F '\t' 'NR==1 || $3==0.125 || ($1=="D" && $2==1 && $3==0.2)' .cache/audit/block-repeat.tsv

# 找不到與回零不同。H+124、+120、個人 +296；改第六欄、682C、階段或時鐘
awk -F '\t' 'NR==1 || $2==7 || ($1=="有洞" && $2==9)' .cache/audit/block-node.tsv
awk -F '\t' 'NR==1 || ($1==0 && $2==1 && $4==1 && ($5==0 || $5==1 || $5==3 || $5==4 || $5==5 || $5==8))' .cache/audit/block-host.tsv
awk -F '\t' 'NR==1 || ($1==1 && ($2==8 || $2==9) && $5==2 && $6==3)' .cache/audit/block-flags.tsv
awk -F '\t' 'NR==1 || ($3==1 && $4==1)' .cache/audit/block-hold.tsv
awk -F '\t' 'NR==1 || $1=="先封" || $1=="反序" || $1=="插零" || $1=="階段五" || $1=="不回"' .cache/audit/block-order.tsv

# 1008：讀完第七個 byte 先查人。第五值 3／8 先問換側，4 不問。看末 byte 的 FF 和補 Y
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/block-links.tsv
awk -F '\t' 'NR==1 || $1!=$2' .cache/audit/block-who.tsv
awk -F '\t' 'NR==1 || $2==5 || $2==6 || $2==7 || $2==10 || $2==13 || $2==16 || $2==""' .cache/audit/block-field.tsv
awk -F '\t' 'NR==1 || ($1==7 && ($2==3 || $2==4 || $2==8) && $3==2 && $4==0 && $5!=4)' .cache/audit/block-shift.tsv
awk -F '\t' 'NR==1 || $1==8' .cache/audit/block-quant.tsv

# 回 7，J+20 仍是 0；2／7 連抄兩次號。先 1 再 5 為何沒把命中值還原？
awk -F '\t' 'NR==1 || ($2==8 && $3==1 && $4==0 && $5==0 && $6==1)' .cache/audit/block-apply.tsv
awk -F '\t' 'NR==1 || ($1==10 && ($2==1 || $2==2 || $2==7) && $3==19 && $4==8)' .cache/audit/block-j.tsv
awk -F '\t' 'NR==1 || $1=="一敗" || $1=="二敗" || $1=="七敗" || $1=="七八"' .cache/audit/block-restore.tsv

# C、D 的 14 選不同名，4 的過渡不同。M #279 與 F #286 的 BlockIn、BlockOut 是第幾推？
awk -F '\t' 'NR==1 || $1==2 || $1==4 || $1==14 || $1==15' .cache/audit/block-motion.tsv
awk -F '\t' 'NR==1 || $1==4 || $1==8 || $1==14 || $1==15 || $1==17' .cache/audit/block-clips.tsv
awk -F '\t' 'NR==1 || (($1=="sap/c_common_3.sap#279" || $1=="sap_f/c_female_1.sap#286") && $4 ~ /^Block/)' .cache/audit/block-atoms.tsv
awk -F '\t' 'NR==1 || (($1=="sap/c_common_3.sap#279" || $1=="sap_f/c_female_1.sap#286") && $3==0.125)' .cache/audit/block-time.tsv
awk -F '\t' 'NR==1 || (($1=="sap/c_common_3.sap#279" || $1=="sap_f/c_female_1.sap#286") && $2==1 && $3==0.125 && ($4==1 || $4==4 || $4==5))' .cache/audit/block-ticks.tsv
awk -F '\t' 'NR==1 || (($1==4 || $1==8 || $1==10 || $1==13 || $1==14 || $1==17) && $3==1 && $4==0.125)' .cache/audit/block-pair.tsv

# 讀現值。尾 0、1 為何改對手兩次？看 6 的片尾，以及授球前、通知後和球更新後三個讀點
awk -F '\t' 'NR==1 || ($1==19 && (($2==8 && $4==1) || ($2==4 && $4==3) || ($2==17 && $4==8)) && $5!="")' .cache/audit/block-notices.tsv
awk -F '\t' 'NR==1 || ($3==1 && $4==1 && $5==0 && $6!="")' .cache/audit/block-record.tsv
awk -F '\t' 'NR==1 || (($1==10 && $2==2) || ($1==17 && $2==8 && $4==0))' .cache/audit/block-reaction.tsv
awk -F '\t' 'NR==1 || (($1==4 || $1==6) && ($2==0 || $2==3))' .cache/audit/block-end.tsv
awk -F '\t' 'NR==1 || (($1==8 || $1==4) && $3==3 && $4==1 && $5==0)' .cache/audit/block-award.tsv
awk -F '\t' 'NR==1 || ($2=="M" && (($1==4 && ($3==3 || $3==5)) || ($1==8 && $3==1) || ($1==17 && $3==8)))' .cache/audit/block-events.tsv
awk -F '\t' 'NR==1 || $1==35' .cache/audit/block-react.tsv

# 畫面：+6896 為零也會連嗎？和 D2 的 ShootOut 交換次序。另看 V 先取時的來源
awk -F '\t' 'NR==1 || ($2==1 && $3==0 && $5==1)' .cache/audit/block-d-event.tsv
awk -F '\t' 'NR==1 || (($2=="BlockIn" || $2=="CatchIn") && $3==1 && $4==0 && $5==0 && $6==1)' .cache/audit/block-relink.tsv
awk -F '\t' 'NR==1 || (($1==4 || $1==8) && $2=="M" && $4==1 && $5==1 && $6==0 && ($10==$9 || $10==$9+1))' .cache/audit/block-lag.tsv

# 另給三鐘非零，球排兩次不等於飛兩步。fall 的 since=1 對到封八步 6、改九步 7
awk -F '\t' 'NR==1 || $1=="到期封" || $1=="到期接" || $1=="接再排"' .cache/audit/block-queue.tsv
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/block-ball.tsv
awk -F '\t' 'NR==1 || ($1==8 && $4=="M" && $5==0 && ($6==1 || $14!=""))' .cache/audit/block-fall.tsv

# 只按一次，封完後再搶。第 13 步的現位與外推，68A8 和 682C 對不同物件；H 的訪次和授球步分開
awk -F '\t' 'NR==1 || ($1=="封八" && $2>=10 && $2<=14) || (($1=="封八關" || $1=="改九") && $2==13) || ($1=="封八F" && $2==14)' .cache/audit/block-next.tsv
awk -F '\t' 'NR==1 || (($1=="封八" || $1=="改九") && $2==13)' .cache/audit/block-other.tsv
awk -F '\t' 'NR==1 || $4=="1008" || $4=="1011" || $5=="清"' .cache/audit/block-h232.tsv
awk -F '\t' 'NR==1 || ($1=="封八" && $2==13 && $4>=8)' .cache/audit/block-claim.tsv
awk -F '\t' 'NR==1 || ($1=="封八" && $2==13 && $4>=8)' .cache/audit/block-return.tsv

# 改 11:6，和缺段的 11:21 比。是 Block 不是 ShootOut。秒數上、下界和正背後；五個比較點不一定全到
awk -F '\t' 'NR==1 || $1==6 || $1==21 || $1==22' .cache/audit/block-drive.tsv
awk -F '\t' 'NR==1 || $1==6' .cache/audit/block-drive-key.tsv
awk -F '\t' 'NR==1 || ($5==0 && (($4==2 && ($1=="低" || $1=="高" || $1=="側" || $1=="遠")) || ($4==1 && $1=="背")))' .cache/audit/block-lane.tsv
awk -F '\t' 'NR==1 || ($1==40 && $2==40 && $3<=1 && $4==0 && $6==0 && $7==0 && $8==0)' .cache/audit/block-power.tsv
awk -F '\t' 'NR==1 || $3==0' .cache/audit/block-extra.tsv
awk -F '\t' 'NR==1 || ($1=="一般" && $3==1 && $4==1 && $7==0 && $9==0 && $10==0)' .cache/audit/block-dunk.tsv

# 倍率保留的另例。正面 10 的 Y 只取 BALL。S 不按、回 8 或回 5；13 的舊 In 能先記一次
awk -F '\t' 'NR==1 || $2==180' .cache/audit/block-stretch.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==10 && $5==0 && ($3==0 || $4%3==0))' .cache/audit/block-contact.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==7 && ($4=="不按" || $5==4 || $5==7))' .cache/audit/block-s.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==7 && ($4=="不按" || $5==4 || $5==7))' .cache/audit/block-save.tsv

# 1242 直接寫 C2，兩個位置與區 3；先備、換段後才備、離手後才備。1243 另查 2 和 143
awk -F '\t' 'NR==1 || $1==0 || $3=="w"' .cache/audit/block-1242.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==3.75 && $7==0)' .cache/audit/block-reshoot.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2=="success" && $3==10 && ($4==0 || $5==4))' .cache/audit/block-divert.tsv
awk -F '\t' 'NR==1 || $1=="M"' .cache/audit/block-ready.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2=="success" && ($3=="先備" || $3=="換段後" || $3=="離手後") && $5!="")' .cache/audit/block-retry.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3==1 && ($8==2 || $8==143))' .cache/audit/block-1243.tsv
```

#### 被封後改投查詢

這 72 條只需 `gameplay.py --check --export`。先跑第一組，看[同一份 `1242` 寫在不同步](docs/retry.md#晚到哪一步才會先退)。再接第二組，`case=換段後` 的步 14 只讓 7 試，對 `round=七獨取` 的按鍵、回覆和步 16 授球。**`join` 的 `first2`、`first7` 是各自最早提 1，不是最早按鍵。** 步 17 換兩人競逐是另一次試驗，不接在七獨取後。詳見 [70 張表的關聯鍵](docs/retry.md#查表時要帶哪些鍵)。

```sh
# 實取三值、到期、球狀態與 H 末分。步 11、12 寫入的兩球，報 0 和空白分開看
awk -F '\t' 'NR==1 || $1 ~ /^(先備中|先備失|同步先備|換段後|離手前|離手後|到期後|未給|殘中|殘中退)$/' .cache/audit/retry-join.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(先備中|換段後|離手前|離手後|到期後|殘中退)$/' .cache/audit/retry-cases.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^離手(前|後)$/ && ($2==7 || ($2>=10 && $2<=13)))' .cache/audit/retry-clock.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^離手(前|後)$/ && ($2<=13 || ($2>=19 && $2<=21)))' .cache/audit/retry-ball.tsv

# 換段後：眼前球和預測點。步 14 能提，步 15 播，步 16 的四個讀點才辨認授球。對照 H 少一個條件
awk -F '\t' 'NR==1 || ($1=="換段後" && $2>=13 && $2<=18 && $4=="M")' .cache/audit/retry-trial.tsv
awk -F '\t' 'NR==1 || $2=="換段後"' .cache/audit/retry-contest.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(七獨取|七未清|七八訪|跨訪|夾清|夾報|未報到)$/' .cache/audit/retry-claim.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(七獨取|七先|八訪|先太高)$/' .cache/audit/retry-return.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(七獨取|七未清|七八訪|同尾二|同尾七|二先|七先|八訪)$/' .cache/audit/retry-award.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(七獨取|二先|八訪)$/' .cache/audit/retry-stages.tsv
awk -F '\t' 'NR==1 || ($1=="七獨取" && ($5==0 || ($6==1 && $7==0)))' .cache/audit/retry-delay.tsv
awk -F '\t' 'NR>1 {if ($21=="") none++; else if ($21==2) two++; else if ($21==7) seven++} END {print "競逐",NR-1,"2 號保留",two,"7 號保留",seven,"全零",none}' .cache/audit/retry-contest.tsv

# 7 的第幾推改了對手？2 的 J 抄了哪三格？C、D 同名、同鍵，過渡不同
awk -F '\t' 'NR==1 || $4==7' .cache/audit/retry-in.tsv
awk -F '\t' 'NR==1 || $1==84' .cache/audit/retry-j.tsv
awk -F '\t' 'NR==1 || $3==143' .cache/audit/retry-play.tsv
awk -F '\t' 'NR==1 || $5==36' .cache/audit/retry-clips.tsv
awk -F '\t' 'NR==1 || $8==15 || $8==18' .cache/audit/retry-events.tsv
awk -F '\t' 'NR==1 || ($1=="M" && ($4==0.125 || $3==1))' .cache/audit/retry-time.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $3==1 && $4==0.125 && ($5==1 || $5==4 || $11!=""))' .cache/audit/retry-ticks.tsv

# 看 4C8F20 偶末、奇首與 .7。查近人重讀恰 2.8、區碼 6；區 3 失敗偏好 1 時換抽點。短值只改位置
awk -F '\t' 'NR==1 || ($3==0 && $11>0 && $11<32767)' .cache/audit/retry-odds.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $4==3)' .cache/audit/retry-near.tsv
awk -F '\t' 'NR==1 || $2==0 || ($2==1 && $3==0)' .cache/audit/retry-pool.tsv
awk -F '\t' 'NR==1 || ($1=="M" && ($2==0 || $5==0))' .cache/audit/retry-offer.tsv

# 7 的 7034、2 的 1243 與額外 6612，離手的 7014 和 6703；看清標、掛鐘與本機重查。兩人的片尾
awk -F '\t' 'NR==1 || ($4==2 && $5==0 && $6==1 && $7==0 && $8==0 && $9==1)' .cache/audit/retry-local.tsv
awk -F '\t' 'NR==1 || ($2==1 && $4==1 && ($3==1 || $5==1))' .cache/audit/retry-armed.tsv
awk -F '\t' 'NR==1 || $4 ~ /^(4E6A74|4E6A8C|4E6B5B|4E6CBA|4E6D90)$/' .cache/audit/retry-out.tsv
awk -F '\t' 'NR==1 || $4==0 || $3==1' .cache/audit/retry-tail.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(A37CD0|A48700|A37780|A37650)$/' .cache/audit/retry-links.tsv

# 7 先跑一次，和改用 13，哪幾個步號相同？10 條解與舊零。上篇 block-ready 的 late2024 在到期查標時
awk -F '\t' 'NR==1 || $4==0.125' .cache/audit/retry-schedule.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==10 && $3==2 && $4==0.125)' .cache/audit/retry-length.tsv
awk -F '\t' 'NR==1 || $1=="M"' .cache/audit/retry-arrival.tsv

# 新建清什麼？普通出手清什麼？三層分派、兩種相同的末標。前七欄選時段，整表用第 10 欄還原試次
awk -F '\t' 'NR==1 || $1=="579A00" || $1=="4E2E80" || $4==2024 || $4==2048' .cache/audit/retry-memory.tsv
awk -F '\t' 'NR==1 || $2==1 || ($2==2 && $3==1)' .cache/audit/retry-access.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(先備中|換段後|離手後|到期後|未給|殘中)$/' .cache/audit/retry-carry.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==10 && $3==2 && ($5==0 || $7=="先退"))' .cache/audit/retry-span.tsv
awk -F '\t' 'NR>1 {n+=$10; if ($17=="相等") eq+=$10; if ($17=="不等") ne+=$10; if ($17=="2024") stop+=$10} END {print "列",NR-1,"試次",n,"相等",eq,"不等",ne,"先退",stop}' .cache/audit/retry-span.tsv

# 限值兩側的相鄰 float。比較的是 B1360 與 B1376。沿到期實走指令查提前退、報告、排球、另查根
awk -F '\t' 'NR==1 || $3==0' .cache/audit/retry-equality.tsv
awk -F '\t' 'NR==1 || ($1==0 && $4==1) || ($1==1 && $4==1 && $5==1 && $6==1)' .cache/audit/retry-due.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(先備中|換段後|離手後|中序3)$/ && $5 ~ /^(4E4324|4E4392|4E43C2|4E43E5|4E4E20|4E57BC|4E59C6|4E626A)$/)' .cache/audit/retry-exit.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(先備中|先備失|換段後|離手後|殘中退|中序3)$/' .cache/audit/retry-after.tsv

# 1008 回 7、1243、6612、6703 與 6702。另換 1243 到末尾。固定 H 已收 1008，隨後只給單端呼叫；G=1 另試
awk -F '\t' 'NR==1 || $1 ~ /^(先備中|先備失|離手後)$/' .cache/audit/retry-h.tsv
awk -F '\t' 'NR==1 || ($1=="先備中" && $3==1 && $4>0)' .cache/audit/retry-order.tsv
awk -F '\t' 'NR==1 || $3==0 || $3==1' .cache/audit/retry-pending.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(先備中|換段後|離手後)$/' .cache/audit/retry-projection.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(換段後|離手後)$/ && $2==1)' .cache/audit/retry-zero.tsv

# 同樣的 8:7，H 到底讀過嗎？H104 改 10001、先前 1007 的碼與當前碼。畫面受擋和舊字仍在的差別
awk -F '\t' 'NR==1 || $1 ~ /^(先備中|先備失|換段後|離手後|殘中|殘中退)$/' .cache/audit/retry-score.tsv
awk -F '\t' 'NR==1 || ($1=="先備中" && $4==0 && $7==1 && ($2==10000 || ($5==0 && $6==3)))' .cache/audit/retry-check.tsv
awk -F '\t' 'NR==1 || ($1=="先備中" && $3==2 && $8==0)' .cache/audit/retry-bonus.tsv
awk -F '\t' 'NR==1 || ($1=="先備中" && ($5==0.125 || ($2==1 && $3==0 && $4==0)))' .cache/audit/retry-display.tsv

# 7 的 +6896；D2 重連前故意連 7，外退和內退分開看。D 何時離手，何時推到站姿？
awk -F '\t' 'NR==1 || $3==1' .cache/audit/retry-guard.tsv
awk -F '\t' 'NR==1 || ($3==3 && $4==7 && $7==1 && ($5==0 || $6==0))' .cache/audit/retry-relink.tsv
awk -F '\t' 'NR==1 || $1=="先備中" || ($1 ~ /^(換段後|七先失|十三失|十三七先)$/ && $2==1 && $3==0 && $4==0)' .cache/audit/retry-look.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(先備失|換段後|女失|短失)$/' .cache/audit/retry-alias.tsv

# 起飛前的位置與實際 fin；同一條解的 +88 到步 13 才能讀，帶 .5 就不取。首次接地、當步有排或先退
awk -F '\t' 'NR==1 || $1 ~ /^(先備中|先備失|換段後|離手後|殘中退|失序1)$/' .cache/audit/retry-start.tsv
awk -F '\t' 'NR==1 || ($1=="先備失" && $4==0 && $6>=12 && $6<=14)' .cache/audit/retry-anchor.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(先備失|換段後|失序[1-4])$/' .cache/audit/retry-ground.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^離手(前|後)$/ && ($2<=13 || ($2>=19 && $2<=21)))' .cache/audit/retry-fork.tsv

# 先問段界再取位置。GoalIn 同名；兩個 CollBoard；DunkNoGoal 無這次聲音鍵。另看 Lua 與兩個兩秒
awk -F '\t' 'NR==1 || ($1 ~ /^(先備中|殘中退)$/ && $2>=16 && $2<=18) || ($1 ~ /^離手(前|後)$/ && $2==12)' .cache/audit/retry-sight.tsv
awk -F '\t' 'NR==1 || $1=="先備中"' .cache/audit/retry-window.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(先備中|先備失|離手前|離手後|殘中退|殘失退|中序3)$/' .cache/audit/retry-cue.tsv
awk -F '\t' 'NR==1 || $1==3 || ($2==1 && $3==0 && $4==1)' .cache/audit/retry-nogoal.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^離手(前|後)$/ && $4<=13)' .cache/audit/retry-flags.tsv

# 球先讀上步末。7 步 16 見到 2 的哪個組號？遮罩 2、4、+1678，另比步 12 按住和放開
awk -F '\t' 'NR==1 || ($1 ~ /^(先備失|七先失)$/ && $2>=16 && $2<=18) || ($1=="換段後" && $2<=13)' .cache/audit/retry-gate.tsv
awk -F '\t' 'NR==1 || ($1=="先備失" && $2==17 && $4==1 && $7==1 && $5!=6)' .cache/audit/retry-filter.tsv
awk -F '\t' 'NR==1 || ($1=="先備失" && $2==2 && $3==12)' .cache/audit/retry-held.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(先備失|換段後)$/ && $3==12)' .cache/audit/retry-poll.tsv

# 眼前球改外推、兩側恰 45 度、2 若已站好。只改 R、清單、選點和重判旗，不倒推前一步
awk -F '\t' 'NR==1 || ($1=="換段後" && $3==7 && $4=="M" && $2<=18)' .cache/audit/retry-current.tsv
awk -F '\t' 'NR==1 || ($4=="M" && (($1=="換段後" && $2==14) || ($1=="先備失" && $2==18) || ($1=="失序3" && $2==20)))' .cache/audit/retry-poses.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(先備失|換段後|離手後|失序[1-4]|十三七先)$/ && $3=="M" && $4=="近框")' .cache/audit/retry-first.tsv
awk -F '\t' 'NR==1 || $4=="M"' .cache/audit/retry-repeat.tsv
awk -F '\t' 'NR==1 || $1=="換段後"' .cache/audit/retry-height.tsv
awk -F '\t' 'NR==1 || ($1=="換段後" && $2==14 && $3==7)' .cache/audit/retry-override.tsv
```

#### 跨版與計次查詢

下列 40 條查詢只需先用 `--check --export` 跑 `packets.py` 和 `gameplay.py`。[主文](docs/legacy.md)可[獨立重算六段](docs/legacy.md#不用遊戲檔重算六段)，也可按[28 張表的鍵](docs/legacy.md#查表時要帶哪些鍵)把呼叫、原號、通知步與片尾[逐列對回去](docs/legacy.md#匯出後交叉核對)。

**先看前三條查詢。** `原局`、`原灌`、`換號`、`再換號` 都提 7、回 7。在 `block-sides` 看 `me=7` 的 `code`，依次為 **0、0、4、5**；改看 `me=2` 的 `offset`，卻是**空、8、288、547**。這四例的 `me=8` 既沒問、也沒加。第四條另接「七獨取」，對照[第 16 步與第 24 步](docs/legacy.md#第-16-步授球和第-24-步片尾)。

```sh
# M 清單。提案加哪兩欄、7 第幾推才問、這時三端各改了什麼。oldOut 是原灌籃不被打斷的步號
awk -F '\t' 'NR==1 || $2=="M"' .cache/audit/block-ledger.tsv
awk -F '\t' 'NR==1 || ($2=="M" && $1 ~ /^(原局|原灌|換號|先差|先有一筆|再換號)$/)' .cache/audit/block-book.tsv
awk -F '\t' 'NR==1 || ($2=="M" && $1 ~ /^(原局|原灌|換號|再換號)$/)' .cache/audit/block-sides.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(七獨取|七未清)$/' .cache/audit/retry-end.tsv
```

**從舊檔查台版**：[同號的方向](docs/legacy.md#先分方向再對號)、組與號、舊欄和台版實際讀寫分開。`7034` 有兩個主線送點；`7900` 在 `send` 的長度空白，另看下面的分段。最後一行的 323 是同向同號的鍵數，43 是一鍵多名，不是另外 43 個號。

```sh
awk -F '\t' 'NR==1 || $1!=""' .cache/audit/legacy-files.tsv
awk -F '\t' 'NR==1 || $4 ~ /^(1011|1013|7030|7034|7070)$/ || $5=="C2S_AVATAR_SELECT_INITEM_REQ"' .cache/audit/legacy-defines.tsv
awk -F '\t' 'NR==1 || $2 ~ /^(0|1008|1011|1013|1242|1243|1244|7028|7030|7034|7036|7070|7900)$/' .cache/audit/legacy-ids.tsv
awk -F '\t' 'NR==1 || $1=="B" || ($1=="C" && ($13>0 || ($2>=16 && $2<=19) || $2==42))' .cache/audit/legacy-states.tsv
awk -F '\t' 'NR==1 || $1>=1007' .cache/audit/legacy-actions.tsv
awk -F '\t' 'NR==1 || ($1=="C" && $8>=1496) || ($1=="B" && ($8==1272 || $8==1312))' .cache/audit/legacy-layout.tsv
awk -F '\t' 'NR==1 || ($1=="C" && $2 ~ /^(1509|1744|1748|1844|1848)$/) || ($1=="B" && $2==1272)' .cache/audit/legacy-access.tsv
awk -F '\t' 'NR==1 || $1==1011' .cache/audit/court-queue.tsv
awk -F '\t' 'NR==1 || ($1=="primary" && $2 ~ /^(7028|7029|7032|7034|7070|7900)$/)' .cache/audit/send.tsv
awk -F '\t' 'NR>1 {decl+=$3; old+=($3>0); many+=($4>1); same+=($13=="同向同號")} END {print "宣告",decl,"舊鍵",old,"一鍵多名",many,"聯集",NR-1,"同向同號",same}' .cache/audit/legacy-ids.tsv
```

**[三個開關](docs/legacy.md#三個不同的開關)與[第一個不同](docs/legacy.md#7034-怎麼取碼)**。槽內能送和這次有問槽是兩件事。`block-count` 中，`v89` 是呼叫點，`bytes` 是主線資料長度，`code` 才是比較結果。`L10322` 是 Practice 的 L+10322 計次值，並非 C 行號。空白和 0 不可互換。

```sh
awk -F '\t' 'NR==1 || $2==87 || $2==89 || $2==90 || $2==91' .cache/audit/play-sites.tsv
awk -F '\t' 'NR==1 || ($4==0 && $5==1 && $6==1 && (($1==0 && $3==0) || ($2==1 && ($3==0 || $1==0))))' .cache/audit/play-modes.tsv
awk -F '\t' 'NR==1 || ($1!="GamePlayGround" && $3==7 && $4==1 && $5==10 && $6==7 && $7=="BlockIn")' .cache/audit/block-count.tsv
awk -F '\t' 'NR==1 || $1>0' .cache/audit/play-watch.tsv
awk -F '\t' 'NR==1 || $2>0' .cache/audit/play-priority.tsv
awk -F '\t' 'NR>1 {init+=$7; count+=$9; collect+=$10; game+=($12!=""); practice+=($14!="")} END {print "列",NR-1,"重設",init,"計次",count,"彙總",collect,"已到 v89 時可送",game,practice}' .cache/audit/play-modes.tsv

# 11:46 設兩次；11:53 有序號不一定能加；18:14 兩個讀點的列不同。寫點按 VA 和分支，不依 C 行序配對
awk -F '\t' 'NR==1 || ($2==11 && $3 ~ /^(45|46|53|67|143|147)$/)' .cache/audit/play-init.tsv
awk -F '\t' 'NR==1 || ($1==11 && $2 ~ /^(3|6|45|46|53|67|143|147)$/) || ($1==12 && $2==5)' .cache/audit/play-map.tsv
awk -F '\t' 'NR==1 || $1==7 || ($1==11 && $2 ~ /^(3|6|45|46|53|67|143|147)$/) || ($1==12 && $2==5) || ($1==18 && $2==14)' .cache/audit/play-paths.tsv
awk -F '\t' 'NR==1 || $2 ~ /^(4E8B50|4F1DA0|4F4300|4FFD50|50DC30)$/' .cache/audit/play-lookups.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(4E8B50|4F1DA0|4F4300|4FFD50|50DC30)$/' .cache/audit/play-writes.tsv

# 投者三個號的 Block 窗、原離手步；看只差 +1768 時為何 j=1 還能加，及同一推如何跨過 In 與 Out
awk -F '\t' 'NR==1 || ($2=="M" && $1 ~ /^(6|45|147)$/)' .cache/audit/block-drive.tsv
awk -F '\t' 'NR==1 || ($2=="M" && $4=="Block" && $1 ~ /^(6|45|147)$/)' .cache/audit/block-drive-key.tsv
awk -F '\t' 'NR==1 || ($1==45 && $2=="M" && $4==0.25 && $5==1)' .cache/audit/block-measure.tsv
awk -F '\t' 'NR==1 || ($1=="sap/c_common_3.sap#283" && $2==1 && $3==0.125 && $4<=6)' .cache/audit/block-ticks.tsv
awk -F '\t' 'NR==1 || ($2=="M" && (($1==10 && $3==7) || ($1==17 && $3==8)))' .cache/audit/block-events.tsv
```

**若已是 `11:143`**：[另一次防守、只問、只加末欄、兩格歸零](docs/legacy.md#哪一次才讀到-143)。`play-cross` 的 `nextCode` 是若再問，`entries` 是若拿此時的表彙總，都不是又發生一次呼叫。`play-pages` 取 401 看第三段起點。最後回到搶板，`counter` 是本例加到的位移，`ifEnabled` 是另開計次的對照。

```sh
awk -F '\t' 'NR==1 || ($1=="Game" && $2==0 && $4==1 && (($5==10 && $6==7 && $7=="BlockIn") || ($5==17 && $6==8 && ($7=="CatchIn" || $7=="BlockOk"))))' .cache/audit/block-count.tsv
awk -F '\t' 'NR==1 || ($1==143 && $2==0.125 && $3==1 && $5==-1 && $6==32767)' .cache/audit/block-move.tsv
awk -F '\t' 'NR==1 || $3==76' .cache/audit/play-cross.tsv
awk -F '\t' 'NR==1 || $5>0' .cache/audit/play-totals.tsv
awk -F '\t' 'NR==1 || ($2==2 && $3==76) || $2==3 || $2==4' .cache/audit/play-fields.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(0|1|200|201|400|401|600|601|752)$/' .cache/audit/play-pages.tsv

# 組 16 到片尾，組 18 讀第四值。固定人選與模式，改動當時的球旗。value=1 是讀值非零的例子
awk -F '\t' 'NR==1 || ($1=="Game" && $4==1 && $5==1 && $6==0 && $7==1 && ($3==1 || $8=="基準" || $8=="有1348"))' .cache/audit/board-account.tsv
awk -F '\t' 'NR==1 || ($1=="sap/c_common_3.sap#320" && $2==1 && $3==0.125)' .cache/audit/board-ticks.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(七獨取|七未清)$/' .cache/audit/retry-return.tsv
awk -F '\t' 'NR>1 {award+=($11!=""); call+=$16; used+=($17!=""); a+=($18==585); b+=($18==586)} END {print "視角列",NR-1,"授球點",award,"可到 7028",call,"實加",used,"另開計次 585/586",a,b}' .cache/audit/retry-end.tsv
```

#### 投籃與助攻查詢

只需 `.venv/bin/python tools/audit/gameplay.py --check --export`。先查下面四行，再按問題挑。**`series` 從按 D 數到離手和到期；`run` 從接球數。** `恰三` 在步 19 按、24 離手、31 到期，`held` 是 3，`newHeld` 才變成 0。`sides` 把 1、2、7 的本機拆開，`score` 另給 Host 的讀值。見[主文](docs/assist.md)、[六段獨立算例](docs/assist.md#不用遊戲檔重算六段)、[56 張表的鍵](docs/assist.md#查表時要帶哪些鍵)及[匯出後交叉核對](docs/assist.md#匯出後交叉核對)。

```sh
awk -F '\t' 'NR==1 || $1 ~ /^(一秒|窗內|恰三|免過渡|短步男|短步女|只假)$/' .cache/audit/assist-series.tsv
awk -F '\t' 'NR==1 || ($1=="恰三" && ($3!="" || ($2>=19 && $2<=24)))' .cache/audit/assist-run.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(同窗|只一過時|只二過時|關計次)$/' .cache/audit/assist-sides.tsv
awk -F '\t' 'NR==1 || $1=="即投" || $2=="通常"' .cache/audit/assist-score.tsv
```

**[誰問前鍵、誰加 605](docs/assist.md#先看誰能問前鍵)**。`due` 的 `v88` 是呼叫位置，`arg` 才是前鍵，`bytes7030` 另看主線。`out` 把離手讀到的 S+3609 設成 3，`pairs` 另試兩次讀到不同值。位移 594 有兩個寫點，不要去重。`routes` 的條件串依[分支表](docs/generated/assist-paths.md#兩個區間的分支試算)讀，和 `series` 的例名無關。

```sh
awk -F '\t' 'NR==1 || $1=="相等" || ($2==1 && $3==0)' .cache/audit/assist-due.tsv
awk -F '\t' 'NR==1 || $2==86 || $2==88 || $2==110' .cache/audit/play-sites.tsv
awk -F '\t' 'NR==1 || ($1!="GamePlayGround" && $2!=12 && ($3==0 || $3==128) && $4==1 && $5==1 && $6==0 && $7==10000)' .cache/audit/assist-out.tsv
awk -F '\t' 'NR==1 || ($1==$2 && $3==1) || ($1==3 && $2==1)' .cache/audit/assist-pairs.tsv
awk -F '\t' 'NR==1 || $4>=594' .cache/audit/assist-stores.tsv
awk -F '\t' 'NR==1 || ($1>=594 && $1<=609)' .cache/audit/play-fields.tsv
awk -F '\t' 'NR==1 || $1=="1/111/11011/0/3" || $1=="1/111/11110/1/3" {print $1,$2,$3,$4,$5,$6,"T:",$9,"v88:",$11,"v110:",$12}' .cache/audit/assist-routes.tsv
awk -F '\t' 'NR==1 || ($1=="1/111/11111/1/3" && $4 ~ /^(4E44E3|4E4598|4E4640|4E4E20|4E4FF7|4E50E9|4E50EF|4E5109)$/)' .cache/audit/assist-trace.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2<=1 && $4==0 && $5==0)' .cache/audit/assist-side.tsv

# 7070 第三欄：分清角色儲存值、局部改值與 S+3609；按讀點查兩次分類
awk -F '\t' 'NR==1 || $1 ~ /^(22|23|24|25|26|27|29|33|41|45|48|49|279)$/' .cache/audit/assist-kind.tsv
awk -F '\t' 'NR==1 || $5!="" || $1=="4BEBC0"' .cache/audit/assist-saved.tsv
awk -F '\t' 'NR==1 || $1==22' .cache/audit/assist-overwrite.tsv
awk -F '\t' 'NR==1 || $4=="讀" || $1 ~ /^(4BEBC0|4E4270|513560)$/' .cache/audit/assist-byte.tsv
```

**[球 1 的秒數](docs/assist.md#只有球-1-才加這格)**。從 2.875 出發，先排 4 再排 1 和只排 1 不同。第 3 行查第 300 次，`held64` 仍小於 3，縮成 `heldAsFloat` 則剛好等於 3。第 4 行用 `12:21` 對照另外五號，先確認有 `ShootOut` 再看清旗。

```sh
awk -F '\t' 'NR==1 || $4==1320 || $4==1344' .cache/audit/assist-ball.tsv
awk -F '\t' 'NR==1 || ($2==0 && $3==0 && $4==1 && $6==1)' .cache/audit/assist-drain.tsv
awk -F '\t' 'NR==1 || $1=="1/100" || $1=="1/8" || $5!=$6' .cache/audit/assist-limit.tsv
awk -F '\t' 'NR==1 || $2 ~ /^(1|2|21|23|24|25)$/' .cache/audit/assist-cut.tsv
```

**[接球和站姿 D](docs/assist.md#同輪接球還不能按-d)**。1 傳到 2，不走 7 截得的路。注意 `lane` 中的 `refXZ`、`from1`、`to2` 是三種距離。`schedule` 用各台自己的傳球步 0；`arrival` 中接球那步，鍵已換成 2，球在消化待辦前仍是 4。`receipt` 給 16383 或 16384，觀察三台加值。

```sh
awk -F '\t' 'NR==1 || $1==83' .cache/audit/passing-sender.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==4.05)' .cache/audit/assist-lane.tsv
awk -F '\t' 'NR==1 || $7==2' .cache/audit/assist-pass.tsv
awk -F '\t' 'NR==1 || $4 ~ /^(49E2AA|49E38F|516CE9|51A438|51AB8C|51AB99|51B353)$/' .cache/audit/assist-link.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2=="M" && ($4==0.125 || $4==0.1)) || ($1=="M" && $2=="F" && $3=="讀回" && $4==0.0625)' .cache/audit/assist-schedule.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2=="M" && $3=="讀回" && $4==0.125)' .cache/audit/assist-arrival.tsv
awk -F '\t' 'NR==1 || $1==1' .cache/audit/assist-receipt.tsv

# 兩次 20、同為 22 的四個分類、兩個跳表；本例固定 C1428=0，兩個半徑都無人時才走 4C215B
awk -F '\t' 'NR==1 || $1!=$2 || $2==1' .cache/audit/assist-press.tsv
awk -F '\t' 'NR==1 || $1==2.425 || $1==3' .cache/audit/assist-range.tsv
awk -F '\t' 'NR==1 || ($1==0 && $4==0) || ($2==1 && $3==2 && ($1==1 || $1==2))' .cache/audit/assist-area.tsv
awk -F '\t' 'NR==1 || ($1==1 && $3!=1) {print $1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11}' .cache/audit/assist-22.tsv
awk -F '\t' 'NR==1 || ($1==1 && $3==2 && $6 ~ /^(4BF846|4C088C|4C08A1|4C0D15|4C1173|4C1B74|4C1C41|4C215B|4C3F59|4C3FF0|4C42AB)$/)' .cache/audit/assist-22-path.tsv
```

**[轉身、假投、選解](docs/assist.md#轉身後還要問-13)**。`fake` 看 13 到底有沒有被消耗、配對回哪個號；`clock` 看首份與末份差一步的 F。`remainder` 用 `part` 分開同一步的第二推，`skipped` 是若沒換槽才會多出的鍵或尾。`expiry` 從按 D 數；`.125` 出手當步就加進 `probe`。

```sh
awk -F '\t' 'NR==1 || ($1==3.75 && $3==0) || ($1==6.75 && $8==1 && $5==4)' .cache/audit/assist-turn.tsv
awk -F '\t' 'NR==1 || $1==2 || ($2==1 && $3==1 && ($1==0 || $1==58))' .cache/audit/assist-fake.tsv
awk -F '\t' 'NR==1 || ($1==1 && $4=="49BDC0")' .cache/audit/assist-handoff.tsv
awk -F '\t' 'NR==1 || (($1=="33" || $1=="Fake2/1/1" || $1=="Fake2/1/0") && ($5=="call" || $4=="52C5A3"))' .cache/audit/assist-turn-path.tsv
awk -F '\t' 'NR==1 || $2==33 || $2==11' .cache/audit/assist-clips.tsv
awk -F '\t' 'NR==1 || $7 ~ /^(FakeEnd|SFakeEnd|ShootOut|SnJump)$/' .cache/audit/assist-keys.tsv
awk -F '\t' 'NR==1 || ($3==0.125 && $4==1) || ($3==0.0625 && $2==2 && $5==1)' .cache/audit/assist-clock.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==2 && $4==1 && (($3==0.125 && $5==1 && $6<=5) || ($3==0.375 && $6==1)))' .cache/audit/assist-remainder.tsv
awk -F '\t' 'NR==1 || ($1=="M" && $2==0.125 && $3==1 && $5==0 && ($4==10000 || $20==1))' .cache/audit/assist-expiry.tsv

# 2 的輸入三座標全零，1 才取 ORIGIN。raw20 空與 3、4；重測旗兩次分開給；+1784=7 只為看清欄位
awk -F '\t' 'NR==1 || $2==1 || $2==2' .cache/audit/assist-origin.tsv
awk -F '\t' 'NR==1 || $10==0' .cache/audit/assist-aim.tsv
awk -F '\t' 'NR==1 || ($1==4.05 && $2==2 && $3==5000 && $7==0)' .cache/audit/assist-resolve.tsv
awk -F '\t' 'NR==1 || ($3==0 && $4==2)' .cache/audit/assist-copy.tsv
```

**[三台各看自己的鐘](docs/assist.md#三台各看自己的鐘)**。W 是投者按 D 的步，R 是 1 這台套用的步，不能相減當延遲。`wait` 先對三種時限，`last` 另換步長。`gap` 固定 W 後換 R。`delta` 是實加順序，`totals` 則按位移順序，最後一行只數例子，不合併各端計次。

```sh
awk -F '\t' 'NR==1 || ($1==1 && $2=="M" && $3==4.05 && $4==16383 && $5==5000 && $6==1 && $7 ~ /^(1|3|8|9|18|19)$/)' .cache/audit/assist-wait.tsv
awk -F '\t' 'NR==1 || $3==1 || $2==0.125' .cache/audit/assist-last.tsv
awk -F '\t' 'NR==1 || ($3==2 && $4==10000)' .cache/audit/assist-full.tsv
awk -F '\t' 'NR==1 || ($1==1 && $3>=18 && ($4==20 || $4==21))' .cache/audit/assist-gap.tsv
awk -F '\t' 'NR==1 || $1=="同窗"' .cache/audit/assist-delta.tsv
awk -F '\t' 'NR==1 || $1=="同窗" || ($1=="關計次" && $3=="零")' .cache/audit/assist-totals.tsv
awk -F '\t' 'NR>1 && $1==1 {a+=($12!="" && !$14); b+=($12=="" && $14)} END {print "交前鍵但 1 沒加 605",a,"沒交但 1 加 605",b}' .cache/audit/assist-gap.tsv
```

**[另給 `1016`，重抄持球鍵](docs/assist.md#前鍵也能是自己)**。前四行看 `+1348` 有沒有在 `BallIn` 前清掉；`award` 的 `awardVA` 先後有 `5127ED` 和 `530078` 不代表換了兩個人。`board-sides` 固定三端時序相同，才能比前鍵與 605 所在的那一台。後四行另查 `+1350`、索引 4／8 和組 18 球 2 略回鐘。

```sh
awk -F '\t' 'NR==1 || ($1==28 && $2=="M" && $5==1 && $6==1)' .cache/audit/board-rerun.tsv
awk -F '\t' 'NR==1 || ($4=="M" && $13==1 && ($2=="組24" || ($6==0 && $7==0.125)))' .cache/audit/assist-board.tsv
awk -F '\t' 'NR==1 || (($1=="組24/M/0/0.125/1" || $1=="組24/M/1/0.125/1" || $1=="普通/M/0/0.125/1") && ($2<=2 || $10==1 || $19==1))' .cache/audit/assist-award.tsv
awk -F '\t' 'NR==1 || (($1=="組24/M/0/0.125/1" || $1=="組24/M/1/0.125/1") && $2==1)' .cache/audit/assist-board-sides.tsv
awk -F '\t' 'NR==1 || $4!=""' .cache/audit/assist-1350.tsv
awk -F '\t' 'NR==1 || ($1==2 && $4==1 && $7==1 && $8==1)' .cache/audit/assist-aux.tsv
awk -F '\t' 'NR==1 || ($5==2 && $6==1 && $7==1 && $8==1 && $9==1 && $10==1 && $11==1)' .cache/audit/assist-other.tsv
awk -F '\t' 'NR==1 || $1=="同鍵" || $1=="近頂"' .cache/audit/assist-level.tsv
```

#### 量表與加分查詢

[這一球](docs/gauge.md)是 1 傳 2。2 先按 Space，下一步才按 D。只要 `.venv/bin/python tools/audit/gameplay.py --check --export` 就能查 `gauge-`；下列 `audio-refs` 另用 `assets.py` 的輸出。先比前兩行的 `echo=1 / 2`：**第 1 步寫 L+868 的兩個值一起變，第 12 步的 b4 卻沒變**。把 `steps` 依 t 看，再按 `art` 的 `Dsave`、b4 比小字與大字。見[六段獨立算例](docs/gauge.md#不用遊戲檔重算六段) · [55 張表的鍵](docs/gauge.md#查表時要帶哪些鍵) · [匯出後交叉核對](docs/gauge.md#匯出後交叉核對)。

```sh
awk -F '\t' 'NR==1 || ($1==18 && $2==0 && $3 ~ /^(1|2|12|13|未)$/)' .cache/audit/gauge-series.tsv
awk -F '\t' 'NR==1 || ($1==18 && $2==0 && ($3==1 || $3==2) && $6!="")' .cache/audit/gauge-steps.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && $3<=1 && $4==2 && $6==1)' .cache/audit/gauge-art.tsv
awk -F '\t' 'NR==1 || ($1==18 && $2==2 && ($3==1 || $4==21))' .cache/audit/gauge-far.tsv
```

**[加哪兩欄？](docs/gauge.md#同一球三次讀作用)** 看 `save` 的 x，不要把 `1016` 也照 `1007` 帶三分。`fields` 對到 `score-fields` 的不同層。`Dsave=0` 到期仍能讀到 1；反過來，`own` 的 `eighth=0`，這台仍能問清作用。`opponent` 的 `before76` 在抄新比分前就決定了。最後一行只數隊 0 的開圖組合；24 列中 16 列算式不合，另有 2 列算式相合但作用不同，不代表實戰頻率。

```sh
awk -F '\t' 'NR==1 || ($2==1 && $4==3)' .cache/audit/gauge-save.tsv
awk -F '\t' 'NR==1 || ($1==1007 && $2==2 && $3<=1 && $4<=1 && $5==0)' .cache/audit/gauge-points.tsv
awk -F '\t' 'NR==1 || $10==1' .cache/audit/gauge-fields.tsv
awk -F '\t' 'NR==1 || ($1==6702 && $9=="Host") || ($1==6603 && $9=="Game")' .cache/audit/score-fields.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && $3==1 && $4==0 && $6==2)' .cache/audit/gauge-opponent.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && $3==1 && $5<=1)' .cache/audit/gauge-own.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && $8==1 && $15==0)' .cache/audit/gauge-art.tsv
awk -F '\t' 'NR>1 && $1==1 && $2==0 && $8==1 {n++; d+=($15==0); e+=($15==1 && $3!=$6)} END {print "開圖",n,"不合",d,"相合但作用不同",e}' .cache/audit/gauge-art.tsv
```

**[量表的初值、基值和每次的實加](docs/gauge.md#一格到底是多少)**。`before` 只列另五處寫入，`init` 才是重置值。`values` 的 23 有 17 個直接呼點；`uses` 逐個查推入的索引。下半用 40 秒、8:7，先查哪一隊，再看原值差一個 float 怎麼跨格。`ledger` 的 `report` 空白與 0 不同。

```sh
awk -F '\t' 'NR==1 || $1>=4' .cache/audit/gauge-init.tsv
awk -F '\t' 'NR==1 || ($2==1 && $3 ~ /^(0|16|17)$/ && $4==0) {print $1,$2,$3,$4,$5,$7,$8,$9}' .cache/audit/gauge-modes.tsv
awk -F '\t' 'NR==1 || $4!=""' .cache/audit/gauge-before.tsv
awk -F '\t' 'NR==1 || $6>1 || $1 ~ /^(0|4|8|14|18|33|34|41)$/' .cache/audit/gauge-values.tsv
awk -F '\t' 'NR==1 || $1==23 || $2=="4E4270"' .cache/audit/gauge-uses.tsv
awk -F '\t' 'NR==1 || $5>=5 || $6>=2' .cache/audit/gauge-readers.tsv
awk -F '\t' 'NR==1 || ($2==1 && $4==40 && $5==8 && $6==7)' .cache/audit/gauge-sample.tsv
awk -F '\t' 'NR==1 || ($2==40 && ($3==-1 || $3==1))' .cache/audit/gauge-gain.tsv
awk -F '\t' 'NR==1 || ($2==4 && $3==40 && $4==-1 && $1<100)' .cache/audit/gauge-limits.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(回原格|另給64|回零)$/' .cache/audit/gauge-ledger.tsv
```

**[誰才查這個索引？](docs/gauge.md#同一次碰撞能加兩筆)** `own` 以正在處理的角色為準，`target` 另查目標；兩者都真只作優先次序例。`contact` 比 `4:9` 和 `2:9`，留意後半仍可加。`pick` 會有一欄三個索引；`board` 查 <2，不用顯示到兩位的距離。

```sh
awk -F '\t' 'NR==1 || ($1 ~ /^(-1|0|1|5|6)$/ && $2!=$3)' .cache/audit/gauge-pass.tsv
awk -F '\t' 'NR==1 || ($3==25 && ($5==29 || $5==53) && $6==1 && $8==9 && $1!=$2)' .cache/audit/gauge-contact.tsv
awk -F '\t' 'NR==1 || ($1==7 && $2!=$3 && $4==1)' .cache/audit/gauge-block.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(1|3|9)$/ && $2 ~ /^(1|2|5)$/ && $3!=$4)' .cache/audit/gauge-steal.tsv
awk -F '\t' 'NR==1 || ($1==4 && $2==1 && $3==1 && $6==1 && $7==1)' .cache/audit/gauge-pick.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && $3==1 && $4==0 && $5==0 && $6==1)' .cache/audit/gauge-board.tsv
```

**[按鍵、套用和步末](docs/gauge.md#按-space-不等於扣格)**。從 43 找到 `input` 的 `downSite`；`space` 改給已分派的值。`presses` 前四步比較問 1、2 和問 1、1。`order` 只列已到這一圈的先後，`send` 和 `pair` 查是否轉交、兩個欄位；不要從有 `ask` 推定一定套回。`batch` 另給兩筆同批，觀察 `goalTier`。

```sh
awk -F '\t' 'NR==1 || $1==43' .cache/audit/step-keys.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(1|4|5|11)$/ && $2==0 && $3==0 && $4==0)' .cache/audit/gauge-input.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1 && $3==1 && $4<=3 && ($5==1 || $5==11) && $6==1 && ($7==0 || $7==3))' .cache/audit/gauge-space.tsv
awk -F '\t' 'NR==1 || $2<=4 || $1=="先清"' .cache/audit/gauge-presses.tsv
awk -F '\t' 'NR==1 || ($4==0 && $5==1)' .cache/audit/gauge-send.tsv
awk -F '\t' 'NR==1 || $5!=""' .cache/audit/gauge-order.tsv
awk -F '\t' 'NR==1 || $3==2' .cache/audit/gauge-pair.tsv
awk -F '\t' 'NR==1 || ($4==1 && $5==0 && $6==194)' .cache/audit/gauge-apply.tsv
awk -F '\t' 'NR==1 || ($1+$2==1)' .cache/audit/gauge-batch.tsv
awk -F '\t' 'NR==1 || ($1==18 && $2==0 && ($3==12 || $3==13) && $4>=11)' .cache/audit/gauge-steps.tsv
```

**[六片全滅是何時？](docs/gauge.md#六片全滅還沒問清)** `expire` 看第一次真正越界；`tick` 比較從 59.875 和鄰值開始。`clear` 列呼點，`minute` 記要問的值。最後一行回到投者原作用 2，t=1 套 3 的那球：讀分後已是階段 5，沒有多算一步 .125。

```sh
awk -F '\t' 'NR==1 || $6==1' .cache/audit/gauge-expire.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==1 && $3==3 && $4>59.87 && $4<59.88 && $5==0.125)' .cache/audit/gauge-tick.tsv
awk -F '\t' 'NR==1 || ($4==1 && ($2==1 || $2==3))' .cache/audit/gauge-clear.tsv
awk -F '\t' 'NR==1 || $1<=4 || $1>=74' .cache/audit/gauge-minute.tsv
awk -F '\t' 'NR==1 || ($1==18 && $2==2 && $3==1 && ($4<=1 || $4>=12))' .cache/audit/gauge-steps.tsv
```

**[區 8 的兩個 1.3](docs/gauge.md#加分和乘-13-是兩回事)**。`rate` 看一般修正、先加 5、再乘、上限和最後加 3。`tail` 只從給定的 `modified` 接算，距離恰 8 不取附加項。`roll` 的 28834 和 28835 在門檻 88 兩側，並非重測後的最終結果。

```sh
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && ($3==5 || $3==6) && $4!=1 && $5<=1 && $7==7)' .cache/audit/gauge-rate.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==8 && $3==0 && $5==5 && $6==1 && $7==80)' .cache/audit/gauge-tail.tsv
awk -F '\t' 'NR==1 || (($1==5 || $1==6) && $2==0 && $3<=1)' .cache/audit/gauge-roll.tsv
```

**[組號和提示怎麼分？](docs/gauge.md#提示查投者還是查自己)**。`1:19` 是組與號；`first.short=19` 才是命令 6 的參數。`later` 分開操作者 D、投者 `keyed` 和後段能否取得物件。`sounds` 固定忙碌，查 `6:24` 和 `1045` 的直接呼點是否都有 `album`。節點 851 的四筆 track 都是 1，按 `ordinal` 看檔名。

```sh
awk -F '\t' 'NR==1 || ($2==0 && $3==1)' .cache/audit/gauge-series.tsv
awk -F '\t' 'NR==1 || $1=="4E4270" || $2=="4E3CB2" || $4=="物件+6868"' .cache/audit/gauge-lookups.tsv
awk -F '\t' 'NR==1 || ($4==2 && ($1==1 || ($1==11 && ($2==6 || $2==53))))' .cache/audit/gauge-first.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==2 && $3==0 && $4<=1 && $5<=1)' .cache/audit/gauge-later.tsv
awk -F '\t' 'NR==1 || $1==1045 || $2 ~ /^(9|19|20|24|27|30)$/' .cache/audit/gauge-albums.tsv
awk -F '\t' 'NR==1 || ($4==1 && (($1==6 && $2==24) || ($1==1045 && $2==1) || ($1==3 && $2==15)))' .cache/audit/gauge-sounds.tsv
awk -F '\t' 'NR==1 || ($1=="sound/sound.bml" && ($3==851 || ($3==840 && $10=="")))' .cache/audit/audio-refs.tsv
```

**[名牌和文字](docs/gauge.md#名牌-1-和乙-x-2)**。`list` 追 2 和離場，`names` 第 2 步比較同名、不同名和沒有同樣換圖的層。`flags` 查兩個繪圖 byte 的寫點。`tags` 逐項改繪圖條件，別把 `image=0` 當成沒有圖。

```sh
awk -F '\t' 'NR==1 || $3==2 || $1>=11' .cache/audit/gauge-list.tsv
awk -F '\t' 'NR==1 || $1==2' .cache/audit/gauge-names.tsv
awk -F '\t' 'NR==1 || $5==1764 || $5==1765' .cache/audit/gauge-flags.tsv
awk -F '\t' 'NR==1 || ($1==1 && $2==0 && $3==1 && $4==0)' .cache/audit/gauge-tags.tsv
```

**[由圖號還原讀到的字](docs/gauge.md#畫面另外算了什麼)**。`atlas` 依圖號查 2+1 和大字 2；先看 `bind` 的來源和子件，不按拼字修正 `guage`。`bars` 比提示和按鍵門，`notify` 另看提示暫停；`blink` 查狀態 1 → 2 和 2 → 0，雙側先關的是 0。

```sh
awk -F '\t' 'NR==1 || $1=="ABF220" || ($1 ~ /home/ && $2>=4)' .cache/audit/gauge-bind.tsv
awk -F '\t' 'NR==1 || ($1 ~ /home/ && (($2==4 && $4==2) || $2==5 || ($2==6 && $4==1) || ($2>=8 && $4==2)))' .cache/audit/gauge-atlas.tsv
awk -F '\t' 'NR==1 || $1=="ABF220" || ($1 ~ /system/ && ($2==3 || $2==8))' .cache/audit/gauge-layout.tsv
awk -F '\t' 'NR==1 || (($1==194 || $1==300) && $4!=2) || ($1==299 && $4==2)' .cache/audit/gauge-bars.tsv
awk -F '\t' 'NR==1 || $1=="停"' .cache/audit/gauge-notify.tsv
awk -F '\t' 'NR==1 || (($1=="單" || $1=="雙") && ($6!=$16 || $13!=""))' .cache/audit/gauge-blink.tsv
```

#### 空中接力查詢

[第 14 步按 D 的兩球](docs/alley.md)起算點不同。先跑 `.venv/bin/python tools/audit/gameplay.py --check --export` 就能查 `alley-`，最後的 `audio-refs` 要另跑 `assets.py`。見[六段獨立算例](docs/alley.md#不用遊戲檔重算六段) · [60 張表的鍵](docs/alley.md#查表時要帶哪些鍵) · [逐步跨表核對](docs/alley.md#匯出後交叉核對)。

**[先比兩個第 14 步](docs/alley.md#通知先到旗才立)**。首行從兩人首次檢查延後播放數。看 `used` 時別漏了右邊的 `old1772, begin, end1772`：晚按雖清鍵，通知時還沒立旗。第二行從 `24:8` 首推數；`tryStep` 看到的是 `endB` 更新的點，步 14 距離才過，`sent=1` 不是授球。

```sh
awk -F '\t' 'NR==1 || ($1 ~ /^(三分|三分晚)$/ && $2>=11)' .cache/audit/alley-steps.tsv
awk -F '\t' 'NR==1 || ($1=="等五" && $2=="M" && !$3 && $4==.0625 && ($6==13 || $6==14))' .cache/audit/alley-flight.tsv
```

**[同名、段序、檔內比例](docs/alley.md#同名不保證同一路)**。`9:59 / 63` 和 `24:1` 的 M 同為 #104。`clips` 另列未被兩張清單選中的逐字名；`atoms` 的 `word` 依小端序查比例。`tracks` 對 `7:19` 比 `Alleyoop` 和 `AniEnd` 的近鍵；最後兩列看 `24:8 PassOut`，`BALL` 的 `keyOffset` 是檔案位移，和 XYZ 分列。

```sh
awk -F '\t' 'NR==1 || $9=="" || $1==24 || ($1==9 && ($2==59 || $2==63))' .cache/audit/alley-motion.tsv
awk -F '\t' 'NR==1 || $3=="B_RUN_ALLEYOOP_PASS_1" || $3 ~ /JUMP_LONG_2/' .cache/audit/alley-clips.tsv
awk -F '\t' 'NR==1 || ($1=="sap3/c_common_3.sap" && ($2==59 || $2==61))' .cache/audit/alley-atoms.tsv
awk -F '\t' 'NR==1 || ($1=="sap/c_common_3.sap" && $2==328) || ($1=="sap8/c_common_3.sap" && $2==62)' .cache/audit/alley-tracks.tsv
```

**[按下的 32 和輪詢的 19](docs/alley.md#按-f-走哪一支)**。先看誰讀六個槽。只有 S50 時改 `6A44` 與 R，另把 S28 打開。`hook` 查 .2 的兩側。`target` 比 `chosen` 和 `eligible`，`guard` 的半圈先選唯一候選，**再**問 60°。`gaps` 固定球旗開、d 與 R 在界線上；正面、恰 60° 和沒選到人的傳球型不一定相同。

```sh
awk -F '\t' 'NF>0' .cache/audit/alley-flags.tsv
awk -F '\t' 'NR==1 || (!$4 && $5 && (!$3 || $6==6.25))' .cache/audit/alley-fork.tsv
awk -F '\t' 'NR==1 || ($2 && $3==23)' .cache/audit/alley-hook.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(同角|換序|三軸|先54|篩後)$/' .cache/audit/alley-target.tsv
awk -F '\t' 'NR==1 || $1 ~ /^(正面|近側|同距|重讀遠)$/' .cache/audit/alley-guard.tsv
awk -F '\t' 'NR==1 || ($2 && (($3==3.5 && $4==4) || $3==12) && ($6=="" || $6==0 || $6==60))' .cache/audit/alley-gaps.tsv
awk -F '\t' 'NR==1 || ($3=="" || $3==0 || $3==1) && ($4=="" || $4==0 || $4==1)' .cache/audit/alley-draws.tsv
```

**[為什麼 `7:18` 有檔，卻不能從這些點查入？](docs/alley.md#六處短跳都沒留下)** `branch` 的 `take` 是跳轉、`skip` 是順行。`reads` 查被排掉的實參；`launch` 的 `allIn` 不能代 `possibleIn`。另看型 16 同一次 `5137E0` 裡的兩次 v124：傳者的 `C1511` 與接者的 `pending7` 不用同一格。

```sh
awk -F '\t' 'NR==1 || $3==12 || $1=="4B2910"' .cache/audit/alley-branch.tsv
awk -F '\t' 'NR==1 || !$9' .cache/audit/alley-reads.tsv
awk -F '\t' 'NR==1 || $9!=$10 || $3==16' .cache/audit/alley-launch.tsv
awk -F '\t' 'NR==1 || ($3 && ($2==59 || $2==92))' .cache/audit/alley-link.tsv
awk -F '\t' 'NR==1 || ($2=="M" && ($1==59 || $1==63 || $1==92))' .cache/audit/alley-wait.tsv
```

**[過渡、等號、按住與晚置](docs/alley.md#負數零和正數)**。傳者兩次查時用自己的清單，`62` 分 M、F。`92` 的 U 恰 W，套 9 和套 7 卻不同步。從 `window` 或 `tap` 的首推步數回到 `schedule` 要加 `apply7`。`poll` 中 N=5 是獨立給定能讀鍵；`steps` 的正面例還沒過球狀態這關。

```sh
awk -F '\t' 'NR==1 || ($3==4.5 && ($1==59 || $1==62 || $1==92))' .cache/audit/alley-delay.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(59|62|92)$/ && $3=="M" && $4 && $5==.0625 && $6==4.5 && !$8)' .cache/audit/alley-schedule.tsv
awk -F '\t' 'NR==1 || ($3=="通常" && $1>0) || ($1==.0625 && $2==1 && $3 ~ /^遮/)' .cache/audit/alley-poll.tsv
awk -F '\t' 'NR==1 || (($1==19 || $1==42) && $2=="M" && $4>=.0625)' .cache/audit/alley-window.tsv
awk -F '\t' 'NR==1 || (($1==19 || $1==42) && $2=="M" && $3 && $4==.0625)' .cache/audit/alley-tap.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(接按住|接即放|正面|遮罩|大步)$/ && ($6 || $7 || $8 || $4=="-"))' .cache/audit/alley-steps.tsv
```

**[選 55 還是 56，和投中是兩個問題](docs/alley.md#先選動作再測這一投)**。`scale` 查 7 起跳時的兩條軌。`finish` 的 19661 比較 60、70；R 剛過 4，`fork11` 查另一次先寫。`cover` 固定對方 `1:23`，比 64 重取哪個底、142 在 22.5° 整的值。`band` 前兩欄是上下界，第 3、4 欄才是界外給的百分數。

```sh
awk -F '\t' 'NR==1 || $1!=18' .cache/audit/alley-scale.tsv
awk -F '\t' 'NR==1 || ($1==19 && (($3==4 && $4!="1" && ($5=="" || $5==19661)) || ($2==0 && $3>4))) || $1==20' .cache/audit/alley-finish.tsv
awk -F '\t' 'NR==1 || ($1==19 && $4 && $5==8 && $10==1620)' .cache/audit/alley-fork11.tsv
awk -F '\t' 'NR==1 || ($3==1 && $4==23 && ($2==64 || $2==142) && $5<23)' .cache/audit/alley-cover.tsv
awk -F '\t' 'NR==1 || $1==5' .cache/audit/alley-band.tsv
```

**[三次防守取值](docs/alley.md#三分還要查三次人)**。先看位置 6 的 7.45，再看 `guard=空`、位置 5、接球值 1、額外加 10，末查是 `endGroup`。改 6A44 時 142 的底沒變，`call97` 和 `B1372` 變了。`value` 還沒做選解前的重測。

```sh
awk -F '\t' 'NR==1 || ($1==142 && $2==2 && $6==50 && $4>7.4)' .cache/audit/alley-base.tsv
awk -F '\t' 'NR==1 || ($1==2 && $2==5 && $3==6.5 && $5==1 && $6)' .cache/audit/alley-142.tsv
awk -F '\t' 'NR==1 || $3=="空" || $1==142' .cache/audit/alley-rate.tsv
awk -F '\t' 'NR==1 || ($1==142 && $2 && ($4==5000 || $4==10000 || $4==30000))' .cache/audit/alley-value.tsv
```

**[先看舊尺度，再查新縮放](docs/alley.md#7-的-z-能改變-11-的到期步)**。`hand` 分本機和非本機，`aim` 比查點與交點。`prior` 把中心改成 7.5，查舊 Z 改變前後的 `sector, T, newZ`。`pool` 的 `area` 是角色區碼，`sector` 是解區，`raw20=3` 不表示取序 3。`redraw` 同時開兩旗，先問哪個？

```sh
awk -F '\t' 'NR==1 || $1==55 || $1==56 || $1==142' .cache/audit/alley-hand.tsv
awk -F '\t' 'NR==1 || ($2=="M" && $3==1)' .cache/audit/alley-aim.tsv
awk -F '\t' 'NR==1 || ($1==19 && $2=="M")' .cache/audit/alley-prior.tsv
awk -F '\t' 'NR==1 || ($1==142 && $2=="M" && $3==1 && !$5)' .cache/audit/alley-pool.tsv
awk -F '\t' 'NR==1 || ($1==55 && $2==32767) || ($1==142 && $2==0)' .cache/audit/alley-redraw.tsv
```

**[兩個同一步](docs/alley.md#離手和到期同一步)**。第一個是 `Alleyoop` 與舊段的 `BlockStart`，第二個是球先 3 再排 2。`cut` 的 `step` 數 7，`time` 的 `shoot` 數 11。`.0625` 與 `.033333…` 對 .060609 秒的失投是否同推到期？`clock` 是該區 `success[0]`，`expired=1` 的比較值要讀 `probe`。

```sh
awk -F '\t' 'NR==1 || ($2=="M" && $3 && $4==.0625)' .cache/audit/alley-cut.tsv
awk -F '\t' 'NR==1 || (($1==55 || $1==142) && $4 && !$6)' .cache/audit/alley-out.tsv
awk -F '\t' 'NR==1 || ($1==55 && $2=="M" && $6==0) || ($1==142 && $2=="M" && $3==.0625 && $7)' .cache/audit/alley-time.tsv
awk -F '\t' 'NR==1 || (($1==55 || $1==56 || $1==142) && $2=="M" && $3==.0625 && ($5!="" || $13))' .cache/audit/alley-clock.tsv
```

**[哪一步問 19？哪一步加分？](docs/alley.md#到期先問-19-還是-20)** `score.window` 接 `steps.case`，三分失投不是 N=5 的「三分失」。對 `run` 比更新前後的球和持球秒。`judge` 獨立換旗與當前號；`host` 對照同一球的保存作用、報分時作用和 H+104。

```sh
awk -F '\t' 'NF>0' .cache/audit/alley-score.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(框點|換投|三分)$/ && ($13 || $12 || $4 ~ /Alleyoop|AnimEnd/))' .cache/audit/alley-run.tsv
awk -F '\t' 'NR==1 || (($1==55 || $1==142) && $6 && $8==2)' .cache/audit/alley-judge.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(框點|三分|三分氣球)$/ && ($4==10000 || (!$2 && !$3)))' .cache/audit/alley-host.tsv
```

**[K1 拋球](docs/alley.md#組-24-先排球-2)**。先比 d 和 u，查 M、F 的第 24 組。外接選 8 卻用長距係數，多四分一從步 17 起有兩步不行。`retest` 取同一個球，角色 3 即使改站 X=6.25，還要比較 `y, high`。`enter` 和 `ret` 都是 0，仍要另看 `send`。

```sh
awk -F '\t' 'NR==1 || (!$3 && $4==.0625)' .cache/audit/alley-lob.tsv
awk -F '\t' 'NR==1 || ($1=="多四分一" && $2=="M" && !$3 && $4==.0625 && $6>=15 && $6<=25)' .cache/audit/alley-flight.tsv
awk -F '\t' 'NR==1 || ($1=="等五" && $2==14)' .cache/audit/alley-retest.tsv
```

**[21 交給誰](docs/alley.md#先取-1011-才趕得上第二下)**。`reset` 只開一項，觀察 1018 清完後還有誰能擋。`board` 的 `reply` 與 `value` 可能不同，`newGroup` 是第二下到時的現組；`solo` 改成只按一次。`upgrade` 分開讀灌旗 `dunk` 和末參 `fourth`。

```sh
awk -F '\t' 'NR==1 || ($7 && $1+$2+$3+$4+$5+$6==1)' .cache/audit/alley-reset.tsv
awk -F '\t' 'NF>0' .cache/audit/alley-board.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(等五灌|早一步|提早未取)$/ && $3 ~ /TipIn/)' .cache/audit/alley-solo.tsv
awk -F '\t' 'NR==1 || ($1 && !$2 && !$3 && !$4 && $5>0 && $5<32767)' .cache/audit/alley-upgrade.tsv
```

**[授球兩次，第八值仍能是 0](docs/alley.md#第四值決定離手第八值不決定)**。`choice` 看 `18:24` 軌數不合留下的空欄和 `18:28` 的 `sector / ifUnit`。`follow` 只取餘數 0，改 `raw` 或 `block`。`replay` 的 `step`、`push` 起點不同。`sides` 比 1、2、7：先看是否真離手，再看 2 的 `arg`。

```sh
awk -F '\t' 'NR==1 || ($1 ~ /^(等五灌|等五補|早有補)$/ && ($2==0 || $6==24))' .cache/audit/alley-choice.tsv
awk -F '\t' 'NR==1 || ($1 ~ /^(等五灌|等五補|早有補)$/ && !$2)' .cache/audit/alley-follow.tsv
awk -F '\t' 'NR==1 || ($1=="等五灌" && !$2 && !$3 && ($8!="" || $7 ~ /BallIn|ShootOut|SnDunk/ || $21))' .cache/audit/alley-replay.tsv
awk -F '\t' 'NR==1 || ($1=="等五灌" && !$2)' .cache/audit/alley-sides.tsv
```

**[三種 Alleyoop](docs/alley.md#三種-alleyoop)**。分開問「檔內哪一鍵」「直接查哪個號」「命令問哪個 album」。`SnDunk` 的 14 是整數音效鍵，`6:14` 卻是命令參數。最後把 `albums` 的 20 按節點、序號對回原清單，再看 `J20=0`、`J32>0` 的聲音分支。

```sh
awk -F '\t' 'NR==1 || $4=="SnAlleyoop" || $7 ~ /18:22/' .cache/audit/alley-sn.tsv
awk -F '\t' 'NR==1 || $1=="SnAlleyoop" || ($2>=0 && !$3)' .cache/audit/alley-keys.tsv
awk -F '\t' 'NR==1 || $2==20 || ($2==14 && $4 && !$3)' .cache/audit/alley-render.tsv
awk -F '\t' 'NR==1 || $2==20' .cache/audit/alley-albums.tsv
awk -F '\t' 'NR==1 || ($1=="sound/sound.bml" && ($3==27 || $3==840))' .cache/audit/audio-refs.tsv
awk -F '\t' 'NR==1 || (!$1 && !$3 && $5==1)' .cache/audit/alley-dunk.tsv
```

#### 空接防守查詢

下面七塊共 46 條，每張 `deny-` 表一條，都在 `--export` 後直接對 `.cache/audit/` 執行。欄位從 1 起算；先看[問題索引](docs/deny.md#問題索引)對回各表的鍵與單位。

**[兩拍鏈與 24 探針](docs/deny.md#696-組排程)**。`second-count` 是 `second` 的 60 列彙總；`chain` 的 `knock` 空白是直接接；`twin` 的 `release` 每案只留一列，8 案共 8 個；`catch-host` 比兩初值。

```sh
awk -F '\t' 'NR==1 || $11>0' .cache/audit/deny-second-count.tsv
awk -F '\t' 'NR==1 || $23=="過"' .cache/audit/deny-second.tsv
awk -F '\t' 'NR==1 || $12!=""' .cache/audit/deny-chain.tsv
awk -F '\t' 'NR==1 || $17!=""' .cache/audit/deny-twin.tsv
awk -F '\t' 'NR==1 || $2==1' .cache/audit/deny-catch-host.tsv
```

**[只有 142 再 D 送 3](docs/deny.md#只有-142-再-d-送-3)**。`game` 的 27 例裡 `清再套` 兩例兩視角不同；`order`、`round`、`drain` 是同例的兩序、逐序與消耗；`judge`、`score`、`host` 對同一球的離手與到期。

```sh
awk -F '\t' 'NR==1 || $21=="清再套"' .cache/audit/deny-game.tsv
awk -F '\t' 'NR==1 || $1=="清再套"' .cache/audit/deny-judge.tsv
awk -F '\t' 'NR==1 || $1=="清再套"' .cache/audit/deny-score.tsv
awk -F '\t' 'NR==1 || $13==1' .cache/audit/deny-host.tsv
awk -F '\t' 'NR==1 || $5==1008' .cache/audit/deny-order.tsv
awk -F '\t' 'NR==1 || $3=="D"' .cache/audit/deny-round.tsv
awk -F '\t' 'NR==1 || $2==18' .cache/audit/deny-drain.tsv
```

**[四種時間窗，兩道距離](docs/deny.md#四種時間比較兩道距離)**。`limits` 的 `delta≠0` 是鄰值列；`edge` 的 `delta=-1` 就是側距含等號、重讀距不含的那一側；`angle` 的 `恰界` 例；`fan` 查第二道距離；`keys`、`marks`、`query` 對三類動作鍵與兩份清單。

```sh
awk -F '\t' 'NR==1 || $7!=0' .cache/audit/deny-limits.tsv
awk -F '\t' 'NR==1 || $5==-1' .cache/audit/deny-edge.tsv
awk -F '\t' 'NR==1 || $1=="恰界"' .cache/audit/deny-angle.tsv
awk -F '\t' 'NR==1 || ($2==2&&$3=="2:39")' .cache/audit/deny-fan.tsv
awk -F '\t' 'NR==1 || $4=="ShootOut"' .cache/audit/deny-keys.tsv
awk -F '\t' 'NR==1 || $4 ~ /#331/' .cache/audit/deny-marks.tsv
awk -F '\t' 'NR==1 || $15==0' .cache/audit/deny-query.tsv
```

**[防守讀秒](docs/deny.md#防守讀秒)**。`pass` 的 `resetVA` 非空才走到 `a.reset`；`reset` 只在 `PassIn=1` 留 `clearVA`；`reset-order` 比兩序；`fire`、`notice`、`notice-path` 是通知與立清的路徑。

```sh
awk -F '\t' 'NR==1 || $8!=""' .cache/audit/deny-pass.tsv
awk -F '\t' 'NR==1 || $8==1' .cache/audit/deny-reset.tsv
awk -F '\t' 'NR==1 || $2==1' .cache/audit/deny-reset-order.tsv
awk -F '\t' 'NR==1 || $2==1' .cache/audit/deny-fire.tsv
awk -F '\t' 'NR==1 || $6>0' .cache/audit/deny-notice.tsv
awk -F '\t' 'NR==1 || $9!=""' .cache/audit/deny-notice-path.tsv
```

**[計次與 T+ 列號](docs/deny.md#計次為什麼回-0)**。`meter` 取 7:19 一組 28 列；`credit` 取 value=2 的共用前綴；`address` 的空路由列；`draw` 的補救列與 `power` 的弱勢列；`cuts` 看奇數側。

```sh
awk -F '\t' 'NR==1 || ($2==19&&$1==7)' .cache/audit/deny-meter.tsv
awk -F '\t' 'NR==1 || $14==2' .cache/audit/deny-credit.tsv
awk -F '\t' 'NR==1 || $5=="4E89B0"' .cache/audit/deny-address.tsv
awk -F '\t' 'NR==1 || $18==1' .cache/audit/deny-draw.tsv
awk -F '\t' 'NR==1 || $9==1' .cache/audit/deny-power.tsv
awk -F '\t' 'NR==1 || $5==1' .cache/audit/deny-cuts.tsv
```

**[提案改組，回覆改段](docs/deny.md#提案改組回覆改段)**。`race` 逐（按鍵步,取回覆步）一列看六類決策；`arrive` 的五欄清單、`range` 的彙總；`return` 的回覆三段；`state`、`press`、`span`、`shift` 看輪詢與移位。

```sh
awk -F '\t' 'NR==1 || $17=="清再套"' .cache/audit/deny-race.tsv
awk -F '\t' 'NR==1 || $13!=""' .cache/audit/deny-arrive.tsv
awk -F '\t' 'NR==1 || $11>0' .cache/audit/deny-range.tsv
awk -F '\t' 'NR==1 || $1=="框旁"' .cache/audit/deny-return.tsv
awk -F '\t' 'NR==1 || ($1=="續142"&&$2==2&&$4==17)' .cache/audit/deny-state.tsv
awk -F '\t' 'NR==1 || $1=="續55"' .cache/audit/deny-press.tsv
awk -F '\t' 'NR==1 || $3==2' .cache/audit/deny-span.tsv
awk -F '\t' 'NR==1 || $5==1' .cache/audit/deny-shift.tsv
```

**[先問球 4，才選對手](docs/deny.md#先問球-4才選對手)**。`door` 的 local 列、`door-path` 的 `B1349>0` 路徑；`select` 的空路由；`place`、`dunk`、`delay`、`point` 的量測與推數。

```sh
awk -F '\t' 'NR==1 || $7==1' .cache/audit/deny-door.tsv
awk -F '\t' 'NR==1 || $2>0' .cache/audit/deny-door-path.tsv
awk -F '\t' 'NR==1 || $11=="4E89B0"' .cache/audit/deny-select.tsv
awk -F '\t' 'NR==1 || $3==1' .cache/audit/deny-place.tsv
awk -F '\t' 'NR==1 || $4==3' .cache/audit/deny-dunk.tsv
awk -F '\t' 'NR==1 || $9==1' .cache/audit/deny-delay.tsv
awk -F '\t' 'NR==1 || ($2==142&&$5==8)' .cache/audit/deny-point.tsv
```

### TSV 索引

下表按工具與主題排列。`channel-ranks`、`channel-slots`、`channel-writes`、`channel-tests` 這四張是[角色外觀的槽位](docs/appearance.md#十八格和排序)，與後面[多人頻道](docs/lobby.md#查表時要帶哪些鍵)的 `channel-*` 不同。

| TSV（不含表頭的列數） | 內容 |
|---|---|
| `entries.tsv` 55,363、`loose.tsv` 1,812 | 包、原始檔名 hex、位移及長度，或六個散檔目錄中的路徑；均含 SHA-256 |
| `items.tsv` 11,160、`clips.tsv` 4,630 | 物品查表鍵、候選與實際包號、標記、表內名稱；動畫段原名、事件、軌與鍵數 |
| `refs.tsv` 69,344 | 每個「來源、類型、候選目標」一列，依 `count` 加總才是引用次數 |
| `item-models.tsv` 9,218 | 預測包 `✓✓` 的逐號判讀，`status` 只看文字，`byteStatus` 另認原名。`exact/raw/other/missing` 四欄互斥，按 `type1`–`type5` 查角色分支 |
| `item-objects.tsv` 61,830 | 全部可解析 item 的逐物件清單，`selected=1` 才在上述預測包子集。保留角色與物件序號、channel、類型、兩條路徑與各自的省略／空值／比對結果 |
| `geometry.tsv` 1,881 | NSF 序號、檔內十進位移、物件 ID，模型與動畫的原路徑和場地包候選、名稱原值 hex、骨架名稱重合度 |
| `audio-files.tsv` 1,651 | 實際音檔的格式、取樣率、聲道、WAVE 資料長與 RIFF 差值，或 MPEG 幀長總和、幀數、標籤大小與位元率集合 |
| `audio-refs.tsv` 2,996 | 標記中的 2,935 次音檔路徑另加 C 字面路徑 61 次。`node` 是節點序號或 C 行，`ordinal` 是清單內位置；僅換尾碼列 `alternate`，不算命中 |
| `audio-calls.tsv` 310 | C 中 `560270` 呼叫行；可配到字面鍵時列來源行、同鍵節點序號、按首筆和末筆取清單的路徑命中結果。空白不等於沒有播放 |
| `ui-registry.tsv` 108 | `B1D780` 的登錄順序、map key 與工廠參數對照、建構點、虛表寫入及 v40、v41、v43；按 `factory` 查，不按列號 |
| `ui-links.tsv` 2,147 | 工廠、虛槽、入口、所在函式和最多兩跳直接呼叫的 VA；`slot=41` 才是工廠摘要的口徑 |
| `ui-loads.tsv` 563、`ui-lookups.tsv` 9,023 | 按 PE 呼叫點列兩個共用入口及四個另讀 DOM 點，或容器／群組 ID 查找；`Clines` 是 C 行候選集，`same41` 不是實際綁定 |
| `ui-groups.tsv` 381、`ui-labels.tsv` 58 | 同函式內群組回傳值的存取位置與逐候選檔比對；另列文案取鍵、取值、可選的格式化、查找與寫入 VA |
| `ui-panels.tsv` 986、`ui-widgets.tsv` 9,067 | 每個 `interface` 的定名／另讀／模板／待查依據；控制項用 `source + child` 定位，保留原 ID、屬性及目的矩形 |
| `ui-textures.tsv` 28,274 | 每個來源貼圖節點一列，含兩個空節點。`ordinal` 為控制項內序號，分列原候選、未修剪末段、圖尺寸、來源矩形及按鈕目的狀態 |
| `ui-maps.tsv` 21 | 一般 20 列、VS 1 列，按 DOM 序號對照輸入、表內縮圖、場景包、預設 NSF 雜湊與其他名稱候選 |
| `abilities.tsv` 14、`stat-widgets.tsv` 60 | 兩處 NPC 欄名、兩套台版名稱與物品選項文案、面板及場上位移；前 12 欄各有 5 個控制項，附查找 VA、C 行、DOM 索引 |
| `player-reads.tsv` 607 | 限定函式區間與三指令形狀，逐點列保存接收者、取場上紀錄與讀固定欄位的 VA。`array` 分 `stat / S / F`，不是所有讀取或執行頻率 |
| `skill-flags.tsv` 148、`ai-flags.tsv` 22 | 兩個旗標陣列的展開與回寫指令、同號技能與預覽候選；AI 常數另用 `5B9F40` 測試，不是同一轉換 |
| `npc.tsv` 36、`npc-items.tsv` 175 | 教學和單人比賽逐列數值、技能、四字遮罩和槽號；按 `source + matchID + position` 接物品碼原順序及選包結果 |
| `training.tsv` 96、`skill-text.tsv` 141、`bonus-text.tsv` 96 | 訓練名、說明、正負欄和疑點；技能 `Kind + No` 三欄文字；各顯示分支的提示鍵、取鍵點與文字表行。不是可售清單或效果表 |
| `motion-files.tsv` 95、`timelines.tsv` 4,630、`events.tsv` 4,167 | 動畫清單、連號候選及條件包；逐段幀數、速率與每筆事件的原始比例、順序、時間估值。以 `source + index` 連 `clips`，位移從 SAP 開頭算 |
| `motions.tsv` 1,164、`event-calls.tsv` 402 | 動作選名逐次賦值，含覆寫、旗標與各清單的同名段；直接查 `534CF0` 的呼叫點、實參常數、C 行候選及有該事件的段 |
| `previews.tsv` 290、`actions.tsv` 174 | 技能商店與選名鍵聯集 145 鍵 × 兩分支、ActionSlot 87 碼 × 兩分支，分列人物、籃框與無副檔名的鏡頭候選 |
| `faces.tsv` 104、`face-motions.tsv` 2,207 | FaceID、角色選項、動作 Type、旋轉原值及 SAP 段；保留重列與名稱空白 |
| `shot-inputs.tsv` 171 | 23 個運算函式的直接呼叫點、a1…a4 次序、實際載入與基底、距離與局部暫存來源；不以 C 變數名推定欄位 |
| `court-events.tsv` 656、`hook-times.tsv` 48 | 狀態 11…20 的選名與 M／F 段，十個鍵、配對碼、略過重設、時間查詢及分類；勾射火鍋另列兩個查詢值與取樣時間差，含失敗臂 |
| `shot-origins.tsv` 342 | 走指定出手查詢且有事件的逐段資料，按 `source + index` 去重。列事件、幀乘積、最近鍵和 `ORIGIN / BALL` 兩軌的 SAP 內位移與 XYZ，不是場上絕對位置 |
| `court-queue.tsv` 66、`ball-states.tsv` 43 | 五個動作 ID 的寫端、讀端、佇列 byte 位移和後續堆疊槽（含補 0／未寫）；球另列 `store / queue`、值與寫入點或入列點 |
| `sectors.tsv` 31、`solutions.tsv` 411、`curves.tsv` 898 | 分區邊界、路徑和雜湊；按 `sector + list + index` 看兩串解，另加 `segment` 查段長、累積、接縫、末點和名義繪圖鍵 |
| `score-fields.tsv` 43、`score-widgets.tsv` 20 | 四個場上 ID 按 `id + layer + field` 展開來源、讀寫 VA 與讀端暫存；五份定義的主客十位／個位，按 `source + child` 接圖集來源矩形 |
| `room-controls.tsv` 22、`clock-widgets.tsv` 15 | Room、VSLobby 的制式與細項，Game 的時鐘、目標與警示。依 `source + child` 接 UI 定義；分列載入、查找、使用點及 UI 位移 |
| `clock-stores.tsv` 171、`clock-ticks.tsv` 16 | 12 個全域位置的直接寫入指令、值及 C 行候選；兩支計時路徑的單次更新算例。`endCheck` 表進入判斷，非已完場 |
| `match-routes.tsv` 59、`loose-ball.tsv` 49 | 31 個場上 ID 按方向連建構、交付、分派與消費；撲球按 `call` 查 `4E1910` 末參數，以 `lookup` 接 `motions.call`，含入口跳過的 5 點 |
| `period-tests.tsv` 288 | 結束判斷的兩個入口、節碼、兩側分數和旗標；列階段寫入 PC、時間覆寫順序、場上與主線建構函式的呼叫點 |
| `result-copies.tsv` 156、`result-sizes.tsv` 260 | 按 `reader + index` 查實體複製、目的位移、步長；分支測例另按命令、首值、兩人數與附加條件展開，`bytes` 是讀取進度，不是定長。末五欄記 A、n、B、首名和共同尾的位移，未讀留空 |
| `result-local.tsv` 67 | 本機 186 B 的展開寫讀配對。`offset` 是本機陣列內相對位置，`writer / reader` 是指令 VA，`reader` 接 `result-copies.pc` |
| `result-stats.tsv` 54、`result-mypage.tsv` 20、`result-widgets.tsv` 56 | 九個呼叫點的六個詞與個人欄順序；共同尾四列五欄、取數、台版文字表行與目的矩形；六份 BML 中選定的控制項、字面查找候選與寬高皆為 0 的目的格索引 |
| `growth-bases.tsv` 98、`episode-stats.tsv` 166 | 七種位置 × 14 欄的起值、組別、除數與來源。逐次出場用 `episode + stage + i` 定位，`statsIfLocal` 是本機分支代入值 |
| `level-tests.tsv` 108、`level-tiles.tsv` 27 | 讀級、早寫、更新、提示、晚寫與末級；三份 BML 中的目標格與請求的來源格，保留零尺寸與表外的差別 |
| `char-copies.tsv` 181、`balance-copies.tsv` 80 | 九個 `6011` 處理器的前段、迴圈與後段；`6077 / 6084 / 6220` 的路由、目的地與後續寫入，保留不同路由共用的複製點 |
| `tag-bindings.tsv` 63 | 七次載入角色標籤的九個控制項、查找、存指標與畫面位移。以 `loadVA + lookupVA` 接 `ui-groups` |
| `offer-reads.tsv` 32、`price-tests.tsv` 72 | 17.ItemPopup 本機命令的讀點與迴圈層；三欄加總試算、選項格式化值及文字鍵，不是售價表 |
| `shop-reads.tsv` 231、`shop-labels.tsv` 24 | 物品、技能各支共用的實體讀點，依 `id + scope + index` 接下列三種測例的 `indices`；文案另按推鍵位置、C 行與文字表原列查 |
| `receipt-tests.tsv` 103 | `6070` 首輪的標記、條件值、下一標記位置及指定後段，`through` 是累計讀取量，`copies` 是 VA 序列 |
| `stock-tests.tsv` 56、`stock-slots.tsv` 75 | `6068 / 6066` 各層的讀序、次數與讀取量；MyItemShop 五組按鈕的 15 格、指標位移、normal 與裝備框目標 |
| `skill-tests.tsv` 123、`bag-masks.tsv` 148 | `6108 / 6114 / 6116 / 6118 / 6146` 的分支與讀序；另以 `kind + no` 連商店、圖示、背包快照與同號場上槽 |
| `bag-slots.tsv` 25、`bag-tests.tsv` 144 | 背包上下排的目標與頁碼圖格；頁數、末頁兩個控制項的請求、格數與費用檢查、前置技能及重算後的技能點 |
| `wear-catalog.tsv` 3、`wear-tests.tsv` 69 | `6068` 三支的狀態、暫存、存表與五碼位置。兩表試算列選擇值、當選表、首列、首槽與命中列數，未找到和值為 0 分開 |
| `wear-lists.tsv` 9、`wear-calls.tsv` 39 | `6011` 的查詢、插入、另讀 byte 與型／臉來源。`actorVA` 拆開接 `pc`；其餘 `90CC30` 直接呼叫保留檔名、追蹤行、C 行及引數 |
| `costume-groups.tsv` 26、`costume-tests.tsv` 312、`actor-tests.tsv` 28 | 商、計數及條件臂；有序碼列的首個特殊位置、變體及組號。重建另比較舊列、原因、保留的輸入及結果列 |
| `channel-ranks.tsv` 24、`channel-slots.tsv` 18 | 排序鍵、是否納入比較、單鍵結果；畫面格號從 1 起，分列遮罩、開關、圖示插入點、四個 BML 子序及目的矩形 |
| `channel-writes.tsv` 144、`channel-tests.tsv` 22 | 八組逐格操作的測試、查找與方法呼叫 VA、實參及子序。代入兩串值，分開列加總後的標記與逐筆圖示候選 |
| `base-files.tsv` 172、`face-bases.tsv` 104 | 數字基底檔名、code 0 預測、分支與非空引用；依 FaceID 試 c 檔，列異包及後綴候選 |
| `part-choices.tsv` 46,705、`part-channels.tsv` 94 | BML 命中的 9,341 碼 × type 1…5，不以圖示篩選。`source + usedIndex` 接 `item-objects`；另列檔內值的分布、同值格號及排序結果 |
| `pixel-tests.tsv` 48、`layer-tests.tsv` 12 | 兩種字寬的自造底色、上層、暫存權重及精確對照。多件代入另列供圖順序、模型槽及全成功時的合成次數 |
| `uniform-calls.tsv` 20、`uniform-digits.tsv` 10、`uniform-tests.tsv` 208 | `90D0A0` 直接呼叫與 C 行候選、來源格的兩份跳表；第一步條件、第二步選圖、號碼及來源與目的起點 |
| `appearance-cases.tsv` 204、`appearance-parts.tsv` 932、`appearance-planes.tsv` 612 | 202 次 c 基底加 2 次 d 對照。`key + base` 接各列的分支及路徑數、各型的模型和貼圖槽；`readsIfAll / callsIfAll` 限三種 skin 且假設載入均成功 |
| `sound-sites.tsv` 26、`sound-faces.tsv` 214 | 按 `event + arm` 查 PE 呼叫、C 行及舊六行法的鍵；按 `event + face + group` 查動態拼名、首末清單命中與 `INGAMESOUND` |
| `sound-tests.tsv` 1,512、`sound-cases.tsv` 404 | 事件、設定 byte、組、角色型及名字的分支試算；另按出場 `key + event` 列兩個事件的候選鍵和節點，不是播放紀錄 |
| `select-reads.tsv` 19、`select-cases.tsv` 14、`select-window.tsv` 40 | Channel `6100` 每個讀點到 S、D 與中心 U 的欄位；依首、第四值算進度與建模點。從空表填鍵，另存左右一次的檢查鍵、是否另問與刷新後中左右 |
| `select-dummy.tsv` 5、`select-motions.tsv` 16 | 型 2 占位基底和四對常數的品名、檔、分支與槽；兩個固定名和 14 個 Type 1 臉，137 保留兩個比較 VA |
| `create-init.tsv` 11、`create-gates.tsv` 16 | 初始化函式對 11 欄的寫序與比較點；6135 第三值和前次值的門檻試算，不是啟動後快照 |
| `create-channel.tsv` 21、`create-popup.tsv` 11 | 選角按鈕名稱與前綴、子序、條件位移與槽位呼叫；6206 首值另對 30 的模式、定名面板、載入點 |
| `create-layers.tsv` 8、`create-menu.tsv` 42、`create-bridges.tsv` 7 | 八個工廠各四個虛表槽。30、31 的比較、組、共用寫入與目標頁；確認分支另按 `selector` 查 |
| `normal-buttons.tsv` 14、`normal-labels.tsv` 22 | 一般兩頁的按鈕、比較、箭頭呼叫及首值；角色型、膚色、風格的跳表、推鍵 VA、文字行和 c 檔的型 |
| `normal-skins.tsv` 164、`normal-types.tsv` 90、`normal-arrows.tsv` 114 | 膚色先讀位移與回繞後提案；改型時改碼與否及模型分支；身高與風格的上下界和一步結果 |
| `special-fields.tsv` 16、`special-transfer.tsv` 6 | 隊與角色的輸入位移、記憶體位移、步長；另按 `commandOffset` 查 10 → 11 本機 161 B 複製 |
| `special-select.tsv` 10、`special-window.tsv` 76、`special-first.tsv` 10 | 點列和確認的兩道判斷；捲動前後相對與絕對索引、重問；組 1、15 對同一狀態序列的初次查詢 |
| `special-layout.tsv` 8、`special-cards.tsv` 47、`special-teams.tsv` 39 | 版位、按鈕與矩形，按 `pack + face` 對名字、台版列、c 型和實見 LV；隊名與兩種圖示另表 |
| `special-paint.tsv` 1,488 | 186 組名字與等級各試八種狀態，主圖、第二張及命中結果。空白是分支沒問，不是缺檔 |
| `special-controls.tsv` 28、`special-labels.tsv` 17、`special-positions.tsv` 160 | 特殊第二頁的兩份實檔、參數、設定點及點擊比較；文字與位置清單分開。`child` 和 `compareVA` 可各自為空 |
| `special-options.tsv` 104、`special-styles.tsv` 302 | FaceID、角色名、卡包、基底型、兩個選值與按鈕參數；風格逐索引和方向試算，非可用名單 |
| `create-names.tsv` 52、`create-normal.tsv` 96、`create-special.tsv` 72 | 輸入框與長度判斷、組 15 確認；一般頁標記與特殊頁條件、分流、尾段模式及來源欄 |
| `create-callbacks.tsv` 4、`create-calls.tsv` 15 | 兩層的 ItemPopup 登記與 OK 回呼；6201、8036、8043 送點、首值、寬度與用途，`callVA` 接 `send` |
| `create-replies.tsv` 18、`create-status.tsv` 29、`create-unlabeled.tsv` 8 | 9、11 依首值讀的分支與長度例、結果比較、切頁與提示；8319 的獨立區塊與八個複製點 |
| `pcbang-radio.tsv` 12、`pcbang-show.tsv` 62 | 網咖兩組索引、同矩形另一鍵、徽章與位置；初始、等級和位置後對元件的 +36 呼叫 |
| `pcbang-flow.tsv` 8、`pcbang-labels.tsv` 8 | 按方向、ID 查入口與用途；依條件查網咖代稱、姓名及結果文字行 |
| `showroom-types.tsv` 5、`showroom-files.tsv` 77 | 原 script 路徑和另一條型表；清單、連號、旗標各檔次與缺口，依 `destVA` 查合入成員，不靠檔名猜 |
| `showroom-faces.tsv` 104、`showroom-tests.tsv` 565 | 特殊臉的卡、模型型、Type 0 的選名與同名段；一般 9 值與特殊 104 臉各試五型，分路保留末筆候選 |
| `slot-titles.tsv` 54、`slot-focus.tsv` 18、`slot-buttons.tsv` 8 | 三個畫面各 18 格的名稱、跳表與外層條件；ItemShop 的焦點座標、遮罩和按鈕分支試算 |
| `slot-names.tsv` 11,160、`hair-types.tsv` 10,392 | 依 `id` 查後備品名各次嘗試、選包、預測路徑、檔況、圖示和角色分支數；有 1 或 512 位的實列按 `id + type` 查 `normal / fskin` 與引用缺口 |
| `face-branches.tsv` 112、`hair-tests.tsv` 11 | 有 c 且有該型的第一個物件、貼圖尺寸與引用統計；單件和基底配對的自用圖、供圖槽與條件合成次數，含 `hair-types` 以外的 `2113861` 對照 |
| `channel-vector.tsv` 12、`channel-profile.tsv` 8 | C+6124 向量的指令與用途；用 `read6100 / read6011` 接選角明細、大廳角色讀點，核對共用位置和畫面讀取 |
| `channel-buttons.tsv` 2、`channel-digits.tsv` 9、`channel-titles.tsv` 200 | 多人兩鍵的氣泡、條件與工廠；七格選角數字的逐次呼叫和末值；稱號原檔及可由十進位組出的參數 |
| `channel-paths.tsv` 6、`channel-reads.tsv` 37 | `6007 / 9195 / 9181` 各層的接收、測試和轉交。按 `factory + index` 查每個複製點、輸入與暫存位置、列位移 |
| `channel-rows.tsv` 12、`channel-bars.tsv` 18、`channel-order.tsv` 12 | 三個畫面各四格，按 `source + 子號` 接實檔；分支的比例、乘數與一步條長。63 另按有號排序值列原序、畫序和兩個關閉圖條件 |
| `channel-tabs.tsv` 7、`channel-open.tsv` 15 | `factory + page` 對 normal、說明圖、切頁值、刷新值與首值比較；開窗按 `function + G4248` 查各項要求和假設比對 |
| `channel-controls.tsv` 33、`channel-scroll.tsv` 48 | 三個畫面的名稱比較與子項，含前綴命中和未見鍵；視窗 4 的捲動例、限制後首末列序 |
| `channel-picks.tsv` 14、`channel-15402.tsv` 441 | 依工廠、選鍵尾號查索引和可能到達的送點；工廠 51 的格號、名稱、等級、兩個列欄與首值分支 |
| `channel-tournament.tsv` 40、`channel-messages.tsv` 8 | `600D40` 四個狀態值的第一個相符分支、命令和存名條件；另以 `pushVA` 接文字鍵、表行和實字 |
| `channel-results.tsv` 95、`channel-switch.tsv` 76、`channel-popups.tsv` 6 | `6009 / 9185 / 9199` 按 `id + scope + first` 查本支讀點與進度；兩份跳表含預設臂，另列各層的提示文字 |
| `lobby-reads.tsv` 77、`lobby-list-modes.tsv` 37 | Lobby 的 `3002` 和三個畫面的 `8002`，按 `id + scope + index` 查實體點、列位移和步長。分支 0 另查改值前後及可選頁欄 |
| `lobby-lengths.tsv` 41、`lobby-team-values.tsv` 27 | Lobby 列表分支 1…5 的複製次數、讀取量與 `indices`，含入口即停；五對短值的 A 欄在兩次改寫後的值 |
| `lobby-flags.tsv` 12、`lobby-updates.tsv` 12 | 初始化寫序和此處使用位置；三表的鍵、筆數欄、頁欄、補位呼叫與重畫點。`1/2` 是共用分支 |
| `lobby-traces.tsv` 68、`lobby-echo.tsv` 4 | 以 `example + step` 看覆寫、插入、刪尾、置空與補位後的節點；四處同鍵更新連到 18 的本機命令 3 |
| `lobby-panel.tsv` 74、`lobby-controls.tsv` 24 | Classic 和 ShowTime 各 37 個元件，`source + child` 回查台版目的格，`lookupVA` 接群組查找；事件另按虛表槽和 `compareVA` 查 |
| `lobby-icons.tsv` 53、`lobby-targets.tsv` 130 | 兩份 BML 共同的圖號、來源矩形、人工圖字和 PNG 雜湊；八個元件的逐格座標，`child=13` 的索引為 `6×slot+col` |
| `lobby-placement.tsv` 60、`lobby-cells.tsv` 54 | 三支畫列的節點序、計數、候選格和跳過原因。逐格寫序用 `example + col`，末次要求不代表有圖 |
| `lobby-status.tsv` 30、`lobby-art.tsv` 84 | 單選開關、狀態圖與文字；普通和隊伍的觀戰圖條件、隊伍模式圖。圖文名稱接 `lobby-icons` |
| `lobby-callers.tsv` 65、`lobby-queries.tsv` 206、`lobby-query-sites.tsv` 28 | 四個函式的上游呼叫和 C 行候選；依模式、方向、首尾鍵查送值及省略欄；`sendVA + index` 查分支合併前的複製點 |
| `lobby-tail.tsv` 120、`lobby-counts.tsv` 3 | 列表 switch 之後的開關、模式入參與數量查詢。另列 `3450 / 3460` 和 `3451 / 3461` 收讀點、數量欄和頁欄 |
| `lobby-pages.tsv` 70、`lobby-wheel.tsv` 13 | `trigger` 分捲軸和前後鍵，游標、原頁及送入方向分列。另按符合條件的事件序號追六步計數 |
| `lobby-setters.tsv` 134、`lobby-buttons.tsv` 129 | 兩個函式對 +32、+36 的逐次呼叫；代入 t、m、a 和共用欄，比最後參數、未寫成員及兩份實檔有面積的鍵 |
| `lobby-setup.tsv` 10、`lobby-views.tsv` 21 | `G+4764` 和前次狀態的組合。分 v41、v13、8281、3008 和 8006 查單選、頁、模式及方向；`callVA` 接 `lobby-callers` |
| `lobby-toggles.tsv` 22、`lobby-refresh.tsv` 16 | 查看全部、待機與條件式篩選的呼叫；比較點擊更新、v50 和只補位，空欄不代表呼叫參數 0 |
| `lobby-events.tsv` 5、`lobby-menu.tsv` 6 | `msg` 是十六進位滑鼠訊息，接單選鈕和畫面虛槽。工廠 29 依 `kind + id` 查選單、圖字、本機命令與 Lobby 末端 |
| `lobby-join-sites.tsv` 31、`lobby-inspect.tsv` 5 | 八處送點逐欄保留 `keyTest`、C 分支行和來源；`6045` 轉給 18 後再按命令 1 的 `index` 看三欄與每筆兩欄 |
| `lobby-pick.tsv` 42、`lobby-enter.tsv` 60 | `tab + mode + slot` 比兩種畫法、參加和檢查的鍵；狀態、第二字串與指標檢查下的單選、狀態圖與去向 |
| `lobby-double.tsv` 60、`lobby-team.tsv` 38、`lobby-prompts.tsv` 4 | 雙擊先查圖項；`706E70 / 7070F0` 各自的狀態、所屬比較、模式寫入與結果；兩個球隊提示按推鍵點查 |
| `lobby-quick-edges.tsv` 18、`lobby-quick.tsv` 420 | 八個不靠選框的按鈕與呼叫點。五鍵的設定、改首 byte、讀值、條件式長度與 Room 另存的兩個值，`mark756` 指有無寫 1 |
| `lobby-create.tsv` 24、`lobby-notices.tsv` 18、`lobby-7100.tsv` 30 | 開房、組隊給 18 的參數；給 19 的呼叫、清旗與實際寫入分開。`7100` 另按 `scope + first + second` 查三層分支 |
| `lobby-numbers.tsv` 105、`lobby-lookup.tsv` 29 | #16 入場的 ASCII 輸入、前四碼及清除分支；Lobby `7108` 的複製點、輸入步長和本機步長 |
| `lobby-details.tsv` 357、`lobby-number-text.tsv` 12 | `7108` 的首、次值與人數、等級、列狀態和第二字串。`indices` 接 `lobby-lookup.index`；按鈕和兩類細節的提示鍵及原文 |
| `room-entry.tsv` 7、`room-mode-sites.tsv` 25、`room-queue.tsv` 3 | Lobby 進房支、模式相對提交的先後、25 個設值點與三個 Interface 命令；`modeCall` 空要保留舊值的可能 |
| `room-bootstrap.tsv` 20、`room-queries.tsv` 20、`room-refresh.tsv` 7 | 依 M、標籤和旗看 v41 的面板、版型與送序。`callVAs` 逐項接 `callVA`，與留在房內重查分開 |
| `room-settings.tsv` 43、`room-settings-sizes.tsv` 9 | `4010 / 8024 / 6033` 的複製順序與 `base + offset`，輸入步長不必等於目的步長。後表列 4010 與 8024 的總量 |
| `room-settings-layout.tsv` 18、`room-types.tsv` 80、`room-labels.tsv` 10 | 兩次版型選擇、設定和重畫對房型的先後寫入、房型文字的鍵值與表行 |
| `room-6017.tsv` 38、`room-log-fields.tsv` 18、`room-6017-sizes.tsv` 8 | 依操作、名字命中選 `arm` 與共用欄，查 `R` 的日誌欄名。2 的 27 B 和 43 B 是兩條分支 |
| `room-6030.tsv` 19、`room-6030-sizes.tsv` 15 | `region` 查逐人取值、14 項能力和末對。物件齊全時用 `n` 人、`m` 對查各段和總量 |
| `room-members.tsv` 10、`room-member-ops.tsv` 5、`room-mark-example.tsv` 8 | 查名和計數的方法、五種操作、含初始值的八列串列狀態。按 `step` 比 `count0 / count1` 與剩餘節點 |
| `room-team-flag.tsv` 72、`room-roster-tail.tsv` 6 | S+1632 的條件含標記節點，另列 6017 尾端的呼叫、條件與送點 |
| `room-slot-rules.tsv` 68、`room-slot-members.tsv` 13、`room-slots.tsv` 230 | `mode + layout4760 + team` 決定槽號或順序。五份名單、五組設定逐格比名字、補隊、等待圖和畫框 |
| `room-frames.tsv` 10、`room-poses.tsv` 20 | 寬版角色框座標的立即數與呼叫點。姿勢按函式、模式與槽號或格號對回字串 |
| `room-groups.tsv` 16、`room-targets.tsv` 132、`room-icons.tsv` 49 | TWN 與 FreeCourt 的 BML 組、綁定及位置，`source + child + cell` 查目標，改帶 `image` 查圖裁、人工圖字與雜湊 |
| `room-badges.tsv` 180、`room-position-cases.tsv` 64、`room-positions.tsv` 204 | `chief` 圖和隊長圖分列；`6186 / 8024` 的兩張跳表與 `829260` 的位置圖。輸入相同不表示欄位相同 |
| `room-combos.tsv` 5、`room-dropdowns.tsv` 4、`room-dropdown.tsv` 20 | 五個位置鍵的尾碼、兩個下拉類型和兩組版面。以 `source + child` 查 `commandValue`、按鈕圖字與實際比較值 |
| `room-combo-fields.tsv` 25、`room-position-choice.tsv` 88 | `localCell + cell` 分本機格、掃到的格、點下的格。依舊值和新值看 `6185 / 4005` 的呼叫組合 |
| `room-zones.tsv` 16、`room-right-click.tsv` 120、`room-menu.tsv` 3、`room-notices.tsv` 4 | 右鍵選區、角色與忙碌條件、選單圖字到命令 2 的參數、提示鍵與文案行 |
| `room-chief.tsv` 6、`room-confirm.tsv` 2、`room-dismiss.tsv` 10 | `6131…6134` 及 `4005 / 4006` 的方向、畫面、讀寫點。確認參數分設定與出現時，退房另查同名與 M |
| `room-6199.tsv` 6、`room-wait-ops.tsv` 12、`room-wait.tsv` 6、`room-wait-cache.tsv` 6 | 名字和旗的取值點、即時與暫存套用。對照同格連寫、整房旗，以及兩次追加後 `count7308` 和實際套用的前段 |
| `room-button-kinds.tsv` 2、`room-mouse.tsv` 2、`room-buttons.tsv` 21 | normal、anim 的虛表和放開處理；兩個滑鼠訊息、按鈕面積與名稱比較，分 v10、v11 查 |
| `room-flags.tsv` 10、`room-reset-sites.tsv` 24、`room-setters.tsv` 81、`room-gates.tsv` 38 | 初始化末值、`831840` 的 24 個呼叫、81 個 v8/v9 寫點和 38 組條件。依 `blocks` 查最後啟用、顯示與未寫 |
| `room-ready-panel.tsv` 10、`room-ready-local.tsv` 24、`room-button-writes.tsv` 80 | Ready 的格圖和兩次清圖位置；6017 同名時寫 S+1852 的條件。另按函式和 `block` 查重設以外的五鍵寫入 |
| `room-ready-members.tsv` 72、`room-ready.tsv` 18 | 以 `sample` 接四人的格序、標記、狀態。分未標人數、計入格、要求顯示格與後改鍵，再比 `after142` |
| `room-actions.tsv` 15、`room-change.tsv` 96、`room-action-popups.tsv` 8 | 點擊或命令的上游與實際送點，換隊的本機門檻與對側人數，確認視窗的文字鍵、命令與參數設定點 |
| `room-cancel.tsv` 9、`room-back.tsv` 20 | 取消隊伍賽、回大廳兩鍵。按模式與旗分立即送、先提案、非零再走的路 |
| `room-arrows.tsv` 14、`room-players.tsv` 32、`room-option3.tsv` 8 | 四排箭頭在兩版面的範圍與呼叫；人數依 `sample + direction` 看送值，第三選項另按 `current4768` 環繞 |
| `room-option-reads.tsv` 4、`room-8711.tsv` 7 | 四種選項的讀點。標籤再查跳表、房型寫入與版型，`write4748` 不是 `write4740` |
| `room-practice-panel.tsv` 6、`room-practice-labels.tsv` 7、`room-practice-keys.tsv` 96 | FreeCourt 對 time_score 的同座標鍵、文字鍵與表行、`833E60` 呼叫列和四鍵末值 |
| `room-practice.tsv` 108、`room-8805.tsv` 3 | 方向、建議方法與細項、原存值和 `8804`；收件的三個 v36 讀者以 `route` 分開 |
| `room-counter.tsv` 9、`room-counter-close.tsv` 7、`room-counter5.tsv` 14 | `7025` 的兩欄、文字與音效參數。分次值查命令 3 的可能對象與次值 5 的按鈕寫入 |
| `room-auto.tsv` 10、`room-resume.tsv` 72 | v50 的兩次單精度累加、過門檻前後的旗與 `start6022 / writeStart8`，後者只是要求啟用 |
| `room-replies.tsv` 4、`room-reply-text.tsv` 17 | 四個 ID 的三個讀者，`keyVA` 對文案行與實字，不按同字去重 |
| `room-start-values.tsv` 24、`room-returns.tsv` 18 | `6025 / 8070` 首值與 M 對復原、Loading 命令、提示次數與切層；分 `path` 比較非零分支與 6047 對各鍵的末次要求 |
| `room-6076.tsv` 10、`room-loading-flags.tsv` 3、`room-loading-sites.tsv` 23 | 6076 的 I+4812 與加層條件、三個載入開關的寫序、23 個 `loadVA` 的模板與命中數 |
| `room-loading-switch.tsv` 22、`room-loading.tsv` 11 | `key + field4760` 對數字表與模板，另按 `case` 查先後載入、活動、亂數候選及退出值 |
| `room-progress-panels.tsv` 19、`room-progress-digits.tsv` 11 | 19 份定義的圖源數、目標數與文字格數。用 `image` 對空格與 0…9 的裁圖、圖字、PNG 雜湊 |
| `room-progress.tsv` 101、`room-progress-text.tsv` 2 | 轉整後 0…100 的百、十、個位圖號和 `7303` 條件。第二欄 `second` 另查文字鍵 |
| `room-7304.tsv` 5、`room-progress-rows.tsv` 128 | Loading 命令 3 的逐步名單更新與重畫。存值 30 另分兩版、房型、旗與同名 short 比文字和格號 |
| `room-loading-phases.tsv` 4、`room-loading-checks.tsv` 8、`room-notify.tsv` 40 | 第一段的 Logic、Render 和 UI 查找，兩次 249 比較，`target + command` 查各房型去向和直接送件 |
| `room-loading-end.tsv` 32、`room-loading-remove.tsv` 4 | 後段的優先順序、移除／直呼 62／9210。按 `before` 查命中、v42、壓縮後的列和 v54 對象 |
| `room-6031.tsv` 3、`room-handoff-requests.tsv` 12、`room-handoff.tsv` 11 | 三個 `6031` 寫者和 VS 的續讀；命令 0 的兩個實作、直呼 62 對 Room 的同房型命令序 |
| `room-layer-registry.tsv` 11、`room-layer-queues.tsv` 3 | 四種 `map` 的鍵、建構與虛槽，三條命令列、處理器與實際層容量 |
| `room-layer-requests.tsv` 9、`room-layers.tsv` 7 | `818590` 的提交點，按空間與物件條件比 `processOrder` 和實際可到的進入呼叫 |
| `room-32112.tsv` 9、`room-host.tsv` 8 | 九個取值點。首欄是否相同、第二欄、原 S+1644 分開，另列若轉到切層會選的 Logic |
| `room-start-selectors.tsv` 12、`room-start-modes.tsv` 64 | Q 寫入函式的 12 處直接呼叫，開局重算的旗和版型、寫值與後續呼叫。未寫不當零 |
| `room-6024.tsv` 3、`room-transition.tsv` 9 | Logic 1、2、3 的 v1 與 v13，依 `atV13` 和重讀 Q 等條件對 6024、32117，不當作開賽次序 |
| `opening-groups.tsv` 7、`opening-fields.tsv` 11 | 7 個場景型別和兩段取表位置，11 個解析鍵與推入字串的 VA |
| `opening-scenes.tsv` 48、`opening-camera.tsv` 48 | 清單實列、原名 BML 或同主檔名 XML、反相與雜湊；每個 cut 的時間、CAM 路徑、段名、樣本數及角色數 |
| `opening-actors.tsv` 208、`opening-bindings.tsv` 148 | 依角色索引查動畫、槽、球旗和兩種 SAP 清單。另給兩份名單，按列舉順序查誰會被放到該槽 |
| `opening-substitutions.tsv` 18、`opening-motions.tsv` 376 | 依名稱片段和 +889 查替換 Type，接特殊角色的 Face、原始列和同名段。聲音 Type 另列 |
| `opening-selectors.tsv` 3、`opening-seeds.tsv` 14 | 兩筆 7018、一筆 7019 的讀取者和 14 處 `5D75F0`，分原輸入與排程鍵 |
| `opening-7018.tsv` 54、`opening-ai.tsv` 75、`opening-7019.tsv` 192、`opening-next.tsv` 184 | 依入口、版型、人數、隊與結果比較估時和續播。看 `requiresXML`，`prior980` 與 `after980` 是接續條件 |
| `opening-calls.tsv` 37、`opening-entry.tsv` 242、`opening-ticks.tsv` 22 | 場景直呼點、v13 站位和出口；`sample + step` 查換 cut、等待鏡頭、停和續播 |
| `opening-view.tsv` 8、`opening-end.tsv` 96 | 結束時的視角分支與常數寫入，依舊型和兩旗查 v12 的階段、命令及球呼叫 |
| `opening-ui.tsv` 3、`opening-ui7.tsv` 360、`opening-cues.tsv` 2、`opening-count.tsv` 2 | UI5 的 2、7、8；`flag257` 和首 byte 決定讀量，另有兩處文字及同一 album 的兩個檔案 |
| `opening-team.tsv` 12、`opening-teamtime.tsv` 40 | 6030 的 m 對圖號、子格與矩形；依加後時間列開關要求順序和數字實際寫格 |
| `opening-roster.tsv` 14、`opening-identities.tsv` 16、`opening-objects.tsv` 3 | `R → P → C` 的欄位來源、管理物件兩份參照和 P 所指物件的建構及使用 |
| `opening-6026.tsv` 4、`opening-keys.tsv` 2、`opening-sequence.tsv` 8、`opening-swaps.tsv` 40 | 主線兩欄、記錄與 6708 的人選來源。按鍵看 `prior960 / after960`，再入不一定是交換 |
| `opening-jump-sites.tsv` 4、`opening-constants.tsv` 92、`opening-vectors.tsv` 80 | 跳球站位四處直呼、92 組 PE/C 三分量初值和各鍵對、旗與位移下的球員向量 |
| `opening-6707.tsv` 27、`opening-formation.tsv` 32、`opening-placement.tsv` 36、`opening-character.tsv` 4 | 24 個浮點數的順序，v50、v68 先後和實參；六種定位例與首參數對球、角色的影響 |
| `opening-flags.tsv` 9、`opening-handoff.tsv` 16、`opening-wait-calls.tsv` 20 | 開場全域旗初始化與使用點，Game.v1 呼叫和交付分支，等待路徑的直呼索引 |
| `opening-6704.tsv` 10、`opening-announcements.tsv` 144、`opening-thresholds.tsv` 128、`opening-counter.tsv` 48 | 通常與額外建構點、3 或 22 B、H+228 門檻。分開看 6704、6632、6705 哪些條件有寫 |
| `opening-host-entry.tsv` 8、`opening-wait2.tsv` 192、`opening-wait4.tsv` 48 | H+224 非零的三個階段選擇；累加、大於 1、扣到零、休息與收尾，列給定值更新一次的結果 |
| `opening-sync.tsv` 30、`opening-steps.tsv` 219 | 兩邊更新的輪數比較，`sample` 以 `H252/dt` 表示，保留四個值的前後狀態與本輪呼叫 |
| `opening-timeout.tsv` 8、`opening-relax.tsv` 9、`opening-rest.tsv` 33、`opening-f8.tsv` 18 | 主線和場上的暫停讀寫者、UI5 命令 45…48、H+248 的三種人數例及 F8 送點 |
| `opening-4132.tsv` 16、`opening-relax-rows.tsv` 4、`opening-relax-view.tsv` 60 | 原指標重讀，按 n 算起點與總量。兩隊姓名與五欄數字，分讀值、轉字與清空的呼叫 |
| `opening-countdown.tsv` 8、`opening-relax-digits.tsv` 20 | 25 秒的整數更新與兩格數字圖集；分 t=25、26 和舊值 |
| `opening-6602.tsv` 12、`opening-clock.tsv` 12、`opening-cutover.tsv` 120 | 三個 v94 的四欄、首欄鐘值及 UI5 數字。舊型、指標與兩旗控制是否先停片和命令順序 |
| `opening-effects.tsv` 5、`opening-launch.tsv` 30、`opening-starter.tsv` 8 | 效果鍵與檔名、第四欄和實際速度、M+104／140 的選擇及 L+840 提早清除 |
| `opening-7065.tsv` 64、`opening-side.tsv` 80、`opening-early.tsv` 24 | 三十或六十秒比較，+997 的起值、提早結束與 `4C8F20` 倍率，均是局部條件 |
| `opening-samples.tsv` 19、`opening-rate.tsv` 160 | 第五、六百零五次與獨立的邊界比較。比值、設定、+1012 起值決定要求哪個呼叫 |
| `opening-toss-calls.tsv` 21、`opening-toss-vt.tsv` 3、`opening-entrances.tsv` 108 | 兩路 `4C8580`、三張角色虛表、S9 與球及角色狀態。`accepted` 不保證有呼叫 |
| `opening-inputs.tsv` 16、`opening-access.tsv` 122、`opening-directions.tsv` 18 | v85 的 11 和 20、兩個控制資格測試、v83 的優先方向與無命中餘數 |
| `opening-reach-calls.tsv` 4、`opening-reach-state.tsv` 16、`opening-reach.tsv` 35、`opening-x.tsv` 9 | 兩個公式的實參、寫 17 後的分支、五項幾何判斷與兩側不對稱的等號 |
| `opening-angle-map.tsv` 96、`opening-angle.tsv` 96、`opening-turn.tsv` 1,152 | 方向與視角的 PE 跳表、逐寫點的 C 賦值和角度、條件回查。`piOver4` 空白不當成零 |
| `opening-tip.tsv` 24、`opening-tip-clips.tsv` 8、`opening-tip-prediction.tsv` 24 | `17:n`、速度、M/F 段的四個事件秒、Q 與扣回時間；以球的時間算兩個取樣點 |
| `opening-touch-calls.tsv` 8、`opening-1017.tsv` 14、`opening-touch.tsv` 64 | 1017 的來源、佇列位移和補零，Host 逐項重查第 4 欄，分 `input` 和 `output` |
| `opening-touch-time.tsv` 24、`opening-touch-move.tsv` 96、`opening-touch-notices.tsv` 16 | H+92 和 +132 更新；`ORIGIN` 與按 Q 位移，TipIn／TipOut 寫入和排入分開 |
| `opening-control-calls.tsv` 8、`opening-control.tsv` 432、`opening-1244.tsv` 3、`opening-award.tsv` 120 | 前碼及兩個隊別決定 `A17310` 的局部旗，另有三條路能到 1244 與條件式 7029 |
| `opening-resets.tsv` 17、`opening-reset-fields.tsv` 12、`opening-reset-compare.tsv` 216 | 兩種復位的首碼、虛槽、互斥讀寫和末欄，按比分、旗及 P+32 查逐人量 |
| `opening-full-side.tsv` 56、`opening-full.tsv` 224、`opening-full-example.tsv` 160、`opening-full-end.tsv` 14 | 6600 查隊、初值與變號，分首參數、移動和 v40 參照，按首碼列尾端命令 |
| `opening-half-pass.tsv` 16、`opening-half-key.tsv` 7、`opening-half-rows.tsv` 46、`opening-half-summary.tsv` 6 | 6601 的 +64 候選、覆寫與回查；六組名單逐人計數、組序、選中旗和前綴加總 |
| `opening-spots.tsv` 40、`opening-spot-plan.tsv` 240、`opening-spot-rows.tsv` 56 | 39 組常數到 40 個條件、版型與重排、依 Host 的組序查 C.v68 與 L+920 |
| `opening-return-gates.tsv` 3、`opening-return-copy.tsv` 32、`opening-return-angle.tsv` 12 | 三個讀者 +957 的入口檢查、Game 第二次列舉的 32 個抄點及角度存值 |
| `opening-return-size.tsv` 90、`opening-return.tsv` 135 | 兩次列舉長度、送 Render 的命令 2、UI5 命令尾、查 1245 和轉向條件 |
| `opening-render-dispatch.tsv` 4、`opening-render-fields.tsv` 7、`opening-render-people.tsv` 36、`opening-render-hold.tsv` 2 | Render 1 的讀者、逐人角度與同隊旗，`attach1812 / last1812` 分本次和累計；直接取名與場上同名段對照 |
| `passing-bindings.tsv` 25、`passing-keys.tsv` 14、`passing-down.tsv` 4、`passing-window.tsv` 48 | 從 25 對設定格追預設值、文字、按下和放開；S 的 0.2 秒在按下和更新時各比一次 |
| `passing-cursors.tsv` 4、`passing-marks.tsv` 8 | 指定號、角色欄、UI5 鍵、圖號。兩版各四塊裁切，附來源、矩形、透明度統計與雜湊 |
| `passing-lists.tsv` 30、`passing-refresh.tsv` 12 | 按名單逐人寫四格與六輪更新；分進出持球、有無技能、保留舊值、清格及交畫面 |
| `passing-order.tsv` 42、`passing-wrappers.tsv` 4 | 三張角色表在兩種 K 條件下的直呼次序；四個指定號的讀技能、傳參和消耗點 |
| `passing-allowed.tsv` 34、`passing-extras.tsv` 14、`passing-gates.tsv` 13 | 動作組、號的直接比較與額外允許值。另按情境查是否消耗、在哪裡停 |
| `passing-relations.tsv` 320、`passing-candidates.tsv` 1,034 | 隊、鍵與本機身分的兩個判斷；動作組、號和另一旗分別對到兩種選人資格 |
| `passing-choices.tsv` 10、`passing-select.tsv` 80、`passing-kind.tsv` 64 | 依候選順序累計朝向、近、遠三個鍵。S32、44、43 與方向的條件例，另查自動路徑的型 |
| `passing-config.tsv` 9、`passing-routes.tsv` 21、`passing-ranges.tsv` 144 | `LogicEdit.bml` 的九個設定讀點、四支距離分流與各切點兩側的相鄰單精度值 |
| `passing-flags.tsv` 16、`passing-upgrades.tsv` 8 | 技能槽、段內位元、P 的位移和商店文字；S54…56 的連續條件與另一設定分支 |
| `passing-tests.tsv` 140、`passing-types.tsv` 64、`passing-guards.tsv` 840、`passing-flash.tsv` 400 | 奇偶兩臂端點、型 2／3／7，三軸距離、角度、方向、區域與額外的 5…12 測試 |
| `passing-intercept-calls.tsv` 16、`passing-widths.tsv` 72、`passing-corridor.tsv` 30、`passing-intercept.tsv` 9 | 攔截判斷的直呼、候選寬度、垂距與 K1 特例；依 `sample + index` 查還會不會找下一人 |
| `passing-weight-calls.tsv` 6、`passing-weight.tsv` 256、`passing-margin.tsv` 96、`passing-thresholds.tsv` 5 | 六個權重函式的來源和局部代值。分開看門檻與回值，再依比分與舊旗試連續五次比較 |
| `passing-distance.tsv` 18、`passing-time.tsv` 270、`passing-length.tsv` 42 | 18 個查距點與浮點暫存，分換鍵、原鍵和特別速度算 T；三軸距離另供結果分支 |
| `passing-outcome-stores.tsv` 23、`passing-loss.tsv` 112 | 結果欄寫入位置、負值和後續重讀。`local` 是區域值，不從目前欄值回推 |
| `passing-pressure.tsv` 150、`passing-quotients.tsv` 108、`passing-local.tsv` 57 | 原目標附近的覆寫、K1 整數除法、暫寫和實傳的差別。末表帶 `test3` 比 `temp1680 / arg5` |
| `passing-switches.tsv` 64、`passing-pairs.tsv` 90、`passing-defs.tsv` 389、`passing-launches.tsv` 4 | 16 個跳表，90 處傳球呼叫與查出、查入點；按使用點及槽列出變數來源，依函式小計 |
| `passing-direction.tsv` 30、`passing-turn.tsv` 27、`passing-near.tsv` 232、`passing-pivot.tsv` 58 | 角和符號決定 case，環狀角差算 W。兩個近支 232 組代入及型 7 額外判斷 |
| `passing-distant.tsv` 284、`passing-long-tests.tsv` 29、`passing-renumber.tsv` 18 | 遠支 284 組，依 `step` 追先後測試，18 處查時號與動作號不同的選名對照 |
| `passing-clips.tsv` 104、`passing-deltas.tsv` 146、`passing-timing.tsv` 192 | 查出、入的事件位移與原值，按檔與段看 146 組時間差，再接到 192 筆呼叫組合 |
| `passing-six.tsv` 24、`passing-choice.tsv` 4、`passing-example.tsv` 10 | 六人座標、逐人比較，按情境查第一次選鍵、最後目標、方向、實參及 M／F 時間。2.7 只代式 |
| `passing-6835.tsv` 6、`passing-cells.tsv` 28、`passing-groups.tsv` 6 | 主線六處分派、四支按名讀者的圈層與讀點，依人數、命中、組與項數算長度 |
| `passing-matrix.tsv` 140、`passing-modifiers.tsv` 14、`passing-coach.tsv` 10、`passing-effect.tsv` 8 | 20×7 位移、兩格的讀點、教練卡文字旁證；分別改傳者和候選的值，比較鍵、時間及兩份清單 |
| `passing-signal-calls.tsv` 5、`passing-signal.tsv` 32、`passing-balloon.tsv` 72、`passing-balloon-ui.tsv` 10 | 1304、1305 與畫面命令 81。角色計時和 UI 倒數各算一次，另列氣泡的來源與圖元 |
| `passing-special-calls.tsv` 9、`passing-special.tsv` 243、`passing-aim.tsv` 18、`passing-24.tsv` 4 | 改道前後的清旗與距離、瞄準與水平係數、第 24 組兩個號的四段事件和排球位置 |
| `passing-43.tsv` 30、`passing-adjust.tsv` 240 | 待播 43 的比較、跳表和寫號；短支一例是否另加 0.3、重算前後的兩個值 |
| `passing-sender-calls.tsv` 21、`passing-sender.tsv` 273、`passing-steps.tsv` 312 | `516390 / 49DF50` 的直呼點和 273 組傳者實參。依 `id + step` 對每次目標呼叫、暫播與模式 |
| `passing-mode.tsv` 6、`passing-delay.tsv` 48 | `49DF50` 三個模式，按舊 +1828、dt 與 W 查是否套用待播 |
| `passing-receiver-calls.tsv` 3、`passing-lookup.tsv` 54、`passing-receiver.tsv` 447 | 接者計時 `51A3E0` 的三個呼叫點、以動作號查入及待播決策。用傳者 `id` 查決策，部分須再看方向 |
| `passing-pending.tsv` 48、`passing-elapsed.tsv` 60、`passing-play.tsv` 92 | 待播號查段、+1832 與 U 的比較、套用時的方向和本機測試及是否要求 L.v31 |
| `passing-ball-sites.tsv` 7、`passing-award.tsv` 240 | 從兩個通知到排入與消化位置；按 N、旗和階段查排 1、排 2 或略過及持球鍵寫入 |
| `passing-roles.tsv` 48、`passing-sequence.tsv` 31 | 六人逐一改角色欄，另依 `example + frame` 追持球鍵、前鍵、狀態和待處理列 |
| `passing-negative.tsv` 10、`passing-rotation.tsv` 40、`passing-loose.tsv` 5 | N+10 的十格、能否找到傳者與旋轉例。另一支查 N=5…9 的位置來源和取樣碼 |
| `passing-ui.tsv` 4、`passing-timeoff.tsv` 3、`passing-name.tsv` 24、`passing-cast.tsv` 6 | UI5 命令 3、10、11 的兩種分派；提示圖、移除與追加姓名、隊與版型決定的特效座標 |
| `passing-relay.tsv` 6、`passing-host.tsv` 64、`passing-signed.tsv` 256 | 場上 1003／1004／1018 的兩種寬度、Host 逐欄讀寫，1003 第五欄 256 個值的分支 |
| `passing-real.tsv` 10、`passing-precision.tsv` 8 | 短值的零、符號和尾數截斷；六人例的 T、U 讀回與「大於」比較 |
| `passing-layers.tsv` 9、`passing-queue.tsv` 35 | 三層各自的 v63 和 v14。分開列出角色欄、傳值、Q 位移與消化的堆疊位置，含三個補零 |
| `passing-filter.tsv` 384、`passing-enqueue.tsv` 24、`passing-shift.tsv` 24 | 本機鍵判斷與入列前的例外，1003 更早查另一鍵的條件 |
| `passing-history.tsv` 38、`passing-copies.tsv` 32 | 64 B 的角色紀錄與寫入來源，並列三組消化點的實參讀取位置或常數零 |
| `passing-end.tsv` 3、`passing-finish.tsv` 352、`passing-move.tsv` 54 | `AnimEnd` 依當前組分派、角色欄與方向決定的去向，v108 再看 K 與階段 |
| `passing-support.tsv` 16、`passing-cones.tsv` 574、`passing-bonus.tsv` 144 | N=1 時前鍵的讀取者，三軸距離、參考半徑與兩層角度。另按舊 +1780 與本機條件查呼叫 |
| `passing-1035.tsv` 3、`passing-count.tsv` 12 | 三層分派到同一讀者，另列局部計數的條件例。`inc` 不等於結果頁統計 |
| `passing-expiry.tsv` 108、`passing-priority.tsv` 64、`passing-zone.tsv` 6 | 同輪三組計時的先後與嚴格比較，F 技能優先序、2.425 和 6.25 的相鄰值 |
| `passing-drive.tsv` 24、`passing-dribble.tsv` 16、`passing-quick.tsv` 11 | 角度、角色和奇偶到無號 174…177，場上同名段與預覽，消耗 19 後才失敗的例子 |
| `passing-actor.tsv` 13、`passing-banks.tsv` 18 | v78 選名及跳過點，另比對同清單同名時查時間與交播放的候選、回值和有效段 |
| `passing-notices.tsv` 72、`passing-ticks.tsv` 542 | 槽 0 的 72 組例子、542 輪。過渡、跨零剩餘 dt、檔序通知、片尾門；輪數不作跨角色對時 |
| `step-frame.tsv` 8、`step-clock.tsv` 48、`step-visit.tsv` 64 | 從 FrameTask 到邏輯角色、球和已登記的繪圖角色。含毫秒差、縮放與暫停，進 v23 不一定取列 |
| `step-keys.tsv` 10、`step-edges.tsv` 30 | 五對設定格、文字、位移與按放呼叫；原始值和排入的動作號不同 |
| `step-chords.tsv` 64、`step-sequence.tsv` 18 | 四個單向格的 64 種單步，另有保留斜格的按放順序與 v83 當時讀值 |
| `step-dispatch.tsv` 18、`step-phases.tsv` 144 | 方向、斜向與 43 在 Game 及角色層的分派；16 個階段的按下與放開 |
| `step-gates.tsv` 432、`step-space.tsv` 18 | 分開觀察按下與放開條件、43 的清格和另排放開 |
| `step-angle-map.tsv` 96、`step-angle.tsv` 96、`step-heading.tsv` 1,152 | v80 的視角跳表、角度寫點；1,152 組 v79 / v80 寫入差異，空白不是朝向 0 |
| `step-vector.tsv` 8、`step-view.tsv` 72 | 八個角的名義與實算方向；啟始視角查誰、查到什麼隊別 |
| `step-sides.tsv` 826、`step-start.tsv` 336 | 樣式與側別、舊側別為 0 的兩種跑步號和轉去組 33 的條件 |
| `step-stop.tsv` 108、`step-guards.tsv` 720 | 放開時的提案與實寫；一般起步受哪些舊動作、鎖與加速條件限制 |
| `step-handoff.tsv` 16、`step-apply.tsv` 264、`step-defer.tsv` 6 | 片尾交接、v108 的入口和覆寫、延後列的等號與提前套用 |
| `step-owner.tsv` 966、`step-penalty.tsv` 180 | 持球與樣式號不合的修正，換方向時對舊累計的影響 |
| `step-pending.tsv` 512、`step-pivots.tsv` 14 | 配對測試的 256 個輸入，兩張各七格的轉身表及組 33 選名 |
| `step-turn.tsv` 64、`step-turn-limits.tsv` 24 | 八向互轉、22.5° 至半圈的正負兩側及相鄰單精度 |
| `step-rate.tsv` 1,212、`step-history.tsv` 17、`step-enqueue.tsv` 10 | 播放倍率、三個寫者對 64 B 紀錄的填值與交付點；比較 L.v24、v41 和 v48 |
| `step-render.tsv` 4、`step-visual.tsv` 16、`step-ball-link.tsv` 256 | 繪圖分派、延後站姿、同輪兩筆紀錄，以及角色與繪圖球各自的連結寫入 |
| `step-actors.tsv` 123、`step-clips.tsv` 246 | 123 個組號的邏輯與繪圖選名、倍率來源；M / F 各自的首末段和拍球事件 |
| `step-samples.tsv` 5 | 五個拍球聲音的載入位置、音訊格式與被選的鍵 |
| `step-loop.tsv` 96、`step-cycle.tsv` 1,476、`step-replay.tsv` 16 | 96 組循環例、逐次推進與歸零後的子步，重掛同一段時的斜率 |
| `step-geometry.tsv` 8、`step-follow.tsv` 80、`step-character.tsv` 3 | 單位化、角度、位置和轉角追趕量，對照 character.bml 的三個值 |
| `step-order.tsv` 3、`step-schedule.tsv` 48、`step-elapsed.tsv` 768 | 三張角色虛表、分組順序、兩次加秒與末段重讀組號的差別 |
| `step-meter.tsv` 1,792、`step-cap.tsv` 12 | 採樣、累計與本次回值，限幅相等及相鄰單精度 |
| `step-promote.tsv` 3,136 | 旗開後能否改跑步號；不同樣式、例外號、方向和本機判斷 |
| `step-reserve.tsv` 56、`step-boost.tsv` 42 | 建立時讀到的位置、體力與恢復率；啟用後按角色及 T+64 查位移加數 |
| `step-rest.tsv` 24、`step-energy-edges.tsv` 9 | 按住、放開、耗盡和部分恢復；三個嚴格大於 1 的條件 |
| `step-sprint.tsv` 576、`step-command.tsv` 384、`step-dash.tsv` 20 | 方向加 43、命令列只用首筆、手動與自動呼停，以及兩列在不同輪消化的例子 |
| `step-pipeline.tsv` 4、`step-style.tsv` 560 | 四條位移計算路徑，14 種樣式各代 40 個號；樣式號不是跨球員常數 |
| `step-speed.tsv` 512、`step-vector-sum.tsv` 640、`step-height.tsv` 5 | 加數、倍率與 P596 的位置，640 次三軸寫回與高度邊界 |
| `step-rect.tsv` 8、`step-bounds.tsv` 98 | 場地設定的兩個矩形、四角和四邊、相等時是否寫回 |
| `step-skip.tsv` 192、`step-reach.tsv` 48 | 兩種鍵比較、半徑、距參考點 8 兩側及專屬門檻 |
| `step-contact.tsv` 805、`step-push.tsv` 14、`step-spacing.tsv` 6 | 805 組角門與分支、14 處位置計算，退位和分離的高度與重合例 |
| `step-duel-flags.tsv` 3、`step-odds.tsv` 216 | 三個技能槽屬於誰，216 組能力、計時和測試引數 |
| `step-trials.tsv` 720、`step-verdict.tsv` 313、`step-contacts.tsv` 29、`step-hold.tsv` 48 | 720 次比較、313 個結果、29 個直接交付點；C+2248 如何累加及清零 |
| `step-collision-sites.tsv` 24、`step-result.tsv` 72、`step-hit-log.tsv` 132 | 24 處碰撞動作交付、12 個引數的改寫；分人列出 132 次前後組號與先後次序 |
| `step-facing.tsv` 24、`step-release-sites.tsv` 2 | 另一人的位置與角何時改寫，兩個排球 2 的分支逐點對照 |
| `step-loose.tsv` 16、`step-drop.tsv` 28、`step-flag.tsv` 144 | 掉球向量、四個時點、未排球的反例與 B+1342 在兩處的改值 |
| `step-throttle.tsv` 30、`step-key-source.tsv` 12 | 25、30 共用的時間欄、跨球員與換號例；首鍵的來源 |
| `step-1021.tsv` 22、`step-layers.tsv` 3、`step-local.tsv` 24、`step-host.tsv` 92 | 1021 的兩種欄寬、兩處補零、三個邏輯層的本機條件，Host 另看第四欄 |
| `step-consume.tsv` 184、`step-arguments.tsv` 40 | 四處組內分派、25 和 30 的例外；預設支 40 個引數來源 |
| `step-echo.tsv` 60、`step-tilt.tsv` 64 | 讀回號、旗與側別能否重現原動作，角值在消費點有無採用 |
| `step-six.tsv` 6、`step-scan.tsv` 148、`step-walk.tsv` 27 | 六人名單、五條路的逐員比較和 27 步的位移；只列至首次進門 |
| `step-branches.tsv` 25、`step-scene.tsv` 27 | 25 組碰撞替代條件、逐輪的 J、拍球通知、換段和畫面位置 |
| `pick-physics.tsv` 5、`pick-limits.tsv` 12、`pick-space.tsv` 3 | 物理物件、系統取得點、四個邊界參數，三種 K 的球界和角色界 |
| `pick-roots.tsv` 8、`pick-impacts.tsv` 14 | 求根順序、餘秒、小根與大根、14 次撞前與反彈後的速度 |
| `pick-terminal.tsv` 9、`pick-fold.tsv` 36 | 靜止、恰等、零秒碰地、回彈門及 XZ 多次折回 |
| `pick-ball-calls.tsv` 8、`pick-vectors.tsv` 7 | 球更新與撥球查詢的不同呼叫點，七處三軸讀寫 |
| `pick-ground.tsv` 80、`pick-nodes.tsv` 278、`pick-thumps.tsv` 32 | 四組步長、278 筆碰點比較、前界和音效強度的嚴格不等式 |
| `pick-entrances.tsv` 11、`pick-switch.tsv` 6 | 兩個前段呼叫點和組別分派；普通撿球是否可達 |
| `pick-gates.tsv` 384、`pick-filters.tsv` 576 | 階段、介面與角色條件，跑動和卡位的 576 種排除例 |
| `pick-after-hit.tsv` 8 | 4:10 和 29:1 的片尾、方向與下個動作 |
| `pick-w.tsv` 2、`pick-box.tsv` 126 | W 的兩個設定格、動作 14 和進卡位的兩道門 |
| `pick-sector.tsv` 21、`pick-box-step.tsv` 10、`pick-release.tsv` 12 | 卡位的四個角碼、三處選號、位移與放開後回站或起跑 |
| `pick-height-calls.tsv` 14、`pick-height.tsv` 17 | 身高寫入、取餘數、兩個高度帶和先捨入的影響 |
| `pick-normal.tsv` 10、`pick-thresholds.tsv` 18、`pick-choose.tsv` 48 | 普通撿球的十個呼叫、三維距離門、50 測試與五種交付 |
| `pick-press.tsv` 18、`pick-consume.tsv` 144、`pick-taps.tsv` 16 | 七組連續輸入、144 組輪詢與清格、兩次 S 的通知窗 |
| `pick-skills.tsv` 6、`pick-divers.tsv` 720 | 六個技能旗與本支讀點，720 組入口、前置號和當前組號 |
| `pick-dive.tsv` 32、`pick-extent.tsv` 18、`pick-alternate.tsv` 36 | 32 個撲球提案、平面距離和高度界；另查抄截欄的不同函式 |
| `pick-request.tsv` 288、`pick-who.tsv` 576 | 暫改組、留舊號、另發效果；三層本機門與首鍵來源 |
| `pick-delivery.tsv` 80、`pick-aim.tsv` 4、`pick-origin.tsv` 104 | 本機與層間交付、v40 的四個角例、ORIGIN 查詢和累秒 |
| `pick-links.tsv` 6、`pick-fields.tsv` 26、`pick-position.tsv` 8 | 1013 與 1041 的六條層路徑、兩種欄寬、補零 Y 和短值讀回 |
| `pick-latch-writes.tsv` 24、`pick-host.tsv` 972 | 鎖和秒數的 24 個寫點、972 組 Host 輸入，含階段 5 例外 |
| `pick-latch.tsv` 26、`pick-expire.tsv` 48、`pick-host-order.tsv` 8 | 1021 和 1013 的先後、累計嚴格超時與兩人爭搶次序 |
| `pick-receive.tsv` 36 | 三層的介面命令、轉側及入列；鍵相同、回零和 1041 |
| `pick-side.tsv` 36、`pick-signal.tsv` 256 | 1017 留下的舊隊別、命令參數和 6625 的附加條件 |
| `pick-calls.tsv` 7、`pick-stack.tsv` 42、`pick-pop.tsv` 480 | 四種消費者、七個呼叫、42 個引數來源；階段略過與查無人 |
| `pick-apply.tsv` 60、`pick-turn.tsv` 24 | −1、零、非零旗的三條路，前組號備份、轉身和直寫 1 |
| `pick-aux.tsv` 2,048 | 非零非 9 的 2,048 組附帶音效、介面命令及邏輯層呼叫 |
| `pick-award-sites.tsv` 23、`pick-roles.tsv` 48、`pick-award.tsv` 248 | 誰被巡到、誰清欄，授球前後的 248 個球鍵與狀態快照 |
| `pick-shot-time.tsv` 12、`pick-post.tsv` 12 | 出手後的額外排球條件與 B+1320、+1328 的差別 |
| `pick-cues.tsv` 6、`pick-sounds.tsv` 36 | 六個繪圖命令排入點、36 個取列條件與聲音鍵 |
| `pick-handles.tsv` 54、`pick-turnover.tsv` 14 | 54 個音效槽、空鍵 25、兩個 turnover 鍵的 14 個音檔 |
| `pick-history.tsv` 6、`pick-links-v.tsv` 24、`pick-visual.tsv` 6 | J 的六處寫入、三個可重連時點與接連兩筆 J 的寫入 |
| `pick-effect.tsv` 4 | FSB_eff_02 的兩個引用、兩個圖檔名及一個查找缺口 |
| `pick-pointers.tsv` 7、`pick-view.tsv` 114、`pick-relink.tsv` 8 | 同一邏輯球的三處來源、位置優先權與 D 和 V 先後互換 |
| `pick-mark.tsv` 72、`pick-retain.tsv` 108 | 掉球旗的寫點、繪圖兩秒標記和十秒歷史 |
| `pick-motion.tsv` 10、`pick-clips.tsv` 20、`pick-atoms.tsv` 49 | 十個選名、兩份清單和 49 筆事件的原始位置與順序 |
| `pick-lookups.tsv` 40、`pick-sample.tsv` 8、`pick-ratio.tsv` 12 | 位置查詢不同於播放名；四段的 ORIGIN、BALL 和局部距離比 |
| `pick-notify-sites.tsv` 7、`pick-events.tsv` 512 | 兩種 In 的邏輯角色分派、音效、對象條件與另一次授球 |
| `pick-catch.tsv` 100、`pick-ends.tsv` 36 | CatchIn 的另一路與 AnimEnd 的前後呼叫 |
| `pick-notices.tsv` 80、`pick-ticks.tsv` 982 | 80 種段與過渡，982 次逐步進度、檔內事件和片尾 |
| `pick-shift.tsv` 252 | 第 2…4 輪換 9 或 10，C 和 D 各自在推哪一步 |
| `pick-quick-sites.tsv` 3、`pick-quick.tsv` 1,800 | 第二次 S 的 1,800 個組號、身分、技能與時間條件 |
| `pick-windows.tsv` 7、`pick-double.tsv` 9、`pick-order.tsv` 48 | 兩個 .2 秒的等號、暫存號與讀回次序對 9 和 10 的影響 |
| `pick-find-sites.tsv` 2、`pick-targets.tsv` 54、`pick-fallback.tsv` 12 | 53D1A0 的兩個讀者、六人初選和回退到朝向的另一次列舉 |
| `pick-find.tsv` 9、`pick-twice.tsv` 5 | 九種候選變更、兩次找人不同與找到但不能操作 |
| `pick-end-sites.tsv` 3、`pick-finish.tsv` 76 | 4E2890 的站、跑、查空、不可操作、兩種傳球與清欄 |
| `pick-resume.tsv` 672、`pick-range.tsv` 9 | 672 個片尾起步例；距離 8、12、18 和相鄰單精度 |
| `pick-pass-distance.tsv` 8 | 兩支快傳的八個分子、分母、暫存與回存位置 |
| `pick-pass-defs.tsv` 72、`pick-pass-pairs.tsv` 6、`pick-pass-switches.tsv` 16 | 六組出入查時與交付、72 個來源和四張四格跳表 |
| `pick-comparison.tsv` 6、`pick-direction.tsv` 18、`pick-choice.tsv` 128 | 兩支的差異、四個方向與 128 組出號和傳者查入號 |
| `pick-pass-clips.tsv` 32、`pick-pass.tsv` 256 | 32 筆事件引用，256 個原鍵、換鍵及合成值計算 |
| `pick-overrides.tsv` 24、`pick-lookup.tsv` 16、`pick-chain.tsv` 248 | 六張覆寫表、16 個查空結果、接者方向與待播動作 |
| `pick-play.tsv` 44、`pick-timers.tsv` 200、`pick-again.tsv` 96 | 待播不一定套用、200 次計時檢查和後續兩個傳接球事件 |
| `pick-six.tsv` 6、`pick-rounds.tsv` 16 | 六人碰後位置、角色分配和無人取球的 16 輪 |
| `pick-recovery.tsv` 28、`pick-attempts.tsv` 11 | 兩份清單各兩種 4:10 進度與 11 個按鍵、距離和舊號例 |
| `pick-contest.tsv` 11、`pick-settle.tsv` 45、`pick-outcome.tsv` 8 | 八例的 11 筆提案、45 個狀態快照與最後的鍵、角色和繪圖來源 |
| `steal-entry-sites.tsv` 4、`steal-entry.tsv` 96 | 按下和逐員兩條路，球 1…4、階段、角色欄、+1338 和 S8 |
| `steal-keys.tsv` 156、`steal-alternate.tsv` 72 | 兩次問 12、先消耗和改查組 27；八方向與叉積 |
| `steal-timer-writes.tsv` 22、`steal-open.tsv` 298 | 球的 22 個寫點與不同起點、步長的 +1343 開啟輪 |
| `steal-count.tsv` 240、`steal-time-edge.tsv` 6 | 六個角色各自加秒的條件、2 和 3 的相鄰單精度 |
| `steal-holder.tsv` 4、`steal-mask.tsv` 256 | 第一個角色 1；組 11、25 的 256 個 byte 對照 |
| `steal-targets.tsv` 543、`steal-paths.tsv` 8 | 八組有名稱的 543 個碼對，+1332 前後兩張對象表 |
| `steal-distance.tsv` 6、`steal-geometry.tsv` 30 | 六次 53A560 的來源、保存和比較；人、節點與參考點 |
| `steal-angle.tsv` 9、`steal-reach.tsv` 81 | 前置方位、一般角與 1.5、10.8 的等號兩側 |
| `steal-init.tsv` 14、`steal-second.tsv` 12、`steal-mode-sites.tsv` 5 | 兩層 K 初值、三個旗的讀點和第二格最後寫入 |
| `steal-adjust-sites.tsv` 7、`steal-adjust.tsv` 19 | 6604 到 +2168 四格、九對首值加減與一個倍率讀點 |
| `steal-trailing.tsv` 192、`steal-rules.tsv` 3、`steal-extra.tsv` 8 | 兩隊分差門、三筆合成記錄與八次保留、設定或清除 |
| `steal-zone-sites.tsv` 14、`steal-nearest.tsv` 5 | 547FA0 和重設呼叫，最近異隊的兩次測距 |
| `steal-zone.tsv` 296、`steal-zone-edge.tsv` 576 | 圈內倒數、同輪置旗又清旗和 UI 80 的邊界 |
| `steal-formulas.tsv` 9、`steal-formula-sites.tsv` 5 | 九式的兩人欄位、常數與存值；次值函式和過三讀點 |
| `steal-odds.tsv` 576、`steal-other-odds.tsv` 168 | 一般支 576 組、背框、假動作與過三 168 組首值和次值 |
| `steal-tests.tsv` 7、`steal-boundaries.tsv` 24、`steal-samples.tsv` 164 | 七次測試點、12 種給值的整數通過區間和邊界反例 |
| `steal-trials.tsv` 42 | 首敗短路與次值 0 仍取樣的逐次比較 |
| `steal-sites.tsv` 64、`steal-defs.tsv` 67 | 64 個 L.v32 呼址、67 個實參來源，含兩路共用的 51B693 |
| `steal-skill.tsv` 22、`steal-increments.tsv` 17 | F39 提案與未中重選共 22 處；+588 至 +590 的 17 個加值點 |
| `steal-links.tsv` 3、`steal-fields.tsv` 16 | 1009 的三層實作、兩種寬度、第五值和 Q 的存放位置 |
| `steal-origin.tsv` 24、`steal-delivery.tsv` 10 | 要不要改用本機鍵、去程與回程的條件 |
| `steal-host.tsv` 768、`steal-host-gap.tsv` 8 | 入口、三軸與節點共 768 組；短值和高度的八個反例 |
| `steal-host-time.tsv` 40、`steal-host-order.tsv` 32 | 兩個一秒欄位、7 再 8 的 16 對連續處理 |
| `steal-receive.tsv` 48、`steal-side.tsv` 256 | 讀到第五值後的轉側呼叫、256 組旁支與追加 |
| `steal-pop.tsv` 48、`steal-apply-sites.tsv` 6、`steal-stack.tsv` 28 | 層隊首的 48 個條件、六個套用入口與四處七項取值 |
| `steal-interrupt.tsv` 18 | 投籃和傳球兩個直呼，先查到哪一個 21:3 |
| `steal-apply.tsv` 23、`steal-pairs.tsv` 51、`steal-zero.tsv` 9 | 號 3、4 的優先權、舊號原位回寫和未中再抽 |
| `steal-effects.tsv` 112 | 兩人各自計次、v91、提示與 UI 11、3 的 112 種結果 |
| `steal-release.tsv` 192、`steal-local.tsv` 15 | 組 31 的搜尋和 v54；v91 在三層的不同效果 |
| `steal-event.tsv` 576、`steal-award.tsv` 61、`steal-role.tsv` 24 | StealIn 的現號分派、事件前中斷、授球與角色改寫 |
| `steal-launches.tsv` 8、`steal-drop.tsv` 15 | 八處向量寫入、重複判 4、舊速和兩個取位來源 |
| `steal-bounces.tsv` 240 | 15 種初值逐步重算到第 16 步的球位、速度和接觸 |
| `steal-history.tsv` 17、`steal-play.tsv` 2、`steal-rate.tsv` 192 | J 的 17 個寫點、兩邊選段和 192 組倍率及旗快照 |
| `steal-motion.tsv` 12、`steal-clips.tsv` 28 | 12 個動作碼和兩份清單的 28 列同名候選 |
| `steal-atoms.tsv` 56、`steal-lists.tsv` 12 | 56 筆事件原序、分率與 M、F 的逐碼對照 |
| `steal-track.tsv` 56、`steal-joints.tsv` 12 | 24 個相異檔段的 ORIGIN 與 BALL，含缺事件與未選副本 |
| `steal-notices.tsv` 312、`steal-ticks.tsv` 4,052 | 312 組播放假設、4,052 次進度和實際跨到的標記 |
| `steal-shift.tsv` 528 | 換段輪、兩份清單與舊值旗下 C 和 D 各自的推進 |
| `steal-link.tsv` 96、`steal-visual.tsv` 68、`steal-diverge.tsv` 17 | 取 J 與事件的不同重連、球位置來源和 17 對結果 |
| `steal-sounds.tsv` 7、`steal-listen.tsv` 88、`steal-cues.tsv` 23 | 七個聲音鍵、散檔規格、88 個事件判斷和 23 組兩人檔序 |
| `steal-finish.tsv` 32、`steal-resume.tsv` 576 | 兩組片尾直寫或 v108，重算 576 組站跑和校正 |
| `steal-end.tsv` 96 | 片尾試掛站姿、C+1260 取列和再套用 |
| `steal-response.tsv` 216、`steal-near.tsv` 120 | 22:2 的 216 個 D 條件，120 個近距、側別和邊界例 |
| `steal-reset.tsv` 40、`steal-intervene.tsv` 11 | 兩處先清後加的十輪對照；11 個 11:3 和中斷例 |
| `steal-pass.tsv` 36、`steal-edges.tsv` 24 | 22:2 按 S 的 36 例、無前驅區和兩條退出路 |
| `steal-pass50.tsv` 4、`steal-pass-sites.tsv` 172 | 四個直接交 9:50 的位置與 5137E0 的全部 172 個直接呼叫 |
| `steal-six.tsv` 54、`steal-proposals.tsv` 13 | 接卡位取得後的三條 18 輪基線，以及 13 個獨立提案 |
| `steal-rolls.tsv` 14、`steal-handoff.tsv` 13 | 六人例走到的 14 次測試及 13 筆交付條件與回值 |
| `steal-sequence.tsv` 46、`steal-outcome.tsv` 13 | 46 個套用、通知、B 處理快照和 13 組球權、畫面、片尾 |
| `steal-race.tsv` 8、`steal-break.tsv` 4 | 第 13 步互換 2 和 7 的八個例，第 2 步四種中斷條件 |
| `jumper-role-sites.tsv` 11、`jumper-press.tsv` 72 | 角色寫入的直接呼叫與按下 20 時的計數 |
| `jumper-attempt.tsv` 72 | 區 6／8、前值、通知、上限和三對呼叫 |
| `jumper-limits.tsv` 84、`jumper-draw.tsv` 18、`jumper-cut.tsv` 64 | 乘 .7 與補下限、時鐘兩側的通過數及邊界 |
| `jumper-again.tsv` 24 | 先寫命中欄再重抽、清零或保留 |
| `jumper-branches.tsv` 118、`jumper-calls.tsv` 72、`jumper-setup.tsv` 4 | 11:3 的兩段指令、呼叫和本機／他端交接 |
| `jumper-play.tsv` 2、`jumper-history.tsv` 8、`jumper-clip.tsv` 2 | 兩次選名、64 B 歷史與兩份原始 ShootOut |
| `jumper-track.tsv` 4、`jumper-turn.tsv` 7、`jumper-sector.tsv` 42 | 兩個第 15 鍵、七個姿勢及三個候選點的分區 |
| `jumper-near.tsv` 8、`jumper-preference.tsv` 34 | 重查最近一人、距離門與可捨棄的餘數 |
| `jumper-pool.tsv` 647、`jumper-lookup.tsv` 248 | 偏好、候選子集到原序號、首尾與越界 |
| `jumper-hop.tsv` 24、`jumper-time.tsv` 4 | 1007 的兩種實數、各層位移、查詢秒和未寫格 |
| `jumper-receive.tsv` 48、`jumper-reset.tsv` 5 | 同鍵、階段、取列才找人與 Host 的子號例外 |
| `jumper-notices.tsv` 16、`jumper-ticks.tsv` 366、`jumper-shift.tsv` 64 | 槽內進度、通知與 C／D 相差幾步 |
| `jumper-dispatch.tsv` 16、`jumper-end.tsv` 4 | 兩邊名稱測試和 K=2 的片尾交接 |
| `jumper-release.tsv` 128、`jumper-confirm.tsv` 64 | 離手寫入、統計呼叫、6703 和再查解的分支 |
| `jumper-clock.tsv` 74、`jumper-boundary.tsv` 30 | C 的兩次起算、清零及嚴格超時 |
| `jumper-expiry.tsv` 320、`jumper-verdict.tsv` 577 | 到期的兩處 6702、提前退和 16 條指令路徑 |
| `jumper-labels.tsv` 192、`jumper-1395.tsv` 7 | 到期提示、前鍵與 7 個同位移寫點 |
| `jumper-wait.tsv` 48、`jumper-second.tsv` 6 | 6703、比賽秒和先後次序 |
| `jumper-modifier.tsv` 120、`jumper-score.tsv` 256 | 加項、讀取門、加分門與兩隊總分 |
| `jumper-copy.tsv` 48、`jumper-digits.tsv` 24 | 6603 低位覆寫、畫面開關及新舊圖號 |
| `jumper-sample.tsv` 1,233、`jumper-correction.tsv` 168、`jumper-seams.tsv` 411 | 全庫三點、起點修正、空白段與鄰近單精度 |
| `jumper-carry.tsv` 10、`jumper-ball.tsv` 212 | 舊半秒從哪裡來、何時第一次外推 |
| `jumper-launch.tsv` 72、`jumper-loose.tsv` 72 | 兩種發射向量與切球 2 後十二步 |
| `jumper-edge.tsv` 1,796、`jumper-window.tsv` 2,968 | 段尾導數、鏡射和兩端不對稱的取段窗 |
| `jumper-cross.tsv` 2,695、`jumper-frequency.tsv` 3 | 三種步長、段序、未寫字串與重報 |
| `jumper-sounds.tsv` 5、`jumper-sign.tsv` 81、`jumper-cues.tsv` 681 | 板、網、框的聲音鍵、場側及同窗順序 |
| `jumper-pointers.tsv` 13、`jumper-alias.tsv` 1,152、`jumper-sharing.tsv` 80 | 同一管理器的條件、查得同解及起點可見步 |
| `jumper-render.tsv` 128、`jumper-lifetime.tsv` 10、`jumper-links.tsv` 30 | D 與 V 的兩向連結、出手及後續清除 |
| `jumper-view.tsv` 54、`jumper-offset.tsv` 8、`jumper-drawing.tsv` 132 | V 先問事件再取位、早一拍和晚兩拍 |
| `jumper-register.tsv` 17、`jumper-order.tsv` 32、`jumper-matrix.tsv` 5 | 新建入表、物件次序與第一個同名矩陣 |
| `jumper-access.tsv` 30、`jumper-joint.tsv` 156、`jumper-cache.tsv` 26 | 同一條 air 的兩個寫者、最後寫入與落回剛體 |
| `jumper-side.tsv` 12、`jumper-gate.tsv` 26 | 換參考點與鏡射、原位能否取 20、兩路清秒和有效分區 |
| `jumper-contest.tsv` 24、`jumper-choice.tsv` 14 | 六人重算：交換第 13 步、按鍵、選解與畫面回指 |
| `jumper-series.tsv` 256、`jumper-screen.tsv` 256 | 六人重算：兩個 C、B、D 與 V 逐步對時 |
| `jumper-points.tsv` 14、`jumper-outcome.tsv` 14 | 六人重算：兩次送值、三份比分與十四個結果 |
| `board-motion.tsv` 44、`board-clips.tsv` 78、`board-events.tsv` 406 | 16、17、18 三組選名、M/F 同名段與原始通知 |
| `board-choice.tsv` 272、`board-notices.tsv` 312、`board-ticks.tsv` 5,631 | 查時的首段、實播末段與每次推進 |
| `board-input.tsv` 26、`board-double.tsv` 12 | D 的按放、逐批交付、消耗和 .2 秒兩側 |
| `board-entry-sites.tsv` 18、`board-members.tsv` 48、`board-entry.tsv` 600 | 四個入口的呼址、組 4 名單、球和角色的下一站 |
| `board-poll.tsv` 256、`board-delay.tsv` 72 | 先擋或先問、消耗位置與待傳秒數 |
| `board-v71.tsv` 448、`board-passout.tsv` 2 | 第一個火鍋人選與 24 出球後的另一個入口 |
| `board-reach-sites.tsv` 9、`board-limits.tsv` 100、`board-bounds.tsv` 12 | 距離與球高的四式、四個嚴格比較與提示碼 |
| `board-box.tsv` 6、`board-box-edges.tsv` 9 | 第一個異隊組 30、135 度和距離 2 |
| `board-facing-sites.tsv` 7、`board-facing.tsv` 8、`board-direction.tsv` 27 | 原叉積、換朝向與 45、135、180 度 |
| `board-calls.tsv` 13、`board-plan.tsv` 822 | 選碼函式的呼入點與 411 解的兩份查時 |
| `board-approach.tsv` 15、`board-tipped.tsv` 24 | 先退、改用當下球與撥出支的兩側 |
| `board-style.tsv` 40、`board-retest.tsv` 720、`board-replace.tsv` 20 | 強力籃板、清旗的兩組括號與改判 |
| `board-host.tsv` 576、`board-lock.tsv` 66 | 1011 的六道阻擋、鍵節點與一秒的等號 |
| `board-clock.tsv` 243、`board-order.tsv` 16 | 1011 通過後的舊隊比較與雙人連續處理 |
| `board-who.tsv` 32、`board-links.tsv` 8、`board-field.tsv` 42 | 首鍵、兩個消化函式與兩種實數欄位 |
| `board-shift.tsv` 144、`board-vectors.tsv` 4 | 1011 和 1016 入列前後、雙點兩遍短值 |
| `board-apply.tsv` 144、`board-history.tsv` 9 | 回 0、預寫 16、已改 18 與歷史中的舊號 |
| `board-axis.tsv` 14、`board-track.tsv` 48、`board-shape.tsv` 80 | 組 16 的兩種縮放軸、TipIn 兩軌與回播 |
| `board-touch.tsv` 216、`board-extra.tsv` 320 | 六種名稱、三組的授球點與角色提示 |
| `board-award.tsv` 96、`board-end.tsv` 80 | 直寫、逐員內與球後快照、組 16 片尾 |
| `board-draw.tsv` 136、`board-d-event.tsv` 160、`board-lag.tsv` 1,040 | 繪圖角色接列、通知重連和先推 V 的差別 |
| `board-window.tsv` 864、`board-upgrade.tsv` 64、`board-second.tsv` 96 | 第二下 D、補灌比較和 511A80 六個交點 |
| `board-form.tsv` 2,304、`board-rotation.tsv` 64、`board-alley.tsv` 192 | 補、灌與最後改號、F31 的游標 |
| `board-finish.tsv` 960 | 20 個組 18 號的第二次比較與取點來源 |
| `board-out.tsv` 46、`board-scale.tsv` 80、`board-origin.tsv` 160 | 組 18 首末 ShootOut、兩個身高、先取點後縮放 |
| `board-pool.tsv` 246 | 末參 2、兩串全選與原序號 |
| `board-follow.tsv` 192、`board-repeat.tsv` 8 | 1016 的四關、原零和同鍵再來 |
| `board-clock88.tsv` 160、`board-return.tsv` 128 | 第七欄、Host 寫入的和、換解及先授球 |
| `board-record.tsv` 960、`board-three.tsv` 6 | 7028 的兩層條件與距離 6.25 |
| `board-release.tsv` 160、`board-expiry.tsv` 48 | 18 離手、7014、角色到期與 24 秒寫入 |
| `board-joined.tsv` 160、`board-rerun.tsv` 640、`board-replay.tsv` 69 | 40 段末份的兩鍵同窗、球更新與逐次回播 |
| `board-live.tsv` 11、`board-trial.tsv` 88、`board-current.tsv` 80 | 接新側失的球位、兩人各自提案與改用現位 |
| `board-contest.tsv` 13、`board-pair.tsv` 26、`board-round.tsv` 41 | 兩筆 1011 的十三例、兩個本機與逐步持球 |
| `board-arrival.tsv` 160 | 兩份清單、四種交付和授球時的實際球欄 |
| `board-again.tsv` 108、`board-chain.tsv` 6 | 再按 21 的入口與 2 接出的六條分支 |
| `board-looks.tsv` 18、`board-continuation.tsv` 43 | 三次問舊解、18 的通知和比分前最後一步 |
| `block-classes.tsv` 194、`block-dispatch.tsv` 534 | 組 11 的 194 格、兩種截球名單和已選到人時的分派 |
| `block-first.tsv` 12、`block-empty.tsv` 14 | 不同人選次序的第一人，以及走 `4E89B0` 後的號和次鍵 |
| `block-motion.tsv` 20、`block-clips.tsv` 40、`block-atoms.tsv` 178 | 組 19 的 C 與 D 選名、M／F 段與全部檔內事件比例 |
| `block-time.tsv` 144、`block-ticks.tsv` 2,300、`block-pair.tsv` 160 | 由每個槽的第一次推進起算，查進度、同窗名字和兩種過渡 |
| `block-prior.tsv` 39、`block-held.tsv` 57 | 沿用 `11:3` 換兩人先後或先回站姿；按住和放開的差別 |
| `block-window.tsv` 128、`block-band.tsv` 72 | 類 1 的映射、缺段、時間窗；近遠公式和模式 258 |
| `block-boundary.tsv` 30、`block-facing.tsv` 16 | 距離、時間、22.5 度相鄰值與八組站位 |
| `block-branches.tsv` 267、`block-jump.tsv` 4 | `11:1` 交動作、選解與收尾的指令次序；兩段離手與片尾 |
| `block-press.tsv` 80、`block-old.tsv` 24 | 先加秒、改先後與每步的讀值；原解、重查與歷史三值 |
| `block-pool.tsv` 54、`block-odds.tsv` 864 | 候選號池、近遠兩式的比例、扣項與加項 |
| `block-cut.tsv` 16、`block-roll.tsv` 52 | 兩個奇偶方向的通過數、首末與門檻兩側 |
| `block-weight.tsv` 72、`block-style.tsv` 304 | 身高上限、初敗改號、查時號和實際提案值 |
| `block-defaults.tsv` 9、`block-bonus.tsv` 24 | 內建九組分差條件、四格常數和抄出後的逐點讀處 |
| `block-margin.tsv` 616、`block-keep.tsv` 8、`block-hundred.tsv` 30 | 閉區間邊緣、平手保留及查無清零、第四格對三個比較點的影響 |
| `block-key.tsv` 88、`block-query.tsv` 1,408 | 投者的 `ShootOut` 骨點、由防守者查兩個 Q 得到的時間 |
| `block-predict.tsv` 720、`block-correct.tsv` 12 | 跨清單取樣、負秒與未寫入；映射和主門外的移位 |
| `block-out.tsv` 26、`block-read.tsv` 16、`block-vector.tsv` 200 | `BlockOut` 的鍵與三種查號，第一向量覆寫和第二向量分支 |
| `block-node.tsv` 20、`block-host.tsv` 144 | 本機 Host 查找首鍵、入值與兩個互斥條件、節點改寫和階段 |
| `block-flags.tsv` 448、`block-hold.tsv` 60、`block-order.tsv` 25 | 第六欄與 H+232、兩種待判、交換兩筆與插入第三筆 |
| `block-links.tsv` 8、`block-who.tsv` 12、`block-field.tsv` 34 | 三個處理點的直接呼叫、首鍵來源和 `1008` 每一欄的交參 |
| `block-shift.tsv` 432、`block-quant.tsv` 22 | 回來先改側、按組套用，以及位置、向量和尾欄的兩種精度 |
| `block-apply.tsv` 576、`block-j.tsv` 720、`block-restore.tsv` 17 | `50CEC0` 套用條件、歷史重寫和 +2196 的備份與還原 |
| `block-skills.tsv` 7、`block-down.tsv` 576 | S／F 技能讀寫與名稱，指令 21、25 的入口和先後 |
| `block-second.tsv` 1,800、`block-catch.tsv` 1,552 | 己方現號與 +1844 的邊界，對方組 11 名單與原值 |
| `block-ratio.tsv` 32、`block-repeat.tsv` 40 | 連按的比較輸入、D 或 S 按放與回覆先後 |
| `block-notices.tsv` 1,188、`block-record.tsv` 720 | 六個邏輯通知按現組、現號、現值的處理和統計呼叫條件 |
| `block-reaction.tsv` 640、`block-end.tsv` 360 | 兩種 6、反應段序列和無方向或有方向的片尾 |
| `block-award.tsv` 144、`block-events.tsv` 602 | 授球前後和球更新後三個時點；實段通知逐鍵讀值 |
| `block-d-event.tsv` 64、`block-relink.tsv` 128、`block-lag.tsv` 952 | 畫面連結、與投者離手交換先後和相對步的實際取位來源 |
| `block-queue.tsv` 11、`block-ball.tsv` 8、`block-fall.tsv` 576 | B 的待辦、切換和最後寫入；兩份清單和兩種精度下的接地 |
| `block-react.tsv` 2、`block-orders.tsv` 23、`block-replies.tsv` 35 | `35:1` 段、跳投 23 例的指定條件、提案與逐筆套用 |
| `block-round.tsv` 460、`block-possession.tsv` 460、`block-chain.tsv` 23 | 按例、步對齊兩人與球，另列 20 步內的通知、到期與最後持球 |
| `block-race.tsv` 420、`block-jobs.tsv` 28、`block-goal.tsv` 58 | 420 組回覆時序，另拆 23 例的球待辦及 2 本機計分對照 |
| `block-next.tsv` 108、`block-other.tsv` 216 | 封阻後再按 D，站姿與否、現點和原解外推的差別 |
| `block-h232.tsv` 15、`block-claim.tsv` 192、`block-return.tsv` 192 | H+232 的讀寫，兩個開關與三種訪次下 `1011` 到授球 |
| `block-drive.tsv` 50、`block-drive-key.tsv` 96 | 類 5 的時間窗和 `BlockStart`、`Block` 兩個位置鍵 |
| `block-lane.tsv` 80、`block-power.tsv` 864、`block-extra.tsv` 10 | 封灌側距、時間與重讀距離，衝撞力和五個抽值區間 |
| `block-dunk.tsv` 768 | `11:6` 的抽值先後、技能、號池與實際送值 |
| `block-stretch.tsv` 4、`block-contact.tsv` 80 | 用 `ShootOut` 鍵算縮放的另例；單位縮放下 `Block` 的兩向量 |
| `block-s.tsv` 104、`block-save.tsv` 104 | 第二下 S 的提案、回值與換段，對照舊通知、改投、授球和主／備 |
| `block-1242.tsv` 18、`block-reshoot.tsv` 64 | 重投的八欄、兩個根點、命中式與解鍵 |
| `block-divert.tsv` 40、`block-ready.tsv` 24、`block-retry.tsv` 184 | 改按 S 後的四格、`1242` 寫入先後、`11:143` 離手與到期 |
| `block-1243.tsv` 1,552 | 發送視角與接收端 194 號清理對照，只有 143 是此處實參 |
| `retry-j.tsv` 8、`retry-play.tsv` 2 | `49BDC0(1)` 的 8 處 J 寫入、D 的位移，及 `11:143` 兩個播放入口和過渡來源 |
| `retry-clips.tsv` 2、`retry-events.tsv` 4 | 改投兩份實段、`ORIGIN / BALL` 的鍵與偏移；兩個通知的原始比例與查時秒數 |
| `retry-time.tsv` 24、`retry-ticks.tsv` 524、`retry-in.tsv` 4 | 改投槽的過渡、離手、片尾和逐推負秒；防守號 10、13 改段步與原灌籃離手步 |
| `retry-odds.tsv` 18、`retry-near.tsv` 32 | 2 的 `4C8F20` 奇偶交界、減弱前後；7 已換位置後查近人、重讀、餘 20 與偏好 |
| `retry-pool.tsv` 20、`retry-offer.tsv` 40 | 區 3 四種抽法、餘數和子節點；兩種精度下 `1242` 備存位置與三值，若被取用的時限 |
| `retry-local.tsv` 512、`retry-armed.tsv` 64 | 依本機、回放和開關區分 `1243 / 6612 / 6703` 等呼叫；離手時有無掛旗、解和重查 |
| `retry-out.tsv` 532、`retry-tail.tsv` 8、`retry-links.tsv` 14 | 離手指令的實走分支、2 和 7 片尾的現組號與預定組號、七個目標的直接呼叫 |
| `retry-schedule.tsv` 24、`retry-length.tsv` 264 | `BlockIn` 和逐員順序如何移動首推；10 條區 3 解及舊零的 T、嚴格到期和片尾 |
| `retry-arrival.tsv` 24、`retry-cases.tsv` 24、`retry-clock.tsv` 482 | 銜接 `block-ready` 的寫入對照；另 24 例的實取、餘值與推到步 26 的投籃鐘 |
| `retry-memory.tsv` 25、`retry-access.tsv` 18、`retry-carry.tsv` 24 | 六個函式明示位移和基址、三層的 `1242` 分派及實寫條件；末值另做清標與取用 |
| `retry-span.tsv` 440 | 按清單、號、逐員次序及舊三值分五段，比 2,200 次單次寫入或未寫；以 `tested` 加權 |
| `retry-equality.tsv` 33、`retry-due.tsv` 64 | 11 個時限的本身與相鄰單精度；+2024、值與參考值、本機、球鍵和 +1395 分開查 |
| `retry-exit.tsv` 1,782、`retry-after.tsv` 24 | 到期六條指令路徑及 24 個出口，區別先退、報 0 與報 2，對照排球和再問根點 |
| `retry-h.tsv` 141、`retry-order.tsv` 792、`retry-pending.tsv` 4 | `1008` 回 7 到 `6702` 的 Host 逐筆欄位；另換 `1243` 先後與 `6703` 有無，核 6081 寫點 |
| `retry-projection.tsv` 96、`retry-zero.tsv` 48 | 只接 2 或 7 一端的呼叫，區分未報與沒到；G=1 時兩個累加器與查結束 |
| `retry-score.tsv` 24、`retry-check.tsv` 128 | `6702` 報告、H 末分、`6603` 與兩次抄分；只換 H 讀值，看何時略讀或不加 |
| `retry-bonus.tsv` 120、`retry-display.tsv` 96 | 前次 `1007` 的完整修正碼與 b3、b4；Game、畫面和字圖分別在哪一步讀到新分 |
| `retry-guard.tsv` 16、`retry-relink.tsv` 128 | D7 的 J+20 和 `BlockIn`；D2 離手再連、外退內退和第二次 `BALL` 取點 |
| `retry-look.tsv` 192、`retry-alias.tsv` 48 | 過渡、讀 J 延後、V 先後與站姿；B、V 查解物件、改投中心及最早讀 +88 的步 |
| `retry-ball.tsv` 388、`retry-start.tsv` 24 | 離手當步起 B 的直寫、待辦、三個鐘與取位；到期發射、接地及第一次讀到的步 |
| `retry-anchor.tsv` 1,040、`retry-ground.tsv` 21、`retry-fork.tsv` 268 | 帶入舊鐘、解共用和 D 讀取時點；新增接地與鍵 3，另試同球排 2 或先退的 Y |
| `retry-sight.tsv` 362、`retry-window.tsv` 272、`retry-cue.tsv` 44 | V 的逐窗段界、聲音鍵與座標來源；八種順序的段界窗；逐段對照有無報告和 H 末分 |
| `retry-nogoal.tsv` 18、`retry-flags.tsv` 1,164 | `GetBallState / IsNoGoal` 的條件，B+1343 和 V+2117 各自的兩秒 |
| `retry-gate.tsv` 728、`retry-filter.tsv` 512 | 輪詢時雙方所見的組號、球與待辦；另試本機、遮罩、+1678 和按鍵旗 |
| `retry-held.tsv` 662、`retry-poll.tsv` 168 | 按 D 到首次消耗或步 26 的實際按放、13 與 20；首問、消耗和發送步 |
| `retry-trial.tsv` 1,066、`retry-current.tsv` 472 | 各步各試的新按，`1011` 用的清單、鐘、預測點和提案；四項門檻若改用現點 |
| `retry-poses.tsv` 1,092、`retry-first.tsv` 158 | 另換站位比較框角、朝向和方向；首次見球 2、首次問、首次外推及可提 1 步號 |
| `retry-repeat.tsv` 10、`retry-height.tsv` 30、`retry-override.tsv` 192 | 2 假設已站好與按住等到尾；7 換能力的首步、改用現點和重判後的號值 |
| `retry-contest.tsv` 23、`retry-claim.tsv` 41、`retry-join.tsv` 24 | 23 組爭搶、41 筆 `1011` 的 H 欄位；24 主例從實取到首次提 1，兩種先後的保留鍵 |
| `retry-return.tsv` 82、`retry-award.tsv` 23 | 同一筆回覆本機與他端的換側、前組、縮放、提示條件；`TipIn` 當步誰拿到球 |
| `retry-stages.tsv` 92、`retry-delay.tsv` 442 | 逐員內與球後的角色、鍵和三鐘；保留者延後套用、換過渡及精度，對照目標與當時球高 |
| `legacy-states.tsv` 60、`legacy-actions.tsv` 5 | 舊角色／球列舉、Lua 行、選名列與碼對數；舊宣告、台版三層虛表、Host、遊戲端讀取和套用點 |
| `legacy-layout.tsv` 33、`legacy-access.tsv` 69 | 依物件與用途查舊名候選，另列舊同位移欄；`pc` 查台版指令讀寫、寬度、C 行與下標單位 |
| `play-init.tsv` 141、`play-map.tsv` 223、`play-watch.tsv` 14 | 組 11／12 逐筆設列與最後值；首欄、末欄、首異序號、比較／寫入位置及反查動作號 |
| `play-sites.tsv` 21、`play-modes.tsv` 576 | `layer + slot` 查實際函式、主線 ID、長度與 Practice 先加的 WORD。各自到達時的重設、計次與彙總條件 |
| `play-totals.tsv` 11、`play-fields.tsv` 752、`play-pages.tsv` 753 | T 每個 byte 的標記、列、欄和是否也被 `7034` 比較；`7900` 非零數 0…752 的分段起點、長度和不同來源數 |
| `play-lookups.tsv` 30、`play-writes.tsv` 78、`play-paths.tsv` 247 | 直接查列點、讀改寫指令和 C 行；按對手組號區分提案和通知的候選列，空欄不作列 0 |
| `block-measure.tsv` 576、`block-count.tsv` 3,024 | 三種灌籃的時空分欄、鎖定、抽值與首欄；另給已是 143，分三端、模式、層、通知查 v89 及末欄 |
| `block-ledger.tsv` 20、`block-book.tsv` 60、`block-sides.tsv` 60 | 十例各兩份清單，從 7 的提案、回覆到逐筆通知；第一個 `BlockIn` 另按本機鍵列原號、兩表的值及呼叫 |
| `block-move.tsv` 576、`play-cross.tsv` 11、`play-priority.tsv` 9 | 第二下 D 移欄前後；143 的獨立讀值、假設下次再問及非零掃描；同一端每問一次更新哪一格 |
| `board-account.tsv` 5,760、`retry-end.tsv` 82 | 組 16 片尾與 18 套用時各自的計次、v87／91 及另兩個呼叫；`round + key + local` 對 `retry-return`，另給不中斷推到片尾 |
| `assist-ball.tsv` 19、`assist-drain.tsv` 216 | 球上雙精度秒、兩旗與鍵的讀寫；按 `queue` 查待處理列的次序、消化後狀態與持球秒 |
| `assist-limit.tsv` 44、`assist-cut.tsv` 66 | float 步長累加到三秒前後，另算縮回 float 的差異；組 12 各號、段與 `ShootOut`，`clearVA` 另需符合清旗條件 |
| `assist-kind.tsv` 34、`assist-saved.tsv` 11、`assist-overwrite.tsv` 8 | `C1480` 到 `7070` 第三欄、存角色欄的指令、另改局部碼的兩旗優先順序。`ifLocal` 僅作反例 |
| `assist-byte.tsv` 27、`assist-stores.tsv` 13 | S+3609 的 25 寫 2 讀；四個函式對 T 的固定加一，`offset` 對 `play-fields`。傳者的 603 另見 `assist-link` |
| `assist-out.tsv` 1,728、`assist-due.tsv` 48、`assist-pairs.tsv` 50 | 三層離手條件、到期的 `v88` 呼址／`arg` 前鍵／`bytes7030` 長度；兩次分別取 S+3609 的分類格與 609 |
| `assist-routes.tsv` 1,856、`assist-trace.tsv` 468、`assist-side.tsv` 96 | 離手、相等到期的分支與寫點，選八條按指令序展開；另查 `5D8DD0` 的備選餘數、取值次數與複製 |
| `assist-aux.tsv` 256、`assist-other.tsv` 1,536、`assist-level.tsv` 11 | 另一物件的索引與加法；兩臂的回鐘、清旗、提示；按例與 `order` 查假設讀值下的上限、餘與商 |
| `assist-lane.tsv` 24、`assist-pass.tsv` 4、`assist-link.tsv` 117 | 六人 `from1`、`to2` 與 `refXZ`，候選人的寬度、截球測試、按 D 再查人；傳接指令的 `step` 不是更新步 |
| `assist-schedule.tsv` 64、`assist-arrival.tsv` 1,238 | 傳接兩份清單、四種起點與步長。各端從套傳球起算，逐步對照動作、持球鍵、待處理狀態和球更新 |
| `assist-press.tsv` 8、`assist-area.tsv` 84、`assist-range.tsv` 12 | 兩次按鍵 20 和消耗；位置、3 內查人、+1780 與 S+3609；四個距離切點和兩邊的相鄰 float |
| `assist-22.tsv` 12、`assist-22-path.tsv` 1,478 | 站姿無方向、局部碼 22，兩張跳表、抽值與待辦。`K + near3 + C1780` 選一路，再依指令序查 |
| `assist-turn.tsv` 408、`assist-fake.tsv` 1,024 | `33:17` 尾的距離、槽與選號；256 個待辦號各給本機和 13，分清消耗、回值和配對號 |
| `assist-handoff.tsv` 20、`assist-turn-path.tsv` 876 | 兩次套組、查解與 `1007`，另查組 33 片尾、`FakeEnd` 及兩號本機與他端的後繼 |
| `assist-clips.tsv` 8、`assist-keys.tsv` 13 | 兩份清單中三段的首末候選；鍵名、幀位和 SAP 偏移。`raw` 是事件比例的原始 bytes |
| `assist-clock.tsv` 112、`assist-remainder.tsv` 1,964、`assist-expiry.tsv` 8,118 | 過渡、13 與通知步；`step + part` 看同一步兩推和剩秒；按清單、步長、過渡、解串和序號重算出手鐘 |
| `assist-origin.tsv` 4、`assist-aim.tsv` 42 | 兩號實際送入的選解點、角值、分區和短值；偏好、退全串、序號與時長，`raw20` 空是未抽 |
| `assist-resolve.tsv` 128、`assist-copy.tsv` 24 | 兩次重測或清零，`at2 / at1` 指 B+1360；v28 欄位和 `1007` 在本機與他端是否套用、寫哪一格 |
| `assist-series.tsv` 16、`assist-run.tsv` 384 | 16 例從接球到片尾或到期。`series` 的 `at2 / at1` 是 C+1780，`shoot / due` 從按 D 數；`run.step` 從接球數 |
| `assist-wait.tsv` 1,536、`assist-last.tsv` 20、`assist-full.tsv` 96 | 固定 .125 秒比較按鍵步，另換清單、步長與過渡查三道時限；到期路徑含提示、加值、報分、回鐘和排球 |
| `assist-receipt.tsv` 12、`assist-sides.tsv` 42 | 三台接球的兩種讀值；14 例逐端分傳、接、離手、到期，`series` 聯回投者那一球 |
| `assist-delta.tsv` 86、`assist-totals.tsv` 84 | 按端與階段查實際加值，再按位移列非零筆與頁長；`seed` 區分從零和同格 255 起算 |
| `assist-gap.tsv` 120、`assist-score.tsv` 30 | W、R 獨立指定，查 2 交前鍵和 1 加 605；Host 按 `series + scenario` 另查讀取、加分與階段 |
| `assist-1350.tsv` 10、`assist-board.tsv` 64 | 指定函式對 B+1350 的直接讀寫；組 18 從四種起點對照舊旗、離手、到期與現鍵／前鍵 |
| `assist-award.tsv` 944、`assist-board-sides.tsv` 384 | 逐步授球點、直寫和待辦先後；兩種版型各三端的 v87、離手、前鍵、計次、另一物件與回鐘 |
| `gauge-init.tsv` 13、`gauge-modes.tsv` 108、`gauge-before.tsv` 5 | [量表](docs/gauge.md#查表時要帶哪些鍵)建構與重置位移、各層 v1 設定的先後、另五處寫 +84 |
| `gauge-values.tsv` 45、`gauge-uses.tsv` 64、`gauge-readers.tsv` 50 | 按索引對初始化和基值，按呼點查傳入的索引；逐函式列取物件、加值與依鍵查作用的直接呼叫 |
| `gauge-sample.tsv` 108、`gauge-gain.tsv` 100 | 按比分、階段與本機隊別查時間項和分差項；固定兩項，重複加到各整格所需次數 |
| `gauge-limits.tsv` 270、`gauge-ledger.tsv` 24 | 相鄰單精度遇到 100、200、300 的原值與限後值；按例與步看另加、扣格、改變旗與報格 |
| `gauge-pass.tsv` 64、`gauge-contact.tsv` 1,620 | 傳者和目標端查 N；另按原組、對方組、C+1444 與兩個引數查碰撞加值、問清及呼點順序 |
| `gauge-block.tsv` 160、`gauge-steal.tsv` 68 | 封阻套用時分施方與投者、現有作用；抄截先看號再看值，兩台的索引與基值不同 |
| `gauge-pick.tsv` 320、`gauge-board.tsv` 192 | 拾球的前鍵、球旗、本人及 a3；搶板按 a5、前鍵、B+1340 與平面距離看 9、41 |
| `gauge-input.tsv` 360、`gauge-space.tsv` 2,048、`gauge-presses.tsv` 20 | 按下和放開的入口；已進 43 後的首個失敗點與清鍵；按和套交替或未套再按的步序 |
| `gauge-pair.tsv` 8、`gauge-apply.tsv` 384、`gauge-list.tsv` 12 | 1045 和 1046 的兩臂、兩欄，按是否本機、找到人與否獨立套用，再用連續讀值看兩份名單和文字 |
| `gauge-send.tsv` 216、`gauge-order.tsv` 8、`gauge-batch.tsv` 32 | 轉交出口、Game 的 L.v62 到 C.v62 和尾段；同一批先讀作用或先讀比分，`goalTier` 是得分當下的讀值 |
| `gauge-expire.tsv` 8、`gauge-tick.tsv` 1,056、`gauge-clear.tsv` 44、`gauge-minute.tsv` 79 | 八種 dt 首次越界、單步的等號及鄰點、問清的五個呼點；79 步比六片、得分、階段與清除確認 |
| `gauge-rate.tsv` 1,008、`gauge-tail.tsv` 512、`gauge-roll.tsv` 224 | K、半徑 3、位置和接球值，查先加、再乘、先限、後加；另試距離 8 兩側與區 12，固定偶比較看原抽值 |
| `gauge-fields.tsv` 3、`gauge-save.tsv` 32、`gauge-points.tsv` 192 | 6702 的第 2、3、4 欄對到 6603 的第 2、7、8 欄；兩個差額寫點、到期另讀作用與 Host 結果 |
| `gauge-opponent.tsv` 216、`gauge-own.tsv` 128 | 覆寫總分、異隊加值和本機對得分的反應；`Dhere` 是讀分當下的 d，而非第八欄 |
| `gauge-lookups.tsv` 15、`gauge-first.tsv` 450、`gauge-later.tsv` 256 | 依鍵取作用的 15 處；相等時第一個 6、後段的節點號和追加命令 3，兩次查的作用來源不同 |
| `gauge-albums.tsv` 21、`gauge-sounds.tsv` 104 | 按入口和參數查 `560270` 的 PE 呼點、C 行、節點與缺檔序；另給移出與忙碌條件，整數鍵不補檔名 |
| `gauge-series.tsv` 90、`gauge-steps.tsv` 1,350、`gauge-far.tsv` 48 | [兩個 W](docs/gauge.md#這一球怎麼數) 各給三種原作用，改一次套用時點；每例從 t=−1 列到 13。另兩台給自己的 R 和 `readAt` |
| `gauge-bind.tsv` 38、`gauge-atlas.tsv` 93、`gauge-layout.tsv` 50 | 按檔與 `child` 回查物件的位移，按 `image` 查來源矩形、非零 alpha 和人工讀字，另按 `number` 查目標 |
| `gauge-flags.tsv` 10、`gauge-tags.tsv` 512、`gauge-names.tsv` 36 | 名牌定位的兩個 byte 寫點、子圖與父件條件；兩層各給三組名字，連續改作用與格數 |
| `gauge-bars.tsv` 44、`gauge-notify.tsv` 23 | 三條進度、滿格件、說明片、可否提出下一級，另給提示連續、暫停與等號的時間 |
| `gauge-art.tsv` 128、`gauge-blink.tsv` 246 | 按層開關、隊、保存作用、分值和第八欄查圖號與等式；兩個容器共用時間，`step + side` 還須先選例 |
| `alley-motion.tsv` 30、`alley-clips.tsv` 74 | [空中接力](docs/alley.md#查表時要帶哪些鍵)的五組號碼、實名、指派與 M／F 段序；查逐字名與真正被選到的兩份清單 |
| `alley-atoms.tsv` 293、`alley-tracks.tsv` 84 | 按段序與原序查檔內比例的四個 byte；從事件位移回查 ORIGIN／BALL 的最近鍵、檔案位置與 XYZ |
| `alley-flags.tsv` 6、`alley-fork.tsv` 256、`alley-hook.tsv` 168 | 按技能槽查旗、商店列和讀點；分開看 S28、S14、S50 與版型，以及按下 F 的 19／32 和鉤射窗 |
| `alley-target.tsv` 17、`alley-guard.tsv` 12 | 按列序比三軸角和入選後的門檻；防守以接者為頂點重找最近人、重讀距離後再問 60° |
| `alley-gaps.tsv` 468、`alley-draws.tsv` 32 | 看 d 與 R 兩組等號、改型前後與未交的去向；按型、接者 F28、抽值順序及鉤射區碼找呼點 |
| `alley-branch.tsv` 14、`alley-reads.tsv` 34、`alley-launch.tsv` 14 | 從型比較的兩條跳向，找每個查詢留下的狀態與每個傳球呼點可用的查出、查入，不按 C 行序推定 |
| `alley-delay.tsv` 72、`alley-link.tsv` 26、`alley-wait.tsv` 14 | 依傳者清單及重查距離算秒數，按型、傳球號及次序看兩次 v124；另看接者先查預設名、再排組 7 哪一號 |
| `alley-schedule.tsv` 768、`alley-poll.tsv` 144 | 同一個 dt 逐端算延後檢查、套段與各通知步；另給球狀態、待辦、遮罩和秒數查問鍵、清鍵與置旗 |
| `alley-window.tsv` 70、`alley-tap.tsv` 328、`alley-steps.tsv` 154 | 以 7 的首次推進為 1，逐步試按；再從兩人開始檢查數，用連續輸入比 `PassIn` 和 `Alleyoop` 當輪的球、角色及旗 |
| `alley-scale.tsv` 7、`alley-finish.tsv` 216、`alley-fork11.tsv` 96 | 按 `AniEnd` 取組 7 的尺度，按位置碼和框距查 11 的號；R>4 另有先行的比較與 v97 |
| `alley-cover.tsv` 980、`alley-band.tsv` 60 | 對手組號和角度如何改底、倍率與扣值；各倍率帶上下界本身和兩旁的 float |
| `alley-base.tsv` 240、`alley-142.tsv` 1,512 | 按位置、K、P+88 和距離比取底；分開給 1.8、3 和 1.2 的防守讀值，看封頂之後另加、再乘 |
| `alley-rate.tsv` 21、`alley-value.tsv` 112 | 兩分、三分的第一式、改值、計數與交接點，偶／奇臂各給 8 個原數試寫 B+1360 |
| `alley-hand.tsv` 12、`alley-aim.tsv` 20、`alley-prior.tsv` 32 | 本機分支、查點與交點、解區和重算尺度；比較有沒有保留組 7 的 Z，另給中心位置，`due` 從換段算 |
| `alley-pool.tsv` 200、`alley-redraw.tsv` 48 | 給角色區碼、近人和偏好抽數查候選序，另給 +2412／2413 看再抽與清零先後 |
| `alley-cut.tsv` 80、`alley-out.tsv` 72 | 接力通知換段時沒交到的同推事件；按號、分值、區、是否本機、掛旗與標記看離手的各呼點 |
| `alley-time.tsv` 536、`alley-clock.tsv` 543 | 各解各步長的解長、限值、離手與到期步；取成功序 0 逐步看雙旗、秒數、片尾和到期 |
| `alley-judge.tsv` 324、`alley-score.tsv` 12 | 按初號、現組號、球旗、持球秒、相等、air 和本機查提示、前鍵與分值；[12 個完整例](docs/alley.md#同一步離手三種到期步)由接球接到報分 |
| `alley-run.tsv` 150、`alley-host.tsv` 96 | [逐步看球](docs/alley.md#離手和到期同一步)的直寫、待辦、備份和持球秒，再改兩次作用與 H+104，對照比分和畫面 |
| `alley-lob.tsv` 32、`alley-flight.tsv` 768、`alley-retest.tsv` 1,536 | 第 24 組各自算球起點、速度與可提 1 的步；逐步以更新後的球作次步輸入，另換試按位置、角色與球旗 |
| `alley-reset.tsv` 128、`alley-board.tsv` 13 | 1018 後哪些條件仍能擋 1011；看回覆、取列、21 讀到的組與距離，及有沒有交補投 |
| `alley-solo.tsv` 50、`alley-upgrade.tsv` 192 | 只按一下時到 `TipIn` 有沒有授球；另改 1748、1338、S10、S11 與抽值，比進 18 和真的選號 |
| `alley-choice.tsv` 39、`alley-follow.tsv` 79 | 餘數覆號與舊尺度、區和單位尺度對照；另改投抽與 Host 條件，查 1016 第四值、第八值及到期 |
| `alley-replay.tsv` 1,188、`alley-sides.tsv` 237 | 從 18 首推跟到到期或無效片尾，按步查兩次授球、前鍵和球旗；三台另看計次、量表、7030、7070 |
| `alley-sn.tsv` 40、`alley-keys.tsv` 19 | `SnAlleyoop`、`SnDunk`、`SnParrr` 原序和隨後一鍵；按整數鍵和呼點對包內檔案、取樣率及格式 |
| `alley-render.tsv` 40、`alley-albums.tsv` 77、`alley-dunk.tsv` 96 | 按 K、命令參數、開關和忙碌查字串入口，依節點原序列目標、有檔和共用；另查 J+20、J+32 對 D 的兩種影響 |
| `deny-door.tsv` 384、`deny-door-path.tsv` 16、`deny-select.tsv` 60 | [空接防守](docs/deny.md#問題索引)一扇門的四個球分支、球 4 問 20 的路徑；組內序選人與四類路由 |
| `deny-keys.tsv` 94、`deny-marks.tsv` 37、`deny-query.tsv` 54 | 三類動作鍵的檔內事件位移與推數；兩份清單的 `Q=f(f(raw)+.1)` 逐列比對，`sameTime` 只看兩邊 raw |
| `deny-limits.tsv` 28、`deny-edge.tsv` 81、`deny-angle.tsv` 7、`deny-fan.tsv` 288 | 四種時間窗與槽端點、單精度鄰值的兩道距離、22.5° 角例與抽值門檻兩側 |
| `deny-pass.tsv` 60、`deny-reset.tsv` 480 | 六種距離 × 五相位的清鐘與 `a.reset`；8 條球路逐步 pre/post，`PassIn=1` 才留 `clearVA` |
| `deny-power.tsv` 576、`deny-cuts.tsv` 22、`deny-draw.tsv` 175 | 576 組倍力拆尾主、11 個存好門檻的兩側切點、175 個切尾試驗，`calls` 都是 `site` 內的呼點 |
| `deny-place.tsv` 160、`deny-dunk.tsv` 33、`deny-delay.tsv` 400、`deny-point.tsv` 48 | 落點量測、灌速三檔、400 組延遲與預測點，各帶浮點分量；`point.u` 接 `delay.u` |
| `deny-meter.tsv` 448、`deny-credit.tsv` 324、`deny-address.tsv` 40 | 448 組計次的 `T:1` 串與殘值、三台帳共用前綴、T+ 列號對照；空路由只落 j=5 診斷列 |
| `deny-state.tsv` 513、`deny-press.tsv` 1,026、`deny-span.tsv` 42、`deny-shift.tsv` 80 | pre/post 兩組狀態列、每步輪詢、範圍分割與移位推算；`state` 末四欄是 `+1720/+1732` |
| `deny-notice.tsv` 96、`deny-notice-path.tsv` 32、`deny-fire.tsv` 24、`deny-return.tsv` 80 | 逐標記通知（**五欄**鍵）、PE 路徑與立清、80 組回覆三段；path 只錄 M 清單 |
| `deny-game.tsv` 27、`deny-round.tsv` 470、`deny-order.tsv` 63、`deny-drain.tsv` 59 | 27 例先後、470 步逐序、兩序對照與消耗；`fire` 空白是該例沒離手 |
| `deny-race.tsv` 2,027、`deny-arrive.tsv` 102、`deny-range.tsv` 26 | 逐（按鍵步,取回覆步）六類決策；逐按到達步彙五欄清單與範圍，合計 2,027 |
| `deny-judge.tsv` 54、`deny-host.tsv` 62、`deny-score.tsv` 27、`deny-reset-order.tsv` 12 | 兩視角判決、62 步 Host 訪問序、27 球比分與 12 列重設序；比分取 me=2 視角 |
| `deny-second.tsv` 1,440、`deny-second-count.tsv` 60 | 1,440 個兩鍵再按探針逐列與 60 列彙總；`beforePop`／`afterOut` 是提 3 的兩個子集 |
| `deny-chain.tsv` 696、`deny-twin.tsv` 109、`deny-catch-host.tsv` 12 | 696 組兩筆排程（552 直接接、144 先封）、109 列雙排、兩初值各一列 |
| `send.tsv` 958 | `lane` 區分主、副線；`bodyBytes` 空白為未定，0 才是空；`checked` 表 C 長度旁證 |
| `receive.tsv` 1,557、`edges.tsv` 283 | 主線讀取 VA 與寬度；同一路由逐轉交展開，所以多於明細的 1,535 列。`edges` 是可能回送的 call，不是應答承諾 |
| `receive-gaps.tsv` 110 | 所有路由都未辨識複製的 42 個 ID，每條路由一列。`kind` 為該路由的判讀，`dataVA`、`nextVA`、`argClines` 為兩個堆疊槽與 C 引數證據 |
| `peer-tx.tsv` 204、`peer-rx.tsv` 278 | 203 個建構與 1 次重設、四個場上層的分派／消費，含未知動態 ID 與只有單邊的列 |
| `peer-branches.tsv` 51 | 場上 10 組差異及反向 `6633` 對照。每個條件或切片一列；`helperBytes` 是該段直接操作全成功時的前進量，空白不當 0 |
| `legacy-files.tsv` 14、`legacy-defines.tsv` 822、`legacy-ids.tsv` 1,289 | [跨版對讀](docs/legacy.md#先分方向再對號)：逐檔 SHA-256、去註解前的行號、前綴與十進位 ID 的聯集。`occurrences` 含重複，`labels` 去重，不按位置配對名稱和來源 |

## 輸入指紋與引用方式

`2013-04-16` 是此儲存庫版本標識。以檔案雜湊限定適用範圍，不由檔名推認其他地區、日期或重編版本也相同。

| 原始檔 | bytes | SHA-256 |
|---|---:|---|
| `FreeStyleU_DEVM.exe.c` | 60,187,124 | `ee63f1f6d678370b390ad81ba22276f7adc4974f39860b28393337a77ed39f1e` |
| `FreeStyleU_DEVM.exe` | 14,745,600 | `c3c13963c663e24457997b9e83cb1d7ccc79eb4d300f93193cd9a08341813914` |
| `game.cfg` | 3,462 | `cf6c45a42b04731b475a14cd103bd1a0afa618fc63d61616a6ee4c64c586a01d` |

- `L478477` 表示反編譯 C 從 1 開始的行號；共 1,981,761 行。檔首為 Hex-Rays 9.5、Visual C++，檔尾 `nfuncs=61650`、`decompiled=59141`。索引以 59,141 個位址區塊定位；並非可編譯原始碼，名稱、型別及控制流需回 PE 核對。
- 此處的反編譯 C 取自 `c50e7db`；[以位址和內容對照 `f216410`](docs/legacy.md#另核反編譯行號)。[`old_sourcefile/`](old_sourcefile) 另有 14 檔、11,169,835 B，見[逐檔指紋、行數與解碼](docs/generated/legacy-ids.md#舊檔輸入)。`H40379` 等標記指舊 `FreeStyle.h` 行號，不是台版 `L` 行號。
- `72AF20`、`sub_72AF20` 是十六進位虛擬位址（VA），不是檔案位移；ID、欄寬與表列除特別註明外為十進位。此 i386 PE 的 ImageBase `0x400000`。`.text`、`.rdata`、`.data` 三節的 VA / raw 起點分別為 `401000 / 1000`、`106D000 / C6D000`、`1181000 / D81000`；只在所驗證的原始區段內可簡化成 `VA − ImageBase`。其他節應照節表換算。
- [client.py](tools/audit/client.py) 負責指紋、PE、函式和輸出。[packets.py](tools/audit/packets.py) 彙整 [wire.py](tools/audit/wire.py)、[dispatch.py](tools/audit/dispatch.py) 與 [peer.py](tools/audit/peer.py)，另以 [gaps.py](tools/audit/gaps.py)、[peer_review.py](tools/audit/peer_review.py) 按路由與分支複核。
- [legacy.py](tools/audit/legacy.py) 先核舊檔指紋，再由 [legacy_ids.py](tools/audit/legacy_ids.py) 接 `packets.py` 的主線與場上索引。只讀文字，不編譯或執行舊程式。
- [assets.py](tools/audit/assets.py) 驅動 [formats.py](tools/audit/formats.py)、[catalog.py](tools/audit/catalog.py) 與 [markup.py](tools/audit/markup.py)。[outfits.py](tools/audit/outfits.py)、[stages.py](tools/audit/stages.py)、[audio.py](tools/audit/audio.py) 分別按物件、場景與聲音複核。場景檢查也會讀 PE 的分隔字元和呼叫位址，不需要 Capstone。
- [ui.py](tools/audit/ui.py) 以 [ui_registry.py](tools/audit/ui_registry.py) 核對登錄鍵、工廠和建構點，用 [ui_calls.py](tools/audit/ui_calls.py) 定位載入、查找及文案，用 [ui_groups.py](tools/audit/ui_groups.py) 核對群組接收者；[ui_assets.py](tools/audit/ui_assets.py)、[ui_templates.py](tools/audit/ui_templates.py)、[ui_maps.py](tools/audit/ui_maps.py) 分別查控制項、動態名稱及地圖。它與資源掃描共用包讀取及原始引用規則，但分開產生報告。
- [gameplay.py](tools/audit/gameplay.py) 將 [能力值與 HUD](tools/audit/abilities.py)、[技能旗標](tools/audit/skill_flags.py)、[單人設定](tools/audit/npc.py)、[訓練與裝備](tools/audit/bonuses.py) 和 [選名](tools/audit/motion_codes.py)、[事件](tools/audit/timelines.py)、[預覽](tools/audit/previews.py) 分開核對。只讀文字常數與腳本字串，不執行 Lua。
- 場上明細仍由 `gameplay.py` 產生：[運算式](tools/audit/shot_inputs.py)、[事件與時間](tools/audit/court_events.py)、[出手分支](tools/audit/releases.py)、[骨軌取樣](tools/audit/origins.py)、[投籃解](tools/audit/solutions.py)、[角色佇列](tools/audit/court_queue.py)、[球狀態](tools/audit/ball.py)、[比分](tools/audit/scoring.py)。[判讀與關聯方式](docs/court.md#重跑與驗收)另列各表的鍵與單位。
- [比賽計時與結果頁](docs/match.md#重跑與驗收)也由 `gameplay.py` 驗證：[計時](tools/audit/clocks.py)、[房間與 HUD](tools/audit/clock_hud.py)、[重新開球](tools/audit/restarts.py)、[撲球](tools/audit/loose_ball.py)、[節間與延長](tools/audit/periods.py)、[讀取路徑](tools/audit/result_cursor.py)、[本機與主線配對](tools/audit/results.py)、[Result 畫面](tools/audit/result_ui.py)、[個人列](tools/audit/result_records.py)、[數值與文字](tools/audit/result_values.py)。
- [升級、商店與背包](docs/economy.md#重跑與驗收)由同一支 `gameplay.py` 重算：[本機成長](tools/audit/growth.py)、[經驗值與升級](tools/audit/advancement.py)、[角色資料](tools/audit/char_feature.py)、[餘額](tools/audit/balances.py)、[共用讀點](tools/audit/shop_fields.py)、[單買](tools/audit/purchases.py)、[結果提示](tools/audit/receipts.py)、[持有物](tools/audit/inventory.py)、[技能店](tools/audit/skill_lists.py)、[技能背包](tools/audit/skill_bag.py)、[遮罩與場上對照](tools/audit/bag_flags.py)。
- [角色外觀與部件組合](docs/appearance.md#重跑與驗收)也由 `gameplay.py` 重算：[本機目錄與外觀清單](tools/audit/wear_lists.py)、[重建與組號](tools/audit/costumes.py)、[標記和排序](tools/audit/channels.py)、[基底與角色分支](tools/audit/wardrobe.py)、[貼圖層序](tools/audit/layers.py)、[色值](tools/audit/pigments.py)、[背號](tools/audit/uniforms.py)、[逐人代入](tools/audit/appearances.py)、[聲音呼叫](tools/audit/voice_sites.py)、[音效選鍵](tools/audit/costume_sound.py)。對 `game.cfg` 只核對 `notspecialvoice` 欄；上表的設定檔雜湊供辨認版本，不要求其他選項逐位元組相同。
- [選角與創角](docs/creation.md#重跑與驗收)沿用 `gameplay.py`：[虛表與控制項](tools/audit/creation_ui.py)、[選角](tools/audit/creation_roster.py)、[條件](tools/audit/creation_gates.py)、[彈窗](tools/audit/creation_menu.py)、[一般頁](tools/audit/creation_normal.py)、[特殊清單](tools/audit/creation_list.py)、[卡片](tools/audit/creation_cards.py)、[選項](tools/audit/creation_options.py)、[名稱與確認](tools/audit/creation_forms.py)、[結果](tools/audit/creation_results.py)、[網咖頁](tools/audit/creation_pc.py)。
- 創角資源另由[預覽入口](tools/audit/creation_preview.py)、[動作組與合入順序](tools/audit/showroom.py)、[十八格名稱與操作](tools/audit/creation_slots.py)、[髮型與臉部供圖](tools/audit/creation_hair.py)對照原包。
- [頻道與大廳](docs/lobby.md#重跑與驗收)也由 `gameplay.py` 重算。從[共用定位](tools/audit/lobby_ui.py)、[多人入口](tools/audit/lobby_entry.py)查[三種頻道表](tools/audit/lobby_channels.py)、[頁籤](tools/audit/lobby_tabs.py)、[選鍵](tools/audit/lobby_choice.py)及[回覆分支](tools/audit/lobby_replies.py)。
- 大廳依序可查[列表讀點](tools/audit/lobby_lists.py)、[補位與移除](tools/audit/lobby_updates.py)、[兩版面板](tools/audit/lobby_panel.py)、[畫列](tools/audit/lobby_rows.py)、[查詢值](tools/audit/lobby_queries.py)、[分頁](tools/audit/lobby_pages.py)、[按鈕開關](tools/audit/lobby_switches.py)與[切頁和更新](tools/audit/lobby_actions.py)。
- 清單操作分為[滑鼠與選單](tools/audit/lobby_menu.py)、[檢查與參加送點](tools/audit/lobby_join.py)、[畫列與取鍵對照](tools/audit/lobby_selection.py)、[開設和直接開始](tools/audit/lobby_quick.py)、[直接輸入房號](tools/audit/lobby_shortcut.py)。
- [房內流程](docs/room.md#重跑與驗收)也用 `gameplay.py`。從[指令與文字定位](tools/audit/room_probe.py)、[入房](tools/audit/room_entry.py)、[房內設定](tools/audit/room_settings.py)、[名單讀取](tools/audit/room_roster.py)查[成員標記與計數](tools/audit/room_members.py)。
- 畫面按[排格與姿勢](tools/audit/room_slots.py)、[面板與位置圖](tools/audit/room_panel.py)、[下拉選單](tools/audit/room_dropdown.py)、[右鍵與給權](tools/audit/room_chief.py)、[等待](tools/audit/room_wait.py)分查，再看[按鈕](tools/audit/room_buttons.py)、[啟用與顯示](tools/audit/room_gates.py)、[準備](tools/audit/room_ready.py)。
- 房內有[動作與確認](tools/audit/room_actions.py)、[箭頭選項](tools/audit/room_options.py)、[練習](tools/audit/room_practice.py)、[倒數與計時](tools/audit/room_counter.py)、[回覆](tools/audit/room_replies.py)。
- 開局分[選載入頁](tools/audit/room_loading.py)、[進度](tools/audit/room_progress.py)、[首次更新和移除](tools/audit/room_complete.py)、[交接與 6031](tools/audit/room_handoff.py)、[分層命令列](tools/audit/room_layers.py)和[Host 與 6024](tools/audit/room_transition.py)。
- [開場與復位](docs/opening.md#重跑與驗收)沿用 `gameplay.py`。從[共用定位](tools/audit/opening_probe.py)查[清單和相機](tools/audit/opening_scenes.py)、[角色](tools/audit/opening_cast.py)、[排程](tools/audit/opening_selection.py)、[逐輪播放](tools/audit/opening_player.py)、[畫面](tools/audit/opening_hud.py)。
- 站位從[球員](tools/audit/opening_roster.py)、[跳球人選](tools/audit/opening_pairs.py)、[向量](tools/audit/opening_vectors.py)查[角色實參](tools/audit/opening_formation.py)。等待分[計數](tools/audit/opening_wait.py)、[Host 計時](tools/audit/opening_host.py)、[暫停](tools/audit/opening_rest.py)、[彈窗](tools/audit/opening_popup.py)、[6602](tools/audit/opening_start.py)和[Game 後續更新](tools/audit/opening_after.py)。
- 撥球依序查[輸入](tools/audit/opening_toss.py)、[距離與高度](tools/audit/opening_reach.py)、[角度](tools/audit/opening_angle.py)、[事件時間](tools/audit/opening_tip.py)、[1017 與回寫](tools/audit/opening_touch.py)、[球權和 1244](tools/audit/opening_control.py)。
- 復位分[兩個首碼來源](tools/audit/opening_reset.py)、[6600 隊別](tools/audit/opening_full.py)、[6601 人選](tools/audit/opening_half.py)、[座標](tools/audit/opening_spots.py)、[重列](tools/audit/opening_return.py)和[繪圖層](tools/audit/opening_render.py)。
- [傳接球](docs/passing.md#重跑與驗收)也由 `gameplay.py` 重算。從[共用定位](tools/audit/passing_probe.py)查[按鍵](tools/audit/passing_keys.py)、[四格和圖號](tools/audit/passing_marks.py)、[更新順序](tools/audit/passing_inputs.py)、[自動選人](tools/audit/passing_selection.py)、[距離](tools/audit/passing_ranges.py)和[技能判斷](tools/audit/passing_skills.py)。
- 從[幾何](tools/audit/passing_intercept.py)、[權重](tools/audit/passing_weights.py)、[時間式](tools/audit/passing_flight.py)和[結果欄](tools/audit/passing_outcomes.py)，追到[傳球與查時配對](tools/audit/passing_launch.py)、[近兩路](tools/audit/passing_short.py)、[遠兩路](tools/audit/passing_long.py)、[事件差](tools/audit/passing_timing.py)、[六人例](tools/audit/passing_example.py)和[名單加值](tools/audit/passing_matrix.py)。
- 另查[空接提示](tools/audit/passing_signal.py)、[第 24 組](tools/audit/passing_special.py)、[改碼與重算](tools/audit/passing_adjust.py)。[傳者](tools/audit/passing_sender.py)與[接者](tools/audit/passing_receiver.py)分別排程，依[選段](tools/audit/passing_playback.py)查[逐輪通知](tools/audit/passing_notices.py)、[球權](tools/audit/passing_events.py)、[掉球向量](tools/audit/passing_loose.py)和[姓名與特效](tools/audit/passing_hud.py)。
- 場上三個動作另有[呼叫和欄長](tools/audit/passing_relay.py)、[短值精度](tools/audit/passing_precision.py)、[佇列對照](tools/audit/passing_queue.py)、[本機判斷](tools/audit/passing_filter.py)及[角色紀錄](tools/audit/passing_records.py)。動作後續看[片尾分派](tools/audit/passing_finish.py)、[前鍵與角度](tools/audit/passing_support.py)、[接球後的快速運球](tools/audit/passing_dribble.py)。
- [移動與碰撞](docs/movement.md#重跑與驗收)的[共用定位](tools/audit/step_probe.py)、[外層順序](tools/audit/step_frame.py)、[按鍵](tools/audit/step_keys.py)、[分派](tools/audit/step_dispatch.py)、[角度](tools/audit/step_heading.py)、[起停](tools/audit/step_start.py)、[交接](tools/audit/step_apply.py)與[轉身](tools/audit/step_turn.py)。
- 分開追[倍率](tools/audit/step_rate.py)、[繪圖列](tools/audit/step_render.py)、[選段](tools/audit/step_clips.py)、[循環與拍球](tools/audit/step_bounce.py)、[向量與畫面跟隨](tools/audit/step_spatial.py)；角色另有[分組更新](tools/audit/step_tick.py)、[速度採樣](tools/audit/step_meter.py)、[體力](tools/audit/step_energy.py)、[加速](tools/audit/step_dash.py)、[位移](tools/audit/step_speed.py)和[場界](tools/audit/step_bounds.py)。
- 從[距離和分支](tools/audit/step_contact.py)、[逐次測試](tools/audit/step_odds.py)、[結果改寫](tools/audit/step_result.py)追到[掉球](tools/audit/step_drop.py)、[1021 欄位](tools/audit/step_relay.py)與[讀回分派](tools/audit/step_receive.py)。[六人例](tools/audit/step_example.py)沿用傳球例座標，另設本機為 7。
- [掉球與爭搶](docs/pickup.md#重跑與驗收)的[共用定位](tools/audit/pick_probe.py)、[物理物件與場界](tools/audit/pick_space.py)、[求根與反彈](tools/audit/pick_flight.py)、[球更新與碰點](tools/audit/pick_ground.py)。從[組分派](tools/audit/pick_gates.py)比較[卡位](tools/audit/pick_box.py)、[普通撿球](tools/audit/pick_normal.py)、[按住與消耗](tools/audit/pick_held.py)及[撲球](tools/audit/pick_dive.py)。
- 按[提案](tools/audit/pick_request.py)、[兩條層路徑](tools/audit/pick_relay.py)、[Host](tools/audit/pick_host.py)、[接收](tools/audit/pick_receive.py)、[取列](tools/audit/pick_pop.py)、[套用](tools/audit/pick_apply.py)追到[角色和球權](tools/audit/pick_award.py)。另查[聲音](tools/audit/pick_render.py)、[動作紀錄](tools/audit/pick_history.py)及[畫面球的取位](tools/audit/pick_view.py)。
- 對照[兩份清單](tools/audit/pick_clips.py)、[軌跡取樣](tools/audit/pick_sample.py)、[事件分派](tools/audit/pick_events.py)與[兩個角色的進度](tools/audit/pick_notices.py)。另從[二按](tools/audit/pick_quick.py)、[兩次找人](tools/audit/pick_targets.py)、[片尾](tools/audit/pick_finish.py)追到[專用傳球](tools/audit/pick_pass.py)和[接者待播](tools/audit/pick_chain.py)；[六人例](tools/audit/pick_example.py)接上第 5 輪退位後的實際計算值。
- [主動抄截](docs/steal.md#重跑與驗收)從[共用記號](tools/audit/steal_probe.py)、[按鍵](tools/audit/steal_keys.py)、[球時計](tools/audit/steal_clock.py)、[對象表](tools/audit/steal_targets.py)及[取點](tools/audit/steal_space.py)追到[版型](tools/audit/steal_modes.py)、[矩陣與加項](tools/audit/steal_adjust.py)、[圈內倒數](tools/audit/steal_zone.py)、[首值與次值](tools/audit/steal_odds.py)、[抽值](tools/audit/steal_draw.py)和[實參來源](tools/audit/steal_calls.py)。
- 對讀 [1009](tools/audit/steal_relay.py)、[Host](tools/audit/steal_host.py)、[取列和直呼](tools/audit/steal_pop.py)、[兩人改號](tools/audit/steal_apply.py)、[計次與提示](tools/audit/steal_effects.py)、[事件和授球](tools/audit/steal_event.py)、[撥球起點與飛行](tools/audit/steal_drop.py)。
- 從[歷史與倍率](tools/audit/steal_history.py)、[選名](tools/audit/steal_clips.py)、[骨軌](tools/audit/steal_track.py)到[通知與換段](tools/audit/steal_notices.py)、[畫面重連](tools/audit/steal_view.py)、[聲音](tools/audit/steal_sounds.py)及[片尾](tools/audit/steal_finish.py)。另查[投籃中斷](tools/audit/steal_counter.py)和[傳球前驅](tools/audit/steal_pass.py)；[六人例](tools/audit/steal_example.py)從 2 的卡位取得接到 7 的抄截，交換通知當步的順序。
- [被抄時的投籃](docs/jumper.md#重跑與驗收)從[共用記號](tools/audit/jumper_probe.py)、[載入側別與參考點](tools/audit/jumper_side.py)接到[計次](tools/audit/jumper_attempt.py)、[比較與重抽](tools/audit/jumper_draw.py)、[改號路徑](tools/audit/jumper_route.py)、[歷史與選名](tools/audit/jumper_play.py)、[分區取點](tools/audit/jumper_origin.py)和[候選與原序號](tools/audit/jumper_pool.py)。
- 另查 [1007](tools/audit/jumper_relay.py)、[兩邊的通知](tools/audit/jumper_notices.py)、[離手與角色計時](tools/audit/jumper_release.py)、[到期](tools/audit/jumper_expiry.py)和[三份比分](tools/audit/jumper_score.py)；分別驗算[曲線取樣](tools/audit/jumper_curve.py)、[球狀態與初速](tools/audit/jumper_ball.py)、[段界時間窗](tools/audit/jumper_edges.py)及[聲音與籃框](tools/audit/jumper_sounds.py)。
- 從[共用解的指標來源](tools/audit/jumper_shared.py)、[畫面球與角色連結](tools/audit/jumper_view.py)、[新建順序與矩陣](tools/audit/jumper_order.py)推到[兩個寫者](tools/audit/jumper_flight.py)；[六人例](tools/audit/jumper_example.py)重算三組位置下的 2 與 7，再對齊離手、片尾、到期、取位與計分。
- [投失搶板](docs/rebound.md#重跑與驗收)從[共用記號](tools/audit/board_probe.py)、[首末段與通知](tools/audit/board_clips.py)、[D 鍵](tools/audit/board_input.py)、[角色與現組](tools/audit/board_gate.py)和[待傳、火鍋人選](tools/audit/board_context.py)推到[卡位與距高](tools/audit/board_reach.py)、[方向](tools/audit/board_direction.py)、[外推與現位](tools/audit/board_predict.py)及[強力籃板與再判](tools/audit/board_style.py)。
- 對照 [1011 的 Host](tools/audit/board_host.py)、[兩種動作的欄位](tools/audit/board_relay.py)、[取列與歷史](tools/audit/board_apply.py)、[兩條軌的縮放](tools/audit/board_shape.py)、[邏輯授球](tools/audit/board_touch.py)和[畫面連結](tools/audit/board_render.py)。另查[連按與技能](tools/audit/board_second.py)、[選號和第二次比較](tools/audit/board_finish.py)、[取點和選解](tools/audit/board_origin.py)。
- 從 [1016 的 Host](tools/audit/board_follow.py)追到[回覆換解](tools/audit/board_return.py)、[補投通知和到期](tools/audit/board_release.py)。用[投失後逐步球位](tools/audit/board_live.py)分別重算[兩台各按一次](tools/audit/board_example.py)和[其中一人再按](tools/audit/board_chain.py)。
- [火鍋與截球](docs/block.md#重跑與驗收)從[共用定位](tools/audit/block_probe.py)、[首位對手](tools/audit/block_route.py)、[邏輯與繪圖選段](tools/audit/block_clips.py)回查[上一球](tools/audit/block_prior.py)。另給[跳投](tools/audit/block_start.py)，對照[距離與時間](tools/audit/block_range.py)、[抽值和改號](tools/audit/block_draw.py)、[分差四格](tools/audit/block_adjust.py)、[取樣](tools/audit/block_predict.py)和[兩向量](tools/audit/block_vector.py)。
- 比較 [1008 的 Host](tools/audit/block_host.py)、[欄位與換側](tools/audit/block_relay.py)、[套用與歷史](tools/audit/block_apply.py)和[第二下](tools/audit/block_second.py)。把[角色通知](tools/audit/block_notices.py)、[繪圖連結](tools/audit/block_render.py)與[球待辦](tools/audit/block_ball.py)分開重算。
- 沿[兩人 23 例](tools/audit/block_example.py)對照[420 組次序與計分](tools/audit/block_race.py)、[封後的搶板](tools/audit/block_next.py)。另查[灌籃分支](tools/audit/block_drive.py)、[取點與改按 S](tools/audit/block_contact.py)及[重投與備存](tools/audit/block_retry.py)。
- [被封後改投](docs/retry.md#重跑與驗收)沿[共用記號](tools/audit/retry_probe.py)核[兩份歷史和實段](tools/audit/retry_play.py)、[選解](tools/audit/retry_select.py)、[離手與兩人片尾](tools/audit/retry_notices.py)，從[逐員時序](tools/audit/retry_clock.py)、[備存生命期](tools/audit/retry_cache.py)追到[到期三個出口](tools/audit/retry_due.py)。
- 分別重算 [Host 與雙鐘](tools/audit/retry_host.py)、[報告和比分](tools/audit/retry_score.py)、[畫面重連](tools/audit/retry_view.py)、[球位與接地](tools/audit/retry_ball.py)和[段界、聲音鍵與兩個旗](tools/audit/retry_sounds.py)。
- 用[逐員輪詢](tools/audit/retry_gate.py)決定誰能提案，再比[預測與門檻](tools/audit/retry_reach.py)、[Host 兩筆的順序](tools/audit/retry_claim.py)及[回覆、縮放與授球](tools/audit/retry_award.py)。
- [跨版與計次](docs/legacy.md#重跑與驗收)的場上部分由 `gameplay.py` 核對：[類別與動作](tools/audit/legacy_court.py)、[用途和位移](tools/audit/legacy_layout.py)、[逐號設列與十四格](tools/audit/playdata.py)、[虛表與開關](tools/audit/play_modes.py)、[非零彙總](tools/audit/play_totals.py)、[讀改寫與分路](tools/audit/play_writes.py)、[封阻三端](tools/audit/block_records.py)、[搶板與補投](tools/audit/board_records.py)。
- [投籃與助攻](docs/assist.md#重跑與驗收)同由 `gameplay.py` 重算。按[共同記號](tools/audit/assist_probe.py)對照[球更新](tools/audit/assist_ball.py)、[兩種分類](tools/audit/assist_kind.py)、[離手與到期條件](tools/audit/assist_records.py)、[指令後繼與計次寫點](tools/audit/assist_paths.py)及[另一組加法](tools/audit/assist_extra.py)。
- 從[原目標接球](tools/audit/assist_pass.py)、[站姿按 D](tools/audit/assist_shot.py)追到[轉身和假投](tools/audit/assist_turn.py)、[換段與計時](tools/audit/assist_clock.py)、[兩次選解](tools/audit/assist_aim.py)。分開核對[一球的逐步值](tools/audit/assist_series.py)、[三端與 Host](tools/audit/assist_sides.py)和[補投再授](tools/audit/assist_board.py)。
- [量表與加分](docs/gauge.md#重跑與驗收)由 `gameplay.py` 核對。用[共用記號](tools/audit/gauge_probe.py)比對[初始化](tools/audit/gauge_start.py)、[基值來源](tools/audit/gauge_source.py)、[累積與分格](tools/audit/gauge_meter.py)、[逐事件查人](tools/audit/gauge_events.py)。從[按 Space](tools/audit/gauge_space.py)、[作用與報格](tools/audit/gauge_relay.py)追到[同一步的順序](tools/audit/gauge_order.py)和[三級計時](tools/audit/gauge_clock.py)。
- 分開重算[出手乘法](tools/audit/gauge_rate.py)、[差額與比分](tools/audit/gauge_points.py)、[投者提示](tools/audit/gauge_cues.py)與[音效讀點](tools/audit/gauge_sound.py)，用[三端時間線](tools/audit/gauge_series.py)接回助攻例。交叉核對[圖集與圖件](tools/audit/gauge_atlas.py)、[名牌與同名](tools/audit/gauge_tags.py)和[進度、算式與共用時間](tools/audit/gauge_hud.py)。
- [空中接力](docs/alley.md#重跑與驗收)由 `gameplay.py` 核對。從[兩份選名](tools/audit/alley_probe.py)、[檔內鍵與軌](tools/audit/alley_catalog.py)接[技能和隊友](tools/audit/alley_entry.py)、[防守及分型](tools/audit/alley_guard.py)、[三支函式的傳球呼點](tools/audit/alley_launch.py)，重算[雙端起播](tools/audit/alley_link.py)與[按鍵窗](tools/audit/alley_window.py)。
- 接者依次看[選號](tools/audit/alley_finish.py)、[防守角](tools/audit/alley_cover.py)、[實際比較值](tools/audit/alley_rate.py)、[查點與選解](tools/audit/alley_aim.py)、[離手與到期](tools/audit/alley_clock.py)、[球、提示與比分](tools/audit/alley_score.py)。組 24 另從[傳出到逐步球位](tools/audit/alley_lob.py)、[兩次 D](tools/audit/alley_board.py)查到[補投與再授](tools/audit/alley_follow.py)。分開比[事件與兩種音效入口](tools/audit/alley_sound.py)。
- [空接防守](docs/deny.md#重跑與驗收)由 `gameplay.py` 核對。從[共用常數](tools/audit/deny_probe.py)、[一扇門的四個球](tools/audit/deny_entry.py)、[三類動作鍵](tools/audit/deny_keys.py)接[四種時間窗](tools/audit/deny_gate.py)、[兩台讀秒與清鐘](tools/audit/deny_clock.py)、[倍力與切尾](tools/audit/deny_draw.py)、[落點與預測](tools/audit/deny_vector.py)，重算[計次與 T+ 列號](tools/audit/deny_meter.py)、[輪詢與移位](tools/audit/deny_steps.py)。
- 通知與回覆分開看[逐標記、路徑與立清](tools/audit/deny_reply.py)、[27 例先後與兩序](tools/audit/deny_game.py)、[取回覆步競逐](tools/audit/deny_race.py)、[兩視角判決與比分](tools/audit/deny_score.py)。另查[兩鍵再按](tools/audit/deny_second.py)與[兩筆排程](tools/audit/deny_catch.py)的 696 組次序。
- [Packet 線上格式](docs/packet.md)由 [packet_wire.py](tools/audit/packet_wire.py) 逐位重算並 round-trip：[CTCPPacketCoder](old_sourcefile/CTCPPacketCoder.cpp) 與受審版互為鏡像，`Encryption.h` 的 shifts/incs 由 `C73070` 常數存入還原；握手 `11` 的 body +3/+7 兩把鍵各 XOR 寫死掩碼 `0x453AB2F9`/`0x177EEA12`；[CUDPPacketCoder](old_sourcefile/CUDPPacketCoder.cpp) 金鑰固定。
- [PacketDef.h 結構](docs/generated/packet-def.md)由 [packet_def.py](tools/audit/packet_def.py) 稽核：438 條數字定義、6 個同值重名、15 組同號多名（含 1003/1004/1013/1014/1023/1024 場上與大廳跨族撞號、6611 兩向同號）；方向×編號對照見 [legacy-ids.md](docs/generated/legacy-ids.md)。
- [CUDPClient 可靠層](docs/generated/udp-client.md)由 [udp_client.py](tools/audit/udp_client.py) 稽核（cp949 四檔 SHA 鎖定）：`Send_DPM` 雙包法（前包隨本包同批再送、PacketID 1..65534 去重、0 號不處理、只客戶端→Host）、可靠/不可靠兩送徑、Peer 模型與系統佇列；重傳計時與 Ack 格式在佚失的 `CReliableSender`，不還原。
- [缺檔結構殘跡](docs/missing-structures.md)四級復原全表：`CPacketComposer`/`CPacketDecomposer`/`_PEER_INFO` 自 [FreeStyle.h](old_sourcefile/FreeStyle.h) 型別庫全復原（UDP 頭六欄鐵證、DPM 失包表 10 格、RTT）；`CLurkerTimer` 自 .c 二進位復原（0x18 QPC 毫秒計時器單例）；`CListBuffer`/`CReliableSender`/`CPeerMap`/`CReceiver` 僅呼叫點介面；`PACKET_TYPE_*`/`PEERID_*` 僅名，值不還原。
- [FS*Common body 詞彙](docs/generated/fs-common.md)由 [fs_common.py](tools/audit/fs_common.py) 稽核：42 個結構 packed 寬度、認證長度常數、位置/模式代碼、寫死 `GAMEKEY "A187FC0631150D53"`（受審版 13 處同字面 strcpy）；[42 個收端缺口 ID](docs/generated/receive-gaps.md)對讀 8 有名/34 無名，ID↔結構對應佚失不還原。
- [test_audit.py](tools/audit/test_audit.py)、[test_loading.py](tools/audit/test_loading.py)、[test_ui.py](tools/audit/test_ui.py)、[test_gameplay.py](tools/audit/test_gameplay.py)、[test_court.py](tools/audit/test_court.py)、[test_match.py](tools/audit/test_match.py)、[test_economy.py](tools/audit/test_economy.py)、[test_appearance.py](tools/audit/test_appearance.py)、[test_creation.py](tools/audit/test_creation.py)、[test_lobby.py](tools/audit/test_lobby.py)、[test_room.py](tools/audit/test_room.py)、[test_opening.py](tools/audit/test_opening.py)、[test_passing.py](tools/audit/test_passing.py)、[test_step.py](tools/audit/test_step.py)、[test_pick.py](tools/audit/test_pick.py)、[test_steal.py](tools/audit/test_steal.py)、[test_jumper.py](tools/audit/test_jumper.py)、[test_board.py](tools/audit/test_board.py)、[test_block.py](tools/audit/test_block.py)、[test_retry.py](tools/audit/test_retry.py)、[test_legacy.py](tools/audit/test_legacy.py)、[test_assist.py](tools/audit/test_assist.py)、[test_gauge.py](tools/audit/test_gauge.py)、[test_alley.py](tools/audit/test_alley.py) 與 [test_deny.py](tools/audit/test_deny.py)、[test_packet.py](tools/audit/test_packet.py) 共 3,298 個合成測試，涵蓋截斷、錯誤位移、尾段、重鍵、原始檔名、骨架、音訊幀、堆疊槽、互斥分支、按鈕狀態、文案接收者、地圖順序、能力欄互換、旗標缺口、選名覆寫、重複事件、取樣捨入、分區邊界、空曲線、佇列位移、比分圖集、計時門檻、延長分支、同長不同讀法、個人列排序、文字欄空白、零尺寸目的格、倒數、成長起算級、升級寫入時機、貨幣欄序、選項加總、背包分頁、遮罩差異、外觀重建、貼圖平手、背號取格、同鍵音效、選角查鍵、跨頁欄位、游標回繞、按鈕與點擊不對稱、重名預覽、後備品名、頻道排序、頁籤值、列表補位、空列取鍵、快捷按鈕、房號讀序、標記與刪除、準備格、等待暫存、計時比較、進度數字、移除載入層、分層容量、場景續接、跳球排位、停片、計時落差、側別等號、撥球事件、選中與同隊、繪圖回指、四格建表、截取順序、結果改寫、查時與待播、持球鍵、過渡與通知、片尾分支、斜向重排、兩種加速、場界、退位與分離、逐次抽樣、掉球後拍球、反彈與折回、撲球與卡位、爭搶先後、雙時限、畫面取位、撲接快傳、抄截兩關與重選、回零與授球、事件前中斷、同步先後、換側與投籃區、再抽與選解、曲線起點和外推、離手與到期、共用節點與段界重報、Host 和畫面比分、搶板預測與現位、兩人先後與延遲、同名段和骨軌缺口、連按改組、補投同窗與分步、火鍋改號與負秒、截球與舊段、到期與兩次待辦、封後搶板、灌籃改投與備存先後、清標和取值、先退與報零、改投後的重連、搶板與延遲授球、舊檔宣告、同號異向、首異與回寫、封阻分欄和片尾、非零彙總分段、候選寬度、片尾剩秒、兩次選解、三秒等號、逐端前鍵與同人再授、跨格前後值、使用與確認次序、六十秒界線、兩個倍率、差額與作用、提示音入口、同名換圖、雙側計時、傳球型分支排除、接力晚置、舊尺度與選解、同輪離手到期、拋球再判、第四值與聲音、重複表名、分批匯出及輸出失敗、側距等號與重讀距不含、float 鄰值、兩鍵再按、離手後再提案、計次列號、通知五欄鍵、兩視角判決與兩筆排程、8-byte 兩向置換與金鑰演化、tag 失步、UDP 固定金鑰、握手掩碼與 PacketDef 重名撞號、DPM 雙包與去重、GAMEKEY 跨版同值與結構寬度、副線 9005 自適應遲到門檻、主線 67xx 送端族與單邊 ID 負面掃描、8066 組態狀態碼與 9002 回程令牌、67xx UI 事件觸發與副線拆除、主線餵入器五型名冊與變化偵測矩陣、8065 觀戰請求與 session 語境欄位、6017 三副本 type-2 佈局分歧與泵 fallback、case-1 全佈局 15 命名欄與同序驗證、6030 尾段分歧與 +4760 相位唯讀、8066 四副本缺分支、缺檔結構殘跡四級復原、UDP 頭結構↔線格式對質、TCP 8-byte 框鏡像逐位元閉環、金鑰生命週期 Encryption.h 值落定、6896 性別補償與 type-2 雙寫、6030 同系列隊旗與臉→系列查表、入場結構 reset-before-parse 與 8070 widget 操作、六無名欄用途反推命名與第四副本、特效鏈閉環（5211 資源映射表）與證據完整性審計（歷史行號錨常駐回歸）、主線消息分派全表（1,548 列/30 分派器＋拉式泵 300 列＝VSLogic 221＋GameLogic 79、另 Common 推式 61 列；十進/十六進 case 全收 74 列補完）與 TCP/UDP Client 狀態機（連線生命週期）、設計包總覽交叉索引（server-design §8）與端到端跨層流實例（flows §7）與 5002 聊天訊息族（17 層 twin wire 佈局）與疑慮/硬編碼/缺失系統盤點（key-schedule 機械對照＋殘件定案）與線編碼操作序源對照（GenClientKey/GenTag/Encode/DecodePacket）與 Packet 語意統合表（五標頭 489 命名/100 欄位註解 × 線上證據 × Asset 文案三源交叉）與遊戲層拉式泵路由圖（VSLogic sub_A60CD0 221 碼三路由、GameLogic sub_A28430 雙樹 rebase 79 碼自證、Common sub_5ECE70 61 碼、房間族 21 碼 delegate#62、比較臂 21 碼 verbatim）、gameid 更名流兩側對質（8102/8104 出站體 × 8101/8103/8105 收方讀序 × UI id/name 槽 × 文案語意）與普查雙修（`_`-起函體盲區＋`(_BYTE *)` 寬則，106→166 碼）等案例。
- [server/](server/)＝**TypeScript 7.0.2 + Bun 1.4.5 + SQLite 伺服器實作**（終極目標）：wire 編碼逐位元移植（主向量 `cdfa888c11881212101312` 對號）、握手 10/11/12（flows.md §7.1）、心跳/版檢/認證 1003（R54 仲裁序 UserID[15]→UKey[33]）＋SQLite accounts/users/sessions、17 handler 全鏈（含 gameid 更名流 8100–8105，[peer.md §21](docs/peer.md)）——bun test 77 測（12 檔：wire 向量、e2e 真 TCP、avatar/chat/invite/room/gameid 單元）＋tsc --noEmit 為其門；待實作面按 [server-design §9.2](docs/server-design.md#9-實作工流typescript--bun--sqlite-伺服器r56-起) 綱領推進。
