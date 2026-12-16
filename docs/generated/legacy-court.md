# 舊名稱與台版場上動作

[跨版判讀](../legacy.md) · [方向與號碼](legacy-ids.md) · [欄位](legacy-layout.md) · [工具](../../tools/audit/legacy_court.py)

舊 `FreeStyle.h` 是 pdbripper 產物。以下三個類別各有兩份宣告；逐行核對大括號內的內容與類別 Size 後才取第一份。方法旁的 `Offset=0x0 Size=…` 不當資料欄或台版 VA。

| 記號 | 舊類別 | H 起點 | 舊 Size |
| --- | --- | --- | --- |
| C | CLogicCharacter | 40288 / 40887 | 0x700 |
| B | CLogicBall | 75908 / 75978 | 0x560 |
| L | CLogicLayer_Game | 81519 / 81798 | 0x2d0 |

## 五種場上動作

P 是舊 `PacketDef.h`。左兩組行號依次找 H 的 `CLogicCharacter::SendState_X`、`StateFlow_XStart` 及 `CLogicLayer_Game::SendPacket_X`、`ProcessPacket_X`。括號計 C++ 形參，含分解器、參考、向量各一；**不是**台版欄數，也不由宣告位置算 v 槽。

| C2H | 舊名 | 舊狀態送／起 | 舊層送／收（形參個數） | 台組 | v | Game／Practice 寫 | Host／Game 讀 | 套用 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1007 | Shoot P32 | 40659 / 40718 | 81649 (10) / 81650 (12) | 11/12 | 28 | A1BDA0 / 991450 | A4F950 / A1C150 | 4E2E80 |
| 1008 | Block P33 | 40660 / 40743 | 81651 (8) / 81652 (10) | 19 | 29 | A1D400 / 991AE0 | A50180 / A1D820 | 50CEC0 |
| 1011 | Rebound P36 | 40661 / 40750 | 81661 (5) / 81662 (7) | 16 | 34 | A1E200 / 991ED0 | A512D0 / A1E4E0 | 50F470 |
| 1016 | TipIn P41 | 40663 / 40761 | 81665 (8) / 81666 (10) | 18 | 36 | A1ECE0 / 992460 | A55C20 / A1F000 | 512230 |
| 1017 | TipOut P42 | 40662 / 40755 | 81663 (7) / 81664 (9) | 17 | 35 | A1E6A0 / 992130 | A56210 / A1EA60 | 511220 |

右欄沿 [court-queue](court-queue.md) 獨立核對三張 v 表、兩種寫端和回送路徑，PlayGround 與 Game 同寫。`legacy-actions` 的 `shape` 才是台版 helper 序列。套用點按當時組號分派，不用舊名選處理器。

## 組與號要分開

H 是舊 `FreeStyle.h`，Lua 是台版 `work_dreamAI/Script/system_const.lua`。C 為角色、B 為球。H 的 `CHARACTER_STATE_` 43 值（含 `INPUT_SIGNAL`、`STATE_MAX`）在 Lua 中同名同值；`BALL_STATE_` 五值只有 0 同名，其餘只按值並列。表中以角色和球分開編鍵。

舊 `STATE_TYPE_` 的 `TYPE_MAX` 在 H696、15272 都是 128。台版 `43E550` 有 1,160 個組號對、1,164 筆選名；4 筆號等於 128、206 筆更大。組 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55 也能選名。這不是說每個組都能進相同的比賽分派。

`legacy-states` 右五欄只算角色，按 [motions](motions.md) 的**選名列**計數，含條件與先寫後蓋；只有碼對欄去重。空白表示不適用；沒有選名不等於沒有這個狀態。

| 物件 | 值 | 舊名 | H 行 | Lua 名 | Lua 行 | 碼對 | 選名列 | 最大號 | =128 | >128 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C | 0 | STATE_NONE | 818 | STATE_NONE | 164 | 0 | 0 |  | 0 | 0 |
| C | 1 | STATE_STAND | 819 | STATE_STAND | 165 | 30 | 30 | 102 | 0 | 0 |
| C | 2 | STATE_MOVE | 820 | STATE_MOVE | 166 | 57 | 57 | 128 | 1 | 0 |
| C | 3 | STATE_HANDCHANGE | 821 | STATE_HANDCHANGE | 167 | 4 | 4 | 4 | 0 | 0 |
| C | 4 | STATE_COLLISION | 822 | STATE_COLLISION | 168 | 37 | 37 | 44 | 0 | 0 |
| C | 5 | STATE_TURN | 823 | STATE_TURN | 169 | 11 | 11 | 22 | 0 | 0 |
| C | 6 | STATE_ROTATE | 824 | STATE_ROTATE | 170 | 0 | 0 |  | 0 | 0 |
| C | 7 | STATE_PASSIN | 825 | STATE_PASSIN | 171 | 43 | 43 | 43 | 0 | 0 |
| C | 8 | STATE_PASSIN2 | 826 | STATE_PASSIN2 | 172 | 0 | 0 |  | 0 | 0 |
| C | 9 | STATE_PASSOUT | 827 | STATE_PASSOUT | 173 | 193 | 193 | 193 | 1 | 65 |
| C | 10 | STATE_PASSOUT2 | 828 | STATE_PASSOUT2 | 174 | 0 | 0 |  | 0 | 0 |
| C | 11 | STATE_SHOOT | 829 | STATE_SHOOT | 175 | 193 | 195 | 194 | 1 | 68 |
| C | 12 | STATE_SHOOT2 | 830 | STATE_SHOOT2 | 176 | 27 | 27 | 27 | 0 | 0 |
| C | 13 | STATE_SHOOTCLUTCH | 831 | STATE_SHOOTCLUTCH | 177 | 0 | 0 |  | 0 | 0 |
| C | 14 | STATE_DRSHOOT | 832 | STATE_DRSHOOT | 178 | 0 | 0 |  | 0 | 0 |
| C | 15 | STATE_GOSHOOT | 833 | STATE_GOSHOOT | 179 | 0 | 0 |  | 0 | 0 |
| C | 16 | STATE_REBOUND | 834 | STATE_REBOUND | 180 | 14 | 14 | 14 | 0 | 0 |
| C | 17 | STATE_TIPOUT | 835 | STATE_TIPOUT | 181 | 7 | 7 | 7 | 0 | 0 |
| C | 18 | STATE_TIPIN | 836 | STATE_TIPIN | 182 | 23 | 23 | 31 | 0 | 0 |
| C | 19 | STATE_BLOCK | 837 | STATE_BLOCK | 183 | 20 | 21 | 20 | 0 | 0 |
| C | 20 | STATE_BLOCKOUT | 838 | STATE_BLOCKOUT | 184 | 4 | 4 | 33 | 0 | 0 |
| C | 21 | STATE_STEALIN | 839 | STATE_STEALIN | 185 | 9 | 9 | 9 | 0 | 0 |
| C | 22 | STATE_STEALOUT | 840 | STATE_STEALOUT | 186 | 3 | 3 | 3 | 0 | 0 |
| C | 23 | STATE_CATCH | 841 | STATE_CATCH | 187 | 10 | 10 | 10 | 0 | 0 |
| C | 24 | STATE_ALLYOOP | 842 | STATE_ALLYOOP | 188 | 8 | 8 | 8 | 0 | 0 |
| C | 25 | STATE_DRIVEIN | 843 | STATE_DRIVEIN | 189 | 177 | 177 | 177 | 1 | 49 |
| C | 26 | STATE_CHECK | 844 | STATE_CHECK | 190 | 20 | 20 | 20 | 0 | 0 |
| C | 27 | STATE_CROSSOVER | 845 | STATE_CROSSOVER | 191 | 10 | 10 | 10 | 0 | 0 |
| C | 28 | STATE_SCREEN | 846 | STATE_SCREEN | 192 | 7 | 8 | 7 | 0 | 0 |
| C | 29 | STATE_FACEUP | 847 | STATE_FACEUP | 193 | 21 | 21 | 27 | 0 | 0 |
| C | 30 | STATE_BOXOUT | 848 | STATE_BOXOUT | 194 | 21 | 21 | 27 | 0 | 0 |
| C | 31 | STATE_BACKDOWN | 849 | STATE_BACKDOWN | 195 | 16 | 16 | 16 | 0 | 0 |
| C | 32 | STATE_PASSREQ | 850 | STATE_PASSREQ | 196 | 5 | 5 | 5 | 0 | 0 |
| C | 33 | STATE_PIVOT | 851 | STATE_PIVOT | 197 | 23 | 23 | 23 | 0 | 0 |
| C | 34 | STATE_DOWN | 852 | STATE_DOWN | 198 | 8 | 8 | 8 | 0 | 0 |
| C | 35 | STATE_SHOOTAFTER | 853 | STATE_SHOOTAFTER | 199 | 3 | 3 | 3 | 0 | 0 |
| C | 36 | STATE_GOALINAFTER | 854 | STATE_GOALINAFTER | 200 | 15 | 15 | 15 | 0 | 0 |
| C | 37 | STATE_VICTORY | 855 | STATE_VICTORY | 201 | 2 | 2 | 2 | 0 | 0 |
| C | 38 | STATE_LOSE | 856 | STATE_LOSE | 202 | 2 | 2 | 2 | 0 | 0 |
| C | 39 | STATE_DASHDRIBBLE | 857 | STATE_DASHDRIBBLE | 203 | 0 | 0 |  | 0 | 0 |
| C | 40 | STATE_RUNTOGETBALL | 858 | STATE_RUNTOGETBALL | 204 | 0 | 0 |  | 0 | 0 |
| C | 41 | INPUT_SIGNAL | 859 | INPUT_SIGNAL | 205 | 0 | 0 |  | 0 | 0 |
| C | 42 | STATE_MAX | 860 | STATE_MAX | 206 | 0 | 0 |  | 0 | 0 |
| C | 44 | — | — | — |  | 17 | 17 | 17 | 0 | 0 |
| C | 45 | — | — | — |  | 25 | 25 | 125 | 0 | 0 |
| C | 46 | — | — | — |  | 43 | 43 | 158 | 0 | 24 |
| C | 47 | — | — | — |  | 8 | 8 | 118 | 0 | 0 |
| C | 48 | — | — | — |  | 9 | 9 | 118 | 0 | 0 |
| C | 49 | — | — | — |  | 9 | 9 | 118 | 0 | 0 |
| C | 50 | — | — | — |  | 2 | 2 | 102 | 0 | 0 |
| C | 51 | — | — | — |  | 1 | 1 | 101 | 0 | 0 |
| C | 52 | — | — | — |  | 6 | 6 | 6 | 0 | 0 |
| C | 53 | — | — | — |  | 1 | 1 | 1 | 0 | 0 |
| C | 54 | — | — | — |  | 13 | 13 | 13 | 0 | 0 |
| C | 55 | — | — | — |  | 3 | 3 | 3 | 0 | 0 |
| B | 0 | BALLSTATE_NONE | 879 / 76686 | BALLSTATE_NONE | 62 |  |  |  |  |  |
| B | 1 | STATE_USEBALL | 880 / 76687 | BALLSTATE_USER | 63 |  |  |  |  |  |
| B | 2 | STATE_LOSEBALL | 881 / 76688 | BALLSTATE_LOSE | 64 |  |  |  |  |  |
| B | 3 | STATE_USEBALL_SHOOT | 882 / 76689 | BALLSTATE_SHOOT | 65 |  |  |  |  |  |
| B | 4 | STATE_USEBALL_PASS | 883 / 76690 | BALLSTATE_PASS | 66 |  |  |  |  |  |
