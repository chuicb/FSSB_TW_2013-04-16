# PacketDef.h 結構稽核

[Packet 三層](../packet.md) · [跨版對照](legacy-ids.md) · [按 ID 查收發](opcodes.md) · [工具](../../tools/audit/packet_def.py)

`old_sourcefile/PacketDef.h` 共 438 條數字定義、43 條巨集、5 條運算式、2 條空值、7 條註解掉。
方向×編號與台版證據的對照在 [legacy-ids](legacy-ids.md)（含五份標頭）；本頁只看**這一份標頭自己的結構**：重名、撞號、空值與組裝巨集。

## 各族計數


| 前綴 | 含義 | 活躍定義 |
| --- | --- | --- |
| C2S | 大廳/房間 C→S | 160 |
| S2C | 大廳/房間 S→C | 173 |
| S2S | 同向殘名 | 1 |
| C2H | 場上/Host C→H | 54 |
| H2C | 場上/Host H→C | 26 |
| C2U | UDP 打洞 C→U | 1 |
| H2U | UDP 打洞 H→U | 1 |
| U2C | UDP 打洞 U→C | 1 |
| U2H | UDP 打洞 U→H | 1 |
| MAX_ | 長度上限 | 20 |

## 重名：同一個名稱定義兩次


| 名稱 | 行 | 值 | 註 |
| --- | --- | --- | --- |
| C2S_EXIT_ITEMPAGE_REQ | 202,207 | 6063 | 同值重定義 |
| C2S_FS_AVATAR_SELECT_REQ | 176,214 | 6012 | 同值重定義 |
| C2S_GAME_START_HALFTIME_REQ | 189,612 | 6058 | 同值重定義；2006.5.3. 창식 [full] |
| C2S_REQ_L_USERLIST | 173,441 | 3003 | 同值重定義 |
| S2C_EXIT_ITEMPAGE_RES | 371,378 | 6064 | 同值重定義 |
| S2C_MONEY_CHANGE_RES | 373,386 | 6077 | 同值重定義 |

## 撞號：同一個數字多個名稱


| 值 | 名稱 | 族 | 判讀 |
| --- | --- | --- | --- |
| 20 | MAX_CLUBNAME_LENGTH, MAX_LOGINTIME_LENGTH, MAX_MSGTITLE_LENGTH | MAX_ | 同值上限常數，各自命名 |
| 32 | MAX_FSUKEY_LENGTH, MAX_ROOM_NAME_LENGTH | MAX_ | 同值上限常數，各自命名 |
| 40 | MAX_CHANNELNAME_LENGTH, MAX_ITEMNAME_LENGTH, MAX_SKILLNAME_LENGTH | MAX_ | 同值上限常數，各自命名 |
| 1003 | C2H_CHARACTER_PASSOUT, C2S_REQ_USERCERT | C2H, C2S | 場上與大廳**跨族同號**；按連線分辨，不按數字 |
| 1004 | C2H_CHARACTER_PASSIN, S2C_USERCERT_RESULT | C2H, S2C | 場上與大廳**跨族同號**；按連線分辨，不按數字 |
| 1013 | C2H_CHARACTER_CATCH, C2S_REQ_USERLOGIN | C2H, C2S | 場上與大廳**跨族同號**；按連線分辨，不按數字 |
| 1014 | C2H_CHARACTER_SHOOTOUT, S2C_USERLOGIN_RESULT | C2H, S2C | 場上與大廳**跨族同號**；按連線分辨，不按數字 |
| 1023 | C2H_CHARACTER_FACEUP, C2S_REQ_USERCERT2 | C2H, C2S | 場上與大廳**跨族同號**；按連線分辨，不按數字 |
| 1024 | C2H_CHARACTER_BOXOUT, S2C_USERCERT_RESULT2 | C2H, S2C | 場上與大廳**跨族同號**；按連線分辨，不按數字 |
| 6059 | S2C_GAME_START_HALFTIME_REQ, S2C_GAME_START_HALFTIME_RES | S2C | 同族或近族同號，名稱與方向需人工判讀 |
| 6071 | C2S_AVATAR_SELECT_INITEM_REQ, S2C_AVATAR_FEATURE_RES | C2S, S2C | 同族或近族同號，名稱與方向需人工判讀 |
| 6083 | C2S_CHECK_ALIVE_REQ, S2C_TCP_CONNECT_READY_REQ | C2S, S2C | 同族或近族同號，名稱與方向需人工判讀 |
| 6611 | C2H_PG_BACKCOURTVIOLATION, H2C_PG_NEXTQUARTERREADY | C2H, H2C | 場上兩向同號；名稱與方向相反，疑似筆誤 |
| 9001 | C2U_PUB_ADDR_REQ, H2U_PUB_ADDR_REQ | C2U, H2U | 打洞雙向同訊息，刻意同號 |
| 9002 | U2C_PUB_ADDR_RES, U2H_PUB_ADDR_RES | U2C, U2H | 打洞雙向同訊息，刻意同號 |

## 空值與運算式

`HOST_PROGRESS_GAME`（L246）只有名稱沒有值；`_PACKETDEF_H__` 是標頭守衛。`ERROR_ANTICPSVR_*` 以
`ERROR_ANTICPSVR_BASECODE + n` 表示，不在十進位 ID 空間。B_BUF/B_PACKET/B_COM/B_P2P 四族巨集是
body 組裝慣例：值為 little-endian memcpy、字串以 `\0` 結尾、`B_*_DONE` 斷言已讀長度。

## 註解掉的舊名（歷史地層）


| 行 | 名稱 | 值 | 含義 |
| --- | --- | --- | --- |
| 10 | C2H_CHARACTER_CHARSTATE | 1100 | 字元狀態（舊） |
| 19 | C2H_CHARACTER_STATE | 1000 | 被 CHARACTER_INFO 取代 |
| 20 | C2H_CHARACTER_STARTPOS | 1001 | 被 CHARACTER_MOVE 取代 |
| 21 | C2H_CHARACTER_STOPPOS | 1002 | 被 CHARACTER_STOP 取代 |
| 70 | PACKET_CHARACTER_MOVE | 2001 | H2C 2001 的舊名 |
| 79 | C2H_CHARACTER_GONEXTSTATE | 1003 | 與 PASSOUT 同號 1003 的舊名 |
| 271 | C2H_PG_SCENEEND | 6701 | PG 場景結束 |

## 限制

* 只讀一份標頭，不展開 include、巨集或編譯條件；不把兩份標頭視為同一編譯單元。
* 「撞號」只表示名稱衝突；同號不同名可能各自正確（9001/9002）或為筆誤（6059 的 REQ/RES 同號），需按[跨版對照](legacy-ids.md)與用點判讀。
* 空值、重名與註解掉的定義不代表呼叫端行為；本頁不是相容性結論。
