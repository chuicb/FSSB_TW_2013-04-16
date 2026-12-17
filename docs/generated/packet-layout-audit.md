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
| 3002 | 4 | 2×3,4×15,17×1,33×1,172×6 | 尺素全對 |
| 3004 | 4 | 4×3 | 尺素全對 |
| 3012 | 4,32,72,128 | 2×6,4×5,15×2,33×4 | 尺素部分 |

解碼側抽取覆蓋：110 碼（全分派表）；其中註解可對 3 碼——尺素全對 2、尺素部分 1。

* 對位＝（欄位累進偏移, 尺寸）恰有同 (offset,size) 寫事件；異位＝同偏移有寫但尺寸不同（分歧旗）。寫事件為機械可解析形（memcpy 字面偏移/尺寸、_DWORD/_WORD 暫存器寫）；變量偏移寫不計。同碼多形狀＝消息變體（如 1003 的 1080/1640 兩型）。
* 「不可驗-無寫事件」多為 S2C 收方碼——收方佈局屬解碼側分析（分派器讀序），與本表的組裝填寫側不同層；不作否證。
* 不可解析欄組（strChat、sizeof(RoomInfo)、UINT 系已解析）留白——紅線：不臆造。

### 8.6 3002 列表框架全解（R60 逐讀分配 map）

sub_709E00 全解析（L464683）＝**分支前導＋表頭對象鏈＋計數循環＋項內鏈**（逐讀分配目標實證）：

- **分支前導**（L464804/464831/464862）：v110/v111/v112＋this+572雙分支——條件性讀，寬 2–4 dword 浮動；
- **表頭對象鏈**（L464873–464899）：dw4(v109[0])@0、cp33(name)@4、cp17@37、dw4@54、**dw4 計數(v109[15])@58**、dw4@62、dw4@66、dw4@70、**byte1(v109[39]LO)@74**、dw4@78、dw4@82、dw4@86、w2@90、w2@92＝**對象鏈 91B**（byte 欄為 READ_* regex 舊漏——無 byte 讀規則）；
- **項內鏈**（L464903–465268，`for (i < v109[15])`）：dw4、w2、dw4、cp172×4、dw4、cp172×2＝**每項 1,046B**。

計數欄＝L464881 實證（`v109[15] = *(_DWORD *)Src` 進 for 條件）——伺服器組包 [前導][表頭含計數][N×1,046B 項] 依此（server/src/roomlist.ts）。

### 8.7 3006/3008 房流結果體逐讀 map（R61）

- **3008 S2C_JOIN_ROOM_RESULT**（sub_7083E0@L463898）：dw v48@0、dw v49@4、dw v51@8、**dw ErrorCode(v50)@12**——前 if(v51==1∧v50==−1) 專路＋switch(−2/−5/−6/−20/−21/−31)＝錯誤 UI 字串族（T_MSG_MATCH_027/037/053、T_MSG_TOURNAMENT_014、T_MSG_MATCH_072）；success 路僅用 v48（0/1 模式）、v49（−1 哨兵/座位元組）、v51（旗）——**RoomInfo 全段無顯式讀（helper 介讀不可見）＝錄包紅線再證**。文件側「ErrorCode 首欄」被機械否證（實為第 4 dword）；
- **3006 S2C_CREATE_ROOM_RESULT**（sub_707E00@L463701）：dw v30@0（0/1 結果類）、dw v32@4、**dw ErrorCode(v31)@8**——switch(−20/−21/−31)＋v30==1&&v31==0 成功路。

兩碼皆**無通用前導**（1004 反證：sub_707910 的 v26=*a2 即 ErrorCode 首 dword）——各族體形逐碼獨立實證，不作跨碼推定。
