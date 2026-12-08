# Volume 2: Anti-Cheat Subsystems, `CClientOption` Flags, Core Data Structures, & UI Layer Map
**Target Binary:** `FreeStyleU_DEVM.exe` (`TW 2013-04-16`)  
**Scope:** AhnLab HackShield (`EhSvc.dll`) interlock, `CSecureManager` (`0x00B0F650`) statistical/memory anti-cheat, all 208 `CClientOption` regional feature gates (`0x011B67F0`–`0x011B6B2C`), fixed-width string/struct conventions, `system_const.lua` enums, all 108 `CGameFactoryImp` UI Layer targets, the `game.cfg` (`TiXmlDocument`) / `Option.ini` persistence pair, and the `curse.pak` quick-chat table.

---
## 1. Anti-Cheat & Client Integrity Subsystems

FreeStyle `TW 2013-04-16` implements **three independent anti-cheat layers** on the wire:
1. **AhnLab HackShield Pro (`HackShield\EhSvc.dll`)** server challenge-response heartbeat (`S2C 6381` → `C2S 6382` / `C2S 6387`) and violation kicks (`S2C 6383`, `6386`, `6390`, `6392`, `8352`).
2. **`CSecureManager` (`0x00B0F650`) & Character Memory Audit** (`S2C 7071` → `C2S 7072`), verifying the 14 runtime ability stats, character height/scale scalar, and 5 `CSecureVar`-obfuscated gameplay counters.
3. **Client-Side Frame/Timer Speed-Hack Watchdog (`0x005A4B30`)**, which monitors `flt_11B13C8 > 50.0` and triggers local termination with `T_MSG_HS_023`.

### 1.1 AhnLab HackShield Initialization (`0x005C87D0` & `0x005A4F80` vs. Dead `0x005A4BE0`)

Because `m_hackShield_off == 0` (`dword_11B69E8`), `m_Hsserverinterlock == 1` (`dword_11B6844`), and `m_Hsconfignouse == 1` (`dword_11B684C`) in `TW 2013-04-16`, **AhnLab HackShield is fully active in both client initialization and server interlock** (note that `sub_5A4BE0` at `0x005A4BE0` with `1004` / `"AE4E1F007A8D1700"` has **`0` callers** in the binary and is unreferenced dead code):

1. **Stage A — `WinMain` (`0x005C9EF0`) Pre-Update (`sub_5C87D0` at `0x005C87D0`):** Calls `sub_CCFEE1` (`0x00CCFEE1`) with Taiwan `GameCode = 1017` (`0x03F9`) and timeout `600000`, storing the result to `dword_11B13D4`; that routine spawns `HackShield\HSUpdate.exe` via `CreateProcessA` inside `sub_CCD686` (`0x00CCD686`) with command line `"<dir>\HSUpdate.exe" <GameCode>`. **Correction (Pass 84):** the previous revision cited `_AhnHS_HSUpdateEx` (`0x00CCCF10`) — no such symbol exists in this statically-linked image and `0x00CCCF10` is `+0x224` of `0x00CCCCEC`, mid-instruction.
2. **Stage B — Post-Login Engine Startup (`0x0072CB10` → `sub_5A4F80` at `0x005A4F80`):** Because `dword_11B684C` (`m_Hsconfignouse`) is **`1`** in TW, `sub_5A4F80` bypasses `hs_config.pak` parsing and uses hardcoded Taiwan production credentials directly in C++ (which match the shipped `hs_config.pak` → `hs_config.bml` XML `<updateserver>TRUE</updateserver><gamekey>1017</gamekey><licensekey>8AC69DCB2DC90E845A573344</licensekey>`), invoking `_AhnHS_InitializeA` (`sub_C6BAE2`) followed by `_AhnHS_StartService`:

| Parameter | Active TW Value (`0x005C87D0` / `0x005A4F80`) | Notes |
| :--- | :--- | :--- |
| **DLL Path** | `<ExeDir>\HackShield\EhSvc.dll` | Loaded dynamically relative to `FreeStyleU_DEVM.exe`. |
| **Callback Function** | `sub_5A4310` (`0x005A4310`) | Handles local HackShield detection callbacks (`AHNHS_ACTAPC_*`); sets `byte_11B13CC = 1` on fatal violation. |
| **Update Server IP** | `"203.73.22.88"` | Hardcoded in `sub_5A4F80` (`m_Hsconfignouse == 1`). |
| **Game Code** | **`1017` (`0x03F9`)** | Hardcoded in both `sub_5C87D0` and `sub_5A4F80` (and in `hs_config.pak` → `hs_config.bml`); server `AntiCpXSvr.dll` loads **`HackShield.hsb`** (`11,368` B, magic `0x000F7045` — see [Volume 9 §10](09-launcher-bootstrap-http-and-pak-formats.md#10-hackshieldhsb-11368-bytes-anti-cheat-signature-container-and-hsupdateexe)). *(Legacy `1004` / `"AE4E1F007A8D1700"` exists only in dead `sub_5A4BE0`.)* |
| **License Key** | **`"8AC69DCB2DC90E845A573344"`** | Hardcoded 24-char ASCII license string in `sub_5A4F80` (and `hs_config.bml`), paired with `HackShield\HSUpdate.exe` (`[AHNHSUPDW]` @ `0x00CCD018`). |
| **Option Flags (`dwOption`)** | `42483134` (`0x02883D5E`) | Standard production bitmask. *(QA tournament bypass: if `dword_11B69E4 != 0` and `c:\windows\fsbtest\fsbtest.txt` begins with `"FSBTOURNAMETTEST"`, switches `dwOption` to `540094` / `0x00083DBE`.)* |
| **SpeedHack Sensing Ratio** | `1` (`AHNHS_SPEEDHACK_SENSING_RATIO_HIGHEST`) | Passed as 6th argument to `_AhnHS_InitializeA`. |

**Stage B's return-code table (`0x0072CB10`, verified Pass 128).** Stage B stores `sub_5A4F80`'s result in `dword_11B13D4`, sleeps `100` ms, then maps that code to a user-facing `T_MSG_HS_xxx` string before pushing it into the chat/notice pane. No other function reads `dword_11B13D4` for this purpose, so this is the complete table an emulator has to satisfy:

| `dword_11B13D4` | Message | Reached via |
| :--- | :--- | :--- |
| `0` | *(none — returns `1` immediately)* | `if ( dword_11B13D4 == 0 ) return 1;` |
| `66819` (`0x10503`), `67332` (`0x10704`) | *(none — returns `1` immediately)* | `if ( dword_11B13D4 == 66819 \|\| *(_DWORD *)v55 == 67332 ) return 1;` |
| `516` | `T_MSG_HS_031` | `if ( v31 == 516 )` |
| `258` | `T_MSG_HS_006` | `v31 -= 258` → `case 0` |
| `259` | `T_MSG_HS_001` | `v31 -= 258` → `case 1` |
| `261` | `T_MSG_HS_003` | `v31 -= 258` → `case 3` |
| `263` | `T_MSG_HS_004` | `v31 -= 258` → `case 5` |
| `518` | `T_MSG_HS_034` | `switch ( v31 ) { case 518 }` |
| `805306416` (`0x30000030`) | `T_MSG_HS_007` | `case 805306416` |
| `805306512` (`0x30000090`) | `T_MSG_HS_008` | `case 805306512` |
| `3` | `T_MSG_HS_035` | `if ( v31 <= 257 )` → `case 3` |
| `4` | `T_MSG_HS_005` | `case 4` |
| `257` | `T_MSG_HS_002` | `case 257` |
| anything else | `T_MSG_HS_009` | the shared `default:` / `LABEL_34` tail |

Two things this table makes explicit, both easy to get wrong from the prose alone:

* **The `258..516` arm is rebased, not absolute.** The `switch` runs on `v31 - 258`, so the messages `T_MSG_HS_006`/`_001`/`_003`/`_004` belong to `258`/`259`/`261`/`263`. A reader who takes `case 3` in that arm at face value will attribute `T_MSG_HS_003` to code `3` — which is *also* a real case, but in the `<= 257` arm, and it maps to `T_MSG_HS_035` instead. The two arms overlap in raw value and must not be merged.
* **`805306512` (`0x30000090`) is the `/ASRY` code.** It is the same `LastError` that `sub_CCD686` tests before `TerminateProcess(…, 1)`, so the relaunch described below and this message share one return value.

**The `/ASRY` self-recovery relaunch (verified Pass 55).** HackShield's engine is started, watched, and — on a specific failure — restarted in-process. The chain is:

`0x005C87D0` (init, timeout `600000` ms, GameCode `1017`) → `sub_CCFEE1` (`0x00CCFEE1`) → `sub_CCD018` (`0x00CCD018`) → **`sub_CCD686` (`0x00CCD686`)**.

`sub_CCD686` is the recovery driver. It calls `CreateProcessA` to launch the engine; if the engine reports `LastError == 0x30000090`, it calls `TerminateProcess(…, 1)` and then rewrites the *update* path rather than the game path: it formats `%s\Update` into `v29`, `%s\autoup.exe` into `FileName`, and probes that file with `CreateFileA`. **Only when `autoup.exe` exists** does it set `strcpy(v33, "/ASRY")` — itself assembled byte-by-byte at `0x00CCEF45`..`0x00CCEF68`, which is why no `.rdata` scan finds the string — format `"%s" %s` into `v24` (quoted `FileName` followed by the switch), and call `CreateProcessA` again — i.e. the relaunch target is `<ExeDir>\Update\autoup.exe /ASRY`, the standalone auto-updater. If `autoup.exe` is missing, the branch instead logs `CF_AU` and does not relaunch. Its own format strings are AhnLab recovery codes (`AU_MLWT`, `AU_RV`, `CE_SEHF`, `CE_SEHF_EAE`, `CF_AU`, `CM_SMS`, `CM_SMS_EAE`, `CP_AU`, `GECP_EC`, `GECP_EC_WHILE`), which is what identifies this as the anti-cheat's recovery path rather than generic process management.

An emulator that only stubs HackShield startup will not observe `/ASRY`; it appears only after a failed engine launch. It carries no wire semantics.


### 1.2 HackShield Wire Protocol (`6381`, `6382`, `6383`, `6386`, `6387`, `6390`, `6392`, `8352`)

| Opcode | Dir | Handler / Sender VA | Exact Payload Layout | Behavior & Error Codes |
| :--- | :---: | :--- | :--- | :--- |
| **`6381`** (`0x18ED`) | S2C | `0x005F8090` (Lobby/UI), `0x00A2F3D0` (Match), `0x00A67EC0` (VSLobby) | `uint8 reqBuf[payload_len]` (raw `AHNHS_TRANS_BUFFER` challenge, up to `400` bytes) | Passes server challenge to `_AhnHS_MakeResponse(reqBuf, payload_len, &respTransBuf)`. On success (`ret == 0`), replies with **`C2S 6382`**. On non-zero return (`ret != 0`) when `m_Hsserverinterlock == 1`, sends **`C2S 6387`**. |
| **`6382`** (`0x18EE`) | C2S | `0x008D04B0`, `0x00A67EC0` | `[uint16 respLen][uint8 respData[respLen]]` (`2 + respLen` bytes; max `402` bytes when `respLen == 400`) | Encrypted HackShield response buffer generated by `_AhnHS_MakeResponse`. |
| **`6387`** (`0x18F3`) | C2S | `0x008D04B0`, `0x00A67EC0` | `[int32 hsErrorCode]` (`4` bytes) | Reports local `_AhnHS_MakeResponse` failure code to the server. |
| **`6383`** (`0x18EF`) | S2C | `0x005F8190`, `0x00A2F4D0` | `[int32 hsVerifyErr]` (`4` bytes) | Server HackShield verification failure kick:<ul><li>`0x0001C040` (`114752`): `T_MSG_HS_023` (*在主程式中, HackShield無法正常運作.*)</li><li>`0x0001C041` (`114753`): `T_MSG_HS_024` (*主程式所傳送的封包為不正常.*)</li><li>`0x0001C042` (`114754`): `T_MSG_HS_025` (*主程式的執行檔被破解.*)</li><li>`0xE904003C` (`-385613812`) or `0xE904003E` (`-385613810`): `T_MSG_HS_036` (*FreeStyle.exe 檔案已被更動，遊戲連線失敗...*)</li><li>Default: `T_MSG_HS_026` (*無法分析主程式的回應訊息.*)</li></ul> |
| **`6386`** (`0x18F2`) | S2C | `0x006AD9F0` (`CInterfaceLayer_IDCheck`) | `uint8 raw[payload_len]` | Pre-login / IDCheck HackShield buffer verification hook. |
| **`6390`** (`0x18F6`) | S2C | `0x00A2F650`, `0x00A68380` | `[char gameId[15]][int32 hsVerifyErr]` (`19` bytes) | Broadcasts to room/match/VSLobby peers that player `gameId` was kicked by HackShield with error `hsVerifyErr` (`114752` / `114753` / `114754`). |
| **`6392`** (`0x18F8`) | S2C | `0x00A2F910`, `0x00A685E0` | `[char gameId[15]]` (`15` bytes) | Broadcasts to match/VSLobby peers that player `gameId` was kicked for suspected Speed Hack (`T_MSG_HS_013`: *偵測到疑似為Speed Hack的動作.*). |
| **`8352`** (`0x20A0`) | S2C | `0x005EEF70` | Empty (`0` bytes) | HackShield server response timeout disconnect (`T_MSG_HS_029`: *與Hackshield和伺服器回應時間超過,遊戲結束.*). |

---

### 1.3 In-Match Memory & Stat Audit (`S2C 7071` → `C2S 7072`, `0x00A2A940`)

During live matches (`CLogicLayer_Game`), the server may send **`S2C 7071` (`0x1B9F`)** (`0` payload bytes) at any time. Handler `sub_A2A940` (`0x00A2A940`) immediately inspects the local player's in-memory character object (`v16 = sub_5807F0(...)`) and replies with an **80-byte (`0x50`) `C2S 7072` (`0x1BA0`)** packet:

| Offset | Type | Count | Total Bytes | Field Name | Source Expression & Anti-Cheat Purpose |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `0x00` | `int32[14]` | `14` | `56` | `runtime_stats[14]` | `*(int32*)(charObj + 52 + 4*i)` for `i = 0..13` — all 14 live ability stats in client RAM (detects CheatEngine stat trainers). |
| `0x38` | `int32` | `1` | `4` | `char_height_scalar` | `(int)(*(float*)(*(uint32*)(charObj + 40) + 1224))` — character physical height / movement scale in RAM (detects giant/speed scale hacks). |
| `0x3C` | `uint32` | `1` | `4` | `sec_var_a3` | `sub_5BA950(charObj + 672, &v18, 3)` — `CSecureVar` bank A slot 3. |
| `0x40` | `uint32` | `1` | `4` | `sec_var_a4` | `sub_5BA950(charObj + 672, &v12, 4)` — `CSecureVar` bank A slot 4. |
| `0x44` | `uint32` | `1` | `4` | `sec_var_b0` | `sub_5BA950(charObj + 736, &v24, 0)` — `CSecureVar` bank B slot 0. |
| `0x48` | `uint32` | `1` | `4` | `sec_var_b1` | `sub_5BA950(charObj + 736, &v14, 1)` — `CSecureVar` bank B slot 1. |
| `0x4C` | `uint32` | `1` | `4` | `sec_var_b2` | `sub_5BA950(charObj + 736, &v19, 2)` — `CSecureVar` bank B slot 2. |

#### `CSecureManager` (`0x011B6B30`, `0x00B0F650`–`0x00B0FED0`) Internal Anti-Tamper Architecture

Global singleton `dword_11B6B30` (`CSecureManager`, constructor `0x00B0F650`, destructor `0x00B0F6F0` (the `CSecureManager` virtual dtor; the `0x00B0F700` cited by earlier revisions is `+0x10` of it, mid-instruction)) runs continuous local integrity and speed-hack checks alongside `CSecureVar`:
- **Dual-Clock Speed-Hack Detector (`0x00B0F760` / `0x00B0F8B0`):** Cross-checks `QueryPerformanceCounter` / `timeGetTime()` / `GetTickCount()` deltas over sliding windows to detect user-mode timer hooks (`SetSystemTimeAdjustment` / CheatEngine Speedhack).
- **Hook scanner does not exist in this build.** The previous revision claimed a "Loaded Module & Hook Scanner (`0x00B0FA10`–`0x00B0FED0`)" enumerating modules via `CreateToolhelp32Snapshot(TH32CS_SNAPMODULE, 0)` and verifying `WS2_32.dll`/`d3d9.dll`/`kernel32.dll` prologues against inline `0xE9` JMP / `0xFF 0x25` IAT detours. That code is not present: `0x00B0FA10`–`0x00B0FED0` is occupied by inlined math helpers (`sub_B0FAA0`…`sub_B0FEA0`) referencing no Toolhelp32/module API at all (`0x00B0FA10` is `+0xF0` of `sub_B0F920`, mid-instruction), and the image contains exactly one `CreateToolhelp32Snapshot` call — `sub_5C85B0` (`0x005C85B0`) with `TH32CS_SNAPPROCESS` (`2`) — a single-instance guard that detects a second running `FreeStyle.exe`. No import-prologue or inline-JMP/IAT detour verification was found in this build.

---

## 2. Complete `CClientOption` Regional Feature Table (`0x011B67F0`–`0x011B6B2C`)

**Constructor & Runtime Mutability Proof (Pass 111 — corrected):** Disassembly across the entire `.text` section (`0x00401000`–`0x0106C900`) confirms that `CClientOption` (`0x011B67F0`, `828` bytes) is initialised once at CRT startup by static constructor **`CClientOption::CClientOption` (`0x00AE8E10`**, selecting `country = 2` / `TWN`), reached via the `.rdata` static-ctor table (`sub_105CE60` at `0x0105CE60`; the VA occurs exactly once in the image, at `.rdata` `0x0106DC00` — file offset `0xC6DC00` — inside a zero-terminated group of aligned `.text` global-object ctors, pinned by `tools/crt-init-table.py`. The image is VM-packed, so this is inference from the image's initializer table, not a traced call chain — the volumes previously stated it as a plain fact (defect `73`)). **`0x005C8FB0` is not an empty stub:** the listing's `{ ; }` body hides a `GetPrivateProfileIntA` loop — called first by `WinMain` (`0x005C9EF0`, call site `0x005C9F03`) — that re-reads `119` `int32` option slots from `.\clientoption.opt` `[CLIENTOPTION]`, using the constructor value as the `nDefault` (e.g. slot `95` `m_Udpsizepacking` is read with default `1`). Verified from machine code by `tools/option-loader-keys.py` (`119` sites decoded, section and filename strings pinned to `CLIENTOPTION` / `.\clientoption.opt`; slot `158` never written by the loader, so the float32 gate survives any such file). No `.\clientoption.opt` ships in the audited `TW 2013-04-16` tree, so a stock install keeps every constructor value. Out of all **`208` fields** (`199` `int32`, `7` `uint8` byte flags at offsets `+680, +681, +692, +693, +740, +808, +809`, and `2` `float32` scalars at `+796 = -0.32f` & `+800 = 0.24f`), **`206` fields are written only by the constructor with no runtime writer anywhere in `.text`.** The loader adds `119` startup re-reads over a subset of those `206` (stock values unchanged; a custom `.\clientoption.opt` can change any of the `119`, including the `1`/`0` gate values). Two slots toggle *after* startup: slot `96` (`dword_11B6970`, `m_Onemanteam`, init `0`) via `sub_AE80A0` at `0x00AE80A0` (`C2S 40001` GM command `11`, sets `dword_11B6970 = 1`/`= 0`), and slot `112` (`dword_11B69B0`, `m_LogicTestMode`, init `0`, re-read from the opt with default `0`) via `0x00727290`, which sets `dword_11B69B0 = 1` (line `394949`) when the `LoadLogicTestMode` XML element parses to `1`. Note `sub_AE8040` — cited in earlier revisions — has **`0` call sites** in the TW build. **⚠ Pass 111 correction — the "immutability" determinism conclusion applies to a stock install only.** On a stock install (no `.\clientoption.opt` in the client root, `LoadLogicTestMode` unset, no GM command issued), every packet handler branch gated on `dword_11B6xxx` / `byte_11B6xxx` is deterministic for `TW 2013-04-16` except the two runtime-mutable slots `96` and `112` (of which `112` is load-bearing — see below). A custom `.\clientoption.opt` can silently retune any of the `119` loader slots at startup, including `95` (`m_Udpsizepacking`, float16 packing for the `1001`/`1018`/`1021` P2P senders) and `112`; an emulator that wants to replay a non-stock client must source those values from the opt file, not from this document.

- **`m_Onemanteam` (slot `96`)** only affects the One-Man-Team toggle reached via `C2S 40001` GM command `11`; it does not change wire layout.
- **`m_LogicTestMode` (slot `112`)** is read by the **P2P send function `sub_A1A8D0` (`0x00A1A8D0`)**, and it selects between two entirely different transmit paths:

**Three outcomes, not two.** An outer guard decides whether anything is sent at all; only if it passes does the `0x2F` test choose between loopback and real transmit. The full structure (see Volume `08` §3.2 for the same code, and `AUDIT-inventory.md` §26.3):

```c
/* state is the CLogicLayer instance returned by the interface object's +92 virtual;
   it is NOT dword_11B5ED8, which is the separate 70-dword replay-status singleton. */
if ( sub_A01000(dword_11B5ED8) != 2                                   /* replay status != 2 */
  && ( dword_11B687C /* m_Observer, =1 in TW */ == 0
     || *(_BYTE *)(state + 6744) == 0 ) )                             /* not spectator-viewing */
{
    if ( ((*(_DWORD *)(state + 4740) & 0x2F) != 0) || dword_11B69B0 == 1 )
    {
        /* test-mode path: local loopback, no datagram */
        sub_A4BDA0(a2);
    }
    else
    {
        /* normal path: compute length, hand to the network layer */
        sub_C6F4C0((int)a2);
        v5 = sub_C6F920(a2);
        sub_AEEFE0((int)sub_808D30(), buf, v5, 1u);
    }
}
/* else: return. NOTHING is sent — this is the third outcome. */
```

The third outcome — **silence** — applies when the replay status is `2` (playback in progress), or when `m_Observer == 1` and `+(state+6744) == 1`. Because `m_Observer` is `1` in the TW build, the second condition reduces to the `+6744` flag alone. An emulator that models only loopback-vs-transmit will emit P2P traffic during playback and during spectator view, where the shipped client emits none.

**What `& 0x2F` means.** The mask is `0b00101111` — bits `0`, `1`, `2`, `3`, `5`. Only bits `0`–`2` are ever written, each by an identified single-play entry point: `0x01` by single-play setup (`0x006FE7A0`), `0x02` by `CInterfaceLayer_Lobby::Singleplay_Mission` (`0x006FE4B0`, stores `2`), and `0x04` by `CInterfaceLayer_Lobby::Singleplay_VsCom` (`0x006FE1C0`, stores `1028`). Bits `3` and `5` are defensive width with no writer in this build.

The mask **deliberately excludes** `0x40` (bit `6`, three writers) and `0x80` (bit `7`, the Practice/Tutorial flag). Practice and Tutorial therefore do **not** trigger loopback — they use the real network path, which is correct: a practice court is still a networked court, whereas single-play has no peer to send to.

**What the test-mode path actually does (Pass 44).** Following `sub_A4BDA0` (`0x00A4BDA0`) through: its entire body is `15` lines and contains **zero network calls**. It constructs a `CPacketDecomposer` over the outgoing packet, then calls **`sub_A4BE60` (`0x00A4BE60`) — the Host dispatcher documented in Vol `03`, which handles `72` opcodes** (`case 1000`, `1001`, `1003`, `1004`, `1007`…). `sub_A4BE60` in turn has `238` lines and contains **`0`** occurrences of `sendto`, `WSASend`, `sub_AEEFE0`, or `sub_A1A8D0`.

So `m_LogicTestMode == 1` is a **fully local loopback**: every "outgoing" P2P packet is parsed as a received packet and dispatched straight into the client's own Host handler, with **no datagram leaving the process**. This is the offline logic-test harness the XML name promises.

A re-implementation that assumes the normal network path will diverge if the client loaded a `LoadLogicTestMode` XML whose element parses to `1`. `m_LogicTestMode` is `0` in a clean install (constructor sets it), so the network path is the default — but unlike every other option it is **not** guaranteed by construction, and it replaces transmission rather than merely gating a UI or physics branch. An emulator talking to a client in this mode sees **no traffic at all** and must not interpret that silence as a stall or a protocol error.

| Index | Global VA | Offset | Option Name | TW Value | Protocol & Wire Layout Impact |
| :---: | :--- | :---: | :--- | :---: | :--- |
| `0` | `0x011B67F0` | `+0` (`0x000`) | `m_Client_pak_use` | **`1`** | Mounts `PGFN` v2 `.pak` archives, enables `XOR 0xFF` `.bml` decryption (`0x0058E1D0`), and enables `XOR 0x98` licensed `.mp3` BGM decryption (`0x005610D0` → `AIL_quick_load_mem` in `0x005597A0`); see [Volume 09 §6.2](09-launcher-bootstrap-http-and-pak-formats.md). |
| `1` | `0x011B67F4` | `+4` (`0x004`) | `m_bIsTestOptionEabled` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `2` | `0x011B67F8` | `+8` (`0x008`) | `m_bIsAdvertisementEnabled` | **`1`** | Compiled `1` in `0x00AE8E10`, gating `CADManager` (`0x011B5358`) + `CTricodClient` (`Tricod Client SDK v2.5` IGA HTTP/XML; Volume 9 §9). *Note: Remains dormant at TW runtime because `Auth S2C 1004` (`0x0072AF20`) passes `sub_5B86D0()` (`*(int32*)(CInfoSys+6012) == 0`, `0` writers) to `0x009F3D30`, which requires `regionCode in {1, 3}`.* |
| `4` | `0x011B6800` | `+16` (`0x010`) | `m_bIsEchoPacketEnabled` | **`1`** | Match P2P echo packet gate (`CLogicLayer_Game` `0x00A15760`, `0x00A37200`). (`2` xrefs across `2` fns). |
| `5` | `0x011B6804` | `+20` (`0x014`) | `m_b3SecViolation` | **`1`** | **ACTIVE (`1`)**: Enables 3-second paint violation timer & `P2P 6630` broadcast. |
| `6` | `0x011B6808` | `+24` (`0x018`) | `opt_idx_6` | **`0`** | Channel character-slot pagination toggle (`CInterfaceLayer_Channel` `0x0061B360`, `button_character_right`). (`2` xrefs across `1` fns). |
| `7` | `0x011B680C` | `+28` (`0x01C`) | `opt_idx_7` | **`1`** | Mission / Daily Quest system master gate (`mission_icon6.bml`; gates `C2S 15004, 15009` & `S2C 15005, 15006, 15010`). (`188` xrefs across `88` fns). |
| `8` | `0x011B6810` | `+32` (`0x020`) | `opt_idx_8` | **`0`** | Fame / Reputation emblem display (`vartexture_fame_small`, `vartexture_levelemblem` in `CInterfaceLayer_Result` / `UserInfo`). (`30` xrefs across `14` fns). |
| `9` | `0x011B6814` | `+36` (`0x024`) | `m_Airball` | **`1`** | Airball shot-trajectory physics modifier (`0x0049BDC0`). (`1` xrefs across `1` fns). |
| `10` | `0x011B6818` | `+40` (`0x028`) | `m_Bandwidthcheck` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `11` | `0x011B681C` | `+44` (`0x02C`) | `m_Bannermode` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `12` | `0x011B6820` | `+48` (`0x030`) | `m_Basicskillslotextension` | **`1`** | **ACTIVE (`1`)**: Enables expanded basic skill slot array fields in skill inventory & equip packets (`6200`–`6225`). |
| `13` | `0x011B6824` | `+52` (`0x034`) | `m_Belittlenormalchat` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `14` | `0x011B6828` | `+56` (`0x038`) | `m_Blockeddunklocusmod` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `15` | `0x011B682C` | `+60` (`0x03C`) | `m_Blockedshootlocusmod` | **`1`** | Blocked jump-shot locus trajectory modifier (`0x00A50180`). (`3` xrefs across `1` fns). |
| `16` | `0x011B6830` | `+64` (`0x040`) | `m_Clubbutton` | **`0`** | ItemShop club shortcut button toggle (`CInterfaceLayer_ItemShop` `0x006D0820`). (`1` xrefs across `1` fns). |
| `17` | `0x011B6834` | `+68` (`0x044`) | `m_Decreasenicepassprob` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `18` | `0x011B6838` | `+72` (`0x048`) | `m_Dreamaifile` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `19` | `0x011B683C` | `+76` (`0x04C`) | `m_Driveinteamcheck` | **`0`** | Drive-in teammate collision check (`CLogicCharacter` `0x004B73C0`, `0x004BA640`). (`6` xrefs across `3` fns). |
| `20` | `0x011B6840` | `+80` (`0x050`) | `m_Extendroompositionset` | **`1`** | **ACTIVE (`1`)**: Extended position-filter / slot fields in room creation & room info packets — wire-field remap only in the `S2C 8002` handler `sub_A8B1B0` (`0x00A8B1B0`): `dword_11B6840 != 0` rewrites slot positions `20`/`30` → `18` and `21`/`31` → `19` (Vol 07 §8002). The previously cited `S2C 6022`/`S2C 7005` do not exist and `C2S 7004` is an unlabelled `In-Game Match` push carrying no slot-position field |
| `21` | `0x011B6844` | `+84` (`0x054`) | `m_Hsserverinterlock` | **`1`** | **ACTIVE (`1`)**: Enables server-driven AhnLab HackShield heartbeat (`S2C 6381` -> `C2S 6382` / `C2S 6387`). |
| `22` | `0x011B6848` | `+88` (`0x058`) | `m_Hsupdateex` | **`0`** | Disabled (`0`) in `0x005A4F80` (`WinMain` already runs `_AhnHS_HSUpdateEx` at `0x005C87D0` with `GameCode = 1017`). |
| `23` | `0x011B684C` | `+92` (`0x05C`) | `m_Hsconfignouse` | **`1`** | **ACTIVE (`1`)**: In `0x005A4F80`, skips `hs_config.pak` parsing and hardcodes Taiwan `"203.73.22.88"`, `GameCode = 1017`, and `LicenseKey = "8AC69DCB2DC90E845A573344"` directly in C++ (matching `hs_config.pak` → `hs_config.bml`; `0x005A4BE0` with `1004` is dead code). |
| `24` | `0x011B6850` | `+96` (`0x060`) | `m_Ingameadvantage` | **`0`** | In-game score-deficit advantage modifier (`0x0053C7A0`). (`1` xrefs across `1` fns). |
| `25` | `0x011B6854` | `+100` (`0x064`) | `m_Instanttournament` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `26` | `0x011B6858` | `+104` (`0x068`) | `m_Interceptloseballevent` | **`1`** | Pass-intercept loose-ball event gate (`CLogicCharacter` / `PlayGround` `0x004A2BE0`, `0x004A3E20`). (`12` xrefs across `12` fns). |
| `27` | `0x011B685C` | `+108` (`0x06C`) | `m_Intro` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `28` | `0x011B6860` | `+112` (`0x070`) | `m_Korlogic` | **`0`** | Korea-specific character physics branch (`CLogicCharacter` `0x004DF450`). (`1` xrefs across `1` fns). |
| `29` | `0x011B6864` | `+116` (`0x074`) | `m_Koreafatigue` | **`1`** | Korea anti-addiction / fatigue notice gate (`CInterfaceLayer_Login` `0x007270D0`). (`1` xrefs across `1` fns). |
| `30` | `0x011B6868` | `+120` (`0x078`) | `m_Levelemblem` | **`0`** | Player level-emblem badge rendering (`CInterfaceLayer_Channel` / `UserListClub`). (`62` xrefs across `39` fns). |
| `31` | `0x011B686C` | `+124` (`0x07C`) | `m_Matchmaking` | **`1`** | **ACTIVE (`1`)**: Enables automated matchmaking queue opcodes (`8400`–`8520`, `9400`–`9455`). |
| `32` | `0x011B6870` | `+128` (`0x080`) | `m_Maxshootprob` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `33` | `0x011B6874` | `+132` (`0x084`) | `m_Newusersupport` | **`1`** | New-user support channel UI (`CInterfaceLayer_ChannelList` `ui_pop_channel_list.bml`). (`6` xrefs across `6` fns). |
| `34` | `0x011B6878` | `+136` (`0x088`) | `m_Reverseepisode` | **`0`** | Reverse episode stage ordering (`CInterfaceLayer_Episode` `0x0092BC60`, `0x0092D500`). (`3` xrefs across `2` fns). |
| `35` | `0x011B687C` | `+140` (`0x08C`) | `m_Observer` | **`1`** | **ACTIVE (`1`)**: Enables Observer mode & `CObserverSystem` (`8060`–`8065`, Observer TCP `9000`–`9009`). |
| `36` | `0x011B6880` | `+144` (`0x090`) | `m_Quickjoin` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `37` | `0x011B6884` | `+148` (`0x094`) | `m_Shout` | **`0`** | Legacy megaphone / shout chat UI (`CInterfaceLayer_ClubLobby` / `CInterfaceLayer_Game`). (`11` xrefs across `11` fns). |
| `38` | `0x011B6888` | `+152` (`0x098`) | `m_Specialcharleveldivision` | **`0`** | Special character creation level-tier split (`CInterfaceLayer_PopupCreate` `0x00795440`). (`1` xrefs across `1` fns). |
| `39` | `0x011B688C` | `+156` (`0x09C`) | `m_Specialsoundoff` | **`1`** | Suppress special voice callouts (`_goodjob`, `_niceassist` in `CInterfaceLayer_Game` `0x005B0B40`). (`9` xrefs across `5` fns). |
| `40` | `0x011B6890` | `+160` (`0x0A0`) | `m_Useresultex` | **`1`** | **ACTIVE (`1`)**: Routes `S2C 7052` match result parsing through `sub_7FF510` (Extended Result Screen with `31B` per-player stat rows & `120B` reward breakdown). |
| `41` | `0x011B6894` | `+164` (`0x0A4`) | `m_Veil` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `42` | `0x011B6898` | `+168` (`0x0A8`) | `m_Windowfullmodequickchange` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `43` | `0x011B689C` | `+172` (`0x0AC`) | `m_Wintertest` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `44` | `0x011B68A0` | `+176` (`0x0B0`) | `m_Wondergirls` | **`1`** | Wonder Girls celebrity character pack gate (`CInterfaceLayer_Channel` / `ItemShop` `0x006125F0`, `0x006D0820`). (`5` xrefs across `3` fns). |
| `45` | `0x011B68A4` | `+180` (`0x0B4`) | `m_Runandgun` | **`0`** | Run-and-Gun fast-break mode physics (`CLogicCharacter` `0x0048F5C0`). (`36` xrefs across `17` fns). |
| `46` | `0x011B68A8` | `+184` (`0x0B8`) | `m_Sosimblock` | **`1`** | Timid/soft-block (`Sosimblock`) physics modifier (`CLogicCharacter` `0x004E89B0`, `0x004E9590`). (`54` xrefs across `12` fns). |
| `47` | `0x011B68AC` | `+188` (`0x0BC`) | `m_Banneduserchat` | **`1`** | Muted/banned-user chat filter (`CInterfaceLayer_Game`, `S2C 5002, 9158`). (`11` xrefs across `7` fns). |
| `48` | `0x011B68B0` | `+192` (`0x0C0`) | `m_Billingerror` | **`0`** | Billing error alert handler gate (`S2C 6062`, `0x00458200`, `0x0064AF20`). (`18` xrefs across `9` fns). |
| `49` | `0x011B68B4` | `+196` (`0x0C4`) | `m_Cashbuttonoff` | **`1`** | Disable Cash Charge UI button (`button_cash_charge` / `button_channel_cash_charge` hidden when `1`). (`12` xrefs across `12` fns). |
| `50` | `0x011B68B8` | `+200` (`0x0C8`) | `m_Channellistpage` | **`0`** | Paginated channel list selector (`CInterfaceLayer_ChannelList` `0x00632C50`). (`4` xrefs across `1` fns). |
| `51` | `0x011B68BC` | `+204` (`0x0CC`) | `m_Characterlock` | **`0`** | Character slot lock button (`CInterfaceLayer_Channel` `button_charlock`). (`5` xrefs across `4` fns). |
| `52` | `0x011B68C0` | `+208` (`0x0D0`) | `m_Chatclipboard` | **`0`** | Allow clipboard copy/paste in `CGUITextScroll` chat (`0x00C55AC0`, `0x00C62FE0`). (`2` xrefs across `2` fns). |
| `53` | `0x011B68C4` | `+212` (`0x0D4`) | `m_Chinabalance` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `54` | `0x011B68C8` | `+216` (`0x0D8`) | `m_Chinafatigue` | **`0`** | China anti-addiction fatigue timer (`CFrameTask` `0x00595100`). (`1` xrefs across `1` fns). |
| `55` | `0x011B68CC` | `+220` (`0x0DC`) | `m_Chinalogic` | **`1`** | **ACTIVE (`1`)**: Activates shared CN/TW gameplay/protocol logic branches (e.g., `C2S 15001` 197B login, `C2S 1003` 226B/246B game login). |
| `56` | `0x011B68D0` | `+224` (`0x0E0`) | `m_Chinarookie` | **`0`** | China rookie friend/interest UI restriction (`CInterfaceLayer_UserInfo` `0x0086BE00`). (`2` xrefs across `2` fns). |
| `57` | `0x011B68D4` | `+228` (`0x0E4`) | `m_Chinashout` | **`1`** | Regional megaphone shout buttons (`button_chat_shout_org` / `button_chat_shout_red`). (`35` xrefs across `20` fns). |
| `58` | `0x011B68D8` | `+232` (`0x0E8`) | `m_Chinabugfixlogic` | **`1`** | China character state bugfix branch (`0x004D1DA0`, `0x004E2710`). (`2` xrefs across `2` fns). |
| `59` | `0x011B68DC` | `+236` (`0x0EC`) | `m_Chnppladidas` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `60` | `0x011B68E0` | `+240` (`0x0F0`) | `m_Clubleagueresult` | **`0`** | Club league tattoo/point result panel (`CInterfaceLayer_Result` `sprite_clubpoint_back`). (`10` xrefs across `3` fns). |
| `61` | `0x011B68E4` | `+244` (`0x0F4`) | `m_Createcharlevel` | **`0`** | Create-character starting level balloon (`CInterfaceLayer_CreateChar_2` `0x006605A0`). (`1` xrefs across `1` fns). |
| `62` | `0x011B68E8` | `+248` (`0x0F8`) | `m_Edittextbox` | **`1`** | Enhanced IME edit-textbox input mode (`0x00C62FE0`). (`1` xrefs across `1` fns). |
| `63` | `0x011B68EC` | `+252` (`0x0FC`) | `m_Gmfunction` | **`0`** | GM chat kick commands (`kick`, `kickall`; gates `C2S 5507` & `S2C 5504`). (`4` xrefs across `3` fns). |
| `64` | `0x011B68F0` | `+256` (`0x100`) | `m_Hackshielduserutil` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `65` | `0x011B68F4` | `+260` (`0x104`) | `m_Hidecash` | **`0`** | Hide Cash currency display (`CInterfaceLayer_Channel` / `UserInfo`, `S2C 6077`). (`14` xrefs across `13` fns). |
| `66` | `0x011B68F8` | `+264` (`0x108`) | `m_Hidepbuttonincharinfo` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `67` | `0x011B68FC` | `+268` (`0x10C`) | `m_Itemlock` | **`0`** | Inventory item-lock UI (`CInterfaceLayer_MyItemShop` `0x0073DAB0`, `0x00746100`). (`4` xrefs across `3` fns). |
| `68` | `0x011B6900` | `+272` (`0x110`) | `m_Pauseitem` | **`1`** | In-match tactical pause/timeout item (`CInterfaceLayer_Game` `0x00693B40`, gates `C2S 4129`). (`1` xrefs across `1` fns). |
| `69` | `0x011B6904` | `+276` (`0x114`) | `m_Privateroomview` | **`0`** | Private/passworded room visibility filter (`S2C 3002, 8002`, `0x00709E00`). (`10` xrefs across `6` fns). |
| `70` | `0x011B6908` | `+280` (`0x118`) | `m_Publisher` | **`0`** | Set to `0` (`Wasabii` / Cayenne Tech Taiwan default publisher index). |
| `71` | `0x011B690C` | `+284` (`0x11C`) | `m_Readybutton` | **`0`** | Explicit Ready/ReadyCancel room button mode (`CInterfaceLayer_Room`, `S2C 4010, 6017, 6025`). (`26` xrefs across `14` fns). |
| `72` | `0x011B6910` | `+288` (`0x120`) | `m_Specialteam` | **`0`** | Disabled (`0`): Disables legacy Special Team mode branch in `C2S 1003` (uses `226B` branch instead of `246B` unless special mode active). |
| `73` | `0x011B6914` | `+292` (`0x124`) | `m_Statnum12` | **`1`** | **ACTIVE (`1`)**: Selects 12-stat character attribute layout (`i16[12]`) instead of 14-stat layout in character creation, info, shop, and lobby packets. |
| `74` | `0x011B6918` | `+296` (`0x128`) | `m_Versioncheck` | **`1`** | Pre-login client version handshake gate (`0x00727FB0`, gates `C2S 3407` → `S2C 3408`); opcode `3` does not exist anywhere in the wire tables/binary. (`1` xrefs across `1` fns). |
| `75` | `0x011B691C` | `+300` (`0x12C`) | `m_3pointshootprob` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `76` | `0x011B6920` | `+304` (`0x130`) | `m_Collisionslowcheck` | **`1`** | Character collision slowdown check (`CLogicCharacter` `0x00484EC0`). (`1` xrefs across `1` fns). |
| `77` | `0x011B6924` | `+308` (`0x134`) | `m_Courticoninvisible` | **`0`** | Hide court icon in Ranking screen (`CInterfaceLayer_Rank` `0x007D0ED0`). (`2` xrefs across `2` fns). |
| `78` | `0x011B6928` | `+312` (`0x138`) | `m_Lagpivotend` | **`1`** | Lag-compensated pivot-end state fix (`0x0052BC60`). (`1` xrefs across `1` fns). |
| `79` | `0x011B692C` | `+316` (`0x13C`) | `m_Macrochatforcash` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `80` | `0x011B6930` | `+320` (`0x140`) | `m_Taiwanbalance` | **`1`** | **ACTIVE (`1`)**: Activates Taiwan-specific gameplay balance & physics parameters. |
| `81` | `0x011B6934` | `+324` (`0x144`) | `m_Taiwandivanim` | **`0`** | Taiwan division animation variant (`0x005F6DA0`). (`1` xrefs across `1` fns). |
| `82` | `0x011B6938` | `+328` (`0x148`) | `m_Cashchargeweblink` | **`0`** | Open external web browser on Cash Charge click (`button_cash_charge` in Shop/Channel). (`12` xrefs across `12` fns). |
| `83` | `0x011B693C` | `+332` (`0x14C`) | `m_Defaultwindowmode` | **`0`** | Default windowed-mode startup flag (`CWindowSysWin32Imp` `0x005948E0`, `CDInput` `0x00437D50`). (`4` xrefs across `4` fns). |
| `84` | `0x011B6940` | `+336` (`0x150`) | `m_Gacha` | **`0`** | Disabled (`0`): Hides legacy Gacha button (`button_gacha`); Taiwan uses Random Card / Capsule / Golden Ball systems instead. |
| `85` | `0x011B6944` | `+340` (`0x154`) | `m_Removeclubtatoopoint` | **`0`** | Hide club tattoo/league point UI on match result (`CInterfaceLayer_Result` `0x007F1EB0`). (`2` xrefs across `1` fns). |
| `86` | `0x011B6948` | `+344` (`0x158`) | `m_Weblogin` | **`0`** | Disabled (`0`): Uses in-client login screen (`C2S 15001`) by default unless CLI token is supplied. |
| `87` | `0x011B694C` | `+348` (`0x15C`) | `m_Extendplaybgm` | **`1`** | Extended BGM playback across court/channel transitions (`CRenderLayer_Game` `0x005822D0`). (`7` xrefs across `6` fns). |
| `88` | `0x011B6950` | `+352` (`0x160`) | `m_Fullcourtchange` | **`0`** | Full-court mode switch option (`0x00831840`). (`1` xrefs across `1` fns). |
| `89` | `0x011B6954` | `+356` (`0x164`) | `m_Skillslot10addbugbix` | **`0`** | 10-slot skill expansion bugfix (`S2C 6116` handler `0x00762260`). (`1` xrefs across `1` fns). |
| `90` | `0x011B6958` | `+360` (`0x168`) | `m_Thailoading` | **`0`** | Thailand loading screen layout (`CInterfaceLayer_Loading` `0x006E76A0`). (`1` xrefs across `1` fns). |
| `91` | `0x011B695C` | `+364` (`0x16C`) | `m_Thairesultppl` | **`0`** | Thailand result screen PPL banner (`CInterfaceLayer_Result` `vartexture_result_ppl`). (`1` xrefs across `1` fns). |
| `92` | `0x011B6960` | `+368` (`0x170`) | `m_Clubbuttonoff` | **`0`** | Disable Club UI buttons (`button_club`, `button_club_rank` in Shop/ItemPopup). (`12` xrefs across `10` fns). |
| `93` | `0x011B6964` | `+372` (`0x174`) | `m_Clubresourceoff` | **`0`** | Disable Club resources & tabs (`C2S 7415`, `CInterfaceLayer_ChannelList` `button_club`). (`8` xrefs across `8` fns). |
| `94` | `0x011B6968` | `+376` (`0x178`) | `m_Eportscardoff` | **`0`** | Disable e-Sports card UI (`CInterfaceLayer_ItemShop` / `Lobby`). (`7` xrefs across `7` fns). |
| `95` | `0x011B696C` | `+380` (`0x17C`) | `m_Udpsizepacking` | **`1`** | **ACTIVE (`1`)**: Compresses 3D position/velocity floats to custom 16-bit `float16` (`[1s / 4e(bias 7) / 11m]`) in `P2P 1001` (`3*u16`), `P2P 1018` (`9*u16`), and `P2P 1021` (`5*u16`). Startup `[CLIENTOPTION]` loader `sub_5C8FB0` re-reads it from `.\clientoption.opt` with default `1` (Pass 111); a stock install keeps `1`. |
| `96` | `0x011B6970` | `+384` (`0x180`) | `m_Onemanteam` | **`0`** *(mutable)* | Initialized to `0` in `0x00AE8E10`; **one of the two runtime-mutable slots** (written by `0x00AE80A0`, reached from `C2S 40001` GM cmd `11`; the `0x00AE8040` cited by earlier revisions (`+0xC0` of `0x00AE7F80`, mid-instruction) has **`0` call sites** and is not a mutator). Slot `112` is the other — see §2. |
| `97` | `0x011B6974` | `+388` (`0x184`) | `m_SequentPopup` | **`1`** | Sequential modal popup queue (`CInterfaceLayer_Popup` `0x00782BA0`, `0x00783950`). (`16` xrefs across `11` fns). |
| `98` | `0x011B6978` | `+392` (`0x188`) | `m_EmoticonDefaultOn` | **`0`** | Enable chat emoticons by default (`0x005AA590`). (`1` xrefs across `1` fns). |
| `99` | `0x011B697C` | `+396` (`0x18C`) | `m_AlphabetUse` | **`0`** | Force Gulim / ASCII alphabet font fallback (`0x00C3CE70`, `0x00C3D940`). (`3` xrefs across `2` fns). |
| `100` | `0x011B6980` | `+400` (`0x190`) | `m_ChinaBackground` | **`0`** | China background theme & 3vs3/challenge buttons (`chn_1.png`, gates `C2S 8221, 8251`). (`10` xrefs across `9` fns). |
| `101` | `0x011B6984` | `+404` (`0x194`) | `m_ChinaMDHackProtect` | **`0`** | Disabled (`0`): Selects standard AhnLab `_AhnHS_MakeResponse` in `C2S 6382` (`[u16 len, u8[len]]`). |
| `102` | `0x011B6988` | `+408` (`0x198`) | `m_StealCompetitionLoseBallEvent` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `103` | `0x011B698C` | `+412` (`0x19C`) | `m_LowJumpRebound` | **`1`** | Low-jump rebound physics modifier (`0x0050ED70`, `0x0050F470`). (`3` xrefs across `3` fns). |
| `104` | `0x011B6990` | `+416` (`0x1A0`) | `m_Interceptloseballevent2` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `105` | `0x011B6994` | `+420` (`0x1A4`) | `m_TwoStepModify` | **`1`** | Two-step layup animation/physics modifier (`0x004A1DF0`, `0x004CE300`). (`2` xrefs across `2` fns). |
| `106` | `0x011B6998` | `+424` (`0x1A8`) | `m_TurnAroundFadeAwayModify` | **`1`** | Turn-around fadeaway shot modifier (`0x004A2290`, `0x004BEBC0`). (`5` xrefs across `2` fns). |
| `107` | `0x011B699C` | `+428` (`0x1AC`) | `m_DoubleClutch2Modify` | **`1`** | Double-clutch 2 shot modifier (`0x004D1DA0`). (`3` xrefs across `1` fns). |
| `108` | `0x011B69A0` | `+432` (`0x1B0`) | `m_TipInModify` | **`1`** | Tip-in rebound shot modifier (`0x00512960`). (`1` xrefs across `1` fns). |
| `109` | `0x011B69A4` | `+436` (`0x1B4`) | `m_PowerForwardBalance` | **`1`** | Power Forward (`PF`) class balance modifier (`CLogicCharacter` `0x004B73C0`, `0x004BA640`). (`4` xrefs across `4` fns). |
| `110` | `0x011B69A8` | `+440` (`0x1B8`) | `m_Replay` | **`1`** | Match Replay recording & `CInterfaceLayer_ReplayRoom` playback (`C2S 7103, 8063`, `S2C 6025, 6082, 8070`). (`60` xrefs across `48` fns). |
| `111` | `0x011B69AC` | `+444` (`0x1BC`) | `m_KBLCharacter` | **`0`** | KBL (Korean Basketball League) character pack (`sap_kbl` in `0x0057C720`). (`1` xrefs across `1` fns). |
| `112` | `0x011B69B0` | `+448` (`0x1C0`) | `m_LogicTestMode` | **`0`** *(mutable)* ⚠ | Offline `LoadLogicTestMode` XML court/game harness (`CInterfaceLayer_Login` `0x00727290`). (`5` xrefs across `5` fns). **⚠ Pass 43: this is the SECOND runtime-mutable slot, not immutable.** `0x00727290` writes `dword_11B69B0 = 1` (line `394949`) when the loaded XML element parses to `1`; any other value causes an early `return 0`. Both `0` and `1` are therefore reachable at runtime, and the court/game harness branch is live whenever the XML is present. **⚠ Pass 111:** startup `[CLIENTOPTION]` loader `sub_5C8FB0` also re-reads this slot from `.\clientoption.opt` with default `0`. |
| `113` | `0x011B69B4` | `+452` (`0x1C4`) | `m_FullObserver` | **`1`** | **ACTIVE (`1`)**: Enables full-featured Observer camera, live match spectator list, and delayed broadcast controls. |
| `114` | `0x011B69B8` | `+456` (`0x1C8`) | `m_NewBMVIP` | **`1`** | **ACTIVE (`1`)**: Enables VIP / VVip membership status bytes & bonus reward fields in lobby/shop/result packets. |
| `115` | `0x011B69BC` | `+460` (`0x1CC`) | `m_RankingResetItem` | **`0`** | Ranking record reset item gate (`S2C 6154`, `0x007D3550`). (`5` xrefs across `1` fns). |
| `116` | `0x011B69C0` | `+464` (`0x1D0`) | `opt_idx_116` | **`0`** | KARA K-Pop celebrity character pack (`sap_kara`, `c_female_1.sap` in `0x0057C720`). (`6` xrefs across `3` fns). |
| `117` | `0x011B69C4` | `+468` (`0x1D4`) | `m_ShoutLengthLimitBugFix` | **`0`** | Megaphone shout byte-length limit fix (`S2C 10022`, `CInterfaceLayer_Result`). (`11` xrefs across `11` fns). |
| `118` | `0x011B69C8` | `+472` (`0x1D8`) | `m_JapanIdolTeam` | **`1`** | Japan Idol Team character creation option (`CInterfaceLayer_CreateChar_2` `0x006605A0`). (`1` xrefs across `1` fns). |
| `119` | `0x011B69CC` | `+476` (`0x1DC`) | `opt_idx_119` | **`0`** | Extended user profile / info tab (`CInterfaceLayer_Info` / `UserInfo`, `S2C 6164`). (`12` xrefs across `6` fns). |
| `120` | `0x011B69D0` | `+480` (`0x1E0`) | `opt_idx_120` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `121` | `0x011B69D4` | `+484` (`0x1E4`) | `m_GamemodeUnion` | **`1`** | **ACTIVE (`1`)**: Enables Union / Group Battle (`9400`–`9455`, `15401`–`15402`) packets and UI flows. |
| `122` | `0x011B69D8` | `+488` (`0x1E8`) | `opt_idx_122` | **`1`** | Detailed EXP bar & ranking scroll UI (`bar_basic_exp`, `CInterfaceLayer_UserInfo` / `Item`). (`30` xrefs across `14` fns). |
| `123` | `0x011B69DC` | `+492` (`0x1EC`) | `opt_idx_123` | **`1`** | Enhanced block / shot-contest state sync (`CLogicCharacter` `0x004E2E80`, `S2C 7110`). (`136` xrefs across `51` fns). |
| `124` | `0x011B69E0` | `+496` (`0x1F0`) | `m_CrashReport_use` | **`1`** | **ACTIVE (`1`)**: Enables `errorreport.dll` crash telemetry (`0x00A74F80`, default `"report.fsonline.com.tw":19001`, `"FSB_TWN"`, `4101`). |
| `125` | `0x011B69E4` | `+500` (`0x1F4`) | `m_release_complex_operation` | **`1`** | Enables QA tournament HackShield bypass file check (`c:\windows\fsbtest\fsbtest.txt` `"FSBTOURNAMETTEST"` in `0x005A4F80`). |
| `126` | `0x011B69E8` | `+504` (`0x1F8`) | `m_hackShield_off` | **`0`** | **`0` (HackShield ENABLED)**: Both `WinMain` (`0x005C9EF0` → `0x005C87D0`) and `0x0072CB10` (`→ 0x005A4F80`) execute AhnLab HackShield startup when `== 0`. |
| `127` | `0x011B69EC` | `+508` (`0x1FC`) | `opt_idx_127` | **`1`** | **ACTIVE (`1`)**: Gates extended device/PCBang login tail where referenced (`dword_11B69EC != 0`). |
| `128` | `0x011B69F0` | `+512` (`0x200`) | `opt_idx_128` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `129` | `0x011B69F4` | `+516` (`0x204`) | `opt_idx_129` | **`1`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `130` | `0x011B69F8` | `+520` (`0x208`) | `opt_idx_130` | **`1`** | Team-matchmaking cancel & room wait UI (`button_cancelteamgame`, `S2C 6017, 7092, 7301`). (`47` xrefs across `20` fns). |
| `131` | `0x011B69FC` | `+524` (`0x20C`) | `opt_idx_131` | **`0`** | Disabled (`0`): `dword_11B69FC == 0` in `S2C 7052` (`sub_7FF510`), selecting standard 31-byte per-player result record. |
| `132` | `0x011B6A00` | `+528` (`0x210`) | `m_DivideAnimation` | **`1`** | **ACTIVE (`1`)**: Splits SAP character animation archives (`sap*.pak`). |
| `133` | `0x011B6A04` | `+532` (`0x214`) | `opt_idx_133` | **`0`** | MyItemShop item upgrade/rank action (`CInterfaceLayer_MyItemShop`, `C2S 6065`, `S2C 6066, 7084`). (`12` xrefs across `6` fns). |
| `134` | `0x011B6A08` | `+536` (`0x218`) | `opt_idx_134` | **`0`** | Channel top banner 5-slot info sprites (`CInterfaceLayer_Channel`, `S2C 8551`). (`10` xrefs across `3` fns). |
| `135` | `0x011B6A0C` | `+540` (`0x21C`) | `opt_idx_135` | **`1`** | CreateChar_2 extended step option (`CInterfaceLayer_CreateChar_2` `0x00663280`). (`2` xrefs across `1` fns). |
| `136` | `0x011B6A10` | `+544` (`0x220`) | `opt_idx_136` | **`1`** | CreateChar_2 skin-color selector buttons (`button_character_top_skincolor_left/right` in `0x00663280`). (`3` xrefs across `1` fns). |
| `137` | `0x011B6A14` | `+548` (`0x224`) | `opt_idx_137` | **`0`** | Room/Lobby slot penalty/state flag A (`0x00723BB0`, `S2C 6076` `0x00817690`). (`6` xrefs across `3` fns). |
| `138` | `0x011B6A18` | `+552` (`0x228`) | `opt_idx_138` | **`0`** | Room/Lobby slot penalty/state flag B (`0x00723BB0`, `S2C 6076` `0x00817690`). (`6` xrefs across `3` fns). |
| `139` | `0x011B6A1C` | `+556` (`0x22C`) | `opt_idx_139` | **`1`** | Challenge & Dormancy-account UI (`button_challenge`, `button_dormancylist`, `S2C 6070, 6352`). (`65` xrefs across `32` fns). |
| `140` | `0x011B6A20` | `+560` (`0x230`) | `opt_idx_140` | **`0`** | P2P NAT/Relay diagnostic chat log (`S2C 32110` handler `0x0083DC70`). (`4` xrefs across `1` fns). |
| `141` | `0x011B6A24` | `+564` (`0x234`) | `opt_idx_141` | **`1`** | Character locomotion/dribble state modifier (`CLogicCharacter` `0x00480730`, `0x004E1AF0`). (`11` xrefs across `5` fns). |
| `142` | `0x011B6A28` | `+568` (`0x238`) | `opt_idx_142` | **`0`** | Character post-up/contact physics branch (`0x004B14C0`, `0x004B5400`). (`11` xrefs across `5` fns). |
| `143` | `0x011B6A2C` | `+572` (`0x23C`) | `opt_idx_143` | **`1`** | Steal/intercept recovery physics modifier (`0x004A2BE0`, `0x004A3E20`). (`18` xrefs across `9` fns). |
| `144` | `0x011B6A30` | `+576` (`0x240`) | `opt_idx_144` | **`1`** | Jump-shot release timing branch (`0x004CD8B0`). (`2` xrefs across `1` fns). |
| `145` | `0x011B6A34` | `+580` (`0x244`) | `opt_idx_145` | **`1`** | PlayGround & match character collision modifier (`CLogicCharacter` / `PlayGround` `0x00484EC0`). (`15` xrefs across `6` fns). |
| `146` | `0x011B6A38` | `+584` (`0x248`) | `opt_idx_146` | **`1`** | In-game scoreboard `sprite_board3` & exit UI toggle (`CInterfaceLayer_Game` `0x006894B0`). (`17` xrefs across `5` fns). |
| `147` | `0x011B6A3C` | `+588` (`0x24C`) | `opt_idx_147` | **`1`** | 3D VSLobby / Plaza NPC Help system (`NPCHelp.txt`, `CLogicLayer_VSLobby`, `C2S 6197`, `S2C 6017, 6140, 9111`). (`30` xrefs across `14` fns). |
| `148` | `0x011B6A40` | `+592` (`0x250`) | `opt_idx_148` | **`0`** | Room P2P ping indicator icon (`vartexgroup_ping` in `CInterfaceLayer_Room` `0x0080F720`, `S2C 32110`). (`4` xrefs across `2` fns). |
| `149` | `0x011B6A44` | `+596` (`0x254`) | `opt_idx_149` | **`1`** | Inside-paint post physics modifier (`0x004B3310`, `0x004B5B90`). (`4` xrefs across `2` fns). |
| `150` | `0x011B6A48` | `+600` (`0x258`) | `opt_idx_150` | **`1`** | Rebound/loose-ball height threshold modifier (`0x004FFD50`). (`2` xrefs across `1` fns). |
| `151` | `0x011B6A4C` | `+604` (`0x25C`) | `opt_idx_151` | **`0`** | f(x) K-Pop celebrity character & slot pack (`sap_fx`, `button_buy_slot_fx` in `0x0057C720`, `0x006125F0`). (`6` xrefs across `3` fns). |
| `152` | `0x011B6A50` | `+608` (`0x260`) | `opt_idx_152` | **`0`** | Infinite Challenge (`sap_mudo`) character pack & ceremony subtitles (`ui_ceremony_subtitle.bml`). (`10` xrefs across `5` fns). |
| `153` | `0x011B6A54` | `+612` (`0x264`) | `opt_idx_153` | **`0`** | T-ara K-Pop celebrity character pack (`sap_tara`, `C_FEMALE_1.sap` in `0x0057C720`). (`9` xrefs across `4` fns). |
| `154` | `0x011B6A58` | `+616` (`0x268`) | `opt_idx_154` | **`1`** | Crowd density option & Scaleform movie callback (`button_crowd_left/right`, `_root.seed.CallMoviePlay`). (`31` xrefs across `14` fns). |
| `155` | `0x011B6A5C` | `+620` (`0x26C`) | `opt_idx_155` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `156` | `0x011B6A60` | `+624` (`0x270`) | `opt_idx_156` | **`0`** | Extended `0x30` UDP NAT probe `probeParam` (`+0x09` `uint32` in `FSGameStartProcessMgr::sub_AEC030`). (`2` xrefs across `1` fns). |
| `157` | `0x011B6A64` | `+628` (`0x274`) | `opt_idx_157` | **`1`** | Sound/voice pack config flag (`0x005AA590`). (`2` xrefs across `1` fns). |
| `158` | `0x011B6A68` | `+632` (`0x278`) | `opt_idx_158` | **`0`** ✓ | Constructor-set: `*(this + 158) = 0` at `0x00AE8E10` line `833838`, **never written anywhere in `.text`** (slot index `158` × `4` = byte `632`); the startup `.\clientoption.opt` loader `sub_5C8FB0` re-reads `119` slots but never `158`. All `98` gated functions take the full-`float32` arm. See Vol 01 §4.2.1. |
| `159` | `0x011B6A6C` | `+636` (`0x27C`) | `opt_idx_159` | **`1`** | In-match synchronization & P2P state gate (`CLogicLayer_Game` / `PlayGround`, `S2C 6060, 32112`). (`48` xrefs across `20` fns). |
| `160` | `0x011B6A70` | `+640` (`0x280`) | `opt_idx_160` | **`1`** | Shot contest angle modifier (`0x004BEBC0`). (`4` xrefs across `1` fns). |
| `161` | `0x011B6A74` | `+644` (`0x284`) | `opt_idx_161` | **`1`** | Drive-in / shot contest balance branch (`CLogicCharacter` `0x004B73C0`, `0x004BEBC0`). (`6` xrefs across `2` fns). |
| `162` | `0x011B6A78` | `+648` (`0x288`) | `opt_idx_162` | **`1`** | Match & PlayGround movement responsiveness modifier (`CLogicCharacter` / `PlayGround` `0x00484EC0`). (`36` xrefs across `17` fns). |
| `163` | `0x011B6A7C` | `+652` (`0x28C`) | `opt_idx_163` | **`1`** | Room & VSLobby quick-state UI gate (`CInterfaceLayer_Room` `0x00808DB0`, `VSLobby` `0x00A82C70`). (`4` xrefs across `2` fns). |
| `164` | `0x011B6A80` | `+656` (`0x290`) | `opt_idx_164` | **`0`** | Club chat tab & alarm indicator (`textscroll_chat_club`, `sprite_message_alarm_club`, `S2C 5002, 10023`). (`42` xrefs across `21` fns). |
| `165` | `0x011B6A84` | `+660` (`0x294`) | `opt_idx_165` | **`1`** | **ACTIVE (`1`)**: Enables extended Quick Matchmaking filter payload in **`C2S 8005`** (`14` B in Lobby `0x00712AE0`; `13` B / `21` B in 3D VSLobby `0x00AAD920`). |
| `166` | `0x011B6A88` | `+664` (`0x298`) | `opt_idx_166` | **`1`** | VSLobby camera/UI behavior flag (`0x00A99320`). (`2` xrefs across `1` fns). |
| `167` | `0x011B6A8C` | `+668` (`0x29C`) | `opt_idx_167` | **`1`** | Frame-rate / PlayGround tick pacing flag (`CFrameTask` `0x005955F0`, `CLogicLayer_GamePlayGround` `0x00979240`). (`10` xrefs across `5` fns). |
| `168` | `0x011B6A90` | `+672` (`0x2A0`) | `opt_idx_168` | **`1`** | **ACTIVE (`1`)**: `dword_11B6A90 == 1` in `S2C 7052` (`sub_7FF510`), appending secondary Club/Coach/Union EXP progress block when `hasSecondaryExp != 0`. |
| `169` | `0x011B6A94` | `+676` (`0x2A4`) | `opt_idx_169` | **`1`** | Skill Point shop & bag UI (`sprite_skillpointinfo`, `vartexture_skillpoint0/1` in `MySkillShop` / `PopupSkillBag`). (`57` xrefs across `20` fns). |
| `170` | `0x011B6A98` | `+680` (`0x2A8`) | `opt_idx_170_lo` (`uint8`) | **`0`** | `1`-byte `uint8` option flag (`*((_BYTE *)this + 680) = 0` in `0x00AE8E10`). |
| `170b` | `0x011B6A99` | `+681` (`0x2A9`) | `opt_idx_170_hi` (`uint8`) | **`0`** | `1`-byte `uint8` option flag (`*((_BYTE *)this + 681) = 0` in `0x00AE8E10`). |
| `171` | `0x011B6A9C` | `+684` (`0x2AC`) | `opt_idx_171` | **`0`** | Dunk upgrade probability table gate (`DUNK_UPGRADE1` / `PROB` in `0x005417C0`). (`5` xrefs across `1` fns). |
| `172` | `0x011B6AA0` | `+688` (`0x2B0`) | `opt_idx_172` | **`1`** | Achievement & Baller Title emblem system (`ui_achievement.bml`, `sprite_title_icon`, `S2C 3018, 6763`). (`115` xrefs across `44` fns). |
| `173` | `0x011B6AA4` | `+692` (`0x2B4`) | `opt_idx_173_lo` (`uint8`) | **`1`** | `1`-byte `uint8` option flag (`*((_BYTE *)this + 692) = 1` in `0x00AE8E10`). |
| `173b` | `0x011B6AA5` | `+693` (`0x2B5`) | `opt_idx_173_hi` (`uint8`) | **`1`** | `1`-byte `uint8` option flag (`*((_BYTE *)this + 693) = 1` in `0x00AE8E10`). |
| `174` | `0x011B6AA8` | `+696` (`0x2B8`) | `opt_idx_174` | **`1`** | Pass-out (`PassOut`) animation & trajectory modifier (`0x004A1DF0`, `0x004BEBC0`). (`71` xrefs across `17` fns). |
| `175` | `0x011B6AAC` | `+700` (`0x2BC`) | `opt_idx_175` | **`1`** | Pump-fake (`FakeEnd` / `SFakeEnd`) recovery modifier (`CLogicCharacter` / `PlayGround` `0x00484EC0`). (`14` xrefs across `5` fns). |
| `176` | `0x011B6AB0` | `+704` (`0x2C0`) | `opt_idx_176` | **`0`** | In-game & PlayGround input shortcut gate (`CInterfaceLayer_Game` `0x00693B40`, `PlayGround` `0x00979240`). (`8` xrefs across `3` fns). |
| `177` | `0x011B6AB4` | `+708` (`0x2C4`) | `opt_idx_177` | **`1`** | Practice & match shot-contest modifier (`CLogicCharacter` / `CLogicCharacterPractice` `0x004B73C0`). (`8` xrefs across `4` fns). |
| `178` | `0x011B6AB8` | `+712` (`0x2C8`) | `opt_idx_178` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `179` | `0x011B6ABC` | `+716` (`0x2CC`) | `opt_idx_179` | **`1`** | **ACTIVE (`1`)**: Appends extended fields in `P2P 6604` (`0x00A35DF0`) when `dword_11B6ABC != 0`. |
| `180` | `0x011B6AC0` | `+720` (`0x2D0`) | `opt_idx_180` | **`0`** | Block-start (`BlockStart`) timing & `S2C 6835` gate (`CLogicCharacter` `0x004CBF20`, `0x004E8B50`). (`53` xrefs across `25` fns). |
| `181` | `0x011B6AC4` | `+724` (`0x2D4`) | `opt_idx_181` | **`0`** | Room/Lobby slot penalty/state flag C (`0x00723BB0`, `S2C 6076` `0x00817690`). (`6` xrefs across `3` fns). |
| `182` | `0x011B6AC8` | `+728` (`0x2D8`) | `opt_idx_182` | **`0`** | 4Minute K-Pop celebrity character pack (`4Minute1`, `4Minute2` in `0x005597A0`, `0x0055DA00`). (`12` xrefs across `4` fns). |
| `183` | `0x011B6ACC` | `+732` (`0x2DC`) | `opt_idx_183` | **`0`** | Ankle-break / crossover defensa reaction branch (`0x004A6430`, `0x004AEA80`). (`14` xrefs across `2` fns). |
| `185` | `0x011B6AD4` | `+740` (`0x2E4`) | `opt_idx_185` (`uint8`) | **`1`** | `1`-byte `uint8` option flag (`*((_BYTE *)this + 740) = 1` in `0x00AE8E10`; `+736` is uninitialized padding). |
| `186` | `0x011B6AD8` | `+744` (`0x2E8`) | `opt_idx_186` | **`0`** | Layup/shot release physics branch (`0x0049F700`, `0x004BEBC0`). (`11` xrefs across `4` fns). |
| `187` | `0x011B6ADC` | `+748` (`0x2EC`) | `opt_idx_187` | **`0`** | Multi-tab Lobby/Club chat alarm routing (`button_chat_tab_lobby`, `S2C 5002, 9157, 9158`). (`67` xrefs across `28` fns). |
| `188` | `0x011B6AE0` | `+752` (`0x2F0`) | `opt_idx_188` | **`1`** | 16th/17th extended equipment slot focus UI (`CInterfaceLayer_ItemShop`, `S2C 6011` `0x00454110`). (`11` xrefs across `5` fns). |
| `189` | `0x011B6AE4` | `+756` (`0x2F4`) | `opt_idx_189` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `190` | `0x011B6AE8` | `+760` (`0x2F8`) | `opt_idx_190` | **`0`** | Unreferenced in `TW 2013-04-16` binary (`0` code xrefs outside option table). |
| `191` | `0x011B6AEC` | `+764` (`0x2FC`) | `opt_idx_191` | **`0`** | Global `CLogicCharacter` animation/physics v2 flag (`0x0048CBB0`, `0x0049DF50`). (`110` xrefs across `47` fns). |
| `192` | `0x011B6AF0` | `+768` (`0x300`) | `opt_idx_192` | **`0`** | VSLobby plaza interaction toggle (`CInterfaceLayer_VSLobby` `0x00A95C90`). (`2` xrefs across `1` fns). |
| `193` | `0x011B6AF4` | `+772` (`0x304`) | `opt_idx_193` | **`0`** | Match & PlayGround character state sync flag (`CLogicCharacter` / `PlayGround` `0x00484EC0`). (`8` xrefs across `4` fns). |
| `194` | `0x011B6AF8` | `+776` (`0x308`) | `opt_idx_194` | **`0`** | Rebound contest trajectory branch (`0x004FFD50`, `0x00504170`). (`6` xrefs across `3` fns). |
| `195` | `0x011B6AFC` | `+780` (`0x30C`) | `opt_idx_195` | **`0`** | Room chat notice filter on `S2C 8010` (`0x008350E0`). (`2` xrefs across `1` fns). |
| `196` | `0x011B6B00` | `+784` (`0x310`) | `opt_idx_196` | **`1`** | Room-join game-mode & user-limit dropdown (`CInterfaceLayer_RoomJoin` `0x008457D0`, `ui_pop_roomjoin`). (`3` xrefs across `1` fns). |
| `197` | `0x011B6B04` | `+788` (`0x314`) | `opt_idx_197` | **`0`** | Limited-edition shop badge & purchase (`CRandomCardSlot` / `ItemShop`, `C2S 6764`). (`13` xrefs across `5` fns). |
| `198` | `0x011B6B08` | `+792` (`0x318`) | `opt_idx_198` | **`0`** | Bonus/Mileage charge currency shop flow (`CInterfaceLayer_ItemShop` / `Lobby`, `C2S 6735, 6766`, `S2C 6068`). (`23` xrefs across `11` fns). |
| `199` | `0x011B6B0C` | `+796` (`0x31C`) | `opt_idx_199` (`float32`) | **`-0.32f`** | IEEE-754 `float32` (`0xBEA3D70A` = `-0.32f` in `0x00AE8E10`). **Purpose (Pass 43): the LOWER clamp bound** of a per-object position vector `*(this + 368)` in `sub_A76DA0` (`0x00A76DA0`). Read-only: `3` refs total, **`0` writes**. |
| `200` | `0x011B6B10` | `+800` (`0x320`) | `opt_idx_200` (`float32`) | **`0.24f`** | IEEE-754 `float32` (`0x3E75C28F` = `0.24f` in `0x00AE8E10`). **Purpose (Pass 43): the UPPER clamp bound** for the same vector in `sub_A76DA0` (`0x00A76DA0`). Read-only: `3` refs total, **`0` writes**. Together with `+796` this clamps `*(this + 368)` into `[-0.32, 0.24]`; the vector is then copied to `+380/+384/+388` and the timers `+432/+436` are cleared. |
| `201` | `0x011B6B14` | `+804` (`0x324`) | `opt_idx_201` | **`1`** | Gacha / Capsule machine button (`button_gacha` in `ItemShop` / `SpecialClothesShop`, `C2S 6151`). (`33` xrefs across `13` fns). |
| `202` | `0x011B6B18` | `+808` (`0x328`) | `opt_idx_202_lo` (`uint8`) | **`1`** | `1`-byte `uint8` option flag (`*((_BYTE *)this + 808) = 1` in `0x00AE8E10`). |
| `202b` | `0x011B6B19` | `+809` (`0x329`) | `opt_idx_202_hi` (`uint8`) | **`1`** | `1`-byte `uint8` option flag (`*((_BYTE *)this + 809) = 1` in `0x00AE8E10`). |
| `203` | `0x011B6B1C` | `+812` (`0x32C`) | `opt_idx_203` | **`1`** | Taiwan ShowTime game-mode & avoid-team dropdown (`ui_pop_dropdown_game_mode_TWN_ShowTime.bml`). (`17` xrefs across `7` fns). |
| `204` | `0x011B6B20` | `+816` (`0x330`) | `opt_idx_204` | **`0`** | **Disabled (`0`)**: Suppresses extended 25-byte `uint64[3]` Quick Match filter in **`C2S 8005`** (`0x00AAD920`, selects `21`-byte `uint64[2]+uint8` branch instead) and special Room UI guard in **`C2S 6053`** (`0x0081BD40`). |
| `205` | `0x011B6B24` | `+820` (`0x334`) | `opt_idx_205` | **`0`** | Room header UI toggle (`CInterfaceLayer_Room` `0x00808DB0`). (`2` xrefs across `1` fns). |
| `206` | `0x011B6B28` | `+824` (`0x338`) | `opt_idx_206` | **`1`** | Special character model/voice table extension (`0x0055DEE0`, `0x00560630`). (`5` xrefs across `2` fns). |

---

## 3. Core Data Structures, Fixed-Width Strings, & Domain Enums

### 3.1 Fixed-Width String Conventions (`cp950` / Big5)

All fixed-size string buffers on the wire are **null-terminated `cp950` byte arrays**; unused trailing bytes after the first `0x00` byte are ignored by `strcpy`/`strncpy`/`memcpy` readers and zero-filled (`memset(..., 0, N)`) by client writers:

| Semantic Type | Wire Byte Size | Max Chars | Example Opcodes & Usage |
| :--- | :---: | :---: | :--- |
| **`UserID` / Account Login ID** | `41` (`0x29`) or `35` (`0x23`) | `40` / `34` | `C2S 15001` (`char userId[35]` / `41`), `C2S 1003` (`char userId[41]`), `CInfoSys+0x28` |
| **`Password` / Auth Token** | `35` (`0x23`) or `41` (`0x29`) | `34` / `40` | `C2S 15001` (`char password[35]`) |
| **`ClientSecret` (Hardcoded Key)** | `17` (`0x11`) | `16` + `\0` | Hardcoded `"A187FC0631150D53\0"` (`17` bytes) in `C2S 15001` |
| **`UKey` / Session Handoff Key** | `21` (`0x15`) or `33` (`0x21`) | `20` / `32` | Issued in `S2C 1004` (success path, `char[21]` `memcpy(Source, Src, 0x15u)` after the result-code ladder — Vol 05 §1004) and echoed in `C2S 1003` to authenticate on Game Server. The previously cited `S2C 6007` carries no UKey — it is the `C2S 6006` Channel Select result (`char name[41]` channel rows + `uint16` port per row) |
| **`GameID` / Character Nickname** | **`15` (`0x0F`)** | `14` + `\0` | Universal character name field across **all** Lobby, Room, Club, Friend, Chat, Ranking, Match, and Result opcodes! *(Read into `char id[15]` or `char id[16]` with `id[14]=0` / `id[15]=0`.)* |
| **`ClubName` / Team Name** | `17` (`0x11`) or `33` (`0x21`) | `16` / `32` | Club system (`10000`–`10130` uses `17`B or `33`B), the previously cited `S2C 7052` is `Extended Match Box-Score & Reward Result`, not a team-name carrier |
| **`RoomName` / Room Title** | `33` (`0x21`) | `32` + `\0` | Room title in `S2C 8002` (`0x00A8B1B0` case `1`/`2` `char[33]` at `+0x08`; Vol 07 §8002). The previously cited `C2S 7004`/`S2C 6022`/`S2C 7005` are an unlabelled In-Game Match push and two nonexistent opcodes |
| **`RoomPass` / Room Password** | `5` (`0x05`) or `9` (`0x09`) | `4` / `8` | Password-protected room creation & join — the previously cited `C2S 7004`/`C2S 7006` are documented as unlabelled `In-Game Match` pushes and carry no password field; the only documented room-password field is `char szRoomPassword[17]` in `C2S 6053` (`0x0081BD40`), so the `4`/`8`-byte form matches no documented sender |
| **`IPv4String`** | `16` (`0x10`) | `15` + `\0` | Dotted-quad ASCII IPv4 (`"203.73.22.71\0"`), e.g., `C2S 1003` (`szLocalIP[16]`), `C2S 32103` (`publicIP[16]`/`localIP[16]`), `S2C 32102` (`stunEchoIP[16]`), `S2C 32114` (`+0x04 hostIP[16]`, Vol 07 §32114), and `S2C 9185` (on `resultCode == 0`: `+0x04 char[16] serverIP` + `+0x14 int32 serverPort`, the zone-server handoff — Vol 07 §9185). The previously cited `S2C 7014` is a `C2S` opcode (`0x1B66`, Practice Match 4 B push), `C2S 32102` is `S2C`-only, and `S2C 6007` (Channel List Table — `char name[41]` rows, `uint16 port` per row), `S2C 8060` (`0x0080F490` reads a `15` B field, not dotted-quad ASCII) and `S2C 15402` (localized advisory) carry no IPv4 field |
| **`URLString`** | `121` (`0x79`) | `120` + `\0` | Club emblem/logo "URLs" are built by `0x005B7A60` from the `T_URL_EMBLEM_02`/`T_URL_LOGO_02` string-table entries (`text_data.pak/text.txt`, resolving to the bare tokens `EMBLEM_02`/`LOGO_02` in TW 2013-04-16 — Vol 09 §5.1) — no Primary TCP opcode carries the base URL. `10007` does not exist as an opcode (zero `sub_C6E600(10007, …)` sites); the `10007` literals in the binary are `vtable+160` UI-command ids in `CInterfaceLayer_Lobby` (`0x006F1310`) and `CInterfaceLayer_VSLobby` (`0x00A91D30`) — the previously cited `S2C 10007` is nonexistent |

---

### 3.2 Core Domain Enums (Verified from Binary & `work_dreamAI/Script/system_const.lua`)

#### Character Positions (`int16` / `int32` / `uint8`)

| Code | Abbrev | Position Name | Progression Tier |
| :---: | :---: | :--- | :--- |
| `0` | **C** | Center (中鋒) | Base Position (Lv. 1+) |
| `1` | **F** | Forward (前鋒) | Base Position (Lv. 1+) |
| `2` | **G** | Guard (後衛) | Base Position (Lv. 1+) |
| `3` | **PF** | Power Forward (大前鋒) | Upgraded Forward (Lv. 15+) |
| `4` | **SF** | Small Forward (小前鋒) | Upgraded Forward (Lv. 15+) |
| `5` | **PG** | Point Guard (控球後衛) | Upgraded Guard (Lv. 15+) |
| `6` | **SG** | Shooting Guard (得分後衛) | Upgraded Guard (Lv. 15+) |

*(From `work_dreamAI/Script/system_const.lua`: `LEAGUE_TYPE_ROOKIE = 0`, `LEAGUE_TYPE_MAJOR = 1`, `LEAGUE_TYPE_ALLSTAR = 2`, `LEAGUE_TYPE_FREE = 3`; `SEX_MAN = 0` / `1` depending on packet, see per-opcode field notes.)*

#### Character 12-Stat vs 14-Stat Attribute Array (`m_Statnum12 == 1` in TW)

| Stat Index | 12-Stat Wire Array (`m_Statnum12 == 1`, Active in TW) | 14-Stat Internal RAM Array (`CSecureManager` `C2S 7072`) |
| :---: | :--- | :--- |
| `0` | Run / Speed (跑動) | Run (跑動) |
| `1` | Jump (彈跳) | Jump (彈跳) |
| `2` | Power / Tussle (身體對抗) | Power / Tussle (身體對抗) |
| `3` | Pass (傳球) | Pass (傳球) |
| `4` | Dribble (運球) | Dribble (運球) |
| `5` | Rebound (籃板) | Rebound (籃板) |
| `6` | Block (火鍋) | Block (火鍋) |
| `7` | Steal (抄截) | Steal (抄截) |
| `8` | Middle Shot / 2PT (中投) | Near / Close Shot (近投) |
| `9` | 3PT Shot (三分球) | Middle Shot (中投) |
| `10` | Dunk / Layup (灌籃/上籃) | 3PT Shot (三分球) |
| `11` | Close / Post / Defense (籃下/防守) | Dunk (灌籃) |
| `12` | *(Omitted on wire when `m_Statnum12 == 1`)* | Layup (上籃) |
| `13` | *(Omitted on wire when `m_Statnum12 == 1`)* | Stamina / Defense (體力/防守) |

#### Currency / Price Type Codes

| Code | Currency Name (TW `Wasabii`) |
| :---: | :--- |
| `0` | Cash / Point (點數 / 辣椒點數) |
| `1` | Point / Game Gold (遊戲積分 / 自由幣) |
| `2` | Event / Mileage / Coupon (活動代幣 / 優惠券) |

#### Per-Player Match Box-Score Tuple (`31` Bytes in `S2C 7052` `sub_7FF510`)

In `S2C 7052` (`sub_7FF510`), each home/away player's box-score record is `31` bytes (`0x1F` when `opt_idx_131 == 0`, active in TW):

| Relative Offset | Type | Field |
| :---: | :--- | :--- |
| `+0x00` | `char[15]` | `gameId` (null-terminated `cp950` nickname) |
| `+0x0F` | `int16` | `points` (得分) |
| `+0x11` | `int16` | `rebounds` (籃板) |
| `+0x13` | `int16` | `assists` (助攻) |
| `+0x15` | `int16` | `threePointers` / `steals` (三分/抄截, slot 3) |
| `+0x17` | `int16` | `steals` / `blocks` (抄截/火鍋, slot 4) |
| `+0x19` | `int16` | `blocks` / `turnovers` (火鍋/失誤, slot 5) |
| `+0x1B` | `int32` | `gradeOrMvpScore` (評分 / MVP score) |

---

## 4. Complete `CGameFactoryImp` UI Layer & Virtual `Command` (`vtable+160`) Directory

Forty-nine (49) Primary TCP S2C handlers deserialize a packet buffer or repackage key-value parameters into an internal `CPacketComposer` message and forward it to a UI layer or popup created via `CGameFactoryImp::CreateInterfaceLayer` (`0x0059B7B0`, jump table `0x0059E0F4`) by invoking **`vtable + 160` (`CInterfaceLayer::Command(int cmdId, CPacketDecomposer &pkt)`)**. Every single one of the **108 UI Layer IDs (`0..107`)** in `FreeStyleU_DEVM.exe` is mapped below from the PE `.rdata` vtables:

| Layer ID | C++ Class Name (RTTI) | Constructor VA | VTable VA | `Command` (`+160`) VA |
| :---: | :--- | :--- | :--- | :--- |
| `0` | `CInterfaceLayer_Login` | `0x00727040` | `0x010949EC` | `0x0072C7C0` |
| `1` | `CInterfaceLayer_Channel` | `0x00612090` | `0x01089BC4` | `0x00618C30` |
| `2` | `CInterfaceLayer_Lobby` | `0x006ED1D0` | `0x01093684` | `0x006F1310` |
| `3` | `CInterfaceLayer_Room` | `0x00805290` | `0x0109F1CC` | `0x0082DBC0` |
| `4` | `CInterfaceLayer_Loading` | `0x006E7540` | `0x01093074` | `0x006EB7A0` |
| `5` | `CInterfaceLayer_Game` | `0x006858F0` | `0x0108EEFC` | `0x00685F30` |
| `6` | `CInterfaceLayer_Notice` | `0x00774560` | `0x01096B14` | `0x007746F0` |
| `7` | `CInterfaceLayer_Rank` | `0x007D0A30` | `0x0109CDDC` | `0x007D21A0` |
| `8` | `CInterfaceLayer_CreateChar_1` | `0x0065F060` | `0x0108C864` | `0x0065F7C0` |
| `9` | `CInterfaceLayer_CreateChar_2` | `0x00660420` | `0x0108CA8C` | `0x006615D0` |
| `10` | `CInterfaceLayer_CreateChar_Special1` | `0x00666DC0` | `0x0108D464` | `0x00668510` |
| `11` | `CInterfaceLayer_CreateChar_Special2` | `0x00670890` | `0x0108DF24` | `0x00671420` |
| `12` | `CInterfaceLayer_CreateChar_PCBang` | `0x008974F0` | `0x010A42F4` | `0x00897FC0` |
| `13` | `CInterfaceLayer_Result` | `0x007F1820` | `0x0109E324` | `0x007FE1C0` |
| `14` | `CInterfaceLayer_BackGround` | `0x00611A00` | `0x010899EC` | `0x00611FB0` |
| `15` | `CInterfaceLayer_ItemShop` | `0x006C7880` | `0x0109257C` | `0x006C9C10` |
| `16` | `CInterfaceLayer_MyItemShop` | `0x0073D1E0` | `0x0109542C` | `0x0073F650` |
| `17` | `CInterfaceLayer_ItemPopup` | `0x006B4E70` | `0x01091DD4` | `0x006B52A0` |
| `18` | `CInterfaceLayer_RoomJoin` | `0x00845600` | `0x010A1144` | `0x0084B4F0` |
| `19` | `CInterfaceLayer_Popup` | `0x00782140` | `0x0109812C` | `0x00782BA0` |
| `20` | `CInterfaceLayer_SkillShop` | `0x008516A0` | `0x010A19AC` | `0x00855760` |
| `21` | `CInterfaceLayer_Option` | `0x00776520` | `0x01096E54` | `0x00777CD0` |
| `22` | `CInterfaceLayer_UserMenu` | `0x0088F1C0` | `0x010A3604` | `0x0088F250` |
| `23` | `CInterfaceLayer_Invite` | `0x006B19F0` | `0x01091B0C` | `0x006B2EE0` |
| `24` | `CInterfaceLayer_PopupInviteTournament` | `0x0089E290` | `0x010A4AD4` | `0x0089EE40` |
| `25` | `CInterfaceLayer_Position` | `0x007D0210` | `0x0109CC24` | `0x007D09B0` |
| `26` | `CInterfaceLayer_PopCmpt` | `0x007813A0` | `0x01097EEC` | `0x00781590` |
| `27` | `CInterfaceLayer_MySkillShop` | `0x00755910` | `0x01095D54` | `0x0075A4C0` |
| `28` | `CInterfaceLayer_UserList` | `0x00887DF0` | `0x010A3444` | `0x008886F0` |
| `29` | `CInterfacePopupSelect` | `0x00890D10` | `0x010A398C` | `0x00893360` |
| `30` | `CInterfaceLayer_PopupCreate` | `0x00794E80` | `0x010995E4` | `0x0079BCA0` |
| `31` | `CInterfaceLayer_PopupSpecialAvatarSupply` | `0x007CCF70` | `0x0109C874` | `0x007CD6C0` |
| `32` | `CInterfaceLayer_UserInfo` | `0x0086B000` | `0x010A230C` | `0x0086B790` |
| `33` | `CInterfaceLayer_PopupFriend` | `0x007A01A0` | `0x0109A6CC` | `0x007A0220` |
| `34` | `CInterfaceLayer_PopupPaper` | `0x007B6820` | `0x0109B79C` | `0x007B68A0` |
| `35` | `CInterfaceLayer_PopupPresent` | `0x007B7AB0` | `0x0109B984` | `0x007B7BE0` |
| `36` | `CInterfaceLayer_PopupMailBox` | `0x007AAFA0` | `0x0109AF34` | `0x007AB0D0` |
| `37` | `CInterfaceLayer_PopupCash` | `0x0078DCD0` | `0x01098A3C` | `0x0078DE40` |
| `38` | `CInterfaceLayer_PopupAnim` | `0x00896D50` | `0x010A4064` | `0x00896DC0` |
| `39` | `CInterfaceLayer_PopupMyMacro` | `0x007B3D70` | `0x0109B34C` | `0x007B47F0` |
| `40` | `CInterfaceLayer_PopupRename` | `0x007C2370` | `0x0109C054` | `0x007C2830` |
| `41` | `CInterfaceLayer_PopupRenameConfirm` | `0x007C3C30` | `0x0109C2FC` | `0x007C4500` |
| `42` | `CInterfaceLayer_IDCheck` | `0x006AD360` | `0x01091724` | `0x006AD7E0` |
| `43` | `CInterfaceLayer_ClubList` | `0x00633710` | `0x0108B02C` | `0x00634CD0` |
| `44` | `CInterfaceLayer_MyClub` | `0x0072E270` | `0x01094FC4` | `0x007387B0` |
| `45` | `CInterfaceLayer_PopupClub` | `0x0078F2B0` | `0x01098C2C` | `0x00790710` |
| `46` | `CInterfaceLayer_PopupPromotion` | `0x007BF450` | `0x0109BC6C` | `0x007BF8D0` |
| `47` | `CInterfaceLayer_ClubManage` | `0x0065A0B0` | `0x0108C564` | `0x0065DF40` |
| `48` | `CInterfaceLayer_ViolationTime` | `0x008901B0` | `0x010A37A4` | `0x00890280` |
| `49` | `CInterfaceLayer_SkillPopup` | `0x0084D170` | `0x010A179C` | `0x0084D4D0` |
| `50` | `CInterfaceLayer_Dropdown` | `0x00678620` | `0x0108E15C` | `0x0067B7C0` |
| `51` | `CInterfaceLayer_ChannelList` | `0x00630F00` | `0x0108ACB4` | `0x00631050` |
| `52` | `CInterfaceLayer_GamePractice` | `0x009377D0` | `0x010AAFAC` | `0x00937D00` |
| `53` | `CInterfaceLayer_Room_AI` | `0x00950A30` | `0x010AC48C` | `0x00950BA0` |
| `54` | `CInterfaceLayer_PopupAISelect` | `0x0094E950` | `0x010AC164` | `0x0094ED00` |
| `55` | `CInterfaceLayer_ResultPractice` | `0x0094F3D0` | `0x010AC2BC` | `0x00950710` |
| `56` | `CInterfaceLayer_Episode` | `0x0092AF60` | `0x010AA3EC` | `0x0092B030` |
| `57` | `CInterfaceLayer_ClubLobby` | `0x00641320` | `0x0108B924` | `0x00644C40` |
| `58` | `CInterfaceLayer_UserListClub` | `0x006070A0` | `0x0108911C` | `0x00607560` |
| `59` | `CInterfaceLayer_MatchRecord` | `0x00605A60` | `0x01088EBC` | `0x00605D90` |
| `60` | `CInterfaceLayer_GamePlayGround` | `0x009319E0` | `0x010AA964` | `0x00933F60` |
| `61` | `CInterfaceLayer_PopAbility` | `0x00780120` | `0x01097C14` | `0x007801B0` |
| `62` | `CInterfaceLayer_VSLobby` | `0x00A7E180` | `0x010B2524` | `0x00A91D30` |
| `63` | `CInterfaceLayer_VisualLobbyList` | `0x00A7B3E0` | `0x010B234C` | `0x00A7B530` |
| `64` | `CInterfaceLayer_VSLobbyFriendList` | `0x00AB6140` | `0x010B40EC` | `0x00AB61C0` |
| `65` | `CInterfaceLayer_VSLobbyMiniGame` | `0x00AE0CD0` | `0x010B569C` | `0x00AE4ED0` |
| `66` | `CInterfaceLayer_Mission` | `0x00AD9670` | `0x010B4ECC` | `0x00AD9760` |
| `67` | `CInterfaceLayer_PopupPresentIDCheck` | `0x007BEA40` | `0x0109BB0C` | `0x007BEB20` |
| `68` | `CInterfaceLayer_PopupItemBag` | `0x007A0FA0` | `0x0109A87C` | `0x007A1CA0` |
| `69` | `CInterfaceLayer_PopupItemSetup` | `0x007A8910` | `0x0109AA94` | `0x007A97B0` |
| `70` | `CInterfaceLayer_PopupSkillBag` | `0x007C4D90` | `0x0109C4C4` | `0x007C6400` |
| `71` | `CInterfaceLayer_PopupClubJoinManage` | `0x007926A0` | `0x01098FBC` | `0x00792F30` |
| `72` | `CInterfaceLayer_PopupRelax` | `0x007BF8E0` | `0x0109BDDC` | `0x007C1170` |
| `73` | `CInterfaceLayer_SpecialTeamList` | `0x00865180` | `0x010A1F94` | `0x00866FF0` |
| `74` | `CInterfaceLayer_MySpecialTeam` | `0x0076C450` | `0x0109652C` | `0x007728C0` |
| `75` | `CInterfaceLayer_PopupSpecialTeam` | `0x007CEC00` | `0x0109C9F4` | `0x007CEFF0` |
| `76` | `CInterfaceLayer_Tournament` | `0x008A30C0` | `0x010A52CC` | `0x008A4E30` |
| `77` | `CInterfaceLayer_TournamentMatchList` | `0x008B5080` | `0x010A67E4` | `0x008B66C0` |
| `78` | `CInterfaceLayer_TOTournamentWholeList` | `0x008C6710` | `0x010A6EEC` | `0x008C7800` |
| `79` | `CInterfaceLayer_PopupLevelup` | `0x007AA490` | `0x0109ACDC` | `0x007AA5E0` |
| `80` | `CInterfaceLayer_ReplayRoom` | `0x007EBD40` | `0x0109DBB4` | `0x007EBEE0` |
| `81` | `CInterfaceLayer_ChannelEntrance` | `0x00630770` | `0x0108AB3C` | `0x00630C70` |
| `82` | `CInterfaceLayer_PopupNoticeMaxLevel` | `0x007B4850` | `0x0109B574` | `0x007B4A80` |
| `83` | `CInterfaceLayer_AllUserPaper` | `0x00611040` | `0x01089824` | `0x006119C0` |
| `84` | `CInterfaceLayer_PopupJoinTournament` | `0x008A00E0` | `0x010A4C1C` | `0x008A0B50` |
| `85` | `CInterfaceLayer_PopupCreateTournament` | `0x0089CB50` | `0x010A4714` | `0x0089D280` |
| `86` | `CInterfaceLayer_PopupQuickJoinTournament` | `0x008A2190` | `0x010A4F5C` | `0x008A2670` |
| `87` | `CInterfaceLayer_PopupWaitingQuickJoinTournament` | `0x008A2950` | `0x010A5124` | `0x008A2E40` |
| `88` | `CInterfaceLayer_RandomCardShop` | `0x00450380` | `0x0107ABE4` | `0x00451760` |
| `89` | `CInterfaceLayer_PopupRandomCard` | `0x0044ED80` | `0x0107A96C` | `0x0044F5C0` |
| `90` | `CInterfaceLayer_SpecialClothesShop` | `0x0045EF80` | `0x0107BD54` | `0x00460E00` |
| `91` | `CInterfaceLayer_SpecialShopPopup` | `0x0046E1C0` | `0x0107CC3C` | `0x0046E300` |
| `92` | `CInterfaceLayer_CoachCardShop` | `0x008D6380` | `0x010A761C` | `0x008D7260` |
| `93` | `CInterfaceLayer_MyCoachCard` | `0x008E2F50` | `0x010A79A4` | `0x008E4810` |
| `94` | `CInterfaceLayer_PopupCoachCardBag` | `0x008F1570` | `0x010A7C44` | `0x008F1BA0` |
| `95` | `CInterfaceLayer_CoachCardPopup` | `0x008D3AB0` | `0x010A73A4` | `0x008D3EA0` |
| `96` | `CInterfaceLayer_PopupCompensation` | `0x00793610` | `0x0109925C` | `0x007939A0` |
| `97` | `CInterfaceLayer_GroupBattle` | `0x008F75F0` | `0x010A7F94` | `0x008F7770` |
| `98` | `CInterfaceLayer_PopupGroupBattleBuff` | `0x0089DBD0` | `0x010A492C` | `0x0089DF80` |
| `99` | `CInterfaceLayer_PopupGroupbattleInfo` | `0x00901BC0` | `0x010A88EC` | `0x00901F10` |
| `100` | `CInterfaceLayer_GroupBattleList` | `0x008FCBB0` | `0x010A8744` | `0x008FD2C0` |
| `101` | `CInterfaceLayer_PopupBuyMultiStatItem` | `0x00AFDF30` | `0x010B699C` | `0x00AFDFC0` |
| `102` | `CInterfaceLayer_PopupPresentMultiStatItem` | `0x00B04520` | `0x010B6C5C` | `0x00B045B0` |
| `103` | `CInterfaceLayer_SwearChatban` | `0x00470CE0` | `0x0107CF5C` | `0x004710F0` |
| `104` | `CInterfaceLayer_Swearuser` | `0x00474140` | `0x0107D17C` | `0x00474320` |
| `105` | `CInterfaceLayer_GroupBattleResult` | `0x00449120` | `0x0107A0FC` | `0x004492D0` |
| `106` | `CInterfaceLayer_PopupFrameCheck` | `0x00448030` | `0x01079EEC` | `0x00448240` |
| `107` | `CInterfaceLayer_PopupKurupon` | `0x0044B690` | `0x0107A524` | `0x0044B780` |

### 4.0 `CGameFactoryImp::CreateLogicLayer` (`0x0059B5A0`) Logic Layer IDs (`0..4`)

| Logic Layer ID | C++ Class Name (RTTI) | `sizeof` | Constructor VA | VTable VA | TCP Dispatcher VA | P2P Dispatcher VA |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- |
| `0` | `CLogicLayer_Host` | `0x6B8` (`1,720` B) | `0x00A44F60` | `0x010B2F54` | *(Host Authority)* | `0x00A4BE60` |
| `1` | `CLogicLayer_Game` | `0x504` (`1,284` B) | `0x00A0A4D0` | `0x010B00D4` | `0x00A28430` | `0x00A25300` |
| `2` | `CLogicLayer_GamePractice` | `0x285C` (`10,332` B) | `0x00985110` | `0x010AD484` | `0x00A28430` *(virtual)* | `0x00989D30` (`58` cases) |
| `3` | `CLogicLayer_GamePlayGround` | `0x92C` (`2,348` B) | `0x00978B30` | `0x010ACF9C` | `0x00A28430` *(virtual)* | `0x00979E30` (`63` cases) |
| `4` | `CLogicLayer_VSLobby` | `0x78` (`120` B) | `0x00A5CED0` | `0x010B0D94` | `—` | *(3D Plaza TCP)* |

**Correction (Pass 84) — Logic Layer `4` (`CLogicLayer_VSLobby`) row:** `0x010B3C24` is not a vtable — the bytes at that address read as ASCII (`Char…`) and the listing's guessed type is `0x010B0D94`, whose five slots (`0x00A5CFF0`, `0x00A5D130`, `0x00A5D100`, `0x00A5E4E0`, `0x00A5CFE0`) are all true entries. `0x00A5E6E0` is `+0x200` of `sub_A5E4E0`, mid-instruction; no distinct VSLobby TCP dispatcher exists in this build (the Game/Practice/PlayGround dispatcher `0x00A28430` is shared by the match hierarchies only), so the TCP Dispatcher cell is now `—`.

---

### 4.1 `work_dreamAI/Script/system_const.lua` Constants Snapshot

```lua
-------------------------
-- GENERAL CONST
-------------------------

--|--------------------Z축--------------------|
--|		:		:		|
--|		:		:		|	<- 게임 플레이 코트 업뷰
--|		:		:		|
--|		:		:		|
--|		:		:		X축
--<------------> <--------------> <-------------->
--		|-------| 
Z_MiddleBorder = 3.		-- 코트를 3 영역으로 나누기 위해 사용된 변수
X_Rim = 12				-- 림의 x축 위치
-- 게임 플레이 영역(코트 위치좌표)
X_ForeBound = 2.0
X_BackBound = 11.0
Z_LeftBound = -6.5
Z_RightBound = 6.5
--//
DIST_Mark = 0.5			-- 내가 마크할 캐릭터로부터 떨어진 Z축 거리 -- bhcho 070620
DIST_MaxMark = 0.6			-- bhcho 070620
DIST_Evade = 1.3		-- 충돌할 가능성이 있다고 판단되는 최대 거리 			-- bhcho 070614 : 회피 거리 조정
DIST_FaceUp = 1.		-- 페이스업 하기위해 사용되는 나와 마크할 캐릭터의 최대 거리			-- remark : in agent profile ??
DIST_BallToCatch = 1.0														-- 070515 fabien... in agent profile ????
DIST_MoveMark = 0.5		-- 마크하기위해 움직이는 상대캐릭터와 나와의 최대 거리		-- bhcho 070510
DIST_MinMove = 0.4		-- 캐릭터가 움직이기 위한 최소 위치 이동값				-- bhcho 070514
DIST_BreakThrough = 1.5 -- bhcho 070612
DIST_MaxRebound = 2.5 -- bhcho 070612
DIST_ShootMarkAgent = 0.7 -- bhcho 070613
DIST_BackDown = 1.0 -- bhcho 070614
DIST_DivingMin = 0.3 -- bhcho 070618
DIST_DivingMax = 0.6 -- bhcho 070618
Y_DivingMax = 2.5
Y_DivingMin = 0.1
DIST_3Point = 7.2
DIST_Disturb = 1.0
DIST_Steal = 1.0
DIST_MaxShoot_C = 3.0
DIST_MinShoot_F = 3.0
DIST_MaxShoot_F = 7.0
DIST_MinShoot_G = 4.0
DIST_MaxShoot_G = 7.5
Y_ShootBall = 1.7		-- 공이 언제 슛중인지 확인하기 위해 사용되는 공의 Y위치
ANGLE_Evade = 30. 		-- 다른 캐릭터와 충돌할 가능성이 있을때 회전할 각도			-- bhcho 070614 : 회피 각도 조정
-- 일반각과 호도법 표기 변경을 위한 변수
ANGLE_Total = 180.
PI = 3.141592
--//

-- 070511 돌파와 박스 아웃 추가
DIST_ToRimMaxBoxOut = 7.0
DIST_ToRimMinBoxOut = 2.
DIST_BoxOut = 1.0
DIST_Block = 2.0 -- bhcho 070615
DIST_LayUp = 2.425 -- bhcho 070621
DIST_ChangeMark = 1.0
-- //

-- 070515 fabien
-- 공 상태 (In:GetBallState() 리턴 값)
BALLSTATE_NONE = 0
BALLSTATE_USER = 1
BALLSTATE_LOSE = 2
BALLSTATE_SHOOT = 3
BALLSTATE_PASS = 4
-- 070515 fabien end

-- ⚠ Pass 48: the unit of every TIME_* below is FRAMES, not milliseconds.
-- FrameCount is incremented once per AI tick (`FrameCount = FrameCount+1`,
-- system_functions.lua line 90) and every consumer compares it as
-- `GetPrevFrame() + TIME_X >= FrameCount` (Action.lua lines 96, 113, 121, 535).
-- TIME_FaceUp = 15 therefore means "15 AI ticks after the previous action",
-- not 15 ms. Reading these as milliseconds overstates them by ~3 orders.
-- The `-- NN` trailing number on most rows is the PREVIOUS value, kept by the
-- author; only the value before the comment is live.
TIME_ViolShoot = 4		-- 070517 fabien TEST

TIME_FaceUp = 15 -- 30
TIME_Disturb = 5 -- 10
TIME_Fake = 7 -- 15
TIME_BackDown =  30 -- 60
TIME_NoOutput =  30 -- 60
TIME_WarmUp = 75 -- 150
TIME_StandToShoot =  3 -- 5
TIME_Turn =  15 -- 5

MAX_Prob = 10 -- 070612 bhcho

count_HasNotMoved = 0		-- 070517 fabien
COUNT_HasNotMovedToPass = 6	-- 070517 fabien TEST

PROB_TipIn = 0.5 -- bhcho 070625 TipIn 확률

GF_KEYCODE_NONE = 0
	
GF_KEYCODE_ENTER = 1
GF_KEYCODE_ESCAPE = 2

GF_KEYCODE_UP = 3
GF_KEYCODE_DOWN = 4
GF_KEYCODE_LEFT = 5
GF_KEYCODE_RIGHT = 6

GF_KEYCODE_DIR_7 = 7 -- North west.
GF_KEYCODE_DIR_9 = 8 -- North east.
GF_KEYCODE_DIR_1 = 9 -- South west.
GF_KEYCODE_DIR_3 = 10 -- South east.

GF_KEYCODE_A = 11
GF_KEYCODE_S = 12
GF_KEYCODE_D = 13
GF_KEYCODE_W = 14
GF_KEYCODE_E = 15
GF_KEYCODE_Q = 16
-- 070529 fabien Korea key addition
GF_KEYCODE_Z =17
GF_KEYCODE_C = 18
GF_KEYCODE_F = 19

GF_KEYCODE_D_ = 20
GF_KEYCODE_D_D = 21
GF_KEYCODE_D_D_D = 22

GF_KEYCODE_D_A = 23
GF_KEYCODE_S_D = 24
GF_KEYCODE_D_S = 25
GF_KEYCODE_D_Q = 26
GF_KEYCODE_D_E = 27
GF_KEYCODE_D_Z = 28
GF_KEYCODE_D_C = 29
GF_KEYCODE_S_S = 30
GF_KEYCODE_D_F = 31

GF_KEYCODE_1 = 32
GF_KEYCODE_2 = 33
GF_KEYCODE_3 = 34
GF_KEYCODE_4 = 35
GF_KEYCODE_5 = 36
GF_KEYCODE_6 = 37
GF_KEYCODE_7 = 38
GF_KEYCODE_8 = 39
GF_KEYCODE_9 = 40
GF_KEYCODE_0 = 41

GF_KEYCODE_SPACE = 42

GF_KEYCODE_LSHIFT = 43
GF_KEYCODE_RSHIFT = 44
GF_KEYCODE_LCONTROL = 45

GF_KEYCODE_R = 46

GF_KEYCODE_COUNT = 47

CENTER  = 0

SHOOTING_GUARD = 6
POINT_GUARD = 5
GUARD   = 2

FORWARD = 1
POWR_FORWARD = 3
SMAL_FORWARD = 4

-- 070515 fabien
vLastLoc = {x=0,z=0}		
DIST_EffectiveMove = 0.02


-- 070611 bhcho 캐럭터
STATE_NONE = 0
STATE_STAND = 1
STATE_MOVE = 2
STATE_HANDCHANGE = 3
STATE_COLLISION = 4
STATE_TURN = 5
STATE_ROTATE = 6
STATE_PASSIN = 7
STATE_PASSIN2 = 8
STATE_PASSOUT = 9
STATE_PASSOUT2 = 10
STATE_SHOOT = 11
STATE_SHOOT2 = 12
STATE_SHOOTCLUTCH = 13
STATE_DRSHOOT = 14
STATE_GOSHOOT = 15
STATE_REBOUND = 16
STATE_TIPOUT = 17
STATE_TIPIN = 18
STATE_BLOCK = 19
STATE_BLOCKOUT = 20
STATE_STEALIN = 21
STATE_STEALOUT = 22
STATE_CATCH = 23
STATE_ALLYOOP = 24
STATE_DRIVEIN = 25
STATE_CHECK = 26
STATE_CROSSOVER = 27
STATE_SCREEN = 28
STATE_FACEUP = 29
STATE_BOXOUT = 30
STATE_BACKDOWN = 31
STATE_PASSREQ = 32
STATE_PIVOT = 33
STATE_DOWN = 34
STATE_SHOOTAFTER = 35
STATE_GOALINAFTER = 36
STATE_VICTORY = 37
STATE_LOSE = 38
STATE_DASHDRIBBLE = 39
STATE_RUNTOGETBALL = 40
INPUT_SIGNAL = 41          -- NOT a state: a signal constant parked inside the block
STATE_MAX = 42             -- highest legal value; 41 is reserved/INPUT_SIGNAL



-- 기본 AI 함수
--dofile("dreamAI/Script/system_functions.lua")



-----------------------------------------------------------------------------
--END_OF_HEADER. DO NOT DELETE THIS LINE. STATES DEFINITION BEGINS HERE --

-- ⚠ Pass 47: the 26 names below are a SECOND, INDEPENDENT namespace and do NOT
-- collide with the 42 above, despite reusing the STATE_ prefix and overlapping
-- integer values. STATE_Start = 0 here vs STATE_NONE = 0 above; STATE_Shoot = 5
-- here vs STATE_TURN = 5 above; STATE_Block = 10 here vs STATE_PASSOUT2 = 10
-- above. The block above is the character/animation state used on the wire
-- (P2P 1001 charState); this block is the AI behaviour state used only inside
-- the Lua agent, and must never be serialised into a packet field.
STATE_Start = 0
STATE_Attack = 1
STATE_AttackStart = 2
STATE_StandA = 3
STATE_MoveA = 4
STATE_Shoot = 5
STATE_NoBall = 6
STATE_NoBallStart = 7
STATE_Defence = 8
STATE_DefenceStart = 9
STATE_Block = 10
STATE_StealIn = 11
STATE_DefenceMove = 12
STATE_DefenceMoveStart = 13
STATE_StandD = 14
STATE_MoveD = 15
STATE_Common = 16
STATE_CommonStart = 17
STATE_Catch = 18
STATE_Rebound = 19
STATE_MoveC = 20
STATE_PassOut = 21
STATE_Offence = 22
STATE_OffenceStart = 23
STATE_MoveO = 24
STATE_StandO = 25

-- 070425 fabien
STATE_table =
{
	"start",	
	"attack",
	"attStart",
	"standA",
	"moveA",
	"shoot",
	"noBall",
	"noBStart",
	"defence",
	"defStart",
	"block",
	"stealIn",
	"defMove",
	"defMStart",
	"standD",
	"moveD",
	"common",
	"comStart",
	"catch",
	"rebound",
	"moveC",
	"passOut",
	"offence",
	"offStart",
	"moveO",
	"standO"	
}
-- 070425 end

-- 070620 sonam
-- ⚠ Pass 49: SKILL_* is a BITMASK, not an enumeration. Every value is a power
-- of two (1, 2, 4, 8, ... 134217728 = 2^27), and the client tests them as
-- `if ( (mask & 0x8000000) != 0 )` — e.g. 0x8000000 (SKILL_HOOKUP) appears as a
-- literal in 25 places in FreeStyleU_DEVM.exe.c, 0x4000000 in 23, 0x2000000 in 26.
-- Consequences for an implementation:
--   * the field is a 32-bit mask; bit 27 (2^27 = 134217728) is the highest used,
--     so an int32 or uint32 is required and an int16/u16 will silently truncate.
--   * a value is a SET of skills, not one skill. Do not validate it against the
--     22 values below as if it were an enum; any combination of bits 0..27 is legal.
--   * `SKILL_X == n` is a membership test only when the mask has exactly that bit.
-- Contrast BALLSTATE_* above, which IS an enumeration (0..4, mutually exclusive).
--
-- ⚠ Pass 49, the important half: the Lua names only 22 of the bits, but the
-- client decodes far more. `sub_5B9560` is a FOUR-CHANNEL decoder with a
-- different bit width per channel, selected by its `a3` argument:
--
--     channel 0 / 3 : bits 0..31   (32-bit; the chain ends with `if ( a2 < 0 )
--                                   out[63] = 1;` — the sign test IS bit 31)
--     channel 1     : bits 0..30   + sign test
--     channel 2     : bits 0..19   (20-bit mask, narrowest)
--     channel 4     : bits 0..30   + sign test
--
-- Each bit sets `out[i] = 1` for its index, so the decoder is a straight
-- bitmask -> array expansion. Sample from channel 0:
--     if ( (mask & 0x20)      != 0 ) out[5]  = 1;
--     if ( (mask & 0x40)      != 0 ) out[6]  = 1;
--     ... one `if` per bit ...
--     if ( (mask & 0x8000000) != 0 ) out[27] = 1;   /* SKILL_HOOKUP */
--     if ( (mask & 0x10000000)!= 0 ) out[28] = 1;   /* no Lua name */
--     if ( (mask & 0x20000000)!= 0 ) out[29] = 1;   /* no Lua name */
--     if ( (mask & 0x40000000)!= 0 ) out[30] = 1;   /* no Lua name */
--     if ( a2 < 0 )                  out[63] = 1;   /* bit 31, sign test */
--
-- Consequences:
--   * The gaps in the list below (bit 12, 20, 21, 22, 23, 26) are NOT reserved.
--     They are decoded by the client and merely have no Lua-side constant.
--     bit 26 (0x4000000) appears in 23 places in the exe, always adjacent to the
--     bit-27 test. Treat every decoded bit as a possible server-set flag.
--   * The channel matters: a 20-bit channel-2 mask cannot carry bit 23 at all,
--     so "bit N is set" is only meaningful once you know which channel fed it.
--   * Channel 0/3 uses the negative-value test for bit 31, so a mask with bit 31
--     set arrives as a negative `int32`. Use signed comparison or uint32 casts
--     consistently — mixing them turns bit 31 into a "no bits set" result.
--
-- WHERE THE DECODED BITS LAND (Pass 49). The destination is a pair of 32-bit
-- arrays on the character object, and the channel picks which:
--     channel 0 -> obj + 808     channel 3 -> obj + 744
--     channel 1 -> obj + 808     channel 4 -> obj + 744
--     channel 2 -> obj + 808
-- So +808 holds the union of channels 0,1,2 and +744 holds channels 3,4. Callers
-- always invoke the group together (see 0x0064CA30, 0x009515D0, 0x009822F0,
-- 0x00B0D6D0). 0x0098C5F0 passes a literal 1 for the mask with channels 1/3/4,
-- which confirms each call sets ONE bit, not a full mask, in that path.
--
-- Practical rule for a server or emulator: model the applicant's skill set as
-- TWO 32-bit words (+744 and +808), each a bitmask over the indices above, and
-- recall that channel 2 is only 20 bits wide, so bits 20..31 of the +808 word
-- can never arrive through channel 2.
SKILL_SHOOTFAKE		=	1	-- 공을가진 직접공격수가 D버튼을 살짝 누름(슛페이크)
SKILL_FADEAWAY2     =   2	--공을가진 직접공격수가 미들슛 지역에서 골대 반대방향으로 키를 누르고 D를 누름
SKILL_FADEAWAY3     =   4	--공을가진 직접공격수가 3점슛 지역에서 골대 반대방향으로 키를 누르고 D를 누름
SKILL_HOOKSHOOT     =   8	--공을가진 직접공격수가 골밑슛 지역에서 골대 반대방향으로 키를 누르고 D를 누름   
SKILL_DBCLUTCH      =   16	--공을가진 직접공격수가 드라이브인 지역이나 골밑 지역에서 골대 방향으로 키를 누르고 D,D를 누름    
SKILL_ALLYOOPJUMP   =   32	--포인트가드가 F버튼으로 앨리웁을 던져주면 공을 잡기 위해 점프를 하는 동작(가드가 F눌러 공을 올리면 강제로 점프를 함)
SKILL_SHOOTMARK     =   64	--공격자 앞에서 손을들어 마크하는 기술 (수비시 A키)
SKILL_BLOCKCATCH    =   128	--슛을 블락할때 공을 처내는게 아닌 공을 공중에서 잡아버리는 기술(수비시D,D)
SKILL_DIVECATCH     =   256	--루즈볼을 잡기 위해 다이빙캐치를 하는 모션.(공 루즈볼시 S)
SKILL_TIPOUT        =   512	--리바운드 시도시 공을 잡는게 아니라 공을 위로 쳐내는 모션.(리바운드시 A버튼)
SKILL_TIPIN         =   1024	--리바운드 시도시 공을 림으로 다시 밀어 넣는 모션(리바운드시 D)
SKILL_TIPDUNK       =   2048	--팁인 시도시 확률로 발동. 팁인이 아닌 공을 공중에서 잡고 덩크를 시도(리바운드시 D)
--SKILL_NONSTOPPASS   =   4096	--
SKILL_SHOOTPASS     =   8192	--직접 공격수가 골대 방향으로 화살표를 누르고 D,S를 연속적으로 누르면 슛모션중에 패스를 함.(공격시 방향키+D,S)
SKILL_ALLYOOPPASS   =   16384	--직접 공격수가 앨리웁 패스를 골대방향으로 던져준다. (공격시 F버튼)
SKILL_HOOKUPPASS    =   32768	--직접 공격수가 골밑지역에서 골대 방향으로 화살표를 누르고 D,F를 연속적으로 누르면 슛모션중에 앨리웁 패스를 준다..(공격시 방향키+D,F)
SKILL_SCREEN        =   65536	--간접 공격수가 충돌하는 수비수를 밀어내는 동장(공을 가지고 있지 않은 공격수 W)      
SKILL_FACEUP        =   131072	--수비수가 드리블을 막기 위해 하는 동작(수비시 W)
SKILL_BOXOUT        =   262144	--리바운드시 뒤에 있는 캐릭터가 공을 잡지 못하게 등으로 막는 기술(공이 루즈볼시 W)
SKILL_THROWPASS     =   524288	--패스를 받는 사람이 달리는 중에서도 패스를 받을 수 있도록 함 (S키를 누를때 패스 받는사람으로 확인)
--SKILL_RESERVED0     =   1048576	--
--SKILL_RESERVED1     =   2097152	--
--SKILL_RESERVED2     =   4194304	--
--SKILL_RESERVED3     =   8388608	--
SKILL_DIRECTPASS    =   16777216	--직접공격수가 Q, E로 원하는 캐릭터에게 패스해주는 기술
SKILL_BACKDRIBBLE   =   33554432	--직접공격수가 골대 반대 방향으로 드리블을 하는 기술(골대 반대방향 방향키+A)
--SKILL_DFAKEDRIBBLE  =   67108864	--
SKILL_HOOKUP        =   134217728	--공중에서 공받아 덩크할 수 있게 패스하는 기술(포인트 가드만 가질 수 있는 기술 F키로 발동)
--SKILL_ANYDUNK       =   268435456	--
--SKILL_DFAKEPOWER    =   536870912	--
--SKILL_FAKEPOWERRAN  =   1073741824	--
--SKILL_DREAMSHAKE    =   2147483648	--
-- 070620 end
```

---

## 5. `CInfoSys` Global Session & Character Memory Layout (`vtable+92`)

Throughout `FreeStyleU_DEVM.exe`, network senders and S2C handlers access the singleton `CInfoSys` instance via `(*(int (__thiscall **)(_DWORD))(**(_DWORD **)(this + 144) + 92))(*(_DWORD *)(this + 144))` (or `*(this + 36)` when `this` is a `CInterfaceLayer*`, or `*(this + 3)` when `this` is a `CLogicLayer*`). Exact field offsets verified from `0x005A70D0`–`0x005B86D0`, `0x00728EC0`, `0x007292D0`, `0x0072AF20`, and `0x00623490`:

| `CInfoSys` Offset | Relative to `+1416` (`Src`) | Type | Field Name & Wire Role |
| :---: | :---: | :--- | :--- |
| `+63` | — | `uint8` | `bIsOperator` (GM/Operator privilege flag set by `S2C 1024`; gates the `rt` chat command -> `C2S 40002` in `0x00702D30` and `0x00825E40` *(corrected Pass 129 — defect `99`: `0x00811150` is not a function boundary; it lies `0xE60` bytes into the function that starts at `0x008102F0`, whose body never mentions `40002` or `"rt"`. See §4 defect `99`)*) |
| `+260` (`+65*4`) | — | `int32` | `dwCountryCode` (`0`=KOR, `1`=CHN, **`2`=TWN**, `3`=JPN, `4`=USA, `5`=PHP — from `ui_login/skin.bml`) |
| `+288` | — | `char[16]` | `szSkinVersion` (`"4.12"` in TW `2013-04-16` — parsed from `<version>Ver4.12</version>`) |
| `+304` / `+320` | — | `char[16]` / `uint16` | `szLocalPeerIP` / `uLocalPeerPort` (`sub_5A7C70` / `sub_5A7CB0`) |
| `+328` | — | `uint8` | `bIsAuthenticated` (`1` after `S2C 1004` in `CInterfaceLayer_Login`) |
| `+336` / `+592` | — | `char[256]` / `uint32` | `szLoginServerIP` / `dwLoginServerPort` (`sub_5A7CF0` / `sub_5A7D20`, default `203.73.22.71:10001`) |
| `+596` / `+852` | — | `char[256]` / `uint32` | `szChannelServerIP` / `dwChannelServerPort` (`sub_5A7D50` / `sub_5A7D80`) |
| `+856` / `+1112` | — | `char[256]` / `uint32` | `szClubOrLobbyServerIP` / `dwClubOrLobbyServerPort` (`sub_5A7DB0` / `sub_5A7DE0`) |
| `+1116` / `+1372` | — | `char[256]` / `uint32` | `szVSLobbyOrUnionServerIP` / `dwVSLobbyOrUnionServerPort` (`sub_5A7E10` / `sub_5A7E40`) |
| `+1416` | `+0` | `char[41]` | `szUserID` (Account Login ID, NUL-padded; sent in `C2S 15001` `+86` & `C2S 1003` `+0`) |
| `+1457` | `+41` | `char[33]` | `szPassword` (Plaintext/MD5 password, NUL-padded; sent in `C2S 15001` `+127` & `C2S 1003` `+85`) |
| `+1490` | `+74` | `char[37]` | `szSSOToken` (Web-Launcher SSO token, NUL-padded; sent in `C2S 15001` `+160`) |
| `+1527` | `+111` | `char[37]` | `szSessionKey` (Issued by Login `S2C 1004`, echoed in `C2S 1003` `+81` / `+151`) |
| `+1564` | `+148` | `char[64]` | `szExtraLaunchParam` (CLI token 7/8 from `FSLauncher.exe`) |
| `+3613` | `+2197` | `char[33]` | `szSecondaryAuthToken` (Echoed in `C2S 1003` `+118` in Channel/VSLobby/Club variants) |
| `+3812` | `+2396` | `int32` | `dwBillingUserIdx` (Publisher numeric account UID; sent in `C2S 15001` `+82`) |
| `+3857` | `+2441` | `uint8` | `uUserAge` (`1..99`, set by Login `S2C 1004`) |
| `+3858` | `+2442` | `uint8` | `uUserGender` (`1` = Male, `2` = Female, set by Login `S2C 1004`) |
| `+3860` | `+2444` (`dword[611]`) | `int32` | `dwSiteCode` (Publisher/portal ID, e.g., `0` direct, `1` JCG; sent in `C2S 15001` `+53` & `C2S 1003` `+41`) |
| `+3864` | `+2448` | `char[21]` | `szPartnerSubID` (Sub-account/partner string; sent in `C2S 15001` `+57` & `C2S 1003` `+45`) |
| `+3888` | — | `int32` | `dwChannelMode` (`% 100 == 2` = Club/Team channel, etc.) |
| `+4052` | `+2636` (`dword[659]`) | `int32` | `dwLoginTypeFlags` (Sent in `C2S 15001` `+78` & `C2S 1003` `+66`) |
| `+4057` | `+2641` (`v10 + 1`) | `char[15]` | `szGameID` (Active character nickname in `cp950`; sent in `C2S 1003` `+66` / `+70`) |
| `+4236` | — | `int32` | `dwCharLevel` (Active character level `1..45+`) |
| `+4452` | — | `uint8` | `uPracticeChallengeCat` (Practice Challenge category byte sent in `C2S 8201` `+0x00` by `S2C 8204` `0x009A7590`) |
| `+4456` | — | `int32` | `dwPracticeStageIdx` (Practice Challenge stage index set by `S2C 8202` `0x009A4BE0`; `+1` sent in `C2S 8201` `+0x01`) |
| `+4460` / `+4464` | — | `int32` / `int32` | `dwPracticeTargetA` / `dwPracticeTargetB` (Set by `S2C 8202` `+0x02..+0x09` in `0x009A4BE0`) |
| `+4468` | — | `int32` | `dwPracticeLiveScore` (Live Practice Challenge score/timer set by `S2C 8206` `0x009A7750`) |
| `+4728` | — | `SGameOption` | Client settings loaded from `.\game.cfg` (`+52` camera, `+76` sound, `+80` music, `+112`crowd) |
| `+4736` | — | `int32` | `dwLobbyLayerMode` (`4` = `Layer 57` Group/Union Lobby, else `Layer 2` Standard Lobby) |
| `+4740` | — | `int32` | `dwMatchSubModeFlags` (`128` = Practice/Tutorial sub-mode checked in `0x00989D30`, `0x009A0800`, `0x00A2ACC0`) |
| `+4752` | — | `int32` | `dwPracticeChatEnable` (`1` routes `S2C 3012` to Layer `52` `cmdId=16` in `0x009A0780`) |
| `+4760` | — | `int32` | `dwSelectedCourtID` / `dwActiveRoomState` |
| `+4812` | — | `int32` | `dwBackgroundThemeID` |
| `+4842` | — | `uint8` | `bFrameCheckCompleted` (`0` triggers `Layer 106` `CInterfaceLayer_PopupFrameCheck` after Login) |
| `+5596` | — | `int32` | `dwReconnectState` (`0` initial, `1`/`2` reconnect flags in `C2S 1003`) |
| `+5600` | — | `uint8` | `uClientNetFlag` (Sent as `int32` before `szServerAuthTicket` in `C2S 1003` / `1023`) |
| `+5602` | — | `char[21]` | `szServerAuthTicket` (`sub_5A7E70`/`5A7EA0`; issued by Login `S2C 1004`, verified by Channel `C2S 1003`/`1023`) |
| `+5623` | — | `char[41]` | `szClubServerTicket` (`sub_5A7ED0`/`5A7F00`) |
| `+5664` | — | `char[44]` | `szAuxServerTicket` (`sub_5A7F30`/`5A7F60`) |
| `+5708` | — | `int32` | `dwPointBalance` (Game Gold / FreeStyle Points) |
| `+5712` / `+5713` | — | `uint8` / `uint8` | `bJoinedClub` / `bClubAdminGrade` |
| `+6012` | — | `int32` | `dwAdRegionCode` (`sub_5B86D0()`; `0` in TW — `0` writers in binary, keeping `CTricodClient` IGA dormant) |
| `+6081` | — | `char[256]` | `szXorHexCredentials` (`sprintf("%s:%s:%d", id, pw, site) ^ 0x1E` uppercase hex in CLI `case 4`) |
| `+6593` | — | `uint8` | `bIntentionalServerSwitch` (`1` suppresses `T_MSG_NET_007` disconnect popup during server handoff) |
| `+6744` | — | `uint8` | `bSpectatorViewActive` (set `=1` by `sub_8AD9A0` immediately after a successful `C2S 8065` observer-mode request, also by `sub_8ADB50`/`sub_8C0F50`/`sub_8CFD80`/`sub_709670`; cleared `=0` by `CInterfaceLayer_Channel::sub_6125F0`, `CInterfaceLayer_ClubLobby::sub_641790`, `CInterfaceLayer_Lobby::sub_6EE640`). Suppresses live replay recording in P2P dispatchers `0x00979E30`, `0x00989D30`, `0x00A25300` **and** suppresses P2P transmit via `sub_A1A8D0` when `m_Observer == 1`. Not the same as the replay status word `dword_11B5ED8+67` |
| `+6960..+6984` | — | `28+` B | Active Tournament / GroupBattle state (`sub_5A7BA0`) |
| `+7304` | — | `int32` | `dwActiveChannelID` (Set by `S2C 6082` `Process_EnterChannel`) |
| `+7348` / `+7352` | — | `int32` / `int32` | `dwRoomRuleParamA` / `dwRoomRuleParamB` (Set by `S2C 4010` `+0x4B..+0x52` in `0x00AAA230`) |

### 5.1 Global Anti-Cheat Termination Latch (`byte_11B13CC`)

- **`byte_11B13CC` (`0x011B13CC`):** Initialized to `0`. Set to `1` ONLY inside HackShield violation handlers (`0x005A4310`, `0x005A4A90`, `0x005F8190`, `0x00A2F4D0`, `0x00A68290` on codes `0x1C040`–`0x1C042`, `0xE904000C`, `0xE904000E`). When `byte_11B13CC == 1`, `C2S 15001` (`0x00728EC0`) refuses to transmit and `T_MSG_NET_007` disconnect popups are suppressed so the anti-cheat violation dialog remains on screen. *(Note: `0x00CCD686` is a code address inside `.text` (prologue `55 8B EC`), not a string location — the `/ASRY` literal is assembled on the stack by six `movb $imm8,-0x534..-0x52f(%ebp)` immediates at `0x00CCEF45`–`0x00CCEF68`, which is why a raw byte scan for `ASRY` returns `-1` everywhere; it **is** compiled and is documented in §1 of this volume and in `AUDIT-inventory.md` §3.2 (machine-verified, `tools/asry-check.py`). Separately, singleton `byte_11B67E8` at `sub_AE7190` `0x00AE7190` probes `"C:\\WINDOWS\\system32\\CheatSetting.txt"` at startup to gate the `$lv..$OMT` developer cheat parser `0x00AE71D0` → `C2S 40001` / `S2C 40000`.)*

---

## 6. Complete `TW 2013-04-16` Game-Data Wire ID Catalogs

### 6.1 Base Character Body Types (`char_type_anim.bml`) & Special Characters (`specialcharacter_info.pak`)

- **Base Body Types (`uint8` / `int32` `charType`):** `1` = Tall Male (`c_common_3.sap`), `2` = Standard Male (`c_common_3.sap`), `3` = Short Male (`c_common_3.sap`), `4` = Tall/Standard Female (`c_female_1.sap`), `5` = Short Female (`c_female_1.sap`).
- **Special Character Groups (`groupstring.bml`):** `1` = `SpecialCharacter`, `2` = `WonderGirls`, `3`/`4` = `KBL`, `5` = `KARA`, `7` = `FX` (`f(x)`), `8` = `MUDO` (*Infinite Challenge*), `9` = `TARA` (`T-ara`), `15` = `SpecialCharacter`.

| `FaceID` (Wire ID) | Internal Code | TW Localized Name (`cp950`) |
| :---: | :--- | :--- |
| `9` | `ALICE` | 艾莉絲 |
| `10` | `HOWL` | 豪爾 |
| `11` | `FRANCIS` | 佛蘭西斯 |
| `12` | `SACHI` | 幸 |
| `13` | `MIKA` | 美香子 |
| `14` | `YOSHINO` | 芳乃 |
| `15` | `SIEG` | 西格蒙 |
| `16` | `OPHELIA` | 歐菲莉亞 |
| `17` | `RAYMOND` | 雷蒙 |
| `18` | `MANTIS_B` | 曼緹絲B |
| `19` | `MANTIS_A` | 曼緹絲A |
| `20` | `SPIDER_B` | 史柏 TypeB |
| `21` | `SPIDER_A` | 史柏 TypeA |
| `22` | `HONEYBEE_B` | 蜜糖 TypeB |
| `23` | `HONEYBEE_A` | 蜜糖 TypeA |
| `24` | `MIKAN` | 蜜柑 |
| `25` | `RINGO` | 信濃蘋果 |
| `26` | `ICHIGO` | 草莓妹 |
| `27` | `GARCIA` | 加西亞 |
| `28` | `LISA` | 莉莎 |
| `29` | `COCO` | 可可(COCO) |
| `30` | `CHITOSE` | 春日千歲 |
| `31` | `YAKUMO` | 夏目八雲 |
| `32` | `CHARLOTTE` | 夏洛特 |
| `33` | `MAYA` | 冬月摩耶 |
| `34` | `DEACON` | 鄧肯 |
| `35` | `CHIYAN` | — |
| `36` | `LONGJUNXUAN` | — |
| `37` | `CHENRUOLING` | — |
| `41` | `JACK` | 傑克 |
| `42` | `ANTWAN` | 安東 |
| `38` | `ATOOBER` | 阿土伯 |
| `39` | `ANDY` | 潮台客 |
| `46` | `HOWSAOZE` | 豪小子 |
| `48` | `KIRILENKO` | — |
| `49` | `Sasha` | 莎夏 |
| `50` | `Andre` | 安德烈 |
| `51` | `Charlie` | 查理 |
| `43` | `SARU` | 徐虎 |
| `44` | `BIGSLAM` | 桓雄 |
| `45` | `BONGTOO` | 紙袋人 |
| `86` | `HARA` | 具荷拉 |
| `87` | `SEUNGYEON` | 韓勝妍 |
| `88` | `GYURI` | 朴奎利 |
| `89` | `JIYEONG` | 姜智英 |
| `90` | `NICOLE` | 妮可 |
| `91` | `SUNMI` | ?? |
| `92` | `SOHEE` | 昭熙 |
| `93` | `YEAUN` | 譽恩 |
| `94` | `UBIN` | 瑜斌 |
| `95` | `SUNYE` | 先藝 |
| `96` | `SULLI` | — |
| `97` | `VICTORIA` | — |
| `98` | `AMBER` | — |
| `99` | `KRYSTAL` | — |
| `100` | `LUNA` | — |
| `101` | `LEESANGMIN` | — |
| `102` | `MUNKYEONGEUN` | — |
| `103` | `SEOJANGHUN` | — |
| `104` | `HASEUNGJIN` | — |
| `105` | `BANGSEONGYUN` | — |
| `106` | `KIMSEUNGHYEON` | — |
| `107` | `JOOHEEJUNG` | — |
| `108` | `KIMJOOSUNG` | — |
| `109` | `JEONTAEPUNG` | — |
| `110` | `LEESEUNGJOON` | — |
| `111` | `KIMMINSOO` | — |
| `112` | `HAMJIHOON` | — |
| `113` | `YOOJAESEOK` | — |
| `114` | `JUNGHYUNGDON` | — |
| `115` | `NOHONGCHUL` | — |
| `116` | `PARKMYUNGSOO` | — |
| `117` | `GIL` | — |
| `118` | `JUNGJUNHA` | — |
| `119` | `JIYEON` | — |
| `120` | `HYOMIN` | — |
| `121` | `HWAYOUNG` | — |
| `122` | `EUNJUNG` | — |
| `123` | `QRI` | — |
| `124` | `SOYEON` | — |
| `125` | `BORAM` | — |
| `126` | `HYUNA` | — |
| `127` | `JIHYUN` | — |
| `128` | `JIYOON` | — |
| `129` | `SOHYUN` | — |
| `130` | `GAYOON` | — |
| `131` | `YURI` | — |
| `132` | `TIFFANY` | — |
| `133` | `SOOYOUNG` | — |
| `134` | `YOONA` | — |
| `135` | `SEOHYUN` | — |
| `136` | `SUNNY` | — |
| `137` | `TAEYEON` | — |
| `138` | `JESSICA` | — |
| `139` | `HYOYEON` | — |
| `140` | `LIUTIANWEI` | — |
| `141` | `ZHAOSIXUAN` | — |
| `142` | `LEER` | — |
| `143` | `MURUI` | — |
| `144` | `LININGFU` | — |
| `145` | `SUNWUKONG` | 孫悟空 |
| `146` | `ZHUBAJIE` | 豬八戒 |
| `147` | `SHAWUJING` | 沙悟淨 |
| `148` | `TANGSENG` | 三藏 |

### 6.2 Match Achievement Wire IDs (`achievereward.txt`)

| `AchievementRewardNo` | TW Name (`cp950`) |
| :---: | :--- |
| `45` | 第一得分 |
| `46` | 第一籃板 |
| `47` | 第一助攻 |
| `48` | 第一封阻 |
| `49` | 第一抄截 |
| `50` | 得10分 |
| `51` | 5助攻 |
| `52` | 5籃板 |
| `53` | 3封阻 |
| `54` | 3抄截 |
| `55` | 連續3次得分 |
| `56` | 連續3次籃板 |
| `57` | 連續火鍋 |
| `58` | 最佳得分 |
| `59` | 最佳妙傳 |
| `60` | 重力籃板王 |
| `61` | 最?封阻王 |
| `62` | 最靈巧抄截王 |

### 6.3 Skill & Freestyle Wire IDs (`skillshop.txt`)

| `SkillNo` | `Kind` | Skill / Freestyle Name (`cp950`) | Input Trigger |
| :---: | :---: | :--- | :--- |
| `0` | `2` | 投籃假動作 | 輕擊D鍵 |
| `1` | `2` | 後仰跳投 | 與籃框相反的方向鍵+D鍵 |
| `2` | `2` | 3分線後仰跳投 | 與籃框相反的方向鍵+D鍵 |
| `3` | `2` | 勾射投籃 | 與籃框相反的方向鍵+D鍵 |
| `4` | `2` | 空中拉桿投籃 | 與籃框同方向的方向鍵+D, D |
| `5` | `2` | Alley-Oops空中傳球 | D,F |
| `6` | `2` | 投籃干擾 | A |
| `7` | `2` | 火鍋截球 | D,D |
| `8` | `2` | 飛身撲球 | S |
| `9` | `2` | 撥籃板球 | A |
| `10` | `2` | 第一時間補籃 | D,D |
| `11` | `2` | 第一時間補灌 | D,D |
| `12` | `2` | 快速傳球 | 接到球之前按S鍵 |
| `13` | `2` | 假投真傳 | 與籃框同方向的方向鍵+D , S |
| `14` | `2` | Alley-Oops助攻傳球 | F |
| `15` | `2` | 鉤射傳球 | 與籃框同方向的方向鍵+D , F |
| `16` | `2` | 掩護卡位 | 按住W鍵 |
| `17` | `2` | 蹲低防守 | 按住W鍵+方向鍵 |
| `18` | `2` | 籃下卡位 | 按住W鍵+方向鍵 |
| `19` | `2` | 穿越傳球 | S |
| `20` | `2` | 肩部假動作突破 |  |
| `21` | `2` | 後退運球 | 與籃框反方向的方向鍵+A |
| `22` | `2` | 擊臉 |  |
| `23` | `2` | 強力阻擋 |  |
| `24` | `2` | 行進間快速傳球 | Q鍵或E鍵 |
| `25` | `2` | 後退運球 | 與籃框反方向的方向鍵+A |
| `26` | `2` | 連續假動作突破 | A+左方向鍵 -> 左方向鍵(以左為準) |
| `27` | `2` | 鉤射傳球 | 與籃框同方向的方向鍵+D,F |
| `28` | `2` | 自由灌籃 | F |
| `29` | `2` | 籃下轉身假動作 | 強力運球時再按下相同方向的方向鍵 |
| `30` | `2` | 強力運球轉身 | 按住W鍵然後放開+與籃框反方向的方向鍵 |
| `31` | `2` | 連續轉身假動作 | 方向鍵+W ,+左,右鍵短暫輸入 |
| `32` | `2` |  |  |
| `33` | `2` |  |  |
| `34` | `2` | 空中勾射投籃 | 方向鍵(球防方向為基準 左或右) + D, D |
| `35` | `2` | 內向投籃 | 方向鍵(球防方向為基準 左或右) + D, D |
| `36` | `2` | 快速投籃 | 方向鍵(球防方向為基準 左或右) + D, D |
| `37` | `2` | 投籃之中直接傳球 | 與籃框同方向的方向鍵 +D, Q或 E |
| `38` | `2` | Two Step | 方向鍵(籃框方向)+A |
| `39` | `2` | Turn around  Fadeaway | Backdown 中方向鍵按籃框的相反方向+F |
| `40` | `2` | Back step | 與籃框反方向的方向鍵 +A |
| `41` | `2` | 後退運球2 | A+後方向+左（右）方向 |
| `42` | `2` |  |  |
| `43` | `2` | 蹲低防守2 | W+A+左（右）方向 |
| `44` | `2` | 投籃假動作傳球 | 方向鍵+R |
| `45` | `2` | 空中拉桿投籃2 | (背向籃框)+W 左,右 快速反覆後+DD |
| `47` | `2` | 過人傳球 | 過人途中按S |
| `48` | `2` |  |  |
| `49` | `2` | 切入傳球 | 方向鍵 + S |
| `50` | `2` | 3分空中傳球 | 方向鍵 + F |
| `54` | `2` | 快跑傳球強化1 |  |
| `55` | `2` | 快跑傳球強化2 |  |
| `56` | `2` | 快跑傳球強化3 |  |
| `57` | `2` | 強力運球轉身2強化 |  |
| `58` | `2` | 灌籃 UP |  |
| `59` | `2` | 第一時間補灌1 |  |
| `60` | `2` | 第一時間補灌2 |  |
| `61` | `2` | 強力卡位強化 |  |
| `62` | `2` | 快速運球 | 方向鍵 + F |
| `63` | `2` | 撲接快傳 | S,S |
| `0` | `3` | 雙手倒灌 |  |
| `1` | `3` | 雙手強力灌籃 |  |
| `2` | `3` | 單手虛扣 |  |
| `3` | `3` | 籃下單手拋射 |  |
| `4` | `3` | 單手強力灌籃 |  |
| `5` | `3` | 強力投籃干擾 |  |
| `6` | `3` | 抓球 |  |
| `7` | `3` | 胯下轉身運球1 |  |
| `8` | `3` | 單手投籃 |  |
| `9` | `3` | 強力卡位 |  |
| `10` | `3` | 快速上籃1 |  |
| `11` | `3` | 快速上籃2 |  |
| `12` | `3` | 胯下運球過人 |  |
| `13` | `3` | 轉身背向三分球 |  |
| `14` | `3` | 單手灌籃 |  |
| `15` | `3` | 飛身灌籃 |  |
| `16` | `3` | 雙手大車輪灌籃 |  |
| `17` | `3` | 籃下運球假動作 |  |
| `18` | `3` | 中距離跳投 |  |
| `19` | `3` | 360度雙手灌籃 |  |
| `20` | `3` | 飛身灌籃 |  |
| `21` | `3` | 騎馬射箭 |  |
| `22` | `3` | Miller Time 三分球 |  |
| `23` | `3` | 雙手胯下拋射 |  |
| `24` | `3` | 轉身運球2 |  |
| `25` | `3` | 上籃假動作灌籃 |  |
| `26` | `3` | 站立投籃 |  |
| `27` | `3` | 單手胯下拋射 |  |
| `28` | `3` | 空中接力灌籃 |  |
| `29` | `3` | 背後運球 |  |
| `30` | `3` | 滾地搶球 |  |
| `31` | `3` | 單手拍球灌籃 |  |
| `32` | `3` | 單手風車式灌籃 |  |
| `33` | `3` | 打板投籃 |  |
| `34` | `3` | 戰斧式灌籃 |  |
| `35` | `3` | 跨下換手灌籃 |  |
| `36` | `3` | 膝蓋投籃 |  |
| `37` | `3` | 完美中距離跳投 |  |
| `38` | `3` | 強力火鍋 |  |
| `39` | `3` | 閃電抄截 |  |
| `40` | `3` | 變向突破 |  |
| `41` | `3` | 換手運球突破 |  |
| `42` | `3` | 自由式運球過人 |  |
| `43` | `3` | 滑行搶球 |  |
| `44` | `3` | 背後換手灌籃 |  |
| `45` | `3` | 強力籃板 |  |
| `46` | `3` | 飛躍重型扣籃 |  |
| `47` | `3` | 輕彈灌籃 |  |
| `48` | `3` | 輕鬆投籃 |  |
| `49` | `3` | 快速投籃 |  |
| `50` | `3` | 360度帶球上籃 |  |
| `51` | `3` | 空中胯下灌籃 |  |
| `52` | `3` | 轉身運球3 |  |
| `53` | `3` | 立定起跳灌籃 |  |
| `54` | `3` | 單手跳投 |  |
| `55` | `3` | 輕巧上籃 |  |
| `56` | `3` | 空中轉身反扣 |  |
| `57` | `3` | 假動作突破 |  |
| `58` | `3` | 強力卡位2 |  |
| `59` | `3` | 拋射接球灌籃 |  |
| `60` | `3` | 輕巧上籃 |  |
| `61` | `3` | 3分立定投籃 |  |
| `62` | `3` | The War |  |
| `63` | `3` | 空中傳球 |  |
| `64` | `3` | Wire Walking |  |
| `65` | `3` | 雙手帶球上籃 |  |
| `66` | `3` | 360度轉背投籃 |  |
| `67` | `3` | 剪刀灌籃 |  |
| `68` | `3` | 墊步上籃 |  |
| `72` | `3` | 極速跳投 |  |
| `73` | `3` | 迷蹤步過人上籃 |  |
| `74` | `3` | 閃電傳球 |  |
| `75` | `3` | 不屈不撓的意志 |  |
| `76` | `3` | 陷阱卡 |  |
| `77` | `3` | 空中灌籃 |  |
| `78` | `3` | Quick Point2 |  |
| `79` | `3` |  |  |
| `80` | `3` | 瞬間後退防守 |  |
| `81` | `3` | 終極火鍋 |  |
| `82` | `3` | 不撓的封阻 |  |
| `83` | `3` | 空中拉桿灌籃 |  |

### 6.4 Stat Training Wire IDs (`trainingshop.txt`)

| `TrainingNo` | Training Name (`cp950`) | Stat Effect |
| :---: | :--- | :--- |
| `0` | 速度訓練 I | 速度+1 |
| `1` | 速度訓練 II | 速度+1 |
| `2` | 速度訓練 III | 速度+1 |
| `3` | 速度訓練 IV | 速度+1 |
| `4` | 速度訓練 V | 速度+1 |
| `5` | 彈跳力訓練 I | 彈跳力+1 |
| `6` | 彈跳力訓練 II | 彈跳力+1 |
| `7` | 彈跳力訓練 III | 彈跳力+1 |
| `8` | 彈跳力訓練 IV | 彈跳力+1 |
| `9` | 彈跳力訓練 V | 彈跳力+1 |
| `10` | 衝撞力訓練 I | 衝撞力+1 |
| `11` | 衝撞力訓練 II | 衝撞力+1 |
| `12` | 衝撞力訓練 III | 衝撞力+1 |
| `13` | 衝撞力訓練 IV | 衝撞力+1 |
| `14` | 衝撞力訓練 V | 衝撞力+1 |
| `15` | 傳球訓練 I | 傳球+1 |
| `16` | 傳球訓練 II | 傳球+1 |
| `17` | 傳球訓練 III | 傳球+1 |
| `18` | 傳球訓練 IV | 傳球+1 |
| `19` | 傳球訓練 V | 傳球+1 |
| `20` | 運球訓練 I | 運球+1 |
| `21` | 運球訓練 II | 運球+1 |
| `22` | 運球訓練 III | 運球+1 |
| `23` | 運球訓練 IV | 運球+1 |
| `24` | 運球訓練 V | 運球+1 |
| `25` | 籃板球訓練 I | 籃板球+1 |
| `26` | 籃板球訓練 II | 籃板球+1 |
| `27` | 籃板球訓練 III | 籃板球+1 |
| `28` | 籃板球訓練 IV | 籃板球+1 |
| `29` | 籃板球訓練 V | 籃板球+1 |
| `30` | 火鍋訓練 I | 火鍋+1 |
| `31` | 火鍋訓練 II | 火鍋+1 |
| `32` | 火鍋訓練 III | 火鍋+1 |
| `33` | 火鍋訓練 IV | 火鍋+1 |
| `34` | 火鍋訓練 V | 火鍋+1 |
| `35` | 抄截訓練 I | 抄截+1 |
| `36` | 抄截訓練 II | 抄截+1 |
| `37` | 抄截訓練 III | 抄截+1 |
| `38` | 抄截訓練 IV | 抄截+1 |
| `39` | 抄截訓練 V | 抄截+1 |
| `40` | 中距離投籃 訓練 I | 中距離投籃+1 |
| `41` | 中距離投籃 訓練 II | 中距離投籃+1 |
| `42` | 中距離投籃 訓練 III | 中距離投籃+1 |
| `43` | 中距離投籃 訓練 IV | 中距離投籃+1 |
| `44` | 中距離投籃 訓練 V | 中距離投籃+1 |
| `45` | 三分球 訓練 I | 三分球+1 |
| `46` | 三分球 訓練 II | 三分球+1 |
| `47` | 三分球 訓練 III | 三分球+1 |
| `48` | 三分球 訓練 IV | 三分球+1 |
| `49` | 三分球 訓練 V | 三分球+1 |
| `50` | 灌籃/上籃 訓練 I | 灌籃/上籃+1 |
| `51` | 灌籃/上籃 訓練 II | 灌籃/上籃+1 |
| `52` | 灌籃/上籃 訓練 III | 灌籃/上籃+1 |
| `53` | 灌籃/上籃 訓練 IV | 灌籃/上籃+1 |
| `54` | 灌籃/上籃 訓練 V | 灌籃/上籃+1 |
| `55` | 籃下投籃訓練 I | 籃下投籃+1 |
| `56` | 籃下投籃訓練 II | 籃下投籃+1 |
| `57` | 籃下投籃訓練 III | 籃下投籃+1 |
| `58` | 籃下投籃訓練 IV | 籃下投籃+1 |
| `59` | 籃下投籃訓練 V | 籃下投籃+1 |
| `60` | 速度強化訓練 I | 速度+2、衝撞力-2 |
| `61` | 速度強化訓練 II | 速度+2、衝撞力-2 |
| `62` | 速度強化訓練 III | 速度+2、衝撞力-2 |
| `63` | 運球強化訓練 I | 運球+2、籃板球-2 |
| `64` | 運球強化訓練 II | 運球+2、籃板球-2 |
| `65` | 運球強化訓練 III | 運球+2、籃板球-2 |
| `66` | 抄截強化訓練 I | 抄截+2、火鍋-2 |
| `67` | 抄截強化訓練 II | 抄截+2、火鍋-2 |
| `68` | 抄截強化訓練? III | 抄截+2、火鍋-2 |
| `69` | 三分球強化訓練 I | 三分球+2、籃下投籃-2 |
| `70` | 三分球強化訓練 II | 三分球+2、籃下投籃-2 |
| `71` | 三分球強化訓練 III | 三分球+2、籃下投籃-2 |
| `72` | 傳球強化訓練 I | 傳球+2、彈跳力-2 |
| `73` | 傳球強化訓練 II | 傳球+2、彈跳力-2 |
| `74` | 傳球強化訓練 III | 傳球+2、彈跳力-2 |
| `75` | 火鍋強化訓練 I | 火鍋+2、中距離投籃-2 |
| `76` | 火鍋強化訓練 II | 火鍋+2、中距離投籃-2 |
| `77` | 火鍋強化訓練 III | 火鍋+2、中距離投籃-2 |
| `78` | 三分球強化訓練 I | 三分球+2、灌籃/帶球上籃-2 |
| `79` | 三分球強化訓練 II | 三分球+2、灌籃/帶球上籃-2 |
| `80` | 三分球強化訓練 III | 三分球+2、灌籃/帶球上籃-2 |
| `81` | 彈跳力強化訓練 I | 彈跳力+2、速度-2 |
| `82` | 彈跳力強化訓練 II | 彈跳力+、速度-2 |
| `83` | 彈跳力強化訓練 III | 彈跳力+2、速度-2 |
| `84` | 衝撞力強化訓練 I | 衝撞力+2、傳球-2 |
| `85` | 衝撞力強化訓練 II | 衝撞力+2、傳球-2 |
| `86` | 衝撞力強化訓練 III | 衝撞力+2、傳球-2 |
| `87` | 籃板球強化訓練 I | 籃板球+2、運球-2 |
| `88` | 籃板球強化訓練 II | 籃板球+2、運球-2 |
| `90` | 籃板球強化訓練III | 火鍋+2、抄截-2 |
| `91` | 火鍋強化訓練 I | 火鍋+2、抄截-2 |
| `92` | 火鍋強化訓練 II | 火鍋+2、抄截-2 |
| `93` | 火鍋強化訓練 III | 籃下投籃+2、三分球-2 |
| `94` | 籃下投籃強化訓練 I | 籃下投籃+2、三分球-2 |
| `89` | 籃下投籃強化訓練 II | 籃板球+2、運球-2 |
| `95` | 籃下投籃強化訓練 III | 籃下投籃+2、三分球-2 |

### 6.5 Coach Card Wire IDs (`coachcardshop.txt`)

| `CardCode` | Card Name (`cp950`) | Category |
| :---: | :--- | :--- |
| `100101` | 美香子教練卡 Lv.1 | 灌籃 強化 |
| `100102` | 美香子教練卡 Lv.2 | 灌籃 強化 |
| `100103` | 美香子教練卡 Lv.3 | 灌籃 強化 |
| `100104` | 美香子教練卡 Lv.4 | 灌籃 強化 |
| `100105` | 美香子教練卡 Lv.5 | 灌籃 強化 |
| `100201` | 法蘭西斯教練卡 Lv.1 | 上籃強化 |
| `100202` | 法蘭西斯教練卡 Lv.2 | 上籃強化 |
| `100203` | 法蘭西斯教練卡 Lv.3 | 上籃強化 |
| `100204` | 法蘭西斯教練卡 Lv.4 | 上籃強化 |
| `100205` | 法蘭西斯教練卡 Lv.5 | 上籃強化 |
| `100301` | 歐菲莉亞教練卡 Lv.1 | 中距離 強化 |
| `100302` | 歐菲莉亞教練卡 Lv.2 | 中距離 強化 |
| `100303` | 歐菲莉亞教練卡 Lv.3 | 中距離 強化 |
| `100304` | 歐菲莉亞教練卡 Lv.4 | 中距離 強化 |
| `100305` | 歐菲莉亞教練卡 Lv.5 | 中距離 強化 |
| `100401` | 西格蒙教練卡 Lv.1 | 3分線 強化 |
| `100402` | 西格蒙教練卡 Lv.2 | 3分線 強化 |
| `100403` | 西格蒙教練卡 Lv.3 | 3分線 強化 |
| `100404` | 西格蒙教練卡 Lv.4 | 3分線 強化 |
| `100405` | 西格蒙教練卡 Lv.5 | 3分線 強化 |
| `100501` | 芳乃教練卡 Lv.1 | 籃下 強化 |
| `100502` | 芳乃教練卡 Lv.2 | 籃下 強化 |
| `100503` | 芳乃教練卡 Lv.3 | 籃下 強化 |
| `100504` | 芳乃教練卡 Lv.4 | 籃下 強化 |
| `100505` | 芳乃教練卡 Lv.5 | 籃下 強化 |
| `100601` | 蜜柑 教練卡 Lv.1 | 中線投籃 強化 |
| `100602` | 蜜柑 教練卡 Lv.2 | 中線投籃 強化 |
| `100603` | 蜜柑 教練卡 Lv.3 | 中線投籃 強化 |
| `100604` | 蜜柑 教練卡 Lv.4 | 中線投籃 強化 |
| `100605` | 蜜柑 教練卡 Lv.5 | 中線投籃 強化 |
| `100701` | 草莓妹教練卡 Lv.1 | 傳球 強化 |
| `100702` | 草莓妹教練卡 Lv.2 | 傳球 強化 |
| `100703` | 草莓妹教練卡 Lv.3 | 傳球 強化 |
| `100704` | 草莓妹教練卡 Lv.4 | 傳球 強化 |
| `100705` | 草莓妹教練卡 Lv.5 | 傳球 強化 |
| `100801` | 蜜糖教練卡 Lv.1 | 運球 強化 |
| `100802` | 蜜糖教練卡 Lv.2 | 運球 強化 |
| `100803` | 蜜糖教練卡 Lv.3 | 運球 強化 |
| `100804` | 蜜糖教練卡 Lv.4 | 運球 強化 |
| `100805` | 蜜糖教練卡 Lv.5 | 運球 強化 |
| `100901` | 曼緹絲教練卡 Lv.1 | 進攻籃板 強化 |
| `100902` | 曼緹絲教練卡 Lv.2 | 進攻籃板 強化 |
| `100903` | 曼緹絲教練卡 Lv.3 | 進攻籃板 強化 |
| `100904` | 曼緹絲教練卡 Lv.4 | 進攻籃板 強化 |
| `100905` | 曼緹絲教練卡 Lv.5 | 進攻籃板 強化 |
| `200101` | 雷蒙教練卡 Lv.1 | 封阻 強化 |
| `200102` | 雷蒙教練卡 Lv.2 | 封阻 強化 |
| `200103` | 雷蒙教練卡 Lv.3 | 封阻 強化 |
| `200104` | 雷蒙教練卡 Lv.4 | 封阻 強化 |
| `200105` | 雷蒙教練卡 Lv.5 | 封阻 強化 |
| `200201` | 艾莉絲教練卡 Lv.1 | 抄截 強化 |
| `200202` | 艾莉絲教練卡 Lv.2 | 抄截 強化 |
| `200203` | 艾莉絲教練卡 Lv.3 | 抄截 強化 |
| `200204` | 艾莉絲教練卡 Lv.4 | 抄截 強化 |
| `200205` | 艾莉絲教練卡 Lv.5 | 抄截 強化 |
| `200301` | 豪爾教練卡 Lv.1 | 防守籃板強化 |
| `200302` | 豪爾教練卡 Lv.2 | 防守籃板強化 |
| `200303` | 豪爾教練卡 Lv.3 | 防守籃板強化 |
| `200304` | 豪爾教練卡 Lv.4 | 防守籃板強化 |
| `200305` | 豪爾教練卡 Lv.5 | 防守籃板強化 |
| `200401` | 蘋果妹教練卡 Lv.1 | face-up 強化 |
| `200402` | 蘋果妹教練卡 Lv.2 | face-up 強化 |
| `200403` | 蘋果妹教練卡 Lv.3 | face-up 強化 |
| `200404` | 蘋果妹教練卡 Lv.4 | face-up 強化 |
| `200405` | 蘋果妹教練卡 Lv.5 | face-up 強化 |
| `200501` | 可可教練卡 Lv.1 | 投籃牽制強化 |
| `200502` | 可可妹教練卡 Lv.2 | 投籃牽制強化 |
| `200503` | 可可妹教練卡 Lv.3 | 投籃牽制強化 |
| `200504` | 可可妹教練卡 Lv.4 | 投籃牽制強化 |
| `200505` | 可可妹教練卡 Lv.5 | 投籃牽制強化 |
| `300101` | 史柏教練卡 Lv.1 | 跳躍強化 |
| `300102` | 史柏教練卡 Lv.2 | 跳躍強化 |
| `300103` | 史柏教練卡 Lv.3 | 跳躍強化 |
| `300104` | 史柏教練卡 Lv.4 | 跳躍強化 |
| `300105` | 史柏教練卡 Lv.5 | 跳躍強化 |
| `300201` | 竹中幸教練卡 Lv.1 | 衝刺 強化 |
| `300202` | 竹中幸教練卡 Lv.2 | 衝刺 強化 |
| `300203` | 竹中幸教練卡 Lv.3 | 衝刺 強化 |
| `300204` | 竹中幸教練卡 Lv.4 | 衝刺 強化 |
| `300205` | 竹中幸教練卡 Lv.5 | 衝刺 強化 |
| `300301` | 加西亞教練卡 Lv.1 | 身體對抗 強化 |
| `300302` | 加西亞教練卡 Lv.2 | 身體對抗 強化 |
| `300303` | 加西亞教練卡 Lv.3 | 身體對抗 強化 |
| `300304` | 加西亞教練卡 Lv.4 | 身體對抗 強化 |
| `300305` | 加西亞教練卡 Lv.5 | 身體對抗 強化 |
| `400101` | 隨機 教練卡 Lv.1 |  |
| `400102` | 隨機 教練卡 Lv.2 |  |
| `400103` | 隨機 教練卡 Lv.3 |  |
| `400104` | 隨機 教練卡 Lv.4 |  |
| `400105` | 隨機 教練卡 Lv.5 |  |

### 6.6 Action Slot / Celebration / Taunt Wire IDs (`actionslot.txt`)

| `ActionCode` | Name (`cp950`) | Description |
| :---: | :--- | :--- |
| `10010001` | KARA舞蹈1 | KARA 專用指令動作 |
| `10010002` | KARA舞蹈2 | KARA 專用指令動作 |
| `10010003` | KARA舞蹈3 | KARA 專用指令動作 |
| `10010024` | 拍手 | 夢幻街球隊專用指令動作 |
| `10010025` | 雙手亂槍發射 | 夢幻街球隊專用指令動作 |
| `10010026` | 放馬過來 | 夢幻街球隊專用指令動作 |
| `20100001` | 一般示威 1 | 一般角色專用示威動作 |
| `20100002` | 一般示威 1 | 一般角色專用示威動作 |
| `20100011` | 一般示威 2 | 一般角色專用示威動作 |
| `20100012` | 一般示威 2 | 一般角色專用示威動作 |
| `20110001` | 艾莉絲示威 | 艾莉絲專用示威 |
| `20110002` | 豪爾示威 | 豪爾專用示威 |
| `20110003` | 法蘭西斯示威 | 法蘭西斯專用示威 |
| `20110004` | 竹中幸示威 | 竹中幸專用示威 |
| `20110005` | 美香子示威 | 美香子專用示威 |
| `20110006` | 芳乃示威 | 芳乃專用示威 |
| `20110007` | 西格蒙示威 | 西格蒙專用示威 |
| `20110008` | 歐菲莉亞示威 | 歐菲莉亞專用示威 |
| `20110009` | 雷蒙示威 | 雷蒙專用示威 |
| `20110010` | 曼緹絲示威 | 曼緹絲專用示威 |
| `20110011` | 史柏示威 | 史柏專用示威 |
| `20110012` | 蜜糖示威 | 蜜糖專用示威 |
| `20110013` | 蜜柑示威 | 蜜柑專用示威 |
| `20110014` | 蘋果妹示威 | 蘋果妹專用示威 |
| `20110015` | 草莓妹示威 | 草莓妹專用示威 |
| `20110016` | 加西亞示威 | 加西亞專用示威 |
| `20110017` | 莉莎示威 | 莉莎專用示威 |
| `20110018` | 可可示威 | 可可專用示威 |
| `20110019` | 春日千歲示威 | 春日千歲專用示威 |
| `20110020` | 夏目八雲示威 | 夏目八雲專用示威 |
| `20110021` | 夏洛特示威 | 夏洛特專用示威 |
| `20110022` | 冬月摩耶示威 | 冬月摩耶專用示威 |
| `20110023` | 鄧肯示威 | 鄧肯專用示威 |
| `20110024` | 傑克示威 | 傑克專用示威 |
| `20110025` | 安東示威 | 安東專用示威 |
| `20110026` | 徐虎示威 | 徐虎專用示威 |
| `20110027` | 桓雄示威 | 桓雄專用示威 |
| `20110028` | DJ紙袋人示威 | DJ紙袋人專用示威 |
| `20110029` | 阿土伯示威 | 阿土伯專用示威 |
| `20110030` | 潮台客示威 | 潮台客專用示威 |
| `20110031` | 昭熙示威 | 昭熙專用示威 |
| `20110032` | Sunmi示威 | Sunmi專用示威 |
| `20110033` | 譽恩示威 | 譽恩專用示威 |
| `20110034` | 瑜斌示威 | 瑜斌專用示威 |
| `20110035` | 先藝示威 | 先藝專用示威 |
| `20110036` | 具荷拉示威 | 具荷拉專用示威 |
| `20110037` | 韓勝妍示威 | 韓勝妍專用示威 |
| `20110038` | 朴奎利示威 | 朴奎利專用示威 |
| `20110039` | 姜智英示威 | 姜智英專用示威 |
| `20110040` | 妮可示威 | 妮可專用示威 |
| `20110093` | 徐虎示威 | 徐虎專用示威 |
| `20110094` | 桓雄示威 | 桓雄專用示威 |
| `20110095` | DJ紙袋人示威 | DJ紙袋人專用示威 |
| `20110102` | 郝小子示威 | 郝小子專用示威 |
| `20110103` | 莎夏示威 | 莎夏專用示威 |
| `20110104` | 安德烈示威 | 安德烈專用示威 |
| `20110105` | 查理示威 | 查理專用示威 |
| `20110096` | 孫悟空示威 | 孫悟空專用示威 |
| `20110097` | 豬八戒示威 | 豬八戒專用示威 |
| `20110098` | 沙悟淨示威 | 沙悟淨專用示威 |
| `20110099` | 三藏示威 | 三藏專用示威 |
| `20200011` | 基本連動示威 | 一般角色連動示威 |
| `20200012` | 基本連動示威 | 一般角色連動示威 |
| `20200013` | 基本連動示威 | 一般角色連動示威 |
| `20200014` | 基本連動示威 | 一般角色連動示威 |
| `20200015` | 基本連動示威 | 一般角色連動示威 |
| `20200016` | 基本連動示威 | 一般角色連動示威 |
| `10000001` | 滑步舞1 | 在球場上依舊 Everyday I'm Shuffelin |
| `10000011` | 整人箱的驚喜 | 就像是整人箱裡跳出來的娃娃一樣 |
| `10000021` | 放射舞 | 讓雙腿活動自如的華麗舞步！ |
| `10000031` | 嘻哈舞 | Teach me how to dougie~teach me~teach me how to dougie~ |
| `10000041` | 街舞 | 是不是像在埃及壁畫裡跳舞阿~ |
| `10000051` | 軟腳骨 #1 | 一二三 四！上上下下！左左右右！ |
| `10000061` | 持續炫耀身材 | 炫耀我的身材永無止盡！ |
| `20100021` | 你還太嫩~ | 要跟我較量先練一練再來吧 |
| `20100031` | Side Walk | 往前滑步的Soft Dance |
| `20100041` | 健美身材 | 亮出我的胸肌跟二頭肌！ |
| `20100051` | 滑步舞2 | R U Ready！Everyday I'm Shuffelin |
| `20100061` | 滑步舞3 | 絢麗的Kicking！有看到我的腳嗎？？！ |
| `20100081` | Body Building #2 | 連指尖都要掉落！ |
| `20100091` | Body Building #3 | 別輕易挑戰我！ |
| `10000071` | 萬聖節舞1 | 迎接萬聖節的助興舞步 |
| `10000081` | 萬聖節舞2 | 麥可傑克森大師的Thriller Dance |
| `10000091` | 騎馬舞 #1 | Oppa Free Style~~ |
| `10000101` | 兔子舞 #1 | 大家都知道的復古舞蹈！ |
| `20100101` | 圖坦卡門 #1 | 古埃及民俗舞蹈 |
| `20100111` | 咆嘯 #1 | 野獸的吼叫！ |

### 6.7 Court Dimensions & Movement Physics Constants (`script.pak` → `logicedit.bml`)

| Constant | Value | Meaning |
| :--- | :---: | :--- |
| `move/velocity` | `4.0` | Base player movement speed (m/s) |
| `move/turn_keytime` | `0.4` | Turn key blend time (s) |
| `move/angular_velocity_nrun` / `brun` | `0.8` / `1.2` | Normal / Box-out run turn rate (s per 360°) |
| `move/angular_velocity_nstop` / `bstop` | `0.324` / `0.648` | Standing / Ball-holding turn rate (s per 360°) |
| `pass/pass_angle` | `45.0` | Pass cone angle (degrees) |
| `pass/pass_length` / `pass_velocity` | `4.0` / `20.0` | Base pass distance & ball speed |
| `court_size` Rect 0 (Full Court) | `X: [-7.5, +7.5]`, `Z: [-9.8, +9.8]` | Full-court playable boundary (meters, packed via `float16` in `P2P 1001/1018/1021`) |
| `court_size` Rect 1 (Half Court 3v3) | `X: [-7.5, +7.5]`, `Z: [+1.0, +12.0]` | Standard 3v3 half-court boundary (meters) |
### 6.8 `game.cfg` — `SGameOption` XML Persistence (`0x005B0B40` → `TiXmlDocument`, `0x00B1xxx`)

`game.cfg` (`3,462` B) is **not** a simple INI: it is a `TiXmlDocument` written with an **`encoding="GB2312"` declaration** but containing **UTF-16-free ASCII values only**, rooted at `<root>` and serialized element-by-element from the `SGameOption` struct (`CInfoSys`-adjacent; `+52` camera, `+76` sound, `+80` music, `+112` crowds are *not* the XML offsets — the XML loader is `sub_5B6F20` serializing `this + n` byte flags). The save path is `sub_9AED90(v758, "game.cfg")`; the load path opens `fopen(".\\game.cfg", "rt")` twice: once in the DirectShow/`IWebBrowser2` host (`0x005B4xxx`, `dword_11B120C` vtable `+76`/`+116`) and once in the `SGameOption` reader (`sub_5B6F20` region at file line `856,066` in the pseudocode dump). Both paths parse via the same MSXML `IXMLDOMDocument` (`vtable +232` `loadXML`). *(Corrected Pass 128: the two helper addresses this sentence used to name do not hold what it claimed. `sub_4F540` is **not a function in the listing** and does not even land inside the image's `.text` (`0x00401000`–`0x0106C900`). `0x00479A20` is an **interior** address, `+0x140` into `sub_4798E0`, which the decompiler annotates `CRandomCardSlot::sub_4798E0` — a `CRandomCardSlot` virtual method that manipulates card-slot state (`NumBorrowedCores`, `this+932`, `this+1108`) and contains no `BSTR`/`WideCharToMultiByte`/`SysStringLen` conversion at all. The XML-node lookup itself is done through the `IXMLDOMDocument` vtable, not through a free function at either address.)*

**`98` elements are emitted in a fixed `LOBYTE(v863) = 4..104` order.** Elements `4..34` and `36..104` are *unconditional*; exactly **`4` elements are gated on `dword_11B688C`** (`m_bIsTestOptionEabled == 1`; `0` in TW, so the shipped `game.cfg` is a **superset written by a test build** — the retail client re-writes it without those `4`):

| XML Element (`SGameOption` field) | Emit Ordinal | TW Gating | Type / Default in shipped `game.cfg` |
| :--- | :---: | :--- | :--- |
| `<drawidmode>` | `5` | always | `int` = `1` |
| `<drawnpc>` | `6` | always | `bool` = `true` |
| `<drawcrowd>` | `7` | always | `int` = `0` |
| `<specialsound>` | `8` | **`dword_11B688C`** | `bool` = `true` |
| `<drawchaticon>` | `9` | **`dword_11B688C`** | `bool` = `true` |
| `<skillmacroicon>` | `10` | **`dword_11B688C`** | `bool` = `true` |
| `<camera>` | `11` | **`dword_11B688C`** | `int` = `0` |
| `<camerast>` | `12` | always | `int` = `6` (camera style / zoom preset `0..6`) |
| `<invite>` | `13` | always | `bool` = `false` (accept-invite prompt) |
| `<whisper>` | `14` | always | `bool` = `false` |
| `<sound>` | `15` | always | `int` = `100` (`0..100` SFX volume) |
| `<music>` | `16` | always | `int` = `100` (`0..100` BGM volume) |
| `<background>` | `17` | always | `int` = `0` (lobby BGM track) |
| `<friendannounce>` | `18` | always | `bool` = `true` |
| `<clubmemberannounce>` | `19` | always | `bool` = `false` |
| `<refusepaper>` | `20` | always | `bool` = `false` (refuse whisper paper) |
| `<windowmode>` | `21` | always | `bool` = `true` |
| `<screentype>` | `22` | always | `int` = `1` (`0` = fullscreen, `1` = windowed) |
| `<identification>` | `23` | always | `bool` = `false` (spectator "identify" toggle) |
| `<snsdnote>` | `24` | always | `bool` = `true` (SNSD event note popup, see §6.6 / Vol 9 §7) |
| `<electricboard>` | `25` | always | `bool` = `true` (arena LED board) |
| `<effectstate>` | `26` | always | `int` = `0` (`0` = full, `1` = reduced, `2` = off) |
| `<newbieui>` | `27` | always | `bool` = `true` |
| `<multisample>` | `28` | always | `int` = `0` (MSAA `0/2/4/6`) |
| `<refuseclubchat>` | `29` | always | `bool` = `false` |
| `<mymarkenable>` | `30` | always | `bool` = `true` |
| `<cameraautorotation>` | `31` | always | `bool` = `true` |
| `<notspecialvoice>` | `32` | always | `bool` = `true` (suppress special voices) |
| `<replay>` | `33` | always | `bool` = `false` (auto-record `.rep`, Vol 9 §12) |
| `<whisperpaper>` | `34` | always | `bool` = `false` |
| `<option>` | `36` | always | `int` = `0` (graphics preset) |
| `<shader>` | `102` | always | `bool` = `true` |
| `<effect>` | `103` | always | `bool` = `true` |
| `<graphicoptimization>` | `104` | always | `bool` = `true` |

#### 6.8.1 Key-Binding Block (`<move_*>`, `<skill_*>`, `<chat_*>`, `<vs_f1..f8>`)

`94` trailing elements map `SGameOption` key-binding slots to **`GF_KEYCODE_*`** values (§4.1). Each slot is a **pair** `_1` (primary) / `_2` (secondary), both `int`; `255` means *unbound*. The shipped TW file binds secondary to `255` everywhere:

| Game Action | XML Slot | Primary `game.cfg` | `GF_KEYCODE_*` |
| :--- | :--- | :---: | :--- |
| Move Up | `move_up_1` | `200` | *(raw DIK; not a `GF_KEYCODE`)* |
| Move Down / Left / Right | `move_down_1` / `move_left_1` / `move_right_1` | `208` / `203` / `205` | raw DIK `DOWN`/`LEFT`/`RIGHT` |
| Camera Move | `move_camera_1` | `47` | raw DIK |
| Camera Rotate | `camera_rotate_1` | `145` | raw DIK |
| Skill `A`/`S`/`D`/`W`/`Q`/`E`/`Z`/`C`/`F`/`R` | `skill_<k>_1` | `30`/`31`/`32`/`17`/`16`/`18`/`44`/`46`/`33`/`19` | `GF_KEYCODE_A=11`…`R=46` *(UI-level remap, §4.1)* |
| Shift / Space | `skill_shift_1` / `skill_space_1` | `42` / `57` | `GF_KEYCODE_SPACE=42` (DIK `SPACE` here) |
| Quick Chat `1..9,0` | `chat_<n>_1` | `2..11` | `GF_KEYCODE_ENTER=1` neighbourhood (raw DIK `1..0`) |
| Screen Shot / Hide UI | `vs_f1..vs_f8` | `-` (unbound) | F1–F8 reserved for replay/spectator |

> **Emulator note:** `<screentype>` is written from `*(this + 4789)` byte; `<replay>` from `*(this + 4791)`; `<shader>` from `*(this + 4780)`. These `SGameOption` byte offsets are `+4780` (`shader`/`effect`/`graphicoptimization` shared enable), `+4789` (`screentype` → windowed), `+4790` (next flag, gated `dword_11B6A38`), `+4791` (`replay`). All are `bool`-sized, so `SGameOption` is ≥ `4,792` B and lives in `CInfoSys`'s owning object, **not** in `CClientOption` (which stops at `+828`).

### 6.9 `Option.ini` — Launcher/Patch Endpoint Manifest (`974` B, `cp950`/ASCII)

`Option.ini` is a plaintext INI consumed by `FSLauncher.exe` (MFC `GetPrivateProfileString`), *not* by the game. It defines three sections that fully pin the launcher's network surface:

| Section / Key | Value | Role |
| :--- | :--- | :--- |
| `[PATCH] FTPIP` | `patch2k8.fsonline.com.tw` | Legacy FTP patch host (dormant; `FTPMODE=0`) |
| `[PATCH] FTPID` / `FTPPW` / `FTPPATH` | `Fs2k8Online` / `Fs2k8PatchDownload` / `/PATCH` | Plaintext FTP credentials (legacy path only) |
| `[PATCH] HTTPIP` | `http://patch2k8.fsonline.com.tw` | **Active** HTTP patch base URL |
| `[PATCH] HTTPPATH` | `/TWN` | Region subpath → `…/TWN/FSLauncherVck_TWN.vck`, `…/TWN/Fullfileinfo.patch` |
| `[PATCH] FTPMODE` / `PATCHMODE` | `0` / `0` | `0` = HTTP, `1` = FTP |
| `[GAME] IP` / `PORT` | `203.73.22.71` / `10001` | **Authoritative game/auth endpoint** passed to `FreeStyle.exe` |
| `[LINK] HOMEPAGE` | `http://fs.wasabii.com.tw` | Launcher news page |
| `[LINK] NOTICE` | `http://fs.wasabii.com.tw/01_Notice/noticeGame.aspx` | Notice board (embedded `IWebBrowser2`) |
| `[LINK] REGISTER` | `https://member.wasabii.com.tw/WA_memberCenter/joinMember/simpleMember_a.aspx` | Account creation |
| `[LINK] BLINGY` | `https://member.wasabii.com.tw/WA_billing/topup/topup.aspx` | Cash top-up |
| `[LINK] CLUBRANK` / `USERGUIDE` | `…/FS2008Club/Search.aspx` / `…/05_Ball/Keyboard.asp` | Club ranking / controls guide |
| `[CLUBLINK] NOTICE` / `BBS` / `IMAGEBBS` / `COMMUNITY` / `CLUBMARK` / `CLUBLOGO` | `http://www.wasabii.com.tw/freestyle/club/{home,home,home,home,mark.ashx,logo.ashx}.{aspx,aspx,aspx,aspx,ashx,ashx}?id=%d` | `%d`-templated club deep links opened from `CInterfaceLayer_Club`; the `%d` is the **club ID** carried in `S2C 6504`/`6511` |

> **Emulator note:** `[GAME] IP/PORT` is what `FSLauncher.exe` passes on the `FreeStyle.exe` command line (`CreateProcessA`) — overriding it there is sufficient to redirect a client to a private server **without** patching `Option.ini`, but the launcher re-reads the file on every start, so a private server normally edits `[GAME]` and `[PATCH] HTTPIP`.

### 6.10 `curse.pak` — `curse.txt` & `macrochat.txt` (Plaintext `cp950`, `2` Entries)

`curse.pak` (`7,941` B) is a `2`-entry `PGFN` v2 archive with **no XOR** (Vol 9 §6.2), decoded with the layout in Vol 9 §6.1: `+0x18 uint32 entryCount = 2`, first entry header at `pos = 0x1C`.

| Entry | `pos` | `nameLen` | `dataStart` | `dataSize` | `nextEntryOffset` | Name |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `0` | `0x001C` | `10` | `54` (`0x36`) | `7,704` (`0x1E18`) | `7,758` (`0x1E4E`) | `curse.txt\0` |
| `1` | `0x1E4E` | `14` | `7,788` (`0x1E6C`) | `137` (`0x89`) | `7,925` (`0x1EF5`) | `macrochat.txt\0` |

Trailer at `EOF-16` = `"ICUS"` + `uint32 1` + `uint64 0`. `nameLen` **includes** the trailing `NUL`, so `dataStart = pos + 0x10 + nameLen`.

| File | Role | Exact Contents (`TW 2013-04-16`) |
| :--- | :--- | :--- |
| `curse.txt` | Chat profanity word list (`cp949` **source**, read as `cp950`) | Plain TSV `word\tmask`, `7,704` B, `7`-row sample `唉\t抱歉`, `pk\t單挑` …; **`0` code xrefs** in `FreeStyleU_DEVM.exe` — loaded only by `CMacroChat::sub_AE9E60` via `DFileGPack::sub_B30090(this, "curse", "curse.txt", 1)`. Server-side filtering is authoritative. |
| `macrochat.txt` | **In-match quick-chat phrase table** | `137` B, `TOTAL MACROLINE = 5` then `ID = <n> <comma-separated phrases>`, **`cp950`**: `0` = `唉,sorry,抱歉`; `1` = `pk,單挑,干`; `2` = `呵呵,噗,qq,^^,^_^`; `3` = `go,+u,98`; `4` = `強,好強,= =,~"~,@@`. |

**Parser VAs (`CMacroChat`, vtable `0x010B641C`)** — `CMacroChat` is the quick-chat / curse subsystem, initialized from `sub_AE9E60`:

| VA | Signature | Role |
| :--- | :--- | :--- |
| `0x00AE9E60` | `bool __thiscall sub_AE9E60(int **this)` | **Full table load**: `DFileGPack("curse","curse.txt")` → `sub_AEA0A0` → `sub_AEA440` (delegates to member `this+3` vtable `+24`), then `DFileGPack("macroanim","animname.txt")` → `sub_AEA150` → `sub_AEA2A0` (`TOTAL ANIMNAMELINE =` / `ID =` / name). |
| `0x00AEA000` / `0x00AEA200` | `bool sub_AEA000(this, char *FileName)` / `sub_AEA200` | Raw-`DFile` variants (unpacked-file override path) |
| `0x00AEA2A0` | `char sub_AEA2A0(int **this, _DWORD *a2)` | **`animname.txt` decoder**: `TOTAL ANIMNAMELINE =` count, then per-row `ID = <lo> <hi>` (`sub_B38AD0` reads `2` ints) + `sub_B37A60` string (max `256`); key stored as `lo<<16 \| hi`. |
| `0x00AEA470` | `int sub_AEA470(this, _DWORD *a2, _DWORD *a3, int a4)` | Inserts `key = *a3 + (*a2 << 16)` into the `this+203` (offset `+812`) `std::map`, value = `std::string` |
| `0x00AEA4B0` | `void **sub_AEA4B0(this, void **a2, int a3, int a4)` | Lookup by `a4 + (a3 << 16)`; returns empty string on miss |
| `0x00AEA5E0` | `int sub_AEA5E0(_DWORD *this, char *a2)` | **`macrochat.txt` decoder**: `TOTAL MACROLINE =` (`sub_B38BC0` → `*(this+2)`), then per-row `ID = <n>` (`sub_B38AD0` reads `1` int into `this+1`) + `sub_B37A60` phrase string; `sub_AEA710(a2, Src)` tests whether the typed chat line contains any comma-separated token (`strstr`) — returns the matching `ID`, else `-1`. |
| `0x00AEA710` | `char __stdcall sub_AEA710(char *a1, char *Src)` | Comma tokenizer + `strstr` matcher (`sub_B33440` find `","`, `sub_57C3C0` substring) |

> **Protocol relevance:** the matched `ID` is what the client forwards to the server in the **in-match chat send** path — it selects the `BroadCast` quick-chat line, and drives the SNSD/plaza emote lookup in `sub_A74210` (Vol 9 §7). `curse.txt` has no wire presence; profanity filtering is server-side, so an emulator can ship an empty file.
