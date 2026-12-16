# SceneInfoList 的七個索引與鏡頭實檔

[開場與復位](../opening.md) · [房內](../room.md) · [場上訊息](../peer.md) · [比賽](../match.md)

`5D4350` L325363–325861 用 `camera`、`SceneInfoList.bml` 逐組查 DOM。每組 i 從 0 起，不能用所有節點的合併序。
`5D74D0` 兩段跳表回查同一個物件偏移，鍵是傳入的第二數。有效型別不表示序號已載成功。

| 型 | root 下的標籤 | 推字串 | 載入 / C | 插入 | 物件+ | 查表臂 → 呼叫 | 列 | BML | 僅 XML |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | openingHome | 5D4458 | 5D46AB / L325424 | 5D4704 | 24 | 5D7510 → 5D751D | 11 | 7 | 4 |
| 1 | openingAway | 5D4754 | 5D49A7 / L325496 | 5D4A00 | 40 | 5D752A → 5D7537 | 7 | 7 | 0 |
| 2 | endingWin | 5D4A50 | 5D4CA3 / L325567 | 5D4D02 | 56 | 5D7541 → 5D754E | 15 | 11 | 4 |
| 3 | endingLose | 5D4D55 | 5D4FA8 / L325639 | 5D5007 | 72 | 5D7558 → 5D7565 | 11 | 11 | 0 |
| 4 | endingResult | 5D505A | 5D52AD / L325711 | 5D530C | 88 | 5D756F → 5D757C | 2 | 2 | 0 |
| 5 | draw | 5D535F | 5D55B2 / L325782 | 5D5611 | 104 | 5D7586 → 5D7593 | 1 | 1 | 0 |
| 13 | djburning | 5D5664 | 5D58A2 / L325850 | 5D5901 | 120 | 5D759D → 5D75AA | 1 | 0 | 1 |

## 檔案、根時間與鏡頭路徑

`5D0B70` L323645–323956 解析 root/time → +32（`5D1D50` 讀回）、cut/time、camera/file、path 和 character。此表只對照實檔，時間不由取樣數反推。
以下 48 列各有一個 cut，起點皆 0。CAM 以 B95A50 的 name 比 path，保留有無引號和 block 順序；不是拿 index 當路徑號。`*` 表示命名差異。

| 型:序 | DOM | 包內對照（camera/） | 根秒 | CAM | path / 塊序 | 取樣數 | 人 | ball 真 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0:0 | 0 | scene_opening_home0.bml | 2 | SCENE_OPENING_HOME_1.cam | Camera01 / 0 of 1 | 31 | 5 | 1 |
| 0:1 | 1 | scene_opening_home1.bml | 2 | scene_opening_home1.cam | Camera01 / 0 of 1 | 61 | 3 | 1 |
| 0:2 | 2 | scene_opening_home2.bml | 2 | scene_opening_home1.cam | Camera01 / 0 of 1 | 61 | 3 | 1 |
| 0:3 | 3 | scene_opening_homeaway1.bml | 4 | scene_opening_homeaway1.cam | Camera01 / 0 of 1 | 121 | 6 | 0 |
| 0:4 | 4 | scene_opening_home3.bml | 2 | scene_opening_home3.cam | Camera01 / 0 of 1 | 61 | 3 | 0 |
| 0:5 | 5 | scene_opening_home4.bml | 2 | scene_opening_home4.cam | Camera01 / 0 of 1 | 61 | 3 | 0 |
| 0:6 | 6 | st_ent_intro_1_1_scene.xml * | 3 | ST_ent_intro_1_1_cam.cam | Camera01 / 0 of 1 | 91 | 0 | 0 |
| 0:7 | 7 | st_ent_home_1_2_scene.xml * | 2 | ST_ent_home_1_2_cam.cam | Camera01 / 0 of 1 | 61 | 3 | 0 |
| 0:8 | 8 | st_ent_homeaway_2_1_scene.xml * | 6 | ST_ent_homeaway_2_1_cam.cam | Camera01 / 0 of 1 | 181 | 6 | 0 |
| 0:9 | 9 | st_ent_dj_3_1_scene.xml * | 2 | ST_ent_dj_3_1_cam.cam | Camera01 / 0 of 1 | 61 | 0 | 0 |
| 0:10 | 10 | st_ent_homeaway_3_2_scene.bml | 4 | ST_ent_homeaway_3_2_cam.cam | Camera01 / 0 of 1 | 121 | 6 | 0 |
| 1:0 | 11 | scene_opening_away0.bml | 2 | SCENE_OPENING_AWAY_1.cam | Camera02 / 0 of 1 | 61 | 5 | 0 |
| 1:1 | 12 | scene_opening_away1.bml | 2 | scene_opening_away1.cam | Camera01 / 0 of 1 | 61 | 3 | 0 |
| 1:2 | 13 | scene_opening_away2.bml | 2 | scene_opening_away1.cam | Camera01 / 0 of 1 | 61 | 3 | 0 |
| 1:3 | 14 | scene_opening_homeaway1.bml | 4 | scene_opening_homeaway1.cam | Camera01 / 0 of 1 | 121 | 6 | 0 |
| 1:4 | 15 | scene_opening_away3.bml | 2 | scene_opening_away3.cam | Camera02 / 0 of 1 | 61 | 3 | 0 |
| 1:5 | 16 | scene_opening_away4.bml | 2 | scene_opening_away4.cam | Camera04 / 0 of 1 | 61 | 3 | 0 |
| 1:6 | 17 | st_ent_away_1_3_scene.bml | 2 | ST_ent_away_1_3_cam.cam | Camera01 / 0 of 1 | 61 | 3 | 1 |
| 2:0 | 18 | scene_ending_winlose1.bml | 2 | scene_ending_winlose1.cam | Camera01 / 0 of 1 | 121 | 6 | 1 |
| 2:1 | 19 | scene_ending_winlose2.bml | 2 | scene_ending_winlose1.cam | Camera01 / 0 of 1 | 121 | 6 | 1 |
| 2:2 | 20 | scene_ending_winlose3.bml | 2 | scene_ending_winlose1.cam | Camera01 / 0 of 1 | 121 | 6 | 1 |
| 2:3 | 21 | scene_ending_win1.bml | 2 | scene_ending_win1.cam | Camera01 / 0 of 1 | 61 | 3 | 0 |
| 2:4 | 22 | scene_ending_winlose4.bml | 4 | scene_ending_winlose4.cam | Camera01 / 0 of 1 | 121 | 6 | 0 |
| 2:5 | 23 | scene_ending_win2.bml | 2 | scene_ending_win1.cam | Camera01 / 0 of 1 | 61 | 3 | 0 |
| 2:6 | 24 | scene_ending_win3.bml | 2 | scene_ending_win_1.cam | Camera01 / 0 of 1 | 83 | 5 | 0 |
| 2:7 | 25 | scene_ending_win4.bml | 2 | scene_ending_win_1.cam | Camera01 / 0 of 1 | 83 | 5 | 0 |
| 2:8 | 26 | st_end_intro_1_scene.xml * | 2 | ST_end_intro_1_cam.cam | Camera01 / 0 of 1 | 61 | 0 | 0 |
| 2:9 | 27 | st_end_intro_2_scene.xml * | 2 | ST_end_intro_2_cam.cam | Camera01 / 0 of 1 | 61 | 0 | 0 |
| 2:10 | 28 | st_end_win_3_scene.xml * | 2 | ST_end_win_3_cam.cam | Camera01 / 0 of 2 | 61 | 6 | 0 |
| 2:11 | 29 | scene_ending_win4.bml | 2 | scene_ending_win_1.cam | Camera01 / 0 of 1 | 83 | 5 | 0 |
| 2:12 | 30 | st_end_win_1_scene.bml | 2 | ST_end_win_1_cam.cam | Camera01 / 0 of 1 | 61 | 6 | 0 |
| 2:13 | 31 | st_end_win_2_scene.xml * | 2 | ST_end_win_2_cam.cam | Camera01 / 0 of 1 | 61 | 6 | 0 |
| 2:14 | 32 | st_end_all_3_scene.bml | 2 | ST_end_all_3_cam.cam | Camera01 / 0 of 1 | 61 | 6 | 1 |
| 3:0 | 33 | scene_ending_losewin1.bml | 2 | scene_ending_losewin1.cam | Camera02 / 0 of 1 | 61 | 6 | 1 |
| 3:1 | 34 | scene_ending_losewin2.bml | 2 | scene_ending_losewin1.cam | Camera02 / 0 of 1 | 61 | 6 | 1 |
| 3:2 | 35 | scene_ending_losewin3.bml | 2 | scene_ending_losewin1.cam | Camera02 / 0 of 1 | 61 | 6 | 1 |
| 3:3 | 36 | scene_ending_lose1.bml | 2 | scene_ending_lose1.cam | Camera01 / 0 of 1 | 61 | 3 | 0 |
| 3:4 | 37 | scene_ending_winlose4.bml | 4 | scene_ending_winlose4.cam | Camera01 / 0 of 1 | 121 | 6 | 0 |
| 3:5 | 38 | scene_ending_lose2.bml | 2 | scene_ending_lose2.cam | Camera01 / 0 of 1 | 61 | 3 | 0 |
| 3:6 | 39 | scene_ending_lose3.bml | 2 | scene_ending_lose_1.cam | Camera01 / 0 of 1 | 61 | 5 | 1 |
| 3:7 | 40 | scene_ending_lose4.bml | 2 | scene_ending_lose_1.cam | Camera01 / 0 of 1 | 61 | 5 | 1 |
| 3:8 | 41 | st_end_lose_3_scene.bml | 2 | ST_end_lose_3_cam.cam | Camera01 / 0 of 1 | 61 | 6 | 0 |
| 3:9 | 42 | st_end_lose_1_scene.bml | 2 | ST_end_lose_1_cam.cam | Camera01 / 0 of 1 | 61 | 6 | 1 |
| 3:10 | 43 | st_end_lose_2_scene.bml | 2 | ST_end_lose_2_cam.cam | Camera01 / 0 of 1 | 91 | 6 | 0 |
| 4:0 | 44 | scene_ending_result1.bml | 13 | scene_ending_result1.cam | Camera01 / 0 of 1 | 391 | 0 | 0 |
| 4:1 | 45 | st_scene_ending_result1.bml | 13 | ST_scene_ending_result1.cam | Camera01 / 0 of 1 | 391 | 0 | 0 |
| 5:0 | 46 | scene_overtime1.bml | 2 | SCENE_OVERTIME_1.cam | Camera01 / 0 of 1 | 61 | 10 | 0 |
| 13:0 | 47 | st_djburning_scene.xml * | 3 | ST_djburning_cam.cam | Camera01 / 0 of 1 | 91 | 7 | 1 |

## 不能把同 stem 當自動換檔

48 列對到 45 個不同場景候選、36 個 CAM。有 2 列的 CAM 名沒有引號。回查清單要求的檔名，39 列逐名命中，另 9 列只有同 stem `.xml`，內容也要逐 byte 反相才是 XML。
`58E1D0` 的兩臂由呼叫者 `11B67F0 == 1` 選擇。真：原名開包再 `58E600`；假：改尾 `xml` 並另組 `FSResource` 路徑（L288792–288880）。兩級讀取都看旗，不能在 BML 失敗時自動改走另一臂。
載入返回值不直接守住後面的插入；`5D90F0` L327863–327881 缺鍵還能建物件。`5CFB90` L322943–322949 沒看到給 +32 的明確時間常數。因此缺檔不代成零秒，也不當成這個序號不存在。
用 `opening-groups`、`opening-fields`、`opening-scenes`、`opening-camera` 重查。下一步：[角色](opening-cast.md) · [7018 與排程](opening-selection.md)。
