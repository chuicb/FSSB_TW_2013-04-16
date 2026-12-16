# CUDPClient：UDP 可靠層與 DPM 雙包法

[Packet 三層](../packet.md) · [UDP 線上格式](packet-wire.md) · [打洞與 Peer](../peer.md) · [工具](../../tools/audit/udp_client.py)

`old_sourcefile/CUDPClient.h/.cpp`（cp949，SHA 鎖定）是[20-byte UDP 頭](packet-wire.md)那一層**連線另一端**的連線器。
受審版 `FreeStyleU_DEVM.exe.c` 沒有 `SendDPMTo`／`GetBaseRTO` 等符號——本頁證據全部來自 `old_sourcefile`，
依賴檔 `Packet.h`、`CReceiver.h`、`CReliableSender.h`、`CPeerMap`、`CListBuffer`、`CLurkerTimer` **未隨附**，
因此重傳計時、Ack 格式與 datagram 排列不可還原；下列每句都可回查原檔。

## 送出的三條路


| 入口 | 用途 | 行為 |
| --- | --- | --- |
| `SendTo(…, bIsReliable)` | 對任意地址 | 可靠 → `InSendQueue` 排隊重傳；不可靠 → `SendTo` 直送 |
| `Send(…, bIsReliable)` | 對 Server（`PEERID_SERVER`） | 先寫 From＝`m_usPeerID`、To＝`PEERID_SERVER`，再走同上兩路 |
| `Send_DPM(…)` | **只由客戶端送向 Host** | 雙包法（下節），每包帶遞增 PacketID |

回傳值：`0`＝送出/入列、`-1`＝送端失敗、`-2`＝peer map 無對端。`Connect(szIPAddr, usPort)` 以 999-byte 緩衝組
`PACKET_TYPE_CONN` 包直送對端（不可靠）。

## DPM：Double Packet Method

`Send_DPM` 每次把**前一包**（`m_DPMPacketComposer`）與**本包**一起交給 `SendDPMTo`；成功才把本包存為新的「前一包」。
於是每個包都隨後一包再送一次；收端按 PacketID 去重（0 號只備好、**不處理**，Initialize 時預建）。ID 由
`GenDPMPacketID()` 遞增：`1 → 65534 → 1` 迴圈，**永遠不用 0 號當資料包**。

```text
send(pkt1) → (pkt0, pkt1)    ← pkt0 為保留號，不處理
send(pkt2) → (pkt1, pkt2)
send(pkt3) → (pkt2, pkt3)
send(pkt4) → (pkt3, pkt4)    ← 每包都留有兩次傳輸機會
```

性質（`test_packet.py` 的 DPMModel 測試以 ID 運算驗證）：任一次傳送全失＝零損包；**連續兩次全失**才會掉
當中那包；去重以首次見到的 ID 為準。兩包在同一 datagram 或兩個 datagram 由 `SendDPMTo` 決定——實作在
佚失檔，**不可還原**；能說的只是「前包隨本包同批送出」。

## PacketType 詞彙


| 值 | 出處 | 含義 |
| --- | --- | --- |
| Normal | CUDPPacketCoder.h/.cpp | 不可靠直送的包（PacketType 欄寫入值） |
| Reliable | CUDPPacketCoder.h/.cpp | 入 InSendQueue 排隊重傳 |
| Ack | CUDPPacketCoder.h/.cpp | 確認包（回路在 CReliableSender，佚失） |
| DPM | CUDPClient.cpp | PACKET_TYPE_DPM：雙包法的重複包 |
| CONN | CUDPClient.cpp | PACKET_TYPE_CONN：Connect 時的握手包 |

數值**未知**：`PACKET_TYPE_*` 定義在佚失的 `Packet.h`。[20-byte 頭](packet-wire.md#udp20-byte-頭固定金鑰)的
`PacketType`（+6）與 `PacketID`（+8）同 ^`m_Key2`；`PacketID` 就是 DPM 的遞增序號。

## Peer 模型與系統佇列

* PeerID 空間：`PEERID_INVALID`（初始）、`PEERID_SERVER`、`PEERID_CLIENT`（可指派的下限）——`SetPeerID` 對
  `< PEERID_CLIENT` 一律拒絕，指派後同時登錄 peer map 的 Server 地址。
* `_PEER_INFO`＝`{ usPeerID, PeerAddress }`；`InsertPeer/DeletePeer/GetPeerAddr` 管理。
* 系統包走 `m_pSysBuffer`（`GetSysPacket`），與 `GetPacket` 的遊戲包分流；`GetPacket` 可注入
  `m_dwDelaySimulateTime` 模擬延遲。`GetRoundTripTime()`＝`GetBaseRTO()`。

## 限制

* 只讀 4 份存活檔案；`CPacketComposer`/`CPacketDecomposer` 的組包細節在佚失的 `Packet.h`。
* `CReliableSender` 的重傳間隔、Ack 負載、逾時放棄條件、DPM 收端去重的實作都不在。
* 受審版無對應符號，本頁不把 `old_sourcefile` 行為套到臺版客戶端；20-byte XOR 層才兩版互為鏡像。
* 「雙包」的線上排列（同 datagram 或分送）不可還原；本頁只斷言同批送出與 ID 去重的帳。
