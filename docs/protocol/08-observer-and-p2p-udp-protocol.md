# Volume 8: P2P / UDP Match Protocol (`1000`–`20006`), NAT Traversal (`32100`–`32117`), & Observer TCP (`9000`–`9009`)

**Target Binary:** `FreeStyleU_DEVM.exe` (`TW 2013-04-16`)  
**Coverage:** 100% of Match Startup & NAT Hole-Punching (`FSGameStartProcessMgr`, Primary TCP `32100`–`32117`), 100% of Observer Broadcast/Spectate TCP (`CObserverSystem`, `9000`–`9009` + Primary TCP `8060`–`8065`), 100% of all **111 P2P/UDP Match Opcodes (`1000`–`20006`)**, the `CLogicLayer_Host` `switch` fan-out (`0x00A4BE60`, `22` verified targets), and the local **DreamAI Lua VM** (`CDreamAI` / `init.lub` / `.lub` selection).

---

## 1. Match Startup, Dynamic RakNet/ENet Selection, & NAT Traversal (`FSGameStartProcessMgr`, `0x00AEB090`–`0x00AF01A0`)

When all players in a Room (`CInterfaceLayer_Room`) or Matchmaking Lobby (`CInterfaceLayer_VSLobby`) ready up, the singleton `FSGameStartProcessMgr` (`sub_808D30()`, worker thread `sub_AEB500` @ `0x00AEB500`, state machine `sub_AEBF00` @ `0x00AEBF00`) orchestrates:
1. **Per-Match P2P Transport Engine Selection** (`RakNet` vs `ENet` vs `Legacy UDP`) dictated dynamically by the Game Server in `S2C 32100` (`+0x08 int32 p2pNetEngine`),
2. **STUN-Style Public NAT Endpoint & Server RTT Discovery** (State `1`, UDP probe `0x30` `'0'`),
3. **Peer-to-Peer UDP Hole-Punching & Mesh RTT Matrix** (States `2`/`3`, OOB UDP probe `0x31` `'1'`),
4. **Upload Bandwidth Benchmarking** (State `4`, `200`-byte UDP burst `0x61` `'a'`),
5. **Server-Arbitrated Host Election & 10-Slot Ping Bar Grading** (`S2C 32110`), and
6. **Direct Host/Client Binding** (States `5`/`6`, `0xD1`) or **Dedicated UDP Relay Tunnel Registration** (States `7` → `8`, `45`-byte UDP `0x35` `'5'` ticket → `0xD2`).

```text
Clients (Peers 1..6)                                  Primary Game Server + STUN/Relay UDP
--------------------                                  ------------------------------------
 0. Engine Selection & Session Init:
                     <--- S2C 32100 (12B: [i32 sessionToken, i32 echoParam, i32 p2pNetEngine])
                          p2pNetEngine: 0 = RakNet (modes 1/2), 1 = UDP (3/4), 2 = ENet (modes 5/6)
    C2S 32101 (12B)  ---> [i32 sessionToken, i32 0, i32 mgrParam139]

 1. State 1 (sub_AEC030, 8000ms timeout, 300ms interval) — Public NAT & Server RTT Probe:
                     <--- S2C 32102 (22B: [i32 sessionToken, char stunIp[16], u16 stunPort])
    UDP 0x30 ('0')   <--> [u8 0x30, u32 token, u32 tick, (opt: u32 echoParam, char gameId[14])] (27B/9B)
                          Echo returns [u8 0x30, u32 token, u32 tick, char pubIp[16], u16 pubPort]
    C2S 32103 (53B)  ---> [i32 token, i8 res, char pubIp[16], u16 pubPort, char locIp[16], u16 locPort,
                           i32 avgRttMs, i32 probesSent, i32 errCode] (or 5B [0, -3] on token mismatch)

 2. States 2/3 (sub_AEC6B0, 8000ms timeout, 300ms interval) — Peer Mesh Hole-Punch & RTT:
    [values set by setup fn 0x00AEE7D0 (line 835940); the consumer reads
     this[536]/this[540]. Also hardcoded here: `v22 > 0x2710` = 10000 ms.]
                     <--- S2C 32106 (8 + 51*N B: [i32 token, i32 N, {id[15], pubIp[16], u16, privIp[16], u16}*N])
    UDP 0x31 ('1')   <--> 24B OOB probes [u8 0x31, u32 token, u32 tick, char myGameId[15]] to all peers
    C2S 32107        ---> (12 + 41*N B): [i32 token, i32 p139, i32 N, {id[15], ip[16], u16 port, i32 rtt, i32 cnt}*N]

 3. State 4 (sub_AED470, 1500ms timeout) — Upload Capacity Benchmark:
    [1500 set by setup fn 0x00AEE8E0 (line 835976). Inside sub_AED470 itself:
     per-peer poll `>= 0x1F4` = 500 ms, freshness window `<= 0x514` = 1300 ms.]
                     <--- S2C 32108 (8B: [i32 sessionToken, i32 targetRateKbps])
    UDP 0x61 ('a')   ---> 200B bursts [u8 0x61, char myGameId[15], u32 seq, u8 pad[180]] to peers
                      [the 200 B size and burst count are not literals in sub_AED470;
                       size against `targetRateKbps` from S2C 32108 if it matters]
    C2S 32109        ---> (8 + 19*N B): [i32 token, i32 N, {char peerGameId[15], i32 measuredUploadKbps}*N]

 4. Host Announcement & Binding / Relay Fallback:
                     <--- S2C 32110 (213B: [i32 token, i32 isRelayHost, char hostId[15], {id[15], i32 grade}[10]])
    [If Elected Host or Relay Mode]:
                     <--- S2C 32112 (44B: [i32 token, i32 isRelay, u16 hostPort, char relayIp[16], u16 relayPort,
                                           i32 relaySessId, i32 rule, i32 goldenBall, i32 threeSec])
       • isRelay==0 -> State 5 (sub_AEDB20): Bind FSP2PNet*Server on hostPort
       • isRelay!=0 -> States 7->8 (sub_AEDDB0): Send 45B UDP 0x35 ('5') + 44B v33[0..10] Relay Ticket
                       (v33[7]=dword_11B6A6C for P2P 6708 +8B verify) -> recv 0x35 ACK -> reconnect via Relay
    C2S 32113 (10B)  ---> [i32 sessionToken, i32 status, u16 boundPort]
    [If Direct Client]:
                     <--- S2C 32114 (22B: [i32 sessionToken, char hostIp[16], u16 hostPort])
       • State 6 (sub_AEDD10): 5000ms watchdog (timeout set by 0x00AEEB40, line 836052).
         The function itself contains no literal: within budget it checks transport
         liveness (vtable+4, vtable+20) and clears this[284]; past budget it calls
         sub_AEFE90(this, -1) and clears the u16 at +404. It is a watchdog, not the
         connect action — the connect happens on the S2C 32114 path.
    C2S 32115 (8B)   ---> [i32 sessionToken, i32 status]
```


> **⚠ Correction (Pass 48) — the Pass 46 correction was itself wrong. The milliseconds ARE in the binary.**
>
> Pass 46 claimed no literal `8000`, `300`, `1500`, or `5000` existed and that the timeouts were purely runtime-configured. That conclusion came from inspecting only the **consumer** functions (`sub_AEC030`, `sub_AEC6B0`, `sub_AED470`, `sub_AEDD10`), where those numbers indeed do not appear. The numbers live in the **setup** functions, which pass them into `this[536]` (timeout budget) and `this[540]` (poll interval) at state entry. A consumer/setter split hid them completely from a per-function literal search.
>
> Verified setup sites (all on the `sub_808D30()` singleton; each writes `this[288] = GetTickCount() - this[540]` then `this[536] = <timeout>`):
>
> | Setup function | Timeout `this[536]` | Poll `this[540]` | Diagram label |
> | :--- | :---: | :---: | :--- |
> | `0x00AEE230` (line `835835`) | **`8000`** | **`300`** | state 1 — **correct as originally documented** |
> | `0x00AEE7D0` (line `835940`) | **`8000`** | **`300`** | states 2/3 — **correct as originally documented** |
> | `0x00AEE8E0` (line `835976`) | **`1500`** | `0` | state 4 — **`1500` is present and correct** |
> | `0x00AEEA20` (line `836032`) | `8000` | `0` | (state transition, not in the diagram) |
> | `0x00AEEB40` (line `836052`) | `5000` | `0` | state 6 — **`5000` is present** |
> | `0x00AEECC0` (line `836111`) | `8000` | `700` | (relay path, not in the diagram) |
> | `0x00AEDDB0` (line `835803`) | `5000` | `0` | states 7/8 relay |
>
> **Every millisecond value in the original diagram was right.** The Pass 46 entry that declared them "fabricated" is withdrawn — it was a scoping error of exactly the kind Pass 46's own §18.5 warns about ("before searching for a field, name the object and the index type"), one level up: the *function* must be scoped too, not just the object.
>
> What remains true from Pass 46 and is worth keeping:
>
> - The consumer functions read `this[536]`/`this[540]` rather than embedding literals, so the values are **per-state**, chosen by the setup function at entry. That is a real design fact and explains why a consumer-only search finds nothing.
> - `this[540] = 0` at several entries means "no poll interval" for those states (`1500`, `5000`, `8000`-with-`0` rows) — i.e. those states are **event-driven, not polled**, and the budget is a pure deadline.
> - `sub_AEDD10` is still a **connect watchdog**, not a connect action: it checks transport liveness within budget and calls `sub_AEFE90(this, -1)` past it. That part of Pass 46 stands.
> - `sub_AED470`'s `>= 0x1F4` (`500`) and `<= 0x514` (`1300`) are genuine literals **inside** that function and are unrelated to `this[536]`/`this[540]`; they govern its own per-peer loop.
>
> The `-9.8`/`float16` and other Pass 46 findings are unaffected.

### 1.1 `IFSP2PNetClient` / `IFSP2PNetServer` Pluggable Transport Backends (from `0x00C6F970`)

`FSGameStartProcessMgr::sub_AEB500` (`0x00AEB500`) instantiates one of two active C++ P2P transport backends according to `*(mgr + 552)` (`p2pNetEngine` from `S2C 32100 +0x08`), alongside the legacy Lurker UDP engine in `CLurkerTimer` / `CUDPClient` / `CUDPServer`:

| `p2pNetEngine` | `sub_AEBDD0` Mode IDs | Concrete C++ Classes & Vtable / Factory VAs | Wire Framing, MTU, & Envelope Details |
| :---: | :---: | :--- | :--- |
| **`0`** *(RakNet)* | `1` (Client)<br>`2` (Server) | `FSP2PNetRaknetClient` (vtable `0x010C215C`)<br>`FSP2PNetRaknetServer` (`0x00C71260`) | RakNet reliability layer (`ID_USER_PACKET_ENUM` + custom `0xD1` Direct / `0xD2` Relay / `0x10..0x2A` connection events); dispatches unified callback events `1..7`. |
| **`1`** *(Reserved UDP)* | `3` (Client)<br>`4` (Server) | Legacy `CUDPClient` / `CUDPServer` (`0x00C820C0`, active when `(*(CInfoSys+4740) & 0x2F) != 0` or `dword_11B69B0 == 1`) | `16`-byte Lurker UDP header (`0xD1` Direct Peer, `0xD2` Relay Server, `0xAF` Reliable ACK, `0xFA` Peer Connect). |
| **`2`** *(ENet)* | `5` (Client)<br>`6` (Server) | `FSP2PNetEnetClient` (`0x00C6FA00`)<br>`FSP2PNetEnetServer` (`0x00C70120`) | Modified **ENet** protocol: `MTU = 1400`, `2` channels (`0` = Reliable, `1` = Unreliable), custom protocol command `0xFF82` for OOB/hole-punch frames (`0x0A` → event `5`, `0xD1` → event `6` Direct, `0xD2` → event `7` Relay), plus `5`-byte zero hole-punch datagrams (stack-built `buf[4]` + `v11 = 0`, sent by `sendto` inside `IFSP2PNetServer::sub_C70710` (`0x00C70710`)). |

All `IFSP2PNetClient` / `IFSP2PNetServer` implementations emit the same `7` callback event codes into `FSGameStartProcessMgr`'s thread-safe event ring (`sub_AEACE0`):
- `1` = Connected, `2` = ConnectFailed, `3` = AlreadyConnected, `4` = Disconnected, `5` = Out-Of-Band Probe (`0x0A` / `0x30` / `0x31` / `0x61`), `6` = Direct P2P Payload (`0xD1`), `7` = Relay P2P Payload (`0xD2`).

### 1.2 `FSGameStartProcessMgr` UDP Probe & Relay Control Payloads (`0x30`, `0x31`, `0x61`, `0x35`)

Before gameplay opcodes (`1000`–`20006`) begin, `FSGameStartProcessMgr` exchanges four ASCII-prefixed control frames over the active `IFSP2PNet*` socket:

| Prefix Byte | State & Function VA | Size | Wire Layout & Purpose |
| :---: | :--- | :---: | :--- |
| **`0x30` (`'0'`)** | State `1` (`0x00AEC030`) | `27` B (`TW`) or `9` B | **STUN / Echo Probe:** `+0x00 uint8 0x30`, `+0x01 uint32 sessionToken`, `+0x05 uint32 clientTickMs`, and when `dword_11B6A60 != 0` (`1` in TW): `+0x09 uint32 echoParam`, `+0x0D char gameID[14]`. Echo reply (`27` B): `[u8 0x30, u32 token, u32 echoedTick, char externalIP[16], u16 externalPort]`. |
| **`0x31` (`'1'`)** | States `2`/`3` (`0x00AEC6B0`) | `24` B | **Peer Hole-Punch & RTT Probe (OOB):** `+0x00 uint8 0x31`, `+0x01 uint32 sessionToken`, `+0x05 uint32 clientTickMs`, `+0x09 char senderGameID[15]`. Sent via `vtable+36` (`SendOOB`) to both public and LAN endpoints of every peer. |
| **`0x61` (`'a'`)** | State `4` (`0x00AED470`) | `200` B | **Upload Bandwidth Burst (OOB):** `+0x00 uint8 0x61`, `+0x01 char senderGameID[15]`, `+0x10 uint32 seqNum`, `+0x14 uint8 zeroPad[180]`. Paced by a token bucket (`*(mgr+532)` kbps); receiver computes `(1600 * recvCount) / 0.8` bits/sec → kbps. |
| **`0x35` (`'5'`)** | States `7`→`8` (`0x00AEDDB0`) | `45` B (TX)<br>`3`+ B (RX) | **Dedicated Relay Tunnel Ticket:** `+0x00 uint8 0x35` + `44`-byte `int32 v33[11]` (`[0]=relaySessionID`, `[1]=playerCount`, `[2]=courtType`, `[3]=roomKind`, `[4]=matchRule`, `[5]=goldenBall`, `[6]=threeSecRule`, **`[7]=(dword_11B6A6C != 0)`**, `[8..10]=CInfoSys+5308..5328`). Relay replies `[u8 0x35, u16 assignedPort]`, transitioning State `7 → 8`. |

### 1.3 Verified Primary TCP NAT Traversal Opcode Matrix (`32100`–`32118`)

*(Even opcodes `32100`–`32114` are `S2C`; odd opcodes `32101`–`32115` and diagnostic `32118` are `C2S`. Full C decompilations are also in Volumes 4 & 7.)*

| Opcode | Hex | Dir | Size | Handler / Sender VA | Verified Byte-Exact Wire Layout |
| :---: | :---: | :---: | :---: | :--- | :--- |
| **`32100`** | `0x7D64` | **S2C** | `12` B | `0x0083D060`, `0x00AA5670` → `0x00AEF150` | `[int32 sessionToken (+0x00)][int32 echoParam (+0x04)][int32 p2pNetEngine (+0x08: 0=RakNet, 1=UDP, 2=ENet)]`. |
| **`32101`** | `0x7D65` | **C2S** | `12` B | `0x0083D060`, `0x00AA5670`, `0x00722AF0` | `[int32 sessionToken (+0x00)][int32 zero (+0x04)][int32 mgrStateParam (+0x08)]` — Acknowledges `32100`. |
| **`32102`** | `0x7D66` | **S2C** | `22` B | `0x0083D320`, `0x00AA5970` → `0x00AEE230` | `[int32 sessionToken (+0x00)][char stunEchoIP[16] (+0x04)][uint16 stunEchoPort (+0x14)]` — Starts State `1`. |
| **`32103`** | `0x7D67` | **C2S** | `53` B / `5` B | `0x00AEF220` (`53` B) / `0x0083D320` (`5` B) | `53` B: `[i32 token, i8 res, char pubIp[16], u16 pubPort, char locIp[16], u16 locPort, i32 avgRttMs, i32 probesSent, i32 errCode]`; `5` B token-mismatch: `[i32 0, i8 -3]`. |
| **`32106`** | `0x7D6A` | **S2C** | `8 + 51*N` B | `0x0083D520`, `0x00AA5B70` → `0x00AEE4F0` | `[int32 sessionToken][int32 peerCount N]` + `N × [char gameID[15], char pubIP[16], u16 pubPort, char privIP[16], u16 privPort]` (`51` B/peer). |
| **`32107`** | `0x7D6B` | **C2S** | `12 + 41*N` B / `4` B | `0x00AEF630` / `0x0083D520` | `[int32 sessionToken][int32 param139][int32 peerCount N]` + `N × [char gameID[15], char connIP[16], u16 connPort, int32 rttMs, int32 probeCnt]` (`41` B/peer); `4` B mismatch: `[i32 0]`. |
| **`32108`** | `0x7D6C` | **S2C** | `8` B | `0x0083DB10`, `0x00AA5F20` → `0x00AEE8E0` | `[int32 sessionToken (+0x00)][int32 targetUploadKbps (+0x04)]` — Starts State `4` bandwidth burst (`0x61`). |
| **`32109`** | `0x7D6D` | **C2S** | `8 + 19*N` B / `4` B | `0x00AEFA40` / `0x0083DB10` | `[int32 sessionToken][int32 peerCount N]` + `N × [char gameID[15], int32 measuredUploadKbps]` (`19` B/peer); `4` B mismatch: `[i32 0]`. |
| **`32110`** | `0x7D6E` | **S2C** | `213` B | `0x0083DC70`, `0x00AA6080` | `[int32 sessionToken][int32 isRelayHost][char hostGameID[15]]` + `10 × [char gameID[15], int32 pingGrade]` (`190` B; grades `1..8` → `1..5` bars). |
| **`32112`** | `0x7D70` | **S2C** | `44` B | `0x0083E120`, `0x00AA61B0` | `[i32 token, i32 isRelayMode, u16 hostPort, char relayIP[16], u16 relayPort, i32 relaySessID, i32 matchRule, i32 goldenBall, i32 threeSecRule]`. |
| **`32113`** | `0x7D71` | **C2S** | `10` B | `0x00AEFD10`, `0x0083E120` | `[int32 sessionToken (+0x00)][int32 status (+0x04: 0=OK, -1=fail)][uint16 boundLocalPort (+0x08)]`. |
| **`32114`** | `0x7D72` | **S2C** | `22` B | `0x0083E6C0`, `0x00AA6690` → `0x00AEEB40` | `[int32 sessionToken (+0x00)][char hostIP[16] (+0x04)][uint16 hostPort (+0x14)]` — Direct P2P Client connect (State `6`). |
| **`32115`** | `0x7D73` | **C2S** | `8` B | `0x00AEFE90`, `0x0083E6C0` | `[int32 sessionToken (+0x00)][int32 status (+0x04: 0=connected, -1=timeout, -2=mismatch)]`. |
| **`32118`** | `0x7D76` | **C2S** | `10` B | `0x00C6E650` → `0x00C72940` | `[uint16 failedOpcode (+0x00)][int32 wsaError (+0x02)][int32 sendRet (+0x06: `-1` send error / `-2` short write)]` — send-failure telemetry, **unreachable in this build** (`949/949` call sites dead; Vol 1 §2.7). |

---

## 2. Observer Broadcast & Spectate TCP Protocol (`CObserverSystem`, `9000`–`9009`)

Enabled in Taiwan by `m_Observer == 1` (`dword_11B69A0`) and `m_FullObserver == 1` (`dword_11B69A4`).  
`CObserverSystem` (`0x00B0AEE0`–`0x00B0EA00`) opens a **second, unencrypted TCP connection** (`CTCPClient` #2 via `sub_C6E870`/`sub_C6E8E0`) to a dedicated Observer Relay Server negotiated over Primary TCP (`S2C 8060`–`8065`).

### 2.1 End-to-End Broadcaster & Viewer Flow

1. **Broadcaster Role (Match Host uploading live match stream):**
   - Connects plaintext TCP to `(obsIp, obsPort)` from Primary TCP `S2C 8060` and immediately sends **`OBS C2S 9000`** (`0` bytes) (`sub_B0AEE0` at `0x00B0AEE0`).
   - Observer Server replies with **`OBS S2C 9001`** (`12` bytes: `[uint32 unk0, uint32 roomStreamIdA, uint32 roomStreamIdB]`) (`case 0x2329u` of the inbound switch in **`sub_B0B290`** at `0x00B0B290` — the attribution to `sub_B0BE80` (`+0x2C0`) at `0x00B0C140` was the Pass-27 mis-attribution corrected in Pass 37; see §2.2).
   - Upon receiving `OBS S2C 9001`, the Broadcaster **immediately forwards `(roomStreamIdA, roomStreamIdB)` over Primary Encrypted TCP via `C2S 8061`** (`8` bytes: `[uint32 roomStreamIdA, uint32 roomStreamIdB]`) so the Game Server can advertise the live match stream to spectators!
   - Throughout the match, every P2P packet sent/processed by the Host is mirrored to the Observer Server inside **`OBS C2S 9004`** (`sub_B0BD80` at `0x00B0BD80`).
   - When the match ends, the Broadcaster sends **`OBS C2S 9009`** (`0` bytes) (`sub_B0BE50` (`+0x20`)) and closes Observer TCP — **but only if the stream was actually registered**. `sub_B0BE50` is one line: it sends `9009` iff `*(this + 1) != 0`, and that field is set by `OBS S2C 9001`. Its single call site (`sub_A0C6D0`) additionally requires `dword_11B687C != 0` **and** the spectator flag `CInfoSys + 6744 != 0`. A broadcaster that never received `9001` never sends `9009`, so a server must not treat `9009` as mandatory (Volume 8 §4, `AUDIT-gap-register` §4).

2. **Viewer / Spectator Role (Client watching a delayed or live match):**
   - Requests spectating on Primary TCP (`C2S 8062` / `8064`), receives `(obsIp, obsPort, streamIdA, streamIdB)` via Primary TCP (`S2C 8063` / `8065`).
   - Connects plaintext TCP to `(obsIp, obsPort)` and sends **`OBS C2S 9002`** (`8` bytes: `[uint32 streamIdA, uint32 streamIdB]`) (`sub_B0B0A0` at `0x00B0B0A0`).
   - Receives initial buffer state via **`OBS S2C 9006`** / **`9007`**, continuous encapsulated P2P frames via **`OBS S2C 9005`**, and stream-end via **`OBS S2C 9008`**.

### 2.2 Complete Observer TCP Opcode Specification (`9000`–`9009`)

> **⚠ Correction (Pass 27, partly withdrawn in Pass 37) — this table's "Function VA" column is unreliable.** The companion claim that five of the nine opcodes are absent from the binary was **wrong**; see the Pass 37 correction below.
>
> Two independent checks were run against `FreeStyleU_DEVM.exe`:
>
> 1. ~~**The opcode literals.**~~ ~~Only `0x2329` (`9001`), `0x232D` (`9005`), `0x232E` (`9006`) and `0x232F` (`9007`) appear anywhere in the decompiled program; `0x2328`/`0x232A`/`0x232C`/`0x2330`/`0x2331` have **zero** occurrences.~~ **WITHDRAWN (Pass 37) — this check searched only hexadecimal literals, and was wrong.**
>
> **⚠ Correction (Pass 37) — nine of the ten opcodes are present; only `9003` is absent.** The Pass-27 sweep searched for `0x2328`…`0x2331` as **hexadecimal** literals. That silently missed every site where the decompiler printed the value in **decimal** — which is most of them:
>
> | Opcode | Hex | What really appears in `FreeStyleU_DEVM.exe.c` | Site |
> | :---: | :---: | :--- | :--- |
> | `9000` | `0x2328` | `sub_C6E8E0(9000, 0, v8);` | `0x00B0AEE0` — broadcaster register |
> | `9001` | `0x2329` | `case 0x2329u:` | `0x00B0B290` — receive switch |
> | `9002` | `0x232A` | `sub_C6E8E0(9002, (char *)v8 - (char *)v7, v7);` | `0x00B0B0A0` — viewer subscribe |
> | `9003` | `0x232B` | — **absent** — | reserved gap |
> | `9004` | `0x232C` | `sub_C6E8E0(9004, v5 + 5, &v8);` | `0x00B0BD80` — broadcaster upload |
> | `9005` | `0x232D` | `case 0x232Du:` | `0x00B0B290` — receive switch |
> | `9006` | `0x232E` | `case 0x232Eu:` | `0x00B0B290` — receive switch |
> | `9007` | `0x232F` | `case 0x232Fu:` | `0x00B0B290` — receive switch |
> | `9008` | `0x2330` | `if ((unsigned __int16)v24 == 9008 && ...)` | `0x00B0B290` — `default:` arm |
> | `9009` | `0x2331` | `sub_C6E8E0(9009, 0, nullptr);` | `0x00B0BE50` — end stream |
>
> Two mechanisms hid them: **(a)** `sub_C6E8E0(__int16 opcode, unsigned __int16 len, void *payload)` takes the opcode as a plain `__int16` **argument**, which the decompiler prints in decimal; **(b)** `u_short` comparisons are printed as `case 0x232Du:` with a **`u` suffix**, which a `\b`-anchored hex regex rejects. Both confirmed by re-running the sweep in decimal form. **Check 2 below (the cited VAs) still stands** — but the cause is a stale `sub_B0BE80` decomposition, not missing opcodes, and the `9000/9002/9004/9009` rows are now directly evidenced.
> 2. **The cited VAs — SUPERSEDED as a layout claim (kept only as the record of the Pass-27 defect).** Five of the nine point *into the middle* of a function rather than at its entry; this table is the Pass-27 evidence, retained verbatim. The corrected `Function VA` column — `0x00B0B290` for the five S2C rows, `0x00B0BE50` for `9009` — is what §2.2's tables carry, and a reader must not lift VAs from this block:
>
> | Opcode | Cited VA | Actual enclosing function | Delta | What that function really is |
> | :---: | :--- | :--- | :---: | :--- |
> | `9001` | `0x00B0C140` | `0x00B0BE80` | `+0x2C0` | `CObserverSystem::Process_RoomUserList` |
> | `9005` | `0x00B0C1D0` | `0x00B0BE80` | `+0x350` | `CObserverSystem::Process_RoomUserList` |
> | `9006` | `0x00B0C290` | `0x00B0BE80` | `+0x410` | `CObserverSystem::Process_RoomUserList` |
> | `9007` | `0x00B0C2C0` | `0x00B0BE80` | `+0x440` | `CObserverSystem::Process_RoomUserList` |
> | `9008` | `0x00B0C2F0` | `0x00B0BE80` | `+0x470` | `CObserverSystem::Process_RoomUserList` |
> | `9009` | `0x00B0BE70` | `0x00B0BE50` | `+0x20` | `sub_B0BE50` (no stream-end logic found) |
>
> `sub_B0BE80` is the handler for **`S2C 6017` (`0x1781`, Room & PlayGround Team Member Roster Sync)** — Vol 5 §`6017` registers it as exactly that, and its three `sub_5A7FD0` assertions all name `"CObserverSystem::Process_RoomUserList"`. It contains an inner `switch (v62)` with only `case 1..4` and no `0x2328..0x2331` cases, and its three call sites are the dispatchers for `0x5DD` (`1501`), `0x1781` (`6017`) and `0x178E` (`6030`) — none of which are Observer opcodes. Pointing five Observer opcodes at five offsets inside a roster-sync handler is therefore a mis-attribution, not a layout.
>
> **What *is* verified — the real Observer dispatcher.** `sub_B0B290` (`0x00B0B290`) is the Observer receive loop, and it is the one place the Observer opcodes genuinely appear:

```c
while ( sub_C6E950(&v26) != 0 ) { if ( v26 == 5 ) { sub_B0B210(this); return 0; } }
sub_C6E8C0();
while ( sub_C6E920(&v24, &v25, (char *)v22) != 0 )
  switch ( (unsigned __int16)v24 ) {
    case 0x232Du:  /* 9005 -- viewer download frame: u8 category, u32 relTickMs, inner CPacketDecomposer frame */
    case 0x232Eu:  /* 9006 */
    case 0x232Fu:  /* 9007 */
    case 0x2329u:  /* 9001 -- u32/u32 stream ids, then emits C2S 8061 */
  }
```

The `0x232D` body reads exactly what §2.2 claims for `9005`: a byte (`SLOBYTE(v22[0])`), a dword at `+1` (`relTickMs`), then `sub_C6EF10(v21, &v22[1]+1, v25-5)` decompressing the inner P2P frame — and it then drives an adaptive-jitter computation over `this+76`/`+80`/`+84`/`+88`/`+92`/`+96`, which is the §2.3 playback-speed controller. The `0x2329` body emits `sub_C6E600(8061, …)`. So the payload layouts for `9001`/`9005`/`9006`/`9007` are sound; what was wrong was only the VA attribution, which should be `0x00B0B290` for all four.

**Net effect on §2.1 — revised in Pass 37.** The earlier conclusion ("direction and opcode numbers remain unverified") **does not survive**. All four named entry points are now opcode-anchored, and the direction is settled by the send primitive: `sub_C6E8E0(__int16 opcode, unsigned __int16 len, void *payload)` is an **outbound** call, so `9000`/`9002`/`9004`/`9009` are **C2S** exactly as §2.1 states — `sub_B0AEE0` registers a broadcaster, `sub_B0B0A0` subscribes a viewer (`v7[0] = Src; v7[1] = a5;` → `8` bytes), `sub_B0BD80` uploads a frame (`memcpy` + `sub_C6E8E0(9004, len + 5, …)` → `5 + len`), and `sub_B0BE50` ends the stream. Meanwhile `sub_B0B290` is the **inbound** loop: `sub_C6E920(&v24, &v25, v22)` pulls a frame, a `switch ((unsigned __int16)v24)` handles `0x2329`/`0x232D`/`0x232E`/`0x232F`, and its `default:` arm tests `v24 == 9008`. So **`9001`/`9005`/`9006`/`9007`/`9008` are S2C**, also exactly as §2.1 states. What remains genuinely open is narrower than before: the semantics of `9006`/`9007`, whose bodies are only `*(this + 16) = 1` / `= 0` — a single flag, with no payload read. **The VA attribution itself is closed:** the five S2C rows in the §2.2 table carry `0x00B0B290` (each a `case` arm of the inbound switch; `9008` the guarded `default:` arm), the C2S rows carry `0x00B0AEE0`/`0x00B0B0A0`/`0x00B0BD80`/`0x00B0BE50`, and the superseded five-row layout above is kept only as Pass-27's defect record.

All Observer TCP frames use the **unencrypted 8-byte Lurker header** (`[uint32 0, uint16 opcode, uint16 payloadLen]`):

| Opcode | Hex | Dir | Payload Len | Function VA | Exact Byte-Level Payload Layout & Semantics |
| :---: | :---: | :---: | :---: | :--- | :--- |
| **`9000`** | `0x2328` | C2S | `0` B | **`0x00B0AEE0`** — `sub_C6E8E0(9000, 0, v8)` | **Broadcaster Register:** Empty payload. Initializes a new live match stream slot on the Observer Server (`this[2]=1`, `this[3]=0`). |
| **`9001`** | `0x2329` | S2C | `12` B | **`0x00B0B290`** (`case 0x2329`) | **Broadcaster Stream Assigned:**<br>• `+0x00`: `uint32 statusOrNodeId`<br>• `+0x04`: `uint32 streamIdA` (`v5`)<br>• `+0x08`: `uint32 streamIdB` (`v6`)<br>Triggers immediate Primary TCP **`C2S 8061`** (`[uint32 streamIdA, uint32 streamIdB]`, `8` B). |
| **`9002`** | `0x232A` | C2S | `8` B | **`0x00B0B0A0`** — `sub_C6E8E0(9002, …)` | **Viewer Subscribe:**<br>• `+0x00`: `uint32 streamIdA` (`Src`)<br>• `+0x04`: `uint32 streamIdB` (`a5`)<br>Subscribes viewer (`this[2]=0`, `this[3]=1`, initial buffer target `10` s). |
| **`9004`** | `0x232C` | C2S | `5 + frameLen` | **`0x00B0BD80`** — `sub_C6E8E0(9004, v5 + 5, &v8)` | **Broadcaster Upload Frame:**<br>• `+0x00`: `uint8 frameCategory` (`a2`: `0` = normal P2P tick frame, `1` = keyframe/state snapshot `P2P 6708`)<br>• `+0x01`: `uint32 relTickMs` (`GetTickCount() - matchStartTick`)<br>• `+0x05`: `uint8 innerP2PFrame[frameLen]` — Complete inner `CPacketComposer` frame (`[u8 sum, u16 p2pOp, u16 p2pPayloadLen, payload]`, where `frameLen = 5 + p2pPayloadLen`). |
| **`9005`** | `0x232D` | S2C | `5 + frameLen` | **`0x00B0B290`** (`case 0x232D`) | **Viewer Download Frame:** Identical layout to `9004`:<br>• `+0x00`: `uint8 frameCategory`<br>• `+0x01`: `uint32 relTickMs`<br>• `+0x05`: `uint8 innerP2PFrame[frameLen]`<br>Queued in viewer playback ring buffer and dispatched into `CLogicLayer_Game::P2P` (`0x00A25300`) when playback clock reaches `relTickMs`. |
| **`9006`** | `0x232E` | S2C | `0` B | **`0x00B0B290`** (`case 0x232E`) | **Playback Enable:** the entire case body is `*(_DWORD *)(this + 16) = 1; break;`. Sets the `CObserverSystem + 16` playback-enable word. **⚠ Corrected in Pass 45** — previously described as "stream synchronized / begins playback clock", but the handler does nothing else: no clock is started, no buffer is flushed, no timer is reset. |
| **`9007`** | `0x232F` | S2C | `0` B | **`0x00B0B290`** (`case 0x232F`) | **Playback Disable:** the entire case body is `*(_DWORD *)(this + 16) = 0; break;` — the **exact inverse of `9006`**. **⚠ Corrected in Pass 45** — previously described as "stream error / unavailable, aborts viewer connection". There is no error path, no disconnect, and no state reset; `9006` and `9007` are a single enable/disable pair on one dword at `+16`. A server sending `9007` to signal failure would merely pause playback. |
| **`9008`** | `0x2330` | S2C | `0` B | **`0x00B0B290`** — `default:` arm, `v24 == 9008` | **Broadcast Ended (`EOF`):** Broadcaster finished the match (`9009`); viewer plays remaining buffered frames until empty, then exits match view. **Verified (Pass 45):** the arm is guarded `if ( (unsigned __int16)v24 == 9008 && *(_DWORD *)(this + 28) != 0 )` and then drives a vtable pair (`+44` then `+40` on the object at `this + 28`). If `this[28]` is null the frame is **silently dropped** — there is no state to fall back on. |
| **`9009`** | `0x2331` | C2S | `0` B | **`0x00B0BE50`** — `sub_C6E8E0(9009, 0, nullptr)` | **Broadcaster End Stream:** Sent by Broadcaster at match conclusion prior to closing Observer TCP socket. **⚠ Guard (Pass 45): the whole function is `11` lines and sends conditionally** — `if ( *(this + 1) != 0 ) return sub_C6E8E0(9009, 0, nullptr);`. `this[1]` is the "connected" word set to `1` by the register (`sub_B0AEE0`) and subscribe (`sub_B0B0A0`) paths and cleared to `0` on teardown, so **a broadcaster that never registered emits no `9009` at all**. A server must not wait for it as a mandatory terminator. |

#### 2.2.1 An undocumented hardcoded constant: the `12 × 12` slot clear

`sub_B0AEE0` (`9000`, broadcaster register) ends with a fixed nested loop that has no documentation anywhere in this specification:

```c
for ( i = 0; i < 12; ++i )
  for ( j = 0; j < 12; ++j )
    *(this + 12 * i + j + 25) = 720895;   /* 0x000AFFFF */
```

`720895` = **`0x000AFFFF`**, storing as the little-endian byte sequence `FF FF 0A 00` — i.e. `R=255, G=255, B=10, A=0` if read as `BGRA`. This is the **only occurrence of that literal in the entire `55 MB` listing**, so it is a genuine hardcoded constant rather than a shared palette entry.

The receiver is `CObserverSystem + (25 + 12·i + j)`, a **contiguous `144`-dword block at byte offset `+100`..`+676`**: a `12 × 12` grid indexed `[i][j]`. The register path zeroes `this[1]`…`this[4]` and `this[19]`..`this[21]` but leaves this grid unset, then fills all `144` cells with the same value. The most likely reading is a **slot/roster matrix initialised to a sentinel colour** (12 slots squared is exactly the observer's room/team geometry), but the consuming code was not located, so the semantic label is left unassigned. What is *certain* is the geometry (`12 × 12`, offset `+100`, stride `12`) and the value (`0x000AFFFF`) — a re-implementation that skips this initialisation starts with uninitialised grid memory rather than the sentinel.

### 2.3 Viewer Adaptive Playback Speed Controller (`sub_B0B290` at `0x00B0B290`)

> **⚠ Correction (Pass 45) — the previous description of this section was invented, not derived.** It claimed three playback-rate bands keyed on `bufferedSec` (`< 2.0` s → `0.85×`, `2.0`–`12.0` s → `1.00×`, `> 12.0` s → `1.10×`–`1.25×` catch-up). **None of that is in the binary.** `sub_B0B290` contains **`0`** occurrences of `2.0`, `12.0`, `0.85`, `1.1`, `1.25`, or even the token `float`; the same is true of the only function it calls for speed changes, `sub_B35720` (`0x00B35720`, **`6` lines**). There is no floating-point arithmetic and no multiplicative rate anywhere in the jitter controller. The real algorithm is pure integer milliseconds, below.

**The real adaptation algorithm (`sub_B0B290`, `152` lines).** It runs only inside `case 0x232D` (`9005`), i.e. **only while frames are arriving**. State lives in six dwords:

| Offset | Meaning |
| :--- | :--- |
| `+76` | `lastArrivalTick` (`GetTickCount()` at the previous frame), `0` = not yet seeded |
| `+80` | `lastRelTickMs` (the previous frame's `+1` field) |
| `+84` | `targetBufferMs` — the adaptive target, initialised to `10` |
| `+88` | `accumulatedLagMs` |
| `+92` | `lagSampleCount` |
| `+96` | `lastAdjustTick` |

Each frame computes `relDelta = relTickMs - this[80]` and `wallDelta = GetTickCount() - this[76]`, then:

1. **First frame** (`this[76] == 0`): seed `this[76] = GetTickCount()`, `this[80] = relTickMs`, `this[84] = 10`, zero the two accumulators.
2. **`wallDelta < relDelta`** (stream ahead of wall clock): `sub_B35720()` and re-anchor `this[76] = GetTickCount() - relDelta`.
3. **`lag = wallDelta - relDelta > 100` ms**: accumulate `this[88] += lag`, `this[92]++`.
4. **Recalibrate when `GetTickCount() - this[96] > 1500` ms and `this[92] > 20` samples**: `avg = this[88] / this[92]`; `target = 200 * avg / 100`; floor it at `90 * this[84] / 100`; clamp to `2000`; store to `this[84]`; call `sub_B35720()`; stamp `this[96]`.
5. **`lag > this[84]`** (buffer overflowed the target): `this[84] = 200 * lag / 100`, clamp `2000`, `sub_B35720()`, stamp `this[96]`, and if samples exist rescale the accumulators by `(100 * floor / 1000 + 100) / 100`.

Every constant is integer and hardcoded: **`100` ms** (per-frame lag floor), **`1500` ms** (recalibration period), **`20`** (minimum sample count), **`200`** (percent-per-lag scale), **`90`** (percent floor of the previous target), **`2000`** ms (hard ceiling), **`1000`** in the rescale. The `sub_B35720()` call is the only observable output and is **`6` lines** — it does not take a rate argument, so the "speed" is not a multiplier at all; the target buffer size is the entire control surface.

---

## 3. Master P2P / UDP Opcode Index (All 111 Opcodes: `1000`–`20006`)

All P2P packets are framed inside the **5-byte inner header** `[uint8 checksum, uint16 opcode, uint16 payloadLen]` (Volume 1, Section 3.2):
- **Polymorphic RX Dispatchers (`4` Receivers, `107` distinct opcodes):**
  - **`CLogicLayer_Game::sub_A25300` (`0x00A25300`)**: Standard PVP match RX (`83` opcodes in `3` `switch` arms; JCE debug log `"PacketDecompose_Play error C2H_CHARACTER_MOVE dwUserID = %d"`). On a host-owned match the elected Host adds `CLogicLayer_Host::sub_A4BE60` (`72` opcodes) on top — see §4.0.1.
  - **`CLogicLayer_GamePlayGround::sub_979E30` (`0x00979E30`)**: Street PlayGround RX (`63` switch cases; overrides `P2P 1101` → `0x0097EB90` `CLogicLayer_GamePlayGround::ProcessPacket_UserLogin` and `P2P 1103` → `0x0097F360` `CLogicLayer_GamePlayGround::ProcessPacket_UserRequest`).
  - **`CLogicLayer_GamePractice::sub_989D30` (`0x00989D30`)**: Practice/Challenge RX (`58` switch cases; shares `0x00A30320` / `0x00A30B50` / `0x00A30BF0` for `P2P 1101..1103`).
- **Built-In RakNet Diagnostic Logger (`PacketFileLogger` @ `0x00C94730`):** Statically linked RakNet 3.x plugin capable of dumping timestamped CSV packet traces to `"PacketLog%i.csv"` when attached to `RakPeer`.
- **TX-Only Opcodes (4):** `1036`, `1037` (`CLogicLayer_GamePractice` practice-only), `6623`, `6662` (legacy/debug signals with no RX case in `0x00A25300` or `0x00A4BE60`).
- **RX-Only Opcodes (4):** `1200`, `6616`, `6706`, `6707` (handled in `CLogicLayer_Game::P2P` `0x00A25300` for server/bot/host-injected events, never composed by client TX).
- **`float16` (`[1s|4e(bias 7)|11m]`) Active Opcodes in TW (`m_Udpsizepacking == 1`, `opt_idx_158 == 0`):** **ONLY `1001` (`3 × float16`), `1018` (`9 × float16`), and `1021` (`5 × float16`)**! Every other P2P opcode uses 32-bit IEEE-754 `float32`.

| Opcode | Hex | Role / Direction | TW Payload Size | Semantic Name | **RX Dispatcher** |
| :---: | :---: | :--- | :---: | :--- | :---: |
| **`1000`** | `0x03E8` | Peer → Host | `20` B | PeerPosInit / SpawnSync | `H` |
| **`1001`** | `0x03E9` | Peer → Host → All Peers | `9` B | CharStateChange (float16 x3 in TW) | `H·G·P·R` |
| **`1003`** | `0x03EB` | Peer → Host → All Peers | `38` B | CharMoveAction / DriveSync | `H·G·P·R` |
| **`1004`** | `0x03EC` | Peer → Host → All Peers | `11` B | CharStop / StandSync | `H·G·P·R` |
| **`1007`** | `0x03EF` | Peer → Host → All Peers | `24` B | PassRequest / BallTarget | `H·G·P·R` |
| **`1008`** | `0x03F0` | Peer → Host → All Peers | `40` B | PassExecute / BallPassTrajectory | `H·G·P·R` |
| **`1009`** | `0x03F1` | Peer → Host → All Peers | `13` B | ShotAttempt / ShootCurveSync | `H·G·P·R` |
| **`1011`** | `0x03F3` | Peer → Host → All Peers | `24` B | BlockAttempt / BlockResult | `H·G·P·R` |
| **`1012`** | `0x03F4` | Peer → Host → All Peers | `13` B | StealAttempt / StealResult | `H·G·P·R` |
| **`1013`** | `0x03F5` | Peer → Host → All Peers | `12` B | CatchBall / LooseBallPickup | `H·G·P·R` |
| **`1015`** | `0x03F7` | Peer → Host → All Peers | `11` B | FaceUp / BoxOut / BackDown | `H·G·P·R` |
| **`1016`** | `0x03F8` | Peer → Host → All Peers | `22` B | Pivot / Fake / HandChange | `H·G·P·R` |
| **`1017`** | `0x03F9` | Peer → Host → All Peers | `37` B | AlleyOop / HookUpPass | `H·G·P·R` |
| **`1018`** | `0x03FA` | Peer → Host → All Peers | `22` B | BallPhysics / LooseBallSync (float16 x9 in TW) | `H·G·P·R` |
| **`1019`** | `0x03FB` | Peer → Host → All Peers | `13` B | ShotResult / RimBounceOutcome | `H·G·P·R` |
| **`1020`** | `0x03FC` | Peer → Host → All Peers | `16` B | Dunk / LayupSync | `H·G·P·R` |
| **`1021`** | `0x03FD` | Peer → Host → All Peers | `14` B | ContinuousJoystickMove (float16 x5 in TW) | `H·G·P·R` |
| **`1022`** | `0x03FE` | Peer → Host → All Peers | `16` B | PassIntercept / Deflection | `H·G·P·R` |
| **`1023`** | `0x03FF` | Peer → Host → All Peers | `15` B | DivingCatchAttempt | `H·G·P·R` |
| **`1024`** | `0x0400` | Peer → Host → All Peers | `15` B | CharacterAnimTrigger / Emote | `H·G·P·R` |
| **`1025`** | `0x0401` | Peer → Host → All Peers | `12` B | DashDribble / StaminaSync | `H·G·P·R` |
| **`1026`** | `0x0402` | Peer → Host → All Peers | `15` B | SkillTrigger / FreestyleActivate | `H·G·P·R` |
| **`1027`** | `0x0403` | Peer → Host → All Peers | `15` B | DirectPassTarget | `H·G·P·R` |
| **`1028`** | `0x0404` | Peer → Host → All Peers | `11` B | ShotFake / DoubleClutch | `H·G·P·R` |
| **`1029`** | `0x0405` | Host → All Peers | `24` B | JumpBallAction | `G·P·R` |
| **`1030`** | `0x0406` | Host → All Peers | `32` B | TipIn / TipOut / TipDunk | `G·P·R` |
| **`1031`** | `0x0407` | Peer → Host → All Peers | `17` B | ScreenCollisionResult | `H·G·P·R` |
| **`1032`** | `0x0408` | Peer → Host → All Peers | `2` B | AnkleBreak / DownState | `H·G·P·R` |
| **`1033`** | `0x0409` | Peer → Host → All Peers | `13` B | ThrowPass / RunningCatch | `H·G·P·R` |
| **`1034`** | `0x040A` | Peer → Host → All Peers | `16` B | BackDribbleSync | `H·G·P·R` |
| **`1035`** | `0x040B` | Peer → Host → All Peers | `2` B | QuickChat / VoiceMacroInGame | `H·G·P·R` |
| **`1036`** | `0x040C` | TX-Only | `28` B | PracticeCustomActionA (TX-Only) | *(TX only)* |
| **`1037`** | `0x040D` | TX-Only | `0` B | PracticeCustomActionB (TX-Only) | *(TX only)* |
| **`1038`** | `0x040E` | Peer → Host → All Peers | `15` B | SpecialCharacterTransform / Action | `H·G·P·R` |
| **`1039`** | `0x040F` | Peer → Host → All Peers | `15` B | Buff / CardTriggerSync | `H·G·P·R` |
| **`1040`** | `0x0410` | Peer → Host → All Peers | `15` B | Stamina / ConditionUpdate | `H·G·P·R` |
| **`1041`** | `0x0411` | Peer → Host → All Peers | `11` B | MarkTarget / SwitchDefender | `H·G·P·R` |
| **`1042`** | `0x0412` | Peer → Host → All Peers | `16` B | NicePass / AssistChainFlag | `H·G·P·R` |
| **`1043`** | `0x0413` | Peer → Host → All Peers | `12` B | PostUpPush / TussleContest | `H·G·P·R` |
| **`1044`** | `0x0414` | Peer → Host → All Peers | `16` B | InterceptStateSync | `H·G·P·R` |
| **`1045`** | `0x0415` | Peer → Host → All Peers | `2` B | Shadow / DelayedStateSync | `H·G·P` |
| **`1046`** | `0x0416` | Peer → Host → All Peers | `2` B | PlayerHudBadgeStateSync (`sub_A38ED0` → `sub_A38F80`) | `H·G·P` |
| **`1047`** | `0x0417` | Peer → Host → All Peers | `2` B | QuarterStagePhaseSync (`sub_A40FE0` → `sub_A41090`) | `H·G` |
| **`1060`** | `0x0424` | Peer → Host → All Peers | `7` B | ActorStaminaAndBuffGaugeSync (`sub_A1CF10` → `sub_A1D010`) | `H·G` |
| **`1101`** | `0x044D` | Peer → Host → All Peers | `40 + L_s` + Σ(`4 + L_p`) B (`L_s`,`L_p` = blob length sent verbatim) | ProcessPacket_UserLogin (`sub_A30000` → `sub_A30320` / PlayGround `sub_97EB90`) | `H·G·P·R` |
| **`1102`** | `0x044E` | Peer → Host → All Peers | `4` B | ProcessPacket_UserLogout (`sub_A30250` → `sub_A30B50`) | `H·G·P·R` |
| **`1103`** | `0x044F` | Peer → Host → All Peers | `4` B (Req) / `4 + N×stride` (Reply) | ProcessPacket_UserRequest (`sub_A2FF60` → `sub_A4DEE0` → `sub_A30BF0` / PlayGround `sub_97F360`) | `H·G·P·R` |
| **`1200`** | `0x04B0` | RX-Only | `40` B | AI / BotStateSync (RX-Only) | `H` |
| **`1230`** | `0x04CE` | Peer → Host | `1` B | HudSubEventRequest (`sub_A38CA0` → `sub_A4CEE0`) | `H` |
| **`1231`** | `0x04CF` | Host → All Peers | `1` B | HudSubEventBroadcast (`sub_A4CEE0` → `sub_A39030`) | `G·P·R` |
| **`1240`** | `0x04D8` | Peer → Host | `3` B | Event / MinigameBallTrigger | `H` |
| **`1241`** | `0x04D9` | Host → All Peers | `3` B | Event / BonusTargetHit | `G·P·R` |
| **`1242`** | `0x04DA` | Peer → Host → All Peers | `17` B | Event / ScoreMultiplierSync | `H·G·P·R` |
| **`1243`** | `0x04DB` | Peer → Host | `3` B | FreestyleAnimTriggerValidate (`sub_A1F4E0` → `sub_A4D450`) | `H` |
| **`1244`** | `0x04DC` | Peer → Host | `2` B | ShotPointValueNotify (`sub_A15380` → `sub_A4C900`) | `H` |
| **`1245`** | `0x04DD` | Peer → Host | `0` B | PostScoreOrPeriodSkipReady (`sub_A154C0` → `sub_A4CA70`) | `H` |
| **`1300`** | `0x0514` | Peer → Host → All Peers | `2 + 2×slotCount` B (`slotCount = 0..255`) | TacticalFormationSlotSync (`sub_A1C920` → `sub_A4D770` → `vtable+244`: `sub_A1CBE0` / Practice `sub_989B00`) | `H·G·R` |
| **`1301`** | `0x0515` | Peer → Host | `1` B | TutorialMissionStepComplete (`sub_9948B0` → `sub_A487C0`) | `H` |
| **`1304`** | `0x0518` | Peer → Host | `2` B | TeamQuickMarkRequest (`sub_A38D40` → `sub_A4CFA0`) | `H` |
| **`1305`** | `0x0519` | Host → PlayGround/Practice Peers | `2` B | TeamQuickMarkBroadcast (`sub_A4CFA0` → PlayGround `0x00979E30` / Practice `0x00989D30` `sub_A391E0`) | `G·P·R` |
| **`5011`** | `0x1393` | Host → All Peers | `0` B | HalfTimeRelaxSequenceStart (`sub_A58CC0` → `sub_A38620`, `"call_relax"`) | `G` |
| **`5013`** | `0x1395` | Host → All Peers | `0` B | HalfTimeRelaxSkipBroadcast (`sub_A58D50` → `sub_A38700`) | `G` |
| **`5014`** | `0x1396` | Peer → Host | `0` B | HalfTimeRelaxSkipRequest (`sub_A387D0` → `sub_A58DE0`) | `H` |
| **`5015`** | `0x1397` | Peer → Host | `0` B | HalfTimeRelaxEndBarrierAck (`sub_A38860` → `sub_A58E00`) | `H` |
| **`6500`** | `0x1964` | Host → All Peers | `36` B | LooseBallPossessionBroadcast (`sub_A4BC00` → `sub_A25270`) | `G·P·R` |
| **`6501`** | `0x1965` | Host → All Peers | `25` B | ReboundBallContestBroadcast (`sub_A4BB00` → `sub_A25200`) | `G·P·R` |
| **`6600`** | `0x19C8` | Host → All Peers | `16` B | CheckBallAndCourtSetupBroadcast (`sub_A46110` → `sub_A31CB0`) | `G` |
| **`6601`** | `0x19C9` | Host → All Peers | `12 + 8·N` (min) … `12 + 12·N` (max) B | PeerReadyForMatch / LoadComplete | `G·P·R` |
| **`6602`** | `0x19CA` | Host → All Peers | `16` B | HostMatchStartCountdown | `G·P·R` |
| **`6603`** | `0x19CB` | Host → All Peers | `8` B | QuarterTipOff / BallSpawn | `G·P·R` |
| **`6604`** | `0x19CC` | Host → All Peers | `4` B | ScoreGoal / PointsAwarded | `G·P·R` |
| **`6605`** | `0x19CD` | Host → All Peers | `4` B | CheckBall / InboundSetup | `G·P·R` |
| **`6606`** | `0x19CE` | Host → All Peers | `0` B | Violation_24SecShotClock | `G·P·R` |
| **`6607`** | `0x19CF` | Host → All Peers | `4` B | ClockSync / GameTimerTick | `G·P·R` |
| **`6608`** | `0x19D0` | Host → All Peers | `0` B | MatchEnd / RegulationFinish | `G·P·R` |
| **`6609`** | `0x19D1` | Host → All Peers | `0` B | OvertimeStart | `G·P·R` |
| **`6610`** | `0x19D2` | Host → All Peers | `4` B | ReplayStart / HighlightSync | `G` |
| **`6611`** | `0x19D3` | Host → All Peers | `4` B | ReplaySkipVote | `G` |
| **`6612`** | `0x19D4` | Peer → Host → All Peers | `0` B | PossessionChange / OffenseTeamSet | `H·G` |
| **`6613`** | `0x19D5` | Peer → Host | `0` B | OutOfBounds | `H` |
| **`6614`** | `0x19D6` | Host → All Peers | `0` B | Violation_8SecHalfCourt | `G` |
| **`6615`** | `0x19D7` | Host → All Peers | `0` B | Violation_5SecInbound | `G` |
| **`6616`** | `0x19D8` | RX-Only | `8` B | HostForceBallReset (RX-Only) | `G` |
| **`6617`** | `0x19D9` | Host → All Peers | `8` B | JumpBallSetup | `G` |
| **`6618`** | `0x19DA` | Host → All Peers | `0` B | Violation_Backcourt | `G` |
| **`6619`** | `0x19DB` | Peer → Host → All Peers | `0` B | GoalCeremonyEnd / ReadyNextPlay | `H·G` |
| **`6620`** | `0x19DC` | Peer → Host → PlayGround Peers | `4` B | PlayGroundTeamChangeMenuLock (`sub_981440` → `sub_A57FF0` → `sub_981F00`) | `H·P` |
| **`6621`** | `0x19DD` | Host-Client → Host → PlayGround Peers | `48` B (`6 × 8` B) | PlayGroundLiveTeamRosterReassign (`S2C 6036` `sub_981580` → `sub_A58460` → `sub_981850`) | `H·P` |
| **`6622`** | `0x19DE` | Peer → Host → PlayGround Peers | `8` B | PlayGroundSpecialActionOrIdleReset (`sub_981670` → `sub_A58580` → `sub_9817C0`) | `H·P` |
| **`6623`** | `0x19DF` | TX-Only | `8` B | LegacyStateAck (TX-Only) | *(TX only)* |
| **`6625`** | `0x19E1` | Peer → Host → All Peers | `0` B | SceneCutSkip / IntroReady | `H·G` |
| **`6627`** | `0x19E3` | Peer → Host | `0` B | PeerPause / SyncBarrierReq | `H` |
| **`6628`** | `0x19E4` | Peer → Host | `0` B | PeerResume / SyncBarrierReady | `H` |
| **`6629`** | `0x19E5` | Host → All Peers | `0` B | HostResumeBroadcast | `G` |
| **`6630`** | `0x19E6` | Host → All Peers | `0` B | Violation_3SecPaint (m_b3SecViolation=1) | `G` |
| **`6631`** | `0x19E7` | Host → All Peers | `4` B | ShotClockReset14or24 | `G` |
| **`6632`** | `0x19E8` | Peer → Host → PlayGround Peers | `4` B | PlayGroundDynamicJoinLoadBarrier (`sub_9814E0` → `sub_A58360` → `sub_981F70`) | `H·P` |
| **`6633`** | `0x19E9` | Host-Client → Host → PlayGround Peers | `2`/`19` B (TX→Host) / `0` B (Host→Peers) | PlayGroundAISubProfileSyncAndStartBarrier (`sub_9848B0` → `sub_A580D0` → `0x00979E30` `sub_932D70`) | `H·P` |
| **`6640`** | `0x19F0` | Host → All Peers | `0` B | TriggerPeerNetQualityReport (`sub_A47D40` → `sub_A37200` → `TCP C2S 8499`) | `G` |
| **`6660`** | `0x1A04` | Peer → Host | `0` B | ForfeitRequest | `H` |
| **`6661`** | `0x1A05` | Host → All Peers | `0` B | HostForfeitBroadcast | `G` |
| **`6662`** | `0x1A06` | TX-Only | `0` B | DebugOrPracticeSignal (TX-Only) | *(TX only)* |
| **`6702`** | `0x1A2E` | Peer → Host | `8` B | HostScoreStateVerifyReq | `H` |
| **`6703`** | `0x1A2F` | Peer → Host | `2` B | GoalBlockOrGoalReqContest | `H` |
| **`6704`** | `0x1A30` | Peer → Host | `3` B or `22` B (one leading flag byte) | PeerStatSnapshotReport | `H` |
| **`6705`** | `0x1A31` | Peer → Host | `1` B | PreStartGuardNotice | `H` |
| **`6706`** | `0x1A32` | RX-Only | `4` B | HostSyncTokenA (RX-Only) | `G·P·R` |
| **`6707`** | `0x1A33` | RX-Only | `4 + 104·N` B (`N` = player count) | HostSyncTokenB (RX-Only) | `G·R` |
| **`6708`** | `0x1A34` | Host → All Peers | `0` B (Req) / `102 + 48·N` B (Snapshot; `110 + 48·N` with the `dword_11B6A6C` TW tail) | FullMatchStateSnapshot (LateJoin / Observer) | `G` |
| **`20005`** | `0x4E25` | Peer → Host → All Peers | `4` B (timer echo) / `8` B (ping w/ echoed stamp) | P2P_PingRttProbe | `H·G` |
| **`20006`** | `0x4E26` | Host → All Peers | `12` B | PongEcho (re-stamped from the same `CPacketComposer` via `sub_A57A80`) | `G` |

---

### 3.1 Court Coordinate System & Physical Units (Cross-Reference for Every `float16`/`float32` Field)

Every positional payload in §4 (`1000`, `1001`, `1003`, `1018`, `1021`, `1027`, `1101`, `1103`, `6621`, …) carries **metres in an X-forward / Y-up / Z-lateral court frame**, not centimetres and not a normalised `0..1` space. The authoritative constants are compiled into `FreeStyleU_DEVM.exe` **and** duplicated verbatim in the shipped Lua (`work_dreamAI/Script/system_const.lua`, `cp949`) — the two agree, so a server can validate positions against them:

```lua
-- system_const.lua (cp949) -- mirrored in the client's C++ constants
Z_MiddleBorder = 3.     -- court split into 3 lateral lanes
X_Rim          = 12     -- rim x-position (same basket both ends of a half, mirrored by sign)
X_ForeBound    = 2.0    -- front court bound
X_BackBound    = 11.0   -- back court bound
Z_LeftBound    = -6.5
Z_RightBound   =  6.5
Y_ShootBall    = 1.7    -- ball height above floor while held in a shot
DIST_3Point    = 7.2
DIST_LayUp     = 2.425
DIST_Block     = 2.0
DIST_Mark      = 0.5    DIST_MaxMark = 0.6    DIST_Evade = 1.3
DIST_FaceUp    = 1.0    DIST_BallToCatch = 1.0
DIST_MoveMark  = 0.5    DIST_MinMove = 0.4    DIST_BreakThrough = 1.5
DIST_MaxRebound= 2.5    DIST_BackDown = 1.0   DIST_DivingMin = 0.3
DIST_DivingMax = 0.6    Y_DivingMax = 2.5     Y_DivingMin = 0.1
DIST_Disturb   = 1.0    DIST_Steal  = 1.0     DIST_ChangeMark = 1.0
DIST_MaxShoot_C= 3.0    DIST_MinShoot_F = 3.0 DIST_MaxShoot_F = 7.0
DIST_MinShoot_G= 4.0    DIST_MaxShoot_G = 7.5
DIST_ToRimMaxBoxOut = 7.0   DIST_ToRimMinBoxOut = 2.0   DIST_BoxOut = 1.0
ANGLE_Evade = 30.  ANGLE_Total = 180.  PI = 3.141592
```

**The court is three nested rectangular zones, and the zone bounds are the authoritative geometry** (Pass 47 — these were previously undocumented). `system_const.lua` lines `2774`–`2785` define them, and they supersede the single `X_ForeBound`/`X_BackBound` pair above for any zone-aware validation:

| Zone | `MinX` | `MaxX` | `MinZ` | `MaxZ` | Reading |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`GZ`** | `9.5` | `11` | `-2` | `2` | innermost — the **rim / restricted area**. `X` reaches `11`, one metre short of the rim at `12` |
| **`MZ`** | `6` | `11` | `-4` | `4` | mid range — the two-point band |
| **`TZ`** | `4` | `11` | `-6.5` | `6.5` | outermost — the three-point band. **`TZMinZ`/`TZMaxZ` are exactly `Z_LeftBound`/`Z_RightBound`**, confirming that pair is a genuine lateral court bound and not an action offset |

All three zones share `MaxX = 11` (`X_BackBound`) and differ only in how far down-court they start (`9.5` / `6` / `4`) and how wide they are laterally (`±2` / `±4` / `±6.5`). A shot's classification is therefore **which of three nested rectangles the shooter stands in**, not a single `7.2` distance test — `DIST_3Point = 7.2` is used elsewhere, but the zone model is what matches the shipped geometry.

⚠ **A false lead worth recording.** `6.5` also appears `22` times in the C++ as an *assignment* and only `5` times as a comparison, and `CLogicLayer_Game::sub_A32A90` (`500` lines) sets `v36 = ±6.5` inside an arm-action `switch` alongside heights `0.21f` / `4.13f`. It is tempting to conclude that `Z_LeftBound`/`Z_RightBound` are action offsets rather than court bounds. **They are not** — the Lua names them `TZMinZ`/`TZMaxZ` in an explicit `-- 게임 플레이 영역(코트 위치좌표)` ("game-play area, court position coordinates") block. Both facts are true: the same numeric value legitimately serves as a court bound *and* as an arm-reach offset. Numeric identity is not semantic identity.

`DIST_3Point = 7.2` and `DIST_LayUp = 2.425` have different roles, which the previous text conflated. `2.425` is a **comparison constant** in four separate functions (`00486410`, `0053BC10`, `009632E0`, `00969F90`), matching its use as a layup-distance test. `7.2` appears only three times and always as an **assignment** (`*v13 = 7.2f`), so it is stored into a field rather than tested against a position — the "`>= 7.2` is a three-pointer" rule in the table below is a server-side convention, not a client-side comparison.

Implications for a server that has to sanity-check or fabricate positions:

| Quantity | Legal range from the constants | Why it matters |
| :--- | :--- | :--- |
| `X` (along court) | `2.0 .. 12.0` inside the playing area, `0.0` baseline | `X_Rim = 12` puts the rim *at the far bound*, so a shot at `X > 12` is behind the backboard — an easy desync/cheat detector |
| `Z` (lateral) | `-6.5 .. +6.5`, lanes split at `±3.0` | Out-of-lane motion (`\|Z\| > 6.5`) never occurs legitimately |
| `Y` (height) | `0.0` floor, `1.7` held ball, `2.5` max dive reach | Any `Y` much above `3` is a physics desync, not a legal jump |
| Shot classification | `< 2.425` layup, `< 7.2` two-pointer, `>= 7.2` three | Must be evaluated from the **shooter's** position at release, matching `P2P 1009` |
| Ballistic gravity | `-9.8 m/s²` (`CSimulator`, Vol 8 §5.2) | `float16` represents `-9.8` as `0xD1CC` = `-9.796875`; always use the unquantised value server-side |

`float16` (`[1s|4e|11m]`, Vol 1 §4) resolves `12.0`, `-6.5`, `±3.0`, `1.0`, `2.0`, `2.5` **exactly** and everything else to within `~0.002` at court scale, so distances and ranges above survive the round-trip; only velocities and heights above `511.875` would wrap (§4.1 of Vol 1).

**Re-derived in full (Pass 47)** — every constant in the block above, encoded and decoded with the `[1s|4e(bias 7)|11m]` layout:

| Constant | Value | `float16` | Decoded | Error |
| :--- | :---: | :---: | :---: | :---: |
| `X_Rim` | `12.0` | `0x5400` | `12.000000` | **exact** |
| `X_ForeBound` | `2.0` | `0x4000` | `2.000000` | **exact** |
| `X_BackBound` | `11.0` | `0x5300` | `11.000000` | **exact** |
| `Z_LeftBound` | `-6.5` | `0xCD00` | `-6.500000` | **exact** |
| `Z_RightBound` | `6.5` | `0x4D00` | `6.500000` | **exact** |
| `Z_MiddleBorder` | `3.0` | `0x4400` | `3.000000` | **exact** |
| `DIST_Block` | `2.0` | `0x4000` | `2.000000` | **exact** |
| `Y_DivingMax` | `2.5` | `0x4200` | `2.500000` | **exact** |
| `GZMinX` / `GZMaxX` / `MZMinX` / `TZMinX` | `9.5` / `11.0` / `6.0` / `4.0` | `0x5180` / `0x5300` / `0x4C00` / `0x4800` | all exact | **exact** |
| `Y_ShootBall` | `1.7` | `0x3D99` | `1.699707` | `0.000293` |
| `DIST_LayUp` | `2.425` | `0x41B3` | `2.424805` | `0.000195` |
| `DIST_3Point` | `7.2` | `0x4E66` | `7.199219` | `0.000781` |
| gravity | `-9.8` | `0xD1CC` | `-9.796875` | `0.003125` |

All twelve integer-valued and half-step constants (`9.5`, `6.0`, `4.0` included) are **exactly representable**; the four non-representable ones are the only genuinely irrational-in-binary values, and none drifts by more than `0.003125`. The `-9.8 → 0xD1CC = -9.796875` figure stated previously is **confirmed correct** — and is worth stating because it is easy to compute wrong.

> ⚠ **The `11m` trap.** A hand-rolled encoder that takes only the **top 10** mantissa bits (`(u >> 13) & 0x3FF`, the layout of IEEE `binary16`) instead of **11** (`(u >> 12) & 0x7FF`) produces `0xD0E6` for `-9.8` and decodes it to `-8.898438` — a `0.9` m/s² error, and `12.0` comes out as `10.0`. Gate 6 in Vol `11`'s harness exists precisely to catch this. When re-deriving, always confirm the encoder round-trips `12.0`, `-6.5`, and `3.0` exactly before trusting any other value; if those three fail, the mantissa width is wrong.



## 4. Exhaustive Byte-Level Wire Layouts for All 111 P2P / UDP Opcodes

Every opcode below documents its exact `CPacketComposer` (`TX`) and `CPacketDecomposer` (`RX`) operations extracted from `FreeStyleU_DEVM.exe`. Where a `CClientOption` gate (`dword_11B6xxx`) appears, the **active Taiwan (`TW 2013-04-16`) branch is explicitly marked**.

### 3.2 ⚠ The Transmission-Side Gate — `m_LogicTestMode` Can Suppress All UDP

Before any section 4 layout is exercised, the **send path itself** branches. Every P2P packet is handed to `sub_A1A8D0` (`0x00A1A8D0`), which chooses one of two entirely different behaviours:

```c
void sub_A1A8D0(_DWORD **this, unsigned __int16 *a2, int a3)
{
  if ( sub_A01000(dword_11B5ED8) != 2
    && (dword_11B687C == 0
     || *(_BYTE *)(state + 6744) == 0) )
  {
    if ( ((*(_DWORD *)(state + 4740) & 0x2F) != 0) || dword_11B69B0 == 1 )
      sub_A4BDA0(a2);                    /* LOCAL LOOPBACK - no datagram sent */
    else
    {
      sub_C6F4C0((int)a2);
      sub_AEEFE0((int)sub_808D30(), buf, sub_C6F920(a2), 1u);   /* real transport */
    }
  }
}
```

`dword_11B69B0` is `CClientOption` slot `112` (`m_LogicTestMode`, offset `+448`, Vol `02` §2). When it is `1`, `sub_A4BDA0` (`0x00A4BDA0`) does not transmit: its whole body is `15` lines with **zero network calls**, and it feeds the packet to `sub_A4BE60` (`0x00A4BE60`) — the **Host dispatcher** of section 4.0 — so the packet is `Host`-dispatched inside the sending process.

| `m_LogicTestMode` | Behaviour | Wire effect |
| :---: | :--- | :--- |
| `0` (clean install, constructor default; the startup `.\clientoption.opt` `[CLIENTOPTION]` loader `sub_5C8FB0` also re-reads it with default `0`) | `sub_C6F4C0` → `sub_AEEFE0` | normal P2P transmit |
| `1` (set by `0x00727290` from the `LoadLogicTestMode` XML, or by the opt `m_LogicTestMode` key if the file exists) | `sub_A4BDA0` → `sub_A4BE60` | **no datagram emitted; local loopback only** |

A peer in logic-test mode is indistinguishable from a silent one at the socket. Validators and emulators must therefore treat an unexpected absence of P2P traffic as **possibly a client-side mode**, not automatically as a stall or desync.

### 4.0 Polymorphic P2P Host-RX & Peer-RX Dispatch Architecture (`Host`, `Game`, `PlayGround`, `Practice`)

On the receiving side, UDP/P2P packets are split between the authoritative Host star-hub (`CLogicLayer_Host`, singleton `dword_11B607C`, receiving via `IFSP2PNetEventHandler` subobject at `+0x04` → `0x00A58E70` `a2 == 6` → `0x00A4BE60`) and the three polymorphic Peer court-simulation logic layers (`CLogicLayer` virtual slot `vtable + 24`, `OnP2PPacket`):

| Logic Layer Class (`.rdata` RTTI) | Vtable VA | RX Dispatcher VA | Handled P2P Opcodes | Role, Mode-Exclusive Opcodes, & Virtual Overrides |
| :--- | :---: | :---: | :---: | :--- |
| **`CLogicLayer_Host`** *(Authoritative Match / PlayGround / Practice Star-Hub)* | `0x010B0A20` *(+`0x04` `IFSP2PNetEventHandler` `0x010B0A18`)* | `0x00A4BE60` *(via `0x00A58E70` `a2 == 6`)* | **`72`** (`1000..1060` [`40`], `1101..1103` [`3`], `1200..1245` [`7`], `1300..1304` [`4`], `5014..5015` [`2`], `6612..6660` [`9`], `6702..6705` [`4`], `6620..6633` [`3`]) | Updates `*(dword_11B607C + 164) = GetTickCount()`, extracts `16`-byte sender endpoint via `sub_C6F3B0`, validates Peer→Host requests (`1000..1060`, `1101..1103`, `1230`→`1231`, `1240`→`1241`, `1304`→`1305`, `5014..5015`, `6612..6660`, `6702..6705`), runs `CSimulator` (`simulator.pak` `shoot_0..32.bml` `10`-float `<curve>` ballistic rim-bounce polynomials: $p(t) = a\Delta t^2 + v\Delta t + p_0$ with $a_y = -4.9\text{ m/s}^2$), and rebroadcasts authoritative state to connected peers. |
| **`CLogicLayer_Game`** *(Competitive 3v3 / 2v2 / 1v1 / Tournament)* | `0x010B00D4` | `0x00A25300` | **`83`** (`v32 -= 1001` [`47`] + `v32 -= 6501` [`29`] + direct-switch `1305, 5011, 5013, 6500` [`4`] + `1300`, `20005`, `20006`) | Dispatches `P2P 1300` (`0x0514`) via virtual slot **`vtable + 244` (`0x00A1CBE0`)**; handles competitive rules/violations (`6600..6619`, `6625..6631`, `6640`, `6661`, `6706..6708`) and observer/reliable ack (`20005`, `20006`). Does **not** handle `1305` or `6620..6633`. |
| **`CLogicLayer_GamePlayGround`** *(3D Street Plaza / Dynamic Drop-In Court)* | `0x010ACF9C` | `0x00979E30` | **`63`** | **Exclusively handles `5` PlayGround P2P opcodes (`6620`, `6621`, `6622`, `6632`, `6633`)** + shares **`1305`** (`0x00A391E0`) with `Practice`; **overrides `P2P 1101` (`0x0097EB90`, `"CLogicLayer_GamePlayGround::ProcessPacket_UserLogin"`)** and **`P2P 1103` (`0x0097F360`, `"CLogicLayer_GamePlayGround::ProcessPacket_UserRequest"`)**; suppresses `6601..6607` as explicit no-op `break` cases. |
| **`CLogicLayer_GamePractice`** *(Team Practice / Free Practice Court)* | `0x010AD484` | `0x00989D30` | **`58`** | Shares **`1305` (`0x0519` → `0x00A391E0`)** with `PlayGround`; **overrides virtual slot `vtable + 244` (`0x00989B00`) for `P2P 1300` (`0x0514`)**, removing the `CInfoSys + 6744 == 1` and `sub_A01000(dword_11B5ED8) == 2` practice-suppression guards present in `CLogicLayer_Game::sub_A1CBE0` so defensive mark assignments function in multi-peer Team Practice. |

#### 4.0.1 Executed Dispatcher Census (all four tables re-derived from the binary)

`case` labels were counted mechanically, applying the same constant bias the decompiler folded into each `switch` arm on `v32` (`-= 1001` → `+1001`, `-= 6501` → `+6501`); omitting that bias is why an early reading under-counted `CLogicLayer_Game` by `44` opcodes.

| Dispatcher | VA | `case` labels | Opcode set | Notes |
| :--- | :--- | :---: | :--- | :--- |
| `CLogicLayer_Game` | `0x00A25300` | `80` (`76` distinct after `0`/`100`/`101`/`102` fall-through pairs) | **`83`** | `47` (`1001`-based) + `29` (`6501`-based) + `4` (direct `1305/5011/5013/6500`) + `1300`, `20005`, `20006` |
| `CLogicLayer_Host` | `0x00A4BE60` | `72` | **`72`** | flat `switch`; no bias, no fall-through |
| `CLogicLayer_GamePlayGround` | `0x00979E30` | `63` | **`63`** | flat `switch` on `a2` |
| `CLogicLayer_GamePractice` | `0x00989D30` | `58` | **`58`** | flat `switch` on `a2` |

Cross-checks that hold exactly:

- **Union of all four dispatchers = `107`** opcodes, and `CPacketComposer::possible_ctor_or_dtor_0(_, op)` is instantiated for **`107`** distinct opcodes — TX reachability and RX reachability agree with no gaps.
- **`5` opcodes are never composed** (`1200`, `6616`, `6706`, `6707`, `20006`) — all are `RX-Only`, and `20006` is the apparent exception: it is *re-labelled* rather than composed (`sub_A57A80` sends the ack frame, then calls `sub_C6F480(pkt, 20006)` to rewrite the opcode before the second `sub_AEEF20` send).
- **`4` opcodes are TX-only** (`1036`, `1037`, `6623`, `6662`) — no `case` in any dispatcher.
- **`Game` and `Host` are disjoint at the top end:** `5011`/`5013` go only to `Game`, `5014`/`5015` only to `Host`, and `1301`/`1304`/`6627`/`6628` only to `Host` while `1305` never reaches `Host`. Every P2P opcode has at least one dispatcher except the `4` TX-only ones.

The **RX Dispatcher** column in the §3 master index is generated from this census (`H` = `CLogicLayer_Host`, `G` = `CLogicLayer_Game`, `P` = `GamePlayGround`, `R` = `GamePractice`), so a server can tell from a single row which client role must accept a given opcode.

- **Complete `72`-Case `CLogicLayer_Host` (`0x00A4BE60`) Handler Map:**
  - `1000`→`0x00A4E430`, `1001`→`0x00A4E620`, `1003`→`0x00A4ECB0`, `1004`→`0x00A4F3E0`, `1007`→`0x00A4F950`, `1008`→`0x00A50180`, `1009`→`0x00A50C40`, `1011`→`0x00A512D0`, `1012`→`0x00A52810`, `1013`→`0x00A56980`, `1015`→`0x00A57590`, `1016`→`0x00A55C20`, `1017`→`0x00A56210`, `1018`→`0x00A51AC0`, `1019`→`0x00A52CC0`, `1020`→`0x00A52FA0`, `1021`→`0x00A556D0`, `1022`→`0x00A53220`, `1023`→`0x00A534A0`, `1024`→`0x00A536E0`, `1025`→`0x00A53B60`, `1026`→`0x00A54090`, `1027`→`0x00A542D0`, `1028`→`0x00A4E9A0`, `1031`→`0x00A54CB0`, `1032`→`0x00A54FB0`, `1033`→`0x00A55090`, `1034`→`0x00A55450`, `1035`→`0x00A55250`, `1038`→`0x00A4CB90`, `1039`→`0x00A4C790`, `1040`→`0x00A53920`, `1041`→`0x00A57020`, `1042`→`0x00A54550`, `1043`→`0x00A53E50`, `1044`→`0x00A54A30`, `1045`→`0x00A547D0`, `1046`→`0x00A54900`, `1047`→`0x00A59970`, `1060`→`0x00A55330`
  - `1101`→`0x00A4DA90`, `1102`→`0x00A4E2A0`, `1103`→`0x00A4DEE0`, `1200`→`0x00A572F0`, `1230`→`0x00A4CEE0`, `1240`→`0x00A4D080`, `1242`→`0x00A4D190`, `1243`→`0x00A4D450`, `1244`→`0x00A4C900`, `1245`→`0x00A4CA70`, `1300`→`0x00A4D770`, `1301`→`0x00A487C0`, `1304`→`0x00A4CFA0`
  - `5014`→`0x00A58DE0`, `5015`→`0x00A58E00`, `6612`→`0x00A48700`, `6613`→`0x00A487A0`, `6619`→`0x00A485D0`, `6620`→`0x00A57FF0`, `6621`→`0x00A58460`, `6622`→`0x00A58580`, `6625`→`0x00A48660`, `6627`→`0x00A4CAA0`, `6628`→`0x00A4CAD0`, `6632`→`0x00A58360`, `6633`→`0x00A580D0`, `6660`→`0x00A4C9B0`, `6702`→`0x00A481F0`, `6703`→`0x00A47FA0`, `6704`→`0x00A480B0`, `6705`→`0x00A48180`, `20005`→`0x00A4CDC0`

> **Bidirectional Asymmetric Payload Invariant:** Four P2P opcodes carry **different wire layouts depending on direction (`Peer → Host` vs. `Host → All Peers`)** despite sharing the same `uint16` opcode number:
> 1. **`P2P 1103` (`0x044F`)**: `Peer → Host` request (`0x00A2FF60`) is **`4` B** (`[int32 requesterId]`); `Host → All Peers` reply (`0x00A4DEE0` → `0x00A30BF0` / `0x0097F360`) is **`4 + userCount × stride` B** (full active peer roster + equipment paths + RGB colors).
> 2. **`P2P 6633` (`0x19E9`)**: `Host-Client → CLogicLayer_Host` (`0x009848B0` → `0x00A580D0`) is **`2` B** (`mode != 1`) or **`19` B** (`mode == 1`, AI sub profile); `CLogicLayer_Host → All PlayGround Peers` (`0x00A580D0` → `0x00979E30` `case 0x19E9`) is a **`0`-byte payload** barrier-completion signal (`sub_932D70(Layer60, 0)`) — the `5`-byte inner header is of course still present, since `CPacketDecomposer` rejects any datagram shorter than `5` B (Vol 1 §3.2.1).
> 3. **`P2P 6708` (`0x1A34`)**: `Peer → Host` snapshot request is **`0` B**; `Host → Peer` snapshot reply is **`>= 110` B** (smallest *legal* TW form: `N = 0` + TW tail).
> 4. **`P2P 20005` (`0x4E25`)**: `Ping` is **`4` B**; `Pong` is **`8` B**.


#### 4.0.2 Variable-Length P2P Schemas — Closed Forms for the Six Outliers

Six P2P opcodes do not have a fixed payload; §3 listed them as `Var (>=N B)`. Every one is now a **closed-form expression**, obtained by summing the `CPacketComposer` (`sub_C6F680` `1` B, `sub_C6F5C0` `2` B, `sub_C6F740`/`sub_C6F780`/`sub_C6F800`/`sub_C6F880` `4` B, `sub_C6F530(a, src, len)` `len` B) and `CPacketDecomposer` (`sub_C6F0E0` `1` B, `sub_C6F140` `2` B, `sub_C6F1A0`/`sub_C6F260`/`sub_C6F2C0` `4` B) calls in each body, split into *outside-loop* (constant prefix) and *inside-loop* (per-record) terms.

| Opcode | Direction | Closed form | Where it comes from |
| :--- | :--- | :--- | :--- |
| `1101` | Peer → Host → Peers | **`40 + L_s`** `+ Σ(4 + L_p)` | `sub_A30000` — `u32` + `u32` + [`u32 L_s` + `L_s`-byte stage blob] + `5 × u32` + `f32` + `u32` = `40`; then per lobby player `u32 L_p` + `L_p` bytes |
| `1300` | Peer → Host → Peers | **`2 + 2·slotCount`** | `sub_A1C920` — `u8 formationKind` + `u8 slotCountRaw` (`>> 1`), then `(u8 slot, u8 value)` per list node; `slotCount = 0..255` |
| `6601` | Host → Peers | **`12 + 8·N`** (min) … **`12 + 12·N`** (max) | `sub_A468A0` — `3 × u32` prefix, then per player: `u32 playerId` + `u32 selfFlag` + **one or two** `u32` (the `dword_11B6A6C` branch can emit `+1` extra when `CInfoSys+6604 == 1` and a save slot is armed) |
| `6704` | Peer → Host | **`3`** or **`22`** | `sub_A378D0` — `u8` ×`3`; if `sub_A389A0()` (all peers ready) returns non-zero, `+u32` `+char[15]` ⇒ `22` |
| `6707` | RX-Only | **`4 + 104·N`** | `sub_A31A50` — `int32 N` (`+0x00`), then at `+0x04 + 104*i` per peer: `uint32` (`+0x00`) + `int32` (`+0x04`) + `24 × float32` (`+0x08..+0x64`) = `26` fields × `4` B = `104` B per player |
| `6708` | Host → Peers | **`0`** (req) / **`102 + 48·N`** (`110 + 48·N` with the TW tail) | `sub_A3A220` — `2×i32 + 2×u8 + 2×u32 + 17×f32 + 4×i32` = `102`-B fixed prefix ending at `+0x62 int32 actorCount` (the `for (i = 0; i < v50; ++i)` bound), then per player `u32 + 6×f32 + 3×i32 + u32 + f32` = `48` B at a `48`-B stride, then the optional `2 × u32` TW tail (`+8` when `dword_11B6A6C`) (§3) |

Two of these were previously mis-bounded and are now exact:

- **`6704` cannot exceed `22` B.** It is a two-shape packet, not a list: the short form is `3` B and the long form `22` B, gated on the local `all-peers-ready` predicate `sub_A389A0` — a server must never send a length between the two.
- **`6707` is `104` B per player, not `>=108`.** The former lower bound came from reading the loop body without subtracting the `u32` count that precedes it; with `N = 1` the packet is exactly `108` B, which is how the bound was originally (accidentally) right for a full 1v1 court.
- **`6708` is `102 + 48·N` (`110 + 48·N` with the TW tail)** — the formerly documented `98 + 44·N` undercounted the fixed prefix by `4` B and the actor record by `4` B, and the `>= 118` B lower bound was never derivable from the RX schema. The smallest *legal* TW snapshot is `110` B (`N = 0` + `+8` TW tail); a 6-player court is `102 + 288 = 390` B (`+8` ⇒ `398`). The listing confirms all three widths (`sub_A3A220`), as does the resolved-offsets note in §4.0.2.

#### 4.0.3 `P2P 20005` Ping / `P2P 20006` Pong — the RTT Probe and Its Echo, With a TCP Mirror

Both opcodes live outside the three `switch` arms of `0x00A25300`: `Game` reaches them through the `if ( v32 == 20006 )` / `else if ( v32 == 20005 )` ladder *before* the `-= 6501` bias, which is why the executed census had to special-case that ladder to reach the documented `83`.

| Opcode | Handler | Composer / Decomposer body | Payload |
| :--- | :--- | :--- | :--- |
| `20005` (`0x4E25`) | `sub_A27E80` (RX) | `sub_C6F260(a2, this + 314)` (peer-owned stamp) + `sub_C6F260(a2, &v4)` (echoed tick) ⇒ `v6 = GetTickCount() - v4`, accumulated into `this[307]`, `this[308]`, `this[311]` and the max-RTT at `this[312]` | `8` B |
| `20006` (`0x4E26`) | `sub_A27F70` (RX) | `sub_C6F260(a2, &v6)` + `sub_C6F260(a2, &v4)` + `sub_C6F260(a2, &v5)` | `12` B |

**TX side.** Two senders exist and they are *not* the same length:

- `sub_A4CDC0` (`0x00A4CDC0`, Host) — reads the incoming frame's first `u32`, bumps the ping counter `this[39] = (this[39] + 1) % 0xC350`, then composes `20005` as `[u32 counter][u32 echoedValue]` and hands it to `sub_A57A80(this, peer, frame, counter, 1)`.
- `sub_A57A80` (`0x00A57A80`) — sends the `20005` above the wire, then **re-opens the same `CPacketComposer`** (`sub_C6F4C0` rewinds the write cursor, `sub_C6F480` re-stamps the opcode), writes `[u32 counter][u32 this[41]][u32 GetTickCount()]` and sends a second datagram — that second frame is what `20006` decodes as `12` B. So `20006` is *relabelled rather than composed*, matching §4.0.1.
- `CLogicLayer_Game::sub_A15760` (`0x00A15760`, `vtable` slot) — when `dword_11B6800 /* m_bIsEchoPacketEnabled, = 1 in TW */ != 0` and no `2`-point/3-point indicator is pending, accumulates `a3` into `this+1216` and, once it exceeds `5.0`, emits a **`4` B** `20005` carrying only `GetTickCount()`. This is the minimal legal form and the one a reimplementation should mirror.

**TCP mirror — `C2S 6197`, not `4002`.** The same `sub_A15760` body (Variant 2 sender, `0x00A15760`) also drives **`C2S 6197` (`0x1835`)** on the reliable plane: after the `20005` echo, the `dword_11B6800` gate is followed by a `4` B `sub_C6E600(6197, …)` send built from a local `v19 = 0`. So a server that accepts `C2S 6197` is talking to the *same* echo path that produces `P2P 20005` — the option is shared across transports, and answering one without the other desynchronises the client's 5-second echo timer (`this+1216`).

**Emulator rules.**

1. Never send a `20005` that is neither `4` nor `8` B; the client reads the first `u32` unconditionally and the second only in `sub_A27E80`.
2. `20006` is always `12` B and is *generated by the client*, not by the server — a server only ever receives it (it is in the `RX-Only` set).
3. Because `sub_A57A80` rewinds one `CPacketComposer` to emit two opcodes, a captured pair of `20005`/`20006` frames sharing an identical counter value is **normal**, not a desync.


### P2P `1000` (`0x03E8`) — PeerPosInit / SpawnSync

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `20` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1AFF0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1AFF0( _DWORD **this, struct Concurrency::details::UMSThreadProxy *ExecutingProxy, float a3, float a4, float a5, int a6)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v11, (int)ExecutingProxy);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v11, a6);` |
| `3` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v11, a3);` |
| `4` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v11, a4);` |
| `5` | `+0x10` | `float32` | `4` | `sub_C6F880((int)v11, a5);` |
| *send* | — | — | — | `sub_A1A8D0(this, v11, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4E430((_DWORD *)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4E430 @ 0x00A4E430`):** `uint32, int32, float32, float32, float32, [else]`

---

### P2P `1001` (`0x03E9`) — CharStateChange (float16 x3 in TW)

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `9` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1B160`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1B160( _DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7, int a8, int a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v17, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v17, a3);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v17, a4);` |
| — | — | *branch* | — | `if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */ /* -> TRUE in TW (float16 active) */` |
| `4` | `+0x03` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v17, v12);` |
| `5` | `+0x05` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v17, v14);` |
| `6` | `+0x07` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v17, v13);` |
| — | — | *branch* | — | `else` |
| `7` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a6);` |
| `8` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a7);` |
| `9` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v17, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1B370( \| a3, \| v33 + 256, \| v33 + 276,']`
  - **Verified Symmetric RX Decomposer (`sub_A1B370 @ 0x00A1B370`):** `uint8, uint8, uint8, [if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */], uint16, uint16, uint16, [else], float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4E620(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A4E620 @ 0x00A4E620`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */ /* -> TRUE in TW (float16 active) */` |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v19);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v15);` |
| `4` | `+0x03` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v6);` |
| `5` | `+0x05` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v9);` |
| `6` | `+0x07` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v8);` |
| — | — | *branch* | — | `else` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `8` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v19);` |
| `9` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v15);` |
| `10` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v18);` |
| `11` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v10);` |
| `12` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v12);` |
| — | — | *branch* | — | `else` |


---

### P2P `1003` (`0x03EB`) — CharMoveAction / DriveSync

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `38` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A241D0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A241D0( _DWORD **this, int a2, char a3, char a4, char a5, char a6, int a7, int a8, int a9, int a10, int a11, int a12,`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v29, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v29, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v29, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v29, a5);` |
| `5` | *(inactive)* | `int8` | `1` | `sub_C6F8C0((int)v29, a6);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v29, v25);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v29, v22);` |
| `8` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v29, v21);` |
| `9` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v29, v23);` |
| `10` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v29, v19);` |
| `11` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v29, v20);` |
| `12` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v29, v26);` |
| `13` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v29, v24);` |
| — | — | *branch* | — | `else` |
| `14` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v29, a2);` |
| `15` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v29, a3);` |
| `16` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v29, a4);` |
| `17` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v29, a5);` |
| `18` | `+0x04` | `int8` | `1` | `sub_C6F8C0((int)v29, a6);` |
| `19` | `+0x05` | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a7);` |
| `20` | `+0x09` | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a9);` |
| `21` | `+0x0D` | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a10);` |
| `22` | `+0x11` | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a11);` |
| `23` | `+0x15` | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a12);` |
| `24` | `+0x19` | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a13);` |
| `25` | `+0x1D` | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a14);` |
| `26` | `+0x21` | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a15);` |
| `27` | `+0x25` | `uint8` | `1` | `sub_C6F680((int)v29, a16);` |
| *send* | — | — | — | `sub_A1A8D0(this, v29, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A245B0( \| a3, \| v33 + 256, \| v33 + 276,']`
  - **Full RX Decomposer Schema (`sub_A245B0 @ 0x00A245B0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v22);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v25);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v24);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v23);` |
| `5` | *(inactive)* | `int8` | `1` | `sub_C6F320(a1, &v26);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v20);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v17);` |
| `8` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v15);` |
| `9` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v18);` |
| `10` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v13);` |
| `11` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v14);` |
| `12` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, v21);` |
| `13` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v19); [-> float16 unpack sub_A424B0]` |
| `14` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v27); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `15` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v22);` |
| `16` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v25);` |
| `17` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v24);` |
| `18` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a1, &v23);` |
| `19` | `+0x04` | `int8` | `1` | `sub_C6F320(a1, &v26);` |
| `20` | `+0x05` | `float32` | `4` | `sub_C6F2C0(a1, a7);` |
| `21` | `+0x09` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a7 + 2);` |
| `22` | `+0x0D` | `float32` | `4` | `sub_C6F2C0(a1, a8);` |
| `23` | `+0x11` | `float32` | `4` | `sub_C6F2C0(a1, a9);` |
| `24` | `+0x15` | `float32` | `4` | `sub_C6F2C0(a1, a10);` |
| `25` | `+0x19` | `float32` | `4` | `sub_C6F2C0(a1, a11);` |
| `26` | `+0x1D` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a11 + 1);` |
| `27` | `+0x21` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a11 + 2);` |
| `28` | `+0x25` | `uint8` | `1` | `sub_C6F0E0(a1, &v27);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4ECB0(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A4ECB0 @ 0x00A4ECB0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v18);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v20);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v30);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v19);` |
| `5` | *(inactive)* | `int8` | `1` | `sub_C6F320(a2, &v26);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v16);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v13);` |
| `8` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v11);` |
| `9` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v14);` |
| `10` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v9);` |
| `11` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v10);` |
| `12` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, v17);` |
| `13` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v15);` |
| `14` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v33);` |
| — | — | *branch* | — | `else` |
| `15` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v18);` |
| `16` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v20);` |
| `17` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v30);` |
| `18` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a2, &v19);` |
| `19` | `+0x04` | `int8` | `1` | `sub_C6F320(a2, &v26);` |
| `20` | `+0x05` | `float32` | `4` | `sub_C6F2C0(a2, v21);` |
| `21` | `+0x09` | `float32` | `4` | `sub_C6F2C0(a2, &v22);` |
| `22` | `+0x0D` | `float32` | `4` | `sub_C6F2C0(a2, &v24);` |
| `23` | `+0x11` | `float32` | `4` | `sub_C6F2C0(a2, &v23);` |
| `24` | `+0x15` | `float32` | `4` | `sub_C6F2C0(a2, &v32);` |
| `25` | `+0x19` | `float32` | `4` | `sub_C6F2C0(a2, &v27);` |
| `26` | `+0x1D` | `float32` | `4` | `sub_C6F2C0(a2, &v28);` |
| `27` | `+0x21` | `float32` | `4` | `sub_C6F2C0(a2, &v29);` |
| `28` | `+0x25` | `uint8` | `1` | `sub_C6F0E0(a2, &v33);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |


---

### P2P `1004` (`0x03EC`) — CharStop / StandSync

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `11` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A24850`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A24850(_DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v11);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v10);` |
| — | — | *branch* | — | `else` |
| `6` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `7` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v14, a3);` |
| `8` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v14, a4);` |
| `9` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a5);` |
| `10` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a7);` |
| *send* | — | — | — | `sub_A1A8D0(this, v14, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A24A60(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A24A60 @ 0x00A24A60`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4F3E0(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4F3E0 @ 0x00A4F3E0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, float32, float32, [else]`

---

### P2P `1007` (`0x03EF`) — PassRequest / BallTarget

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `24` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1BDA0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1BDA0( int this, int a2, char a3, char a4, int a5, int a6, int a7, int a8, int a9, int a10, char a11, char a12,`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v24, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v24, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v24, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v24, v21);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v24, v20);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v24, v19);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v24, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v24, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v24, a4);` |
| `10` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v24, *(float *)&a5);` |
| `11` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v24, *(float *)&a7);` |
| `12` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v24, *(float *)&a9);` |
| `13` | `+0x0F` | `int32` | `4` | `sub_C6F780((int)v24, a10);` |
| `14` | `+0x13` | `uint8` | `1` | `sub_C6F680((int)v24, a11);` |
| `15` | `+0x14` | `uint8` | `1` | `sub_C6F680((int)v24, a12);` |
| `16` | `+0x15` | `uint8` | `1` | `sub_C6F680((int)v24, a13);` |
| `17` | `+0x16` | `uint8` | `1` | `sub_C6F680((int)v24, a14);` |
| `18` | `+0x17` | `uint8` | `1` | `sub_C6F680((int)v24, a15);` |
| *send* | — | — | — | `sub_A1A8D0((_DWORD **)this, v24, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1C150( \| a3, \| v33 + 256, \| v33 + 276,']`
  - **Full RX Decomposer Schema (`sub_A1C150 @ 0x00A1C150`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v22);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v20);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v19);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v17);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v16);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v14);` |
| `7` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a1, a8);` |
| `8` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v25);` |
| `9` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v24);` |
| `10` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v18);` |
| `11` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v21); [-> float16 unpack sub_A424B0]` |
| `12` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v23); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `13` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v22);` |
| `14` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v20);` |
| `15` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v19);` |
| `16` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a1, a5);` |
| `17` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a5 + 2);` |
| `18` | `+0x0B` | `float32` | `4` | `sub_C6F2C0(a1, a7);` |
| `19` | `+0x0F` | `int32` | `4` | `sub_C6F1A0(a1, a8);` |
| `20` | `+0x13` | `uint8` | `1` | `sub_C6F0E0(a1, &v25);` |
| `21` | `+0x14` | `uint8` | `1` | `sub_C6F0E0(a1, &v24);` |
| `22` | `+0x15` | `uint8` | `1` | `sub_C6F0E0(a1, &v18);` |
| `23` | `+0x16` | `uint8` | `1` | `sub_C6F0E0(a1, &v21);` |
| `24` | `+0x17` | `uint8` | `1` | `sub_C6F0E0(a1, &v23);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4F950(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A4F950 @ 0x00A4F950`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v21);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v16);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v17);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, v10);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v9);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v7);` |
| `7` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v19);` |
| `8` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `9` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v22);` |
| `10` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v20);` |
| `11` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v18);` |
| `12` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| — | — | *branch* | — | `else` |
| `13` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v21);` |
| `14` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v16);` |
| `15` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v17);` |
| `16` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a2, v13);` |
| `17` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a2, &v14);` |
| `18` | `+0x0B` | `float32` | `4` | `sub_C6F2C0(a2, &v15);` |
| `19` | `+0x0F` | `int32` | `4` | `sub_C6F1A0(a2, &v19);` |
| `20` | `+0x13` | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `21` | `+0x14` | `uint8` | `1` | `sub_C6F0E0(a2, &v22);` |
| `22` | `+0x15` | `uint8` | `1` | `sub_C6F0E0(a2, &v20);` |
| `23` | `+0x16` | `uint8` | `1` | `sub_C6F0E0(a2, &v18);` |
| `24` | `+0x17` | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| — | — | *branch* | — | `else` |


---

### P2P `1008` (`0x03F0`) — PassExecute / BallPassTrajectory

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `40` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1D400`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1D400( _DWORD **this, int a2, char a3, char a4, char a5, char a6, int a7, int a8, int a9, int a10, int a11, int a12,`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v31, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v31, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v31, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v31, a5);` |
| `5` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v31, a6);` |
| `6` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v31, a17);` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v31, a18);` |
| `8` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v31, v26);` |
| `9` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v31, v23);` |
| `10` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v31, v21);` |
| `11` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v31, v27);` |
| `12` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v31, v25);` |
| `13` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v31, v28);` |
| `14` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v31, v22);` |
| `15` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v31, v24);` |
| — | — | *branch* | — | `else` |
| `16` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v31, a2);` |
| `17` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v31, a3);` |
| `18` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v31, a4);` |
| `19` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v31, a5);` |
| `20` | `+0x04` | `uint8` | `1` | `sub_C6F680((int)v31, a6);` |
| `21` | `+0x05` | `uint8` | `1` | `sub_C6F680((int)v31, a17);` |
| `22` | `+0x06` | `uint8` | `1` | `sub_C6F680((int)v31, a18);` |
| `23` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v31, *(float *)&a7);` |
| `24` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v31, *(float *)&a9);` |
| `25` | `+0x0F` | `float32` | `4` | `sub_C6F880((int)v31, *(float *)&a10);` |
| `26` | `+0x13` | `float32` | `4` | `sub_C6F880((int)v31, *(float *)&a11);` |
| `27` | `+0x17` | `float32` | `4` | `sub_C6F880((int)v31, *(float *)&a12);` |
| `28` | `+0x1B` | `float32` | `4` | `sub_C6F880((int)v31, *(float *)&a13);` |
| `29` | `+0x1F` | `float32` | `4` | `sub_C6F880((int)v31, *(float *)&a14);` |
| `30` | `+0x23` | `float32` | `4` | `sub_C6F880((int)v31, *(float *)&a15);` |
| `31` | `+0x27` | `int8` | `1` | `sub_C6F8C0((int)v31, a16);` |
| *send* | — | — | — | `sub_A1A8D0(this, v31, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1D820( \| a3, \| v33 + 276, \| (_BYTE *)v33 + 1108,']`
  - **Full RX Decomposer Schema (`sub_A1D820 @ 0x00A1D820`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v22);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v23);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v26);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v24);` |
| `5` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v29);` |
| `6` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v28);` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v27);` |
| `8` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v19);` |
| `9` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v16);` |
| `10` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v13);` |
| `11` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v20);` |
| `12` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v18);` |
| `13` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v21);` |
| `14` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v14);` |
| `15` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v17); [-> float16 unpack sub_A424B0]` |
| `16` | *(inactive)* | `int8` | `1` | `sub_C6F320(a1, &v25); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `17` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v22);` |
| `18` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v23);` |
| `19` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v26);` |
| `20` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a1, &v24);` |
| `21` | `+0x04` | `uint8` | `1` | `sub_C6F0E0(a1, &v29);` |
| `22` | `+0x05` | `uint8` | `1` | `sub_C6F0E0(a1, &v28);` |
| `23` | `+0x06` | `uint8` | `1` | `sub_C6F0E0(a1, &v27);` |
| `24` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a1, a7);` |
| `25` | `+0x0B` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a7 + 2);` |
| `26` | `+0x0F` | `float32` | `4` | `sub_C6F2C0(a1, a8);` |
| `27` | `+0x13` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a8 + 1);` |
| `28` | `+0x17` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a8 + 2);` |
| `29` | `+0x1B` | `float32` | `4` | `sub_C6F2C0(a1, a9);` |
| `30` | `+0x1F` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a9 + 1);` |
| `31` | `+0x23` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a9 + 2);` |
| `32` | `+0x27` | `int8` | `1` | `sub_C6F320(a1, &v25);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A50180(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A50180 @ 0x00A50180`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v25);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v29);` |
| `4` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a2, &v26);` |
| `5` | `+0x04` | `uint8` | `1` | `sub_C6F0E0(a2, &v21);` |
| `6` | `+0x05` | `uint8` | `1` | `sub_C6F0E0(a2, &v22);` |
| `7` | `+0x06` | `uint8` | `1` | `sub_C6F0E0(a2, &v24);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `switch ( v21 )` |
| — | — | *branch* | — | `if ( dword_11B682C != 0 ) /* m_Blockedshootlocusmod=1 */` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `if ( dword_11B65C0 == 3 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `if ( dword_11B682C != 0 ) /* m_Blockedshootlocusmod=1 */` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `if ( dword_11B65C0 == 3 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v21 == 7 )` |
| — | — | *branch* | — | `else if ( v21 != 0 )` |
| — | — | *branch* | — | `if ( dword_11B682C != 0 ) /* m_Blockedshootlocusmod=1 */` |
| — | — | *branch* | — | `else if ( v26 != 18 && v22 == 0 )` |
| — | — | *branch* | — | `if ( dword_11B65C0 == 3 )` |
| — | — | *branch* | — | `if ( dword_11B6084 == 5 )` |
| — | — | *branch* | — | `if ( *(_DWORD *)(this + 264) == 0 && *(int *)(this + 192) <= 0 )` |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `8` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v11);` |
| `9` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v8);` |
| `10` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v5);` |
| `11` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v12);` |
| `12` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v10);` |
| `13` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, v13);` |
| `14` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v6);` |
| `15` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v9);` |
| `16` | *(inactive)* | `int8` | `1` | `sub_C6F320(a2, &v23);` |
| — | — | *branch* | — | `else` |
| `17` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a2, v15);` |
| `18` | `+0x0B` | `float32` | `4` | `sub_C6F2C0(a2, &v16);` |
| `19` | `+0x0F` | `float32` | `4` | `sub_C6F2C0(a2, &v17);` |
| `20` | `+0x13` | `float32` | `4` | `sub_C6F2C0(a2, &v18);` |
| `21` | `+0x17` | `float32` | `4` | `sub_C6F2C0(a2, &v19);` |
| `22` | `+0x1B` | `float32` | `4` | `sub_C6F2C0(a2, &v30);` |
| `23` | `+0x1F` | `float32` | `4` | `sub_C6F2C0(a2, &v31);` |
| `24` | `+0x23` | `float32` | `4` | `sub_C6F2C0(a2, v32);` |
| `25` | `+0x27` | `int8` | `1` | `sub_C6F320(a2, &v23);` |
| — | — | *branch* | — | `else` |



> **Exact Wire Offsets (`TW 2013-04-16`)**: `dword_11B6A68 == 0` (`opt_idx_158 == 0`) is **constructor-set and immutable by any path found** (`*(this + 158) = 0` in `0x00AE8E10`; the startup `clientoption.opt` loader `sub_5C8FB0` never writes slot `158` — verified from machine code; see Vol 01 §4.2.1), so TX & RX both take the uncompressed `float32` branch (**fixed `40` B**: `+0x00..+0x06` `7 × uint8` flags/IDs, `+0x07..+0x26` `8 × float32` start/target/velocity vectors, `+0x27` `int8` tail).
---

### P2P `1009` (`0x03F1`) — ShotAttempt / ShootCurveSync

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `13` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A24B60`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A24B60( _DWORD **this, int a2, char a3, char a4, char a5, char a6, int a7, int a8, int a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a5);` |
| `5` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a6);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v13);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v12);` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `11` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v16, a5);` |
| `12` | `+0x04` | `uint8` | `1` | `sub_C6F680((int)v16, a6);` |
| `13` | `+0x05` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a7);` |
| `14` | `+0x09` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v16, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A24DB0(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, v33 + 258, v33 + 278, (float *)v33 + 259); \| if ( v33[278] == 1 ) \| sub_A17310((int)v33, v33[256], 1009); \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A24DB0 @ 0x00A24DB0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, uint8, uint8, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A50C40(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A50C40 @ 0x00A50C40`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, uint8, uint8, float32, float32, [if ( dword_11B65C0 != 1 \|\| *(_DWORD *)(this + 144) != 0 )], [else], [else], [else], [switch ( v23 )], [else], [else], [if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], [else]`

---

### P2P `1011` (`0x03F3`) — BlockAttempt / BlockResult

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `24` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1E200`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1E200( _DWORD **this, int a2, char a3, char a4, char a5, int a6, int a7, int a8, int a9, int a10, int a11)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v21, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v21, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v21, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v21, a5);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v21, v17);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v21, v15);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v21, v14);` |
| `8` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v21, v18);` |
| `9` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v21, v16);` |
| — | — | *branch* | — | `else` |
| `10` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v21, a2);` |
| `11` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v21, a3);` |
| `12` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v21, a4);` |
| `13` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v21, a5);` |
| `14` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v21, *(float *)&a6);` |
| `15` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v21, *(float *)&a8);` |
| `16` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v21, *(float *)&a9);` |
| `17` | `+0x10` | `float32` | `4` | `sub_C6F880((int)v21, *(float *)&a10);` |
| `18` | `+0x14` | `float32` | `4` | `sub_C6F880((int)v21, *(float *)&a11);` |
| *send* | — | — | — | `sub_A1A8D0(this, v21, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1E4E0(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, v33 + 278, (float *)v33 + 259, (float *)v33 + 265); \| if ( v33[278] != 0 ) \| sub_A17310((int)v33, v33[256], 1011); \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A1E4E0 @ 0x00A1E4E0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, uint16, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A512D0(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A512D0 @ 0x00A512D0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, uint16, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32, float32, float32, float32, [else], [else if ( *(_DWORD *)(this + 140) != 0], [else if ( v25 != 0 )], [else], [else], [else], [else if ( v22 != 0 )], [if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], [else]`

---

### P2P `1012` (`0x03F4`) — StealAttempt / StealResult

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `13` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A20020`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A20020( _DWORD **this, int a2, char a3, char a4, char a5, int a6, int a7, int a8, char a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a5);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v13);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v12);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `10` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v16, a5);` |
| `11` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a6);` |
| `12` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a8);` |
| `13` | `+0x0C` | `uint8` | `1` | `sub_C6F680((int)v16, a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v16, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A20270(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, v33 + 258, (float *)v33 + 259, v33 + 290); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Full RX Decomposer Schema (`sub_A20270 @ 0x00A20270`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v10);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, v9); [-> float16 unpack sub_A424B0]` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v8); [-> float16 unpack sub_A424B0]` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v11); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `11` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a1, &v10);` |
| `12` | `+0x04` | `float32` | `4` | `sub_C6F2C0(a1, a6);` |
| `13` | `+0x08` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a6 + 2);` |
| `14` | `+0x0C` | `uint8` | `1` | `sub_C6F0E0(a1, &v11);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A52810(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A52810 @ 0x00A52810`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v16);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v19);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v17);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, v10);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v9); [-> float16 unpack sub_A424B0]` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v14); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v16);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v19);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v17);` |
| `11` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `12` | `+0x04` | `float32` | `4` | `sub_C6F2C0(a2, v12);` |
| `13` | `+0x08` | `float32` | `4` | `sub_C6F2C0(a2, &v13);` |
| `14` | `+0x0C` | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| — | — | *branch* | — | `else` |


---

### P2P `1013` (`0x03F5`) — CatchBall / LooseBallPickup

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `12` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1B740`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1B740( _DWORD **this, int a2, char a3, char a4, char a5, int a6, int a7, int a8)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a5);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v15, v12);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v15, v11);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v15, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v15, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v15, a4);` |
| `10` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v15, a5);` |
| `11` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v15, *(float *)&a6);` |
| `12` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v15, *(float *)&a8);` |
| *send* | — | — | — | `sub_A1A8D0(this, v15, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1B970(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, v33 + 278, (float *)v33 + 259); \| if ( *(_DWORD *)(v33[34] + 1284) != v33[256] && v33[278] != 0 ) \| v31 = (*(int (__thiscall **)(int))(*(_DWORD *)v33[221] + 44))(v33[221]); \| v82 = (*(int (__thiscall **)(int, int))(*(_DWORD *)v31 + 44))(v31, 5);']`
  - **Verified Symmetric RX Decomposer (`sub_A1B970 @ 0x00A1B970`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A56980(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A56980 @ 0x00A56980`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32, [else if ( v21 != 0 )], [if ( dword_11B6084 == 5 )], [else if ( *(_DWORD *)((*(int (__thiscall **)(_DWORD))(**(_DWORD **)(this + 80) + 92))(*(_DWORD *)(this + 80))], [else], [else], [else], [else], [else], [else], [if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], [else]`

---

### P2P `1015` (`0x03F7`) — FaceUp / BoxOut / BackDown

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `11` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A24EF0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A24EF0(_DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v11);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v10);` |
| — | — | *branch* | — | `else` |
| `6` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `7` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v14, a3);` |
| `8` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v14, a4);` |
| `9` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a5);` |
| `10` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a7);` |
| *send* | — | — | — | `sub_A1A8D0(this, v14, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A25100(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A25100 @ 0x00A25100`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A57590((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A57590 @ 0x00A57590`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, float32, float32`

---

### P2P `1016` (`0x03F8`) — Pivot / Fake / HandChange

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `22` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1ECE0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1ECE0( int this, int a2, char a3, char a4, char a5, int a6, int a7, int a8, int a9, int a10, char a11, char a12)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v21, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v21, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v21, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v21, a5);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v21, v18);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v21, v17);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v21, v16);` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v21, a2);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v21, a3);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v21, a4);` |
| `11` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v21, a5);` |
| `12` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v21, *(float *)&a6);` |
| `13` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v21, *(float *)&a8);` |
| `14` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v21, *(float *)&a9);` |
| `15` | `+0x10` | `int32` | `4` | `sub_C6F780((int)v21, a10);` |
| `16` | `+0x14` | `uint8` | `1` | `sub_C6F680((int)v21, a11);` |
| `17` | `+0x15` | `uint8` | `1` | `sub_C6F680((int)v21, a12);` |
| *send* | — | — | — | `sub_A1A8D0((_DWORD **)this, v21, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1F000( \| a3, \| v33 + 256, \| v33 + 276,']`
  - **Full RX Decomposer Schema (`sub_A1F000 @ 0x00A1F000`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v15);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v18);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v16);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v20);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, v14);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v13);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v11);` |
| `8` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a1, a8);` |
| `9` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v19); [-> float16 unpack sub_A424B0]` |
| `10` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v17); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `11` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v15);` |
| `12` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v18);` |
| `13` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v16);` |
| `14` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a1, &v20);` |
| `15` | `+0x04` | `float32` | `4` | `sub_C6F2C0(a1, a6);` |
| `16` | `+0x08` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a6 + 2);` |
| `17` | `+0x0C` | `float32` | `4` | `sub_C6F2C0(a1, a7);` |
| `18` | `+0x10` | `int32` | `4` | `sub_C6F1A0(a1, a8);` |
| `19` | `+0x14` | `uint8` | `1` | `sub_C6F0E0(a1, &v19);` |
| `20` | `+0x15` | `uint8` | `1` | `sub_C6F0E0(a1, &v17);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A55C20(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A55C20 @ 0x00A55C20`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v20);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v25);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v21);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v27);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v13);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v12);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v11);` |
| `8` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v19);` |
| `9` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v26); [-> float16 unpack sub_A424B0]` |
| `10` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v23); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `11` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v20);` |
| `12` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v25);` |
| `13` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v21);` |
| `14` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a2, &v27);` |
| `15` | `+0x04` | `float32` | `4` | `sub_C6F2C0(a2, v15);` |
| `16` | `+0x08` | `float32` | `4` | `sub_C6F2C0(a2, &v16);` |
| `17` | `+0x0C` | `float32` | `4` | `sub_C6F2C0(a2, &v14);` |
| `18` | `+0x10` | `int32` | `4` | `sub_C6F1A0(a2, &v19);` |
| `19` | `+0x14` | `uint8` | `1` | `sub_C6F0E0(a2, &v26);` |
| `20` | `+0x15` | `uint8` | `1` | `sub_C6F0E0(a2, &v23);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v27 != 0 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| — | — | *branch* | — | `else` |


---

### P2P `1017` (`0x03F9`) — AlleyOop / HookUpPass

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `37` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1E6A0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1E6A0( _DWORD **this, int a2, char a3, char a4, char a5, int a6, int a7, int a8, int a9, int a10, int a11, int a12,`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v28, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v28, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v28, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v28, a5);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v28, v22);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v28, v19);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v28, v24);` |
| `8` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v28, v25);` |
| `9` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v28, v21);` |
| `10` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v28, v18);` |
| `11` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v28, v23);` |
| `12` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v28, v20);` |
| — | — | *branch* | — | `else` |
| `13` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v28, a2);` |
| `14` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v28, a3);` |
| `15` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v28, a4);` |
| `16` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v28, a5);` |
| `17` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v28, *(float *)&a6);` |
| `18` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v28, *(float *)&a8);` |
| `19` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v28, *(float *)&a9);` |
| `20` | `+0x10` | `float32` | `4` | `sub_C6F880((int)v28, *(float *)&a10);` |
| `21` | `+0x14` | `float32` | `4` | `sub_C6F880((int)v28, *(float *)&a11);` |
| `22` | `+0x18` | `float32` | `4` | `sub_C6F880((int)v28, *(float *)&a12);` |
| `23` | `+0x1C` | `float32` | `4` | `sub_C6F880((int)v28, *(float *)&a13);` |
| `24` | `+0x20` | `float32` | `4` | `sub_C6F880((int)v28, *(float *)&a14);` |
| `25` | `+0x24` | `uint8` | `1` | `sub_C6F680((int)v28, a15);` |
| *send* | — | — | — | `sub_A1A8D0(this, v28, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1EA60( \| a3, \| v33 + 256, \| v33 + 276,']`
  - **Full RX Decomposer Schema (`sub_A1EA60 @ 0x00A1EA60`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v21);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v22);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v20);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v23);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v15);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v12);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v17);` |
| `8` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, v18);` |
| `9` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v14);` |
| `10` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v10);` |
| `11` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v16);` |
| `12` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v13); [-> float16 unpack sub_A424B0]` |
| `13` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v19); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `14` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v21);` |
| `15` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v22);` |
| `16` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v20);` |
| `17` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a1, &v23);` |
| `18` | `+0x04` | `float32` | `4` | `sub_C6F2C0(a1, a6);` |
| `19` | `+0x08` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a6 + 2);` |
| `20` | `+0x0C` | `float32` | `4` | `sub_C6F2C0(a1, a7);` |
| `21` | `+0x10` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a7 + 1);` |
| `22` | `+0x14` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a7 + 2);` |
| `23` | `+0x18` | `float32` | `4` | `sub_C6F2C0(a1, a8);` |
| `24` | `+0x1C` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a8 + 1);` |
| `25` | `+0x20` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a8 + 2);` |
| `26` | `+0x24` | `uint8` | `1` | `sub_C6F0E0(a1, &v19);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A56210(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A56210 @ 0x00A56210`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v20);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v23);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v21);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v27);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v9);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v6);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v11);` |
| `8` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, v12);` |
| `9` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v8);` |
| `10` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v5);` |
| `11` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v10);` |
| `12` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v7); [-> float16 unpack sub_A424B0]` |
| `13` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v13); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `14` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v20);` |
| `15` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v23);` |
| `16` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v21);` |
| `17` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a2, &v27);` |
| `18` | `+0x04` | `float32` | `4` | `sub_C6F2C0(a2, v14);` |
| `19` | `+0x08` | `float32` | `4` | `sub_C6F2C0(a2, &v15);` |
| `20` | `+0x0C` | `float32` | `4` | `sub_C6F2C0(a2, &v24);` |
| `21` | `+0x10` | `float32` | `4` | `sub_C6F2C0(a2, &v25);` |
| `22` | `+0x14` | `float32` | `4` | `sub_C6F2C0(a2, &v26);` |
| `23` | `+0x18` | `float32` | `4` | `sub_C6F2C0(a2, &v16);` |
| `24` | `+0x1C` | `float32` | `4` | `sub_C6F2C0(a2, &v17);` |
| `25` | `+0x20` | `float32` | `4` | `sub_C6F2C0(a2, &v18);` |
| `26` | `+0x24` | `uint8` | `1` | `sub_C6F0E0(a2, &v13);` |
| — | — | *branch* | — | `else if ( *(_DWORD *)(this + 132) != 0` |
| — | — | *branch* | — | `else if ( v27 != 0 )` |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| — | — | *branch* | — | `else` |


---

### P2P `1018` (`0x03FA`) — BallPhysics / LooseBallSync (float16 x9 in TW)

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `22` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1F5A0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1F5A0( _DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7, int a8, int a9, int a10, int a11, int a12,`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */ /* -> TRUE in TW (float16 active) */` |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v29, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v29, a3);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v29, a4);` |
| `4` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v29, a14);` |
| `5` | `+0x04` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v29, v25);` |
| `6` | `+0x06` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v29, v24);` |
| `7` | `+0x08` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v29, v23);` |
| `8` | `+0x0A` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v29, v22);` |
| `9` | `+0x0C` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v29, v21);` |
| `10` | `+0x0E` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v29, v20);` |
| `11` | `+0x10` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v29, v19);` |
| `12` | `+0x12` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v29, v18);` |
| `13` | `+0x14` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v29, v26);` |
| — | — | *branch* | — | `else` |
| `14` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v29, a2);` |
| `15` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v29, a3);` |
| `16` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v29, a4);` |
| `17` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v29, a14);` |
| `18` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a5);` |
| `19` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a7);` |
| `20` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a8);` |
| `21` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a9);` |
| `22` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a10);` |
| `23` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a11);` |
| `24` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a12);` |
| `25` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a13);` |
| `26` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v29, *(float *)&a15);` |
| *send* | — | — | — | `sub_A1A8D0(this, v29, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1FA00( \| a3, \| v33 + 256, \| v33 + 276,']`
  - **Verified Symmetric RX Decomposer (`sub_A1FA00 @ 0x00A1FA00`):** `[if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */], uint8, uint8, uint8, uint8, uint16, uint16, uint16, uint16, uint16, uint16, uint16, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32, float32, float32, float32, float32, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A51AC0(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A51AC0 @ 0x00A51AC0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v22);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v27);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v23);` |
| `4` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| — | — | *branch* | — | `if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */ /* -> TRUE in TW (float16 active) */` |
| `5` | `+0x04` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v6);` |
| `6` | `+0x06` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, v13);` |
| `7` | `+0x08` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v8);` |
| `8` | `+0x0A` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v10);` |
| `9` | `+0x0C` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v7);` |
| `10` | `+0x0E` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v9);` |
| `11` | `+0x10` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v5);` |
| `12` | `+0x12` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v11); [-> float16 unpack sub_A424B0]` |
| `13` | `+0x14` | `float16` (`uint16`) | `2` | `sub_C6F140(a2, &v12); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `14` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, v15);` |
| `15` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v16);` |
| `16` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v28);` |
| `17` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v29);` |
| `18` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, v30);` |
| `19` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v17);` |
| `20` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v18);` |
| `21` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v19);` |
| `22` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v26);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */ /* -> TRUE in TW (float16 active) */` |
| — | — | *branch* | — | `else` |


---

### P2P `1019` (`0x03FB`) — ShotResult / RimBounceOutcome

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `13` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1FC90`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1FC90( _DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7, char a8, char a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v13);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v12);` |
| — | — | *branch* | — | `else` |
| `6` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `7` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `8` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `9` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a5);` |
| `10` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a7);` |
| `11` | `+0x0B` | `uint8` | `1` | `sub_C6F680((int)v16, a8);` |
| `12` | `+0x0C` | `uint8` | `1` | `sub_C6F680((int)v16, a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v16, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1FEE0(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259, v33 + 258, v33 + 290); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Full RX Decomposer Schema (`sub_A1FEE0 @ 0x00A1FEE0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v10);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, v9);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v8); [-> float16 unpack sub_A424B0]` |
| `6` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v11); [-> float16 unpack sub_A424B0]` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v12); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v10);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `11` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a1, a5);` |
| `12` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a5 + 2);` |
| `13` | `+0x0B` | `uint8` | `1` | `sub_C6F0E0(a1, &v11);` |
| `14` | `+0x0C` | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A52CC0((_DWORD **)dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A52CC0 @ 0x00A52CC0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, v6);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v5);` |
| `6` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v7);` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v10);` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `11` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a2, v8);` |
| `12` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a2, &v9);` |
| `13` | `+0x0B` | `uint8` | `1` | `sub_C6F0E0(a2, &v7);` |
| `14` | `+0x0C` | `uint8` | `1` | `sub_C6F0E0(a2, &v10);` |


---

### P2P `1020` (`0x03FC`) — Dunk / LayupSync

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `16` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A203B0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A203B0( _DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7, int a8, char a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v17, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v17, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v17, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v17, v14);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v17, v13);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v17, v12);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v17, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v17, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v17, a4);` |
| `10` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a5);` |
| `11` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a7);` |
| `12` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a8);` |
| `13` | `+0x0F` | `uint8` | `1` | `sub_C6F680((int)v17, a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v17, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A20610(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259, (float *)v33 + 274, v33 + 283); \| if ( *((_BYTE *)v33 + 1108) == 3 \|\| *((_BYTE *)v33 + 1108) == 4 ) \| sub_A17310((int)v33, v33[256], -1); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) )']`
  - **Full RX Decomposer Schema (`sub_A20610 @ 0x00A20610`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v11);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v10);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v8); [-> float16 unpack sub_A424B0]` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v15); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `11` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a1, a5);` |
| `12` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a5 + 2);` |
| `13` | `+0x0B` | `float32` | `4` | `sub_C6F2C0(a1, a6);` |
| `14` | `+0x0F` | `uint8` | `1` | `sub_C6F0E0(a1, &v15);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A52FA0((_DWORD **)dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A52FA0 @ 0x00A52FA0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v10);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v7);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v6);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v5);` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v15);` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v10);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `11` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a2, v8);` |
| `12` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a2, &v9);` |
| `13` | `+0x0B` | `float32` | `4` | `sub_C6F2C0(a2, &v13);` |
| `14` | `+0x0F` | `uint8` | `1` | `sub_C6F0E0(a2, &v15);` |


---

### P2P `1021` (`0x03FD`) — ContinuousJoystickMove (float16 x5 in TW)

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `14` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A20760`):** `void __thiscall CLogicLayer_Game::sub_A20760( int this, int a2, char a3, char a4, unsigned __int8 a5, int a6, int a7, int a8, int a9, int a10, int a11, int a12)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v22, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v22, a3);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v22, a4);` |
| `4` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v22, a5);` |
| — | — | *branch* | — | `if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */ /* -> TRUE in TW (float16 active) */` |
| `5` | `+0x04` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v22, v17);` |
| `6` | `+0x06` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v22, v16);` |
| `7` | `+0x08` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v22, v15);` |
| `8` | `+0x0A` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v22, v14);` |
| `9` | `+0x0C` | `float16` (`uint16`) | `2` | `sub_C6F5C0((int)v22, v18);` |
| — | — | *branch* | — | `else` |
| `10` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v22, *(float *)&a6);` |
| `11` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v22, *(float *)&a8);` |
| `12` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v22, *(float *)&a9);` |
| `13` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v22, *(float *)&a11);` |
| `14` | *(inactive)* | `float32` | `4` | `sub_C6F880((int)v22, *(float *)&a12);` |
| *send* | — | — | — | `sub_A1A8D0((_DWORD **)this, v22, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A20AF0( \| a3, \| v33 + 256, \| v33 + 258,']`
  - **Verified Symmetric RX Decomposer (`sub_A20AF0 @ 0x00A20AF0`):** `uint8, uint8, uint8, uint8, [if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */], uint16, uint16, uint16, uint16, uint16, [else], float32, float32, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A556D0(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A556D0 @ 0x00A556D0`):** `uint8, uint8, uint8, uint8, [if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */], uint16, uint16, uint16, uint16, uint16, [else], float32, float32, float32, float32, float32, [else], [if ( dword_11B696C != 0 ) /* m_Udpsizepacking=1 */], [else]`

---

### P2P `1022` (`0x03FE`) — PassIntercept / Deflection

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `16` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A20C80`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A20C80( _DWORD **this, int a2, char a3, char a4, char a5, int a6, int a7, int a8, int a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v17, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v17, a5);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v17, a3);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v17, a4);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v17, v14);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v17, v13);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v17, v12);` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v17, a2);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v17, a5);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v17, a3);` |
| `11` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v17, a4);` |
| `12` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a6);` |
| `13` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a8);` |
| `14` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v17, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A20EE0(a3, v33 + 256, v33 + 258, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259, (float *)v33 + 274); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A20EE0 @ 0x00A20EE0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A53220((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A53220 @ 0x00A53220`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32, float32`

---

### P2P `1023` (`0x03FF`) — DivingCatchAttempt

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `15` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A21030`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A21030( _DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7, int a8)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v13);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v12);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v11);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `10` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a5);` |
| `11` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a7);` |
| `12` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a8);` |
| *send* | — | — | — | `sub_A1A8D0(this, v16, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A21270(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259, (float *)v33 + 274); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A21270 @ 0x00A21270`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A534A0((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A534A0 @ 0x00A534A0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, float32, float32, float32`

---

### P2P `1024` (`0x0400`) — CharacterAnimTrigger / Emote

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `15` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A213A0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A213A0( _DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7, int a8)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v13);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v12);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v11);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `10` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a5);` |
| `11` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a7);` |
| `12` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a8);` |
| *send* | — | — | — | `sub_A1A8D0(this, v16, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A215E0(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259, (float *)v33 + 274); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A215E0 @ 0x00A215E0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A536E0((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A536E0 @ 0x00A536E0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, float32, float32, float32`

---

### P2P `1025` (`0x0401`) — DashDribble / StaminaSync

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `12` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A21A80`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A21A80( _DWORD **this, int a2, char a3, char a4, char a5, int a6, int a7, int a8)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a5);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v15, v12);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v15, v11);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v15, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v15, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v15, a4);` |
| `10` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v15, a5);` |
| `11` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v15, *(float *)&a6);` |
| `12` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v15, *(float *)&a8);` |
| *send* | — | — | — | `sub_A1A8D0(this, v15, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A21CB0(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, v33 + 258, (float *)v33 + 259); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A21CB0 @ 0x00A21CB0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A53B60(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A53B60 @ 0x00A53B60`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32, [else]`

---

### P2P `1026` (`0x0402`) — SkillTrigger / FreestyleActivate

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `15` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A220C0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A220C0( _DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7, int a8)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v13);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v12);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v11);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `10` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a5);` |
| `11` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a7);` |
| `12` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a8);` |
| *send* | — | — | — | `sub_A1A8D0(this, v16, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A22300(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259, (float *)v33 + 274); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A22300 @ 0x00A22300`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A54090((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A54090 @ 0x00A54090`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, float32, float32, float32`

---

### P2P `1027` (`0x0403`) — DirectPassTarget

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** **`19` B** for the `0x00A225E0` builder, `15` B for the `0x00993AA0` builder *(excluding 5-byte inner `[sum, op, len]` header)*  
  > **Corrected Pass 63 — defect 16.** This line said a flat `15` B, and the `0x00A225E0` table below carried only **three** `float32` rows. The code disagrees: `sub_A225E0` declares `a9` and its `else` arm writes **four** `float32` values (`a5, a7, a8, a9`), giving `3×1 + 4×4 = 19` B. The RX side settles it — **both** decomposers for `1027` (`sub_A22860` on the Game path, `sub_A542D0` on the Host path) read **four** `float32` in their `else` arm, ending at `+0x0F`. So `19` B is that builder's wire truth and the RX tables were already right; **the TX table for `0x00A225E0` was the transcription error.** `sub_993AA0` genuinely takes only three floats (`a5, a7, a8`) and remains `15` B.
- **Peer/Game TX Builder (`0x00993AA0`):** `_DWORD *__thiscall sub_993AA0(_DWORD **this, char a2, char a3, char a4, int a5, int a6, int a7, int a8)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v13, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v13, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v13, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v13, v12);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v13, v10);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v13, v11);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v13, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v13, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v13, a4);` |
| `10` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v13, *(float *)&a5);` |
| `11` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v13, *(float *)&a7);` |
| `12` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v13, *(float *)&a8);` |
| *send* | — | — | — | `sub_A1A8D0(this, v13, 1);` (Reliable (`1`)) |

- **Peer/Game TX Builder (`0x00A225E0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A225E0( _DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7, int a8, int a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v18, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v18, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v18, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v18, v15);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v18, v12);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v18, v13);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v18, v14);` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v18, a2);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v18, a3);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v18, a4);` |
| `11` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v18, *(float *)&a5);` |
| `12` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v18, *(float *)&a7);` |
| `13` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v18, *(float *)&a8);` |
| `14` | `+0x0F` | `float32` | `4` | `sub_C6F880((int)v18, *(float *)&a9);` |
| `14` | `+0x0F` | `float32` | `4` | `sub_C6F880((int)v18, *(float *)&a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v18, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A22860( \| a3, \| v33 + 256, \| v33 + 276,']`
  - **Full RX Decomposer Schema (`sub_A22860 @ 0x00A22860`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, v11);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v8); [-> float16 unpack sub_A424B0]` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v9); [-> float16 unpack sub_A424B0]` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v10); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `11` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a1, a5);` |
| `12` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a5 + 2);` |
| `13` | `+0x0B` | `float32` | `4` | `sub_C6F2C0(a1, a6);` |
| `14` | `+0x0F` | `float32` | `4` | `sub_C6F2C0(a1, a7);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A542D0((_DWORD **)dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A542D0 @ 0x00A542D0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v8);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v5);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v6);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v7);` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `11` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a2, v9);` |
| `12` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a2, &v10);` |
| `13` | `+0x0B` | `float32` | `4` | `sub_C6F2C0(a2, v15);` |
| `14` | `+0x0F` | `float32` | `4` | `sub_C6F2C0(a2, &v16);` |


---

### P2P `1028` (`0x0404`) — ShotFake / DoubleClutch

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `11` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1B470`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1B470(_DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v14, a3);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v14, a4);` |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v11);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v10);` |
| — | — | *branch* | — | `else` |
| `6` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a5);` |
| `7` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a7);` |
| *send* | — | — | — | `sub_A1A8D0(this, v14, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1B640(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Full RX Decomposer Schema (`sub_A1B640 @ 0x00A1B640`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v8);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v10);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v9); [-> float16 unpack sub_A424B0]` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, v7); [-> float16 unpack sub_A424B0]` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v6); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `6` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v8);` |
| `7` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v10);` |
| `8` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v9);` |
| `9` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a1, a5);` |
| `10` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a5 + 2);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4E9A0(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A4E9A0 @ 0x00A4E9A0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v15);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v7);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v6);` |
| — | — | *branch* | — | `else` |
| `6` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `7` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v15);` |
| `8` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `9` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a2, &v8);` |
| `10` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a2, &v9);` |
| — | — | *branch* | — | `else` |


---

### P2P `1029` (`0x0405`) — JumpBallAction

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `24` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1D220`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1D220( _DWORD **this, struct Concurrency::details::UMSThreadProxy *ExecutingProxy, int a3, unsigned __int8 a4, float a5, float a6, float a7)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v12, (int)ExecutingProxy);` |
| `2` | `+0x04` | `uint32` | `4` | `sub_C6F800((int)v12, a3);` |
| `3` | `+0x08` | `uint32` | `4` | `sub_C6F800((int)v12, a4);` |
| `4` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v12, a5);` |
| `5` | `+0x10` | `float32` | `4` | `sub_C6F880((int)v12, a6);` |
| `6` | `+0x14` | `float32` | `4` | `sub_C6F880((int)v12, a7);` |
| *send* | — | — | — | `sub_A1A8D0(this, v12, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1D3A0(a3, v33 + 256, v33 + 276, v33 + 277, v33 + 259); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A1D3A0 @ 0x00A1D3A0`):** `uint32, uint32, uint32, float32, float32, float32`

---

### P2P `1030` (`0x0406`) — TipIn / TipOut / TipDunk

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `32` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1C340`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1C340( _DWORD **this, struct Concurrency::details::UMSThreadProxy *ExecutingProxy, int a3, float a4, float a5, float a6, float a7, float a8, float a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v14, (int)ExecutingProxy);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v14, a3);` |
| `3` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v14, a4);` |
| `4` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v14, a5);` |
| `5` | `+0x10` | `float32` | `4` | `sub_C6F880((int)v14, a6);` |
| `6` | `+0x14` | `float32` | `4` | `sub_C6F880((int)v14, a7);` |
| `7` | `+0x18` | `float32` | `4` | `sub_C6F880((int)v14, a8);` |
| `8` | `+0x1C` | `float32` | `4` | `sub_C6F880((int)v14, a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v14, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1C4F0(a3, v33 + 256, v33 + 278, v33 + 265, v33 + 268); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A1C4F0 @ 0x00A1C4F0`):** `uint32, int32, float32, float32, float32, float32, float32, float32`

---

### P2P `1031` (`0x0407`) — ScreenCollisionResult

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** **`17` B from the Peer builder, `21` B from the Game/PlayGround/Practice builder** *(excluding the 5-byte inner `[sum, op, len]` header)*. Both receivers read **`21`** B, so a Host or Game consumer must accept either frame; the final `int32` is simply absent from the Peer form. See audit §44 — this is a path-local length, not a transcription error.
- **Peer/Game TX Builder (`0x00993C60`):** `_DWORD *__thiscall sub_993C60(_DWORD **this, int a2, int a3, char a4, int a5, int a6, int a7, int a8, char a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v13, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v13, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v13, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v13, v12);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v13, v11);` |
| — | — | *branch* | — | `else` |
| `6` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v13, a2);` |
| `7` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v13, a3);` |
| `8` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v13, a4);` |
| `9` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v13, *(float *)&a5);` |
| `10` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v13, *(float *)&a7);` |
| `11` | `+0x0B` | `int8` | `1` | `sub_C6F8C0((int)v13, a8);` |
| `12` | `+0x0C` | `int8` | `1` | `sub_C6F8C0((int)v13, a9);` |
| `13` | `+0x0D` | `int32` | `4` | `sub_C6F780((int)v13, 0);` |
| *send* | — | — | — | `sub_A1A8D0(this, v13, 1);` (Reliable (`1`)) |

- **Peer/Game TX Builder (`0x00A23920`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A23920( _DWORD **this, struct Concurrency::details::UMSThreadProxy *ExecutingProxy, int a3, unsigned __int8 a4, int a5, int a6, int a7, int a8, char a9, int a10)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v18, (char)ExecutingProxy);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v18, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v18, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v18, v14);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v18, v13);` |
| — | — | *branch* | — | `else` |
| `6` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v18, (char)ExecutingProxy);` |
| `7` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v18, a3);` |
| `8` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v18, a4);` |
| `9` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v18, *(float *)&a5);` |
| `10` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v18, *(float *)&a7);` |
| `11` | `+0x0B` | `int8` | `1` | `sub_C6F8C0((int)v18, a8);` |
| `12` | `+0x0C` | `int8` | `1` | `sub_C6F8C0((int)v18, a9);` |
| `13` | `+0x0D` | `int32` | `4` | `sub_C6F780((int)v18, v17);` |
| `14` | `+0x11` | `int32` | `4` | `sub_C6F780((int)v18, a10);` |
| *send* | — | — | — | `sub_A1A8D0(this, v18, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A23BE0( \| a3, \| v33 + 256, \| v33 + 276,']`
  - **Full RX Decomposer Schema (`sub_A23BE0 @ 0x00A23BE0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v15);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v11);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v10);` |
| `6` | *(inactive)* | `int8` | `1` | `sub_C6F320(a1, &v14);` |
| `7` | *(inactive)* | `int8` | `1` | `sub_C6F320(a1, &v17); [-> float16 unpack sub_A424B0]` |
| `8` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a1, &v16); [-> float16 unpack sub_A424B0]` |
| `9` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a1, &v18); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `10` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `11` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v15);` |
| `12` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `13` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a1, a5);` |
| `14` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a5 + 2);` |
| `15` | `+0x0B` | `int8` | `1` | `sub_C6F320(a1, &v14);` |
| `16` | `+0x0C` | `int8` | `1` | `sub_C6F320(a1, &v17);` |
| `17` | `+0x0D` | `int32` | `4` | `sub_C6F1A0(a1, &v16);` |
| `18` | `+0x11` | `int32` | `4` | `sub_C6F1A0(a1, &v18);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A54CB0((_DWORD **)dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A54CB0 @ 0x00A54CB0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v10);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v9);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v6);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v5);` |
| `6` | *(inactive)* | `int8` | `1` | `sub_C6F320(a2, &v11);` |
| `7` | *(inactive)* | `int8` | `1` | `sub_C6F320(a2, &v16);` |
| `8` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v13);` |
| `9` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v15);` |
| — | — | *branch* | — | `else` |
| `10` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v10);` |
| `11` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `12` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v9);` |
| `13` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a2, v7);` |
| `14` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a2, &v8);` |
| `15` | `+0x0B` | `int8` | `1` | `sub_C6F320(a2, &v11);` |
| `16` | `+0x0C` | `int8` | `1` | `sub_C6F320(a2, &v16);` |
| `17` | `+0x0D` | `int32` | `4` | `sub_C6F1A0(a2, &v13);` |
| `18` | `+0x11` | `int32` | `4` | `sub_C6F1A0(a2, &v15);` |


---

### P2P `1032` (`0x0408`) — AnkleBreak / DownState

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `2` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A23D60`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A23D60(_DWORD **this, int a2, char a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v8, a2);` |
| `2` | `+0x01` | `int8` | `1` | `sub_C6F8C0((int)v8, a3);` |
| *send* | — | — | — | `sub_A1A8D0(this, v8, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['v80 = 0; \| sub_A23EA0(a3, &v79, &v80); \| v33[192] = v80; \| if ( v80 != 0 )']`
  - **Verified Symmetric RX Decomposer (`sub_A23EA0 @ 0x00A23EA0`):** `uint8, int8`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A54FB0((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A54FB0 @ 0x00A54FB0`):** `uint8, int8`

---

### P2P `1033` (`0x0409`) — ThrowPass / RunningCatch

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `13` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A23EE0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A23EE0(_DWORD **this, int a2, int a3, int a4, int a5, int a6)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `2` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v11);` |
| `3` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v10);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v9);` |
| — | — | *branch* | — | `else` |
| `5` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `6` | `+0x01` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a3);` |
| `7` | `+0x05` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a5);` |
| `8` | `+0x09` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a6);` |
| *send* | — | — | — | `sub_A1A8D0(this, v14, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A240E0(a3, (unsigned __int8 *)&v68, (float *)&v69, (float *)&v72); \| if ( v33[32] == 1 && (v94 != 0 \|\| !sub_581290((int)v95, v68)) ) \| v73 = sub_57B2B0(v95, v68); \| if ( v73 != 0 )']`
  - **Verified Symmetric RX Decomposer (`sub_A240E0 @ 0x00A240E0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint16, uint16, uint16, [else], uint8, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A55090((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A55090 @ 0x00A55090`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint16, uint16, uint16, [else], uint8, float32, float32, float32`

---

### P2P `1034` (`0x040A`) — BackDribbleSync

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `16` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1C570`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1C570( _DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7, int a8, char a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v17, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v17, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v17, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v17, v14);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v17, v13);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v17, v12);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v17, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v17, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v17, a4);` |
| `10` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a5);` |
| `11` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a7);` |
| `12` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)&a8);` |
| `13` | `+0x0F` | `uint8` | `1` | `sub_C6F680((int)v17, a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v17, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1C7D0(a3, &v84, &v88, v86, (float *)v85, &v87, &v89); \| *(_DWORD *)&v86[1] = sub_57B2B0(v95, v89); \| v23 = v84; \| sub_51FB60(*(_DWORD *)(*(_DWORD *)&v86[1] + 40), v88, v86[0], v85[0], v85[1], v85[2], v87, v84);']`
  - **Full RX Decomposer Schema (`sub_A1C7D0 @ 0x00A1C7D0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v15);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v11);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v10);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v8); [-> float16 unpack sub_A424B0]` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v13); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v15);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `11` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a1, a5);` |
| `12` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a5 + 2);` |
| `13` | `+0x0B` | `float32` | `4` | `sub_C6F2C0(a1, a6);` |
| `14` | `+0x0F` | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A55450((_DWORD **)dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A55450 @ 0x00A55450`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v15);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, v7);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v6);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v5);` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v8);` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v15);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `11` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a2, v9);` |
| `12` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a2, &v10);` |
| `13` | `+0x0B` | `float32` | `4` | `sub_C6F2C0(a2, &v14);` |
| `14` | `+0x0F` | `uint8` | `1` | `sub_C6F0E0(a2, &v8);` |


---

### P2P `1035` (`0x040B`) — QuickChat / VoiceMacroInGame

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `2` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1AE70`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1AE70(_DWORD **this, int a2, char a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v8, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v8, a3);` |
| *send* | — | — | — | `sub_A1A8D0(this, v8, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1AFB0(a3, &v74, &v75); \| v76 = sub_57B2B0(v95, v74); \| if ( v76 != 0 ) \| sub_51FA70(*(_DWORD **)(v76 + 40), v75);']`
  - **Verified Symmetric RX Decomposer (`sub_A1AFB0 @ 0x00A1AFB0`):** `uint8, uint8`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A55250((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A55250 @ 0x00A55250`):** `uint8, uint8`

---

### P2P `1036` (`0x040C`) — PracticeCustomActionA (TX-Only)

- **Direction / Authority:** TX-Only  
- **Active TW Payload Length:** `28` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1AAD0`):** `void __thiscall sub_A1AAD0(int this, float a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v17, *(_DWORD *)i);` |
| `2` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v17, *v3);` |
| `3` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)(v4 + 4));` |
| `4` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)(v5 + 8));` |
| `5` | `+0x10` | `float32` | `4` | `sub_C6F880((int)v17, *v6);` |
| `6` | `+0x14` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)(v7 + 4));` |
| `7` | `+0x18` | `float32` | `4` | `sub_C6F880((int)v17, *(float *)(v8 + 8));` |
| *send* | — | — | — | `sub_A1A8D0((_DWORD **)this, v17, 1);` (Reliable (`1`)) |


---

### P2P `1037` (`0x040D`) — PracticeCustomActionB (TX-Only)

- **Direction / Authority:** TX-Only  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A2FC90`):** `// bad sp value at call has been detected, the output may be wrong! _BYTE *__thiscall CLogicLayer_Game::sub_A2FC90(int this, int a2, int a3, int a4)`
  - **Payload:** Empty (`0` bytes).

---

### P2P `1038` (`0x040E`) — SpecialCharacterTransform / Action

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `15` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1D070`):** `_DWORD *__thiscall sub_A1D070(_DWORD **this, char a2, char a3, float a4, int a5, float a6, float a7)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v11, ExecutingProxy);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v11, a2);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v11, a3);` |
| `4` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v11, a4);` |
| `5` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v11, a6);` |
| `6` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v11, a7);` |
| *send* | — | — | — | `sub_A1A8D0(this, v11, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1D1A0(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259, v33 + 274); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A1D1A0 @ 0x00A1D1A0`):** `uint8, uint8, uint8, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4CB90(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4CB90 @ 0x00A4CB90`):** `uint8, uint8, uint8, float32, float32, float32, [else]`

---

### P2P `1039` (`0x040F`) — Buff / CardTriggerSync

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `15` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A22430`):** `_DWORD *__thiscall sub_A22430(_DWORD **this, char a2, char a3, float a4, int a5, float a6, float a7)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v11, ExecutingProxy);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v11, a2);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v11, a3);` |
| `4` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v11, a4);` |
| `5` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v11, a6);` |
| `6` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v11, a7);` |
| *send* | — | — | — | `sub_A1A8D0(this, v11, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A22560(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259, v33 + 274); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A22560 @ 0x00A22560`):** `uint8, uint8, uint8, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4C790((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4C790 @ 0x00A4C790`):** `uint8, uint8, uint8, float32, float32, float32`

---

### P2P `1040` (`0x0410`) — Stamina / ConditionUpdate

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `15` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A21710`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A21710( _DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7, int a8)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v13);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v12);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v16, v11);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v16, a2);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v16, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v16, a4);` |
| `10` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a5);` |
| `11` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a7);` |
| `12` | `+0x0B` | `float32` | `4` | `sub_C6F880((int)v16, *(float *)&a8);` |
| *send* | — | — | — | `sub_A1A8D0(this, v16, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A21950(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259, (float *)v33 + 274); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A21950 @ 0x00A21950`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, float32, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A53920((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A53920 @ 0x00A53920`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, float32, float32, float32`

---

### P2P `1041` (`0x0411`) — MarkTarget / SwitchDefender

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `11` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1BA90`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1BA90(_DWORD **this, int a2, char a3, char a4, int a5, int a6, int a7)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v11);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v10);` |
| — | — | *branch* | — | `else` |
| `6` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `7` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v14, a3);` |
| `8` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v14, a4);` |
| `9` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a5);` |
| `10` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a7);` |
| *send* | — | — | — | `sub_A1A8D0(this, v14, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1BCA0(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, (float *)v33 + 259); \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A1BCA0 @ 0x00A1BCA0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A57020((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A57020 @ 0x00A57020`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, float32, float32, [if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], [else]`

---

### P2P `1042` (`0x0412`) — NicePass / AssistChainFlag

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `16` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1DB00`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1DB00( _DWORD **this, int a2, char a3, char a4, char a5, int a6, int a7, int a8, int a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, ExecutingProxy);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a5);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v15, v14);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v15, v12);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v15, v13);` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v15, ExecutingProxy);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v15, a3);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v15, a4);` |
| `11` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v15, a5);` |
| `12` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v15, *(float *)&a6);` |
| `13` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v15, *(float *)&a8);` |
| `14` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v15, *(float *)&a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v15, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1DD10(a3, v33 + 276, (_BYTE *)v33 + 1108, v33 + 256, v33 + 258, (float *)v33 + 259, (float *)v33 + 274); \| sub_549600(v33 + 7, v33 + 256);']`
  - **Full RX Decomposer Schema (`sub_A1DD10 @ 0x00A1DD10`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v10);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v11);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v12); [-> float16 unpack sub_A424B0]` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v9); [-> float16 unpack sub_A424B0]` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, v8); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v10);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v11);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `10` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `11` | `+0x04` | `float32` | `4` | `sub_C6F2C0(a1, a6);` |
| `12` | `+0x08` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a6 + 2);` |
| `13` | `+0x0C` | `float32` | `4` | `sub_C6F2C0(a1, a7);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A54550((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A54550 @ 0x00A54550`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32, float32`

---

### P2P `1043` (`0x0413`) — PostUpPush / TussleContest

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `12` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A21DD0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A21DD0( _DWORD **this, int a2, char a3, char a4, char a5, int a6, int a7, int a8)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v13, ExecutingProxy);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v13, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v13, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v13, a5);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v13, v12);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v13, v11);` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v13, ExecutingProxy);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v13, a3);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v13, a4);` |
| `10` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v13, a5);` |
| `11` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v13, *(float *)&a6);` |
| `12` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v13, *(float *)&a8);` |
| *send* | — | — | — | `sub_A1A8D0(this, v13, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A21FA0(a3, v33 + 256, v33 + 276, (_BYTE *)v33 + 1108, v33 + 258, (float *)v33 + 259); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) ) \| sub_549600(v33 + 7, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A21FA0 @ 0x00A21FA0`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A53E50((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A53E50 @ 0x00A53E50`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32`

---

### P2P `1044` (`0x0414`) — InterceptStateSync

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `16` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1DEB0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A1DEB0( _DWORD **this, int a2, char a3, char a4, char a5, int a6, int a7, int a8, int a9)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, ExecutingProxy);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a4);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v15, a5);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v15, v14);` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v15, v12);` |
| `7` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v15, v13);` |
| — | — | *branch* | — | `else` |
| `8` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v15, ExecutingProxy);` |
| `9` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v15, a3);` |
| `10` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v15, a4);` |
| `11` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v15, a5);` |
| `12` | `+0x04` | `float32` | `4` | `sub_C6F880((int)v15, *(float *)&a6);` |
| `13` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v15, *(float *)&a8);` |
| `14` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v15, *(float *)&a9);` |
| *send* | — | — | — | `sub_A1A8D0(this, v15, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1E0C0(a3, v33 + 276, (_BYTE *)v33 + 1108, v33 + 256, v33 + 258, (float *)v33 + 259, (float *)v33 + 274); \| if ( v94 != 0 \|\| !sub_581290((int)v95, v33[256]) )']`
  - **Full RX Decomposer Schema (`sub_A1E0C0 @ 0x00A1E0C0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v10);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v11);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `4` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v12); [-> float16 unpack sub_A424B0]` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v9); [-> float16 unpack sub_A424B0]` |
| `6` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, v8); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `7` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v10);` |
| `8` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v11);` |
| `9` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |
| `10` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `11` | `+0x04` | `float32` | `4` | `sub_C6F2C0(a1, a6);` |
| `12` | `+0x08` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a6 + 2);` |
| `13` | `+0x0C` | `float32` | `4` | `sub_C6F2C0(a1, a7);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A54A30((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A54A30 @ 0x00A54A30`):** `[if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */], uint8, uint8, uint8, uint8, uint16, uint16, uint16, [else], uint8, uint8, uint8, uint8, float32, float32, float32`

---

### P2P `1045` (`0x0415`) — Shadow / DelayedStateSync

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `2` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A38DF0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A38DF0(_DWORD **this, char a2, char a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v5, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v5, a3);` |
| *send* | — | — | — | `sub_A1A8D0(this, v5, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1DE50(a3, &v51, &v53); \| if ( sub_581290((int)v95, v51) ) \| v23 = v53; \| v8 = sub_549CA0();']`
  - **Verified Symmetric RX Decomposer (`sub_A1DE50 @ 0x00A1DE50`):** `uint8, uint8`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A547D0((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A547D0 @ 0x00A547D0`):** `uint8, uint8`

---

### P2P `1046` (`0x0416`) — PlayerHudBadgeStateSync (`sub_A38ED0` → `sub_A38F80`)

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `2` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A38ED0`):** `_DWORD *__thiscall CLogicLayer_Game::sub_A38ED0(_DWORD **this, char a2, char a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v5, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v5, a3);` |
| *send* | — | — | — | `sub_A1A8D0(this, v5, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A38F80((_DWORD **)v33, a3, &v49, &v50);']`
  - **Verified Symmetric RX Decomposer (`sub_A38F80 @ 0x00A38F80`):** `uint8, uint8`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A54900((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A54900 @ 0x00A54900`):** `uint8, uint8`

---

### P2P `1047` (`0x0417`) — QuarterStagePhaseSync (`sub_A40FE0` → `sub_A41090`)

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `2` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A40FE0`):** `_DWORD *__thiscall sub_A40FE0(_DWORD **this, char a2, char a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v5, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v5, a3);` |
| *send* | — | — | — | `sub_A1A8D0(this, v5, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A41090((int)v33, a3);']`
  - **Verified Symmetric RX Decomposer (`sub_A41090 @ 0x00A41090`):** `uint8, uint8, [else]`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A59970((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A59970 @ 0x00A59970`):** `uint8, uint8`

---

### P2P `1060` (`0x0424`) — ActorStaminaAndBuffGaugeSync (`sub_A1CF10` → `sub_A1D010`)

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `7` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1CF10`):** `_DWORD *__thiscall sub_A1CF10(_DWORD **this, int a2, char a3, char a4, float a5)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v9, ExecutingProxy);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v9, a3);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v9, a4);` |
| `4` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v9, a5);` |
| *send* | — | — | — | `sub_A1A8D0(this, v9, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['v65 = 0; \| v66 = 0; \| v64 = 0.0; \| sub_A1D010(a3, &v63, (char *)&v66, (int)&v65, &v64);']`
  - **Verified Symmetric RX Decomposer (`sub_A1D010 @ 0x00A1D010`):** `uint8, uint8, uint8, float32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A55330((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A55330 @ 0x00A55330`):** `uint8, uint8, uint8, float32`

---

### P2P `1101` (`0x044D`) — ProcessPacket_UserLogin (`sub_A30000` → `sub_A30320` / PlayGround `sub_97EB90`)

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `40 + L_s` + Σ(`4 + L_p`) B *(excluding 5-byte inner `[sum, op, len]` header)* — closed form in §4.0.2
- **Peer/Game TX Builder (`0x00A30000`):** `_DWORD *sub_A30000()`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v4, dword_11B6D08);` |
| — | — | *branch* | — | `sub_C6F800((int)v4, dword_11B6D08);` |
| — | — | *branch* | — | `if ( dword_11B6CF0 != 0 )` |
| — | — | *branch* | — | `v2 = dword_11B6CF0 - 1;` |
| — | — | *branch* | — | `else` |
| `2` | `+0x04` | `uint32` | `4` | `sub_C6F740((int)v4, v2);` |
| `3` | `+0x08` | `uint8[]` | `var` | `sub_C6F530((int)v4, dword_11B6CEC, v2);` |
| — | — | *branch* | — | `sub_C6F530((int)v4, dword_11B6CEC, v2);` |
| `4` | `+0x08+v2` | `int32` | `4` | `sub_C6F780((int)v4, dword_11B6CFC);` |
| — | — | *branch* | — | `sub_C6F780((int)v4, dword_11B6CFC);` |
| `5` | `+0x0C+v2` | `int32` | `4` | `sub_C6F780((int)v4, dword_11B6C7C);` |
| — | — | *branch* | — | `sub_C6F780((int)v4, dword_11B6C7C);` |
| `6` | `+0x10+v2` | `int32` | `4` | `sub_C6F780((int)v4, dword_11B6D00);` |
| — | — | *branch* | — | `sub_C6F780((int)v4, dword_11B6D00);` |
| `7` | `+0x14+v2` | `int32` | `4` | `sub_C6F780((int)v4, dword_11B6D04);` |
| — | — | *branch* | — | `sub_C6F780((int)v4, dword_11B6D04);` |
| `8` | `+0x18+v2` | `float32` | `4` | `sub_C6F880((int)v4, flt_11B6D0C);` |
| `9` | `+0x1C+v2` | `int32` | `4` | `sub_C6F780((int)v4, dword_11B6E04);` |
| — | — | *branch* | — | `sub_C6F780((int)v4, dword_11B6E04);` |
| — | — | *branch* | — | `for ( i = 0; i < dword_11B6E04; ++i )` |
| — | — | *branch* | — | `if ( dword_11B6D14[3 * i + 1] != 0 )` |
| — | — | *branch* | — | `v1 = dword_11B6D14[3 * i + 1] - 1;` |
| — | — | *branch* | — | `else` |
| `10` | `item_i+0x00` | `uint32` | `4` | `sub_C6F740((int)v4, v1);` |
| `11` | `item_i+0x04` | `uint8[]` | `var` | `sub_C6F530((int)v4, (void *)dword_11B6D14[3 * i], v1);` |
| — | — | *branch* | — | `sub_C6F530((int)v4, (void *)dword_11B6D14[3 * i], v1);` |
| `12` | `tail+0x00` | `int32` | `4` | `sub_C6F780((int)v4, dword_11B6C80);` |
| — | — | *branch* | — | `sub_C6F780((int)v4, dword_11B6C80);` |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300` & `CLogicLayer_GamePractice::P2P@0x00989D30`):** `-> sub_A30320(this, a3)`
- **Polymorphic PlayGround Peer-RX Override (`CLogicLayer_GamePlayGround::P2P@0x00979E30` `case 0x44Du`):** `-> sub_97EB90((int *)this, a3)` (*`.rdata` debug string: `"LogicLayer_GamePlayGround.cpp"`, `"CLogicLayer_GamePlayGround::ProcessPacket_UserLogin"`, line `1899`*; reads identical `15`-field wire tuple below, initializes `12` PlayGround stat slots instead of `14/64/84` competitive/practice arrays, and spawns the dynamic court actor in `PlayGround`).
  - **Full RX Decomposer Schema (`sub_A30320 @ 0x00A30320` & `sub_97EB90 @ 0x0097EB90`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F260(a2, &v28);` |
| `2` | `+0x04` | `uint32` | `4` | `sub_C6F260(a2, &v30);` |
| `3` | `+0x08` | `int32` | `4` | `sub_C6F1A0(a2, &Size);` |
| `4` | `+0x0C` | `uint8[]` | `var` | `sub_C6F080(a2, v31, Size);` |
| `5` | `+0x0C+Size` | `int32` | `4` | `sub_C6F1A0(a2, v45);` |
| `6` | `+0x10+Size` | `int32` | `4` | `sub_C6F1A0(a2, &v46);` |
| `7` | `+0x14+Size` | `int32` | `4` | `sub_C6F1A0(a2, &v33);` |
| `8` | `+0x18+Size` | `float32` | `4` | `sub_C6F2C0(a2, &v39);` |
| `9` | `+0x1C+Size` | `int32` | `4` | `sub_C6F1A0(a2, &v37);` |
| — | — | *branch* | — | `for ( m = 0; m < v37; ++m ) /* itemCount = v37 */` |
| `10` | `item_m+0x00` | `int32` | `4` | `sub_C6F1A0(a2, &v41); /* itemPathLen */` |
| `11` | `item_m+0x04` | `uint8[]` | `var` | `sub_C6F080(a2, v44, v41); /* itemBmlPath[itemPathLen] */` |
| `12` | `tail+0x00` | `int32` | `4` | `sub_C6F1A0(a2, &v43); /* bWithBall */` |
| `13` | `tail+0x04` | `float32` | `4` | `sub_C6F2C0(a2, &v34); /* spawnPosX */` |
| `14` | `tail+0x08` | `float32` | `4` | `sub_C6F2C0(a2, &v35); /* spawnPosY */` |
| `15` | `tail+0x0C` | `float32` | `4` | `sub_C6F2C0(a2, &v36); /* spawnPosZ */` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4DA90((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4DA90 @ 0x00A4DA90`):** `uint32, int32, uint8[], int32, int32, int32, int32, float32, int32, [for ( i = 0; i < v13; ++i )], int32, uint8[], int32`


> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: `+0x00 uint32 userId`, `+0x04 uint32 teamId` *(inserted by Host relay `sub_A4DA90`)*, `+0x08 int32 nameLen`, `+0x0C uint8 name[nameLen]`, followed at `+0x0C + nameLen` by `3 × int32 (charId, charType, faceId) + float32 scale + int32 itemCount` (`20` B), `itemCount × [int32 itemLen, char itemBmlPath[itemLen]]`, and `int32 bWithBall + 3 × float32 spawnXYZ` (`16` B).
---

### P2P `1102` (`0x044E`) — ProcessPacket_UserLogout / PracticePeerLeave (`sub_A30250` → `sub_A30B50`)

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `4` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A30250`):** `_DWORD *__thiscall sub_A30250(_DWORD **this, struct Concurrency::details::UMSThreadProxy *ExecutingProxy)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v5, (int)ExecutingProxy);` |
| *send* | — | — | — | `sub_A1A8D0(this, v5, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A30B50(v33, a3);']`
  - **Verified Symmetric RX Decomposer (`sub_A30B50 @ 0x00A30B50`):** `uint32`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4E2A0(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4E2A0 @ 0x00A4E2A0`):** `uint32, [else], [if ( v7 != 0 && *(_WORD *)(v7 + 340) == 0 && dword_11B608C > 0 )]`

---

### P2P `1103` (`0x044F`) — ProcessPacket_UserRequest (`sub_A2FF60` → `sub_A4DEE0` → `sub_A30BF0` / PlayGround `sub_97F360`)

- **Direction / Authority:** Peer → Host → All Peers *(Asymmetric Bidirectional Payload)*  
- **Active TW Payload Length:** **`4` B** *(Peer → Host Request)* / **`4 + userCount × (48 + nameLen + itemBytes)` B** *(Host → All Peers Roster Broadcast)* *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A2FF60`, Peer → Host Request):** `_DWORD *__thiscall sub_A2FF60(_DWORD **this)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v3, dword_11B6CFC); /* requesterCharId */` |
| *send* | — | — | — | `sub_A1A8D0(this, v3, 1);` (Reliable (`1`)) |

- **Host RX & Roster Broadcast TX (`CLogicLayer_Host::P2P@0x00A4BE60` → `sub_A4DEE0 @ 0x00A4DEE0`):** Reads `+0x00 int32 requesterCharId`, iterates all active court peers in `this + 8` (`sub_A5B520` / `sub_A5B550`), composes `P2P 1103` (`int32 userCount` followed by `userCount` full peer spawn/equipment/position tuples), and broadcasts via `sub_A57890(this, v11, 1)`.
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300` & `CLogicLayer_GamePractice::P2P@0x00989D30`):** `-> sub_A30BF0(this, a3)`
- **Polymorphic PlayGround Peer-RX Override (`CLogicLayer_GamePlayGround::P2P@0x00979E30` `case 0x44Fu`):** `-> sub_97F360((int *)this, a3)` (*`.rdata` debug string: `"CLogicLayer_GamePlayGround::ProcessPacket_UserRequest"`*; parses identical wire layout below while initializing PlayGround's `12`-slot court stat array per existing peer).
  - **Full Host → Peer RX Decomposer Schema (`sub_A30BF0 @ 0x00A30BF0` & `sub_97F360 @ 0x0097F360`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F1A0(a2, &v44); /* userCount */` |
| — | — | *branch* | — | `for ( i = 0; i < v44; ++i )` |
| `2` | `user_i+0x00` | `uint32` | `4` | `sub_C6F260(a2, &v30); /* userId */` |
| `3` | `user_i+0x04` | `uint32` | `4` | `sub_C6F260(a2, &v31); /* teamId */` |
| `4` | `user_i+0x08` | `int32` | `4` | `sub_C6F1A0(a2, &Size); /* nameLen */` |
| `5` | `user_i+0x0C` | `uint8[]` | `var` | `sub_C6F080(a2, v32, Size); /* gameID[nameLen] */` |
| `6` | `user_i+0x0C+Size` | `int32` | `4` | `sub_C6F1A0(a2, &v43); /* charId */` |
| `7` | `user_i+0x10+Size` | `int32` | `4` | `sub_C6F1A0(a2, &v45); /* charType */` |
| `8` | `user_i+0x14+Size` | `int32` | `4` | `sub_C6F1A0(a2, &v33); /* faceId */` |
| `9` | `user_i+0x18+Size` | `float32` | `4` | `sub_C6F2C0(a2, &v39); /* scale */` |
| `10` | `user_i+0x1C+Size` | `int32` | `4` | `sub_C6F1A0(a2, &v37); /* itemCount */` |
| — | — | *branch* | — | `for ( k = 0; k < v37; ++k )` |
| `11` | `item_k+0x00` | `int32` | `4` | `sub_C6F1A0(a2, &v40); /* itemPathLen */` |
| `12` | `item_k+0x04` | `uint8[]` | `var` | `sub_C6F080(a2, v42, v40); /* itemBmlPath[itemPathLen] */` |
| `13` | `tail_i+0x00` | `int32` | `4` | `sub_C6F1A0(a2, &v41); /* bWithBall */` |
| `14` | `tail_i+0x04` | `float32` | `4` | `sub_C6F2C0(a2, &v34); /* posX */` |
| `15` | `tail_i+0x08` | `float32` | `4` | `sub_C6F2C0(a2, &v35); /* posY */` |
| `16` | `tail_i+0x0C` | `float32` | `4` | `sub_C6F2C0(a2, &v36); /* posZ */` |


> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: **Peer → Host Request (`0x00A2FF60`):** Fixed `4` B (`+0x00 int32 requesterCharId`). **Host → Peer Reply (`0x00A4DEE0` → `0x00A30BF0` / `0x0097F360`):** `+0x00 int32 userCount`, followed by `userCount` variable-stride records (`uint32 userId + uint32 teamId + int32 nameLen + uint8[nameLen] + 3×int32 + float32 + int32 itemCount + [items] + int32 bWithBall + 3×float32 posXYZ`).
---

### P2P `1200` (`0x04B0`) — AI / BotStateSync (RX-Only)

- **Direction / Authority:** RX-Only  
- **Active TW Payload Length:** `40` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A572F0(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A572F0 @ 0x00A572F0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F260(a2, &v5); /* botCharId */` |
| `2` | `+0x04` | `uint32` | `4` | `sub_C6F260(a2, &v16); /* aiStateCode */` |
| `3` | `+0x08` | `uint32` | `4` | `sub_C6F260(a2, v17); /* animOrActionId */` |
| `4` | `+0x0C` | `uint32` | `4` | `sub_C6F260(a2, &v12); /* targetOrTick */` |
| `5` | `+0x10` | `float32` | `4` | `sub_C6F2C0(a2, &v9); /* pos.x */` |
| `6` | `+0x14` | `float32` | `4` | `sub_C6F2C0(a2, &v10); /* pos.y */` |
| `7` | `+0x18` | `float32` | `4` | `sub_C6F2C0(a2, &v11); /* pos.z */` |
| `8` | `+0x1C` | `float32` | `4` | `sub_C6F2C0(a2, &v13); /* dirOrVel.x */` |
| `9` | `+0x20` | `float32` | `4` | `sub_C6F2C0(a2, &v14); /* dirOrVel.y */` |
| `10` | `+0x24` | `float32` | `4` | `sub_C6F2C0(a2, &v15); /* dirOrVel.z */` |


---

### P2P `1230` (`0x04CE`) — HudSubEventRequest (`sub_A38CA0` → `sub_A4CEE0`)

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `1` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A38CA0`):** `_DWORD *__thiscall sub_A38CA0(_DWORD **this, char a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v4, a2);` |
| *send* | — | — | — | `sub_A1A8D0(this, v4, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4CEE0((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4CEE0 @ 0x00A4CEE0`):** `uint8`

---

### P2P `1231` (`0x04CF`) — HudSubEventBroadcast (`sub_A4CEE0` → `sub_A39030`)

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `1` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A4CEE0`):** `_DWORD *__thiscall sub_A4CEE0(_DWORD **this, _DWORD *a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v5, v4);` |
| *send* | — | — | — | `sub_A57890(this, v5, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A39030((int)v33, a3);']`
  - **Verified Symmetric RX Decomposer (`sub_A39030 @ 0x00A39030`):** `uint8, [else if ( *(_DWORD *)(v11 + 12) != 0 )], [else]`

---

### P2P `1240` (`0x04D8`) — Event / MinigameBallTrigger

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `3` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A39400`):** `_DWORD *__thiscall sub_A39400(_DWORD **this, char a2, char a3, char a4)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v6, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v6, a3);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v6, a4);` |
| *send* | — | — | — | `sub_A1A8D0(this, v6, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4D080((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4D080 @ 0x00A4D080`):** `uint8, uint8, uint8`

---

### P2P `1241` (`0x04D9`) — Event / BonusTargetHit

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `3` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A4D080`):** `_DWORD *__thiscall sub_A4D080(_DWORD **this, _DWORD *a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v7, v6);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v7, v5);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v7, v4);` |
| *send* | — | — | — | `sub_A57890(this, v7, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A394C0((_DWORD **)v33, a3);']`
  - **Verified Symmetric RX Decomposer (`sub_A394C0 @ 0x00A394C0`):** `uint8, uint8, uint8, [else if ( *(_DWORD *)(v14 + 12) != 0 )], [else]`

---

### P2P `1242` (`0x04DA`) — Event / ScoreMultiplierSync

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `17` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1F1B0`):** `_DWORD *__thiscall sub_A1F1B0( _DWORD **this, char a2, char a3, char a4, int a5, int a6, int a7, int a8, char a9, char a10)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (takes else float32 branch) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a3);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F680((int)v14, a4);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v13);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F5C0((int)v14, v12);` |
| — | — | *branch* | — | `else` |
| `6` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v14, a2);` |
| `7` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v14, a3);` |
| `8` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v14, a4);` |
| `9` | `+0x03` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a5);` |
| `10` | `+0x07` | `float32` | `4` | `sub_C6F880((int)v14, *(float *)&a7);` |
| `11` | `+0x0B` | `int32` | `4` | `sub_C6F780((int)v14, a8);` |
| `12` | `+0x0F` | `uint8` | `1` | `sub_C6F680((int)v14, a9);` |
| `13` | `+0x10` | `uint8` | `1` | `sub_C6F680((int)v14, a10);` |
| *send* | — | — | — | `sub_A1A8D0(this, v14, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A1F390(a3, &v54, &v57, v58, (float *)v56, &v58[1], &v55, &v59); \| if ( v33[32] == 1 ) \| v60 = sub_57B2B0(v95, v54); \| if ( v60 != 0 )']`
  - **Full RX Decomposer Schema (`sub_A1F390 @ 0x00A1F390`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v11);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, v10);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a1, &v9);` |
| `6` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a1, a6); [-> float16 unpack sub_A424B0]` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v15); [-> float16 unpack sub_A424B0]` |
| `8` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a1, &v13); [-> float16 unpack sub_A424B0]` |
| — | — | *branch* | — | `else` |
| `9` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a1, &v11);` |
| `10` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a1, &v14);` |
| `11` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a1, &v12);` |
| `12` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a1, a5);` |
| `13` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a1, (_DWORD *)a5 + 2);` |
| `14` | `+0x0B` | `int32` | `4` | `sub_C6F1A0(a1, a6);` |
| `15` | `+0x0F` | `uint8` | `1` | `sub_C6F0E0(a1, &v15);` |
| `16` | `+0x10` | `uint8` | `1` | `sub_C6F0E0(a1, &v13);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4D190((_DWORD **)dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A4D190 @ 0x00A4D190`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( dword_11B6A68 != 0 ) /* opt_idx_158=0 */ /* -> FALSE in TW (else float32 active) */` |
| `1` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v10);` |
| `2` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `3` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `4` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v6);` |
| `5` | *(inactive)* | `uint16` | `2` | `sub_C6F140(a2, &v5);` |
| `6` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v9);` |
| `7` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v15);` |
| `8` | *(inactive)* | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| — | — | *branch* | — | `else` |
| `9` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v10);` |
| `10` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v14);` |
| `11` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v11);` |
| `12` | `+0x03` | `float32` | `4` | `sub_C6F2C0(a2, v7);` |
| `13` | `+0x07` | `float32` | `4` | `sub_C6F2C0(a2, &v8);` |
| `14` | `+0x0B` | `int32` | `4` | `sub_C6F1A0(a2, &v9);` |
| `15` | `+0x0F` | `uint8` | `1` | `sub_C6F0E0(a2, &v15);` |
| `16` | `+0x10` | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |


---

### P2P `1243` (`0x04DB`) — FreestyleAnimTriggerValidate (`sub_A1F4E0` → `sub_A4D450`)

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `3` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A1F4E0`):** `_DWORD *__thiscall sub_A1F4E0(_DWORD **this, char a2, char a3, char a4)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v6, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v6, a3);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v6, a4);` |
| *send* | — | — | — | `sub_A1A8D0(this, v6, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4D450(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4D450 @ 0x00A4D450`):** `uint8, uint8, uint8, [else]`

---

### P2P `1244` (`0x04DC`) — ShotPointValueNotify (`sub_A15380` → `sub_A4C900`)

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `2` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A15380`):** `_DWORD *__thiscall sub_A15380(_DWORD **this, char a2, char a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v5, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v5, a3);` |
| *send* | — | — | — | `sub_A1A8D0(this, v5, 1);` (Reliable (`1`)) |

- **Host TX Builder (`0x00A4C900`):** `_DWORD *__thiscall sub_A4C900(_DWORD *this, _DWORD *a2)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4C900((_DWORD *)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4C900 @ 0x00A4C900`):** `uint8, uint8`

---

### P2P `1245` (`0x04DD`) — PostScoreOrPeriodSkipReady (`sub_A154C0` → `sub_A4CA70`)

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A154C0`):** `_DWORD *__thiscall sub_A154C0(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4CA70((char *)dword_11B607C, (int)a1);']`

---

### P2P `1300` (`0x0514`) — TacticalFormationSlotSync (`sub_A1C920` → `sub_A4D770` → `vtable+244`)

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `2 + 2 * slotCount` B (`>=2` B, *excluding 5-byte inner `[sum, op, len]` header*)
- **Peer/Game TX Builder (`0x00A1C920`):** `int __thiscall sub_A1C920(_DWORD **this)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int8` | `1` | `sub_C6F8C0((int)v7, v9); /* teamIdx */` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v7, v8); /* slotCount */` |
| — | — | *branch* | — | `for ( i = **(this + 301); (_DWORD *)i != *(this + 301); sub_6AC7C0(&i) )` |
| `3` | `+0x02+2*i` | `int8` | `1` | `sub_C6F8C0((int)v7, **(_BYTE **)(i + 12)); /* offenseSlotId */` |
| `4` | `+0x03+2*i` | `int8` | `1` | `sub_C6F8C0((int)v7, v5); /* defenseSlotId */` |
| *send* | — | — | — | `sub_A1A8D0(this, v7, 1);` (Reliable (`1`)) |

- **Host TX Builder (`0x00A4D770`):** `void __thiscall sub_A4D770(_DWORD **this, _DWORD *a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int8` | `1` | `sub_C6F8C0((int)v19, v18); /* teamIdx */` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v19, v20); /* slotCount */` |
| — | — | *branch* | — | `for ( j = **(_DWORD **)&v15[16 * v16 + 4]; j != *(_DWORD *)&v15[16 * v16 + 4]; sub_A5A290(&j) )` |
| `3` | `+0x02+2*i` | `int8` | `1` | `sub_C6F8C0((int)v19, v7); /* offenseSlotId */` |
| `4` | `+0x03+2*i` | `int8` | `1` | `sub_C6F8C0((int)v19, v8); /* defenseSlotId */` |
| *send* | — | — | — | `sub_A57890(this, v19, 1);` (Reliable (`1`)) |

- **Polymorphic Peer-RX Dispatch (`vtable + 244`):**
  - **`CLogicLayer_Game::P2P@0x00A25300` (`v32 == 1300`):** Calls `(*v33 + 244)(v33, a3)` → **`CLogicLayer_Game::sub_A1CBE0 @ 0x00A1CBE0`** (vtable `0x010B00D4 + 244`; aborts early if `CInfoSys + 6744 == 1`, `CInfoSys + 4760 != 0`, or `sub_A01000(dword_11B5ED8) == 2`).
  - **`CLogicLayer_GamePractice::P2P@0x00989D30` (`case 0x514u`):** Calls `(*this + 244)(this, a3)` → **`CLogicLayer_GamePractice::sub_989B00 @ 0x00989B00`** (vtable `0x010AD484 + 244`; overrides `sub_A1CBE0` to remove the `CInfoSys + 6744` and `dword_11B5ED8` practice-suppression gates so defensive matchup mark arrows update live in multi-peer Team Practice).
  - **Full RX Decomposer Schema (`sub_A1CBE0 @ 0x00A1CBE0` & `sub_989B00 @ 0x00989B00`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int8` | `1` | `sub_C6F320(a2, &v19); /* teamIdx */` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v20); /* slotCount */` |
| — | — | *branch* | — | `for ( i = 0; i < v18; ++i )` |
| `3` | `+0x02+2*i` | `int8` | `1` | `sub_C6F320(a2, &v13); /* offenseSlotId */` |
| `4` | `+0x03+2*i` | `int8` | `1` | `sub_C6F320(a2, &v14); /* defenseSlotId */` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4D770((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4D770 @ 0x00A4D770`):** `int8, uint8, [for ( i = 0; i < v17; ++i )], int8, int8`


> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: `+0x00 int8 teamIdx`, `+0x01 uint8 slotCount`, followed at `+0x02 + 2*i` (`0 <= i < slotCount`) by `{ int8 offenseSlotId, int8 defenseSlotId }` (**total `2 + 2 * slotCount` B**).
---

### P2P `1301` (`0x0515`) — TutorialMissionStepComplete (`sub_9948B0` → `sub_A487C0`)

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `1` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x009948B0`):** `_DWORD *__thiscall sub_9948B0(_DWORD **this, char a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v4, a2);` |
| *send* | — | — | — | `sub_A1A8D0(this, v4, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A487C0(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A487C0 @ 0x00A487C0`):** `uint8`

---

### P2P `1304` (`0x0518`) — TeamQuickMarkRequest (`sub_A38D40` → `sub_A4CFA0`)

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `2` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A38D40`):** `_DWORD *__thiscall sub_A38D40(_DWORD **this, char a2, char a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v5, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v5, a3);` |
| *send* | — | — | — | `sub_A1A8D0(this, v5, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4CFA0((_DWORD **)dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4CFA0 @ 0x00A4CFA0`):** `uint8, uint8`

---

### P2P `1305` (`0x0519`) — TeamQuickMarkBroadcast (`sub_A4CFA0` → PlayGround `0x00979E30` / Practice `0x00989D30` `sub_A391E0`)

- **Direction / Authority:** Host → PlayGround & Practice Peers *(Mode-Exclusive: absent from `CLogicLayer_Game::sub_A25300`)*  
- **Active TW Payload Length:** `2` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A4CFA0`):** `_DWORD *__thiscall sub_A4CFA0(_DWORD **this, _DWORD *a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v5, v4);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v5, v6);` |
| *send* | — | — | — | `sub_A57890(this, v5, 1);` (Reliable (`1`)) |

- **Polymorphic Peer-RX Dispatch (`CLogicLayer_GamePlayGround::P2P@0x00979E30` `case 0x519u` & `CLogicLayer_GamePractice::P2P@0x00989D30` `case 0x519u`):** `-> sub_A391E0((_DWORD **)this, a3)` *(Note: `CLogicLayer_Game::sub_A25300` drops `1305` because `v32 > 0x514u && v32 < 5011` has no `case 1305` branch).*
  - **Verified Symmetric RX Decomposer (`sub_A391E0 @ 0x00A391E0`):** `uint8, uint8, [else if ( *(_DWORD *)(v14 + 12) != 0 )], [else]`

---

### P2P `5011` (`0x1393`) — HalfTimeRelaxSequenceStart (`sub_A58CC0` → `sub_A38620`, `"call_relax"`)

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A58CC0`):** `_DWORD *__thiscall sub_A58CC0(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A38620(v33, (int)a3);']`

---

### P2P `5013` (`0x1395`) — HalfTimeRelaxSkipBroadcast (`sub_A58D50` → `sub_A38700`)

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A58D50`):** `_DWORD *__thiscall sub_A58D50(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A38700((_DWORD **)v33, (int)a3);']`

---

### P2P `5014` (`0x1396`) — HalfTimeRelaxSkipRequest (`sub_A387D0` → `sub_A58DE0`)

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A387D0`):** `_DWORD *__thiscall sub_A387D0(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A58DE0(dword_11B607C, (int)a1);']`

---

### P2P `5015` (`0x1397`) — HalfTimeRelaxEndBarrierAck (`sub_A38860` → `sub_A58E00`)

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A38860`):** `_DWORD *__thiscall sub_A38860(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A58E00(dword_11B607C, (int)a1);']`

---

### P2P `6500` (`0x1964`) — LooseBallPossessionBroadcast (`sub_A4BC00` → `sub_A25270`)

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `36` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A4BC00`):** `_DWORD *__thiscall sub_A4BC00( _DWORD **this, int a2, int a3, float a4, float a5, float a6, float a7, float a8, float a9, float a10)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v12, a2);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v12, a3);` |
| `3` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v12, a4);` |
| `4` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v12, a5);` |
| `5` | `+0x10` | `float32` | `4` | `sub_C6F880((int)v12, a6);` |
| `6` | `+0x14` | `float32` | `4` | `sub_C6F880((int)v12, a7);` |
| `7` | `+0x18` | `float32` | `4` | `sub_C6F880((int)v12, a8);` |
| `8` | `+0x1C` | `float32` | `4` | `sub_C6F880((int)v12, a9);` |
| `9` | `+0x20` | `float32` | `4` | `sub_C6F880((int)v12, a10);` |
| *send* | — | — | — | `sub_A57890(this, v12, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A25270(a3, v33 + 256, &v62, v33 + 259, v33 + 274, v33 + 262); \| v33[275] = sub_A089D0((int *)v33[31], v62); \| sub_549600(v33 + 13, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A25270 @ 0x00A25270`):** `uint32, int32, float32, float32, float32, float32, float32, float32, float32`

---

### P2P `6501` (`0x1965`) — ReboundBallContestBroadcast (`sub_A4BB00` → `sub_A25200`)

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `25` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A4BB00`):** `_DWORD *__thiscall sub_A4BB00(_DWORD **this, int a2, int a3, float a4, float a5, float a6, int a7, char a8)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v10, a2);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v10, a3);` |
| `3` | `+0x08` | `float32` | `4` | `sub_C6F880((int)v10, a4);` |
| `4` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v10, a5);` |
| `5` | `+0x10` | `float32` | `4` | `sub_C6F880((int)v10, a6);` |
| `6` | `+0x14` | `int32` | `4` | `sub_C6F780((int)v10, a7);` |
| `7` | `+0x18` | `uint8` | `1` | `sub_C6F680((int)v10, a8);` |
| *send* | — | — | — | `sub_A57890(this, v10, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A25200(a3, v33 + 256, &v61, v33 + 259, (_BYTE *)v33 + 1104, (_BYTE *)v33 + 1108); \| v33[275] = 2; \| sub_549600(v33 + 13, v33 + 256);']`
  - **Verified Symmetric RX Decomposer (`sub_A25200 @ 0x00A25200`):** `uint32, int32, float32, float32, float32, uint8, uint8`


> **Engine TX/RX Width Quirk (`TW 2013-04-16`)**: Host TX (`0x00A4BB00`) serializes **`25` B** (`+0x00 uint32`, `+0x04 int32`, `+0x08..+0x13 float32[3]`, `+0x14 int32 a7`, `+0x18 uint8 a8`), whereas Peer RX (`0x00A25200`) reads **`22` B** (`+0x00..+0x13` `20` B + `+0x14 uint8` + `+0x15 uint8`), leaving the trailing `3` bytes of `int32 a7` unread in the decomposer buffer.
---

### P2P `6600` (`0x19C8`) — CheckBallAndCourtSetupBroadcast (`sub_A46110` → `sub_A31CB0`)

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `16` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A46110`):** `_DWORD *__thiscall sub_A46110(int this, unsigned int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v30, a2);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v30, v28);` |
| `3` | `+0x08` | `int32` | `4` | `sub_C6F780((int)v30, v29);` |
| `4` | `+0x0C` | `int32` | `4` | `sub_C6F780((int)v30, v31);` |
| *send* | — | — | — | `sub_A57890((_DWORD **)this, v30, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 368))(v33, a3);']`
  - **Verified Symmetric RX Decomposer (`sub_A31CB0 @ 0x00A31CB0`):** `int32, int32, int32, int32, [else], [for ( i = sub_57B3C0(v44, (int)v34); i != 0; i = sub_57B3E0(v44, (int)v34) )], [switch ( v40 )], [else], [else], [else], [else if ( v46 != 0 )], [else], [else], [else], [else], [else if ( v46 != 0 )], [else], [else], [else], [if ( dword_11B6A6C != 0 ) /* opt_idx_159=1 */], [else], [else], [else], [else], [switch ( v40 )], [else if ( v40 == 8 )]`

---

### P2P `6601` (`0x19C9`) — PeerReadyForMatch / LoadComplete

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `12 + 8·N` (min) … `12 + 12·N` (max) B *(excluding 5-byte inner `[sum, op, len]` header)* — closed form in §4.0.2
- **Host TX Builder (`0x00A468A0`):** `_DWORD *__thiscall sub_A468A0(int this, unsigned int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v30, a2);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v30, v26);` |
| `3` | `+0x08` | `uint32` | `4` | `sub_C6F800((int)v30, v2);` |
| — | — | *branch* | — | `for ( i = (int *)sub_57B3C0(v28, (int)v16); i != nullptr; i = (int *)sub_57B3E0(v28, (int)v16) )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `for ( j = 1; j < 7; ++j )` |
| — | — | *branch* | — | `for ( i = (int *)sub_57B3C0(v28, (int)v16); i != nullptr; i = (int *)sub_57B3E0(v28, (int)v16) )` |
| `4` | `rec_i+0x00` | `uint32` | `4` | `sub_C6F800((int)v30, *i);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `if ( v6 != 0 )` |
| `5` | `rec_i+0x04` | `int32` | `4` | `sub_C6F780((int)v30, v31);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `if ( *(_DWORD *)(v22 + 32) == i[8] )` |
| — | — | *branch* | — | `else` |
| `6` | `rec_i+0x04` *(else)* | `int32` | `4` | `sub_C6F780((int)v30, v21);` |
| — | — | *branch* | — | `if ( v31 != 0 )` |
| `7` | `rec_i+0x08` | `int32` | `4` | `sub_C6F780((int)v30, 0);` |
| — | — | *branch* | — | `else if ( v20 > 3 )` |
| `8` | `rec_i+0x0C` | `int32` | `4` | `sub_C6F780((int)v30, v27++);` |
| `9` | `rec_i+0x10` | `int32` | `4` | `sub_C6F780((int)v30, v24++);` |
| — | — | *branch* | — | `if ( dword_11B6A6C != 0 /* opt_idx_159=1 */ /* -> TRUE in TW (opt_idx_159 == 1) */` |
| — | — | *branch* | — | `if ( *(_DWORD *)(this + 256) != 0 )` |
| `10` | `tail+0x00` *(opt)* | `int32` | `4` | `sub_C6F780((int)v30, *(_DWORD *)(this + 256));` |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 372))(v33, a3);']`
  - **Full RX Decomposer Schema (`sub_A32A90 @ 0x00A32A90`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F1A0(a2, &v53);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F1A0(a2, v61);` |
| `3` | `+0x08` | `int32` | `4` | `sub_C6F1A0(a2, &Src);` |
| — | — | *branch* | — | `for ( i = 0; i < Src; ++i )` |
| `4` | `rec_i+0x00` | `uint32` | `4` | `sub_C6F260(a2, &v47);` |
| `5` | `rec_i+0x04` | `int32` | `4` | `sub_C6F1A0(a2, &v63);` |
| — | — | *branch* | — | `if ( v63 == 1 )` |
| `6` | `rec_i+0x08` *(if==1)* | `int32` | `4` | `sub_C6F1A0(a2, &v51);` |
| `7` | `rec_i+0x0C` *(if==1)* | `int32` | `4` | `sub_C6F1A0(a2, &v43);` |
| `8` | `rec_i+0x10` *(if==1)* | `int32` | `4` | `sub_C6F1A0(a2, &v64);` |
| — | — | *branch* | — | `switch ( v43 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `switch ( v43 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v53 == 7 )` |
| — | — | *branch* | — | `switch ( v43 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `switch ( v43 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( dword_11B6A6C != 0 ) /* opt_idx_159=1 */ /* -> TRUE in TW (opt_idx_159 == 1) */` |
| — | — | *branch* | — | `if ( dword_11B6970 != 0 ) /* m_Onemanteam=0 */` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v39 != 0 )` |
| — | — | *branch* | — | `else if ( v39 != 0 )` |
| — | — | *branch* | — | `for ( j = (void *)sub_57B3C0(v57, (int)v44); j != nullptr; j = (void *)sub_57B3E0(v57, (int)v44) )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( (*(_DWORD *)((*(int (__thiscall **)(_DWORD))(**(_DWORD **)(this + 884) + 92))(*(_DWORD *)(this + 884))` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `if ( dword_11B6A6C != 0 && v53 == 5 ) /* opt_idx_159=1 */ /* -> TRUE in TW (opt_idx_159 == 1) */` |
| — | — | *branch* | — | `if ( dword_11B6A6C != 0 /* opt_idx_159=1 */ /* -> TRUE in TW (opt_idx_159 == 1) */` |
| — | — | *branch* | — | `else if ( v53 == 7 )` |
| — | — | *branch* | — | `else if ( v53 != 2 && *(_DWORD *)(this + 912) == 5 )` |
| `9` | `+0x00` *(override)* | `int32` | `4` | `sub_C6F1A0(a2, &v43);` |
| `10` | `+0x04` *(override)* | `int32` | `4` | `sub_C6F1A0(a2, &v44);` |
| `11` | `+0x08` *(override)* | `int32` | `4` | `sub_C6F1A0(a2, &Src);` |
| — | — | *branch* | — | `for ( i = 0; i < Src; ++i )` |
| `12` | `rec_i+0x00` | `uint32` | `4` | `sub_C6F260(a2, &v38);` |
| `13` | `rec_i+0x04` | `int32` | `4` | `sub_C6F1A0(a2, &v53);` |
| — | — | *branch* | — | `if ( v53 == 1 )` |
| `14` | `rec_i+0x08` *(if==1)* | `int32` | `4` | `sub_C6F1A0(a2, &v42);` |
| `15` | `rec_i+0x0C` *(if==1)* | `int32` | `4` | `sub_C6F1A0(a2, &v34);` |
| `16` | `rec_i+0x10` *(if==1)* | `int32` | `4` | `sub_C6F1A0(a2, &v54);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v34 == 2 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v34 == 2 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v43 == 7 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v34 == 2 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v34 == 2 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v31 != 0 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `for ( j = (void *)sub_57B3C0(v48, (int)v35); j != nullptr; j = (void *)sub_57B3E0(v48, (int)v35) )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( *(_DWORD *)((*(int (__thiscall **)(_DWORD))(*(_DWORD *)*(this + 221) + 92))(*(this + 221)) + 4760) == 0` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v43 == 2 )` |
| — | — | *branch* | — | `else if ( *(this + 228) == 5 )` |
| `17` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v48);` |
| `18` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v49);` |
| `19` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &Src);` |
| — | — | *branch* | — | `for ( i = 0; i < Src; ++i )` |
| `20` | *(inactive)* | `uint32` | `4` | `sub_C6F260(a2, &v43);` |
| `21` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v59);` |
| — | — | *branch* | — | `if ( v59 == 1 )` |
| `22` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v47);` |
| `23` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v39);` |
| `24` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v60);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v48 == 5 \|\| v48 == 6 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v39 == 2 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v39 == 2 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v48 == 7 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v39 == 2 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v39 == 2 )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `for ( j = (void *)sub_57B3C0(v53, (int)v40); j != nullptr; j = (void *)sub_57B3E0(v53, (int)v40) )` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( *(_DWORD *)((*(int (__thiscall **)(_DWORD))(**((_DWORD **)this + 221) + 92))(*((_DWORD *)this + 221))` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `else if ( v48 == 2 )` |
| — | — | *branch* | — | `else if ( *((_DWORD *)this + 228) == 5 )` |



> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: `+0x00 int32 mode`, `+0x04 int32 subState`, `+0x08 uint32 actorCount`, followed at `+0x0C` by `actorCount` actor records (`20` B base `[uint32 id, int32 x4]` per actor; extended `32`-B tail when tournament/special mode branch is active).
---

### P2P `6602` (`0x19CA`) — HostMatchStartCountdown

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `16` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47220`):** `_DWORD *__thiscall sub_A47220(_DWORD *this)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v6, v4);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v6, v3);` |
| `3` | `+0x08` | `int32` | `4` | `sub_C6F780((int)v6, dword_11B6078);` |
| — | — | *branch* | — | `sub_C6F780((int)v6, dword_11B6078);` |
| `4` | `+0x0C` | `float32` | `4` | `sub_C6F880((int)v6, v5);` |
| *send* | — | — | — | `sub_A57890((_DWORD **)this, v6, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 376))(v33, a3);']`
  - **Full RX Decomposer Schema (`sub_A35060 @ 0x00A35060`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( *((_BYTE *)v26 + 864) != 0 )` |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F1A0(a2, &v48);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F1A0(a2, &v49);` |
| `3` | `+0x08` | `int32` | `4` | `sub_C6F1A0(a2, &v51);` |
| `4` | `+0x0C` | `float32` | `4` | `sub_C6F2C0(a2, &v53);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `for ( i = sub_57B3C0(v50, (int)v44); i != 0; i = sub_57B3E0(v50, (int)v44) )` |
| — | — | *branch* | — | `if ( dword_11B6A6C != 0 ) /* opt_idx_159=1 */ /* -> TRUE in TW (opt_idx_159 == 1) */` |
| — | — | *branch* | — | `if ( dword_11B69DC != 0 ) /* opt_idx_123=1 */` |
| — | — | *branch* | — | `else` |
| `5` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v21);` |
| `6` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v22);` |
| `7` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v24);` |
| `8` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v25);` |
| — | — | *branch* | — | `for ( i = result; i != 0; i = result )` |
| `9` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v20);` |
| `10` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v21);` |
| `11` | *(inactive)* | `int32` | `4` | `sub_C6F1A0(a2, &v23);` |
| `12` | *(inactive)* | `float32` | `4` | `sub_C6F2C0(a2, &v24);` |
| — | — | *branch* | — | `for ( i = result; i != 0; i = result )` |



> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: Fixed **`16` B** in both TX & RX (`+0x00 int32`, `+0x04 int32`, `+0x08 int32`, `+0x0C float32`; RX `if` branch reflects only the local `*((_BYTE *)v26 + 864)` guard before reading `+0x00`).
---

### P2P `6603` (`0x19CB`) — QuarterTipOff / BallSpawn

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `8` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47360`):** `_DWORD *__thiscall sub_A47360(int this, char a2, char a3, char a4, char a5)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v18, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v18, v15);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v18, 0);` |
| `4` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v18, v17);` |
| `5` | `+0x04` | `uint8` | `1` | `sub_C6F680((int)v18, 1);` |
| `6` | `+0x05` | `uint8` | `1` | `sub_C6F680((int)v18, v19);` |
| `7` | `+0x06` | `uint8` | `1` | `sub_C6F680((int)v18, a4);` |
| `8` | `+0x07` | `uint8` | `1` | `sub_C6F680((int)v18, a5);` |
| *send* | — | — | — | `sub_A57890((_DWORD **)this, v18, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 384))(v33, a3);']`
  - **Full RX Decomposer Schema (`sub_A35800 @ 0x00A35800`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( result == 0 )` |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v17);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v19);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v38);` |
| `4` | `+0x03` | `uint8` | `1` | `sub_C6F0E0(a2, &v39);` |
| `5` | `+0x04` | `uint8` | `1` | `sub_C6F0E0(a2, &v16);` |
| `6` | `+0x05` | `uint8` | `1` | `sub_C6F0E0(a2, &v18);` |
| `7` | `+0x06` | `uint8` | `1` | `sub_C6F0E0(a2, &v23);` |
| `8` | `+0x07` | `uint8` | `1` | `sub_C6F0E0(a2, &v36);` |
| — | — | *branch* | — | `else` |
| — | — | *branch* | — | `switch ( v23 + v19 )` |
| `9` | `+0x08` *(dual)* | `uint8` | `1` | `sub_C6F0E0(a2, &v6);` |
| `10` | `+0x09` *(dual)* | `uint8` | `1` | `sub_C6F0E0(a2, &v8);` |
| `11` | `+0x0A` *(dual)* | `uint8` | `1` | `sub_C6F0E0(a2, &v23);` |
| `12` | `+0x0B` *(dual)* | `uint8` | `1` | `sub_C6F0E0(a2, &v24);` |
| `13` | `+0x0C` *(dual)* | `uint8` | `1` | `sub_C6F0E0(a2, &v5);` |
| `14` | `+0x0D` *(dual)* | `uint8` | `1` | `sub_C6F0E0(a2, &v7);` |
| `15` | `+0x0E` *(dual)* | `uint8` | `1` | `sub_C6F0E0(a2, &v12);` |
| `16` | `+0x0F` *(dual)* | `uint8` | `1` | `sub_C6F0E0(a2, &v20);` |



> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: Fixed **`8` B** (`+0x00..+0x07` `8 × uint8`; RX reads either the first `8` B in standard 3v3 or `16` B in dual-court mode).
---

### P2P `6604` (`0x19CC`) — ScoreGoal / PointsAwarded

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `4` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A476A0`):** `_DWORD *__thiscall sub_A476A0(_DWORD **this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v4, a2);` |
| *send* | — | — | — | `sub_A57890(this, v4, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 388))(v33, a3);']`
  - **Full RX Decomposer Schema (`sub_A35DF0 @ 0x00A35DF0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( result == 0 )` |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F1A0(a2, &v11);` |
| — | — | *branch* | — | `switch ( v11 )` |
| — | — | *branch* | — | `if ( dword_11B6ABC != 0 ) /* opt_idx_179=1 */` |
| `2` | `+0x04` *(ext)* | `int32` | `4` | `sub_C6F1A0(a2, &v5);` |
| `3` | `+0x08` *(ext)* | `uint32` | `4` | `sub_C6F260(a2, &v7);` |
| `4` | `+0x0C` *(ext)* | `uint32` | `4` | `sub_C6F260(a2, &v6);` |



> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: Host TX (`0x00A476A0`) sends **`4` B** (`+0x00 int32 eventType`); when `eventType` hits the extended stats branch and `dword_11B6ABC == 1` (`opt_idx_179 == 1`), RX (`0x00A35DF0`) reads `+0x04 int32`, `+0x08 uint32`, `+0x0C uint32` (**`16` B**).
---

### P2P `6605` (`0x19CD`) — CheckBall / InboundSetup

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `4` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A477E0`):** `_DWORD *__thiscall sub_A477E0(_DWORD **this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v4, a2);` |
| *send* | — | — | — | `sub_A57890(this, v4, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 392))(v33, a3);']`
  - **Full RX Decomposer Schema (`sub_A361A0 @ 0x00A361A0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | — | *branch* | — | `if ( result == nullptr )` |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F1A0(a2, v6);` |
| — | — | *branch* | — | `else if ( v6[0] != 0 )` |
| — | — | *branch* | — | `else` |
| `2` | `+0x04` *(if==0)* | `int32` | `4` | `sub_C6F1A0(a2, &v5);` |
| — | — | *branch* | — | `else` |



> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: Host TX (`0x00A477E0`) sends **`4` B** (`+0x00 int32 stateCode`); when `stateCode == 0`, RX (`0x00A361A0`) reads an additional `+0x04 int32` (**`8` B**).
---

### P2P `6606` (`0x19CE`) — Violation_24SecShotClock

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A479D0`):** `_DWORD *__thiscall sub_A479D0(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 408))(v33, a3);']`

---

### P2P `6607` (`0x19CF`) — ClockSync / GameTimerTick

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `4` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47CA0`):** `_DWORD *__thiscall sub_A47CA0(_DWORD **this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v4, a2);` |
| *send* | — | — | — | `sub_A57890(this, v4, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 420))(v33, a3);']`
  - **Verified Symmetric RX Decomposer (`sub_A37120 @ 0x00A37120`):** `int32`

---

### P2P `6608` (`0x19D0`) — MatchEnd / RegulationFinish

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47DD0`):** `_DWORD *__thiscall sub_A47DD0(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A371B0((int)v33, (int)a3);']`

---

### P2P `6609` (`0x19D1`) — OvertimeStart

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47F10`):** `_DWORD *__thiscall sub_A47F10(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A37510((int)v33, (int)a3);']`

---

### P2P `6610` (`0x19D2`) — ReplayStart / HighlightSync

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `4` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47740`):** `_DWORD *__thiscall sub_A47740(_DWORD **this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v4, a2);` |
| *send* | — | — | — | `sub_A57890(this, v4, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A360C0((_DWORD **)v33, a3);']`
  - **Verified Symmetric RX Decomposer (`sub_A360C0 @ 0x00A360C0`):** `int32`

---

### P2P `6611` (`0x19D3`) — ReplaySkipVote

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `4` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47180`):** `_DWORD *__thiscall sub_A47180(_DWORD **this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v4, a2);` |
| *send* | — | — | — | `sub_A57890(this, v4, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 380))(v33, a3);']`
  - **Verified Symmetric RX Decomposer (`sub_A34AC0 @ 0x00A34AC0`):** `int32, [if ( dword_11B6A6C == 0 && *(_DWORD *)(this + 928) != 0 ) /* opt_idx_159=1 */]`

---

### P2P `6612` (`0x19D4`) — PossessionChange / OffenseTeamSet

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A37CD0`):** `_DWORD *__thiscall sub_A37CD0(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **Host TX Builder (`0x00A48700`):** `_DWORD *__thiscall sub_A48700(_DWORD **this, int a2)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 428))(v33, a3);']`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A48700((_DWORD **)dword_11B607C, (int)a1);']`

---

### P2P `6613` (`0x19D5`) — OutOfBounds

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A37DF0`):** `_DWORD *__thiscall sub_A37DF0(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A487A0((_DWORD **)dword_11B607C, (int)a1);']`

---

### P2P `6614` (`0x19D6`) — Violation_8SecHalfCourt

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47A60`):** `_DWORD *__thiscall sub_A47A60(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 416))(v33, a3);']`

---

### P2P `6615` (`0x19D7`) — Violation_5SecInbound

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47AF0`):** `_DWORD *__thiscall sub_A47AF0(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 412))(v33, a3);']`

---

### P2P `6616` (`0x19D8`) — HostForceBallReset (RX-Only)

- **Direction / Authority:** RX-Only  
- **Active TW Payload Length:** `8` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 400))(v33, a3);']`
  - **Full RX Decomposer Schema (`sub_A36680 @ 0x00A36680`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F1A0(a2, &Src);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F1A0(a2, &v9);` |
| — | — | *branch* | — | `else` |


---

### P2P `6617` (`0x19D9`) — JumpBallSetup

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `8` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47920`):** `_DWORD *__thiscall sub_A47920(_DWORD **this, int a2, int a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v5, a2);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v5, a3);` |
| *send* | — | — | — | `sub_A57890(this, v5, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 396))(v33, a3);']`
  - **Verified Symmetric RX Decomposer (`sub_A36280 @ 0x00A36280`):** `int32, int32, [else if ( Src == 0 )]`

---

### P2P `6618` (`0x19DA`) — Violation_Backcourt

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47C10`):** `_DWORD *__thiscall sub_A47C10(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A36E80(v33, (int)a3);']`

---

### P2P `6619` (`0x19DB`) — GoalCeremonyEnd / ReadyNextPlay

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `0` B *(Peer → Host)* / `4` B *(Host → All Peers)* *(excluding 5-byte inner `[sum, op, len]` header)*
  > **Corrected Pass 126 — defect 80.** This header line said a flat `0` B while the
  > `Host TX Builder (0x00A46070)` table **in the same section** already carried a
  > `4` B `uint32` row (`sub_C6F800((int)v4, a2);`), and the section's own RX schema
  > (`sub_A31C90` → `sub_C6F260(a1, &v2);`) reads `4` B back. The binary settles it:
  > `sub_A37C40` (peer arm) opens a composer session, writes **nothing**, and sends;
  > `sub_A46070` (host arm) opens the same session, writes one `uint32` via
  > `sub_C6F800`, and broadcasts. The `0` B figure is right for the peer arm only.
  > Machine-derived, not read off the table: `tools/pe-all-builders.py` reports
  > `machine [0, 4]` for this opcode and now fails on a volume arm it cannot
  > witness **or** a machine arm the volume does not state.
- **Peer/Game TX Builder (`0x00A37C40`):** `_DWORD *__thiscall sub_A37C40(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **Host TX Builder (`0x00A46070`):** `_DWORD *__thiscall sub_A46070(_DWORD **this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v4, a2);` |
| *send* | — | — | — | `sub_A57890(this, v4, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A31C90(a3);']`
  - **Full RX Decomposer Schema (`sub_A31C90 @ 0x00A31C90`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `return sub_C6F260(a1, &v2);` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A485D0(dword_11B607C, (int)a1);']`

---

### P2P `6620` (`0x19DC`) — PlayGroundTeamChangeMenuLock (`sub_981440` → `sub_A57FF0` → `sub_981F00`)

- **Direction / Authority:** Peer → Host → All PlayGround Peers *(PlayGround-Exclusive)*  
- **Active TW Payload Length:** `4` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **UI Caller (`0x00934870`, `CInterfaceLayer_GamePlayGround`):** `"button_teamchange"` calls `sub_981440(this, 1)` (`bTeamChangeOpen = 1`); `"button_teamchange_close"` / `"button_teamchange_cancel"` calls `sub_981440(this, 0)` (`bTeamChangeOpen = 0`).
- **Peer/Game TX Builder (`0x00981440`):** `_DWORD *__thiscall sub_981440(_DWORD **this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v4, a2); /* bTeamChangeOpen (1=Open, 0=Close/Cancel) */` |
| *send* | — | — | — | `sub_A1A8D0(this, v4, 1);` (Reliable (`1`)) |

- **Host RX & Broadcast Relay (`CLogicLayer_Host::P2P@0x00A4BE60` → `sub_A57FF0 @ 0x00A57FF0`):** Reads `+0x00 uint32 bTeamChangeOpen`, calls `sub_549CA0()` to reset court ball state, and broadcasts `4`-B `P2P 6620` to all PlayGround peers via `sub_A57890(this, v6, 1)`.
- **PlayGround Peer-RX Handler (`CLogicLayer_GamePlayGround::P2P@0x00979E30` `case 0x19DCu` → `sub_981F00 @ 0x00981F00`):** Reads `+0x00 uint32 bTeamChangeOpen` (`sub_C6F260(a2, &v5)`) and forwards `Command(37, &v5, 4)` (`vtable + 160`) to `CInterfaceLayer_GamePlayGround` (`Layer 60`).

---

### P2P `6621` (`0x19DD`) — PlayGroundLiveTeamRosterReassign (`S2C 6036` `sub_981580` → `sub_A58460` → `sub_981850`)

- **Direction / Authority:** PlayGround Host-Client → `CLogicLayer_Host` → All PlayGround Peers *(PlayGround-Exclusive)*  
- **Active TW Payload Length:** `48` B (`6 × 8` B fixed array, *excluding 5-byte inner `[sum, op, len]` header*)
- **Trigger (`0x00984A30`, `CLogicLayer_GamePlayGround` `S2C 6036` Override):** Upon receiving Primary TCP `S2C 6036` (live team-change approval), the PlayGround Host-Client packs all `6` court slots (`userId`, `teamSide`) via `sub_981580`.
- **Peer/Game TX Builder (`0x00981580`):** `_DWORD *__thiscall sub_981580(_DWORD **this, int a2, int a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| — | `+0x00..+0x2C` | *loop (`6×`)* | `48` | `for ( i = 0; i < 6; ++i )` (`8` B per slot `i = 0..5`) |
| `1` | `+8*i + 0x00` | `int32` | `4` | `sub_C6F780((int)v6, *(_DWORD *)(a2 + 4 * i)); /* slotUserId[i] (-1 if empty) */` |
| `2` | `+8*i + 0x04` | `int32` | `4` | `sub_C6F780((int)v6, *(_DWORD *)(a3 + 4 * i)); /* slotTeamSide[i] (0=Home, 1=Away) */` |
| *send* | — | — | — | `sub_A1A8D0(this, v6, 1);` (Reliable (`1`)) |

- **Host RX & Broadcast Relay (`CLogicLayer_Host::P2P@0x00A4BE60` → `sub_A58460 @ 0x00A58460`):** Reads `6 × {int32, int32}` (`48` B), broadcasts `48`-B `P2P 6621` to all PlayGround peers via `sub_A57890(this, v8, 1)`, and sets `dword_11B6084 = 5`.
- **PlayGround Peer-RX Handler (`CLogicLayer_GamePlayGround::P2P@0x00979E30` `case 0x19DDu` → `sub_981850 @ 0x00981850`):** Reads `6 × {int32 slotUserId[i], int32 slotTeamSide[i]}`, reassigns live 3v3 court actors without reloading the map, and invokes `Command(37, &v20, 4)` on `CInterfaceLayer_GamePlayGround` (`Layer 60`).

---

### P2P `6622` (`0x19DE`) — PlayGroundSpecialActionOrIdleReset (`sub_981670` → `sub_A58580` → `sub_9817C0`)

- **Direction / Authority:** Peer → Host → All PlayGround Peers *(PlayGround-Exclusive)*  
- **Active TW Payload Length:** `8` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Caller (`0x0097C4D0` `case 56`):** Invokes `sub_981670(this, 0)` on `CLogicLayer_GamePlayGround`.
- **Peer/Game TX Builder (`0x00981670`):** `_DWORD *__thiscall sub_981670(int this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v6, v4); /* actorUserId */` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v6, a2); /* actionOrResetParam */` |
| *send* | — | — | — | `sub_A1A8D0((_DWORD **)this, v6, 1);` (Reliable (`1`)) |

- **Host RX & Broadcast Relay (`CLogicLayer_Host::P2P@0x00A4BE60` → `sub_A58580 @ 0x00A58580`):** Reads `uint32 actorUserId + int32 actionOrResetParam`, resets host peer slot `+4 = 0`, sets `dword_11B65C0 = 2`, and broadcasts `8`-B `P2P 6622` via `sub_A57890(this, v9, 1)`.
- **PlayGround Peer-RX Handler (`CLogicLayer_GamePlayGround::P2P@0x00979E30` `case 0x19DEu` → `sub_9817C0 @ 0x009817C0`):** Reads `uint32 actorUserId` (`sub_C6F260`) + `int32 actionOrResetParam` (`sub_C6F1A0`) and updates the target `CRenderCharacter` via `sub_53F400(*(void **)(v4 + 40), v7)`.

---

### P2P `6623` (`0x19DF`) — LegacyStateAck (TX-Only)

- **Direction / Authority:** TX-Only  
- **Active TW Payload Length:** `8` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A388F0`):** `_DWORD *__thiscall sub_A388F0(_DWORD **this, unsigned __int8 a2, int a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v5, a3);` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v5, a2);` |
| *send* | — | — | — | `sub_A1A8D0(this, v5, 1);` (Reliable (`1`)) |


---

### P2P `6625` (`0x19E1`) — SceneCutSkip / IntroReady

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A37D60`):** `_DWORD *__thiscall sub_A37D60(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **Host TX Builder (`0x00A48660`):** `_DWORD *__thiscall sub_A48660(_DWORD **this, int a2)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 424))(v33, a3);']`
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A48660((_DWORD **)dword_11B607C, (int)a1);']`

---

### P2P `6627` (`0x19E3`) — PeerPause / SyncBarrierReq

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A15550`):** `_DWORD *__thiscall sub_A15550(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4CAA0(dword_11B607C, (int)a1);']`

---

### P2P `6628` (`0x19E4`) — PeerResume / SyncBarrierReady

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A155E0`):** `_DWORD *__thiscall sub_A155E0(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4CAD0(dword_11B607C, (int)a1);']`

---

### P2P `6629` (`0x19E5`) — HostResumeBroadcast

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A4A9B0`):** `void __thiscall sub_A4A9B0(int this, float a2)`
  - **Payload:** Empty (`0` bytes).
- **Host TX Builder (`0x00A4CAD0`):** `_DWORD *__thiscall sub_A4CAD0(int this, int a2)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A364C0((int)v33, (int)a3);']`

---

### P2P `6630` (`0x19E6`) — Violation_3SecPaint (m_b3SecViolation=1)

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47B80`):** `_DWORD *__thiscall sub_A47B80(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A36F70(v33, (int)a3);']`

---

### P2P `6631` (`0x19E7`) — ShotClockReset14or24

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `4` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47880`):** `_DWORD *__thiscall sub_A47880(_DWORD **this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F780((int)v4, a2);` |
| *send* | — | — | — | `sub_A57890(this, v4, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['(*(void (__thiscall **)(int *, char *))(*v33 + 404))(v33, a3);']`
  - **Verified Symmetric RX Decomposer (`sub_A367C0 @ 0x00A367C0`):** `[if ( result == nullptr )], int32, [else]`

---

### P2P `6632` (`0x19E8`) — PlayGroundDynamicJoinLoadBarrier (`sub_9814E0` → `sub_A58360` → `sub_981F70`)

- **Direction / Authority:** Peer → Host → All PlayGround Peers *(PlayGround-Exclusive)*  
- **Active TW Payload Length:** `4` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Caller (`0x00983E70`, `CLogicLayer_GamePlayGround` `S2C 8001` Override):** After spawning a dynamic drop-in character on court, every PlayGround peer calls `sub_9814E0(this, v35)`.
- **Peer/Game TX Builder (`0x009814E0`):** `_DWORD *__thiscall sub_9814E0(_DWORD **this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v4, a2); /* bHasAISubOrPeerParam */` |
| *send* | — | — | — | `sub_A1A8D0(this, v4, 1);` (Reliable (`1`)) |

- **Host Barrier Aggregator & Broadcast (`CLogicLayer_Host::P2P@0x00A4BE60` → `sub_A58360 @ 0x00A58360`):** Reads `+0x00 uint32 v5` and increments `++*(_DWORD *)(this + 228)`. Only when `*(_DWORD *)(this + 228) == dword_11B608C` (all expected PlayGround peers have reported ready) does it reset `*(this + 228) = 0` and broadcast `4`-B `P2P 6632` via `sub_A57890(this, v6, 1)`.
- **PlayGround Peer-RX Handler (`CLogicLayer_GamePlayGround::P2P@0x00979E30` `case 0x19E8u` → `sub_981F70 @ 0x00981F70`):** Reads `+0x00 uint32 v5` (`sub_C6F260(a2, &v5)`). If `sub_A38A50(this) != nullptr` (local client is the PlayGround Host-Client), it immediately chains **`P2P 6633` (`sub_9848B0(this, modeByte, (char *)(this + 1296))`)**.

---

### P2P `6633` (`0x19E9`) — PlayGroundAISubProfileSyncAndStartBarrier (`sub_9848B0` → `sub_A580D0` → `0x00979E30` `sub_932D70`)

- **Direction / Authority:** PlayGround Host-Client → `CLogicLayer_Host` → All PlayGround Peers *(PlayGround-Exclusive, Asymmetric Bidirectional Payload)*  
- **Active TW Payload Length:** **`2` B** (`a2 != 1`) / **`19` B** (`a2 == 1`) *(Host-Client → `CLogicLayer_Host`)*; **`0` B** *(`CLogicLayer_Host` → All PlayGround Peers)* *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host-Client TX Builder (`0x009848B0`, triggered by `P2P 6632` RX `0x00981F70`):** `_DWORD *__thiscall sub_9848B0(_DWORD **this, char a2, char *a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v5, a2); /* mode (1=SpawnAISubWithProfile, 0=NoAISub) */` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v5, a3[20]); /* slotIndex */` |
| — | — | *branch* | — | `if ( a2 == 1 )` |
| `3` | `+0x02` | `char[15]` | `15` | `sub_C6F530((int)v5, a3 + 1, 0xFu); /* gameID[15] */` |
| `4` | `+0x11` | `uint8` | `1` | `sub_C6F680((int)v5, a3[24]); /* positionCode */` |
| `5` | `+0x12` | `uint8` | `1` | `sub_C6F680((int)v5, a3[16]); /* teamOrGrade */` |
| *send* | — | — | — | `sub_A1A8D0(this, v5, 1);` (Reliable (`1`)) |

- **Host RX & `0`-Byte Barrier Broadcast (`CLogicLayer_Host::P2P@0x00A4BE60` → `sub_A580D0 @ 0x00A580D0`):**
  1. Decomposes the `2` B / `19` B payload (`uint8 mode`, `uint8 slotIndex`, and when `mode == 1`: `char gameID[15]`, `uint8 positionCode`, `uint8 teamOrGrade`), instantiating the AI/sub host actor in `this + 8` via `sub_A5ABF0` and setting `dword_11B6084 = 5`.
  2. Initializes `CPacketComposer v14(6633)` with **zero payload writes (`0` B)** and broadcasts `P2P 6633` (`0` B) to all PlayGround peers via `sub_A57890(this, v14, 1)`.
- **PlayGround Peer-RX Handler (`CLogicLayer_GamePlayGround::P2P@0x00979E30` `case 0x19E9u`):** Consumes the **`0`-byte** Host → Peer `P2P 6633` barrier signal and invokes `sub_932D70(GetInterfaceLayer(60), 0)` on `CInterfaceLayer_GamePlayGround` to unlock the active PlayGround court UI.

---

### P2P `6640` (`0x19F0`) — TriggerPeerNetQualityReport (`sub_A47D40` → `sub_A37200` → `TCP C2S 8499`)

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A47D40`):** `_DWORD *__thiscall sub_A47D40(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A37200((int)v33, (int)a3);']`


> **Cross-Transport Trigger (`TW 2013-04-16`)**: Receiving `P2P 6640` (`0` B) in `sub_A37200` (`0x00A37200`) causes each non-observer peer (`dword_11B6800 == 1`) to transmit **`TCP C2S 8499` (`43` B)** (and optional `TCP C2S 32118` relay) to the Game Server with P2P RTT/loss metrics.
---

### P2P `6660` (`0x1A04`) — ForfeitRequest

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A15430`):** `_DWORD *__thiscall sub_A15430(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4C9B0(dword_11B607C, (int)a1);']`

---

### P2P `6661` (`0x1A05`) — HostForfeitBroadcast

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A4C9B0`):** `_DWORD *__thiscall sub_A4C9B0(int this, int a2)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A29E20((_DWORD **)v33, (int)a3);']`

---

### P2P `6662` (`0x1A06`) — DebugOrPracticeSignal (TX-Only)

- **Direction / Authority:** TX-Only  
- **Active TW Payload Length:** `0` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A152F0`):** `_DWORD *__thiscall sub_A152F0(_DWORD **this)`
  - **Payload:** Empty (`0` bytes).

---

### P2P `6702` (`0x1A2E`) — HostScoreStateVerifyReq

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `8` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A37650`):** `_DWORD *__thiscall sub_A37650(int this, char a2, char a3, int a4)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v7, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v7, a3);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v7, v8);` |
| `4` | `+0x03` | `uint8` | `1` | `sub_C6F680((int)v7, v9);` |
| `5` | `+0x04` | `int32` | `4` | `sub_C6F780((int)v7, a4);` |
| *send* | — | — | — | `sub_A1A8D0((_DWORD **)this, v7, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A481F0(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A481F0 @ 0x00A481F0`):** `[if ( dword_11B65C0 != 2 \|\| *(_BYTE *)(this + 101) != 0 )], uint8, uint8, uint8, uint8, int32, [if ( dword_11B6084 != 1 )], [else], [else if ( *(_DWORD *)((*(int (__thiscall **)(_DWORD))(**(_DWORD **)(this + 80) + 92))(*(_DWORD *)(this + 80))], [else], [else], [else]`

---

### P2P `6703` (`0x1A2F`) — GoalBlockOrGoalReqContest

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `2` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A37780`):** `_DWORD *__thiscall sub_A37780(_DWORD **this, char a2, char a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v5, a2);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v5, a3);` |
| *send* | — | — | — | `sub_A1A8D0(this, v5, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A47FA0(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A47FA0 @ 0x00A47FA0`):** `uint8, uint8, [else]`

---

### P2P `6704` (`0x1A30`) — PeerStatSnapshotReport

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `3` B or `22` B *(excluding 5-byte inner `[sum, op, len]` header)* — the `22` B form adds `u32` + `char[15]`, see §4.0.2
- **Peer/Game TX Builder (`0x00A378D0`):** `char *__thiscall sub_A378D0(int this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v9, *v6);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v9, *((_BYTE *)v8 + 20));` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v9, *((_BYTE *)v8 + 16));` |
| — | — | *branch* | — | `if ( *(_BYTE *)(this + 878) != 0 )` |
| `4` | `+0x03` *(if!=0)* | `int32` | `4` | `sub_C6F780((int)v9, v8[172]);` |
| `5` | `+0x07` *(if!=0)* | `char[15]` | `15` | `sub_C6F530((int)v9, (char *)v8 + 1, 0xFu);` |
| *send* | — | — | — | `sub_A1A8D0((_DWORD **)this, v9, 1);` (Reliable (`1`)) |

- **Peer/Game TX Builder (`0x00A37AD0`):** `_DWORD *__thiscall sub_A37AD0(_DWORD **this, int a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v8, v5);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F680((int)v8, *((_BYTE *)v7 + 20));` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F680((int)v8, *((_BYTE *)v7 + 16));` |
| `4` | `+0x03` | `int32` | `4` | `sub_C6F780((int)v8, v7[172]);` |
| `5` | `+0x07` | `char[15]` | `15` | `sub_C6F530((int)v8, (char *)v7 + 1, 0xFu);` |
| *send* | — | — | — | `sub_A1A8D0(this, (unsigned __int16 *)v8, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A480B0(dword_11B607C, a1);']`
  - **Full RX Decomposer Schema (`sub_A480B0 @ 0x00A480B0`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F0E0(a2, &v3);` |
| `2` | `+0x01` | `uint8` | `1` | `sub_C6F0E0(a2, &v5);` |
| `3` | `+0x02` | `uint8` | `1` | `sub_C6F0E0(a2, &v4);` |
| — | — | *branch* | — | `if ( ++*(_DWORD *)(this + 228) == dword_11B608C )` |



> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: `+0x00..+0x02` `3 × uint8` (`3` B when `*(uint8*)(this+878) == 0`), or **`22` B** (`+0x03 int32`, `+0x07 char[15]`) in `0x00A37AD0` / when `*(uint8*)(this+878) != 0`.
---

### P2P `6705` (`0x1A31`) — PreStartGuardNotice

- **Direction / Authority:** Peer → Host  
- **Active TW Payload Length:** `1` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A37830`):** `_DWORD *__thiscall sub_A37830(_DWORD **this, char a2)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v4, a2);` |
| *send* | — | — | — | `sub_A1A8D0(this, v4, 1);` (Reliable (`1`)) |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A48180(dword_11B607C, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A48180 @ 0x00A48180`):** `uint8`

---

### P2P `6706` (`0x1A32`) — HostSyncTokenA (RX-Only)

- **Direction / Authority:** RX-Only  
- **Active TW Payload Length:** `4` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_C6F260(a3, &v90);']`
  - **Full RX Decomposer Schema (`inline`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F260(a3, &v90);` |


---

### P2P `6707` (`0x1A33`) — HostSyncTokenB (RX-Only)

- **Direction / Authority:** RX-Only  
- **Active TW Payload Length:** `4 + 104·N` B *(excluding 5-byte inner `[sum, op, len]` header)* — see §4.0.2
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A31A50((_DWORD **)v33, a3);']`
  - **Full RX Decomposer Schema (`sub_A31A50 @ 0x00A31A50`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F1A0(a2, &v7);` |
| — | — | *branch* | — | `for ( i = 0; ; ++i )` |
| — | — | *branch* | — | `if ( i >= v7 )` |
| `2` | `+0x04+104*i+0x00` | `uint32` | `4` | `sub_C6F260(a2, &v5);` |
| `3` | `+0x04+104*i+0x04` | `int32` | `4` | `sub_C6F1A0(a2, &v8);` |
| `4` | `+0x04+104*i+0x08` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 840));` |
| `5` | `+0x04+104*i+0x0C` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 844));` |
| `6` | `+0x04+104*i+0x10` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 848));` |
| `7` | `+0x04+104*i+0x14` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 888));` |
| `8` | `+0x04+104*i+0x18` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 892));` |
| `9` | `+0x04+104*i+0x1C` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 896));` |
| `10` | `+0x04+104*i+0x20` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 852));` |
| `11` | `+0x04+104*i+0x24` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 856));` |
| `12` | `+0x04+104*i+0x28` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 860));` |
| `13` | `+0x04+104*i+0x2C` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 900));` |
| `14` | `+0x04+104*i+0x30` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 904));` |
| `15` | `+0x04+104*i+0x34` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 908));` |
| `16` | `+0x04+104*i+0x38` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 864));` |
| `17` | `+0x04+104*i+0x3C` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 868));` |
| `18` | `+0x04+104*i+0x40` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 872));` |
| `19` | `+0x04+104*i+0x44` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 912));` |
| `20` | `+0x04+104*i+0x48` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 916));` |
| `21` | `+0x04+104*i+0x4C` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 920));` |
| `22` | `+0x04+104*i+0x50` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 876));` |
| `23` | `+0x04+104*i+0x54` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 880));` |
| `24` | `+0x04+104*i+0x58` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 884));` |
| `25` | `+0x04+104*i+0x5C` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 924));` |
| `26` | `+0x04+104*i+0x60` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 928));` |
| `27` | `+0x04+104*i+0x64` | `float32` | `4` | `sub_C6F2C0(a2, (_DWORD *)(v3 + 932));` |



> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: `+0x00 int32 actorCount`, followed at `+0x04 + 104 * i` (`0 <= i < actorCount`) by `104`-byte (`0x68` B) actor physics/transform records (`uint32 + int32 + 24 × float32`; **total `4 + 104 * actorCount` B**).
---

### P2P `6708` (`0x1A34`) — FullMatchStateSnapshot (LateJoin / Observer)

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `0` B (Req) / `102 + 48·N` B (Snapshot; `110 + 48·N` with the `dword_11B6A6C` TW tail) *(excluding 5-byte inner `[sum, op, len]` header)* — see §4.0.2
- **Peer/Game TX Builder (`0x00A15760`):** `void __userpurge CLogicLayer_Game::sub_A15760(int a1@<ecx>, int a2@<edi>, float a3)`
  - **Payload:** Empty (`0` bytes).
- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['sub_A3A220((int)v33, a3);']`
  - **Full RX Decomposer Schema (`sub_A3A220 @ 0x00A3A220`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `int32` | `4` | `sub_C6F1A0(a2, (_DWORD *)(this + 752));` |
| `2` | `+0x04` | `int32` | `4` | `sub_C6F1A0(a2, (_DWORD *)(this + 756));` |
| `3` | `+0x08` | `uint8` | `1` | `sub_C6F0E0(a2, &v22);` |
| `4` | `+0x09` | `uint8` | `1` | `sub_C6F0E0(a2, &v41);` |
| `5` | `+0x0A` | `uint32` | `4` | `sub_C6F260(a2, &v23);` |
| `6` | `+0x0E` | `uint32` | `4` | `sub_C6F260(a2, &v53);` |
| `7` | `+0x12` | `float32` | `4` | `sub_C6F2C0(a2, &v24);` |
| `8` | `+0x16` | `float32` | `4` | `sub_C6F2C0(a2, &v25);` |
| `9` | `+0x1A` | `float32` | `4` | `sub_C6F2C0(a2, &v26);` |
| `10` | `+0x1E` | `float32` | `4` | `sub_C6F2C0(a2, &v42);` |
| `11` | `+0x22` | `float32` | `4` | `sub_C6F2C0(a2, &v43);` |
| `12` | `+0x26` | `float32` | `4` | `sub_C6F2C0(a2, &v44);` |
| `13` | `+0x2A` | `float32` | `4` | `sub_C6F2C0(a2, &v30);` |
| `14` | `+0x2E` | `float32` | `4` | `sub_C6F2C0(a2, &v31);` |
| `15` | `+0x32` | `float32` | `4` | `sub_C6F2C0(a2, &v32);` |
| `16` | `+0x36` | `float32` | `4` | `sub_C6F2C0(a2, &v33);` |
| `17` | `+0x3A` | `float32` | `4` | `sub_C6F2C0(a2, &v34);` |
| `18` | `+0x3E` | `float32` | `4` | `sub_C6F2C0(a2, v35);` |
| `19` | `+0x42` | `float32` | `4` | `sub_C6F2C0(a2, &v46);` |
| `20` | `+0x46` | `float32` | `4` | `sub_C6F2C0(a2, &v47);` |
| `21` | `+0x4A` | `float32` | `4` | `sub_C6F2C0(a2, &v48);` |
| `22` | `+0x4E` | `float32` | `4` | `sub_C6F2C0(a2, &v54);` |
| `23` | `+0x52` | `float32` | `4` | `sub_C6F2C0(a2, &v49);` |
| `24` | `+0x56` | `int32` | `4` | `sub_C6F1A0(a2, &v51);` |
| `25` | `+0x5A` | `int32` | `4` | `sub_C6F1A0(a2, &v55);` |
| `26` | `+0x5E` | `int32` | `4` | `sub_C6F1A0(a2, &v18);` |
| `27` | `+0x62` | `int32` | `4` | `sub_C6F1A0(a2, &v50);` |
| — | — | *branch* | — | `for ( i = 0; i < v50; ++i )` |
| `28` | `+0x66+48*i+0x00` | `uint32` | `4` | `sub_C6F260(a2, &v57);` |
| `29` | `+0x66+48*i+0x04` | `float32` | `4` | `sub_C6F2C0(a2, &v27);` |
| `30` | `+0x66+48*i+0x08` | `float32` | `4` | `sub_C6F2C0(a2, &v28);` |
| `31` | `+0x66+48*i+0x0C` | `float32` | `4` | `sub_C6F2C0(a2, &v29);` |
| `32` | `+0x66+48*i+0x10` | `float32` | `4` | `sub_C6F2C0(a2, &v37);` |
| `33` | `+0x66+48*i+0x14` | `float32` | `4` | `sub_C6F2C0(a2, &v38);` |
| `34` | `+0x66+48*i+0x18` | `float32` | `4` | `sub_C6F2C0(a2, &v39);` |
| `35` | `+0x66+48*i+0x1C` | `int32` | `4` | `sub_C6F1A0(a2, &v40);` |
| `36` | `+0x66+48*i+0x20` | `int32` | `4` | `sub_C6F1A0(a2, &v56);` |
| `37` | `+0x66+48*i+0x24` | `int32` | `4` | `sub_C6F1A0(a2, &v59);` |
| `38` | `+0x66+48*i+0x28` | `uint32` | `4` | `sub_C6F260(a2, &v58);` |
| `39` | `+0x66+48*i+0x2C` | `float32` | `4` | `sub_C6F2C0(a2, &v36);` |
| — | — | *branch* | — | `if ( dword_11B6A6C != 0 ) /* opt_idx_159=1 */ /* -> TRUE in TW (opt_idx_159 == 1) */` |
| `40` | `+0x66+48*N+0x00` | `uint32` | `4` | `sub_C6F260(a2, (_DWORD *)(this + 844));` |
| `41` | `+0x66+48*N+0x04` | `uint32` | `4` | `sub_C6F260(a2, (_DWORD *)(this + 848));` |
| — | — | *branch* | — | `else if ( *(_DWORD *)(*(_DWORD *)(this + 136) + 1272) == 1 )` |



> **Resolved Exact Wire Offsets (`TW 2013-04-16`)**: Fixed `102`-byte (`0x66` B, `+0x00..+0x65`) match/score/ball header ending with `+0x62 int32 actorCount` (`v50`), followed at `+0x66 + 48 * i` (`0 <= i < actorCount`) by `48`-byte (`0x30` B) actor state records (`uint32 + 6×float32 + 3×int32 + uint32 + float32`) and a trailing `8`-byte (`2 × uint32`) clock footer at `+0x66 + 48 * actorCount` (**total `110 + 48 * actorCount` B**).
---

### P2P `20005` (`0x4E25`) — Ping RTT Probe (`4` B timer echo / `8` B ping with echoed stamp)

- **Direction / Authority:** Peer → Host → All Peers  
- **Active TW Payload Length:** `4` B (Ping) / `8` B (Pong) *(excluding 5-byte inner `[sum, op, len]` header)*
- **Peer/Game TX Builder (`0x00A15760`):** `void __userpurge CLogicLayer_Game::sub_A15760(int a1@<ecx>, int a2@<edi>, float a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v79, TickCount);` |
| *send* | — | — | — | `sub_A1A8D0((_DWORD **)a1, (unsigned __int16 *)v79, 1);` (Reliable (`1`)) |

- **Host TX Builder (`0x00A4CDC0`):** `_DWORD *__thiscall sub_A4CDC0(int *this, int a2, _DWORD *a3)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)v7, v6);` |
| `2` | `+0x04` | `uint32` | `4` | `sub_C6F800((int)v7, v5);` |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['eq: else if ( v32 == 20005 ) \| sub_A27E80(v33, a3); \| else']`
  - **Full RX Decomposer Schema (`sub_A27E80 @ 0x00A27E80`):**

| Seq | TW Offset | Wire Type | Size | Decomposer Read Call & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F260(a2, this + 314);` |
| `2` | `+0x04` | `uint32` | `4` | `sub_C6F260(a2, &v4);` |
| — | — | *branch* | — | `else` |

- **RX Dispatcher (`CLogicLayer_Host::P2P@0x00A4BE60`):** `-> ['sub_A4CDC0((int *)dword_11B607C, (int)va, a1);']`
  - **Verified Symmetric RX Decomposer (`sub_A4CDC0 @ 0x00A4CDC0`):** `uint32`

---

### P2P `20006` (`0x4E26`) — Pong Echo (the same `CPacketComposer` re-stamped by `sub_A57A80`, `12` B)

- **Direction / Authority:** Host → All Peers  
- **Active TW Payload Length:** `12` B *(excluding 5-byte inner `[sum, op, len]` header)*
- **Host TX Builder (`0x00A57A80`):** `void __thiscall sub_A57A80(int *this, int a2, unsigned __int16 *a3, int a4, unsigned __int8 a5)`

| Seq | TW Offset | Wire Type | Size | Field / Source Expression & TW Branch Note |
| :---: | :---: | :--- | :---: | :--- |
| `1` | `+0x00` | `uint32` | `4` | `sub_C6F800((int)a3, a4);` |
| `2` | `+0x04` | `uint32` | `4` | `sub_C6F800((int)a3, *(this + 41));` |
| `3` | `+0x08` | `uint32` | `4` | `sub_C6F800((int)a3, *(this + 42));` |
| *send* | — | — | — | `sub_AEEF20((int)v6, a2, v8, v10, a5);` (Unreliable/Direct) |

- **RX Dispatcher (`CLogicLayer_Game::P2P@0x00A25300`):** `-> ['eq: if ( v32 == 20006 ) \| sub_A27F70(v33, a3); \| else if ( v32 == 20005 )']`
  - **Verified Symmetric RX Decomposer (`sub_A27F70 @ 0x00A27F70`):** `uint32, uint32, uint32`

> **Identity correction (Pass 17).** `20006` is **not** a `CReliablePacketQueue` acknowledgement. `sub_A57A80` (`0x00A57A80`) sends the caller's frame, then calls `sub_C6F4C0(a3)` (rewind the composer cursor), `sub_C6F480(a3, 20006)` (re-stamp the opcode) and re-fills it with `[u32 counter][u32 this[41]][u32 GetTickCount()]` before `sub_AEEF20` sends the second datagram. The reliable delivery/ACK bookkeeping lives in `0x00A31730`–`0x00A31C90` (Vol 1 §3.3) and is a different mechanism; `20006` is a plain echo that happens to travel on the same socket.

---

## 5. `CLogicLayer_Host` Authoritative Fan-Out: Exact Dispatch Skeleton

### 5.1 Byte-Level Entry Prologue (`0x00A4BE60`)

The host star-hub is a **variadic C function**, not a `__thiscall` member — it is registered as the `IFSP2PNetEventHandler` vtable slot `+0x04` (`0x010B0A18`) and reached from `0x00A58E70` when the RakNet/ENet callback id is `6`:

```c
void sub_A4BE60(_DWORD *a1, ...)          // a1 = raw packet buffer
{
  _BYTE v1[16];  int v2;  va_list va;
  va_start(va, a1);
  if ( dword_11B607C != 0 ) {              // host layer may not exist (practice/solo)
    *(_DWORD *)(dword_11B607C + 164) = GetTickCount();   // +0xA4 = last-RX tick
    v2 = (unsigned __int16)sub_C6EFF0((int)a1);           // +0x01 uint16 opcode extract
    sub_C6F3B0((int)a1, v1);                             // 16-byte sender endpoint → v1
    switch ( v2 ) { case 1000: sub_A4E430(...); ... }
  }
}
```

Three invariants follow directly from the decompiled prologue and apply to **all `72` cases**:

1. **`+0xA4` (`dword_11B607C + 164`) is stamped before any handler runs.** This is the sole liveness clock for host-idle detection; a malformed packet whose opcode matches a case still refreshes it, so a griefer cannot time out the host by sending junk that reaches this function.
2. **The opcode is re-read from the raw buffer (`sub_C6EFF0`), not taken from a dispatcher argument.** The inner `5`-byte framing `[uint8 checksum][uint16 opcode][uint16 payloadLen]` (Volume 1 §3.2) is therefore authoritative even if the outer UDP/packet wrapper claimed a different id.
3. **The sender endpoint (`sub_C6F3B0`, `16` B: `char ip[16]`-shaped token) is captured into a stack local before dispatch**, so every case receives the *pre-dispatch* peer identity. Handlers never re-parse the endpoint themselves — an emulator that mutates the buffer mid-dispatch does not affect attribution.

### 5.2 Verified Per-Opcode Handler Table (`switch` targets, `1000`–`1026`)

| P2P Opcode | Host Handler VA | Role |
| :---: | :--- | :--- |
| `1000` | `0x00A4E430` | Peer join / login handshake |
| `1001` | `0x00A4E620` | Character state broadcast (`3 × float16`) |
| `1003` | `0x00A4ECB0` | Character action / animation transition |
| `1004` | `0x00A4F3E0` | Shot-attempt preamble |
| `1007` | `0x00A4F950` | Pass request |
| `1008` | `0x00A50180` | Pass/catch resolution |
| `1009` | `0x00A50C40` | Shot attempt (advisory, host re-simulates) |
| `1011` | `0x00A512D0` | Dribble / hand-change |
| `1012` | `0x00A52810` | Collision / body-check |
| `1013` | `0x00A56980` | Steal attempt |
| `1015` | `0x00A57590` | Block attempt |
| `1016` | `0x00A55C20` | Rebound contest |
| `1017` | `0x00A56210` | Rebound grab |
| `1018` | `0x00A51AC0` | Multi-entity transform batch (`9 × float16`) |
| `1019` | `0x00A52CC0` | **Shot result — authoritative basket verdict** |
| `1020` | `0x00A52FA0` | Alley-oop / tip-in |
| `1021` | `0x00A556D0` | Ball-state sync (`5 × float16`) |
| `1022` | `0x00A53220` | Ball ownership change |
| `1023` | `0x00A534A0` | Score update |
| `1024` | `0x00A536E0` | Quarter / clock update |
| `1025` | `0x00A53B60` | Foul / violation report |
| `1026` | `0x00A54090` | Skill activation (paired with the `skillshop.txt` `(Kind, SkillNo)` space) |

All `22` handler VAs above are **direct `switch` case targets inside `0x00A4BE60`** and are the only entry points by which the host mutates authoritative match state.

### 5.3 Authoritative Verdict Chain (`1009` → `1019` → `1023`)

`P2P 1019` is the **only** authoritative basket verdict in the protocol:

1. A peer's `1009` (`sub_A50C40`) is treated as a *request*; the host re-evaluates the trajectory with `CSimulator` using the sender's origin, facing angle and shot-type index from the packet — **not** its own render state.
2. The host emits `1019` (`sub_A52CC0`) carrying `(made, rimBounceCount, finState)` to every peer.
3. On a made basket the host additionally emits `1023` (`sub_A534A0`) so score deltas cannot be masked by motion traffic.
4. A peer whose local simulation diverges silently re-seeks its ball entity to the host's `<fin>` position at the frame stamped by `1019`; there is **no** client-side rollback/re-simulation path.

A client that fabricates `1019` locally is immediately desynced by the next host `1023`, which is why `1019` is *never* composed by a non-host client (Volume 8 §3 RX-only set is disjoint from the host-only TX set).

### 5.4 Replay Capture Tap Point (`.rep` writer `/ `0x00A012D0`)

The `.rep` writer records the **consumed** opcode stream, not the transmitted one:

- Frame record (`0x00A022C0`): `[uint16 p2pOpcode][uint32 len][uint32 deltaMs][len bytes]` where **`len = payloadLen + 5`** and the blob is a byte-identical `CPacketComposer` frame (checksum + opcode + len + payload). A replay player can feed each record straight into `CPacketDecomposer::sub_C6EF10` without re-framing; the stored `uint16` is redundant with `blob[1..2]`.
- Recording is suppressed when `dword_11B69A8 == 0` (`m_ReplaySave`), when `sub_A01000(dword_11B5ED8) != 1` (recorder state), or when `CInfoSys + 6744` is `1` (`bIsReplayPlayback`) — so **playback never re-records**.
- `deltaMs` is `GetTickCount() - recorder[+0x131]`, i.e. **milliseconds since session start**, not since the previous frame. Subtract consecutive values to recover frame spacing; a stalled queue keeps the absolute timeline rather than collapsing into one large delta.
- Full byte-level layout and the header containers: **Volume 9 §12**. There is **no** standalone roster block — a `.rep` is a `1.1f` header (whose container A holds the `138` B per-player records, filled from the `S2C 6025` roster at match start) followed directly by frames; see Vol 9 §12.2.1.
- **Header fields feed the replay UI directly:** `stageId` selects the `stage*.pak` court (Vol 9 §6.5-C), and the two group slots (sourced from `S2C 6026`, the 3D plaza sync — not match timing) decide which side each character spawns on. There is no duration field: the playback clock is rebuilt from the per-frame `GetTickCount` stamps (Vol 9 §12.2.1). A `.rep` with `stageId` outside `1..20` cannot be rendered.
- **A `.rep` is a self-contained wire trace, not a game-state snapshot.** It replays by feeding frames back through the normal `P2P` decompress/dispatch path, so a replay viewer needs the *same* `CLogicLayer_*` implementation as the game (§4.0) and nothing from the server.
- Because the tap is post-dispatch, a match host records **both** peer-originated `1009` and its own `1019`/`1023`; a `.rep` file is fully self-contained and replays without the original network.

---


---

## 6. DreamAI Lua VM: `CDreamAI` Lifecycle, `.lub` Script Selection, & the Local Host Side-Channel

The AI opponents and practice/tutorial actors in `TW 2013-04-16` are **not** C++ behaviours — they are **Lua scripts compiled to `.lub`** (`luac` bytecode, packed into the `*.pak` VFS) and executed by an embedded **Lua 5.1 + `luabind` 0.9** VM wrapped in `DreamAI::CDreamAI`. This VM never touches the wire: it drives the *local* actor objects that the P2P layer then reports through `P2P 1200` (§4, `AI / BotStateSync`) and the standard `1001/1003/1018` motion traffic.

### 6.1 `CDreamAI` Object Layout (`0x00CB4F10` ctor, `0x00CB50A0` dtor) & Plugin Registry

`CDreamAI` is `0x2A8` (`680`) bytes, `CSingleton<CDreamAI>` with vtable `0x010C54EC`, and registers itself into a **global 100-slot plugin table** at construction:

```c
// 0x00CB4F10 — DreamAI::CDreamAI::CDreamAI
sub_CB5860(this + 1);                                    // binds dword_11B5354 = this - 4 (singleton slot)
*this = &DreamAI::CDreamAI::vftable;
*(this + 2) = new(0x24) DreamAI::CDAIAdaptor;            // +0x08  luabind class-binding adapter
*(this + 3) = new(0x04) DreamAI::CDAIPCSelector;         // +0x0C  decision-selector (Attack/Offence/Defence)
*(this + 4) = new(0x10) DreamAI::CDAIAgentManager;       // +0x10  agent registry
*(this + 5) = new(0x6814) DreamAI::CScriptManager;       // +0x14  script host (0x6814 = 26,644 B state)
*((BYTE*)this + 4) = 0;                                  // +0x04  "started" flag
for (i = 0; i < 100; ++i) *(this + i + 6) = 0;           // +0x18  plug-in slot array (100 × 4 B)
```

| Offset | Size | Field | Notes |
| :---: | :---: | :--- | :--- |
| `+0x00` | `4` | vftable | `0x010C54EC` |
| `+0x04` | `4` | *(singleton back-pointer, set by `sub_CB5860`)* | `dword_11B5354 = this - 4`; cleared by `sub_CB58B0` on dtor |
| `+0x04` (byte) | `1` | `started` | `1` after successful `sub_CB51D0` boot; checked by `unknown_libname_914` (`0x00CB56D0`) |
| `+0x08` | `4` | `CDAIAdaptor *` | |
| `+0x0C` | `4` | `CDAIPCSelector *` | |
| `+0x10` | `4` | `CDAIAgentManager *` | |
| `+0x14` | `4` | `CScriptManager *` (`0x6814` B) | owns the `lua_State` and the `DFileGPack`-backed loader |
| `+0x18` | `400` | `CPlugIn *plugins[100]` | **global registry mirrors this array** |
| `+0x1A8` (`424`) | `≤256` | `char name[256]` | set by `sub_CB5440`; always `"FreeStyle"` in TW |

**Plugin registry (process-global, not per-VM):** `sub_CB5980` pushes each `CPlugIn` into `dword_11FBD38[100]` with count `dword_11FBEC8`; `sub_CB5B00(i)` reads slot `i`, `sub_CB5830()` returns the count, `sub_CB5A30(name)` scans all registered plugins by `vtable+20` name (`strcmp`), and `sub_CB59B0` returns the *next* plugin after a given one (ring). This is how the C++ side (e.g. `CLogicLayer_GamePractice`) reaches a named AI plug-in without holding a pointer.

### 6.2 Boot Sequence (`sub_CB51D0` @ `0x00CB51D0`)

```c
_BYTE *__thiscall sub_CB51D0(int this, char a2, int a3, char *FileName)  // a2 = bRunMain, a3 = CLogicLayer_Game*
{
  if (unknown_libname_914(this) != 0) return this;   // already started
  sub_CB56F0(this, a2);                              // +0x05 = bRunMain
  sub_CB7800(*(this + 8), this, a3);                 // CDAIAdaptor::Attach(this, layer)
  unknown_libname_959();                             // CDAIPCSelector::Reset (no-arg)
  sub_CB95C0(*(this + 16), this);                    // CDAIAgentManager::BindVm(this)
  sub_CB8910(*(this + 20), FileName);                // CScriptManager::Boot(FileName)   <-- Lua VM
  sub_CB5490(this);                                  // instantiate every registered CPlugIn
  sub_CB9FA0((int)&unk_11FBCD0);                     // global engine bind
  return sub_CB56B0(this, 1);                        // started = 1
}
```

`sub_CB5260` (`0x00CB5260`) is the exact teardown: `started=0` → `CDAIAdaptor::Detach` → `CDAIPCSelector::~` → `CScriptManager::~` → `sub_CB5560(this, 0)`.

### 6.3 `CScriptManager::Boot` (`0x00CB8910`) — Lua State Creation & Chunk Execution

```c
FILE *__thiscall sub_CB8910(int this, char *FileName)
{
  dword_11FBCC0 = sub_410AA0();          // lua_open()  → lua_State*  (single global, NOT per-VM)
  sub_CB8F80();                          // luaL_openlibs + luabind::open
  sub_410500(...);  // luaopen_base
  sub_40D330(...);  // luaopen_table
  sub_40A1C0(...);  // luaopen_string
  sub_408470(...);  // luaopen_math
  sub_406D80(...);  // luaopen_io
  (*(*(this+4) + 16))(*(this+4));        // CDAIAdaptor::RegisterClasses  (luabind::module)
  if (sub_4052A0(dword_11FBCC0, FileName) != 0       // luaL_loadfile( "dreamAI/Script/init.lub" )
      || sub_4026E0(dword_11FBCC0, 0, 0, 0) != 0) {   // lua_pcall(0,0,0)
      sub_401A20(dword_11FBCC0, -1);                 // lua_settop(-1)
      sub_B35720();
      return sub_4012B0(dword_11FBCC0, -2);          // lua_close
  }
  return sub_CB8A50(this);                           // read Lua globals (In / Out / Adaptor)
}
```

`sub_CB5300` / `sub_CB53B0` (`0x00CB5300` / `0x00CB53B0`) are the **hot-reload** paths: they walk `*(this+i+6)` (registered plug-ins), call `unknown_libname_916` (`+0x04` = started) → `sub_CB57F0` (set `+0x05`), then `sub_CB8F00(lua, FileName)` = `luaL_loadfile` + `lua_pcall` with **`-1` nargs** (re-executes a chunk in the live state). `sub_CB5300` hardcodes `"dreamAI/Script/init.lub"`, `sub_CB53B0` takes an arbitrary name — this is how the tutorial/minigame scripts swap behaviour mid-match through `sub_99E290(this, "dreamAI/Script/tutorial/<x>.lub")`.

### 6.4 `CScriptManager::InitNetwork` (`0x00CB7800`) — Local Debug Socket `127.0.0.1:2000`

`sub_CB7800(this, self, layer)` first forwards `(self, layer)` into **all four** sub-objects (`this+8`, `+12`, `+16`, `+20`) via their `vtable+0`, then opens a **loopback TCP client**:

| Step | Call | Constant |
| :--- | :--- | :--- |
| WSA init | `WSAStartup(0x202, &WSAData)` | Winsock `2.2`; on failure → `MessageBoxA("Failed to load winsock library!")` |
| Socket | `socket(AF_INET=2, SOCK_STREAM=1, 0)` | on `-1` → `MessageBoxA(&aSocketCreateFa[WSAGetLastError()])` |
| Async | `WSACreateEvent()` + `WSAEventSelect(sock, ev, FD_READ=1)` | non-blocking via event |
| **Connect** | `name.sa_family = 2`; `*(uint16*)name.sa_data = htons(0x07D0)`; `*(uint32*)&name.sa_data[2] = inet_addr("127.0.0.1")` | **`127.0.0.1:2000`** |
| Error | `WSAGetLastError() == 10035` (`WSAEWOULDBLOCK`) is *accepted*; anything else → `MessageBoxA("connect fail : %d")` | |

> **Emulator / protocol note:** this is a **developer-only** DreamAI command/telemetry channel. It connects **out** to `127.0.0.1:2000`, is entirely local, and **never appears on the game wire** (no `C2S`/`S2C`/P2P opcode is generated by it). It is harmless to leave unsatisfied — the `WSAEWOULDBLOCK` branch means a closed port does not abort the AI. If a harness does want to drive the AI, binding a server on `127.0.0.1:2000` before match start is sufficient. `sub_CB7A00` closes the socket + event and calls `WSACleanup()`.

### 6.5 `.lub` Script Selection Tables (No Wire Presence)

**Per-layer boot choice** — `CLogicLayer_GamePractice::sub_985E80` (`0x00985E80`) reads the layer's game-mode dword (`*(*(this+104) + 12)`) and branches:

| Mode dword | Test | Script booted | Extra |
| :--- | :--- | :--- | :--- |
| `128` (`0x80`) | `== 128 && *(this+10310) != 0` | `dreamAI/Script/init.lub` (`a2 = 1`) | `*(this+194) = 300` (tick budget) |
| `0x24` mask | `& 0x24` | `dreamAI/Script/init.lub` (`a2 = 1`) | **`*(this+194)` = `300`** for `0x404`/`0x420`, **`240`** for `0x204`/`0x220`, **`180`** for `0x120`/`0x104` |
| `1` mask | `& 1` | `dreamAI/Script/tutorial/null.lub` (`a2 = 0`) | builds `T_TUTO_MSG_01` popup (`CInterfaceLayerCommand`) via `Layer 19` `+44` |
| `2` mask | `& 2` | *(no VM; C++ practice path)* | |
| else | — | `*(this+2570) = 0` (VM absent) | |

**Minigame script map** — `sub_9A9730(a1, mode)` (`0x009A9730`) is a pure `switch` over the same **mode dword** used by `S2C 32100 +0x08`/NAT state (**not** the transport selector — this one is the DreamAI minigame id):

| Mode dword | Script (`.lub` in `dreamAI/Script/minigame/`) | Minigame |
| :---: | :--- | :--- |
| `258` (`0x102`) | `Block.lub` | Block contest |
| `514` (`0x202`) | `Rebound.lub` | Rebound |
| `1026` (`0x402`) | `Faceup.lub` | Face-up defence |
| `2050` (`0x802`) | `Screen.lub` | Screen / pick |
| `4098` (`0x1002`) | `Tipinshoot.lub` | Tip-in |
| `8194` (`0x2002`) | `Powerdrible.lub` | Power dribble |
| `16386` (`0x4002`) | `Boxout.lub` | Box-out |
| `32770` (`0x8002`) | `Doubleclutch.lub` | Double clutch |
| `65538` (`0x10002`) | `Shootmark.lub` | Shot mark |
| `131074` (`0x20002`) | `3Pointshoot.lub` | 3-point shot |
| `262146` (`0x40002`) | `Divecatch.lub` | Dive catch |
| `524290` (`0x80002`) | `Steal.lub` | Steal |
| `1048578` (`0x100002`) | `2Pointshoot.lub` | 2-point shot |
| default | `nullptr` | no AI script |

**Practice-script map** — `sub_983AA0` (`0x00983AA0`) builds `dreamAI/Script/practice/<x>.lub` from the practice drill id: `null.lub`, `ai_jumpshoot.lub`, `ai_jumpshoot_for_block.lub`, `ai_layup.lub`, `ai_dunk.lub`, `ai_pass.lub`.

**Tutorial-script map** — `CLogicLayer_GamePractice` swap sites: `tutorial/null.lub`, `tutorial/pass.lub`, `tutorial/shoot.lub`, `tutorial/break.lub`, `tutorial/screen.lub` + `screen_new.lub`, `tutorial/steal.lub`, `tutorial/rebound.lub`, `tutorial/block.lub`, `tutorial/interrupt.lub`, `tutorial/faceup.lub`, `tutorial/through.lub` (all via `sub_99E290`).

### 6.6 Shipped Source vs. Runtime Bytecode (`work_dreamAI/Script`)

The repository carries the **uncompiled Lua 5.1 sources** under `work_dreamAI/Script/` (`215,507` B total: `system_const.lua` `115,348`, `system_functions.lua` `32,969`, `init.lua` `20,999`, `practice_functions.lua` `14,508`, `tuto_functions.lua` `8,700`, `practice_const.lua` `5,337`, `tuto_const.lua` `4,899`, `practice_profile.lua` `3,820`, `tuto_profile.lua` `3,712`, `system_profile.lua` `4,260`, `agentprofile.lua` `955`), plus per-position (`CenterAI/ForwardAI/GuardAI` + `*Profile/*AgentProfile`) and per-minigame directories. At runtime the client loads **`.lub`** (precompiled) from `dreamAI/Script/...` inside the packed VFS — `init.lub` is the single entry chunk, and `init.lua`'s `dofile` block is fully commented out, so `init.lub` contains everything else pre-linked.

`init.lua` establishes the VM's global contract, which is what any reimplementation must present:

```lua
In  = {}   -- host → script read accessors
Out = {}   -- script → host command emitters
Adaptor = {}
AttackDecision = 1  CommonDecision = 2  OffenceDecision = 3  DefenceDecision = 4
-- decision opcodes (0740 build order)
DEFAULT=0 MOVETOSHOOTAREA=1 STANDTOSHOOT=2 PASS=3 SHOOT=4 MOVEREBOUND=5 BREAKTHROUGH=6
CATCH=7 REBOUND=8 MOVEO=9 CALLPASS=10 STEALIN=11 FACEUP=12 BLOCK=13 DISTURB=14
MOVEMARK=15 MOVETO3POINT=16 FAKE=17 BACKDOWN=19 HOOKSHOOT=20 DOUBLECLUTCH=21
function Start(pAgent) ... end   -- per-agent entry; In:GetTeam / pAgent:Getnth() keying
```

> **Why this matters for emulation:** an emulator can substitute its own bots entirely. The AI never validates anything on the wire — the host simply *reports* bot positions through the normal `P2P 1001/1003/1018/1021` stream, and `P2P 1200` (`AI / BotStateSync`, RX-only §4) is **client-internal**, never accepted from a remote peer. A private server therefore needs **no** DreamAI knowledge at all; it only needs to tolerate that some match participants produce motion without a corresponding login in `P2P 1101`.
