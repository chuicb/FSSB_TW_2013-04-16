# Volume 10: Canonical End-to-End Session, Zone-Migration, & Match Wire Lifecycle

**Target Binary:** `FreeStyleU_DEVM.exe` (`TW 2013-04-16`)  
**Scope:** Deterministic state machines, multi-server socket transitions, and byte-exact wire schemas tracing an entire Taiwan client session from `FSLauncher.exe` process spawn through Authentication, Channel/Zone Migration, Lobby/Room, NAT Traversal, Real-Time P2P/UDP Court Simulation, Observer Mirroring, and Post-Match Settlement, plus the Phase-Index cross-reference (§9) mapping every byte of a live session to the volume that specifies it.

---

## 1. Multi-Server Network Topology & Active Layer State Machine

A single FreeStyle Taiwan gameplay session spans up to **five distinct network endpoints** managed across **two `CTCPClient` instances** and **one `CUDPClient` / `CP2PHandler` mesh**:

```text
+--------------------+     CreateProcessA ("203.73.22.71:10001")
|   FSLauncher.exe   |---------------------------------------------------------+
+--------------------+                                                         |
          | HTTP/1.0 (JCPatchLib.dll: .vck + RC4-MD5 .patch)                   v
          v                                                       +-------------------------+
+--------------------+                                            | FreeStyleU_DEVM.exe     |
| Patch CDN (HTTP)   |                                            | (Mutex: "ghdtjddlf")    |
| patch2k8.fsonline  |                                            +-------------------------+
+--------------------+                                             |   |   |   |           |
                                                                   |   |   |   |           +--> HTTP WinInet (0x00CCB800)
   [1] Auth TCP (203.73.22.71:10001, CTCPClient #1) <--------------+   |   |   |                wasabii.com.tw mark/logo.ashx
       Layer 0 (CInterfaceLayer_Login) -> Layer 1 / Layer 106          |   |   |
       Handshake 10/11/12 -> 3407/3408 -> C2S 15001 -> S2C 1004        |   |   |
                                                                       |   |   |
   [2] Channel / Game / Club TCP (Reconnect CTCPClient #1) <-----------+   |   |
       Disconnect -> New Socket -> Handshake 10/11/12                      |   |
       C2S 1003 (246B/226B/176B) or C2S 1023 (230B/232B/160B) -> S2C 1004  |   |
       Layers: 1 (Channel) <-> 2 (Lobby) / 62 (VSLobby) <-> 3 (Room)       |   |
       Live Anti-Cheat: S2C 6381 -> C2S 6382/6387 (HS) & S2C 7071 -> 7072  |   |
                                                                           |   |
   [3] Observer TCP (Plaintext CTCPClient #2, CObserverSystem) <-----------+   |
       Uncoded 8B Lurker Header [u32 0, u16 op, u16 len]                       |
       Broadcaster: 9000 -> 9001 (-> Primary C2S 8061) -> 9004 -> 9009         |
       Spectator:   9002 -> 9006/9007 -> 9005 -> 9008                          |
                                                                               |
   [4] Match P2P UDP Mesh / 0xD2 UDP Relay (FSGameStartProcessMgr) <-----------+
       Negotiated via Primary TCP 32100..32115
       Direct Peer Frame: 16B Outer (0xD1) + 5B Inner [sum, op, len] + Payload
       Relayed Frame:     20B Outer (0xD2) + 5B Inner [sum, op, len] + Payload
       CLogicLayer_Game (0x00A25300) <-> Elected CLogicLayer_Host (0x00A4BE60, 72 cases)
       Host verdict chain: 1009 (request) -> 1019 (authoritative basket) -> 1023 (score delta)

   [5] Local-only side channels (never on the public wire) -------------------+
       DreamAI Lua VM: CDreamAI -> dreamAI/Script/init.lub -> 127.0.0.1:2000
       (WSAEWOULDBLOCK=10035 treated as success; emits no C2S/S2C/P2P traffic)
       HackShield updater: HSUpdate.exe (mutex "mtx_hsupdate") + HSUpdate.env journal
       Crash upload: errorreport.dll plaintext Lurker TCP 10001..24003
```

---

## 2. Phase 1: Auth TCP Handshake & Pre-Login Integrity Loop

### 2.1 `CTCPPacketCoder` Key-Exchange Sequence (Executed on **Every** Primary TCP Connect)

Every connection or reconnection on `CTCPClient` #1 (`Auth`, `Channel`, `Game/Lobby`, `Club`, `VSLobby`) **must** begin in uncoded mode (`m_bCodedSend = 0`, `m_bCodedRecv = 0`) and execute the 3-way cipher bootstrap (`0x00C72710`–`0x00C72F40`, Volume 1 Section 2):

| Step | Dir | Raw Wire Header (`8` B) | Payload | Exact State Transition |
| :---: | :---: | :--- | :--- | :--- |
| **1** | `C2S` | `00 00 00 00 0A 00 00 00` | `0` B | Client sends uncoded **`C2S 10`** immediately after `connect()` completes. |
| **2** | `S2C` | `00 00 00 00 0B 00 10 00` | `>= 16` B (`P`) | Server replies with uncoded **`S2C 11`**. Client extracts:<br>• `skey = *(uint32 *)(P + 3) ^ 0x453AB2F9` *(unaligned `+3`)*<br>• `ckey = *(uint32 *)(P + 7) ^ 0x177EEA12` *(unaligned `+7`)*<br>Derives `x = skey ^ ckey`, `c_enc = x ^ 0xAAAAAAAA`, `s_dec = x ^ 0x55555555`, `rx_seq = x & 0xFFF`, `tx_seq = rx_seq ^ 0xCCC`, and sets **`m_bCodedRecv = 1`**. |
| **3** | `C2S` | `00 00 00 00 0C 00 00 00` | `0` B | Client sends uncoded **`C2S 12`**, then immediately sets **`m_bCodedSend = 1`**. All subsequent packets in both directions use shuffled, rolling-key `CTCPPacketCoder` framing. |

### 2.2 Pre-Login File MD5 Integrity Loop (`m_Versioncheck == 1`, `dword_11B6918`)

When launched via `FSLauncher.exe` (`"203.73.22.71:10001"` → `v73 == 1`, `bShowLoginUI == 1`), `0x00727FB0` & `0x0072BBB0` run the MD5 integrity loop before exposing the login box:

1. **`C2S 3407` (`0x0D4F`, Initial Probe — `4` Bytes, `0x00727FB0`):**
   - Sets `verifiedFileCount = 0` (`*((_DWORD *)v44 + 113) = 0`) and sends **`4` B (`[int32 verifiedFileCount = 0]`)**. *(Note: `C2S 3407` is `4` bytes on BOTH the initial probe and subsequent batch probes; it does **not** transmit the `16`-byte `"4.12"` string.)*
2. **`S2C 3408` (`0x0D50`, Challenge Batch — `8 + 84 * fileCount` Bytes, `0x0072BBB0`):**
   - `+0x00` (`int32`): `batchPhase`
   - `+0x04` (`int32`): `fileCount`
   - `+0x08` (`fileCount * 84` B): `{ char szFilePath[51]; char szExpectedMD5Hex[33]; }`
   - If `fileCount > 0`: client verifies each file's MD5 on disk, increments `verifiedCount` (`this[113]`), and replies with **`C2S 3407` (`4` Bytes: `[int32 verifiedCount]`)**.
   - If `fileCount == 0`: verification completes (`T_MSG_NET_031`), and the client opens `ui_login` → `ui_pop_login.bml`.

---

## 3. Phase 2: Initial Account Authentication (`C2S 15001` → Auth `S2C 1004`)

### 3.1 `C2S 15001` (`0x3A99`) — Auth Server Login Request (`197` Bytes Fixed, `0x00728EC0`)

Guarded by `byte_11B13CC == 0` (`g_bHackShieldFatalTerminating`; if HackShield flagged a fatal violation, `0x00728EC0` silently refuses to transmit `C2S 15001`).

| Offset | Size | Wire Type | Field Name | Source / Exact `TW 2013-04-16` Value |
| :--- | :---: | :--- | :--- | :--- |
| `+0x00` (`+0`) | `17` B | `char[17]` | `szClientProtocolToken` | **`"A187FC0631150D53\0"`** (`41 31 38 37 46 43 30 36 33 31 31 35 30 44 35 33 00`) |
| `+0x11` (`+17`) | `36` B | `uint8[36]` | `reservedZeroBlock` | Zero-filled (`0x00 * 36`, copied from zero-initialized stack tail `&Src[13]`) |
| `+0x35` (`+53`) | `4` B | `uint32` | `dwSiteCode` | `CInfoSys + 3860` (`0` for standard Wasabii interactive login; partner site ID via CLI) |
| `+0x39` (`+57`) | `21` B | `char[21]` | `szPartnerSubID` | `CInfoSys + 3864` (NUL-padded partner sub-account string; empty `""` in direct login) |
| `+0x4E` (`+78`) | `4` B | `uint32` | `dwLoginFlags` | `CInterfaceLayer_Login + 432` (`CInfoSys + 4052` login mode flags) |
| `+0x52` (`+82`) | `4` B | `uint32` | `dwBillingUserIdx` | `CInfoSys + 3812` (`0` in UI login; numeric billing account index in SSO CLI) |
| `+0x56` (`+86`) | `41` B | `char[41]` | `szUserID` | `CInfoSys + 1416` (NUL-terminated account login ID) |
| `+0x7F` (`+127`) | `33` B | `char[33]` | `szPassword` | `CInfoSys + 1457` (NUL-terminated plaintext password; empty when using SSO) |
| `+0xA0` (`+160`) | `37` B | `char[37]` | `szSSOToken` | `CInfoSys + 1490` (NUL-terminated web SSO session token; empty in UI login) |

### 3.2 Auth `S2C 1004` (`0x03EC`) — Login Result & Ticket Issuance (`0x0072AF20`)

| Offset | Condition | Size | Wire Type | Field Name & Client Action |
| :--- | :--- | :---: | :--- | :--- |
| `+0x00` | Always | `4` B | `int32` | `resultCode` (`v77 = *a2`):<br>• **`0`:** Success (parse fields `+0x04` onward below).<br>• **`-2`:** Duplicate login (`T_MSG_NET_003`).<br>• **`-3`:** Invalid credentials (`T_MSG_NET_008`).<br>• **`-11`:** Client version mismatch (`T_MSG_NET_005`).<br>• **`-31`:** Region/service restriction (`T_MSG_NET_048`).<br>• **`-50`:** Custom server message (`+0x04`: `char szCustomErr[128]`).<br>• **`-51`:** Account suspended (`T_MSG_NET_044`). |
| `+0x04` | `resultCode == 0` | `21` B | `char[21]` | `szServerAuthTicket` → Stored in `CInfoSys + 5602` (`sub_5A7EA0`) for cross-server handoffs (`C2S 1003`/`1023`). |
| `+0x19` | `resultCode == 0` | `4` B | `int32` | `dwBillingType` (`v78`) |
| `+0x1D` | `resultCode == 0` | `4` B | `int32` | `dwAccountFlags` (`v82`) |
| `+0x21` | `resultCode == 0` | `1` B | `uint8` | `uUserAge` → `CInfoSys + 3857` |
| `+0x22` | `resultCode == 0` | `1` B | `uint8` | `uUserGender` → `CInfoSys + 3858` |
| `+0x23` | `resultCode == 0` | `4` B | `int32` | `serverEntryCount` (`N = v71`) |
| `+0x27` | `i = 0 .. N-1` | `8 * N` B | `{uint32, int32}[N]` | Array of `{ uint32 serverIdx; int32 populationWeight; }` |
| `+0x27 + 8*N` | `resultCode == 0` | `37` B | `char[37]` | `szSessionKey` → Stored in `CInfoSys + 1527` |
| `+0x4C + 8*N` | `resultCode == 0` | `1` B | `uint8` | `bAuthSubFlag` (`v73 == 1` stored in `sub_603800()`). Next, `sub_72AF20` checks `*(uint8*)(CInfoSys + 4842)` (`bFrameCheckCompleted` from `Option.ini`): transitions UI to Layer `106` (`CInterfaceLayer_PopupFrameCheck`) if `0`, or Layer `1` (`CInterfaceLayer_Channel`) if non-zero. |

---

## 4. Phase 3: Cross-Server Zone Migration (`C2S 1003` / `C2S 1023` → Game `S2C 1004`)

Whenever the player moves from **Auth/Channel → Game Lobby**, **Game Lobby → Club Lobby**, **Game Lobby → 3D VSLobby**, or **rolls back to Channel**, the client tears down `CTCPClient` #1 and opens a brand-new TCP connection to the target zone server (`0x005F5330`, `0x00620DF0`, `0x00623490`, `0x00636F30`, `0x00648340`, `0x007117B0`, `0x00730360`, `0x00A735D0`):

1. **Intentional-Disconnect Guard:** Sets `CInfoSys.bIntentionalServerSwitch = 1` (`+6593`) so that `CTCPClient::Disconnect()` (`sub_C6E5C0`) enqueuing local event `5` does **not** trigger the `T_MSG_NET_002` disconnect error popup.
2. **Socket Re-Init & Cipher Handshake:** Calls `sub_C6E5C0()` → `sub_C6E540()` → `sub_C6E450()` → `sub_C6E590(targetIP, targetPort)` and executes a fresh `C2S 10` → `S2C 11` → `C2S 12` handshake with new `skey`/`ckey`.
3. **Zone Ticket Presentation (`C2S 1003` vs `C2S 1023`):**
   - **`C2S 1003` (`0x03EB`, `a2 != 0` — Initial Channel / Lobby Entry):** Includes the client's `16`-byte local IP string (`localIP[16]`).
   - **`C2S 1023` (`0x03FF`, `a2 == 0` — Return / Inter-Zone Switch / Error Rollback):** Omits `localIP[16]`.

### 4.1 `C2S 1003` (`246` B / `226` B / `176` B) & `C2S 1023` (`230` B / `232` B / `160` B) Unified Wire Layout

- **Variant 1 (`0x005F5330`, `0x00623490`, `0x007117B0`, `0x00A735D0` — Channel / Lobby / 3D VSLobby handoff):** `205`-byte header + (`16`-byte `szLocalIP` in `1003` only) + `uint32 uClientNetFlag` + `char szServerAuthTicket[21]` = **`246` B (`1003`)** / **`230` B (`1023`)**.
- **Variant 2 (`0x00636F30`, `0x00648340`, `0x006ADE60`, `0x00730360` — Club / IDCheck / Login reconnect handoff):** Same `205`-byte header, followed in **`C2S 1003`** (`a2 != 0`) by `char szLocalIP[16]` + `uint32 uClientNetFlag` + `uint8 bIsReconnect` (`1` B) = **`226` B (`0xE2`)**, or in **`C2S 1023`** (`a2 == 0`) by `uint32 uClientNetFlag` + `char szServerAuthTicket[21]` + `uint16 bIsMode2` (`2` B) = **`232` B (`0xE8`)**.
- **Variant 3 (`0x006883D0` — Compact `135`-byte header handoff):** Omits `dwLoginTypeFlags` (`4` B), `szPassword` (`33` B), and `szSecondaryAuthToken` (`33` B) (`205 - 70 = 135` B header), yielding **`176` B (`1003`)** / **`160` B (`1023`)**.

| Var 1 & 2 Offset | Var 3 Offset | Size | Wire Type | Field Name (`CInfoSys` Source) |
| :--- | :--- | :---: | :--- | :--- |
| `+0x00` (`+0`) | `+0x00` (`+0`) | `41` B | `char[41]` | `szUserID` (`CInfoSys + 1416`) |
| `+0x29` (`+41`) | `+0x29` (`+41`) | `4` B | `uint32` | `dwSiteCode` (`CInfoSys + 3860`) |
| `+0x2D` (`+45`) | `+0x2D` (`+45`) | `21` B | `char[21]` | `szPartnerSubID` (`CInfoSys + 3864`) |
| `+0x42` (`+66`) | *(omitted)* | `4` B | `uint32` | `dwLoginTypeFlags` (`CInfoSys + 4052`) |
| `+0x46` (`+70`) | `+0x42` (`+66`) | `15` B | `char[15]` | `szGameID` — Active character nickname (`CInfoSys + 4057`, `cp950`) |
| `+0x55` (`+85`) | *(omitted)* | `33` B | `char[33]` | `szPassword` (`CInfoSys + 1457`) |
| `+0x76` (`+118`) | *(omitted)* | `33` B | `char[33]` | `szSecondaryAuthToken` (`CInfoSys + 3613`) |
| `+0x97` (`+151`) | `+0x51` (`+81`) | `37` B | `char[37]` | `szSessionKey` (`CInfoSys + 1527`) |
| `+0xBC` (`+188`) | `+0x76` (`+118`) | `17` B | `char[17]` | **`"A187FC0631150D53\0"`** — Client protocol build magic |
| `+0xCD` (`+205`) | `+0x87` (`+135`) | `16` B *(1003 only)* | `char[16]` | `szLocalIP` (`inet_ntoa` local IPv4, **present in `C2S 1003`, omitted in `C2S 1023`**) |
| `+0xDD` / `+0xCD` | `+0x97` / `+0x87` | `4` B | `uint32` | `uClientNetFlag` (`(uint8)(CInfoSys + 5600)` zero-extended to `uint32`) |
| `+0xE1` / `+0xD1` | `+0x9B` / `+0x8B` | `21` B *(Var 1/3 & Var 2 `1023`)* or `1` B *(Var 2 `1003`)* | `char[21]` / `uint8` | Var 1 & 3 (`1003`/`1023`): `szServerAuthTicket[21]` (`CInfoSys + 5602`, `sub_5A7E70`).<br>Var 2 `1003`: `uint8 bIsReconnect` (`1` B).<br>Var 2 `1023`: `szServerAuthTicket[21]` + `uint16 bIsMode2` (`23` B). |
| **Total Size** | | | | **`C2S 1003`:** `246` B (`0xF6`, Var 1) · `226` B (`0xE2`, Var 2) · `176` B (`0xB0`, Var 3)<br>**`C2S 1023`:** `230` B (`0xE6`, Var 1) · `232` B (`0xE8`, Var 2) · `160` B (`0xA0`, Var 3) |

### 4.2 Game / Channel `S2C 1004` (`0x03EC`) — Zone Entry Confirmation & Automatic Rollback (`0x00620DF0` / `0x005F0CD0`)

| Offset | Condition | Size | Wire Type | Semantics & Client Transition |
| :--- | :--- | :---: | :--- | :--- |
| `+0x00` | Always | `4` B | `int32` | `resultCode`:<br>• **`0`:** Zone login accepted!<br>• **`-4`:** Channel full (`T_MSG_MATCH_034`). Client automatically calls `sub_5A7CF0` to fetch previous server `(IP, Port)`, reconnects TCP, and sends **`C2S 1023`** to restore the Channel list!<br>• **`-18`..`-41`:** League/Mentor eligibility failure (`T_MSG_LEAGUE_001`..`020`, `T_MSG_MATCH_018`); automatically reconnects to previous server via **`C2S 1023`**.<br>• **`-2` / `-6`:** Duplicate session (`T_MSG_NET_003`) or DB character load error (`T_MSG_NET_043`). |
| `+0x04` | `resultCode == 0` | `4` B | `int32` | `channelTypeOrFlags` (`v51`) |
| `+0x08` | `resultCode == 0` | `4` B | `int32` | `lobbyEntryMode` (`v57`) → Selects Layer `2` (`CInterfaceLayer_Lobby` classic 2D lobby) vs Layer `57`/`62` (`CInterfaceLayer_VSLobby` 3D plaza, triggering `C2S 9100`). |
| `+0x0C` | `resultCode == 0` | `4` B | `int32` | `eventFlagsA` (`v50`) |
| `+0x10` | `resultCode == 0` | `4` B | `int32` | `eventFlagsB` (`v49`) |

---

## 5. Phase 4: Lobby, Room, Live Anti-Cheat Interlocks, & NAT Mesh (`32100`–`32115`)

### 5.1 Continuous Background Heartbeats & Anti-Cheat Loops (Active Throughout Lobby, Room, & Match)

While connected to any Game/Lobby server, three background loops operate across the session:

| Subsystem | S2C Trigger | C2S Reply | Timing / Exact Payload Rule (`TW 2013-04-16`) |
| :--- | :---: | :---: | :--- |
| **TCP Keepalive** | `S2C 20000` (`0` B) | *(Client timer reset)* | Verified `0`-byte header-only signal; updates client keepalive timestamp (`0x005E77E0` is `CInterfaceLayer::Update(float)`). |
| **HackShield Live CRC** *(ACTIVE on TW)* | `S2C 6381` (`<= 402` B) | `C2S 6382` (`2 + ackLen` B) or `C2S 6387` (`4` B) | `0x008D04B0` & `0x00A67EC0`: **`dword_11B6844 == 1` (`m_Hsserverinterlock == 1` ACTIVE in TW)**. Calls `sub_C6C387` (`_AhnHS_MakeResponse` with `GameCode = 1017`) and sends `C2S 6382` (`uint16 ackLen + uint8 ack[ackLen]`), or `C2S 6387` (`4` B error); server sends `S2C 6383` (`4` B) on kick. |
| **`CSecureManager` Guard** | `S2C 7071` (`0` B) | `C2S 7072` (`80` B) | `S2C 7071` is a verified `0`-byte trigger; `0x00A2A940` replies with **`80` B (`20 × int32`)**: `14` base stats (`actor+52`) + `1` float-cast stat (`+1224`) + `5` `CSecureManager` decoded values (`sub_5BA950` on `actor+672` & `+736`). |
| **Crash-Report Endpoint & SEH** | `S2C 5202` (`noticeType == 26`, `26` B) | *(On crash: `ERR 10001..24003`)* | `0x005F1330` reads `+0x08 char ip[16]` + `+0x18 uint16 port` (`26` B total), updates the Crash Report endpoint (`0x00A750F0` / `0x00A75180`, default `report.fsonline.com.tw:19001`), and installs `SetUnhandledExceptionFilter(sub_FD8860)` (`0x00A75060`). Subsequent crashes invoke `CDump` (`0x00FD5E80`) → `errorreport.dll!SendErrorReport` (`0x10002780`; see Volume 9, Section 8). |

### 5.2 Room Ready → `FSGameStartProcessMgr` Dynamic RakNet/ENet Mesh (`32100`–`32115`)

Once all `2`–`6` players in `CInterfaceLayer_Room` (`0x0083D060`–`0x0083E6C0`) or Matchmaking (`0x00AA5670`–`0x00AA6690`) ready up, **even opcodes (`32100`–`32114`) flow `S2C`** and **odd opcodes (`32101`–`32115`) flow `C2S`**:

1. **Engine Selection (`S2C 32100` → `C2S 32101`):** Server sends **`S2C 32100`** (`12` B: `[int32 sessionToken, int32 echoParam, int32 p2pNetEngine]`, where **`p2pNetEngine = 0` selects `RakNet`** modes `1/2`, `1` selects legacy `UDP` modes `3/4`, and **`2` selects `ENet`** modes `5/6` in `sub_AEB500`). Client stores the engine choice in `*(mgr + 552)` and replies **`C2S 32101`** (`12` B).
2. **STUN Public NAT Discovery (`S2C 32102` → UDP `0x30` → `C2S 32103`):** Server sends **`S2C 32102`** (`22` B: `[sessionToken, char stunIP[16], uint16 stunPort]`). State `1` (`0x00AEC030`) probes UDP `0x30` (`'0'`, `27` B on TW) and reports discovered `(publicIP, publicPort, localIP, localPort, avgRttMs, probesSent)` in **`C2S 32103`** (`53` B).
3. **Peer Hole-Punch & Upload Benchmark (`S2C 32106` → `C2S 32107`, `S2C 32108` → `C2S 32109`):**
   - Server sends peer public/private endpoints in **`S2C 32106`** (`8 + 51*N` B). States `2`/`3` (`0x00AEC6B0`) send `24`-byte OOB UDP `0x31` (`'1'`) hole-punch probes and report per-peer RTT in **`C2S 32107`** (`12 + 41*N` B).
   - Server triggers upload benchmarking via **`S2C 32108`** (`8` B: `[sessionToken, targetKbps]`). State `4` (`0x00AED470`) streams `200`-byte UDP `0x61` (`'a'`) bursts and reports measured kbps in **`C2S 32109`** (`8 + 19*N` B).
4. **Host Election & Direct vs. `0x35`/`0xD2` Relay Binding (`S2C 32110`–`32114` → `C2S 32113`/`32115`):**
   - **`S2C 32110`** (`213` B) announces the elected host (`"%s is hosting the game."` vs `"Host was not found. The host-server is now hosting."`) and `10` player ping-bar grades (`1..8` → `1..5` bars).
   - **`S2C 32112`** (`44` B) either starts the local `FSP2PNet*Server` (`isRelayMode == 0`, State `5` → **`C2S 32113`** `10` B) or registers with the Dedicated Relay Server (`isRelayMode != 0`, States `7 → 8` via `45`-byte UDP `0x35` `'5'` ticket where **`v33[7] = (dword_11B6A6C != 0)`** configures `+8` B `P2P 6708` time-verification on the Relay → **`C2S 32113`** `10` B).
   - Direct peers receive **`S2C 32114`** (`22` B: `[sessionToken, hostIP[16], hostPort]`), connect `FSP2PNet*Client` (State `6`), and confirm via **`C2S 32115`** (`8` B). During court asset loading, every `10%` step sends **`C2S 7303`** (`4` B `int32`) and broadcasts **`S2C 7304`** (`19` B: `[char gameID[15], int32 percent]`) to `CInterfaceLayer_Loading` (`0x006EB7A0`).

---

## 6. Phase 5: In-Court Simulation, `float16` UDP Frames, Observer Stream, & `S2C 7052` Settlement

### 6.1 Canonical Real-Time P2P/UDP Court Lifecycle

```text
Peer Clients (CLogicLayer_Game)                       Host Client (CLogicLayer_Host)                 Game Server (TCP)
-------------------------------                       ------------------------------                 -----------------
 1. Load court/characters (.pak) & report progress (Primary TCP C2S 7303 / S2C 7304) -------------------------->
    P2P 6601 (LoadComplete, Reliable) --------------> Barrier: wait for all N peers
                                      <-------------- P2P 6602 (Start Countdown)
                                      <-------------- P2P 6603 (Quarter Tip-Off / Ball Spawn)

 2. Real-time 60Hz Court Loop (TW: m_Udpsizepacking=1, opt_idx_158=0):
    P2P 1021 (14B: u8*4 + 5*float16 joystick) ------> Validate & rebroadcast P2P 1021 to all peers (CLogicLayer_Host 0x00A4BE60)
    P2P 1001 ( 9B: u8*3 + 3*float16 state/pos) -----> Validate & rebroadcast P2P 1001 to all peers
                                      <-------------- P2P 1018 (26B: u8*8 + 9*float16 ball physics)
    P2P 1009 (ShotAttempt, float32) ----------------> Evaluate CSimulator (simulator.pak shoot_0..32.bml 10-float <curve>) -> broadcast P2P 1019
                                      <-------------- P2P 6604 (ScoreGoal) + Primary TCP score sync ------->
                                                      [If Broadcaster: mirror P2P frames via OBS C2S 9004 (Broadcaster Upload Frame, `sub_B0BD80` — `OBS`/Observer plane, not P2P/Primary TCP)]
                                                      [If Late-Join/Spectator: send P2P 6708 (+8B TW tail)]

 3. Regulation / Overtime End (Clock == 0 & Score != Tie):
                                      <-------------- P2P 6608 (MatchEnd)
    C2S 7051 (4B/2B Match Finish Ack) --------------------------------------------------------------------->
                                      <----------------------------------------- S2C 7052 (Match Result Settlement)
    Render Layer 13 CInterfaceLayer_Result (vtable+160 @ 0x007FE1C0 -> sub_7FF510 Extended Result UI)
```

### 6.2 Byte-Exact Wire Example: Direct Peer `P2P 1001` (`CharStateChange`, `30` Total UDP Bytes in TW)

In `TW 2013-04-16` (`dword_11B696C == 1`), a reliable direct-peer `P2P 1001` packet (`9`-byte inner payload) has a deterministic **`30`-byte** total UDP datagram layout (`16` B outer `0xD1` Lurker header + `5` B inner P2P header + `9` B payload):

| Datagram Offset | Layer | Type | Field | Description |
| :--- | :---: | :--- | :--- | :--- |
| `+0x00` (`+0`) | Outer UDP | `uint8` | `pktType` | `0xD1` (`209` — Direct Peer Packet) |
| `+0x01` (`+1`) | Outer UDP | `uint8` | `reliableFlag` | `0x01` (Reliable; peer replies with `0xAF` ACK / `P2P 20006`) |
| `+0x02` (`+2`) | Outer UDP | `uint16` | `seqNum` | Monotonic per-peer reliable sequence number |
| `+0x04` (`+4`) | Outer UDP | `uint16` | `peerFromId` | Sender peer slot ID |
| `+0x06` (`+6`) | Outer UDP | `uint16` | `ackSeq` | Piggybacked ACK sequence |
| `+0x08` (`+8`) | Outer UDP | `uint32` | `timestamp` | `timeGetTime()` millisecond tick |
| `+0x0C` (`+12`) | Outer UDP | `uint16` | `outerLen` | `14` (`0x000E` = `5` B inner header + `9` B payload) |
| `+0x0E` (`+14`) | Outer UDP | `uint16` | `reserved` | `0x0000` |
| `+0x10` (`+16`) | Inner P2P | `uint8` | `checksum` | Sum/validation byte (`CPacketComposer` @ `0x00C6F470`) |
| `+0x11` (`+17`) | Inner P2P | `uint16` | `p2pOpcode` | `1001` (`0x03E9`, `E9 03` LE) |
| `+0x13` (`+19`) | Inner P2P | `uint16` | `payloadLen` | `9` (`0x0009`, `09 00` LE) |
| `+0x15` (`+21`) | Payload `+0x00` | `uint8` | `charSlotId` | Court player slot (`0`–`5`) |
| `+0x16` (`+22`) | Payload `+0x01` | `uint8` | `newState` | Character state machine ID |
| `+0x17` (`+23`) | Payload `+0x02` | `uint8` | `moveDirFlags` | Packed 8-way input / facing byte |
| `+0x18` (`+24`) | Payload `+0x03` | `float16` | `posX` | Custom `16`-bit float (`[1s\|4e(bias 7)\|11m]`, `sub_9A7F70` / `sub_A424B0`) |
| `+0x1A` (`+26`) | Payload `+0x05` | `float16` | `posY` | Custom `16`-bit float (`sub_9A7F70` / `sub_A424B0`) |
| `+0x1C` (`+28`) | Payload `+0x07` | `float16` | `posZ` | Custom `16`-bit float (`sub_9A7F70` / `sub_A424B0`) |

### 6.3 Post-Match Settlement (`S2C 7052`)

When regulation or overtime concludes, `CLogicLayer_Game::TCP` (`sub_A28430`, `0x00A28430`) receives **`S2C 7052` (`0x1B8C`)** (full field-by-field layout in Volume 6) and routes it through **`CLogicLayer_Game` virtual slot `+272`** (`case 33` after `v14 -= 7019`) to **`CLogicLayer_Game::sub_A2E090` (`0x00A2E090`)**. That handler clears `dword_11B604C`, builds a `CInterfaceLayerCommand` (`cmdId = 3`) via the nested `vtable + 44` / `vtable + 36` accessor chain, and calls **slot 40 (`vtable + 160`, `Command`) with `(cmdId = 8, Src, len)`** on the layer returned by the nested `vtable + 44` accessor with argument `5` (Layer `5`, `CInterfaceLayer_Game`). **Correction (Pass 84):** the previous revision cited `0x00A2D910` (`+0xB0` of `sub_A2D860`, a generic four-argument packet helper containing no `7052`/`0x1B8C` case label) as the handler, and asserted forwarding of `cmdId = 1`/`2` to `CInterfaceLayer_Result::Command` (`0x007FE1C0` → `sub_7FF510`). `sub_A2E090` references neither `0x007FE1C0` nor `sub_7FF510`, and the slot-40 call it makes passes `cmdId = 8`. The `sub_7FF510` wire parser remains the documented `7052` deserializer (Volumes 2 and 6), reached via `CInterfaceLayer_Result::Command` (`sub_7FE1C0` calls `sub_7FF510`); whether Layer `5` enables that path at runtime was not traced in this pass. Three Taiwan `CClientOption` gates shape the wire/UI settlement screen:
- **`dword_11B6890` (`m_Useresultex == 1`):** Activates the Extended Result breakdown (per-player EXP/Point bonus multipliers: PC-Cafe, VIP, Coach Card, Event, Club, Friend, and Streak bonuses).
- **`dword_11B69FC` (`opt_idx_131 == 0`):** Selects the `31`-byte per-player row stride (rather than `35` bytes).
- **`dword_11B6A90` (`opt_idx_168 == 1`):** Enables the secondary EXP/reward bonus block and MVP/POG highlight roll before sending `C2S 6200` (`0` B) + `C2S 7012` (`4` B) and returning to `CInterfaceLayer_Room` (Layer `3`) or `CInterfaceLayer_Lobby` (Layer `2`).

---

## 7. Shared Canonical S2C Wire Deserializers & Sub-Handler Reference

Several high-traffic S2C opcodes across Volumes 5–7 delegate wire cursor parsing to shared `CInterfaceLayer` or subsystem helper methods (all of whose inner `READ`/`ADV` steps are also expanded inline in Volumes 5–7):

| Helper VA | Prototype | Invoking S2C Opcode(s) | Canonical Wire Record & `CInfoSys` Side Effect |
| :--- | :--- | :--- | :--- |
| `0x005F25D0` | `CInterfaceLayer::sub_5F25D0(_DWORD *a2, int a3)` | `S2C 6420` | Deserializes active player's **Club Membership Profile** directly into `CInfoSys + 5716` (`uint32 clubId`, `char clubName[17]`, `uint32 markId`, rank/member fields). |
| `0x005F2B60` | `CInterfaceLayer::sub_5F2B60(int a2, int a3)` | `S2C 6423` | Reads `char gameId[15]` (`+0x00`); if matching local `CInfoSys + 4057` (`szGameID`), clears club-joined flag `*(uint8*)(CInfoSys + 5715) = 0` and resets `CInfoSys + 5848`. |
| `0x005F2CE0` | `CInterfaceLayer::sub_5F2CE0(const void *a2, int a3)` | `S2C 6422` | Copies `1`-byte club status/permission flag into `CInfoSys + 5764`. |
| `0x006321D0` & `0x00A996D0` | `sub_6321D0(int *a2, int a3)` / `sub_A996D0(int *a2, int a3)` | `S2C 6007`, `S2C 9195` | **Standard Channel List Table**: `+0x00 int32 categoryOrType`, `+0x04 int32 channelCount`, followed by `channelCount` entries (`[int32 channelId, char name[41], int32 minLv, int32 maxLv, int32 curUsers, int32 maxUsers, uint16 port, uint8 status, uint8 flags...]`). |
| `0x00A7C1A0` | `sub_A7C1A0(int *a2, int a3)` | `S2C 9181` | **3D VSLobby / Plaza Channel List (`61` B/row)**: `+0x00 int32 count`, followed by `count × 61`-byte rows (`[int32 id, int32 type, int32 state, char name[41], int32 curUsers, int32 maxUsers]`). |
| `0x006317E0` | `sub_6317E0(char *a2, int a3)` | `S2C 15402` | **Union / Cross-Server Channel Entry** validation (`CInfoSys.dwCharLevel` @ `+4236` vs. channel min/max level gates) and handoff. |
| `0x00622A10` | `sub_622A10(_BYTE *a2, int a3)` | `S2C 5555` | Unpacks paged **Skill / Freestyle Inventory List** (`+0x00 uint8 category`, count, and skill slot records). |
| `0x00753A90` | `sub_753A90(_DWORD *a2, uint16 a3)` | `S2C 7084`, `S2C 7090` | Shared **Treasure / MyItem Reward Outcome** parser (`+0x00 int32 resultCode`, `+0x04 int32 itemCode`, `+0x08 int32 rewardAmount`, `T_MSG_TREASURE_*`). |
| `0x00779C80` | `sub_779C80(int a2, int a3)` | `S2C 7112` | Reads `+0x00 int32 result`; on `0`, commits `4 × 31`-byte quick-chat macro strings into `CInfoSys + 1416 + 2512`. |
| `0x008A9930` | `sub_8A9930(int a2, int a3)` | `S2C 5002` | Unpacks server/process directory records on `CInterfaceLayer_Channel` / `CLogicLayer_VSLobby`. |

---

## 8. Asynchronous In-Game Dynamic Ad (`CADManager` / `CTricodClient`) Lifecycle *(Dormant at TW Runtime)*

Parallel to the Primary TCP and P2P UDP state machines, `CADManager` (`0x011B5358`, worker thread `sub_9F4E90` @ `0x009F4E90` & `sub_9F1D90` @ `0x009F1D90`) implements an asynchronous HTTP/1.0 state machine against `worker.igaworks.com:80` (full wire & `SIGN_KEY` specification in [Volume 9 §9](09-launcher-bootstrap-http-and-pak-formats.md#9-in-game-dynamic-advertising-iga-httpxml-protocol-cadmanager-and-ctricodclient-v25)). **Note on `TW 2013-04-16` Runtime State:** Although `dword_11B67F8` (`m_bIsAdvertisementEnabled`) is `1`, `Auth S2C 1004` (`0x0072AF20`) passes `sub_5B86D0()` (`*(int32*)(CInfoSys + 6012)`, which has `0` writers in TW and always evaluates to `0`) as `regionCode` to `CADManager::SetUser` (`0x009F3D30`), which requires `regionCode == 1 || regionCode == 3` — keeping the HTTP worker dormant at runtime:

```text
Auth S2C 1004 (0x0072AF20)
  ├─> CADManager::SetUser(regionCode in {1,3}, UKEY_A, AGE, GENDER) [0x009F3D30]
  └─> CADManager::InitBml("ad", "ui_advertisement[_test].bml")      [0x009F1E60]
        └─> Worker Thread: CTricodClient Login (STATUS=5, SIGN_KEY) [0x00CBAA90]
              └─> <tricod_response><server sendinterval="N">...     [0x00CC22C0]
                    └─> Request_Schedule (STATUS=4/6) + GET ?aaa=   [0x00CBADD0 / 0x00CBB670]
                          └─> Court Load (0x00A11CB0 / 0x00BAA300): bind .\s<sid>_c<ckey> D3D textures
                                └─> Match Exit (0x0068E7D0) / Alt+F4 / WM_DESTROY (0x00B1D1A0):
                                      └─> sub_9F4450(cmd=11/12) -> AD_log.txt "SEND_SAVEDATA_SERVER"
                                            └─> Notify_Impression (STATUS=2, IMP_DATA) + Logout [0x00CBB410]
```

---

## 9. Session Phase Index: Which Volume Resolves Which Wire Step

A cross-reference so an implementer never has to guess where a given byte of a live session is specified:

| Phase | Trigger | Primary Wire Object | Specified In |
| :--- | :--- | :--- | :--- |
| **Patch / Self-update** | `FSLauncher.exe` start | HTTP `FSLauncherVck_TWN.vck` → `Launcher.mst` (`613` B `JcMsgList`) → `Fullfileinfo.patch` (`RC4-MD5`, build `23514`) → `libdfp.dll` deltas | Vol 9 §2.2, §2.3, §3 |
| **Child spawn** | Patch complete | `CreateProcessA("FreeStyle.exe", "<authIP>:<port>")` + `FSLauncherVck_TWN.vck` version gate | Vol 9 §1.2 |
| **Anti-cheat bootstrap** | `WinMain` | `HSInst.dll` `sub_10003FF0` reads `HSUpdate.env` (`348` B journal; `HSUpdate.exe` has no `.env` string) → `_AhnHS_HSUpdateEx(1017)` → `_AhnHS_InitializeA("203.73.22.88", 1017, "8AC69DCB2DC90E845A573344")` | Vol 9 §10.2, Vol 2 §1.1 |
| **Transport crypto** | TCP connect | Uncoded `C2S 10` → `S2C 11` (`skey@+3`, `ckey@+7`, both `^`-masked) → uncoded `C2S 12` | Vol 1 §2, Vol 10 §1 |
| **Integrity gate** | After `C2S 12` | `C2S 3407` (`4` B `int32 0`) ↔ `S2C 3408` (`8 + 84*N` B MD5 batches); `N == 0` releases `ui_pop_login.bml` | Vol 9 §4.2 |
| **Auth login** | Login UI submit | `C2S 15001` (`197` B, `"A187FC0631150D53"`) ↔ `S2C 1004` (`authTicket[21]`, `sessionKey[37]`) | Vol 3 (`15001`), Vol 5 (`1004`) |
| **Zone handoff** | Channel select | New socket → repeat `10/11/12` → `C2S 1003` (`246`/`226`/`176` B) or `C2S 1023` (`230`/`232`/`160` B) ↔ `S2C 1004` (`20` B) | Vol 3, Vol 5 |
| **Lobby / Shop / Club** | Layer enter | Mixed `C2S 3xxx–6xxx` ↔ `S2C 3xxx–6xxx`; generic branch semantics resolved per Volume 5–7 headings | Vol 3–7 |
| **Anti-cheat runtime** | Timer | `S2C 6381` → `C2S 6382`/`6387` (kick `6383`); `S2C 7071` → `C2S 7072` (`80` B) | Vol 2 §1.2, §1.3 |
| **Crash endpoint override** | Any lobby layer | `S2C 5202` `noticeType == 26` → installs `SetUnhandledExceptionFilter(0x00FD8860)` | Vol 9 §8 |
| **Match start / NAT** | Room ready | `S2C 32100..32114` (even) ↔ `C2S 32101..32115` (odd); `+0x08` selects RakNet / legacy UDP / ENet | Vol 8 §1 |
| **Host election** | `FSGameStartProcessMgr` state `7` | `CLogicLayer_Host` created (`vtable 0x010B0A20`), singleton `dword_11B607C` | Vol 8 §3, §5 |
| **Match traffic** | 60 Hz | `P2P 1000..20006`; host `switch` at `0x00A4BE60`, peers at `0x00A25300`/`0x00979E30`/`0x00989D30` | Vol 8 §3, §4, §5 |
| **Ball physics** | Shot/pass | `simulator.pak` `shoot_<sector>.bml` piecewise quadratics; verdict only via `P2P 1019` | Vol 9 §6.4, Vol 8 §5.3 |
| **Replay** | Match start (non-playback) | `.\replay\FsbReplay_YYYY_MM_DD_HH_MM_RRRR.rep`: `16` B header + `2` opaque containers (stride `256`/`16`) + `N × 138` B roster + `M` frames (`[u16 op][u32 len][u32 msSinceStart][CPacketComposer frame]`) | Vol 9 §12 |
| **Match end** | Buzzer | `P2P 6608` → `C2S 7051` → `S2C 7052` Extended Result (`0x007FE1C0` → `sub_7FF510`) | Vol 6, Vol 7 |
| **Crash upload** | SEH | `errorreport.dll` `C2S 10001…S2C 24003` over plaintext Lurker TCP | Vol 9 §8.1 |
| **Shutdown** | Alt+F4 / WM_DESTROY | `sub_9F4450(cmd=11/12)` → `AD_log.txt`, `BroadCast\YYYYMMDD.txt` flush | Vol 9 §9, Vol 5 (`S2C 5032`) |

### 9.1 Resolution Confidence Ledger (Passes 9–12)

| Artifact | Metric | Verified Against |
| :--- | :--- | :--- |
| Primary TCP `C2S` headings | `413` total, `0` still generic (all `238` former generics renamed or paired) | `###` headings + master table rows in Vol 3–4 |
| Primary TCP `S2C` headings | `526` total, `0` still generic (`248` resolved) | `###` headings + master table rows in Vol 5–7 |
| `S2C` master-table / heading alignment | `526/526` rows matched by opcode, `0` orphans | row-vs-heading key diff per file |
| `Launcher.mst` | `613/613` B consumed by reference decoder | byte-exact re-serialization |
| `HSUpdate.env` | `18/18` records **fully decrypted** to INI text; `key32 = v1 ^ ((v1 ^ v2) & 0xFF)` from the `10` B header; `348/348` bytes re-encrypt exactly | `HSInst.dll` `sub_10003FF0` + `sub_10003640` disassembly, plus byte-exact round-trip |
| `text_data.pak` | `9/9` tables, `4,099` `T_*` keys, `141` skills, `96` trainings, `87` action slots, `90` coach cards, `18` achievements | row counts extracted from `PGFN` payloads |
| `item_text.pak` | `1/1` table, `6,414` rows / `6,413` distinct `ItemCode` values and `290` non-empty `PakNum` values (not a verified archive count) | same |
| P2P host dispatch | `22/22` `switch` targets enumerated (`1000..1026`) | `0x00A4BE60` decompiled prologue |
| `S2C` payload-length census | `526/526` accounted: `296` nonzero-width test entries (including `3` string tails), `186` fixed-prefix + variable rows, `38` proven header-only, `4` length-parameterised, `2` formula/conditional (see §9.2) | master-table `Payload` column vs. per-section `READ`/`SKIP`/`PAD`/`ADV` rows, `526/526` table rows matched to a section heading |
| `CTCPPacketCoder` | `50/50` encode→decode round-trips over payload lengths `0..300` B | reference class Vol 1 §2.6 / §2.6.1 |
| `float16` codec | `20,000`-sample sweep, max abs error `0.007213` over `±16 m`; overflow wraps at `511.875` | Vol 1 §4.1 numeric-envelope table |
| `C2S` send contract | `946` literal-opcode `B_COM_SEND` call sites over `410` distinct opcodes + `5` variable-opcode sites; `413/413` documented headings accounted for (`3` non-`B_COM_SEND`: `10`, `12`, `32118`) | call-site census, Vol 1 §7.3 |
| `32118` telemetry guard | `949/949` call sites dead (guard variable only ever literal `0`; `0` live) | machine census, Vol 1 §2.7 / §7.1 |
| `CTCPPacketCoder` field image | `66/66` constant stores located; `10/10` key-extraction shifts matched to `tx_k1..k4`/`rx_k1..k4` | `0x00C73070`–`0x00C73480` + `objdump`, Vol 1 §2.3.1 |
| Coder arming order | `+0x08` (RX) armed **before** the plaintext `C2S 12`, `+0x04` (TX) after | `0x00C72F40` body, Vol 1 §2.3.2 |
| Frame-layer harness | `296/296` fixed + `38/38` header-only + `395/395` `C2S` coder round-trips (executed record; `9156` is now classified formula/variant — Vol 11 §3.2); `334` synthetic `.rep` records (`8,960` B) with `0` cursor desyncs; `296` is the historical size bucket, not `296` proven exact payloads | Vol 1 §2.6 coder + §3.2 composer executed over the Vol 10 §9.2 census — see Vol 11 |
| `CPacketComposer` envelope | `6/6` boundary cases reproduce (`16,379` accept / `16,380` reject / `4` B reject / `0`-B accept / corrupt-checksum reject) | Vol 1 §3.2.1 + §3.3.1 |
| P2P RX dispatcher census | `4` dispatchers, union `107` opcodes = `107` distinct `CPacketComposer` instantiations; `5` RX-only, `4` TX-only, `0` unaccounted | `case`-label count with switch bias (`+1001`/`+6501`), Vol 8 §3/§4.0.1 |
| `.rep` format | header + `2` counted containers + `N × 138` B roster + frames `[u16][u32][u32][5+len]` (`len` includes the 5-byte inner header) | `0x00A012D0`/`0x00A01360`/`0x00A022C0` bodies, Vol 9 §12 |
| P2P variable schemas | `0` `Var`-only cells left: `1101`/`6601`/`6704`/`6707`/`6708` now closed forms, `1300` bounded (`0..255`); `20005`/`20006` split into `4`/`8` B and `12` B with the `sub_A57A80` re-stamp proven | Vol 8 §4.0.2/§4.0.3 — composer/decomposer call accounting |

### 9.2 `S2C` Payload-Length Census (`526` handlers, all `3` volumes)

The `C2S` side is easy — every sender passes `(char *)&vM - (char *)&vN` as the length (Vol 1 §7). The `S2C` side has no such argument: the length the server must write is the **highest `offset + width` the handler ever touches**, plus whatever its loops consume. Volumes 05–07 §1 now carry a `Payload` column computed mechanically from each section's `READ`/`SKIP`/`PAD`/`ADV` rows. Seven **legacy accounting buckets** cover all `526` master-table entries; they do not by themselves prove full message sizes:

| Class | Count | Column shape | Meaning |
| :--- | ---: | :--- | :--- |
| Exact fixed | `296` | `` `N` B `` or fixed part + string | Historical test bucket: `293` plain nonzero `` `N` B `` cells plus `3` string-tail cells (`6212`, `9157`, `9158`); their `4`/`20`/`20` B are **not** complete fixed message lengths. |
| Fixed prefix + variable rows | `186` | `` `P` B + var rows (`4/15/33` B)`` | `P` is the reported fixed prefix; the parenthesized numbers summarize observed individual read widths, not necessarily complete record sizes or loop counts |
| Proven header-only | `38` | `` `0` B `` | handler dereferences zero payload bytes (`Verified 0-Byte Header-Only` note in the section) |
| Length-parameterised | `4` | `` `a3` B *(var)* `` / `` `a4` B *(var)* `` | `memcpy(dst, Src, a3)` / `(…, a4)` passthrough: `6386` (HackShield pre-login buffer), `6753`, `6762`, `8204` |
| Conditional | `1` | `` `4 + N·(53…59)` B `` | `6496` — `u32` count, then per record `1+1+4+name+4+1+4+name+4` where each name is `17` B or `20` B ⇒ `53` B (both `17`) … `59` B (both `20`) |
| Formula | `1` | `` `2 + 4·N` `` | `8713` — `u16` count then `N × (u16, u16)` for `7` independent slots |
| **Total** | **`526`** | — | `296 + 186 + 38 + 4 + 1 + 1` |

Distribution of the `334` sizes used by the historical framing test (`293` plain nonzero cells + `3` string-tail fixed parts + `38` zero cells). These are synthetic sample sizes, not necessarily valid full payloads or server output:

| Payload | Opcodes | Typical Shape |
| ---: | ---: | :--- |
| `4` B | `100` | single `u32` id / enum / result code |
| `8` B | `42` | `(u32, u32)` pair |
| `0` B | `38` | pure trigger / reply ack |
| `12` B | `23` | `3 × u32` |
| `1` B | `14` | `uint8` toggle |
| `16` B | `11` | `char[16]` or `4 × u32` |
| `2` B | `9` | `uint16` |
| `19` B | `8` | `char[15] + u32` |
| `20` B | `8` | `5 × u32` |
| `6` B | `8` | `3 × uint16` |
| `5` B | `7` | `uint8 + u32` result record |
| `15` B | `7` | `char[15]` id |
| … | | `44` distinct values, `43` of them non-zero |

For the `186` mixed-handler cells, the following are the six most frequent sets of **individual read widths**, not six proven complete record layouts:

| Per-row widths | Opcodes | Shape |
| :--- | ---: | :--- |
| `4` | `48` | individual `4`-byte reads |
| `4 / 15 / 33` | `30` | individual read widths `4`, `15`, `33` B |
| `4 / 15` | `12` | individual read widths `4`, `15` B |
| `1 / 4` | `10` | individual read widths `1`, `4` B |
| `2 / 4` | `9` | individual read widths `2`, `4` B |
| `1 / 2 / 4` | `8` | individual read widths `1`, `2`, `4` B |

Extremes worth knowing when sizing buffers:

| Bound | Opcode | Length | Note |
| :--- | :--- | ---: | :--- |
| Largest prefix in the build | `S2C 6080` | `487` B + var | channel-select → item purchase / detail popup |
| | `S2C 9311` | `305` B | largest *purely* fixed payload — `u32` + `char[301]` VSLobby world string |
| | `S2C 6009` | `240` B + var | channel select → join / enter response |
| | `S2C 9199` | `205` B | plaza advisory (`T_MSG_LEAGUE_002`) + roster |
| | `S2C 15010`, `5314` | `95` B + var | quest dialog result / group-battle advisory |
| Smallest non-zero exact | — | `1` B | `14` `uint8` toggles |
| Sum of `296` nonzero test widths | — | `3,950` B | `3,906` B from the `293` plain cells plus `44` B from three string fixed parts; not a total of complete payload lengths |

Four rules for an emulator follow:

1. **`0` B is intentional for `38` `S2C` opcodes** (`1302, 1503, 3018, 3052, 3514, 6055, 6060, 6076, 6086, 6171, 6360, 6453, 6877, 7013, 7071, 7095, 7101, 8017, 8064, 8107, 8280, 8281, 8302, 8352, 8405, 8408, 8431, 8610, 8803, 9191, 9201, 9256, 9265, 9322, 9450, 12002, 20000, 20001`). Those cells are documented as zero-byte in the cited handler analyses. A zero-length payload sent to a handler that reads data risks an out-of-bounds read; do not assume the framing layer makes an undersized body safe or that every failure necessarily corrupts the next frame boundary.
2. **A `41` B summary cell does not identify its fields.** Four cells are exactly `41` B: `6174` reads `u32 + u32 + char[33]`, but `6314`, `6315` and `6712` read `u8 + char[15] + char[21] + u32`. The `28` cells with a `41` B prefix plus variable reads must be checked individually; a shared numeric prefix is not proof of a shared wire layout. A fixed-width `memcpy` does not prove whether the sender's bytes contain a NUL.
3. **`var rows` is not a complete schema.** The listed numbers are individual widths recorded by the census; inspect the handler's branches, counts, string reads and advancement before constructing a packet. Do not assume every instance is a count-driven list.
4. **`487` B is the largest reported fixed prefix, not a maximum body length.** Variable portions can add bytes; the prefix alone does not establish a total bound or its relationship to the `16,379` B composer ceiling. Derive limits from each format and transport separately.
