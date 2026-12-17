# 標頭欄位佈局 × 機械填寫規格 對質

[語意統合](packet-semantics.md) · [出站 body](outbound-bodies.tsv) · [出站 fills](outbound-fills.tsv) · [Asset 交叉](packet-asset.md) · [總樞紐](../packet.md)

五標頭定義行內的欄位註解（name(type) 形）＝**文件側佈局**；outbound-fills.tsv 的逐站填寫陳述（memcpy/暫存器寫）＝**機械側規格**。本表逐欄對位：欄位累進偏移 vs 寫事件 (offset,size)。註解多為**部分佈局**（早期輪已實證 1003 線體 205B 鏈含註解未載欄）且屬**舊版佈局**（legacy.md 跨版判讀：台版線體已演進）——「部分對位」非錯，是文件覆蓋度實情；「異位」（同偏移不同尺寸）才是真分歧旗。

## 對質發現

* **1003 同碼異欄組**：NexusCommon.h:134=strUserID→strUkey; PacketDef.h:172=strUkey→strUserID。
* **3006 同碼異欄組**：NexusCommon.h:167=ErrorCode; PacketDef.h:351=ErrorCode→RoomInfo。
* **3008 同碼異欄組**：NexusCommon.h:170=ErrorCode; PacketDef.h:352=ErrorCode→RoomInfo。
* **5001 同碼異欄組**：NexusCommon.h:212=strlen→strChat; PacketDef.h:188=strChat。
* **5002 同碼異欄組**：NexusCommon.h:213=strSenderID→strlen→strChat; PacketDef.h:361=strSenderID→strChat。
* **常數 MAX_GAMEID_LENGTH 雙定義**：14／128（條件編譯如 _ID128；本表取大值計算，小值變體下未對位不作否證）。
* **常數 MAX_LOGINID_LENGTH 雙定義**：14／128（條件編譯如 _ID128；本表取大值計算，小值變體下未對位不作否證）。

## 線體仲裁（R54 定案）

| 碼 | 性質 | 兩標頭 | 仲裁 |
| --- | --- | --- | --- |
| 1003 | 真反序 | NexusCommon.h:134=strUserID→strUkey；PacketDef.h:172=strUkey→strUserID | 線體仲裁：出站 fills 1640 站 cp15@70＋cp33@85＝szUserID[15]→szUKey[33] 連續（SUserIDInfo 序，FreeStyle.h:54903）——**NexusCommon 序勝、PacketDef 反序否證**；另註解引 MAX_UKEY_LENGTH=36 與線體 33B（MAX_USERKEY_LENGTH+1）不符。 |
| 5001 | 完整度分歧 | NexusCommon.h:212=strlen→strChat；PacketDef.h:188=strChat | 線體仲裁：sub_5E8D70 實碼＝[選配塊]→strlen(size_t)→strChat(v7+1)——**NexusCommon 全序勝、PacketDef 漏 strlen**（sub_69C790 站為2B 變體形）。 |
| 5002 | 完整度分歧 | NexusCommon.h:213=strSenderID→strlen→strChat；PacketDef.h:361=strSenderID→strChat | twin 仲裁（R28 sub_70C350↔sub_819DD0）＝15B 名→dword 長→變長文本——**NexusCommon 全序勝、PacketDef 漏 strlen**。 |
| 3008 | 完整度分歧 | NexusCommon.h:170=ErrorCode；PacketDef.h:352=ErrorCode→RoomInfo(char[sizeof(RoomInfo)])-에러가 있을땐 생략（有錯時省略） | 收方仲裁：sub_7083E0 讀 a2[0..3] 四 dword 且分支於 v48（＝ErrorCode形 0/1 分支）——ErrorCode 首欄兩說一致；後續 ≥3 dword 在線，PacketDef 條件式 RoomInfo 語義（錯時省略）與之相容、NexusCommon單欄為部分註；RoomInfo 全段有無屬錄包紅線不定論。 |

## 分佈（按碼×形狀）

| 判 | 數 |
| --- | --- |
| 不可驗-無寫事件 | 39 |
| 不可驗-無解析欄 | 6 |
| 未對位 | 3 |

## 逐碼對位（有寫事件的可解析欄組）

| ID | 註解欄（可解析序） | 對位 | 異位 | 寫事件 | 最佳站×同形數 | 判 |
| --- | --- | --- | --- | --- | --- | --- |
| 1003 | strUserID,strUkey | 0/2 | 0 | 6 | 343255×8 | 未對位 |
| 1023 | strUserID1,strUkey1,strUserID2,strUkey2 | 0/4 | 0 | 6 | 343265×8 | 未對位 |
| 4003 | strUserID,strChat | 0/2 | 0 | 1 | 588381×3 | 未對位 |

## 解碼側讀序（收方對質）

組裝 fill 對質對出站碼；收方碼以**分派 handler 的讀取事件**對質（memcpy 字面尺寸、_DWORD/_WORD 暫存器讀）。抽取**部分性**與生俱來（分支相依、輔助函中介讀不可見）——「尺素部分」非否證。尺素對位＝註解欄位尺寸是否見於讀取多重集；**NUL 約定**：字符欄註解尺多不含尾 NUL、線讀含 +1（如註解 32↔線 33），+1 視為對位。

| ID | 註解欄位尺寸 | handler 讀取尺素集 | 尺素對位 |
| --- | --- | --- | --- |
| 3002 | 4 | 2×3,4×15,17×1,33×1 | 尺素全對 |
| 3012 | 4,32,72,128 | 2×5,4×5,15×2,33×2 | 尺素部分 |

解碼側抽取覆蓋：73 碼（全分派表）；其中註解可對 2 碼——尺素全對 1、尺素部分 1。

* 對位＝（欄位累進偏移, 尺寸）恰有同 (offset,size) 寫事件；異位＝同偏移有寫但尺寸不同（分歧旗）。寫事件為機械可解析形（memcpy 字面偏移/尺寸、_DWORD/_WORD 暫存器寫）；變量偏移寫不計。同碼多形狀＝消息變體（如 1003 的 1080/1640 兩型）。
* 「不可驗-無寫事件」多為 S2C 收方碼——收方佈局屬解碼側分析（分派器讀序），與本表的組裝填寫側不同層；不作否證。
* 不可解析欄組（strChat、sizeof(RoomInfo)、UINT 系已解析）留白——紅線：不臆造。

### 8.6 3002 列表框架全解（R60 逐讀分配 map）

sub_709E00 全解析（L464683）＝**分支前導＋表頭對象鏈＋計數循環＋項內鏈**（逐讀分配目標實證）：

- **分支前導**（L464804/464831/464862）：v110/v111/v112＋this+572雙分支——條件性讀，寬 2–4 dword 浮動；
- **表頭對象鏈**（L464873–464899）：dw4(v109[0])@0、cp33(name)@4、cp17@37、dw4@54、**dw4 計數(v109[15])@58**、dw4@62、dw4@66、dw4@70、**byte1(v109[39]LO)@74**、dw4@78、dw4@82、dw4@86、w2@90、w2@92＝**對象鏈 91B**（byte 欄為 READ_* regex 舊漏——無 byte 讀規則）；
- **項內鏈**（L464901 for 迴圈內，逐讀實證）：dw4→v109[3i+20]、w2→v109[3i+21]、dw4→v109[3i+22]＝**每項線讀恰 10B**。172B「讀」係 **qmemcpy UI 內部轉移**（v109→v108 widget，`qmemcpy` 的 `memcpy(` 子串被舊 regex 誤中）——**非線讀**；172B 塊內容為 helper 介讀（紅線）。舊「每項 1,046B」說作廢。

計數欄＝L464881 實證（`v109[15] = *(_DWORD *)Src` 進 for 條件）——伺服器組包 [前導][表頭含計數][N×10B 項] 依此（server/src/roomlist.ts）。

### 8.7 3006/3008 房流結果體逐讀 map（R61）

- **3008 S2C_JOIN_ROOM_RESULT**（sub_7083E0@L463898）：dw v48@0、dw v49@4、dw v51@8、**dw ErrorCode(v50)@12**——前 if(v51==1∧v50==−1) 專路＋switch(−2/−5/−6/−20/−21/−31)＝錯誤 UI 字串族（T_MSG_MATCH_027/037/053、T_MSG_TOURNAMENT_014、T_MSG_MATCH_072）；success 路僅用 v48（0/1 模式）、v49（−1 哨兵/座位元組）、v51（旗）——**RoomInfo 全段無顯式讀（helper 介讀不可見）＝錄包紅線再證**。文件側「ErrorCode 首欄」被機械否證（實為第 4 dword）；
- **3006 S2C_CREATE_ROOM_RESULT**（sub_707E00@L463701）：dw v30@0（0/1 結果類）、dw v32@4、**dw ErrorCode(v31)@8**——switch(−20/−21/−31)＋v30==1&&v31==0 成功路。

兩碼皆**無通用前導**（1004 反證：sub_707910 的 v26=*a2 即 ErrorCode 首 dword）——各族體形逐碼獨立實證，不作跨碼推定。

### 8.8 20xx 頻道族零消費＋3004 用戶列實態（R62）

- **20xx 頻道族（2002/2004 等）在本 binary 分派全表零列**（dispatch-layers 1,113 列無 20xx 碼）——文件側（五標頭）存、機械側不消費：**此客戶端不收頻道路由**，伺服器不發（doc-only＝舊版/伺服器內部族，非疑慮）；
- **3004 S2C_L_USER_INFO**：sub_5FFB60 可見讀＝[dw 狀態碼]（switch 0–14 多模）＋1 dw；**UserInfo 段實證定位收窄**（R66）：sub_644670 為純 thunk（vtable 160 轉發），真解析在 **CInterfaceLayer_ClubLobby::sub_644C40**（L379768）——分支相依名段讀：cp33@0＋cp17@33（雙路）＋cp15@0/+1 形＋散 dw。全段佈局＝紅線（helper 介讀殘段）。
- **提取器三重嚴謹化上線**（R62）：①賦值方向檢（L348574 型 `*(_DWORD *)v = Src` 寫不再計讀）②運算元錨定（L348361 型 vtable 型轉 `(*(_DWORD *)v11 + N)` 不中）③`qmemcpy` 負後顧（UI 內部轉移不計）。讀序碼 110→83→**73** 嚴謹真子集；3004 [4,4,4]→None（其「讀」全為假陽性＋sizeof 非字面）、3002 26→20 事件（172B 六讀係 qmemcpy 誤歸——項實 10B）。

### 8.9 5001/5002 聊天雙體全形（R63 組裝＋收方實碼）

- **5001 C2S_CHAT**（組裝 sub_5E8D70@L336846）：dw src@0、**選配塊 15B@4**（a3≠null 時——memcpy(v9,a3,0xF)）＋dw strlen＋text(strlen+1 含 NUL)；無塊形跳過 15B。sub_C6E600(5001) 實送＝v8 起算全長。
- **5002 S2C_CHAT**（收方 sub_70C350@L465653，讀序 L465731–465746）：dw@0、byte@4、dw@5、**15B 名@9**、**dw strlen@24**、text@28（strcpy＋strlen+1 消進）——twin 摘要（15B 名→dword 長→變長文本）的前三欄補全；前 dw/byte/dw 槽＝行為級（語意留白）。

雙體佈局＝伺服器 chat.ts 直實裝（5001 解析雙形＋5002 組包全形）。

### 8.10 3012 用戶狀態雙形＋離房/離道實態（R64）

- **3012**（sub_70CD10@L466036）：首 dword v21 判形——**形1**（v21==1）＝cp33(name)@4＋dw4@37＋cp2@41＋5×(w2+cp2)@43（固定 5 迴圈，v24[i+28]/v22[1]+2i）＝**63B**；**形2**（v21==0/2）＝cp15@4＋cp4@19＝**23B**。v21 本體＝首 dw（memcpy(&v21,a2,4)@L466069）。
- **離道 3014 S2C_EXIT_CHANNEL_RESULT**：分派全表零列＝doc-only（同 20xx 族）——伺服器收 3013 清狀態、不發 3014；
- **離房 4002 S2C_EXIT_ROOM_RESULT**（sub_81AE40@L582256）：可見讀序零事件（helper 介讀）＝體佈局紅線；伺服器收 4001 清狀態、回 4002 空體（最小誠實形——佈局未證不臆造欄）。

### 8.11 4003/3012 邀請流全形（R65）

- **4003 C2S_INVITE_USER**（組裝 sub_825E40@L586902、站 L588377）：v406[19]→v407 緩衝間隔＝**體長 19B**——[dw kind@0（0/1/2，−1 哨兵不發）][15B 目標名@4]。語意側 strChat 欄未見於此形（部分佈局常態）。
- **3012 S2C_INVITE_USER**＝§8.10 雙形；**形2（kind 0/2）=[dw][15B 發送者][dw 房號]=23B** 與語意側 strSenderID+uRoomID 對齊——伺服器 invite.ts 取形2 為中繼體（形1 63B 富形槽位 generic 保留）。

### 8.12 8xxx 建角/刪角流全形（R67）

- **8036 C2S_CREATE_AVATAR_REQ**：直送 **5 長度變體**（4/20/24/34/73B——opcodes.md 送點長度集）；fills 雙形＝L393603 清潔塊（dw@51/55/59/63/67＋w@71＝22B@51）＋L393664 2B 步進「dw」（6/8/10/12/14＋w@16＝decompiler 擴寬偽影，實 5×16-bit 欄）。
- **8037 S2C_CREATE_AVATAR_RES**（收方 sub_665170@L393705）：dw subtype@0 分層——**case 2＝建角結果** [dw kind=2][dw result]（result 1＝成功 UI button_character_top_create、−N＝錯碼族 −1/−2/−3/−4/−5/−6/−7/−10/−11/−22/−110）；**case 1＝道具列** [dw×4][dw count][count×dw item-ID]（customize\item\i%4d.xml＝道具資源 ID——資產語意可設計）。
- **8038/8039 刪角**：8038 直送 15B；8039 收軌跡＝**3×dw**（4×3 淨——primary-receive.md L1058）。

### 8.13 8037 子型分層（R68 case-2 建角結果定案）

case-2 體＝**8B** [dw kind=2@0][dw result@4]——伺服器 avatar.ts 直取（成功 result=1、錯 −N）；case-1 道具列體（4dw+count+ID 迴圈）服務他子流。8037 全語意＝資產/道具域（i%4d.xml 資源碼錨——行為級可設計）。

### 8.14 32118 可靠送達回報端點（R69）

tcp.md L44 實證：`sub_C6E650 → sub_C72940`（L1108488–1108529）建 **18B 框＝8B 線頭＋10B 體 `2,4,4`**（u16 被回報 ID＋2×u32 引數）。949 處 C 文字呼叫皆見 32118 前綴 push——但**條件受控**：回報非逐送 ACK、可靠層內部仍紅線。伺服器做**端點**：計數入帳（server/src/reliable.ts）、不做中繼。

### 8.15 8054 建角特化全框＋8044/8052 軌跡（R70）

- **8054**（sub_668D90@L395191）：dw@0、dw@4、固定 12 迴圈 dw@8..55＝**56B**——逐項存 8B 步進陣列（this+220..316、+4 恆寫 100＝值/百比對，語意行為級）。
- **8044** 收軌跡雙 scope：Special1（sub_66A070）＝4×14+↻4；Special2（sub_6746A0）＝4×14,↻4,4×4,↻4,4×4——14dw 前綴固定、後段計數迴圈。
- **8052** 收軌跡（sub_668E70）＝2,4,↻4,↻23,↻4×3,↻2×7,↻1——混合迴圈組（w/dw/23B 塊/7×w/b1）；全框待逐讀 map（續行）。

### 8.16 8044-Special1/8052 全框逐讀 map（R71）

- **8044-Special1**（sub_66A070@L395583，`*a2==0` 守衛）：dw guard@0＋**13dw@4..55**（a2[1..13]→this[79..90]）＋固定 12 迴圈 dw@56..103＝**104B**——尾 12 值/百比對（+100 恆）與 8054 同型（8B/2dw 步進差）。
- **8052**（sub_668E70@L395213）：**[w2@0][dw count@2]**＋count×**54B 項**（dw＋cp23＋dw×3＋w2×7＋b1——↻ 集全吻合）。
- **8044-Special2**（sub_6746A0@L400109）：軌跡 4×14,↻4,4×4,↻4,4×4——雙 4dw 組＋雙迴圈尾，續行逐讀。

### 8.17 8044-Special2＝變體分派族（R72 修正定案）

- **8044-Special2**（sub_6746A0@L400110，522 行）非單框——首 dw `v136=*a2`（@0）**分派**各變體（同 8037 case 型）：v136∈{0,4}＝空；**v136==1**＝[3dw][dw n][n×dw 迴圈]（L400262-273）；else＝[dw v131][v131==11 時 2dw]（L400281-288）＋深分支（L400588 段：[13dw]＋`*((_WORD*)v64+236)==15` 物件態守衛→12×dw 值/百比尾——同 Special1 型）。
- **紅線**：8044-Special2 分派鍵＝**首 dw**；分支帧不可互換——引用必標變體（v136 值）。

### 8.18 房進階流 6017/6030 收方 map（R74）

- **6030**（sub_816B00@L580386，232 行）：**[dw count@0]**＋count×**項**：[15B 名][2b][4dw][dw][**14dw 迴圈**][5dw]＋[dw n][n×2dw 迴圈][dw]——14dw 裝備欄同 8036 型；n×2dw＝物品列。
- **6017**（sub_813C60@L579034，**1278 行**大 handler）分段 map 定案（R75）：A 主記錄＝[15B 名][2dw][2w][2b][7dw][dw n][n×dw 迴圈][4dw][17B][**6×dw 迴圈**][6dw]；B＝[**dw 變體鍵 1|2**]＋條件[2w][2dw]（守衛 v89+532==0）；C＝[15B][**10 迭圈**（型==5 時 6 迭）]。
- **12 碼族 dispatch**（L576630–576706）：6030→sub_816B00、6033→819BF0、6039→81B900、6041→81BAC0、6047→819600、6054→836CC0、6055→80EB90、6076→817690、6084→823BA0、6087→823C00、6090→80EF80、6122→83BDF0；6017→813C60（獨立分支）。

### 8.19 12 碼族逐個開圖（R79）

- **6033**（sub_819BF0@L581583，48 行）**全框定案**＝[dw@0][dw@4][跳 dw@8][dw@12][dw@16][dw@20]＝24B（a2[N] 索引讀——抽取器盲區補）；守衛 dw@0==1∧dw@4==0；dw@16＝UI 模鍵 0/1。
- **6039**（sub_81B900@L582513）＝[b1 變體鍵@0]＋helper 介讀體（紅線）；**6041**（sub_81BAC0@L582579）＝[b1 鍵@0≠0]＋分支讀；**6047**（sub_819600@L581399，184 行）＝10 迭圈段現——續行。
- **抽取器盲區三補**（永久）：bare `*a2`（BYTE* 形）＋`a2[N]` 索引＋`(this,a3,a4)` 簽名族實參形——6033 案驗證必用三形掃。
