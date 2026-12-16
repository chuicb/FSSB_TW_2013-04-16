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
