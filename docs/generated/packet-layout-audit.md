# 標頭欄位佈局 × 機械填寫規格 對質

[語意統合](packet-semantics.md) · [出站 body](outbound-bodies.tsv) · [出站 fills](outbound-fills.tsv) · [Asset 交叉](packet-asset.md) · [總樞紐](../packet.md)

五標頭定義行內的欄位註解（name(type) 形）＝**文件側佈局**；outbound-fills.tsv 的逐站填寫陳述（memcpy/暫存器寫）＝**機械側規格**。本表逐欄對位：欄位累進偏移 vs 寫事件 (offset,size)。註解多為**部分佈局**（早期輪已實證 1003 線體 205B 鏈含註解未載欄）且屬**舊版佈局**（legacy.md 跨版判讀：台版線體已演進）——「部分對位」非錯，是文件覆蓋度實情；「異位」（同偏移不同尺寸）才是真分歧旗。

## 對質發現

* **1003 同碼異欄序**：NexusCommon.h:134=strUserID→strUkey; PacketDef.h:172=strUkey→strUserID（兩標頭文件相反序；台版線體為仲裁，兩說並存不代全）。
* **3006 同碼異欄序**：NexusCommon.h:167=ErrorCode; PacketDef.h:351=ErrorCode→RoomInfo（兩標頭文件相反序；台版線體為仲裁，兩說並存不代全）。
* **3008 同碼異欄序**：NexusCommon.h:170=ErrorCode; PacketDef.h:352=ErrorCode→RoomInfo（兩標頭文件相反序；台版線體為仲裁，兩說並存不代全）。
* **5001 同碼異欄序**：NexusCommon.h:212=strlen→strChat; PacketDef.h:188=strChat（兩標頭文件相反序；台版線體為仲裁，兩說並存不代全）。
* **5002 同碼異欄序**：NexusCommon.h:213=strSenderID→strlen→strChat; PacketDef.h:361=strSenderID→strChat（兩標頭文件相反序；台版線體為仲裁，兩說並存不代全）。
* **常數 MAX_GAMEID_LENGTH 雙定義**：14／128（條件編譯如 _ID128；本表取大值計算，小值變體下未對位不作否證）。
* **常數 MAX_LOGINID_LENGTH 雙定義**：14／128（條件編譯如 _ID128；本表取大值計算，小值變體下未對位不作否證）。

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

* 對位＝（欄位累進偏移, 尺寸）恰有同 (offset,size) 寫事件；異位＝同偏移有寫但尺寸不同（分歧旗）。寫事件為機械可解析形（memcpy 字面偏移/尺寸、_DWORD/_WORD 暫存器寫）；變量偏移寫不計。同碼多形狀＝消息變體（如 1003 的 1080/1640 兩型）。
* 「不可驗-無寫事件」多為 S2C 收方碼——收方佈局屬解碼側分析（分派器讀序），與本表的組裝填寫側不同層；不作否證。
* 不可解析欄組（strChat、sizeof(RoomInfo)、UINT 系已解析）留白——紅線：不臆造。
