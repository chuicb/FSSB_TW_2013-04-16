# 介面工廠、載入點與控制項查找

[方法與案例](../ui.md) · [定義與貼圖](ui-assets.md) · [地圖](ui-maps.md) · [工廠 +160 / +172](dispatchers.md)

PE 以實體 E8 點計，C 以反編譯呼叫計。每個載入點按包／檔小寫查找；只有兩個實參都已知才判斷。
一般與群組兩入口共有 373 組不同的固定包／檔，其中 323 份命中、2 個僅異包同名、48 個未見。另讀 DOM 是四個獨立槽位函式，不重計兩個入口本身。
v41、任一槽分別為從 v41 或 v0–64 經至多兩個 E8 找到該點所在函式的數量。多畫面共享一點仍只數一次。

| 入口 | C | PE | 命中 | 異包同名 | 未見 | 動態 | v41 | 任一槽 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5E73C0 一般 | 485 | 487 | 430 | 2 | 49 | 6 | 442 | 479 |
| 5E71C0 群組 | 72 | 72 | 67 | 0 | 3 | 2 | 37 | 60 |
| C1D700 另讀 DOM | 4 | 4 | 3 | 0 | 1 | 0 | 4 | 4 |

## 工廠 → v41 → 介面載入

工廠編號不是網路 ID。`+164` 是 v41 的入口。0、1、2 是**抵達載入點所在函式**的最短直接呼叫邊數；最後那個載入 call 不算一邊。欄值為各深度的 PE 點數，含動態、重複及未命中。
定義欄只數該入口下的固定名稱命中檔（含另讀 DOM），不含模板。查找欄分母為同一入口下的字面 ID 查找點，分子為其中至少在一份該入口定義見同名者。跨分支取聯集，不證明實際綁定。
`ui-links.tsv` 共 2,147 列，選每個（工廠、槽、所在函式）的一條最短直接路徑。例：有 72 類的 v42 可連到 `5E6F50`，不把該處有條件的共用載入併入 v41。
同一函式可連到多個畫面，**不可跨列求和當實體呼叫數**。0 也不表示沒有介面，例如 Login 另從 v50 載入。

| 工廠 | 類別 | +164 | 0 | 1 | 2 | 定義 | 查找同名 / 字面 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | Login | 7270D0 | 0 | 0 | 0 | 0 | 0 / 0 |
| 1 | Channel | 6125F0 | 3 | 0 | 0 | 3 | 18 / 28 |
| 2 | Lobby | 6EE640 | 2 | 9 | 4 | 15 | 100 / 112 |
| 3 | Room | 806050 | 0 | 11 | 0 | 11 | 196 / 202 |
| 4 | Loading | 6E76A0 | 23 | 0 | 0 | 15 | 29 / 31 |
| 5 | Game | 6894B0 | 22 | 4 | 0 | 17 | 226 / 237 |
| 6 | Notice | 7747D0 | 3 | 0 | 0 | 1 | 0 / 0 |
| 7 | Rank | 7D0ED0 | 5 | 0 | 0 | 5 | 39 / 41 |
| 8 | CreateChar_1 | 65F220 | 4 | 0 | 0 | 4 | 1 / 1 |
| 9 | CreateChar_2 | 6605A0 | 4 | 0 | 0 | 4 | 52 / 52 |
| 10 | CreateChar_Special1 | 667100 | 4 | 0 | 0 | 2 | 0 / 0 |
| 11 | CreateChar_Special2 | 670AE0 | 3 | 0 | 0 | 2 | 0 / 14 |
| 12 | CreateChar_PCBang | 8976B0 | 0 | 3 | 0 | 3 | 28 / 28 |
| 13 | Result | 7F1EB0 | 3 | 4 | 0 | 6 | 165 / 175 |
| 14 | BackGround | 611A80 | 0 | 6 | 0 | 5 | 0 / 0 |
| 15 | ItemShop | 6C7E90 | 7 | 2 | 0 | 9 | 78 / 86 |
| 16 | MyItemShop | 73DAB0 | 7 | 1 | 0 | 8 | 47 / 50 |
| 17 | ItemPopup | 6B6AC0 | 10 | 0 | 0 | 7 | 79 / 83 |
| 18 | RoomJoin | 8457D0 | 14 | 0 | 0 | 13 | 48 / 48 |
| 19 | Popup | 783950 | 0 | 37 | 0 | 21 | 83 / 85 |
| 20 | SkillShop | 8523F0 | 1 | 5 | 1 | 7 | 63 / 65 |
| 21 | Option | 7765C0 | 6 | 0 | 0 | 6 | 99 / 118 |
| 22 | UserMenu | 88F4E0 | 1 | 0 | 0 | 1 | 3 / 3 |
| 23 | Invite | 6B1BC0 | 1 | 0 | 0 | 1 | 15 / 15 |
| 24 | PopupInviteTournament | 89E5B0 | 0 | 1 | 0 | 1 | 13 / 13 |
| 25 | Position | 7D02A0 | 2 | 0 | 0 | 2 | 4 / 4 |
| 26 | PopCmpt | 781620 | 2 | 0 | 0 | 2 | 10 / 10 |
| 27 | MySkillShop | 756340 | 6 | 0 | 0 | 6 | 34 / 35 |
| 28 | UserList | 888040 | 1 | 0 | 0 | 1 | 31 / 34 |
| 29 | CInterfacePopupSelect | 890E20 | 9 | 0 | 0 | 7 | 156 / 158 |
| 30 | PopupCreate | 795440 | 23 | 0 | 0 | 9 | 124 / 197 |
| 31 | PopupSpecialAvatarSupply | 7CD320 | 0 | 2 | 0 | 0 | 0 / 16 |
| 32 | UserInfo | 86BE00 | 1 | 1 | 0 | 2 | 228 / 237 |
| 33 | PopupFriend | 7A0230 | 2 | 0 | 0 | 2 | 2 / 4 |
| 34 | PopupPaper | 7B6C50 | 1 | 0 | 0 | 1 | 1 / 1 |
| 35 | PopupPresent | 7B8A60 | 3 | 0 | 0 | 3 | 36 / 39 |
| 36 | PopupMailBox | 7ADBE0 | 1 | 0 | 0 | 1 | 22 / 24 |
| 37 | PopupCash | 78DE50 | 4 | 0 | 0 | 2 | 0 / 0 |
| 38 | PopupAnim | 896DD0 | 0 | 0 | 0 | 0 | 0 / 0 |
| 39 | PopupMyMacro | 7B3DF0 | 1 | 0 | 0 | 1 | 6 / 6 |
| 40 | PopupRename | 7C2430 | 3 | 0 | 0 | 1 | 9 / 17 |
| 41 | PopupRenameConfirm | 7C3D00 | 1 | 0 | 0 | 1 | 6 / 6 |
| 42 | IDCheck | 6AD420 | 0 | 0 | 0 | 0 | 0 / 0 |
| 43 | ClubList | 633900 | 3 | 0 | 0 | 3 | 27 / 34 |
| 44 | MyClub | 72E480 | 4 | 0 | 0 | 4 | 5 / 5 |
| 45 | PopupClub | 78F430 | 8 | 0 | 0 | 0 | 0 / 21 |
| 46 | PopupPromotion | 7BF4D0 | 1 | 0 | 0 | 1 | 0 / 0 |
| 47 | ClubManage | 65A270 | 3 | 0 | 0 | 3 | 10 / 10 |
| 48 | ViolationTime | 8902E0 | 1 | 0 | 0 | 1 | 14 / 14 |
| 49 | SkillPopup | 84DCA0 | 2 | 0 | 0 | 2 | 16 / 17 |
| 50 | Dropdown | 6786D0 | 35 | 6 | 0 | 35 | 229 / 231 |
| 51 | ChannelList | 631060 | 1 | 0 | 0 | 1 | 3 / 3 |
| 52 | GamePractice | 9387C0 | 8 | 3 | 0 | 7 | 112 / 228 |
| 53 | Room_AI | 951DD0 | 1 | 5 | 0 | 6 | 81 / 81 |
| 54 | PopupAISelect | 94E9F0 | 1 | 0 | 0 | 1 | 6 / 6 |
| 55 | ResultPractice | 94F4E0 | 1 | 0 | 0 | 1 | 20 / 20 |
| 56 | Episode | 92B0B0 | 2 | 0 | 0 | 2 | 6 / 9 |
| 57 | ClubLobby | 641790 | 5 | 1 | 0 | 6 | 45 / 48 |
| 58 | UserListClub | 607250 | 1 | 0 | 0 | 1 | 14 / 16 |
| 59 | MatchRecord | 605BD0 | 1 | 0 | 0 | 1 | 8 / 8 |
| 60 | GamePlayGround | 931E50 | 0 | 2 | 0 | 1 | 21 / 77 |
| 61 | PopAbility | 7801C0 | 1 | 0 | 0 | 1 | 60 / 60 |
| 62 | VSLobby | A82520 | 0 | 0 | 0 | 0 | 0 / 26 |
| 63 | VisualLobbyList | A7B560 | 1 | 0 | 0 | 1 | 5 / 5 |
| 64 | VSLobbyFriendList | AB61D0 | 1 | 0 | 0 | 1 | 0 / 0 |
| 65 | VSLobbyMiniGame | AE0EE0 | 6 | 0 | 0 | 6 | 17 / 17 |
| 66 | Mission | AD9880 | 4 | 0 | 0 | 4 | 6 / 6 |
| 67 | PopupPresentIDCheck | 7BEBF0 | 2 | 0 | 0 | 2 | 2 / 2 |
| 68 | PopupItemBag | 7A1170 | 1 | 0 | 0 | 1 | 12 / 12 |
| 69 | PopupItemSetup | 7A8A30 | 1 | 0 | 0 | 1 | 11 / 11 |
| 70 | PopupSkillBag | 7C4F70 | 1 | 0 | 0 | 1 | 22 / 26 |
| 71 | PopupClubJoinManage | 7927C0 | 1 | 0 | 0 | 1 | 10 / 10 |
| 72 | PopupRelax | 7BFAC0 | 1 | 0 | 0 | 1 | 11 / 11 |
| 73 | SpecialTeamList | 865310 | 3 | 0 | 0 | 2 | 0 / 9 |
| 74 | MySpecialTeam | 76C7C0 | 3 | 0 | 0 | 2 | 0 / 21 |
| 75 | PopupSpecialTeam | 7CED70 | 2 | 0 | 0 | 0 | 0 / 2 |
| 76 | Tournament | 8A3350 | 0 | 0 | 0 | 0 | 0 / 4 |
| 77 | TournamentMatchList | 8B50F0 | 0 | 8 | 0 | 8 | 68 / 70 |
| 78 | TOTournamentWholeList | 8C6780 | 0 | 7 | 0 | 7 | 39 / 41 |
| 79 | PopupLevelup | 7AA6A0 | 1 | 0 | 0 | 1 | 3 / 4 |
| 80 | ReplayRoom | 7EC390 | 1 | 5 | 0 | 6 | 70 / 70 |
| 81 | ChannelEntrance | 630800 | 1 | 0 | 0 | 0 | 0 / 1 |
| 82 | PopupNoticeMaxLevel | 7B49C0 | 0 | 1 | 0 | 1 | 4 / 4 |
| 83 | AllUserPaper | 6110B0 | 1 | 0 | 0 | 0 | 0 / 1 |
| 84 | PopupJoinTournament | 8A01B0 | 0 | 1 | 0 | 1 | 20 / 20 |
| 85 | PopupCreateTournament | 89CBF0 | 0 | 1 | 0 | 1 | 4 / 4 |
| 86 | PopupQuickJoinTournament | 8A2210 | 0 | 1 | 0 | 1 | 2 / 2 |
| 87 | PopupWaitingQuickJoinTournament | 8A2A00 | 0 | 1 | 0 | 1 | 0 / 0 |
| 88 | RandomCardShop | 450760 | 6 | 2 | 0 | 8 | 54 / 55 |
| 89 | PopupRandomCard | 44F600 | 1 | 0 | 0 | 1 | 4 / 4 |
| 90 | SpecialClothesShop | 45F6D0 | 7 | 2 | 0 | 7 | 21 / 90 |
| 91 | SpecialShopPopup | 46E460 | 0 | 1 | 0 | 0 | 0 / 15 |
| 92 | CoachCardShop | 8D6550 | 7 | 1 | 0 | 8 | 38 / 39 |
| 93 | MyCoachCard | 8E3130 | 8 | 0 | 0 | 8 | 22 / 22 |
| 94 | PopupCoachCardBag | 8F16F0 | 1 | 0 | 0 | 1 | 5 / 5 |
| 95 | CoachCardPopup | 8D4040 | 4 | 0 | 0 | 4 | 34 / 36 |
| 96 | PopupCompensation | 793A40 | 1 | 0 | 0 | 1 | 3 / 3 |
| 97 | GroupBattle | 8F76A0 | 0 | 4 | 0 | 4 | 32 / 32 |
| 98 | PopupGroupBattleBuff | 89DC80 | 1 | 0 | 0 | 1 | 3 / 3 |
| 99 | PopupGroupbattleInfo | 902220 | 1 | 0 | 0 | 1 | 12 / 13 |
| 100 | GroupBattleList | 8FCDF0 | 1 | 0 | 0 | 1 | 21 / 21 |
| 101 | PopupBuyMultiStatItem | AFE610 | 0 | 0 | 4 | 3 | 32 / 33 |
| 102 | PopupPresentMultiStatItem | B04BC0 | 0 | 0 | 4 | 3 | 33 / 33 |
| 103 | SwearChatban | 471100 | 1 | 0 | 0 | 1 | 4 / 4 |
| 104 | Swearuser | 474330 | 1 | 0 | 0 | 1 | 1 / 1 |
| 105 | GroupBattleResult | 449580 | 1 | 0 | 0 | 1 | 19 / 19 |
| 106 | PopupFrameCheck | 4481B0 | 0 | 1 | 0 | 1 | 2 / 2 |
| 107 | PopupKurupon | 44B7B0 | 1 | 0 | 0 | 0 | 0 / 18 |

## 兩個查找函式的直接呼叫

共 9,023 個 PE 點；不同字面 ID 2,419 個，其中 2,077 個在定義中見原字串。唯一／多筆按**全庫節點**計，不是某一容器內的命中。
按實體點去重，有 4,120 處能由 v41 連到，包括 3,867 處字面查找。其中 3,264 處至少有一個畫面的 v41 也連到同名定義（不含模板）。
未見可來自其他載入方式、程式建立或條件分支。動態實參（包括上層包裝函式傳入的變數）不猜名稱。

| 查找 | C | PE | 唯一 | 多筆 | 未見 | 動態 |
| --- | --- | --- | --- | --- | --- | --- |
| C3B7F0 容器 | 8514 | 8533 | 3202 | 4276 | 571 | 484 |
| C4A190 群組 | 490 | 490 | 242 | 223 | 15 | 10 |

### C 與 PE 次數不同的查找

按所在函式、入口、原 ID 分組。這 17 組在 PE 比 C 共多 19 處。有重複名稱時不替個別點猜行號。

| 所在 VA | 入口 | ID | PE | C |
| --- | --- | --- | --- | --- |
| 6605A0 | C3B7F0 | `vartexture_character_balloon_misc` | 3 | 2 |
| 671F00 | C3B7F0 | `textinput_charid` | 1 | 0 |
| 68FC20 | C3B7F0 | `text_replay_speed` | 6 | 5 |
| 691D70 | C3B7F0 | `vartex_boost` | 6 | 5 |
| 691D70 | C3B7F0 | `vartexgroup_count` | 6 | 5 |
| 6B6AC0 | C3B7F0 | `text_choose1` | 7 | 5 |
| 6B6AC0 | C3B7F0 | `text_choose2` | 3 | 2 |
| 6B6AC0 | C3B7F0 | `text_choose3` | 3 | 2 |
| 6B6AC0 | C3B7F0 | `text_choose4` | 2 | 1 |
| 6CDB70 | C3B7F0 | `text_lobby_userinfo_item_price` | 7 | 6 |
| 7883A0 | C3B7F0 | `sprite_title` | 14 | 12 |
| 87D5D0 | C3B7F0 | `progressbar_summary_play` | 2 | 1 |
| 87D860 | C3B7F0 | `progressbar_summary_shop` | 2 | 1 |
| 87DAF0 | C3B7F0 | `progressbar_summary_ranking` | 2 | 1 |
| 87DD80 | C3B7F0 | `progressbar_summary_community` | 2 | 1 |
| 87E010 | C3B7F0 | `progressbar_summary_event` | 2 | 1 |
| 880B10 | C3B7F0 | `scroll_title_icon_list` | 1 | 0 |

### 未見原 ID

以下列出前 15 名及全部只差大小寫者。例示一個 PE 點，其餘見 `ui-lookups.tsv`。

| 原 ID | 次數 | 所在函式 | 查找點 | 只差大小寫 |
| --- | --- | --- | --- | --- |
| `sprite_tax` | 16 | 451FE0 | 4523C3 | – |
| `text_lobby_userinfo_champion_count` | 13 | 45F6D0 | 46038E | – |
| `button_Filter_new` | 10 | 6EE640 | 6EEFFA | – |
| `button_charlock` | 9 | 6125F0 | 612D39 | – |
| `button_specialteam` | 9 | 450760 | 4511C8 | – |
| `button_charge` | 8 | 641790 | 642407 | – |
| `sprite_channel_top_textinfo_5_1` | 8 | 6125F0 | 612BDC | – |
| `sprite_channel_top_textinfo_5_2` | 8 | 6125F0 | 612C07 | – |
| `button_clubview_radio` | 7 | 646950 | 646CCE | – |
| `scroll_info_list` | 7 | 6340F0 | 634299 | – |
| `sprite_specialshop_clothes` | 6 | 4647C0 | 46484D | – |
| `sprite_specialshop_ticket` | 6 | 4647C0 | 46488B | – |
| `textinput_clubpr` | 6 | 78F430 | 78F744 | – |
| `button_itemshop` | 5 | 746100 | 74617B | – |
| `button_maid_radio_menu` | 5 | 45F6D0 | 460023 | – |
| `button_levelup_OK` | 1 | 7AA6A0 | 7AA7B1 | button_levelup_ok |
| `vartexture_fame_Small` | 1 | 6182E0 | 61889B | vartexture_fame_small |

### 群組：同函式內的存取位置

共 335 個 `C4A190` 點與在前的 `5E71C0` 回傳值使用同一區域變數或物件欄位。其中 319 個至少有一條無回邊的候選路徑。`ui-groups.tsv` 的 `forward=0` 表示未判定，不是不可達。
位置以十進位表示：`[ebp-64]+232` 是從區域變數取指標，再看物件內的 +232。只比同函式，不跨事件追蹤物件，也不排除間接改寫。
36 個載入點，合計 363 對存取，按候選定義展開 381 列：同名 355、動態 ID 5、無定義 17、未見 ID 4。
同一個查找可能對應互斥檔案；「無定義」優先於動態 ID，其他才逐字比對檔內節點。

| 載入 VA | 位置 | 候選定義 | 同名 | 動態 ID | 無定義 | 未見 ID |
| --- | --- | --- | --- | --- | --- | --- |
| 4526DB | `[ebp-36]+9400` | ui_lobby/ui_userinfo_tag.bml | 9 | 0 | 0 | – |
| 45F5AB | `[ebp-36]+2836` | ui_lobby/ui_userinfo_tag.bml | 9 | 0 | 0 | – |
| 46E9BB | `[ebp-44]+220` | ui_shop/ui_specialshop_maid.bml | 0 | 0 | 17 | – |
| 6415BB | `[ebp-36]+200` | ui_club/ui_clublobby_roomlist.bml | 15 | 0 | 0 | – |
| 6830BA | `[ebp-16]` | ui_pop_dropdown/ui_pop_dropdown_room_position.bml | 12 | 0 | 0 | – |
| 68344D | `[ebp-16]` | ui_pop_dropdown/ui_pop_dropdown_room_position_ex.bml | 16 | 0 | 0 | – |
| 68389A | `[ebp-16]` | ui_pop_dropdown/ui_pop_dropdown_room_position.bml | 12 | 0 | 0 | – |
| 683CDD | `[ebp-16]` | ui_pop_dropdown/ui_pop_dropdown_room_position_ex.bml | 16 | 0 | 0 | – |
| 688E75 | `[ebp-376]+864` | ui_game/ui_gaugescore_home.bml | 9 | 0 | 0 | – |
| 688F20 | `[ebp-376]+868` | ui_game/ui_gaugescore_away.bml | 9 | 0 | 0 | – |
| 6C7D6B | `[ebp-36]+5260` | ui_lobby/ui_userinfo_tag.bml | 9 | 0 | 0 | – |
| 6ED6AB | `[ebp-36]+192` | ui_lobby/ui_userinfo_tag.bml | 9 | 0 | 0 | – |
| 6ED8B0 | `[ebp-64]+232` | ui_lobby/ui_lobby_roomlist_twn_showtime.bml | 28 | 0 | 0 | – |
| 6ED93C | `[ebp-64]+232` | ui_lobby/ui_lobby_roomlist_twn_classic.bml | 28 | 0 | 0 | – |
| 73D4AB | `[ebp-36]+1296` | ui_lobby/ui_userinfo_tag.bml | 9 | 0 | 0 | – |
| 7D0CCB | `[ebp-36]+2664` | ui_lobby/ui_userinfo_tag.bml | 9 | 0 | 0 | – |
| 805E2C | `[ebp-244]+2024` | ui_room/ui_room_teamlist.bml | 1 | 0 | 0 | – |
| 851AAB | `[ebp-36]+1732` | ui_lobby/ui_userinfo_tag.bml | 9 | 0 | 0 | – |
| 8A3A16 | `[ebp-36]+188` | ui_tournament/ui_tournament_mainwnd.bml | 9 | 0 | 0 | – |
| 8A3C36 | `[ebp-36]+260` | ui_tournament/ui_tournament_roomlist.bml | 13 | 0 | 0 | – |
| 8A3F89 | `[ebp-108]+344` | ui_tournament/ui_tournament_room.bml | 10 | 1 | 0 | – |
| 8A4382 | `[ebp-108]+444` | ui_tournament/ui_tournament_tree_2.bml | 7 | 0 | 0 | vartexgroup_tree_node2, vartexgroup_tree_node4 |
| 8A4382 | `[ebp-108]+444` | ui_tournament/ui_tournament_tree_4.bml | 8 | 0 | 0 | vartexgroup_tree_node4 |
| 8A4382 | `[ebp-108]+444` | ui_tournament/ui_tournament_tree_8.bml | 9 | 0 | 0 | – |
| 8A4841 | `[ebp-92]+504` | ui_tournament/ui_tournament_focuschangeteam.bml | 1 | 0 | 0 | – |
| 8A4AF6 | `[ebp-152]+508` | ui_tournament/ui_tournament_teammember.bml | 4 | 0 | 0 | – |
| 8B4002 | `[ebp-332]+520` | ui_tournament/ui_tournament_totticketcnt.bml | 4 | 0 | 0 | – |
| 8B436B | `[ebp-308]+516` | ui_tournament/ui_tournament_batting.bml | 4 | 0 | 0 | – |
| 8B4B8B | `[ebp-72]+520` | ui_tournament/ui_tournament_totticketcnt.bml | 4 | 0 | 0 | – |
| 931B0A | `[ebp-44]+2036` | ui_game_playground/ui_practice_menu.bml | 21 | 0 | 0 | button_practice_method_block |
| 94EAB2 | `[ebp-44]+1108` | ui_singleplay/ui_popup_sel_ai.bml | 6 | 0 | 0 | – |
| A7EF69 | `[ebp-464]+192` | ui_vslobby/ui_vslobby_chat.bml | 14 | 0 | 0 | – |
| A7F379 | `[ebp-464]+264` | ui_vslobby/ui_emotionlist.bml | 6 | 0 | 0 | – |
| A7F53A | `[ebp-464]+328` | ui_vslobby/emotionkeysetup.bml | 20 | 0 | 0 | – |
| A7F85A | `[ebp-464]+656` | ui_vslobby/ui_targetview.bml | 1 | 0 | 0 | – |
| AD9983 | `[ebp-168]+188` | ui_mission/mission_npcdlg.bml | 0 | 4 | 0 | – |
| AD9BD9 | `[ebp-168]+272` | ui_mission/mission_mylist.bml | 3 | 0 | 0 | – |
| AD9D34 | `[ebp-168]+292` | ui_mission/mission_detailinfo.bml | 2 | 0 | 0 | – |

## 文案 → 控制項的短指令序列

只列符合限定樣式的 58 次寫入、27 種文案鍵。直接 10 次，經 `sprintf` 48 次。非所有文字寫入。
取 `text_data/text.txt` 原鍵第一筆前 48 字；表列為 CRLF 行號，從 1 起。顯示的是模板，不執行替換。最後欄只列與查找點同 v41 候選的同名檔。

| 寫入 VA | 查找 VA | ID | 文案鍵 | 表列 | 格式化 | 文字片段 | 同 v41 定義 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 60EC1F | 60EC18 | text_rare | T_INFO_DATA_602 | 816 | – | Plus卡片 道具 | ui_shop/ui_itemshop_slot.bml |
| 637E8A | 637E83 | text_master | T_INFO_CLUB_001 | 214 | 637E69 | 隊長 : %s | – |
| 637F03 | 637EFC | text_opendate | T_INFO_CLUB_002 | 215 | 637EE2 | 創團日期 : %d.%d.%d | – |
| 637FD0 | 637FC9 | text_clubinfo1 | T_INFO_CLUB_003 | 216 | 637FAF | 勝分 : %d分 | – |
| 638068 | 638061 | text_clubinfo2 | T_INFO_CLUB_004 | 217 | 638047 | 勝率 : %.1f (%d名) | – |
| 6380CB | 6380C4 | text_clubinfo3 | T_INFO_CLUB_005 | 218 | 6380AA | 人數 : %d人 | – |
| 63812F | 638128 | text_clubinfo4 | T_INFO_CLUB_006 | 219 | 63810E | 平均等級 : %d | – |
| 65B9EC | 65B9E5 | text_master | T_INFO_CLUB_001 | 214 | 65B9CB | 隊長 : %s | – |
| 65BA66 | 65BA5F | text_opendate | T_INFO_CLUB_002 | 215 | 65BA45 | 創團日期 : %d.%d.%d | – |
| 65BB4F | 65BB48 | text_clubinfo1 | T_INFO_CLUB_003 | 216 | 65BB2E | 勝分 : %d分 | – |
| 65BBE7 | 65BBE0 | text_clubinfo2 | T_INFO_CLUB_004 | 217 | 65BBC6 | 勝率 : %.1f (%d名) | – |
| 65BC4A | 65BC43 | text_clubinfo3 | T_INFO_CLUB_005 | 218 | 65BC29 | 人數 : %d人 | – |
| 65BCAE | 65BCA7 | text_clubinfo4 | T_INFO_CLUB_006 | 219 | 65BC8D | 平均等級 : %d | – |
| 6BAED8 | 6BAED1 | text_choose1 | T_INFO_DATA_002 | 244 | 6BAEB7 | %d 個 - %d 點數 | ui_pop_itembuy/ui_pop_itembuy_single_confirm.bml |
| 6BAF46 | 6BAF3F | text_choose1 | T_INFO_DATA_085 | 326 | 6BAF25 | 無限制 - %d 點數 | ui_pop_itembuy/ui_pop_itembuy_single_confirm.bml |
| 6BB1E3 | 6BB1DC | text_choose1 | T_INFO_DATA_003 | 245 | 6BB1C2 | %d 個 - %d  遊戲貨幣 | ui_pop_itembuy/ui_pop_itembuy_single_confirm.bml |
| 6BB251 | 6BB24A | text_choose1 | T_INFO_DATA_086 | 327 | 6BB230 | 無限制 - %d 遊戲貨幣 | ui_pop_itembuy/ui_pop_itembuy_single_confirm.bml |
| 6BB4EE | 6BB4E7 | text_choose1 | T_INFO_DATA_509 | 723 | 6BB4CD | %d 個 - %d 獎盃 | ui_pop_itembuy/ui_pop_itembuy_single_confirm.bml |
| 6BB55C | 6BB555 | text_choose1 | T_INFO_DATA_510 | 724 | 6BB53B | %d 獎盃 | ui_pop_itembuy/ui_pop_itembuy_single_confirm.bml |
| 6CEC1D | 6CEC16 | text_lobby_userinfo_item_level | T_INFO_DATA_228 | 466 | 6CEBFC | Lv.%d | – |
| 6F8D3E | 6F8D37 | text_lobby_userinfo_item_level | T_INFO_DATA_228 | 466 | 6F8D1D | Lv.%d | – |
| 738280 | 738279 | text_clubmember | T_INFO_CLUB_010 | 223 | 73825F | %d人 | – |
| 742A27 | 742A20 | text_lobby_userinfo_item_level | T_INFO_DATA_228 | 466 | 742A06 | Lv.%d | – |
| 78A01F | 78A018 | text_title | T_EVENT_POPUP_COMP_029 | 1426 | – |  | ui_popup/ui_popup_okcancelcaution.bml,ui_shop/ui_skillshop_poppreview.bml |
| 7EE55E | 7EE557 | text_mode | T_MSG_REPLAY_07 | 3054 | – | REPLAY MODE | ui_singleplay/ui_room_tutorial_2e.bml |
| 7F2A07 | 7F2A00 | text_clubpoint | T_INFO_DATA_361 | 575 | 7F29E6 | + %d | ui_result/ui_result.bml,ui_result/ui_result_fullcourt.bml,ui_result/ui_resultex.bml,ui_result/ui_resultex_fame.bml |
| 7F2ADF | 7F2AD8 | text_clubpoint_win | T_INFO_DATA_361 | 575 | 7F2ABE | + %d | ui_result/ui_result.bml,ui_result/ui_result_fullcourt.bml,ui_result/ui_resultex.bml,ui_result/ui_resultex_fame.bml |
| 7F3DB9 | 7F3DB2 | text_gameid | T_INFO_DATA_232 | 470 | – | POG選手是 | ui_result/ui_result.bml |
| 7F3E02 | 7F3DFB | text_positionlevel | T_MSG_MATCH_030 | 1761 | – | 限從3:3 比賽中選擇 | ui_result/ui_result.bml |
| 8030C9 | 8030C2 | text_clubpoint | T_INFO_DATA_361 | 575 | 8030A8 | + %d | ui_result/ui_result.bml,ui_result/ui_result_fullcourt.bml,ui_result/ui_resultex.bml,ui_result/ui_resultex_fame.bml |
| 8031A1 | 80319A | text_clubpoint_win | T_INFO_DATA_361 | 575 | 803180 | + %d | ui_result/ui_result.bml,ui_result/ui_result_fullcourt.bml,ui_result/ui_resultex.bml,ui_result/ui_resultex_fame.bml |
| 87D352 | 87D34B | text_summary_total_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87D331 | %d/%d | – |
| 87D3C9 | 87D3C2 | text_summary_total_percent | T_FORMAT_PERCENTAGE | 3534 | 87D3A8 | %d%% | – |
| 87D6B2 | 87D6AB | text_summary_play_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87D691 | %d/%d | – |
| 87D729 | 87D722 | text_summary_play_percent | T_FORMAT_PERCENTAGE | 3534 | 87D708 | %d%% | – |
| 87D7CA | 87D7C3 | text_summary_play_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87D7A9 | %d/%d | – |
| 87D82B | 87D824 | text_summary_play_percent | T_FORMAT_PERCENTAGE | 3534 | 87D80A | %d%% | – |
| 87D942 | 87D93B | text_summary_shop_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87D921 | %d/%d | – |
| 87D9B9 | 87D9B2 | text_summary_shop_percent | T_FORMAT_PERCENTAGE | 3534 | 87D998 | %d%% | – |
| 87DA5A | 87DA53 | text_summary_shop_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87DA39 | %d/%d | – |
| 87DABB | 87DAB4 | text_summary_shop_percent | T_FORMAT_PERCENTAGE | 3534 | 87DA9A | %d%% | – |
| 87DBD2 | 87DBCB | text_summary_ranking_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87DBB1 | %d/%d | – |
| 87DC49 | 87DC42 | text_summary_ranking_percent | T_FORMAT_PERCENTAGE | 3534 | 87DC28 | %d%% | – |
| 87DCEA | 87DCE3 | text_summary_ranking_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87DCC9 | %d/%d | – |
| 87DD4B | 87DD44 | text_summary_ranking_percent | T_FORMAT_PERCENTAGE | 3534 | 87DD2A | %d%% | – |
| 87DE62 | 87DE5B | text_summary_community_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87DE41 | %d/%d | – |
| 87DED9 | 87DED2 | text_summary_community_percent | T_FORMAT_PERCENTAGE | 3534 | 87DEB8 | %d%% | – |
| 87DF7A | 87DF73 | text_summary_community_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87DF59 | %d/%d | – |
| 87DFDB | 87DFD4 | text_summary_community_percent | T_FORMAT_PERCENTAGE | 3534 | 87DFBA | %d%% | – |
| 87E0F2 | 87E0EB | text_summary_event_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87E0D1 | %d/%d | – |
| 87E175 | 87E16E | text_summary_event_percent | T_FORMAT_PERCENTAGE | 3534 | 87E154 | %d%% | – |
| 87E216 | 87E20F | text_summary_event_count | T_FORMAT_ACHIEVEMENT_COUNT | 3532 | 87E1F5 | %d/%d | – |
| 87E277 | 87E270 | text_summary_event_percent | T_FORMAT_PERCENTAGE | 3534 | 87E256 | %d%% | – |
| 95A486 | 95A47F | text_mode | T_INFO_DATA_419 | 633 | – | VERY EASY | ui_singleplay/ui_room_tutorial_2e.bml |
| 95A4D1 | 95A4CA | text_mode | T_INFO_DATA_420 | 634 | – | EASY | ui_singleplay/ui_room_tutorial_2e.bml |
| 95A51C | 95A515 | text_mode | T_INFO_DATA_421 | 635 | – | MEDIUM | ui_singleplay/ui_room_tutorial_2e.bml |
| 95A567 | 95A560 | text_mode | T_INFO_DATA_422 | 636 | – | HARD | ui_singleplay/ui_room_tutorial_2e.bml |
| 95A5AF | 95A5A8 | text_mode | T_INFO_DATA_423 | 637 | – | VERY HARD | ui_singleplay/ui_room_tutorial_2e.bml |

## 全部載入點

C 行為同函式、同入口、同字面實參的候選集合，不靠第幾次出現硬配。問號為動態；v41 欄為工廠 ID，其他虛槽與各跳 VA 見 `ui-links.tsv`。
`8058E6` 與 `78C21D` 是比 C 多出的實體點，依條件另註。`6E824F`、`6E89E9` 的順序與 C 相反，按各自的 `sprintf` 格式與緩衝區另註。異包只列同檔名包鍵，不代換。

| PE call | 所在 VA | C 行 | 方式 | v41 | 原實參 | 結果 | 註 / 異包 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4482ED | 448250 | 138636 | 一般 | 106 | `ui_pop_framecheck/ui_pop_framecheck.bml` | 命中 |  |
| 44964E | 449580 | 139282 | 一般 | 105 | `ui_groupbattle/ui_pop_groupbattleresult.bml` | 命中 |  |
| 44B884 | 44B7B0 | 140290 | 一般 | 107 | `ui_randomcardshop/ui_kurupon_action.bml` | 未見 |  |
| 44F6CE | 44F600 | 141321 | 一般 | 89 | `ui_randomcardshop/ui_pop_select_randomcard.bml` | 命中 |  |
| 450879 | 450760 | 141884 | 一般 | 88 | `ui_randomcardshop/ui_randomcardshop.bml` | 命中 |  |
| 450927 | 450760 | 141892 | 一般 | 88 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 4509D5 | 450760 | 141900 | 一般 | 88 | `ui_lobby/ui_userinfo_item.bml` | 命中 |  |
| 450A90 | 450760 | 141911 | 一般 | 88 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 450B43 | 450760 | 141922 | 一般 | 88 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 451334 | 450760 | 142053 | 一般 | 88 | `ui_shop/ui_premiumslot_itemshop.bml` | 命中 |  |
| 4526DB | 452630 | 142591 | 群組 | 88 | `ui_lobby/ui_userinfo_tag.bml` | 命中 |  |
| 45F5AB | 45F500 | 148622 | 群組 | 90 | `ui_lobby/ui_userinfo_tag.bml` | 命中 |  |
| 45F7ED | 45F6D0 | 148766 | 一般 | 90 | `ui_shop/ui_specialclothesshop.bml` | 未見 |  |
| 45F8A6 | 45F6D0 | 148779 | 一般 | 90 | `ui_lobby/ui_userinfo_item.bml` | 命中 |  |
| 45F954 | 45F6D0 | 148790 | 一般 | 90 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 45FA0F | 45F6D0 | 148804 | 一般 | 90 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 45FAC2 | 45F6D0 | 148818 | 一般 | 90 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 45FB70 | 45F6D0 | 148830 | 一般 | 90 | `ui_tournament/ui_join_tournament_button_in_lobby.bml` | 命中 |  |
| 4605C1 | 45F6D0 | 148973 | 一般 | 90 | `ui_shop/ui_premiumslot_itemshop.bml` | 命中 |  |
| 46E9BB | 46E910 | 155258 | 群組 | 91 | `ui_shop/ui_specialshop_maid.bml` | 未見 |  |
| 471245 | 471100 | 156118 | 一般 | 103 | `ui_popup/ui_popup_swear_chatban.bml` | 命中 |  |
| 474466 | 474330 | 157598 | 一般 | 104 | `ui_popup/ui_popup_swear_userselect.bml` | 命中 |  |
| 475022 | 474F10 | 157984 | 另讀 DOM | 90 | `ui_shop/ui_specialshop_slot.bml` | 未見 |  |
| 479529 | 479420 | 160329 | 另讀 DOM | 88 | `ui_randomcardshop/ui_randomcardshop_slot.bml` | 命中 |  |
| 5E7001 | 5E6F50 | 335939 | 一般 | – | `ui_common_chat/ui_playtime_check.bml` | 命中 |  |
| 5E710F | 5E6F50 | 335962 | 一般 | – | `ui_common_chat/ui_chatshout.bml` | 命中 |  |
| 5E81C5 | 5E7FC0 | 336501,336533 | 一般 | – | `ui_common_chat/ui_playtime_check.bml` | 命中 |  |
| 5E8428 | 5E7FC0 | 336501,336533 | 一般 | – | `ui_common_chat/ui_playtime_check.bml` | 命中 |  |
| 5E87E7 | 5E8740 | 336723 | 一般 | – | `ui_common_chat/ui_chatshout.bml` | 命中 |  |
| 5E8A17 | 5E8930 | 336782 | 一般 | – | `ui_groupbattle/ui_pop_groupbattle_electronicdisplay.bml` | 命中 |  |
| 5F1A42 | 5F1830 | 341476 | 一般 | – | `ui_common_chat/ui_chatshout.bml` | 命中 |  |
| 5F1D2F | 5F1BF0 | 341592 | 一般 | – | `ui_common_chat/ui_chatshout.bml` | 命中 |  |
| 5F2151 | 5F1FE0 | 341799 | 一般 | – | `ui_common_chat/ui_chatshout.bml` | 命中 |  |
| 601C87 | 601480 | 349407 | 一般 | – | `ui_groupbattle/ui_pop_groupbattle_electronicdisplay.bml` | 命中 |  |
| 605C9E | 605BD0 | 351414 | 一般 | 59 | `ui_club/ui_club_matchrecord.bml` | 命中 |  |
| 607312 | 607250 | 352104 | 一般 | 58 | `ui_club/ui_club_userlist.bml` | 命中 |  |
| 60CCE6 | 60CBE0 | 354710 | 另讀 DOM | 15 | `ui_shop/ui_itemshop_slot.bml` | 命中 |  |
| 61117E | 6110B0 | 356368 | 一般 | 83 | `ui_pop_alluser_message/ui_pop_alluser_message.bml` | 未見 |  |
| 611C68 | 611B70 | 356739 | 一般 | 14 | `ui_background/ui_background1.bml` | 命中 |  |
| 611D00 | 611B70 | 356750 | 一般 | 14 | `ui_background/ui_background2.bml` | 命中 |  |
| 611D98 | 611B70 | 356761 | 一般 | 14 | `ui_background/ui_background3.bml` | 命中 |  |
| 611E30 | 611B70 | 356772 | 一般 | 14 | `ui_background/ui_background4.bml` | 未見 |  |
| 611EC8 | 611B70 | 356783 | 一般 | 14 | `ui_background/ui_background5.bml` | 命中 |  |
| 611F66 | 611B70 | 356795 | 一般 | 14 | `ui_background/ui_background7.bml` | 命中 |  |
| 61277A | 6125F0 | 357208 | 一般 | 1 | `ui_channel/ui_channel.bml` | 命中 |  |
| 612ED6 | 6125F0 | 357345 | 一般 | 1 | `ui_pcbang/ui_pcbang_channel.bml` | 命中 |  |
| 613FBF | 6125F0 | 357690 | 一般 | 1 | `ui_channel/ui_premiumslot_channel.bml` | 命中 |  |
| 6308CE | 630800 | 370948 | 一般 | 81 | `ui_popup/ui_channelentrancepw.bml` | 未見 |  |
| 631158 | 631060 | 371248 | 一般 | 51 | `ui_pop_channel_list/ui_pop_channel_list.bml` | 命中 |  |
| 6339DB | 633900 | 372393 | 一般 | 43 | `ui_club/ui_clublist.bml` | 命中 |  |
| 633A66 | 633900 | 372404 | 一般 | 43 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 633AF5 | 633900 | 372414 | 一般 | 43 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 6415BB | 641510 | 378348 | 群組 | 57 | `ui_club/ui_clublobby_roomlist.bml` | 命中 |  |
| 64196D | 641790 | 378499 | 一般 | 57 | `ui_club/ui_clublobby_main.bml` | 命中 |  |
| 641A26 | 641790 | 378512 | 一般 | 57 | `ui_common_chat/ui_common_chat.bml` | 命中 |  |
| 641AD4 | 641790 | 378523 | 一般 | 57 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 641B8F | 641790 | 378537 | 一般 | 57 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 641C42 | 641790 | 378551 | 一般 | 57 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 65A33E | 65A270 | 389097 | 一般 | 47 | `ui_club/ui_club_manager.bml` | 命中 |  |
| 65A3C9 | 65A270 | 389108 | 一般 | 47 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 65A449 | 65A270 | 389118 | 一般 | 47 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 65F30D | 65F220 | 391495 | 一般 | 8 | `ui_createchar/ui_createchar_top.bml` | 命中 |  |
| 65F38B | 65F220 | 391503 | 一般 | 8 | `ui_createchar/ui_createchar_1.bml` | 命中 |  |
| 65F422 | 65F220 | 391514 | 一般 | 8 | `ui_totalicon/mission_icon5.bml` | 命中 |  |
| 65F4B7 | 65F220 | 391524 | 一般 | 8 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 6606E7 | 6605A0 | 392085 | 一般 | 9 | `ui_createchar/ui_createchar_top.bml` | 命中 |  |
| 660795 | 6605A0 | 392093 | 一般 | 9 | `ui_createchar/ui_createchar_2.bml` | 命中 |  |
| 660850 | 6605A0 | 392104 | 一般 | 9 | `ui_totalicon/mission_icon5.bml` | 命中 |  |
| 660903 | 6605A0 | 392114 | 一般 | 9 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 667370 | 667100 | 394560 | 一般 | 10 | `?/ui_createchar_disable.bml` | 動態 |  |
| 6674AE | 667100 | 394579 | 一般 | 10 | `?/group0.bml` | 動態 |  |
| 66755D | 667100 | 394590 | 一般 | 10 | `ui_totalicon/mission_icon5.bml` | 命中 |  |
| 667604 | 667100 | 394600 | 一般 | 10 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 66E66F | 66E5A0 | 397493 | 群組 | – | `?/?` | 動態 |  |
| 670D1C | 670AE0 | 398750 | 一般 | 11 | `?/group1.bml` | 動態 |  |
| 670DCB | 670AE0 | 398761 | 一般 | 11 | `ui_totalicon/mission_icon5.bml` | 命中 |  |
| 670E72 | 670AE0 | 398771 | 一般 | 11 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 678828 | 6786D0 | 402231 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_club_search.bml` | 未見 |  |
| 6788DB | 6786D0 | 402116,402130 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_clubgrade.bml` | 命中 |  |
| 6789C1 | 6786D0 | 402116,402130 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_clubgrade.bml` | 命中 |  |
| 678ADE | 6786D0 | 401901 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_position_ex.bml` | 命中 |  |
| 678B91 | 6786D0 | 401912 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_position.bml` | 命中 |  |
| 678FB5 | 6786D0 | 402372 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_tournament_game_mode.bml` | 命中 |  |
| 67911B | 6786D0 | 402394 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_tournament_scale.bml` | 命中 |  |
| 67951A | 6786D0 | 402455 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_tournament_scale_priority.bml` | 命中 |  |
| 679680 | 6786D0 | 402262 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_quickjoin_position.bml` | 命中 |  |
| 679A67 | 6786D0 | 401968 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_teamlevel.bml` | 命中 |  |
| 679B83 | 6786D0 | 401985 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_roomlevel.bml` | 命中 |  |
| 679C9F | 6786D0 | 402002 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_season_category.bml` | 命中 |  |
| 679DBB | 6786D0 | 402019 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_total_category.bml` | 命中 |  |
| 679ED7 | 6786D0 | 402321 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_season_tournament_category.bml` | 命中 |  |
| 679FF3 | 6786D0 | 402338 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_total_tournament_category.bml` | 命中 |  |
| 67A10F | 6786D0 | 402146 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_st_season_category.bml` | 未見 |  |
| 67A22B | 6786D0 | 402163 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_st_total_category.bml` | 未見 |  |
| 67A347 | 6786D0 | 402036 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_keyoption.bml` | 命中 |  |
| 67A4BB | 6786D0 | 402059 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_limit_user.bml` | 命中 |  |
| 67A5D7 | 6786D0 | 402495 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_practice_method.bml` | 命中 |  |
| 67A6F3 | 6786D0 | 402512 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_practice_method_detail.bml` | 命中 |  |
| 67A80F | 6786D0 | 402529 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_practice_method_quickjoin.bml` | 命中 |  |
| 67A942 | 6786D0 | 402549 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_practice_method_detail_quickjoin.bml` | 命中 |  |
| 67AA75 | 6786D0 | 402076 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_room_mode.bml` | 命中 |  |
| 67AB91 | 6786D0 | 402093 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_room_title.bml` | 命中 |  |
| 67AD01 | 6786D0 | 402186 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_game_mode_TWN_ShowTime.bml` | 命中 |  |
| 67ADB4 | 6786D0 | 402197 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_game_mode_TWN_classic.bml` | 命中 |  |
| 67AE67 | 6786D0 | 402210 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_game_mode.bml` | 命中 |  |
| 67AFB6 | 6786D0 | 402569 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_roomjoin_avoidteam_category.bml` | 命中 |  |
| 67B0D2 | 6786D0 | 402242 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_avoidteam_category.bml` | 命中 |  |
| 67B20E | 6786D0 | 402355 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_tournament_playmode.bml` | 命中 |  |
| 67B32A | 6786D0 | 402478 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_groupbattle_invite.bml` | 命中 |  |
| 67B446 | 6786D0 | 402586 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_season_showtime_category.bml` | 命中 |  |
| 67B562 | 6786D0 | 402603 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_total_showtime_category.bml` | 命中 |  |
| 67B67E | 6786D0 | 402619 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_season_5vs5_category.bml` | 命中 |  |
| 6830BA | 683020 | 405338 | 群組 | 50 | `ui_pop_dropdown/ui_pop_dropdown_room_position.bml` | 命中 |  |
| 68344D | 6833B0 | 405448 | 群組 | 50 | `ui_pop_dropdown/ui_pop_dropdown_room_position_ex.bml` | 命中 |  |
| 68389A | 683800 | 405570 | 群組 | 50 | `ui_pop_dropdown/ui_pop_dropdown_room_position.bml` | 命中 |  |
| 683CDD | 683C40 | 405696 | 群組 | 50 | `ui_pop_dropdown/ui_pop_dropdown_room_position_ex.bml` | 命中 |  |
| 6841DD | 684140 | 405930 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_vsroom_position.bml` | 命中 |  |
| 6858CA | 685830 | 406218 | 一般 | 50 | `ui_pop_dropdown/ui_pop_dropdown_rankinginfo_combo.bml` | 命中 |  |
| 688912 | 688850 | 407681 | 一般 | – | `macro8/m3910421.bml` | 命中 |  |
| 688990 | 688850 | 407689 | 一般 | – | `ui_boost/ui_boost.bml` | 命中 |  |
| 688A0E | 688850 | 407696 | 一般 | – | `macro8/LooseIcons.bml` | 未見 |  |
| 688B1C | 688A30 | 407790 | 一般 | – | `ui_game/ui_gaugesystem.bml` | 命中 |  |
| 688E75 | 688A30 | 407829 | 群組 | – | `ui_game/ui_gaugescore_home.bml` | 命中 |  |
| 688F20 | 688A30 | 407836 | 群組 | – | `ui_game/ui_gaugescore_away.bml` | 命中 |  |
| 68963A | 6894B0 | 408261 | 一般 | 5 | `ui_game/ui_game_fullcourt.bml` | 命中 |  |
| 6896ED | 6894B0 | 408273 | 一般 | 5 | `ui_game/ui_game.bml` | 命中 |  |
| 6897A5 | 6894B0 | 408284 | 一般 | 5 | `ui_game/ui_3secviolation.bml` | 命中 |  |
| 689898 | 6894B0 | 408298,408318,409106,409126,409165,409185 | 一般 | 5 | `ui_game/ui_ingame_event.bml` | 命中 |  |
| 6899DC | 6894B0 | 408298,408318,409106,409126,409165,409185 | 一般 | 5 | `ui_game/ui_ingame_event.bml` | 命中 |  |
| 68AE02 | 6894B0 | 408620,408658 | 一般 | 5 | `ui_game/ui_event_recordstep.bml` | 命中 |  |
| 68AF3B | 6894B0 | 408641 | 一般 | 5 | `ui_game/ui_event_playcount.bml` | 命中 |  |
| 68B04B | 6894B0 | 408620,408658 | 一般 | 5 | `ui_game/ui_event_recordstep.bml` | 命中 |  |
| 68BEEB | 6894B0 | 408896 | 一般 | 5 | `ui_game/ui_relaxmark.bml` | 命中 |  |
| 68C0B0 | 6894B0 | 408924 | 一般 | 5 | `ui_observer/ui_observer_in_match.bml` | 命中 |  |
| 68C15E | 6894B0 | 408932,409016 | 群組 | 5 | `ui_replay/ui_replay_user.bml` | 命中 |  |
| 68C688 | 6894B0 | 409008 | 一般 | 5 | `ui_replay/ui_replay_in_match.bml` | 命中 |  |
| 68C736 | 6894B0 | 408932,409016 | 群組 | 5 | `ui_replay/ui_replay_user.bml` | 命中 |  |
| 68CD32 | 6894B0 | 408298,408318,409106,409126,409165,409185 | 一般 | 5 | `ui_game/ui_ingame_event.bml` | 命中 |  |
| 68CE76 | 6894B0 | 408298,408318,409106,409126,409165,409185 | 一般 | 5 | `ui_game/ui_ingame_event.bml` | 命中 |  |
| 68D0BA | 6894B0 | 408298,408318,409106,409126,409165,409185 | 一般 | 5 | `ui_game/ui_ingame_event.bml` | 命中 |  |
| 68D1FE | 6894B0 | 408298,408318,409106,409126,409165,409185 | 一般 | 5 | `ui_game/ui_ingame_event.bml` | 命中 |  |
| 68D332 | 6894B0 | 409207 | 一般 | 5 | `ui_game/ui_tot_punishment.bml` | 未見 |  |
| 68D416 | 6894B0 | 409219 | 一般 | 5 | `ui_game/ui_giveup.bml` | 命中 |  |
| 68D5A6 | 6894B0 | 409237 | 一般 | 5 | `ui_game/ui_achievement.bml` | 命中 |  |
| 68DA63 | 6894B0 | 409332 | 一般 | 5 | `ui_game/ui_groupbattle_winpoint.bml` | 命中 |  |
| 68DBB8 | 6894B0 | 409359 | 一般 | 5 | `ui_game/ui_achievereward.bml` | 命中 |  |
| 68E4D0 | 68E3F0 | 409665 | 一般 | 5,52,60 | `ui_game/ui_ceremony_subtitle.bml` | 未見 |  |
| 6A4134 | 6A4090 | 419971 | 一般 | – | `ui_game/ui_batteryevent.bml` | 命中 |  |
| 6A70CA | 6A7030 | 421357 | 一般 | 5,52 | `ui_game/ui_newbieui_timing.bml` | 命中 |  |
| 6A718A | 6A70F0 | 421375 | 一般 | 5,52 | `ui_game/ui_newbieui_shoot.bml` | 命中 |  |
| 6A724A | 6A71B0 | 421393 | 一般 | 5 | `ui_game/ui_newbieui_matchup.bml` | 命中 |  |
| 6B0EE0 | 6B0DD0 | 426044 | 一般 | – | `interface/ui_info.bml` | 未見 |  |
| 6B14C2 | 6B0DD0 | 426003 | 一般 | – | `interface/ui_info2.bml` | 未見 |  |
| 6B1CD7 | 6B1BC0 | 426285 | 一般 | 23 | `ui_pop_invite/ui_popup_invite.bml` | 命中 |  |
| 6B6C6F | 6B6AC0 | 428865 | 一般 | 17 | `ui_pop_itembuy/ui_pop_itembuy_single.bml` | 命中 |  |
| 6B6D22 | 6B6AC0 | 428881 | 一般 | 17 | `ui_pop_itembuy/ui_pop_itembuy_single_confirm.bml` | 命中 |  |
| 6B6DE2 | 6B6AC0 | 428911 | 一般 | 17 | `interface3/ui_popup_buygacha.bml` | 未見 |  |
| 6B6E95 | 6B6AC0 | 428895 | 一般 | 17 | `ui_shop/ui_iteminfo.bml` | 命中 |  |
| 6B6F48 | 6B6AC0 | 428926 | 一般 | 17 | `ui_shop/ui_pop_ppcroomitem_set.bml` | 命中 |  |
| 6B6FFB | 6B6AC0 | 428940 | 一般 | 17 | `ui_shop/ui_pop_itembuy_single_set.bml` | 異包同名 | ui_pop_itembuy |
| 6B70AE | 6B6AC0 | 428954 | 一般 | 17 | `ui_shop/ui_pop_itembuy_single_confirm_set.bml` | 異包同名 | ui_pop_itembuy |
| 6B7161 | 6B6AC0 | 428968 | 一般 | 17 | `ui_pop_itembuy/ui_pop_buy_randomcard.bml` | 命中 |  |
| 6B7214 | 6B6AC0 | 428982 | 一般 | 17 | `ui_pop_itembuy/ui_pop_select_itemoption.bml` | 命中 |  |
| 6B72F1 | 6B6AC0 | 428997 | 一般 | 17 | `ui_pop_itembuy/ui_pop_retract.bml` | 命中 |  |
| 6C7D6B | 6C7CC0 | 435481 | 群組 | 15 | `ui_lobby/ui_userinfo_tag.bml` | 命中 |  |
| 6C7FB5 | 6C7E90 | 435668 | 一般 | 15 | `ui_shop/ui_itemshop.bml` | 命中 |  |
| 6C806E | 6C7E90 | 435681 | 一般 | 15 | `ui_lobby/ui_userinfo_item.bml` | 命中 |  |
| 6C811C | 6C7E90 | 435692 | 一般 | 15 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 6C81D7 | 6C7E90 | 435706 | 一般 | 15 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 6C828A | 6C7E90 | 435720 | 一般 | 15 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 6C8338 | 6C7E90 | 435732 | 一般 | 15 | `ui_tournament/ui_join_tournament_button_in_lobby.bml` | 命中 |  |
| 6C9575 | 6C7E90 | 436002 | 一般 | 15 | `ui_shop/ui_premiumslot_itemshop.bml` | 命中 |  |
| 6E785E | 6E76A0 | 449426 | 一般 | 4 | `ui_loading/ui_loading_club_4.bml` | 未見 |  |
| 6E7963 | 6E76A0 | 449477 | 一般 | 4 | `ui_loading/ui_loading_club_1.bml` | 命中 |  |
| 6E7A16 | 6E76A0 | 449447 | 一般 | 4 | `ui_loading/ui_loading_club_2.bml` | 命中 |  |
| 6E7AC9 | 6E76A0 | 449461 | 一般 | 4 | `ui_loading/ui_loading_club_3.bml` | 命中 |  |
| 6E7C2D | 6E76A0 | 449520 | 一般 | 4 | `ui_loading/ui_loading_4.bml` | 未見 |  |
| 6E7CE0 | 6E76A0 | 449503,449781 | 一般 | 4 | `ui_loading/ui_loading_3.bml` | 命中 |  |
| 6E7D93 | 6E76A0 | 449534,449590,449604,449661 | 一般 | 4 | `ui_loading/ui_loading_5.bml` | 命中 |  |
| 6E7E7E | 6E76A0 | 449554 | 一般 | 4 | `ui_loading/ui_loading_vslobby.bml` | 命中 |  |
| 6E8098 | 6E76A0 | 449534,449590,449604,449661 | 一般 | 4 | `ui_loading/ui_loading_5.bml` | 命中 |  |
| 6E814B | 6E76A0 | 449534,449590,449604,449661 | 一般 | 4 | `ui_loading/ui_loading_5.bml` | 命中 |  |
| 6E824F | 6E76A0 | 449752,449799 | 一般 | 4 | `ui_loading/?` | 動態 | ui_EVENT_loading_%d.bml → L449799 |
| 6E83BC | 6E76A0 | 449633 | 一般 | 4 | `ui_loading/ui_loading_1.bml` | 命中 |  |
| 6E846F | 6E76A0 | 449647 | 一般 | 4 | `ui_loading/ui_loading_2.bml` | 命中 |  |
| 6E8522 | 6E76A0 | 449534,449590,449604,449661 | 一般 | 4 | `ui_loading/ui_loading_5.bml` | 命中 |  |
| 6E85D5 | 6E76A0 | 449675 | 一般 | 4 | `ui_loading/ui_loading_7.bml` | 命中 |  |
| 6E8688 | 6E76A0 | 449689 | 一般 | 4 | `ui_loading/ui_loading_8.bml` | 命中 |  |
| 6E873B | 6E76A0 | 449703 | 一般 | 4 | `ui_loading/ui_loading_9.bml` | 命中 |  |
| 6E87EE | 6E76A0 | 449717 | 一般 | 4 | `ui_loading/ui_loading_10.bml` | 命中 |  |
| 6E88A1 | 6E76A0 | 449731 | 一般 | 4 | `ui_loading/ui_loading_11.bml` | 命中 |  |
| 6E89E9 | 6E76A0 | 449752,449799 | 一般 | 4 | `ui_loading/?` | 動態 | ui_loading_%d.bml → L449752 |
| 6E8A9C | 6E76A0 | 449766 | 一般 | 4 | `ui_loading/ui_loading_12.bml` | 命中 |  |
| 6E8B4F | 6E76A0 | 449503,449781 | 一般 | 4 | `ui_loading/ui_loading_3.bml` | 命中 |  |
| 6E9533 | 6E76A0 | 450055 | 一般 | 4 | `ui_loading/ui_premiumslot_loading.bml` | 命中 |  |
| 6ED6AB | 6ED600 | 451597 | 群組 | 2 | `ui_lobby/ui_userinfo_tag.bml` | 命中 |  |
| 6ED8B0 | 6ED7D0 | 451643 | 群組 | 2 | `ui_lobby/ui_lobby_roomlist_TWN_showtime.bml` | 命中 |  |
| 6ED93C | 6ED7D0 | 451653 | 群組 | 2 | `ui_lobby/ui_lobby_roomlist_TWN_classic.bml` | 命中 |  |
| 6EDD75 | 6EDC70 | 451726 | 一般 | 2 | `ui_groupbattle/ui_groupbattle_Info_tag.bml` | 命中 |  |
| 6EDF11 | 6EDE30 | 451793 | 一般 | 2 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 6EDFA9 | 6EDE30 | 451804 | 一般 | 2 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 6EE03C | 6EDE30 | 451813 | 一般 | 2 | `ui_lobby/ui_lobby_main.bml` | 命中 |  |
| 6EE0EB | 6EDE30 | 451824 | 一般 | 2 | `ui_lobby/ui_userinfo_item.bml` | 命中 |  |
| 6EE18A | 6EDE30 | 451832 | 一般 | 2 | `ui_common_chat/ui_common_chat.bml` | 命中 |  |
| 6EE229 | 6EDE30 | 451840 | 一般 | 2 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 6EE2C8 | 6EDE30 | 451848 | 一般 | 2 | `ui_lobby/ui_groupbattle_info.bml` | 命中 |  |
| 6EE367 | 6EDE30 | 451856 | 一般 | 2 | `ui_tournament/ui_join_tournament_button_in_lobby.bml` | 命中 |  |
| 6EE406 | 6EDE30 | 451863 | 一般 | 2 | `ui_lobby/ui_userinfo_groupbattleinfo.bml` | 命中 |  |
| 6F049A | 6EE640 | 452575 | 一般 | 2 | `ui_lobby/ui_premiumslot_lobby.bml` | 命中 |  |
| 6F0736 | 6EE640 | 452619 | 一般 | 2 | `ui_pcbang/ui_PcBangEvent.bml` | 命中 |  |
| 7219C7 | 721920 | 474127 | 一般 | – | `ui_lobby/ui_batteryevent.bml` | 命中 |  |
| 728A72 | 727FB0 | 477489 | 一般 | – | `ui_login/ui_pop_login.bml` | 命中 |  |
| 72BD15 | 72BBB0 | 478860 | 一般 | – | `ui_login/ui_pop_login.bml` | 命中 |  |
| 72DD5D | 72D360 | 479706 | 一般 | – | `?/?` | 動態 |  |
| 72E597 | 72E480 | 479968 | 一般 | 44 | `ui_club/ui_myclub.bml` | 命中 |  |
| 72E645 | 72E480 | 479979 | 一般 | 44 | `ui_icon_button/ui_club_manage_button.bml` | 命中 |  |
| 72E700 | 72E480 | 479993 | 一般 | 44 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 72E7B3 | 72E480 | 480007 | 一般 | 44 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 73D4AB | 73D400 | 486402 | 群組 | 16 | `ui_lobby/ui_userinfo_tag.bml` | 命中 |  |
| 73DBC9 | 73DAB0 | 486679 | 一般 | 16 | `ui_shop/ui_myitemshop.bml` | 命中 |  |
| 73DC82 | 73DAB0 | 486692 | 一般 | 16 | `ui_lobby/ui_userinfo_item.bml` | 命中 |  |
| 73DD30 | 73DAB0 | 486703 | 一般 | 16 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 73DDEB | 73DAB0 | 486717 | 一般 | 16 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 73DE9E | 73DAB0 | 486731 | 一般 | 16 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 73DF4C | 73DAB0 | 486743 | 一般 | 16 | `ui_tournament/ui_join_tournament_button_in_lobby.bml` | 命中 |  |
| 73F379 | 73DAB0 | 487023 | 一般 | 16 | `ui_shop/ui_premiumslot_myitem.bml` | 命中 |  |
| 756441 | 756340 | 498132 | 一般 | 27 | `ui_shop/ui_myskillshop.bml` | 命中 |  |
| 7564EF | 756340 | 498143 | 一般 | 27 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 7565AA | 756340 | 498157 | 一般 | 27 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 75665D | 756340 | 498171 | 一般 | 27 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 75670B | 756340 | 498183 | 一般 | 27 | `ui_tournament/ui_join_tournament_button_in_lobby.bml` | 命中 |  |
| 759F9F | 756340 | 499269 | 一般 | 27 | `ui_lobby/ui_premiumslot_lobby.bml` | 命中 |  |
| 76C88E | 76C7C0 | 506963 | 一般 | 74 | `ui_specialteam/ui_myspecialteam.bml` | 未見 |  |
| 76C949 | 76C7C0 | 506979 | 一般 | 74 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 76C9C9 | 76C7C0 | 506989 | 一般 | 74 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 774975 | 7747D0 | 510983 | 群組 | 6 | `ui_game/ui_playernote_snsd.bml` | 未見 |  |
| 7749FC | 7747D0 | 510991 | 群組 | 6 | `ui_game/ui_playernote_snsdface.bml` | 未見 |  |
| 774A83 | 7747D0 | 510998 | 群組 | 6 | `ui_game/ui_playernote.bml` | 命中 |  |
| 7766E1 | 7765C0 | 511842 | 一般 | 21 | `ui_pop_option/ui_option.bml` | 命中 |  |
| 776774 | 7765C0 | 511850 | 一般 | 21 | `ui_pop_option/ui_normaloption.bml` | 命中 |  |
| 776807 | 7765C0 | 511858 | 一般 | 21 | `ui_pop_option/ui_keyoption.bml` | 命中 |  |
| 77689A | 7765C0 | 511866 | 一般 | 21 | `ui_pop_option/ui_macrooption.bml` | 命中 |  |
| 77692D | 7765C0 | 511874 | 一般 | 21 | `ui_pop_option/ui_graphicoption.bml` | 命中 |  |
| 7769C9 | 7765C0 | 511881 | 一般 | 21 | `macro8/m3910421s.bml` | 命中 |  |
| 78028E | 7801C0 | 515613 | 一般 | 61 | `ui_lobby/ui_userinfo_ability.bml` | 命中 |  |
| 781796 | 781620 | 516043 | 一般 | 26 | `ui_pop_competition/ui_competition.bml` | 命中 |  |
| 78182E | 781620 | 516057 | 一般 | 26 | `ui_pop_competition/ui_competitionok.bml` | 命中 |  |
| 7884BC | 7883A0 | 519046 | 一般 | 19 | `ui_shop/ui_skillshop_poppreview.bml` | 命中 |  |
| 788694 | 7883A0 | 519078 | 一般 | 19 | `ui_popup/ui_popup_singleplay.bml` | 命中 |  |
| 78875A | 7883A0 | 519092,519142 | 一般 | 19 | `ui_popup/ui_itemsell.bml` | 命中 |  |
| 788A35 | 7883A0 | 519092,519142 | 一般 | 19 | `ui_popup/ui_itemsell.bml` | 命中 |  |
| 788D10 | 7883A0 | 519192 | 一般 | 19 | `ui_popup/ui_popup_giftyshow.bml` | 未見 |  |
| 78903A | 7883A0 | 519251,519270 | 一般 | 19 | `ui_pop_roomjoin/ui_pop_team_quick_join_fail.bml` | 命中 |  |
| 789147 | 7883A0 | 519251,519270 | 一般 | 19 | `ui_pop_roomjoin/ui_pop_team_quick_join_fail.bml` | 命中 |  |
| 789254 | 7883A0 | 519289 | 一般 | 19 | `ui_pop_maxlevel/ui_pop_getitem.bml` | 命中 |  |
| 7897C7 | 7883A0 | 519405 | 一般 | 19 | `ui_pop_roomjoin/ui_pop_freecourt_quick_join_fail.bml` | 命中 |  |
| 7898D4 | 7883A0 | 519424 | 一般 | 19 | `ui_createchar/ui_popup_changeavatar.bml` | 命中 |  |
| 7899F2 | 7883A0 | 519447,519598,519798,519920,520049 | 一般 | 19 | `ui_popup/ui_popup_ok3.bml` | 命中 |  |
| 789BDA | 7883A0 | 519477 | 一般 | 19 | `ui_popup/ui_popup_recordevent.bml` | 命中 |  |
| 789EB3 | 7883A0 | 519518,519580,519734,519978,520080,520092,520112 | 一般 | 19 | `ui_popup/ui_popup_okcancel3.bml` | 命中 |  |
| 789FCF | 7883A0 | 519536 | 一般 | 19 | `ui_popup/ui_popup_okcancelCaution.bml` | 命中 |  |
| 78A245 | 7883A0 | 519518,519580,519734,519978,520080,520092,520112 | 一般 | 19 | `ui_popup/ui_popup_okcancel3.bml` | 命中 |  |
| 78A361 | 7883A0 | 519447,519598,519798,519920,520049 | 一般 | 19 | `ui_popup/ui_popup_ok3.bml` | 命中 |  |
| 78A427 | 7883A0 | 519612 | 一般 | 19 | `ui_groupbattle/ui_popup_groupbattle_reward_pointandcash.bml` | 命中 |  |
| 78A66C | 7883A0 | 519651 | 一般 | 19 | `ui_groupbattle/ui_popup_groupbattle_reward_Item.bml` | 命中 |  |
| 78AB29 | 7883A0 | 519518,519580,519734,519978,520080,520092,520112 | 一般 | 19 | `ui_popup/ui_popup_okcancel3.bml` | 命中 |  |
| 78ABEF | 7883A0 | 519748,519763 | 一般 | 19 | `ui_popup/ui_popup_inviteme3.bml` | 命中 |  |
| 78ACC3 | 7883A0 | 519748,519763 | 一般 | 19 | `ui_popup/ui_popup_inviteme3.bml` | 命中 |  |
| 78ADA9 | 7883A0 | 519779 | 一般 | 19 | `ui_popup/ui_popup_tournament.bml` | 命中 |  |
| 78AED3 | 7883A0 | 519447,519598,519798,519920,520049 | 一般 | 19 | `ui_popup/ui_popup_ok3.bml` | 命中 |  |
| 78B18C | 7883A0 | 519842 | 一般 | 19 | `ui_popup/ui_popup_itemokcancel.bml` | 命中 |  |
| 78B509 | 7883A0 | 519447,519598,519798,519920,520049 | 一般 | 19 | `ui_popup/ui_popup_ok3.bml` | 命中 |  |
| 78B651 | 7883A0 | 519942 | 一般 | 19 | `ui_popup/ui_popup_addfriend3.bml` | 命中 |  |
| 78B889 | 7883A0 | 519518,519580,519734,519978,520080,520092,520112 | 一般 | 19 | `ui_popup/ui_popup_okcancel3.bml` | 命中 |  |
| 78B9A5 | 7883A0 | 519996 | 一般 | 19 | `ui_popup/ui_getuniform.bml` | 命中 |  |
| 78BCAB | 7883A0 | 519447,519598,519798,519920,520049 | 一般 | 19 | `ui_popup/ui_popup_ok3.bml` | 命中 |  |
| 78BE2E | 7883A0 | 520072 | 一般 | 19 | `ui_singleplay/ui_retryreturn_minigame.bml` | 命中 |  |
| 78BE9E | 7883A0 | 519518,519580,519734,519978,520080,520092,520112 | 一般 | 19 | `ui_popup/ui_popup_okcancel3.bml` | 命中 |  |
| 78BF64 | 7883A0 | 519518,519580,519734,519978,520080,520092,520112 | 一般 | 19 | `ui_popup/ui_popup_okcancel3.bml` | 命中 |  |
| 78C026 | 7883A0 | 520104 | 一般 | 19 | `ui_popup/ui_popup_pcbang.bml` | 未見 |  |
| 78C096 | 7883A0 | 519518,519580,519734,519978,520080,520092,520112 | 一般 | 19 | `ui_popup/ui_popup_okcancel3.bml` | 命中 |  |
| 78C21D | 7883A0 | – | 一般 | 19 | `ui_popup/ui_popup_okcancel3.bml` | 命中 | 重測同值 |
| 78C3A0 | 7883A0 | 520139 | 一般 | 19 | `ui_popup/ui_popup_swearreport.bml` | 命中 |  |
| 78C40C | 7883A0 | 520147 | 一般 | 19 | `ui_popup/ui_popup_swear_reportuser.bml` | 命中 |  |
| 78DF93 | 78DE50 | 520965 | 一般 | 37 | `ui_channel/ui_popup_advertise.bml` | 命中 |  |
| 78E18B | 78DE50 | 521006 | 一般 | 37 | `ui_vslobby/ui_popup_notice.bml` | 命中 |  |
| 78E405 | 78DE50 | 521055 | 一般 | 37 | `interface/ui_popup_clubmark.bml` | 未見 |  |
| 78E5A4 | 78DE50 | 521087 | 一般 | 37 | `ui_channel/ui_popup_event.bml` | 未見 |  |
| 78F556 | 78F430 | 521827 | 一般 | 45 | `interface/ui_clubmake.bml` | 未見 |  |
| 78F72D | 78F430 | 521629 | 一般 | 45 | `interface/ui_popup_clubpr.bml` | 未見 |  |
| 78F815 | 78F430 | 521645 | 一般 | 45 | `interface/ui_popup_clubnotice.bml` | 未見 |  |
| 78F8FD | 78F430 | 521661 | 一般 | 45 | `interface/ui_popup_clubboard.bml` | 未見 |  |
| 78F9E5 | 78F430 | 521678 | 一般 | 45 | `interface/ui_clubmember.bml` | 未見 |  |
| 78FBD1 | 78F430 | 521719,521748 | 一般 | 45 | `ui_club/ui_popup_clubcreate.bml` | 未見 |  |
| 78FDCE | 78F430 | 521719,521748 | 一般 | 45 | `ui_club/ui_popup_clubcreate.bml` | 未見 |  |
| 78FFEE | 78F430 | 521791 | 一般 | 45 | `ui_club/ui_popup_clubcreatebuy.bml` | 未見 |  |
| 79288E | 7927C0 | 523007 | 一般 | 71 | `ui_pop_joinmanager/ui_popup_clubjoinconfirm.bml` | 命中 |  |
| 793B0E | 793A40 | 523607 | 一般 | 96 | `ui_pop_compensation/ui_pop_compensation.bml` | 命中 |  |
| 795563 | 795440 | 527028 | 一般 | 30 | `ui_createchar/ui_popup_gotochar.bml` | 命中 |  |
| 795611 | 795440 | 527039 | 一般 | 30 | `ui_pop_itembuy/ui_pop_retract.bml` | 命中 |  |
| 795709 | 795440 | 525009 | 一般 | 30 | `ui_createchar/ui_popup_gotochange.bml` | 命中 |  |
| 7957CF | 795440 | 525023 | 一般 | 30 | `ui_createchar/ui_popup_change_conform.bml` | 命中 |  |
| 795895 | 795440 | 525038,525301,525624,525739,525894,526109,526280,526470,526830 | 一般 | 30 | `ui_createchar/ui_popup_charadd.bml` | 命中 |  |
| 795943 | 795440 | 525049 | 一般 | 30 | `ui_createchar_normal/ui_popup_normal.bml` | 命中 |  |
| 796593 | 795440 | 525038,525301,525624,525739,525894,526109,526280,526470,526830 | 一般 | 30 | `ui_createchar/ui_popup_charadd.bml` | 命中 |  |
| 796641 | 795440 | 525312 | 一般 | 30 | `ui_createchar_normal/ui_popup_special.bml` | 命中 |  |
| 797771 | 795440 | 525038,525301,525624,525739,525894,526109,526280,526470,526830 | 一般 | 30 | `ui_createchar/ui_popup_charadd.bml` | 命中 |  |
| 7977C9 | 795440 | 525630 | 一般 | 30 | `ui_createchar_add/ui_popup_charadd_wondergirls.bml` | 命中 |  |
| 797D70 | 795440 | 525038,525301,525624,525739,525894,526109,526280,526470,526830 | 一般 | 30 | `ui_createchar/ui_popup_charadd.bml` | 命中 |  |
| 797DC8 | 795440 | 525745 | 一般 | 30 | `ui_createchar_kbl/ui_popup_charadd_kbl.bml` | 未見 |  |
| 798634 | 795440 | 525038,525301,525624,525739,525894,526109,526280,526470,526830 | 一般 | 30 | `ui_createchar/ui_popup_charadd.bml` | 命中 |  |
| 79868C | 795440 | 525900 | 一般 | 30 | `ui_createchar_mudo/ui_popup_charadd_mudo.bml` | 未見 |  |
| 7990E9 | 795440 | 525038,525301,525624,525739,525894,526109,526280,526470,526830 | 一般 | 30 | `ui_createchar/ui_popup_charadd.bml` | 命中 |  |
| 799141 | 795440 | 526115 | 一般 | 30 | `ui_createchar_tara/ui_popup_charadd_tara.bml` | 未見 |  |
| 799968 | 795440 | 525038,525301,525624,525739,525894,526109,526280,526470,526830 | 一般 | 30 | `ui_createchar/ui_popup_charadd.bml` | 命中 |  |
| 7999C0 | 795440 | 526286 | 一般 | 30 | `ui_createchar_4minute/ui_popup_charadd_4minute.bml` | 未見 |  |
| 79A298 | 795440 | 525038,525301,525624,525739,525894,526109,526280,526470,526830 | 一般 | 30 | `ui_createchar/ui_popup_charadd.bml` | 命中 |  |
| 79A2F0 | 795440 | 526476 | 一般 | 30 | `ui_createchar_fx/ui_popup_charadd_fx.bml` | 未見 |  |
| 79B0D0 | 795440 | 526791 | 一般 | 30 | `ui_createchar_event/ui_popup_charadd_event.bml` | 命中 |  |
| 79B30A | 795440 | 525038,525301,525624,525739,525894,526109,526280,526470,526830 | 一般 | 30 | `ui_createchar/ui_popup_charadd.bml` | 命中 |  |
| 79B362 | 795440 | 526836 | 一般 | 30 | `ui_createchar_snsd/ui_popup_charadd_snsd.bml` | 未見 |  |
| 7A0316 | 7A0230 | 528800 | 一般 | 33 | `ui_pop_friendlist/ui_popup_friendlist.bml` | 命中 |  |
| 7A03D2 | 7A0230 | 528785 | 一般 | 33 | `ui_pop_userlist/ui_popup_userfind.bml` | 命中 |  |
| 7A1283 | 7A1170 | 529248 | 一般 | 68 | `ui_pop_itembag/ui_popup_itembag.bml` | 命中 |  |
| 7A8B74 | 7A8A30 | 532841 | 一般 | 69 | `ui_pop_height/ui_itemsetup.bml` | 命中 |  |
| 7AA76E | 7AA6A0 | 533518 | 一般 | 79 | `ui_result/popup_levelup.bml` | 命中 |  |
| 7ADCD5 | 7ADBE0 | 534796 | 一般 | 36 | `ui_pop_mailbox/ui_popup_mailbox.bml` | 命中 |  |
| 7B3F05 | 7B3DF0 | 537339 | 一般 | 39 | `ui_pop_option/ui_option_popupmymacro.bml` | 命中 |  |
| 7B4D2A | 7B4C90 | 537782 | 一般 | 82 | `ui_pop_maxlevel/ui_pop_maxlevel.bml` | 命中 |  |
| 7B6D1E | 7B6C50 | 538808 | 一般 | 34 | `ui_pop_newmessage/ui_pop_newmessage.bml` | 命中 |  |
| 7B8BD1 | 7B8A60 | 539691 | 一般 | 35 | `ui_pop_itembuy/ui_pop_present.bml` | 命中 |  |
| 7BA2EA | 7B8A60 | 540124 | 一般 | 35 | `ui_pop_itembuy/ui_pop_present_confirm.bml` | 命中 |  |
| 7BAB8B | 7B8A60 | 540286 | 一般 | 35 | `ui_pop_itembuy/ui_pop_retract.bml` | 命中 |  |
| 7BECC9 | 7BEBF0 | 541822 | 一般 | 67 | `ui_pop_itembuy/ui_pop_present_idcheck.bml` | 命中 |  |
| 7BED6B | 7BEBF0 | 541834 | 一般 | 67 | `ui_pop_itembuy/ui_pop_retract.bml` | 命中 |  |
| 7BF59E | 7BF4D0 | 542114 | 一般 | 46 | `ui_pop_promotion/ui_popup_promotion.bml` | 命中 |  |
| 7BFBC0 | 7BFAC0 | 542350 | 一般 | 72 | `ui_game/ui_relax.bml` | 命中 |  |
| 7C251E | 7C2430 | 543423 | 一般 | 40 | `ui_pop_rename/ui_popup_rename.bml` | 未見 |  |
| 7C25A1 | 7C2430 | 543435 | 一般 | 40 | `ui_pop_rename/ui_popup_rename_buy.bml` | 命中 |  |
| 7C2621 | 7C2430 | 543445 | 一般 | 40 | `ui_pop_rename/ui_popup_rename_club.bml` | 未見 |  |
| 7C3DCE | 7C3D00 | 544104 | 一般 | 41 | `ui_pop_rename/ui_popup_rename_confirm.bml` | 命中 |  |
| 7C5083 | 7C4F70 | 544647 | 一般 | 70 | `ui_pop_skillbag/ui_popup_skillbag.bml` | 命中 |  |
| 7CD11A | 7CD080 | 547971 | 一般 | 31 | `ui_createchar/ui_popup_supply_4min.bml` | 未見 |  |
| 7CD198 | 7CD080 | 547978 | 一般 | 31 | `ui_createchar_4minute/ui_popup_charadd_4minute.bml` | 未見 |  |
| 7CEE67 | 7CED70 | 548795 | 一般 | 75 | `ui_specialteam/ui_pop_teamcreate.bml` | 未見 |  |
| 7CEF06 | 7CED70 | 548764 | 一般 | 75 | `ui_specialteam/ui_pop_manager.bml` | 未見 |  |
| 7D03A5 | 7D02A0 | 549458 | 一般 | 25 | `ui_pop_promotion/ui_popup_position1_3.bml` | 命中 |  |
| 7D0494 | 7D02A0 | 549480 | 一般 | 25 | `ui_pop_promotion/ui_popup_position2_3.bml` | 命中 |  |
| 7D0CCB | 7D0C20 | 549754 | 群組 | – | `ui_lobby/ui_userinfo_tag.bml` | 命中 |  |
| 7D1013 | 7D0ED0 | 549873 | 一般 | 7 | `ui_rank/ui_rank_common.bml` | 命中 |  |
| 7D10CE | 7D0ED0 | 549884 | 一般 | 7 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 7D1181 | 7D0ED0 | 549895 | 一般 | 7 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 7D122F | 7D0ED0 | 549904 | 群組 | 7 | `ui_rank/ui_rank.bml` | 命中 |  |
| 7D12E9 | 7D0ED0 | 549911 | 群組 | 7 | `ui_rank/ui_rank_club.bml` | 命中 |  |
| 7ED03B | 7EC390 | 563063 | 一般 | 80 | `ui_singleplay/ui_popup_AILoad.bml` | 命中 |  |
| 7EE8F5 | 7EE830 | 563732 | 一般 | 80 | `ui_common_chat/ui_common_chat.bml` | 命中 |  |
| 7EE985 | 7EE830 | 563740 | 一般 | 80 | `ui_singleplay/ui_room_tutorial_2E.bml` | 命中 |  |
| 7EEA15 | 7EE830 | 563748 | 一般 | 80 | `ui_map/ui_room_court.bml` | 命中 |  |
| 7EEAB2 | 7EE830 | 563759 | 一般 | 80 | `ui_totalicon/mission_icon5.bml` | 命中 |  |
| 7EEB47 | 7EE830 | 563769 | 一般 | 80 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 7F2211 | 7F1EB0 | 565669 | 一般 | 13 | `ui_game/ui_halftime.bml` | 命中 |  |
| 7F25B5 | 7F1EB0 | 565471 | 一般 | 13 | `ui_result/ui_result_fullcourt.bml` | 命中 |  |
| 7F2D87 | 7F1EB0 | 565736 | 一般 | 13 | `ui_result/ui_result.bml` | 命中 |  |
| 802495 | 8021A0 | 572227 | 一般 | 13 | `ui_game/ui_halftime.bml` | 命中 |  |
| 8028C9 | 8021A0 | 572008 | 一般 | 13 | `ui_result/ui_resultEx_fame.bml` | 命中 |  |
| 802977 | 8021A0 | 572019 | 一般 | 13 | `ui_result/ui_resultex_fame_count.bml` | 命中 |  |
| 802DA1 | 8021A0 | 572092 | 一般 | 13 | `ui_result/ui_resultEx.bml` | 命中 |  |
| 805797 | 8056B0 | 573461 | 一般 | 3 | `ui_room/ui_room_freecourt_2E.bml` | 命中 |  |
| 805842 | 8056B0 | 573472 | 一般 | 3 | `ui_room/ui_room_2E_TWN.bml` | 命中 |  |
| 8058E6 | 8056B0 | – | 一般 | 3 | `ui_room/ui_room_2E.bml` | 命中 | 常數分支 |
| 805985 | 8056B0 | 573481 | 一般 | 3 | `ui_map/ui_room_court.bml` | 命中 |  |
| 805A24 | 8056B0 | 573489 | 一般 | 3 | `ui_common_chat/ui_common_chat.bml` | 命中 |  |
| 805AC3 | 8056B0 | 573497 | 一般 | 3 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 805B6F | 8056B0 | 573508 | 一般 | 3 | `ui_totalicon/mission_icon5.bml` | 命中 |  |
| 805C13 | 8056B0 | 573519 | 一般 | 3 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 805CBF | 8056B0 | 573531 | 一般 | 3 | `ui_room/ui_room_ready.bml` | 命中 |  |
| 805D5E | 8056B0 | 573541 | 群組 | 3 | `ui_room/ui_room_charinfo.bml` | 命中 |  |
| 805E2C | 8056B0 | 573550 | 群組 | 3 | `ui_room/ui_room_teamlist.bml` | 命中 |  |
| 845966 | 8457D0 | 601382 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_room_create.bml` | 命中 |  |
| 845BB4 | 8457D0 | 601588 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_team_create_ex_TWN_showtime.bml` | 命中 |  |
| 845C67 | 8457D0 | 601602 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_team_create_ex_TWN_classic.bml` | 命中 |  |
| 845D1A | 8457D0 | 601618 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_team_create.bml` | 命中 |  |
| 846646 | 8457D0 | 601785 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_freecourt_create_TWN_showtime.bml` | 命中 |  |
| 8466F9 | 8457D0 | 601799 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_freecourt_create_TWN_classic.bml` | 命中 |  |
| 8467A7 | 8457D0 | 601811 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_freecourt_create.bml` | 命中 |  |
| 846A20 | 8457D0 | 601415,601766 | 一般 | 18 | `ui_popup/ui_roompass3.bml` | 命中 |  |
| 846AEF | 8457D0 | 601415,601766 | 一般 | 18 | `ui_popup/ui_roompass3.bml` | 命中 |  |
| 846BBE | 8457D0 | 601431 | 一般 | 18 | `ui_lobby/ui_popup_seeroom.bml` | 命中 |  |
| 8470ED | 8457D0 | 601853 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_team_quick_join.bml` | 命中 |  |
| 84737D | 8457D0 | 601890 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_freecourt_quick_join.bml` | 命中 |  |
| 847544 | 8457D0 | 601922 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_team_Auto_join_TWN_showtime.bml` | 命中 |  |
| 8475F7 | 8457D0 | 601936 | 一般 | 18 | `ui_pop_roomjoin/ui_pop_team_Auto_join_TWN_classic.bml` | 命中 |  |
| 84DDB3 | 84DCA0 | 604775 | 一般 | 49 | `ui_shop/ui_skillshop_popbuy.bml` | 命中 |  |
| 84F614 | 84DCA0 | 605306 | 一般 | 49 | `ui_pop_itembuy/ui_pop_retract.bml` | 命中 |  |
| 851AAB | 851A00 | 606422 | 群組 | 20 | `ui_lobby/ui_userinfo_tag.bml` | 命中 |  |
| 852169 | 8520B0 | 606570 | 一般 | 20 | `ui_shop/ui_skillshop.bml` | 命中 |  |
| 852201 | 8520B0 | 606580 | 一般 | 20 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 85229E | 8520B0 | 606591 | 一般 | 20 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 852333 | 8520B0 | 606602 | 一般 | 20 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 8523C3 | 8520B0 | 606610 | 一般 | 20 | `ui_tournament/ui_join_tournament_button_in_lobby.bml` | 命中 |  |
| 855384 | 8523F0 | 607930 | 一般 | 20 | `ui_lobby/ui_premiumslot_lobby.bml` | 命中 |  |
| 8653E8 | 865310 | 614921 | 一般 | 73 | `ui_specialteam/ui_specialteamlist.bml` | 未見 |  |
| 865473 | 865310 | 614932 | 一般 | 73 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 8654F3 | 865310 | 614942 | 一般 | 73 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 86BF15 | 86BE00 | 618123 | 一般 | 32 | `ui_pop_myinfo/ui_pop_myinfo.bml` | 命中 |  |
| 87B8F7 | 87B850 | 625168 | 一般 | 32 | `ui_pop_myinfo/ui_batteryevent.bml` | 命中 |  |
| 87BC5F | 87BBA0 | 625256 | 一般 | – | `ui_pop_myinfo/ui_batteryevent.bml` | 命中 |  |
| 888138 | 888040 | 631383 | 一般 | 28 | `ui_pop_userlist/ui_pop_userlist.bml` | 命中 |  |
| 88F5E4 | 88F4E0 | 634464 | 一般 | 22 | `ui_popup/ui_popup_teaminviteme.bml` | 命中 |  |
| 8904B1 | 8902E0 | 634877 | 一般 | 48 | `ui_game/ui_violationtime.bml` | 命中 |  |
| 890F75 | 890E20 | 635363,635385 | 一般 | 29 | `ui_pop_select/ui_popup_selectLobby3.bml` | 命中 |  |
| 891019 | 890E20 | 635374 | 一般 | 29 | `ui_pop_select/ui_popup_sel_lobby_team3.bml` | 命中 |  |
| 8910BD | 890E20 | 635363,635385 | 一般 | 29 | `ui_pop_select/ui_popup_selectLobby3.bml` | 命中 |  |
| 891161 | 890E20 | 635396 | 群組 | 29 | `ui_pop_select/ui_popup_selectroom.bml` | 命中 |  |
| 891CE4 | 890E20 | 635569 | 群組 | 29 | `ui_pop_select/ui_pop_select.bml` | 命中 |  |
| 892FA8 | 890E20 | 635850,635862 | 一般 | 29 | `ui_pop_select/ui_pop_clubmanage.bml` | 命中 |  |
| 893067 | 890E20 | 635850,635862 | 一般 | 29 | `ui_pop_select/ui_pop_clubmanage.bml` | 命中 |  |
| 893126 | 890E20 | 635875 | 一般 | 29 | `ui_pop_select/ui_popup_selectchat_menu.bml` | 命中 |  |
| 8931CA | 890E20 | 635885 | 一般 | 29 | `ui_pop_select/ui_popup_select_result.bml` | 命中 |  |
| 89675E | 896640 | 637089 | 一般 | – | `interface6/ui_popup_treasurebox.bml` | 未見 |  |
| 897A66 | 8979B0 | 637763 | 一般 | 12 | `ui_pcbang/ui_pcbang_createpage_top.bml` | 命中 |  |
| 897AF1 | 8979B0 | 637774 | 一般 | 12 | `ui_totalicon/mission_icon5.bml` | 命中 |  |
| 897B71 | 8979B0 | 637784 | 一般 | 12 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 89D15A | 89D0C0 | 640171 | 一般 | 85 | `ui_tournament/ui_popup_create_tournament.bml` | 命中 |  |
| 89DD4E | 89DC80 | 640428 | 一般 | 98 | `ui_tournament/ui_pop_result_groupbattle_buff.bml` | 命中 |  |
| 89E83A | 89E7A0 | 640762 | 一般 | 24 | `ui_pop_invite/ui_popup_invite.bml` | 命中 |  |
| 8A087A | 8A07E0 | 641777 | 一般 | 84 | `ui_tournament/ui_popup_join_tournament.bml` | 命中 |  |
| 8A230A | 8A2270 | 642425 | 一般 | 86 | `ui_tournament/ui_popup_quickjoin_tournament.bml` | 命中 |  |
| 8A2B83 | 8A2AB0 | 642690 | 一般 | 87 | `ui_tournament/ui_popup_quickjoin_tournament_waiting.bml` | 命中 |  |
| 8A3A16 | 8A3960 | 643124 | 群組 | – | `ui_tournament/ui_tournament_mainwnd.bml` | 命中 |  |
| 8A3C36 | 8A3B80 | 643166 | 群組 | – | `ui_tournament/ui_tournament_roomlist.bml` | 命中 |  |
| 8A3F89 | 8A3ED0 | 643230 | 群組 | – | `ui_tournament/ui_tournament_room.bml` | 命中 |  |
| 8A4382 | 8A4200 | 643313 | 群組 | – | `ui_tournament/?` | 動態 |  |
| 8A469B | 8A4500 | 643403 | 群組 | – | `ui_tournament/ui_tournament_changeteam.bml` | 命中 |  |
| 8A4841 | 8A46F0 | 643472 | 群組 | – | `ui_tournament/ui_tournament_focuschangeteam.bml` | 命中 |  |
| 8A4AF6 | 8A48B0 | 643566 | 群組 | – | `ui_tournament/ui_tournament_teammember.bml` | 命中 |  |
| 8A4D9F | 8A4CA0 | 643636 | 群組 | – | `ui_tournament/ui_tournament_myteaminfo.bml` | 命中 |  |
| 8B4002 | 8B3EA0 | 650887 | 群組 | – | `ui_tournament/ui_tournament_totticketcnt.bml` | 命中 |  |
| 8B436B | 8B4250 | 650956 | 群組 | – | `ui_tournament/ui_tournament_batting.bml` | 命中 |  |
| 8B4B8B | 8B4A70 | 651200 | 群組 | – | `ui_tournament/ui_tournament_totticketcnt.bml` | 命中 |  |
| 8B61C4 | 8B60F0 | 651799 | 一般 | 77 | `ui_tournament/ui_tournament_matchlist.bml` | 命中 |  |
| 8B6257 | 8B60F0 | 651807 | 一般 | 77 | `ui_tournament/ui_tournament_teaminfo.bml` | 命中 |  |
| 8B6308 | 8B60F0 | 651820 | 一般 | 77 | `ui_tournament/ui_tournament_matchlist_08.bml` | 命中 |  |
| 8B63A7 | 8B60F0 | 651830 | 一般 | 77 | `ui_common_chat/ui_common_chat.bml` | 命中 |  |
| 8B6446 | 8B60F0 | 651838 | 一般 | 77 | `ui_common_chat/ui_chatshout.bml` | 命中 |  |
| 8B64E5 | 8B60F0 | 651846 | 一般 | 77 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 8B6591 | 8B60F0 | 651857 | 一般 | 77 | `ui_totalicon/mission_icon5.bml` | 命中 |  |
| 8B6635 | 8B60F0 | 651867 | 一般 | 77 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 8C7384 | 8C72B0 | 659864 | 一般 | 78 | `ui_tournament/ui_tournament_matchlist.bml` | 命中 |  |
| 8C7456 | 8C72B0 | 659881 | 一般 | 78 | `ui_tournament/ui_tot_wholelist_256.bml` | 命中 |  |
| 8C74E9 | 8C72B0 | 659892 | 一般 | 78 | `ui_common_chat/ui_common_chat.bml` | 命中 |  |
| 8C7588 | 8C72B0 | 659900 | 一般 | 78 | `ui_common_chat/ui_chatshout.bml` | 命中 |  |
| 8C7627 | 8C72B0 | 659908 | 一般 | 78 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 8C76D3 | 8C72B0 | 659919 | 一般 | 78 | `ui_totalicon/mission_icon5.bml` | 命中 |  |
| 8C7777 | 8C72B0 | 659929 | 一般 | 78 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 8D2706 | 8D2600 | 666096 | 另讀 DOM | 92 | `ui_coachcard/ui_coachcardshop_slot.bml` | 命中 |  |
| 8D418E | 8D4040 | 666868 | 一般 | 95 | `ui_pop_coachcard/ui_pop_coachcard_combine.bml` | 命中 |  |
| 8D4241 | 8D4040 | 666882 | 一般 | 95 | `ui_shop/ui_iteminfo.bml` | 命中 |  |
| 8D42F4 | 8D4040 | 666896 | 一般 | 95 | `ui_pop_coachcard/ui_pop_coachcard_single.bml` | 命中 |  |
| 8D43A7 | 8D4040 | 666910 | 一般 | 95 | `ui_pop_coachcard/ui_pop_coachcard_single_confirm.bml` | 命中 |  |
| 8D664B | 8D6550 | 667711 | 一般 | 92 | `ui_coachcard/ui_coachcardshop.bml` | 命中 |  |
| 8D66E4 | 8D6550 | 667719 | 一般 | 92 | `ui_coachcard/ui_mycoachcardinfo.bml` | 命中 |  |
| 8D6783 | 8D6550 | 667727 | 一般 | 92 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 8D682F | 8D6550 | 667738 | 一般 | 92 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 8D68D3 | 8D6550 | 667749 | 一般 | 92 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 8D6972 | 8D6550 | 667758 | 一般 | 92 | `ui_tournament/ui_join_tournament_button_in_lobby.bml` | 命中 |  |
| 8D70B4 | 8D6550 | 667887 | 一般 | 92 | `ui_shop/ui_premiumslot_itemshop.bml` | 命中 |  |
| 8E322B | 8E3130 | 673004 | 一般 | 93 | `ui_coachcard/ui_mycoachcard.bml` | 命中 |  |
| 8E32BE | 8E3130 | 673012 | 一般 | 93 | `ui_coachcard/ui_mycoachcardinfo.bml` | 命中 |  |
| 8E335A | 8E3130 | 673020 | 一般 | 93 | `ui_coachcard/ui_coachcard_balloon.bml` | 命中 |  |
| 8E33F9 | 8E3130 | 673028 | 一般 | 93 | `ui_icon_button/ui_icon_button.bml` | 命中 |  |
| 8E34A5 | 8E3130 | 673039 | 一般 | 93 | `ui_totalicon/mission_icon6.bml` | 命中 |  |
| 8E3549 | 8E3130 | 673050 | 一般 | 93 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| 8E35E8 | 8E3130 | 673059 | 一般 | 93 | `ui_tournament/ui_join_tournament_button_in_lobby.bml` | 命中 |  |
| 8E39AB | 8E3130 | 673128 | 一般 | 93 | `ui_shop/ui_premiumslot_myitem.bml` | 命中 |  |
| 8F1803 | 8F16F0 | 679108 | 一般 | 94 | `ui_pop_itembag/ui_popup_CoachCardbag.bml` | 命中 |  |
| 8F8348 | 8F8280 | 682331 | 一般 | 97 | `ui_groupbattle/ui_groupbattle_main_large.bml` | 命中 |  |
| 8F83D8 | 8F8280 | 682339 | 一般 | 97 | `ui_groupbattle/ui_groupbattle_main_small.bml` | 命中 |  |
| 8F846D | 8F8280 | 682350 | 一般 | 97 | `ui_groupbattle/ui_groupbattle_main_season_result.bml` | 命中 |  |
| 8F8502 | 8F8280 | 682360 | 一般 | 97 | `ui_groupbattle/ui_groupbattle_main_all_win_result.bml` | 命中 |  |
| 8FCEE8 | 8FCDF0 | 684187 | 一般 | 100 | `ui_groupbattle/ui_pop_groupbattlelist.bml` | 命中 |  |
| 902333 | 902220 | 686474 | 一般 | 99 | `ui_groupbattle/ui_groupbattle_condition.bml` | 命中 |  |
| 92B24B | 92B0B0 | 706843 | 一般 | 56 | `ui_singleplay/ui_pop_episode.bml` | 命中 |  |
| 92B2DB | 92B0B0 | 706852 | 一般 | 56 | `episode/mini_portrait.bml` | 命中 |  |
| 931B0A | 931A70 | 710080 | 群組 | 60 | `ui_game_playground/ui_practice_menu.bml` | 命中 |  |
| 9345EB | 934510 | 711105 | 一般 | – | `macro8/m3910421.bml` | 命中 |  |
| 934669 | 934510 | 711113 | 一般 | – | `ui_game_playground/ui_game_playground.bml` | 命中 |  |
| 9346ED | 934510 | 711121 | 一般 | – | `macro8/LooseIcons.bml` | 未見 |  |
| 93477D | 934510 | 711128 | 一般 | – | `macro8/mPracticeSucess.bml` | 未見 |  |
| 939100 | 9387C0 | 713238,713250,713705 | 一般 | 52 | `ui_game/ui_ingame_event.bml` | 命中 |  |
| 939206 | 9387C0 | 713238,713250,713705 | 一般 | 52 | `ui_game/ui_ingame_event.bml` | 命中 |  |
| 93A1E2 | 9387C0 | 713480,713514 | 一般 | 52 | `ui_game/ui_event_recordstep.bml` | 命中 |  |
| 93A2FD | 9387C0 | 713498 | 一般 | 52 | `ui_game/ui_event_playcount.bml` | 命中 |  |
| 93A3E8 | 9387C0 | 713480,713514 | 一般 | 52 | `ui_game/ui_event_recordstep.bml` | 命中 |  |
| 93AF46 | 9387C0 | 713683 | 一般 | 52 | `ui_game/ui_relaxmark.bml` | 命中 |  |
| 93B0CB | 9387C0 | 713238,713250,713705 | 一般 | 52 | `ui_game/ui_ingame_event.bml` | 命中 |  |
| 93B4BB | 9387C0 | 713918 | 一般 | 52 | `ui_game/ui_achievement.bml` | 命中 |  |
| 93B71A | 93B5B0 | 714020,714117 | 一般 | – | `ui_singleplay/ui_practice.bml` | 命中 |  |
| 93B7C5 | 93B5B0 | 714032 | 一般 | – | `ui_singleplay/ui_Tutorial.bml` | 命中 |  |
| 93B875 | 93B5B0 | 714044 | 一般 | – | `ui_singleplay/ui_play_Minigame.bml` | 命中 |  |
| 93B914 | 93B5B0 | 714052 | 一般 | – | `ui_singleplay/ui_timeoff_minigame.bml` | 命中 |  |
| 93BA2D | 93B5B0 | 714070 | 一般 | – | `ui_singleplay/ui_episode.bml` | 命中 |  |
| 93BACC | 93B5B0 | 714078 | 一般 | – | `episode/mini_portrait.bml` | 命中 |  |
| 93BBF0 | 93B5B0 | 714097 | 一般 | – | `ui_singleplay/ui_aigame.bml` | 命中 |  |
| 93BCDD | 93B5B0 | 714020,714117 | 一般 | – | `ui_singleplay/ui_practice.bml` | 命中 |  |
| 93BDDF | 93B5B0 | 714134 | 一般 | – | `ui_game/ui_game_fullcourt.bml` | 命中 |  |
| 93BE83 | 93B5B0 | 714145 | 一般 | – | `ui_game/ui_game.bml` | 命中 |  |
| 93BF22 | 93B5B0 | 714154 | 一般 | – | `macro8/m3910421.bml` | 命中 |  |
| 93BFC1 | 93B5B0 | 714163 | 一般 | – | `macro8/LooseIcons.bml` | 未見 |  |
| 94EAB2 | 94E9F0 | 724489 | 群組 | 54 | `ui_singleplay/ui_popup_sel_ai.bml` | 命中 |  |
| 94F5C1 | 94F4E0 | 724816 | 一般 | 55 | `ui_singleplay/ui_minigame_result.bml` | 命中 |  |
| 9527EA | 951DD0 | 726199 | 一般 | 53 | `ui_singleplay/ui_popup_AILoad.bml` | 命中 |  |
| 95A7C5 | 95A700 | 730434 | 一般 | 53 | `ui_common_chat/ui_common_chat.bml` | 命中 |  |
| 95A855 | 95A700 | 730442 | 一般 | 53 | `ui_singleplay/ui_room_tutorial_2E.bml` | 命中 |  |
| 95A8E5 | 95A700 | 730450 | 一般 | 53 | `ui_map/ui_room_court.bml` | 命中 |  |
| 95A982 | 95A700 | 730461 | 一般 | 53 | `ui_totalicon/mission_icon5.bml` | 命中 |  |
| 95AA17 | 95A700 | 730471 | 一般 | 53 | `ui_totalicon/total_4icon.bml` | 命中 |  |
| A7B631 | A7B560 | 863566 | 一般 | 63 | `ui_vslobby/ui_pop_vslobby_channelList.bml` | 命中 |  |
| A7EAAC | A7E9B0 | 865191 | 一般 | – | `ui_vslobby/ui_vslobby.bml` | 命中 |  |
| A7EB4B | A7E9B0 | 865199 | 一般 | – | `ui_vslobby/ui_vslobby_minimap.bml` | 命中 |  |
| A7EBEA | A7E9B0 | 865207 | 群組 | – | `ui_vslobby/ui_vslobby_guide.bml` | 命中 |  |
| A7EEBE | A7E9B0 | 865245 | 群組 | – | `ui_totalicon/mission_icon_vslobby.bml` | 命中 |  |
| A7EF69 | A7E9B0 | 865253 | 群組 | – | `ui_vslobby/ui_vslobby_chat.bml` | 命中 |  |
| A7F379 | A7E9B0 | 865290 | 群組 | – | `ui_vslobby/ui_emotionlist.bml` | 命中 |  |
| A7F53A | A7E9B0 | 865308 | 群組 | – | `ui_vslobby/emotionKeySetup.bml` | 命中 |  |
| A7F85A | A7E9B0 | 865343 | 群組 | – | `ui_vslobby/ui_targetView.bml` | 命中 |  |
| A7FB82 | A7E9B0 | 865398 | 群組 | – | `ui_vslobby/ui_vslobby_quickmenu.bml` | 命中 |  |
| A7FC30 | A7E9B0 | 865406 | 群組 | – | `ui_vslobby/ui_vslobby_match_channel_list.bml` | 命中 |  |
| A7FCDE | A7E9B0 | 865414 | 群組 | – | `ui_vslobby/ui_vslobby_match_room.bml` | 命中 |  |
| A7FD8C | A7E9B0 | 865422 | 群組 | – | `ui_vslobby/ui_vslobby_match_team_list.bml` | 命中 |  |
| A7FE3A | A7E9B0 | 865430 | 群組 | – | `ui_vslobby/ui_vslobby_wait_enemy.bml` | 命中 |  |
| A7FEE8 | A7E9B0 | 865438 | 群組 | – | `ui_vslobby/ui_vslobby_match_tourament.bml` | 命中 |  |
| A7FF96 | A7E9B0 | 865445 | 群組 | – | `ui_vslobby/ui_vslobby_tourn_teaminfo.bml` | 命中 |  |
| A80375 | A80270 | 865540 | 一般 | – | `ui_groupbattle/ui_groupbattle_Info_tag.bml` | 命中 |  |
| AB62A6 | AB61D0 | 889947 | 一般 | 64 | `ui_vslobby/ui_vslobby_friendlist.bml` | 命中 |  |
| AD9983 | AD9880 | 908703 | 群組 | 66 | `ui_mission/mission_npcdlg.bml` | 命中 |  |
| AD9BD9 | AD9880 | 908736 | 群組 | 66 | `ui_mission/mission_mylist.bml` | 命中 |  |
| AD9D34 | AD9880 | 908752 | 群組 | 66 | `ui_mission/mission_detailinfo.bml` | 命中 |  |
| AD9E23 | AD9880 | 908762 | 群組 | 66 | `ui_mission/mission_msg.bml` | 命中 |  |
| AE0FCE | AE0EE0 | 912572 | 群組 | 65 | `ui_minigame/ui_mgTopBoard.bml` | 命中 |  |
| AE106D | AE0EE0 | 912580 | 群組 | 65 | `ui_minigame/ui_minigame.bml` | 命中 |  |
| AE110C | AE0EE0 | 912588 | 群組 | 65 | `ui_minigame/ui_minigamecount.bml` | 命中 |  |
| AE11AB | AE0EE0 | 912596 | 群組 | 65 | `ui_minigame/ui_mgInfo.bml` | 命中 |  |
| AE124A | AE0EE0 | 912604 | 群組 | 65 | `ui_minigame/ui_pop_minigame.bml` | 命中 |  |
| AE12EF | AE0EE0 | 912611 | 群組 | 65 | `ui_minigame/ui_mgTopTimeOutBar.bml` | 命中 |  |
| AE185D | AE17C0 | 912738 | 群組 | – | `ui_minigame/ui_runaway_rank.bml` | 命中 |  |
| AE18F6 | AE17C0 | 912746 | 群組 | – | `ui_minigame/ui_runaway_touch.bml` | 命中 |  |
| AE198F | AE17C0 | 912754 | 群組 | – | `ui_minigame/ui_runaway_message.bml` | 命中 |  |
| AE1A28 | AE17C0 | 912762 | 群組 | – | `ui_minigame/ui_runaway_winner.bml` | 命中 |  |
| AE1AC1 | AE17C0 | 912769 | 群組 | – | `ui_minigame/ui_runaway_siren.bml` | 命中 |  |
| AE20FA | AE2060 | 912957 | 群組 | – | `ui_minigame/ui_minigameOXQuiz.bml` | 命中 |  |
| AE2181 | AE2060 | 912964 | 群組 | – | `ui_minigame/ui_minigameOXQuizAlarm.bml` | 命中 |  |
| AF19EE | AF18B0 | 919822 | 一般 | – | `interface/ui_item3.bml` | 未見 |  |
| AF1A9C | AF18B0 | 919833 | 一般 | – | `interface5/ui_item4.bml` | 未見 |  |
| AF1B4A | AF18B0 | 919844 | 一般 | – | `interface6/ui_itemslot4.bml` | 未見 |  |
| AFE40A | AFE370 | 925060 | 一般 | 101 | `ui_pop_itembuy/ui_pop_itembuy_single_confirm_set.bml` | 命中 |  |
| AFE488 | AFE370 | 925067 | 一般 | 101 | `ui_pop_itembuy/ui_pop_retract.bml` | 命中 |  |
| AFE54A | AFE4B0 | 925092 | 一般 | 101 | `ui_pop_itembuy/ui_pop_itembuy_single_set.bml` | 命中 |  |
| AFE5C8 | AFE4B0 | 925099 | 一般 | 101 | `ui_pop_itembuy/ui_pop_retract.bml` | 命中 |  |
| B049BA | B04920 | 927576 | 一般 | 102 | `ui_pop_itembuy/ui_pop_present_confirm_set.bml` | 命中 |  |
| B04A38 | B04920 | 927583 | 一般 | 102 | `ui_pop_itembuy/ui_pop_retract.bml` | 命中 |  |
| B04AFA | B04A60 | 927608 | 一般 | 102 | `ui_pop_itembuy/ui_pop_present_set.bml` | 命中 |  |
| B04B78 | B04A60 | 927615 | 一般 | 102 | `ui_pop_itembuy/ui_pop_retract.bml` | 命中 |  |
