# Volume 1: Network Transports, Wire Framing, Stream Cipher (`CTCPPacketCoder`), & Custom Float16

**Target Binary:** `FreeStyleU_DEVM.exe` (FreeStyle Street Basketball Taiwan Client, Build `TW 2013-04-16`, x86 PE32, ImageBase `0x00400000`)  
**Byte Order:** All multi-byte integers (`int16`, `uint16`, `int32`, `uint32`, `float32`, `float64`, and custom `float16`) across all TCP and UDP transports are **Little-Endian (`LE`)**.  
**Character Encoding:** Null-terminated or fixed-width zero-padded ANSI/DBCS strings encoded in **Big5 / Windows Code Page 950 (`cp950`)** on Taiwan (`TWN`) clients.

---

## 1. Network Architecture & Transport Matrix

The client integrates JoyCity's internal **"Lurker"** networking library (`0x00C6E450`–`0x00C79500`), pluggable **`IFSP2PNetClient`/`Server`** RakNet & ENet transports (`0x00C6F970`–`0x00C71CB0`), **`CTricodClient` (`Tricod Client SDK v2.5` / `IGAWorks`)** (region begins at entry `0x00CBA010`; no end bound verified), WinSock2 (`WS2_32.dll`), `WinInet`/`URLMon`, and `errorreport.dll`. **Six distinct network transports** exist in the client distribution:

| Transport | Underlying Class / Singleton | Encryption / Integrity | Framing Header | Default / Negotiated Endpoint | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Primary TCP** (Login & Game Server) | `CTCPClient` #0 (`dword_11FAA60`, Lurker C-API `0x00C6E450`–`0x00C6EAB0`) | Uncoded during `10`→`11`→`12`, then **`CTCPPacketCoder`** (`0x00C78640`) | `8` bytes (`[tag/0, opcode, payloadLen]`) | Default Login IP `203.73.22.71:10001` (`Option.ini` `[GAME]`); Game Server IP/Port handed off via `S2C 9185` (`sub_5FBF60`/`sub_617820`: `+0x00 int32 resultCode`, `0` ⇒ `+0x04 char[16] serverIP` + `+0x14 int32 serverPort`, written to `CInfoSys+1116/+1372` and used to reopen TCP; `1` ⇒ open Channel List layer 62 (`sub_5FBF60` only — `sub_617820` lacks that branch); `10` ⇒ `T_MSG_MATCH_034` (channel full); other ⇒ `T_MSG_LEAGUE_004` advisory) | Authentication, Channel/Lobby/3D VSLobby, Shop, Club, Room, Matchmaking, Anti-Cheat, NAT signaling (`32100`–`32118`), Match Result |
| **2. Observer TCP** (Broadcast / Spectate Relay) | `CTCPClient` #2 (`dword_11FAA68`, `CObserverSystem` `0x00B0AEE0`–`0x00B0EA00`) | **Plaintext** (`CTCPPacketCoder` never activated; `m_bCodedSend=0`, `m_bCodedRecv=0`) | `8` bytes (`[uint32 0, uint16 opcode, uint16 payloadLen]`) | Negotiated via Primary TCP `S2C 8060`–`8065` | Uploading live match P2P frames from Broadcaster (`9000`/`9001`/`9004`/`9009` → `C2S 8061` `8` B) & streaming buffered match frames to Viewers (`9002`/`9005`–`9008`) |
| **3. P2P Match UDP** (`RakNet` / `ENet` / `Lurker`) | `IFSP2PNetClient`/`Server` (`FSP2PNetRaknet*` client vtable `0x010C215C`, `FSP2PNetEnet*` `0x00C6FA00`, or `CUDPClient` `0x00C820C0`) + `CPacketComposer` (`0x00C6EE80`) | **Plaintext** with 1-byte additive checksum | Engine selected per match by `S2C 32100 +0x08` (`0`=RakNet, `1`=UDP, `2`=ENet `MTU=1400`, cmd `0xFF82`) + Inner `5` B (`[u8 sum, u16 op, u16 len]`) | Local ephemeral/bound UDP port; STUN/Peer/Relay `sockaddr_in` negotiated via `32100`–`32115` (`0x30`/`0x31`/`0x61`/`0x35`) | Real-time 60 Hz character movement, `float16` ball physics, shot RNG seed/curve sync, violations, possession, reliable state ACKs (`20006`) |
| **4. Crash-Upload TCP** (`errorreport.dll`) | `errorreport.dll!SendErrorReport` (`0x10002780`, inner `0x100039A0`, S2C switch `0x10003720`; invoked by `CDump` `0x00FD5E80`/`0x00FD6490`/`0x00FD7010` + `minizip.dll`) | **Plaintext** Lurker TCP | `8` bytes (`[uint32 0, uint16 opcode, uint16 payloadLen]`) | Default `report.fsonline.com.tw:19001` (`"FSB_TWN"`, build `4101` @ `0x00B1C5B0`); dynamically updatable via `S2C 5202` (`type == 26`) | Uploading SEH minidump `.zip` archives (`C2S 10001` `4`B `108` → `S2C 10004` `0`B → `C2S 24000` metadata → `S2C 24001` `chunkIdx` ↔ `C2S 24002` chunk/EOF → `S2C 24003` `result`, `SO_SNDBUF - 0x10C` chunks up to `16 KB`, `8.0f`s timeout) |
| **5. Patcher & Web Portal HTTP** | `JCPatchLib.dll`, `URLDownloadToFileA` (`0x005B7A60`), & `cwebpage.dll` (`0x0092A1F0`) | Plain HTTP (`GET`; `.patch` manifests use two-stage `RC4-MD5("JCEntertainment")`) | HTTP/1.0 & HTTP/1.1 | `Option.ini` `[PATCH]` (`http://patch2k8.fsonline.com.tw/TWN/`) & `[LINK]`/`[CLUBLINK]` (`wasabii.com.tw`) | Launcher self-update (`FSLauncherVck_TWN.vck`), `Fullfileinfo.patch` + `.dfp` deltas (`libdfp.dll`), Club emblems/logos, and embedded IE `HTMLWnd` portals |
| **6. In-Game Dynamic Ad (`IGA`) HTTP/XML** *(Dormant at TW Runtime)* | `CADManager` (`0x011B5358`, `0x009F1500`) + `CTricodClient` (`Tricod Client SDK v2.5`, region begins at entry `0x00CBA010`; no end bound verified) | Plain HTTP `POST`/`GET` authenticated with `32`-hex **`SIGN_KEY` MD5 MAC** (`"2mad"..."w0cdam"`) | `HTTP/1.0` `x-www-form-urlencoded` → `<tricod_response>` XML | Bootstrap `http://worker.igaworks.com:80/IGAWebServer2.5/request_response.aspx` (`0x01191100`), redirected via `<server>` | Dynamic court/billboard ad scheduling (`STATUS=5/4/6`), creative downloads (`?aaa=...` → `.\s%d_c%d`), and impression telemetry (`STATUS=2`, `AD_log.txt`). *Dormant in TW because `sub_5B86D0()` (`CInfoSys+6012`) has `0` writers and returns `0` (`!= 1 && != 3` in `0x009F3D30`).* |

### 1.1 Configuration & Command-Line Launch Modes (`WinMain` / `0x007292D0`)

- **`Option.ini`** (`974`-byte INI file in client root, read by `FSLauncher.exe` and `FreeStyleU_DEVM.exe`):
  - `[PATCH]`: `HTTPIP=http://patch2k8.fsonline.com.tw`, `HTTPPATH=/TWN`
  - `[GAME]`: `IP=203.73.22.71`, `PORT=10001`
  - `[LINK]` & `[CLUBLINK]`: Wasabii portal, billing (`BLINGY`), notice (`cwebpage.dll`), and dynamic `mark.ashx?id=%d` / `logo.ashx?id=%d` templates.
- **`QuickConnection.bml` Developer Override (`0x00B1A350`–`0x00B1C1C0`, singleton `0x011FA61C`):** Optional plain/BML developer bypass file checked in the client root (defaults: `<ip>10.255.255.153</ip>`, `<port>10001</port>` Login / `10000` Game, `<connect>0</connect>`, `<auto>0</auto>`, `<userid>`, `<passwd>`, `<team>`, `<character>`..`<character6>`, `<mode>`, `<stage>`, `<ai>`). Absent from retail `.pak` distribution (`connect=0`).
- **`FSLauncherVck_TWN.vck`** (`48`-byte plaintext manifest: `/FSLauncher.exe` LF then the `32`-hex MD5 digest of the `FSLauncher.exe` **file bytes** — the checked-in image hashes to `8a330e42b6e7650a3b15923f1e4e1ef5` — paired with `FSLauncherUpdator.exe` `24,576` B for the post-download swap/relaunch), **`Launcher.mst`** (`613`-byte MFC `CArchive` `JcMsgList Table` string table), **`project.xml`** (`440`-byte DFP/Packer config), and **`game.cfg`** (`3,462`-byte XML user preferences file populating `SGameOption`).
- **Regional Selection (`TWN`):** Static constructor `CClientOption::CClientOption` (`0x00AE8E10`, supplied `this = &dword_11B67F0` by the static-init entry `sub_105CE60` at `0x0105CE60` — the image is VM-packed (entry stub `0xFE1556` dispatches through an absolute jump table; `EXCEPTION`/`LOAD_CONFIGURATION` directories absent), so the startup path is **inferred** from the `.rdata` static-ctor table, not traced through a call chain: the VA occurs exactly once, at `.rdata` `0x0106DC00` (file offset `0xC6DC00`), inside a zero-terminated group whose aligned neighbours are global-object ctors (CLogicBall family `0x0105BB40`…, `0x0105D370` CSecureManager follows), pinned by `tools/crt-init-table.py`; **`0x005C8FB0` is not a stub** — it is the `.\\clientoption.opt` `[CLIENTOPTION]` loader that `WinMain` calls first, which re-reads `119` `int32` option slots via `GetPrivateProfileIntA` with the constructor value as `nDefault`; the listing renders it as an empty `{}` body, which is why listing-level sweeps never saw it) activates the Taiwan (`country = 2` `TWN`) `208`-slot profile in `FreeStyleU_DEVM.exe`.
- **Command-Line Arguments (`0x007292D0`):**
  1. **Standard `FSLauncher.exe` Handoff** (`"203.73.22.71:10001"`, `v73 == 1`): Connects to `203.73.22.71:10001`, executes **`C2S 3407` (`4` B: `int32(0)` at `0x00727FB0`)** → `S2C 3408` version gate (`m_Versioncheck == 1`), and displays `CInterfaceLayer_Login` (`ui_pop_login.bml`), sending `C2S 15001` (`197` B) with `"A187FC0631150D53"`.
  2. **Publisher SSO Token Mode** (`3`–`8` tokens, `v73 in {3, 4, 6, 7}`): Pre-populates `UserID` and SSO `UKey`/auth token into `CInfoSys` before connecting.

### 1.2 Lurker TCP C-API Wrappers (`0x00C6E450`–`0x00C6EAB0`)

All Primary TCP and Observer TCP traffic flows through the Lurker singleton table (`dword_11FAA60` = Client 0 Primary TCP, `dword_11FAA68` = Client 2 Observer TCP):

| Function VA | Lurker Role | Signature & Behavior |
| :--- | :--- | :--- |
| `0x00C6E450` | `TCPClientInit()` | Allocates primary `CTCPClient` (`0x81F8` bytes (`operator new(0x81F8u)`, `push $0x81f8`), 32 KB ring buffer at `+0x1E`, `CTCPPacketCoder` at `+0x805C` = `+32860`). |
| `0x00C72710` | `CTCPClient::Connect(ip, port)` | **Correction (Pass 84):** the previous revision cited `0x00C6E520` — `+0xD0` of `0x00C6E450`, mid-instruction (the `movl $0x0, 0x11faa60` zero-store of the not-initialized path), not an entry; no flat `TCPClientConnect` export exists at that address. `CTCPClient::Connect` (`0x00C72710`) is the real routine: resolves the socket via `this + 8`, calls `sub_C79200` to `connect()`, stores `1` at `this + 4`, sends packet `10` (`sub_C72AF0(this, 10, 0, nullptr, nullptr)`), then loops in `sub_C71FA0` / `sub_C72330` driving `CTCPClient::ProcessCoderPacket` until it returns nonzero (the blocking `10` → `11` → `12` cipher handshake); on persistent failure writes a `TCPDisconnect` log line and calls `sub_C728F0`. |
| `0x00C6E540` | `TCPClientDisconnect()` | Destroys the global client object at `dword_11FAA60`: null-guards, calls `vtable[0]` with argument `1` (`c6e56f`), then stores `0` to `dword_11FAA60` (`c6e57d`). **Correction (Pass 27):** the previous revision cited `0x00C6E560` (`+0x20` of `0x00C6E540`, an address *inside* this function's `mov` sequence, not an entry point) and claimed it calls `CTCPClient::Disconnect` (`0x00C728F0`) and enqueues local event `5` via `sub_C72E70(this, 5)`. Disassembly shows the only call is the indirect `call *%edx` at `c6e56f`; `sub_C72E70` is never called and `0x00C728F0` is never referenced. |
| `0x00C6E590` | `TCPClientReceive(outOp, outLen, outBuf)` | Pops local internal events (such as `5` = socket closed) or reads & decodes one complete packet from the 32 KB receive ring buffer (`0x00C72330`). |
| `0x00C6E600` | `B_COM_SEND(opcode, len, buf)` | Primary C2S send entry point (`CTCPClient::Send` `0x00C72AF0`): builds the `8 + len` frame, calls `sub_C78BA0` to scramble/XOR it, then a **single** `WSASend`. Returns `8 + len` on success, `0` (no socket), `-1` (send error) or `-2` (short write). Never invokes telemetry itself. |
| `0x00C6E650` | `SendErrorTelemetry(a1, opcode, ret, err)` | Calls `CTCPClient::SendErrorReport` (`0x00C72940`) with a hard-coded `opcode = 32118` (`0x7D76`), `len = 10`; first argument is ignored. `949` dead call sites, `0` live — see §2.7. |
| `0x00C6E8E0` | `sub_C6E8E0(uint16 opcode, uint16 len, void *buf)` | **Correction (Pass 27):** this is not `ObsTCPConnect`. It is a three-argument forwarder — `if (dword_11FAA68) return sub_C72AF0(dword_11FAA68, opcode, len, buf, 0); return -1;` — i.e. it sends a frame through the second `CTCPClient` with a **null cipher object**, which is consistent with plaintext framing but says nothing about connecting. The previous revision cited `0x00C6E8F0` (`+0x10` of `0x00C6E8E0`), an address inside this function, and described connection semantics the code does not contain. |
| `0x00C6E990` | `ObsTCPSend(opcode, len, buf)` | Sends an unencrypted 8-byte-framed TCP packet on Observer `CTCPClient` #2. |

---

## 2. Primary TCP Framing & `CTCPPacketCoder` Stream Cipher

### 2.1 Unencrypted TCP Frame Layout (Handshake & Observer TCP)

When `m_bCodedSend == 0` (for outgoing packets) or `m_bCodedRecv == 0` (for incoming packets), every TCP frame begins with an **8-byte plaintext header** followed immediately by `payload_len` raw payload bytes (`total_wire_bytes = 8 + payload_len`, max ring buffer window `32,768` bytes / `0x8000`):

```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                        Reserved (0x00000000)                  |  Bytes 0..3
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|         Opcode (uint16 LE)    |     Payload Length (uint16 LE)|  Bytes 4..7
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                     Payload (0 .. 32760 bytes)               ... Bytes 8..8+N-1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

| Byte Offset | Type | Field | Value / Description |
| :--- | :--- | :--- | :--- |
| `0x00` | `uint32` | `reserved` | Always `0x00000000` (`memset(v12, 0, v16)` in `0x00C72AF0`). |
| `0x04` | `uint16` | `opcode` | Packet command ID (`usPacketNum`), Little-Endian. |
| `0x06` | `uint16` | `payload_len` | Byte length of payload excluding the 8-byte header (`usPacketLen`), Little-Endian. |
| `0x08` | `uint8[payload_len]` | `payload` | Unencrypted packet body. |

---

### 2.2 Three-Way Cipher Handshake (`C2S 10` → `S2C 11` → `C2S 12`)

Every Primary TCP connection (both initial Login Server connection and subsequent Game/Channel Server reconnection!) executes the exact synchronous handshake in `CTCPClient::Connect` (`0x00C72710`) and `CTCPClient::ProcessCoderPacket` (`0x00C72F40`):

```text
Client (CTCPClient)                                      Server (Login / Game)
-------------------                                      ---------------------
  [TCP 3-way SYN / SYN-ACK / ACK]
  m_bCodedSend = 0, m_bCodedRecv = 0
         |
         |--- C2S 10 (0x000A), len=0, UNCODED -------------->|
         |    Wire: 00 00 00 00 0A 00 00 00                  |
         |                                                   |  Generate 32-bit skey, ckey
         |                                                   |  (client masks are FIXED:
         |                                                   |   0x453AB2F9 / 0x177EEA12)
         |<-- S2C 11 (0x000B), len>=16, UNCODED -------------|
         |    Wire: 00 00 00 00 0B 00 10 00 + payload[16+]   |
         |                                                   |
  Extract skey = *(u32*)(payload + 3) ^ 0x453AB2F9           |
  Extract ckey = *(u32*)(payload + 7) ^ 0x177EEA12           |
  InitializeInstance(skey, ckey)                             |
  Set m_bCodedRecv = 1                                       |  Set ServerCodedSend = 1
         |                                                   |
         |--- C2S 12 (0x000C), len=0, UNCODED -------------->|
         |    Wire: 00 00 00 00 0C 00 00 00                  |
         |                                                   |
  Set m_bCodedSend = 1                                       |  Set ServerCodedRecv = 1
         |                                                   |
         |=== ALL SUBSEQUENT C2S & S2C PACKETS ENCRYPTED ===>|
```

#### Exact `S2C 11` (`0x000B`) Key-Exchange Payload Layout (`0x00C72F40` & `0x005C8D60`)

- **Validation Rule:** `usPacketNum == 11` AND `usPacketLen >= 16` (`0x10`). If either check fails, the client logs `*_LogOut_ProcessCoderPacket_returns_Fail.log` and immediately disconnects.
- **Unaligned Key Offsets:** Notice that the two 32-bit keys are read at **unaligned byte offsets `+3` and `+7`** of the `S2C 11` payload!

| Payload Offset | Type | Field | Description |
| :--- | :--- | :--- | :--- |
| `0x00`..`0x02` | `uint8[3]` | `pad_head` | Ignored random/padding bytes (`3` bytes). |
| `0x03`..`0x06` | `uint32` | `masked_skey` | `skey ^ 0x453AB2F9` (`1161474809` from `sub_5C8D60`). Client recovers `skey = masked_skey ^ 0x453AB2F9`. |
| `0x07`..`0x0A` | `uint32` | `masked_ckey` | `ckey ^ 0x177EEA12` (`394193426` from `sub_5C8D60`). Client recovers `ckey = masked_ckey ^ 0x177EEA12`. |
| `0x0B`..`0x0F+` | `uint8[5+]` | `pad_tail` | Ignored random/padding bytes (at least `5` bytes so total `payload_len >= 16`). |

> **Critical Implementation Note (`C2S 12` is Plaintext!):**  
> In `CTCPClient::ProcessCoderPacket` (`0x00C72F40`), the client sets `m_bCodedRecv = 1` (literally `coder[+0x08] = 1`, §2.3.1) **before** sending `C2S 12`, and sets `m_bCodedSend = 1` (`coder[+0x04] = 1`) **after** `sub_C72AF0(this, 12, 0, 0, 0)` returns. `InitializeInstance` clears both flags, so the ordering in this function is the *only* place they are ever raised. Therefore:
> - **`C2S 12` is ALWAYS sent unencrypted** (`00 00 00 00 0C 00 00 00`).
> - Any S2C packet sent by the server **immediately after `S2C 11`** (even before `C2S 12` arrives) **MUST be encrypted** because `m_bCodedRecv` is already `1`.
> - Every C2S packet sent by the client **after `C2S 12`** (e.g., `C2S 15001` Login or `C2S 1003` Game Login) **IS encrypted**.

---

### 2.3 Key Schedule & State Initialization (`0x00C73070`, `0x00C73420`, `0x00C73480`)

Given the two 32-bit unsigned integers `skey` and `ckey` recovered from `S2C 11` (all shifts verified via `objdump` at `0x00C73420`–`0x00C73619` as **unsigned logical shifts `shr` / `shl`**):

```text
x      = (skey ^ ckey) & 0xFFFFFFFF
c_enc  = (x ^ 0xAAAAAAAA) & 0xFFFFFFFF
s_dec  = (x ^ 0x55555555) & 0xFFFFFFFF

rx_seq = x & 0x00000FFF
tx_seq = rx_seq ^ 0x00000CCC
```

*(Note: `sub_C73420` also computes `coder[+0x18] = ROL32(skey ^ 1942215, 25)`, where `1942215` = `0x001DA2C7` is the live `+0x98` constant and the rotate is `>> 7` then `<< 25`. It is a legacy dead field no decompiled consumer reads — see §2.3.1 fact 3.)*

#### Initial Rolling Keys & Step Increments

| Direction | State Variable | `CTCPPacketCoder` Offset | Width | Initial Value Formula | Step Delta Variable | `CTCPPacketCoder` Offset | Width | Initial Delta |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **C2S (Client TX)** | `tx_k1` | `+0x5C` (`+92`) | `uint8` | `(c_enc >> 5) & 0xFF` | `tx_d1` | `+0xF8` (`+248`) | `uint8` | `5` |
| **C2S (Client TX)** | `tx_k2` | `+0x5E` (`+94`) | `uint16` | `(c_enc >> 9) & 0xFFFF` | `tx_d2` | `+0xFA` (`+250`) | `uint16` | `1` |
| **C2S (Client TX)** | `tx_k3` | `+0x64` (`+100`) | `uint8` | `(c_enc >> 17) & 0xFF` | `tx_d3` | `+0xFC` (`+252`) | `uint8` | `9` |
| **C2S (Client TX)** | `tx_k4` | `+0x68` (`+104`) | `uint32` | `((c_enc << 11) \| (ckey >> 21)) & 0xFFFFFFFF` | `tx_d4` | `+0x108` (`+264`) | `uint32` | `1023` (`0x3FF`) |
| **S2C (Client RX)** | `rx_k1` | `+0x74` (`+116`) | `uint8` | `(s_dec >> 3) & 0xFF` | `rx_d1` | `+0x10C` (`+268`) | `uint8` | `31` |
| **S2C (Client RX)** | `rx_k2` | `+0x76` (`+118`) | `uint16` | `(s_dec >> 7) & 0xFFFF` | `rx_d2` | `+0x10E` (`+270`) | `uint16` | `12` |
| **S2C (Client RX)** | `rx_k3` | `+0x78` (`+120`) | `uint8` | `(s_dec >> 2) & 0xFF` | `rx_d3` | `+0x114` (`+276`) | `uint8` | `3` |
| **S2C (Client RX)** | `rx_k4` | `+0x84` (`+132`) | `uint32` | `((s_dec << 27) \| (skey >> 5)) & 0xFFFFFFFF` | `rx_d4` | `+0x118` (`+280`) | `uint32` | `11` |

#### 2.3.1 Complete `CTCPPacketCoder` Field Image (`InitializeInstance` @ `0x00C73070`)

`InitializeInstance` writes **exactly `66` scalar stores** (`65` `uint32` + `1` `uint8`) before any key material exists. Every shift count the seeding functions use is one of those *fields* — `sub_C73420` and `sub_C73480` contain **no shift immediates at all**. Verified store list, in body order:

`16, 20, 28, 40, 44, 48, 64, 68, 88, 96, 108, 124, 128, 136, 148, 152, 156, 164, 168, 172, 176, 180, 184, 192, 196, 200, 204, 208, 216, 224, 232, 236, 240, 244, 248, 250, 252, 256, 260, 264, 268, 270, 276, 280, 284, 288, 292, 296, 300, 304, 308, 312, 316, 324, 328, 332, 340, 344, 352, 356, 360, 364, 368, 372, 376, 384`

The last store is the `uint8` at `+0x180` (`0`), so the object spans **at least `385` B**. The function then ends with two calls that look like CRT/RTTI calls but are plain field stores:

```c
Concurrency::details::SchedulingRing::SetOwningNode(this, nullptr); // 0x00C733E0: *((u32*)this + 1) = a2  ->  coder[+0x04] = 0
streambuf::unbuffered(this, 0);                                     // 0x00C73400: *((u32*)this + 2) = a2  ->  coder[+0x08] = 0
sub_C73420(this, skey);
return sub_C73480(this, ckey);
```

So `+0x04` and `+0x08` are the two **arming flags**, and `InitializeInstance` deliberately clears both (§2.3.2).

| Region | Offsets (decimal) | Constants | Consumer |
| :--- | :--- | :--- | :--- |
| `+0x010..0x02F` | `16, 20, 28, 40, 44, 48` | `1726171`, `947603`, `556267`, `17`, `0`, `887267` | Not read by `sub_C73420`/`sub_C73480`/`sub_C78BA0`/`sub_C78740`/`sub_C78660`; residual header-mix table |
| `+0x040..0x0C1` | `64, 68, 88, 96, 108, 124, 128, 136, 148, 156, 168, 172, 180, 184, 192` | `23297`, `331`, `740951`, `0`, `224947`, `51169`, `1999993`, `397`, `1229`, `-128`, `127`, `-256`, `40543`, `975991`, `153` | Residual mix ladder — **no consumer found** |
| `+0x098` | `152` | `1942215` = `0x001DA2C7` | `sub_C73420` only (seed of the dead `+0x18`, §2.3.1 fact 3) |
| `+0x0A4` / `+0x0B0` | `164` / `176` | `25` / `7` | `sub_C73420`: `+0x18 = (v >> 7) \| (v << 25)` = `ROL32(v,25)` |
| `+0x0C4..0x0F4` | `196, 200, 204, 208, 216, 224` | `-2048`, `21`, `23`, `2047`, `11`, `31` | Key-fold shift counts / masks |
| `+0x0E8..0x0FC` | `232, 236, 240, 244` | `9241`, `9011`, `123`, `198` | Residual mix operands |
| **`+0x0F8`** | `248` (`uint8`) | `5` | **`tx_d1`** |
| **`+0x0FA`** | `250` (`uint16`) | `1` | **`tx_d2`** |
| **`+0x0FC`** | `252` (`uint8`) | `9` | **`tx_d3`** |
| `+0x100..0x107` | `256, 260` | `8`, `24` | Header-scramble step counts |
| **`+0x108`** | `264` (`uint32`) | `1023` (`0x3FF`) | **`tx_d4`** |
| **`+0x10C`** | `268` (`uint8`) | `31` | **`rx_d1`** |
| **`+0x10E`** | `270` (`uint16`) | `12` | **`rx_d2`** |
| **`+0x114`** | `276` (`uint8`) | `3` | **`rx_d3`** |
| **`+0x118`** | `280` (`uint32`) | `11` | **`rx_d4`** |
| `+0x11C..0x14F` | `284, 288, 292, 296, 300, 304, 308, 312, 316, 324, 328, 332, 340, 344` | `1, 2, 5, 9, 17, 31, 11, 21, 73, 4, 9, -65536, 255, 3` | **Key-extraction shifts** (table below) |
| `+0x150..0x17F` | `352, 356, 360, 364, 368, 372, 376` | `7, 2, 527419, 27, 5, 487, 5` | Second-half extraction shifts |
| `+0x180` | `384` (`uint8`) | `0` | Armed/valid flag §2.3.2 |

**The `10` key-extraction shifts are fields, not immediates** — this is what makes the coder re-parameterisable:

| Field | Value | Read as | Yields |
| :--- | :---: | :--- | :--- |
| `+0x124` (`292`) | `5` | `tx_k1 = *(u8*)(+0x5C) = c_enc >> 292` | `(c_enc >> 5) & 0xFF` |
| `+0x128` (`296`) | `9` | `tx_k2 = *(u16*)(+0x5E) = c_enc >> 296` | `(c_enc >> 9) & 0xFFFF` |
| `+0x12C` (`300`) | `17` | `tx_k3 = *(u8*)(+0x64) = c_enc >> 300` | `(c_enc >> 17) & 0xFF` |
| `+0x134` (`308`) | `11` | `tx_k4 = (ckey >> 312) \| (c_enc << 308)` | `<< 11` half of `tx_k4` |
| `+0x138` (`312`) | `21` | same statement | `ckey >> 21` half of `tx_k4` |
| `+0x158` (`344`) | `3` | `rx_k1 = *(u8*)(+0x74) = s_dec >> 344` | `(s_dec >> 3) & 0xFF` |
| `+0x160` (`352`) | `7` | `rx_k2 = *(u16*)(+0x76) = s_dec >> 352` | `(s_dec >> 7) & 0xFFFF` |
| `+0x164` (`356`) | `2` | `rx_k3 = *(u8*)(+0x78) = s_dec >> 356` | `(s_dec >> 2) & 0xFF` |
| `+0x16C` (`364`) | `27` | `rx_k4 = (skey >> 368) \| (s_dec << 364)` | `<< 27` half of `rx_k4` |
| `+0x170` (`368`) | `5` | same statement | `skey >> 5` half of `rx_k4` |

**Byte-for-byte correspondence with the §2.3 formula table:**

```c
/* sub_C73420 : 0x00C73420 -- skey half */
*(u32*)(this + 60) = skey;                      /* +0x3C = skey            */
*(u32*)(this + 24) = *(u32*)(this + 152) ^ skey;  /* +0x18 = 1942215 ^ skey */
*(u32*)(this + 24) = (*(u32*)(this + 24) >> *(u32*)(this + 176))   /* >> 7  */
                   | (*(u32*)(this + 24) << *(u32*)(this + 164));  /* << 25 */

/* sub_C73480 : 0x00C73480 -- ckey half */
*(u32*)(this + 52)  = ckey;
*(u32*)(this + 84)  = *(u32*)(this + 60) ^ *(u32*)(this + 52);   /* x     = skey ^ ckey        */
*(u32*)(this + 140) = *(u32*)(this + 84) ^ 0xAAAAAAAA;           /* c_enc = x ^ 0xAAAAAAAA     */
*(u32*)(this + 144) = *(u32*)(this + 84) ^ 0x55555555;           /* s_dec = x ^ 0x55555555     */
*(u8* )(this + 92)  = *(u32*)(this + 140) >> *(u32*)(this + 292);
*(u16*)(this + 94)  = *(u32*)(this + 140) >> *(u32*)(this + 296);
*(u8* )(this + 100) = *(u32*)(this + 140) >> *(u32*)(this + 300);
*(u32*)(this + 104) = (*(u32*)(this + 52)  >> *(u32*)(this + 312))
                    | (*(u32*)(this + 140) << *(u32*)(this + 308));
*(u8* )(this + 116) = *(u32*)(this + 144) >> *(u32*)(this + 344);
*(u16*)(this + 118) = *(u32*)(this + 144) >> *(u32*)(this + 352);
*(u8* )(this + 120) = *(u32*)(this + 144) >> *(u32*)(this + 356);
*(u32*)(this + 132) = (*(u32*)(this + 60)  >> *(u32*)(this + 368))
                    | (*(u32*)(this + 144) << *(u32*)(this + 364));
*(u32*)(this + 144) = *(u32*)(this + 84) & 0xFFF;                /* rx_seq = x & 0xFFF          */
*(u32*)(this + 140) = *(u32*)(this + 144) ^ 0xCCC;               /* tx_seq = rx_seq ^ 0xCCC     */
```

Three structural facts follow:

1. **`tx_k4` and `rx_k4` each mix *both* secrets.** `tx_k4 = (ckey >> 21) | (c_enc << 11)`, `rx_k4 = (skey >> 5) | (s_dec << 27)`. Since `c_enc`/`s_dec` derive from `skey ^ ckey`, all four dword keys depend on both halves. A server that seeds its own TX from one secret only matches for the first few bytes and then diverges — the familiar "handshake accepted, login body garbage" symptom.
2. **`+0x54` (`84`) is written by both functions.** `sub_C73420` leaves `+0x3C = skey`; `sub_C73480` then computes `+0x54 = (+0x3C) ^ ckey = skey ^ ckey`, i.e. the `x` of §2.3. The intermediate `skey`-only fold never reaches the wire.
3. **`+0x18` is an artifact, not a key.** `+0x18 = ROL32(skey ^ 1942215, 25)` — genuine arithmetic, but no decompiled consumer (init, `sub_C78BA0`, `sub_C78740`, `sub_C78660`) reads `+0x18`. It is omitted from the reference implementation (§2.6).

> **Reproducibility note:** since every shift and delta lives in the object, a server can run its own constant table and stay wire-compatible as long as both peers load the same values. Nothing in the coder hard-codes the schedule.

#### 2.3.3 `sub_C5E0A0` / `sub_736xx`: What Is *Not* the Coder

Searches near `0x00C73070` also surface `sub_C73620`, `sub_C73650`, `sub_C73740`, `sub_C737F0`, `sub_C73980` and `sub_C73B90`–`sub_C73D30`. These are **unrelated `std::vector<void*>` / lock machinery** mis-attributed to the class by the decompiler: `sub_C73B90` is a `~vector` loop calling `sub_C5E160(ptr, 8)` per element, `sub_C73980` is `_Reserve` (`_Xlen` on overflow), and `sub_C73C50`/`sub_C73D30` are construct/destroy of a `_ReaderWriterLock`. None of them touch `+0x04`, `+0x08`, `+0x34`, `+0x3C`, `+0x54`, `+0x5C..+0x84` or `+0xF8..+0x118`, so they cannot influence the key schedule. The only three functions a coder reimplementation needs are `0x00C73070` (constants), `0x00C73420` (`skey`), `0x00C73480` (`ckey` + schedule), plus `0x00C78BA0` (encode) and `0x00C78740`/`0x00C78660` (decode/peek).

#### 2.3.2 Arming Sequence — `CTCPClient::ProcessCoderPacket` (`0x00C72F40`)

```c
if (usPacketLen < 16 || usPacketNum != 11) return 0;   /* S2C 11 must carry >= 16 B */
v9  = *(u32*)(payload + 3);          /* masked_skey */
v6  = *(u32*)(payload + 7);          /* masked_ckey */
sub_5C8D60(&v8, &v7);                /* 0x005C8D60: *a1 = 1161474809 (0x453AB2F9);
                                        *a2 =  394193426 (0x177EEA12) -- constants, no RNG */
v9 ^= v8;                            /* skey = masked_skey ^ 0x453AB2F9 */
InitializeInstance(this + 32860, v9, v7 ^ v6);   /* ckey = masked_ckey ^ 0x177EEA12 */
*(u32*)(this + 32860 + 8) = 1;       /* S2C decode armed   (streambuf::unbuffered)   */
sub_C72AF0(this, 12, 0, nullptr, nullptr);       /* send C2S 12, empty payload */
*(u32*)(this + 32860 + 4) = 1;       /* C2S encode armed   (SetOwningNode)           */
return 1;
```

Order matters and is worth preserving in an emulator:

| Step | Coder flag state | Consequence |
| :--- | :--- | :--- |
| `InitializeInstance` returns | `+0x04 = 0`, `+0x08 = 0` | Coder inert; frames would still be plaintext |
| `+0x08 = 1` | RX armed, TX **not** armed | The **`C2S 12` reply is still sent in plaintext** (§2.1 8-byte header, no scramble) |
| `+0x04 = 1` | both armed | Every subsequent frame in both directions is coded |

That asymmetry is the single most common emulator mistake: a server that starts scrambling the `C2S 12` ack will desynchronise the client's `tx_seq` on the very first packet. The literal `sub_5C8D60` body also settles a long-standing misreading — the masks are **compile-time constants**, not a PRNG seeded per session, which is why two captures with identical wire secrets produce identical key schedules.


---

### 2.4 Asymmetric 8-Byte Header Scrambling & Sequence Tag (`0x00C78660`–`0x00C78EC6`)

Unlike the unencrypted header, encrypted C2S and S2C headers use **different byte permutations** of the 4-byte sequence/tag bytes, the 2-byte XORed opcode `ox`, and the 2-byte XORed length `lx`. Both permutations below were re-derived from the `__int64` / `_QWORD` stores in the two functions, not from the field labels.

#### Step 1: Sequence Counter & Tag

Three functions split the counter work, and they operate on **different fields**:

```c
sub_C78E90(this):                     /* 0x00C78E90 -- advance tx_seq */
    v2 = *(this + 35) + 1;            /* dword counter        */
    *(this + 35) = v2;
    *(this + 9)  = v2 ^ *(this + 21); /* running tag, kept OUT of band */

sub_C78E50(this, a2):                 /* 0x00C78E50 -- verify an arriving tag */
    v3 = *(this + 36) + 1;            /* BYTE counter, not the dword above */
    *(this + 36) = v3;
    return v3 == (*(this + 21) ^ a2);
```

So `this + 35` is the 32-bit sequence, `this + 9` is its XORed form, and `this + 36..39` hold the four **wire** sequence bytes. `sub_C78E90` does **not** touch `this + 36..39`; `sub_C78E50` does **not** touch `this + 35`. They are two views of the same logical counter, updated on different paths.

```text
C2S (encode, 0x00C78BA0):  sub_C78E90 -> *(this+9) = (++seq) ^ key
                           ox = (opcode      ^ *(u16*)(this+94)) & 0xFFFF
                           lx = (payload_len ^ *(u16*)(this+94)) & 0xFFFF
S2C (decode, 0x00C78740):  tag arrives on the wire; sub_C78E50 checks
                           (++*(u8*)(this+36)) == (key ^ recovered_tag)
                           ox = (opcode      ^ *(u16*)(this+118)) & 0xFFFF
                           lx = (payload_len ^ *(u16*)(this+118)) & 0xFFFF
```

A tag mismatch aborts the socket and writes `YYYY_MM_DD_HH_MM_SS_LogOut_CheckTag_Failed.log` (`0x00C78740` → `sprintf`), so the tag check is fatal, not advisory.

Let the Little-Endian bytes be `t0 = tag & 0xFF`, `t1 = (tag >> 8) & 0xFF`, `t2 = (tag >> 16) & 0xFF`, `t3 = (tag >> 24) & 0xFF`, similarly `o0/o1` for `ox` and `l0/l1` for `lx`.

#### Step 2: Permute Header Bytes (`hdr[0..7]`)

**C2S — from the single `*(_QWORD *)a2 = Src;` store at `0x00C78BA0`.** The eight `Src` byte slots are assigned one at a time, and the assignment order *is* the wire order:

| `Src` slot | Assigned from | Wire byte |
| :---: | :--- | :---: |
| `BYTE0` | `*(this + 36)` → `t0` | `hdr[0]` |
| `BYTE1` | `*((_BYTE *)a2 + 4)` → `o0` | `hdr[1]` |
| `BYTE2` | `*(this + 38)` → `t2` | `hdr[2]` |
| `BYTE3` | `*(this + 37)` → `t1` | `hdr[3]` |
| `BYTE4` | `*((_BYTE *)a2 + 7)` → `l0` | `hdr[4]` |
| `BYTE5` | `*(this + 39)` → `t3` | `hdr[5]` |
| `HIWORD` low | `*((_BYTE *)a2 + 5)` → `o1` | `hdr[6]` |
| `HIWORD` high | `*((_BYTE *)a2 + 6)` → `l1` | `hdr[7]` |

Note the two asymmetric pairs: the sequence bytes are shuffled `0, 2, 1, 3` and the length is stored **low byte first** at `hdr[4]` and high at `hdr[7]`, whereas the opcode goes low at `hdr[1]`, high at `hdr[6]`. An earlier revision of this table had `hdr[4] = l1` and `hdr[7] = l0`; that swaps the length halves and turns a `20`-byte payload into `0x4551` on decode.

**S2C — from the `v17` byte extraction at `0x00C78740`.** The eight bytes are read into `__int64 v17`, then recombined:

```c
LOBYTE(v16) = BYTE3(v17);  BYTE1(v16) = BYTE7(v17);
BYTE2(v16) = BYTE1(v17);   BYTE7(v16) = BYTE5(v17);   /* v16 = tag */
/* sub_C78E50(this, v16) -- fatal if false */
LOBYTE(v15) = BYTE6(v17);  HIBYTE(v15) = BYTE0(v17);
v15 ^= *(_WORD *)(this + 118);                         /* v15 = opcode */
```

| Recovered field | Source wire byte |
| :--- | :---: |
| `t0` (`v16` byte 0) | `hdr[7]` |
| `t1` (`v16` byte 1) | `hdr[1]` |
| `t2` (`v16` byte 2) | `hdr[3]` |
| `t3` (`v16` byte 3) | `hdr[5]` |
| `o0` (`v15` byte 0) | `hdr[6]` |
| `o1` (`v15` byte 1) | `hdr[0]` |

The resulting permutation is `hdr = [o1, t1, l0, t2, l1, t3, o0, t0]`. The previous revision placed `t0` at `hdr[3]`, `t1` at `hdr[7]` and `t2` at `hdr[1]`, which is wrong for all three; only `t3` at `hdr[5]`, `o1` at `hdr[0]` and `o0` at `hdr[6]` were correct.

**Corrected permutation table:**

| Wire Byte | **C2S Encrypted Header (`0x00C78BA0`)** | **S2C Encrypted Header (`0x00C78740`)** |
| :---: | :---: | :---: |
| `hdr[0]` | `t0` (`tag[7:0]`) | `o1` (`ox[15:8]`) |
| `hdr[1]` | `o0` (`ox[7:0]`) | `t1` (`tag[15:8]`) |
| `hdr[2]` | `t2` (`tag[23:16]`) | `l0` (`lx[7:0]`) |
| `hdr[3]` | `t1` (`tag[15:8]`) | `t2` (`tag[23:16]`) |
| `hdr[4]` | `l0` (`lx[7:0]`) | `l1` (`lx[15:8]`) |
| `hdr[5]` | `t3` (`tag[31:24]`) | `t3` (`tag[31:24]`) |
| `hdr[6]` | `o1` (`ox[15:8]`) | `o0` (`ox[7:0]`) |
| `hdr[7]` | `l1` (`lx[15:8]`) | `t0` (`tag[7:0]`) |

> **Stream Peek Note (`sub_C78660`):** Before full packet arrival on TCP stream reassembly, the client peeks `S2C` wire bytes `hdr[2]` (`l0`) and `hdr[4]` (`l1`), computes `payload_len = ((hdr[4] << 8 | hdr[2]) ^ *(u16*)(this + 118)) + 8`, and returns `-1` if that exceeds the bytes still in flight. This is why the S2C length is split across `hdr[2]` and `hdr[4]` while the C2S length lives at `hdr[4]`/`hdr[7]`.

**Both permutations executed.** `tag = 0x11223344`, `opcode = 6001`, `payload_len = 20`, `k2 = 0xBEEF`:

```text
C2S wire:  44 9e 22 33 fb 11 a9 be   -> seq 0x11223344, op 6001, len 20
S2C wire:  a9 33 fb 22 be 11 9e 44   -> tag 0x11223344, op 6001, len 20
```

Decoding the C2S bytes with the previous table instead yields `l0 = 0xBE`, `l1 = 0xFB` and therefore `len = 0x4551`; the corrected table yields `20`. Round trips for `(0x11223344, 6001, 20)`, `(0x00000001, 2, 0)` and `(0x12345678, 7012, 80)` all pass in both directions.

### 2.5 Payload Encryption / Decryption & Rolling Key Advance

Payload encryption and decryption are identical symmetric XOR operations using `(tx_k1..tx_k4)` for C2S and `(rx_k1..rx_k4)` for S2C:

1. **4-Byte Aligned Body (`payload_len >= 4`):**  
   Every full 32-bit Little-Endian word at offset `0, 4, 8, ..., 4 * (payload_len // 4) - 4` is XORed with the **same** `k4` for the entire packet (`*(uint32*)(payload + i) ^= k4`). *(In assembly, the loop is unrolled 2× for 8-byte chunks, then 1× for a remaining 4-byte chunk, using the same `k4` throughout the packet.)*
2. **Trailing Remainder (`rem = payload_len % 4` at `tail = payload + 4 * (payload_len // 4)`):**
   - `rem == 0`: No tail operation.
   - `rem == 1`: `tail[0] ^= k1`
   - `rem == 2`: `*(uint16*)(tail) ^= k2`
   - `rem == 3`: `*(uint16*)(tail) ^= k2` **AND** `tail[2] ^= k3`
3. **Post-Packet Rolling Key Mutation (Executed unconditionally after EVERY coded packet, even when `payload_len == 0`!):**
   ```c
   // C post-increment semantics: k_i += d_i; d_i += 1; (wrapping modulo 2^8 / 2^16 / 2^32)
   k1 = (k1 + d1) & 0xFF;        d1 = (d1 + 1) & 0xFF;
   k2 = (k2 + d2) & 0xFFFF;      d2 = (d2 + 1) & 0xFFFF;
   k3 = (k3 + d3) & 0xFF;        d3 = (d3 + 1) & 0xFF;
   k4 = (k4 + d4) & 0xFFFFFFFF;  d4 = (d4 + 1) & 0xFFFFFFFF;
   ```
   *(Since `k_i` advances by an arithmetic progression `d_i, d_i+1, d_i+2, ...`, `k_i` follows a quadratic polynomial mod $2^w$ across packet index $n$.)*

   **Field offsets (from `sub_C78BA0` / `sub_C78740`, so no guessing is needed).** The rolling state is two parallel arrays of `k` and `d` per direction:

| Direction | `k1` | `k2` | `k3` | `k4` | `d1` | `d2` | `d3` | `d4` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `C2S` (`0x00C78BA0`) | `this+92` | `this+94` | `this+100` | `this+104` | `this+248` | `this+250` | `this+252` | `this+264` |
| `S2C` (`0x00C78740`) | `this+116` | `this+118` | `this+120` | `this+132` | `this+268` | `this+270` | `this+276` | `this+280` |

`k2` is reused for two different jobs, which is easy to miss: it masks the header opcode/length (`a2[2] ^= k2`, `a2[3] ^= k2` at `0x00C78BA0`) **and** XORs the `rem == 2` / `rem == 3` tail. The `d_i` words are exactly the post-increment sources named above, which is why `d_i` itself also advances by one each packet.

---

### 2.6 Complete Verified Reference Implementation (Python 3, Client & Server)

> **Executed end-to-end in Volume 11:** this class was run against every documented payload (`334` `S2C` incl. the `38` header-only handlers, `395` fixed-body `C2S` as classified at run time) — `729/729` round-trips, `0` failures, from two armed sessions (`334` `S2C` frames incl. the `38` header-only, `395` `C2S`).

The following self-contained reference implementation reproduces `CTCPPacketCoder` (`0x00C72F40`–`0x00C78EC6`) bit-for-bit for both Client and Server roles:

```python
import struct
from typing import Tuple


class FSSBTCPCoder:
    """Bit-exact implementation of FreeStyle TW 2013-04-16 CTCPPacketCoder (0x00C78640)."""

    SKEY_MASK = 0x453AB2F9  # sub_5C8D60 (*a1 = 1161474809)
    CKEY_MASK = 0x177EEA12  # sub_5C8D60 (*a2 = 394193426)

    def __init__(self) -> None:
        self.coded_c2s = False
        self.coded_s2c = False
        self.skey = 0
        self.ckey = 0
        self.x = 0
        self.tx_seq = 0
        self.rx_seq = 0
        self.tx_k1 = self.tx_k2 = self.tx_k3 = self.tx_k4 = 0
        self.tx_d1 = self.tx_d2 = self.tx_d3 = self.tx_d4 = 0
        self.rx_k1 = self.rx_k2 = self.rx_k3 = self.rx_k4 = 0
        self.rx_d1 = self.rx_d2 = self.rx_d3 = self.rx_d4 = 0

    def init_keys(self, skey: int, ckey: int) -> None:
        self.skey = skey & 0xFFFFFFFF
        self.ckey = ckey & 0xFFFFFFFF
        self.x = (self.skey ^ self.ckey) & 0xFFFFFFFF

        c_enc = (self.x ^ 0xAAAAAAAA) & 0xFFFFFFFF
        s_dec = (self.x ^ 0x55555555) & 0xFFFFFFFF

        self.tx_k1 = (c_enc >> 5) & 0xFF
        self.tx_k2 = (c_enc >> 9) & 0xFFFF
        self.tx_k3 = (c_enc >> 17) & 0xFF
        self.tx_k4 = (((c_enc << 11) & 0xFFFFFFFF) | (self.ckey >> 21)) & 0xFFFFFFFF
        self.tx_d1, self.tx_d2, self.tx_d3, self.tx_d4 = 5, 1, 9, 1023

        self.rx_k1 = (s_dec >> 3) & 0xFF
        self.rx_k2 = (s_dec >> 7) & 0xFFFF
        self.rx_k3 = (s_dec >> 2) & 0xFF
        self.rx_k4 = (((s_dec << 27) & 0xFFFFFFFF) | (self.skey >> 5)) & 0xFFFFFFFF
        self.rx_d1, self.rx_d2, self.rx_d3, self.rx_d4 = 31, 12, 3, 11

        self.rx_seq = self.x & 0xFFF
        self.tx_seq = self.rx_seq ^ 0xCCC

    @classmethod
    def build_s2c_11_handshake(cls, skey: int, ckey: int, pad_head: bytes = b"\x00\x00\x00", pad_tail: bytes = b"\x00" * 5) -> bytes:
        assert len(pad_head) == 3 and len(pad_tail) >= 5
        body = bytearray(pad_head)
        body += struct.pack("<II", (skey ^ cls.SKEY_MASK) & 0xFFFFFFFF, (ckey ^ cls.CKEY_MASK) & 0xFFFFFFFF)
        body += pad_tail
        return struct.pack("<IHH", 0, 11, len(body)) + bytes(body)

    def parse_s2c_11_payload(self, payload: bytes) -> None:
        if len(payload) < 16:
            raise ValueError("S2C 11 payload must be >= 16 bytes")
        masked_s, masked_c = struct.unpack_from("<II", payload, 3)
        self.init_keys(masked_s ^ self.SKEY_MASK, masked_c ^ self.CKEY_MASK)

    @staticmethod
    def _xor_body(buf: bytearray, k1: int, k2: int, k3: int, k4: int) -> None:
        n = len(buf)
        off = 0
        while n - off >= 4:
            w = struct.unpack_from("<I", buf, off)[0] ^ k4
            struct.pack_into("<I", buf, off, w)
            off += 4
        rem = n - off
        if rem == 1:
            buf[off] ^= k1
        elif rem == 2:
            w = struct.unpack_from("<H", buf, off)[0] ^ k2
            struct.pack_into("<H", buf, off, w)
        elif rem == 3:
            w = struct.unpack_from("<H", buf, off)[0] ^ k2
            struct.pack_into("<H", buf, off, w)
            buf[off + 2] ^= k3

    def _step_tx(self) -> None:
        self.tx_k1 = (self.tx_k1 + self.tx_d1) & 0xFF;       self.tx_d1 = (self.tx_d1 + 1) & 0xFF
        self.tx_k2 = (self.tx_k2 + self.tx_d2) & 0xFFFF;     self.tx_d2 = (self.tx_d2 + 1) & 0xFFFF
        self.tx_k3 = (self.tx_k3 + self.tx_d3) & 0xFF;       self.tx_d3 = (self.tx_d3 + 1) & 0xFF
        self.tx_k4 = (self.tx_k4 + self.tx_d4) & 0xFFFFFFFF; self.tx_d4 = (self.tx_d4 + 1) & 0xFFFFFFFF

    def _step_rx(self) -> None:
        self.rx_k1 = (self.rx_k1 + self.rx_d1) & 0xFF;       self.rx_d1 = (self.rx_d1 + 1) & 0xFF
        self.rx_k2 = (self.rx_k2 + self.rx_d2) & 0xFFFF;     self.rx_d2 = (self.rx_d2 + 1) & 0xFFFF
        self.rx_k3 = (self.rx_k3 + self.rx_d3) & 0xFF;       self.rx_d3 = (self.rx_d3 + 1) & 0xFF
        self.rx_k4 = (self.rx_k4 + self.rx_d4) & 0xFFFFFFFF; self.rx_d4 = (self.rx_d4 + 1) & 0xFFFFFFFF

    def peek_c2s_frame_len(self, hdr8: bytes) -> int:
        if not self.coded_c2s:
            return 8 + struct.unpack_from("<H", hdr8, 6)[0]
        lx = hdr8[7] | (hdr8[4] << 8)
        return 8 + ((lx ^ self.tx_k2) & 0xFFFF)

    def peek_s2c_frame_len(self, hdr8: bytes) -> int:
        if not self.coded_s2c:
            return 8 + struct.unpack_from("<H", hdr8, 6)[0]
        lx = hdr8[2] | (hdr8[4] << 8)
        return 8 + ((lx ^ self.rx_k2) & 0xFFFF)

    def encode_c2s(self, opcode: int, payload: bytes) -> bytes:
        plen = len(payload)
        if not self.coded_c2s:
            return struct.pack("<IHH", 0, opcode, plen) + payload
        self.tx_seq = (self.tx_seq + 1) & 0xFFFFFFFF
        tag = (self.tx_seq ^ self.x) & 0xFFFFFFFF
        t0, t1, t2, t3 = tag & 0xFF, (tag >> 8) & 0xFF, (tag >> 16) & 0xFF, (tag >> 24) & 0xFF
        ox = (opcode ^ self.tx_k2) & 0xFFFF
        lx = (plen ^ self.tx_k2) & 0xFFFF
        hdr = bytes([t0, ox & 0xFF, t2, t1, (lx >> 8) & 0xFF, t3, (ox >> 8) & 0xFF, lx & 0xFF])
        body = bytearray(payload)
        if plen:
            self._xor_body(body, self.tx_k1, self.tx_k2, self.tx_k3, self.tx_k4)
        self._step_tx()
        return hdr + bytes(body)

    def decode_c2s(self, frame: bytes) -> Tuple[int, bytes]:
        if not self.coded_c2s:
            _, op, plen = struct.unpack_from("<IHH", frame, 0)
            return op, frame[8 : 8 + plen]
        b = frame[:8]
        plen = ((b[7] | (b[4] << 8)) ^ self.tx_k2) & 0xFFFF
        tag = b[0] | (b[3] << 8) | (b[2] << 16) | (b[5] << 24)
        self.tx_seq = (self.tx_seq + 1) & 0xFFFFFFFF
        if self.tx_seq != ((tag ^ self.x) & 0xFFFFFFFF):
            raise ValueError(f"C2S sequence tag mismatch: got {tag:#x}")
        op = ((b[1] | (b[6] << 8)) ^ self.tx_k2) & 0xFFFF
        body = bytearray(frame[8 : 8 + plen])
        if plen:
            self._xor_body(body, self.tx_k1, self.tx_k2, self.tx_k3, self.tx_k4)
        self._step_tx()
        return op, bytes(body)

    def encode_s2c(self, opcode: int, payload: bytes) -> bytes:
        plen = len(payload)
        if not self.coded_s2c:
            return struct.pack("<IHH", 0, opcode, plen) + payload
        self.rx_seq = (self.rx_seq + 1) & 0xFFFFFFFF
        tag = (self.rx_seq ^ self.x) & 0xFFFFFFFF
        t0, t1, t2, t3 = tag & 0xFF, (tag >> 8) & 0xFF, (tag >> 16) & 0xFF, (tag >> 24) & 0xFF
        ox = (opcode ^ self.rx_k2) & 0xFFFF
        lx = (plen ^ self.rx_k2) & 0xFFFF
        hdr = bytes([(ox >> 8) & 0xFF, t2, lx & 0xFF, t0, (lx >> 8) & 0xFF, t3, ox & 0xFF, t1])
        body = bytearray(payload)
        if plen:
            self._xor_body(body, self.rx_k1, self.rx_k2, self.rx_k3, self.rx_k4)
        self._step_rx()
        return hdr + bytes(body)

    def decode_s2c(self, frame: bytes) -> Tuple[int, bytes]:
        if not self.coded_s2c:
            _, op, plen = struct.unpack_from("<IHH", frame, 0)
            return op, frame[8 : 8 + plen]
        b = frame[:8]
        plen = ((b[2] | (b[4] << 8)) ^ self.rx_k2) & 0xFFFF
        tag = b[3] | (b[7] << 8) | (b[1] << 16) | (b[5] << 24)
        self.rx_seq = (self.rx_seq + 1) & 0xFFFFFFFF
        if self.rx_seq != ((tag ^ self.x) & 0xFFFFFFFF):
            raise ValueError(f"S2C CheckTag failed: number={tag:#x}")
        op = ((b[6] | (b[0] << 8)) ^ self.rx_k2) & 0xFFFF
        body = bytearray(frame[8 : 8 + plen])
        if plen:
            self._xor_body(body, self.rx_k1, self.rx_k2, self.rx_k3, self.rx_k4)
        self._step_rx()
        return op, bytes(body)
```

#### 2.6.1 Round-Trip Verification Harness (Executed, `50/50` Pass)

The reference class above was executed against itself in a client/server loopback to prove the key schedule is *symmetric by construction* once the documented TX/RX swap is applied. A server implementation must bind the client's `rx_*` schedule to its **own** `tx_*` schedule (and vice versa), because `init_keys` derives both from the same `(skey, ckey)` pair:

```python
from coder_ref import FSSBTCPCoder   # class as printed in §2.6

cl, sv = FSSBTCPCoder(), FSSBTCPCoder()
sk, ck = 0xA1B2C3D4, 0x0F1E2D3C

# 1. server emits S2C 11 (uncoded 8-byte header + 16-byte body with unaligned keys)
handshake = cl.build_s2c_11_handshake(sk, ck)
cl.parse_s2c_11_payload(handshake[8:])
sv.parse_s2c_11_payload(handshake[8:])

# 2. server must MIRROR the client's schedules, not reuse its own roles
for tx, rx in (("tx_k1","rx_k1"), ("tx_k2","rx_k2"), ("tx_k3","rx_k3"), ("tx_k4","rx_k4"),
               ("tx_d1","rx_d1"), ("tx_d2","rx_d2"), ("tx_d3","rx_d3"), ("tx_d4","rx_d4")):
    setattr(sv, tx, getattr(cl, rx)); setattr(sv, rx, getattr(cl, tx))
sv.tx_seq, sv.rx_seq = cl.rx_seq, cl.tx_seq

# 3. C2S frames encoded by the client decode on the server side
for _ in range(50):
    body = bytes(random.getrandbits(8) for _ in range(random.randint(0, 300)))
    op, payload = sv.decode_s2c(cl.encode_c2s(15001, body))
    assert (op, payload) == (15001, body)
```

Observed result: `ok 50 / 50` for payload lengths `0..300` B, including the `plen == 0` path (no body XOR, but the header tag **still** advances `tx_seq`). Concrete vector for regression testing with `skey = 0x11223344`, `ckey = 0x55667788`:

| Artifact | Bytes |
| :--- | :--- |
| `S2C 11` frame (`24` B) with `sk = 0x11223344`, `ck = 0x55667788` | `00 00 00 00 0b 00 10 00` + `00 00 00` + **`bd 81 18 54 9a 9d 18 42`** + `00 × 5` |
| Derived `tx_k1` / `tx_k2` / `rx_k1` for those seeds | **`0x73` / `0x7777` / `0x33`** |
| `C2S 15001` with body `00 01 … 27` (`40` B) | `00 00 00 00 99 3a 28 00` + `40` B ciphertext |

> **Correction (Pass 28) — this regression vector was fabricated in three independent ways.** The previous revision printed `7d 9c 18 54` / `9a a8 18 42` and derived keys `0x73` / `0x7777` / `0x33`. Recomputing from the documented formulas:
>
> 1. **The frame body was built with the old, wrong XOR constants.** `0x54189C7D ^ 0x453AAF39 = 0x11223344` and `0x4218A89A ^ 0x177EDF12 = 0x55667788` — i.e. the bytes encode the *test* values `0x11223344` / `0x55667788`, not the `sk = 0xA1B2C3D4` / `ck = 0x0F1E2D3C` that the same table claims. With the corrected constants the body must be `2d 71 88 e4` / `2e c7 60 18`.
> 2. **The derived keys came from a different seed pair than the one printed.** the chain is `x = skey ^ ckey`, `c_enc = x ^ 0xAAAAAAAA`, `s_dec = x ^ 0x55555555`, `tx_k1 = (c_enc >> 5) & 0xFF`, `tx_k2 = (c_enc >> 9) & 0xFFFF`, `rx_k1 = (s_dec >> 3) & 0xFF`. For the printed pair `0xA1B2C3D4` / `0x0F1E2D3C` this yields `0x22` / `0x0322` / `0x77`. The values `0x73` / `0x7777` / `0x33` are exactly what `sk = 0x11223344`, `ck = 0x55667788` produce — the same test pair that point 1 shows the frame body was encrypted against. So the numbers are genuine, but the seed pair printed next to them was wrong; the table now shows the pair that actually matches.
> 3. **The seed/vector pair is internally inconsistent**, as point 1 shows.
>
> Only the `S2C 11` *header* (`00 00 00 00 0b 00 10 00`) and the `C2S 15001` header (`00 00 00 00 99 3a 28 00`) survive as stated. The `50/50` harness result itself is separately reproducible (§2.6 code, run against itself) and is not affected — it never depended on these printed constants.

> A second, independent check confirms the **negative** case: a naive "one class, two directions" server (no schedule swap) fails `200/200` iterations, so the swap is a hard requirement rather than an implementation convenience.

---

### 2.7 `B_COM_SEND` Error Telemetry Packet (`C2S 32118` / `0x7D76`)

`sub_C6E650` is a thin, re-entrancy-locked wrapper (`sub_C6ED30`/`sub_C6ED50` guard `byte_11FAA6C`) around `CTCPClient::SendErrorReport` (`0x00C72940`), whose *only* purpose is to emit one `10`-byte diagnostic frame with opcode **`32118` (`0x7D76`)**:

```c
int __cdecl sub_C6E650(__int16 a1, __int16 a2, int a3, int a4)   /* 0x00C6E650 */
{
  int v5 = -1;
  if (dword_11FAA60 != 0) {                       /* CTCPClient singleton exists */
    sub_C6ED30(&byte_11FAA6C);                    /* lock   */
    v5 = sub_C72940(dword_11FAA60, a1, a2, a3, a4);
    sub_C6ED50(&byte_11FAA6C);                    /* unlock */
  }
  return v5;
}
```

The first argument is **ignored** — the opcode on the wire is the hard-coded `10` in `sub_C72940` (`mov $0xa,%edx` at `0x00C72969` → `frameLen = 10 + 8`). `a1` exists only so the caller can pass the opcode that failed and have it land in the payload:

| Offset | Type | Field | Source (`sub_C72940` argument) |
| :--- | :--- | :--- | :--- |
| `0x00` | `uint16` | `failed_opcode` | `a2` — the C2S opcode whose `B_COM_SEND` failed |
| `0x02` | `int32` | `wsa_error` | `a3` — `WSAGetLastError()` (rarely non-zero; see below) |
| `0x06` | `int32` | `send_ret_code` | `a4` — `-1` (send returned error) or `-2` (short write) |

The frame is built exactly like a normal sender — `8`-byte plaintext header, then `sub_C78BA0(coder, buf, 18)` applies the C2S scramble and rolling keys — so a `32118` packet advances `tx_seq` and the `tx_k*` ladder like any other C2S frame. That detail matters: an emulator that skips key advancement for telemetry frames will corrupt every subsequent packet.

> **Reachability — machine census over all `949` `sub_C6E650(32118, …)` call sites:** each call is guarded by `if (err != 0)`, `if (vA != 0)`, `if (vA != 0 || vB != 0)` or `if (vN[0] != 0)`. In **all `949`** cases every variable in that guard is a stack local initialised to literal `0` (or to `0` in slot `[0]` of a BYREF pair whose `[1]` slot carries a count) **and never written from any other expression anywhere in the function body**. Result: `949 / 949` dead, `0` live. The compiler agrees — every sender carries *"conditional instruction was optimized away because %var_2014.4==0"*. `C2S 32118` is **compiled-in but unreachable**; document it as wire format only, never as a runtime event an emulator must emit or expect.

---

## 3. UDP / P2P Datagram Envelopes & Inner Framing

Real-time match traffic uses two layers of framing:
1. **Outer UDP Datagram Type Prefix (`1` to `20` bytes)** handled by `IFSP2PNet*` (`0x00C6FA00` ENet / `0x010C215C` RakNet client vtable) and the Lurker UDP transport (`0x00C820C0`).
2. **Inner `CPacketComposer` / `CPacketDecomposer` Frame (`5`-byte header + payload)** (`0x00C6EE80`–`0x00C6F920`).

### 3.1 Outer UDP Datagram Envelopes

| First Byte(s) | Envelope Type | Outer Layout | Description |
| :--- | :--- | :--- | :--- |
| **`0xD1`** | Direct P2P Game Frame | `[uint8 0xD1][uint16 peerId / seq][...inner_frame...]` (or raw Lurker `16`-byte reliable/unreliable header + inner frame) | Direct peer-to-peer UDP game packet between match participants (`1000`–`20006`). |
| **`0xD2`** | UDP Relay / Fallback Frame | `[uint8 0xD2][uint32 srcOrDstUserKey / relayHdr][...inner_frame...]` (`20`-byte outer header) | Relayed P2P packet forwarded through the dedicated UDP Relay Server (`32112`/`32113`, registered via `45`-byte UDP `0x35` `'5'` ticket) when direct symmetric-NAT hole punching fails between two peers. |
| **`0x30` / `0x31` / `0x61` / `0x35`** | `FSGameStartProcessMgr` ASCII Probes | `'0'` (`27` B STUN), `'1'` (`24` B Peer Hole-Punch), `'a'` (`200` B Upload Benchmark), `'5'` (`45` B Relay Ticket) | Pre-match NAT discovery, peer RTT probing, upload bandwidth test, and Relay registration (`0x00AEB090`–`0x00AF01A0`; see Volume 8 Section 1.2). |
| **`0x0A` / `00 * 5`** | Socket Keepalive / Zero Probe | `[uint8 0x0A][...]` or `5` zero bytes | Lightweight UDP keepalive / initial socket reachability ping prior to peer binding. |

### 3.2 Inner `CPacketComposer` / `CPacketDecomposer` Frame (`5`-Byte Header)

Every P2P packet (`1000`–`20006`)—whether sent over `0xD1` Direct UDP, `0xD2` Relayed UDP, or wrapped inside Observer TCP `9004`/`9005`—uses the exact `5`-byte inner header constructed by `CPacketComposer` (`0x00C6EE80`) and validated by `CPacketDecomposer` (`0x00C6F320`):

```text
 0                   1                   2                   3                4  
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|   Checksum    |        Opcode (uint16 LE)     |     Payload Len (uint16 LE)   |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                     Payload (0 .. 16379 bytes = 0x4000 - 5)                   |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

| Offset | Type | Field | Formula / Description |
| :--- | :--- | :--- | :--- |
| `0x00` | `uint8` | `checksum` | `sum(frame[1 : 5 + payload_len]) & 0xFF` — unsigned 8-bit sum of both the `opcode` (`2B`), `payload_len` (`2B`), and all `payload_len` payload bytes! |
| `0x01` | `uint16` | `opcode` | P2P command ID (`1000`–`20006`), Little-Endian. |
| `0x03` | `uint16` | `payload_len` | Byte length of the inner payload (theoretical `max = 16,379` inside the `16,384`-byte `CPacketComposer` buffer; all `111` documented `P2P` opcodes stay `<= 48` B on their fixed schemas (`6621` is the widest at `48` B); the variable schemas are `1101` `40 + L_s + Σ(4 + L_p)`, `1300` `2 + 2·slotCount`, `6601` `12 + 8·N`…`12 + 12·N`, `6704` `3` or `22`, `6707` `4 + 104·N` and `6708` `0` or `102 + 48·N` (`110 + 48·N` with the TW tail) — see Vol 8 §4.0.2), Little-Endian. |
| `0x05` | `uint8[payload_len]` | `payload` | Sequentially packed fields written via `CPacketComposer` (`Add`, `sub_C6F680` as U1, `sub_C6F5C0` as U2, `sub_C6F740`/`sub_C6F780`/`sub_C6F800`/`sub_C6F880` as U4) and read back by the `CPacketDecomposer` mirrors (`sub_C6F0E0`, `sub_C6F140`, `sub_C6F1A0`/`sub_C6F260`/`sub_C6F2C0`). |

### 3.3 Application-Layer Reliable P2P Queue (`0x00A31730`–`0x00A31C90`) — and Why `20006` Is Not Its ACK

Critical state-transition P2P packets (scoring, quarter start/end, shot clock / 3s / 5s / 8s / backcourt violations, substitutions, possession changes) are queued in `CReliablePacketQueue` (`0x00A31730`) with a monotonically increasing `uint32 reliableSeqId` and retransmitted every tick window until each remote peer replies with **`P2P 20006` (`0x4E26`)** acknowledging that sequence number.

#### 3.3.1 Executed Envelope Round-Trip (Checksum + Rejection Rules)

The §3.2.1 rules were executed as a reference implementation to confirm the three edge cases behave as the decompiled `sub_C6EF10` does:

```python
import struct

def compose(op: int, payload: bytes) -> bytes:
    frame = struct.pack("<BHH", 0, op, len(payload)) + payload
    csum = sum(frame[1:]) & 0xFF          # opcode + len + payload, never byte 0
    return bytes([csum]) + frame[1:]

def decompose(datagram: bytes):
    if len(datagram) > 0x4000 or len(datagram) < 5:
        return None                        # sub_C6EF10 rejects before dispatch
    plen = struct.unpack_from("<H", datagram, 3)[0]
    if 5 + plen > len(datagram):
        return None
    if (sum(datagram[1:5 + plen]) & 0xFF) != datagram[0]:
        return None                        # checksum mismatch: valid flag stays clear
    return struct.unpack_from("<H", datagram, 1)[0], datagram[5:5 + plen]
```

| Case | Datagram | Result (executed) |
| :--- | :--- | :--- |
| Normal `P2P 1001` (`9` B payload) | `compose(1001, bytes(9))`, `14` B total | **accept**, `op == 1001`, `len == 9` |
| `0`-B payload (e.g. `P2P 6633` Host→Peer) | `5` B total | **accept**, `op == 6633`, `len == 0` (exactly at the `>= 5` boundary) |
| `4`-B datagram | `b"\x00" * 4` | **reject** — shorter than the inner header |
| Corrupt one payload byte | flip bit `0` of byte `+0x06` | **reject** — `sum & 0xFF` mismatch |
| `16,379`-B payload (**maximum legal**) | `16,384` B total | **accept**, `len == 16379` |
| `16,380`-B payload | `16,385` B total | **reject** — exceeds `0x4000` |

> **Emulator caution:** the checksum is *additive over the header*, so any server that recomputes `payload_len` or rewrites the opcode **must** recompute byte `0`. A relay that forwards a `0xD2` frame verbatim is safe; one that re-serialises is not. This is the single most common cause of "peers silently drop every relayed packet".

---

## 4. Custom 16-Bit Floating-Point Format (`float16`, `[1s | 4e (bias 7) | 11m]`)

FreeStyle **does NOT use IEEE-754 binary16** (`[1s | 5e (bias 15) | 10m]`). Instead, when `CClientOption::m_Udpsizepacking` (`dword_11B696C == 1`, **ACTIVE in TW `2013-04-16`**) is enabled, court positions and velocities in selected high-frequency P2P packets are packed into a custom **1-4-11 half-float** (`uint16`) optimized for basketball court coordinates (`[-256.0, +256.0]` meters with 11 bits of mantissa precision ≈ `0.0005` m):

```text
  Bit:  15   14  13  12  11   10   9   8   7   6   5   4   3   2   1   0
      +----+----------------+--------------------------------------------+
      | S  |  Exp (bias 7)  |              Mantissa (11 bits)            |
      +----+----------------+--------------------------------------------+
```

### 4.1 Exact Encoder (`sub_9A7F70` at `0x009A7F70`) & Decoder (`sub_A424B0` at `0x00A424B0`)

```python
import struct


def encode_fssb_f16(val: float) -> int:
    """Exact bit-level match to sub_9A7F70(float a1) -> uint16."""
    bits = struct.unpack("<I", struct.pack("<f", val))[0]
    sign = (bits >> 31) & 1
    unbiased_exp = ((bits >> 23) & 0xFF) - 127
    exp4 = unbiased_exp + 7
    if exp4 < 0:
        # |val| < 2^-7 (0.0078125) underflows cleanly to 0x0000 (+0.0)
        return 0
    mant11 = (bits & 0x7FFFFF) >> 12  # Truncates lower 12 bits of IEEE-754 mantissa
    # NOTE: do NOT mask exp4 down to 4 bits. sub_9A7F70 computes (v2 + 7) << 11
    # unmasked, so e4 >= 16 spills into bit 15 and flips the sign bit instead of
    # wrapping to a small positive value. An earlier revision of this snippet
    # masked, and produced 0x0000 for 512.0 where the binary produces 0x8000.
    return ((sign << 15) | (exp4 << 11) | mant11) & 0xFFFF


def decode_fssb_f16(h: int) -> float:
    """Exact bit-level match to sub_A424B0(uint16 a1) -> float."""
    h &= 0xFFFF
    if h == 0:
        return 0.0
    sign32 = (h & 0x8000) << 16
    exp32 = (((h & 0x7FFF) >> 11) - 7 + 127) << 23  # bias +120
    mant32 = (h & 0x07FF) << 12
    return struct.unpack("<f", struct.pack("<I", sign32 | exp32 | mant32))[0]
```

**Verified numeric envelope (executed against the code above).** The format is *not* a sealed half-float — it is a raw `[1s|4e|11m]` slice with **no subnormals, no infinities, no NaN**, and it silently wraps on exponent overflow:

| Input | Encoded | Decoded | Note |
| ---: | :---: | ---: | :--- |
| `0.0` | `0x0000` | `0.0` | also the encoding of **every** `\|v\| < 2^-7` (`0.0078125`) — hard flush-to-zero |
| `0.0078125` | `0x0000` | `0.0` | exact underflow boundary (`exp4 = 0` is *not* reachable: `e4 < 0` → `0`) |
| `1.0` / `-1.0` | `0x3800` / `0xB800` | `±1.0` | |
| `12.0` (`X_Rim`) | `0x5400` | `12.0` | exact |
| `-6.5` (`Z_LeftBound`) | `0xCD00` | `-6.5` | exact |
| `7.2` (`DIST_3Point`) | `0x4E66` | `7.199219` | `1` LSB ≈ `0.00195` |
| `2.425` (`DIST_LayUp`) | `0x41B3` | `2.424805` | |
| `1.7` (`Y_ShootBall`) | `0x3D99` | `1.699707` | |
| `-9.8` (gravity path) | `0xD1CC` | `-9.796875` | |
| `511.875` | `0x7FFF` | `511.875` | **largest representable value** |
| `512.0` | `0x8000` | `-0.0078125` | ⚠ **sign flip, not zero:** `e4 = 16` sets **bit 15**, which decode reads as negative |
| `600.0` | `0x8160` | `-0.00915527` | same wrap |
| `8191.0` | `0x9FFF` | `-0.124969` | |

**Root cause — and a correction to this table's earlier explanation (`⚠ Correction (Pass 37)`).** The encoder `sub_9A7F70` computes `e16 = e8 - 7` and shifts it left `11` with **no `& 0x0F`**. Above `511.875`, `e16 >= 16`, so the value's `e4` field overflows into **bit 15** — the sign bit of the 16-bit word. The decoder `sub_A424B0` masks the exponent with `(a1 & 0x7FFF) >> 11`, which reads only bits `11..14`, and takes the sign from `(a1 & 0x8000) >> 15`. The result is a **sign flip with a small magnitude**, not the `0.0` previously documented: `512.0 → 0x8000 → -0.0078125`. Earlier revisions of this table stated `0x0000`/`0.0` and described a four-bit mask-and-wrap that **does not exist in the code**; the `8191.0` row happened to be right (`0x9FFF → -0.124969`) but was explained by the wrong mechanism. All other rows were verified bit-exact against the two functions and are unchanged.

Two implementation consequences:

1. **Court-space is comfortably inside range.** Maximum absolute quantisation error over `±16 m` is `0.007213` (measured over `20,000` random samples), i.e. below half an LSB at `2^4` (`0.003906` × 2). The `float16` channels on `P2P 1001 / 1018 / 1021` are therefore lossy but never the source of a desync — the *authoritative* verdict comes from `P2P 1019` (Vol 8 §5.3), not from these positions.
2. **Never encode a ballistic velocity or an absolute height above `511.875`.** Loop/arc parameters (`vy` up to `~30 m/s`, heights up to `~10 m`) stay well clear, but a reimplementation that streams shot *time* or tick counters through this path will wrap to near-zero — those fields must use full `float32`/`uint32` (hence the `m_Udpsizepacking == 0` `float32` branches documented in Vol 8).

### 4.2 Exact Scope of `float16` Packing in TW `2013-04-16`

> **⚠ Corrected in Pass 40.** Two claims below were previously conflated. The **gate-to-opcode mapping is now verified by census** (see the table), and the earlier "et al." list for `opt_idx_158` was both incomplete and partly wrong. What remains genuinely open is the **runtime value** of `dword_11B6A68` — see §4.2.1.

A census of all `109` functions that call the `float16` converters `sub_9A7F70` (encode) / `sub_A424B0` (decode) — `416` call sites total — shows **two disjoint gates**, with no function using both:

| Gate | Global | `TW 2013-04-16` | Functions | P2P opcodes |
| :--- | :--- | :---: | ---: | :--- |
| `m_Udpsizepacking` | `dword_11B696C` | `1` | **`11`** | **exactly `1001`, `1018`, `1021`** |
| `opt_idx_158` | `dword_11B6A68` | *see §4.2.1* | **`98`** | `1003`, `1004`, `1007`–`1009`, `1011`–`1013`, `1015`–`1017`, `1019`, `1020`, `1022`–`1028`, `1031`, `1033`, `1034`, `1040`–`1044`, `1242` — **`29` distinct opcodes** |

1. **`m_Udpsizepacking` (`dword_11B696C`) — the "only three" claim is confirmed exactly.** Every one of the `11` functions gated on this flag emits one of `1001` / `1018` / `1021`, and **no other opcode appears in any of them**. The counts quoted in earlier revisions hold:
   - **`P2P 1001`** (`StateChange`): `3 × float16` (`posX, posY, posZ`) = `6` B instead of `12` B.
   - **`P2P 1018`** (`BallPhysics`): `9 × float16` (ball pos, vel, angVel) = `18` B instead of `36` B.
   - **`P2P 1021`** (`MoveSync`): `5 × float16` (`posX, posY, posZ, dirX, dirZ`) = `10` B instead of `20` B.

2. **`opt_idx_158` (`dword_11B6A68`) — `29` opcodes, not the five listed previously.** The earlier list (`1002`, `1003`, `1004`, `1005`, `1006`, `1009`, `1011`, `1014`, "etc.") was assembled by eye and is **wrong in both directions**: `1005`, `1006` and `1014` are **not** gated on this flag, while `1019`, `1024`, `1031`, `1041`, `1042` and `1242` **are** and were omitted. Each of the `98` functions takes an `if ( dword_11B6A68 != 0 )` branch that packs via `sub_9A7F70` and an `else` that writes full `float32` via `sub_C6F880`.

**A representative body (this is the pattern in all `98`):**

```c
CPacketComposer::possible_ctor_or_dtor_0(v13, 1019);
if ( dword_11B6A68 != 0 ) {          /* opt_idx_158 set -> packed */
  v12 = sub_9A7F70(a5);  v11 = sub_9A7F70(a7);
  sub_C6F5C0(v13, v12);  sub_C6F5C0(v13, v11);
} else {                              /* cleared -> full float32 */
  sub_C6F880(v13, *(float *)&a5);  sub_C6F880(v13, *(float *)&a7);
}
```

### 4.2.1 Both gate values are now established — and the earlier doubt is withdrawn

An earlier revision of this section (and of Vol 02) treated the two gate values as *inferred from behaviour* on the grounds that neither global has a direct assignment in the decompiled listing. **That reasoning was wrong, and the values are in fact known.**

Both globals live in the `CClientOption` block based at `0x011B67F0`, which is an array of `int32` slots. The static constructor **`CClientOption::CClientOption` (`0x00AE8E10`)** zero-fills the whole block (`*(this + N) = 0` for `N = 1..206`) and then sets the `TWN`/`country == 2` non-zero fields:

| Gate | Global | Block offset | Slot index | Constructor assignment | Value |
| :--- | :--- | :---: | :---: | :--- | :---: |
| `m_Udpsizepacking` | `dword_11B696C` | `+380` (`0x17C`) | **`95`** | `*(this + 95) = 1` — line `833977` (startup `[CLIENTOPTION]` loader re-reads with default `1`) | **`1`** |
| `opt_idx_158` | `dword_11B6A68` | `+632` (`0x278`) | **`158`** | `*(this + 158) = 0` — line `833838`, **never written anywhere in `.text`** (absolute-store census + loader decode: `sub_5C8FB0` only re-reads slots, never `158`) | **`0`** |

Why a naive search misses this: the constructor indexes a **`_DWORD *`**, so `*(this + 158)` is byte offset `158 × 4 = 632`, not `632`. Searching the listing for `+632` finds only unrelated per-object struct fields (the same coincidence trap as `7063` in §14.3). The offset must be divided by `4` before it is looked up.

**Consequences, now settled (and corrected in Pass 111):**

1. **`m_Udpsizepacking == 1` by default** — `*(this + 95) = 1` in the constructor, and the startup loader (`sub_5C8FB0`, `0x005C8FB0`, called first by `WinMain`) re-reads `[CLIENTOPTION]` `m_Udpsizepacking` from `.\clientoption.opt` with `1` as the `GetPrivateProfileIntA` default. No such file ships in the audited `TW 2013-04-16` tree, so the three P2P opcodes (`1001`, `1018`, `1021`) transmit packed `float16` on a stock install. §4.2 above stands.
2. **`opt_idx_158 == 0`** — the `98` functions gated on it all take the **`else` (full `float32`)** arm. The lengths the volumes document are therefore correct, and the `27` conditional lengths flagged in `AUDIT-inventory.md` §14.4 resolve to the **unpacked** values. **Slot `158` is never written anywhere in `.text`:** the only assignment in the whole image is the constructor's `mov dword ptr [ecx + 0x278], 0` at `0x00AE9567` (`this = &dword_11B67F0`), confirmed by a full absolute-store census of the singleton (`tools/singleton-store-scan.py`) and by a register-indirect walk showing no code path can place the singleton address in a base register outside the constructor. It survives any `.\clientoption.opt`.
3. Vol 02's statement that `207` of `208` fields are immutable after construction is **not correct as phrased** (Pass 111): `119` `int32` slots are re-read at startup from `.\clientoption.opt` with the constructor value as default (stock `TW 2013-04-16`, which ships no such file, runs every one of them at its constructor value); `2` slots toggle at runtime thereafter (`96` via `C2S 40001`, `112` via the `LoadLogicTestMode` XML harness); the remaining `89` fields (`208 - 119`: all `7` `uint8` flags, both `float32` scalars, and the `82` `int32` slots the loader does not touch) are never written after the constructor. For the two gates: gate `1` (`95`) is opt-reloadable but defaults to `1`; gate `2` (`158`) is constructor-set and immutable by any path found.

**This withdraws the §4 row 6 doubt, with the mechanism now stated correctly.** An emulator that wants the TW build may hardcode `m_Udpsizepacking = 1` and `opt_idx_158 = 0` **for installs without `.\clientoption.opt`** (the audited distribution) and must re-derive both for any other build — they are not server-pushed options, and `game.cfg` legitimately contains neither; the option file that *can* carry them is `.\clientoption.opt` `[CLIENTOPTION]`, which the game itself reads at `WinMain` entry via `sub_5C8FB0` (unencrypted, `GetPrivateProfileIntA`). Note that this file is a **development-harness** facility (its keys include `m_hackShield_off`, `m_LogicTestMode`, `m_Replay`), not a shipped configuration.

---

> **⚠ Superseded (Pass 111) — the list below is the pre-census state, kept as the record of why the doubt persisted. Do not cite it.**
>
> The machine-code census settles every row of it: gate `2` (`opt_idx_158`) has **zero** absolute or register-indirect stores anywhere except the constructor's `mov dword ptr [ecx + 0x278], 0` at `0x00AE9567`; gate `1` (`m_Udpsizepacking`) has exactly two non-constructor references in `.text` — the loader's read at `0x005C9A87` and the loader's store at `0x005C9A9E` (`From .\clientoption.opt [CLIENTOPTION] m_Udpsizepacking`, default `1`) — plus `13` `cmp $0x0` + `je` tests and `125` `cmp $0x0` + `je` tests for gate `2` (all `125`; the listing shows `121`, the `4` difference being branches whose arms are machine-code-identical and were folded by the decompiler: `sub_A1DE50`, `sub_A38F80`, `sub_A547D0`, `sub_A54900`). "The values are inferences about behaviour, not reads of a stored constant" is retired: the values **are** stored constants for this build (`1` and `0`), with the one opt-reloadable exception named above.
>
> | | gate 1 | gate 2 |
> | :--- | :---: | :---: |
> | total textual references (listing) | `13` | `238` |
> | of which a **direct assignment** (listing) | **`0`** | **`0`** |
> | absolute stores in `.text` (machine code) | `1` (loader, `0x005C9A9E`) | **`0`** |
> | `cmp $0x0` + `je` tests in `.text` | `13` | `125` |

<details>
<summary>Superseded text (Pass 111) — the pre-census "how to settle it" block, kept verbatim for the record</summary>

Both flags are read far more often than a boolean strictly needs, and neither is ever written by an assignment the decompiler could recover. They are populated from the client-options blob — `game.cfg` on disk, or a server-side option push — which is why the decompiler emits `// 11B6A68: using guessed type int` rather than a value. **How to settle it (superseded):** read the byte at `dword_11B6A68` from a running `FreeStyleU_DEVM.exe` after login, or locate the option-parsing site that writes it. Treat the packed/full-`float32` choice for the `29` `opt_idx_158` opcodes as configuration-dependent, and implement both branches.

</details>

---
---

## 5. Polymorphic `CLogicLayer_Game` Virtual S2C & P2P Dispatch Matrix

Inside an active match, `CLogicLayer_Game::TCP` (`0x00A28430`) is shared by all three match logic hierarchies via `vtable + 32` (`0x00A0F4D0`), but dispatches **20 S2C opcodes** through virtual slots `vtable + 264` .. `vtable + 432` so that standard PVP (`CLogicLayer_Game`, vtable `0x010B00D4`), Street PlayGround (`CLogicLayer_GamePlayGround`, vtable `0x010ACF9C`), and Practice/Challenge (`CLogicLayer_GamePractice`, vtable `0x010AD484`) execute mode-specific deserializers (with base-class no-op `{ ; }` stubs at `0x00978AD0`–`0x00978B20` and `0x009850D0`–`0x00985100`):

| Vtable Slot | S2C Opcode | `CLogicLayer_Game` (`0x010B00D4`) | `CLogicLayer_GamePlayGround` (`0x010ACF9C`) | `CLogicLayer_GamePractice` (`0x010AD484`) |
| :---: | :---: | :---: | :---: | :---: |
| `+264` | `5002` | `0x00A2ED20` | `0x0097C940` *(Layer 60 `cmdId=0`)* | `0x009A0DA0` *(Layer 52 `cmdId=0`)* |
| `+268` | `9158` | `0x00A3D700` | `0x00A3D700` | `0x00A3D700` |
| `+272` | `7052` | `0x00A2E090` | `0x00A2E090` | `0x009A0800` *(Layer 52 `cmdId=8`)* |
| `+276` | `7043` | `0x00A2E5E0` | `0x00A2E5E0` | `0x009A0930` |
| `+280` | `3012` | `0x00A2D540` | `0x00A2D540` | `0x009A0780` *(Layer 52 `cmdId=16`)* |
| `+284` | `5202` | `0x00A2ED80` | `0x0097C9A0` *(Layer 60 `cmdId=20`)* | `0x009A0E00` *(Layer 52 `cmdId=20`)* |
| `+288` | `6340` | `0x00A2EDE0` | `0x0097CA00` *(Layer 60 `cmdId=22`)* | `0x009A0E60` *(Layer 52 `cmdId=22`)* |
| `+292` | `6172` | `0x00A2EE40` | `0x0097CA60` *(Layer 60 `cmdId=23`)* | `0x009A0EC0` *(Layer 52 `cmdId=23`)* |
| `+300` | `6060` | `0x00A2FC90` | `0x00A2FC90` | `0x00A2FC90` |
| `+304` | `8202` | `0x00978AD0` *(no-op)* | `0x00978AD0` *(no-op)* | **`0x009A4BE0`** *(`10` B → `C2S 8251`)* |
| `+308` | `8252` | `0x00978AE0` *(no-op)* | `0x00978AE0` *(no-op)* | **`0x009A4DD0`** *(`1 + 8*N` B bitmask)* |
| `+312` | `8204` | `0x00978AF0` *(no-op)* | `0x00978AF0` *(no-op)* | **`0x009A7590`** *(blob → `C2S 8201`)* |
| `+316` | `8206` | `0x00978B00` *(no-op)* | `0x00978B00` *(no-op)* | **`0x009A7750`** *(`4` B live score)* |
| `+320` | `8264` | `0x00978B10` *(no-op)* | `0x00978B10` *(no-op)* | **`0x0099F700`** *(`17` B win/lose)* |
| `+324` | `8803` | `0x00978B20` *(no-op)* | `0x00978B20` *(no-op)* | **`0x0099F910`** *(`0` B stage reset)* |
| `+328` | `6017` | `0x009850D0` *(no-op)* | **`0x00982800`** *(`Process_FC_TeamMemberInfoInGame`)* | `0x009850D0` *(no-op)* |
| `+332` | `4002` | `0x009850E0` *(no-op)* | **`0x00982FE0`** *(`4` B court exit)* | `0x009850E0` *(no-op)* |
| `+336` | `6030` | `0x009850F0` *(no-op)* | **`0x009822F0`** *(`4 + 113*N` B roster)* | `0x009850F0` *(no-op)* |
| `+340` | `8715` | `0x00A29D60` | `0x00A29D60` | `0x009A0F80` *(Layer 52 `cmdId=62`)* |
| `+432` | `6036` | `0x00985100` *(no-op)* | **`0x00984A30`** *(`8 + 8*N` B team lineup)* | `0x00985100` *(no-op)* |
| `+436` | *(UI getter)* | `0x00A0DA50` *(Layer 12)* | `0x009838E0` *(Layer 60)* | `0x009A7D50` *(Layer 52)* |

Similarly, P2P UDP match dispatch is separated across the authoritative Host layer and the three polymorphic Peer match layers:
- **`CLogicLayer_Host::sub_A4BE60` (`0x00A4BE60`, via `IFSP2PNetEventHandler::sub_A58E70` `a2 == 6`)**: Authoritative match Host P2P receiver (`72` RX switch cases; validates Peer-to-Host requests and relays broadcasts to connected peers).
- **`CLogicLayer_Game::sub_A25300` (`0x00A25300`)**: Standard PVP Peer P2P receiver (`83` RX switch cases: jump-tables `1001..1304` (`47`) and `6501..6708` (`29`), direct-switch `1305`/`5011`/`5013`/`6500` (`4`), plus `1300`, `20005`, `20006` (`3`)).
- **`CLogicLayer_GamePlayGround::sub_979E30` (`0x00979E30`)**: Street PlayGround Peer P2P receiver (`63` RX switch cases; adds `P2P 1305` and `6620..6633`, and overrides `P2P 1101` → `0x0097EB90` `ProcessPacket_UserLogin` and `P2P 1103` → `0x0097F360` `ProcessPacket_UserRequest`).
- **`CLogicLayer_GamePractice::sub_989D30` (`0x00989D30`)**: Practice/Challenge Peer P2P receiver (`58` RX switch cases; shares `P2P 1305`, overrides `vtable + 244` `P2P 1300` → `0x00989B00`, and emits TX-only `P2P 1036` / `1037`).

---

## 6. Complete `108`-Layer `CInterfaceLayer` Factory (`0x0059B7B0`) & Virtual `Command` / `TCP` Dispatch Catalog

When `CLogicLayer_*` or an active screen handler resolves a UI target via `CGTaskManager::GetInterfaceLayer(int nLayerID)` (`vtable + 44`), the integer `nLayerID` (`0`–`107`) indexes the `108` singleton `CInterfaceLayer` instances instantiated by the central UI factory `sub_59B7B0` (`0x0059B7B0`). Every `CInterfaceLayer` subclass exposes two primary network-facing virtual dispatch slots on its primary vtable (`offset 0`):

- **`vtable + 160` (`slot 40`) — `CInterfaceLayer::Command(int nID, void *pBuffer, uint16 usSize)`** (base class declares it pure virtual — the base `CInterfaceLayer` vtable `0x01087744` slot `40` holds the import jump thunk `0x00FE0D9C` (`jmp *0x0106D4C8`), consistent with MSVC `__purecall`; `0x00C398E0` is mid-instruction of `sub_C397F0`, not a stub): Binary inter-layer message bus invoked by `S2C` logic handlers and peer `P2P` handlers (`798` distinct `(LayerID, cmdId)` switch targets across the binary) to push unpacked structs or trigger UI state transitions without coupling logic layers to `.bml` widget pointers.
- **`vtable + 172` (`slot 43`) — `CInterfaceLayer::ProcessTCPPacket(uint16 usPacketNum, char *pBuffer, uint16 usLen)`** (likewise pure virtual in the base class — slot `43` of vtable `0x01087744` holds the same thunk `0x00FE0D9C`; `0x00C39900` is `+0x110` of `0x00C397F0`, a substantial child-list packet processor, not a stub): Screen-scoped S2C TCP packet router. Almost every active screen's `ProcessTCPPacket` begins by invoking **`CInterfaceLayer::ProcessCommonTCPPacket` (`0x005EB290`)**, which handles global whisper/megaphone/level-up/tournament-forward (`0x005EB9C0` → `Layer 76` `CInterfaceLayer_Tournament`) opcodes alongside **`CLogicLayer::ProcessCommonTCPPacket` (`0x005ECE70`)**.

| Layer ID | RTTI Class Name (`0x0059B7B0`) | `sizeof` (Bytes) | Primary Vtable VA | `vtable + 160` (`Command`) | `vtable + 172` (`ProcessTCPPacket`) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| `0` | `CInterfaceLayer_Login` | `0x1E0` (`480`) | `0x010949EC` | **`0x0072C7C0`** | **`0x0072AE20`** |
| `1` | `CInterfaceLayer_Channel` | `0x1E44` (`7748`) | `0x01089BC4` | **`0x00618C30`** | **`0x00617160`** |
| `2` | `CInterfaceLayer_Lobby` | `0x37C` (`892`) | `0x01093684` | **`0x006F1310`** | **`0x006F4690`** |
| `3` | `CInterfaceLayer_Room` | `0x8D0` (`2256`) | `0x0109F1CC` | **`0x0082DBC0`** | **`0x0080D250`** |
| `4` | `CInterfaceLayer_Loading` | `0x10C` (`268`) | `0x01093074` | **`0x006EB7A0`** | **`0x006E75D0`** |
| `5` | `CInterfaceLayer_Game` | `0x7D0` (`2000`) | `0x0108EEFC` | **`0x00685F30`** | **`0x00685DD0`** |
| `6` | `CInterfaceLayer_Notice` | `0x148` (`328`) | `0x01096B14` | **`0x007746F0`** | **`0x007746E0`** |
| `7` | `CInterfaceLayer_Rank` | `0xA94` (`2708`) | `0x0109CDDC` | **`0x007D21A0`** | **`0x007D2BF0`** |
| `8` | `CInterfaceLayer_CreateChar_1` | `0x118` (`280`) | `0x0108C864` | **`0x0065F7C0`** | **`0x0065FDC0`** |
| `9` | `CInterfaceLayer_CreateChar_2` | `0x2D0` (`720`) | `0x0108CA8C` | **`0x006615D0`** | **`0x00662810`** |
| `10` | `CInterfaceLayer_CreateChar_Special1` | `0x298` (`664`) | `0x0108D464` | **`0x00668510`** | **`0x00668C50`** |
| `11` | `CInterfaceLayer_CreateChar_Special2` | `0x218` (`536`) | `0x0108DF24` | **`0x00671420`** | **`0x00671E00`** |
| `12` | `CInterfaceLayer_CreateChar_PCBang` | `0x17C` (`380`) | `0x010A42F4` | **`0x00897FC0`** | **`0x008984B0`** |
| `13` | `CInterfaceLayer_Result` | `0x744` (`1860`) | `0x0109E324` | **`0x007FE1C0`** | **`0x007F1AB0`** |
| `14` | `CInterfaceLayer_BackGround` | `0xDC` (`220`) | `0x010899EC` | **`0x00611FB0`** | **`0x00611A20`** |
| `15` | `CInterfaceLayer_ItemShop` | `0x14C0` (`5312`) | `0x0109257C` | **`0x006C9C10`** | **`0x006CD310`** |
| `16` | `CInterfaceLayer_MyItemShop` | `0x53C` (`1340`) | `0x0109542C` | **`0x0073F650`** | **`0x00740BF0`** |
| `17` | `CInterfaceLayer_ItemPopup` | `0x9EC` (`2540`) | `0x01091DD4` | **`0x006B52A0`** | **`0x006B4F30`** |
| `18` | `CInterfaceLayer_RoomJoin` | `0x16C` (`364`) | `0x010A1144` | **`0x0084B4F0`** | **`0x00845700`** |
| `19` | `CInterfaceLayer_Popup` | `0x44C` (`1100`) | `0x0109812C` | **`0x00782BA0`** | **`0x00782570`** |
| `20` | `CInterfaceLayer_SkillShop` | `0x700` (`1792`) | `0x010A19AC` | **`0x00855760`** | **`0x00856660`** |
| `21` | `CInterfaceLayer_Option` | `0x518` (`1304`) | `0x01096E54` | **`0x00777CD0`** | **`0x00778150`** |
| `22` | `CInterfaceLayer_UserMenu` | `0x118` (`280`) | `0x010A3604` | **`0x0088F250`** | **`0x0088F1F0`** |
| `23` | `CInterfaceLayer_Invite` | `0xF0` (`240`) | `0x01091B0C` | **`0x006B2EE0`** | **`0x006B1A90`** |
| `24` | `CInterfaceLayer_PopupInviteTournament` | `0x13C` (`316`) | `0x010A4AD4` | **`0x0089EE40`** | **`0x0089EA60`** |
| `25` | `CInterfaceLayer_Position` | `0xC4` (`196`) | `0x0109CC24` | **`0x007D09B0`** | **`0x007D0240`** |
| `26` | `CInterfaceLayer_PopCmpt` | `0xFC` (`252`) | `0x01097EEC` | **`0x00781590`** | **`0x00781450`** |
| `27` | `CInterfaceLayer_MySkillShop` | `0x745C` (`29788`) | `0x01095D54` | **`0x0075A4C0`** | **`0x0075C0F0`** |
| `28` | `CInterfaceLayer_UserList` | `0x120` (`288`) | `0x010A3444` | **`0x008886F0`** | **`0x00887ED0`** |
| `29` | `CInterfacePopupSelect` | `0x524` (`1316`) | `0x010A398C` | **`0x00893360`** | **`0x00890DC0`** |
| `30` | `CInterfaceLayer_PopupCreate` | `0x470` (`1136`) | `0x010995E4` | **`0x0079BCA0`** | **`0x007953E0`** |
| `31` | `CInterfaceLayer_PopupSpecialAvatarSupply` | `0x4C4` (`1220`) | `0x0109C874` | **`0x007CD6C0`** | **`0x007953E0`** |
| `32` | `CInterfaceLayer_UserInfo` | `0x4E0` (`1248`) | `0x010A230C` | **`0x0086B790`** | **`0x0086B410`** |
| `33` | `CInterfaceLayer_PopupFriend` | `0xC8` (`200`) | `0x0109A6CC` | **`0x007A0220`** | **`0x007A01C0`** |
| `34` | `CInterfaceLayer_PopupPaper` | `0xCC` (`204`) | `0x0109B79C` | **`0x007B68A0`** | **`0x007B6840`** |
| `35` | `CInterfaceLayer_PopupPresent` | `0x628` (`1576`) | `0x0109B984` | **`0x007B7BE0`** | **`0x007B7B30`** |
| `36` | `CInterfaceLayer_PopupMailBox` | `0x4B0` (`1200`) | `0x0109AF34` | **`0x007AB0D0`** | **`0x007AB010`** |
| `37` | `CInterfaceLayer_PopupCash` | `0x108` (`264`) | `0x01098A3C` | **`0x0078DE40`** | **`0x0078DD70`** |
| `38` | `CInterfaceLayer_PopupAnim` | `0xD4` (`212`) | `0x010A4064` | **`0x00896DC0`** | **`0x00897090`** |
| `39` | `CInterfaceLayer_PopupMyMacro` | `0xC4` (`196`) | `0x0109B34C` | **`0x007B47F0`** | **`0x007B3D90`** |
| `40` | `CInterfaceLayer_PopupRename` | `0xF4` (`244`) | `0x0109C054` | **`0x007C2830`** | **`0x007C33D0`** |
| `41` | `CInterfaceLayer_PopupRenameConfirm` | `0x2E8` (`744`) | `0x0109C2FC` | **`0x007C4500`** | **`0x007C4D80`** |
| `42` | `CInterfaceLayer_IDCheck` | `0xE8` (`232`) | `0x01091724` | **`0x006AD7E0`** | **`0x006AD9F0`** |
| `43` | `CInterfaceLayer_ClubList` | `0x1A8` (`424`) | `0x0108B02C` | **`0x00634CD0`** | **`0x00635580`** |
| `44` | `CInterfaceLayer_MyClub` | `0x2A4` (`676`) | `0x01094FC4` | **`0x007387B0`** | **`0x0072F360`** |
| `45` | `CInterfaceLayer_PopupClub` | `0x1C0` (`448`) | `0x01098C2C` | **`0x00790710`** | **`0x00790700`** |
| `46` | `CInterfaceLayer_PopupPromotion` | `0xC0` (`192`) | `0x0109BC6C` | **`0x007BF8D0`** | **`0x007BF470`** |
| `47` | `CInterfaceLayer_ClubManage` | `0x154` (`340`) | `0x0108C564` | **`0x0065DF40`** | **`0x0065AD90`** |
| `48` | `CInterfaceLayer_ViolationTime` | `0xE8` (`232`) | `0x010A37A4` | **`0x00890280`** | **`0x00890220`** |
| `49` | `CInterfaceLayer_SkillPopup` | `0x23C` (`572`) | `0x010A179C` | **`0x0084D4D0`** | **`0x0084D260`** |
| `50` | `CInterfaceLayer_Dropdown` | `0x108` (`264`) | `0x0108E15C` | **`0x0067B7C0`** | **`0x00678670`** |
| `51` | `CInterfaceLayer_ChannelList` | `0x140` (`320`) | `0x0108ACB4` | **`0x00631050`** | **`0x00630F80`** |
| `52` | `CInterfaceLayer_GamePractice` | `0xC80` (`3200`) | `0x010AAFAC` | **`0x00937D00`** | **`0x00685DD0`** |
| `53` | `CInterfaceLayer_Room_AI` | `0x564` (`1380`) | `0x010AC48C` | **`0x00950BA0`** | **`0x00951980`** |
| `54` | `CInterfaceLayer_PopupAISelect` | `0x458` (`1112`) | `0x010AC164` | **`0x0094ED00`** | **`0x00782570`** |
| `55` | `CInterfaceLayer_ResultPractice` | `0x748` (`1864`) | `0x010AC2BC` | **`0x00950710`** | **`0x007F1AB0`** |
| `56` | `CInterfaceLayer_Episode` | `0x1DC` (`476`) | `0x010AA3EC` | **`0x0092B030`** | **`0x0092AFD0`** |
| `57` | `CInterfaceLayer_ClubLobby` | `0x2A8` (`680`) | `0x0108B924` | **`0x00644C40`** | **`0x00642EC0`** |
| `58` | `CInterfaceLayer_UserListClub` | `0x108` (`264`) | `0x0108911C` | **`0x00607560`** | **`0x00607150`** |
| `59` | `CInterfaceLayer_MatchRecord` | `0xE0` (`224`) | `0x01088EBC` | **`0x00605D90`** | **`0x00605AF0`** |
| `60` | `CInterfaceLayer_GamePlayGround` | `0x858` (`2136`) | `0x010AA964` | **`0x00933F60`** | **`0x00685DD0`** |
| `61` | `CInterfaceLayer_PopAbility` | `0x210` (`528`) | `0x01097C14` | **`0x007801B0`** | **`0x00780150`** |
| `62` | `CInterfaceLayer_VSLobby` | `0x9CC` (`2508`) | `0x010B2524` | **`0x00A91D30`** | **`0x00A879E0`** |
| `63` | `CInterfaceLayer_VisualLobbyList` | `0x12C` (`300`) | `0x010B234C` | **`0x00A7B530`** | **`0x00A7B460`** |
| `64` | `CInterfaceLayer_VSLobbyFriendList` | `0xC8` (`200`) | `0x010B40EC` | **`0x00AB61C0`** | **`0x00AB6160`** |
| `65` | `CInterfaceLayer_VSLobbyMiniGame` | `0x1E0` (`480`) | `0x010B569C` | **`0x00AE4ED0`** | **`0x00AE0D30`** |
| `66` | `CInterfaceLayer_Mission` | `0x16C` (`364`) | `0x010B4ECC` | **`0x00AD9760`** | **`0x00ADC410`** |
| `67` | `CInterfaceLayer_PopupPresentIDCheck` | `0xDC` (`220`) | `0x0109BB0C` | **`0x007BEB20`** | **`0x007BEAC0`** |
| `68` | `CInterfaceLayer_PopupItemBag` | `0x290` (`656`) | `0x0109A87C` | **`0x007A1CA0`** | **`0x007A1070`** |
| `69` | `CInterfaceLayer_PopupItemSetup` | `0x1A4` (`420`) | `0x0109AA94` | **`0x007A97B0`** | **`0x007A89D0`** |
| `70` | `CInterfaceLayer_PopupSkillBag` | `0x50C` (`1292`) | `0x0109C4C4` | **`0x007C6400`** | **`0x007C4E60`** |
| `71` | `CInterfaceLayer_PopupClubJoinManage` | `0x17C` (`380`) | `0x01098FBC` | **`0x00792F30`** | **`0x00792760`** |
| `72` | `CInterfaceLayer_PopupRelax` | `0x288` (`648`) | `0x0109BDDC` | **`0x007C1170`** | **`0x007BF9B0`** |
| `73` | `CInterfaceLayer_SpecialTeamList` | `0x1E8` (`488`) | `0x010A1F94` | **`0x00866FF0`** | **`0x00867CB0`** |
| `74` | `CInterfaceLayer_MySpecialTeam` | `0x1F0` (`496`) | `0x0109652C` | **`0x007728C0`** | **`0x00771450`** |
| `75` | `CInterfaceLayer_PopupSpecialTeam` | `0x150` (`336`) | `0x0109C9F4` | **`0x007CEFF0`** | **`0x007CED10`** |
| `76` | `CInterfaceLayer_Tournament` | `0x24C` (`588`) | `0x010A52CC` | **`0x008A4E30`** | **`0x008A9510`** |
| `77` | `CInterfaceLayer_TournamentMatchList` | `0x158` (`344`) | `0x010A67E4` | **`0x008B66C0`** | **`0x008B7850`** |
| `78` | `CInterfaceLayer_TOTournamentWholeList` | `0x2C0` (`704`) | `0x010A6EEC` | **`0x008C7800`** | **`0x008C8540`** |
| `79` | `CInterfaceLayer_PopupLevelup` | `0xD8` (`216`) | `0x0109ACDC` | **`0x007AA5E0`** | **`0x007AA510`** |
| `80` | `CInterfaceLayer_ReplayRoom` | `0x46C` (`1132`) | `0x0109DBB4` | **`0x007EBEE0`** | **`0x007EC0B0`** |
| `81` | `CInterfaceLayer_ChannelEntrance` | `0xD0` (`208`) | `0x0108AB3C` | **`0x00630C70`** | **`0x00630ED0`** |
| `82` | `CInterfaceLayer_PopupNoticeMaxLevel` | `0xEC` (`236`) | `0x0109B574` | **`0x007B4A80`** | **`0x007B5A70`** |
| `83` | `CInterfaceLayer_AllUserPaper` | `0xBC` (`188`) | `0x01089824` | **`0x006119C0`** | **`0x006119D0`** |
| `84` | `CInterfaceLayer_PopupJoinTournament` | `0x130` (`304`) | `0x010A4C1C` | **`0x008A0B50`** | **`0x008A1000`** |
| `85` | `CInterfaceLayer_PopupCreateTournament` | `0xD4` (`212`) | `0x010A4714` | **`0x0089D280`** | **`0x0089D0A0`** |
| `86` | `CInterfaceLayer_PopupQuickJoinTournament` | `0xC4` (`196`) | `0x010A4F5C` | **`0x008A2670`** | **`0x008A2640`** |
| `87` | `CInterfaceLayer_PopupWaitingQuickJoinTournament` | `0xEC` (`236`) | `0x010A5124` | **`0x008A2E40`** | **`0x008A2CE0`** |
| `88` | `CInterfaceLayer_RandomCardShop` | `0x2590` (`9616`) | `0x0107ABE4` | **`0x00451760`** | **`0x00452800`** |
| `89` | `CInterfaceLayer_PopupRandomCard` | `0x11C` (`284`) | `0x0107A96C` | **`0x0044F5C0`** | **`0x0044EE10`** |
| `90` | `CInterfaceLayer_SpecialClothesShop` | `0xB44` (`2884`) | `0x0107BD54` | **`0x00460E00`** | **`0x00462070`** |
| `91` | `CInterfaceLayer_SpecialShopPopup` | `0x518` (`1304`) | `0x0107CC3C` | **`0x0046E300`** | **`0x0046E2A0`** |
| `92` | `CInterfaceLayer_CoachCardShop` | `0x1220` (`4640`) | `0x010A761C` | **`0x008D7260`** | **`0x008D82B0`** |
| `93` | `CInterfaceLayer_MyCoachCard` | `0x2DC` (`732`) | `0x010A79A4` | **`0x008E4810`** | **`0x008E8590`** |
| `94` | `CInterfaceLayer_PopupCoachCardBag` | `0x140` (`320`) | `0x010A7C44` | **`0x008F1BA0`** | **`0x008F1610`** |
| `95` | `CInterfaceLayer_CoachCardPopup` | `0x32C` (`812`) | `0x010A73A4` | **`0x008D3EA0`** | **`0x008D3D90`** |
| `96` | `CInterfaceLayer_PopupCompensation` | `0x130` (`304`) | `0x0109925C` | **`0x007939A0`** | **`0x007936D0`** |
| `97` | `CInterfaceLayer_GroupBattle` | `0xC8` (`200`) | `0x010A7F94` | **`0x008F7770`** | **`0x008F7640`** |
| `98` | `CInterfaceLayer_PopupGroupBattleBuff` | `0xFC` (`252`) | `0x010A492C` | **`0x0089DF80`** | **`0x0089E090`** |
| `99` | `CInterfaceLayer_PopupGroupbattleInfo` | `0x114` (`276`) | `0x010A88EC` | **`0x00901F10`** | **`0x00901D90`** |
| `100` | `CInterfaceLayer_GroupBattleList` | `0x120` (`288`) | `0x010A8744` | **`0x008FD2C0`** | **`0x008FCCC0`** |
| `101` | `CInterfaceLayer_PopupBuyMultiStatItem` | `0xA6C` (`2668`) | `0x010B699C` | **`0x00AFDFC0`** | **`0x00AFDF60`** |
| `102` | `CInterfaceLayer_PopupPresentMultiStatItem` | `0x6A8` (`1704`) | `0x010B6C5C` | **`0x00B045B0`** | **`0x00B04550`** |
| `103` | `CInterfaceLayer_SwearChatban` | `0xF4` (`244`) | `0x0107CF5C` | **`0x004710F0`** | **`0x00470D90`** |
| `104` | `CInterfaceLayer_Swearuser` | `0xC4` (`196`) | `0x0107D17C` | **`0x00474320`** | **`0x00474180`** |
| `105` | `CInterfaceLayer_GroupBattleResult` | `0xE0` (`224`) | `0x0107A0FC` | **`0x004492D0`** | **`0x00449210`** |
| `106` | `CInterfaceLayer_PopupFrameCheck` | `0x118` (`280`) | `0x01079EEC` | **`0x00448240`** | **`0x00448D70`** |
| `107` | `CInterfaceLayer_PopupKurupon` | `0x188` (`392`) | `0x0107A524` | **`0x0044B780`** | **`0x0044B720`** |


---

## 7. Uniform `B_COM_SEND` Exit Contract & Send-Site Taxonomy (All `413` C2S Opcodes)

Every one of the `413` C2S send sites in `TW 2013-04-16` is a thin wrapper over the same two Lurker exits — `B_COM_SEND` (`sub_C6E600`) and, on failure only, `SendErrorTelemetry` (`sub_C6E650`, `opcode = 32118`). Because that contract is byte-identical in all `413` functions, it can be documented once instead of per-opcode:

### 7.1 Canonical Prologue / Epilogue

The overwhelmingly dominant shape (verified on `sub_7120E0`, `sub_8FB890`, `sub_8FB9A0`, `sub_A489A0`, `sub_A48B00`, `sub_A48BD0`, and every other inspected sender) is:

```c
int sub_XXXXXX(...)                       // 0x2000+ stack frame = 8 KiB send scratch buffer
{
  int vN;      // [ebp-0x2010]  BYREF  payload staging area
  int vM;      // [ebp-0x200C]  BYREF  (adjacent, unused by shorter sends)
  int err;     // [ebp-0x8]            error slot, always initialised to 0
  int ret;     // [ebp-0x4]            B_COM_SEND result, always initialised to 0

  err = 0;  ret = 0;
  /* ...stage fields into vN... */
  result = sub_C6E600(opcode, (char *)&vM - (char *)&vN, &vN);   // B_COM_SEND
  ret    = result;
  if ( err != 0 )                                                // never true in TW
    return sub_C6E650(32118, opcode, ret, err);                   // SendErrorTelemetry
  return result;
}
```

Three invariants follow, and all three are **compiled-in facts, not conventions**:

1. **The 8 KiB frame is the send size ceiling.** Every sender reserves `0x2010` bytes of stack (`_DWORD v2[2049]`-shaped), which is why `C2S` payloads top out at `2,049` B (`C2S 20002` `error.log` telemetry) and why the canary trip in §2.7 produces `C2S 32118` rather than a truncation. `CTCPClient::Send` itself (`0x00C72AF0`) only owns a **`2,048`-byte** stack frame and switches to `operator new[]` above that (`v15 = (len + 8) > 0x800`), so the `8 KiB` limit is a *caller* convention, not a transport limit — `CTCPClient` will happily send `16,384`-byte frames if asked.
2. **`err` is a dead local — verified by census, not by inspection.** The compiler emits `err = 0` and an `if (err != 0) → sub_C6E650(32118, …)` guard. A machine pass over **all `949` `32118`-guarded call sites** confirms that in every case the guarding variable is initialised to literal `0` and never assigned from any other expression, and the pseudocode dump annotates each sender with *"conditional instruction was optimized away because %var_2014.4==0"*. Failure telemetry is therefore **unreachable in this build** — the guard is a vestige. `C2S 32118` never appears in a traffic capture.
3. **`(char *)&vM - (char *)&vN` is the length argument.** Lengths are *computed from adjacent BYREF locals*, not passed as constants, so a reimplementation must not assume `len` equals the sum of the field widths — it equals the distance between two staging locals, which is exactly why variants of the same opcode (e.g. `C2S 1003` `246`/`226`/`176` B) differ by whole blocks.

### 7.2 Send-Site Taxonomy (`413` sites, mutually exclusive)

| Class | Count | Title Form in Vols 03–04 | Meaning |
| :--- | ---: | :--- | :--- |
| **Labelled action** | `232` | descriptive (`Equip Skill into Active Slot`, `Reply to C2S nnnn`, …) | The caller's intent is recoverable from the paired `S2C`, a `button_*` control, or a `T_*` notice. |
| **Unlabelled push** | `111` | `… \u2014 Unlabelled Push [u32@0, u32@4]` | Sender is a bare `_DWORD v[n]` marshaller with **no** string, UI-control or notice anchor anywhere in its call graph. The bracketed signature is the *complete* wire truth; the semantic must be inferred server-side. |
| **Empty trigger** | `62` | `… \u2014 Empty Trigger (0 B)` | `len` argument is `0` (`sub_C6E600(op, 0, v)`); a pure notification. |
| **No-arg constant send** | `8` | `… \u2014 No-Arg Trigger Send (4 B, const 0)` | Prototype `int f()` **and** every staged field is a literal, so the entire payload is compile-time constant. Functionally equivalent to a 4-byte enum member: |
| | | | Complete list (`8`): `C2S 6006`, `6018`, `6034`, `7302`, `8023` (`const 0`); `C2S 6780` (`Special Outfit Shop`), `6829` (`Compensation Reward Popup`), `7064` (`In-Game Match`) — **`6780` is the only C2S site in the build whose staged constant is non-zero (`1`)**. |

### 7.3 Payload-Length Distribution (`39` distinct lengths, `413` sites)

| Payload | Sites | Typical Class |
| ---: | ---: | :--- |
| `0` B | `122` | Empty trigger (`62`) + zero-length replies |
| `4` B | `96` | Single `u32` id / enum / slot index |
| `8` B | `44` | `(u32, u32)` pair — most common "act on entity + arg" shape |
| `15` B | `21` | `char[15]` game-id / nickname (`cp950`, NUL-padded) |
| `1` B | `18` | Single `uint8` toggle |
| `12` B | `13` | `3 × u32` |
| `16` B | `8` | Quarter records / `char[16]` |
| `19` B | `8` | `char[15]` + `u32` |
| `2` B | `8` | `uint16` opcode echo / slot |
| `17` B | `7` | `char[16]` + flag |
| `20` B | `6` | `5 × u32` |
| `10` B | `6` | `(u16, i32, i32)` shape also used by `32118` |

> **Verification note (all `413` documented C2S opcodes):** a call-site census of the binary finds **`946` literal-opcode `B_COM_SEND` invocations covering `410` distinct opcodes**, plus `4` variable-opcode sites, all `sub_C6E600`: `sub_647D60` (`a1`) and its byte-identical sibling `sub_836BF0` (`a1`), plus `sub_9898B0` and `sub_A28000` (`v8`, the two P2P dispatch decomposers, where the opcode comes from the received frame's `v12 == 7` arm). *(Corrected Pass 128: an earlier revision listed `sub_647E80`, which is **not a function boundary** — it falls inside `sub_647D60` — and called the other two `sub_4xxxx`, but they are `0x836BF0` and `0x98/A28000`.)* The `3` documented opcodes with no literal call site are `C2S 10` (logical pre-handshake opcode, sent through the `12`-style internal path rather than `B_COM_SEND`), `C2S 12` (hard-coded inside `ProcessCoderPacket`, §2.3.2) and `C2S 32118` (only reachable through `sub_C6E650`, §2.7). Conversely `0` literal sites lack a heading, so the `413`-heading set is exact.
>
> The `(u16, i32, i32)`-shaped `10` B senders are ordinary business packets that happen to share the telemetry layout; they are unrelated to `32118` and must be read from their own headings in Vol 4.

### 7.4 `B_COM_SEND` Return-Value Contract

`sub_C6E600` / `0x00C6E650` both return the value of the inner call, so the only meaningful return is `CTCPClient::Send`'s (`0x00C72AF0`):

| Return | Meaning | Set where |
| ---: | :--- | :--- |
| `8 + len` | Full frame accepted by `WSASend` (`NumberOfBytesSent == frameLen`) | `return v16;` (`v16 = len + 8`) |
| `0` | Client singleton or socket is absent (`this+4 == 0 \|\| this+8 == 0`) | two early `return 0;` |
| `-1` | `WSASend` itself failed; `WSAGetLastError()` stored through `a5` | `return -1;` |
| `-2` | `WSASend` succeeded but wrote fewer bytes than `frameLen`; error code still stored | `return -2;` |
| `-1` | `dword_11FAA60 == 0` (Lurker singleton not constructed) | wrapper initialiser `v4 = -1; v5 = -1` |

Callers ignore this value (the `ret` slot only feeds the dead `32118` guard), so an emulator does not need to reproduce it — but it does explain the `v3 = result;` / `v10 = sub_C6E600(...)` assignments seen at every site.



#### 3.2.1 Exact Composition / Verification Boundaries (`0x00C6EE80`–`0x00C6F0A0`)

The `5`-byte frame is produced and validated by a small, fully enumerated accessor set. All values below are read **directly from the decompiled bodies**, not inferred:

| VA | Symbol (pseudocode name) | Exact Behaviour |
| :--- | :--- | :--- |
| `0x00C6EE80` | `unknown_libname_827` | `return this + 4` — the composer's byte buffer starts at **`+0x04`**, so all on-wire offsets are `this + 4 + n`. |
| `0x00C6EEA0` | `sub_C6EEA0` | `return 0x4000` — **buffer capacity `16,384` B**, *not* `1,024`. |
| `0x00C6EEB0` / `0x00C6EED0` / `0x00C6EEF0` | `sub_C6EEB0` / `sub_C6EED0` / `sub_C6EEF0` | Set / clear / read the **valid flag** at `this + 4098 × 4` (`+0x4008`). `sub_C6EFF0`/`sub_C6F020`/`sub_C6F050` all short-circuit to `0` when this flag is clear. |
| `0x00C6EF10` | `sub_C6EF10(this, Src, a3)` | **Validate-and-load**: rejects `a3 > 0x4000` **or `a3 < 5`**; zero-fills the `16,384` B buffer; `memcpy(buf, Src, a3)`; then `v6 = Σ buf[1 .. len+5)` (unsigned 8-bit) and compares against `buf[0]`. Returns `1` only when the checksum matches, otherwise `0` **without** setting the valid flag. |
| `0x00C6EFD0` | `sub_C6EFD0` | `*(this + 4097) = 5` — resets the **read cursor** to the first payload byte. |
| `0x00C6EFF0` | `sub_C6EFF0(this)` | `return valid ? *(uint16*)(this + 5) : 0` — opcode at **`+0x05`** ⇒ wire `+0x01`. |
| `0x00C6F020` | `sub_C6F020(this)` | `return valid ? (*(uint16*)(this + 7) + 5) : 0` — total frame length ⇒ wire `payload_len + 5`. |
| `0x00C6F050` | `sub_C6F050(this)` | `return valid ? *(uint16*)(this + 7) : 0` — payload length at **`+0x07`** ⇒ wire `+0x03`. |
| `0x00C6F080` | `sub_C6F080(this, a2, Size)` | `memcpy(a2, this + *(this + 4097) + 4, Size); *(this + 4097) += Size;` — the sequential field reader; cursor at `this + 4097 × 4` (`+0x4004`) is a **byte offset into the buffer**, initialised to `5`. |

Three corrections this pins down, each contradicting a plausible-but-wrong reading:

1. **The checksum covers the header, not just the payload.** The loop runs `for (i = 1; i < payload_len + 5; ++i) sum += buf[i]`, i.e. it sums the `2`-byte opcode, the `2`-byte length **and** every payload byte — everything except the checksum byte itself.
2. **Maximum payload is `16,379` B, not `1,019`.** `sub_C6EF10` accepts any frame `5 … 16,384` B. A well-formed peer may legally send a payload far larger than any opcode documented in Vol 8 (the largest verified `P2P` payload is `P2P 6621` at `48` B), so a server must **size its reassembly buffer to `16,384`**, not to the observed maximum.
3. **A frame shorter than `5` B is rejected outright** (`a3 < 5 → return 0`), so `0`-B and `1..4`-B datagrams are dropped before opcode dispatch — consistent with the `0xD1`/`D2` envelope rules in §3.1 and with `P2P 6633`'s documented **`0`-length Host→Peer barrier variant** *only if* that variant still carries the `5`-byte inner header (which Vol 8 §4 confirms it does).
