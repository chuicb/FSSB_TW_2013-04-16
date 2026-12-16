# 用戶端 ID、文字與資源對照

[方法](../assets.md) · [引用問題](references.md)

## 文字表

非空 CRLF 記錄數含第一列；欄數分布去掉第一列，保留尾端空欄。僅作離線稽核：客戶端也會把單獨的 CR 或 LF 當成分隔。

| 包/檔 | 解碼選擇 | 記錄數 | 欄數=筆數 | 第一列非空欄 |
| --- | --- | --- | --- | --- |
| curse/curse.txt | cp949 | 661 | 2=660 | 非標準表 |
| curse/macrochat.txt | cp950 | 6 | 1=5 | 非標準表 |
| episode/episode_char.txt | cp950 | 63 | 2=62 | CharID / CharName |
| episode/episode_text.txt | cp950 | 1873 | 5=1,872 | Code / MaxPage / TextureNo / Align / Text |
| episode/sp_char.txt | cp950 | 27 | 16=26 | CharID / CharName / TEXT1 / TEXT2 / ResourceID / Weight / HomeTeamRoomAnim / AwayTeamRoomAnim / OpeningAwayAnim1 / OpeningAwayAnim2 / OpeningAwayAnim3 / EndingWinAnim / EndingWinRotate / EndingLoseAnim / EndingLoseRotate / CeremonyAnim |
| episode/sp_char_kara.txt | cp950 | 6 | 16=5 | CharID / CharName / TEXT1 / TEXT2 / ResourceID / Weight / HomeTeamRoomAnim / AwayTeamRoomAnim / OpeningAwayAnim1 / OpeningAwayAnim2 / OpeningAwayAnim3 / EndingWinAnim / EndingWinRotate / EndingLoseAnim / EndingLoseRotate / CeremonyAnim |
| episode/sp_char_wonder.txt | cp950 | 6 | 16=5 | CharID / CharName / TEXT1 / TEXT2 / ResourceID / Weight / HomeTeamRoomAnim / AwayTeamRoomAnim / OpeningAwayAnim1 / OpeningAwayAnim2 / OpeningAwayAnim3 / EndingWinAnim / EndingWinRotate / EndingLoseAnim / EndingLoseRotate / CeremonyAnim |
| item_text/itemshop.txt | cp950 | 6415 | 4=6,414 | ItemCode / PakNum / ItemName / Comment |
| macroanim/animname.txt | ASCII | 76 | 1=75 | 非標準表 |
| map_text/stage.txt | cp950 | 21 | 3=20 | StageIndex / StagePakNum / StageName |
| mission/quest_targetmode.txt | cp950 | 9 | 3=8 | QTargetMode / Text |
| mission/quest_targettype.txt | cp950 | 81 | 4=80 | QTargetType / datatype / Text |
| mission/quest_title.txt | cp950 | 95 | 3=94 | QKey / Text |
| specialcharacter_info/special_text.txt | cp950 | 52 | 4=51 | CharID / CharName / TEXT1 / TEXT2 |
| stage45/stage_exp_pos.txt | ASCII | 23 | 1=22 | 非標準表 |
| stage45/stage_exp_pos_.txt | ASCII | 18 | 1=17 | 非標準表 |
| stage49/ppl_exportposition.txt | ASCII | 29 | 3=27、1=1 | 非標準表 |
| stage56/stage56.txt | ASCII | 18 | 3=16、1=1 | 非標準表 |
| text_data/achievereward.txt | cp950 | 19 | 2=18 | AchievementRewardNo / RewardName |
| text_data/actionslot.txt | cp950 | 88 | 3=87 | Code / Name / Description |
| text_data/coachcardshop.txt | cp950 | 91 | 4=90 | CardCode / CardName / Category / Description |
| text_data/managername.txt | cp932 | 2 | 2=1 | ID / Name |
| text_data/managerscript.txt | cp932 | 200 | 6=199 | ActionCode / Page / PageTotal / Title / Short / Content |
| text_data/npchelp.txt | cp950 | 231 | 10=230 | CodeName / CodeText |
| text_data/skillshop.txt | cp950 | 142 | 5=141 | SkillNo / Kind / Name / Comment / Description |
| text_data/text.txt | cp950 | 4101 | 2=4,099、3=1 | CodeName / CodeText |
| text_data/trainingshop.txt | cp950 | 97 | 3=96 | TrainingNo / Name / Comment |

### 兩種斷行法有差異的表

前欄同上，後欄以 CR 或 LF 任一 byte 為界、保留純空白列但略過零長片段。兩者皆含第一列。
itemshop 在兩種斷行下可辨為數字的 ItemCode、PakNum 序列相同；此檢查不保證文字或其他表相同。

| 表 | CRLF 非空白列 | 分隔 byte 非零長列 | 有單獨換行的 CRLF 列 |
| --- | --- | --- | --- |
| actionslot.txt | 88 | 89 | – |
| curse.txt | 661 | 664 | – |
| episode_text.txt | 1873 | 1877 | – |
| itemshop.txt | 6415 | 6417 | 2908, 2911, 4305, 5680 |
| managerscript.txt | 200 | 201 | 198 |
| npchelp.txt | 231 | 242 | 172 |
| quest_targetmode.txt | 9 | 80 | – |
| quest_targettype.txt | 81 | 88 | – |
| quest_title.txt | 95 | 96 | – |

### 文字與物品重鍵、空包號

列從 1 起算（含首列，略過全空白）；保留歧義，不用後一列覆蓋前一列。

| 表 | 鍵 | 列 | 觀察 |
| --- | --- | --- | --- |
| text.txt | T_INFO_DATA_029 | 271 | 3 欄 |
| text.txt | T_EVENT_TYPE_UNION_02 | 1303,1364 | 重鍵 |
| itemshop.txt | 2117511 | 5245 | 空 PakNum |
| itemshop.txt | 2100003 | 5956 | 空 PakNum |
| itemshop.txt | 2100103 | 5957 | 空 PakNum |
| itemshop.txt | 52110681 | 6073 | 空 PakNum |
| itemshop.txt | 2115051 | 3240,3259 | PakNum 72,73 |

## 物品對照分冊

每列一個十進位 ID。聯集為 ItemShop 第一欄、item 系列 `i數字.bml` 及 icon 系列 `u數字.png`；非數字命名、`c*`、`d*` 和 XML 備份不強行併入。

- 聯集 11,160。查表途徑與結果（兩組各自合計等於聯集）：✓✓=9,218、原碼=6,413、尾1=4,715、––=1,647、–✓=133、✓–=123、預設=32、異異=20、異–=9、??=4、△△=3、異✓=2、–異=1。
- 原表 ItemName 去頭尾空白後有 4,330 列非空、3,356 種字串，162 種不只一列。包含原表佔位字串，不能用名稱當主鍵。
- 同一 ID 出現在多包：BML 100、PNG 118。
- item 系列有效 XML 9,675：channel 4=1,835、1=1,656、8=1,097、16=1,000、12=701、512=564、1024=432、0=313、28=294、64=173、2=172、8192=147、29=109、2048=102、256=101、5=83、1052=76、13=66、3613=61、4096=54、16384=51、32768=41、1053=40、513=40、65536=35、1565=32、3612=23、3100=20、1036=19、131072=17、2076=17、541=17、65544=15、1740=14、1025=13、1160=12、3072=11、3073=11、540=11、1164=9、2056=9、2077=9、524=9、24=8、3101=8、4124=8、517=8、580=8、1028=7、525=7、65548=7、6144=6、128=5、136=5、1548=5、1549=5、3741=5、3077=4、3597=4、68=4、1037=3、1244=3、140=3、1537=3、2060=3、2589=3、49152=3、516=3、8704=3、16412=2、2049=2、2064=2、2560=2、268=2、76=2、15=1、1564=1、16396=1、1692=1、20480=1、3084=1、31=1、32=1、32781=1、32796=1、32797=1、3584=1、3585=1、36892=1、4095=1、4125=1、49156=1、5149=1、6172=1、8204=1、98845=1；character type 4=7,483、5=7,355、2=7,086、1=7,012、3=6,971；object type normal=38,475、uskin=14,076、lskin=7,911、fskin=1,368。

- [100000–2115461（2,500 筆）](items-1.md)
- [2115462–2314183（2,500 筆）](items-2.md)
- [2314191–2710433（2,500 筆）](items-3.md)
- [2710441–50510012（2,500 筆）](items-4.md)
- [50510013–52110771（1,160 筆）](items-5.md)

## StageIndex → StagePakNum

索引不是包號；NSF 是該包全部候選，含編輯備份，不等於一律載入。

| 索引 | 名稱 | 包 | NSF | OCC |
| --- | --- | --- | --- | --- |
| 1 | 高架道路球場 | stage01 | stage.nsf, stage01-.nsf | 2 |
| 2 | 大操場 | stage53 | \xbb\xe7\xba\xbb - stage02-.nsf, st02_rim.nsf, stage.nsf, stage02--.nsf | 3 |
| 3 | 工業區球場 | stage03 | stage.nsf, stage03-.nsf | 2 |
| 4 | 鐵路 | stage04 | stage.nsf | 2 |
| 5 | 黃金海岸球場 | stage54 | stage.nsf | 1 |
| 6 | 游泳池 | stage06 | stage.nsf | 1 |
| 7 | 灰色地帶 | stage10 | stage.nsf, stage_10-.nsf | 2 |
| 8 | 長城腳下 | stage21 | stage.nsf | 1 |
| 9 | 台北夜場 | stage52 | stage.nsf | 1 |
| 10 | 凱達格蘭大道 | stage15 | stage.nsf | 1 |
| 11 | 漁人碼頭 | stage12 | stage.nsf | 1 |
| 12 | 行天宮 | stage13 | stage.nsf | 1 |
| 13 | 維多利亞港 | stage14 | stage.nsf | 1 |
| 14 | 台北夜間球場 | stage49 | stage.nsf | 1 |
| 15 | 橫濱球場 | stage07 | stage.nsf | 1 |
| 16 | 南大門球場 | stage44 | stage.nsf | 1 |
| 17 | 美國街頭球場 | stage51 | stage.nsf | 1 |
| 18 | 皇家花園球場 | stage45 | stage.nsf | 1 |
| 19 | 夜間大操場 | stage56 | stage.nsf | 1 |
| 20 | Showtime Live Hall | stage57 | \xb9\xe8\xc0\xd6\xbe\xee.nsf, stage.nsf, stage_noflash.nsf | 3 |

## 特殊角色

只做字面關聯。比對角色 key 與 special_text.CharID，動作名以 ASCII 小寫對所有 SAP 的第一個 clip name65 欄，不判斷實際選包與角色可用性。

角色字串 104、選項 104、動作 2,207。只在選項或動作出現的 Face：[]。

| FaceID | CharacterName | 文字鍵 | 選項列 | 動作列 | 不同 Type | 動作名命中次 |
| --- | --- | --- | --- | --- | --- | --- |
| 9 | ALICE | ✓ | 1 | 16 | 8 | 15 |
| 10 | HOWL | ✓ | 1 | 16 | 8 | 15 |
| 11 | FRANCIS | ✓ | 1 | 16 | 8 | 15 |
| 12 | SACHI | ✓ | 1 | 16 | 8 | 15 |
| 13 | MIKA | ✓ | 1 | 16 | 8 | 16 |
| 14 | YOSHINO | ✓ | 1 | 16 | 8 | 15 |
| 15 | SIEG | ✓ | 1 | 16 | 8 | 15 |
| 16 | OPHELIA | ✓ | 1 | 16 | 8 | 16 |
| 17 | RAYMOND | ✓ | 1 | 16 | 8 | 16 |
| 18 | MANTIS_B | ✓ | 1 | 16 | 8 | 16 |
| 19 | MANTIS_A | ✓ | 1 | 16 | 8 | 16 |
| 20 | SPIDER_B | ✓ | 1 | 16 | 8 | 16 |
| 21 | SPIDER_A | ✓ | 1 | 16 | 8 | 16 |
| 22 | HONEYBEE_B | ✓ | 1 | 16 | 8 | 16 |
| 23 | HONEYBEE_A | ✓ | 1 | 16 | 8 | 16 |
| 24 | MIKAN | ✓ | 1 | 17 | 9 | 16 |
| 25 | RINGO | ✓ | 1 | 17 | 9 | 16 |
| 26 | ICHIGO | ✓ | 1 | 17 | 9 | 16 |
| 27 | GARCIA | ✓ | 1 | 16 | 8 | 15 |
| 28 | LISA | ✓ | 1 | 16 | 8 | 15 |
| 29 | COCO | ✓ | 1 | 16 | 8 | 15 |
| 30 | CHITOSE | ✓ | 1 | 16 | 8 | 15 |
| 31 | YAKUMO | ✓ | 1 | 16 | 8 | 15 |
| 32 | CHARLOTTE | ✓ | 1 | 16 | 8 | 15 |
| 33 | MAYA | ✓ | 1 | 16 | 8 | 15 |
| 34 | DEACON | ✓ | 1 | 17 | 9 | 16 |
| 35 | CHIYAN | – | 1 | 0 | 0 | 0 |
| 36 | LONGJUNXUAN | – | 1 | 15 | 7 | 11 |
| 37 | CHENRUOLING | – | 1 | 16 | 8 | 10 |
| 41 | JACK | ✓ | 1 | 16 | 9 | 15 |
| 42 | ANTWAN | ✓ | 1 | 16 | 9 | 15 |
| 38 | ATOOBER | ✓ | 1 | 17 | 9 | 16 |
| 39 | ANDY | ✓ | 1 | 17 | 9 | 16 |
| 46 | HOWSAOZE | ✓ | 1 | 17 | 9 | 16 |
| 48 | KIRILENKO | – | 1 | 16 | 8 | 0 |
| 49 | Sasha | ✓ | 1 | 15 | 7 | 14 |
| 50 | Andre | ✓ | 1 | 15 | 7 | 14 |
| 51 | Charlie | ✓ | 1 | 15 | 7 | 14 |
| 43 | SARU | ✓ | 1 | 18 | 9 | 17 |
| 44 | BIGSLAM | ✓ | 1 | 18 | 9 | 17 |
| 45 | BONGTOO | ✓ | 1 | 18 | 9 | 17 |
| 86 | HARA | ✓ | 1 | 21 | 13 | 17 |
| 87 | SEUNGYEON | ✓ | 1 | 21 | 13 | 17 |
| 88 | GYURI | ✓ | 1 | 21 | 13 | 17 |
| 89 | JIYEONG | ✓ | 1 | 21 | 13 | 17 |
| 90 | NICOLE | ✓ | 1 | 21 | 13 | 17 |
| 91 | SUNMI | ✓ | 1 | 29 | 11 | 27 |
| 92 | SOHEE | ✓ | 1 | 29 | 11 | 28 |
| 93 | YEAUN | ✓ | 1 | 29 | 11 | 28 |
| 94 | UBIN | ✓ | 1 | 29 | 11 | 28 |
| 95 | SUNYE | ✓ | 1 | 29 | 11 | 28 |
| 96 | SULLI | – | 1 | 22 | 14 | 0 |
| 97 | VICTORIA | – | 1 | 22 | 14 | 0 |
| 98 | AMBER | – | 1 | 22 | 14 | 0 |
| 99 | KRYSTAL | – | 1 | 22 | 14 | 0 |
| 100 | LUNA | – | 1 | 22 | 14 | 0 |
| 101 | LEESANGMIN | – | 1 | 22 | 8 | 21 |
| 102 | MUNKYEONGEUN | – | 1 | 22 | 8 | 21 |
| 103 | SEOJANGHUN | – | 1 | 22 | 8 | 21 |
| 104 | HASEUNGJIN | – | 1 | 22 | 8 | 21 |
| 105 | BANGSEONGYUN | – | 1 | 22 | 8 | 21 |
| 106 | KIMSEUNGHYEON | – | 1 | 22 | 8 | 21 |
| 107 | JOOHEEJUNG | – | 1 | 22 | 8 | 21 |
| 108 | KIMJOOSUNG | – | 1 | 22 | 8 | 16 |
| 109 | JEONTAEPUNG | – | 1 | 22 | 8 | 16 |
| 110 | LEESEUNGJOON | – | 1 | 22 | 8 | 16 |
| 111 | KIMMINSOO | – | 1 | 22 | 8 | 16 |
| 112 | HAMJIHOON | – | 1 | 22 | 8 | 16 |
| 113 | YOOJAESEOK | – | 1 | 19 | 13 | 0 |
| 114 | JUNGHYUNGDON | – | 1 | 19 | 13 | 0 |
| 115 | NOHONGCHUL | – | 1 | 19 | 13 | 0 |
| 116 | PARKMYUNGSOO | – | 1 | 19 | 13 | 0 |
| 117 | GIL | – | 1 | 19 | 13 | 0 |
| 118 | JUNGJUNHA | – | 1 | 19 | 13 | 0 |
| 119 | JIYEON | – | 1 | 28 | 20 | 0 |
| 120 | HYOMIN | – | 1 | 28 | 20 | 0 |
| 121 | HWAYOUNG | – | 1 | 28 | 20 | 0 |
| 122 | EUNJUNG | – | 1 | 28 | 20 | 0 |
| 123 | QRI | – | 1 | 28 | 20 | 0 |
| 124 | SOYEON | – | 1 | 28 | 20 | 0 |
| 125 | BORAM | – | 1 | 28 | 20 | 0 |
| 126 | HYUNA | – | 1 | 26 | 18 | 0 |
| 127 | JIHYUN | – | 1 | 26 | 18 | 0 |
| 128 | JIYOON | – | 1 | 26 | 18 | 0 |
| 129 | SOHYUN | – | 1 | 26 | 18 | 0 |
| 130 | GAYOON | – | 1 | 26 | 18 | 0 |
| 131 | YURI | – | 1 | 40 | 25 | 0 |
| 132 | TIFFANY | – | 1 | 40 | 25 | 0 |
| 133 | SOOYOUNG | – | 1 | 40 | 25 | 0 |
| 134 | YOONA | – | 1 | 40 | 25 | 0 |
| 135 | SEOHYUN | – | 1 | 40 | 25 | 0 |
| 136 | SUNNY | – | 1 | 40 | 25 | 0 |
| 137 | TAEYEON | – | 1 | 40 | 25 | 0 |
| 138 | JESSICA | – | 1 | 40 | 25 | 0 |
| 139 | HYOYEON | – | 1 | 40 | 25 | 0 |
| 140 | LIUTIANWEI | – | 1 | 18 | 10 | 0 |
| 141 | ZHAOSIXUAN | – | 1 | 18 | 10 | 0 |
| 142 | LEER | – | 1 | 18 | 10 | 0 |
| 143 | MURUI | – | 1 | 18 | 10 | 0 |
| 144 | LININGFU | – | 1 | 18 | 10 | 0 |
| 145 | SUNWUKONG | ✓ | 1 | 11 | 7 | 11 |
| 146 | ZHUBAJIE | ✓ | 1 | 11 | 7 | 11 |
| 147 | SHAWUJING | ✓ | 1 | 11 | 7 | 11 |
| 148 | TANGSENG | ✓ | 1 | 11 | 7 | 11 |

## skillshop 與 trainingshop

技能鍵依 L294029–294038 為 SkillNo + Kind；訓練以 TrainingNo 及推定 Kind 1 檢查（L337555–337590）。
名稱以 10000 × Kind + No 及另加 1000 的兩種形式（L605009、545817）；預測包按 5F6DA0 分別列 11B6934 關 / 開。
✓✓ 依序指基本、+1000 兩種檔名都在所預測的包（有兩候選時須皆有），非可學習判定。

### 技能

141 筆、81 個號碼、141 種組合。✓✓=133、––=8。

| No + Kind | 表名 | 預測包 | 基本 | 實包 | 加 1000 | 實包 | 對照 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0+2 | 投籃假動作 | skill | s20000.png | – | s21000.png | – | –– |
| 1+2 | 後仰跳投 | skill | s20001.png | skill | s21001.png | skill | ✓✓ |
| 2+2 | 3分線後仰跳投 | skill | s20002.png | skill | s21002.png | skill | ✓✓ |
| 3+2 | 勾射投籃 | skill | s20003.png | skill | s21003.png | skill | ✓✓ |
| 4+2 | 空中拉桿投籃 | skill | s20004.png | skill | s21004.png | skill | ✓✓ |
| 5+2 | Alley-Oops空中傳球 | skill | s20005.png | – | s21005.png | – | –– |
| 6+2 | 投籃干擾 | skill | s20006.png | skill | s21006.png | skill | ✓✓ |
| 7+2 | 火鍋截球 | skill | s20007.png | skill | s21007.png | skill | ✓✓ |
| 8+2 | 飛身撲球 | skill | s20008.png | skill | s21008.png | skill | ✓✓ |
| 9+2 | 撥籃板球 | skill | s20009.png | skill | s21009.png | skill | ✓✓ |
| 10+2 | 第一時間補籃 | skill | s20010.png | skill | s21010.png | skill | ✓✓ |
| 11+2 | 第一時間補灌 | skill | s20011.png | skill | s21011.png | skill | ✓✓ |
| 12+2 | 快速傳球 | skill | s20012.png | – | s21012.png | – | –– |
| 13+2 | 假投真傳 | skill | s20013.png | skill | s21013.png | skill | ✓✓ |
| 14+2 | Alley-Oops助攻傳球 | skill | s20014.png | skill | s21014.png | skill | ✓✓ |
| 15+2 | 鉤射傳球 | skill | s20015.png | – | s21015.png | – | –– |
| 16+2 | 掩護卡位 | skill | s20016.png | skill | s21016.png | skill | ✓✓ |
| 17+2 | 蹲低防守 | skill | s20017.png | skill | s21017.png | skill | ✓✓ |
| 18+2 | 籃下卡位 | skill | s20018.png | skill | s21018.png | skill | ✓✓ |
| 19+2 | 穿越傳球 | skill | s20019.png | skill | s21019.png | skill | ✓✓ |
| 20+2 | 肩部假動作突破 | skill | s20020.png | – | s21020.png | – | –– |
| 21+2 | 後退運球 | skill | s20021.png | – | s21021.png | – | –– |
| 22+2 | 擊臉 | skill | s20022.png | – | s21022.png | – | –– |
| 23+2 | 強力阻擋 | skill | s20023.png | – | s21023.png | – | –– |
| 24+2 | 行進間快速傳球 | skill | s20024.png | skill | s21024.png | skill | ✓✓ |
| 25+2 | 後退運球 | skill | s20025.png | skill | s21025.png | skill | ✓✓ |
| 26+2 | 連續假動作突破 | skill | s20026.png | skill | s21026.png | skill | ✓✓ |
| 27+2 | 鉤射傳球 | skill | s20027.png | skill | s21027.png | skill | ✓✓ |
| 28+2 | 自由灌籃 | skill | s20028.png | skill | s21028.png | skill | ✓✓ |
| 29+2 | 籃下轉身假動作 | skill | s20029.png | skill | s21029.png | skill | ✓✓ |
| 30+2 | 強力運球轉身 | skill | s20030.png | skill | s21030.png | skill | ✓✓ |
| 31+2 | 連續轉身假動作 | skill | s20031.png | skill | s21031.png | skill | ✓✓ |
| 32+2 |  | skill | s20032.png | skill | s21032.png | skill | ✓✓ |
| 33+2 |  | skill | s20033.png | skill | s21033.png | skill | ✓✓ |
| 34+2 | 空中勾射投籃 | skill | s20034.png | skill | s21034.png | skill | ✓✓ |
| 35+2 | 內向投籃 | skill | s20035.png | skill | s21035.png | skill | ✓✓ |
| 36+2 | 快速投籃 | skill | s20036.png | skill | s21036.png | skill | ✓✓ |
| 37+2 | 投籃之中直接傳球 | skill | s20037.png | skill | s21037.png | skill | ✓✓ |
| 38+2 | Two Step | skill | s20038.png | skill | s21038.png | skill | ✓✓ |
| 39+2 | Turn around  Fadeaway | skill | s20039.png | skill | s21039.png | skill | ✓✓ |
| 40+2 | Back step | skill / skill2 | s20040.png | skill,skill2 | s21040.png | skill,skill2 | ✓✓ |
| 41+2 | 後退運球2 | skill2 | s20041.png | skill2 | s21041.png | skill2 | ✓✓ |
| 42+2 |  | skill2 | s20042.png | skill2 | s21042.png | skill2 | ✓✓ |
| 43+2 | 蹲低防守2 | skill2 | s20043.png | skill2 | s21043.png | skill2 | ✓✓ |
| 44+2 | 投籃假動作傳球 | skill2 | s20044.png | skill2,skill3 | s21044.png | skill2,skill3 | ✓✓ |
| 45+2 | 空中拉桿投籃2 | skill2 | s20045.png | skill2,skill3 | s21045.png | skill2,skill3 | ✓✓ |
| 47+2 | 過人傳球 | skill2 | s20047.png | skill2 | s21047.png | skill2 | ✓✓ |
| 48+2 |  | skill2 | s20048.png | skill2 | s21048.png | skill2 | ✓✓ |
| 49+2 | 切入傳球 | skill2 | s20049.png | skill2 | s21049.png | skill2 | ✓✓ |
| 50+2 | 3分空中傳球 | skill2 | s20050.png | skill2 | s21050.png | skill2 | ✓✓ |
| 54+2 | 快跑傳球強化1 | skill3 | s20054.png | skill3 | s21054.png | skill3 | ✓✓ |
| 55+2 | 快跑傳球強化2 | skill3 | s20055.png | skill3 | s21055.png | skill3 | ✓✓ |
| 56+2 | 快跑傳球強化3 | skill3 | s20056.png | skill3 | s21056.png | skill3 | ✓✓ |
| 57+2 | 強力運球轉身2強化 | skill3 | s20057.png | skill3 | s21057.png | skill3 | ✓✓ |
| 58+2 | 灌籃 UP | skill3 | s20058.png | skill3 | s21058.png | skill3 | ✓✓ |
| 59+2 | 第一時間補灌1 | skill3 | s20059.png | skill3 | s21059.png | skill3 | ✓✓ |
| 60+2 | 第一時間補灌2 | skill3 | s20060.png | skill3 | s21060.png | skill3 | ✓✓ |
| 61+2 | 強力卡位強化 | skill3 | s20061.png | skill3 | s21061.png | skill3 | ✓✓ |
| 62+2 | 快速運球 | skill3 | s20062.png | skill3 | s21062.png | skill3 | ✓✓ |
| 63+2 | 撲接快傳 | skill3 | s20063.png | skill3 | s21063.png | skill3 | ✓✓ |
| 0+3 | 雙手倒灌 | skill | s30000.png | skill | s31000.png | skill | ✓✓ |
| 1+3 | 雙手強力灌籃 | skill | s30001.png | skill | s31001.png | skill | ✓✓ |
| 2+3 | 單手虛扣 | skill | s30002.png | skill | s31002.png | skill | ✓✓ |
| 3+3 | 籃下單手拋射 | skill | s30003.png | skill | s31003.png | skill | ✓✓ |
| 4+3 | 單手強力灌籃 | skill | s30004.png | skill | s31004.png | skill | ✓✓ |
| 5+3 | 強力投籃干擾 | skill | s30005.png | skill | s31005.png | skill | ✓✓ |
| 6+3 | 抓球 | skill | s30006.png | skill | s31006.png | skill | ✓✓ |
| 7+3 | 胯下轉身運球1 | skill | s30007.png | skill | s31007.png | skill | ✓✓ |
| 8+3 | 單手投籃 | skill | s30008.png | skill | s31008.png | skill | ✓✓ |
| 9+3 | 強力卡位 | skill | s30009.png | skill | s31009.png | skill | ✓✓ |
| 10+3 | 快速上籃1 | skill | s30010.png | skill | s31010.png | skill | ✓✓ |
| 11+3 | 快速上籃2 | skill | s30011.png | skill | s31011.png | skill | ✓✓ |
| 12+3 | 胯下運球過人 | skill | s30012.png | skill | s31012.png | skill | ✓✓ |
| 13+3 | 轉身背向三分球 | skill | s30013.png | skill | s31013.png | skill | ✓✓ |
| 14+3 | 單手灌籃 | skill | s30014.png | skill | s31014.png | skill | ✓✓ |
| 15+3 | 飛身灌籃 | skill | s30015.png | skill | s31015.png | skill | ✓✓ |
| 16+3 | 雙手大車輪灌籃 | skill | s30016.png | skill | s31016.png | skill | ✓✓ |
| 17+3 | 籃下運球假動作 | skill | s30017.png | skill | s31017.png | skill | ✓✓ |
| 18+3 | 中距離跳投 | skill | s30018.png | skill | s31018.png | skill | ✓✓ |
| 19+3 | 360度雙手灌籃 | skill | s30019.png | skill | s31019.png | skill | ✓✓ |
| 20+3 | 飛身灌籃 | skill | s30020.png | skill | s31020.png | skill | ✓✓ |
| 21+3 | 騎馬射箭 | skill | s30021.png | skill | s31021.png | skill | ✓✓ |
| 22+3 | Miller Time 三分球 | skill | s30022.png | skill | s31022.png | skill | ✓✓ |
| 23+3 | 雙手胯下拋射 | skill | s30023.png | skill | s31023.png | skill | ✓✓ |
| 24+3 | 轉身運球2 | skill | s30024.png | skill | s31024.png | skill | ✓✓ |
| 25+3 | 上籃假動作灌籃 | skill | s30025.png | skill | s31025.png | skill | ✓✓ |
| 26+3 | 站立投籃 | skill | s30026.png | skill | s31026.png | skill | ✓✓ |
| 27+3 | 單手胯下拋射 | skill | s30027.png | skill | s31027.png | skill | ✓✓ |
| 28+3 | 空中接力灌籃 | skill | s30028.png | skill | s31028.png | skill | ✓✓ |
| 29+3 | 背後運球 | skill | s30029.png | skill | s31029.png | skill | ✓✓ |
| 30+3 | 滾地搶球 | skill | s30030.png | skill | s31030.png | skill | ✓✓ |
| 31+3 | 單手拍球灌籃 | skill | s30031.png | skill | s31031.png | skill | ✓✓ |
| 32+3 | 單手風車式灌籃 | skill | s30032.png | skill | s31032.png | skill | ✓✓ |
| 33+3 | 打板投籃 | skill | s30033.png | skill | s31033.png | skill | ✓✓ |
| 34+3 | 戰斧式灌籃 | skill | s30034.png | skill | s31034.png | skill | ✓✓ |
| 35+3 | 跨下換手灌籃 | skill | s30035.png | skill | s31035.png | skill | ✓✓ |
| 36+3 | 膝蓋投籃 | skill | s30036.png | skill | s31036.png | skill | ✓✓ |
| 37+3 | 完美中距離跳投 | skill | s30037.png | skill | s31037.png | skill | ✓✓ |
| 38+3 | 強力火鍋 | skill | s30038.png | skill | s31038.png | skill | ✓✓ |
| 39+3 | 閃電抄截 | skill | s30039.png | skill | s31039.png | skill | ✓✓ |
| 40+3 | 變向突破 | skill | s30040.png | skill | s31040.png | skill | ✓✓ |
| 41+3 | 換手運球突破 | skill | s30041.png | skill | s31041.png | skill | ✓✓ |
| 42+3 | 自由式運球過人 | skill | s30042.png | skill | s31042.png | skill | ✓✓ |
| 43+3 | 滑行搶球 | skill | s30043.png | skill | s31043.png | skill | ✓✓ |
| 44+3 | 背後換手灌籃 | skill | s30044.png | skill | s31044.png | skill | ✓✓ |
| 45+3 | 強力籃板 | skill | s30045.png | skill | s31045.png | skill | ✓✓ |
| 46+3 | 飛躍重型扣籃 | skill | s30046.png | skill | s31046.png | skill | ✓✓ |
| 47+3 | 輕彈灌籃 | skill | s30047.png | skill | s31047.png | skill | ✓✓ |
| 48+3 | 輕鬆投籃 | skill | s30048.png | skill | s31048.png | skill | ✓✓ |
| 49+3 | 快速投籃 | skill | s30049.png | skill | s31049.png | skill | ✓✓ |
| 50+3 | 360度帶球上籃 | skill | s30050.png | skill | s31050.png | skill | ✓✓ |
| 51+3 | 空中胯下灌籃 | skill | s30051.png | skill | s31051.png | skill | ✓✓ |
| 52+3 | 轉身運球3 | skill | s30052.png | skill | s31052.png | skill | ✓✓ |
| 53+3 | 立定起跳灌籃 | skill | s30053.png | skill | s31053.png | skill | ✓✓ |
| 54+3 | 單手跳投 | skill | s30054.png | skill | s31054.png | skill | ✓✓ |
| 55+3 | 輕巧上籃 | skill | s30055.png | skill | s31055.png | skill | ✓✓ |
| 56+3 | 空中轉身反扣 | skill | s30056.png | skill | s31056.png | skill | ✓✓ |
| 57+3 | 假動作突破 | skill | s30057.png | skill | s31057.png | skill | ✓✓ |
| 58+3 | 強力卡位2 | skill | s30058.png | skill | s31058.png | skill | ✓✓ |
| 59+3 | 拋射接球灌籃 | skill | s30059.png | skill | s31059.png | skill | ✓✓ |
| 60+3 | 輕巧上籃 | skill | s30060.png | skill | s31060.png | skill | ✓✓ |
| 61+3 | 3分立定投籃 | skill | s30061.png | skill | s31061.png | skill | ✓✓ |
| 62+3 | The War | skill | s30062.png | skill | s31062.png | skill | ✓✓ |
| 63+3 | 空中傳球 | skill | s30063.png | skill | s31063.png | skill | ✓✓ |
| 64+3 | Wire Walking | skill2 | s30064.png | skill2 | s31064.png | skill2 | ✓✓ |
| 65+3 | 雙手帶球上籃 | skill2 | s30065.png | skill2 | s31065.png | skill2 | ✓✓ |
| 66+3 | 360度轉背投籃 | skill2 | s30066.png | skill2 | s31066.png | skill2 | ✓✓ |
| 67+3 | 剪刀灌籃 | skill2 | s30067.png | skill2 | s31067.png | skill2 | ✓✓ |
| 68+3 | 墊步上籃 | skill2 | s30068.png | skill2 | s31068.png | skill2 | ✓✓ |
| 72+3 | 極速跳投 | skill2 | s30072.png | skill2 | s31072.png | skill2 | ✓✓ |
| 73+3 | 迷蹤步過人上籃 | skill2 | s30073.png | skill2 | s31073.png | skill2 | ✓✓ |
| 74+3 | 閃電傳球 | skill2 | s30074.png | skill2 | s31074.png | skill2 | ✓✓ |
| 75+3 | 不屈不撓的意志 | skill2 | s30075.png | skill2 | s31075.png | skill2 | ✓✓ |
| 76+3 | 陷阱卡 | skill3 | s30076.png | skill3 | s31076.png | skill3 | ✓✓ |
| 77+3 | 空中灌籃 | skill3 | s30077.png | skill3 | s31077.png | skill3 | ✓✓ |
| 78+3 | Quick Point2 | skill3 | s30078.png | skill3 | s31078.png | skill3 | ✓✓ |
| 79+3 |  | skill3 | s30079.png | skill3 | s31079.png | skill3 | ✓✓ |
| 80+3 | 瞬間後退防守 | skill3 | s30080.png | skill3 | s31080.png | skill3 | ✓✓ |
| 81+3 | 終極火鍋 | skill3 | s30081.png | skill3 | s31081.png | skill3 | ✓✓ |
| 82+3 | 不撓的封阻 | skill3 | s30082.png | skill3 | s31082.png | skill3 | ✓✓ |
| 83+3 | 空中拉桿灌籃 | skill3 | s30083.png | skill3 | s31083.png | skill3 | ✓✓ |

### 訓練

96 筆、96 個號碼、96 種組合。✓✓=60、✓–=36。

| No + Kind | 表名 | 預測包 | 基本 | 實包 | 加 1000 | 實包 | 對照 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0+1 | 速度訓練 I | skill | s10000.png | skill,ui_oldresource,ui_pop_skillbag,ui_shop | s11000.png | skill,ui_pop_skillbag,ui_shop | ✓✓ |
| 1+1 | 速度訓練 II | skill | s10001.png | skill | s11001.png | skill | ✓✓ |
| 2+1 | 速度訓練 III | skill | s10002.png | skill | s11002.png | skill | ✓✓ |
| 3+1 | 速度訓練 IV | skill | s10003.png | skill | s11003.png | skill | ✓✓ |
| 4+1 | 速度訓練 V | skill | s10004.png | skill | s11004.png | skill | ✓✓ |
| 5+1 | 彈跳力訓練 I | skill | s10005.png | skill | s11005.png | skill | ✓✓ |
| 6+1 | 彈跳力訓練 II | skill | s10006.png | skill | s11006.png | skill | ✓✓ |
| 7+1 | 彈跳力訓練 III | skill | s10007.png | skill | s11007.png | skill | ✓✓ |
| 8+1 | 彈跳力訓練 IV | skill | s10008.png | skill | s11008.png | skill | ✓✓ |
| 9+1 | 彈跳力訓練 V | skill | s10009.png | skill | s11009.png | skill | ✓✓ |
| 10+1 | 衝撞力訓練 I | skill | s10010.png | skill | s11010.png | skill | ✓✓ |
| 11+1 | 衝撞力訓練 II | skill | s10011.png | skill | s11011.png | skill | ✓✓ |
| 12+1 | 衝撞力訓練 III | skill | s10012.png | skill | s11012.png | skill | ✓✓ |
| 13+1 | 衝撞力訓練 IV | skill | s10013.png | skill | s11013.png | skill | ✓✓ |
| 14+1 | 衝撞力訓練 V | skill | s10014.png | skill | s11014.png | skill | ✓✓ |
| 15+1 | 傳球訓練 I | skill | s10015.png | skill | s11015.png | skill | ✓✓ |
| 16+1 | 傳球訓練 II | skill | s10016.png | skill | s11016.png | skill | ✓✓ |
| 17+1 | 傳球訓練 III | skill | s10017.png | skill | s11017.png | skill | ✓✓ |
| 18+1 | 傳球訓練 IV | skill | s10018.png | skill | s11018.png | skill | ✓✓ |
| 19+1 | 傳球訓練 V | skill | s10019.png | skill | s11019.png | skill | ✓✓ |
| 20+1 | 運球訓練 I | skill | s10020.png | skill | s11020.png | skill | ✓✓ |
| 21+1 | 運球訓練 II | skill | s10021.png | skill | s11021.png | skill | ✓✓ |
| 22+1 | 運球訓練 III | skill | s10022.png | skill | s11022.png | skill | ✓✓ |
| 23+1 | 運球訓練 IV | skill | s10023.png | skill | s11023.png | skill | ✓✓ |
| 24+1 | 運球訓練 V | skill | s10024.png | skill | s11024.png | skill | ✓✓ |
| 25+1 | 籃板球訓練 I | skill | s10025.png | skill | s11025.png | skill | ✓✓ |
| 26+1 | 籃板球訓練 II | skill | s10026.png | skill | s11026.png | skill | ✓✓ |
| 27+1 | 籃板球訓練 III | skill | s10027.png | skill | s11027.png | skill | ✓✓ |
| 28+1 | 籃板球訓練 IV | skill | s10028.png | skill | s11028.png | skill | ✓✓ |
| 29+1 | 籃板球訓練 V | skill | s10029.png | skill | s11029.png | skill | ✓✓ |
| 30+1 | 火鍋訓練 I | skill | s10030.png | skill | s11030.png | skill | ✓✓ |
| 31+1 | 火鍋訓練 II | skill | s10031.png | skill | s11031.png | skill | ✓✓ |
| 32+1 | 火鍋訓練 III | skill | s10032.png | skill | s11032.png | skill | ✓✓ |
| 33+1 | 火鍋訓練 IV | skill | s10033.png | skill | s11033.png | skill | ✓✓ |
| 34+1 | 火鍋訓練 V | skill | s10034.png | skill | s11034.png | skill | ✓✓ |
| 35+1 | 抄截訓練 I | skill | s10035.png | skill | s11035.png | skill | ✓✓ |
| 36+1 | 抄截訓練 II | skill | s10036.png | skill | s11036.png | skill | ✓✓ |
| 37+1 | 抄截訓練 III | skill | s10037.png | skill | s11037.png | skill | ✓✓ |
| 38+1 | 抄截訓練 IV | skill | s10038.png | skill | s11038.png | skill | ✓✓ |
| 39+1 | 抄截訓練 V | skill | s10039.png | skill | s11039.png | skill | ✓✓ |
| 40+1 | 中距離投籃 訓練 I | skill | s10040.png | skill | s11040.png | skill | ✓✓ |
| 41+1 | 中距離投籃 訓練 II | skill | s10041.png | skill | s11041.png | skill | ✓✓ |
| 42+1 | 中距離投籃 訓練 III | skill | s10042.png | skill | s11042.png | skill | ✓✓ |
| 43+1 | 中距離投籃 訓練 IV | skill | s10043.png | skill | s11043.png | skill | ✓✓ |
| 44+1 | 中距離投籃 訓練 V | skill | s10044.png | skill | s11044.png | skill | ✓✓ |
| 45+1 | 三分球 訓練 I | skill | s10045.png | skill | s11045.png | skill | ✓✓ |
| 46+1 | 三分球 訓練 II | skill | s10046.png | skill | s11046.png | skill | ✓✓ |
| 47+1 | 三分球 訓練 III | skill | s10047.png | skill | s11047.png | skill | ✓✓ |
| 48+1 | 三分球 訓練 IV | skill | s10048.png | skill | s11048.png | skill | ✓✓ |
| 49+1 | 三分球 訓練 V | skill | s10049.png | skill | s11049.png | skill | ✓✓ |
| 50+1 | 灌籃/上籃 訓練 I | skill | s10050.png | skill | s11050.png | skill | ✓✓ |
| 51+1 | 灌籃/上籃 訓練 II | skill | s10051.png | skill | s11051.png | skill | ✓✓ |
| 52+1 | 灌籃/上籃 訓練 III | skill | s10052.png | skill | s11052.png | skill | ✓✓ |
| 53+1 | 灌籃/上籃 訓練 IV | skill | s10053.png | skill | s11053.png | skill | ✓✓ |
| 54+1 | 灌籃/上籃 訓練 V | skill | s10054.png | skill | s11054.png | skill | ✓✓ |
| 55+1 | 籃下投籃訓練 I | skill | s10055.png | skill | s11055.png | skill | ✓✓ |
| 56+1 | 籃下投籃訓練 II | skill | s10056.png | skill | s11056.png | skill | ✓✓ |
| 57+1 | 籃下投籃訓練 III | skill | s10057.png | skill | s11057.png | skill | ✓✓ |
| 58+1 | 籃下投籃訓練 IV | skill | s10058.png | skill | s11058.png | skill | ✓✓ |
| 59+1 | 籃下投籃訓練 V | skill | s10059.png | skill | s11059.png | skill | ✓✓ |
| 60+1 | 速度強化訓練 I | skill | s10060.png | skill | s11060.png | – | ✓– |
| 61+1 | 速度強化訓練 II | skill | s10061.png | skill | s11061.png | – | ✓– |
| 62+1 | 速度強化訓練 III | skill | s10062.png | skill | s11062.png | – | ✓– |
| 63+1 | 運球強化訓練 I | skill | s10063.png | skill | s11063.png | – | ✓– |
| 64+1 | 運球強化訓練 II | skill | s10064.png | skill | s11064.png | – | ✓– |
| 65+1 | 運球強化訓練 III | skill | s10065.png | skill | s11065.png | – | ✓– |
| 66+1 | 抄截強化訓練 I | skill | s10066.png | skill | s11066.png | – | ✓– |
| 67+1 | 抄截強化訓練 II | skill | s10067.png | skill | s11067.png | – | ✓– |
| 68+1 | 抄截強化訓練? III | skill | s10068.png | skill | s11068.png | – | ✓– |
| 69+1 | 三分球強化訓練 I | skill | s10069.png | skill | s11069.png | – | ✓– |
| 70+1 | 三分球強化訓練 II | skill | s10070.png | skill | s11070.png | – | ✓– |
| 71+1 | 三分球強化訓練 III | skill | s10071.png | skill | s11071.png | – | ✓– |
| 72+1 | 傳球強化訓練 I | skill | s10072.png | skill | s11072.png | – | ✓– |
| 73+1 | 傳球強化訓練 II | skill | s10073.png | skill | s11073.png | – | ✓– |
| 74+1 | 傳球強化訓練 III | skill | s10074.png | skill | s11074.png | – | ✓– |
| 75+1 | 火鍋強化訓練 I | skill | s10075.png | skill | s11075.png | – | ✓– |
| 76+1 | 火鍋強化訓練 II | skill | s10076.png | skill | s11076.png | – | ✓– |
| 77+1 | 火鍋強化訓練 III | skill | s10077.png | skill | s11077.png | – | ✓– |
| 78+1 | 三分球強化訓練 I | skill | s10078.png | skill | s11078.png | – | ✓– |
| 79+1 | 三分球強化訓練 II | skill | s10079.png | skill | s11079.png | – | ✓– |
| 80+1 | 三分球強化訓練 III | skill | s10080.png | skill | s11080.png | – | ✓– |
| 81+1 | 彈跳力強化訓練 I | skill | s10081.png | skill | s11081.png | – | ✓– |
| 82+1 | 彈跳力強化訓練 II | skill | s10082.png | skill | s11082.png | – | ✓– |
| 83+1 | 彈跳力強化訓練 III | skill | s10083.png | skill | s11083.png | – | ✓– |
| 84+1 | 衝撞力強化訓練 I | skill | s10084.png | skill | s11084.png | – | ✓– |
| 85+1 | 衝撞力強化訓練 II | skill | s10085.png | skill | s11085.png | – | ✓– |
| 86+1 | 衝撞力強化訓練 III | skill | s10086.png | skill | s11086.png | – | ✓– |
| 87+1 | 籃板球強化訓練 I | skill | s10087.png | skill | s11087.png | – | ✓– |
| 88+1 | 籃板球強化訓練 II | skill | s10088.png | skill | s11088.png | – | ✓– |
| 90+1 | 籃板球強化訓練III | skill | s10090.png | skill | s11090.png | – | ✓– |
| 91+1 | 火鍋強化訓練 I | skill | s10091.png | skill | s11091.png | – | ✓– |
| 92+1 | 火鍋強化訓練 II | skill | s10092.png | skill | s11092.png | – | ✓– |
| 93+1 | 火鍋強化訓練 III | skill | s10093.png | skill | s11093.png | – | ✓– |
| 94+1 | 籃下投籃強化訓練 I | skill | s10094.png | skill | s11094.png | – | ✓– |
| 89+1 | 籃下投籃強化訓練 II | skill | s10089.png | skill | s11089.png | – | ✓– |
| 95+1 | 籃下投籃強化訓練 III | skill | s10095.png | skill | s11095.png | – | ✓– |

## actionslot

L504903、505333 兩種圖名；另查同號無副檔名相機，不假定每個動作都要有三份。

| Code | 名稱 | a{Code}.png | as{Code}.png | 相機幀數 |
| --- | --- | --- | --- | --- |
| 10010001 | KARA舞蹈1 | actionslot | actionslot | 106 |
| 10010002 | KARA舞蹈2 | actionslot | actionslot | 161 |
| 10010003 | KARA舞蹈3 | actionslot | actionslot | 116 |
| 10010024 | 拍手 | actionslot | actionslot | 94 |
| 10010025 | 雙手亂槍發射 | actionslot | actionslot | 76 |
| 10010026 | 放馬過來 | actionslot | actionslot | 101 |
| 20100001 | 一般示威 1 | actionslot | actionslot | 61 |
| 20100002 | 一般示威 1 | – | – | 61 |
| 20100011 | 一般示威 2 | actionslot | actionslot | 61 |
| 20100012 | 一般示威 2 | – | – | 61 |
| 20110001 | 艾莉絲示威 | actionslot | actionslot | 61 |
| 20110002 | 豪爾示威 | actionslot | actionslot | 61 |
| 20110003 | 法蘭西斯示威 | actionslot | actionslot | 61 |
| 20110004 | 竹中幸示威 | actionslot | actionslot | 61 |
| 20110005 | 美香子示威 | actionslot | actionslot | 61 |
| 20110006 | 芳乃示威 | actionslot | actionslot | 61 |
| 20110007 | 西格蒙示威 | actionslot | actionslot | 61 |
| 20110008 | 歐菲莉亞示威 | actionslot | actionslot | 61 |
| 20110009 | 雷蒙示威 | actionslot | actionslot | 61 |
| 20110010 | 曼緹絲示威 | actionslot | actionslot | 61 |
| 20110011 | 史柏示威 | actionslot | actionslot | 61 |
| 20110012 | 蜜糖示威 | actionslot | actionslot | 61 |
| 20110013 | 蜜柑示威 | actionslot | actionslot | 61 |
| 20110014 | 蘋果妹示威 | actionslot | actionslot | 61 |
| 20110015 | 草莓妹示威 | actionslot | actionslot | 61 |
| 20110016 | 加西亞示威 | actionslot | actionslot | 61 |
| 20110017 | 莉莎示威 | actionslot | actionslot | 61 |
| 20110018 | 可可示威 | actionslot | actionslot | 61 |
| 20110019 | 春日千歲示威 | actionslot | actionslot | 61 |
| 20110020 | 夏目八雲示威 | actionslot | actionslot | 61 |
| 20110021 | 夏洛特示威 | actionslot | actionslot | 61 |
| 20110022 | 冬月摩耶示威 | actionslot | actionslot | 61 |
| 20110023 | 鄧肯示威 | actionslot | actionslot | 61 |
| 20110024 | 傑克示威 | actionslot | actionslot | 61 |
| 20110025 | 安東示威 | actionslot | actionslot | 61 |
| 20110026 | 徐虎示威 | – | – | 61 |
| 20110027 | 桓雄示威 | – | – | 61 |
| 20110028 | DJ紙袋人示威 | – | – | – |
| 20110029 | 阿土伯示威 | actionslot | actionslot | 61 |
| 20110030 | 潮台客示威 | actionslot | actionslot | 61 |
| 20110031 | 昭熙示威 | actionslot | actionslot | 61 |
| 20110032 | Sunmi示威 | actionslot | actionslot | 61 |
| 20110033 | 譽恩示威 | actionslot | actionslot | 61 |
| 20110034 | 瑜斌示威 | actionslot | actionslot | 61 |
| 20110035 | 先藝示威 | actionslot | actionslot | 61 |
| 20110036 | 具荷拉示威 | actionslot | actionslot | 61 |
| 20110037 | 韓勝妍示威 | actionslot | actionslot | 61 |
| 20110038 | 朴奎利示威 | actionslot | actionslot | 61 |
| 20110039 | 姜智英示威 | actionslot | actionslot | 61 |
| 20110040 | 妮可示威 | actionslot | actionslot | 61 |
| 20110093 | 徐虎示威 | actionslot | actionslot | 61 |
| 20110094 | 桓雄示威 | actionslot | actionslot | 61 |
| 20110095 | DJ紙袋人示威 | actionslot | actionslot | 62 |
| 20110102 | 郝小子示威 | actionslot | actionslot | 61 |
| 20110103 | 莎夏示威 | actionslot | actionslot | 61 |
| 20110104 | 安德烈示威 | actionslot | actionslot | 61 |
| 20110105 | 查理示威 | actionslot | actionslot | 61 |
| 20110096 | 孫悟空示威 | actionslot | actionslot | 61 |
| 20110097 | 豬八戒示威 | actionslot | actionslot | 61 |
| 20110098 | 沙悟淨示威 | actionslot | actionslot | 61 |
| 20110099 | 三藏示威 | actionslot | actionslot | 61 |
| 20200011 | 基本連動示威 | actionslot | actionslot | 61 |
| 20200012 | 基本連動示威 | – | – | 61 |
| 20200013 | 基本連動示威 | – | – | 61 |
| 20200014 | 基本連動示威 | – | – | 61 |
| 20200015 | 基本連動示威 | – | – | 61 |
| 20200016 | 基本連動示威 | – | – | 61 |
| 10000001 | 滑步舞1 | actionslot | actionslot | 126 |
| 10000011 | 整人箱的驚喜 | actionslot | actionslot | 106 |
| 10000021 | 放射舞 | actionslot | actionslot | 61 |
| 10000031 | 嘻哈舞 | actionslot | actionslot | 61 |
| 10000041 | 街舞 | actionslot | actionslot | 61 |
| 10000051 | 軟腳骨 #1 | actionslot | actionslot | 136 |
| 10000061 | 持續炫耀身材 | actionslot | actionslot | 456 |
| 20100021 | 你還太嫩~ | actionslot | actionslot | 61 |
| 20100031 | Side Walk | actionslot | actionslot | 61 |
| 20100041 | 健美身材 | actionslot | actionslot | 61 |
| 20100051 | 滑步舞2 | actionslot | actionslot | 61 |
| 20100061 | 滑步舞3 | actionslot | actionslot | 61 |
| 20100081 | Body Building #2 | actionslot | actionslot | 61 |
| 20100091 | Body Building #3 | actionslot | actionslot | 61 |
| 10000071 | 萬聖節舞1 | actionslot | actionslot | 121 |
| 10000081 | 萬聖節舞2 | actionslot | actionslot | 159 |
| 10000091 | 騎馬舞 #1 | actionslot | actionslot | 88 |
| 10000101 | 兔子舞 #1 | actionslot | actionslot | 273 |
| 20100101 | 圖坦卡門 #1 | actionslot | actionslot | 61 |
| 20100111 | 咆嘯 #1 | actionslot | actionslot | 71 |

## coachcardshop

L338069 的字面檔名候選，不含未列在此表的圖。

| CardCode | 名稱 | 檔名 | 有同名圖的包 |
| --- | --- | --- | --- |
| 100101 | 美香子教練卡 Lv.1 | c100101.png | coachcard |
| 100102 | 美香子教練卡 Lv.2 | c100102.png | coachcard |
| 100103 | 美香子教練卡 Lv.3 | c100103.png | coachcard |
| 100104 | 美香子教練卡 Lv.4 | c100104.png | coachcard |
| 100105 | 美香子教練卡 Lv.5 | c100105.png | coachcard |
| 100201 | 法蘭西斯教練卡 Lv.1 | c100201.png | coachcard |
| 100202 | 法蘭西斯教練卡 Lv.2 | c100202.png | coachcard |
| 100203 | 法蘭西斯教練卡 Lv.3 | c100203.png | coachcard |
| 100204 | 法蘭西斯教練卡 Lv.4 | c100204.png | coachcard |
| 100205 | 法蘭西斯教練卡 Lv.5 | c100205.png | coachcard |
| 100301 | 歐菲莉亞教練卡 Lv.1 | c100301.png | coachcard |
| 100302 | 歐菲莉亞教練卡 Lv.2 | c100302.png | coachcard |
| 100303 | 歐菲莉亞教練卡 Lv.3 | c100303.png | coachcard |
| 100304 | 歐菲莉亞教練卡 Lv.4 | c100304.png | coachcard |
| 100305 | 歐菲莉亞教練卡 Lv.5 | c100305.png | coachcard |
| 100401 | 西格蒙教練卡 Lv.1 | c100401.png | coachcard |
| 100402 | 西格蒙教練卡 Lv.2 | c100402.png | coachcard |
| 100403 | 西格蒙教練卡 Lv.3 | c100403.png | coachcard |
| 100404 | 西格蒙教練卡 Lv.4 | c100404.png | coachcard |
| 100405 | 西格蒙教練卡 Lv.5 | c100405.png | coachcard |
| 100501 | 芳乃教練卡 Lv.1 | c100501.png | coachcard |
| 100502 | 芳乃教練卡 Lv.2 | c100502.png | coachcard |
| 100503 | 芳乃教練卡 Lv.3 | c100503.png | coachcard |
| 100504 | 芳乃教練卡 Lv.4 | c100504.png | coachcard |
| 100505 | 芳乃教練卡 Lv.5 | c100505.png | coachcard |
| 100601 | 蜜柑 教練卡 Lv.1 | c100601.png | coachcard |
| 100602 | 蜜柑 教練卡 Lv.2 | c100602.png | coachcard |
| 100603 | 蜜柑 教練卡 Lv.3 | c100603.png | coachcard |
| 100604 | 蜜柑 教練卡 Lv.4 | c100604.png | coachcard |
| 100605 | 蜜柑 教練卡 Lv.5 | c100605.png | coachcard |
| 100701 | 草莓妹教練卡 Lv.1 | c100701.png | coachcard |
| 100702 | 草莓妹教練卡 Lv.2 | c100702.png | coachcard |
| 100703 | 草莓妹教練卡 Lv.3 | c100703.png | coachcard |
| 100704 | 草莓妹教練卡 Lv.4 | c100704.png | coachcard |
| 100705 | 草莓妹教練卡 Lv.5 | c100705.png | coachcard |
| 100801 | 蜜糖教練卡 Lv.1 | c100801.png | coachcard |
| 100802 | 蜜糖教練卡 Lv.2 | c100802.png | coachcard |
| 100803 | 蜜糖教練卡 Lv.3 | c100803.png | coachcard |
| 100804 | 蜜糖教練卡 Lv.4 | c100804.png | coachcard |
| 100805 | 蜜糖教練卡 Lv.5 | c100805.png | coachcard |
| 100901 | 曼緹絲教練卡 Lv.1 | c100901.png | coachcard |
| 100902 | 曼緹絲教練卡 Lv.2 | c100902.png | coachcard |
| 100903 | 曼緹絲教練卡 Lv.3 | c100903.png | coachcard |
| 100904 | 曼緹絲教練卡 Lv.4 | c100904.png | coachcard |
| 100905 | 曼緹絲教練卡 Lv.5 | c100905.png | coachcard |
| 200101 | 雷蒙教練卡 Lv.1 | c200101.png | coachcard |
| 200102 | 雷蒙教練卡 Lv.2 | c200102.png | coachcard |
| 200103 | 雷蒙教練卡 Lv.3 | c200103.png | coachcard |
| 200104 | 雷蒙教練卡 Lv.4 | c200104.png | coachcard |
| 200105 | 雷蒙教練卡 Lv.5 | c200105.png | coachcard |
| 200201 | 艾莉絲教練卡 Lv.1 | c200201.png | coachcard |
| 200202 | 艾莉絲教練卡 Lv.2 | c200202.png | coachcard |
| 200203 | 艾莉絲教練卡 Lv.3 | c200203.png | coachcard |
| 200204 | 艾莉絲教練卡 Lv.4 | c200204.png | coachcard |
| 200205 | 艾莉絲教練卡 Lv.5 | c200205.png | coachcard |
| 200301 | 豪爾教練卡 Lv.1 | c200301.png | coachcard |
| 200302 | 豪爾教練卡 Lv.2 | c200302.png | coachcard |
| 200303 | 豪爾教練卡 Lv.3 | c200303.png | coachcard |
| 200304 | 豪爾教練卡 Lv.4 | c200304.png | coachcard |
| 200305 | 豪爾教練卡 Lv.5 | c200305.png | coachcard |
| 200401 | 蘋果妹教練卡 Lv.1 | c200401.png | coachcard |
| 200402 | 蘋果妹教練卡 Lv.2 | c200402.png | coachcard |
| 200403 | 蘋果妹教練卡 Lv.3 | c200403.png | coachcard |
| 200404 | 蘋果妹教練卡 Lv.4 | c200404.png | coachcard |
| 200405 | 蘋果妹教練卡 Lv.5 | c200405.png | coachcard |
| 200501 | 可可教練卡 Lv.1 | c200501.png | coachcard |
| 200502 | 可可妹教練卡 Lv.2 | c200502.png | coachcard |
| 200503 | 可可妹教練卡 Lv.3 | c200503.png | coachcard |
| 200504 | 可可妹教練卡 Lv.4 | c200504.png | coachcard |
| 200505 | 可可妹教練卡 Lv.5 | c200505.png | coachcard |
| 300101 | 史柏教練卡 Lv.1 | c300101.png | coachcard |
| 300102 | 史柏教練卡 Lv.2 | c300102.png | coachcard |
| 300103 | 史柏教練卡 Lv.3 | c300103.png | coachcard |
| 300104 | 史柏教練卡 Lv.4 | c300104.png | coachcard |
| 300105 | 史柏教練卡 Lv.5 | c300105.png | coachcard |
| 300201 | 竹中幸教練卡 Lv.1 | c300201.png | coachcard |
| 300202 | 竹中幸教練卡 Lv.2 | c300202.png | coachcard |
| 300203 | 竹中幸教練卡 Lv.3 | c300203.png | coachcard |
| 300204 | 竹中幸教練卡 Lv.4 | c300204.png | coachcard |
| 300205 | 竹中幸教練卡 Lv.5 | c300205.png | coachcard |
| 300301 | 加西亞教練卡 Lv.1 | c300301.png | coachcard |
| 300302 | 加西亞教練卡 Lv.2 | c300302.png | coachcard |
| 300303 | 加西亞教練卡 Lv.3 | c300303.png | coachcard |
| 300304 | 加西亞教練卡 Lv.4 | c300304.png | coachcard |
| 300305 | 加西亞教練卡 Lv.5 | c300305.png | coachcard |
| 400101 | 隨機 教練卡 Lv.1 | c400101.png | coachcard |
| 400102 | 隨機 教練卡 Lv.2 | c400102.png | coachcard |
| 400103 | 隨機 教練卡 Lv.3 | c400103.png | coachcard |
| 400104 | 隨機 教練卡 Lv.4 | c400104.png | coachcard |
| 400105 | 隨機 教練卡 Lv.5 | c400105.png | coachcard |
