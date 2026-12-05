# 附錄 B — `sub_A60CD0` 的 88 個自有 handler（機器產出，無人工編輯）

> 由 `tools/s2c_survey.py` 產生。**這 88 個**是 `CLogicLayer_VSLobby::sub_A60CD0`
> **自己處理**的 opcode；另外 **129 個**是 `goto LABEL_133` 轉發給 InterfaceLayer。
>
> 「字串線索」欄是該 handler **函式體內**出現的字串常數（可用來判斷語意）。
> 空白的代表 handler 內沒有字串（純數值處理）。

| opcode | handler | 字串線索 |
|---:|---|---|
| 1024 | `00A71AC0` | T_MSG_NET_003 / %04u_%02u_%02u_%02u_%02u_%02u_LogOut.log |
| 5002 | `00A68840` |  |
| 5552 | `00A68700` |  |
| 5562 | `00A687F0` |  |
| 6007 | `00A6C920` |  |
| 6009 | `00A72440` | T_MSG_LEAGUE_012 / T_MSG_LEAGUE_020 |
| 6039 | `00A6C560` | T_MSG_FRIEND_007 |
| 6077 | `00A65CA0` |  |
| 6082 | `00A72F90` | T_MSG_NET_009 / %04u_%02u_%02u_%02u_%02u_%02u_LogOut.log |
| 6122 | `00A71A60` |  |
| 6140 | `00A65D30` | CLogicLayer_VSLobby::Process_ChangeItemInfoApply:2514 / CLog |
| 6301 | `00A73C50` |  |
| 6302 | `00A73E00` |  |
| 6311 | `00A65C40` |  |
| 6331 | `00A66810` | T_MSG_FRIEND_002 / T_MSG_FRIEND_024 |
| 6336 | `00A665F0` | T_MSG_FRIEND_005 |
| 6340 | `00A665A0` |  |
| 6344 | `00A672D0` | T_MSG_FRIEND_028 |
| 6346 | `00A679D0` | T_MSG_FRIEND_030 |
| 6348 | `00A670C0` | T_MSG_FRIEND_032 |
| 6350 | `00A677C0` | T_MSG_FRIEND_034 |
| 6381 | `00A67EC0` | T_MSG_HS_030 |
| 6383 | `00A68290` | T_MSG_HS_023 / T_MSG_HS_024 |
| 6390 | `00A68380` | T_MSG_HS_023 / T_MSG_HS_024 |
| 6392 | `00A685E0` | T_MSG_HS_013 |
| 7420 | `00A6C3C0` |  |
| 7422 | `00A6C490` |  |
| 8072 | `00A74120` |  |
| 8304 | `00A73FE0` |  |
| 9101 | `00A65B80` |  |
| 9111 | `00A6A040` | szGameID: %s\n / iMiniGameAvatarState: %d\n |
| 9120 | `00A69E60` |  |
| 9132 | `00A6C9E0` |  |
| 9135 | `00A6D4D0` |  |
| 9136 | `00A6D750` |  |
| 9141 | `00A6E4D0` |  |
| 9142 | `00A71950` |  |
| 9143 | `00A71550` | ProcessTCPPacket_NPCMoveEnd  iNPCID:%d Rotate:%f\n |
| 9147 | `00A6E770` |  |
| 9157 | `00A68BA0` | T_MSG_CHAT_001 / (%s>%s:) %s |
| 9158 | `00A68E50` | (%s>%s:) %s |
| 9161 | `00A713A0` |  |
| 9171 | `00A695A0` |  |
| 9177 | `00A697B0` |  |
| 9191 | `00A72240` |  |
| 9230 | `00A64E90` | T_MSG_VL_MINIGAME_016 / T_MSG_VL_MINIGAME_006 |
| 9233 | `00A64710` | T_MSG_VL_MINIGAME_014 / T_MSG_VL_MINIGAME_012 |
| 9235 | `00A65900` | T_MSG_VL_MINIGAME_014 / T_MSG_VL_MINIGAME_012 |
| 9237 | `00A65600` | T_MSG_VL_MINIGAME_014 / T_MSG_VL_MINIGAME_012 |
| 9239 | `00A65220` | T_MSG_VL_MINIGAME_010 |
| 9240 | `00A65470` |  |
| 9242 | `00A64670` | T_MSG_VL_MINIGAME_002 |
| 9250 | `00A652C0` | ChangeState: %d\n / >> minigame end <<\n |
| 9254 | `00A64480` | T_MSG_VL_MINIGAME_002 / call_endgame |
| 9256 | `00A65B60` |  |
| 9259 | `00A642D0` | StageInfo:iMyMiniGameState %d iCurUserNum %d\n / iMyMiniGame |
| 9261 | `00A62C20` |  |
| 9263 | `00A62DB0` | Touch: %s, Caught: %s \n |
| 9265 | `00A62D50` |  |
| 9267 | `00A6DB20` |  |
| 9269 | `00A62B70` | Runaway_Result: %d \n |
| 9271 | `00A63450` |  |
| 9273 | `00A63410` |  |
| 9310 | `00A63EB0` | RoundDetailState: %d\n |
| 9311 | `00A64160` | %d.%s |
| 9312 | `00A63D90` | Answer O\n / Answer X\n |
| 9313 | `00A64010` | QuestionResult  iResult : %d  iResultType: %d  \n |
| 9314 | `00A63F70` |  |
| 9316 | `00A63880` |  |
| 9317 | `00A63930` |  |
| 9318 | `00A635B0` | T_MSG_VL_MINIGAME_016 / T_MSG_VL_MINIGAME_017 |
| 9322 | `00A6D930` |  |
| 9326 | `00A6DC20` |  |
| 9327 | `00A6D6C0` |  |
| 9330 | `00A62EB0` |  |
| 9332 | `00A63340` |  |
| 9334 | `00A62F60` | CaughtCount total : %d, now : %d \n / minigame_runaway_touch |
| 9338 | `00A6DD90` | LogicLayer_VSLobby.cpp / CLogicLayer_VSLobby::ProcessTCPPack |
| 9346 | `00A639D0` | T_MSG_VL_MINIGAME_REWORD_02 / T_MSG_VL_MINIGAME_REWORD_03 |
| 9348 | `00A63C70` | T_MSG_VL_MINIGAME_REWORD_04 |
| 9350 | `00A62A40` |  |
| 9351 | `00A62AC0` |  |
| 9352 | `00A625E0` | T_INFO_DATA_028 / T_INFO_DATA_299 |
| 15008 | `00A6F3E0` |  |
| 15012 | `00A6FAA0` | T_MSG_QUEST_12 |
| 15014 | `00A6EDE0` |  |
| 15016 | `00A6EBF0` |  |
| 15021 | `00A701B0` | [cheat] Quest Cheat Failed!! / [cheat] Quest Cheat OK!! |

---

## 補充：轉發給 InterfaceLayer 的 129 個 opcode（依群組）

| 群組 | opcode |
|---|---|
| 好友/清單 | 5032, 5034, 5046, 5051, 5314, 5317 |
| 登入/選角 | 6017, 6025, 6026, 6030, 6033, 6041, 6047, 6054, 6055, 6056, 6057, 6076, 6084, 6110, 6132, 6142, 6144, 6146, 6171, 6186, 6222 |
| 街頭球場（第一群） | 6753, 6757, 6758, 6760, 6762, 6763, 6803, 6807, 6827, 6828 |
| 商店 | 7018, 7025, 7092, 7094, 7095, 7097, 7108, 7112 |
| 其他 | 7301, 7304 |
| 俱樂部 | 8006, 8008, 8010, 8014, 8017, 8020, 8024, 8028, 8066 |
| 街頭球場（第二群，44 個） | 8306, 8309, 8362, 8363, 8365, 8367, 8370, 8372, 8373, 8375, 8377, 8378, 8381, 8385, 8387, 8388, 8390, 8392, 8394, 8395, 8397, 8398, 8399, 8400, 8401, 8403, 8404, 8407, 8410, 8413, 8414, 8417, 8418, 8419, 8421, 8422, 8424, 8426, 8430, 8431, 8432, 8450, 8496, 8551 |
| 街頭球場（第三群） | 8610, 8613, 8614, 8615, 8701, 8703, 8711, 8713, 8725, 8727, 8760 |
| 大廳/迷你遊戲週邊 | 9181, 9185, 9195, 9199, 9201, 9211, 9301, 9303, 9363, 9365, 9366 |
| 系統 | 32100, 32102, 32106, 32108, 32110, 32112, 32114 |

> 合計：6+21+10+8+2+9+44+11+11+7 = **129**，與 `tools/map_A60CD0.json`
> 的 `LABEL_133` 計數一致（88 + 129 = 217）。
>
> 這些 opcode **不需要**在 LogicLayer 實作，直接由 InterfaceLayer 處理。
> 伺服器端把它們與 88 個自有 opcode 合併成同一張表即可。
