# 缺檔結構殘跡掃描：復原等級全表

`old_sourcefile/` 隨附 14 個檔；`Packet.h`、`CReceiver.h`、`CReliableSender.h`、`CPeerMap`、`CListBuffer`、`CLurkerTimer` 等未隨附。本篇彙整這些缺檔在 `FreeStyleU_DEVM.exe.c`（IDA 反編譯）與 `old_sourcefile/FreeStyle.h`（型別庫 dump）中的**全部殘跡**，按復原等級分四級。紅線不變：**ID↔結構映射不可還原、常數值不猜**。

## 復原等級總表

| 結構 | 等級 | 來源 |
|---|---|---|
| `CPacketComposer`（0x4008） | **全復原** | FreeStyle.h L38793 |
| `CPacketDecomposer`（0x4038） | **全復原** | FreeStyle.h L4834 |
| `_PEER_INFO`（0x44） | **全復原** | FreeStyle.h L53344 |
| `CLurkerTimer`（0x18） | **二進位復原** | .c L1109295–1109380＋使用點 |
| `CListBuffer` | 僅介面（呼叫點推得） | CTCPClient.cpp |
| `CReliableSender` | 僅介面 | CUDPClient.cpp |
| `CPeerMap` | 僅介面 | CUDPClient.cpp |
| `CReceiver` | 僅介面 | CUDPClient.cpp |
| `PACKET_TYPE_*`／`PEERID_*` | 僅名（值不可還原） | 舊檔使用點 |
| 以上五類的名字在 .c | **零殘跡** | 全檔 grep 0 處 |

## CPacketComposer / CPacketDecomposer（UDP 封包線格式鐵證）

兩類的 Set/Get 方法群即 UDP 頭欄位表——**PacketType、PacketID、SendTime、FromPeerID、ToPeerID、DelaySimulateTime**（Composer 另有 Initialize(USHORT)、Add×14 型別、AddZero、Finalize、GetTail/DataAdded）。落地欄位：

| Composer 欄 | 位 | Decomposer 欄 | 位 |
|---|---|---|---|
| `m_PacketBuffer[16384]` | +0x4 | 同 | +0x4 |
| `m_usPacketSize` | +0x4004 | `m_uiCurrentReadPosition` | +0x4004 |
| `m_usPacketID` | +0x4006 | `m_dwPacketSize` | +0x4008 |
| | | `m_usContentSize` | +0x400C |
| | | `m_usPacketNum` | +0x400E |
| | | `m_usPacketType` | +0x4010 |
| | | `m_usPacketID` | +0x4012 |
| | | `m_usFromPeerID` | +0x4014 |
| | | `m_usToPeerID` | +0x4016 |
| | | `m_usDelaySimulateTime` | +0x4018 |
| | | `m_dwSendTime` | +0x401C |
| | | `m_bIsValid`／`m_bIsBindWSABuf` | +0x4020／+0x4024 |
| | | `m_FromAddr`（sockaddr_in） | +0x4028 |

Decomposer 多出的 `m_usContentSize`／`m_usPacketNum`／`m_dwSendTime` 落地欄對應收端從緩衝解析出的頭欄；`CheckValidPacket`／`BindBufferToWSABuf(_WSABUF*)`（len+buf 8B）／`Read`×7 型別／`SeekToBegin` 是收端讀取 API。Decomposer 的 Id=220/221 兩份定義相同（型別庫重複），Composer 同（Id=1891/1892）。

## _PEER_INFO（peer 狀態 0x44）

```c
struct _PEER_INFO {              // Size=0x44
  unsigned short usPeerID;                  // +0x00
  struct sockaddr_in PeerAddress;           // +0x04（16B）
  unsigned short usLatestPacketID;          // +0x14
  unsigned long dwLatestReliablePacketTime; // +0x18
  unsigned short usLatestDPMPacketID;       // +0x1C
  unsigned short usaLostDPMPacketID[10];    // +0x1E（DPM 失包表 10 格）
  int bIsReliableSend;                      // +0x34
  int bIsAckReceived;                       // +0x38
  int bIsRetransmited;                      // +0x3C（原文拼寫）
  unsigned long dwCurRTT;                   // +0x40
  void ResetPeerParam();
  void SetPeerAddress(struct sockaddr_in);
};
```

DPM（可靠層失包追蹤）以 `usLatestDPMPacketID`＋`usaLostDPMPacketID[10]` 實作；RTT 追蹤在 `dwCurRTT`。

## CLurkerTimer（0x18 高解析毫秒計時器，二進位復原）

```c
// +0x00 vtable（@0x10C2470，唯一槽＝deleting dtor sub_C744D0）
// +0x08 mode：0=QueryPerformanceCounter、1=GetTickCount 備援、−1=未初始化
// +0x0C enabled
// +0x10 LARGE_INTEGER Frequency
```

- ctor `sub_C74390`：vtable、mode=−1、enabled=0
- init `sub_C743E0`：enabled=1；`QueryPerformanceFrequency` 成功→mode=0 並存頻率，失敗→mode=1
- get_ms `sub_C74440`：mode≠0→`GetTickCount()`；否則 `1000×QPC/Frequency`
- 單例 `dword_11FAA64`：`sub_C6E9B0` 建（0=ok／−1=配置失敗／−2=計時失敗／−3=重複初始化）、`sub_C6EA60` 毀（唯一被呼叫點 L1105469，模組清理）
- **init 與 get_ms 在本 .c 零呼叫點**（`sub_C6EAB0`＝get_ms 外殼亦無呼叫者）——實際消費在編譯碼外，不推測

## 介面殘片（呼叫點推得，定義不可還原）

| 類 | 可證方法（呼叫點） | 歸屬 |
|---|---|---|
| `CListBuffer` | `GetAndRmoveListHead(out)`（原文錯字 Rmove）、`PushList(el)` | CTCPClient `m_pSysBuffer` |
| `CReliableSender` | `Init(sock, peerMap, timeStamp, sysBuffer)`、`InSendQueue(composer, addr)`、`SendTo(composer, addr)`、`SendDPMTo(dpm, composer, addr)`、`GetBaseRTO()`；**衍生自 `CSender`**（CReceiver::Init 有 `(CSender*)` cast） | CUDPClient `m_pReliableSender` |
| `CPeerMap` | `FindObj(id)→_PEER_INFO*`、`AddObj(id, info)`、`RemoveObj(id)` | CUDPClient `m_pPeerMap` |
| `CReceiver` | `Init(sock, peerMap, (CSender*)reliable, reliable, timeStamp, NULL, this)`（7 參）、`GetPacket(decomposer, delay)`、`SetPeerID(id)` | CUDPClient `m_pReceiver` |

## Packet.h 常數名（值不可還原）

舊檔使用點可證的**名**：`PACKET_TYPE_CONN`、`PACKET_TYPE_DISCONN`、`PACKET_TYPE_SYSTEM`（註解中）、`PACKET_TYPE_DPM`、`PEERID_INVALID`、`PEERID_SERVER`、`PEERID_CLIENT`。語意線索：`usPeerID < PEERID_CLIENT` 即非法（CUDPClient.cpp:270）——`PEERID_CLIENT` 是合法 peer ID 下界。**其值在缺檔 Packet.h，不猜**（見 `docs/generated/legacy-ids.md` 的既有紅線）。

## 結論

- 線格式層（Composer/Decomposer/`_PEER_INFO`）已可支撐伺服器側 UDP 實作的結構設計
- 可靠層四類（CListBuffer/CReliableSender/CPeerMap/CReceiver）只有介面輪廓；行為（重排序、重傳、RTO 計算）不可從現存材料還原
- opcode↔常數名映射仍然缺失（PACKET_TYPE_*/PEERID_* 值不可還原）——維持「不臆造」紅線

## 與 UDP 20-byte 頭對質（結構↔線格式閉環）

把復原的 Composer/Decomposer 欄位與 `CUDPPacketCoder.cpp` 的實測 20-byte 頭（見[packet-wire.md](generated/packet-wire.md#udp20-byte-頭固定金鑰)）逐欄對照：

| 線上欄（+off 寬） | CUDPPacketCoder | CPacketDecomposer | CPacketComposer | 對質 |
|---|---|---|---|---|
| +0, 4B | CertCode（^k4） | （`CheckValidPacket` 驗後不留） | （缺檔寫 `PACKET_CERT_CODE`） | 一致 |
| +4, 2B | Command（^k2） | `m_usPacketNum` | `Initialize(USHORT)`＝`sub_C6F480` 真身（+5 word 寫碼、+7 長度 Finalize 回填、+16388 游標=5） | **異名定案同欄**（三源：CTCPClient.cpp L136 `m_TCPReadBuffer[4]` 讀點、FreeStyle.h `m_usPacketNum@+0x400e` 欄名、`ProcessCoderPacket(usPacketNum, …)` 分派實證） |
| +6, 2B | PacketType（^k2） | `m_usPacketType` | `SetPacketType` | ✓ |
| +8, 2B | PacketID（^k2） | `m_usPacketID` | `SetPacketID` | ✓ |
| +10, 4B | SendTime（^k4） | `m_dwSendTime` | `SetSendTime` | ✓ |
| +14, 2B | PeerID（^k2） | `m_usFromPeerID` | `SetFromPeerID` | ✓ |
| （無） | – | `m_usToPeerID` | `SetToPeerID` | **不上線** |
| +16, 2B | DelaySimulateTime（^k2） | `m_usDelaySimulateTime` | `SetDelaySimulateTime` | ✓ |
| +18, 2B | DataLength（^k2） | `m_usContentSize`/`m_dwPacketSize` | `DataAdded`/`GetPacketSize` | ✓ |

三個要點：

1. **ToPeerID 不上線。** 20-byte 頭只有一個 `PeerID`（＝From，發送者身份）；`CUDPPacketCoder.cpp`/`.h` 全文零處提及 ToPeerID。收端的 `m_usToPeerID` 是語境補值（本機 PeerID），發端的 `SetToPeerID(PEERID_SERVER)` 不進線格式——**可靠層的「只客戶端→Host」在結構層就註定**。
2. **Command↔`m_usPacketNum` 異名同欄（定案）。** 線上 +4「Command」是 Decomposer 的 `m_usPacketNum`；寫入端真身＝`CPacketComposer::possible_ctor_or_dtor_0 → sub_C6F480`（`*(WORD*)(this+5) = a2` 寫消息碼、+7 長度 Finalize 回填、+16388 游標=5），呼叫點帶碼實證（6620/6621/6622/6632/6633 系）。`PACKET_CERT_CODE`/`usCommand` 在 `CUDPPacketCoder.cpp` 僅存於**註解掉的** Initialize 塊。
3. **UDP 置換是死碼。** `EncodePacket` 的 8-byte shuffle（`pBuffer[0]=pBuffer[5]`…）整塊在 `/* */` 內——UDP 線上**無置換**（對照 TCP 8-byte 框兩向置換）；[packet-wire.md](generated/packet-wire.md#udp20-byte-頭固定金鑰)「不亂序」之說有死碼佐證。

金鑰鏈同源復原（`CUDPPacketCoder.h` `GenKey`）：`m_KeySrc0=28109`、`m_KeySrc1=17459` → `m_Tag = (28109^17459) ^ 0xAAAAAAAA` → `m_Key1..4` 由 m_Tag 移位截取——與受審版實測 k1=0x1A、k2=0x5541、k3=0x55、k4=0x541AA000、m_Tag=0xAAAA8354 吻合（`packet_wire.py` round-trip）。

## 與 TCP 8-byte 框對質（雙向鏡像逐位元閉環）

TCP 框只有**三欄**（對照 UDP 20 B 八欄）：`Seq/Tag 4B`、`Command 2B`、`Length 2B`。`CTCPPacketCoder.cpp` 與受審版 `packet_wire.py` 的鏡像可落到**逐位元**：

| 對照 | 結果 |
|---|---|
| `.cpp DecodePacket` ↔ `encode_c`（c-stream） | **互為反函數**：tag→wire[0,3,2,5]、cmd→[1,6]、len→[7,4] |
| `.cpp EncodePacket` ↔ `encode_s`（s-stream） | **逐位元一致**：wire＝`[cmd1, tag2, len0, tag0, len1, tag3, cmd0, tag1]` |
| `.h GenTag/CheckTag` ↔ R4 實測 | `tag = cs_key ^ (++s_tag)`、`CheckTag = (++c_tag == Tag ^ cs_key)`——同源 |

即 `CTCPPacketCoder.cpp` 是**伺服器側 coder**（解 c 編 s）；兩向各有自己的 8-byte 亂序（c: tag 位 0,2,3,5；s: tag 位 1,3,5,7）。

**Command＝遊戲 opcode。** `CTCPClient::Send(usPacketNum, sBufLen, pBuffer)` 直填框：`+0..3` 恆 0（s-shuffle 下被棄、由 GenTag 的 tag 位元取代）、`+4..5 = usPacketNum`（＝1003 等 opcode）、`+6..7 = sBufLen`、`+8.. = body`，然後 `m_PacketCoder.EncodePacket`。對照 UDP：opcode **不在頭**（頭 +4「Command」是收端 `m_usPacketNum` 的序號欄）。

**CPacketComposer 兩棲。** TCP 系統訊息：`CPacketComposer(0)`（ctor 參數＝Command）→`SetPacketType(PACKET_TYPE_DISCONN)`→`InsertSysBuff`→`Finalize`→`GetPacketBuffer/GetPacketSize`→`CListBuffer` 佇列→`EncodePacket`；UDP 主體：`CUDPClient` 的 `m_PacketComposer`/`m_DPMPacketComposer`。遊戲訊息走 `Send` 直填框、系統訊息走 Composer——兩條路徑同交 `EncodePacket` 上線。

邊界注記：`old_sourcefile` 是**舊版**——其 `CTCPClient::Send` 把框交給 s-shuffle 的 `EncodePacket`，而受審版客戶端走 c-shuffle（`encode_c`）；「互為鏡像」的版本差異就落在此處，不推測舊版伺服端的解法。

## 金鑰生命週期對質（Encryption.h 缺檔值全落定）

`CTCPPacketCoder.h` 的 `GenKey`/`GenClientKey` 公式與受審版 `packet_wire.py` 初始化**同式**，缺檔 `Encryption.h`（VARSET 常數檔）的符號值由二進位 `C73070` 常數區（`packet_wire.py` +152/+164/+176…）逐一落定：

| .h 符號 | 公式 | 落定值 | 備註 |
|---|---|---|---|
| `s1` | GenKey 的 `s_key ^ s1` | **1942215** | C73070 +152 |
| `s3n`/`s4n` | `(key << s3n) \| (key >> s4n)` | **25／7**（25+7=32） | ≡ `ROTR32(x, 7)`——與受審版同值等價 |
| `c_shift1..5` | `c1..c4` 自 `c_tag`/`c_key` | **5／9／17／11／21** | `c_tag = cs_key ^ 0xAAAAAAAA` |
| `s_shift1..5` | `s1..s4` 自 `s_tag`/`s_key` | **3／7／2／27／5** | `s_tag = cs_key ^ 0x55555555` |
| `c1_inc..c4_inc` | `key += inc++` | **5／1／9／1023** | 每包演進、inc 亦自增 |
| `s1_inc..s4_inc` | 同 | **31／12／3／11** | |

全鏈（.h 語序）：`cs_key = c_key ^ s_key` → 兩 tag 種子（`^0xAAAAAAAA`／`^0x55555555`）→ 依 shifts 取 8 組流鑰 → tag 計數器 `s_tag = cs_key & 0xFFF`、`c_tag = s_tag ^ 0xCCC`（12-bit 起算）→ 每包 `tag = cs_key ^ (++s_tag)`、`CheckTag = (++c_tag == Tag ^ cs_key)`。受審版 `packet_wire.py` 的 `c_init`/`s_init` 與流鑰推導逐項同式——**舊版公式＝受審版實作，常數值由二進位補全**。

**唯一版本差異在種子來源**：舊版 `GenKey`/`GenClientKey` 用 `rand()` 各自生成 `s_key`/`c_key`（交換機制不在此二檔）；受審版握手（`usPacketNum==11`）由 body 攜帶兩把鍵（`skey=body[3..6]^0x453AB2F9`、`ckey=body[7..10]^0x177EEA12`），客戶端回 `12` 後 `m_bEncrypt` 開啟。掩碼常數無舊版對應物，屬受審版專有。

## 收官：Packet 主攻殘餘缺口盤點（R1–R20）

**已收官**：TCP/UDP 雙向線編碼（含 8-byte 框鏡像逐位元、20-byte 頭八欄）、握手與金鑰生命週期（Encryption.h 值全落定）、Composer/Decomposer/`_PEER_INFO`/CLurkerTimer 結構、6017（含 case-1 全佈局 15 命名欄）、6030（尾段＋同系列隊旗）、6835（三副本）、6896（性別補償＋type-2 雙寫）、8065/8066（四副本）/8070 機制、觀戰鏈與 session 語境。

**R20 收件**：①`sub_5A5F90`＝**入場結構重置器**（~170B：33B＋17B＋72B 塊清零、dword41=−1 哨兵），與 `sub_709E00` case 1/2 的逐欄 wire 填入（4B+33B+17B+4d…）對號——reset-before-parse 閉環（R8「4010 scratch」標籤有誤，實屬 Lobby 側入場解析）；②`8070` 的 `vtable+160`＝widget 操作（mode=2、8KB workspace、0），scratch 由 widget 消費、handler 之後零觸用。

**證據完整性審計（2026-12-14，R23）**：全 docs/tools 抽驗歷史行號錨（sub_582490@L282362、sub_5A5F90@L300620、sub_709E00@L464683、sub_B0E380@L931385、sub_5FDE70@L347481、sub_8F5E60@L681042、sub_5A8180@L301550、sub_C407F0@L1077841 等）逐一在現行 FreeStyleU_DEVM.exe.c 對號——**全部命中**；test_packet.py 129 測試全為真源錨（全 suite 3,153 綠即證據存在性保證）；幻構名詞（write_raw 系、sub_5A8480、六檔位、4012 欄等）全庫零殘留。結論：文檔證據鏈可靠；工作記憶中曾出現的假 hash 與假類名從未進入任何產物，已棄。

**殘餘缺口（不可還原，紅線維持）**：
1. `PACKET_TYPE_*`/`PEERID_*` 值、ID↔結構映射（42 收端缺口 ID 欄位）；`CReliableSender` 行為（重傳/RTO/Ack 格式）、`CReceiver`/`CListBuffer`/`CPeerMap` 內部
2. 三類副本分歧的「線上真身」均不可判：6017 type-2（35/39B）、6030 尾段（k-list 讀/清）、8066 −20 缺分支（bug 抑或設計）
3. 小殘件：+4760 相位寫入端（編譯碼外；dword/byte/word/hex 四形零寫 2026-12-14 再證，ResidualClaimsTest 常駐）、CLurkerTimer **已收案**（單例 dword_11FAA64 生命週期全鏈在驅動函數族 `sub_C6E9B0` 系 L1105453–1105760：init/dtor/get_ms/accessor 各一點，外模組零直接引用為單例封裝設計、非缺失）、Command↔`m_usPacketNum` **異名定案**（見上表三源）、6017 +692（173）零語意讀點維持無名（其餘五欄 R21 已命名、特效鏈 R22 已閉環——見 [peer.md §15](peer.md#15-6017-六無名欄用途反推第二波命名與第四副本)、[§16](peer.md#16-特效鏈閉環248249--5211-資源--套用)）；空實作/未見取用分類見 [receive-gaps.md](generated/receive-gaps.md)（空實作 2 ID/4 路由、未見取用 30 ID——客戶端既成事實，非工具缺口）
