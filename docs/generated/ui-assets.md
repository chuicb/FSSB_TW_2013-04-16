# 介面定義、控制項與圖集

[讀法與程式證據](../ui.md) · [工廠與呼叫點](ui-calls.md) · [地圖選擇](ui-maps.md) · [原始引用](references.md)

所有 `interface` 根共 986 份，含 1 份 `.bak`。各檔先見 `version`、`type`，去頭尾空白均為 `1.0`、`Component`。下表取其餘直接子節點，序號自 2 開始。

定名＝兩個共用入口的字面對；另讀＝四個槽位函式直接讀 DOM 的命中；模板＝動態候選；待查＝未由本次規則連接。四類按檔互斥，不代表啟用。

| 依據 | 定義 | 控制項 | 貼圖 | 原始缺口（含 episode） | 末段命中 |
| --- | --- | --- | --- | --- | --- |
| 另讀 | 3 | 70 | 142 | 0 | 142 |
| 定名 | 323 | 6192 | 17834 | 139 | 17679 |
| 待查 | 58 | 1075 | 3800 | 18 | 3782 |
| 模板 | 602 | 1730 | 6498 | 27 | 6471 |

9,067 筆控制項，4,284 個不同原 ID，最長 47 字元。`content` 節點 3,837 個，去空白後有值 399 個；控制項裡沒有以 `T_` 起頭的節點值。

兩條 `./interface` 路徑分派到同一批函式。「貼圖」及其右側各欄以 `texture` **出現次數**計，含重複狀態與空節點；不按 PNG 去重。

| 節點 | 分派 VA | 控制項 | 貼圖 | 範圍內 | 零尺寸 | 有負值 | 超出 | 非四數 | 無圖可比 | 空節點 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sprite | C25210 | 3474 | 3474 | 3352 | 32 | 1 | 1 | 0 | 87 | 1 |
| balloon | C1F350 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| progressbar | C34040 | 528 | 1056 | 556 | 499 | 1 | 0 | 0 | 0 | 0 |
| scrollbar | C32B80 | 38 | 76 | 59 | 16 | 0 | 0 | 0 | 0 | 1 |
| button | C200E0 | 1873 | 9973 | 8820 | 1031 | 0 | 24 | 0 | 98 | 0 |
| text | C2DCC0 | 1036 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| textinput | C2F070 | 86 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| spritevartexture | C2C050 | 981 | 8753 | 8633 | 109 | 5 | 2 | 0 | 4 | 0 |
| spritevartexgroup | C2CE20 | 540 | 4408 | 4065 | 246 | 80 | 0 | 8 | 9 | 0 |
| textrect | C265B0 | 131 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| combobox | C36EF0 | 50 | 350 | 343 | 7 | 0 | 0 | 0 | 0 | 0 |
| textgroup | C312F0 | 316 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| listbox | C35040 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| textscroll | C27740 | 14 | 184 | 161 | 23 | 0 | 0 | 0 | 0 | 0 |
| 合計 | – | 9067 | 28274 | 25989 | 1963 | 87 | 27 | 8 | 198 | 2 |

以未修剪的最後兩段查包。只對有圖者試算 `x y w h`，依非四個有限數、負分量、零寬高、`x+w` 或 `y+h` 超出 IHDR、範圍內的順序互斥歸類。非四數不表示已知原解析器的輸出。
`target` 另有 20,755 個 rect / mainrect。`spritevartexgroup` 的來源組數相對目的矩形：少=280、多=243、相同=17；兩組索引不能強制一對一。

### 同一份定義內的重複 ID

共 8 組。另有 7 個 ID 帶頭尾空白，留在 `ui-widgets.tsv` 原欄。

| 包/定義 | 原 ID | 根下序號 |
| --- | --- | --- |
| ui_lobby/ui_userinfo_ability.bml | `sprite_user_ability_back` | 2,3 |
| ui_pop_option/ui_keyoption.bml | `button_dropdown_keyoption` | 7,10 |
| ui_shop/ui_myskillshop.bml | `text_gamskil_name15` | 266,271 |
| ui_shop/ui_myskillshop.bml | `text_gamskil_name16` | 267,272 |
| ui_shop/ui_myskillshop.bml | `text_gamskil_name17` | 268,273 |
| ui_shop/ui_myskillshop.bml | `text_gamskil_name18` | 269,274 |
| ui_shop/ui_myskillshop.bml | `text_gamskil_name19` | 270,275 |
| ui_singleplay/ui_episode.bml | `textrect_chatlist` | 17,35 |

### 按鈕目的矩形

按去空白的 `type` 分組。radio 共 818 對 `child`，按各自序號再分狀態。`diable` 拼法有 6 個，均與 normal 矩形同值，不當成 `disable` 路徑。
「沿用」是 C 中找不到該目的狀態時複用 normal 的分支。「分支未取」指該 type 的消費處未查的來源狀態，仍算進原始引用。

| type | 按鈕數 | 來源貼圖 | 明列目的 | 沿用 normal | 分支未取 |
| --- | --- | --- | --- | --- | --- |
| anim | 116 | 238 | 116 | 116 | 6 |
| check | 81 | 243 | 243 | 0 | 0 |
| normal | 1555 | 6220 | 3832 | 2388 | 0 |
| radio | 121 | 3272 | 2231 | 1041 | 0 |

### 正尺寸超出或格式例外

按檔、ID、末段包鍵與原矩形歸併；負分量與零尺寸不列在這裡。

| 包/定義 | ID | 貼圖 | 來源 rect | IHDR | 試算 | 次 |
| --- | --- | --- | --- | --- | --- | --- |
| episode/mini_portrait.bml | s_vartexgroup_char | episode/spider_angry.png | `127 0 _127 127` | 128×128 | 非四數 | 1 |
| episode/mini_portrait.bml | s_vartexgroup_char | episode/spider_bis.png | `127 0 _127 127` | 128×128 | 非四數 | 1 |
| episode/mini_portrait.bml | s_vartexgroup_char | episode/spider_cry.png | `127 0 _127 127` | 128×128 | 非四數 | 1 |
| episode/mini_portrait.bml | s_vartexgroup_char | episode/spider_down.png | `127 0 _127 127` | 128×128 | 非四數 | 1 |
| episode/mini_portrait.bml | s_vartexgroup_char | episode/spider_grin.png | `127 0 _127 127` | 128×128 | 非四數 | 1 |
| episode/mini_portrait.bml | s_vartexgroup_char | episode/spider_normal.png | `127 0 _127 127` | 128×128 | 非四數 | 1 |
| episode/mini_portrait.bml | s_vartexgroup_char | episode/spider_smile.png | `127 0 _127 127` | 128×128 | 非四數 | 1 |
| episode/mini_portrait.bml | s_vartexgroup_char | episode/spider_surprise.png | `127 0 _127 127` | 128×128 | 非四數 | 1 |
| ui_game/ui_ingame_event.bml | vartexture_ingame_event_high | ui_game/ivent_01.png | `0 0 128 128` | 80×80 | 超出 | 1 |
| ui_game/ui_ingame_event.bml | vartexture_ingame_event_low | ui_game/ivent_01.png | `0 0 128 128` | 80×80 | 超出 | 1 |
| ui_groupbattle/ui_pop_groupbattle_electronicdisplay.bml | sprite_electronicdisplay_4 | ui_shop/lobbyitemshop_tap.png | `500 310 200 4` | 512×512 | 超出 | 1 |
| ui_shop/ui_skillshop.bml | button_skillslot_radio | ui_totalicon/null.png | `0 0 560 79` | 512×512 | 超出 | 24 |

## 兩套鍵的交集

左為 `refs.tsv` 原規則（修剪、去開頭 `./`）；右為 `C3B830` 取最後兩段的候選，不修剪。兩者都用小寫查包；不推定 DOM 是否先去空白，也沒有模擬 `B89EF0` 散檔後備路徑。
空 texture：`ui_mission/mission_mylist.bml#8` 的 `scroll_mylist`（source/background）、`ui_vslobby/ui_targetview.bml#10` 的 `sprite_picture`（source）。這 2 次不進任一引用分母。

| 來源 | 原規則 | 最後兩段 | 次 |
| --- | --- | --- | --- |
| episode.texture | 命中 | 命中 | 275 |
| episode.texture | 未見 | 未見 | 1 |
| episode.texture | 異包同名 | 異包同名 | 1 |
| macro8.texture | 命中 | 命中 | 24 |
| npc.texture | 命中 | 命中 | 5 |
| ui.texture | 命中 | 命中 | 27736 |
| ui.texture | 命中 | 未見 | 48 |
| ui.texture | 未見 | 未見 | 94 |
| ui.texture | 異包同名 | 命中 | 34 |
| ui.texture | 異包同名 | 異包同名 | 54 |

`ui.texture` 的 182 次原始缺口分布於 41 份定義、31 個候選目標。
改用末段由非命中轉為命中的 34 次中，來源 rect 為 `0 0 0 0` 的有 34 次。這不是實際繪製的張數。

### 頭尾帶空白的 texture

以下標出首尾邊界（`␠` 為一個空格）；原規則已修剪，末段候選仍保留檔名的尾空白。

| 來源 | 節點文字 | 原規則 | 末段 | 次 |
| --- | --- | --- | --- | --- |
| ui_pop_friendlist/ui_popup_friendlist.bml | `␠./ui_pop_friendlist/Popup_Friendlist.png␠` | 命中 | 未見 | 25 |
| ui_pop_friendlist/ui_popup_friendlist.bml | `␠./ui_pop_myinfo/MyInfo_button01.png␠` | 命中 | 未見 | 16 |
| ui_pop_friendlist/ui_popup_friendlist.bml | `␠./ui_room/Match_Teampop2.png␠` | 命中 | 未見 | 7 |

### 原始未精確命中逐來源

保留原始 182 次 `ui.texture`，另有 2 次 `episode.texture`；末欄只列其他包的同檔名，非搜尋順序。

| 定義 | 依據 | 原候選 | 原結果 | 末段結果 | 次 | 異包 |
| --- | --- | --- | --- | --- | --- | --- |
| episode/special_char.bml | 待查 | `episode/button_special_char_kamome4.png` | 異包同名 | 異包同名 | 1 | ui_createchar_specialcharacter |
| episode/special_char.bml | 待查 | `episode/maya-fuyutsuki_b01.png` | 未見 | 未見 | 1 | – |
| ui_channel/ui_channel.bml | 定名 | `ui_channel/aya_button_special_eventbutton02.png` | 未見 | 未見 | 5 | – |
| ui_channel/ui_channel.bml | 定名 | `ui_channel/joon_button_special_eventbutton.png` | 未見 | 未見 | 2 | – |
| ui_channel/ui_channel.bml | 定名 | `ui_channel/mission_eventbutton.png` | 未見 | 未見 | 5 | – |
| ui_channel/ui_channel.bml | 定名 | `ui_channel/wondergirls_eventbutton.png` | 未見 | 未見 | 5 | – |
| ui_coachcard/ui_coachcardshop.bml | 定名 | `ui_coachcard/caracter_top.png` | 未見 | 未見 | 2 | – |
| ui_coachcard/ui_mycoachcard.bml | 定名 | `ui_coachcard/caracter_top.png` | 未見 | 未見 | 2 | – |
| ui_coachcard/ui_pop_ppcroomitem_set.bml | 待查 | `ui_shop/popup_pcbangitem.png` | 未見 | 未見 | 1 | – |
| ui_createchar_add/ui_createchar_special_wondergirls.bml | 待查 | `ui_createchar/special_lv16.png` | 異包同名 | 異包同名 | 10 | ui_createchar_specialcharacter |
| ui_createchar_kara/boram_button_enable.bml | 模板 | `ui_createchar_tara/tara_make.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_button_enable.bml | 模板 | `ui_createchar_tara/tara_special_char07_02.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_description.bml | 模板 | `ui_createchar_tara/tara_info01.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_description.bml | 模板 | `ui_createchar_tara/tara_nametag.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_description.bml | 模板 | `ui_createchar_tara/tara_special_char07_b.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_info.bml | 模板 | `ui_createchar_tara/tara_info01.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_info.bml | 模板 | `ui_createchar_tara/tara_info02.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_lv_16_disable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_lv_16_enable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_lv_1_disable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_lv_1_enable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_lv_31_disable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/boram_lv_31_enable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_button_disable.bml | 模板 | `ui_createchar_tara/tara_special_char06.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_button_enable.bml | 模板 | `ui_createchar_tara/tara_make.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_button_enable.bml | 模板 | `ui_createchar_tara/tara_special_char06_02.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_description.bml | 模板 | `ui_createchar_tara/tara_info01.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_description.bml | 模板 | `ui_createchar_tara/tara_nametag.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_description.bml | 模板 | `ui_createchar_tara/tara_special_char05_b.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_info.bml | 模板 | `ui_createchar_tara/tara_info01.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_info.bml | 模板 | `ui_createchar_tara/tara_info02.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_lv_16_disable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_lv_16_enable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_lv_1_disable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_lv_1_enable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_lv_31_disable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_createchar_kara/soyeon_lv_31_enable.bml | 模板 | `ui_createchar_tara/tara_make_lv.png` | 未見 | 未見 | 1 | – |
| ui_game/ui_game.bml | 定名 | `ui_game/mento.png` | 未見 | 未見 | 4 | – |
| ui_game/ui_game1.bml | 待查 | `ui_game/mento.png` | 未見 | 未見 | 4 | – |
| ui_game/ui_halftime.bml | 定名 | `ui_game/clubmark.png` | 異包同名 | 異包同名 | 10 | ui_club |
| ui_game_playground/ui_game_playground.bml | 定名 | `ui_game/mento.png` | 未見 | 未見 | 4 | – |
| ui_game_playground/ui_practice_menu.bml | 定名 | `totalicon/null.png` | 異包同名 | 異包同名 | 18 | ui_totalicon |
| ui_loading/ui_loading_12.bml | 定名 | `ui_loading/loading_pcroom.png` | 未見 | 未見 | 1 | – |
| ui_loading/ui_loading_13.bml | 待查 | `ui_loading/loading_pcroom.png` | 未見 | 未見 | 1 | – |
| ui_loading/ui_loading_7.bml | 定名 | `ui_background/4minute_loading_bg01.png` | 未見 | 未見 | 1 | – |
| ui_loading/ui_loading_7.bml | 定名 | `ui_background/4minute_loading_bg02.png` | 未見 | 未見 | 1 | – |
| ui_loading/ui_loading_7.bml | 定名 | `ui_background/4minute_loading_bg03.png` | 未見 | 未見 | 2 | – |
| ui_loading/ui_loading_vslobby.bml | 定名 | `ui_loading/premium_mark.png` | 未見 | 未見 | 1 | – |
| ui_lobby/ui_lobby_main.bml | 定名 | `ui_lobby/kara_button_special_eventbutton_s.png` | 異包同名 | 異包同名 | 5 | ui_createchar_kara |
| ui_pop_itembuy/ui_pop_itembuy_single_set.bml | 定名 | `ui_pop_itembuy/popup_infoadd02.png` | 異包同名 | 異包同名 | 1 | ui_popup |
| ui_pop_itembuy/ui_pop_retract.bml | 定名 | `ui_pop_itembuy/popup_subtext.png` | 未見 | 未見 | 6 | – |
| ui_result/ui_result_fullcourt.bml | 定名 | `ui_game/clubmark.png` | 異包同名 | 異包同名 | 10 | ui_club |
| ui_room/ui_room_ready.bml | 定名 | `ui_room/ready.png` | 未見 | 未見 | 10 | – |
| ui_room/ui_room_teamlist.bml | 定名 | `../ui_totalicon/null.png` | 異包同名 | ui_totalicon/null.png：命中 | 34 | ui_totalicon |
| ui_shop/ui_itemshop.bml | 定名 | `ui_shop/sosi_itemshop_button01.png` | 未見 | 未見 | 9 | – |
| ui_shop/ui_pop_ppcroomitem_set.bml | 定名 | `ui_shop/popup_pcbangitem.png` | 未見 | 未見 | 1 | – |

## 八個動態載入點：由現有定義反查檔名

只看相符名稱。群組鍵、角色鍵、階段值在執行時能否一起出現仍未知；不把缺少的笛卡兒組合當缺件。

| 載入 VA | C 行 | 候選規則 | 現有定義 |
| --- | --- | --- | --- |
| 667370 | 394560 | `ui_createchar_` + GroupName，`ui_createchar_disable.bml`（值 15） | 0 |
| 6674AE | 394579 | 群組包 `group0.bml` | 2 |
| 66E66F | 397493 | 群組包的角色、隊名、位置或切換定義。見下表 | 590 |
| 670D1C | 398750 | 群組包 `group1.bml` | 2 |
| 6E824F | 449799 | `ui_loading/ui_EVENT_loading_%d.bml`，未推定編號集合 | 0 |
| 6E89E9 | 449752 | `ui_loading/ui_loading_%d.bml`，`rand()%4 + 14` | 4 |
| 72DD5D | 479706 | `ui_login/skin.bml` 的唯一 `bgname` | 1 |
| 8A4382 | 643313 | `ui_tournament` 三個 `ui_tournament_tree_` 字面檔名，0 / 1 / 2 選 8 / 4 / 2 | 3 |

按 `GroupString.bml` 名稱組包，ASCII 小寫比對。`GroupID` 同名保留多值，不代表不同包。

| GroupID | 包候選 | 包在 | group0 / 1 | 角色 | 隊名 | 位置 | 切換 | 其餘 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1,15 | ui_createchar_specialcharacter | ✓ | 1 / 1 | 480 | 24 | 6 | 1 | 1 |
| 2 | ui_createchar_wondergirls | – | 0 / 0 | 0 | 0 | 0 | 0 | 0 |
| 3,4 | ui_createchar_kbl | – | 0 / 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | ui_createchar_kara | ✓ | 1 / 1 | 79 | 0 | 0 | 0 | 5 |
| 7 | ui_createchar_fx | – | 0 / 0 | 0 | 0 | 0 | 0 | 0 |
| 8 | ui_createchar_mudo | – | 0 / 0 | 0 | 0 | 0 | 0 | 0 |
| 9 | ui_createchar_tara | – | 0 / 0 | 0 | 0 | 0 | 0 | 0 |

隊名有 12 對大小圖示。角色以 `CharacterName` 接後綴，共 47 個（包、FaceID）。`LV` 數字取現有檔名，不預設全角色的等級集合。
表列字串來自 [特殊角色表](catalog.md)；按原鍵對 `special_text.txt`。最後欄是這些定義在原引用表中的非命中**次數**。

| 包尾 | FaceID | 角色鍵 | 文字鍵 | button 開 / 關 | description / info | LV 開 | LV 關 | 定義 | 缺口 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| specialcharacter | 9 | ALICE | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 10 | HOWL | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 11 | FRANCIS | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 12 | SACHI | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 13 | MIKA | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 14 | YOSHINO | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 15 | SIEG | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 16 | OPHELIA | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 17 | RAYMOND | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 18 | MANTIS_B | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 19 | MANTIS_A | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 20 | SPIDER_B | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 21 | SPIDER_A | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 22 | HONEYBEE_B | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 23 | HONEYBEE_A | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 24 | MIKAN | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 25 | RINGO | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 26 | ICHIGO | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 27 | GARCIA | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 28 | LISA | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 29 | COCO | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 30 | CHITOSE | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 31 | YAKUMO | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 32 | CHARLOTTE | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 33 | MAYA | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 34 | DEACON | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 38 | ATOOBER | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 39 | ANDY | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 41 | JACK | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 42 | ANTWAN | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 43 | SARU | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 44 | BIGSLAM | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 45 | BONGTOO | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 46 | HOWSAOZE | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 49 | Sasha | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 50 | Andre | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 51 | Charlie | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| kara | 86 | HARA | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,27,31 | 1,16,27,31 | 12 | 0 |
| kara | 87 | SEUNGYEON | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,27,31 | 1,16,27,31 | 12 | 0 |
| kara | 88 | GYURI | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,27,31 | 1,16,27,31 | 12 | 0 |
| kara | 89 | JIYEONG | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,27,31 | 1,16,27,31 | 12 | 0 |
| kara | 90 | NICOLE | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,27,31 | 1,16,27,31 | 12 | 0 |
| kara | 124 | SOYEON | – | ✓ / ✓ | ✓ / ✓ | 1,16,31 | 1,16,31 | 10 | 14 |
| kara | 125 | BORAM | – | ✓ / – | ✓ / ✓ | 1,16,31 | 1,16,31 | 9 | 13 |
| specialcharacter | 145 | SUNWUKONG | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 146 | ZHUBAJIE | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |
| specialcharacter | 147 | SHAWUJING | ✓ | ✓ / ✓ | ✓ / ✓ | 1,16,31,41 | 1,16,31,41 | 12 | 0 |

`shasa_description.bml` 與 `sasha_description.bml` SHA-256 均為 `daff079a7b271aeb989f9cd3ebcb3a1c9b0854262fc204ca448922f9adfd66ab`。前者無對應角色鍵，未合併。

## 逐份定義

VA 是呼叫點，模板列是動態入口。ID 按檔內去重；貼圖含空節點，原始缺口及末段命中均排除空節點。

| 包/定義 | 依據 | VA | 控制項 | ID | 貼圖 | 原始缺口 | 末段命中 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `episode/mini_portrait.bml` | 定名 | 92B2DB,93BACC | 1 | 1 | 196 | 0 | 196 |
| `episode/special_char.bml` | 待查 | – | 3 | 3 | 81 | 2 | 79 |
| `macro8/m3910421.bml` | 定名 | 688912,9345EB,93BF22 | 4 | 4 | 12 | 0 | 12 |
| `macro8/m3910421s.bml` | 定名 | 7769C9 | 12 | 12 | 12 | 0 | 12 |
| `npc/npc_nametag.bml` | 待查 | – | 2 | 2 | 5 | 0 | 5 |
| `ui_background/ui_background1.bml` | 定名 | 611C68 | 4 | 4 | 4 | 0 | 4 |
| `ui_background/ui_background2.bml` | 定名 | 611D00 | 4 | 4 | 4 | 0 | 4 |
| `ui_background/ui_background3.bml` | 定名 | 611D98 | 4 | 4 | 4 | 0 | 4 |
| `ui_background/ui_background5.bml` | 定名 | 611EC8 | 4 | 4 | 4 | 0 | 4 |
| `ui_background/ui_background6.bml` | 待查 | – | 4 | 4 | 4 | 0 | 4 |
| `ui_background/ui_background7.bml` | 定名 | 611F66 | 4 | 4 | 4 | 0 | 4 |
| `ui_boost/ui_boost.bml` | 定名 | 688990 | 3 | 3 | 46 | 0 | 46 |
| `ui_channel/ui_channel.bml` | 定名 | 61277A | 80 | 80 | 257 | 17 | 240 |
| `ui_channel/ui_popup_advertise.bml` | 定名 | 78DF93 | 3 | 3 | 8 | 0 | 8 |
| `ui_channel/ui_popup_charge.bml` | 待查 | – | 4 | 4 | 10 | 0 | 10 |
| `ui_channel/ui_premiumslot_channel.bml` | 定名 | 613FBF | 10 | 10 | 14 | 0 | 14 |
| `ui_club/ui_club_lobby.bml` | 待查 | – | 29 | 29 | 113 | 0 | 113 |
| `ui_club/ui_club_manager.bml` | 定名 | 65A33E | 70 | 70 | 226 | 0 | 226 |
| `ui_club/ui_club_matchrecord.bml` | 定名 | 605C9E | 19 | 19 | 31 | 0 | 31 |
| `ui_club/ui_club_userlist.bml` | 定名 | 607312 | 41 | 41 | 144 | 0 | 144 |
| `ui_club/ui_clublist.bml` | 定名 | 6339DB | 69 | 69 | 151 | 0 | 151 |
| `ui_club/ui_clublobby_main.bml` | 定名 | 64196D | 5 | 5 | 12 | 0 | 12 |
| `ui_club/ui_clublobby_roomlist.bml` | 定名 | 6415BB | 22 | 22 | 112 | 0 | 112 |
| `ui_club/ui_myclub.bml` | 定名 | 72E597 | 43 | 43 | 138 | 0 | 138 |
| `ui_coachcard/ui_coachcard_balloon.bml` | 定名 | 8E335A | 5 | 5 | 1 | 0 | 1 |
| `ui_coachcard/ui_coachcardshop.bml` | 定名 | 8D664B | 19 | 19 | 82 | 2 | 80 |
| `ui_coachcard/ui_coachcardshop_slot.bml` | 另讀 | 8D2706 | 15 | 15 | 22 | 0 | 22 |
| `ui_coachcard/ui_iteminfo.bml` | 待查 | – | 5 | 5 | 6 | 0 | 6 |
| `ui_coachcard/ui_mycoachcard.bml` | 定名 | 8E322B | 92 | 92 | 236 | 2 | 234 |
| `ui_coachcard/ui_mycoachcardinfo.bml` | 定名 | 8D66E4,8E32BE | 33 | 33 | 64 | 0 | 64 |
| `ui_coachcard/ui_pop_coachcard_combine.bml` | 待查 | – | 13 | 13 | 15 | 0 | 15 |
| `ui_coachcard/ui_pop_coachcard_combineinfo.bml` | 待查 | – | 14 | 14 | 14 | 0 | 14 |
| `ui_coachcard/ui_pop_ppcroomitem_set.bml` | 待查 | – | 13 | 13 | 42 | 1 | 41 |
| `ui_coachcard/ui_premiumslot_itemshop.bml` | 待查 | – | 15 | 15 | 17 | 0 | 17 |
| `ui_coachcard/ui_premiumslot_myitem.bml` | 待查 | – | 15 | 15 | 17 | 0 | 17 |
| `ui_common_chat/ui_chatshout.bml` | 定名 | 5E710F,5E87E7,5F1A42,5F1D2F,5F2151,8B6446,8C7588 | 3 | 3 | 2 | 0 | 2 |
| `ui_common_chat/ui_common_chat.bml` | 定名 | 641A26,6EE18A,7EE8F5,805A24,8B63A7,8C74E9,95A7C5 | 27 | 27 | 116 | 0 | 116 |
| `ui_common_chat/ui_playtime_check.bml` | 定名 | 5E7001,5E81C5,5E8428 | 3 | 3 | 2 | 0 | 2 |
| `ui_createchar/ui_createchar_1.bml` | 定名 | 65F38B | 9 | 9 | 18 | 0 | 18 |
| `ui_createchar/ui_createchar_2.bml` | 定名 | 660795 | 62 | 62 | 322 | 0 | 322 |
| `ui_createchar/ui_createchar_special1.bml` | 待查 | – | 60 | 60 | 345 | 0 | 345 |
| `ui_createchar/ui_createchar_special_top.bml` | 待查 | – | 3 | 3 | 4 | 0 | 4 |
| `ui_createchar/ui_createchar_top.bml` | 定名 | 65F30D,6606E7 | 3 | 3 | 6 | 0 | 6 |
| `ui_createchar/ui_popup_change_conform.bml` | 定名 | 7957CF | 5 | 5 | 13 | 0 | 13 |
| `ui_createchar/ui_popup_changeavatar.bml` | 定名 | 7898D4 | 5 | 5 | 9 | 0 | 9 |
| `ui_createchar/ui_popup_charadd.bml` | 定名 | 795895,796593,797771,797D70,798634,7990E9,799968,79A298,79B30A | 6 | 6 | 40 | 0 | 40 |
| `ui_createchar/ui_popup_citizenid.bml` | 待查 | – | 4 | 4 | 9 | 0 | 9 |
| `ui_createchar/ui_popup_gotochange.bml` | 定名 | 795709 | 4 | 4 | 13 | 0 | 13 |
| `ui_createchar/ui_popup_gotochar.bml` | 定名 | 795563 | 4 | 4 | 13 | 0 | 13 |
| `ui_createchar_add/special_char_wondergirls.bml` | 待查 | – | 4 | 4 | 24 | 0 | 24 |
| `ui_createchar_add/ui_createchar_2_wondergirls.bml` | 待查 | – | 60 | 60 | 317 | 0 | 317 |
| `ui_createchar_add/ui_createchar_special_wondergirls.bml` | 待查 | – | 24 | 24 | 51 | 10 | 41 |
| `ui_createchar_add/ui_popup_charadd_wondergirls.bml` | 定名 | 7977C9 | 12 | 12 | 12 | 0 | 12 |
| `ui_createchar_event/ui_popup_charadd_event.bml` | 定名 | 79B0D0 | 9 | 9 | 18 | 0 | 18 |
| `ui_createchar_kara/boram_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 2 | 0 |
| `ui_createchar_kara/boram_description.bml` | 模板 | 66E66F | 3 | 3 | 3 | 3 | 0 |
| `ui_createchar_kara/boram_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 2 | 0 |
| `ui_createchar_kara/boram_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/boram_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/boram_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/boram_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/boram_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/boram_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/group0.bml` | 模板 | 6674AE | 21 | 21 | 38 | 0 | 38 |
| `ui_createchar_kara/group1.bml` | 模板 | 670D1C | 67 | 67 | 323 | 0 | 323 |
| `ui_createchar_kara/gyuri_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/gyuri_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_kara/gyuri_description.bml` | 模板 | 66E66F | 3 | 3 | 3 | 0 | 3 |
| `ui_createchar_kara/gyuri_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_kara/gyuri_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/gyuri_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/gyuri_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/gyuri_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/gyuri_lv_27_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/gyuri_lv_27_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/gyuri_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/gyuri_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/hara_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/hara_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_kara/hara_description.bml` | 模板 | 66E66F | 3 | 3 | 3 | 0 | 3 |
| `ui_createchar_kara/hara_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_kara/hara_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/hara_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/hara_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/hara_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/hara_lv_27_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/hara_lv_27_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/hara_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/hara_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/jiyeong_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/jiyeong_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_kara/jiyeong_description.bml` | 模板 | 66E66F | 3 | 3 | 3 | 0 | 3 |
| `ui_createchar_kara/jiyeong_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_kara/jiyeong_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/jiyeong_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/jiyeong_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/jiyeong_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/jiyeong_lv_27_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/jiyeong_lv_27_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/jiyeong_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/jiyeong_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/nicole_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/nicole_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_kara/nicole_description.bml` | 模板 | 66E66F | 3 | 3 | 3 | 0 | 3 |
| `ui_createchar_kara/nicole_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_kara/nicole_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/nicole_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/nicole_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/nicole_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/nicole_lv_27_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/nicole_lv_27_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/nicole_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/nicole_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/seungyeon_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/seungyeon_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_kara/seungyeon_description.bml` | 模板 | 66E66F | 3 | 3 | 3 | 0 | 3 |
| `ui_createchar_kara/seungyeon_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_kara/seungyeon_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/seungyeon_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/seungyeon_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/seungyeon_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/seungyeon_lv_27_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/seungyeon_lv_27_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/seungyeon_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/seungyeon_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_kara/soyeon_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/soyeon_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 2 | 0 |
| `ui_createchar_kara/soyeon_description.bml` | 模板 | 66E66F | 3 | 3 | 3 | 3 | 0 |
| `ui_createchar_kara/soyeon_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 2 | 0 |
| `ui_createchar_kara/soyeon_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/soyeon_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/soyeon_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/soyeon_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/soyeon_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/soyeon_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 1 | 0 |
| `ui_createchar_kara/special_char_kara.bml` | 待查 | – | 4 | 4 | 24 | 0 | 24 |
| `ui_createchar_kara/ui_createchar_2_kara.bml` | 待查 | – | 60 | 60 | 317 | 0 | 317 |
| `ui_createchar_kara/ui_createchar_special_kara.bml` | 待查 | – | 29 | 29 | 56 | 0 | 56 |
| `ui_createchar_kara/ui_createchar_special_top_kara.bml` | 待查 | – | 7 | 7 | 10 | 0 | 10 |
| `ui_createchar_kara/ui_popup_charadd_kara.bml` | 待查 | – | 17 | 17 | 17 | 0 | 17 |
| `ui_createchar_normal/ui_popup_normal.bml` | 定名 | 795943 | 22 | 22 | 22 | 0 | 22 |
| `ui_createchar_normal/ui_popup_special.bml` | 定名 | 796641 | 22 | 22 | 22 | 0 | 22 |
| `ui_createchar_specialcharacter/alice_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/alice_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/alice_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/alice_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/alice_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/alice_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/alice_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/alice_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/alice_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/alice_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/alice_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/alice_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andre_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andre_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/andre_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/andre_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/andre_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andre_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andre_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andre_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andre_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andre_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andre_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andre_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andy_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andy_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/andy_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/andy_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/andy_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andy_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andy_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andy_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andy_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andy_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andy_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/andy_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/antwan_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/antwan_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/antwan_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/antwan_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/antwan_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/antwan_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/antwan_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/antwan_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/antwan_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/antwan_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/antwan_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/antwan_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/atoober_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/atoober_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/atoober_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/atoober_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/atoober_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/atoober_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/atoober_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/atoober_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/atoober_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/atoober_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/atoober_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/atoober_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bigslam_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bigslam_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/bigslam_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/bigslam_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/bigslam_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bigslam_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bigslam_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bigslam_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bigslam_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bigslam_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bigslam_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bigslam_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bongtoo_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bongtoo_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/bongtoo_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/bongtoo_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/bongtoo_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bongtoo_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bongtoo_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bongtoo_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bongtoo_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bongtoo_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bongtoo_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bongtoo_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bulls_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/bulls_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/changeavatar_info.bml` | 模板 | 66E66F | 74 | 74 | 530 | 0 | 530 |
| `ui_createchar_specialcharacter/charlie_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlie_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/charlie_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/charlie_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/charlie_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlie_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlie_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlie_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlie_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlie_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlie_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlie_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlotte_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlotte_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/charlotte_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/charlotte_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/charlotte_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlotte_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlotte_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlotte_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlotte_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlotte_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlotte_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/charlotte_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/chitose_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/chitose_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/chitose_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/chitose_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/chitose_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/chitose_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/chitose_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/chitose_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/chitose_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/chitose_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/chitose_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/chitose_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/circus_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/circus_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/coco_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/coco_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/coco_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/coco_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/coco_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/coco_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/coco_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/coco_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/coco_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/coco_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/coco_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/coco_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/deacon_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/deacon_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/deacon_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/deacon_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/deacon_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/deacon_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/deacon_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/deacon_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/deacon_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/deacon_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/deacon_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/deacon_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/emptydream_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/emptydream_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/europe_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/europe_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/formosa_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/formosa_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/francis_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/francis_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/francis_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/francis_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/francis_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/francis_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/francis_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/francis_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/francis_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/francis_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/francis_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/francis_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/garcia_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/garcia_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/garcia_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/garcia_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/garcia_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/garcia_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/garcia_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/garcia_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/garcia_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/garcia_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/garcia_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/garcia_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/group0.bml` | 模板 | 6674AE | 24 | 24 | 47 | 0 | 47 |
| `ui_createchar_specialcharacter/group1.bml` | 模板 | 670D1C | 64 | 64 | 321 | 0 | 321 |
| `ui_createchar_specialcharacter/honeybee_a_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_a_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/honeybee_a_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/honeybee_a_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/honeybee_a_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_a_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_a_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_a_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_a_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_a_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_a_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_a_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_b_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_b_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/honeybee_b_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/honeybee_b_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/honeybee_b_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_b_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_b_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_b_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_b_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_b_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_b_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/honeybee_b_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howl_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howl_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/howl_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/howl_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/howl_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howl_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howl_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howl_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howl_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howl_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howl_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howl_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howsaoze_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howsaoze_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/howsaoze_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/howsaoze_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/howsaoze_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howsaoze_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howsaoze_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howsaoze_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howsaoze_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howsaoze_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howsaoze_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/howsaoze_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ichigo_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ichigo_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/ichigo_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/ichigo_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/ichigo_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ichigo_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ichigo_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ichigo_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ichigo_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ichigo_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ichigo_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ichigo_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/jack_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/jack_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/jack_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/jack_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/jack_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/jack_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/jack_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/jack_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/jack_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/jack_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/jack_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/jack_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/kamomeplatoon_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/kamomeplatoon_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/la_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/la_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/lisa_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/lisa_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/lisa_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/lisa_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/lisa_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/lisa_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/lisa_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/lisa_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/lisa_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/lisa_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/lisa_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/lisa_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_a_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_a_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/mantis_a_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/mantis_a_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/mantis_a_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_a_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_a_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_a_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_a_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_a_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_a_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_a_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_b_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_b_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/mantis_b_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/mantis_b_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/mantis_b_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_b_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_b_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_b_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_b_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_b_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_b_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mantis_b_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/maya_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/maya_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/maya_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/maya_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/maya_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/maya_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/maya_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/maya_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/maya_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/maya_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/maya_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/maya_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/miami_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/miami_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mika_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mika_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/mika_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/mika_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/mika_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mika_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mika_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mika_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mika_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mika_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mika_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mika_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mikan_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mikan_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/mikan_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/mikan_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/mikan_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mikan_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mikan_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mikan_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mikan_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mikan_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mikan_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/mikan_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ophelia_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ophelia_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/ophelia_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/ophelia_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/ophelia_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ophelia_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ophelia_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ophelia_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ophelia_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ophelia_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ophelia_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ophelia_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/raymond_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/raymond_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/raymond_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/raymond_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/raymond_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/raymond_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/raymond_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/raymond_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/raymond_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/raymond_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/raymond_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/raymond_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ringo_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ringo_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/ringo_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/ringo_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/ringo_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ringo_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ringo_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ringo_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ringo_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ringo_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ringo_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/ringo_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/riohot_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/riohot_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sachi_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sachi_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/sachi_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/sachi_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/sachi_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sachi_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sachi_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sachi_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sachi_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sachi_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sachi_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sachi_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/saru_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/saru_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/saru_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/saru_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/saru_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/saru_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/saru_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/saru_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/saru_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/saru_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/saru_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/saru_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sasha_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sasha_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/sasha_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/sasha_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/sasha_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sasha_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sasha_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sasha_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sasha_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sasha_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sasha_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sasha_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/shasa_description.bml` | 待查 | – | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/shawujing_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/shawujing_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/shawujing_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/shawujing_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/shawujing_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/shawujing_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/shawujing_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/shawujing_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/shawujing_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/shawujing_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/shawujing_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/shawujing_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sieg_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sieg_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/sieg_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/sieg_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/sieg_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sieg_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sieg_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sieg_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sieg_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sieg_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sieg_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sieg_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/slot0_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/slot1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/slot2_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/slot3_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/slot4_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/slot5_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_a_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_a_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/spider_a_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/spider_a_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/spider_a_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_a_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_a_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_a_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_a_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_a_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_a_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_a_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_b_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_b_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/spider_b_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/spider_b_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/spider_b_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_b_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_b_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_b_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_b_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_b_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_b_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/spider_b_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sunwukong_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sunwukong_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/sunwukong_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/sunwukong_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/sunwukong_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sunwukong_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sunwukong_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sunwukong_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sunwukong_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sunwukong_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sunwukong_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/sunwukong_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/tokyo_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/tokyo_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/westjourney_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/westjourney_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yakumo_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yakumo_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/yakumo_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/yakumo_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/yakumo_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yakumo_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yakumo_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yakumo_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yakumo_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yakumo_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yakumo_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yakumo_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yokohama_largeicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yokohama_smallicon.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yoshino_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yoshino_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/yoshino_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/yoshino_info.bml` | 模板 | 66E66F | 39 | 39 | 267 | 0 | 267 |
| `ui_createchar_specialcharacter/yoshino_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yoshino_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yoshino_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yoshino_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yoshino_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yoshino_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yoshino_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/yoshino_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/zhubajie_button_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/zhubajie_button_enable.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/zhubajie_description.bml` | 模板 | 66E66F | 4 | 4 | 4 | 0 | 4 |
| `ui_createchar_specialcharacter/zhubajie_info.bml` | 模板 | 66E66F | 2 | 2 | 2 | 0 | 2 |
| `ui_createchar_specialcharacter/zhubajie_lv_16_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/zhubajie_lv_16_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/zhubajie_lv_1_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/zhubajie_lv_1_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/zhubajie_lv_31_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/zhubajie_lv_31_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/zhubajie_lv_41_disable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_createchar_specialcharacter/zhubajie_lv_41_enable.bml` | 模板 | 66E66F | 1 | 1 | 1 | 0 | 1 |
| `ui_expose_premium/ui_premiumslot.bml` | 待查 | – | 15 | 15 | 17 | 0 | 17 |
| `ui_game/ui_3secviolation.bml` | 定名 | 6897A5 | 4 | 4 | 8 | 0 | 8 |
| `ui_game/ui_achievement.bml` | 定名 | 68D5A6,93B4BB | 4 | 4 | 12 | 0 | 12 |
| `ui_game/ui_achievereward.bml` | 定名 | 68DBB8 | 3 | 3 | 0 | 0 | 0 |
| `ui_game/ui_batteryevent.bml` | 定名 | 6A4134 | 13 | 13 | 28 | 0 | 28 |
| `ui_game/ui_event_playcount.bml` | 定名 | 68AF3B,93A2FD | 5 | 5 | 8 | 0 | 8 |
| `ui_game/ui_event_recordstep.bml` | 定名 | 68AE02,68B04B,93A1E2,93A3E8 | 22 | 22 | 19 | 0 | 19 |
| `ui_game/ui_game.bml` | 定名 | 6896ED,93BE83 | 91 | 91 | 429 | 4 | 425 |
| `ui_game/ui_game1.bml` | 待查 | – | 87 | 87 | 379 | 4 | 375 |
| `ui_game/ui_game_fullcourt.bml` | 定名 | 68963A,93BDDF | 91 | 91 | 419 | 0 | 419 |
| `ui_game/ui_gameui_option.bml` | 待查 | – | 4 | 4 | 11 | 0 | 11 |
| `ui_game/ui_gaugescore_away.bml` | 定名 | 688F20 | 8 | 8 | 28 | 0 | 28 |
| `ui_game/ui_gaugescore_home.bml` | 定名 | 688E75 | 8 | 8 | 28 | 0 | 28 |
| `ui_game/ui_gaugesystem.bml` | 定名 | 688B1C | 21 | 21 | 34 | 0 | 34 |
| `ui_game/ui_giveup.bml` | 定名 | 68D416 | 2 | 2 | 4 | 0 | 4 |
| `ui_game/ui_groupbattle_winpoint.bml` | 定名 | 68DA63 | 2 | 2 | 1 | 0 | 1 |
| `ui_game/ui_halftime.bml` | 定名 | 7F2211,802495 | 37 | 37 | 67 | 10 | 57 |
| `ui_game/ui_ingame_event.bml` | 定名 | 689898,6899DC,68CD32,68CE76,68D0BA,68D1FE,939100,939206,93B0CB | 2 | 2 | 14 | 0 | 14 |
| `ui_game/ui_newbieui_matchup.bml` | 定名 | 6A724A | 10 | 10 | 34 | 0 | 34 |
| `ui_game/ui_newbieui_shoot.bml` | 定名 | 6A718A | 3 | 3 | 2 | 0 | 2 |
| `ui_game/ui_newbieui_timing.bml` | 定名 | 6A70CA | 8 | 8 | 8 | 0 | 8 |
| `ui_game/ui_playernote.bml` | 定名 | 774A83 | 8 | 8 | 19 | 0 | 19 |
| `ui_game/ui_relax.bml` | 定名 | 7BFBC0 | 13 | 13 | 29 | 0 | 29 |
| `ui_game/ui_relaxmark.bml` | 定名 | 68BEEB,93AF46 | 1 | 1 | 1 | 0 | 1 |
| `ui_game/ui_violationtime.bml` | 定名 | 8904B1 | 6 | 6 | 8 | 0 | 8 |
| `ui_game_playground/ui_game_playground.bml` | 定名 | 934669 | 45 | 45 | 136 | 4 | 132 |
| `ui_game_playground/ui_practice_menu.bml` | 定名 | 931B0A | 19 | 19 | 39 | 18 | 21 |
| `ui_groupbattle/ui_groupbattle_condition.bml` | 定名 | 902333 | 25 | 25 | 28 | 0 | 28 |
| `ui_groupbattle/ui_groupbattle_info_tag.bml` | 定名 | 6EDD75,A80375 | 3 | 3 | 9 | 0 | 9 |
| `ui_groupbattle/ui_groupbattle_main_all_win_result.bml` | 定名 | 8F8502 | 13 | 13 | 39 | 0 | 39 |
| `ui_groupbattle/ui_groupbattle_main_large.bml` | 定名 | 8F8348 | 27 | 27 | 42 | 0 | 42 |
| `ui_groupbattle/ui_groupbattle_main_season_result.bml` | 定名 | 8F846D | 39 | 39 | 144 | 0 | 144 |
| `ui_groupbattle/ui_groupbattle_main_small.bml` | 定名 | 8F83D8 | 32 | 32 | 73 | 0 | 73 |
| `ui_groupbattle/ui_pop_groupbattle_electronicdisplay.bml` | 定名 | 5E8A17,601C87 | 5 | 5 | 4 | 0 | 4 |
| `ui_groupbattle/ui_pop_groupbattlelist.bml` | 定名 | 8FCEE8 | 32 | 32 | 138 | 0 | 138 |
| `ui_groupbattle/ui_pop_groupbattleresult.bml` | 定名 | 44964E | 18 | 18 | 107 | 0 | 107 |
| `ui_groupbattle/ui_popup_groupbattle_reward_item.bml` | 定名 | 78A66C | 11 | 11 | 14 | 0 | 14 |
| `ui_groupbattle/ui_popup_groupbattle_reward_pointandcash.bml` | 定名 | 78A427 | 8 | 8 | 5 | 0 | 5 |
| `ui_icon_button/ui_club_manage_button.bml` | 定名 | 72E645 | 4 | 4 | 8 | 0 | 8 |
| `ui_icon_button/ui_icon_button.bml` | 定名 | 450927,45F954,641AD4,6C811C,6EE229,73DD30,7564EF,805AC3,852201,8B64E5,8C7627,8D6783,8E33F9 | 21 | 21 | 40 | 0 | 40 |
| `ui_loading/ui_loading_1.bml` | 定名 | 6E83BC | 20 | 20 | 48 | 0 | 48 |
| `ui_loading/ui_loading_10.bml` | 定名 | 6E87EE | 20 | 20 | 48 | 0 | 48 |
| `ui_loading/ui_loading_11.bml` | 定名 | 6E88A1 | 20 | 20 | 48 | 0 | 48 |
| `ui_loading/ui_loading_12.bml` | 定名 | 6E8A9C | 20 | 20 | 48 | 1 | 47 |
| `ui_loading/ui_loading_13.bml` | 待查 | – | 20 | 20 | 48 | 1 | 47 |
| `ui_loading/ui_loading_14.bml` | 模板 | 6E89E9 | 19 | 19 | 47 | 0 | 47 |
| `ui_loading/ui_loading_15.bml` | 模板 | 6E89E9 | 19 | 19 | 47 | 0 | 47 |
| `ui_loading/ui_loading_16.bml` | 模板 | 6E89E9 | 19 | 19 | 47 | 0 | 47 |
| `ui_loading/ui_loading_17.bml` | 模板 | 6E89E9 | 19 | 19 | 47 | 0 | 47 |
| `ui_loading/ui_loading_2.bml` | 定名 | 6E846F | 20 | 20 | 48 | 0 | 48 |
| `ui_loading/ui_loading_3.bml` | 定名 | 6E7CE0,6E8B4F | 20 | 20 | 48 | 0 | 48 |
| `ui_loading/ui_loading_5.bml` | 定名 | 6E7D93,6E8098,6E814B,6E8522 | 20 | 20 | 48 | 0 | 48 |
| `ui_loading/ui_loading_7.bml` | 定名 | 6E85D5 | 20 | 20 | 48 | 4 | 44 |
| `ui_loading/ui_loading_8.bml` | 定名 | 6E8688 | 20 | 20 | 48 | 0 | 48 |
| `ui_loading/ui_loading_9.bml` | 定名 | 6E873B | 20 | 20 | 48 | 0 | 48 |
| `ui_loading/ui_loading_club_1.bml` | 定名 | 6E7963 | 27 | 27 | 135 | 0 | 135 |
| `ui_loading/ui_loading_club_2.bml` | 定名 | 6E7A16 | 27 | 27 | 135 | 0 | 135 |
| `ui_loading/ui_loading_club_3.bml` | 定名 | 6E7AC9 | 27 | 27 | 135 | 0 | 135 |
| `ui_loading/ui_loading_txt.bml` | 待查 | – | 1 | 1 | 15 | 0 | 15 |
| `ui_loading/ui_loading_vslobby.bml` | 定名 | 6E7E7E | 25 | 25 | 29 | 1 | 28 |
| `ui_loading/ui_premiumslot_loading.bml` | 定名 | 6E9533 | 14 | 14 | 14 | 0 | 14 |
| `ui_lobby/ui_123_event.bml` | 待查 | – | 6 | 6 | 32 | 0 | 32 |
| `ui_lobby/ui_batteryevent.bml` | 定名 | 7219C7 | 12 | 12 | 27 | 0 | 27 |
| `ui_lobby/ui_fame.bml` | 待查 | – | 1 | 1 | 9 | 0 | 9 |
| `ui_lobby/ui_groupbattle_info.bml` | 定名 | 6EE2C8 | 11 | 11 | 14 | 0 | 14 |
| `ui_lobby/ui_lobby.bml` | 待查 | – | 32 | 32 | 137 | 0 | 137 |
| `ui_lobby/ui_lobby_main.bml` | 定名 | 6EE03C | 5 | 5 | 7 | 5 | 2 |
| `ui_lobby/ui_lobby_roomlist.bml` | 待查 | – | 37 | 37 | 160 | 0 | 160 |
| `ui_lobby/ui_lobby_roomlist_twn_classic.bml` | 定名 | 6ED93C | 37 | 37 | 160 | 0 | 160 |
| `ui_lobby/ui_lobby_roomlist_twn_showtime.bml` | 定名 | 6ED8B0 | 37 | 37 | 160 | 0 | 160 |
| `ui_lobby/ui_popup_seeroom.bml` | 定名 | 846BBE | 5 | 5 | 16 | 0 | 16 |
| `ui_lobby/ui_premiumslot_lobby.bml` | 定名 | 6F049A,759F9F,855384 | 16 | 16 | 18 | 0 | 18 |
| `ui_lobby/ui_userinfo_ability.bml` | 定名 | 78028E | 62 | 61 | 794 | 0 | 794 |
| `ui_lobby/ui_userinfo_groupbattleinfo.bml` | 定名 | 6EE406 | 2 | 2 | 5 | 0 | 5 |
| `ui_lobby/ui_userinfo_item.bml` | 定名 | 4509D5,45F8A6,6C806E,6EE0EB,73DC82 | 117 | 117 | 122 | 0 | 122 |
| `ui_lobby/ui_userinfo_tag.bml` | 定名 | 4526DB,45F5AB,6C7D6B,6ED6AB,73D4AB,7D0CCB,851AAB | 12 | 12 | 29 | 0 | 29 |
| `ui_login/ui_login.bml` | 模板 | 72DD5D | 8 | 8 | 6 | 0 | 6 |
| `ui_login/ui_pop_login.bml` | 定名 | 728A72,72BD15 | 5 | 5 | 9 | 0 | 9 |
| `ui_map/ui_room_court.bml` | 定名 | 7EEA15,805985,95A8E5 | 1 | 1 | 1 | 0 | 1 |
| `ui_minigame/ui_mginfo.bml` | 定名 | AE11AB | 8 | 8 | 41 | 0 | 41 |
| `ui_minigame/ui_mgkillcount.bml` | 待查 | – | 2 | 2 | 11 | 0 | 11 |
| `ui_minigame/ui_mgtopboard.bml` | 定名 | AE0FCE | 8 | 8 | 47 | 0 | 47 |
| `ui_minigame/ui_mgtoptimeoutbar.bml` | 定名 | AE12EF | 2 | 2 | 3 | 0 | 3 |
| `ui_minigame/ui_minigame.bml` | 定名 | AE106D | 2 | 2 | 8 | 0 | 8 |
| `ui_minigame/ui_minigamecount.bml` | 定名 | AE110C | 1 | 1 | 6 | 0 | 6 |
| `ui_minigame/ui_minigameoxquiz.bml` | 定名 | AE20FA | 7 | 7 | 7 | 0 | 7 |
| `ui_minigame/ui_minigameoxquizalarm.bml` | 定名 | AE2181 | 1 | 1 | 5 | 0 | 5 |
| `ui_minigame/ui_pop_minigame.bml` | 定名 | AE124A | 2 | 2 | 3 | 0 | 3 |
| `ui_minigame/ui_runaway_message.bml` | 定名 | AE198F | 2 | 2 | 1 | 0 | 1 |
| `ui_minigame/ui_runaway_rank.bml` | 定名 | AE185D | 6 | 6 | 6 | 0 | 6 |
| `ui_minigame/ui_runaway_siren.bml` | 定名 | AE1AC1 | 1 | 1 | 7 | 0 | 7 |
| `ui_minigame/ui_runaway_touch.bml` | 定名 | AE18F6 | 3 | 3 | 2 | 0 | 2 |
| `ui_minigame/ui_runaway_winner.bml` | 定名 | AE1A28 | 2 | 2 | 2 | 0 | 2 |
| `ui_mission/mission_detailinfo.bml` | 定名 | AD9D34 | 7 | 7 | 17 | 0 | 17 |
| `ui_mission/mission_msg.bml` | 定名 | AD9E23 | 8 | 8 | 27 | 0 | 27 |
| `ui_mission/mission_mylist.bml` | 定名 | AD9BD9 | 9 | 9 | 42 | 0 | 41 |
| `ui_mission/mission_npcdlg.bml` | 定名 | AD9983 | 24 | 24 | 80 | 0 | 80 |
| `ui_observer/ui_observer_in_match.bml` | 定名 | 68C0B0 | 5 | 5 | 5 | 0 | 5 |
| `ui_pcbang/ui_pcbang_channel.bml` | 定名 | 612ED6 | 1 | 1 | 2 | 0 | 2 |
| `ui_pcbang/ui_pcbang_createpage_top.bml` | 定名 | 897A66 | 34 | 34 | 120 | 0 | 120 |
| `ui_pcbang/ui_pcbangevent.bml` | 定名 | 6F0736 | 6 | 6 | 32 | 0 | 32 |
| `ui_pop_channel_list/ui_pop_channel_list.bml` | 定名 | 631158 | 29 | 29 | 91 | 0 | 91 |
| `ui_pop_coachcard/ui_pop_coachcard_combine.bml` | 定名 | 8D418E | 16 | 16 | 16 | 0 | 16 |
| `ui_pop_coachcard/ui_pop_coachcard_combineinfo.bml` | 待查 | – | 14 | 14 | 14 | 0 | 14 |
| `ui_pop_coachcard/ui_pop_coachcard_single.bml` | 定名 | 8D42F4 | 17 | 17 | 14 | 0 | 14 |
| `ui_pop_coachcard/ui_pop_coachcard_single_confirm.bml` | 定名 | 8D43A7 | 18 | 18 | 15 | 0 | 15 |
| `ui_pop_compensation/ui_pop_compensation.bml` | 定名 | 793B0E | 20 | 20 | 85 | 0 | 85 |
| `ui_pop_compensation/ui_pop_compensation.bml.bak` | 待查 | – | 20 | 20 | 70 | 0 | 70 |
| `ui_pop_competition/ui_competition.bml` | 定名 | 781796 | 10 | 10 | 11 | 0 | 11 |
| `ui_pop_competition/ui_competitionok.bml` | 定名 | 78182E | 8 | 8 | 3 | 0 | 3 |
| `ui_pop_dormancy/ui_popup_invite.bml` | 待查 | – | 13 | 13 | 74 | 0 | 74 |
| `ui_pop_dropdown/ui_pop_dropdown_avoidteam_category.bml` | 定名 | 67B0D2 | 6 | 6 | 6 | 0 | 6 |
| `ui_pop_dropdown/ui_pop_dropdown_clubgrade.bml` | 定名 | 6788DB,6789C1 | 4 | 4 | 16 | 0 | 16 |
| `ui_pop_dropdown/ui_pop_dropdown_freecourt_slot_close.bml` | 待查 | – | 2 | 2 | 8 | 0 | 8 |
| `ui_pop_dropdown/ui_pop_dropdown_game_mode.bml` | 定名 | 67AE67 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_game_mode_showtime.bml` | 待查 | – | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_game_mode_twn_classic.bml` | 定名 | 67ADB4 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_game_mode_twn_showtime.bml` | 定名 | 67AD01 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_groupbattle_invite.bml` | 定名 | 67B32A | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_keyoption.bml` | 定名 | 67A347 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_level.bml` | 待查 | – | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_limit_user.bml` | 定名 | 67A4BB | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_limit_user_add_ai.bml` | 待查 | – | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_pcbangstat.bml` | 待查 | – | 12 | 12 | 48 | 0 | 48 |
| `ui_pop_dropdown/ui_pop_dropdown_position.bml` | 定名 | 678B91 | 8 | 8 | 32 | 0 | 32 |
| `ui_pop_dropdown/ui_pop_dropdown_position_ex.bml` | 定名 | 678ADE | 10 | 10 | 40 | 0 | 40 |
| `ui_pop_dropdown/ui_pop_dropdown_practice_method.bml` | 定名 | 67A5D7 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_practice_method_detail.bml` | 定名 | 67A6F3 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_practice_method_detail_quickjoin.bml` | 定名 | 67A942 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_practice_method_quickjoin.bml` | 定名 | 67A80F | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_quickjoin_position.bml` | 定名 | 679680 | 10 | 10 | 40 | 0 | 40 |
| `ui_pop_dropdown/ui_pop_dropdown_rankinginfo_combo.bml` | 定名 | 6858CA | 3 | 3 | 12 | 0 | 12 |
| `ui_pop_dropdown/ui_pop_dropdown_room_mode.bml` | 定名 | 67AA75 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_room_position.bml` | 定名 | 6830BA,68389A | 9 | 9 | 36 | 0 | 36 |
| `ui_pop_dropdown/ui_pop_dropdown_room_position_ex.bml` | 定名 | 68344D,683CDD | 11 | 11 | 44 | 0 | 44 |
| `ui_pop_dropdown/ui_pop_dropdown_room_title.bml` | 定名 | 67AB91 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_roomjoin_avoidteam_category.bml` | 定名 | 67AFB6 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_roomlevel.bml` | 定名 | 679B83 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_season_5vs5_category.bml` | 定名 | 67B67E | 3 | 3 | 3 | 0 | 3 |
| `ui_pop_dropdown/ui_pop_dropdown_season_category.bml` | 定名 | 679C9F | 3 | 3 | 3 | 0 | 3 |
| `ui_pop_dropdown/ui_pop_dropdown_season_showtime_category.bml` | 定名 | 67B446 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_season_tournament_category.bml` | 定名 | 679ED7 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_teamlevel.bml` | 定名 | 679A67 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_total_category.bml` | 定名 | 679DBB | 3 | 3 | 3 | 0 | 3 |
| `ui_pop_dropdown/ui_pop_dropdown_total_showtime_category.bml` | 定名 | 67B562 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_total_tournament_category.bml` | 定名 | 679FF3 | 3 | 3 | 3 | 0 | 3 |
| `ui_pop_dropdown/ui_pop_dropdown_tournament_game_mode.bml` | 定名 | 678FB5 | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_tournament_playmode.bml` | 定名 | 67B20E | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_tournament_scale.bml` | 定名 | 67911B | 7 | 7 | 7 | 0 | 7 |
| `ui_pop_dropdown/ui_pop_dropdown_tournament_scale_priority.bml` | 定名 | 67951A | 2 | 2 | 2 | 0 | 2 |
| `ui_pop_dropdown/ui_pop_dropdown_vsroom_position.bml` | 定名 | 6841DD | 10 | 10 | 40 | 0 | 40 |
| `ui_pop_framecheck/ui_pop_framecheck.bml` | 定名 | 4482ED | 11 | 11 | 10 | 0 | 10 |
| `ui_pop_friendlist/ui_popup_friendlist.bml` | 定名 | 7A0316 | 8 | 8 | 48 | 0 | 0 |
| `ui_pop_height/ui_itemsetup.bml` | 定名 | 7A8B74 | 42 | 42 | 101 | 0 | 101 |
| `ui_pop_invite/ui_itemsetup.bml` | 待查 | – | 45 | 45 | 101 | 0 | 101 |
| `ui_pop_invite/ui_popup_invite.bml` | 定名 | 6B1CD7,89E83A | 19 | 19 | 90 | 0 | 90 |
| `ui_pop_itembag/ui_popup_coachcardbag.bml` | 定名 | 8F1803 | 30 | 30 | 87 | 0 | 87 |
| `ui_pop_itembag/ui_popup_itembag.bml` | 定名 | 7A1283 | 58 | 58 | 122 | 0 | 122 |
| `ui_pop_itembuy/ui_pop_buy_randomcard.bml` | 定名 | 6B7161 | 17 | 17 | 24 | 0 | 24 |
| `ui_pop_itembuy/ui_pop_itembuy_multi.bml` | 待查 | – | 35 | 35 | 86 | 0 | 86 |
| `ui_pop_itembuy/ui_pop_itembuy_multi_confirm.bml` | 待查 | – | 27 | 27 | 31 | 0 | 31 |
| `ui_pop_itembuy/ui_pop_itembuy_single.bml` | 定名 | 6B6C6F | 21 | 21 | 47 | 0 | 47 |
| `ui_pop_itembuy/ui_pop_itembuy_single_confirm.bml` | 定名 | 6B6D22 | 18 | 18 | 19 | 0 | 19 |
| `ui_pop_itembuy/ui_pop_itembuy_single_confirm_set.bml` | 定名 | AFE40A | 25 | 25 | 21 | 0 | 21 |
| `ui_pop_itembuy/ui_pop_itembuy_single_set.bml` | 定名 | AFE54A | 31 | 31 | 78 | 1 | 77 |
| `ui_pop_itembuy/ui_pop_present.bml` | 定名 | 7B8BD1 | 22 | 22 | 44 | 0 | 44 |
| `ui_pop_itembuy/ui_pop_present_confirm.bml` | 定名 | 7BA2EA | 18 | 18 | 15 | 0 | 15 |
| `ui_pop_itembuy/ui_pop_present_confirm_set.bml` | 定名 | B049BA | 26 | 26 | 17 | 0 | 17 |
| `ui_pop_itembuy/ui_pop_present_idcheck.bml` | 定名 | 7BECC9 | 7 | 7 | 18 | 0 | 18 |
| `ui_pop_itembuy/ui_pop_present_set.bml` | 定名 | B04AFA | 29 | 29 | 74 | 0 | 74 |
| `ui_pop_itembuy/ui_pop_retract.bml` | 定名 | 6B72F1,795611,7BAB8B,7BED6B,84F614,AFE488,AFE5C8,B04A38,B04B78 | 3 | 3 | 6 | 6 | 0 |
| `ui_pop_itembuy/ui_pop_select_itemoption.bml` | 定名 | 6B7214 | 8 | 8 | 31 | 0 | 31 |
| `ui_pop_joinmanager/ui_popup_clubjoinconfirm.bml` | 定名 | 79288E | 12 | 12 | 53 | 0 | 53 |
| `ui_pop_mailbox/ui_popup_mailbox.bml` | 定名 | 7ADCD5 | 37 | 37 | 94 | 0 | 94 |
| `ui_pop_maxlevel/ui_pop_getitem.bml` | 定名 | 789254 | 7 | 7 | 15 | 0 | 15 |
| `ui_pop_maxlevel/ui_pop_maxlevel.bml` | 定名 | 7B4D2A | 7 | 7 | 10 | 0 | 10 |
| `ui_pop_myinfo/ui_batteryevent.bml` | 定名 | 87B8F7,87BC5F | 12 | 12 | 27 | 0 | 27 |
| `ui_pop_myinfo/ui_pop_myinfo.bml` | 定名 | 86BF15 | 216 | 216 | 624 | 0 | 624 |
| `ui_pop_newmessage/ui_pop_newmessage.bml` | 定名 | 7B6D1E | 8 | 8 | 17 | 0 | 17 |
| `ui_pop_option/ui_graphicoption.bml` | 定名 | 77692D | 19 | 19 | 63 | 0 | 63 |
| `ui_pop_option/ui_keyoption.bml` | 定名 | 776807 | 12 | 11 | 132 | 0 | 132 |
| `ui_pop_option/ui_macrooption.bml` | 定名 | 77689A | 41 | 41 | 83 | 0 | 83 |
| `ui_pop_option/ui_normaloption.bml` | 定名 | 776774 | 16 | 16 | 77 | 0 | 77 |
| `ui_pop_option/ui_option.bml` | 定名 | 7766E1 | 6 | 6 | 30 | 0 | 30 |
| `ui_pop_option/ui_option_popupmymacro.bml` | 定名 | 7B3F05 | 22 | 22 | 142 | 0 | 142 |
| `ui_pop_promotion/ui_popup_position1_3.bml` | 定名 | 7D03A5 | 3 | 3 | 9 | 0 | 9 |
| `ui_pop_promotion/ui_popup_position2_3.bml` | 定名 | 7D0494 | 3 | 3 | 9 | 0 | 9 |
| `ui_pop_promotion/ui_popup_promotion.bml` | 定名 | 7BF59E | 4 | 4 | 10 | 0 | 10 |
| `ui_pop_rename/ui_popup_rename_buy.bml` | 定名 | 7C25A1 | 8 | 8 | 9 | 0 | 9 |
| `ui_pop_rename/ui_popup_rename_confirm.bml` | 定名 | 7C3DCE | 7 | 7 | 13 | 0 | 13 |
| `ui_pop_roomjoin/ui_pop_freecourt_create.bml` | 定名 | 8467A7 | 14 | 14 | 46 | 0 | 46 |
| `ui_pop_roomjoin/ui_pop_freecourt_create_twn_classic.bml` | 定名 | 8466F9 | 14 | 14 | 46 | 0 | 46 |
| `ui_pop_roomjoin/ui_pop_freecourt_create_twn_showtime.bml` | 定名 | 846646 | 14 | 14 | 46 | 0 | 46 |
| `ui_pop_roomjoin/ui_pop_freecourt_quick_join.bml` | 定名 | 84737D | 9 | 9 | 31 | 0 | 31 |
| `ui_pop_roomjoin/ui_pop_freecourt_quick_join_fail.bml` | 定名 | 7897C7 | 14 | 14 | 26 | 0 | 26 |
| `ui_pop_roomjoin/ui_pop_room_create.bml` | 定名 | 845966 | 11 | 11 | 36 | 0 | 36 |
| `ui_pop_roomjoin/ui_pop_team_auto_join.bml` | 待查 | – | 17 | 17 | 62 | 0 | 62 |
| `ui_pop_roomjoin/ui_pop_team_auto_join_twn_classic.bml` | 定名 | 8475F7 | 17 | 17 | 62 | 0 | 62 |
| `ui_pop_roomjoin/ui_pop_team_auto_join_twn_showtime.bml` | 定名 | 847544 | 17 | 17 | 62 | 0 | 62 |
| `ui_pop_roomjoin/ui_pop_team_create.bml` | 定名 | 845D1A | 15 | 15 | 42 | 0 | 42 |
| `ui_pop_roomjoin/ui_pop_team_create_ex.bml` | 待查 | – | 17 | 17 | 53 | 0 | 53 |
| `ui_pop_roomjoin/ui_pop_team_create_ex_twn_classic.bml` | 定名 | 845C67 | 17 | 17 | 53 | 0 | 53 |
| `ui_pop_roomjoin/ui_pop_team_create_ex_twn_showtime.bml` | 定名 | 845BB4 | 17 | 17 | 53 | 0 | 53 |
| `ui_pop_roomjoin/ui_pop_team_quick_join.bml` | 定名 | 8470ED | 8 | 8 | 32 | 0 | 32 |
| `ui_pop_roomjoin/ui_pop_team_quick_join_fail.bml` | 定名 | 78903A,789147 | 14 | 14 | 26 | 0 | 26 |
| `ui_pop_select/ui_pop_clubmanage.bml` | 定名 | 892FA8,893067 | 3 | 3 | 9 | 0 | 9 |
| `ui_pop_select/ui_pop_select.bml` | 定名 | 891CE4 | 20 | 20 | 68 | 0 | 68 |
| `ui_pop_select/ui_popup_sel_lobby_team3.bml` | 定名 | 891019 | 3 | 3 | 9 | 0 | 9 |
| `ui_pop_select/ui_popup_select_result.bml` | 定名 | 8931CA | 2 | 2 | 5 | 0 | 5 |
| `ui_pop_select/ui_popup_selectchat_menu.bml` | 定名 | 893126 | 2 | 2 | 5 | 0 | 5 |
| `ui_pop_select/ui_popup_selectlobby3.bml` | 定名 | 890F75,8910BD | 3 | 3 | 9 | 0 | 9 |
| `ui_pop_select/ui_popup_selectroom.bml` | 定名 | 891161 | 14 | 14 | 50 | 0 | 50 |
| `ui_pop_skillbag/ui_popup_skillbag.bml` | 定名 | 7C5083 | 197 | 197 | 307 | 0 | 307 |
| `ui_pop_userlist/ui_pop_userlist.bml` | 定名 | 888138 | 50 | 50 | 227 | 0 | 227 |
| `ui_pop_userlist/ui_popup_userfind.bml` | 定名 | 7A03D2 | 5 | 5 | 13 | 0 | 13 |
| `ui_popup/ui_getuniform.bml` | 定名 | 78B9A5 | 5 | 5 | 6 | 0 | 6 |
| `ui_popup/ui_itemsell.bml` | 定名 | 78875A,788A35 | 6 | 6 | 10 | 0 | 10 |
| `ui_popup/ui_popup_addfriend3.bml` | 定名 | 78B651 | 7 | 7 | 21 | 0 | 21 |
| `ui_popup/ui_popup_inviteme3.bml` | 定名 | 78ABEF,78ACC3 | 6 | 6 | 15 | 0 | 15 |
| `ui_popup/ui_popup_itemokcancel.bml` | 定名 | 78B18C | 8 | 8 | 13 | 0 | 13 |
| `ui_popup/ui_popup_ok3.bml` | 定名 | 7899F2,78A361,78AED3,78B509,78BCAB | 7 | 7 | 9 | 0 | 9 |
| `ui_popup/ui_popup_okcancel3.bml` | 定名 | 789EB3,78A245,78AB29,78B889,78BE9E,78BF64,78C096,78C21D | 6 | 6 | 14 | 0 | 14 |
| `ui_popup/ui_popup_okcancel4.bml` | 待查 | – | 6 | 6 | 14 | 0 | 14 |
| `ui_popup/ui_popup_okcancelcaution.bml` | 定名 | 789FCF | 7 | 7 | 13 | 0 | 13 |
| `ui_popup/ui_popup_recordevent.bml` | 定名 | 789BDA | 5 | 5 | 5 | 0 | 5 |
| `ui_popup/ui_popup_singleplay.bml` | 定名 | 788694 | 7 | 7 | 25 | 0 | 25 |
| `ui_popup/ui_popup_swear_chatban.bml` | 定名 | 471245 | 18 | 18 | 49 | 0 | 49 |
| `ui_popup/ui_popup_swear_reportuser.bml` | 定名 | 78C40C | 5 | 5 | 13 | 0 | 13 |
| `ui_popup/ui_popup_swear_userselect.bml` | 定名 | 474466 | 15 | 15 | 43 | 0 | 43 |
| `ui_popup/ui_popup_swearreport.bml` | 定名 | 78C3A0 | 5 | 5 | 13 | 0 | 13 |
| `ui_popup/ui_popup_teaminviteme.bml` | 定名 | 88F5E4 | 8 | 8 | 33 | 0 | 33 |
| `ui_popup/ui_popup_tournament.bml` | 定名 | 78ADA9 | 6 | 6 | 5 | 0 | 5 |
| `ui_popup/ui_roompass3.bml` | 定名 | 846A20,846AEF | 7 | 7 | 15 | 0 | 15 |
| `ui_randomcardshop/ui_pop_select_randomcard.bml` | 定名 | 44F6CE | 6 | 6 | 45 | 0 | 45 |
| `ui_randomcardshop/ui_randomcardshop.bml` | 定名 | 450879 | 20 | 20 | 90 | 0 | 90 |
| `ui_randomcardshop/ui_randomcardshop_slot.bml` | 另讀 | 479529 | 31 | 31 | 77 | 0 | 77 |
| `ui_rank/ui_rank.bml` | 定名 | 7D122F | 24 | 24 | 184 | 0 | 184 |
| `ui_rank/ui_rank_club.bml` | 定名 | 7D12E9 | 33 | 33 | 41 | 0 | 41 |
| `ui_rank/ui_rank_common.bml` | 定名 | 7D1013 | 33 | 33 | 116 | 0 | 116 |
| `ui_replay/ui_replay_in_match.bml` | 定名 | 68C688 | 21 | 21 | 76 | 0 | 76 |
| `ui_replay/ui_replay_user.bml` | 定名 | 68C15E,68C736 | 5 | 5 | 49 | 0 | 49 |
| `ui_result/popup_levelup.bml` | 定名 | 7AA76E | 4 | 4 | 31 | 0 | 31 |
| `ui_result/ui_result.bml` | 定名 | 7F2D87 | 42 | 42 | 185 | 0 | 185 |
| `ui_result/ui_result_fullcourt.bml` | 定名 | 7F25B5 | 57 | 57 | 179 | 10 | 169 |
| `ui_result/ui_resultex.bml` | 定名 | 802DA1 | 42 | 42 | 37 | 0 | 37 |
| `ui_result/ui_resultex_fame.bml` | 定名 | 8028C9 | 52 | 52 | 199 | 0 | 199 |
| `ui_result/ui_resultex_fame_count.bml` | 定名 | 802977 | 4 | 4 | 20 | 0 | 20 |
| `ui_room/ui_room.bml` | 待查 | – | 131 | 131 | 368 | 0 | 368 |
| `ui_room/ui_room_2e.bml` | 定名 | 8058E6 | 94 | 94 | 213 | 0 | 213 |
| `ui_room/ui_room_2e_twn.bml` | 定名 | 805842 | 94 | 94 | 213 | 0 | 213 |
| `ui_room/ui_room_charinfo.bml` | 定名 | 805D5E | 15 | 15 | 66 | 0 | 66 |
| `ui_room/ui_room_freecourt.bml` | 待查 | – | 45 | 45 | 138 | 0 | 138 |
| `ui_room/ui_room_freecourt_2e.bml` | 定名 | 805797 | 42 | 42 | 103 | 0 | 103 |
| `ui_room/ui_room_ready.bml` | 定名 | 805CBF | 8 | 8 | 10 | 10 | 0 |
| `ui_room/ui_room_teamlist.bml` | 定名 | 805E2C | 34 | 34 | 125 | 34 | 125 |
| `ui_shop/ui_iteminfo.bml` | 定名 | 6B6E95,8D4241 | 5 | 5 | 6 | 0 | 6 |
| `ui_shop/ui_itemshop.bml` | 定名 | 6C7FB5 | 28 | 28 | 183 | 9 | 174 |
| `ui_shop/ui_itemshop_slot.bml` | 另讀 | 60CCE6 | 24 | 24 | 43 | 0 | 43 |
| `ui_shop/ui_itemshop_tab.bml` | 待查 | – | 1 | 1 | 68 | 0 | 68 |
| `ui_shop/ui_myitemshop.bml` | 定名 | 73DBC9 | 162 | 162 | 394 | 0 | 394 |
| `ui_shop/ui_myskillshop.bml` | 定名 | 756441 | 469 | 464 | 566 | 0 | 566 |
| `ui_shop/ui_pop_ppcroomitem_set.bml` | 定名 | 6B6F48 | 13 | 13 | 42 | 1 | 41 |
| `ui_shop/ui_popup_preview.bml` | 待查 | – | 8 | 8 | 11 | 0 | 11 |
| `ui_shop/ui_premiumslot_itemshop.bml` | 定名 | 451334,4605C1,6C9575,8D70B4 | 16 | 16 | 18 | 0 | 18 |
| `ui_shop/ui_premiumslot_myitem.bml` | 定名 | 73F379,8E39AB | 16 | 16 | 18 | 0 | 18 |
| `ui_shop/ui_skillshop.bml` | 定名 | 852169 | 45 | 45 | 117 | 0 | 117 |
| `ui_shop/ui_skillshop_popbuy.bml` | 定名 | 84DDB3 | 16 | 16 | 25 | 0 | 25 |
| `ui_shop/ui_skillshop_poppreview.bml` | 定名 | 7884BC | 8 | 8 | 11 | 0 | 11 |
| `ui_singleplay/ui_aigame.bml` | 定名 | 93BBF0 | 22 | 22 | 133 | 0 | 133 |
| `ui_singleplay/ui_episode.bml` | 定名 | 93BA2D | 34 | 33 | 139 | 0 | 139 |
| `ui_singleplay/ui_minigame_result.bml` | 定名 | 94F5C1 | 26 | 26 | 126 | 0 | 126 |
| `ui_singleplay/ui_play_minigame.bml` | 定名 | 93B875 | 25 | 25 | 57 | 0 | 57 |
| `ui_singleplay/ui_pop_episode.bml` | 定名 | 92B24B | 24 | 24 | 51 | 0 | 51 |
| `ui_singleplay/ui_popup_aiload.bml` | 定名 | 7ED03B,9527EA | 4 | 4 | 4 | 0 | 4 |
| `ui_singleplay/ui_popup_sel_ai.bml` | 定名 | 94EAB2 | 7 | 7 | 28 | 0 | 28 |
| `ui_singleplay/ui_practice.bml` | 定名 | 93B71A,93BCDD | 15 | 15 | 45 | 0 | 45 |
| `ui_singleplay/ui_retryreturn_minigame.bml` | 定名 | 78BE2E | 5 | 5 | 13 | 0 | 13 |
| `ui_singleplay/ui_room_tutorial.bml` | 待查 | – | 52 | 52 | 266 | 0 | 266 |
| `ui_singleplay/ui_room_tutorial_2e.bml` | 定名 | 7EE985,95A855 | 51 | 51 | 264 | 0 | 264 |
| `ui_singleplay/ui_timeoff_minigame.bml` | 定名 | 93B914 | 1 | 1 | 10 | 0 | 10 |
| `ui_singleplay/ui_tutorial.bml` | 定名 | 93B7C5 | 47 | 47 | 95 | 0 | 95 |
| `ui_totalicon/mission_icon1.bml` | 待查 | – | 2 | 2 | 5 | 0 | 5 |
| `ui_totalicon/mission_icon5.bml` | 定名 | 65F422,660850,66755D,670DCB,7EEAB2,805B6F,897AF1,8B6591,8C76D3,95A982 | 12 | 12 | 30 | 0 | 30 |
| `ui_totalicon/mission_icon6.bml` | 定名 | 450A90,45FA0F,633A66,641B8F,65A3C9,6C81D7,6EDF11,72E700,73DDEB,7565AA,76C949,7D10CE,85229E,865473,8D682F,8E34A5 | 14 | 14 | 35 | 0 | 35 |
| `ui_totalicon/mission_icon_vslobby.bml` | 定名 | A7EEBE | 16 | 16 | 40 | 0 | 40 |
| `ui_totalicon/total_2icon.bml` | 待查 | – | 4 | 4 | 10 | 0 | 10 |
| `ui_totalicon/total_3icon.bml` | 待查 | – | 6 | 6 | 15 | 0 | 15 |
| `ui_totalicon/total_4icon.bml` | 定名 | 450B43,45FAC2,633AF5,641C42,65A449,65F4B7,660903,667604,670E72,6C828A,6EDFA9,72E7B3,73DE9E,75665D,76C9C9,7D1181,7EEB47,805C13,852333,8654F3,897B71,8B6635,8C7777,8D68D3,8E3549,95AA17 | 8 | 8 | 20 | 0 | 20 |
| `ui_totalicon/total_icon.bml` | 待查 | – | 8 | 8 | 20 | 0 | 20 |
| `ui_tournament/ui_join_tournament_button_in_lobby.bml` | 定名 | 45FB70,6C8338,6EE367,73DF4C,75670B,8523C3,8D6972,8E35E8 | 9 | 9 | 15 | 0 | 15 |
| `ui_tournament/ui_pop_result_groupbattle_buff.bml` | 定名 | 89DD4E | 6 | 6 | 15 | 0 | 15 |
| `ui_tournament/ui_popup_create_tournament.bml` | 定名 | 89D15A | 10 | 10 | 30 | 0 | 30 |
| `ui_tournament/ui_popup_join_tournament.bml` | 定名 | 8A087A | 21 | 21 | 75 | 0 | 75 |
| `ui_tournament/ui_popup_quickjoin_tournament.bml` | 定名 | 8A230A | 8 | 8 | 35 | 0 | 35 |
| `ui_tournament/ui_popup_quickjoin_tournament_waiting.bml` | 定名 | 8A2B83 | 14 | 14 | 26 | 0 | 26 |
| `ui_tournament/ui_tot_wholelist_256.bml` | 定名 | 8C7456 | 45 | 45 | 155 | 0 | 155 |
| `ui_tournament/ui_tournament_batting.bml` | 定名 | 8B436B | 12 | 12 | 35 | 0 | 35 |
| `ui_tournament/ui_tournament_changeteam.bml` | 定名 | 8A469B | 2 | 2 | 5 | 0 | 5 |
| `ui_tournament/ui_tournament_focuschangeteam.bml` | 定名 | 8A4841 | 2 | 2 | 1 | 0 | 1 |
| `ui_tournament/ui_tournament_mainwnd.bml` | 定名 | 8A3A16 | 24 | 24 | 117 | 0 | 117 |
| `ui_tournament/ui_tournament_matchlist.bml` | 定名 | 8B61C4,8C7384 | 6 | 6 | 11 | 0 | 11 |
| `ui_tournament/ui_tournament_matchlist_08.bml` | 定名 | 8B6308 | 57 | 57 | 158 | 0 | 158 |
| `ui_tournament/ui_tournament_myteaminfo.bml` | 定名 | 8A4D9F | 4 | 4 | 12 | 0 | 12 |
| `ui_tournament/ui_tournament_room.bml` | 定名 | 8A3F89 | 32 | 32 | 122 | 0 | 122 |
| `ui_tournament/ui_tournament_roomlist.bml` | 定名 | 8A3C36 | 42 | 42 | 121 | 0 | 121 |
| `ui_tournament/ui_tournament_teaminfo.bml` | 定名 | 8B6257 | 3 | 3 | 8 | 0 | 8 |
| `ui_tournament/ui_tournament_teammember.bml` | 定名 | 8A4AF6 | 6 | 6 | 10 | 0 | 10 |
| `ui_tournament/ui_tournament_totticketcnt.bml` | 定名 | 8B4002,8B4B8B | 4 | 4 | 13 | 0 | 13 |
| `ui_tournament/ui_tournament_tree_2.bml` | 模板 | 8A4382 | 7 | 7 | 61 | 0 | 61 |
| `ui_tournament/ui_tournament_tree_4.bml` | 模板 | 8A4382 | 8 | 8 | 77 | 0 | 77 |
| `ui_tournament/ui_tournament_tree_8.bml` | 模板 | 8A4382 | 9 | 9 | 115 | 0 | 115 |
| `ui_vslobby/emotionkeysetup.bml` | 定名 | A7F53A | 30 | 30 | 59 | 0 | 59 |
| `ui_vslobby/ui_emotionlist.bml` | 定名 | A7F379 | 13 | 13 | 76 | 0 | 76 |
| `ui_vslobby/ui_pop_vslobby_channellist.bml` | 定名 | A7B631 | 25 | 25 | 53 | 0 | 53 |
| `ui_vslobby/ui_popup_notice.bml` | 定名 | 78E18B | 10 | 10 | 13 | 0 | 13 |
| `ui_vslobby/ui_targetview.bml` | 定名 | A7F85A | 13 | 13 | 27 | 0 | 26 |
| `ui_vslobby/ui_vslobby.bml` | 定名 | A7EAAC | 7 | 7 | 17 | 0 | 17 |
| `ui_vslobby/ui_vslobby_chat.bml` | 定名 | A7EF69 | 25 | 25 | 127 | 0 | 127 |
| `ui_vslobby/ui_vslobby_friendlist.bml` | 定名 | AB62A6 | 7 | 7 | 23 | 0 | 23 |
| `ui_vslobby/ui_vslobby_guide.bml` | 定名 | A7EBEA | 6 | 6 | 42 | 0 | 42 |
| `ui_vslobby/ui_vslobby_guide_npc_back.bml` | 待查 | – | 4 | 4 | 3 | 0 | 3 |
| `ui_vslobby/ui_vslobby_match_channel_list.bml` | 定名 | A7FC30 | 20 | 20 | 67 | 0 | 67 |
| `ui_vslobby/ui_vslobby_match_room.bml` | 定名 | A7FCDE | 35 | 35 | 104 | 0 | 104 |
| `ui_vslobby/ui_vslobby_match_team_list.bml` | 定名 | A7FD8C | 32 | 32 | 100 | 0 | 100 |
| `ui_vslobby/ui_vslobby_match_tourament.bml` | 定名 | A7FEE8 | 8 | 8 | 26 | 0 | 26 |
| `ui_vslobby/ui_vslobby_minimap.bml` | 定名 | A7EB4B | 33 | 33 | 91 | 0 | 91 |
| `ui_vslobby/ui_vslobby_move.bml` | 待查 | – | 2 | 2 | 8 | 0 | 8 |
| `ui_vslobby/ui_vslobby_quickmenu.bml` | 定名 | A7FB82 | 5 | 5 | 9 | 0 | 9 |
| `ui_vslobby/ui_vslobby_tourn_teaminfo.bml` | 定名 | A7FF96 | 3 | 3 | 8 | 0 | 8 |
| `ui_vslobby/ui_vslobby_wait_enemy.bml` | 定名 | A7FE3A | 11 | 11 | 11 | 0 | 11 |
