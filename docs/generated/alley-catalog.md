# 30 個號，51 段，兩種不同的 Alleyoop

[空中接力](../alley.md) · [傳接球](../passing.md) · [搶板](../rebound.md) · [投籃與助攻](../assist.md) · [量表](../gauge.md) · [工具](../../tools/audit/alley_catalog.py)

## 從選名反查，不能只搜片名

把 [43E550](motions.md) 內含 `ALLEY` 或 `HOOKUP` 的直接指派全部取出，讀 `4459C0` 前的字串並核對 C。表末兩欄是按 [BML](timelines.md) M、F 逐字查到的段序，從 0 起，**不是跨檔的編號**。完整檔名見 `alley-motion`。


| 組:號 | 複製 VA | 逐字名 | M | F |
| --- | --- | --- | --- | --- |
| 7:18 | 44345F | N_RUN_ALLEYOOP_JUMP_SHORT_1 | 331 | — |
| 7:19 | 443471 | N_RUN_ALLEYOOP_JUMP_LONG_1 | 328 | 335 |
| 7:20 | 443483 | N_RUN_ALLEYOOP_JUMP_LONG_2 | 329 | 336 |
| 7:42 | 4435FA | N_STAND_3PALLEYOOP_JUMP_1 | 61 | 59 |
| 9:59 | 442A25 | B_RUN_ALLEYOOP_PASS_1 | 104 | 104 |
| 9:60 | 442A37 | B_STAND_ALLEYOOP_PASS_1 | 149 | 147 |
| 9:61 | 442A49 | B_RUN_DRIVEIN_HOOKUP_RIGHT_1 | 139 | 138 |
| 9:62 | 442A5B | B_STAND_LAYUP_HOOKUP_1 | 210 | 207 |
| 9:63 | 442A6D | B_RUN_ALLEYOOP_PASS_1 | 104 | 104 |
| 9:64 | 442A7F | B_STAND_ALLEYOOP_PASS_1 | 149 | 147 |
| 9:92 | 442C2F | B_STAND_3PALLEYOOP_PASS_1 | 59 | 61 |
| 11:53 | 440F85 | B_RUN_ALLEYOOP_DUNK_SHORT_1 | 103 | — |
| 11:54 | 440FAC | B_RUN_ALLEYOOP_SHOT_SHORT_1 | 106 | — |
| 11:55 | 440FD3 | B_RUN_ALLEYOOP_DUNK_LONG_1 | 100 | 102 |
| 11:56 | 440FFA | B_RUN_ALLEYOOP_SHOT_LONG_1 | 105 | 105 |
| 11:64 | 44106F | B_RUN_ALLEYOOP_DUNK_LONG_2 | 101 | 103 |
| 11:142 | 441AC3 | B_STAND_3PALLEYOOP_SHORT_1 | 60 | 62 |
| 18:22 | 443BC4 | B_RUN_ALLEYOOP_DUNK_1 | 59 | 49 |
| 18:23 | 443BD6 | B_RUN_ALLEYOOP_DUNK_2 | 60 | 50 |
| 18:24 | 443BE5 | B_RUN_ALLEYOOP_DUNK_3 | 52 | 51 |
| 18:25 | 443BF4 | B_RUN_ALLEYOOP_DUNK_4 | 63 | 32 |
| 18:26 | 443C03 | B_RUN_ALLEYOOP_DUNK_5 | 64 | 33 |
| 18:27 | 443C12 | B_RUN_ALLEYOOP_DUNK_6 | 65 | 34 |
| 18:28 | 443C21 | B_RUN_ALLEYOOP_LAYUP_1 | 53 | 35 |
| 18:29 | 443C30 | B_RUN_ALLEYOOP_LAYUP_2 | 54 | 36 |
| 18:30 | 443C3F | B_RUN_ALLEYOOP_LAYUP_3 | 58 | 37 |
| 18:31 | 443C4E | B_RUN_ALLEYOOP_LAYUP_4 | 66 | 38 |
| 24:1 | 44079A | B_RUN_ALLEYOOP_PASS_1 | 104 | 104 |
| 24:7 | 4407A9 | B_STAND_ALLEYOOP_PASS_2 | 61 | 68 |
| 24:8 | 4407B8 | B_STAND_ALLEYOOP_PASS_RIGHT_1 | 62 | 66 |

* 5 組共 30 個號，只有 27 個名字。`9:59 / 63 / 24:1`、`9:60 / 64` 各組同名；不是同一個選名呼點。F 缺 7:18、11:53、54。其餘 57 格各一段，合併同檔同段才是 51。不替缺段猜替代名。
* `9:61/62` 叫 HOOKUP。它們與 `9:59/60` 都能在[接者](alley-link.md)寫 7:19。`24:1` 同名也不代表 [5488B0](passing-special.md) 會選 1。

## 反過來從檔案查

同條件掃所有檔名下的段名，有 74 段、293 個檔內鍵。M/F 外另有 16 段在 skill、skill2，連同下列 7 段都不計入前述 51。`exactCodes` 純對名，`pairs` 還要求 M/F。


| 檔#段 | M/F 另名 | 檔序 |
| --- | --- | --- |
| sap/c_common_3.sap#102 | B_RUN_ALLEYOOP_DUNK_LONG_2---q | BlockStart,Block,ShootOut,SnDunk,SnLanding |
| sap/c_common_3.sap#140 | B_RUN_DRIVEIN_HOOKUP_RIGHT_1-1 | PassOut,SnAlleyoop,SnLanding |
| sap/c_common_3.sap#330 | N_RUN_ALLEYOOP_JUMP_LONG_2---q | SnJump,PassIn,SnCatch,Alleyoop,BlockStart,Block,SnLanding,AniEnd |
| sap8/c_common_3.sap#69 | B_STAND_ALLEYOOP_PASS_LEFT_1 | PassOut |
| sap_f/c_female_1.sap#0 | -B_RUN_DRIVEIN_HOOKUP_RIGHT_1 | PassOut,SnAlleyoop,SnLanding |
| sap_f/c_female_1.sap#278 | MOVE_PG_HOOKUP | — |
| sap_f8/c_female_1.sap#67 | B_STAND_ALLEYOOP_PASS_LEFT_1 | PassOut |

* 全目錄只取事件名精確相等：`Alleyoop` 8 筆，`SnAlleyoop` 10 筆，全部落在這 74 段。前者含 `---q`，後者含兩段 HOOKUP 另名。見[三種聲音來源](alley-sound.md)。`AniEnd` 也有 8 筆，拼法與程式合成的 `AnimEnd` 不同。
* `alley-atoms` 的 offset 是該筆 69 B 記錄之首，word 為檔序四 byte。另讀 42 次 [ORIGIN 與 BALL](jumper-origin.md) 兩軌，限 61 軌、第 59、60 軌的鍵數都等於幀數（從 0 起算軌號）。M 的 7:19 在 `Alleyoop` 近鍵 27，ORIGIN 為 `0.00014984889,1.5093893,-2.669349`。這些是**檔內樣本**，不是當步 C+1212 或球位。
