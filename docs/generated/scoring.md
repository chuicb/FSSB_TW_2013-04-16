# 從出手記號到主客隊比分

[完整例子與限制](../court.md) · [球狀態](ball-states.md) · [場上訊息](peer.md) · [工具](../../tools/audit/scoring.py)

## 四種訊息，四件不同的事

`H` 是 Host，`L` 是遊戲邏輯層，`B` 是球，`P` 是場上紀錄，`C` 是角色。由 `peer.py` 重新建立收送索引，再逐欄核對 C 的實參、PE 的直接呼叫及各接收暫存槽。`b / i / f` 是三種 helper，各處理 1 / 4 / 4 B。只計有走到且成功的讀寫，不是網路總長。

| ID | 建構 | 形狀 | 接收層 | 處理 | PE 讀取點（依次） |
| --- | --- | --- | --- | --- | --- |
| 6602 | A47220 | i×3,f | Game | A35060 | A352DC, A352E8, A352F4, A35300 |
| 6602 | A47220 | i×3,f | GamePractice | 9A2600 | 9A26A1, 9A26AD, 9A26B9, 9A26C5 |
| 6602 | A47220 | i×3,f | GamePlayGround | 981250 | 9812F1, 9812FD, 981309, 981315 |
| 6703 | A37780 | b,b | Host | A47FA0 | A47FCF, A47FDB |
| 6702 | A37650 | b×4,i | Host | A481F0 | A4826A, A48276, A48282, A4828E, A4829A |
| 6603 | A47360 | b×8 | Game | A35800 | A35890, A3589F, A358AB, A358B7, A358C6, A358D5, A358E4, A358F0 |
| 6603 | A47360 | b×8 | GamePractice | 99FB30 | 99FB8F, 99FB9E, 99FBAA, 99FBB6, 99FBC5, 99FBD4, 99FBE3, 99FBEF |
| 6603 | A47360 | b×8 | GamePlayGround | A35800 | A35890, A3589F, A358AB, A358B7, A358C6, A358D5, A358E4, A358F0 |

各欄在 `score-fields.tsv` 按接收層展開；`ebpOff` 是讀端暫存的有號 byte 位移，不是訊息位移。欄序從 1 起，表示上述建構函式內的來源。

| ID | 欄序 | 讀寫 | 來源或用途 |
| --- | --- | --- | --- |
| 6602 | 1 | i | A58FF0 回傳 |
| 6602 | 2 | i | H+104 → B+1376 |
| 6602 | 3 | i | 11B6078 |
| 6602 | 4 | f | (餘數+12)/2 |
| 6703 | 1 | b | P 首值 |
| 6703 | 2 | b | B+1372 |
| 6702 | 1 | b | P 首值 |
| 6702 | 2 | b | 0 或 B+1372 |
| 6702 | 3 | b | L+868 低位元組 |
| 6702 | 4 | b | 當下修正碼低位元組 |
| 6702 | 5 | i | B+1360 |
| 6603 | 1 | b | 6702 第 1 欄 |
| 6603 | 2 | b | 6702 第 2 欄 |
| 6603 | 3 | b | 0 |
| 6603 | 4 | b | H+208 低位元組 |
| 6603 | 5 | b | 1 |
| 6603 | 6 | b | H+212 低位元組 |
| 6603 | 7 | b | 6702 第 3 欄 |
| 6603 | 8 | b | 6702 第 4 欄 |

## 到期不代表加分

- `A47220` L839255–839267 將第一個 `AEAA00` 的回傳值（0 改 10000）放 H+104，寫在 **6602 第二欄**。Game `A3531D`、PlayGround `981326`、Practice `9A26DF` 都將第二欄存進 B+1376。第四欄的餘數來自另一次 `AEAA00 % 5`。
- `4E6CBA` 的 6703 是 `4E6960` 通過 `5813C0` 後的分支（L208937、208975–208976），非每次 `ShootOut` 都有；不在 L208927 的 +1737 判斷內。`A47FA0` L839548–839577：若 `(H+264=0 且 H+192≤0)` 或 H+100 非零，清 `11B6081`，否則置 1。這不是比分。
- `4859C3 / 962A85 / 969690 → 4E4270`。C+1738 非零時累加 C+1828，嚴格超過 C+1724 才進 L208040 以下；C+2024 非零另有提前返回。`4E43E5` 比 B+1360 和 B+1376。
- 不等：`4E57BC` 經 `5813C0` 可將 6702 第二欄設 0。相等：`4E4E20` L208465–208471 可帶 B+1372，還要看 `5813C0`、B+1284 與 P 首值、C+1395 等條件。`4E59C6` 的球狀態 2 入列是共用路徑，不代表一定投失。

## 第二欄不是全部的加分量

下文 `b1…b4, i` 是 **6702**。`A37650` L832020–832030 的 b3 取 L+868 低位元組；b4 另取當下 `549CA0()` 指向的 +84、+60 兩值異或結果的低位元組。b3、b4 不是同一個量。

`A1BDA0` L820795–820801、`A1ECE0` L822126–822131 先清 L+868。若 `549CA0()` 所指 +4 非零，寫 `439260(x)−x`；1007 用 a13，1016 這裡用常數 2。Practice `991450 / 992460` 對照點只見清零。`439260` L130273–130283 看的是完整 DWORD 異或碼，不能用稍後的 b4 反推出當時的值。

| 當時的碼 | 439260(x) | 差值 | x=2 時差值 | x=3 時差值 |
| --- | --- | --- | --- | --- |
| 1 | x+1 | 1 | 1 | 1 |
| 2 | 2x | x | 2 | 3 |
| 3 | x+2 | 2 | 2 | 2 |
| 其他 | x | 0 | 0 | 0 |

### Host 實際寫入的地方

1. `A481F0` L839635–839646：先清 H+136、132。`11B65C0 ≠ 2` 或 H+101 非零才進讀取分支；讀完將 `11B65C0` 設 2，清 H+128。
2. L839663–839676：b2 非零、i 等於 H+104、`11B6084=1`，且 `11B6081` 非零、H+264=1、或（H+264=0 且 H+192>0）至少一項成立。以 b1 查 `57B2B0`；紀錄 +32 為 0 時 `A483B8` 累加到 H+208，為 1 時 `A483DF` 到 H+212。兩者加的都是零擴展後的 **b2+b3**。
3. L839678–839698 同一通過分支可查另一筆紀錄、將 `11B6084` 設 5，呼叫 `A47360`、`A489A0`。它們不在隊號 0 或 1 的兩個加法小分支內。再往下 `Home: %d , Away: %d!!` 提供比分順序旁證。
4. `A48538` 清 `11B6081`。L839712–839713 的 H+264=1 才測 `A59430`：任一分數達 H+268；若 info+4760=2 且 H+200=1 則門檻改 H+272。達標進 `A59150`，另有 `A47CA0` 的 6607 路徑；見 [6607 讀寫差異](peer-differences.md)。這不是主線 Result 7052。

## 另有主 TCP 呼叫，不混入 6603

沿同一組邏輯層虛表核對；重用 `wire.describe_write` 由 PE 的游標增量判讀。`7014 / 7070` 在上述寫端看 `info+4740` 是否為 0、16、128，練習版 `7014` 另有條件，`6028` 的 `info+4740` 要為 0 或 128。這些是可能送出的統計相關資料，不是 Host 加法的回覆。

| 主線 ID | 函式 | 送點 | C 行 | 欄寬 | 本例 |
| --- | --- | --- | --- | --- | --- |
| 7014 | A2BED0 | A2BFAB | 827479 | 4 | Game / PlayGround v86 (+344)，本例來源 B+1372 |
| 7014 | 9A77B0 | 9A78BD | 761543 | 4 | Practice v86，另看 L+104 所指 +12 |
| 7070 | A2C000 | A2C13B | 827511 | 4×3 | v110 (+440)；0 或 B+1372、B+1372、A3D270(C+1480) |
| 6028 | A489A0 | A48AB4 | 839865 | 4×3 | Host A481F0 → A489A0，6702 的前三欄各擴成 DWORD |

## 6603 經本機命令 1 到介面

`A47360` L839313–839326 發八個 byte；主客總分只取各自低位元組。下表「寬度」是接收端重新整理給畫面的本機資料，非場上讀入寬度。按第一參數為 1 追 v40 的可達呼叫候選。

| 接收 | 畫面 | 寬度 | 本機 B | v40 call | v40 | 到 69C910 |
| --- | --- | --- | --- | --- | --- | --- |
| A35800 | 5 | 4×5,1×3 | 23 | A35CBC | 685F30 | 686263 |
| 99FB30 | 52 | 4×4 | 16 | 99FDAE | 937D00 | 937FCF, 9380BE |

- Game / PlayGround `A35800` L831170–831228 的 `info+4740 & 0x10` 必須為 0。以第 4、6 欄**覆寫** L+752、756；前四個 DWORD 來自第 3…6 欄，後接隊號候選及第 2、7、8 欄。Practice `99FB30` L758795–758821 同樣存兩個總分，但此處給畫面只見前四個 DWORD，不套用 Game 的附加顯示。
- `685F3C` 的畫面 +257、Practice 的 +1644 等會影響分支。`69C910` L416465–416485 循環兩次，每次取第二個 DWORD 當新值；依迴圈次序，不靠傳入的 0/1 排序。舊值在 UI+972、976，新值在 UI+980、984。置 +968 並清時間 +988。`69C9D5…69CA30` 接著還有 4、1、1、1 的複製，L416486–416496 才檢查額外顯示條件。表中 16 B 的那條建構路徑未證明提供這些尾欄。
- `6903C7 / 93C85E → 693540` L411820–411927 將四個數各做 `/10` 與 `%10`。不同的位在約 0.24 秒的前半用舊位、後半用新位，配合 cos / sin；結束後用新位。十位是商，**沒有再取 `%10`**。`C407F0` L1077848–1077851 會看索引範圍。另有 Practice 初始化 `93ADE5 → 69F3D0`，十位反而取 `/10 %10`（L417763）。兩位圖集不是比分上限的證據。

## 用控制項反查圖集

`6894B0` L408250–408273 的 `info+4760=2` 臂載 fullcourt，另一臂載 ui_game.bml。「載入」只標這兩次 Game 呼叫，橫列保留全部同名定義。兩欄查找 VA 只表示相同 ID 和指標位移，不代表每列都會綁到。每個控制項核對 10 對 texture / rect；`score-widgets.tsv` 可用 source + child 連 `ui-textures.tsv` 的 ordinal。

| 來源 | DOM | ID | 載入 | UI+ | Game 查找 | Practice 查找 | 圖集 | 目的矩形 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ui_game/ui_game.bml | 15 | s_vartexture_home_score_1 | 6896ED | 992 | 68BC5B | 93AC0A | ./ui_game/Game_New01.png | 412 12 28 32 |
| ui_game/ui_game.bml | 16 | s_vartexture_home_score_0 | 6896ED | 996 | 68BC77 | 93AC26 | ./ui_game/Game_New01.png | 436 12 29 32 |
| ui_game/ui_game.bml | 17 | s_vartexture_away_score_1 | 6896ED | 1000 | 68BC93 | 93AC42 | ./ui_game/Game_New01.png | 560 12 29 32 |
| ui_game/ui_game.bml | 18 | s_vartexture_away_score_0 | 6896ED | 1004 | 68BCAF | 93AC5E | ./ui_game/Game_New01.png | 584 12 29 32 |
| ui_game/ui_game1.bml | 16 | s_vartexture_home_score_1 | – | 992 | 68BC5B | 93AC0A | ./ui_game/game_01.png | 355 20 29 32 |
| ui_game/ui_game1.bml | 17 | s_vartexture_home_score_0 | – | 996 | 68BC77 | 93AC26 | ./ui_game/game_01.png | 386 20 29 32 |
| ui_game/ui_game1.bml | 18 | s_vartexture_away_score_1 | – | 1000 | 68BC93 | 93AC42 | ./ui_game/game_01.png | 607 20 29 32 |
| ui_game/ui_game1.bml | 19 | s_vartexture_away_score_0 | – | 1004 | 68BCAF | 93AC5E | ./ui_game/game_01.png | 638 20 29 32 |
| ui_game/ui_game_fullcourt.bml | 20 | s_vartexture_home_score_1 | 68963A | 992 | 68BC5B | 93AC0A | ./ui_game/game_01.png | 355 20 29 32 |
| ui_game/ui_game_fullcourt.bml | 21 | s_vartexture_home_score_0 | 68963A | 996 | 68BC77 | 93AC26 | ./ui_game/game_01.png | 386 20 29 32 |
| ui_game/ui_game_fullcourt.bml | 22 | s_vartexture_away_score_1 | 68963A | 1000 | 68BC93 | 93AC42 | ./ui_game/game_01.png | 607 20 29 32 |
| ui_game/ui_game_fullcourt.bml | 23 | s_vartexture_away_score_0 | 68963A | 1004 | 68BCAF | 93AC5E | ./ui_game/game_01.png | 638 20 29 32 |
| ui_singleplay/ui_aigame.bml | 9 | s_vartexture_home_score_1 | – | 992 | 68BC5B | 93AC0A | ./ui_game/Game_New01.png | 412 12 28 32 |
| ui_singleplay/ui_aigame.bml | 10 | s_vartexture_home_score_0 | – | 996 | 68BC77 | 93AC26 | ./ui_game/Game_New01.png | 436 12 29 32 |
| ui_singleplay/ui_aigame.bml | 11 | s_vartexture_away_score_1 | – | 1000 | 68BC93 | 93AC42 | ./ui_game/Game_New01.png | 560 12 29 32 |
| ui_singleplay/ui_aigame.bml | 12 | s_vartexture_away_score_0 | – | 1004 | 68BCAF | 93AC5E | ./ui_game/Game_New01.png | 584 12 29 32 |
| ui_singleplay/ui_episode.bml | 9 | s_vartexture_home_score_1 | – | 992 | 68BC5B | 93AC0A | ./ui_game/Game_New01.png | 412 12 28 32 |
| ui_singleplay/ui_episode.bml | 10 | s_vartexture_home_score_0 | – | 996 | 68BC77 | 93AC26 | ./ui_game/Game_New01.png | 436 12 29 32 |
| ui_singleplay/ui_episode.bml | 11 | s_vartexture_away_score_1 | – | 1000 | 68BC93 | 93AC42 | ./ui_game/Game_New01.png | 560 12 29 32 |
| ui_singleplay/ui_episode.bml | 12 | s_vartexture_away_score_0 | – | 1004 | 68BCAF | 93AC5E | ./ui_game/Game_New01.png | 584 12 29 32 |
