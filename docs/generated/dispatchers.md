# 收包分派器、工廠與虛表

[主線收包](primary-receive.md) · [演算法與範圍](../tcp.md)

共 40 個靜態入口，80 個間接跳表點。C 欄只數 case、a2 == / != 的大於 500 字面值。
動作 ID 為 PE 推得抵達呼叫的 selector，不是對 C case 的加總。孔洞是 C 字面值未對到動作的差；可另有重定基準後的 ID。
Shared 欄只檢查該 C 函式字面呼叫（不把宣告算呼叫）。

| scope | 入口 | 跳表 | C 字面 | 孔洞 | 動作 ID | Shared |
| --- | --- | --- | --- | --- | --- | --- |
| Common | 5ECE70 L339143 | 3 | 61 | 0 | 64 |  |
| Shared | 5EB290 L338294 | 2 | 69 | 0 | 69 |  |
| TournamentAlt | 8A9360 L645745 | 1 | 11 | 0 | 11 |  |
| GameLogic | A28430 L825937 | 4 | 23 | 0 | 86 |  |
| VSLogic | A60CD0 L850039 | 13 | 214 | 0 | 255 |  |
| Channel | 617160 L359239 | 2 | 41 | 0 | 41 |  |
| ClubList | 635580 L373081 | 2 | 35 | 0 | 35 | ✓ |
| ClubLobby | 642EC0 L378974 | 3 | 58 | 0 | 58 | ✓ |
| ClubManage | 65AD90 L389410 | 1 | 92 | 83 | 9 | ✓ |
| CoachCardShop | 8D82B0 L668358 | 2 | 26 | 0 | 26 | ✓ |
| CreateChar_1 | 65FDC0 L391806 | 0 | 2 | 0 | 2 |  |
| CreateChar_2 | 662810 L392715 | 0 | 5 | 0 | 5 |  |
| CreateChar_PCBang | 8984B0 L638033 | 0 | 3 | 0 | 3 |  |
| CreateChar_Special1 | 668C50 L395153 | 0 | 6 | 0 | 6 |  |
| CreateChar_Special2 | 671E00 L399222 | 0 | 4 | 0 | 4 |  |
| IDCheck | 6AD9F0 L424707 | 0 | 12 | 0 | 12 |  |
| Item | AF4640 L920776 | 1 | 19 | 0 | 19 |  |
| ItemShop | 6CD310 L437427 | 3 | 40 | 0 | 40 | ✓ |
| Lobby | 6F4690 L454249 | 4 | 96 | 0 | 96 | ✓ |
| Login | 72AE20 L478341 | 0 | 7 | 0 | 7 |  |
| Mission | ADC410 L909860 | 0 | 0 | 0 | 0 | ✓ |
| MyClub | 72F360 L480361 | 2 | 40 | 0 | 40 | ✓ |
| MyCoachCard | 8E8590 L675140 | 2 | 33 | 0 | 33 | ✓ |
| MyItemShop | 740BF0 L487807 | 3 | 47 | 0 | 47 | ✓ |
| MySkillShop | 75C0F0 L500040 | 3 | 39 | 0 | 39 | ✓ |
| MySpecialTeam | 771450 L509117 | 2 | 286 | 260 | 26 | ✓ |
| Option | 778150 L512377 | 0 | 1 | 0 | 1 |  |
| PopupInviteTournament | 89EA60 L640803 | 0 | 3 | 0 | 3 |  |
| RandomCardShop | 452800 L142607 | 1 | 25 | 0 | 25 | ✓ |
| Rank | 7D2BF0 L550468 | 2 | 29 | 0 | 29 | ✓ |
| ReplayRoom | 7EC0B0 L562683 | 0 | 1 | 0 | 1 | ✓ |
| Room | 80D250 L576308 | 8 | 107 | 0 | 107 | ✓ |
| Room_AI | 951980 L725727 | 0 | 6 | 0 | 6 | ✓ |
| SkillShop | 856660 L608444 | 3 | 38 | 0 | 38 | ✓ |
| SpecialClothesShop | 462070 L149629 | 2 | 21 | 0 | 21 | ✓ |
| SpecialTeamList | 867CB0 L615969 | 1 | 174 | 153 | 21 | ✓ |
| TOTournamentWholeList | 8C8540 L660269 | 1 | 25 | 0 | 25 | ✓ |
| Tournament | 8A9510 L645791 | 1 | 30 | 0 | 30 |  |
| TournamentMatchList | 8B7850 L652309 | 1 | 26 | 0 | 26 | ✓ |
| VSLobby | A879E0 L868886 | 7 | 88 | 0 | 88 | ✓ |

## 工廠 case → UI 類別 → 虛函式

CGameFactoryImp::59B7B0 L295775–296646；工廠值不是封包 ID。+160（v40）常見本地命令，+172（v43）常見 TCP 分派。
「索引」只指納入 v43 路由跨查；短函式、非 UI 簽名或未出現在工廠中，都不應推定為有效網路處理器。

| 工廠 | 類別 | vtable | +160 | +172 | 索引 |
| --- | --- | --- | --- | --- | --- |
| 0 | Login | 10949EC | 72C7C0 | 72AE20 | ✓ |
| 1 | Channel | 1089BC4 | 618C30 | 617160 | ✓ |
| 2 | Lobby | 1093684 | 6F1310 | 6F4690 | ✓ |
| 3 | Room | 109F1CC | 82DBC0 | 80D250 | ✓ |
| 4 | Loading | 1093074 | 6EB7A0 | 6E75D0 |  |
| 5 | Game | 108EEFC | 685F30 | 685DD0 |  |
| 6 | Notice | 1096B14 | 7746F0 | 7746E0 |  |
| 7 | Rank | 109CDDC | 7D21A0 | 7D2BF0 | ✓ |
| 8 | CreateChar_1 | 108C864 | 65F7C0 | 65FDC0 | ✓ |
| 9 | CreateChar_2 | 108CA8C | 6615D0 | 662810 | ✓ |
| 10 | CreateChar_Special1 | 108D464 | 668510 | 668C50 | ✓ |
| 11 | CreateChar_Special2 | 108DF24 | 671420 | 671E00 | ✓ |
| 12 | CreateChar_PCBang | 10A42F4 | 897FC0 | 8984B0 | ✓ |
| 13 | Result | 109E324 | 7FE1C0 | 7F1AB0 |  |
| 14 | BackGround | 10899EC | 611FB0 | 611A20 |  |
| 15 | ItemShop | 109257C | 6C9C10 | 6CD310 | ✓ |
| 16 | MyItemShop | 109542C | 73F650 | 740BF0 | ✓ |
| 17 | ItemPopup | 1091DD4 | 6B52A0 | 6B4F30 |  |
| 18 | RoomJoin | 10A1144 | 84B4F0 | 845700 |  |
| 19 | Popup | 109812C | 782BA0 | 782570 |  |
| 20 | SkillShop | 10A19AC | 855760 | 856660 | ✓ |
| 21 | Option | 1096E54 | 777CD0 | 778150 | ✓ |
| 22 | UserMenu | 10A3604 | 88F250 | 88F1F0 |  |
| 23 | Invite | 1091B0C | 6B2EE0 | 6B1A90 |  |
| 24 | PopupInviteTournament | 10A4AD4 | 89EE40 | 89EA60 | ✓ |
| 25 | Position | 109CC24 | 7D09B0 | 7D0240 |  |
| 26 | PopCmpt | 1097EEC | 781590 | 781450 |  |
| 27 | MySkillShop | 1095D54 | 75A4C0 | 75C0F0 | ✓ |
| 28 | UserList | 10A3444 | 8886F0 | 887ED0 |  |
| 29 | CInterfacePopupSelect | 10A398C | – | – | 非 Layer_ |
| 30 | PopupCreate | 10995E4 | 79BCA0 | 7953E0 |  |
| 31 | PopupSpecialAvatarSupply | 109C874 | 7CD6C0 | 7953E0 |  |
| 32 | UserInfo | 10A230C | 86B790 | 86B410 |  |
| 33 | PopupFriend | 109A6CC | 7A0220 | 7A01C0 |  |
| 34 | PopupPaper | 109B79C | 7B68A0 | 7B6840 |  |
| 35 | PopupPresent | 109B984 | 7B7BE0 | 7B7B30 |  |
| 36 | PopupMailBox | 109AF34 | 7AB0D0 | 7AB010 |  |
| 37 | PopupCash | 1098A3C | 78DE40 | 78DD70 |  |
| 38 | PopupAnim | 10A4064 | 896DC0 | 897090 |  |
| 39 | PopupMyMacro | 109B34C | 7B47F0 | 7B3D90 |  |
| 40 | PopupRename | 109C054 | 7C2830 | 7C33D0 |  |
| 41 | PopupRenameConfirm | 109C2FC | 7C4500 | 7C4D80 |  |
| 42 | IDCheck | 1091724 | 6AD7E0 | 6AD9F0 | ✓ |
| 43 | ClubList | 108B02C | 634CD0 | 635580 | ✓ |
| 44 | MyClub | 1094FC4 | 7387B0 | 72F360 | ✓ |
| 45 | PopupClub | 1098C2C | 790710 | 790700 |  |
| 46 | PopupPromotion | 109BC6C | 7BF8D0 | 7BF470 |  |
| 47 | ClubManage | 108C564 | 65DF40 | 65AD90 | ✓ |
| 48 | ViolationTime | 10A37A4 | 890280 | 890220 |  |
| 49 | SkillPopup | 10A179C | 84D4D0 | 84D260 |  |
| 50 | Dropdown | 108E15C | 67B7C0 | 678670 |  |
| 51 | ChannelList | 108ACB4 | 631050 | 630F80 |  |
| 52 | GamePractice | 10AAFAC | 937D00 | 685DD0 |  |
| 53 | Room_AI | 10AC48C | 950BA0 | 951980 | ✓ |
| 54 | PopupAISelect | 10AC164 | 94ED00 | 782570 |  |
| 55 | ResultPractice | 10AC2BC | 950710 | 7F1AB0 |  |
| 56 | Episode | 10AA3EC | 92B030 | 92AFD0 |  |
| 57 | ClubLobby | 108B924 | 644C40 | 642EC0 | ✓ |
| 58 | UserListClub | 108911C | 607560 | 607150 |  |
| 59 | MatchRecord | 1088EBC | 605D90 | 605AF0 |  |
| 60 | GamePlayGround | 10AA964 | 933F60 | 685DD0 |  |
| 61 | PopAbility | 1097C14 | 7801B0 | 780150 |  |
| 62 | VSLobby | 10B2524 | A91D30 | A879E0 | ✓ |
| 63 | VisualLobbyList | 10B234C | A7B530 | A7B460 |  |
| 64 | VSLobbyFriendList | 10B40EC | AB61C0 | AB6160 |  |
| 65 | VSLobbyMiniGame | 10B569C | AE4ED0 | AE0D30 |  |
| 66 | Mission | 10B4ECC | AD9760 | ADC410 | ✓ |
| 67 | PopupPresentIDCheck | 109BB0C | 7BEB20 | 7BEAC0 |  |
| 68 | PopupItemBag | 109A87C | 7A1CA0 | 7A1070 |  |
| 69 | PopupItemSetup | 109AA94 | 7A97B0 | 7A89D0 |  |
| 70 | PopupSkillBag | 109C4C4 | 7C6400 | 7C4E60 |  |
| 71 | PopupClubJoinManage | 1098FBC | 792F30 | 792760 |  |
| 72 | PopupRelax | 109BDDC | 7C1170 | 7BF9B0 |  |
| 73 | SpecialTeamList | 10A1F94 | 866FF0 | 867CB0 | ✓ |
| 74 | MySpecialTeam | 109652C | 7728C0 | 771450 | ✓ |
| 75 | PopupSpecialTeam | 109C9F4 | 7CEFF0 | 7CED10 |  |
| 76 | Tournament | 10A52CC | 8A4E30 | 8A9510 | ✓ |
| 77 | TournamentMatchList | 10A67E4 | 8B66C0 | 8B7850 | ✓ |
| 78 | TOTournamentWholeList | 10A6EEC | 8C7800 | 8C8540 | ✓ |
| 79 | PopupLevelup | 109ACDC | 7AA5E0 | 7AA510 |  |
| 80 | ReplayRoom | 109DBB4 | 7EBEE0 | 7EC0B0 | ✓ |
| 81 | ChannelEntrance | 108AB3C | 630C70 | 630ED0 |  |
| 82 | PopupNoticeMaxLevel | 109B574 | 7B4A80 | 7B5A70 |  |
| 83 | AllUserPaper | 1089824 | 6119C0 | 6119D0 |  |
| 84 | PopupJoinTournament | 10A4C1C | 8A0B50 | 8A1000 |  |
| 85 | PopupCreateTournament | 10A4714 | 89D280 | 89D0A0 |  |
| 86 | PopupQuickJoinTournament | 10A4F5C | 8A2670 | 8A2640 |  |
| 87 | PopupWaitingQuickJoinTournament | 10A5124 | 8A2E40 | 8A2CE0 |  |
| 88 | RandomCardShop | 107ABE4 | 451760 | 452800 | ✓ |
| 89 | PopupRandomCard | 107A96C | 44F5C0 | 44EE10 |  |
| 90 | SpecialClothesShop | 107BD54 | 460E00 | 462070 | ✓ |
| 91 | SpecialShopPopup | 107CC3C | 46E300 | 46E2A0 |  |
| 92 | CoachCardShop | 10A761C | 8D7260 | 8D82B0 | ✓ |
| 93 | MyCoachCard | 10A79A4 | 8E4810 | 8E8590 | ✓ |
| 94 | PopupCoachCardBag | 10A7C44 | 8F1BA0 | 8F1610 |  |
| 95 | CoachCardPopup | 10A73A4 | 8D3EA0 | 8D3D90 |  |
| 96 | PopupCompensation | 109925C | 7939A0 | 7936D0 |  |
| 97 | GroupBattle | 10A7F94 | 8F7770 | 8F7640 |  |
| 98 | PopupGroupBattleBuff | 10A492C | 89DF80 | 89E090 |  |
| 99 | PopupGroupbattleInfo | 10A88EC | 901F10 | 901D90 |  |
| 100 | GroupBattleList | 10A8744 | 8FD2C0 | 8FCCC0 |  |
| 101 | PopupBuyMultiStatItem | 10B699C | AFDFC0 | AFDF60 |  |
| 102 | PopupPresentMultiStatItem | 10B6C5C | B045B0 | B04550 |  |
| 103 | SwearChatban | 107CF5C | 4710F0 | 470D90 |  |
| 104 | Swearuser | 107D17C | 474320 | 474180 |  |
| 105 | GroupBattleResult | 107A0FC | 4492D0 | 449210 |  |
| 106 | PopupFrameCheck | 1079EEC | 448240 | 448D70 |  |
| 107 | PopupKurupon | 107A524 | 44B780 | 44B720 |  |
| – | Ad | 108A934 | 629560 | 6298D0 |  |
| – | Ad_Sub | 108A92C | 6282E0 | 6296D0 |  |
| – | Info | 109189C | 6B0930 | 6AFF50 |  |
| – | Item | 10B66A4 | AF2370 | AF4640 | ✓ |
| – | PopupTreasureBox | 10A3EDC | 896630 | 896CF0 |  |
| – | Popup_Form | 10A41AC | 8971D0 | 897100 |  |
