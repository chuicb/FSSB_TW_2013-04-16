# Packet 語意統合表：舊名 × 線上證據 × Asset 文案

[主線索引](opcodes.md) · [舊名聯查](legacy-ids.md) · [文案交集](packet-text.md) · [出站 body](outbound-bodies.tsv via ../tcp.md) · [總樞紐](../packet.md)

聯合 1289 個 ID：舊標頭命名 **489**（五標頭 825 行定義，其中 **100** 帶欄位/沿革註解）、出站組裝 410、入站分派 727、Asset 文案相關 309。每一 ID 的名稱來源（檔:行）、標頭欄位註解、組裝站、body 形、收方層、文案鍵、交叉狀態皆在 [packet-semantics.tsv](packet-semantics.tsv)。

## 交叉狀態分佈

| 狀態 | 數 | 義 |
| --- | --- | --- |
| evidence-only | 800 | 僅線上證據（台版新碼或舊名缺列） |
| named+evidence | 222 | 舊名方向與線上證據吻合（名實對號） |
| named-only | 164 | 僅見舊名（台版無收送證據） |
| named+evidence+multi-name | 36 | 舊名方向與線上證據吻合（名實對號） |
| named+one-side | 18 | 命名＋單向證據（另一向未見） |
| named+bidir-evidence | 15 | 命名＋收送雙向證據 |
| named+alias+multi-name | 10 | 同 ID 多名（跨標頭別名組） |
| named-only+multi-name | 8 | 僅見舊名（台版無收送證據） |
| named+other-dir | 6 | 非 C2S/S2C 方向命名（場上/中繼） |
| named+bidir-evidence+multi-name | 5 | 命名＋收送雙向證據 |
| named+one-side+multi-name | 3 | 命名＋單向證據（另一向未見） |
| named+other-dir+multi-name | 2 | 非 C2S/S2C 方向命名（場上/中繼） |

## 號碼帶地圖（帶例 × 已證族）

帶例＝同帶命名首例（證據）；族＝本 repo 已交叉驗證的行為級族註（附錨）。用途語意逐 ID 在 TSV 的 purpose 列（名/文案主題/送層=組裝函所屬類/呼層=組裝函呼叫者類/族/帶例 證據令牌；類證優於族註防帶註誤導）。

| 帶 | 命名 | 未名 | 帶例 | 族註 |
| --- | --- | --- | --- | --- |
| 0–99 | 1 | 3 | 0=H2C_HOST_CONNECT | — |
| 1000–1099 | 38 | 0 | 1000=C2H_CHARACTER_INFO;1001=C2H_CHARACTER_MOVE | 場上角色動作族（1000=C2H_CHARACTER_INFO／1001=C2H_CHARACTER_MOVE 命名） |
| 1100–1199 | 7 | 0 | 1100=C2S_REQ_SERVER_IPPORT;1101=C2H_USER_LOGIN | 登入/伺服器定位族（1100=C2S_REQ_SERVER_IPPORT 命名） |
| 1500–1599 | 0 | 4 | — | — |
| 2000–2099 | 4 | 0 | 2001=C2S_REQ_CHOOSE_CHANNEL;2002=S2C_CHOOSE_CHANNEL_RESULT | 頻道選擇族（2001=C2S_REQ_CHOOSE_CHANNEL 命名） |
| 3000–3099 | 13 | 4 | 3001=C2S_REQ_ROOMLIST;3002=S2C_ROOM_INFO | 房間列表/建房族（3001=C2S_REQ_ROOMLIST／3002=S2C_ROOM_INFO 命名） |
| 3400–3499 | 0 | 6 | — | — |
| 3500–3599 | 0 | 14 | — | — |
| 4000–4099 | 14 | 4 | 4001=C2S_REQ_EXIT_ROOM;4002=S2C_EXIT_ROOM_RESULT | — |
| 4100–4199 | 0 | 4 | — | — |
| 5000–5099 | 13 | 13 | 5001=C2S_CHAT;5002=S2C_CHAT | 聊天族（5001=C2S_CHAT／5002=S2C_CHAT 命名） |
| 5100–5199 | 3 | 0 | 5101=C2S_REQ_USER_DETAIL;5102=S2C_USER_DETAIL_RESULT | — |
| 5200–5299 | 2 | 2 | 5201=C2S_NOTICE_REQ;5202=S2C_NOTICE | — |
| 5300–5399 | 0 | 6 | — | — |
| 5500–5599 | 0 | 11 | — | — |
| 6000–6099 | 84 | 4 | 6003=S2C_CHANGE_LOBBY_RES;6004=C2S_CHANGE_LOBBY_REQ | 遊戲房/隊伍族（6017=S2C_TEAM_MEMBER_RES／6030=S2C_INITIALGAME_REQ 命名） |
| 6100–6199 | 36 | 55 | 6101=C2S_ENTER_SKILLPAGE_REQ;6102=S2C_ENTER_SKILLPAGE_RES | 技能頁/道具行為族（6101=C2S_ENTER_SKILLPAGE_REQ 命名） |
| 6200–6299 | 8 | 92 | 6201=C2S_CHARACTER_SLOT_INFO_REQ;6202=S2C_CHARACTER_SLOT_INFO_RES | 角色格/道具欄族（6201=C2S_CHARACTER_SLOT_INFO_REQ 命名） |
| 6300–6399 | 29 | 37 | 6300=S2C_FRIEND_LIST;6301=S2C_PAPER_LIST | 好友/紙條族（6300=S2C_FRIEND_LIST／6301=S2C_PAPER_LIST 命名） |
| 6400–6499 | 50 | 34 | 6411=C2S_ENTER_CLUB_REQ;6412=S2C_ENTER_CLUB_RES | 俱樂部族（6411=C2S_ENTER_CLUB_REQ 命名） |
| 6500–6599 | 2 | 14 | 6500=H2C_AI_CHARACTER;6501=H2C_AI_STATEFIX | Host AI 場上族（6500=H2C_AI_CHARACTER 命名） |
| 6600–6699 | 20 | 0 | 6600=H2C_PG_PLAYSCENE_FULL;6601=H2C_PG_PLAYSCENE | — |
| 6700–6799 | 5 | 60 | 6702=C2H_PG_GOALIN;6703=C2H_PG_GOALREQ | 場上動作族（6702=C2H_PG_GOALIN 命名） |
| 6800–6899 | 0 | 54 | — | 遊戲內狀態/UI 事件族（6835 累加包、6895/6896 UserList、6863 BG（peer.md §20、flows.md）） |
| 7000–7099 | 41 | 26 | 7001=S2C_QUARTER_START;7003=C2S_EXTRA_QUARTER_START | 節次流程族（7001=S2C_QUARTER_START 命名） |
| 7100–7199 | 8 | 4 | 7101=C2S_EXIT_TRAINING_REQ;7102=S2C_EXIT_TRAINING_RES | — |
| 7200–7299 | 4 | 0 | 7201=S2C_POSITION_SELECT_REQ;7202=C2S_POSITION_SELECT_RES | — |
| 7300–7399 | 8 | 0 | 7301=S2C_TEAM_INFO_IN_ROOM;7302=C2S_TEAM_INFO_IN_ROOM | — |
| 7400–7499 | 0 | 4 | — | — |
| 8000–8099 | 34 | 29 | 8001=C2S_WAIT_TEAM_LIST_REQ;8002=S2C_WAIT_TEAM_LIST_RES | 房間等待/隊伍族（8001=C2S_WAIT_TEAM_LIST_REQ 命名） |
| 8100–8199 | 6 | 1 | 8100=C2S_GET_DUPLICATION_GAMEID_REQ;8101=S2C_GET_DUPLICATION_GAMEID_RES | — |
| 8200–8299 | 0 | 19 | — | Room AI 族（收層證據）（分派層 Room_AI） |
| 8300–8399 | 0 | 56 | — | 商店/帳戶族（收層證據）（分派層 ItemShop/SkillShop/MyItemShop） |
| 8400–8499 | 0 | 39 | — | 商店/帳戶族（收層證據）（分派層 ItemShop/SkillShop/MyItemShop） |
| 8500–8599 | 0 | 11 | — | — |
| 8600–8699 | 0 | 15 | — | 賽事錦標族（收層證據）（分派層 TOTournamentWholeList／TournamentMatchList） |
| 8700–8799 | 0 | 20 | — | — |
| 8800–8899 | 0 | 6 | — | — |
| 9000–9099 | 6 | 0 | 9001=C2U_PUB_ADDR_REQ;9002=U2C_PUB_ADDR_RES | — |
| 9100–9199 | 0 | 36 | — | — |
| 9200–9299 | 0 | 30 | — | — |
| 9300–9399 | 0 | 33 | — | 93xx 消息族（9301/9302/9303/7112（peer.md §20）） |
| 9400–9499 | 0 | 3 | — | — |
| 10000–10099 | 12 | 4 | 10001=G2R_USER_SEASONRANK_REQ;10002=R2G_USER_SEASONRANK_RES | — |
| 11000–11099 | 28 | 0 | 11000=C2S_NEXT_TM_ROUND_INFO_REQ;11001=S2C_NEXT_TM_ROUND_INFO_RES | — |
| 15000–15099 | 0 | 20 | — | — |
| 20000–20099 | 0 | 3 | — | — |
| 32100–32199 | 10 | 6 | 32100=S2C_REQUIRE_UDP_PACKET;32101=C2S_UDP_DATA | 可靠 UDP 族（32100=S2C_REQUIRE_UDP_PACKET／32101=C2S_UDP_DATA 命名） |
| 40000–40099 | 0 | 4 | — | — |

## 重點對號（認證/心跳/隊伍/初始）

| ID | 舊名 | 線上證據 | 狀態 |
| --- | --- | --- | --- |
| 1003 | C2H_CHARACTER_PASSOUT,C2S_REQ_USERCERT | 9 送點 | bodies,headers,lanes,opcodes |
| 1004 | C2H_CHARACTER_PASSIN,S2C_USERCERT_RESULT | ／11 收層 | dispatch,headers,opcodes,text |
| 1023 | C2H_CHARACTER_FACEUP,C2S_REQ_USERCERT2 | 9 送點 | bodies,headers,lanes,opcodes |
| 1024 | C2H_CHARACTER_BOXOUT,S2C_USERCERT2_RESULT,S2C_USERCERT_RESULT2 | ／4 收層 | dispatch,headers,opcodes,text |
| 1031 | C2H_CHARACTER_GOALINAFTER | 3 送點 | bodies,headers,lanes,opcodes |
| 20000 | — | 1 送點 | bodies,lanes,opcodes |
| 6017 | S2C_TEAM_MEMBER_RES | ／7 收層 | dispatch,headers,opcodes,text |
| 6020 | C2S_FS_CLUBMEMBER_CNT,C2S_TEAM_CHANGE_REQ | 1 送點 | bodies,headers,lanes,opcodes |
| 6024 | C2S_GAME_READY_OK_REQ,C2S_PLAY_READY_OK_REQ | 1 送點 | bodies,headers,lanes,opcodes |
| 6025 | S2C_GAMESTART_RES,S2C_STARTGAME_REQ | ／3 收層 | dispatch,headers,opcodes,text |
| 6030 | S2C_INITIALGAME_REQ | ／8 收層 | dispatch,headers,opcodes |
| 6083 | C2S_CHECK_ALIVE_REQ,S2C_TCP_CONNECT_READY_REQ | — | headers |
| 6084 | C2S_TCP_CONNECT_READY_RES,S2C_CHECK_ALIVE_RES | ／7 收層 | dispatch,headers,opcodes |
| 6895 | — | 4 送點 | bodies,lanes,opcodes |

## 使用與紅線

* 名稱為**舊標頭行為級語意**（請求/回應/事件名），可作伺服器 API 命名；數值/規則語意不推測（紅線：遊戲語意不猜）。
* 同 ID 多名（別名組）表示舊標頭跨用途複用——台版用途須以線上證據為準，不以單名代全。
* 「僅線上證據」＝台版新碼或舊名缺列（legacy-ids.md「台表未列」不證實不存在）；「僅見舊名」＝此端無收送證據。
* 語意覆蓋：**1289/1289**（含至少一項證據令牌）；餘 0 碼無名/文案/族/帶例資證，依紅線**留白**（不臆造用途）。
* 文案鍵為**同函式共現**線索（packet-text.md 方法論），非執行路徑證明。
