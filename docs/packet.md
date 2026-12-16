# Packet：從 8-byte 框到線上位元組

[總覽](../README.md) · [TCP 讀法](tcp.md) · [線上格式與金鑰](generated/packet-wire.md) · [主線按 ID 查](generated/opcodes.md) · [語意統合表](generated/packet-semantics.md) · [場上訊息](peer.md) · [流程實例](flows.md)

**查詢先選層：編碼前的框、TCP 線上位元組、UDP 線上位元組。** 同一個 ID 在三層長得完全不同；「封包」一詞在本 repo 依上下文分別指 `PacketDef.h` 的欄位定義、`C72AF0` 的 8-byte 框、或 coder 輸出的線上位元組。本文把三層接起來；逐 ID 的收發證據在 [opcodes.md](generated/opcodes.md)，欄位定義對讀在 [PacketDef.h 對讀](#4-packetdefh-對讀)；**舊名 × 線上證據 × Asset 文案的語意統合**（489 命名、100 欄位註解、交叉狀態）在 [packet-semantics.md](generated/packet-semantics.md)；**消息 × Asset 目錄交叉**（資產域鍵×碼、雙源強綁、資產型欄位）在 [packet-asset.md](generated/packet-asset.md)；**欄位佈局 × 機械規格對質**（異欄序/雙值常數發現）在 [packet-layout-audit.md](generated/packet-layout-audit.md)。

## 1. 三層模型

| 層 | 形狀 | 誰看得到 | 證據 |
|---|---|---|---|
| 欄位/組裝 | `B_BUF_*`、`B_P2P_*` 逐欄 memcpy | 畫面與場上邏輯 | `old_sourcefile/PacketDef.h` |
| 編碼前的框 | 8-byte：`[0..3]` 零、`[4..5]` ID、`[6..7]` body 長、`[8..]` body | `C72AF0`/`C72330` 與 coder 之間 | [tcp.md §1](tcp.md#8-bytes-是編碼前的封裝不保證是線上明文) |
| TCP 線上 | 8-byte 亂序標頭（4 個 tag 位元組）＋逐塊 XOR body | socket 對端 | [packet-wire.md](generated/packet-wire.md) |
| UDP 線上 | 20-byte 固定欄位逐欄 XOR＋同規則 body | P2P socket 對端 | [packet-wire.md](generated/packet-wire.md) · [udp-client.md](generated/udp-client.md) |

一次 `recv` 不是一個應用訊息：接收端先在 0x8000 環狀緩衝掃框長（`C78660`），跨尾端複製後才交給上層。編碼前的框是**記憶體形狀**，不是線上明文——線上是 coder 的輸出。

## 2. TCP 線上層（摘要）

完整置換表、金鑰公式與每包演化見 [packet-wire.md](generated/packet-wire.md)。要點：

* **兩個置換。** 送出（client→server）與接收（server→client）的 8-byte 亂序**不同**；兩流都把 `len.hi` 放 wire[4]、`tag[3]` 放 wire[5]，其餘各走各位。`cmd`、`len` 先與本流 2-byte 鑰 XOR。
* **金鑰一對。** 握手 `11` 的 body `+3`、`+7` 兩段 4 bytes（little-endian DWORD）各 XOR 寫死掩碼 `0x453AB2F9`/`0x177EEA12`（`sub_5C8D60` 兩常數）後才是 `skey`、`ckey`，`cs_key = c_key ^ s_key`；c 流四鑰出自 `cs_key ^ 0xAAAAAAAA`、s 流出自 `cs_key ^ 0x55555555`，shifts 由 `C73070` 的常數存入還原（`Encryption.h` 已佚失）。
* **計數與 tag。** 每包先加一再 `tag = 計數 ^ cs_key`；c 流計數起點 `(cs_key & 0xfff) ^ 0xccc`，s 流 `cs_key & 0xfff`。驗不過即斷線並寫 `LogOut_CheckTag_Failed.log`。
* **每包演化。** 四把流鑰 `+= inc++`（c 流 inc 初值 5/1/9/1023，s 流 31/12/3/11），收發同步；**漏收一包即永久失步**。沒有實機樣本可驗重連行為。
* **握手在明碼。** `10`（空）、`11`（≥16 B 鑰料）、`12`（空）三包走未啟用的 coder：收端收到 `11` 後才 `SetDecrypt`，送 `12` 後才 `SetEncrypt`。見 [tcp.md §1 狀態順序](tcp.md#8-bytes-是編碼前的封裝不保證是線上明文)。

## 3. UDP 與場上

`CUDPPacketCoder` **不亂序**：20-byte 頭固定欄位（CertCode、Command、PacketType、PacketID、SendTime、PeerID、DelaySimulateTime、DataLength）逐欄 XOR，body 規則同 TCP 但用 m_Key1..4 且**不演化**。金鑰寫死：`m_KeySrc0 = 28109`、`m_KeySrc1 = 17459`，shifts 與 c 流相同——原始碼裡那句韓文「之後再改 key」的 TODO 從未執行。[場上訊息](peer.md)的 C2H/H2C 編號（`PacketDef.h` 的 1000–1060、1200–1201、2001）走這條；[CUDPClient 的可靠層](generated/udp-client.md)另審：`Send_DPM` 雙包法（前包隨本包同批再送、PacketID 1..65534 去重、0 號不處理、只客戶端→Host）＋可靠/不可靠兩條送徑（`InSendQueue` 排隊重傳 vs 直送）；重傳計時與 Ack 格式在佚失的 `CReliableSender`，**不可還原**。

## 4. PacketDef.h 對讀

`old_sourcefile/PacketDef.h` 是 2003–2006 的**兩套**定義疊在一起：

1. **場上**：`C2H_CHARACTER_*`（1001 傳球、1003/1004 傳出/接球、1007 出手、1008 火鍋、1011 搶板、1016/1017 補籃、1018 空接…）與 `H2C_*`、`C2H_BALL_*`。這些編號就是 [deny](deny.md)、[alley](alley.md) 各篇讀到的 1007/1008/1016/1011。
2. **大廳/房間**：`C2S_*`/`S2C_*`（1003 驗證、3001–3007 房、4001/4005 退、5001 聊天、6006–6159 商店/技能/排行、6022–6058 就緒與開賽、7064–7103 結算、8036 建角…）。與 [opcodes.md](generated/opcodes.md) 的主線 ID 索引可逐步對照；`B_BUF_*`/`B_PACKET_*` 的巨集給出欄位序（值為 little-endian memcpy、字串以 `\0` 結尾）。

同一數字在兩套定義都出現時（如 1003 既是場上 PASSOUT 又是大廳 USERCERT），**按連線與方向分辨**，不按數字——這是 [tcp.md 開頭](tcp.md)的第一條讀法。

body 的**型別層**在 [FS*Common 結構與常數](generated/fs-common.md)（`fs_common.py`）：42 個結構（packed 寬度逐一可算）、認證長度常數、位置/模式代碼，以及寫死的 `GAMEKEY "A187FC0631150D53"`——受審版有 13 處同一字面值的 `strcpy`，兩版常數逐字相同。[42 個無複製軌跡的收端 ID](generated/receive-gaps.md)對讀後 8 個有 PacketDef 名、34 個無名；**ID↔結構的對應在佚失的組包 .cpp，不可還原**。

## 5. 對讀與限制

* `old_sourcefile/CTCPPacketCoder.cpp` 與受審版互為**鏡像**：它是連線另一端的實作，`EncodePacket` 的亂序恰好是受審版 `DecodePacket` 的反函數。欄位命名對調（那邊的 `s_tag`＝這邊的送出計數），不能照名字對號入座。
* 全部為靜態證據：沒有實機封包樣本，不證明伺服器版本、計數在重連後的續用、UDP 重傳計時/Ack 格式（`CReliableSender` 等依賴檔佚失）或 `Encryption.h` 其餘常數的用途。本文檔**不是連線器**，也不提供繞過認證的方法。
