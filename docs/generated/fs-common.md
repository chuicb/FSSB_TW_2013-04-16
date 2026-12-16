# FS*Common：body 詞彙、常數與 42 個缺口 ID

[receive-gaps](receive-gaps.md) · [PacketDef 結構](packet-def.md) · [TCP 讀法](../tcp.md) · [工具](../../tools/audit/fs_common.py)

`old_sourcefile` 的四份 Common 標頭（SHA 鎖定）是 body 的**型別層**：
42 個結構與常數族。組包/拆包的 .cpp 未隨附，**ID↔結構的對應不可還原**；
本頁把能證的分三塊：常數、結構欄位、42 個缺口 ID 的名字對讀。

## GAMEKEY：兩版同一把寫死的鍵

`FSCommon.h` 定義 `GAMEKEY "A187FC0631150D53"`（16 字元，`MAX_GAMEKEY_LENGTH = 16`）。受審版 `FreeStyleU_DEVM.exe.c`
有 **13 處** `strcpy(..., "A187FC0631150D53")`，多數伴隨 `memcpy(..., 0x29)`（41 bytes）自物件 +1416 取材——
登入/認證組包的常數段。**兩版常數相同是逐字證據**；但鍵在協議中的角色（比對欄位、加鹽種子或僅佔位）
取決於佚失的呼叫端，本頁不推定。

## 認證與長度常數


| 名稱 | 值 | 出處 | 含義 |
| --- | --- | --- | --- |
| MAX_USERID_LENGTH | 14 | FSCommon.h | GameID 字串上限 |
| MAX_PASSWORD_LENGTH | 8 | FSCommon.h | 密碼上限 |
| MAX_USERKEY_LENGTH | 32 | FSCommon.h | userkey 上限 |
| MAX_LOGINKEY_LENGTH | 36 | FSCommon.h | loginkey 上限 |
| MAX_GAMEKEY_LENGTH | 16 | FSCommon.h | gamekey 上限＝GAMEKEY 字面長 |
| MAX_SSN1_LENGTH / MAX_SSN2_LENGTH | 6 / 7 | FSCommon.h | 身份欄位（舊制） |
| MAX_ENCODED_VERSION_LENGTH | 36 | FSCommon.h | 版本字串上限 |
| NET_CLIENT_TIME_OUT | 1000*60*10 | FSCommon.h | 10 分鐘（表達式） |
| MAX_LOGINID_LENGTH / MAX_GAMEID_LENGTH | 128 **與** 14 | NexusCommon.h | **同名重定義**（L35/36 vs L39/40），先到先得，後值不生效 |
| MAX_UKEY_LENGTH | 36 | NexusCommon.h | ukey 上限 |

另有頻道型（`CHANNEL_TYPE_ROOKIE/MAJOR/ALLSTAR/FREE` 0–3）、位置代碼（`CFGCODE_STAT_CENTER`…`SHOOT_GUARD` 1–7）、
遊戲模式（`CFGCODE_GMODE_NORMAL/1ON1/PRACTICE/3MAN/CHALLENGE/COMMANDER` 0/1/8/9/10/11）與房間常數
（`MAX_ROOM_MEMBER_NUM 10`、`MAX_ROOM_PER_PAGE 8`）。完整清單匯出 `fs-constants.tsv`。

## 結構清單

寬度＝欄位寬度總和（packed）；`未知` 表含指標或未識型別。方法與建構子已略。含 padding 的 `sizeof`
取決於編譯對齊，**不等於** packed；`B_BUF_ADD_STRUCTURE` 用的是 `sizeof`，故 padding 是否上線由組包端決定。


| 結構 | 檔/行 | 欄位（型別 名稱） | packed |
| --- | --- | --- | --- |
| SRankInfo | FSCommon.h:244 | int iRank, int iGameIDIndex, char szGameID[MAX_USERID_LENGTH+1], int iValue | 27 |
| SFSSeasonRankList | FSCommon.h:271 | SRankInfo pUserRank*, int iUserRankNum[MAX_SEASON_RANK_NUM] | 未知 |
| SFSTotalRankList | FSCommon.h:288 | SRankInfo pUserRank*, int iUserRankNum[MAX_TOTAL_RANK_NUM] | 未知 |
| SNewRecordInfo | FSCommon.h:306 | int iLeague, int iCategory, char szGameID[MAX_USERID_LENGTH+1], int iValue, char szComment[MAX_COMMENT_LENGTH+1] | 58 |
| SNewRecordList | FSCommon.h:317 | SNewRecordInfo NewRecord[MAX_NEW_RECORD] | 12 |
| SDateInfo | FSCommon.h:431 | int iYear, int iMonth, int iDay, int iHour, int iMin | 20 |
| SItemInfo | FSCommon.h:452 | int iItemCode0, int iKind | 8 |
| SUserItemInfo | FSCommon.h:471 | （: public SItemInfo）int iItemIdx, int iType, int iChannel, int iCondition, int iSellPrice, int iStatus …共 14 欄 | 未知 |
| SShopItemInfo | FSCommon.h:520 | （: public SItemInfo）int iItemCode1, int iItemCode2, int iItemCode3, int iItemCode4, int iType, int iisUniform …共 19 欄 | 76 |
| SItemProperty | FSCommon.h:620 | int iCount, int iIdx, int iPropertyKind, int iSelectNum, int iCategory, int iProperty …共 9 欄 | 36 |
| SItemPrice | FSCommon.h:666 | int iCount, int iIdx, int iSellType, int iPropertyValue, int iPrice, int iContentsCode …共 8 欄 | 32 |
| SPCRoomItem | FSCommon.h:700 | int iItemCode, int iChannel, short sSex, short sStat, short sUnderValue, short sOverValue | 16 |
| STnmtItem | FSCommon.h:714 | int iItemCode, short sPropertyKind, short sStat0, short sValue0, short sStat1, short sValue1 …共 8 欄 | 20 |
| SSkillShopInfo | FSCommon.h:751 | int iSkillNo, int iKind, int iCategory, int iType, int iCondition0, int iCondition1 …共 10 欄 | 52 |
| SSkillInfo | FSCommon.h:786 | int iUserPosition, int iSkillNo, int iKind, int iCategory, int iType, int iPosition[2] …共 13 欄 | 42 |
| STrainingInfo | FSCommon.h:840 | int iTrainingNo, int iCategory, int iType, int iTrainingLv, int iGamePosition, int iConditionLv …共 9 欄 | 32 |
| SHistoryInfo | FSCommon.h:880 | int iLeague, int iSeason, int iCategory, int iRank | 16 |
| SAvatarHistory | FSCommon.h:888 | SHistoryInfo paHistory*, int iHistoryNum | 未知 |
| SAvatarRank | FSCommon.h:901 | int iSeasonRank[MAX_SEASON_RANK_NUM], int iTotalRank[MAX_TOTAL_RANK_NUM] | 27 |
| SAvatarStatus | FSCommon.h:919 | int iGamePosition, int iHeight, int iWeight, int iStatRun, int iStatJump, int iStatStr …共 31 欄 | 116 |
| SExtraSkillSlot | FSCommon.h:1009 | bool bUse, int iItemCode, short sSlotCount, int iUseTerm, SDateInfo EndDate | 未知 |
| SAvatarSkill | FSCommon.h:1038 | int iSkill0, int iSkill1, int iBasicSkill, int iaUseSkill[MAX_SKILL_SLOT], int iaUseSkillType[MAX_SKILL_SLOT], char szUseSkill[MAX_SKILL_STOCK_LEGNTH+1] …共 23 欄 | 542 |
| SAvatarSeasonRecord | FSCommon.h:1120 | int iWin, int iLose, int iPoint2Trial, int iPoint3Trial, int iGameNumber, int iaSeasonRecord[MAX_SEASON_RANK_NUM] | 37 |
| SAvatarTotalRecord | FSCommon.h:1147 | int iTotalWin, int iTotalLose, int iDisconnectPoint, int iaTotalRecord[MAX_TOTAL_RANK_NUM] | 22 |
| SAvatarInfo | FSCommon.h:1187 | int iType, char szUserID[MAX_USERID_LENGTH + 1], char szGameID[MAX_USERID_LENGTH + 1], int iGameIDIndex, int iSex, int iCharacterType …共 31 欄 | 未知 |
| SFSConfigInfo | FSCommon.h:1276 | int iCode, int iIdxNo, int iParam[MAX_DBCONFIG_PARAM_NUM] | 13 |
| SFSProcessInfo | FSCommon.h:1284 | int iGameType, int iProcessID, int iServiceID, int iChannelType, char szIP[MAX_IPADDRESS_LENGTH +1], int iPort …共 15 欄 | 未知 |
| SLocationInfo | FSCommon.h:1304 | char szUserID[MAX_USERID_LENGTH + 1], char szGameID[MAX_USERID_LENGTH + 1], int iUserIDIndex, int iGameIDIndex, int iLocation, char szIPAddr[MAX_IPADDRESS_LENGTH +1] …共 7 欄 | 未知 |
| SFSGameRecord | FSCommon.h:1339 | int iaGameRecord[GAME_RECORD_NUM] | 17 |
| SGetGameExpPoint | FSCommon.h:1362 | int iEvtBonusExp, int iWinContinueExp, int iTeamPowerExp, int iItemBonusExp, int iPCStationBonusExp, int iEvtBonusPoint …共 10 欄 | 40 |
| SGameRecordLog | FSCommon.h:1400 | bool bUse, char szLoginTime[20+1], char szLogoutTime[20+1], short sLoginLv, int iLoginExp, int iLoginSkillPoint …共 17 欄 | 97 |
| SFSLoginInfo | FSCommon.h:1452 | char szUserID[MAX_USERID_LENGTH + 1], char szUKey[MAX_USERKEY_LENGTH + 1], char szSSN1[MAX_SSN1_LENGTH+1], char szSSN2[MAX_SSN2_LENGTH+1], char szBillingID[130+1], int iUserIDIndex …共 11 欄 | 218 |
| SFSCounter | FSGameCommon.h:618 | int iCounter, BOOL bIsPause | 8 |
| SFSGameModeInfo | FSGameCommon.h:665 | int iGameMode, int iParamNum, int iParam[MAX_GAMEMODE_PARAM_NUM] | 13 |
| SFSUDPCheckInfo | FSGameCommon.h:686 | char szGameID[MAX_USERID_LENGTH+1], int iIPFromCount, int iLocalIPCount, int iIPFromResponseTime, int iLocalIPResponseTime | 31 |
| SPOGRecord | FSGameCommon.h:712 | char szGameID[MAX_USERID_LENGTH+1], int iLv, int iPoint2, int iPoint3, int iRebound, int iSteal …共 10 欄 | 51 |
| STeamInfo | FSGameCommon.h:737 | char szName[MAX_TEAM_NAME_LENGTH+1], char szPass[MAX_TEAM_PASS_LENGTH+1], UINT uTeamID, UINT uCurrentUserCount, UINT uMaxUser, UINT uTeamType | 66 |
| STeamMission | FSGameCommon.h:766 | int iNumber, char szName[MAX_MISSION_NAME_LENGTH+1], int iparam0, int iparam1, int iparam2, int iparam3 …共 8 欄 | 61 |
| SGameIDList | FSGameCommon.h:795 | char szGameIDList[5][MAX_USERID_LENGTH+1] | 75 |
| SLobbyTeamInfo | FSGameCommon.h:818 | int iTeamIdx, int iClubSerialNum, BYTE bSvrGroup, int iGameMode | 13 |
| SCharacterSlotInfo | FSLoginCommon.h:104 | int iItemCode, int iLvCondition, int iPrice, int iPriceType, int iPropertyType, int iBonusPoint …共 7 欄 | 28 |
| _SFSGameIDInfo | FSLoginCommon.h:128 | BYTE bCamp, int iGameIDIndex, char szGameID[MAX_USERID_LENGTH], int iLevel, int iPosition | 27 |

兩處值得注意：`SFSGameIDInfo.szGameID[MAX_USERID_LENGTH]` 用 14 **不帶 +1**，與 `SRankInfo.szGameID[15]` 不一致；
`SFSUDPCheckInfo`（szGameID＋雙通道回應計數/時間）是[打洞](../peer.md)延遲量測的負載結構。

## 42 個缺口 ID 的名字對讀

[receive-gaps](receive-gaps.md) 的 42 個 ID 在主 TCP 收端**沒有 body 取用軌跡**。查 [PacketDef](packet-def.md)：
**8 個有名**、34 個連名稱都沒有定義。
有名字只證方向×編號的稱呼，**不證 body 欄位**；組包點佚失，欄位不可還原。


| ID | PacketDef 名 | 族 | 收端分類 | body 判定 |
| --- | --- | --- | --- | --- |
| 1302 | 未見名稱 | – | 回傳指標 | 欄位不可還原 |
| 1503 | 未見名稱 | – | 只測非零 | 欄位不可還原 |
| 3018 | 未見名稱 | – | 內聯 | 欄位不可還原 |
| 3052 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 3514 | 未見名稱 | – | 再傳兩槽 | 欄位不可還原 |
| 6055 | C2S_CHANGE_POSITION_REQ | C2S | 未見取用 | 欄位不可還原 |
| 6060 | S2C_GAME_START_HALFTIME_NOW_REQ | S2C | 未見取用 | 欄位不可還原 |
| 6076 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 6086 | S2C_GAME_BONUS_NOTICE_REQ | S2C | 內聯 | 欄位不可還原 |
| 6171 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 6360 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 6386 | S2C_ANTICPGUID_ACK | S2C | 空實作 | 欄位不可還原 |
| 6453 | S2C_CLUB_DESTROY_RES | S2C | 未見取用 | 欄位不可還原 |
| 6877 | 未見名稱 | – | 回傳指標 | 欄位不可還原 |
| 7013 | S2C_END_GAME | S2C | 未見取用 | 欄位不可還原 |
| 7071 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 7095 | 未見名稱 | – | 只見轉派 | 欄位不可還原 |
| 7101 | C2S_EXIT_TRAINING_REQ | C2S | 未見取用 | 欄位不可還原 |
| 8017 | S2C_GOTO_TEAM_MODE_REQ | S2C | 未見取用 | 欄位不可還原 |
| 8064 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8107 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8280 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8281 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8302 | 未見名稱 | – | 空實作 | 欄位不可還原 |
| 8352 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8365 | 未見名稱 | – | 只見轉派 | 欄位不可還原 |
| 8388 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8405 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8408 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8417 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8418 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8421 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8431 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8610 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 8803 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 9191 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 9201 | 未見名稱 | – | 內聯 | 欄位不可還原 |
| 9256 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 9322 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 9450 | 未見名稱 | – | 未見取用 | 欄位不可還原 |
| 12002 | 未見名稱 | – | 內聯 | 欄位不可還原 |
| 20001 | 未見名稱 | – | 未見取用 | 欄位不可還原 |

## 限制

* 結構只證**型別層**；哪個 ID 攜帶哪個結構在佚失的組包 .cpp，本頁不做配對。
* packed 寬度是欄位寬度和；實際 `sizeof` 含 padding，兩者都不代表線上長度。
* `GAMEKEY` 相同只證常數沿用；協議角色、是否入運算都不推定。
* 42 個 ID 的分類沿用 [receive-gaps](receive-gaps.md)；本頁不改判其路由證據。
