# 主 TCP · 應用 ID 索引

[讀法與已拆欄位](../tcp.md) · [送出](primary-send.md) · [接收](primary-receive.md) · [文案](packet-text.md) · [可能回送](edges.md)

主線數字直送點與接收分派器 selector 的聯集，**不含**另處理的控制 10/11/12、回報 32118、未定 ID queue；心跳 20000 的接收不走一般分派。副 TCP 和場上 ID 不在此表。
可數直送 ID 411、接收候選 ID 524、交集 [7101, 8500]，聯集 933。
另註經 647D60 / 836BF0 的 12 個上游 call，都是 4 B。直送點數及長度不含這些呼叫；例如 4001 同時有 8 B 直送與 4 B 間接送。
收發兩欄為獨立證據，不將奇數 ID + 1 當作回應。… 表示至少一個送點未定長。收軌跡 ✓ 包含轉交與整段複製；未列 scope 僅指沒有列入此靜態索引。

| ID | Hex | 直送點數 | 直送 body B | 經 wrapper 點數 | 收軌跡 | 收 scope（不含層內二次轉交） |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 0002 | 1 | 0 | – | – | – |
| 1003 | 03EB | 9 | 176,226,246 | – | – | – |
| 1004 | 03EC | – | – | – | ✓ | Channel, ClubList, ClubLobby, Common, GameLogic, IDCheck, Lobby, Login, MyClub, VSLobby, VSLogic |
| 1023 | 03FF | 9 | 160,230,232 | – | – | – |
| 1024 | 0400 | – | – | – | ✓ | GameLogic, Shared, VSLogic |
| 1031 | 0407 | 3 | 172 | – | – | – |
| 1032 | 0408 | – | – | – | ✓ | Channel, Shared, VSLogic |
| 1302 | 0516 | – | – | – | – | Common |
| 1501 | 05DD | – | – | – | ✓ | Channel, ClubList, ClubLobby, CoachCardShop, Common, GameLogic, ItemShop, Lobby, Login, MyCoachCard, MyItemShop, MySkillShop, Rank, Room, Shared, SkillShop, VSLobby, VSLogic |
| 1502 | 05DE | – | – | – | ✓ | Channel, Common, GameLogic, VSLogic |
| 1503 | 05DF | – | – | – | – | Channel, Common, GameLogic, VSLogic |
| 1504 | 05E0 | 1 | 0 | – | – | – |
| 3001 | 0BB9 | 2 | … | – | – | – |
| 3002 | 0BBA | – | – | – | ✓ | ClubLobby, Lobby |
| 3003 | 0BBB | 6 | 0,4,8 | – | – | – |
| 3004 | 0BBC | – | – | – | ✓ | ClubLobby, Lobby, Room |
| 3005 | 0BBD | 3 | …,74 | – | – | – |
| 3006 | 0BBE | – | – | – | ✓ | Lobby |
| 3007 | 0BBF | 7 | 14,20 | – | – | – |
| 3008 | 0BC0 | – | – | – | ✓ | GameLogic, Lobby |
| 3012 | 0BC4 | – | – | – | ✓ | ClubLobby, GameLogic, Lobby, VSLobby, VSLogic |
| 3015 | 0BC7 | 1 | 8 | – | – | – |
| 3016 | 0BC8 | – | – | – | ✓ | Common, PopupInviteTournament, VSLogic |
| 3017 | 0BC9 | – | – | – | ✓ | Common, PopupInviteTournament, VSLogic |
| 3018 | 0BCA | – | – | – | – | Common, PopupInviteTournament, VSLogic |
| 3052 | 0BEC | – | – | – | – | Room |
| 3407 | 0D4F | 2 | 4 | – | – | – |
| 3408 | 0D50 | – | – | – | ✓ | Login |
| 3450 | 0D7A | 1 | 1 | – | – | – |
| 3451 | 0D7B | – | – | – | ✓ | Lobby |
| 3460 | 0D84 | 3 | 1 | – | – | – |
| 3461 | 0D85 | – | – | – | ✓ | ClubLobby, Lobby, Room |
| 3501 | 0DAD | 2 | 4 | – | – | – |
| 3502 | 0DAE | – | – | – | ✓ | Lobby |
| 3503 | 0DAF | 2 | 4 | – | – | – |
| 3504 | 0DB0 | – | – | – | ✓ | Channel |
| 3505 | 0DB1 | 4 | 4 | – | – | – |
| 3506 | 0DB2 | – | – | – | ✓ | Channel, Lobby, VSLobby, VSLogic |
| 3507 | 0DB3 | 1 | 8 | – | – | – |
| 3508 | 0DB4 | – | – | – | ✓ | Channel |
| 3509 | 0DB5 | 1 | 0 | – | – | – |
| 3510 | 0DB6 | – | – | – | ✓ | Channel |
| 3511 | 0DB7 | 1 | 0 | – | – | – |
| 3512 | 0DB8 | – | – | – | ✓ | Channel |
| 3514 | 0DBA | – | – | – | – | Channel, Common, GameLogic, Lobby, Room, VSLobby, VSLogic |
| 3515 | 0DBB | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 4001 | 0FA1 | 4 | 8 | 1 | – | – |
| 4002 | 0FA2 | – | – | – | ✓ | GameLogic, Room |
| 4003 | 0FA3 | 5 | 15,19 | – | – | – |
| 4005 | 0FA5 | 2 | 15 | – | – | – |
| 4006 | 0FA6 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 4010 | 0FAA | – | – | – | ✓ | Lobby, Room, TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 4014 | 0FAE | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 4015 | 0FAF | 1 | 0 | – | – | – |
| 4016 | 0FB0 | – | – | – | ✓ | GameLogic |
| 4017 | 0FB1 | 1 | 15 | – | – | – |
| 4018 | 0FB2 | – | – | – | ✓ | GameLogic |
| 4129 | 1021 | 1 | 0 | – | – | – |
| 4130 | 1022 | – | – | – | ✓ | GameLogic |
| 4131 | 1023 | 1 | 0 | – | – | – |
| 4132 | 1024 | – | – | – | ✓ | GameLogic |
| 5001 | 1389 | 8 | …,8 | – | – | – |
| 5002 | 138A | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, GameLogic, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, Rank, Room, Shared, SkillShop, SpecialClothesShop, SpecialTeamList, TOTournamentWholeList, Tournament, TournamentMatchList, VSLobby, VSLogic |
| 5031 | 13A7 | 1 | 120 | – | – | – |
| 5032 | 13A8 | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 5033 | 13A9 | 6 | 0,4 | – | – | – |
| 5034 | 13AA | – | – | – | ✓ | Common, VSLogic |
| 5041 | 13B1 | 2 | 0 | – | – | – |
| 5042 | 13B2 | – | – | – | ✓ | GameLogic, Lobby |
| 5043 | 13B3 | 1 | 0 | – | – | – |
| 5044 | 13B4 | – | – | – | ✓ | MyItemShop |
| 5046 | 13B6 | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 5051 | 13BB | – | – | – | ✓ | Common, VSLogic |
| 5057 | 13C1 | – | – | – | ✓ | Channel |
| 5060 | 13C4 | 5 | 8 | – | – | – |
| 5061 | 13C5 | – | – | – | ✓ | MyItemShop, Room, TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 5201 | 1451 | 1 | 0 | – | – | – |
| 5202 | 1452 | – | – | – | ✓ | Channel, ClubLobby, Common, GameLogic, IDCheck, Lobby, Login, Room |
| 5203 | 1453 | – | – | – | ✓ | Common |
| 5205 | 1455 | – | – | – | ✓ | Channel, Common |
| 5314 | 14C2 | – | – | – | ✓ | Common, VSLogic |
| 5315 | 14C3 | 2 | 4 | – | – | – |
| 5316 | 14C4 | 2 | 0 | – | – | – |
| 5317 | 14C5 | – | – | – | ✓ | Lobby, VSLobby, VSLogic |
| 5318 | 14C6 | 1 | 0 | – | – | – |
| 5319 | 14C7 | – | – | – | ✓ | Lobby |
| 5503 | 157F | 3 | 15 | – | – | – |
| 5504 | 1580 | – | – | – | ✓ | Common, Lobby, Shared |
| 5505 | 1581 | 1 | 17 | – | – | – |
| 5506 | 1582 | – | – | – | ✓ | Lobby |
| 5507 | 1583 | 1 | 0 | – | – | – |
| 5508 | 1584 | – | – | – | ✓ | Lobby |
| 5509 | 1585 | 1 | … | – | – | – |
| 5510 | 1586 | – | – | – | ✓ | Lobby |
| 5552 | 15B0 | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 5555 | 15B3 | – | – | – | ✓ | Channel, Login |
| 5562 | 15BA | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 6006 | 1776 | 1 | 4 | 1 | – | – |
| 6007 | 1777 | – | – | – | ✓ | Channel, VSLogic |
| 6008 | 1778 | 2 | 4 | – | – | – |
| 6009 | 1779 | – | – | – | ✓ | Channel, IDCheck, VSLogic |
| 6010 | 177A | 4 | 21 | – | – | – |
| 6011 | 177B | – | – | – | ✓ | ClubLobby, Item, ItemShop, Lobby, MyItemShop, MySkillShop, RandomCardShop, SkillShop, SpecialClothesShop |
| 6012 | 177C | 5 | 4 | 1 | – | – |
| 6013 | 177D | – | – | – | ✓ | Channel |
| 6016 | 1780 | 1 | 4 | 1 | – | – |
| 6017 | 1781 | – | – | – | ✓ | GameLogic, Lobby, Room, TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 6018 | 1782 | 2 | 4 | – | – | – |
| 6020 | 1784 | 1 | 4 | – | – | – |
| 6021 | 1785 | – | – | – | ✓ | Room |
| 6022 | 1786 | 4 | 4 | – | – | – |
| 6024 | 1788 | 1 | 0 | – | – | – |
| 6025 | 1789 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 6026 | 178A | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 6028 | 178C | 1 | 12 | – | – | – |
| 6029 | 178D | 1 | 4 | – | – | – |
| 6030 | 178E | – | – | – | ✓ | ClubLobby, GameLogic, Lobby, Room, TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 6031 | 178F | 3 | 4 | – | – | – |
| 6032 | 1790 | 3 | 8,16 | – | – | – |
| 6033 | 1791 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 6034 | 1792 | 2 | 4 | – | – | – |
| 6035 | 1793 | 1 | … | – | – | – |
| 6036 | 1794 | – | – | – | ✓ | GameLogic |
| 6038 | 1796 | 27 | …,17 | – | – | – |
| 6039 | 1797 | – | – | – | ✓ | ClubList, ClubLobby, ClubManage, CoachCardShop, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, RandomCardShop, Rank, Room, SkillShop, SpecialClothesShop, VSLogic |
| 6040 | 1798 | 1 | 4 | – | – | – |
| 6041 | 1799 | – | – | – | ✓ | Lobby, Room, VSLobby, VSLogic |
| 6044 | 179C | 2 | 8 | – | – | – |
| 6045 | 179D | – | – | – | ✓ | ClubLobby, Lobby |
| 6046 | 179E | 2 | 4 | – | – | – |
| 6047 | 179F | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 6053 | 17A5 | 2 | …,17 | – | – | – |
| 6054 | 17A6 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 6055 | 17A7 | – | – | – | – | Room, VSLobby, VSLogic |
| 6056 | 17A8 | – | – | – | ✓ | Common, VSLogic |
| 6057 | 17A9 | – | – | – | ✓ | Shared, VSLogic |
| 6058 | 17AA | 1 | 0 | – | – | – |
| 6059 | 17AB | – | – | – | ✓ | GameLogic |
| 6060 | 17AC | – | – | – | – | GameLogic |
| 6061 | 17AD | 16 | 4 | 1 | – | – |
| 6062 | 17AE | – | – | – | ✓ | ClubLobby, CoachCardShop, ItemShop, Lobby, MyCoachCard, MyItemShop, MySkillShop, RandomCardShop, SkillShop, SpecialClothesShop |
| 6063 | 17AF | 3 | 4 | – | – | – |
| 6064 | 17B0 | – | – | – | ✓ | Item, ItemShop, MyItemShop |
| 6065 | 17B1 | 5 | 8,12 | – | – | – |
| 6066 | 17B2 | – | – | – | ✓ | Item, MyItemShop |
| 6067 | 17B3 | 4 | 12 | – | – | – |
| 6068 | 17B4 | – | – | – | ✓ | ClubLobby, Item, ItemShop, Lobby |
| 6069 | 17B5 | 30 | …,8,12,16,20,24 | – | – | – |
| 6070 | 17B6 | – | – | – | ✓ | Channel, CreateChar_2, Item, ItemShop, MyItemShop, SpecialClothesShop |
| 6073 | 17B9 | 7 | 4 | – | – | – |
| 6076 | 17BC | – | – | – | – | Room, VSLobby, VSLogic |
| 6077 | 17BD | – | – | – | ✓ | Channel, ClubList, ClubLobby, CoachCardShop, Common, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, RandomCardShop, SkillShop, SpecialClothesShop, SpecialTeamList, VSLogic |
| 6078 | 17BE | 1 | 4 | – | – | – |
| 6079 | 17BF | 3 | 8,12 | – | – | – |
| 6080 | 17C0 | – | – | – | ✓ | Channel, CreateChar_2, CreateChar_Special2, Item, ItemShop, SpecialTeamList |
| 6081 | 17C1 | 1 | 4 | – | – | – |
| 6082 | 17C2 | – | – | – | ✓ | Channel, GameLogic, IDCheck, Shared, VSLogic |
| 6084 | 17C4 | – | – | – | ✓ | Common, GameLogic, Lobby, MySkillShop, Room, SkillShop, VSLogic |
| 6085 | 17C5 | 1 | 4 | – | – | – |
| 6086 | 17C6 | – | – | – | – | GameLogic |
| 6087 | 17C7 | – | – | – | ✓ | Room |
| 6089 | 17C9 | 1 | 4 | – | – | – |
| 6090 | 17CA | – | – | – | ✓ | Room |
| 6093 | 17CD | 1 | 15 | – | – | – |
| 6094 | 17CE | – | – | – | ✓ | ItemShop, SpecialClothesShop |
| 6095 | 17CF | 2 | 0 | – | – | – |
| 6096 | 17D0 | – | – | – | ✓ | ItemShop, SpecialClothesShop |
| 6099 | 17D3 | 1 | 4 | – | – | – |
| 6100 | 17D4 | – | – | – | ✓ | Channel |
| 6101 | 17D5 | 16 | 4 | 1 | – | – |
| 6102 | 17D6 | – | – | – | ✓ | ClubLobby, CoachCardShop, ItemShop, Lobby, MyCoachCard, MyItemShop, MySkillShop, RandomCardShop, SkillShop, SpecialClothesShop |
| 6103 | 17D7 | 2 | 4 | – | – | – |
| 6104 | 17D8 | – | – | – | ✓ | MySkillShop, SkillShop |
| 6105 | 17D9 | 1 | 8 | – | – | – |
| 6106 | 17DA | – | – | – | ✓ | SkillShop |
| 6107 | 17DB | 1 | 12 | – | – | – |
| 6108 | 17DC | – | – | – | ✓ | SkillShop |
| 6110 | 17DE | – | – | – | ✓ | Common, GameLogic, ItemShop, MyItemShop, SkillShop, VSLogic |
| 6113 | 17E1 | 2 | 0,4 | – | – | – |
| 6114 | 17E2 | – | – | – | ✓ | MySkillShop |
| 6115 | 17E3 | 3 | 0,4 | – | – | – |
| 6116 | 17E4 | – | – | – | ✓ | MySkillShop |
| 6117 | 17E5 | 1 | 8 | – | – | – |
| 6118 | 17E6 | – | – | – | ✓ | MySkillShop |
| 6119 | 17E7 | 2 | 8,12 | – | – | – |
| 6121 | 17E9 | 2 | 0 | 1 | – | – |
| 6122 | 17EA | – | – | – | ✓ | Common, Room, VSLobby, VSLogic |
| 6123 | 17EB | 1 | 15 | – | – | – |
| 6124 | 17EC | – | – | – | ✓ | MyItemShop |
| 6125 | 17ED | 2 | 4 | – | – | – |
| 6126 | 17EE | – | – | – | ✓ | MyItemShop |
| 6127 | 17EF | 1 | 8 | – | – | – |
| 6128 | 17F0 | – | – | – | ✓ | MyItemShop |
| 6129 | 17F1 | 1 | 19 | – | – | – |
| 6130 | 17F2 | – | – | – | ✓ | MyItemShop |
| 6131 | 17F3 | 1 | 15 | – | – | – |
| 6132 | 17F4 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 6133 | 17F5 | 2 | 15 | – | – | – |
| 6134 | 17F6 | 1 | 0 | – | – | – |
| 6135 | 17F7 | – | – | – | ✓ | Channel |
| 6140 | 17FC | – | – | – | ✓ | VSLogic |
| 6141 | 17FD | 4 | 4 | – | – | – |
| 6142 | 17FE | – | – | – | ✓ | Room, TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 6143 | 17FF | 4 | … | – | – | – |
| 6144 | 1800 | – | – | – | ✓ | MyItemShop, Room, TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 6145 | 1801 | 3 | 0,4 | 1 | – | – |
| 6146 | 1802 | – | – | – | ✓ | Room, TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 6147 | 1803 | 3 | … | – | – | – |
| 6149 | 1805 | 1 | 4 | – | – | – |
| 6150 | 1806 | – | – | – | ✓ | MyItemShop |
| 6151 | 1807 | 14 | 4 | 1 | – | – |
| 6152 | 1808 | – | – | – | ✓ | ClubList, ClubLobby, ClubManage, CoachCardShop, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, SkillShop, SpecialClothesShop, SpecialTeamList |
| 6153 | 1809 | 4 | 16 | – | – | – |
| 6154 | 180A | – | – | – | ✓ | Rank |
| 6157 | 180D | 5 | 19 | – | – | – |
| 6158 | 180E | – | – | – | ✓ | Rank |
| 6159 | 180F | 1 | 4 | – | – | – |
| 6160 | 1810 | – | – | – | ✓ | Rank |
| 6161 | 1811 | 1 | 8 | – | – | – |
| 6162 | 1812 | – | – | – | ✓ | Rank |
| 6163 | 1813 | 1 | 17 | – | – | – |
| 6164 | 1814 | – | – | – | ✓ | Rank |
| 6165 | 1815 | 1 | 0 | – | – | – |
| 6166 | 1816 | – | – | – | ✓ | MyClub |
| 6167 | 1817 | 3 | 0 | – | – | – |
| 6168 | 1818 | – | – | – | ✓ | ClubList, ClubLobby, Lobby |
| 6171 | 181B | – | – | – | – | Shared, VSLogic |
| 6172 | 181C | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, GameLogic, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, Rank, Room, SkillShop, SpecialTeamList |
| 6173 | 181D | 1 | 33 | – | – | – |
| 6174 | 181E | – | – | – | ✓ | Room, VSLobby |
| 6175 | 181F | 1 | 33 | – | – | – |
| 6176 | 1820 | – | – | – | ✓ | Room |
| 6185 | 1829 | 2 | 4 | – | – | – |
| 6186 | 182A | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 6190 | 182E | – | – | – | ✓ | ItemShop |
| 6192 | 1830 | – | – | – | ✓ | ItemShop |
| 6194 | 1832 | – | – | – | ✓ | Shared |
| 6195 | 1833 | – | – | – | ✓ | Shared |
| 6196 | 1834 | – | – | – | ✓ | Shared |
| 6197 | 1835 | 4 | 4 | – | – | – |
| 6199 | 1837 | – | – | – | ✓ | GameLogic, Room |
| 6200 | 1838 | 3 | 0 | – | – | – |
| 6201 | 1839 | 3 | 8 | – | – | – |
| 6205 | 183D | 3 | 2,4 | – | – | – |
| 6206 | 183E | – | – | – | ✓ | Channel |
| 6211 | 1843 | 1 | … | – | – | – |
| 6212 | 1844 | – | – | – | ✓ | Channel |
| 6213 | 1845 | 1 | 8 | – | – | – |
| 6214 | 1846 | – | – | – | ✓ | MyItemShop |
| 6220 | 184C | – | – | – | ✓ | ClubLobby, CoachCardShop, GameLogic, ItemShop, Lobby, MyItemShop, RandomCardShop, Shared, SkillShop |
| 6221 | 184D | 1 | 0 | – | – | – |
| 6222 | 184E | – | – | – | ✓ | GameLogic, Shared, VSLogic |
| 6300 | 189C | – | – | – | ✓ | Common, VSLogic |
| 6301 | 189D | – | – | – | ✓ | ClubLobby, Lobby, VSLogic |
| 6302 | 189E | – | – | – | ✓ | ClubLobby, Lobby, VSLogic |
| 6305 | 18A1 | 1 | 1 | – | – | – |
| 6306 | 18A2 | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, Rank, Room, SkillShop, SpecialTeamList |
| 6307 | 18A3 | 5 | 1 | – | – | – |
| 6308 | 18A4 | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, Rank, Room, SkillShop, SpecialClothesShop, SpecialTeamList |
| 6309 | 18A5 | 1 | 1 | – | – | – |
| 6310 | 18A6 | 3 | … | – | – | – |
| 6311 | 18A7 | – | – | – | ✓ | ClubList, ClubLobby, ClubManage, CoachCardShop, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, Rank, Room, SkillShop, SpecialTeamList, VSLogic |
| 6314 | 18AA | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, GameLogic, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, Rank, Room, SkillShop, SpecialTeamList |
| 6315 | 18AB | – | – | – | ✓ | Common, GameLogic |
| 6316 | 18AC | 4 | … | – | – | – |
| 6317 | 18AD | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, Rank, Room, SkillShop, SpecialTeamList |
| 6330 | 18BA | 18 | … | – | – | – |
| 6331 | 18BB | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, Rank, Room, SkillShop, SpecialTeamList, VSLogic |
| 6335 | 18BF | 6 | 15 | – | – | – |
| 6336 | 18C0 | – | – | – | ✓ | ClubLobby, Lobby, MyClub, Room, VSLogic |
| 6340 | 18C4 | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, GameLogic, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, Rank, Room, SkillShop, SpecialTeamList, VSLogic |
| 6341 | 18C5 | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, Item, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, RandomCardShop, Rank, Room, SkillShop, SpecialClothesShop, SpecialTeamList |
| 6343 | 18C7 | 18 | … | – | – | – |
| 6344 | 18C8 | – | – | – | ✓ | ClubLobby, Lobby, Room, VSLogic |
| 6345 | 18C9 | 18 | … | – | – | – |
| 6346 | 18CA | – | – | – | ✓ | ClubLobby, Lobby, Room, VSLogic |
| 6347 | 18CB | 6 | 15 | – | – | – |
| 6348 | 18CC | – | – | – | ✓ | ClubLobby, Lobby, Room, VSLogic |
| 6349 | 18CD | 6 | 15 | – | – | – |
| 6350 | 18CE | – | – | – | ✓ | ClubLobby, Lobby, Room, VSLogic |
| 6351 | 18CF | 1 | 20 | – | – | – |
| 6352 | 18D0 | – | – | – | ✓ | Common |
| 6353 | 18D1 | 2 | 1 | – | – | – |
| 6354 | 18D2 | – | – | – | ✓ | Lobby, RandomCardShop |
| 6355 | 18D3 | 1 | 0 | – | – | – |
| 6357 | 18D5 | 2 | 4 | – | – | – |
| 6358 | 18D6 | – | – | – | ✓ | RandomCardShop |
| 6359 | 18D7 | 1 | 0 | – | – | – |
| 6360 | 18D8 | – | – | – | – | RandomCardShop |
| 6361 | 18D9 | 1 | 4 | – | – | – |
| 6362 | 18DA | – | – | – | ✓ | RandomCardShop |
| 6381 | 18ED | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 6382 | 18EE | 2 | … | – | – | – |
| 6383 | 18EF | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 6384 | 18F0 | 1 | 8 | – | – | – |
| 6385 | 18F1 | 5 | 0 | – | – | – |
| 6386 | 18F2 | – | – | – | – | IDCheck |
| 6387 | 18F3 | 2 | 4 | – | – | – |
| 6390 | 18F6 | – | – | – | ✓ | GameLogic, VSLogic |
| 6392 | 18F8 | – | – | – | ✓ | GameLogic, VSLogic |
| 6393 | 18F9 | 1 | 19 | – | – | – |
| 6411 | 190B | 10 | 4 | 1 | – | – |
| 6412 | 190C | – | – | – | ✓ | ClubLobby, CoachCardShop, ItemShop, Lobby, MyCoachCard, MyItemShop, MySkillShop, RandomCardShop, Rank, SkillShop, SpecialClothesShop |
| 6413 | 190D | 8 | 0 | – | – | – |
| 6414 | 190E | – | – | – | ✓ | ClubList, ClubManage, IDCheck, MyClub |
| 6420 | 1914 | – | – | – | ✓ | ClubLobby, Lobby, MyClub, MySpecialTeam, Shared |
| 6421 | 1915 | – | – | – | ✓ | ClubLobby, Lobby, Shared |
| 6422 | 1916 | – | – | – | ✓ | Shared |
| 6423 | 1917 | – | – | – | ✓ | Shared |
| 6426 | 191A | 2 | 1 | – | – | – |
| 6427 | 191B | – | – | – | ✓ | ClubManage, MyClub |
| 6428 | 191C | 10 | 16 | – | – | – |
| 6429 | 191D | – | – | – | ✓ | ClubManage, MyClub |
| 6440 | 1928 | 1 | … | – | – | – |
| 6441 | 1929 | – | – | – | ✓ | ClubList |
| 6443 | 192B | – | – | – | ✓ | ClubList |
| 6444 | 192C | 1 | … | – | – | – |
| 6445 | 192D | 3 | 5 | – | – | – |
| 6446 | 192E | – | – | – | ✓ | ClubList, ClubManage, MyClub |
| 6448 | 1930 | – | – | – | ✓ | MyClub |
| 6450 | 1932 | 1 | … | – | – | – |
| 6451 | 1933 | – | – | – | ✓ | ClubList |
| 6452 | 1934 | 2 | 0 | – | – | – |
| 6453 | 1935 | – | – | – | – | ClubList, MyClub |
| 6456 | 1938 | 3 | 0 | – | – | – |
| 6457 | 1939 | – | – | – | ✓ | ClubList, MyClub |
| 6460 | 193C | 1 | 1 | – | – | – |
| 6461 | 193D | – | – | – | ✓ | MyClub |
| 6462 | 193E | 2 | …,1 | – | – | – |
| 6471 | 1947 | – | – | – | ✓ | MyClub |
| 6472 | 1948 | 2 | …,3 | – | – | – |
| 6486 | 1956 | 3 | 8 | – | – | – |
| 6487 | 1957 | 1 | 4 | – | – | – |
| 6488 | 1958 | – | – | – | ✓ | ClubList |
| 6491 | 195B | – | – | – | ✓ | MyClub |
| 6492 | 195C | 2 | 1 | – | – | – |
| 6493 | 195D | – | – | – | ✓ | MyClub |
| 6495 | 195F | 1 | 4 | – | – | – |
| 6496 | 1960 | – | – | – | ✓ | ClubLobby, MyClub |
| 6501 | 1965 | 1 | 0 | – | – | – |
| 6502 | 1966 | – | – | – | ✓ | ClubManage |
| 6503 | 1967 | 3 | 1 | – | – | – |
| 6504 | 1968 | – | – | – | ✓ | MyClub |
| 6505 | 1969 | 1 | 0 | – | – | – |
| 6506 | 196A | – | – | – | ✓ | MyClub |
| 6507 | 196B | 1 | 0 | – | – | – |
| 6508 | 196C | – | – | – | ✓ | ClubList |
| 6510 | 196E | 1 | 0 | – | – | – |
| 6511 | 196F | – | – | – | ✓ | ClubList |
| 6512 | 1970 | 1 | 99 | – | – | – |
| 6513 | 1971 | – | – | – | ✓ | ClubList |
| 6514 | 1972 | 1 | 82 | – | – | – |
| 6515 | 1973 | – | – | – | ✓ | ClubManage |
| 6701 | 1A2D | 1 | … | – | – | – |
| 6702 | 1A2E | – | – | – | ✓ | SpecialTeamList |
| 6703 | 1A2F | 1 | 4 | – | – | – |
| 6704 | 1A30 | – | – | – | ✓ | SpecialTeamList |
| 6705 | 1A31 | 1 | 20 | – | – | – |
| 6706 | 1A32 | – | – | – | ✓ | SpecialTeamList |
| 6707 | 1A33 | 1 | 0 | – | – | – |
| 6708 | 1A34 | – | – | – | ✓ | MySpecialTeam |
| 6709 | 1A35 | 1 | 15 | – | – | – |
| 6710 | 1A36 | – | – | – | ✓ | MySpecialTeam |
| 6712 | 1A38 | – | – | – | ✓ | ClubList, ClubLobby, ItemShop, Lobby, MyClub, MyItemShop, MySkillShop, MySpecialTeam, Rank, Room, SkillShop, SpecialTeamList |
| 6713 | 1A39 | 1 | 0 | – | – | – |
| 6714 | 1A3A | – | – | – | ✓ | MySpecialTeam |
| 6715 | 1A3B | 1 | 23 | – | – | – |
| 6716 | 1A3C | – | – | – | ✓ | MySpecialTeam |
| 6717 | 1A3D | 1 | 1 | – | – | – |
| 6718 | 1A3E | – | – | – | ✓ | MySpecialTeam |
| 6719 | 1A3F | 1 | 4 | – | – | – |
| 6720 | 1A40 | – | – | – | ✓ | MySpecialTeam |
| 6721 | 1A41 | 1 | 0 | – | – | – |
| 6722 | 1A42 | – | – | – | ✓ | MySpecialTeam |
| 6723 | 1A43 | 1 | 4 | – | – | – |
| 6724 | 1A44 | – | – | – | ✓ | MySpecialTeam |
| 6726 | 1A46 | – | – | – | ✓ | ClubLobby, Lobby |
| 6727 | 1A47 | 1 | 1 | – | – | – |
| 6728 | 1A48 | – | – | – | ✓ | ClubList, ClubLobby, ItemShop, Lobby, MyClub, MyItemShop, MySkillShop, MySpecialTeam, Rank, Room, SkillShop, SpecialTeamList |
| 6729 | 1A49 | 1 | 5 | – | – | – |
| 6730 | 1A4A | – | – | – | ✓ | ClubList, ClubLobby, ItemShop, Lobby, MyClub, MyItemShop, MySkillShop, MySpecialTeam, Rank, Room, SkillShop, SpecialTeamList |
| 6731 | 1A4B | 1 | 12 | – | – | – |
| 6732 | 1A4C | – | – | – | ✓ | Rank |
| 6733 | 1A4D | 1 | 20 | – | – | – |
| 6734 | 1A4E | – | – | – | ✓ | Rank |
| 6735 | 1A4F | 5 | 0 | – | – | – |
| 6736 | 1A50 | – | – | – | ✓ | ItemShop, Lobby, MyItemShop, MySkillShop, SkillShop |
| 6737 | 1A51 | 1 | 0 | – | – | – |
| 6738 | 1A52 | – | – | – | ✓ | MySpecialTeam |
| 6739 | 1A53 | 2 | 0 | – | – | – |
| 6740 | 1A54 | – | – | – | ✓ | ClubLobby, Lobby |
| 6741 | 1A55 | 5 | 0 | – | – | – |
| 6742 | 1A56 | – | – | – | ✓ | MySpecialTeam, SpecialTeamList |
| 6750 | 1A5E | 1 | 0 | – | – | – |
| 6751 | 1A5F | – | – | – | ✓ | Common, VSLogic |
| 6752 | 1A60 | 1 | 15 | – | – | – |
| 6753 | 1A61 | – | – | – | ✓ | Common, VSLogic |
| 6756 | 1A64 | 1 | 4 | – | – | – |
| 6757 | 1A65 | – | – | – | ✓ | Common, VSLogic |
| 6758 | 1A66 | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 6760 | 1A68 | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 6761 | 1A69 | 1 | 19 | – | – | – |
| 6762 | 1A6A | – | – | – | ✓ | Common, VSLogic |
| 6763 | 1A6B | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 6764 | 1A6C | 2 | 0 | – | – | – |
| 6765 | 1A6D | – | – | – | ✓ | ItemShop |
| 6766 | 1A6E | 8 | 4 | – | – | – |
| 6767 | 1A6F | – | – | – | ✓ | CoachCardShop, ItemShop, Lobby, MyCoachCard, MyItemShop, MySkillShop, RandomCardShop, SkillShop |
| 6768 | 1A70 | 1 | 4 | – | – | – |
| 6769 | 1A71 | – | – | – | ✓ | SpecialClothesShop |
| 6771 | 1A73 | – | – | – | ✓ | SpecialClothesShop |
| 6773 | 1A75 | – | – | – | ✓ | Lobby, SpecialClothesShop |
| 6774 | 1A76 | 2 | 16,20 | – | – | – |
| 6775 | 1A77 | – | – | – | ✓ | SpecialClothesShop |
| 6778 | 1A7A | 1 | 12 | – | – | – |
| 6779 | 1A7B | – | – | – | ✓ | SpecialClothesShop |
| 6780 | 1A7C | 1 | 4 | – | – | – |
| 6781 | 1A7D | – | – | – | ✓ | SpecialClothesShop |
| 6800 | 1A90 | 1 | 9 | – | – | – |
| 6801 | 1A91 | – | – | – | ✓ | CoachCardShop |
| 6802 | 1A92 | 2 | 9 | – | – | – |
| 6803 | 1A93 | – | – | – | ✓ | MyCoachCard, Room, VSLobby, VSLogic |
| 6804 | 1A94 | 1 | 0 | – | – | – |
| 6805 | 1A95 | – | – | – | ✓ | CoachCardShop |
| 6806 | 1A96 | 3 | 0 | – | – | – |
| 6807 | 1A97 | – | – | – | ✓ | CoachCardShop, MyCoachCard, Room, VSLobby, VSLogic |
| 6808 | 1A98 | 1 | 0 | – | – | – |
| 6809 | 1A99 | – | – | – | ✓ | MyCoachCard |
| 6810 | 1A9A | 1 | 0 | – | – | – |
| 6811 | 1A9B | – | – | – | ✓ | MyCoachCard |
| 6812 | 1A9C | 8 | 0 | – | – | – |
| 6813 | 1A9D | – | – | – | ✓ | ClubLobby, ItemShop, Lobby, MyItemShop, MySkillShop, RandomCardShop, SkillShop, SpecialClothesShop |
| 6814 | 1A9E | 2 | 8 | – | – | – |
| 6815 | 1A9F | – | – | – | ✓ | MyCoachCard |
| 6816 | 1AA0 | 1 | 0 | – | – | – |
| 6817 | 1AA1 | – | – | – | ✓ | MyCoachCard |
| 6818 | 1AA2 | 1 | 8 | – | – | – |
| 6819 | 1AA3 | – | – | – | ✓ | MyCoachCard |
| 6820 | 1AA4 | 1 | 8 | – | – | – |
| 6821 | 1AA5 | – | – | – | ✓ | MyCoachCard |
| 6822 | 1AA6 | 2 | 8 | – | – | – |
| 6823 | 1AA7 | – | – | – | ✓ | MyCoachCard |
| 6824 | 1AA8 | 1 | 8 | – | – | – |
| 6825 | 1AA9 | – | – | – | ✓ | MyCoachCard |
| 6826 | 1AAA | 1 | 8 | – | – | – |
| 6827 | 1AAB | – | – | – | ✓ | MyCoachCard, Shared, VSLogic |
| 6828 | 1AAC | – | – | – | ✓ | Shared, VSLogic |
| 6829 | 1AAD | 1 | 4 | – | – | – |
| 6830 | 1AAE | 2 | 0 | – | – | – |
| 6831 | 1AAF | – | – | – | ✓ | CoachCardShop, MyCoachCard |
| 6835 | 1AB3 | – | – | – | ✓ | Lobby, Room, TOTournamentWholeList, TournamentMatchList, VSLobby |
| 6876 | 1ADC | 1 | 0 | – | – | – |
| 6877 | 1ADD | – | – | – | – | Common, SpecialClothesShop |
| 6880 | 1AE0 | 1 | 0 | – | – | – |
| 6881 | 1AE1 | – | – | – | ✓ | SkillShop |
| 6882 | 1AE2 | 1 | … | – | – | – |
| 6883 | 1AE3 | – | – | – | ✓ | SkillShop |
| 6884 | 1AE4 | 1 | 8 | – | – | – |
| 6885 | 1AE5 | – | – | – | ✓ | SkillShop |
| 6886 | 1AE6 | 1 | 0 | – | – | – |
| 6887 | 1AE7 | – | – | – | ✓ | MySkillShop |
| 6888 | 1AE8 | 1 | 0 | – | – | – |
| 6889 | 1AE9 | – | – | – | ✓ | MySkillShop |
| 6890 | 1AEA | 1 | 0 | – | – | – |
| 6891 | 1AEB | – | – | – | ✓ | MySkillShop |
| 6892 | 1AEC | 1 | … | – | – | – |
| 6893 | 1AED | – | – | – | ✓ | MySkillShop |
| 6894 | 1AEE | – | – | – | ✓ | Shared |
| 6895 | 1AEF | 4 | 0 | – | – | – |
| 6896 | 1AF0 | – | – | – | ✓ | Lobby, Room, VSLobby |
| 6897 | 1AF1 | 1 | 0 | – | – | – |
| 6898 | 1AF2 | – | – | – | ✓ | MySkillShop |
| 6901 | 1AF5 | – | – | – | ✓ | Common, VSLogic |
| 7003 | 1B5B | 1 | 0 | – | – | – |
| 7004 | 1B5C | 1 | 8 | – | – | – |
| 7006 | 1B5E | 1 | 8 | – | – | – |
| 7008 | 1B60 | 1 | 0 | – | – | – |
| 7010 | 1B62 | 1 | 8 | – | – | – |
| 7012 | 1B64 | 3 | 4 | – | – | – |
| 7013 | 1B65 | – | – | – | – | GameLogic |
| 7014 | 1B66 | 2 | 4 | – | – | – |
| 7018 | 1B6A | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 7019 | 1B6B | – | – | – | ✓ | GameLogic |
| 7025 | 1B71 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 7028 | 1B74 | 2 | 0 | – | – | – |
| 7029 | 1B75 | 1 | 0 | – | – | – |
| 7030 | 1B76 | 2 | 4 | – | – | – |
| 7032 | 1B78 | 2 | 0 | – | – | – |
| 7034 | 1B7A | 2 | 0,2 | – | – | – |
| 7036 | 1B7C | 1 | 0 | – | – | – |
| 7043 | 1B83 | – | – | – | ✓ | GameLogic |
| 7051 | 1B8B | 2 | 2,4 | – | – | – |
| 7052 | 1B8C | – | – | – | ✓ | GameLogic |
| 7063 | 1B97 | – | – | – | ✓ | GameLogic |
| 7064 | 1B98 | 1 | 4 | – | – | – |
| 7065 | 1B99 | 1 | 8 | – | – | – |
| 7067 | 1B9B | 1 | 4 | – | – | – |
| 7069 | 1B9D | 2 | 0 | – | – | – |
| 7070 | 1B9E | 1 | 12 | – | – | – |
| 7071 | 1B9F | – | – | – | – | GameLogic |
| 7072 | 1BA0 | 1 | 80 | – | – | – |
| 7073 | 1BA1 | – | – | – | ✓ | GameLogic |
| 7074 | 1BA2 | 1 | 0 | – | – | – |
| 7075 | 1BA3 | – | – | – | ✓ | GameLogic |
| 7076 | 1BA4 | 1 | 15 | – | – | – |
| 7077 | 1BA5 | – | – | – | ✓ | Lobby |
| 7083 | 1BAB | 1 | 16 | – | – | – |
| 7084 | 1BAC | – | – | – | ✓ | MyItemShop |
| 7085 | 1BAD | 1 | 0 | – | – | – |
| 7086 | 1BAE | – | – | – | ✓ | MyItemShop |
| 7087 | 1BAF | 1 | 4 | – | – | – |
| 7088 | 1BB0 | – | – | – | ✓ | MyItemShop |
| 7090 | 1BB2 | – | – | – | ✓ | MyItemShop |
| 7091 | 1BB3 | 1 | 2 | – | – | – |
| 7092 | 1BB4 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 7093 | 1BB5 | 8 | 2 | – | – | – |
| 7094 | 1BB6 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 7095 | 1BB7 | – | – | – | – | VSLogic |
| 7096 | 1BB8 | 2 | 0 | – | – | – |
| 7097 | 1BB9 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 7098 | 1BBA | 1 | 8 | – | – | – |
| 7099 | 1BBB | 3 | 13,15 | – | – | – |
| 7100 | 1BBC | – | – | – | ✓ | Lobby, Room, VSLobby |
| 7101 | 1BBD | 3 | 0 | – | – | Lobby, Room |
| 7102 | 1BBE | – | – | – | ✓ | GameLogic |
| 7103 | 1BBF | 17 | 8 | – | – | – |
| 7105 | 1BC1 | 3 | 4 | – | – | – |
| 7107 | 1BC3 | 5 | 8 | – | – | – |
| 7108 | 1BC4 | – | – | – | ✓ | ClubLobby, Lobby, VSLobby, VSLogic |
| 7110 | 1BC6 | – | – | – | ✓ | Channel |
| 7111 | 1BC7 | 1 | 172 | – | – | – |
| 7112 | 1BC8 | – | – | – | ✓ | Channel, ClubList, ClubLobby, CoachCardShop, CreateChar_1, CreateChar_2, CreateChar_Special1, CreateChar_Special2, GameLogic, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, MySpecialTeam, Option, RandomCardShop, Rank, ReplayRoom, Room, Room_AI, SkillShop, SpecialTeamList, TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 7114 | 1BCA | – | – | – | ✓ | Channel, Login |
| 7201 | 1C21 | – | – | – | ✓ | ClubLobby, Lobby, VSLobby, VSLogic |
| 7202 | 1C22 | 1 | 4 | – | – | – |
| 7301 | 1C85 | – | – | – | ✓ | Lobby, Room, TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 7302 | 1C86 | 2 | 4 | – | – | – |
| 7303 | 1C87 | 1 | 4 | – | – | – |
| 7304 | 1C88 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 7415 | 1CF7 | 1 | 4 | – | – | – |
| 7418 | 1CFA | – | – | – | ✓ | Channel |
| 7420 | 1CFC | – | – | – | ✓ | ClubList, ClubLobby, Item, ItemShop, Lobby, MyClub, MyItemShop, MySkillShop, Rank, Room, SkillShop, VSLogic |
| 7422 | 1CFE | – | – | – | ✓ | ClubList, ClubLobby, Item, ItemShop, Lobby, MyClub, MyItemShop, MySkillShop, Rank, Room, SkillShop, VSLogic |
| 7900 | 1EDC | 1 | … | – | – | – |
| 8001 | 1F41 | 2 | … | – | – | – |
| 8002 | 1F42 | – | – | – | ✓ | ClubLobby, Lobby, VSLobby, VSLogic |
| 8003 | 1F43 | 1 | … | – | – | – |
| 8004 | 1F44 | – | – | – | ✓ | Room |
| 8005 | 1F45 | 8 | …,8,12 | – | – | – |
| 8006 | 1F46 | – | – | – | ✓ | ClubLobby, GameLogic, Lobby, VSLobby, VSLogic |
| 8007 | 1F47 | 4 | 4 | 1 | – | – |
| 8008 | 1F48 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 8009 | 1F49 | 1 | 4 | – | – | – |
| 8010 | 1F4A | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 8011 | 1F4B | 3 | 4 | 1 | – | – |
| 8012 | 1F4C | – | – | – | ✓ | Room, VSLobby |
| 8013 | 1F4D | 1 | 4 | – | – | – |
| 8014 | 1F4E | – | – | – | ✓ | GameLogic, Room, VSLobby, VSLogic |
| 8017 | 1F51 | – | – | – | – | GameLogic, Room, VSLobby, VSLogic |
| 8019 | 1F53 | 3 | … | – | – | – |
| 8020 | 1F54 | – | – | – | ✓ | ClubLobby, Lobby, VSLobby, VSLogic |
| 8023 | 1F57 | 2 | 4 | – | – | – |
| 8024 | 1F58 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 8027 | 1F5B | 6 | 4,8,12 | – | – | – |
| 8028 | 1F5C | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 8029 | 1F5D | 2 | 16 | – | – | – |
| 8036 | 1F64 | 5 | 4,20,24,34,73 | – | – | – |
| 8037 | 1F65 | – | – | – | ✓ | CreateChar_2 |
| 8038 | 1F66 | 1 | 15 | – | – | – |
| 8039 | 1F67 | – | – | – | ✓ | Channel |
| 8040 | 1F68 | 1 | 0 | – | – | – |
| 8043 | 1F6B | 7 | 4,35,47,51,82 | – | – | – |
| 8044 | 1F6C | – | – | – | ✓ | CreateChar_Special1, CreateChar_Special2 |
| 8050 | 1F72 | – | – | – | ✓ | Room |
| 8051 | 1F73 | 1 | 4 | – | – | – |
| 8052 | 1F74 | – | – | – | ✓ | CreateChar_Special1 |
| 8053 | 1F75 | 1 | 0 | – | – | – |
| 8054 | 1F76 | – | – | – | ✓ | CreateChar_Special1 |
| 8056 | 1F78 | – | – | – | ✓ | Room |
| 8057 | 1F79 | 2 | 0 | – | – | – |
| 8058 | 1F7A | – | – | – | ✓ | GameLogic |
| 8060 | 1F7C | – | – | – | ✓ | Room |
| 8061 | 1F7D | 1 | 8 | – | – | – |
| 8063 | 1F7F | 2 | 0 | – | – | – |
| 8064 | 1F80 | – | – | – | – | GameLogic |
| 8065 | 1F81 | 4 | 8 | – | – | – |
| 8066 | 1F82 | – | – | – | ✓ | Lobby, Shared, TOTournamentWholeList, Tournament, TournamentMatchList, VSLogic |
| 8070 | 1F86 | – | – | – | ✓ | Lobby, Room, TOTournamentWholeList, TournamentMatchList |
| 8072 | 1F88 | – | – | – | ✓ | Room, VSLogic |
| 8073 | 1F89 | – | – | – | ✓ | Room |
| 8074 | 1F8A | 1 | 0 | – | – | – |
| 8075 | 1F8B | – | – | – | ✓ | Room |
| 8076 | 1F8C | 1 | 4 | – | – | – |
| 8077 | 1F8D | – | – | – | ✓ | Room |
| 8078 | 1F8E | 1 | 101 | – | – | – |
| 8079 | 1F8F | – | – | – | ✓ | Room |
| 8080 | 1F90 | 1 | 4 | – | – | – |
| 8081 | 1F91 | – | – | – | ✓ | Lobby |
| 8082 | 1F92 | 1 | 4 | – | – | – |
| 8083 | 1F93 | – | – | – | ✓ | Lobby |
| 8100 | 1FA4 | 3 | 0 | – | – | – |
| 8101 | 1FA5 | – | – | – | ✓ | IDCheck |
| 8102 | 1FA6 | 1 | 19 | – | – | – |
| 8103 | 1FA7 | – | – | – | ✓ | IDCheck |
| 8104 | 1FA8 | 1 | 19 | – | – | – |
| 8105 | 1FA9 | – | – | – | ✓ | IDCheck |
| 8107 | 1FAB | – | – | – | – | GameLogic |
| 8201 | 2009 | 2 | 2,5 | – | – | – |
| 8202 | 200A | – | – | – | ✓ | GameLogic, Room_AI |
| 8203 | 200B | 1 | 5 | – | – | – |
| 8204 | 200C | – | – | – | ✓ | GameLogic |
| 8206 | 200E | – | – | – | ✓ | GameLogic |
| 8212 | 2014 | – | – | – | ✓ | Lobby |
| 8213 | 2015 | 1 | 0 | – | – | – |
| 8214 | 2016 | – | – | – | ✓ | Shared |
| 8221 | 201D | 1 | 0 | – | – | – |
| 8222 | 201E | – | – | – | ✓ | Room_AI |
| 8251 | 203B | 2 | 0 | – | – | – |
| 8252 | 203C | – | – | – | ✓ | GameLogic, Room_AI |
| 8255 | 203F | 1 | 3 | – | – | – |
| 8261 | 2045 | 1 | 4 | – | – | – |
| 8262 | 2046 | – | – | – | ✓ | Lobby |
| 8263 | 2047 | 1 | 13 | – | – | – |
| 8264 | 2048 | – | – | – | ✓ | GameLogic |
| 8280 | 2058 | – | – | – | – | ClubLobby, Common, GameLogic, Lobby, Room, TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 8281 | 2059 | – | – | – | – | ClubLobby, Lobby, Shared, VSLobby, VSLogic |
| 8302 | 206E | – | – | – | – | Common |
| 8304 | 2070 | – | – | – | ✓ | Common, VSLogic |
| 8305 | 2071 | 1 | 4 | – | – | – |
| 8306 | 2072 | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 8307 | 2073 | 2 | 4 | – | – | – |
| 8308 | 2074 | – | – | – | ✓ | Channel |
| 8309 | 2075 | – | – | – | ✓ | Common, VSLogic |
| 8310 | 2076 | 1 | 0 | – | – | – |
| 8311 | 2077 | – | – | – | ✓ | Channel |
| 8313 | 2079 | – | – | – | ✓ | Common |
| 8314 | 207A | 1 | 4 | – | – | – |
| 8316 | 207C | – | – | – | ✓ | Room |
| 8317 | 207D | 1 | 0 | – | – | – |
| 8318 | 207E | – | – | – | ✓ | Channel |
| 8319 | 207F | 1 | 43 | – | – | – |
| 8322 | 2082 | – | – | – | ✓ | Common |
| 8352 | 20A0 | – | – | – | – | Common |
| 8353 | 20A1 | 1 | 0 | – | – | – |
| 8354 | 20A2 | – | – | – | ✓ | Channel |
| 8360 | 20A8 | 1 | 12 | – | – | – |
| 8361 | 20A9 | 1 | 16 | – | – | – |
| 8362 | 20AA | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8363 | 20AB | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8365 | 20AD | – | – | – | – | Shared, VSLogic |
| 8366 | 20AE | 1 | 8 | – | – | – |
| 8367 | 20AF | – | – | – | ✓ | Shared, Tournament, TournamentAlt, VSLogic |
| 8368 | 20B0 | 1 | 58 | – | – | – |
| 8369 | 20B1 | 1 | 29 | – | – | – |
| 8370 | 20B2 | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8371 | 20B3 | 2 | 0 | – | – | – |
| 8372 | 20B4 | – | – | – | ✓ | Shared, TOTournamentWholeList, Tournament, TournamentAlt, TournamentMatchList, VSLobby, VSLogic |
| 8373 | 20B5 | – | – | – | ✓ | Shared, VSLogic |
| 8374 | 20B6 | 1 | 0 | – | – | – |
| 8375 | 20B7 | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8376 | 20B8 | 1 | 19 | – | – | – |
| 8377 | 20B9 | – | – | – | ✓ | Shared, VSLogic |
| 8378 | 20BA | – | – | – | ✓ | Shared, VSLogic |
| 8379 | 20BB | 1 | 23 | – | – | – |
| 8380 | 20BC | 1 | 0 | – | – | – |
| 8381 | 20BD | – | – | – | ✓ | Shared, VSLogic |
| 8384 | 20C0 | 1 | 4 | – | – | – |
| 8385 | 20C1 | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8386 | 20C2 | 1 | 41 | – | – | – |
| 8387 | 20C3 | – | – | – | ✓ | Shared, VSLogic |
| 8388 | 20C4 | – | – | – | – | Shared, Tournament, TournamentAlt, VSLogic |
| 8389 | 20C5 | 1 | 33 | – | – | – |
| 8390 | 20C6 | – | – | – | ✓ | Shared, Tournament, TournamentAlt, VSLogic |
| 8391 | 20C7 | 1 | 17 | – | – | – |
| 8392 | 20C8 | – | – | – | ✓ | Shared, Tournament, TournamentAlt, VSLogic |
| 8393 | 20C9 | 1 | 0 | – | – | – |
| 8394 | 20CA | – | – | – | ✓ | Shared, Tournament, TournamentAlt, VSLogic |
| 8395 | 20CB | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8396 | 20CC | 1 | 8 | – | – | – |
| 8397 | 20CD | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8398 | 20CE | – | – | – | ✓ | Shared, Tournament, TournamentAlt, VSLogic |
| 8399 | 20CF | – | – | – | ✓ | Shared, Tournament, TournamentAlt, VSLogic |
| 8400 | 20D0 | – | – | – | ✓ | Shared, Tournament, TournamentAlt, VSLogic |
| 8401 | 20D1 | – | – | – | ✓ | Shared, TOTournamentWholeList, Tournament, TournamentAlt, TournamentMatchList, VSLogic |
| 8402 | 20D2 | 1 | 15 | – | – | – |
| 8403 | 20D3 | – | – | – | ✓ | Shared, VSLogic |
| 8404 | 20D4 | – | – | – | ✓ | Shared, TOTournamentWholeList, TournamentMatchList, VSLogic |
| 8405 | 20D5 | – | – | – | – | GameLogic |
| 8406 | 20D6 | 1 | 0 | – | – | – |
| 8407 | 20D7 | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8408 | 20D8 | – | – | – | – | Room |
| 8409 | 20D9 | 1 | 0 | – | – | – |
| 8410 | 20DA | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8411 | 20DB | 1 | 0 | – | – | – |
| 8412 | 20DC | 2 | 0 | – | – | – |
| 8413 | 20DD | – | – | – | ✓ | Shared, VSLogic |
| 8414 | 20DE | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8415 | 20DF | 1 | 0 | – | – | – |
| 8416 | 20E0 | – | – | – | ✓ | Shared, Tournament |
| 8417 | 20E1 | – | – | – | – | Shared, Tournament, VSLogic |
| 8418 | 20E2 | – | – | – | – | Shared, Tournament, VSLogic |
| 8419 | 20E3 | – | – | – | ✓ | Shared, VSLogic |
| 8421 | 20E5 | – | – | – | – | Shared, Tournament, TournamentAlt, VSLogic |
| 8422 | 20E6 | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8423 | 20E7 | 1 | 12 | – | – | – |
| 8424 | 20E8 | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8425 | 20E9 | 1 | 0 | – | – | – |
| 8426 | 20EA | – | – | – | ✓ | Shared, Tournament, VSLogic |
| 8430 | 20EE | – | – | – | ✓ | Shared, VSLogic |
| 8431 | 20EF | – | – | – | – | GameLogic, Shared, VSLogic |
| 8432 | 20F0 | – | – | – | ✓ | GameLogic, Shared, VSLogic |
| 8433 | 20F1 | – | – | – | ✓ | GameLogic |
| 8436 | 20F4 | 1 | 4 | – | – | – |
| 8437 | 20F5 | – | – | – | ✓ | Lobby |
| 8438 | 20F6 | 4 | 27 | – | – | – |
| 8439 | 20F7 | – | – | – | ✓ | Rank |
| 8450 | 2102 | – | – | – | ✓ | GameLogic, Shared, VSLogic |
| 8496 | 2130 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 8497 | 2131 | – | – | – | ✓ | Common |
| 8498 | 2132 | – | – | – | ✓ | Common |
| 8499 | 2133 | 1 | 43 | – | – | – |
| 8500 | 2134 | 1 | 19 | – | ✓ | Common |
| 8501 | 2135 | – | – | – | ✓ | GameLogic |
| 8502 | 2136 | 1 | 0 | – | – | – |
| 8503 | 2137 | – | – | – | ✓ | CreateChar_PCBang |
| 8504 | 2138 | 1 | 0 | – | – | – |
| 8505 | 2139 | – | – | – | ✓ | Channel |
| 8506 | 213A | 1 | 4 | – | – | – |
| 8507 | 213B | – | – | – | ✓ | CreateChar_PCBang |
| 8508 | 213C | 1 | 27 | – | – | – |
| 8509 | 213D | – | – | – | ✓ | CreateChar_PCBang |
| 8551 | 2167 | – | – | – | ✓ | Channel, Common, VSLogic |
| 8600 | 2198 | 2 | 0 | – | – | – |
| 8601 | 2199 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 8602 | 219A | – | – | – | ✓ | TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 8603 | 219B | – | – | – | ✓ | TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 8604 | 219C | – | – | – | ✓ | TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 8605 | 219D | – | – | – | ✓ | TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 8606 | 219E | – | – | – | ✓ | TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 8610 | 21A2 | – | – | – | – | Room, VSLobby, VSLogic |
| 8613 | 21A5 | – | – | – | ✓ | Lobby, TournamentMatchList, VSLobby, VSLogic |
| 8614 | 21A6 | – | – | – | ✓ | TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 8615 | 21A7 | – | – | – | ✓ | TOTournamentWholeList, TournamentMatchList, VSLobby, VSLogic |
| 8616 | 21A8 | 3 | 0 | – | – | – |
| 8617 | 21A9 | 3 | 0 | – | – | – |
| 8618 | 21AA | 1 | 0 | – | – | – |
| 8619 | 21AB | – | – | – | ✓ | Lobby |
| 8700 | 21FC | 2 | 2 | – | – | – |
| 8701 | 21FD | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 8702 | 21FE | 2 | 0 | – | – | – |
| 8703 | 21FF | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 8710 | 2206 | 2 | 1 | – | – | – |
| 8711 | 2207 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 8713 | 2209 | – | – | – | ✓ | Common, VSLogic |
| 8715 | 220B | – | – | – | ✓ | GameLogic |
| 8716 | 220C | 1 | 2 | – | – | – |
| 8717 | 220D | – | – | – | ✓ | CreateChar_Special1 |
| 8719 | 220F | – | – | – | ✓ | Common |
| 8724 | 2214 | 1 | 1 | – | – | – |
| 8725 | 2215 | – | – | – | ✓ | Common, VSLogic |
| 8726 | 2216 | 1 | 1 | – | – | – |
| 8727 | 2217 | – | – | – | ✓ | Common, VSLogic |
| 8740 | 2224 | 1 | 0 | – | – | – |
| 8741 | 2225 | – | – | – | ✓ | Channel |
| 8750 | 222E | 1 | 1 | – | – | – |
| 8751 | 222F | – | – | – | ✓ | Room |
| 8760 | 2238 | – | – | – | ✓ | Shared, VSLogic |
| 8800 | 2260 | 2 | 1 | – | – | – |
| 8801 | 2261 | – | – | – | ✓ | Lobby |
| 8802 | 2262 | 6 | 0 | – | – | – |
| 8803 | 2263 | – | – | – | – | GameLogic, Room_AI |
| 8804 | 2264 | 1 | 8 | – | – | – |
| 8805 | 2265 | – | – | – | ✓ | Common, GameLogic |
| 9100 | 238C | 2 | 0 | – | – | – |
| 9101 | 238D | – | – | – | ✓ | VSLogic |
| 9102 | 238E | 1 | 0 | – | – | – |
| 9110 | 2396 | 1 | 4 | – | – | – |
| 9111 | 2397 | – | – | – | ✓ | VSLogic |
| 9120 | 23A0 | – | – | – | ✓ | VSLogic |
| 9130 | 23AA | 1 | 53 | – | – | – |
| 9132 | 23AC | – | – | – | ✓ | VSLogic |
| 9134 | 23AE | 1 | 4 | – | – | – |
| 9135 | 23AF | – | – | – | ✓ | VSLogic |
| 9136 | 23B0 | – | – | – | ✓ | VSLogic |
| 9140 | 23B4 | 1 | 16 | – | – | – |
| 9141 | 23B5 | – | – | – | ✓ | VSLogic |
| 9142 | 23B6 | – | – | – | ✓ | VSLogic |
| 9143 | 23B7 | – | – | – | ✓ | VSLogic |
| 9146 | 23BA | 1 | 4 | – | – | – |
| 9147 | 23BB | – | – | – | ✓ | VSLogic |
| 9156 | 23C4 | 1 | … | – | – | – |
| 9157 | 23C5 | – | – | – | ✓ | VSLogic |
| 9158 | 23C6 | – | – | – | ✓ | GameLogic, VSLogic |
| 9160 | 23C8 | 1 | 4 | – | – | – |
| 9161 | 23C9 | – | – | – | ✓ | VSLogic |
| 9170 | 23D2 | 1 | 0 | – | – | – |
| 9171 | 23D3 | – | – | – | ✓ | VSLogic |
| 9176 | 23D8 | 1 | 0 | – | – | – |
| 9177 | 23D9 | – | – | – | ✓ | VSLogic |
| 9180 | 23DC | 1 | 0 | – | – | – |
| 9181 | 23DD | – | – | – | ✓ | Channel, Shared, VSLogic |
| 9184 | 23E0 | 1 | 8 | – | – | – |
| 9185 | 23E1 | – | – | – | ✓ | Channel, Shared, VSLogic |
| 9190 | 23E6 | 1 | 4 | – | – | – |
| 9191 | 23E7 | – | – | – | – | VSLogic |
| 9194 | 23EA | 1 | 4 | – | – | – |
| 9195 | 23EB | – | – | – | ✓ | VSLobby, VSLogic |
| 9198 | 23EE | 1 | 4 | – | – | – |
| 9199 | 23EF | – | – | – | ✓ | VSLobby, VSLogic |
| 9200 | 23F0 | 1 | 0 | – | – | – |
| 9201 | 23F1 | – | – | – | – | VSLobby, VSLogic |
| 9210 | 23FA | 1 | 0 | – | – | – |
| 9211 | 23FB | – | – | – | ✓ | VSLobby, VSLogic |
| 9220 | 2404 | 1 | 16 | – | – | – |
| 9226 | 240A | 1 | 0 | – | – | – |
| 9230 | 240E | – | – | – | ✓ | VSLogic |
| 9232 | 2410 | 3 | 0 | – | – | – |
| 9233 | 2411 | – | – | – | ✓ | VSLogic |
| 9234 | 2412 | 1 | 4 | – | – | – |
| 9235 | 2413 | – | – | – | ✓ | VSLogic |
| 9236 | 2414 | 1 | 0 | – | – | – |
| 9237 | 2415 | – | – | – | ✓ | VSLogic |
| 9238 | 2416 | 1 | 0 | – | – | – |
| 9239 | 2417 | – | – | – | ✓ | VSLogic |
| 9240 | 2418 | – | – | – | ✓ | VSLogic |
| 9242 | 241A | – | – | – | ✓ | VSLogic |
| 9250 | 2422 | – | – | – | ✓ | VSLogic |
| 9254 | 2426 | – | – | – | ✓ | VSLogic |
| 9256 | 2428 | – | – | – | – | VSLogic |
| 9257 | 2429 | 1 | 0 | – | – | – |
| 9259 | 242B | – | – | – | ✓ | VSLogic |
| 9261 | 242D | – | – | – | ✓ | VSLogic |
| 9263 | 242F | – | – | – | ✓ | VSLogic |
| 9265 | 2431 | – | – | – | ✓ | VSLogic |
| 9267 | 2433 | – | – | – | ✓ | VSLogic |
| 9269 | 2435 | – | – | – | ✓ | VSLogic |
| 9270 | 2436 | 1 | 4 | – | – | – |
| 9271 | 2437 | – | – | – | ✓ | VSLogic |
| 9273 | 2439 | – | – | – | ✓ | VSLogic |
| 9300 | 2454 | 1 | 15 | – | – | – |
| 9301 | 2455 | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, Rank, Room, SkillShop, VSLobby, VSLogic |
| 9302 | 2456 | 1 | … | – | – | – |
| 9303 | 2457 | – | – | – | ✓ | ClubList, ClubLobby, CoachCardShop, CreateChar_1, CreateChar_2, CreateChar_Special1, CreateChar_Special2, GameLogic, ItemShop, Lobby, MyClub, MyCoachCard, MyItemShop, MySkillShop, Rank, Room, Room_AI, SkillShop, VSLobby, VSLogic |
| 9310 | 245E | – | – | – | ✓ | VSLogic |
| 9311 | 245F | – | – | – | ✓ | VSLogic |
| 9312 | 2460 | – | – | – | ✓ | VSLogic |
| 9313 | 2461 | – | – | – | ✓ | VSLogic |
| 9314 | 2462 | – | – | – | ✓ | VSLogic |
| 9315 | 2463 | 1 | 0 | – | – | – |
| 9316 | 2464 | – | – | – | ✓ | VSLogic |
| 9317 | 2465 | – | – | – | ✓ | VSLogic |
| 9318 | 2466 | – | – | – | ✓ | VSLogic |
| 9319 | 2467 | 1 | 8 | – | – | – |
| 9320 | 2468 | 1 | 0 | – | – | – |
| 9322 | 246A | – | – | – | – | VSLogic |
| 9323 | 246B | 1 | 0 | – | – | – |
| 9326 | 246E | – | – | – | ✓ | VSLogic |
| 9327 | 246F | – | – | – | ✓ | VSLogic |
| 9330 | 2472 | – | – | – | ✓ | VSLogic |
| 9332 | 2474 | – | – | – | ✓ | VSLogic |
| 9334 | 2476 | – | – | – | ✓ | VSLogic |
| 9338 | 247A | – | – | – | ✓ | VSLogic |
| 9340 | 247C | 1 | 8 | – | – | – |
| 9346 | 2482 | – | – | – | ✓ | VSLogic |
| 9348 | 2484 | – | – | – | ✓ | VSLogic |
| 9350 | 2486 | – | – | – | ✓ | VSLogic |
| 9351 | 2487 | – | – | – | ✓ | VSLogic |
| 9352 | 2488 | – | – | – | ✓ | VSLogic |
| 9362 | 2492 | 1 | 0 | – | – | – |
| 9363 | 2493 | – | – | – | ✓ | VSLobby, VSLogic |
| 9365 | 2495 | – | – | – | ✓ | VSLobby, VSLogic |
| 9366 | 2496 | – | – | – | ✓ | Common, VSLogic |
| 9444 | 24E4 | 4 | 0,4 | – | – | – |
| 9445 | 24E5 | – | – | – | ✓ | Common, VSLogic |
| 9450 | 24EA | – | – | – | – | Common, GameLogic, VSLogic |
| 9500 | 251C | – | – | – | ✓ | GameLogic |
| 9502 | 251E | – | – | – | ✓ | GameLogic |
| 10010 | 271A | 2 | 0,17 | – | – | – |
| 10011 | 271B | – | – | – | ✓ | IDCheck |
| 10012 | 271C | 1 | 17 | – | – | – |
| 10013 | 271D | – | – | – | ✓ | IDCheck |
| 10014 | 271E | 1 | 17 | – | – | – |
| 10015 | 271F | – | – | – | ✓ | IDCheck |
| 10021 | 2725 | 1 | … | – | – | – |
| 10022 | 2726 | – | – | – | ✓ | ClubLobby, GameLogic, Lobby, MyClub, Room, Shared, TOTournamentWholeList, Tournament, TournamentMatchList, VSLobby, VSLogic |
| 10023 | 2727 | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 10024 | 2728 | – | – | – | ✓ | Common |
| 12001 | 2EE1 | 2 | 4 | – | – | – |
| 12002 | 2EE2 | – | – | – | – | VSLobby, VSLogic |
| 15001 | 3A99 | 1 | 197 | – | – | – |
| 15003 | 3A9B | 5 | 4 | – | – | – |
| 15004 | 3A9C | 1 | 0 | – | – | – |
| 15005 | 3A9D | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 15006 | 3A9E | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 15007 | 3A9F | 1 | 10 | – | – | – |
| 15008 | 3AA0 | – | – | – | ✓ | VSLogic |
| 15009 | 3AA1 | 1 | 6 | – | – | – |
| 15010 | 3AA2 | – | – | – | ✓ | Common, GameLogic, VSLogic |
| 15011 | 3AA3 | 1 | 10 | – | – | – |
| 15012 | 3AA4 | – | – | – | ✓ | VSLogic |
| 15013 | 3AA5 | 1 | 4 | – | – | – |
| 15014 | 3AA6 | – | – | – | ✓ | VSLogic |
| 15015 | 3AA7 | 2 | 4 | – | – | – |
| 15016 | 3AA8 | – | – | – | ✓ | VSLogic |
| 15017 | 3AA9 | 1 | 6 | – | – | – |
| 15018 | 3AAA | 1 | 10 | – | – | – |
| 15019 | 3AAB | 1 | 2 | – | – | – |
| 15020 | 3AAC | 1 | 10 | – | – | – |
| 15021 | 3AAD | – | – | – | ✓ | VSLogic |
| 15301 | 3BC5 | 1 | 0 | – | – | – |
| 15401 | 3C29 | 1 | 41 | – | – | – |
| 15402 | 3C2A | – | – | – | ✓ | Channel, VSLogic |
| 20000 | 4E20 | 1 | 0 | – | – | 心跳特例 |
| 20001 | 4E21 | – | – | – | – | Login |
| 20002 | 4E22 | 1 | 2049 | – | – | – |
| 32100 | 7D64 | – | – | – | ✓ | GameLogic, Lobby, Room, VSLobby, VSLogic |
| 32101 | 7D65 | 4 | 12 | – | – | – |
| 32102 | 7D66 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 32103 | 7D67 | 3 | 5,53 | – | – | – |
| 32106 | 7D6A | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 32107 | 7D6B | 3 | …,4 | – | – | – |
| 32108 | 7D6C | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 32109 | 7D6D | 3 | …,4 | – | – | – |
| 32110 | 7D6E | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 32112 | 7D70 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 32113 | 7D71 | 3 | 10 | – | – | – |
| 32114 | 7D72 | – | – | – | ✓ | Room, VSLobby, VSLogic |
| 32115 | 7D73 | 3 | 8 | – | – | – |
| 32117 | 7D75 | 1 | 12 | – | – | – |
| 40000 | 9C40 | – | – | – | ✓ | Lobby |
| 40001 | 9C41 | 11 | 12 | – | – | – |
| 40002 | 9C42 | 2 | 15 | – | – | – |
| 40003 | 9C43 | – | – | – | ✓ | Shared |

## 無可辨識複製的接收 ID（42 個）

1302、1503、3018、3052、3514、6055、6060、6076、6086、6171、6360、6386、6453、6877、7013、7071、7095、7101、8017、8064、8107、8280、8281、8302、8352、8365、8388、8405、8408、8417、8418、8421、8431、8610、8803、9191、9201、9256、9322、9450、12002、20001。

此處只表示所有入列 scope 都沒命中該規則。包含通知、間接轉交、以指標本身作條件等，**不能**一律推為空 body。見[逐 ID 及堆疊槽交叉核對](receive-gaps.md)。
