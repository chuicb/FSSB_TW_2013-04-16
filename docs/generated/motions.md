# `43E550` · 一般動作選名

[判讀](../gameplay.md) · [動作碼](motions.md) · [預覽與角色](previews.md) · [事件與來源](timelines.md)

1,160 個碼對、1,164 列賦值、1,095 處 `4459C0`、985 種逐字名。其中 119 種也由 `445B00` 選到。兩張表不能按數字接合。
每個碼對的名稱序列和可選輸出都經 C 與 PE 各算一次。空的 `a4` 是未見賦值，不是 0。條件欄的 flag 指 `11B6AF4`；overwritten、fallthrough 是同次路徑先後寫入。
一般 1,156 列，條件 6 列，先後覆寫 2 列。a4 無／0／1／2：1,006 / 89 / 41 / 28。

## 依組統計

第一欄數字是外層選值。除「碼對」外按賦值列計，不合併條件或覆寫。M、F 為兩份 BML 清單，#M、#F 為非 BML 的連號候選（不含額外旗標包）。兩邊指 M 與 F 都有；未見指全庫無原名。

| 組 | 碼對 | 列 | M | F | 兩邊 | #M | #F | 未見 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 30 | 30 | 29 | 29 | 29 | 22 | 20 | 0 |
| 2 | 57 | 57 | 49 | 49 | 49 | 20 | 20 | 2 |
| 3 | 4 | 4 | 2 | 2 | 2 | 2 | 2 | 2 |
| 4 | 37 | 37 | 37 | 33 | 33 | 33 | 33 | 0 |
| 5 | 11 | 11 | 0 | 0 | 0 | 0 | 0 | 11 |
| 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 7 | 43 | 43 | 41 | 40 | 40 | 40 | 39 | 2 |
| 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 9 | 193 | 193 | 138 | 138 | 138 | 77 | 77 | 55 |
| 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 11 | 193 | 195 | 181 | 176 | 176 | 138 | 136 | 14 |
| 12 | 27 | 27 | 20 | 21 | 20 | 20 | 21 | 5 |
| 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 16 | 14 | 14 | 10 | 10 | 10 | 10 | 10 | 4 |
| 17 | 7 | 7 | 4 | 4 | 4 | 1 | 1 | 3 |
| 18 | 23 | 23 | 20 | 20 | 20 | 6 | 6 | 3 |
| 19 | 20 | 21 | 21 | 21 | 21 | 17 | 17 | 0 |
| 20 | 4 | 4 | 4 | 4 | 4 | 2 | 2 | 0 |
| 21 | 9 | 9 | 9 | 9 | 9 | 9 | 9 | 0 |
| 22 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 0 |
| 23 | 10 | 10 | 10 | 10 | 10 | 8 | 7 | 0 |
| 24 | 8 | 8 | 3 | 3 | 3 | 1 | 1 | 5 |
| 25 | 177 | 177 | 129 | 129 | 129 | 101 | 101 | 48 |
| 26 | 20 | 20 | 17 | 17 | 17 | 16 | 16 | 3 |
| 27 | 10 | 10 | 7 | 8 | 7 | 7 | 8 | 2 |
| 28 | 7 | 8 | 8 | 8 | 8 | 7 | 7 | 0 |
| 29 | 21 | 21 | 16 | 16 | 16 | 16 | 16 | 5 |
| 30 | 21 | 21 | 16 | 16 | 16 | 16 | 16 | 5 |
| 31 | 16 | 16 | 16 | 16 | 16 | 10 | 10 | 0 |
| 32 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 0 |
| 33 | 23 | 23 | 19 | 19 | 19 | 19 | 19 | 4 |
| 34 | 8 | 8 | 8 | 8 | 8 | 7 | 7 | 0 |
| 35 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 0 |
| 36 | 15 | 15 | 6 | 6 | 6 | 3 | 3 | 9 |
| 37 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| 38 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| 39 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 41 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 42 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 43 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 44 | 17 | 17 | 0 | 0 | 0 | 0 | 0 | 17 |
| 45 | 25 | 25 | 18 | 18 | 18 | 0 | 0 | 7 |
| 46 | 43 | 43 | 0 | 0 | 0 | 0 | 0 | 1 |
| 47 | 8 | 8 | 8 | 8 | 8 | 0 | 0 | 0 |
| 48 | 9 | 9 | 8 | 8 | 8 | 0 | 0 | 0 |
| 49 | 9 | 9 | 8 | 8 | 8 | 0 | 0 | 0 |
| 50 | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 0 |
| 51 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| 52 | 6 | 6 | 6 | 6 | 6 | 2 | 2 | 0 |
| 53 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| 54 | 13 | 13 | 13 | 13 | 13 | 1 | 1 | 0 |
| 55 | 3 | 3 | 3 | 3 | 3 | 2 | 2 | 0 |
| 合計 | 1160 | 1164 | 899 | 891 | 889 | 624 | 620 | 211 |

## 逐碼選名

最後四欄為同一原名的段數。預覽含 skill_list 的人與同包框；其他是上述來源以外。各清單可重合，不可直接相加。段定位見 `motions.tsv`（檔#零基序號）。

| 組 | 號 | 條件 | call | C 行 | 名稱 | a4 | M | F | 預覽 | 其他 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 |  | 43E94A | 133459 | `B_STAND_HOLD_1` |  | 1 | 1 | – | – |
| 1 | 2 |  | 43E95C | 136364 | `B_STAND_CHANGE_LEFT_1` |  | 1 | 1 | – | – |
| 1 | 3 |  | 43E96E | 136360 | `B_STAND_CHANGE_RIGHT_1` |  | 1 | 1 | – | – |
| 1 | 4 |  | 43E980 | 133767 | `B_STAND_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 1 | 5 |  | 43E992 | 133750 | `B_STAND_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 1 | 6 |  | 43E9A4 | 133742 | `B_STAND_HOLD_3` |  | 1 | 1 | – | – |
| 1 | 7 |  | 43E9B6 | 135705 | `N_RUN_DRIVEIN_BLOCK_1` |  | 1 | 1 | – | – |
| 1 | 8 |  | 43E9C8 | 135755 | `B_STEAL_1` |  | 1 | 1 | – | – |
| 1 | 9 |  | 43E9DA | 133477 | `B_STAND_HOLD_4` |  | 1 | 1 | – | – |
| 1 | 10 |  | 43E9EC | 133767 | `B_STAND_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 1 | 11 |  | 43E9FE | 133480 | `B_STAND_DRIBBLE_LEFT_2` |  | 1 | 1 | – | – |
| 1 | 12 |  | 43EA10 | 133483 | `B_STAND_DRIBBLE_RIGHT_2` |  | 1 | 1 | – | – |
| 1 | 13 |  | 43EA22 | 133486 | `B_STAND_DRIBBLE_LEFT_3` |  | 1 | 1 | – | – |
| 1 | 14 |  | 43EA34 | 133489 | `B_STAND_DRIBBLE_RIGHT_3` |  | 1 | 1 | – | – |
| 1 | 15 |  | 43EA46 | 133492 | `B_STAND_DRIBBLE_LEFT_4` |  | 1 | 1 | – | – |
| 1 | 16 |  | 43EA58 | 133495 | `B_STAND_DRIBBLE_RIGHT_4` |  | 1 | 1 | – | – |
| 1 | 17 |  | 43EA6A | 133498 | `B_STAND_TRICK_DIRBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 1 | 18 |  | 43EA7C | 133501 | `B_STAND_TRICK_DIRBBLE_RIGHT_2` |  | 1 | 1 | – | – |
| 1 | 19 |  | 43EA8E | 133795 | `N_STAND_DE_1` |  | 1 | 1 | – | – |
| 1 | 20 |  | 43EAA0 | 133506 | `N_STAND_OF_1` |  | 1 | 1 | – | – |
| 1 | 21 |  | 43EAB2 | 133509 | `N_STAND_DE_2` |  | 1 | 1 | – | – |
| 1 | 22 |  | 43EAC4 | 133512 | `N_STAND_OF_2` |  | 1 | 1 | – | – |
| 1 | 23 |  | 43EAD3 | 137116 | `N_STAND_DE_3` |  | 1 | 1 | 2 | – |
| 1 | 24 |  | 43EAE2 | 133517 | `N_STAND_OF_3` |  | 1 | 1 | – | – |
| 1 | 25 |  | 43EAF1 | 137120 | `N_STAND_CHECK_1` |  | 1 | 1 | 2 | – |
| 1 | 26 |  | 43EB00 | 133522 | `N_STAND_DE_6` |  | 1 | 1 | 2 | – |
| 1 | 28 |  | 43EB0F | 133525 | `N_STAND_DE_ROT_LEFT_1` |  | 1 | 1 | – | – |
| 1 | 29 |  | 43EB1E | 133528 | `N_STAND_DE_ROT_RIGHT_1` |  | 1 | 1 | – | – |
| 1 | 101 |  | 43EB2D | 133531 | `N_STAND_VS` |  | 1 | 1 | – | 2 |
| 1 | 102 |  | 43EB3C | 133534 | `NPC_STAND` |  | – | – | – | 13 |
| 2 | 2 |  | 43EB87 | 133723 | `B_RUN_CHANGE_LEFT_1` |  | – | – | – | – |
| 2 | 3 |  | 43EB99 | 133727 | `B_RUN_CHANGE_RIGHT_1` |  | – | – | – | – |
| 2 | 4 |  | 43EBAB | 133548 | `B_RUN_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 2 | 5 |  | 43EBBD | 133551 | `B_RUN_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 2 | 6 |  | 43EBCF | 133554 | `B_RUN_DRIBBLE_RIGHT_1_C` |  | 1 | 1 | – | – |
| 2 | 7 |  | 43EBE1 | 133557 | `B_RUN_DRIBBLE_LEFT_1_C` |  | 1 | 1 | – | – |
| 2 | 8 |  | 43EBF3 | 133560 | `B_DASH_DRIBBLE_RIGHT_C_1` |  | 1 | 1 | – | – |
| 2 | 9 |  | 43EC05 | 133563 | `B_DASH_DRIBBLE_LEFT_C_1` |  | 1 | 1 | – | – |
| 2 | 10 |  | 43EC17 | 133566 | `B_DASH_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 2 | 11 |  | 43EC29 | 133569 | `B_DASH_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 2 | 13 |  | 43EC3B | 133572 | `B_RUN_DRIBBLE_LEFT_4` |  | 1 | 1 | – | – |
| 2 | 14 |  | 43EC4D | 133575 | `B_RUN_DRIBBLE_RIGHT_4` |  | 1 | 1 | – | – |
| 2 | 15 |  | 43EC5F | 133578 | `B_RUN_DRIBBLE_LEFT_5` |  | 1 | 1 | – | – |
| 2 | 16 |  | 43EC71 | 133581 | `B_RUN_DRIBBLE_RIGHT_5` |  | 1 | 1 | – | – |
| 2 | 17 |  | 43EC83 | 133584 | `B_RUN_DRIBBLE_LEFT_6` |  | 1 | 1 | – | – |
| 2 | 18 |  | 43EC95 | 133587 | `B_RUN_DRIBBLE_RIGHT_6` |  | 1 | 1 | – | – |
| 2 | 19 |  | 43ECA7 | 133590 | `B_DASH_DRIBBLE_RIGHT_2` |  | 1 | 1 | – | – |
| 2 | 20 |  | 43ECB9 | 133593 | `B_DASH_DRIBBLE_LEFT_2` |  | 1 | 1 | – | – |
| 2 | 21 |  | 43ECCB | 133596 | `B_DASH_DRIBBLE_RIGHT_3` |  | 1 | 1 | – | – |
| 2 | 22 |  | 43ECDD | 133599 | `B_DASH_DRIBBLE_LEFT_3` |  | 1 | 1 | – | – |
| 2 | 23 |  | 43ECEF | 133602 | `B_DASH_DRIBBLE_RIGHT_4` |  | 1 | 1 | – | – |
| 2 | 24 |  | 43ED01 | 133605 | `B_DASH_DRIBBLE_LEFT_4` |  | 1 | 1 | – | – |
| 2 | 25 |  | 43ED13 | 133608 | `N_RUN_1` |  | 1 | 1 | – | – |
| 2 | 29 |  | 43ED25 | 133611 | `N_RUN_DEFENCE_BACK_1` |  | 1 | 2 | – | – |
| 2 | 30 |  | 43ED37 | 133614 | `N_RUN_DEFENCE_FRONT_1` |  | 1 | 1 | – | – |
| 2 | 31 |  | 43ED49 | 133617 | `N_RUN_DEFENCE_LEFT_1` |  | 1 | 2 | – | – |
| 2 | 32 |  | 43ED5B | 133620 | `N_RUN_DEFENCE_RIGHT_1` |  | 1 | 2 | – | – |
| 2 | 33 |  | 43ED6D | 133623 | `N_RUN_1_C` |  | 1 | 1 | – | – |
| 2 | 34 |  | 43ED7F | 133626 | `N_RUN_DEFENCE_FRONT_1_C` |  | 1 | 1 | – | – |
| 2 | 35 |  | 43ED91 | 133629 | `N_RUN_DEFENCE_BACK_1_C` |  | 1 | 1 | – | – |
| 2 | 36 |  | 43EDA3 | 133632 | `N_RUN_DEFENCE_LEFT_1_C` |  | 1 | 1 | – | – |
| 2 | 37 |  | 43EDB5 | 133635 | `N_RUN_DEFENCE_RIGHT_1_C` |  | 1 | 1 | – | – |
| 2 | 38 |  | 43EDC7 | 133638 | `N_DASH_C_1` |  | 1 | 1 | – | – |
| 2 | 39 |  | 43EDD9 | 133641 | `N_DASH_1` |  | 1 | 1 | – | – |
| 2 | 40 |  | 43EDEB | 133644 | `N_DASH_2` |  | 1 | 1 | – | – |
| 2 | 103 |  | 43EDFD | 133647 | `N_WALK_VS` |  | – | – | – | 2 |
| 2 | 104 |  | 43EE0F | 133651 | `N_RUN_VS` |  | – | – | – | 2 |
| 2 | 105 |  | 43EE21 | 133651 | `N_RUN_VS` |  | – | – | – | 2 |
| 2 | 106 |  | 43EE33 | 133654 | `NPC_WALK` |  | – | – | – | 2 |
| 2 | 107 |  | 43EE45 | 133657 | `NPC_RUN1` |  | – | – | – | 2 |
| 2 | 108 |  | 43EE57 | 133660 | `NPC_RUN2` |  | – | – | – | 2 |
| 2 | 111 |  | 43EE69 | 133663 | `N_RUN_FRONT_VS` |  | 1 | 1 | – | – |
| 2 | 112 |  | 43EE7B | 133666 | `N_RUN_FRONT_RIGHT_VS` |  | 1 | 1 | – | – |
| 2 | 113 |  | 43EE8D | 133669 | `N_RUN_RIGHT_VS` |  | 1 | 1 | – | – |
| 2 | 114 |  | 43EE9F | 133672 | `N_RUN_BACK_RIGHT_VS` |  | 1 | 1 | – | – |
| 2 | 115 |  | 43EEB1 | 133675 | `N_RUN_BACK_VS` |  | 1 | 1 | – | – |
| 2 | 116 |  | 43EEC3 | 133678 | `N_RUN_BACK_LEFT_VS` |  | 1 | 1 | – | – |
| 2 | 117 |  | 43EED5 | 133681 | `N_RUN_LEFT_VS` |  | 1 | 1 | – | – |
| 2 | 118 |  | 43EEE7 | 133684 | `N_RUN_FRONT_LEFT_VS` |  | 1 | 1 | – | – |
| 2 | 121 |  | 43EEF6 | 133687 | `N_WALK_FRONT_VS` |  | 1 | 1 | – | – |
| 2 | 122 |  | 43EF05 | 133690 | `N_WALK_FRONT_RIGHT_VS` |  | 1 | 1 | – | – |
| 2 | 123 |  | 43EF14 | 133693 | `N_WALK_RIGHT_VS` |  | 1 | 1 | – | – |
| 2 | 124 |  | 43EF23 | 133696 | `N_WALK_BACK_RIGHT_VS` |  | 1 | 1 | – | – |
| 2 | 125 |  | 43EF32 | 133699 | `N_WALK_BACK_VS` |  | 1 | 1 | – | – |
| 2 | 126 |  | 43EF41 | 133702 | `N_WALK_BACK_LEFT_VS` |  | 1 | 1 | – | – |
| 2 | 127 |  | 43EF50 | 133705 | `N_WALK_LEFT_VS` |  | 1 | 1 | – | – |
| 2 | 128 |  | 43EF5F | 133708 | `N_WALK_FRONT_LEFT_VS` |  | 1 | 1 | – | – |
| 3 | 1 |  | 43F6FE | 136364 | `B_STAND_CHANGE_LEFT_1` |  | 1 | 1 | – | – |
| 3 | 2 |  | 43F70D | 136360 | `B_STAND_CHANGE_RIGHT_1` |  | 1 | 1 | – | – |
| 3 | 3 |  | 43F71C | 133723 | `B_RUN_CHANGE_LEFT_1` |  | – | – | – | – |
| 3 | 4 |  | 43F72B | 133727 | `B_RUN_CHANGE_RIGHT_1` |  | – | – | – | – |
| 4 | 1 |  | 43E606 | 133742 | `B_STAND_HOLD_3` |  | 1 | 1 | – | – |
| 4 | 2 |  | 43E618 | 133742 | `B_STAND_HOLD_3` |  | 1 | 1 | – | – |
| 4 | 3 |  | 43E62A | 133750 | `B_STAND_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 4 | 4 |  | 43E63C | 133750 | `B_STAND_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 4 | 5 |  | 43E64E | 135755 | `B_STEAL_1` |  | 1 | 1 | – | – |
| 4 | 6 |  | 43E672 | 135755 | `B_STEAL_1` |  | 1 | 1 | – | – |
| 4 | 7 |  | 43E684 | 136615 | `N_COLLISION_D_SLIP_1` |  | 1 | 1 | – | – |
| 4 | 8 |  | 43E696 | 133750 | `B_STAND_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 4 | 9 |  | 43E6A8 | 133742 | `B_STAND_HOLD_3` |  | 1 | 1 | – | – |
| 4 | 10 |  | 43E6BA | 135755 | `B_STEAL_1` |  | 1 | 1 | – | – |
| 4 | 11 |  | 43E6CC | 133742 | `B_STAND_HOLD_3` |  | 1 | 1 | – | – |
| 4 | 12 |  | 43E6DE | 133750 | `B_STAND_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 4 | 13 |  | 43E6F0 | 133767 | `B_STAND_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 4 | 14 |  | 43E6F0 | 133767 | `B_STAND_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 4 | 15 |  | 43E6F0 | 133767 | `B_STAND_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 4 | 16 |  | 43E702 | 133742 | `B_STAND_HOLD_3` |  | 1 | 1 | – | – |
| 4 | 17 |  | 43E714 | 133750 | `B_STAND_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 4 | 18 |  | 43E726 | 133770 | `B_DRIVEIN_SLIP_STOP_RIGHT_1` |  | 1 | 1 | 2 | – |
| 4 | 19 |  | 43E738 | 133773 | `B_DRIVEIN_SLIP_STOP_LEFT_1` |  | 1 | 1 | – | – |
| 4 | 20 |  | 43E660 | 135762 | `B_STEAL_2` |  | 2 | 2 | – | – |
| 4 | 21 |  | 43E74A | 133778 | `B_COLLISION_D_SLIP_1` |  | 1 | – | – | – |
| 4 | 22 |  | 43E75C | 133781 | `B_COLLISION_D_SLIP_2` |  | 1 | – | – | – |
| 4 | 23 |  | 43E76E | 133784 | `B_COLLISION_D_DODGE_1` |  | 1 | – | – | – |
| 4 | 24 |  | 43E780 | 133787 | `B_COLLISION_D_DODGE_2` |  | 1 | – | – | – |
| 4 | 31 |  | 43E792 | 133795 | `N_STAND_DE_1` |  | 1 | 1 | – | – |
| 4 | 32 |  | 43E7A4 | 133795 | `N_STAND_DE_1` |  | 1 | 1 | – | – |
| 4 | 33 |  | 43E7B6 | 136615 | `N_COLLISION_D_SLIP_1` |  | 1 | 1 | – | – |
| 4 | 34 |  | 43E7C8 | 136615 | `N_COLLISION_D_SLIP_1` |  | 1 | 1 | – | – |
| 4 | 35 |  | 43E7DA | 133795 | `N_STAND_DE_1` |  | 1 | 1 | – | – |
| 4 | 36 |  | 43E7E9 | 133795 | `N_STAND_DE_1` |  | 1 | 1 | – | – |
| 4 | 37 |  | 43E7F8 | 136615 | `N_COLLISION_D_SLIP_1` |  | 1 | 1 | – | – |
| 4 | 38 |  | 43E807 | 133799 | `N_COLLISION_D_SLIP_2` |  | 1 | 1 | 2 | – |
| 4 | 39 |  | 43E816 | 133799 | `N_COLLISION_D_SLIP_2` |  | 1 | 1 | 2 | – |
| 4 | 40 |  | 43E825 | 136615 | `N_COLLISION_D_SLIP_1` |  | 1 | 1 | – | – |
| 4 | 41 |  | 43E834 | 133795 | `N_STAND_DE_1` |  | 1 | 1 | – | – |
| 4 | 42 |  | 43E843 | 133802 | `N_COLLISION_D_SLIP_3` |  | 1 | 1 | 2 | – |
| 4 | 44 |  | 43E852 | 136615 | `N_COLLISION_D_SLIP_1` |  | 1 | 1 | – | – |
| 5 | 6 |  | 43F76F | 133812 | `B_STAND_TURN_BACK_LEFT_LEFT_1` |  | – | – | – | – |
| 5 | 7 |  | 43F781 | 133815 | `B_STAND_TURN_BACK_LEFT_RIGHT_1` |  | – | – | – | – |
| 5 | 10 |  | 43F793 | 133818 | `B_RUN_DRIBBLE_TURN_LEFT_LEFT_1` |  | – | – | – | – |
| 5 | 11 |  | 43F7A2 | 133821 | `B_RUN_DRIBBLE_TURN_LEFT_RIGHT_1` |  | – | – | – | – |
| 5 | 12 |  | 43F7B1 | 133824 | `B_RUN_DRIBBLE_TURN_RIGHT_LEFT_1` |  | – | – | – | – |
| 5 | 13 |  | 43F7C0 | 133827 | `B_RUN_DRIBBLE_TURN_RIGHT_RIGHT_1` |  | – | – | – | – |
| 5 | 14 |  | 43F7CF | 133830 | `B_RUN_DRIBBLE_TURN_BACK_LEFT_LEFT_1` |  | – | – | – | – |
| 5 | 15 |  | 43F7DE | 133833 | `B_RUN_DRIBBLE_TURN_BACK_LEFT_RIGHT_1` |  | – | – | – | – |
| 5 | 20 |  | 43F7ED | 133836 | `N_RUN_TURN_LEFT_1` |  | – | – | – | – |
| 5 | 21 |  | 43F7FC | 133839 | `N_RUN_TURN_RIGHT_1` |  | – | – | – | – |
| 5 | 22 |  | 43F80B | 133842 | `N_RUN_TURN_BACK_LEFT_1` |  | – | – | – | – |
| 7 | 1 |  | 44332D | 133852 | `N_STAND_PASS_CHEST_1` |  | 1 | 1 | – | – |
| 7 | 2 |  | 44333F | 133855 | `N_STAND_PASS_OVERHEAD_RIGHT_1` |  | 1 | 1 | – | – |
| 7 | 3 |  | 443351 | 133858 | `N_RUN_ALLYOOP_STAND_1` |  | – | – | – | – |
| 7 | 4 |  | 443363 | 133861 | `N_RUN_ALLYOOP2_FAILED_1` |  | – | – | – | – |
| 7 | 5 |  | 443375 | 133864 | `N_RUN_PASS_FRONT_1` |  | 1 | 1 | – | – |
| 7 | 6 |  | 443387 | 133867 | `N_RUN_PASS_BACK_1` |  | 1 | 1 | – | – |
| 7 | 7 |  | 443399 | 133870 | `N_RUN_PASS_LEFT_1` |  | 1 | 1 | – | – |
| 7 | 8 |  | 4433AB | 133874 | `N_RUN_PASS_RIGHT_1` |  | 1 | 1 | – | – |
| 7 | 9 |  | 4433BD | 133874 | `N_RUN_PASS_RIGHT_1` |  | 1 | 1 | – | – |
| 7 | 10 |  | 4433CF | 133877 | `N_STAND_INTERCEPT_LOW_1` |  | 1 | 1 | – | – |
| 7 | 11 |  | 4433E1 | 133880 | `N_STAND_INTERCEPT_HIGH_1` |  | 1 | 1 | – | – |
| 7 | 12 |  | 4433F3 | 133883 | `N_RUN_PASS_FRONT_HIGH_1` |  | 1 | 1 | – | – |
| 7 | 13 |  | 443405 | 133886 | `N_RUN_PASS_BACK_HIGH_1` |  | 1 | 1 | – | – |
| 7 | 14 |  | 443417 | 133889 | `N_RUN_PASS_LEFT_HIGH_1` |  | 1 | 1 | 2 | – |
| 7 | 15 |  | 443429 | 133892 | `N_RUN_PASS_RIGHT_HIGH_1` |  | 1 | 1 | – | – |
| 7 | 16 |  | 44343B | 133895 | `N_STAND_PASS_CHEST_2` |  | 1 | 1 | – | – |
| 7 | 17 |  | 44344D | 133898 | `N_STAND_PASS_OVERHEAD_RIGHT_2` |  | 1 | 1 | – | – |
| 7 | 18 |  | 44345F | 133901 | `N_RUN_ALLEYOOP_JUMP_SHORT_1` |  | 1 | – | – | – |
| 7 | 19 |  | 443471 | 133904 | `N_RUN_ALLEYOOP_JUMP_LONG_1` |  | 1 | 1 | – | – |
| 7 | 20 |  | 443483 | 133907 | `N_RUN_ALLEYOOP_JUMP_LONG_2` |  | 1 | 1 | – | – |
| 7 | 21 |  | 443495 | 133910 | `N_STAND_LONGPASS_S_1` |  | 1 | 1 | – | – |
| 7 | 22 |  | 4434A7 | 133913 | `N_STAND_LONGPASS_L_1` |  | 1 | 1 | – | – |
| 7 | 23 |  | 4434B9 | 133916 | `N_STAND_LONGPASSMISS_S_1` |  | 1 | 1 | – | – |
| 7 | 24 |  | 4434CB | 133919 | `N_STAND_LONGPASSMISS_L_1` |  | 1 | 1 | – | – |
| 7 | 25 |  | 4434DD | 133922 | `N_STAND_INTERCEPT_LOW_2` |  | 2 | 2 | – | – |
| 7 | 26 |  | 4434EF | 133925 | `N_STAND_INTERCEPT_HIGH_FRONT_1` |  | 2 | 2 | – | – |
| 7 | 27 |  | 443501 | 133928 | `N_STAND_INTERCEPT_HIGH_RIGHT_1` |  | 2 | 2 | – | – |
| 7 | 28 |  | 443513 | 133931 | `N_STAND_INTERCEPT_HIGH_LEFT_1` |  | 2 | 2 | – | – |
| 7 | 29 |  | 443525 | 133935 | `B_RUN_ONETOUCHPASS_FRONT_1` |  | 1 | 1 | – | – |
| 7 | 30 |  | 443537 | 133939 | `B_RUN_DRIBBLE_PASS_BACK_2` |  | 1 | 1 | – | – |
| 7 | 31 |  | 443549 | 133943 | `B_RUN_DRIBBLE_PASS_LEFT_2` |  | 1 | 1 | 2 | – |
| 7 | 32 |  | 44355B | 133948 | `B_RUN_DRIBBLE_PASS_RIGHT_2` |  | 1 | 1 | – | – |
| 7 | 33 |  | 44356D | 133948 | `B_RUN_DRIBBLE_PASS_RIGHT_2` |  | 1 | 1 | – | – |
| 7 | 34 |  | 44357F | 133935 | `B_RUN_ONETOUCHPASS_FRONT_1` |  | 1 | 1 | – | – |
| 7 | 35 |  | 443591 | 133939 | `B_RUN_DRIBBLE_PASS_BACK_2` |  | 1 | 1 | – | – |
| 7 | 36 |  | 4435A0 | 133943 | `B_RUN_DRIBBLE_PASS_LEFT_2` |  | 1 | 1 | 2 | – |
| 7 | 37 |  | 4435AF | 133948 | `B_RUN_DRIBBLE_PASS_RIGHT_2` |  | 1 | 1 | – | – |
| 7 | 38 |  | 4435BE | 133951 | `N_STAND_SHORTPASSMISS_BACK_1` |  | 1 | 1 | – | – |
| 7 | 39 |  | 4435CD | 133954 | `N_STAND_SHORTPASSMISS_FRONT_1` |  | 1 | 1 | – | – |
| 7 | 40 |  | 4435DC | 133957 | `N_STAND_SHORTPASSMISS_LEFT_1` |  | 1 | 1 | – | – |
| 7 | 41 |  | 4435EB | 133960 | `N_STAND_SHORTPASSMISS_RIGHT_1` |  | 1 | 1 | – | – |
| 7 | 42 |  | 4435FA | 133963 | `N_STAND_3PALLEYOOP_JUMP_1` |  | 1 | 1 | – | – |
| 7 | 43 |  | 443609 | 133966 | `N_RUN_LONGPASS_BACK_1` |  | 1 | 1 | – | – |
| 9 | 1 |  | 442659 | 133977 | `B_STAND_PASS_CHEST_1` |  | 1 | 1 | – | – |
| 9 | 2 |  | 44266B | 133977 | `B_STAND_PASS_CHEST_1` |  | 1 | 1 | – | – |
| 9 | 3 |  | 44267D | 133981 | `B_STAND_PASS_OVERHEAD_RIGHT_1` |  | 1 | 1 | – | – |
| 9 | 4 |  | 44268F | 133981 | `B_STAND_PASS_OVERHEAD_RIGHT_1` |  | 1 | 1 | – | – |
| 9 | 5 |  | 4426A1 | 133984 | `B_STAND_HOLD_PASS_FAKE_1` |  | – | – | – | – |
| 9 | 6 |  | 4426B3 | 133987 | `B_STAND_NOLOOKPASS_LEFT_RIGHT_1` |  | 1 | 1 | – | – |
| 9 | 7 |  | 4426C5 | 133990 | `B_STAND_NOLOOKPASS_RIGHT_RIGHT_1` |  | 1 | 1 | – | – |
| 9 | 8 |  | 4426D7 | 133993 | `B_STAND_NOLOOKPASS_BACK_RIGHT_1` |  | 1 | 1 | – | – |
| 9 | 9 |  | 4426E9 | 133996 | `B_STAND_ALLYOOP_PASS_1` |  | – | – | – | – |
| 9 | 10 |  | 4426FB | 133999 | `B_STAND_ALLYOOP2_PASS_1` |  | – | – | – | – |
| 9 | 11 |  | 44270D | 134002 | `B_RUN_DRIVEIN_PASS_FRONT_1` |  | 1 | 1 | – | – |
| 9 | 12 |  | 44271F | 134005 | `B_RUN_DRIVEIN_PASS_BACK_1` |  | 1 | 1 | – | – |
| 9 | 13 |  | 442731 | 134008 | `B_RUN_DRIVEIN_PASS_LEFT_1` |  | 1 | 1 | – | – |
| 9 | 14 |  | 442743 | 134011 | `B_RUN_DRIVEIN_PASS_RIGHT_1` |  | 1 | 1 | 2 | – |
| 9 | 15 |  | 442755 | 134014 | `B_STAND_LAYUP_PASS_FRONT_1` |  | 1 | 1 | – | – |
| 9 | 16 |  | 442767 | 134017 | `B_STAND_LAYUP_PASS_BACK_1` |  | 1 | 1 | – | – |
| 9 | 17 |  | 442779 | 134020 | `B_STAND_LAYUP_PASS_LEFT_1` |  | 1 | 1 | – | – |
| 9 | 18 |  | 44278B | 134023 | `B_STAND_LAYUP_PASS_RIGHT_1` |  | 1 | 1 | – | – |
| 9 | 19 |  | 44279D | 134026 | `B_RUN_DRIVEIN_PASS_FRONT_2` |  | – | – | – | – |
| 9 | 20 |  | 4427AF | 134029 | `B_RUN_DRIVEIN_PASS_BACK_2` |  | – | – | – | – |
| 9 | 21 |  | 4427C1 | 134032 | `B_RUN_DRIVEIN_PASS_LEFT_2` |  | – | – | – | – |
| 9 | 22 |  | 4427D3 | 134035 | `B_RUN_DRIVEIN_PASS_RIGHT_2` |  | – | – | – | – |
| 9 | 23 |  | 4427E5 | 134038 | `B_STAND_LAYUP_PASS_FRONT_2` |  | – | – | – | – |
| 9 | 24 |  | 4427F7 | 134041 | `B_STAND_LAYUP_PASS_BACK_2` |  | – | – | – | – |
| 9 | 25 |  | 442809 | 134044 | `B_STAND_LAYUP_PASS_LEFT_2` |  | – | – | – | – |
| 9 | 26 |  | 44281B | 134047 | `B_STAND_LAYUP_PASS_RIGHT_2` |  | – | – | – | – |
| 9 | 27 |  | 44282D | 134050 | `B_RUN_DRIVEIN_PASS_FRONT_3` |  | 1 | 1 | – | – |
| 9 | 28 |  | 44283F | 134053 | `B_RUN_DRIVEIN_PASS_BACK_3` |  | 1 | 1 | – | – |
| 9 | 29 |  | 442851 | 134056 | `B_RUN_DRIVEIN_PASS_LEFT_3` |  | 1 | 1 | – | – |
| 9 | 30 |  | 442863 | 134059 | `B_RUN_DRIVEIN_PASS_RIGHT_3` |  | 1 | 1 | – | – |
| 9 | 31 |  | 442875 | 134062 | `B_STAND_LAYUP_PASS_FRONT_3` |  | – | – | – | – |
| 9 | 32 |  | 442887 | 134065 | `B_STAND_LAYUP_PASS_BACK_3` |  | – | – | – | – |
| 9 | 33 |  | 442899 | 134068 | `B_STAND_LAYUP_PASS_LEFT_3` |  | – | – | – | – |
| 9 | 34 |  | 4428AB | 134071 | `B_STAND_LAYUP_PASS_RIGHT_3` |  | – | – | – | – |
| 9 | 35 |  | 4428BD | 134075 | `B_STAND_PASS_CHEST_2` |  | 1 | 1 | – | – |
| 9 | 36 |  | 4428CF | 134075 | `B_STAND_PASS_CHEST_2` |  | 1 | 1 | – | – |
| 9 | 37 |  | 4428E1 | 134083 | `B_STAND_PASS_OVERHEAD_RIGHT_2` |  | 1 | 1 | 2 | – |
| 9 | 38 |  | 4428E1 | 134083 | `B_STAND_PASS_OVERHEAD_RIGHT_2` |  | 1 | 1 | 2 | – |
| 9 | 39 |  | 4428E1 | 134083 | `B_STAND_PASS_OVERHEAD_RIGHT_2` |  | 1 | 1 | 2 | – |
| 9 | 40 |  | 4428E1 | 134083 | `B_STAND_PASS_OVERHEAD_RIGHT_2` |  | 1 | 1 | 2 | – |
| 9 | 41 |  | 4428E1 | 134083 | `B_STAND_PASS_OVERHEAD_RIGHT_2` |  | 1 | 1 | 2 | – |
| 9 | 42 |  | 4428F3 | 134083 | `B_STAND_PASS_OVERHEAD_RIGHT_2` |  | 1 | 1 | 2 | – |
| 9 | 43 |  | 442905 | 134086 | `B_STAND_NOLOOKPASS_LEFT_RIGHT_2` |  | 1 | 1 | – | – |
| 9 | 44 |  | 442917 | 134089 | `B_STAND_NOLOOKPASS_RIGHT_RIGHT_2` |  | 1 | 1 | – | – |
| 9 | 45 |  | 442929 | 134092 | `B_STAND_NOLOOKPASS_BACK_RIGHT_2` |  | 1 | 1 | – | – |
| 9 | 46 |  | 44293B | 134095 | `B_CLOSEUP_SHOT_PASS_LEFT_1` |  | 1 | 1 | – | – |
| 9 | 47 |  | 44294D | 134098 | `B_CLOSEUP_SHOT_PASS_RIGHT_1` |  | 1 | 1 | – | – |
| 9 | 48 |  | 44295F | 134101 | `B_CLOSEUP_SHOT_PASS_FRONT_1` |  | 1 | 1 | – | – |
| 9 | 49 |  | 442971 | 134104 | `B_CLOSEUP_SHOT_PASS_BACK_1` |  | 1 | 1 | – | – |
| 9 | 50 |  | 442983 | 134107 | `B_STAND_3SECOND_PASS_1` |  | 1 | 1 | – | – |
| 9 | 51 |  | 442995 | 134110 | `B_RUN_DRIBBLE_PASS_BACK_1` |  | 1 | 1 | 2 | – |
| 9 | 52 |  | 4429A7 | 134113 | `B_RUN_DRIBBLE_PASS_BACK_O_1` |  | 1 | 1 | – | – |
| 9 | 53 |  | 4429B9 | 134116 | `B_RUN_DRIBBLE_PASS_FRONT_1` |  | 1 | 1 | – | – |
| 9 | 54 |  | 4429CB | 134119 | `B_RUN_DRIBBLE_PASS_FRONT_O_1` |  | 1 | 1 | – | – |
| 9 | 55 |  | 4429DD | 134122 | `B_RUN_DRIBBLE_PASS_LEFT_1` |  | 1 | 1 | – | – |
| 9 | 56 |  | 4429EF | 134125 | `B_RUN_DRIBBLE_PASS_LEFT_O_1` |  | 1 | 1 | – | – |
| 9 | 57 |  | 442A01 | 134128 | `B_RUN_DRIBBLE_PASS_RIGHT_1` |  | 1 | 1 | – | – |
| 9 | 58 |  | 442A13 | 134131 | `B_RUN_DRIBBLE_PASS_RIGHT_O_1` |  | 1 | 1 | – | – |
| 9 | 59 |  | 442A25 | 135810 | `B_RUN_ALLEYOOP_PASS_1` |  | 1 | 1 | 2 | – |
| 9 | 60 |  | 442A37 | 134138 | `B_STAND_ALLEYOOP_PASS_1` |  | 1 | 1 | – | – |
| 9 | 61 |  | 442A49 | 134141 | `B_RUN_DRIVEIN_HOOKUP_RIGHT_1` |  | 1 | 1 | 2 | – |
| 9 | 62 |  | 442A5B | 134144 | `B_STAND_LAYUP_HOOKUP_1` |  | 1 | 1 | – | – |
| 9 | 63 |  | 442A6D | 135810 | `B_RUN_ALLEYOOP_PASS_1` |  | 1 | 1 | 2 | – |
| 9 | 64 |  | 442A7F | 134138 | `B_STAND_ALLEYOOP_PASS_1` |  | 1 | 1 | – | – |
| 9 | 65 |  | 442A91 | 134151 | `B_STAND_PASS_LONG_1` |  | 1 | 1 | – | – |
| 9 | 66 |  | 442A91 | 134151 | `B_STAND_PASS_LONG_1` |  | 1 | 1 | – | – |
| 9 | 67 |  | 442A91 | 134151 | `B_STAND_PASS_LONG_1` |  | 1 | 1 | – | – |
| 9 | 68 |  | 442A91 | 134151 | `B_STAND_PASS_LONG_1` |  | 1 | 1 | – | – |
| 9 | 69 |  | 442A91 | 134151 | `B_STAND_PASS_LONG_1` |  | 1 | 1 | – | – |
| 9 | 70 |  | 442AA3 | 134154 | `B_STAND_JUMPPASS_RIGHT_1` |  | 1 | 1 | – | – |
| 9 | 71 |  | 442AB5 | 134157 | `B_STAND_JUMPSHOT_PASS_FRONT` |  | 1 | 1 | – | – |
| 9 | 72 |  | 442AC7 | 134160 | `B_STAND_JUMPSHOT_PASS_BACK` |  | 1 | 1 | – | – |
| 9 | 73 |  | 442AD9 | 134163 | `B_STAND_JUMPSHOT_PASS_LEFT` |  | 1 | 1 | 2 | – |
| 9 | 74 |  | 442AEB | 134166 | `B_STAND_JUMPSHOT_PASS_RIGHT` |  | 1 | 1 | – | – |
| 9 | 75 |  | 442AFD | 134169 | `B_BACKDOWN_PASS_FRONT_1` |  | 1 | 1 | 2 | – |
| 9 | 76 |  | 442B0F | 134172 | `B_BACKDOWN_PASS_BACK_1` |  | 1 | 1 | – | – |
| 9 | 77 |  | 442B21 | 134175 | `B_BACKDOWN_PASS_LEFT_1` |  | 1 | 1 | – | – |
| 9 | 78 |  | 442B33 | 134178 | `B_BACKDOWN_PASS_RIGHT_1` |  | 1 | 1 | – | – |
| 9 | 79 |  | 442B45 | 134182 | `B_RUN_ONETOUCHPASS_FRONT_2` |  | 1 | 1 | – | – |
| 9 | 80 |  | 442B57 | 134186 | `B_RUN_DRIBBLE_PASS_BACK_3` |  | 1 | 1 | – | – |
| 9 | 81 |  | 442B69 | 134190 | `B_RUN_DRIBBLE_PASS_LEFT_3` |  | 1 | 1 | – | – |
| 9 | 82 |  | 442B7B | 134194 | `B_RUN_DRIBBLE_PASS_RIGHT_3` |  | 1 | 1 | – | – |
| 9 | 83 |  | 442B8D | 134182 | `B_RUN_ONETOUCHPASS_FRONT_2` |  | 1 | 1 | – | – |
| 9 | 84 |  | 442B9F | 134186 | `B_RUN_DRIBBLE_PASS_BACK_3` |  | 1 | 1 | – | – |
| 9 | 85 |  | 442BB1 | 134190 | `B_RUN_DRIBBLE_PASS_LEFT_3` |  | 1 | 1 | – | – |
| 9 | 86 |  | 442BC3 | 134194 | `B_RUN_DRIBBLE_PASS_RIGHT_3` |  | 1 | 1 | – | – |
| 9 | 87 |  | 442BD5 | 134197 | `B_STAND_PIVOTPASS_BACK_1` |  | 1 | 1 | – | – |
| 9 | 88 |  | 442BE7 | 134200 | `B_STAND_PIVOTPASS_FRONT_1` |  | 1 | 1 | – | – |
| 9 | 89 |  | 442BF9 | 134203 | `B_STAND_PIVOTPASS_LEFT_1` |  | 1 | 1 | – | – |
| 9 | 90 |  | 442C0B | 134206 | `B_STAND_PIVOTPASS_RIGHT_1` |  | 1 | 1 | 2 | – |
| 9 | 91 |  | 442C1D | 134209 | `B_STAND_PASS_CHEST_3` |  | 1 | 1 | 2 | – |
| 9 | 92 |  | 442C2F | 134212 | `B_STAND_3PALLEYOOP_PASS_1` |  | 1 | 1 | 2 | – |
| 9 | 93 |  | 442C41 | 134215 | `B_CLOSEUP_SHOT_PASS_BACK_2` |  | 1 | 1 | – | – |
| 9 | 94 |  | 442C53 | 134218 | `B_CLOSEUP_SHOT_PASS_FRONT_2` |  | 1 | 1 | – | – |
| 9 | 95 |  | 442C65 | 134221 | `B_CLOSEUP_SHOT_PASS_LEFT_2` |  | 1 | 1 | – | – |
| 9 | 96 |  | 442C77 | 134224 | `B_CLOSEUP_SHOT_PASS_RIGHT_2` |  | 1 | 1 | – | – |
| 9 | 97 |  | 442C89 | 134227 | `B_RUN_DRIBBLE_PASS_BACK_4` |  | 1 | 1 | – | – |
| 9 | 98 |  | 442C9B | 134230 | `B_RUN_DRIBBLE_PASS_BACK_5` |  | 1 | 1 | – | – |
| 9 | 99 |  | 442CAD | 134234 | `B_RUN_DRIBBLE_PASS_FRONT_4` |  | 1 | 1 | – | – |
| 9 | 100 |  | 442CBF | 134234 | `B_RUN_DRIBBLE_PASS_FRONT_4` |  | 1 | 1 | – | – |
| 9 | 101 |  | 442CD1 | 134237 | `B_RUN_DRIBBLE_PASS_FRONT_5` |  | 1 | 1 | – | – |
| 9 | 102 |  | 442CE3 | 134240 | `B_RUN_DRIBBLE_PASS_LEFT_4` |  | 1 | 1 | – | – |
| 9 | 103 |  | 442CF5 | 134243 | `B_RUN_DRIBBLE_PASS_LEFT_5` |  | 1 | 1 | – | – |
| 9 | 104 |  | 442D07 | 134246 | `B_RUN_DRIBBLE_PASS_RIGHT_4` |  | 1 | 1 | – | – |
| 9 | 105 |  | 442D19 | 134249 | `B_RUN_DRIBBLE_PASS_RIGHT_5` |  | 1 | 1 | – | – |
| 9 | 106 |  | 442D2B | 134252 | `B_RUN_DRIVEIN_PASS_FRONT_4` |  | 1 | 1 | – | – |
| 9 | 107 |  | 442D3D | 134255 | `B_RUN_DRIVEIN_PASS_BACK_4` |  | 1 | 1 | – | – |
| 9 | 108 |  | 442D4F | 134258 | `B_RUN_DRIVEIN_PASS_LEFT_4` |  | 1 | 1 | – | – |
| 9 | 109 |  | 442D61 | 134261 | `B_RUN_DRIVEIN_PASS_RIGHT_4` |  | 1 | 1 | – | – |
| 9 | 110 |  | 442D73 | 134264 | `B_RUN_DRIVEIN_PASS_FRONT_5` |  | 1 | 1 | – | – |
| 9 | 111 |  | 442D85 | 134267 | `B_RUN_DRIVEIN_PASS_BACK_5` |  | 1 | 1 | – | – |
| 9 | 112 |  | 442D97 | 134270 | `B_RUN_DRIVEIN_PASS_LEFT_5` |  | 1 | 1 | – | – |
| 9 | 113 |  | 442DA9 | 134273 | `B_RUN_DRIVEIN_PASS_RIGHT_5` |  | 1 | 1 | – | – |
| 9 | 114 |  | 442DBB | 134276 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_FRONT_1` |  | – | – | – | – |
| 9 | 115 |  | 442DCD | 134279 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_BACK_1` |  | – | – | – | – |
| 9 | 116 |  | 442DF1 | 134282 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_LEFT_1` |  | – | – | – | – |
| 9 | 117 |  | 442DDF | 134285 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_RIGHT_1` |  | – | – | – | – |
| 9 | 118 |  | 442E03 | 134288 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_FRONT_2` |  | – | – | – | – |
| 9 | 119 |  | 442E15 | 134291 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_BACK_2` |  | – | – | – | – |
| 9 | 120 |  | 442E39 | 134294 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_LEFT_2` |  | – | – | – | – |
| 9 | 121 |  | 442E27 | 134297 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_RIGHT_2` |  | – | – | – | – |
| 9 | 122 |  | 442E4B | 134300 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_FRONT_3` |  | 1 | 1 | – | – |
| 9 | 123 |  | 442E5D | 134303 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_BACK_3` |  | 1 | 1 | – | – |
| 9 | 124 |  | 442E81 | 134306 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_LEFT_3` |  | 1 | 1 | – | – |
| 9 | 125 |  | 442E6F | 134309 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_RIGHT_3` |  | 1 | 1 | – | – |
| 9 | 126 |  | 442E93 | 134312 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_FRONT_4` |  | 1 | 1 | – | – |
| 9 | 127 |  | 442EA5 | 134315 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_BACK_4` |  | 1 | 1 | – | – |
| 9 | 128 |  | 442EC9 | 134318 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_LEFT_4` |  | 1 | 1 | – | – |
| 9 | 129 |  | 442EB7 | 134321 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_RIGHT_4` |  | 1 | 1 | – | – |
| 9 | 130 |  | 442EDB | 134324 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_FRONT_5` |  | – | – | – | – |
| 9 | 131 |  | 442EED | 134327 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_BACK_5` |  | – | – | – | – |
| 9 | 132 |  | 442F11 | 134330 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_LEFT_5` |  | – | – | – | – |
| 9 | 133 |  | 442EFF | 134333 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_RIGHT_5` |  | – | – | – | – |
| 9 | 134 |  | 442F23 | 134336 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_FRONT_6` |  | – | – | – | – |
| 9 | 135 |  | 442F35 | 134339 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_BACK_6` |  | – | – | – | – |
| 9 | 136 |  | 442F59 | 134342 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_LEFT_6` |  | – | – | – | – |
| 9 | 137 |  | 442F47 | 134345 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_RIGHT_6` |  | – | – | – | – |
| 9 | 138 |  | 442F6B | 134348 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_FRONT_7` |  | 1 | 1 | – | – |
| 9 | 139 |  | 442F7D | 134351 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_BACK_7` |  | 1 | 1 | – | – |
| 9 | 140 |  | 442FA1 | 134354 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_LEFT_7` |  | 1 | 1 | – | – |
| 9 | 141 |  | 442F8F | 134357 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_RIGHT_7` |  | 1 | 1 | – | – |
| 9 | 142 |  | 442FB3 | 134360 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_FRONT_8` |  | 1 | 1 | – | – |
| 9 | 143 |  | 442FC5 | 134363 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_BACK_8` |  | 1 | 1 | – | – |
| 9 | 144 |  | 442FE9 | 134366 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_LEFT_8` |  | 1 | 1 | – | – |
| 9 | 145 |  | 442FD7 | 134369 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_RIGHT_8` |  | 1 | 1 | – | – |
| 9 | 146 |  | 442FFB | 134372 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_FRONT_9` |  | – | – | – | – |
| 9 | 147 |  | 44300D | 134375 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_BACK_9` |  | – | – | – | – |
| 9 | 148 |  | 443031 | 134378 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_LEFT_9` |  | – | – | – | – |
| 9 | 149 |  | 44301F | 134381 | `B_DRIVEIN_DRIBBLE_LEFT_PASS_RIGHT_9` |  | – | – | – | – |
| 9 | 150 |  | 443043 | 134384 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_FRONT_1` |  | – | – | – | – |
| 9 | 151 |  | 443055 | 134387 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_BACK_1` |  | – | – | – | – |
| 9 | 152 |  | 443079 | 134390 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_LEFT_1` |  | – | – | – | – |
| 9 | 153 |  | 443067 | 134393 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_RIGHT_1` |  | – | – | – | – |
| 9 | 154 |  | 44308B | 134396 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_FRONT_2` |  | – | – | – | – |
| 9 | 155 |  | 44309D | 134399 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_BACK_2` |  | – | – | – | – |
| 9 | 156 |  | 4430C1 | 134402 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_LEFT_2` |  | – | – | – | – |
| 9 | 157 |  | 4430AF | 134405 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_RIGHT_2` |  | – | – | – | – |
| 9 | 158 |  | 4430D3 | 134408 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_FRONT_3` |  | 1 | 1 | – | – |
| 9 | 159 |  | 4430E5 | 134411 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_BACK_3` |  | 1 | 1 | – | – |
| 9 | 160 |  | 443109 | 134414 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_LEFT_3` |  | 1 | 1 | – | – |
| 9 | 161 |  | 4430F7 | 134417 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_RIGHT_3` |  | 1 | 1 | – | – |
| 9 | 162 |  | 44311B | 134420 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_FRONT_4` |  | 1 | 1 | – | – |
| 9 | 163 |  | 44312D | 134423 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_BACK_4` |  | 1 | 1 | – | – |
| 9 | 164 |  | 443151 | 134426 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_LEFT_4` |  | 1 | 1 | – | – |
| 9 | 165 |  | 44313F | 134429 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_RIGHT_4` |  | 1 | 1 | – | – |
| 9 | 166 |  | 443163 | 134432 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_FRONT_5` |  | – | – | – | – |
| 9 | 167 |  | 443175 | 134435 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_BACK_5` |  | – | – | – | – |
| 9 | 168 |  | 443199 | 134438 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_LEFT_5` |  | – | – | – | – |
| 9 | 169 |  | 443187 | 134441 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_RIGHT_5` |  | – | – | – | – |
| 9 | 170 |  | 4431AB | 134444 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_FRONT_6` |  | – | – | – | – |
| 9 | 171 |  | 4431BD | 134447 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_BACK_6` |  | – | – | – | – |
| 9 | 172 |  | 4431E1 | 134450 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_LEFT_6` |  | – | – | – | – |
| 9 | 173 |  | 4431CF | 134453 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_RIGHT_6` |  | – | – | – | – |
| 9 | 174 |  | 4431F3 | 134456 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_FRONT_7` |  | 1 | 1 | – | – |
| 9 | 175 |  | 443205 | 134459 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_BACK_7` |  | 1 | 1 | – | – |
| 9 | 176 |  | 443229 | 134462 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_LEFT_7` |  | 1 | 1 | – | – |
| 9 | 177 |  | 443217 | 134465 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_RIGHT_7` |  | 1 | 1 | – | – |
| 9 | 178 |  | 44323B | 134468 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_FRONT_8` |  | 1 | 1 | – | – |
| 9 | 179 |  | 44324D | 134471 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_BACK_8` |  | 1 | 1 | – | – |
| 9 | 180 |  | 443271 | 134474 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_LEFT_8` |  | 1 | 1 | – | – |
| 9 | 181 |  | 44325F | 134477 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_RIGHT_8` |  | 1 | 1 | – | – |
| 9 | 182 |  | 443280 | 134480 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_FRONT_9` |  | – | – | – | – |
| 9 | 183 |  | 44328F | 134483 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_BACK_9` |  | – | – | – | – |
| 9 | 184 |  | 4432AD | 134486 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_LEFT_9` |  | – | – | – | – |
| 9 | 185 |  | 44329E | 134489 | `B_DRIVEIN_DRIBBLE_RIGHT_PASS_RIGHT_9` |  | – | – | – | – |
| 9 | 186 |  | 4432BC | 134493 | `N_DIVECATCH_DIVE_PASS_FRONT_2` |  | 1 | 1 | 2 | – |
| 9 | 187 |  | 4432CB | 134497 | `N_DIVECATCH_DIVE_PASS_BACK_2` |  | 1 | 1 | – | – |
| 9 | 188 |  | 4432DA | 134501 | `N_DIVECATCH_DIVE_PASS_LEFT_2` |  | 1 | 1 | – | – |
| 9 | 189 |  | 4432E9 | 134505 | `N_DIVECATCH_DIVE_PASS_RIGHT_2` |  | 1 | 1 | – | – |
| 9 | 190 |  | 4432BC | 134493 | `N_DIVECATCH_DIVE_PASS_FRONT_2` |  | 1 | 1 | 2 | – |
| 9 | 191 |  | 4432CB | 134497 | `N_DIVECATCH_DIVE_PASS_BACK_2` |  | 1 | 1 | – | – |
| 9 | 192 |  | 4432DA | 134501 | `N_DIVECATCH_DIVE_PASS_LEFT_2` |  | 1 | 1 | – | – |
| 9 | 193 |  | 4432E9 | 134505 | `N_DIVECATCH_DIVE_PASS_RIGHT_2` |  | 1 | 1 | – | – |
| 11 | 1 |  | 4407FF | 134515 | `B_STAND_JUMPSHOT_SHORT_1` | 0 | 1 | 1 | – | – |
| 11 | 2 |  | 440826 | 134520 | `B_STAND_JUMPSHOT_FAKE_1` |  | 2 | 2 | – | – |
| 11 | 3 |  | 440838 | 134523 | `B_STAND_3SECOND_SHOOT_1` | 0 | 1 | 1 | – | – |
| 11 | 5 |  | 44085F | 134528 | `B_RUN_DRIVEIN_LAYUP_RIGHT_1` |  | 1 | 1 | – | – |
| 11 | 6 |  | 440871 | 134531 | `B_RUN_DRIVEIN_DUNK_RIGHT_1` | 1 | 1 | 1 | – | – |
| 11 | 7 |  | 440898 | 134536 | `B_RUN_DRIVEIN_DUNK_RIGHT_2` | 1 | 1 | 1 | – | – |
| 11 | 8 |  | 4408BF | 134541 | `B_RUN_DRIVEIN_DUNK_RIGHT_3` | 1 | 1 | 1 | 2 | – |
| 11 | 9 |  | 4408E6 | 134546 | `B_RUN_DRIVEIN_DUNK_RIGHT_4` | 1 | 1 | 1 | – | – |
| 11 | 10 |  | 44090D | 134551 | `B_STAND_SETSHOOT_1` | 0 | 1 | 1 | – | – |
| 11 | 11 |  | 440934 | 134556 | `B_STAND_DUNK_TWO_1` | 1 | 1 | 1 | – | – |
| 11 | 12 |  | 4409A9 | 134561 | `B_STAND_UNDER_LAYUP_LEFT_1` | 0 | 1 | 1 | – | – |
| 11 | 13 |  | 4409D0 | 134566 | `B_STAND_UNDER_LAYUP_RIGHT_1` | 0 | 1 | 1 | – | – |
| 11 | 14 |  | 4409F7 | 134571 | `B_STAND_JUMPSHOT_MOVING_LEFT` | 0 | 1 | 1 | – | – |
| 11 | 15 |  | 440A1E | 134576 | `B_STAND_JUMPSHOT_MOVING_RIGHT` | 0 | 1 | 1 | – | – |
| 11 | 16 |  | 440A45 | 134581 | `B_STAND_SETSHOOT_FAKE_1` | 0 | 1 | 1 | – | – |
| 11 | 17 |  | 440A93 | 134586 | `B_STAND_LAYUP_1` | 2 | 1 | 1 | – | – |
| 11 | 18 |  | 44095B | 134591 | `B_STAND_DUNK_TWO_2` | 1 | 1 | 1 | 2 | – |
| 11 | 19 |  | 440982 | 134596 | `B_STAND_DUNK_TWO_3` | 1 | 1 | 1 | – | – |
| 11 | 20 |  | 440A6C | 134601 | `B_CLOSEUP_SHOT_1` | 0 | 1 | 1 | – | – |
| 11 | 21 |  | 440ABA | 134606 | `B_RUN_DRIVEIN_DUNK_RIGHT_5` | 1 | – | – | – | – |
| 11 | 22 |  | 440AE1 | 134611 | `B_RUN_DRIVEIN_DUNK_RIGHT_6` | 1 | 1 | 1 | – | – |
| 11 | 23 |  | 440B08 | 134616 | `B_RUN_DRIVEIN_DUNK_RIGHT_7` | 1 | 1 | 1 | – | – |
| 11 | 24 |  | 440B2F | 134621 | `B_RUN_DRIVEIN_DUNK_RIGHT_8` | 1 | 1 | 1 | – | – |
| 11 | 25 |  | 440B56 | 134626 | `B_RUN_DRIVEIN_LAYUP_RIGHT_2` |  | 1 | 1 | – | – |
| 11 | 26 |  | 440B68 | 134629 | `B_STAND_LAYUP_2` | 2 | 1 | 1 | – | – |
| 11 | 27 |  | 440B8F | 134634 | `B_STAND_SETSHOOT_2` | 0 | 1 | 1 | 2 | – |
| 11 | 28 |  | 440BB6 | 134639 | `B_STAND_SETSHOOT_FAKE_2` | 0 | 1 | 1 | – | – |
| 11 | 29 |  | 440C2B | 134644 | `B_STAND_DUNK_TWO_4` | 2 | 1 | 1 | 2 | – |
| 11 | 30 |  | 440C52 | 134649 | `B_STAND_DUNK_TWO_5` | 2 | 1 | 1 | 2 | – |
| 11 | 31 |  | 440C79 | 134654 | `B_RUN_DRIVEIN_DUNK_RIGHT_3` | 2 | 1 | 1 | 2 | – |
| 11 | 32 |  | 440CA0 | 134659 | `B_STAND_DUNK_TWO_6` | 2 | 1 | 1 | 2 | – |
| 11 | 33 |  | 440BDD | 134664 | `B_STAND_JUMPSHOT_SHORT_2` | 0 | 1 | 1 | 2 | – |
| 11 | 34 |  | 440C04 | 134669 | `B_STAND_JUMPSHOT_FAKE_2` | 0 | 2 | 2 | – | – |
| 11 | 35 |  | 440CC7 | 134674 | `B_STAND_LAYUP_4` | 2 | 1 | 1 | 2 | – |
| 11 | 36 |  | 440CEE | 134679 | `B_STAND_LAYUP_3` | 2 | 1 | 1 | 2 | – |
| 11 | 37 |  | 440D15 | 134684 | `B_STAND_JUMPSHOT_SHORT_5` | 0 | 1 | 1 | 2 | – |
| 11 | 38 |  | 440D3C | 134689 | `B_STAND_JUMPSHOT_FAKE_5` | 0 | 2 | 2 | – | – |
| 11 | 39 |  | 440D63 | 134694 | `B_STAND_DUNK_TWO_10` | 2 | 1 | 1 | 2 | – |
| 11 | 40 |  | 440D8A | 134699 | `B_RUN_DRIVEIN_DUNK_RIGHT_13` | 2 | 1 | 1 | 2 | – |
| 11 | 41 |  | 440DB1 | 134704 | `B_STAND_DUNK_TWO_8` | 2 | 1 | 1 | 2 | – |
| 11 | 42 |  | 440E4D | 134710 | `B_STAND_JUMPSHOT_SHORT_4` | 0 | 1 | 1 | 2 | – |
| 11 | 43 |  | 440E74 | 134716 | `B_STAND_JUMPSHOT_FAKE_4` | 0 | 2 | 2 | – | – |
| 11 | 44 |  | 440DD8 | 134721 | `B_STAND_DUNK_TWO_7` | 2 | 1 | 1 | 2 | – |
| 11 | 45 |  | 440DFF | 134726 | `B_RUN_DRIVEIN_DUNK_RIGHT_12` | 1 | 1 | 1 | 2 | – |
| 11 | 46 |  | 440E26 | 134731 | `B_CLOSEUP_SHOT_3` | 0 | 1 | 1 | 2 | – |
| 11 | 47 |  | 440E9B | 134736 | `B_STAND_JUMPSHOT_SHORT_6` | 0 | 1 | 1 | 2 | – |
| 11 | 48 |  | 440EC2 | 134741 | `B_STAND_JUMPSHOT_FAKE_6` | 0 | 2 | 2 | – | – |
| 11 | 49 |  | 440EE9 | 134710 | `B_STAND_JUMPSHOT_SHORT_4` | 0 | 1 | 1 | 2 | – |
| 11 | 50 |  | 440F10 | 134716 | `B_STAND_JUMPSHOT_FAKE_4` | 0 | 2 | 2 | – | – |
| 11 | 51 |  | 440F37 | 134746 | `B_STAND_JUMPSHOT_SHORT_7` | 0 | 1 | 1 | 2 | – |
| 11 | 52 |  | 440F5E | 134751 | `B_STAND_JUMPSHOT_FAKE_7` | 0 | 2 | 2 | – | – |
| 11 | 53 |  | 440F85 | 134756 | `B_RUN_ALLEYOOP_DUNK_SHORT_1` | 1 | 1 | – | – | – |
| 11 | 54 |  | 440FAC | 134761 | `B_RUN_ALLEYOOP_SHOT_SHORT_1` | 2 | 1 | – | – | – |
| 11 | 55 |  | 440FD3 | 134766 | `B_RUN_ALLEYOOP_DUNK_LONG_1` | 1 | 1 | 1 | – | – |
| 11 | 56 |  | 440FFA | 134771 | `B_RUN_ALLEYOOP_SHOT_LONG_1` | 2 | 1 | 1 | – | – |
| 11 | 57 |  | 441021 | 134776 | `B_STAND_TSHOT_SHORT_1` | 0 | 1 | 1 | – | – |
| 11 | 58 |  | 441048 | 134781 | `B_STAND_TSHOT_SHORT_FAKE_1` | 0 | 1 | 1 | – | – |
| 11 | 59 |  | 441096 | 134786 | `B_STAND_DUNK_TWO_11` | 1 | 1 | 1 | 2 | – |
| 11 | 60 |  | 4410BD | 134792 | `B_STAND_JUMPSHOT_FAKE_10` | 0 | 2 | 2 | – | – |
| 11 | 61 |  | 4410E4 | 134798 | `B_STAND_JUMPSHOT_SHORT_10` | 0 | 1 | 1 | 2 | – |
| 11 | 62 |  | 44110B | 134803 | `B_STAND_JUMPSHOT_FAKE_8` | 0 | 2 | 2 | – | – |
| 11 | 63 |  | 441132 | 134808 | `B_STAND_JUMPSHOT_SHORT_8` | 0 | 1 | 1 | 2 | – |
| 11 | 64 |  | 44106F | 134813 | `B_RUN_ALLEYOOP_DUNK_LONG_2` | 1 | 1 | 1 | 2 | – |
| 11 | 65 |  | 441159 | 134818 | `B_STAND_DUNK_TWO_13` | 1 | 1 | 1 | 2 | – |
| 11 | 66 |  | 441180 | 134823 | `B_STAND_LAYUP_6` | 2 | 1 | 1 | 2 | – |
| 11 | 67 |  | 4411A7 | 134828 | `B_STAND_DUNK_TWO_16` | 1 | 1 | 1 | 2 | – |
| 11 | 68 |  | 4411CE | 134833 | `B_RUN_DRIVEIN_DUNK_RIGHT_9` | 1 | 1 | 1 | 2 | – |
| 11 | 69 |  | 4411F5 | 134838 | `B_STAND_JUMPSHOT_SHORT_11` | 0 | 1 | 1 | 2 | – |
| 11 | 70 |  | 44121C | 134843 | `B_STAND_JUMPSHOT_FAKE_11` | 0 | 2 | 2 | – | – |
| 11 | 71 |  | 441243 | 134848 | `B_STAND_JUMPSHOT_SHORT_3` | 0 | 1 | 1 | 2 | – |
| 11 | 72 |  | 44126A | 134853 | `B_STAND_JUMPSHOT_FAKE_1` | 0 | 2 | 2 | – | – |
| 11 | 73 |  | 441291 | 134858 | `B_DS_LEFT_P_S_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 74 |  | 4412A3 | 134861 | `B_DS_RIGHT_P_S_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 75 |  | 4412B5 | 134864 | `B_DS_LEFT_P_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 76 |  | 4412C7 | 134867 | `B_DS_LEFT_P_SHOOT_1` | 2 | 1 | 1 | 2 | – |
| 11 | 77 |  | 4412EE | 134872 | `B_PS_LEFT_P_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 78 |  | 441300 | 134875 | `B_PS_LEFT_P_SHOOT_1` |  | 1 | 1 | – | – |
| 11 | 79 |  | 441312 | 134878 | `B_DS_LEFT_P_TD_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 80 |  | 441324 | 134881 | `B_DS_LEFT_P_D_SHOOT_1` | 2 | 1 | 1 | – | – |
| 11 | 81 |  | 44134B | 134886 | `B_PS_LEFT_P_TD_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 82 |  | 44135D | 134889 | `B_PS_LEFT_P_D_SHOOT_1` |  | 1 | 1 | – | – |
| 11 | 83 |  | 44136F | 134892 | `B_DS_LEFT_P_TDR_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 84 |  | 441381 | 134895 | `B_PS_LEFT_P_TDR_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 85 |  | 441393 | 134898 | `B_DS_LEFT_P_D_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 86 |  | 4413A5 | 134901 | `B_PS_LEFT_P_D_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 87 |  | 4413B7 | 134904 | `B_DS_RIGHT_P_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 88 |  | 4413C9 | 134907 | `B_DS_RIGHT_P_SHOOT_1` | 2 | 1 | 1 | – | – |
| 11 | 89 |  | 4413F0 | 134912 | `B_PS_RIGHT_P_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 90 |  | 441402 | 134915 | `B_PS_RIGHT_P_SHOOT_1` |  | 1 | 1 | – | – |
| 11 | 91 |  | 441414 | 134918 | `B_DS_RIGHT_P_TD_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 92 |  | 441426 | 134921 | `B_DS_RIGHT_P_D_SHOOT_1` | 2 | 1 | 1 | – | – |
| 11 | 93 |  | 44144D | 134926 | `B_PS_RIGHT_P_TD_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 94 |  | 44145F | 134929 | `B_PS_RIGHT_P_D_SHOOT_1` |  | 1 | 1 | – | – |
| 11 | 95 |  | 441471 | 134932 | `B_DS_RIGHT_P_TDR_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 96 |  | 441483 | 134935 | `B_PS_RIGHT_P_TDR_FAKE_1` |  | 1 | 1 | – | – |
| 11 | 97 |  | 441495 | 134938 | `B_STAND_DUNK_TWO_12` | 1 | 1 | 1 | 2 | – |
| 11 | 98 |  | 4414BC | 134943 | `B_RUN_DRIVEIN_DUNK_RIGHT_17` | 1 | 1 | 1 | 2 | – |
| 11 | 99 |  | 4414E3 | 134948 | `B_RUN_DRIVEIN_DUNK_RIGHT_18` | 1 | 1 | 1 | 2 | – |
| 11 | 100 |  | 44150A | 134953 | `B_STAND_SETSHOOT_3` | 0 | 1 | 1 | 2 | – |
| 11 | 101 |  | 441531 | 134958 | `B_STAND_SETSHOOT_FAKE_3` | 0 | 1 | 1 | – | – |
| 11 | 102 |  | 441558 | 134963 | `B_STAND_JUMPSHOT_SHORT_12` | 0 | 1 | 1 | 2 | – |
| 11 | 103 |  | 44157F | 134968 | `B_STAND_JUMPSHOT_FAKE_12` | 0 | 2 | 2 | – | – |
| 11 | 104 |  | 4415A6 | 134973 | `B_STAND_LAYUP_7` | 2 | 1 | 1 | 2 | – |
| 11 | 105 |  | 4415CD | 134978 | `B_RUN_DRIVEIN_DUNK_RIGHT_19` | 1 | 1 | 1 | 2 | – |
| 11 | 106 |  | 4415F4 | 134983 | `B_STAND_DUNK_TWO_17` | 1 | 1 | 1 | 2 | – |
| 11 | 107 |  | 441642 | 134988 | `B_STAND_JUMPSHOT_SHORT_13` | 0 | 1 | 1 | 2 | – |
| 11 | 108 |  | 44161B | 134993 | `B_RUN_DRIVEIN_LAYUP_RIGHT_3` | 2 | 1 | 1 | 2 | – |
| 11 | 109 |  | 441669 | 134998 | `B_STAND_JUMPSHOT_FAKE_13` | 0 | 2 | 2 | – | – |
| 11 | 110 |  | 441690 | 135003 | `B_RUN_DRIVEIN_DUNK_RIGHT_20` | 1 | 1 | 1 | 2 | – |
| 11 | 111 |  | 4416B7 | 135008 | `B_RUN_DRIVEIN_DUNK_RIGHT_21` | 1 | 1 | 1 | 2 | – |
| 11 | 112 |  | 4416DE | 135013 | `B_RUN_DRIVEIN_LAYUP_RIGHT_4` | 2 | 1 | 1 | 2 | – |
| 11 | 113 |  | 441705 | 134798 | `B_STAND_JUMPSHOT_SHORT_10` | 0 | 1 | 1 | 2 | – |
| 11 | 114 |  | 44172C | 134792 | `B_STAND_JUMPSHOT_FAKE_10` | 0 | 2 | 2 | – | – |
| 11 | 115 |  | 441753 | 135018 | `B_LEFT_SPINMOVE_SHOT_1` | 0 | 1 | 1 | – | – |
| 11 | 116 |  | 44177A | 135023 | `B_RIGHT_SPINMOVE_SHOT_1` | 0 | 1 | 1 | 2 | – |
| 11 | 117 |  | 4417A1 | 135028 | `B_LEFT_DRIVEIN_SHOT_1` | 0 | 1 | 1 | – | – |
| 11 | 118 |  | 4417C8 | 135033 | `B_RIGHT_DRIVEIN_SHOT_1` | 0 | 1 | 1 | 2 | – |
| 11 | 119 |  | 4417EF | 135038 | `B_RUN_DRIVEIN_DUNK_RIGHT_22` | 1 | 1 | 1 | 2 | – |
| 11 | 120 |  | 441816 | 135043 | `B_STAND_JUMPSHOT_SHORT_14` | 0 | 1 | 1 | 2 | – |
| 11 | 121 |  | 44183D | 135048 | `B_STAND_JUMPSHOT_FAKE_14` | 0 | 2 | 2 | – | – |
| 11 | 122 |  | 441864 | 135053 | `B_DS_LEFT_P_CLUTCH_1` |  | 2 | 2 | 2 | – |
| 11 | 123 |  | 441876 | 135056 | `B_DS_LEFT_P_TD_CLUTCH_1` |  | – | – | – | – |
| 11 | 124 |  | 441888 | 135059 | `B_DS_LEFT_P_TDR_CLUTCH_1` |  | – | – | – | – |
| 11 | 125 |  | 44189A | 135062 | `B_DS_LEFT_P_D_CLUTCH_1` |  | 2 | 2 | – | – |
| 11 | 126 |  | 4418AC | 135065 | `B_DS_RIGHT_P_CLUTCH_1` |  | 2 | 2 | – | – |
| 11 | 127 |  | 4418BE | 135068 | `B_DS_RIGHT_P_TD_CLUTCH_1` |  | – | – | – | – |
| 11 | 128 |  | 4418D0 | 135071 | `B_RUN_DRIVEIN_DUNK_RIGHT_2_TRIPLECLUTCH_1` |  | 2 | 2 | 2 | – |
| 11 | 129 |  | 4418E2 | 135074 | `B_RUN_DRIVEIN_DUNK_RIGHT_2_TRIPLECLUTCH_2` |  | 2 | 2 | – | – |
| 11 | 130 | flag!=0 | 441902 | 135078 | `B_RUN_BEHINDDUNK_RIGHT_NEW_1` | 1 | 1 | 1 | – | – |
| 11 | 130 | flag=0 | 441911 | 135080 | `B_RUN_BEHINDDUNK_RIGHT_1` | 1 | 2 | 2 | 2 | – |
| 11 | 131 | flag!=0 | 441946 | 135086 | `B_RUN_BEHINDDUNK_LEFT_NEW_1` | 1 | 1 | 1 | – | – |
| 11 | 131 | flag=0 | 441955 | 135088 | `B_RUN_BEHINDDUNK_LEFT_1` | 1 | 2 | 2 | – | – |
| 11 | 132 |  | 44197C | 135093 | `B_RUN_DRIVEIN_LAYUP_RIGHT_6` | 2 | 2 | 2 | 2 | – |
| 11 | 133 |  | 4419A3 | 135098 | `B_DS_LEFT_P_CLUTCH_2` |  | 2 | 2 | – | – |
| 11 | 134 |  | 4419B5 | 135101 | `B_DS_LEFT_P_D_CLUTCH_2` |  | 2 | 2 | – | – |
| 11 | 135 |  | 4419C7 | 135104 | `B_DS_RIGHT_P_CLUTCH_2` |  | 2 | 2 | – | – |
| 11 | 136 |  | 4419D9 | 135107 | `B_RUN_DRIVEIN_DUNK_RIGHT_23` | 1 | 1 | 1 | 2 | – |
| 11 | 137 |  | 441A00 | 135112 | `B_RUN_DRIVEIN_LAYUP_RIGHT_7` | 0 | 1 | 1 | – | – |
| 11 | 138 |  | 441A27 | 135117 | `B_RUN_DRIVEIN_DUNK_RIGHT_26` | 1 | 1 | 1 | – | – |
| 11 | 139 |  | 441A4E | 135122 | `B_STAND_LAYUP_8` | 2 | 1 | 1 | – | – |
| 11 | 140 |  | 441A75 | 135127 | `B_STAND_DUNK_TWO_18` | 1 | 1 | 1 | – | – |
| 11 | 141 |  | 441A9C | 135132 | `B_RUN_DRIVEIN_LAYUP_RIGHT_8` | 0 | 1 | 1 | – | – |
| 11 | 142 |  | 441AC3 | 135137 | `B_STAND_3PALLEYOOP_SHORT_1` | 0 | 1 | 1 | – | – |
| 11 | 143 |  | 441AEA | 135142 | `B_BLOCKED_JUMPSHOT_SHORT_2` | 0 | 1 | 1 | – | – |
| 11 | 144 |  | 441B11 | 135147 | `B_RUN_DRIVEIN_DUNK_RIGHT_16_` | 1 | 1 | 1 | 2 | – |
| 11 | 145 |  | 441B38 | 135152 | `B_POWERDRIBBLE_SHOOT_RIGHT_1_` | 0 | 1 | 1 | – | – |
| 11 | 146 |  | 441B5F | 135157 | `B_POWERDRIBBLE_SHOOT_LEFT_1_` | 0 | 1 | 1 | – | – |
| 11 | 147 |  | 441B86 | 135162 | `B_RUN_DRIVEIN_DUNK_RIGHT_27` | 1 | 1 | 1 | 2 | – |
| 11 | 148 |  | 441BAD | 135167 | `B_STAND_JUMPSHOT_SHORT_15` | 0 | 1 | 1 | 2 | – |
| 11 | 149 |  | 441BD4 | 135172 | `B_STAND_JUMPSHOT_FAKE_15` | 0 | 2 | 2 | – | – |
| 11 | 150 |  | 441BFB | 135177 | `B_RUN_DRIVEIN_LAYUP_RIGHT_5` | 2 | 1 | 1 | 2 | – |
| 11 | 151 |  | 441C22 | 135182 | `B_CLOSEUP_SHOT_4` | 0 | 1 | 1 | – | – |
| 11 | 152 |  | 441C49 | 135187 | `B_STAND_TSHOT_SHORT_LEFT_2` | 0 | 1 | 1 | – | – |
| 11 | 153 |  | 441C70 | 135192 | `B_STAND_TSHOT_SHORT_RIGHT_2` | 0 | 1 | 1 | 2 | – |
| 11 | 154 |  | 441C97 | 135197 | `B_STAND_TSHOT_SHORT_3` | 0 | 1 | 1 | – | – |
| 11 | 155 |  | 441CBE | 135202 | `B_STAND_TSHOT_SHORT_4` | 0 | 1 | 1 | 2 | – |
| 11 | 156 |  | 441CE5 | 135207 | `B_STAND_SETSHOOT_FAKE_4` | 0 | 1 | 1 | – | – |
| 11 | 157 |  | 441D0C | 135212 | `B_STAND_SETSHOOT_4` | 0 | 1 | 1 | – | – |
| 11 | 158 |  | 441D33 | 135217 | `B_STAND_SETSHOOT_FAKE_5` | 0 | 1 | 1 | – | – |
| 11 | 159 |  | 441D5A | 135222 | `B_STAND_SETSHOOT_5` | 0 | 1 | 1 | – | – |
| 11 | 160 |  | 441D81 | 135227 | `B_STAND_SETSHOOT_FAKE_6` | 0 | 1 | 1 | – | – |
| 11 | 161 |  | 441DA8 | 135232 | `B_STAND_SETSHOOT_6` | 0 | 1 | 1 | – | – |
| 11 | 162 |  | 441DCF | 135237 | `B_STAND_LAYUP_9` | 0 | 1 | 1 | – | – |
| 11 | 163 |  | 441E1D | 135242 | `B_STAND_JUMPSHOT_FAKE_16` |  | 1 | – | – | – |
| 11 | 164 |  | 441DF6 | 135245 | `B_STAND_JUMPSHOT_SHORT_16` | 0 | 1 | 1 | – | – |
| 11 | 165 |  | 441E56 | 135250 | `B_STAND_JUMPSHOT_FAKE_17` |  | 1 | – | – | – |
| 11 | 166 |  | 441E2F | 135253 | `B_STAND_JUMPSHOT_SHORT_17` | 0 | 1 | 1 | – | – |
| 11 | 167 |  | 441E8F | 135258 | `B_STAND_JUMPSHOT_FAKE_18` |  | 1 | – | – | – |
| 11 | 168 |  | 441E68 | 135261 | `B_STAND_JUMPSHOT_SHORT_18` | 0 | 1 | 1 | – | – |
| 11 | 169 |  | 441EA1 | 135266 | `B_DRIVEIN_DRIBBLE_LEFT_SHOOT_1` | 0 | – | – | – | – |
| 11 | 170 |  | 441EC8 | 135271 | `B_DRIVEIN_DRIBBLE_LEFT_SHOOT_2` | 0 | – | – | – | – |
| 11 | 171 |  | 441EEF | 135276 | `B_DRIVEIN_DRIBBLE_LEFT_SHOOT_3` | 0 | 1 | 1 | – | – |
| 11 | 172 |  | 441F16 | 135281 | `B_DRIVEIN_DRIBBLE_LEFT_SHOOT_4` | 0 | 1 | 1 | – | – |
| 11 | 173 |  | 441F3D | 135286 | `B_DRIVEIN_DRIBBLE_LEFT_SHOOT_5` | 0 | – | – | – | – |
| 11 | 174 |  | 441F64 | 135291 | `B_DRIVEIN_DRIBBLE_LEFT_SHOOT_6` | 0 | – | – | – | – |
| 11 | 175 |  | 441F8B | 135296 | `B_DRIVEIN_DRIBBLE_LEFT_SHOOT_7` | 0 | 1 | 1 | – | – |
| 11 | 176 |  | 441FB2 | 135301 | `B_DRIVEIN_DRIBBLE_LEFT_SHOOT_8` | 0 | 1 | 1 | – | – |
| 11 | 177 |  | 441FD9 | 135306 | `B_DRIVEIN_DRIBBLE_LEFT_SHOOT_9` | 0 | – | – | – | – |
| 11 | 178 |  | 442000 | 135311 | `B_DRIVEIN_DRIBBLE_RIGHT_SHOOT_1` | 0 | – | – | – | – |
| 11 | 179 |  | 442027 | 135316 | `B_DRIVEIN_DRIBBLE_RIGHT_SHOOT_2` | 0 | – | – | – | – |
| 11 | 180 |  | 44204E | 135321 | `B_DRIVEIN_DRIBBLE_RIGHT_SHOOT_3` | 0 | 1 | 1 | – | – |
| 11 | 181 |  | 442075 | 135326 | `B_DRIVEIN_DRIBBLE_RIGHT_SHOOT_4` | 0 | 1 | 1 | – | – |
| 11 | 182 |  | 44209C | 135331 | `B_DRIVEIN_DRIBBLE_RIGHT_SHOOT_5` | 0 | – | – | – | – |
| 11 | 183 |  | 4420C3 | 135336 | `B_DRIVEIN_DRIBBLE_RIGHT_SHOOT_6` | 0 | – | – | – | – |
| 11 | 184 |  | 4420EA | 135341 | `B_DRIVEIN_DRIBBLE_RIGHT_SHOOT_7` | 0 | 1 | 1 | – | – |
| 11 | 185 |  | 442111 | 135346 | `B_DRIVEIN_DRIBBLE_RIGHT_SHOOT_8` | 0 | 1 | 1 | – | – |
| 11 | 186 |  | 442138 | 135351 | `B_DRIVEIN_DRIBBLE_RIGHT_SHOOT_9` | 0 | – | – | – | – |
| 11 | 187 |  | 44215F | 135356 | `B_RUN_DRIVEIN_DUNK_RIGHT_2_CLUTCH_3` | 1 | 1 | 1 | – | – |
| 11 | 188 |  | 442186 | 135361 | `B_RUN_DRIVEIN_DUNK_RIGHT_2_CLUTCH_4` | 1 | 1 | 1 | 2 | – |
| 11 | 189 |  | 44221F | 135366 | `B_RUN_DRIVEIN_LAYUP_RIGHT_9` | 2 | 1 | 1 | – | – |
| 11 | 190 |  | 442243 | 135371 | `B_RUN_DRIVEIN_LAYUP_RIGHT_10` | 2 | 1 | 1 | – | – |
| 11 | 191 |  | 442267 | 135376 | `B_RUN_DRIVEIN_LAYUP_RIGHT_11` | 2 | 1 | 1 | – | – |
| 11 | 192 |  | 4421AD | 135381 | `B_RUN_DRIVEIN_DUNK_RIGHT_28` | 1 | 1 | 1 | – | – |
| 11 | 193 |  | 4421D4 | 135386 | `B_RUN_DRIVEIN_DUNK_RIGHT_29` | 1 | 1 | 1 | – | – |
| 11 | 194 |  | 4421FB | 135391 | `B_RUN_DRIVEIN_DUNK_RIGHT_30` | 1 | 1 | 1 | – | – |
| 12 | 1 |  | 442456 | 135403 | `B_STAND_HOOKSHOT_1` |  | 1 | 1 | 2 | – |
| 12 | 2 |  | 442468 | 135406 | `B_STAND_FADEAWAY_LEFT_1` |  | 1 | 1 | 2 | – |
| 12 | 3 |  | 44247A | 135409 | `B_RUN_HALFCOURTSHOT_1` |  | 1 | 1 | – | – |
| 12 | 4 |  | 44248C | 135412 | `B_STAND_JUMPSHOT_SHORT_CLUDE_1` |  | 1 | 1 | – | – |
| 12 | 5 |  | 44249E | 135415 | `B_RUN_DRIVEIN_LAYUP_RIGHT_1_CLUTCH_1` |  | 1 | 1 | – | – |
| 12 | 6 |  | 4424B0 | 135418 | `B_RUN_DRIVEIN_DUNK_RIGHT_1_CLUTCH_1` |  | – | – | – | – |
| 12 | 7 |  | 4424C2 | 135421 | `B_RUN_DRIVEIN_DUNK_RIGHT_1_CLUTCH_2` |  | – | – | – | – |
| 12 | 8 |  | 4424D4 | 135424 | `B_RUN_DRIVEIN_DUNK_RIGHT_2_CLUTCH_1` |  | 3 | 3 | – | – |
| 12 | 9 |  | 4424E6 | 135427 | `B_RUN_DRIVEIN_DUNK_RIGHT_3_CLUTCH_1` |  | – | – | – | – |
| 12 | 10 |  | 4424F8 | 135430 | `B_RUN_DRIVEIN_DUNK_RIGHT_4_CLUTCH_1` |  | – | – | – | – |
| 12 | 11 |  | 44250A | 135433 | `B_RUN_DRIVEIN_LAYUP_RIGHT_1_CLUTCH_2` |  | 1 | 1 | – | – |
| 12 | 12 |  | 44251C | 135436 | `B_RUN_DRIVEIN_DUNK_RIGHT_2_CLUTCH_2` |  | 3 | 3 | – | – |
| 12 | 13 |  | 44252E | 135439 | `B_RUN_DRIVEIN_DUNK_RIGHT_3_CLUTCH_2` |  | – | – | 2 | – |
| 12 | 14 |  | 442540 | 135442 | `B_RUN_DRIVEIN_DUNK_RIGHT_4_CLUTCH_2` |  | – | – | – | – |
| 12 | 15 |  | 442552 | 135445 | `B_STAND_DUNK_RIGHT_1_CLUTCH_1` |  | 1 | 1 | – | – |
| 12 | 16 |  | 442564 | 135448 | `B_STAND_DUNK_RIGHT_1_CLUTCH_2` |  | 1 | 1 | – | – |
| 12 | 17 |  | 442576 | 135451 | `B_STAND_DUNK_RIGHT_2_CLUTCH_1` |  | 1 | 1 | – | – |
| 12 | 18 |  | 442588 | 135454 | `B_STAND_DUNK_RIGHT_2_CLUTCH_2` |  | 1 | 1 | – | – |
| 12 | 19 |  | 44259A | 135458 | `B_STAND_DUNK_RIGHT_3_CLUTCH_1` |  | 1 | 2 | 2 | – |
| 12 | 20 |  | 4425A9 | 135461 | `B_STAND_DUNK_RIGHT_3_CLUTCH_2` |  | – | 1 | – | – |
| 12 | 21 |  | 4425B8 | 135464 | `B_STAND_RIGHT_HOOKSHOT_1` |  | 1 | 1 | 2 | – |
| 12 | 22 |  | 4425C7 | 135467 | `B_STAND_LEFT_HOOKSHOT_1` |  | 1 | 1 | – | – |
| 12 | 23 |  | 4425D6 | 135470 | `B_STAND_FADEAWAY_LEFT_2` |  | 1 | 1 | 2 | – |
| 12 | 24 |  | 4425E5 | 135473 | `B_STAND_FADEAWAY_LEFT_3` |  | 2 | 1 | – | – |
| 12 | 25 |  | 4425F4 | 135476 | `B_STAND_FADEAWAY_LEFT_4` |  | 2 | 1 | – | – |
| 12 | 26 |  | 442603 | 135479 | `B_RUN_DRIVEIN_LAYUP_RIGHT_1_CLUTCH_3` |  | 1 | 1 | – | – |
| 12 | 27 |  | 442612 | 135458 | `B_STAND_DUNK_RIGHT_3_CLUTCH_1` |  | 1 | 2 | 2 | – |
| 16 | 1 |  | 44392A | 135489 | `N_REBOUND_FRONT_HIGH` |  | 1 | 1 | – | – |
| 16 | 2 |  | 44393C | 135492 | `N_REBOUND_FRONT_LOW` |  | – | – | – | – |
| 16 | 3 |  | 44394E | 135495 | `N_REBOUND_BACK_HIGH` |  | 1 | 1 | – | – |
| 16 | 4 |  | 443960 | 135498 | `N_REBOUND_BACK_LOW` |  | – | – | – | – |
| 16 | 5 |  | 443972 | 135501 | `N_REBOUND_LEFT_HIGH` |  | 1 | 1 | – | – |
| 16 | 6 |  | 443984 | 135504 | `N_REBOUND_LEFT_LOW` |  | – | – | – | – |
| 16 | 7 |  | 443993 | 135507 | `N_REBOUND_RIGHT_HIGH` |  | 1 | 1 | – | – |
| 16 | 8 |  | 4439A2 | 135510 | `N_REBOUND_RIGHT_LOW` |  | – | – | – | – |
| 16 | 9 |  | 4439B1 | 135513 | `N_REBOUND_FRONT_HIGH_2` |  | 1 | 1 | – | – |
| 16 | 10 |  | 4439C0 | 135516 | `N_REBOUND_BACK_HIGH_2` |  | 1 | 1 | – | – |
| 16 | 11 |  | 4439CF | 135519 | `N_REBOUND_LEFT_HIGH_2` |  | 1 | 1 | 2 | – |
| 16 | 12 |  | 4439DE | 135522 | `N_REBOUND_RIGHT_HIGH_2` |  | 1 | 1 | – | – |
| 16 | 13 |  | 4439ED | 135525 | `N_JUMP_LOSEBALL_1` |  | 2 | 2 | – | – |
| 16 | 14 |  | 4439FC | 135528 | `N_JUMP_LOSEBALL_2` |  | 2 | 2 | – | – |
| 17 | 1 |  | 443A3C | 135538 | `N_STAND_TIPOUT_FRONT_1` |  | 1 | 1 | 2 | – |
| 17 | 2 |  | 443A4B | 135541 | `N_STAND_TIPOUT_BACK_1` |  | – | – | – | – |
| 17 | 3 |  | 443A5A | 135544 | `N_STAND_TIPOUT_LEFT_1` |  | – | – | – | – |
| 17 | 4 |  | 443A69 | 135547 | `N_STAND_TIPOUT_RIGHT_1` |  | – | – | – | – |
| 17 | 5 |  | 443A78 | 135550 | `N_STAND_TIPOUT_FRONT_2` |  | 1 | 1 | – | – |
| 17 | 6 |  | 443A87 | 135553 | `N_STAND_JUMPBALL_FRONT_1` |  | 1 | 1 | – | – |
| 17 | 7 |  | 443A96 | 135556 | `N_STAND_JUMPBALL_BACK_1` |  | 1 | 1 | – | – |
| 18 | 9 |  | 443ADA | 135566 | `B_TIPIN_FRONT_1` |  | 1 | 1 | 2 | – |
| 18 | 10 |  | 443AEC | 135569 | `B_TIPIN_BACK_1` |  | – | – | – | – |
| 18 | 11 |  | 443AFE | 135572 | `B_TIPIN_LEFT_1` |  | – | – | – | – |
| 18 | 12 |  | 443B10 | 135575 | `B_TIPIN_RIGHT_1` |  | – | – | – | – |
| 18 | 13 |  | 443B22 | 135578 | `N_STAND_TAPDUNK_1` |  | 1 | 1 | 2 | – |
| 18 | 14 |  | 443B34 | 135581 | `N_RUN_TAPDUNK_1` |  | 2 | 2 | – | – |
| 18 | 15 |  | 443B46 | 135584 | `N_STAND_TAPDUNK_2` |  | 1 | 1 | 2 | – |
| 18 | 16 |  | 443B58 | 135587 | `B_TIPIN_FRONT_2` |  | 2 | 2 | – | – |
| 18 | 17 |  | 443B6A | 135590 | `B_TIPIN_FRONT_3` |  | 2 | 2 | – | – |
| 18 | 18 |  | 443B7C | 135593 | `B_TIPIN_FRONT_4` |  | 1 | 1 | – | – |
| 18 | 19 |  | 443B8E | 135596 | `B_TIPIN_FRONT_5` |  | 1 | 1 | – | – |
| 18 | 20 |  | 443BA0 | 135599 | `N_STAND_TAPDUNK_3` |  | 1 | 1 | – | – |
| 18 | 21 |  | 443BB2 | 135602 | `N_STAND_TAPDUNK_4` |  | 1 | 1 | – | – |
| 18 | 22 |  | 443BC4 | 135605 | `B_RUN_ALLEYOOP_DUNK_1` |  | 1 | 1 | – | – |
| 18 | 23 |  | 443BD6 | 135608 | `B_RUN_ALLEYOOP_DUNK_2` |  | 1 | 1 | – | – |
| 18 | 24 |  | 443BE5 | 135611 | `B_RUN_ALLEYOOP_DUNK_3` |  | 1 | 1 | – | – |
| 18 | 25 |  | 443BF4 | 135614 | `B_RUN_ALLEYOOP_DUNK_4` |  | 1 | 1 | – | – |
| 18 | 26 |  | 443C03 | 135617 | `B_RUN_ALLEYOOP_DUNK_5` |  | 1 | 1 | – | – |
| 18 | 27 |  | 443C12 | 135620 | `B_RUN_ALLEYOOP_DUNK_6` |  | 1 | 1 | – | – |
| 18 | 28 |  | 443C21 | 135623 | `B_RUN_ALLEYOOP_LAYUP_1` |  | 1 | 1 | – | – |
| 18 | 29 |  | 443C30 | 135626 | `B_RUN_ALLEYOOP_LAYUP_2` |  | 1 | 1 | – | – |
| 18 | 30 |  | 443C3F | 135629 | `B_RUN_ALLEYOOP_LAYUP_3` |  | 1 | 1 | – | – |
| 18 | 31 |  | 443C4E | 135632 | `B_RUN_ALLEYOOP_LAYUP_4` |  | 1 | 1 | – | – |
| 19 | 1 |  | 44364D | 135642 | `N_BLOCK_1` |  | 1 | 1 | – | – |
| 19 | 2 |  | 44365F | 135645 | `N_BLOCK_1_1` |  | 1 | 1 | – | – |
| 19 | 3 |  | 443671 | 135648 | `N_BLOCK_3` |  | 1 | 1 | – | – |
| 19 | 4 |  | 443683 | 135651 | `B_BLOCK_1_1_CATCH` |  | 1 | 1 | 2 | – |
| 19 | 5 |  | 443695 | 135654 | `B_BLOCK_3_CATCH` |  | 1 | 1 | – | – |
| 19 | 6 |  | 4436A7 | 135657 | `N_BLOCK_READY` |  | 1 | 1 | – | – |
| 19 | 7 |  | 4436B9 | 135661 | `B_BLOCK_3_J_CATCH` |  | 1 | 1 | – | – |
| 19 | 8 |  | 4436CB | 135664 | `N_BLOCK_1_J` |  | 1 | 1 | – | – |
| 19 | 9 |  | 4436DD | 135668 | `N_BLOCK_1_1_J` |  | 1 | 1 | – | – |
| 19 | 10 |  | 4436EF | 135671 | `N_BLOCK_3_J` |  | 1 | 1 | – | – |
| 19 | 11 |  | 443701 | 135674 | `B_BLOCK_1_1_J_CATCH` |  | 1 | 1 | – | – |
| 19 | 12 |  | 443713 | 135661 | `B_BLOCK_3_J_CATCH` |  | 1 | 1 | – | – |
| 19 | 13 |  | 443722 | 135677 | `N_BLOCK_2_J` |  | 1 | 1 | 2 | – |
| 19 | 14 | overwritten | 443731 | 135680 | `N_BLOCK_2` |  | 1 | 1 | – | – |
| 19 | 14 | fallthrough | 44373E | 135682 | `N_BLOCK_FAIL_1` |  | 1 | 1 | – | – |
| 19 | 15 |  | 44373E | 135682 | `N_BLOCK_FAIL_1` |  | 1 | 1 | – | – |
| 19 | 16 |  | 44374D | 135668 | `N_BLOCK_1_1_J` |  | 1 | 1 | – | – |
| 19 | 17 |  | 44375C | 135685 | `B_BLOCK_1_1_CATCH_2` |  | 1 | 1 | 2 | – |
| 19 | 18 |  | 44376B | 135688 | `N_BLOCK_7` |  | 1 | 1 | 2 | – |
| 19 | 19 |  | 44377A | 135691 | `N_BLOCK_8` |  | 1 | 1 | – | – |
| 19 | 20 |  | 443789 | 135694 | `N_BLOCK_9_1` |  | 1 | 1 | – | – |
| 20 | 30 |  | 4437C9 | 135705 | `N_RUN_DRIVEIN_BLOCK_1` |  | 1 | 1 | – | – |
| 20 | 31 |  | 4437D8 | 135708 | `N_RUN_DRIVEIN_BLOCK_1_C` |  | 1 | 1 | – | – |
| 20 | 32 |  | 4437E7 | 135711 | `N_BLOCKED_3_O` |  | 1 | 1 | – | – |
| 20 | 33 |  | 4437F6 | 135714 | `N_RUN_DRIVEIN_BLOCK_2` |  | 1 | 1 | – | – |
| 21 | 1 |  | 443836 | 135725 | `N_STEAL_RIGHT_1` |  | 1 | 1 | – | – |
| 21 | 2 |  | 443836 | 135725 | `N_STEAL_RIGHT_1` |  | 1 | 1 | – | – |
| 21 | 3 |  | 443845 | 135728 | `N_STAND_3SECOND_STEAL_1` |  | 1 | 1 | – | – |
| 21 | 4 |  | 443854 | 135732 | `N_STAND_3SECOND_STEAL_2` |  | 1 | 1 | – | – |
| 21 | 5 |  | 443854 | 135732 | `N_STAND_3SECOND_STEAL_2` |  | 1 | 1 | – | – |
| 21 | 6 |  | 443863 | 135735 | `N_STEAL_LEFT_1` |  | 1 | 1 | 2 | – |
| 21 | 7 |  | 443872 | 135738 | `N_BACKDOWN_STEAL_LEFT_1` |  | 1 | 1 | – | – |
| 21 | 8 |  | 443881 | 135741 | `N_BACKDOWN_STEAL_LEFT_2` |  | 1 | 1 | 2 | – |
| 21 | 9 |  | 443890 | 135744 | `N_STAND_3SECOND_STEAL_3` |  | 2 | 2 | – | – |
| 22 | 1 |  | 4438C8 | 135755 | `B_STEAL_1` |  | 1 | 1 | – | – |
| 22 | 2 |  | 4438D7 | 135758 | `B_STAND_3SECOND_STEAL_1` |  | 1 | 1 | – | – |
| 22 | 3 |  | 4438E6 | 135762 | `B_STEAL_2` |  | 2 | 2 | – | – |
| 23 | 1 |  | 43F84F | 135772 | `N_RUN_LOSEBALL_1` |  | 1 | 1 | – | – |
| 23 | 2 |  | 43F861 | 135775 | `N_STAND_LOSEBALL_HIGH_1` |  | 1 | 1 | – | – |
| 23 | 3 |  | 43F870 | 135778 | `N_RUN_LOSEBALL_HIGH_1` |  | 1 | 1 | – | – |
| 23 | 4 |  | 43F87F | 135781 | `N_DIVECATCH_DIVE_1` |  | 1 | 1 | – | – |
| 23 | 5 |  | 43F88E | 135784 | `N_DIVECATCH_DIVE_2` |  | 1 | 1 | 2 | – |
| 23 | 6 |  | 43F89D | 135787 | `N_DIVECATCH_DIVE_3` |  | 1 | 1 | 2 | – |
| 23 | 7 |  | 43F8AC | 135790 | `N_RUN_LOSEBALL_3` |  | 1 | 1 | 2 | – |
| 23 | 8 |  | 43F8BB | 135793 | `N_RUN_LOSEBALL_2` |  | 1 | 1 | – | – |
| 23 | 9 |  | 43F8CA | 135796 | `N_DIVECATCH_DIVE_PASS_2` |  | 1 | 1 | – | – |
| 23 | 10 |  | 43F8D9 | 135799 | `N_DIVECATCH_DIVE_PASS_FAIL_2` |  | 1 | 1 | – | – |
| 24 | 1 |  | 44079A | 135810 | `B_RUN_ALLEYOOP_PASS_1` |  | 1 | 1 | 2 | – |
| 24 | 2 |  | 44074F | 135814 | `B_RUN_ALLYOOP_SHOT_1` |  | – | – | – | – |
| 24 | 3 |  | 44075E | 135818 | `B_RUN_ALLYOOP_DUNK_1` |  | – | – | – | – |
| 24 | 4 |  | 44076D | 135821 | `N_RUN_ALLYOOP_FAILED_1` |  | – | – | – | – |
| 24 | 5 |  | 44077C | 135814 | `B_RUN_ALLYOOP_SHOT_1` |  | – | – | – | – |
| 24 | 6 |  | 44078B | 135818 | `B_RUN_ALLYOOP_DUNK_1` |  | – | – | – | – |
| 24 | 7 |  | 4407A9 | 135824 | `B_STAND_ALLEYOOP_PASS_2` |  | 1 | 1 | – | – |
| 24 | 8 |  | 4407B8 | 135827 | `B_STAND_ALLEYOOP_PASS_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 1 |  | 43FB70 | 135838 | `B_THROUGH_DRIBBLE_RIGHT_RIGHT_1` |  | – | – | – | – |
| 25 | 2 |  | 43FB82 | 135838 | `B_THROUGH_DRIBBLE_RIGHT_RIGHT_1` |  | – | – | – | – |
| 25 | 3 |  | 43FB94 | 135842 | `B_THROUGH_DRIBBLE_RIGHT_LEFT_1` |  | – | – | – | – |
| 25 | 4 |  | 43FBA6 | 135842 | `B_THROUGH_DRIBBLE_RIGHT_LEFT_1` |  | – | – | – | – |
| 25 | 5 |  | 43FBB8 | 135846 | `B_THROUGH_DRIBBLE_RIGHT_FAKE_RIGHT_1` |  | – | – | – | – |
| 25 | 6 |  | 43FBCA | 135846 | `B_THROUGH_DRIBBLE_RIGHT_FAKE_RIGHT_1` |  | – | – | – | – |
| 25 | 7 |  | 43FBDC | 135850 | `B_THROUGH_DRIBBLE_RIGHT_FAKE_LEFT_1` |  | – | – | – | – |
| 25 | 8 |  | 43FBEE | 135850 | `B_THROUGH_DRIBBLE_RIGHT_FAKE_LEFT_1` |  | – | – | – | – |
| 25 | 9 |  | 43FC00 | 135854 | `B_THROUGH_DRIBBLE_RIGHT_BACK_1` |  | – | – | – | – |
| 25 | 10 |  | 43FC12 | 135854 | `B_THROUGH_DRIBBLE_RIGHT_BACK_1` |  | – | – | – | – |
| 25 | 11 |  | 43FC24 | 135857 | `N_THROUGH_CHECK_SLIP_1` |  | – | – | – | – |
| 25 | 12 |  | 43FC36 | 135860 | `N_THROUGH_CHECK_STUN_1` |  | – | – | – | – |
| 25 | 13 |  | 43FC48 | 135864 | `B_DRIVEIN_DRIBBLE_O_SUCCESS_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 14 |  | 43FC5A | 135868 | `B_DRIVEIN_DRIBBLE_O_SUCCESS_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 15 |  | 43FC6C | 135864 | `B_DRIVEIN_DRIBBLE_O_SUCCESS_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 16 |  | 43FC7E | 135868 | `B_DRIVEIN_DRIBBLE_O_SUCCESS_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 17 |  | 43FC90 | 135871 | `B_DRIVEIN_DRIBBLE_LEFT_1` |  | 2 | 2 | – | – |
| 25 | 18 |  | 43FCA2 | 135874 | `B_DRIVEIN_DRIBBLE_RIGHT_1` |  | 2 | 2 | – | – |
| 25 | 19 |  | 43FCB4 | 135880 | `B_POST_DRIVEIN_DRIBBLE_O_SUCCESS_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 20 |  | 43FCC6 | 135886 | `B_POST_DRIVEIN_DRIBBLE_O_SUCCESS_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 21 |  | 43FCD8 | 135880 | `B_POST_DRIVEIN_DRIBBLE_O_SUCCESS_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 22 |  | 43FCEA | 135886 | `B_POST_DRIVEIN_DRIBBLE_O_SUCCESS_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 23 |  | 43FCFC | 135880 | `B_POST_DRIVEIN_DRIBBLE_O_SUCCESS_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 24 |  | 43FD0E | 135886 | `B_POST_DRIVEIN_DRIBBLE_O_SUCCESS_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 25 |  | 43FD20 | 137189 | `B_DRIVEIN_DRIBBLE_LEFT_2` |  | 2 | 2 | 2 | – |
| 25 | 26 |  | 43FD32 | 137193 | `B_DRIVEIN_DRIBBLE_RIGHT_2` |  | 2 | 2 | – | – |
| 25 | 27 |  | 43FD44 | 135893 | `B_DRIVEIN_DRIBBLE_LEFT_3` |  | 2 | 2 | 2 | – |
| 25 | 28 |  | 43FD56 | 135896 | `B_DRIVEIN_DRIBBLE_RIGHT_3` |  | 2 | 2 | – | – |
| 25 | 29 |  | 43FD68 | 135901 | `B_DRIVEIN_FAKE_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 30 |  | 43FD7A | 135906 | `B_DRIVEIN_FAKE_RIGHT_1` |  | 1 | 1 | 2 | – |
| 25 | 31 |  | 43FD8C | 135909 | `B_DRIVEIN_DRIBBLE_BACK_1` |  | 1 | 1 | 2 | – |
| 25 | 32 |  | 43FD9E | 135914 | `B_DRIVEIN_FAKE_LEFT_2` |  | 1 | 1 | – | – |
| 25 | 33 |  | 43FDB0 | 135919 | `B_DRIVEIN_FAKE_RIGHT_2` |  | 1 | 1 | – | – |
| 25 | 34 |  | 43FDC2 | 135924 | `B_DRIVEIN_FAKE_LEFT_3` |  | 1 | 1 | – | – |
| 25 | 35 |  | 43FDD4 | 135929 | `B_DRIVEIN_FAKE_RIGHT_3` |  | 1 | 1 | – | – |
| 25 | 36 |  | 43FDE6 | 135901 | `B_DRIVEIN_FAKE_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 37 |  | 43FDF8 | 135906 | `B_DRIVEIN_FAKE_RIGHT_1` |  | 1 | 1 | 2 | – |
| 25 | 38 |  | 43FE0A | 135901 | `B_DRIVEIN_FAKE_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 39 |  | 43FE1C | 135906 | `B_DRIVEIN_FAKE_RIGHT_1` |  | 1 | 1 | 2 | – |
| 25 | 40 |  | 43FE2E | 135914 | `B_DRIVEIN_FAKE_LEFT_2` |  | 1 | 1 | – | – |
| 25 | 41 |  | 43FE40 | 135919 | `B_DRIVEIN_FAKE_RIGHT_2` |  | 1 | 1 | – | – |
| 25 | 42 |  | 43FE52 | 135914 | `B_DRIVEIN_FAKE_LEFT_2` |  | 1 | 1 | – | – |
| 25 | 43 |  | 43FE64 | 135919 | `B_DRIVEIN_FAKE_RIGHT_2` |  | 1 | 1 | – | – |
| 25 | 44 |  | 43FE76 | 135924 | `B_DRIVEIN_FAKE_LEFT_3` |  | 1 | 1 | – | – |
| 25 | 45 |  | 43FE88 | 135929 | `B_DRIVEIN_FAKE_RIGHT_3` |  | 1 | 1 | – | – |
| 25 | 46 |  | 43FE9A | 135924 | `B_DRIVEIN_FAKE_LEFT_3` |  | 1 | 1 | – | – |
| 25 | 47 |  | 43FEAC | 135929 | `B_DRIVEIN_FAKE_RIGHT_3` |  | 1 | 1 | – | – |
| 25 | 48 |  | 43FEBE | 135932 | `B_POWERDRIBBLE_READY_1` |  | 1 | 1 | – | – |
| 25 | 49 |  | 43FED0 | 135935 | `B_POWERDRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 50 |  | 43FEE2 | 135938 | `B_POWERDRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 51 |  | 43FEF4 | 135941 | `B_POWERDRIBBLE_FAKE_LEFT_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 52 |  | 43FF06 | 135944 | `B_POWERDRIBBLE_FAKE_LEFT_RIGHT_1` |  | 1 | 1 | 2 | – |
| 25 | 53 |  | 43FF18 | 135947 | `B_POWERDRIBBLE_FAKE_RIGHT_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 54 |  | 43FF2A | 135950 | `B_POWERDRIBBLE_FAKE_RIGHT_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 55 |  | 43FF3C | 135953 | `B_POWERDRIBBLE_HOLD_LEFT_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 56 |  | 43FF4E | 135956 | `B_POWERDRIBBLE_HOLD_RIGHT_LEFT_1` |  | 1 | 1 | 2 | – |
| 25 | 57 |  | 43FF60 | 135959 | `B_DRIVEIN_DRIBBLE_RIGHT_4` |  | 2 | 2 | – | – |
| 25 | 58 |  | 43FF72 | 135964 | `B_DRIVEIN_FAKE_RIGHT_4` |  | 1 | 1 | – | – |
| 25 | 59 |  | 43FF84 | 135967 | `B_DRIVEIN_DRIBBLE_LEFT_4` |  | 2 | 2 | 2 | – |
| 25 | 60 |  | 43FF96 | 135972 | `B_DRIVEIN_FAKE_LEFT_4` |  | 1 | 1 | – | – |
| 25 | 61 |  | 43FFA8 | 135964 | `B_DRIVEIN_FAKE_RIGHT_4` |  | 1 | 1 | – | – |
| 25 | 62 |  | 43FFBA | 135972 | `B_DRIVEIN_FAKE_LEFT_4` |  | 1 | 1 | – | – |
| 25 | 63 |  | 43FFCC | 135964 | `B_DRIVEIN_FAKE_RIGHT_4` |  | 1 | 1 | – | – |
| 25 | 64 |  | 43FFDE | 135972 | `B_DRIVEIN_FAKE_LEFT_4` |  | 1 | 1 | – | – |
| 25 | 65 |  | 43FFF0 | 135976 | `B_DRIVEIN_DRIBBLE_RIGHT_5` |  | 2 | 2 | – | – |
| 25 | 66 |  | 440002 | 135981 | `B_DRIVEIN_FAKE_RIGHT_5` |  | 1 | 1 | – | – |
| 25 | 67 |  | 440002 | 135981 | `B_DRIVEIN_FAKE_RIGHT_5` |  | 1 | 1 | – | – |
| 25 | 68 |  | 440002 | 135981 | `B_DRIVEIN_FAKE_RIGHT_5` |  | 1 | 1 | – | – |
| 25 | 69 |  | 440014 | 135985 | `B_DRIVEIN_DRIBBLE_LEFT_5` |  | 2 | 2 | 2 | – |
| 25 | 70 |  | 440026 | 135990 | `B_DRIVEIN_FAKE_LEFT_5` |  | 1 | 1 | – | – |
| 25 | 71 |  | 440026 | 135990 | `B_DRIVEIN_FAKE_LEFT_5` |  | 1 | 1 | – | – |
| 25 | 72 |  | 440026 | 135990 | `B_DRIVEIN_FAKE_LEFT_5` |  | 1 | 1 | – | – |
| 25 | 73 |  | 440038 | 135993 | `B_DRIVEIN_DRIBBLE_RIGHT_6` |  | 2 | 2 | 2 | – |
| 25 | 74 |  | 44004A | 135998 | `B_DRIVEIN_FAKE_RIGHT_6` |  | 1 | 1 | – | – |
| 25 | 75 |  | 44004A | 135998 | `B_DRIVEIN_FAKE_RIGHT_6` |  | 1 | 1 | – | – |
| 25 | 76 |  | 44004A | 135998 | `B_DRIVEIN_FAKE_RIGHT_6` |  | 1 | 1 | – | – |
| 25 | 77 |  | 44005C | 136001 | `B_DRIVEIN_DRIBBLE_LEFT_6` |  | 2 | 2 | – | – |
| 25 | 78 |  | 44006E | 136006 | `B_DRIVEIN_FAKE_LEFT_6` |  | 1 | 1 | – | – |
| 25 | 79 |  | 44006E | 136006 | `B_DRIVEIN_FAKE_LEFT_6` |  | 1 | 1 | – | – |
| 25 | 80 |  | 44006E | 136006 | `B_DRIVEIN_FAKE_LEFT_6` |  | 1 | 1 | – | – |
| 25 | 81 |  | 440080 | 136009 | `B_DRIVEIN_DRIBBLE_RIGHT_7` |  | 2 | 2 | – | – |
| 25 | 82 |  | 440092 | 136014 | `B_DRIVEIN_FAKE_RIGHT_7` |  | 1 | 1 | – | – |
| 25 | 83 |  | 440092 | 136014 | `B_DRIVEIN_FAKE_RIGHT_7` |  | 1 | 1 | – | – |
| 25 | 84 |  | 440092 | 136014 | `B_DRIVEIN_FAKE_RIGHT_7` |  | 1 | 1 | – | – |
| 25 | 85 |  | 4400A4 | 136017 | `B_DRIVEIN_DRIBBLE_LEFT_7` |  | 2 | 2 | 2 | – |
| 25 | 86 |  | 4400B6 | 136022 | `B_DRIVEIN_FAKE_LEFT_7` |  | 1 | 1 | – | – |
| 25 | 87 |  | 4400B6 | 136022 | `B_DRIVEIN_FAKE_LEFT_7` |  | 1 | 1 | – | – |
| 25 | 88 |  | 4400B6 | 136022 | `B_DRIVEIN_FAKE_LEFT_7` |  | 1 | 1 | – | – |
| 25 | 89 |  | 4400C8 | 136025 | `B_DRIVEIN_DRIBBLE_LEFT_8` |  | 2 | 2 | 2 | – |
| 25 | 90 |  | 4400DA | 136028 | `B_DRIVEIN_DRIBBLE_RIGHT_8` |  | 2 | 2 | – | – |
| 25 | 91 |  | 4400EC | 136033 | `B_DRIVEIN_FAKE_LEFT_8` |  | 1 | 1 | – | – |
| 25 | 92 |  | 4400EC | 136033 | `B_DRIVEIN_FAKE_LEFT_8` |  | 1 | 1 | – | – |
| 25 | 93 |  | 4400EC | 136033 | `B_DRIVEIN_FAKE_LEFT_8` |  | 1 | 1 | – | – |
| 25 | 94 |  | 4400FE | 136038 | `B_DRIVEIN_FAKE_RIGHT_8` |  | 1 | 1 | – | – |
| 25 | 95 |  | 4400FE | 136038 | `B_DRIVEIN_FAKE_RIGHT_8` |  | 1 | 1 | – | – |
| 25 | 96 |  | 4400FE | 136038 | `B_DRIVEIN_FAKE_RIGHT_8` |  | 1 | 1 | – | – |
| 25 | 97 |  | 440110 | 136041 | `B_DRIVEIN_DRIBBLE_LEFT_9` |  | 2 | 2 | 2 | – |
| 25 | 98 |  | 440122 | 136044 | `B_DRIVEIN_DRIBBLE_RIGHT_9` |  | 2 | 2 | – | – |
| 25 | 99 |  | 440134 | 136049 | `B_DRIVEIN_FAKE_LEFT_9` |  | 1 | 1 | – | – |
| 25 | 100 |  | 440134 | 136049 | `B_DRIVEIN_FAKE_LEFT_9` |  | 1 | 1 | – | – |
| 25 | 101 |  | 440134 | 136049 | `B_DRIVEIN_FAKE_LEFT_9` |  | 1 | 1 | – | – |
| 25 | 102 |  | 440146 | 136054 | `B_DRIVEIN_FAKE_RIGHT_9` |  | 1 | 1 | – | – |
| 25 | 103 |  | 440146 | 136054 | `B_DRIVEIN_FAKE_RIGHT_9` |  | 1 | 1 | – | – |
| 25 | 104 |  | 440146 | 136054 | `B_DRIVEIN_FAKE_RIGHT_9` |  | 1 | 1 | – | – |
| 25 | 105 |  | 440158 | 136057 | `B_RIGHT_2STEP_DRIVEIN_1` |  | 1 | 1 | 2 | – |
| 25 | 106 |  | 44016A | 136060 | `B_RLEFT_2STEP_DRIVEIN_1` |  | 1 | 1 | – | – |
| 25 | 107 |  | 44017C | 136063 | `B_DRIVEIN_DRIBBLE_BACK_2` |  | 1 | 1 | 2 | – |
| 25 | 108 |  | 44018E | 136066 | `B_RIGHT_2STEP_DRIVEIN_2` |  | 2 | 2 | – | – |
| 25 | 109 |  | 4401A0 | 136069 | `B_LEFT_2STEP_DRIVEIN_2` |  | 2 | 2 | – | – |
| 25 | 110 |  | 4401B2 | 136072 | `B_DRIVEIN_DRIBBLE_TWOSTEP_LEFT_FRONT_1` |  | 1 | 1 | – | – |
| 25 | 111 |  | 4401C4 | 136075 | `B_DRIVEIN_DRIBBLE_TWOSTEP_LEFT_BACK_1` |  | 1 | 1 | – | – |
| 25 | 112 |  | 4401D6 | 136078 | `B_DRIVEIN_DRIBBLE_TWOSTEP_RIGHT_FRONT_1` |  | 1 | 1 | – | – |
| 25 | 113 |  | 4401E8 | 136081 | `B_DRIVEIN_DRIBBLE_TWOSTEP_RIGHT_BACK_1` |  | 1 | 1 | – | – |
| 25 | 114 |  | 4401FA | 136084 | `B_STAND_JUMPSHOT_FAKE_1_DRIBBLE_BACK_1` |  | 1 | 1 | – | – |
| 25 | 115 |  | 44020C | 136087 | `B_STAND_JUMPSHOT_FAKE_1_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 116 |  | 44021E | 136090 | `B_STAND_JUMPSHOT_FAKE_1_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 117 |  | 440230 | 136093 | `B_STAND_JUMPSHOT_FAKE_2_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 118 |  | 440242 | 136096 | `B_STAND_JUMPSHOT_FAKE_2_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 119 |  | 440254 | 136099 | `B_STAND_JUMPSHOT_FAKE_2_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 120 |  | 440266 | 136102 | `B_STAND_JUMPSHOT_FAKE_3_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 121 |  | 440278 | 136105 | `B_STAND_JUMPSHOT_FAKE_3_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 122 |  | 44028A | 136108 | `B_STAND_JUMPSHOT_FAKE_3_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 123 |  | 44029C | 136111 | `B_STAND_JUMPSHOT_FAKE_4_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 124 |  | 4402AE | 136114 | `B_STAND_JUMPSHOT_FAKE_4_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 125 |  | 4402C0 | 136117 | `_B_STAND_JUMPSHOT_FAKE_4_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 126 |  | 4402D2 | 136120 | `B_STAND_JUMPSHOT_FAKE_5_DRIBBLE_BACK_1` |  | 1 | 1 | – | – |
| 25 | 127 |  | 4402E4 | 136123 | `B_STAND_JUMPSHOT_FAKE_5_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 128 |  | 4402F6 | 136126 | `B_STAND_JUMPSHOT_FAKE_5_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 129 |  | 440308 | 136129 | `B_STAND_JUMPSHOT_FAKE_6_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 130 |  | 44031A | 136132 | `B_STAND_JUMPSHOT_FAKE_6_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 131 |  | 44032C | 136135 | `B_STAND_JUMPSHOT_FAKE_6_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 132 |  | 44033E | 136138 | `B_STAND_JUMPSHOT_FAKE_7_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 133 |  | 440350 | 136141 | `B_STAND_JUMPSHOT_FAKE_7_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 134 |  | 440362 | 136144 | `B_STAND_JUMPSHOT_FAKE_7_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 135 |  | 440374 | 136147 | `B_STAND_JUMPSHOT_FAKE_8_DRIBBLE_BACK_1` |  | 1 | 1 | – | – |
| 25 | 136 |  | 440386 | 136150 | `B_STAND_JUMPSHOT_FAKE_8_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 137 |  | 440398 | 136153 | `B_STAND_JUMPSHOT_FAKE_8_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 138 |  | 4403AA | 136156 | `B_STAND_JUMPSHOT_FAKE_9_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 139 |  | 4403BC | 136159 | `B_STAND_JUMPSHOT_FAKE_9_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 140 |  | 4403CE | 136162 | `B_STAND_JUMPSHOT_FAKE_9_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 141 |  | 4403E0 | 136165 | `B_STAND_JUMPSHOT_FAKE_10_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 142 |  | 4403F2 | 136168 | `B_STAND_JUMPSHOT_FAKE_10_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 143 |  | 440404 | 136171 | `B_STAND_JUMPSHOT_FAKE_10_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 144 |  | 440416 | 136174 | `B_STAND_JUMPSHOT_FAKE_11_DRIBBLE_BACK_1` |  | 1 | 1 | – | – |
| 25 | 145 |  | 440428 | 136177 | `B_STAND_JUMPSHOT_FAKE_11_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 146 |  | 44043A | 136180 | `B_STAND_JUMPSHOT_FAKE_11_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 147 |  | 44044C | 136183 | `B_STAND_JUMPSHOT_FAKE_12_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 148 |  | 44045E | 136186 | `B_STAND_JUMPSHOT_FAKE_12_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 149 |  | 440470 | 136189 | `B_STAND_JUMPSHOT_FAKE_12_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 150 |  | 440482 | 136192 | `B_STAND_JUMPSHOT_FAKE_13_DRIBBLE_BACK_1` |  | 1 | 1 | – | – |
| 25 | 151 |  | 440494 | 136195 | `B_STAND_JUMPSHOT_FAKE_13_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 152 |  | 4404A6 | 136198 | `B_STAND_JUMPSHOT_FAKE_13_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 153 |  | 4404B8 | 136201 | `B_STAND_JUMPSHOT_FAKE_14_DRIBBLE_BACK_1` |  | 1 | 1 | – | – |
| 25 | 154 |  | 4404CA | 136204 | `B_STAND_JUMPSHOT_FAKE_14_DRIBBLE_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 155 |  | 4404DC | 136207 | `B_STAND_JUMPSHOT_FAKE_14_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 25 | 156 |  | 4404EE | 136210 | `B_STAND_JUMPSHOT_FAKE_15_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 157 |  | 440500 | 136213 | `B_STAND_JUMPSHOT_FAKE_15_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 158 |  | 440512 | 136216 | `B_STAND_JUMPSHOT_FAKE_15_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 159 |  | 440524 | 136219 | `B_STAND_JUMPSHOT_FAKE_16_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 160 |  | 440536 | 136222 | `B_STAND_JUMPSHOT_FAKE_16_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 161 |  | 440548 | 136225 | `B_STAND_JUMPSHOT_FAKE_16_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 162 |  | 44055A | 136228 | `B_STAND_JUMPSHOT_FAKE_17_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 163 |  | 44056C | 136231 | `B_STAND_JUMPSHOT_FAKE_17_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 164 |  | 44057E | 136234 | `B_STAND_JUMPSHOT_FAKE_17_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 165 |  | 440590 | 136237 | `B_STAND_JUMPSHOT_FAKE_18_DRIBBLE_BACK_1` |  | – | – | – | – |
| 25 | 166 |  | 4405A2 | 136240 | `B_STAND_JUMPSHOT_FAKE_18_DRIBBLE_LEFT_1` |  | – | – | – | – |
| 25 | 167 |  | 4405B4 | 136243 | `B_STAND_JUMPSHOT_FAKE_18_DRIBBLE_RIGHT_1` |  | – | – | – | – |
| 25 | 168 |  | 4405C6 | 136246 | `B_DRIVEIN_DRIBBLE_RIGHT_10` |  | 1 | 1 | – | – |
| 25 | 169 |  | 4405D8 | 136249 | `B_DRIVEIN_DRIBBLE_RIGHT_START_10` |  | 1 | 1 | – | – |
| 25 | 170 |  | 4405E7 | 136252 | `B_DRIVEIN_FAKE_RIGHT_10` |  | 1 | 1 | – | – |
| 25 | 171 |  | 4405F6 | 136255 | `B_DRIVEIN_DRIBBLE_LEFT_10` |  | 1 | 1 | – | – |
| 25 | 172 |  | 440605 | 136258 | `B_DRIVEIN_DRIBBLE_LEFT_START_10` |  | 1 | 1 | – | – |
| 25 | 173 |  | 440614 | 136261 | `B_DRIVEIN_FAKE_LEFT_10` |  | 1 | 1 | – | – |
| 25 | 174 |  | 440623 | 135985 | `B_DRIVEIN_DRIBBLE_LEFT_5` |  | 2 | 2 | 2 | – |
| 25 | 175 |  | 440632 | 135976 | `B_DRIVEIN_DRIBBLE_RIGHT_5` |  | 2 | 2 | – | – |
| 25 | 176 |  | 440641 | 135880 | `B_POST_DRIVEIN_DRIBBLE_O_SUCCESS_LEFT_1` |  | 1 | 1 | – | – |
| 25 | 177 |  | 440650 | 135886 | `B_POST_DRIVEIN_DRIBBLE_O_SUCCESS_RIGHT_1` |  | 1 | 1 | – | – |
| 26 | 1 |  | 43F91D | 136271 | `N_THROUGH_CHECK_1` |  | – | – | – | – |
| 26 | 2 |  | 43F92F | 136274 | `N_THROUGH_CHECK_CATCH_1` |  | – | – | – | – |
| 26 | 3 |  | 43F941 | 136277 | `N_DRIVEIN_DRIBBLE_D_SUCCESS_RIGHT_1` |  | 1 | 1 | – | – |
| 26 | 4 |  | 43F953 | 136280 | `N_DRIVEIN_DRIBBLE_D_SUCCESS_LEFT_1` |  | 1 | 1 | – | – |
| 26 | 5 |  | 43F965 | 136283 | `N_DRIVEIN_DRIBBLE_D_FAIL_RIGHT_1` |  | 1 | 1 | – | – |
| 26 | 6 |  | 43F977 | 136286 | `N_DRIVEIN_DRIBBLE_D_FAIL_LEFT_1` |  | 1 | 1 | – | – |
| 26 | 7 |  | 43F989 | 136289 | `N_CHECK_MOVE_1` |  | 1 | 1 | – | – |
| 26 | 8 |  | 43F99B | 136292 | `N_POST_DRIVEIN_DRIBBLE_D_SUCCESS_RIGHT_1` |  | 1 | 1 | – | – |
| 26 | 9 |  | 43F9AD | 136295 | `N_POST_DRIVEIN_DRIBBLE_D_SUCCESS_LEFT_1` |  | 1 | 1 | – | – |
| 26 | 10 |  | 43F9BF | 136298 | `N_POST_DRIVEIN_DRIBBLE_D_FAIL_RIGHT_1` |  | 1 | 1 | – | – |
| 26 | 11 |  | 43F9D1 | 136301 | `N_POST_DRIVEIN_DRIBBLE_D_FAIL_LEFT_1` |  | 1 | 1 | – | – |
| 26 | 12 |  | 43F9E3 | 136304 | `N_POST_CHECK_MOVE_1` |  | 1 | 1 | – | – |
| 26 | 13 |  | 43F9F2 | 136307 | `N_DRIVEIN_SLIP_1` |  | 1 | 1 | – | – |
| 26 | 14 |  | 43FA01 | 136310 | `N_DRIVEIN_SLIP_LEFT_1` |  | 2 | 2 | – | – |
| 26 | 15 |  | 43FA10 | 136313 | `N_DRIVEIN_SLIP_RIGHT_1` |  | 2 | 2 | – | – |
| 26 | 16 |  | 43FA1F | 136316 | `N_DRIVEIN_SLIP_BACK_1` |  | – | – | – | – |
| 26 | 17 |  | 43FA2E | 136319 | `N_POWERDRIBBLE_READY_1` |  | 1 | 1 | – | – |
| 26 | 18 |  | 43FA3D | 136322 | `N_POWERDRIBBLE_SLIP_LEFT_1` |  | 1 | 1 | – | – |
| 26 | 19 |  | 43FA4C | 136325 | `N_POWERDRIBBLE_SLIP_RIGHT_1` |  | 1 | 1 | – | – |
| 26 | 20 |  | 43FA5B | 136328 | `N_DRIVEIN_SLIP_LEFT_STAND_1` |  | 1 | 1 | – | – |
| 27 | 1 |  | 43FA9F | 136338 | `B_THROUGH_CROSSOVR_RIGHT_1` |  | – | – | – | – |
| 27 | 2 |  | 43FAB1 | 136341 | `B_THROUGH_CROSSOVER_RIGHT_1` |  | – | – | – | – |
| 27 | 3 |  | 43FAC0 | 136344 | `B_DRIVEIN_DRIBBLE_O_CROSSOVER_RIGHT_1` |  | 1 | 1 | – | – |
| 27 | 4 |  | 43FACF | 136347 | `B_DRIVEIN_DRIBBLE_O_CROSSOVER_LEFT_1` |  | – | 1 | – | – |
| 27 | 5 |  | 43FADE | 136350 | `B_POST_DRIVEIN_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 27 | 6 |  | 43FAED | 136353 | `B_DRIVEIN_DRIBBLE_O_CROSSOVER_RIGHT_2` |  | 1 | 1 | 2 | – |
| 27 | 7 |  | 43FAFC | 136356 | `B_POST_DRIVEIN_DRIBBLE_RIGHT_2` |  | 1 | 1 | 2 | – |
| 27 | 8 |  | 43FB0B | 136360 | `B_STAND_CHANGE_RIGHT_1` |  | 1 | 1 | – | – |
| 27 | 9 |  | 43FB1A | 136364 | `B_STAND_CHANGE_LEFT_1` |  | 1 | 1 | – | – |
| 27 | 10 |  | 43FB29 | 136367 | `B_DRIVEIN_DRIBBLE_O_CROSSOVER_LEFT_2` |  | 1 | 1 | – | – |
| 28 | 1 |  | 440694 | 136377 | `N_RUN_SCREEN_BLOCK_1` |  | 1 | 1 | – | – |
| 28 | 2 |  | 4406A3 | 136380 | `N_STAND_SCREEN_BLOCKED_1` |  | 1 | 1 | – | – |
| 28 | 3 | flag!=0 | 4406C0 | 136384 | `N_RUN_SCREEN_BLOCKED_NEW_1` |  | 1 | 1 | – | – |
| 28 | 3 | flag=0 | 4406CF | 136386 | `N_RUN_SCREEN_BLOCKED_1` |  | 1 | 1 | – | – |
| 28 | 4 |  | 4406DE | 136389 | `N_STAND_SCREEN_BLOCK_1` |  | 1 | 1 | – | – |
| 28 | 5 |  | 4406ED | 136392 | `N_RUN_SCREEN_THROUGH_1` |  | 1 | 1 | – | – |
| 28 | 6 |  | 4406FC | 136395 | `N_STAND_SCREEN_THROUGH_1` |  | 1 | 1 | – | – |
| 28 | 7 |  | 44070B | 136398 | `N_STAND_SCREEN_1` |  | 1 | 1 | 2 | – |
| 29 | 1 |  | 4422C7 | 136410 | `N_STAND_FACEUP_STAND_1` |  | 1 | 1 | 2 | – |
| 29 | 2 |  | 4422D9 | 136414 | `N_RUN_FACEUP_FRONT_1` |  | 1 | 1 | – | – |
| 29 | 3 |  | 4422EB | 136418 | `N_RUN_FACEUP_BACK_1` |  | 1 | 1 | – | – |
| 29 | 4 |  | 4422FD | 136422 | `N_RUN_FACEUP_LEFT_1` |  | 1 | 1 | – | – |
| 29 | 5 |  | 44230F | 136426 | `N_RUN_FACEUP_RIGHT_1` |  | 1 | 1 | – | – |
| 29 | 6 |  | 44231E | 136430 | `N_RUN_FACEUP_LEFT_2` |  | 1 | 1 | 2 | – |
| 29 | 7 |  | 44232D | 136434 | `N_RUN_FACEUP_RIGHT_2` |  | 1 | 1 | – | – |
| 29 | 8 |  | 44233C | 136438 | `N_BLOCK_4` |  | 1 | 1 | 2 | – |
| 29 | 9 |  | 44234B | 136441 | `N_STAND_FACEUP_STAND_3` |  | – | – | – | – |
| 29 | 10 |  | 44235A | 136444 | `N_RUN_FACEUP_FRONT_3` |  | – | – | – | – |
| 29 | 11 |  | 442369 | 136447 | `N_RUN_FACEUP_BACK_3` |  | – | – | – | – |
| 29 | 12 |  | 442378 | 136450 | `N_RUN_FACEUP_LEFT_3` |  | – | – | – | – |
| 29 | 13 |  | 442387 | 136453 | `N_RUN_FACEUP_RIGHT_3` |  | – | – | – | – |
| 29 | 20 |  | 4422C7 | 136410 | `N_STAND_FACEUP_STAND_1` |  | 1 | 1 | 2 | – |
| 29 | 21 |  | 4422D9 | 136414 | `N_RUN_FACEUP_FRONT_1` |  | 1 | 1 | – | – |
| 29 | 22 |  | 4422EB | 136418 | `N_RUN_FACEUP_BACK_1` |  | 1 | 1 | – | – |
| 29 | 23 |  | 4422FD | 136422 | `N_RUN_FACEUP_LEFT_1` |  | 1 | 1 | – | – |
| 29 | 24 |  | 44230F | 136426 | `N_RUN_FACEUP_RIGHT_1` |  | 1 | 1 | – | – |
| 29 | 25 |  | 44231E | 136430 | `N_RUN_FACEUP_LEFT_2` |  | 1 | 1 | 2 | – |
| 29 | 26 |  | 44232D | 136434 | `N_RUN_FACEUP_RIGHT_2` |  | 1 | 1 | – | – |
| 29 | 27 |  | 44233C | 136438 | `N_BLOCK_4` |  | 1 | 1 | 2 | – |
| 30 | 1 |  | 4422C7 | 136410 | `N_STAND_FACEUP_STAND_1` |  | 1 | 1 | 2 | – |
| 30 | 2 |  | 4422D9 | 136414 | `N_RUN_FACEUP_FRONT_1` |  | 1 | 1 | – | – |
| 30 | 3 |  | 4422EB | 136418 | `N_RUN_FACEUP_BACK_1` |  | 1 | 1 | – | – |
| 30 | 4 |  | 4422FD | 136422 | `N_RUN_FACEUP_LEFT_1` |  | 1 | 1 | – | – |
| 30 | 5 |  | 44230F | 136426 | `N_RUN_FACEUP_RIGHT_1` |  | 1 | 1 | – | – |
| 30 | 6 |  | 44231E | 136430 | `N_RUN_FACEUP_LEFT_2` |  | 1 | 1 | 2 | – |
| 30 | 7 |  | 44232D | 136434 | `N_RUN_FACEUP_RIGHT_2` |  | 1 | 1 | – | – |
| 30 | 8 |  | 44233C | 136438 | `N_BLOCK_4` |  | 1 | 1 | 2 | – |
| 30 | 9 |  | 44234B | 136441 | `N_STAND_FACEUP_STAND_3` |  | – | – | – | – |
| 30 | 10 |  | 44235A | 136444 | `N_RUN_FACEUP_FRONT_3` |  | – | – | – | – |
| 30 | 11 |  | 442369 | 136447 | `N_RUN_FACEUP_BACK_3` |  | – | – | – | – |
| 30 | 12 |  | 442378 | 136450 | `N_RUN_FACEUP_LEFT_3` |  | – | – | – | – |
| 30 | 13 |  | 442387 | 136453 | `N_RUN_FACEUP_RIGHT_3` |  | – | – | – | – |
| 30 | 20 |  | 4422C7 | 136410 | `N_STAND_FACEUP_STAND_1` |  | 1 | 1 | 2 | – |
| 30 | 21 |  | 4422D9 | 136414 | `N_RUN_FACEUP_FRONT_1` |  | 1 | 1 | – | – |
| 30 | 22 |  | 4422EB | 136418 | `N_RUN_FACEUP_BACK_1` |  | 1 | 1 | – | – |
| 30 | 23 |  | 4422FD | 136422 | `N_RUN_FACEUP_LEFT_1` |  | 1 | 1 | – | – |
| 30 | 24 |  | 44230F | 136426 | `N_RUN_FACEUP_RIGHT_1` |  | 1 | 1 | – | – |
| 30 | 25 |  | 44231E | 136430 | `N_RUN_FACEUP_LEFT_2` |  | 1 | 1 | 2 | – |
| 30 | 26 |  | 44232D | 136434 | `N_RUN_FACEUP_RIGHT_2` |  | 1 | 1 | – | – |
| 30 | 27 |  | 44233C | 136438 | `N_BLOCK_4` |  | 1 | 1 | 2 | – |
| 31 | 1 |  | 443C92 | 136464 | `B_BACKDOWN_STOP_RIGHT_1` |  | 1 | 1 | – | – |
| 31 | 2 |  | 443CA4 | 136467 | `B_BACKDOWN_DRIBBLE_RIGHT_1` |  | 1 | 1 | – | – |
| 31 | 3 |  | 443CB6 | 136470 | `B_BACKDOWN_MOVE_RIGHT_1` |  | 1 | 1 | – | – |
| 31 | 4 |  | 443CC8 | 136473 | `B_BACKDOWN_MOVE_RIGHT_2` |  | 1 | 1 | – | – |
| 31 | 5 |  | 443CDA | 136464 | `B_BACKDOWN_STOP_RIGHT_1` |  | 1 | 1 | – | – |
| 31 | 6 |  | 443CEC | 136476 | `B_POWERDRIBBLE_TRIPLE_READY_1` |  | 1 | 1 | – | – |
| 31 | 7 |  | 443CFE | 136479 | `B_DS_READY_STOP_1` |  | 1 | 1 | – | – |
| 31 | 8 |  | 443D10 | 136482 | `B_BACKDOWN_MOVE_RIGHT_3` |  | 1 | 1 | – | – |
| 31 | 9 |  | 443D1F | 136485 | `B_BACKDOWN_MOVE_RIGHT_4` |  | 1 | 1 | – | – |
| 31 | 10 |  | 443D2E | 136488 | `B_BACKDOWN_MOVE_RIGHT_5` |  | 1 | 1 | – | – |
| 31 | 11 |  | 443D3D | 136491 | `B_BACKDOWN_MOVE_RIGHT_6` |  | 1 | 1 | – | – |
| 31 | 12 |  | 443D4C | 136494 | `N_BACKDOWN_MOVED_RIGHT_1` |  | 1 | 1 | – | – |
| 31 | 13 |  | 443D5B | 136497 | `N_BACKDOWN_MOVED_RIGHT_2` |  | 1 | 1 | – | – |
| 31 | 14 |  | 443D6A | 137155 | `N_BACKDOWN_MOVED_RIGHT_3` |  | 1 | 1 | – | – |
| 31 | 15 |  | 443D79 | 136502 | `N_PULLINGCHAIR_D_LEFT_1` |  | 1 | 1 | 2 | – |
| 31 | 16 |  | 443D88 | 136505 | `N_PULLINGCHAIR_O_SLIP_1` |  | 1 | 1 | – | – |
| 32 | 1 |  | 443DC8 | 136515 | `N_STAND_PASSREQ_1` |  | 1 | 1 | – | – |
| 32 | 2 |  | 443DD7 | 136518 | `N_RUN_PASSREQ_FRONT_1` |  | 1 | 1 | – | – |
| 32 | 3 |  | 443DE6 | 136521 | `N_RUN_PASSREQ_BACK_1` |  | 1 | 1 | – | – |
| 32 | 4 |  | 443DF5 | 136524 | `N_RUN_PASSREQ_RIGHT_1` |  | 1 | 1 | – | – |
| 32 | 5 |  | 443E04 | 136527 | `N_RUN_PASSREQ_LEFT_1` |  | 1 | 1 | – | – |
| 33 | 1 |  | 444042 | 136537 | `B_STAND_PIVOT_LEFT_BACK_45_1` |  | 1 | 1 | – | – |
| 33 | 2 |  | 444054 | 136540 | `B_STAND_PIVOT_LEFT_BACK_90_1` |  | 1 | 1 | – | – |
| 33 | 3 |  | 444066 | 136543 | `B_STAND_PIVOT_LEFT_BACK_135_1` |  | – | – | – | – |
| 33 | 4 |  | 444078 | 136546 | `B_STAND_PIVOT_LEFT_BACK_180_1` |  | 1 | 1 | – | – |
| 33 | 5 |  | 44408A | 136549 | `B_STAND_PIVOT_LEFT_FRONT_45_1` |  | 1 | 1 | – | – |
| 33 | 6 |  | 44409C | 136552 | `B_STAND_PIVOT_LEFT_FRONT_90_1` |  | 1 | 1 | – | – |
| 33 | 7 |  | 4440AE | 136555 | `B_STAND_PIVOT_LEFT_FRONT_135_1` |  | – | – | – | – |
| 33 | 8 |  | 4440C0 | 136558 | `B_STAND_PIVOT_LEFT_FRONT_180_1` |  | 1 | 1 | – | – |
| 33 | 9 |  | 4440D2 | 136561 | `B_STAND_PIVOT_RIGHT_BACK_45_1` |  | 1 | 1 | – | – |
| 33 | 10 |  | 4440E4 | 136564 | `B_STAND_PIVOT_RIGHT_BACK_90_1` |  | 1 | 1 | – | – |
| 33 | 11 |  | 4440F6 | 136567 | `B_STAND_PIVOT_RIGHT_BACK_135_1` |  | – | – | – | – |
| 33 | 12 |  | 444108 | 136570 | `B_STAND_PIVOT_RIGHT_BACK_180_1` |  | 1 | 1 | – | – |
| 33 | 13 |  | 44411A | 136573 | `B_STAND_PIVOT_RIGHT_FRONT_45_1` |  | 1 | 1 | – | – |
| 33 | 14 |  | 44412C | 136576 | `B_STAND_PIVOT_RIGHT_FRONT_90_1` |  | 1 | 1 | – | – |
| 33 | 15 |  | 44413E | 136579 | `B_STAND_PIVOT_RIGHT_FRONT_135_1` |  | – | – | – | – |
| 33 | 16 |  | 44414D | 136582 | `B_STAND_PIVOT_RIGHT_FRONT_180_1` |  | 1 | 1 | – | – |
| 33 | 17 |  | 44415C | 136585 | `B_STAND_PIVOT_LEFT_FRONT_0_1` |  | 1 | 1 | – | – |
| 33 | 18 |  | 44416B | 136588 | `B_TH_PIVOT_LEFT_FRONT_0_1` |  | 1 | 1 | – | – |
| 33 | 19 |  | 44417A | 136591 | `B_TH_PIVOT_LEFT_FRONT_90_1` |  | 1 | 1 | – | – |
| 33 | 20 |  | 444189 | 136594 | `B_TH_PIVOT_LEFT_FRONT_180_1` |  | 1 | 1 | – | – |
| 33 | 21 |  | 444198 | 136597 | `B_TH_PIVOT_LEFT_FRONT_45_1` |  | 1 | 1 | – | – |
| 33 | 22 |  | 4441A7 | 136600 | `B_TH_PIVOT_LEFT_BACK_45_1` |  | 1 | 1 | – | – |
| 33 | 23 |  | 4441B6 | 136603 | `B_TH_PIVOT_LEFT_BACK_90_1` |  | 1 | 1 | – | – |
| 34 | 1 |  | 43E896 | 136615 | `N_COLLISION_D_SLIP_1` |  | 1 | 1 | – | – |
| 34 | 2 |  | 43E8A5 | 136615 | `N_COLLISION_D_SLIP_1` |  | 1 | 1 | – | – |
| 34 | 3 |  | 43E8B4 | 136618 | `N_COLLISION_D_PUSHED_1` |  | 1 | 1 | – | – |
| 34 | 4 |  | 43E8C3 | 136621 | `N_BLOCKED_2` |  | 1 | 1 | – | – |
| 34 | 5 |  | 43E8D2 | 136624 | `N_BLOCKED_2_C` |  | 1 | 1 | – | – |
| 34 | 6 |  | 43E8E1 | 136627 | `N_CHECK_PUSHED_1` |  | 1 | 1 | – | – |
| 34 | 7 |  | 43E8F0 | 137155 | `N_BACKDOWN_MOVED_RIGHT_3` |  | 1 | 1 | – | – |
| 34 | 8 |  | 43E8FF | 136632 | `N_BLOCKED_3_D` |  | 1 | 1 | 2 | – |
| 35 | 1 |  | 443E3C | 136642 | `N_SHOOT_AFTER_1` |  | 1 | 1 | – | – |
| 35 | 2 |  | 443E4B | 136645 | `N_SHOOT_AFTER_2` |  | 1 | 2 | – | – |
| 35 | 3 |  | 443E5A | 136649 | `N_GOALIN_AFTER_1` |  | 1 | 2 | – | – |
| 36 | 1 |  | 443E9E | 136649 | `N_GOALIN_AFTER_1` |  | 1 | 2 | – | – |
| 36 | 2 |  | 443EB0 | 136661 | `EVENT_CEREMONY_WIN_01` |  | 1 | 1 | – | – |
| 36 | 3 |  | 443EC2 | 136664 | `EVENT_CEREMONY_WIN_02` |  | 1 | 1 | – | – |
| 36 | 4 |  | 443ED4 | 136669 | `EVENT_CEREMONY_WIN_03` |  | – | – | – | – |
| 36 | 5 |  | 443EE6 | 136672 | `EVENT_CEREMONY_WIN_04` |  | – | – | – | – |
| 36 | 6 |  | 443EF8 | 136675 | `EVENT_CEREMONY_TEAM01_1` |  | – | – | – | – |
| 36 | 7 |  | 443F0A | 136678 | `EVENT_CEREMONY_TEAM01_2` |  | – | – | – | – |
| 36 | 8 |  | 443F19 | 136681 | `EVENT_CEREMONY_TEAM01_3` |  | – | – | – | – |
| 36 | 9 |  | 443F28 | 136684 | `EVENT_CEREMONY_TEAM02_1` |  | 1 | 1 | – | – |
| 36 | 10 |  | 443F37 | 136687 | `EVENT_CEREMONY_TEAM02_2` |  | 1 | 1 | – | – |
| 36 | 11 |  | 443F46 | 136690 | `EVENT_CEREMONY_TEAM02_3` |  | 1 | 1 | – | – |
| 36 | 12 |  | 443F55 | 136693 | `EVENT_CEREMONY_TEAM03_1` |  | – | – | – | – |
| 36 | 13 |  | 443F64 | 136696 | `EVENT_CEREMONY_TEAM03_2` |  | – | – | – | – |
| 36 | 14 |  | 443F73 | 136669 | `EVENT_CEREMONY_WIN_03` |  | – | – | – | – |
| 36 | 15 |  | 443F82 | 136669 | `EVENT_CEREMONY_WIN_03` |  | – | – | – | – |
| 37 | 1 |  | 443FB1 | 136705 | `N_VICTORY_1` |  | – | – | – | – |
| 37 | 2 |  | 443FC0 | 136709 | `N_VICTORY_2` |  | – | – | – | – |
| 38 | 1 |  | 443FEF | 136715 | `N_LOSE_1` |  | – | – | – | – |
| 38 | 2 |  | 443FFE | 136719 | `N_LOSE_2` |  | – | – | – | – |
| 44 | 1 |  | 4441FA | 136726 | `SPECIALK_INGAME_M1` |  | – | – | – | – |
| 44 | 2 |  | 44420C | 136729 | `SPECIALK_INGAME_M2` |  | – | – | – | – |
| 44 | 3 |  | 44421E | 136732 | `SPECIALK_INGAME_M3` |  | – | – | – | – |
| 44 | 4 |  | 444230 | 136735 | `SPECIALK11_INGAME_M1` |  | – | – | – | – |
| 44 | 5 |  | 444242 | 136738 | `SPECIALK11_INGAME_M2` |  | – | – | – | – |
| 44 | 6 |  | 444254 | 136741 | `SPECIALK11_INGAME_M3` |  | – | – | – | – |
| 44 | 7 |  | 444266 | 136744 | `SPECIALK16_INGAME_M1` |  | – | – | – | – |
| 44 | 8 |  | 444278 | 136747 | `SPECIALK16_INGAME_M2` |  | – | – | – | – |
| 44 | 9 |  | 44428A | 136750 | `SPECIALK16_M1_MATCHING1` |  | – | – | – | – |
| 44 | 10 |  | 444299 | 136753 | `SPECIALK17_M1_MATCHING1` |  | – | – | – | – |
| 44 | 11 |  | 4442A8 | 136756 | `SPECIALK18_M1_MATCHING1` |  | – | – | – | – |
| 44 | 12 |  | 4442B7 | 136759 | `SPECIALK19_M1_MATCHING1` |  | – | – | – | – |
| 44 | 13 |  | 4442C6 | 136762 | `SPECIALK20_M1_MATCHING1` |  | – | – | – | – |
| 44 | 14 |  | 4442D5 | 136765 | `SPECIALK21_M1_MATCHING1` |  | – | – | – | – |
| 44 | 15 |  | 4442E4 | 136768 | `SPECIALK22_INGAME_M1` |  | – | – | – | – |
| 44 | 16 |  | 4442F3 | 136771 | `SPECIALK22_INGAME_M2` |  | – | – | – | – |
| 44 | 17 |  | 444302 | 136774 | `SPECIALK22_INGAME_M3` |  | – | – | – | – |
| 45 | 101 |  | 43F206 | 136784 | `N_MOTION_DANCE1_VS` |  | 1 | 1 | – | 2 |
| 45 | 102 |  | 43F218 | 136787 | `N_MOTION_DANCE2_VS` |  | 1 | 1 | – | 2 |
| 45 | 103 |  | 43F22A | 136790 | `N_MOTION_HELLO1_VS` |  | 1 | 1 | – | 2 |
| 45 | 104 |  | 43F23C | 136793 | `N_MOTION_HIPHOP1_VS` |  | 1 | 1 | – | 2 |
| 45 | 105 |  | 43F24E | 136796 | `N_MOTION_HIPHOP2_VS` |  | 1 | 1 | – | 2 |
| 45 | 106 |  | 43F260 | 136799 | `N_MOTION_HIPHOP3_VS` |  | 1 | 1 | – | 2 |
| 45 | 107 |  | 43F272 | 136802 | `N_MOTION_SLEEP_VS` |  | 1 | 1 | – | 2 |
| 45 | 108 |  | 43F284 | 136805 | `N_MOTION_SLEEP_2_VS` |  | 1 | 1 | – | 2 |
| 45 | 109 |  | 43F296 | 136808 | `N_MOTION_SLEEP_3_VS` |  | 1 | 1 | – | 2 |
| 45 | 110 |  | 43F2A8 | 136811 | `N_MOTION_SITDOWN_VS` |  | 1 | 1 | – | 2 |
| 45 | 111 |  | 43F2BA | 136814 | `N_MOTION_SITDOWN_2_VS` |  | 1 | 1 | – | 2 |
| 45 | 112 |  | 43F2CC | 136817 | `N_MOTION_SITDOWN_3_VS` |  | 1 | 1 | – | 2 |
| 45 | 113 |  | 43F2DE | 136820 | `N_MOTION_DANCE3_VS` |  | 1 | 1 | – | 2 |
| 45 | 114 |  | 43F2F0 | 136823 | `N_MOTION_DANCE4_VS` |  | 1 | 1 | – | – |
| 45 | 115 |  | 43F302 | 136826 | `N_MOTION_DANCE5_VS` |  | 1 | 1 | – | – |
| 45 | 116 |  | 43F314 | 136829 | `N_MOTION_DANCE6_VS` |  | 1 | 1 | – | – |
| 45 | 117 |  | 43F326 | 136832 | `N_MOTION_DANCE7_VS` |  | 1 | 1 | – | – |
| 45 | 118 |  | 43F335 | 136835 | `N_TOUCHED_VS` |  | 1 | 1 | – | – |
| 45 | 119 |  | 43F344 | 136838 | `N_MOTION_WIN_VS` |  | – | – | – | – |
| 45 | 120 |  | 43F353 | 136841 | `N_MOTION_LOSE_VS` |  | – | – | – | – |
| 45 | 121 |  | 43F362 | 136844 | `N_MOTION_SOSI_1` |  | – | – | – | – |
| 45 | 122 |  | 43F371 | 136847 | `N_MOTION_SOSI_2` |  | – | – | – | – |
| 45 | 123 |  | 43F380 | 136850 | `N_MOTION_SOSI_3` |  | – | – | – | – |
| 45 | 124 |  | 43F38F | 136853 | `N_MOTION_SOSI_4` |  | – | – | – | – |
| 45 | 125 |  | 43F39E | 136856 | `N_MOTION_SOSI_5` |  | – | – | – | – |
| 46 | 101 |  | 43F3E2 | 136866 | `NPC_MOTION_INFO` |  | – | – | – | 1 |
| 46 | 102 |  | 43F3F4 | 136869 | `NPC_MOTION_BREAK_1` |  | – | – | – | 1 |
| 46 | 103 |  | 43F406 | 136872 | `NPC_MOTION_BREAK_1_2` |  | – | – | – | 1 |
| 46 | 104 |  | 43F418 | 136875 | `NPC_MOTION_BREAK_1_3` |  | – | – | – | 1 |
| 46 | 105 |  | 43F42A | 136878 | `NPC_MOTION_BREAK_2` |  | – | – | – | 1 |
| 46 | 106 |  | 43F43C | 136881 | `NPC_MOTION_BREAK_2_2` |  | – | – | – | 1 |
| 46 | 107 |  | 43F44E | 136884 | `NPC_MOTION_BREAK_2_3` |  | – | – | – | 1 |
| 46 | 108 |  | 43F460 | 136887 | `NPC_MOTION_BREAK_3` |  | – | – | – | 1 |
| 46 | 109 |  | 43F472 | 136890 | `NPC_MOTION_BREAK_3_2` |  | – | – | – | 1 |
| 46 | 110 |  | 43F484 | 136893 | `NPC_MOTION_BREAK_3_3` |  | – | – | – | 1 |
| 46 | 111 |  | 43F496 | 136896 | `NPC_MOTION_SHAKE` |  | – | – | – | 1 |
| 46 | 112 |  | 43F4A8 | 136899 | `NPC_MOTION_CHARMING_1` |  | – | – | – | 1 |
| 46 | 113 |  | 43F4BA | 136902 | `NPC_MOTION_CHARMING_2` |  | – | – | – | 1 |
| 46 | 114 |  | 43F4CC | 136905 | `NPC_MOTION_YAWN` |  | – | – | – | 1 |
| 46 | 115 |  | 43F4DE | 136908 | `NPC_MOTION_ANGRY` |  | – | – | – | 1 |
| 46 | 116 |  | 43F4F0 | 136911 | `NPC_MOTION_BARK` |  | – | – | – | 1 |
| 46 | 117 |  | 43F502 | 136914 | `NPC_MOTION_BITETAIL` |  | – | – | – | 1 |
| 46 | 118 |  | 43F514 | 136917 | `NPC_MOTION_HIPS` |  | – | – | – | 1 |
| 46 | 119 |  | 43F526 | 136920 | `NPC_MOTION_SCRATCH` |  | – | – | – | 1 |
| 46 | 131 |  | 43F538 | 136923 | `NPC_MOTION_MIX1` |  | – | – | – | 1 |
| 46 | 132 |  | 43F54A | 136926 | `NPC_MOTION_MIX2` |  | – | – | – | 1 |
| 46 | 133 |  | 43F55C | 136929 | `NPC_MOTION_MIX3` |  | – | – | – | 1 |
| 46 | 134 |  | 43F56E | 136932 | `NPC_MOTION_DANCE1` |  | – | – | – | 1 |
| 46 | 135 |  | 43F580 | 136935 | `NPC_MOTION_DANCE2` |  | – | – | – | 1 |
| 46 | 136 |  | 43F592 | 136938 | `NPC_MOTION_SCOLD` |  | – | – | – | 3 |
| 46 | 141 |  | 43F5A4 | 136941 | `NPC_MOTION_OX_START` |  | – | – | – | 2 |
| 46 | 142 |  | 43F5B6 | 136944 | `NPC_MOTION_OX_READY` |  | – | – | – | 2 |
| 46 | 143 |  | 43F5C8 | 136947 | `NPC_MOTION_OX_GO` |  | – | – | – | 2 |
| 46 | 144 |  | 43F5DA | 136950 | `NPC_MOTION_OX_TIMEOUT` |  | – | – | – | 2 |
| 46 | 145 |  | 43F5EC | 136953 | `NPC_MOTION_OX_TURE` |  | – | – | – | 2 |
| 46 | 146 |  | 43F5FE | 136956 | `NPC_MOTION_OX_FALSE` |  | – | – | – | 2 |
| 46 | 147 |  | 43F610 | 136959 | `NPC_MOTION_OX_CONGRATULATION` |  | – | – | – | 2 |
| 46 | 148 |  | 43F622 | 136962 | `NPC_SOSI_THEBOYS` |  | – | – | – | – |
| 46 | 149 |  | 43F634 | 136965 | `ST_DJ_0ENT` |  | – | – | – | 1 |
| 46 | 150 |  | 43F646 | 136968 | `ST_DJ_1BASE_1` |  | – | – | – | 1 |
| 46 | 151 |  | 43F655 | 136971 | `ST_DJ_2BURNING_2` |  | – | – | – | 1 |
| 46 | 152 |  | 43F664 | 136974 | `ST_DJ_3GESTURE_1` |  | – | – | – | 1 |
| 46 | 153 |  | 43F673 | 136977 | `ST_DJ_4GESTURE_2` |  | – | – | – | 1 |
| 46 | 154 |  | 43F682 | 136980 | `ST_DJ_5GESTURE_3` |  | – | – | – | 1 |
| 46 | 155 |  | 43F691 | 136983 | `ST_DJ_6GESTURE_5` |  | – | – | – | 1 |
| 46 | 156 |  | 43F6A0 | 136986 | `ST_DJ_7GESTURE_7` |  | – | – | – | 1 |
| 46 | 157 |  | 43F6AF | 136989 | `ST_DJ_8CHEER_1` |  | – | – | – | 1 |
| 46 | 158 |  | 43F6BE | 136992 | `ST_DJ_9CHEER_2` |  | – | – | – | 1 |
| 47 | 111 |  | 43EFE1 | 137002 | `N_JUMP_FRONT_VS` |  | 1 | 1 | – | – |
| 47 | 112 |  | 43EFF0 | 137005 | `N_JUMP_FRONT_RIGHT_VS` |  | 1 | 1 | – | – |
| 47 | 113 |  | 43EFFF | 137008 | `N_JUMP_RIGHT_VS` |  | 1 | 1 | – | – |
| 47 | 114 |  | 43F00E | 137011 | `N_JUMP_BACK_RIGHT_VS` |  | 1 | 1 | – | – |
| 47 | 115 |  | 43F01D | 137014 | `N_JUMP_BACK_VS` |  | 1 | 1 | – | – |
| 47 | 116 |  | 43F02C | 137017 | `N_JUMP_BACK_LEFT_VS` |  | 1 | 1 | – | – |
| 47 | 117 |  | 43F03B | 137020 | `N_JUMP_LEFT_VS` |  | 1 | 1 | – | – |
| 47 | 118 |  | 43F04A | 137023 | `N_JUMP_FRONT_LEFT_VS` |  | 1 | 1 | – | – |
| 48 | 108 |  | 43F08E | 137033 | `N_FALL_VS` |  | – | – | – | 2 |
| 48 | 111 |  | 43F09D | 137036 | `N_FALL_FRONT_VS` |  | 1 | 1 | – | – |
| 48 | 112 |  | 43F0AC | 137039 | `N_FALL_FRONT_RIGHT_VS` |  | 1 | 1 | – | – |
| 48 | 113 |  | 43F0BB | 137042 | `N_FALL_RIGHT_VS` |  | 1 | 1 | – | – |
| 48 | 114 |  | 43F0CA | 137045 | `N_FALL_BACK_RIGHT_VS` |  | 1 | 1 | – | – |
| 48 | 115 |  | 43F0D9 | 137048 | `N_FALL_BACK_VS` |  | 1 | 1 | – | – |
| 48 | 116 |  | 43F0E8 | 137051 | `N_FALL_BACK_LEFT_VS` |  | 1 | 1 | – | – |
| 48 | 117 |  | 43F0F7 | 137054 | `N_FALL_LEFT_VS` |  | 1 | 1 | – | – |
| 48 | 118 |  | 43F106 | 137057 | `N_FALL_FRONT_LEFT_VS` |  | 1 | 1 | – | – |
| 49 | 109 |  | 43F14A | 137067 | `N_LANDING_VS` |  | – | – | – | 2 |
| 49 | 111 |  | 43F159 | 137070 | `N_LANDING_FRONT_VS` |  | 1 | 1 | – | – |
| 49 | 112 |  | 43F168 | 137073 | `N_LANDING_FRONT_RIGHT_VS` |  | 1 | 1 | – | – |
| 49 | 113 |  | 43F177 | 137076 | `N_LANDING_RIGHT_VS` |  | 1 | 1 | – | – |
| 49 | 114 |  | 43F186 | 137079 | `N_LANDING_BACK_RIGHT_VS` |  | 1 | 1 | – | – |
| 49 | 115 |  | 43F195 | 137082 | `N_LANDING_BACK_VS` |  | 1 | 1 | – | – |
| 49 | 116 |  | 43F1A4 | 137085 | `N_LANDING_BACK_LEFT_VS` |  | 1 | 1 | – | – |
| 49 | 117 |  | 43F1B3 | 137088 | `N_LANDING_LEFT_VS` |  | 1 | 1 | – | – |
| 49 | 118 |  | 43F1C2 | 137091 | `N_LANDING_FRONT_LEFT_VS` |  | 1 | 1 | – | – |
| 50 | 101 |  | 43EF8E | 137100 | `N_TOUCH_VS` |  | 1 | 1 | – | – |
| 50 | 102 |  | 43EF9D | 137104 | `N_TOUCH_RUN_FRONT_VS` |  | 1 | 1 | – | – |
| 51 | 101 |  | 444328 | 137109 | `N_RUN_FAKE_1` |  | 1 | 1 | 2 | – |
| 52 | 1 |  | 4423C7 | 137116 | `N_STAND_DE_3` |  | 1 | 1 | 2 | – |
| 52 | 2 |  | 4423D6 | 137120 | `N_STAND_CHECK_1` |  | 1 | 1 | 2 | – |
| 52 | 3 |  | 442412 | 137123 | `N_RUN_SHOOTMARK_FRONT_1` |  | 1 | 1 | – | – |
| 52 | 4 |  | 4423E5 | 137126 | `N_RUN_SHOOTMARK_BACK_1` |  | 1 | 1 | – | – |
| 52 | 5 |  | 4423F4 | 137129 | `N_RUN_SHOOTMARK_LEFT_1` |  | 1 | 1 | – | – |
| 52 | 6 |  | 442403 | 137132 | `N_RUN_SHOOTMARK_RIGHT_1` |  | 1 | 1 | – | – |
| 53 | 1 |  | 44434E | 137140 | `N_SHOULDER_TACKLE_1` |  | 1 | 1 | – | – |
| 54 | 1 |  | 4443D1 | 137148 | `N_COLLISION_D_PUSHED_2` |  | 1 | 1 | – | – |
| 54 | 2 |  | 4443D1 | 137148 | `N_COLLISION_D_PUSHED_2` |  | 1 | 1 | – | – |
| 54 | 3 |  | 4443D1 | 137148 | `N_COLLISION_D_PUSHED_2` |  | 1 | 1 | – | – |
| 54 | 4 |  | 4443E0 | 137151 | `N_COLLISION_D_PUSHED_3` |  | 1 | 1 | – | – |
| 54 | 5 |  | 4443EF | 137155 | `N_BACKDOWN_MOVED_RIGHT_3` |  | 1 | 1 | – | – |
| 54 | 6 |  | 444392 | 137158 | `N_RUN_ATTACK_STOP_RIGHT_2` |  | 1 | 1 | – | – |
| 54 | 7 |  | 4443A4 | 137161 | `N_RUN_ATTACK_MOVE_RIGHT_1` |  | 1 | 1 | – | – |
| 54 | 8 |  | 4443B3 | 137166 | `N_COLLISION_O_PUSH_1` |  | 1 | 1 | – | – |
| 54 | 9 |  | 4443B3 | 137166 | `N_COLLISION_O_PUSH_1` |  | 1 | 1 | – | – |
| 54 | 10 |  | 4443C2 | 137166 | `N_COLLISION_O_PUSH_1` |  | 1 | 1 | – | – |
| 54 | 11 |  | 4443FE | 137185 | `N_BREAKTHROUGH_READY` |  | 1 | 1 | – | – |
| 54 | 12 |  | 44440D | 137171 | `N_BREAKTHROUGH_LEFT_1` |  | 1 | 1 | – | – |
| 54 | 13 |  | 44441C | 137174 | `N_BREAKTHROUGH_RIGHT_1` |  | 1 | 1 | – | – |
| 55 | 1 |  | 444451 | 137185 | `N_BREAKTHROUGH_READY` |  | 1 | 1 | – | – |
| 55 | 2 |  | 444460 | 137189 | `B_DRIVEIN_DRIBBLE_LEFT_2` |  | 2 | 2 | 2 | – |
| 55 | 3 |  | 44446F | 137193 | `B_DRIVEIN_DRIBBLE_RIGHT_2` |  | 2 | 2 | – | – |
