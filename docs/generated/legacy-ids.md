# 舊標頭與台版：先分方向，再找號碼

[跨版判讀](../legacy.md) · [主線](opcodes.md) · [場上](peer.md) · [舊檔](#舊檔輸入) · [抽取](../../tools/audit/legacy.py) · [聯查](../../tools/audit/legacy_ids.py)

`legacy-defines`：五個標頭共 822 行方向巨集、552 種名稱、510 個方向鍵。`legacy-ids`：按 **前綴、十進位 ID** 聯集 1,289 列；台表 1,102 鍵中有 323 鍵能對到舊名。相同鍵只表示值得核對，不保證同用途、欄位、長度或線上相容。

| 前綴 | 宣告行 | 舊鍵 | 台表鍵 | 同向同號 | 台表僅別向 | 台表未列 | 只見台表 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2S | 349 | 198 | 411 | 129 | 8 | 61 | 282 |
| S2C | 382 | 221 | 524 | 131 | 6 | 84 | 393 |
| C2H | 54 | 54 | 78 | 42 | 1 | 11 | 36 |
| H2C | 26 | 26 | 89 | 21 | 0 | 5 | 68 |

* 左側只讀 `FSCommon.h`、`FSGameCommon.h`、`FSLoginCommon.h`、`NexusCommon.h`、`PacketDef.h`。排除行註解及區塊註解；只計 `#define X2Y_名稱 十進位數`，不展開 include、巨集或編譯條件，不把兩份標頭視為同一編譯單元。
* 右側 C2S 取主線數字直送點，不重加 wrapper、動態號或副線；S2C 取主線分派路由，**不是**展開轉交後的複製列數。收送分列。
* C2H、H2C 沿用場上表兩欄方向，有讀或有寫即列入；寫端排除僅建構、重設前的 0 和未定號。H2C 也含單送及副線路徑，讀可含 inline。次數為靜態列數，不代表封包次數。
* 另列而不比對：C2U 1、G2R 3、H2U 1、R2G 3、S2S 1、U2C 1、U2H 1。`oldOther`、`twOther` 各指同號的其他方向；「未列」不是證實不存在。

## 同號、換向與缺列

| 方向 | 號 | 舊名 | 主送點 | 主收路由 | 場上寫 | 場上讀 | 台表另見 | 對照 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C2H | 1004 | C2H_CHARACTER_PASSIN | 0 | 0 | 2 | 1 | H2C,S2C | 同向同號 |
| C2H | 1007 | C2H_CHARACTER_SHOOT | 0 | 0 | 2 | 1 | H2C | 同向同號 |
| C2H | 1008 | C2H_CHARACTER_BLOCK | 0 | 0 | 2 | 1 | H2C | 同向同號 |
| C2H | 1011 | C2H_CHARACTER_REBOUND | 0 | 0 | 2 | 1 | H2C | 同向同號 |
| C2H | 1013 | C2H_CHARACTER_CATCH | 0 | 0 | 2 | 1 | H2C | 同向同號 |
| C2H | 1014 | C2H_CHARACTER_SHOOTOUT | 0 | 0 | 0 | 0 | — | 台表未列 |
| C2H | 1016 | C2H_CHARACTER_TIPIN | 0 | 0 | 2 | 1 | H2C | 同向同號 |
| C2H | 1017 | C2H_CHARACTER_TIPOUT | 0 | 0 | 2 | 1 | H2C | 同向同號 |
| C2H | 1029 | C2H_CHARACTER_BLOCK2 | 0 | 0 | 2 | 0 | H2C | 同向同號 |
| C2H | 1030 | C2H_CHARACTER_BLOCKRESULT | 0 | 0 | 2 | 0 | H2C | 同向同號 |
| C2H | 1200 | C2H_BALL_BLOCK | 0 | 0 | 0 | 1 | H2C | 同向同號 |
| C2H | 1201 | C2H_BALL_STEAL | 0 | 0 | 0 | 0 | — | 台表未列 |
| C2H | 1242 | — | 0 | 0 | 1 | 1 | H2C | 只見台表 |
| C2H | 1243 | — | 0 | 0 | 1 | 1 | — | 只見台表 |
| C2H | 1244 | — | 0 | 0 | 1 | 1 | — | 只見台表 |
| C2H | 6702 | C2H_PG_GOALIN | 0 | 0 | 1 | 1 | S2C | 同向同號 |
| C2H | 6703 | C2H_PG_GOALREQ | 0 | 0 | 1 | 1 | C2S | 同向同號 |
| C2S | 1013 | C2S_REQ_USERLOGIN | 0 | 0 | 0 | 0 | C2H,H2C | 台表僅別向 |
| C2S | 1200 | C2S_REQ_POWERUSER | 0 | 0 | 0 | 0 | C2H,H2C | 台表僅別向 |
| C2S | 6703 | — | 1 | 0 | 0 | 0 | C2H | 只見台表 |
| C2S | 7014 | C2S_SHOOT | 2 | 0 | 0 | 0 | — | 同向同號 |
| C2S | 7028 | C2S_REBOUND | 2 | 0 | 0 | 0 | — | 同向同號 |
| C2S | 7030 | C2S_ASIST,C2S_ASSIST | 2 | 0 | 0 | 0 | — | 同向同號 |
| C2S | 7032 | C2S_STEAL | 2 | 0 | 0 | 0 | — | 同向同號 |
| C2S | 7034 | C2S_BLOCK | 2 | 0 | 0 | 0 | — | 同向同號 |
| C2S | 7036 | C2S_PICKUP_BALL | 1 | 0 | 0 | 0 | — | 同向同號 |
| C2S | 7070 | — | 1 | 0 | 0 | 0 | — | 只見台表 |
| C2S | 7900 | — | 1 | 0 | 0 | 0 | — | 只見台表 |
| C2U | 9001 | C2U_PUB_ADDR_REQ | 0 | 0 | 0 | 0 | — | 不對讀 |
| H2C | 0 | H2C_HOST_CONNECT | 0 | 0 | 0 | 0 | — | 台表未列 |
| H2C | 1004 | — | 0 | 0 | 1 | 3 | C2H,S2C | 只見台表 |
| H2C | 1007 | — | 0 | 0 | 1 | 3 | C2H | 只見台表 |
| H2C | 1008 | — | 0 | 0 | 1 | 3 | C2H | 只見台表 |
| H2C | 1011 | — | 0 | 0 | 1 | 3 | C2H | 只見台表 |
| H2C | 1013 | — | 0 | 0 | 1 | 3 | C2H | 只見台表 |
| H2C | 1016 | — | 0 | 0 | 1 | 3 | C2H | 只見台表 |
| H2C | 1017 | — | 0 | 0 | 1 | 3 | C2H | 只見台表 |
| H2C | 1029 | — | 0 | 0 | 0 | 3 | C2H | 只見台表 |
| H2C | 1030 | — | 0 | 0 | 0 | 3 | C2H | 只見台表 |
| H2C | 1200 | — | 0 | 0 | 1 | 0 | C2H | 只見台表 |
| H2C | 1242 | — | 0 | 0 | 1 | 3 | C2H | 只見台表 |
| H2C | 6602 | H2C_PG_STARTGAME | 0 | 0 | 1 | 3 | — | 同向同號 |
| H2C | 6603 | H2C_PG_SCORE | 0 | 0 | 1 | 3 | — | 同向同號 |
| H2U | 9001 | H2U_PUB_ADDR_REQ | 0 | 0 | 0 | 0 | — | 不對讀 |
| S2C | 1004 | S2C_USERCERT_RESULT | 0 | 11 | 0 | 0 | C2H,H2C | 同向同號 |
| S2C | 1014 | S2C_USERLOGIN_RESULT | 0 | 0 | 0 | 0 | — | 台表未列 |
| S2C | 1201 | S2C_POWERUSER_RESULT | 0 | 0 | 0 | 0 | — | 台表未列 |
| S2C | 6702 | — | 0 | 1 | 0 | 0 | C2H | 只見台表 |
| S2C | 7070 | S2C_OBSERVER_LOG_RES | 0 | 0 | 0 | 0 | C2S | 台表僅別向 |
| U2C | 9002 | U2C_PUB_ADDR_RES | 0 | 0 | 0 | 0 | — | 不對讀 |
| U2H | 9002 | U2H_PUB_ADDR_RES | 0 | 0 | 0 | 0 | — | 不對讀 |

舊 `H2C_HOST_CONNECT` 的 0 不用來命名台版的建構初值。`1244` 有 C2H 證據，Host 端的同號建構不多算一筆 H2C。`7028`、`7034` 各有兩個主送點；[先分層](play-modes.md)才能比較長度。

## 舊檔自己也不唯一

舊名跨號：`C2S_AVATAR_SELECT_INITEM_REQ`：[6071, 6075]。反過來，43 個方向鍵有多個拼法或意義。`sources` 是所有出處，與去重排序的 `names` 不按位置配對；逐筆看 `legacy-defines`。

| 方向 | 號 | 舊名（保留拼法） | 舊檔:行 | 對照 |
| --- | --- | --- | --- | --- |
| C2S | 6020 | C2S_FS_CLUBMEMBER_CNT、C2S_TEAM_CHANGE_REQ | FSGameCommon.h:74,FSLoginCommon.h:37,PacketDef.h:184 | 同向同號 |
| C2S | 6024 | C2S_GAME_READY_OK_REQ、C2S_PLAY_READY_OK_REQ | FSGameCommon.h:79,PacketDef.h:208 | 同向同號 |
| C2S | 6026 | C2S_READYHOST_RES、C2S_READY_HOST_RES | FSGameCommon.h:82,PacketDef.h:185 | 台表僅別向 |
| C2S | 6052 | C2S_GAMESTART_FAIL、C2S_GAME_START_FAIL_REQ | FSGameCommon.h:127,PacketDef.h:228 | 台表未列 |
| C2S | 6081 | C2S_GOBACK_CHANNEL_PAGE_REQ、C2S_LOGOUT_REQ | FSGameCommon.h:183,FSLoginCommon.h:46,PacketDef.h:218 | 同向同號 |
| C2S | 6309 | C2S_ACCEPT_PRESENT、C2S_ACCEPT_PRESENT_REQ | FSGameCommon.h:310,PacketDef.h:474 | 同向同號 |
| C2S | 6310 | C2S_SEND_PAPER、C2S_SEND_PAPER_REQ | FSGameCommon.h:312,PacketDef.h:467 | 同向同號 |
| C2S | 6320 | C2S_MSG_TO_ALLFRIEND、C2S_MSG_TO_ALLFRIEND_REQ | FSGameCommon.h:319,PacketDef.h:481 | 台表未列 |
| C2S | 6321 | C2S_MSG_TO_FRIEND、C2S_MSG_TO_FRIEND_REQ | FSGameCommon.h:320,PacketDef.h:482 | 台表未列 |
| C2S | 6411 | C2S_ENTER_CLUB_REQ、C2S_ENTER_CLUE_REQ | FSGameCommon.h:340,PacketDef.h:501 | 同向同號 |
| C2S | 6413 | C2S_EXIT_CLUB_REQ、C2S_EXIT_CLUE_REQ | FSGameCommon.h:343,PacketDef.h:504 | 同向同號 |
| C2S | 6462 | C2S_CLUB_ADD_NOTICE_REQ、C2S_CLUB_ADMIN_NOTICE_REQ | FSGameCommon.h:390,PacketDef.h:548 | 同向同號 |
| C2S | 6472 | C2S_CLUB_ADD_LINENOTICE_REQ、C2S_CLUB_ADMIN_LINENOTICE_REQ | FSGameCommon.h:395,PacketDef.h:553 | 同向同號 |
| C2S | 6492 | C2S_CLUB_ADD_MARK_COMPLEAT、C2S_CLUB_ADD_MARK_COMPLETE | FSGameCommon.h:411,PacketDef.h:560 | 同向同號 |
| C2S | 7003 | C2S_EXTRA_QUARTER_START、C2S_START_GAMEDARW | FSGameCommon.h:424,PacketDef.h:285 | 同向同號 |
| C2S | 7030 | C2S_ASIST、C2S_ASSIST | FSGameCommon.h:454,PacketDef.h:296 | 同向同號 |
| C2S | 7065 | C2S_DISCONNECTED_REQ、C2S_PEER_DISCONNECTED_REQ | FSGameCommon.h:481,PacketDef.h:291 | 同向同號 |
| C2S | 7302 | C2S_TEAM_INFO_IN_ROOM、C2S_TEAM_INFO_IN_ROOM_REQ | FSGameCommon.h:527,PacketDef.h:445 | 同向同號 |
| C2S | 8023 | C2S_TEAMINFO_IN_TEAM_REQ、C2S_TEAM_INFO_IN_TEAM_REQ | FSGameCommon.h:582,PacketDef.h:433 | 同向同號 |
| C2S | 8036 | C2S_CREATE_AVATAR_REQ、C2S_FS_AVATAR_CREATE_REQ | FSLoginCommon.h:51,PacketDef.h:197 | 同向同號 |
| C2S | 8040 | C2S_CHECK_EMPTYSLOT_REQ、C2S_CHECK_EMPTY_SLOT_REQ | FSLoginCommon.h:56,PacketDef.h:452 | 同向同號 |
| S2C | 1024 | S2C_USERCERT2_RESULT、S2C_USERCERT_RESULT2 | NexusCommon.h:138,PacketDef.h:345 | 同向同號 |
| S2C | 6025 | S2C_GAMESTART_RES、S2C_STARTGAME_REQ | FSGameCommon.h:80,PacketDef.h:357 | 同向同號 |
| S2C | 6027 | S2C_READYHOST_REQ、S2C_READY_HOST_REQ | FSGameCommon.h:83,PacketDef.h:356 | 台表未列 |
| S2C | 6047 | S2C_GAMESTART_PAUSE_REQ、S2C_GAMESTART_PAUSE_RES | FSGameCommon.h:120,PacketDef.h:405 | 同向同號 |
| S2C | 6059 | S2C_GAME_START_HALFTIME_REQ、S2C_GAME_START_HALFTIME_RES | FSGameCommon.h:139,PacketDef.h:190,PacketDef.h:611 | 同向同號 |
| S2C | 6060 | S2C_GAME_START_HALFTIME_NOW_REQ、S2C_GAME_START_HALFTIME_NOW_RES | FSGameCommon.h:140,PacketDef.h:613 | 同向同號 |
| S2C | 6082 | S2C_GOBACK_CHANNEL_PAGE_RES、S2C_LOGOUT_RES | FSGameCommon.h:184,FSLoginCommon.h:47,PacketDef.h:392 | 同向同號 |
| S2C | 6300 | S2C_FRIEND_LIST、S2C_FRIEND_LIST_RES | FSGameCommon.h:301,PacketDef.h:480 | 同向同號 |
| S2C | 6301 | S2C_PAPER_LIST、S2C_PAPER_LIST_RES | FSGameCommon.h:302,PacketDef.h:464 | 同向同號 |
| S2C | 6302 | S2C_PRESENT_LIST、S2C_PRESENT_LIST_RES | FSGameCommon.h:303,PacketDef.h:471 | 同向同號 |
| S2C | 6311 | S2C_SEND_PAPER、S2C_SEND_PAPER_RES | FSGameCommon.h:313,PacketDef.h:468 | 同向同號 |
| S2C | 6314 | S2C_RECV_PAPER、S2C_RECV_PAPER_RES | FSGameCommon.h:314,PacketDef.h:469 | 同向同號 |
| S2C | 6315 | S2C_RECV_PRESENT、S2C_RECV_PRESENT_RES | FSGameCommon.h:315,PacketDef.h:475 | 同向同號 |
| S2C | 6322 | S2C_MSG_AT_FRIEND、S2C_MSG_AT_FRIEND_RES | FSGameCommon.h:321,PacketDef.h:483 | 台表未列 |
| S2C | 6340 | S2C_USER_STATUS_UPDATE、S2C_USER_STATUS_UPDATE_RES | FSGameCommon.h:329,PacketDef.h:491 | 同向同號 |
| S2C | 6412 | S2C_ENTER_CLUB_RES、S2C_ENTER_CLUE_RES | FSGameCommon.h:341,PacketDef.h:502 | 同向同號 |
| S2C | 6414 | S2C_EXIT_CLUB_RES、S2C_EXIT_CLUE_RES | FSGameCommon.h:344,PacketDef.h:505 | 同向同號 |
| S2C | 7013 | S2C_END_GAME、S2C_GAME_END | FSGameCommon.h:440,PacketDef.h:319 | 同向同號 |
| S2C | 7037 | S2C_PLAY_READY_REQ、S2C_SET_PLAY_READY | FSGameCommon.h:458,PacketDef.h:323 | 台表未列 |
| S2C | 8024 | S2C_TEAMINFO_IN_TEAM_RES、S2C_TEAM_INFO_IN_TEAM_RES | FSGameCommon.h:583,PacketDef.h:434 | 同向同號 |
| S2C | 8037 | S2C_CREATE_AVATAR_RES、S2C_FS_AVATAR_CREATE_RES | FSLoginCommon.h:52,PacketDef.h:367 | 同向同號 |
| S2C | 8041 | S2C_CHECK_EMPTYSLOT_RES、S2C_CHECK_EMPTY_SLOT_RES | FSLoginCommon.h:57,PacketDef.h:451 | 台表未列 |

## 舊檔輸入

14 檔、11,169,835 B。讀法是無替代字元的解碼選擇，不推定作者環境。行號從 1 起；先核 SHA-256 再讀。

| old_sourcefile/ | bytes | 行 | 讀法 | SHA-256 |
| --- | --- | --- | --- | --- |
| `CTCPClient.cpp` | 9,126 | 407 | cp949 | `0fcaaa1e3ff282868022cbf84d99d2336f9660f1219db92d5df32ba0169fc73c` |
| `CTCPClient.h` | 1,908 | 75 | ascii | `1d5fde24bbb04342e11167e18803657efcadbcb76f4ef556acb77e330a48f343` |
| `CTCPPacketCoder.cpp` | 4,267 | 187 | ascii | `ba4260e98b8ddc1c48995fc529a2a0b4e901c4df0bcd797c6f4b00dc74297f7e` |
| `CTCPPacketCoder.h` | 2,059 | 76 | ascii | `7c9621567fa26921ff8e559207be59108c2b2ea177291ebd6174d1e35a53d531` |
| `CUDPClient.cpp` | 7,632 | 361 | cp949 | `b9ab827e399f64a1084b6de685e93866e970bf2965ff5f4f0ce36f74cb893c23` |
| `CUDPClient.h` | 2,184 | 81 | cp949 | `4630993fe2463c413e4c1e9d5ea27fb89e22e7a7afaefc1dffc974243d85955c` |
| `CUDPPacketCoder.cpp` | 4,482 | 188 | ascii | `074eab1130198f4b5b11e90e2dd7108c20cc024d278201dec0c2f2596d61a06a` |
| `CUDPPacketCoder.h` | 1,924 | 77 | cp949 | `825f54c3f2d3b6ac739c8e72d7e3009caee21571814beb3d99531031fa2a9166` |
| `FSCommon.h` | 29,360 | 1,513 | cp949 | `dc4b2a5666cfbeb7fda7c230d7e882115b28bebb5db7765b09a5d5e0ac963af1` |
| `FSGameCommon.h` | 19,661 | 833 | utf-8 | `2b7d2fc1875c275782c28ba94ed958d14f4f168d46e60da6fb7723f49d6ab2cd` |
| `FSLoginCommon.h` | 3,310 | 145 | utf-8 | `6460c6436bfd06eeeec0a032b70184c4063934d2643de64183fa8e709e39825d` |
| `FreeStyle.h` | 11,049,702 | 147,957 | ascii | `1bd8791ca3e10f54284631e49bbe12c1c5ec8f3b677b1904e26b6b19ebb57980` |
| `NexusCommon.h` | 10,822 | 298 | utf-8 | `76d71c9a3f1b9ba45369917acf7ae6560d22aa6cc6f4daccebef6f0efb80908f` |
| `PacketDef.h` | 23,398 | 651 | utf-8 | `21330add05af1ba8489a5229560f1f9e7a341ee8ba11813cb744622550d8389f` |
