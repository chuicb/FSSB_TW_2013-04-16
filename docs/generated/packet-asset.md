# Packet × Asset 目錄交叉

[語意統合](packet-semantics.md) · [文案交集](packet-text.md) · [用戶端目錄](catalog.md) · [技能庫](skill-bag.md) · [總樞紐](../packet.md)

資產域文字鍵（鍵名含 ITEM／SKILL／SHOP／CARD／COSTUME／CLUB／TOUR）共 231 種、綁定 130 個消息碼；標頭資產型欄位 35 處（28 種欄名）。**方法告誡**（同 packet-text.md）：同函共現＝線索非身份——域鍵掛碼不證該碼即此域；**雙源強綁**（域詞亦見於舊名）為強綁定。

## 雙源強綁（域鍵 × 舊名對號）

| ID | 域 | 舊名 | 對號域詞 |
| --- | --- | --- | --- |
| 6009 | CLUB,TOUR | S2C_FS_GAMESVR_SELECT_RES | TOUR |
| 6065 | ITEM | C2S_USERITEM_LIST_REQ | ITEM |
| 6069 | ITEM | C2S_ITEM_SELECT_REQ | ITEM |
| 6070 | ITEM | S2C_ITEM_SELECT_RES | ITEM |
| 6079 | ITEM | C2S_SHOPITEM_SELECT_REQ | ITEM |
| 6080 | ITEM | S2C_SHOPITEM_SELECT_RES | ITEM |
| 6413 | CLUB | C2S_EXIT_CLUB_REQ,C2S_EXIT_CLUE_REQ | CLUB |
| 6423 | CLUB | S2C_CLUB_MEMBER_DEL | CLUB |
| 6428 | CLUB | C2S_CLUB_MEMBER_ADMIN_UPDATE | CLUB |
| 6429 | CLUB | S2C_CLUB_MEMBER_ADMIN_UPDATE | CLUB |
| 6446 | CLUB | S2C_CLUB_SINFO_RES | CLUB |
| 6450 | CLUB | C2S_CLUB_CREATE_REQ | CLUB |
| 6451 | CLUB | S2C_CLUB_CREATE_RES | CLUB |
| 6453 | CLUB | S2C_CLUB_DESTROY_RES | CLUB |
| 6457 | CLUB | S2C_CLUB_BREAK_RES | CLUB |
| 6462 | CLUB | C2S_CLUB_ADD_NOTICE_REQ,C2S_CLUB_ADMIN_NOTICE_REQ | CLUB |
| 6472 | CLUB | C2S_CLUB_ADD_LINENOTICE_REQ,C2S_CLUB_ADMIN_LINENOTICE_REQ | CLUB |
| 10013 | CLUB | S2C_CHECK_DUPLICATION_CLUBNAME_RES | CLUB |
| 10015 | CLUB | S2C_SET_DUPLICATION_CLUBNAME_RES | CLUB |

共 19 碼雙源強綁；其餘為共現提示（見 [packet-text.md](packet-text.md) 方法節與告誡）。

## 資產域 × 碼

| 域 | 碼數 | 碼例 |
| --- | --- | --- |
| ITEM | 39 | 5043,5044,5202,6065,6069,6070,6073,6079… |
| CARD | 10 | 6358,6801,6809,6815,6816,6817,6819,6821… |
| CLUB | 48 | 4003,5202,5503,5505,5507,6009,6038,6053… |
| TOUR | 46 | 3006,3008,5002,6009,6011,6053,6077,6095… |

## 標頭資產型欄位（結構側）

| 欄名 | 處數 | 例（檔:行） |
| --- | --- | --- |
| iBasicSkill | 1 | FSCommon.h:1043 |
| iClubCode | 1 | FSCommon.h:1216 |
| iClubSerialNum | 1 | FSGameCommon.h:822 |
| iContentsCode | 3 | FSCommon.h:675 |
| iContentsCode2 | 1 | FSCommon.h:678 |
| iIsClubMember | 1 | FSCommon.h:1217 |
| iItemBonusExp | 1 | FSCommon.h:1366 |
| iItemBonusPoint | 1 | FSCommon.h:1372 |
| iItemCode | 4 | FSCommon.h:702 |
| iItemCode0 | 1 | FSCommon.h:454 |
| iItemCode1 | 1 | FSCommon.h:522 |
| iItemCode2 | 1 | FSCommon.h:523 |
| iItemCode3 | 1 | FSCommon.h:524 |
| iItemCode4 | 1 | FSCommon.h:525 |
| iItemIdx | 1 | FSCommon.h:473 |
| iLoginSkillPoint | 1 | FSCommon.h:1408 |
| iMaxSkillSlotNum | 1 | FSCommon.h:1053 |
| iSkill0 | 1 | FSCommon.h:1040 |
| iSkill1 | 1 | FSCommon.h:1041 |
| iSkillNo | 2 | FSCommon.h:753 |
| iSkillPoint | 2 | FSCommon.h:797 |
| iSkillStock0 | 1 | FSCommon.h:1049 |
| iSkillStock1 | 1 | FSCommon.h:1050 |
| iUseSkillSlotNum | 1 | FSCommon.h:1052 |
| iaContentsCode | 1 | FSCommon.h:765 |
| iaSkillPoint | 1 | FSCommon.h:762 |
| iaUseSkill | 1 | FSCommon.h:1044 |
| iaUseSkillType | 1 | FSCommon.h:1045 |

* 欄位為**結構側**資產引用型（攜碼欄）；結構→消息的逐欄綁定僅 5106=S2C_MY_DETAIL_INFO//SUserInfo 明載（NexusCommon.h:235），其餘結構↔消息綁定屬紅線（ID↔結構不可還原勿臆造）。
* 用戶端側目錄（itemshop.txt 碼、文字表、資源）見 [catalog.md](catalog.md)；技能庫見 [skill-bag.md](skill-bag.md)。
