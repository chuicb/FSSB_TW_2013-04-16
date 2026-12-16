# Packet 語意統合表：舊名 × 線上證據 × Asset 文案

[主線索引](opcodes.md) · [舊名聯查](legacy-ids.md) · [文案交集](packet-text.md) · [出站 body](outbound-bodies.tsv via ../tcp.md) · [總樞紐](../packet.md)

聯合 1118 個 ID：舊標頭命名 **489**（五標頭 825 行定義，其中 **100** 帶欄位/沿革註解）、出站組裝 410、入站分派 535、Asset 文案相關 264。每一 ID 的名稱來源（檔:行）、標頭欄位註解、組裝站、body 形、收方層、文案鍵、交叉狀態皆在 [packet-semantics.tsv](packet-semantics.tsv)。

## 交叉狀態分佈

| 狀態 | 數 | 義 |
| --- | --- | --- |
| evidence-only | 629 | 僅線上證據（台版新碼或舊名缺列） |
| named+evidence | 205 | 舊名方向與線上證據吻合（名實對號） |
| named-only | 181 | 僅見舊名（台版無收送證據） |
| named+evidence+multi-name | 32 | 舊名方向與線上證據吻合（名實對號） |
| named+one-side | 18 | 命名＋單向證據（另一向未見） |
| named+bidir-evidence | 15 | 命名＋收送雙向證據 |
| named-only+multi-name | 12 | 僅見舊名（台版無收送證據） |
| named+alias+multi-name | 10 | 同 ID 多名（跨標頭別名組） |
| named+other-dir | 6 | 非 C2S/S2C 方向命名（場上/中繼） |
| named+bidir-evidence+multi-name | 5 | 命名＋收送雙向證據 |
| named+one-side+multi-name | 3 | 命名＋單向證據（另一向未見） |
| named+other-dir+multi-name | 2 | 非 C2S/S2C 方向命名（場上/中繼） |

## 重點對號（認證/心跳/隊伍/初始）

| ID | 舊名 | 線上證據 | 狀態 |
| --- | --- | --- | --- |
| 1003 | C2H_CHARACTER_PASSOUT,C2S_REQ_USERCERT | 9 送點 | named+evidence+multi-name |
| 1004 | C2H_CHARACTER_PASSIN,S2C_USERCERT_RESULT | ／5 收層 | named+evidence+multi-name |
| 1023 | C2H_CHARACTER_FACEUP,C2S_REQ_USERCERT2 | 9 送點 | named+evidence+multi-name |
| 1024 | C2H_CHARACTER_BOXOUT,S2C_USERCERT2_RESULT,S2C_USERCERT_RESULT2 | ／1 收層 | named+evidence+multi-name |
| 1031 | C2H_CHARACTER_GOALINAFTER | 3 送點 | named+evidence |
| 20000 | — | 1 送點 | evidence-only |
| 6017 | S2C_TEAM_MEMBER_RES | ／5 收層 | named+evidence |
| 6020 | C2S_FS_CLUBMEMBER_CNT,C2S_TEAM_CHANGE_REQ | 1 送點 | named+evidence+multi-name |
| 6024 | C2S_GAME_READY_OK_REQ,C2S_PLAY_READY_OK_REQ | 1 送點 | named+evidence+multi-name |
| 6025 | S2C_GAMESTART_RES,S2C_STARTGAME_REQ | ／2 收層 | named+evidence+multi-name |
| 6030 | S2C_INITIALGAME_REQ | ／6 收層 | named+evidence |
| 6083 | C2S_CHECK_ALIVE_REQ,S2C_TCP_CONNECT_READY_REQ | — | named+alias+multi-name |
| 6084 | C2S_TCP_CONNECT_READY_RES,S2C_CHECK_ALIVE_RES | ／4 收層 | named+evidence+multi-name |
| 6895 | — | 4 送點 | evidence-only |

## 使用與紅線

* 名稱為**舊標頭行為級語意**（請求/回應/事件名），可作伺服器 API 命名；數值/規則語意不推測（紅線：遊戲語意不猜）。
* 同 ID 多名（別名組）表示舊標頭跨用途複用——台版用途須以線上證據為準，不以單名代全。
* 「僅線上證據」＝台版新碼或舊名缺列（legacy-ids.md「台表未列」不證實不存在）；「僅見舊名」＝此端無收送證據。
* 文案鍵為**同函式共現**線索（packet-text.md 方法論），非執行路徑證明。
