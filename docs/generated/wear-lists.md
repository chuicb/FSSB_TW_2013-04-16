# 兩份本機目錄、外觀清單和 SetCharFeature

[判讀](../appearance.md) · [角色讀序](balances.md) · [目錄和持有](inventory.md) · [重建判斷](costumes.md) · [標記和排序](channels.md)

## 從 6068 到 557630

同一畫面內也要分兩條路。表內 VA 均為十六進位。t=1、4 走狀態寫入（`5575A0` 的兩個呼叫），4 另把當下的清單交 `557340`。另讀 n 列的分支才有右側三個點。這不是收到一列就立即覆蓋查詢表。

| 畫面 | 狀態及存表的 k | 寫 0 | 寫 1 | 存表 | 讀值 | 五碼讀點 | 暫存插入 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ClubLobby | EBP−1Ch | 643E1D | 643E96 | 643F17 | 644023 | 64408A | 644361 |
| Lobby | 畫面+788 | 718DDF | 718E61 | 718EE9 | 71903B | 7190A2 | 719336 |
| ItemShop | 畫面+5092 | 6D4A96 | 6D4B39 | 6D4BC1 | 6D4CDA | 6D4D41 | 6D4FF1 |

- L379397–379418、470717–470739、440712–440736：ClubLobby、Lobby 的 k 來自本支第二讀（後者經 +788）；ItemShop 第二讀在 EBP−1Ch，呼叫前卻取畫面 +5092（`6D4A89/6D4B2C/6D4BAD`）。不可把三者都稱為第二讀。
- `5575B0` 寫的是 `+28+k` 的 byte。`557340` L259317–259361 只見 k=0 清第一表 A、k=1 清 +12 的第二表 B，再經 `557FB0 → 46BCB0` 逐列插入。這個 k 不是 `5575C0/5575F0` 的先後選擇欄 `+32`。不假定先收到哪一批、管理器是否相同或當時是否已有表。
- [讀點序號](inventory.md) 3…6 寫 EBP−DCh 起的 +12、8、16、24。第 5（從 0 算）及第 7 對應表中值、五碼；相對**線上列首**為 +8、+16+4j，相對**本機列首**為 +16、+28+4j，j=0…4。`46D01D/25` 複製 44 DWORD。Item `AF5B50` 的 54 B 列不在這三條存表路徑內。
- `557630`：+32 等於 1 先 B 後 A，其餘先 A 後 B。先 `557E70` 計符合的列數，非零才 `557EF0` 取首列；兩者都把節點 +8 起 176 B 按值傳給 `556FF0`。L259155／`556FF9–55702E` 比 EBP+24h…34h 和 B8h 的查詢碼，任一相等即命中。`557839/557A82` 複製回 176 B；都不合則回 0。**沒有改尾 1 的步驟**。

`wear-tests.tsv` 共 69 個代入。A 的「值:五碼」依次為 `1:2112991,12,13,14,15`、`4:21,22,2112991,2112991,25`、`0:31,32,33,34,35`；B 是 `12:41,42,43,44,2112991`、`16:51,52,53,54,55`。純數字示例，假設查詢期間表不變。2112991 在 A 計兩列，不是三次；先 A 得 1、先 B 得 12。35 有列且值為 0，2112992 則是未找到，兩者最後都可能把 0 放進外觀對。

## 6011 交出去的並非兩個收到的 DWORD

沿用 [char-copies.tsv 的序號](balances.md)。U=info+4056，13、14、18 分別在 63、67、79+步長×i。`Q` 是第一個 `557630`，`I` 是把 `(code, value)` 插入 U+28 的 `45C800`，`B` 是另讀 1 B。順序按 PE 位置，不代表每條路都走查詢；不列同一圈的其他用途。`value` 是把暫存列 +16 放到 code 旁邊的寫點。

| 畫面 | 次序 | Q | value | I | type 來源 | face 來源 | 57B400 | 90CC30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ClubLobby | QI | 64C400 | 64C40B | 64C451 | U+16←13 | U+20←14 | 64C4C7 | 64C502 |
| Item | QI | AF6C2E | AF6C39 | AF6C95 | U+16 | EBP←14 | AF6CCC | AF6D0A |
| ItemShop | QIB | 6D5B00 | 6D5B0B | 6D5B67 | U+16 | EBP←14 | 6D605D | 6D609B |
| Lobby | QI | 70DB70 | 70DB7B | 70DBD7 | U+16←13 | U+20←14 | 70DDA6 | 70DDEA |
| MyItemShop | QIB | 74A1A8 | 74A1B3 | 74A20C | U+16 | EBP←14 | 74A6F9 | 74A731 |
| MySkillShop | QBI | 75DA44 | 75DA4F | 75DAB3 | U+16←13 | U+20←14 | 75DAE7 | 75DB28 |
| RandomCardShop | QIB | 4544FB | 454506 | 454562 | U+16 | EBP←14 | 454E5D | 454E9B |
| SkillShop | BQI | 859405 | 859410 | 859456 | U+16←13 | U+20←14 | 85948A | 8594C5,859500 |
| SpecialClothesShop | QIB | 467916 | 467921 | 46797D | U+16 | EBP←14 | 467DFC | 467E3A |

- `456301` 清查詢暫存 +16，另有成對局部清零；有些畫面會略過查詢。即使有 B，這裡也不是把它接在 code 後交給模型。Lobby L466589–466612 另有條件式附加，見 `70DD76`。`45CB00/45DEC0` 寫到節點 +8/+12。
- `U+16` 沒畫箭頭表示第 13 讀先落棧，呼叫仍取 U，不用這個棧值替代。例 MyItemShop：`749ECC` → EBP−18h，`74A727` 卻取 U+16；`749EE7` → EBP−28h，`74A71C` 確實取這一欄。`57B400` L278825–278830 用第一值找一列 8 B 的配對，呼叫端取 +4 另作參數；此欄不是外觀對的 value。假設配對存在。
- SkillShop `8594C5/859500` 同參數，接收物件分別來自 `11B1410` 和畫面 +688；MySkillShop `75DB28` 取畫面 +28592。不能把十個呼叫當十個獨立收包點。

## 同函式的其他來源

`wear-calls.tsv` 以函式、檔名、函式名、追蹤行、旗標把 C 和 PE 交叉配對。26 支函式共 39 處，flag=1 有 34 處，0 有 5 處。traceLine 是內嵌字串旁的數字，**不是**此版反編譯的 Cline。Expr 欄保留 C 表達式作定位，不用其推測型別換算偏移。

| 函式 | 呼叫點（flag） | 追蹤名 | C 行 |
| --- | --- | --- | --- |
| 454110 | 454E9B (1) | CInterfaceLayer_RandomCardShop::Process_CharFeature | 143860 |
| 4675E0 | 467E3A (1) | CInterfaceLayer_SpecialClothesShop::Process_CharFeature | 152143 |
| 615380 | 6159E9 (1)、615C0A (1) | CInterfaceLayer_Channel::RotateCharacterStart | 358605,358578 |
| 64C070 | 64C502 (1) | CInterfaceLayer_ClubLobby::Process_CharFeature | 382902 |
| 6D57C0 | 6D609B (1) | CInterfaceLayer_ItemShop::Process_CharFeature | 441440 |
| 6F58C0 | 6F5CB1 (1) | CInterfaceLayer_Lobby::Process_GroupBattleMemberClassCaptain | 454921 |
| 6FE1C0 | 6FE2DE (1) | CInterfaceLayer_Lobby::Singleplay_VsCom | 458753 |
| 6FE4B0 | 6FE5CE (1) | CInterfaceLayer_Lobby::Singleplay_Mission | 458833 |
| 701D30 | 7027E9 (1) | CInterfaceLayer_Lobby::CBMouseLBtnUpRadio | 460971 |
| 70D5E0 | 70DDEA (1) | CInterfaceLayer_Lobby::Process_CharFeature | 466618 |
| 749D20 | 74A731 (1) | CInterfaceLayer_MyItemShop::Process_CharFeature | 492735 |
| 756340 | 757899 (1) | CInterfaceLayer_MySkillShop::Connect | 498421 |
| 75D610 | 75DB28 (1) | CInterfaceLayer_MySkillShop::Process_CharacterInfo | 500652 |
| 7ED240 | 7ED72E (1)、7ED7FC (1) | CInterfaceLayer_ReplayRoom::CreateCharacter | 563287,563260 |
| 813C60 | 814953 (1)、814F33 (1)、8156BF (1) | CInterfaceLayer_Room::Process_RoomUserList | 579686,579558,579900 |
| 8523F0 | 8541B1 (1)、8541F5 (1) | CInterfaceLayer_SkillShop::Connect | 607552,607562 |
| 859070 | 8594C5 (1)、859500 (1) | CInterfaceLayer_SkillShop::Process_CharacterInfo | 609615,609625 |
| 953790 | 9590D9 (1) | CInterfaceLayer_Room_AI::CreateCharacter | 729616 |
| A65D30 | A664AB (0) | CLogicLayer_VSLobby::Process_ChangeItemInfoApply | 853332 |
| A6A040 | A6B2B9 (0) | CLogicLayer_VSLobby::ProcessTCPPacket_CharacterInfo | 855546 |
| A6DD90 | A6E373 (0) | CLogicLayer_VSLobby::ProcessTCPPacket_CharacterChangeTeam | 856992 |
| A77EA0 | A78137 (1)、A781A1 (1)、A787C5 (1)、A7882F (1)、A78B3D (0)、A78BB0 (0) | CCharacterThread::ThreadFunc_CharacterLoad | 862125,862138,861920,861933,862255,862270 |
| A8BEE0 | A8C58B (1) | CInterfaceLayer_VSLobby::Process_LoadGame | 871115 |
| AA1BB0 | AA28DA (1)、AA2A69 (1) | CInterfaceLayer_VSLobby::Process_RoomUserList | 880892,880820 |
| AF68F0 | AF6D0A (1) | CInterfaceLayer_Item::Process_CharFeature | 921711 |
| B0BE80 | B0C79F (1)、B0C87C (1) | CObserverSystem::Process_RoomUserList | 930708,930665 |

直接 E8 及字面參數，不含另行建列或虛呼叫。表中的 Room、角色執行緒、VS 等並非全經 6011；也不能由持有列 N+68 或 UI 提示反推表內清單、刷新時機或伺服器裝備條件。
