# Volume 9: Launcher Bootstrap, Patch Manifest Crypto (`JCPatchLib.dll`), CLI Handoff, Out-of-Band HTTP, & `PGFN` `.pak` Formats

**Target Binaries & Artifacts:** `FreeStyleU_DEVM.exe`, `FSLauncher.exe`, `FSLauncherUpdator.exe`, `JCPatchLib.dll`, `Option.ini`, `FSLauncherVck_TWN.vck`, `Fullfileinfo.patch`, `Launcher.mst`, `game.cfg`, `*.pak` (`TW 2013-04-16`)  
**Scope:** Complete specification of every pre-connection, launcher-to-client, HTTP/FTP update, telemetry, and local `.pak` asset/configuration format required to bootstrap and operate a `TW 2013-04-16` client or compatible server/patcher stack, including the full `HackShield/` update-stack binary inventory (§10.3).

---

## 1. Process Bootstrap, Single-Instance Mutex, & Runtime Guards

### 1.1 `FreeStyleU_DEVM.exe` Startup Sequence (`WinMain` @ `0x005C9EF0`)

Before initializing WinSock2 or opening any network socket, `WinMain` (`0x005C9EF0`) enforces four mandatory startup steps:

| Step | API / Mechanism | Exact Constant / Threshold | Failure Behavior |
| :---: | :--- | :--- | :--- |
| **1** | `CreateMutexA(NULL, FALSE, "ghdtjddlf")` | Named Win32 mutex **`"ghdtjddlf"`** *(2-beolsik Korean keyboard typing of `홍성일` / Hong Seong-il)* | If `GetLastError() == ERROR_ALREADY_EXISTS` (`183`), immediately terminates to prevent multi-boxing. |
| **2** | `DirectXSetupGetVersion(&dwVer, &dwRev)` | Minimum `dwVer >= 0x00040009` (`DirectX 9.0`) | Displays DirectX version error dialog and exits before D3D9 device creation. |
| **3** | `PGFN` `.pak` Mount & `skin.bml` Load | Reads `ui_login.pak` → `skin.bml` (`^ 0xFF`) | Sets `CInfoSys.countryCode = 2` (`TWN`), strips `"Ver"` from `"Ver4.12"` → `CInfoSys.skinVer = "4.12"` (`+288`), after static constructor `0x00AE8E10` initialized `CClientOption` (`0x011B67F0`) with the `208`-slot Taiwan profile (Volume 2, Section 2). |
| **4** | HackShield Bootstrap (`0x005C87D0` & `0x005A4F80`) | `m_hackShield_off == 0` (`0x011B69E8`), `m_Hsserverinterlock == 1` (`0x011B6844`), `m_Hsconfignouse == 1` (`0x011B684C`) | `WinMain` (`0x005C9EF0`) invokes `sub_5C87D0` (`_AhnHS_HSUpdateEx`, `GameCode = 1017`), and `0x0072CB10` invokes `sub_5A4F80` (`_AhnHS_InitializeA` + `_AhnHS_StartService`). Because `m_Hsconfignouse == 1`, `sub_5A4F80` skips `hs_config.pak` and hardcodes `"203.73.22.88"`, `1017`, and `"8AC69DCB2DC90E845A573344"` directly in C++ (matching `hs_config.pak` → `hs_config.bml`: `<updateserver>TRUE</updateserver>`, `<gamekey>1017</gamekey>`, `<licensekey>8AC69DCB2DC90E845A573344</licensekey>`; `0x005A4BE0` with `1004` has `0` callers and is dead code). |

### 1.2 `FSLauncher.exe` Process Guard & Child Spawn (`0x0040359A`–`0x0040360D`)

1. **Launcher Binary Identity:** `FSLauncher.exe` (`2,400,256` bytes, PE `ImageBase = 0x00400000`, MD5 = `8a330e42b6e7650a3b15923f1e4e1ef5`).
2. **Running-Client Enumeration (`0x00405F2D` → `0x0040B840`):** Uses `CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)` (argument `push $0x2` at `0x0040B862`; `call 0x00415F5E` at `0x0040B86F` → thunk `jmp *0x00419058` → `KERNEL32!CreateToolhelp32Snapshot`) with `PROCESSENTRY32` (`dwSize = 0x128`, stored at `0x0040B883`) to scan for an active `"FreeStyle.exe"` process; if found, displays `"already game is on running"` (`0x0041F7F8`) and aborts launch.
3. **Argument Formatting (`makefsarg` @ `0x00404729`–`0x00404744`):** Reads `[GAME]` `IP` (`[esi + 0x98]`) and `PORT` (`[esi + 0x9C]`) from `Option.ini` (`0x00404290`) and formats `[esi + 0x794]` using format string **`"%s:%s"`** (`0x0041F358`):
   ```text
   203.73.22.71:10001
   ```
4. **`CreateProcessA` Invocation (`0x004035D5`–`0x00403607`):**
   ```c
   STARTUPINFOA si = {0};        // 0x44 bytes zeroed, GetStartupInfoA(&si)
   si.dwFlags     = STARTF_USESHOWWINDOW; // 0x00000001
   si.wShowWindow = SW_SHOW;              // 5
   CreateProcessA(
       "FreeStyle.exe",          // lpApplicationName ([esi + 0x790] = 0x0041F104)
       "203.73.22.71:10001",     // lpCommandLine     ([esi + 0x794])
       NULL, NULL, FALSE,
       CREATE_NEW_PROCESS_GROUP, // dwCreationFlags = 0x00000200
       NULL, NULL, &si, &pi
   );
   ```

---

## 2. Configuration & Updater Control Files (`Option.ini`, `.vck`, `.mst`, `game.cfg`)

### 2.1 `Option.ini` Complete Schema (`974` Bytes, Taiwan Wasabii Production Config)

Read by `FSLauncher.exe` (`0x00404290`) for patch/server bootstrap and by `FreeStyleU_DEVM.exe` (`0x005B7A60`, `CInfoSys`) for in-game portal and club emblem URLs:

```ini
[PATCH]
FTPIP=patch2k8.fsonline.com.tw
FTPID=Fs2k8Online
FTPPW=Fs2k8PatchDownload
FTPPATH=/PATCH
HTTPIP=http://patch2k8.fsonline.com.tw
HTTPPATH=/TWN
FTPMODE=0
PATCHMODE=0

[GAME]
IP=203.73.22.71
PORT=10001

[LINK]
HOMEPAGE=http://fs.wasabii.com.tw
NOTICE=http://fs.wasabii.com.tw/01_Notice/noticeGame.aspx
REGISTER=https://member.wasabii.com.tw/WA_memberCenter/joinMember/simpleMember_a.aspx
BLINGY=https://member.wasabii.com.tw/WA_billing/topup/topup.aspx
CLUBRANK=http://fs.wasabii.com.tw/FS2008Club/Search.aspx
USERGUIDE=http://fs.wasabii.com.tw/05_Ball/Keyboard.asp

[CLUBLINK]
NOTICE =http://www.wasabii.com.tw/freestyle/club/home.aspx?id=%d
BBS=http://www.wasabii.com.tw/freestyle/club/home.aspx?id=%d
IMAGEBBS=http://www.wasabii.com.tw/freestyle/club/home.aspx?id=%d
COMMUNITY=http://www.wasabii.com.tw/freestyle/club/home.aspx?id=%d
CLUBMARK=http://www.wasabii.com.tw/freestyle/club/mark.ashx?id=%d
CLUBLOGO=http://www.wasabii.com.tw/freestyle/club/logo.ashx?id=%d
```

| Section | Key | Consumer | Protocol Role |
| :--- | :--- | :--- | :--- |
| `[PATCH]` | `HTTPIP`, `HTTPPATH` | `FSLauncher.exe`, `JCPatchLib.dll` | Base HTTP URL: runtime-formatted through the `%s%s/` format string at `0x0041F2C8` (`.data`, referenced by `push 0x0041F2C8` at `0x00402ECB`) from `HTTPIP` + `HTTPPATH`; the shipped `Option.ini` yields `http://patch2k8.fsonline.com.tw/TWN/`. The URL is **not** a static string in `FSLauncher.exe` (no `patch2k8`/`fsonline` bytes exist in the image). |
| `[PATCH]` | `FTPIP`, `FTPID`, `FTPPW`, `FTPPATH`, `FTPMODE` | `FSLauncher.exe` | Legacy FTP patch fallback (`FTPMODE=0` selects HTTP over WinInet). |
| `[PATCH]` | `PATCHMODE` | `FSLauncher.exe` (`0x00404708`) | `0` = Standard incremental/full check via `JCPatchLib.dll`. |
| `[GAME]` | `IP`, `PORT` | `FSLauncher.exe` (`0x0040429A`) | Auth/Login TCP server endpoint (`203.73.22.71:10001`) passed to `FreeStyle.exe`. |
| `[LINK]` | `HOMEPAGE`, `NOTICE`, `REGISTER`, `BLINGY`, `CLUBRANK`, `USERGUIDE` | `FSLauncher.exe` (`ShellExecuteExA` @ `0x00405CCA`) & `FreeStyleU_DEVM.exe` | Embedded IE (`cwebpage.dll`) notice banner and external browser launch buttons (`BLINGY` = Wasabii cash top-up). |
| `[CLUBLINK]` | `CLUBMARK`, `CLUBLOGO`, `NOTICE`, `BBS`, `IMAGEBBS`, `COMMUNITY` | *Not consumed by `FreeStyleU_DEVM.exe`* (no `Option.ini` literal in the binary; club deep links are opened from the Club UI using these `%d` templates, cf. Vol 02 §2 `CInterfaceLayer_Club`) | Dynamic `%d` (`clubId`) HTTP endpoints for the club web portal (`home.aspx?id=%d`, `logo.ashx?id=%d` …). The emblem/logo **binary** download path is `0x005B7A60`, which reads `T_URL_EMBLEM_02`/`T_URL_LOGO_02` from the string table — see §5.1 — not this table. |

### 2.2 `FSLauncherVck_TWN.vck` (`48` Bytes) & `FSLauncherUpdator.exe` Self-Update Flow

Before invoking `JCPatchLib.dll`, `FSLauncher.exe` downloads `http://patch2k8.fsonline.com.tw/TWN/FSLauncherVck_TWN.vck` (`48` bytes, LF-delimited ASCII):

```text
/FSLauncher.exe
8a330e42b6e7650a3b15923f1e4e1ef5
```

- **Line 1:** Relative path on the patch HTTP server (`/FSLauncher.exe`).
- **Line 2:** Expected `32`-character lowercase hexadecimal **MD5** digest of the local `FSLauncher.exe` **file bytes** (`md5sum FSLauncher.exe` prints `8a330e42b6e7650a3b15923f1e4e1ef5` for the checked-in image). The digest of the literal ASCII bytes `FSLauncher.exe` is `1de12792e198601940aa2fa915e2b3f9` and is **not** the manifest value.
- **Self-Update Trigger (`0x0040550A`–`0x004055B3`):** If the local `FSLauncher.exe` MD5 differs from Line 2, `FSLauncher.exe` downloads the updated executable as `FSLauncher.exe_`, spawns `FSLauncherUpdator.exe` (`24,576` B) via `CreateProcessA` (`0x004055B3`), and takes the success branch of the spawned update path so the running executable can be overwritten and relaunched. The cited range ends in a call to `MFC42.DLL` ordinal `4376`; it does **not** contain a direct process-exit instruction.

### 2.2a `FSLauncherUpdator.exe` — the Self-Updater, Dissected (`Pass 87`)

`FSLauncherUpdator.exe` is an **MFC42** (`MFC42.DLL`) `PE32`, `ImageBase 0x00400000`, **no exports**, entry `0x00401A60`, `24,576` B, MD5 `b2abe8452317a03ea6b5b7af33d4221d` (verified against the image). Sections:

| Section | VA | vsize | contents |
| :--- | :--- | :--- | :--- |
| `.text` | `0x00401000` | `0x000CF2` (instruction bytes end `0x00401CF2`) | code |
| `.rdata` | `0x00402000` | `0x000A7A` | import directory at RVA `0x2518` (file `0x2518`) |
| `.data` | `0x00403000` | `0x000164` | data + strings |
| `.rsrc` | `0x00404000` | `0x001230` | MFC resources |

`.data` strings (verified bytes): `Update Fail!` (`0x00403020`), `interface.dll` (`0x00403030`), `open` (`0x00403040`), `FSLauncher.exe` (`0x00403054`), `%s%s` (`0x00403064`), and the single-char `s` (`0x00403048`), `r` (`0x0040304C`), `_` (`0x00403050`). There is **no network code** — every HTTP transfer and the MD5 comparison live in `FSLauncher.exe`; the updater kills a wedged launcher process if it is still running, swaps two files, and relaunches.

1. **Launcher side (`0x0040550A`–`0x004055B3`)**: `remove` (`call *0x00419450` = `MSVCRT!remove` at `0x0040550F`) then `rename` (`call *0x00419454` = `MSVCRT!rename` at `0x0040551F`) the two CString paths built earlier in this same update branch — the suffixed `_` source and the `Launcher.mst` destination (`0x0041F170`) — then `push $0x0041F180` (`FSLauncherUpdator.exe` at `0x00405535`) and `CreateProcessA` via `call *0x00419044` = `KERNEL32!CreateProcessA` at `0x004055B3`. Arguments in reverse push order are `lpProcessInformation=<stack slot at esp+0x4c>`, `lpStartupInfo=<stack slot filled by GetStartupInfoA (0x00405575)>`, `lpCurrentDirectory=0`, `lpEnvironment=0`, `dwCreationFlags=0x00000200` (`CREATE_NEW_PROCESS_GROUP`), `bInheritHandles=0`, `lpThreadAttributes=0`, `lpProcessAttributes=0`, `lpCommandLine=NULL`, `lpApplicationName=FSLauncherUpdator.exe`. The pushes at `0x0040559E`–`0x004055B0` set the startup-info flag word to `1` (`STARTF_USESHOWWINDOW`) and `wShowWindow` to `5` (`SW_SHOW`). On success the launcher calls `0x00404AD0` (→ `jmp *0x00419228` → `MFC42.DLL` ordinal `4376` — not resolved to a name here); the cited range does **not** contain a direct exit instruction.
2. **Timer protocol**: a 1-second timer (`call *0x00402228` = `SetTimer` at `0x00401265`, `nIDEvent = 1`, elapse `1000` ms; `this+0x64` is zeroed at `0x0040125E`). The `WM_TIMER` handler at `0x00401350` increments `this+0x64`; the comparison is against the **pre-increment** value (`mov 0x64(%esi),%eax` at `0x0040135C`, `cmp $0xa` at `0x0040135F`, `jle 0x0040138B` at `0x00401368`). When that pre-increment value is ≤ `0xa`, control jumps to `0x0040138B`, which calls `0x004013A0` — the body that checks/kills the old launcher and performs the swap. Only when it exceeds `0xa` does it `KillTimer` (`call *0x00402210` at `0x00401370`) and issue `Update Fail!` through MFC42 ordinal `#1200` with arguments `(0x00403020, 0, 0)` (`call 0x004019E0` → `jmp *0x00402148` at `0x0040137F`); even then it reaches `0x0040138B` and calls `0x004013A0` once more before returning to the dispatcher.
3. **Process detection** (worker at `0x00401570`, `ret $0x4`): `CreateToolhelp32Snapshot(0xF, 0)` — `TH32CS_SNAPHEAPLIST | TH32CS_SNAPPROCESS | TH32CS_SNAPTHREAD | TH32CS_SNAPMODULE` (`push $0x0` at `0x004015A4`, `push $0xf` at `0x004015A5`, `call 0x00401BFE` → `jmp *0x00402014` = `KERNEL32!CreateToolhelp32Snapshot`), with `PROCESSENTRY32` `dwSize = 0x128` (`movl $0x128` at `0x004015C2`), then `Process32First` (`call 0x004015CF` → `0x00401BF8` → `*0x00402010` = `KERNEL32!Process32First`) / `Process32Next` (`call 0x00401736` → `0x00401BF2` → `*0x0040200C` = `KERNEL32!Process32Next`). `szExeFile` lives at `PROCESSENTRY32+0x24`; the code seeds the local `0x18` copy at `0x004015E2`, loads the imported `toupper` into `ebp` from `*0x004021D0` (`0x004015DC`, mapped to `MSVCRT!toupper`), copies `szExeFile` to `0x18` with `rep movsl`/`rep movsb` (`0x00401615`/`0x0040161E`), maps every byte through `toupper` in the loop at `0x004016FB`–`0x0040170D`, and searches the normalized string with `strstr` (`call *0x004021DC` at `0x0040171C` = `MSVCRT!strstr`).
4. **If found still running**: `OpenProcess(0x1F0FFF, FALSE, pid)` (`call *0x00402008` = `KERNEL32!OpenProcess` at `0x00401752`), `GetExitCodeProcess` (`call *0x00402004` = `KERNEL32!GetExitCodeProcess` at `0x00401764`), `TerminateProcess(h, exitCode)` (`call *0x00402020` = `KERNEL32!TerminateProcess` at `0x00401770`), `CloseHandle` (`call *0x00402000` = `KERNEL32!CloseHandle` at `0x00401777`) — the wedged launcher is force-killed so its file can be overwritten; the worker returns `1` (`mov $0x1,%eax` at `0x00401794`), and the caller at `0x004013A0` skips the swap/relaunch path (`test %eax,%eax` at `0x00401407`, `jne 0x0040153A` at `0x00401409`), leaving the next 1-second tick to try again.
5. **If gone** (`worker` returns `0`): the caller stops the timer (`call *0x00402210` = `KillTimer` at `0x00401415`), constructs the suffixed companion string (the `_` literal at `0x00403050`), and performs an fopen(<base name>, "r") existence check for the base name built earlier (`call *0x004021E0` = `MSVCRT!fopen` at `0x0040145C`, mode operand `0x0040304C` = `r`). If the check succeeds it closes the file (`call *0x004021E4` = `fclose` at `0x00401478`), deletes the base name (`call *0x004021E8` = `remove` at `0x0040147F`), and renames the constructed companion CStrings (`call *0x004021EC` = `rename` at `0x0040148B`). The same sequence runs for the second literal (`interface.dll`, `0x00403030`: `fopen` `0x004014F4` / `fclose` `0x004014FE` / `remove` `0x00401505` / `rename` `0x00401511`). The literal names and suffix prove the two base/companion pairs are `FSLauncher.exe`/`FSLauncher.exe_` and `interface.dll`/`interface.dll_`; the exact CString helper ordinals (#858, #924, #535) are not resolved because MFC42.DLL is absent from the workspace. The `_splitpath`/`sprintf` calls at `0x004016B9`/`0x004016DC` process the Toolhelp `szExeFile` copy when it contains a drive separator (`cmp $0x3a, 0x19(%esp)` at `0x00401635` is the colon test); they are not part of the file-swap block.
6. **Relaunch**: `ShellExecuteA(hwnd=0, lpOperation="open" (0x00403040), lpFile=<computed launcher path CString>, lpParameters="s" (0x00403048), lpDirectory=0, nShowCmd=5 (SW_SHOW))` (`call *0x00402200` = `SHELL32!ShellExecuteA` at `0x004014A5` and `0x0040152B`; `nShowCmd = 5` push at `0x00401494` and `0x0040151A`) — this is how the updated launcher is started again.

Imports of note (exact named set): `KERNEL32.dll!{CloseHandle,GetExitCodeProcess,OpenProcess,Process32Next,Process32First,CreateToolhelp32Snapshot,GetModuleHandleA,GetStartupInfoA,TerminateProcess}` (`9`), `MSVCRT.dll!{_exit,_XcptFilter,exit,_acmdln,__getmainargs,_initterm,__setusermatherr,_adjust_fdiv,__p__commode,__p__fmode,__set_app_type,_except_handler3,_controlfp,__dllonexit,toupper,_splitpath,sprintf,strstr,fopen,fclose,remove,rename,__CxxFrameHandler,_setmbcp,_onexit}` (`25`), `USER32.dll!{GetSystemMetrics,DrawIcon,KillTimer,EnableWindow,SendMessageA,IsIconic,GetClientRect,LoadIconA,SetTimer}` (`9`), `SHELL32.dll!ShellExecuteA` (`1`), plus `91` ordinal-imported `MFC42.DLL` symbols (`135` imports total; no exports).

### 2.3 `Launcher.mst` (`613` Bytes), `project.xml` (`440` Bytes), `cwebpage.dll`, & `game.cfg` (`3,462` Bytes)

- **`Launcher.mst` (`0x0040492B` → `0x0040F5D0`):** Binary **JoyCity `JcMsgList Table`** (`613` bytes, *not* MFC `CArchive` — the `FF FF` / `01 80` markers are JoyCity's own **class-clone tags**; verified by byte-exact re-serialization, the decoder below consumes exactly `613` B with zero residual):

  | Offset | Type | Field | Value in `TW 2013-04-16` |
  | :--- | :--- | :--- | :--- |
  | `+0x00` | `uint8` | `nameLen` | `0x0F` (`15`) |
  | `+0x01` | `char[15]` | `szTableName` | `"JcMsgList Table"` |
  | `+0x10` | `uint32` | `recordCount` | `12` (`0C 00 00 00`) |
  | `+0x14` | `uint16` | `wTableVersion` | `0x000C` (`12`) — **equals `recordCount`** |
  | `+0x16` | — | `JcMsgRecord[recordCount]` | Records follow with **no padding**; `EOF = 0x265` |

  Each **`JcMsgRecord`**: `uint16 wMagic = 0xA508` (separator `08 A5`) · `char szKey[7]` (ASCII, fixed width, **no** NUL) · `uint16 wClassFlags` · *(only when `wClassFlags == 0xFFFF`, i.e. record `0`)* `uint16 wCloneTag = 0x0001` + `uint16 clsNameLen = 0x000D` + `char szClassName[13]` (`"CItemTextList"`) · `uint32 dwStyle` (`100` in every record) · `uint32 dwMsgId` · `uint32 dwMsgSubId` · `uint8 textLen` + `char text[textLen]` (`cp950`). Records `1..11` carry `wClassFlags = 0x8001` (**JoyCity *reference-previous-class* tag**, *not* a length), so the class name is not repeated.

  | `#` | `szKey` | `dwMsgId` / `dwMsgSubId` | `text` (`cp950`) | Launcher UI Role |
  | :---: | :--- | :---: | :--- | :--- |
  | `0` | `00005_0` | `5` / `0` | `Install complete. \nNow Starting FreeStyle !` | Final success splash |
  | `1` | `00006_0` | `6` / `0` | `Install failure.` | Installer error |
  | `2` | `00008_0` | `8` / `0` | `Preparing update list.` | Patch stage `1` |
  | `3` | `00009_0` | `9` / `0` | `Downloading’` | Patch stage `2` (`’` = the two-byte cp950 ellipsis `A1 A6`) |
  | `4` | `00008_1` | `8` / `1` | `There are no files to update.` | Patch stage `1`, empty-manifest branch |
  | `5` | `00010_0` | `10` / `0` | `Extracting compressed File. \nPlease wait’` | Patch stage `3` |
  | `6` | `00011_0` | `11` / `0` | `(%d/%d)` | Per-file counter |
  | `7` | `00011_1` | `11` / `1` | `%d%% (%.2fMB/%.2fMB)` | Byte progress bar |
  | `8` | `00001_0` | `1` / `0` | `Update in progress. \nPlease wait’` | Modal busy text |
  | `9` | `00001_1` | `1` / `1` | `Launcher Update’` | Window title (`’` = `A1 A6`) |
  | `10` | `00003_0` | `3` / `0` | `Connection Failure.` | Patch-socket / HTTP failure |
  | `11` | `00004_0` | `4` / `0` | `Deleting temp files’` | Cleanup stage (`’` = `A1 A6`) |

  Three precautions for anyone re-deriving this table. **(a)** The `text` column is Markdown:
  a raw `\\n` renders as `\n`, and the file really does hold the two bytes `5C 6E` — a
  backslash-escaped `n` that the MFC control paints as a line break, not `0x0A`. Reading the
  *rendered* page and retyping it is how a byte-level claim becomes a text-level one.
  **(b)** `0x0A` and `0x0D` are not absent from the file: they occur exactly `3` times, all as
  `textLen` bytes (`13` at `+0x86`, `13` at `+0xE8`, `10` at `+0x17E`), never inside a text
  field — so "an escaped newline, never a raw one" is true of the strings and false of the
  file. **(c)** `’` is the two-byte cp950 ellipsis `A1 A6` (`…`), which is why an ASCII-only
  reading of the same bytes looks like an apostrophe. *(Pass 138: the table itself was right;
  the mistake this pass made was "fixing" its `\\n` to `\\\\n` after reading the rendered
  page, and the checker caught the tool before the commit — recorded because it is the same
  rendering trap as the escape collapse.)*

  Reference decoder (byte-exact; `p == 613` at EOF):

  ```python
  import struct
  d = open('Launcher.mst', 'rb').read()
  n = d[0]; cnt = struct.unpack_from('<I', d, 1+n)[0]; p = 1+n+6
  for _ in range(cnt):
      assert struct.unpack_from('<H', d, p)[0] == 0xA508;  p += 2
      key = d[p:p+7].decode('ascii');                       p += 7
      flags = struct.unpack_from('<H', d, p)[0];             p += 2
      if flags == 0xFFFF:                                    # class-definition record
          clone, nl = struct.unpack_from('<HH', d, p);       p += 4
          cls = d[p:p+nl].decode('ascii');                   p += nl
      style, mid, sub = struct.unpack_from('<III', d, p);     p += 12
      tl = d[p];                                             p += 1
      txt = d[p:p+tl].decode('cp950');                        p += tl
  assert p == len(d) == 613
  ```
- **`project.xml` (`440` Bytes):** DeltaFile Patch (`libdfp.dll`) & Packer build configuration XML in the client root:
  - `<Packer port="15555" algorithm="1"/>` — one self-closing element; there is no `<Network>`
    or `<Compress>` element in the file.
  - `<Delta max_file_number="10" isDeltaCreateOnlyOpen="1"/>` — again self-closing; there is no
    `<Folder>`/`<Backup>`/`<Client>` subtree.
  - The real document is a single line: a `<Project name="2012061401(20120503001+20120612_June_Patch_01)"`
    `path="D:\2012061401(20120503001+20120612_June_Patch_01)">` wrapper around one `<Option>` holding
    `<Diff algorithm="0" method="4" memory_type="0" memory_usage="40" compare_name="-1"`
    `compare_date="-1" compare_attribute="-1"/>`, the `<Delta>` above, `<Version`
    `isCheckFileInheritance="1"/>` and the `<Packer>` above. *(Pass 138: the two bullets
    previously quoted a `<Packer><Network …/><Compress …/></Packer>` form and a `<Delta><Folder>`
    tree that occur nowhere in the `440` B file; the port and algorithm values were right, the
    markup around them was invented.)*
- **`cwebpage.dll` (`20,480` Bytes, loaded dynamically at `0x0092A1F0`):** Plain C Win32 OLE/ActiveX `IWebBrowser2` wrapper exporting `EmbedBrowserObject`, `UnEmbedBrowserObject`, `DisplayHTMLPage`, and `DisplayHTMLStr`. `sub_92A1F0` registers Win32 window class `"HTMLWnd"` (`WndProc = sub_92A130`) to render `Option.ini` `[LINK]` (`NOTICE`, `BLINGY`) and `[CLUBLINK]` web portals inside in-game UI dialogs.
- **`minizip.dll` (`118,784` Bytes):** Zlib/MiniZip 1.01 helper DLL exporting C++ function `?Zip@@YAHPBDHPAPBD@Z` (`int __cdecl Zip(const char *zipPath, int fileCount, const char **filePaths)`), used to compress `.dmp` + log bundles prior to `errorreport.dll` upload.
- **`game.cfg` (`3,462` Bytes):** Local client XML preferences file (`<?xml version="1.0" encoding="GB2312" ?><root>...</root>`). Several flags directly populate `SGameOption` (`CInfoSys + 4728`) and synchronize to the Game Server via Lobby/Option C2S packets:
  - Social/Invite gates: `<invite>false</invite>`, `<whisper>false</whisper>`, `<friendannounce>true</friendannounce>`, `<clubmemberannounce>false</clubmemberannounce>`, `<refuseclubchat>false</refuseclubchat>`, `<refusepaper>false</refusepaper>`, `<whisperpaper>false</whisperpaper>`.
  - Presentation & camera: `<windowmode>true</windowmode>`, `<screentype>1</screentype>`, `<camera>0</camera>`, `<camerast>6</camerast>`, `<drawcrowd>0</drawcrowd>`, `<drawidmode>1</drawidmode>`.
  - `<key>` block: DirectInput scan codes (`200` Up, `208` Down, `203` Left, `205` Right, `30`=`A`, `31`=`S`, `32`=`D`, `44`=`Z`, `45`=`X`, `46`=`C`, `255` = unbound secondary slot).

---

## 3. `JCPatchLib.dll` HTTP Patch Protocol & Two-Stage `RC4-MD5` `.patch` Encryption

`FSLauncher.exe` dynamically imports three C entry points from `JCPatchLib.dll` (`413,696` bytes, `ImageBase = 0x10000000`):
- `JC_PatchCheck` — Downloads and decrypts `/Deltainfo.patch`, `/Compress.patch`, and `/Fullfileinfo.patch`, computes local file MD5 hashes (`CMD5Hash`), and builds the update queue.
- `JC_PatchProgress` — Downloads missing/outdated files over `HTTP/1.0` (`CHttpConnection` / `CHttpFile`) from `<HTTPIP><HTTPPATH>/Full/<url>` or delta archives into `\_delta\uncompress\`, verifies MD5, and moves files into place.
- `JC_PatchCancel` — Aborts active WinInet transfers.

### 3.1 Binary Layout & Two-Stage `RC4-MD5` Cipher of `*.patch` Manifests (`0x100439F0`–`0x10043FA0`)

Disassembly of `JCPatchLib.dll` (`0x100439F0`, `0x10043C40`, `0x10043E40`, `0x10043F90`) reveals that `Fullfileinfo.patch` (`263,633` bytes in the TW workspace), `Deltainfo.patch`, and `Compress.patch` are encrypted using **Microsoft CryptoAPI (`Microsoft Enhanced Cryptographic Provider v1.0`) `CALG_MD5` (`0x8003`) + 128-bit `CALG_RC4` (`0x6801`, flags `0x00800000`)** in a two-stage key-wrapping envelope:

> **Crucial CryptoAPI Interoperability Detail:** Because `CryptDeriveKey` is called with `dwFlags = 0x00800000` (`128 << 16`, explicit 128-bit key length) on a `CALG_MD5` (`128`-bit) hash, CryptoAPI uses **all 16 bytes of the raw MD5 digest directly as the 128-bit RC4 key** (it does *not* zero-pad a 40-bit export key).

```text
+0x0000                                                         +0x0040 (64 B)                      EOF
+---------------------------------------------------------------+------------------------------------+
| 64-char ASCII Hex Wrapped File Key                            | Stage-2 RC4-Encrypted XML Manifest |
| e.g. "BD7A7F851F6F4AF67CE582E2E65544859D27F11513F25BFC..."    | <?xml version="1.0"?>              |
| -> HexDecode (32 B) -> RC4(MD5("JCEntertainment"))            | <Information prefix="/Full">       |
| -> NUL-padded C-string per-build key, e.g. "23514\0\0..."     |   <File url="..." crc="..." .../>  |
+---------------------------------------------------------------+------------------------------------+
```

| Stage | Function VA | Exact Cryptographic Operation | Verified `TW 2013-04-16` (`Fullfileinfo.patch`) Value |
| :---: | :--- | :--- | :--- |
| **1** | `0x10043A72` → `0x10043C40` | Hardcoded master passphrase at `.rdata` `0x1004E52C`: **`"JCEntertainment"`** (`15` bytes, excluding NUL).<br>`K1 = MD5(b"JCEntertainment")` (`16` B). | `K1 = 92dbde952a9b3a38cd874ed79652c4b6` |
| **2** | `0x10043AE5` (`0x10043E40`) | Read `64` ASCII hex chars at `+0x00..+0x3F`, decode to `32` raw bytes `H`, decrypt `P = RC4(K1, H)`, and take NUL-terminated C-string `pw2 = P.split(b"\x00")[0]` (`strlen` loop at `0x10043CB1`). | `H = bd7a7f85...712811e35`<br>`pw2 = b"23514"` (`5` bytes, `32`-byte block zero-padded) |
| **3** | `0x10043B37` → `0x10043C40` | Derive per-manifest Stage-2 RC4 key:<br>`K2 = MD5(pw2)` (`16` B). | `K2 = 0a743fa0de869f27f06d695734781401` |
| **4** | `0x10043B5E` (`0x10043F90`) | Decrypt payload `Fullfileinfo.patch[64:]` (`N - 64` bytes) with fresh RC4 state:<br>`xml_bytes = RC4(K2, data[64:])`. | `263,569`-byte XML manifest containing **`2,655` `<File>` entries** |

> **All four stages re-derived from the shipped manifest in Pass 120 and pinned by `tools/patch-manifest-verify.py`** — `K1`/`pw2`/`K2` byte-exact, XML preamble, `2,655` entries, uppercase-hex CRCs, `urls` unique and rooted, the five documented pins, and the `.rep` boundary (no replay file ships). The manifest itself is the evidence.

### 3.2 Decrypted `Fullfileinfo.patch` XML Schema (`2,655` Files)

```xml
<?xml version="1.0"?>
<Information prefix="/Full">
  <File url="/ActionSlot.pak" crc="19FE1366179654FB6476BC30933981B5" size="38939225" check="0"/>
  <File url="/FreeStyle.exe"  crc="77652CE2A221AF4738C4F5FC7D1B1938" size="5702464"  check="0"/>
  <File url="/hs_config.pak"  crc="879A4B22C6A811BA00F9DDCD669EDA77" size="210"      check="0"/>
  <File url="/script.pak"     crc="D179FF41101B4D638E8E22CE8F6B6677" size="4463"     check="0"/>
  <File url="/ui_login.pak"   crc="EAFB3DB96424A78D0423044FA9C4E792" size="1368404"  check="0"/>
  ...
</Information>
```
- Note that despite the XML attribute name `crc="..."`, its value is an uppercase **32-character hexadecimal MD5 digest** (`CMD5Hash` in `JCPatchLib.dll`).

### 3.3 Standalone Reference Python Codec for `JCPatchLib.dll` `.patch` Files

```python
import hashlib

MASTER_PW = b"JCEntertainment"

def rc4_crypt(key: bytes, data: bytes) -> bytes:
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + key[i % len(key)]) & 0xFF
        s[i], s[j] = s[j], s[i]
    i = j = 0
    out = bytearray(len(data))
    for idx, b in enumerate(data):
        i = (i + 1) & 0xFF
        j = (j + s[i]) & 0xFF
        s[i], s[j] = s[j], s[i]
        out[idx] = b ^ s[(s[i] + s[j]) & 0xFF]
    return bytes(out)

def decrypt_jc_patch(raw_patch: bytes) -> tuple[bytes, bytes]:
    k1 = hashlib.md5(MASTER_PW).digest()
    wrapped = bytes.fromhex(raw_patch[:64].decode("ascii"))
    build_pw = rc4_crypt(k1, wrapped).split(b"\x00", 1)[0]
    k2 = hashlib.md5(build_pw).digest()
    return build_pw, rc4_crypt(k2, raw_patch[64:])

def encrypt_jc_patch(build_pw: bytes, xml_bytes: bytes) -> bytes:
    assert 1 <= len(build_pw) <= 32
    k1 = hashlib.md5(MASTER_PW).digest()
    hdr_plain = build_pw.ljust(32, b"\x00")
    hdr_hex = rc4_crypt(k1, hdr_plain).hex().upper().encode("ascii")
    k2 = hashlib.md5(build_pw).digest()
    return hdr_hex + rc4_crypt(k2, xml_bytes)
```

---

## 4. Command-Line (`CLI`) Handoff & Pre-Login Integrity Handshake (`C2S 3407` / `S2C 3408`)

### 4.1 Dual-Delimiter Command-Line Parser (`CInterfaceLayer_Login::ParseCmdLine` @ `0x007292D0`)

`sub_7292D0` reads `GetCommandLineA()`, strips everything up to and including `".exe"` and `" "`, and tokenizes the argument string into `v65[0..14]` using **two sequential delimiter loops**:
1. **Loop 1 (`","`):** Splits tokens separated by commas, incrementing `v73++` per comma.
2. **Loop 2 (`":"`):** Splits the remaining tail separated by colons, incrementing `v73++` per colon.
3. Stores the final trailing substring at `tokens[v73]`. Thus **`v73` equals the total count of `,` and `:` delimiters (`token_count - 1`)**:

| `v73` (Delims) | Tokens | Exact Argument Format | Populated `CInfoSys` / `CInterfaceLayer_Login` State & Login Behavior |
| :---: | :---: | :--- | :--- |
| **`1`** | `2` | `<IP>:<Port>` *(standard `FSLauncher.exe` `"%s:%s"`)*<br>or `<IP>,<Port>` | Sets `bShowLoginUI = 1` (`this + 190`), `loginIP = tok[0]`, `loginPort = atoi(tok[1])`, `siteCode = 0`. Connects to Auth TCP; runs `C2S 3407`/`S2C 3408` check (`m_Versioncheck == 1`), then opens `ui_pop_login.bml` (`0x00727FB0`) for interactive ID/PW entry. |
| **`3`** | `4` | `<IP>,<Port>,<UserID>,<Password>` | Sets `bShowLoginUI = 0`, `siteCode = 0`, `userID = tok[2]` (`+1416`), `password = tok[3]` (`+1457`), `loginIP = tok[0]`, `loginPort = atoi(tok[1])`. Immediately sends `C2S 15001` upon handshake completion. |
| **`4`** | `5` | `<HexXorID>,<HexXorPW>,<IP>,<Port>,<SiteCode>` | Each 2-char hex byte of `tok[0]` and `tok[1]` is decoded via `sscanf("%2x") ^ 0x1E` into `CInfoSys.userID` (`+1416`) and `CInfoSys.password` (`+1457`); `loginIP = tok[2]`, `loginPort = atoi(tok[3])`, `siteCode = atoi(tok[4])` (`+3860`). Immediately sends `C2S 15001`. |
| **`6`** | `7` | `<SiteCode>,<BillingIdx>,<UserID>,<SSOToken>,<IP>,<Port>,<Extra>` *(or `<IP>:<Port>`)* | Sets `siteCode = atoi(tok[0])` (`+3860`), `billingIdx = atoi(tok[1])` (`+3812`), `userID = tok[2]` (`+1416`), `ssoToken = tok[3]` (`+1490`), `loginIP = tok[4]`, `loginPort = atoi(tok[5])`, `extraCLI = tok[6]` (`+1564`). Immediately sends `C2S 15001`. |
| **`7`** | `8` | `<SiteCode>,<PartnerSubID>,<BillingIdx>,<UserID>,<SSOToken>,<IP>,<Port>,<Extra>` | Same as `v73 == 6`, plus `partnerSubID = tok[1]` (`CInfoSys + 3864`, `char[21]`). Immediately sends `C2S 15001`. |

### 4.2 Pre-Login Version & File MD5 Integrity Loop (`C2S 3407` ↔ `S2C 3408`) & `QuickConnection.bml`

Because `CClientOption` slot `74` (`dword_11B6918`, `m_Versioncheck`) equals **`1`** in Taiwan, launching via `FSLauncher.exe` (`v73 == 1`, `bShowLoginUI == 1`) executes a mandatory pre-login verification handshake (`0x00727FB0` & `0x0072BBB0`) **before** displaying `ui_pop_login.bml`:

1. **TCP Connect & Cipher Init:** Client connects to `203.73.22.71:10001` and completes `C2S 10` → `S2C 11` → `C2S 12` (`CTCPPacketCoder` active).
2. **Initial Integrity Probe (`C2S 3407` Variant 1, `0x00727FB0`, `4` Bytes):**
   - Client sets `verifiedFileCount = 0` (`*((_DWORD *)v44 + 113) = 0`) and sends **`C2S 3407` (`4` B: `[int32 verifiedFileCount = 0]`)**. *(Note: `C2S 3407` sends a `4`-byte `int32` on both initial and subsequent probes; it never transmits the `16`-byte `"4.12"` string.)*
3. **Server Batch Integrity Challenge (`S2C 3408` / `0x0D50`, `0x0072BBB0`, `8 + 84 * fileCount` Bytes):**
   - `+0x00`: `int32 phaseOrTotal`
   - `+0x04`: `int32 fileCount`
   - **Case A — `fileCount > 0` (`+0x08`: `fileCount` × `84`-byte records):**
     - Record `+0x00` (`51` B): `char szRelativeFilePath[51]`
     - Record `+0x33` (`33` B): `char szExpectedMD5Hex[33]` (`32` hex chars + NUL)
     - For each record, the client hashes the local file on disk using `CMD5Checksum`. If `strcmp(localMD5, szExpectedMD5Hex) != 0`, the client aborts login with `T_MSG_NET_005` (*版本不符合，登入失敗。*). Otherwise it increments `this[113]++` and requests the next batch via **`C2S 3407` Variant 2** (`4` B: `[int32 verifiedFileCount]`).
   - **Case B — `fileCount == 0` (`8` Bytes total):**
     - Verification passes (`T_MSG_NET_031`), and `0x0072BBB0` loads `ui_login` → `ui_pop_login.bml` (`textinput_login_id` / `textinput_login_pass`). When the user clicks Login (`0x00728EC0`), the client sends **`C2S 15001`** (`197` B) over the **already-open** encrypted Auth TCP connection.
4. **Two Developer Quick-Connect XML Schemas (`./QuickConnection.bml` vs. `script.pak/quickconnection.bml`):**
   - **Root Unpacked `./QuickConnection.bml` (`CQuickConnection` @ `0x00B1A350`–`0x00B1C1C0`, singleton `0x011FA61C`):** Before normal login UI flow, `FreeStyleU_DEVM.exe` probes the working directory for an unpacked `./QuickConnection.bml` override (compiled defaults: `<connect>0</connect>`, `<auto>0</auto>`, `<ip>10.255.255.153</ip>`, Login `<port>10001</port>`, Game `<port>10000</port>`, plus `<userid>`, `<passwd>`, `<team>`, `<character>`..`<character6>`, `<mode>`, `<stage>`, `<ai>`). When `<connect>1</connect>`, the client auto-populates Auth/Zone login & room parameters.
   - **Packed `script.pak/quickconnection.bml` (`2,165` B, `XOR 0xFF`):** Shipped inside `script.pak` with `<quick_mode>0</quick_mode>`, `<server_addr>172.16.4.10</server_addr>` (`10002`), `<connection_addr>10.255.255.99</connection_addr>`, `<connection_id>impurity</connection_id>`, `<client_port>10000</client_port>`, `<host_port>10001</host_port>`, and `6` `<host_db><character><position>` spawn vectors for standalone `CLogicLayer_Game` / P2P harness testing.

---

## 5. Out-of-Band HTTP Protocols & Diagnostic Telemetry

### 5.1 Club Emblem / Logo HTTP Downloader (`0x005B7A60`)

Custom club emblems (`mark`) and club banners (`logo`) referenced by `uint32 markId` / `logoId` inside `S2C` Lobby, Room, and Club packets are fetched asynchronously over HTTP (`URLMon` / `WinInet`) rather than Primary TCP:

- **URL Construction (`0x005B7A60`):**
  - Reads `T_URL_EMBLEM_02` (`a2 == 1`) / `T_URL_LOGO_02` (`a2 == 2`) **from the text string table** (`text_data.pak/text.txt` via `sub_42FF80` + `sub_9B9890`) and passes the result straight to `sprintf(Buffer, Format)` — it does **not** read `Option.ini` (`FreeStyleU_DEVM.exe` contains no `Option.ini` literal anywhere). In the `TW 2013-04-16` tree those keys resolve to the bare tokens `EMBLEM_02` / `LOGO_02` (not URLs), so the constructed string is not a valid HTTP URL and `URLDownloadToFileA(nullptr, URL, LocalPath, 0, nullptr)` fails; the UI then falls back to the bundled `ui_club/clubmark.png` default. (The `[CLUBLINK]` `CLUBMARK`/`CLUBLOGO` entries in `Option.ini` — `http://www.wasabii.com.tw/freestyle/club/mark.ashx?id=%d` / `logo.ashx?id=%d` — are the club **portal web links** opened by the Club UI deep-link flow; they are not consumed by `0x005B7A60`.)
  - **Local cache path (`sub_5B79B0`):** `./clubres/<s1>/<s2>/<s3>/<id>.png`, where `s1 = (id >> 20) + 1` (unmasked), `s2 = ((id >> 14) & 0x3F) + 1`, `s3 = ((id >> 8) & 0x3F) + 1` (the same triplet drives `CreateDirectoryA` in `sub_5B7BB0`). The previously documented `dword_11B6968` "`m_Clubmarkdir`" / directory-sharded CDN mode is not real: `dword_11B6968` is `m_Eportscardoff` (`opt_idx_94`, e-Sports card UI disable — Vol 02 §CClientOption row `94`), its only sites are `button_gacha`/`button_charge`-class UI gates, and no code path in `0x005B7A60` shards CDN URLs.

### 5.2 `error.log` Crash Telemetry (`S2C 20001` → `C2S 20002`, `0x0072C230`) & `AD_log.txt`

- **`S2C 20001` (`0x4E21`) → `C2S 20002` (`0x4E22`, `2,049` Bytes):** Handled in `CInterfaceLayer_Login` (`0x0072C230`). If a local `error.log` file exists from a prior crash, the client prepends DirectX & GPU driver metadata (`[DirectX]%d.%d.%d.%d\n[Name]%s\n[ChipSet]...`) and transmits up to `2,049` bytes (`0x801`) to the Auth Server via `C2S 20002`.
- **`AD_log.txt` (`0x009F4CA0`):** Timestamped local audit log (`[0001 - 14:04:24]  SEND_SAVEDATA_SERVER`) written by `CADManager::sub_9F4450` (`0x009F4450`) whenever match exit (`0x0068E7D0`), `Alt+F4` (`WM_SYSKEYDOWN` `VK_F4`), or `WM_DESTROY` (`0x00B1D1A0`) flushes accumulated billboard impression metrics via **Transport 6 (`CTricodClient`, §9 below)**.

---

## 6. `PGFN` v2 `.pak` Archive Format, XOR Obfuscation, & Cosmetic `<channel>` Bitmasks

### 6.1 Exact `PGFN` v2 Binary Container Layout

All `*.pak` archives in `/home/user/FSSB_TW_2013-04-16` (`ActionSlot.pak`, `hs_config.pak`, `Item.pak`..`Item9.pak`, `script.pak`, `specialcharacter_info.pak`, `text_data.pak`, `title.pak`, `ui_login.pak`, etc.) use the **interleaved `PGFN` v2** container format:

#### Archive Header (`28` Bytes @ `+0x00`)

| Offset | Type | Value / Field | Description |
| :--- | :--- | :--- | :--- |
| `+0x00` | `char[4]` | `"PGFN"` (`50 47 46 4E`) | Magic signature. |
| `+0x04` | `uint32` | `2` (`0x00000002`) | Container format version (`v2`). |
| `+0x08` | `uint8[16]` | `00 * 16` | Reserved header bytes. |
| `+0x18` | `uint32` | `entryCount` | Total number of packed file chunks that follow immediately at `+0x1C`. |

#### Interleaved Entry Stream (`entryCount` Sequential Chunks Starting at `pos = 0x1C`)

Unlike directory-at-EOF archive formats, each `PGFN` v2 entry header is **immediately followed by its filename and raw file bytes**, and the next entry begins at `pos = nextEntryOffset`:

| Relative Offset | Type | Field | Description |
| :--- | :--- | :--- | :--- |
| `pos + 0x00` | `uint32` | `nameLen` | Byte length of the entry filename (`cp950` / ASCII, no trailing NUL required). |
| `pos + 0x04` | `uint32` | `dataStart` | Absolute file offset of payload bytes (`== pos + 0x10 + nameLen`). |
| `pos + 0x08` | `uint32` | `dataSize` | Exact byte length of the packed file payload. |
| `pos + 0x0C` | `uint32` | `nextEntryOffset` | Absolute file offset of the **next** entry header (`== dataStart + dataSize`). |
| `pos + 0x10` | `char[nameLen]` | `entryName` | Relative asset path inside the `.pak` (e.g., `hs_config.bml`, `skin.bml`). |
| `dataStart` | `uint8[dataSize]` | `entryData` | Raw or XOR-obfuscated file payload. |

#### Archive Trailer (`16` Bytes @ `EOF - 16`, after the final `nextEntryOffset`)

| Offset | Type | Value | Description |
| :--- | :--- | :--- | :--- |
| `EOF - 0x10` | `char[4]` | `"ICUS"` (`49 43 55 53`) | End-of-archive magic (`"SUCI"` reversed). |
| `EOF - 0x0C` | `uint32` | `1` (`0x00000001`) | Trailer version. |
| `EOF - 0x08` | `uint64` | `0` | Zero padding to `EOF`. |

### 6.2 Inner Payload XOR Stream Ciphers (`0xFF` `.bml` & `0x98` Licensed `.mp3` BGM) vs. Plaintext TSVs

> **The cipher is chosen per entry by extension, not by archive — but `camera.pak` is the one archive whose
> `.xml` entries are `0xFF`-obfuscated too (Pass 128).** Across all `811` `.pak` files there are `11` entries
> whose extension is `.xml` and whose payload is *not* plaintext; **all `11` live in `camera.pak`**
> (`st_djburning_scene.xml`, `st_end_intro_1_scene.xml`, `st_end_intro_2_scene.xml`, `st_end_win_2_1.xml`,
> `st_end_win_2_scene.xml`, `st_end_win_3_1.xml`, `st_end_win_3_scene.xml`, `st_ent_dj_3_1_scene.xml`,
> `st_ent_homeaway_2_1_scene.xml`, `st_ent_home_1_2_scene.xml`, `st_ent_intro_1_1_scene.xml`). The other
> `64` `.xml` entries in the same archive *are* plaintext, so this is a per-entry property even inside one
> `.pak`. An implementer who keys only off the extension will emit mojibake for these `11` files; one who
> keys off "the archive is a camera archive" will corrupt the other `64`. Sniffing the first `64` bytes is
> the only reliable rule. Scored by text-structure markers (`<?xml`, `<root`, `</`, tab, `=`, `[`, `;`)
> rather than by byte-value frequency — cp950 Chinese defeats printable-ratio tests in both directions —
> the `11,097` `.bml`/`.txt`/`.xml` entries split cleanly: `10,947` are `0xFF`-obfuscated and `150` are
> plaintext, with a single undecidable entry — `item32.pak`'s `i0»èÁ¦±ÝÁö.bml`, which is a 0-byte file. Byte-value
> heuristics mis-score this set; `0xFF` maps space to `0xDF` while cp950 trail bytes occupy `0xF2`/`0xF5`,
> so counting whitespace bytes produces false positives in both classes.

| File Extension / Archive | Reader VA | Cipher Rule in `TW 2013-04-16` | Detection / Encoding Details |
| :--- | :--- | :--- | :--- |
| **`*.bml`** (`hs_config.pak`, `ui_*.pak`, `script.pak`, `Item*.pak`, `minigame.pak`, `npc.pak`, `simulator.pak`, `specialcharacter_info.pak`, `title.pak`, etc.) | `0x0058E1D0` | **`plain[i] = raw[i] ^ 0xFF`** *(Active: `dword_11B67F0 == 1` `m_Client_pak_use`)* | Triggered when `bEncrypted = (dword_11B67F0 == 1)` and bitwise NOT reveals XML (`<root>`): leading byte is `0xC3` (`'<' ^ 0xFF`), `0xF5` (`'\n' ^ 0xFF`), `0xF2` (`'\r' ^ 0xFF`), `0xF6` (`'\t' ^ 0xFF`, `charactermotion.bml`), or `0xDF` (`' ' ^ 0xFF`). |
| **Licensed K-Pop BGM `*.mp3`** (`sound.pak`, e.g., `02_4minute_Free_Style_Inst.mp3`) | `0x005610D0` *(called by `0x005597A0`)* | **`plain[i] = raw[i] ^ 0x98`** *(Active: `dword_11B67F0 != 0` `m_Client_pak_use`)* | De-obfuscates licensed idol BGM `.mp3` streams read via `DFileGPack` right before passing the buffer to Miles Sound System `AIL_quick_load_mem(buf, size)`. |
| **Plaintext TSV/Config `.txt`** (`text_data.pak/*.txt`, `item_text.pak/itemshop.txt`, `map_text.pak/stage.txt`, `mission.pak/quest_*.txt`, `curse.pak/curse.txt` & `macrochat.txt`, `specialcharacter_info.pak/special_text.txt`) | `0x009B9300`, `0x009B49D0`, `0x00585A10` | **Unmodified Plaintext (`raw`)** | Verified directly against on-disk `.pak` bytes: `text_data.pak` (`9` tables, `227,069` B), `itemshop.txt`, `stage.txt`, `quest_*.txt`, `macrochat.txt`, and `special_text.txt` are unencrypted **`cp950`** TSV (`text.txt` starts with `CodeName\tCodeText\r\nT_DESC_CHAR_001\t...`); `curse.pak/curse.txt` (`7,704` B) is unencrypted **`cp949`** Korean TSV (`\xbb\xa1\xc5\xeb\t\xb0\xa1\xbd\xbf\r\n`). |
| **Binary Assets** (`*.png`, `*.dds`, `*.tga`, `*.sap`, `*.smd`, `*.bvh`, `*.ogg`, `*.lub`) | Direct | Unmodified (`raw`) | Stored verbatim inside `entryData` (e.g., `coachcard.pak` `92` PNG icons `c000101.png`–`c100xxx.png` and `title.pak` `200` PNG badges `bs3000000.png`–`s3510009.png` start with PNG magic `89 50 4E 47`). |

### 6.3 Cosmetic Equipment `<channel>` Slot-Conflict Bitmasks (`Item.pak`–`Item9.pak`)

Across `Item.pak` through `Item9.pak` (`5,361` total item definitions in `TW 2013-04-16`), each `<item>` defines an `itemcode` (`uint32` sent on the wire in Shop/Inventory/Room/Reward packets `C2S 6892` `itemOrCardCode`, `S2C 6017` `itemCount × uint32 itemCode`, `S2C 7084`/`S2C 7090` `+0x04 int32 itemCode` treasure outcome — Vol 10 §3A) and a `<channel>` bitmask specifying **which visual body/equipment slots the item occupies**. Two items cannot be equipped simultaneously if `(itemA.channel & itemB.channel) != 0`:

| Bitmask (Hex) | Decimal | Occupied Equipment Slot | Composite Multi-Slot Examples in `TW 2013-04-16` `Item*.pak` |
| :---: | :---: | :--- | :--- |
| `0x0000` | `0` | Non-equippable / Consumable / Functional Item | EXP/Point boosters, skill slots,megaphone, rename cards (`597` items). |
| `0x0001` | `1` | Head / Hairstyle | `0x0011` (`17` = Hair + Headgear), `0x0041` (`65` = Hair + Mask), `0x0241` (`577` = Hair + Mask + Eyewear). |
| `0x0002` | `2` | Upper Body / Jersey / Jacket | `0x0003` (`3` = Hoodie w/ Hood: Hair + Upper), `0x0006` (`6` = Upper + Lower Suit, `246` items). |
| `0x0004` | `4` | Lower Body / Shorts / Pants | `0x000C` (`12` = Pants + Shoes), `0x000E` (`14` = Upper + Lower + Shoes Full Outfit, `154` items). |
| `0x0008` | `8` | Footwear / Basketball Shoes | `922` standalone shoe items + full-body suit combinations (`0x000F` = `15`). |
| `0x0010` | `16` | Head Accessory / Hat / Hairband | `11` standalone + `0x0011` (`17`), `0x0210` (`528` = Hat + Glasses). |
| `0x0040` | `64` | Face / Mouth / Mask | `79` standalone + `0x0240` (`576` = Face + Eyewear). |
| `0x0100` | `256` | Back / Wings / Backpack / Tattoo | `248` standalone + `0x0102` (`258` = Upper + Back). |
| `0x0200` | `512` | Eyewear / Glasses / Goggles | `102` standalone + `0x0241` (`577`). |
| `0x0400` | `1024` | Wrist / Armband / Gloves | `124` standalone + `0x0402` (`1026` = Upper + Wrist). |
| `0x0800` | `2048` | Ankle / Leggings / Socks | `111` standalone + `0x0804` (`2052` = Lower + Leggings, `73` items). |
| `0x1000` | `4096` | Waist / Belt / Hip Accessory | `124` standalone + `0x1002` (`4098`), `0x1004` (`4100`). |
| `0x2000` | `8192` | Special / Mascot / Aura Slot | `81` standalone + `0x3FDF` (`16351` = Full Mascot Costume overriding all 11 body/accessory slots). |
| `0x8000` | `32768` | Exclusive / Character-Locked Override | `0x901C` (`36892` = Locked Special Set: Exclusive + Waist + Hat + Shoes + Lower). |
| `0x10000`–`0x20000` | `65536`–`131072` | Extended Season / Special Effect Channels | High-bit cosmetic/aura slots introduced in late-2012/2013 `Item*.pak` expansions. |

### 6.4 Domain-Specific `.pak` Schemas & `8`-Digit `itemshop.txt` Wire-ID Prefixes

| `.pak` Archive | Entries | Inner Format & Cipher | Exact Schema & Protocol Wire-ID Mapping |
| :--- | :---: | :--- | :--- |
| **`item_text.pak`** | `1` | `itemshop.txt` (`215,766` B, Plain `cp950` TSV) | **`ItemCode \t PakNum \t ItemName \t Comment`** (4 columns, `6,414` rows; `6,413` distinct `ItemCode` values — `2115051` appears twice, with `PakNum 72`, once with `PakNum 73` and empty name/comment — over `290` non-empty `PakNum` values plus one blank). **`ItemCode`** is the wire item ID — documented as `itemCount × uint32 itemCode` in `S2C 6017`, `+0x04 int32 itemCode` in the `S2C 7084`/`S2C 7090` treasure-outcome parser (Vol 10 §3A) and the `itemOrCardCode` of `C2S 6892`; purchases flow through the Item Purchase / Detail Popup family (`C2S 6065`/`S2C 6066`, `C2S 6351`/`S2C 6352`, `C2S 6361`/`S2C 6362`); three widths coexist — `617 × 6`-digit cosmetic bases (`100001`–`999999`), `4,274 × 7`-digit, and `1,523 × 8`-digit shop/package IDs in four disjoint numeric tiers: **`25xxxxxx`** (`4` rows, `25000001`+ — event/gacha bundles), **`50xxxxxx`** (`1,167` rows — consumables & functional packages), **`51xxxxxx`** (`272` rows — skill/freestyle packages), **`52xxxxxx`** (`80` rows — coach/special packs); full numeric span `100001..52110771`. **`PakNum`** is the **texture archive index** that selects which `Item*.pak` (and `Icon*.pak`) family the icon/`.smd` mesh lives in — `290` distinct non-empty values in `1..1001` (distinct values, not an archive-existence census), dominated by `1` (`2,146` rows), `504` (`104`), `999` (`82`), `506` (`77`), `60` (`66`), `23` (`58`), `40` (`52`), `502` (`50`); `4` rows carry an **empty** `PakNum`; their runtime treatment is not established by the TSV alone. `text_data.pak/text.txt` contains `4,099` distinct `T_*` keys; this count alone does not establish that the item descriptions reference all of them. |
| **`map_text.pak`** | `1` | `stage.txt` (`372` B, Plain `cp950` TSV) | `StageIndex\tStagePakNum\tStageName` — Maps wire `courtId` / `StageIndex` (`C2S 6040` map cycle ↔ `S2C 6041` Court Map Cycle Sync) to `StagePakNum` (`1`=高架道路球場, `53`=大操場, `3`=工業區球場, `4`=鐵路, `54`=黃金海岸球場, `6`=游泳池, `10`=灰色地帶, `21`=長城腳下, `52`=台北夜場, etc.). |
| **`mission.pak`** | `3` | `quest_targetmode.txt` (`439` B), `quest_targettype.txt` (`3,125` B), `quest_title.txt` (`1,415` B) — Plain `cp950` TSV | Maps mission/quest wire IDs (`C2S 15007`/`C2S 15009`/`C2S 15011` ↔ `S2C 15008`/`S2C 15010`/`S2C 15012`) to `QTargetMode` (`1`=比賽, `2`=封阻訓練, `3`=廣場, `4`=新手教學, `5`=比賽訓練, `6`=遊戲大廳, `7`=道具商城, `8`=技能商城) and `QTargetType` (`1`=完成新手教學, `2`=蓋火鍋, `3`=籃板球, `4`=蹲低防守, `5`=掩護卡位...). |
| **`minigame.pak`** | `6` | `minigame.bml` (`537` B), `oxzoneinfo.bml` (`379` B) (`XOR 0xFF`) + `4` `.png`/`.smd` | Defines minigame team item sets (`2217661`) and O/X quiz court AABB zones (`<oxzone>(2.65,0,-151.37)(22.28,0,-135.94)</oxzone>`, `<oxguardzone>`). |
| **`npc.pak`** | `21` | `npc.bml` (`249` B), `npc_char_info.bml` (`574` B) (`XOR 0xFF`) + `19` `.png`/`.smd` | Maps wire NPC type IDs (`type="77"` → `n_dog.smd`, `type="78"` → `n_dj.smd`) and special court characters (`name="ShowTimeDJ"`, `<key>1002</key>`, `<chartype>8</chartype>`, `<height>200</height>`). |
| **`simulator.pak`** | `34` | `shoot.bml`, `shoot_0.bml`–`shoot_32.bml` (`XOR 0xFF`) | Precomputed deterministic shot-trajectory initial `<position>` and `<velocity>` vectors used to validate/simulate P2P `1009` (`ShotAttempt`) & `1019` (`ShotResult`). |
| **`script.pak`** | `6` | `character.bml`, `char_type_anim.bml`, `config.bml`, `logicedit.bml`, `quickconnection.bml`, `window.bml` (`XOR 0xFF`) | `char_type_anim.bml` maps wire `charType` **`1..3`** → `sap\c_common_3.sap` (male body rigs) and **`4..5`** → `sap\c_female_1.sap` (female body rigs). `logicedit.bml` (`999` B) defines deterministic P2P court physics: base `<velocity>4.0</velocity>`, `<turn_keytime>0.4</turn_keytime>`, angular velocities (`nrun=0.8`, `brun=1.2`, `nstop=0.324`, `bstop=0.648`), pass constants (`angle=45.0`, `length=4.0`, `velocity=20.0`), and court bounds (`[-7.5..7.5, -9.8..9.8]` full court; `[-7.5..7.5, 1.0..12.0]` half court). |
| **`specialcharacter_info.pak`** | `6` | `charactermotion.bml` (`305,802` B), `characteroption.bml` (`42,102` B), `characterstring.bml` (`10,487` B), `groupstring.bml`, `teamstring.bml` (`XOR 0xFF`) + `special_text.txt` (Plain `cp950`) | Authoritative wire-ID catalog for all **`104` Special Character `FaceID`s (`9`–`148`)**, **`9` `GroupID`s**, **`39` `TeamID`s**, and per-character capability flags (`INGAMENOTE`, `SNSDITEMSHOP`, `LOBBYMOTION`, `POSITIONSPECIALCEREMORY`). |
| **`text_data.pak`** | `9` | `achievereward.txt` (`265` B), `actionslot.txt` (`3,372` B), `coachcardshop.txt` (`5,646` B), `managername.txt` (`17` B), `managerscript.txt` (`19,656` B), `npchelp.txt` (`15,347` B), `skillshop.txt` (`8,494` B), `text.txt` (`170,895` B), `trainingshop.txt` (`3,052` B) — plaintext TSV: seven decode strictly as `cp950`, while `managername.txt` and `managerscript.txt` decode strictly as `cp932`; loaded via `0x009B9300` / `0x009B49D0` | Verified row/ID inventory: **`text.txt`** `4,100` rows / **`4,099`** distinct `T_*` keys (duplicate `T_EVENT_TYPE_UNION_02`) (`T_INFO_DATA_*` `662`, `T_ACHIEVEMENT_*` `386`, `T_TITLE_*` `154`, `T_DESC_SKILL_*` `132`, `T_MSG_ITEM_*` `123`, `T_MSG_RESULTEX_COMMENT_*` `103`, `T_MSG_CLUB_*` `95`, `T_MSG_MATCH_*` `79`, `T_MSG_VL_MINIGAME_*` `63` (`57` numbered `001..057` + `6` `_REWORD_`), `T_MSG_TRAINING_*` `55`, `T_EP_1_S5_*` `54`, `T_MSG_TOURNAMENT_*` `49`, `T_MSG_CHAR_*` `47`, `T_MSG_SPECIALTEAM_*` `47`, … `T_KEY_*` `66`); **`skillshop.txt`** `141` rows over `SkillNo` **`0`–`83`** split by `Kind` — **`Kind 2`** = `60` *shooting/offence* skills (`SkillNo 0..63`: `0=投籃假動作`, `1=後仰跳投`, `2=3分線後仰跳投`, `3=勾射投籃`, `4=空中拉桿投籃`), **`Kind 3`** = `81` *finishing/dunk* skills (`SkillNo 0..83`: `0=雙手倒灌`, `1=雙手強力灌籃`, `2=單手虛扣`, `3=籃下單手拋射`, `4=單手強力灌籃`) — the two `SkillNo` spaces are **independent**, so a wire skill reference is always the pair `(Kind, SkillNo)`; **`trainingshop.txt`** `96` rows `TrainingNo` **`0`–`95`**; **`actionslot.txt`** `87` rows `Code` **`10000001`–`20200016`** (the `2020001x` block lies beyond the `201xxxxx` cosmetic range and holds `6` `基本連動示威` *linked-taunt* animation records); **`coachcardshop.txt`** `90` rows `CardCode` **`100101`–`400105`** grouped in `18` five-level stat-enhancement families (`灌籃 強化`, `上籃強化`, `中距離 強化`, `3分線 強化`, `籃下 強化`, `中線投籃 強化`, …); **`achievereward.txt`** `18` rows `AchievementRewardNo` **`45`–`62`**; **`npchelp.txt`** `230` help topics (first row `Free Style`); **`managerscript.txt`** `199` dialogue pages `ActionCode` **`0`–`420801`** (`Page`/`PageTotal`/`Title`/`Short`/`Content`; the text body is **`cp932` Shift-JIS**, not `cp950` — row `0` decodes as `完了` / `"%s" クエストが完…`, a Korean-origin JoyCity tutor script left in Shift-JIS since the Japanese build); **`managername.txt`** `1` row (`ID 0 = 遥` under `cp932`). |
| **`curse.pak`** | `2` | `curse.txt` (`7,704` B, **Plain `cp949` TSV**, loaded via `0x00585A10`) + `macrochat.txt` (`137` B, Plain `cp950`) | `macrochat.txt` defines `5` chat-animation trigger keyword sets (`ID = 0`: `唉,sorry,抱歉,`; `ID = 1`: `pk,單挑,干,`; `ID = 2`: `呵呵,噗,qq,^^,^_^,`; `ID = 3`: `go,+u,98,`; `ID = 4`: `強,好強,= =,~"~,@@,`) evaluated before `C2S 5001`. |
| **`coachcard.pak`** | `92` | `c000101.png`–`c100xxx.png` (Raw PNG) | Visual card textures corresponding to Coach Card wire IDs (`S2C 6803`–`S2C 6828` / `C2S 6800`–`C2S 6830` coach-card shop & bag band). The previously cited `S2C 8490`–`8499` / `C2S 8491`–`8496` band does not exist (`8496..8498` are `3D VSLobby Plaza`/`Global Session` signals; `8499` is an unlabelled `In-Game Match` push) |
| **`title.pak`** | `200` | `bs3000000.png`–`s3510009.png` (Raw PNG) | Visual title/emblem badges corresponding to `uint32 titleId` values (`3000000..3210042` `bs*` boss/special titles and `1000000..3510009` `s*` seasonal/achievement titles) rendered by the Achievement & Baller Title emblem system (`opt_idx_172`, `ui_achievement.bml` / `sprite_title_icon` — Vol 02 §CClientOption row `172`); the previously cited carrier opcodes (`S2C 6001`, `S2C 7004`, `S2C 8008`, `S2C 6890`–`6899`) do not carry a title field — `6001`/`6899` do not exist and `7004`/`6890` are `C2S` opcodes |

### 6.5 Authoritative `.pak` Wire-ID Reference Catalogs (`TW 2013-04-16`)

#### A. All `104` Special Character `FaceID`s (`9`–`148`), `GroupID`s, & `TeamID`s (`specialcharacter_info.pak`)

Standard user-created characters use `charType` `1..5` (`1..3` male, `4..5` female) with standard face indices `1..8`. Values **`FaceID >= 9`** in the Special Character Creation (Type 1) family (`C2S 8043`/`C2S 8051`/`C2S 8053`/`C2S 8716`, replied by `S2C 8044`/`S2C 8052`/`S2C 8054`/`S2C 8717`) and in the roster syncs (`P2P 1101` — explicit `3 × int32 (charId, charType, faceId)` at `+0x0C+nameLen`, Vol 08 §1101; `P2P 1103` — roster variant) identify Special / Celebrity / Regional Crossover Characters. (The previously listed `C2S 3411` and `S2C 6001` do not exist anywhere in the wire tables; `S2C 3006` is Paper Mail Delivery Result, `S2C 7004` is a `C2S` In-Game Match push, and `S2C 8008` is the `3D VSLobby Plaza` advisory `T_MSG_MATCH_019` — none carries a `FaceID`.):

| `FaceID` Range | Count | `GroupID` / `TeamID` | Exact `FaceID = InternalName (TW Name)` Wire Mapping |
| :--- | :---: | :--- | :--- |
| **`9`–`17`** | `9` | `Group 1` (`SpecialCharacter`) / `Teams 101–103` (`Miami`, `Yokohama`, `Europe`) | `9=ALICE (艾莉絲)`, `10=HOWL (豪爾)`, `11=FRANCIS (佛蘭西斯)`, `12=SACHI (幸)`, `13=MIKA (美香子)`, `14=YOSHINO (芳乃)`, `15=SIEG (西格蒙)`, `16=OPHELIA (歐菲莉亞)`, `17=RAYMOND (雷蒙)` |
| **`18`–`23`** | `6` | `Group 1` / `Team 104` (`LA`) | `18=MANTIS_B (曼緹絲B)`, `19=MANTIS_A (曼緹絲A)`, `20=SPIDER_B (史柏 TypeB)`, `21=SPIDER_A (史柏 TypeA)`, `22=HONEYBEE_B (蜜糖 TypeB)`, `23=HONEYBEE_A (蜜糖 TypeA)` |
| **`24`–`34`** | `11` | `Group 1` / `Teams 105–107` (`Tokyo`, `RioHot`, `KamomePlatoon`) | `24=MIKAN (蜜柑)`, `25=RINGO (信濃蘋果)`, `26=ICHIGO (草莓妹)`, `27=GARCIA (加西亞)`, `28=LISA (莉莎)`, `29=COCO (可可)`, `30=CHITOSE (春日千歲)`, `31=YAKUMO (夏目八雲)`, `32=CHARLOTTE (夏洛特)`, `33=MAYA (冬月摩耶)`, `34=DEACON (鄧肯)` |
| **`35`–`39`, `46`** | `6` | `Group 1` / **`Teams 109–110` (`Formosa`, `Circus` — TW/Greater-China Exclusives)** | `35=CHIYAN`, `36=LONGJUNXUAN`, `37=CHENRUOLING`, **`38=ATOOBER (阿土伯)`**, **`39=ANDY (潮台客)`**, **`46=HOWSAOZE (豪小子)`** |
| **`41`–`45`, `48`–`51`** | `9` | `Group 1` / `Team 108` (`BULLS`) & `Classic FS1` | `41=JACK (傑克)`, `42=ANTWAN (安東)`, `43=SARU (徐虎)`, `44=BIGSLAM (桓雄)`, `45=BONGTOO (紙袋人)`, `48=KIRILENKO`, `49=Sasha (莎夏)`, `50=Andre (安德烈)`, `51=Charlie (查理)` |
| **`86`–`90`** | `5` | `Group 5` / `Team 501` (**`KARA`**) | `86=HARA (具荷拉)`, `87=SEUNGYEON (韓勝妍)`, `88=GYURI (朴奎利)`, `89=JIYEONG (姜智英)`, `90=NICOLE (妮可)` |
| **`91`–`95`** | `5` | `Group 2` / `Team 201` (**`WonderGirls`**) | `91=SUNMI`, `92=SOHEE (昭熙)`, `93=YEAUN (譽恩)`, `94=UBIN (瑜斌)`, `95=SUNYE (先藝)` |
| **`96`–`100`** | `5` | `Group 7` / `Team 601` (**`FX` / `f(x)`**) | `96=SULLI`, `97=VICTORIA`, `98=AMBER`, `99=KRYSTAL`, `100=LUNA` |
| **`101`–`112`** | `12` | `Groups 3–4` / `Teams 1–10, 16–25` (**`KBL`**) | `101=LEESANGMIN`, `102=MUNKYEONGEUN`, `103=SEOJANGHUN`, `104=HASEUNGJIN`, `105=BANGSEONGYUN`, `106=KIMSEUNGHYEON`, `107=JOOHEEJUNG`, `108=KIMJOOSUNG`, `109=JEONTAEPUNG`, `110=LEESEUNGJOON`, `111=KIMMINSOO`, `112=HAMJIHOON` |
| **`113`–`118`** | `6` | `Group 8` / `Team 701` (**`MUDO`**) | `113=YOOJAESEOK`, `114=JUNGHYUNGDON`, `115=NOHONGCHUL`, `116=PARKMYUNGSOO`, `117=GIL`, `118=JUNGJUNHA` |
| **`119`–`125`** | `7` | `Group 9` / `Team 801` (**`TARA` / `T-ARA`**) | `119=JIYEON`, `120=HYOMIN`, `121=HWAYOUNG`, `122=EUNJUNG`, `123=QRI`, `124=SOYEON`, `125=BORAM` |
| **`126`–`130`** | `5` | `Team 901` (**`4MINUTE`**) | `126=HYUNA`, `127=JIHYUN`, `128=JIYOON`, `129=SOHYUN`, `130=GAYOON` |
| **`131`–`139`** | `9` | `Team 911` (**`SNSD` / 少女時代**) | `131=YURI`, `132=TIFFANY`, `133=SOOYOUNG`, `134=YOONA`, `135=SEOHYUN`, `136=SUNNY`, `137=TAEYEON`, `138=JESSICA`, `139=HYOYEON` |
| **`140`–`144`** | `5` | `Team 111` (**`EmptyDream`**) | `140=LIUTIANWEI`, `141=ZHAOSIXUAN`, `142=LEER`, `143=MURUI`, `144=LININGFU` |
| **`145`–`148`** | `4` | `Group 15` / `Team 204` (**`WestJourney` / 西遊記**) | `145=SUNWUKONG (孫悟空)`, `146=ZHUBAJIE (豬八戒)`, `147=SHAWUJING (沙悟淨)`, `148=TANGSENG (三藏)` |

#### B. Gameplay & Shop Wire-ID Tables (`text_data.pak` & `title.pak`)

| Table (`text_data.pak`) | Rows | Wire ID Field & Range | Representative `TW 2013-04-16` Wire IDs & Protocol Consumers |
| :--- | :---: | :--- | :--- |
| **`skillshop.txt`** | `141` | `SkillNo`: **`0`–`83`** *(multi-position rows per `SkillNo` + `Kind 1..3`)* | `0=投籃假動作`, `1=後仰跳投`, `2=3分線後仰跳投`, `3=勾射投籃`, `4=空中拉桿投籃` … `80=瞬間後退防守`, `81=終極火鍋`, `82=不撓的封阻`, `83=空中拉桿灌籃`. Sent in `C2S 6113`–`6121` skill-buy requests, `S2C 6114`–`6122` shop result syncs, `S2C 6030` member skill bitmasks (`skillMaskA`–`skillMaskE`, Layer `0x178E`), and `P2P 1026` (SkillTrigger / FreestyleActivate). |
| **`trainingshop.txt`** | `96` | `TrainingNo`: **`0`–`95`** | `0..4=速度訓練 I..V (+1)` … `92=火鍋強化訓練 II (+2/-2)`, `93=火鍋強化訓練 III`, `94..95=籃下投籃強化訓練 I..III`. Sent in `C2S 6131`/`C2S 6133` (the only documented training-shop buy triggers) and `S2C 6130`/`S2C 6132`/`S2C 6135` result syncs — the `C2S 6137` and `S2C 6134`/`6136`/`6138` members of the previously cited band do not exist (`6134` is `C2S`, `6136`/`6138` are unassigned). |
| **`actionslot.txt`** | `87` | `Code`: **`10000001`–`20200016`** (`8`-digit `uint32`) | `10010001..10010003=KARA舞蹈1..3`, `10010024=拍手`, `10010025=雙手亂槍發射`, `10000081=萬聖節舞2`, `10000091=騎馬舞 #1`, `20100101=圖坦卡門 #1`, `20100111=咆嘯 #1`, `20200011..20200016=基本連動示威` (the `6` linked-taunt records that lie beyond the `201xxxxx` cosmetic range). Consumed by the Plaza action/emote UI path; the only documented wire carrier is `C2S 9110` (`emoteOrActionID`, Vol 04 §9110) — the `C2S 6861`–`C2S 6871` and `S2C 6860`–`S2C 6872` band previously cited does not exist (`6860`–`6872` are unassigned in both directions in every wire master). |
| **`coachcardshop.txt`** | `90` | `CardCode`: **`100101`–`400105`** (`6`-digit `uint32`) | `100101..100105=美香子教練卡 Lv.1..5 (灌籃 強化)` … `400101..400105=隨機 教練卡 Lv.1..5`. Sent in `S2C 6803`–`S2C 6828` coach-card bag/shop syncs (`6803`/`6807` are `Coach Card Bag Sync cmdId=0/1`, `6805` a `10-Field Sync`) and `C2S 6800`–`C2S 6830` coach-card shop requests (`6800` `u32,u32,bytes` push, `6826` `button_use_` equip, `6830` `button_back` exit, paired `S2C 6831`). The previously cited `S2C 8490`–`8499` / `C2S 8491`–`8496` do not exist — the `849x` band is a `3D VSLobby Plaza`/`Global Session` band (`8496` `T_MSG_MATCH_058` advisory, `8498` `2-Field Sync`), and `8499` is an unlabelled `In-Game Match` push |
| **`achievereward.txt`** | `18` | `AchievementRewardNo`: **`45`–`62`** | `45=第一得分`, `46=第一籃板`, `47=第一助攻`, `48=第一封阻`, `49=第一抄截` … `58=最佳得分`, `59=最佳妙傳`, `60=重力籃板王`, `61=最強封阻王`, `62=最靈巧抄截王`. |

#### C. Complete `20`-Court `StageIndex` Catalog (`map_text.pak/stage.txt`) & `25` `stage*.pak` Archives

Room/VSLobby packets (`C2S 6040` map cycle ↔ `S2C 6041` Court Map Cycle Sync) transmit `StageIndex` (`1`–`20`), which `map_text.pak/stage.txt` (`372` B, plain `cp950` TSV) maps non-linearly to `stage<NN>.pak` (`StagePakNum`):

| `StageIndex` | `StagePakNum` (`stage*.pak`) | TW Court Name (`StageName`) | `StageIndex` | `StagePakNum` (`stage*.pak`) | TW Court Name (`StageName`) |
| :---: | :---: | :--- | :---: | :---: | :--- |
| **`1`** | `stage01.pak` (`1`) | 高架道路球場 | **`11`** | `stage12.pak` (`12`) | **漁人碼頭** *(TW Tamsui)* |
| **`2`** | `stage53.pak` (`53`) | 大操場 | **`12`** | `stage13.pak` (`13`) | **行天宮** *(TW Taipei)* |
| **`3`** | `stage03.pak` (`3`) | 工業區球場 | **`13`** | `stage14.pak` (`14`) | 維多利亞港 |
| **`4`** | `stage04.pak` (`4`) | 鐵路 | **`14`** | `stage49.pak` (`49`) | **台北夜間球場** *(TW Taipei)* |
| **`5`** | `stage54.pak` (`54`) | 黃金海岸球場 | **`15`** | `stage07.pak` (`7`) | 橫濱球場 |
| **`6`** | `stage06.pak` (`6`) | 游泳池 | **`16`** | `stage44.pak` (`44`) | 南大門球場 |
| **`7`** | `stage10.pak` (`10`) | 灰色地帶 | **`17`** | `stage51.pak` (`51`) | 美國街頭球場 |
| **`8`** | `stage21.pak` (`21`) | 長城腳下 | **`18`** | `stage45.pak` (`45`) | 皇家花園球場 |
| **`9`** | `stage52.pak` (`52`) | **台北夜場** *(TW Taipei)* | **`19`** | `stage56.pak` (`56`) | 夜間大操場 |
| **`10`** | `stage15.pak` (`15`) | **凱達格蘭大道** *(TW Taipei)* | **`20`** | `stage57.pak` (`57`) | Showtime Live Hall |

- **Non-Selectable / Mode-Dedicated Stage Archives (`5` additional `stage*.pak` files = `25` total):** `stage02.pak`, `stage05.pak`, `stage08.pak`, `stage09.pak` (Practice/Tutorial/Event courts; `crowd_info.pak` `stage_general.bml` & `stage_full.bml` place celebrity spectators `SULLI` [`FaceID=96`, `height=169`, `items=2115771/2218021`] and `VICTORIA` [`FaceID=97`] on `stage id="2"` and `stage id="8"`), plus **`stage100.pak` (`37,306,052` B)** — the 3D Street Plaza (`CLogicLayer_VSLobby` / `Layer 62` `CInterfaceLayer_VSLobby`) world geometry containing the O/X Quiz bounding boxes defined in `minigame.pak/oxzoneinfo.bml` (`<oxzone>(2.65,0,-151.37)(22.28,0,-135.94)</oxzone>`, `<gameozone>(12.50,0,-148.70)(19.52,0,-139.17)</gameozone>`, `<gamexzone>(5.66,0,-148.70)(12.50,0,-139.17)</gamexzone>`).

#### D. Mission/Quest (`mission.pak`), Room Macro Animations (`macroanim.pak`), & `CSimulator` Ballistic Polynomials (`simulator.pak`)

- **`mission.pak` (`3` Plain `cp950` TSVs):**
  - `quest_targetmode.txt` (`8` modes): `QTargetMode` `1=比賽`, `2=封阻訓練`, `3=廣場`, `4=新手教學`, `5=比賽訓練`, `6=遊戲大廳`, `7=道具商城`, `8=技能商城`.
  - `quest_targettype.txt` (`80` objective types, `QTargetType` `1`–`608` + `datatype 0..2`): e.g., `1=完成新手教學`, `2..9=新手任務(蓋火鍋..第一時間補籃)` … `212=一週內平均抄截 %.1f 以上` … `608=試著於技能商店購買技能`.
  - `quest_title.txt` (`94` quest titles, `QKey` `1`–`207`): e.g., `1=新手教學`, `2=封阻 練習` … `47=對話` … `207=任務: 一週內`.
- **`macroanim.pak/animname.txt` (`1,848` B, `75` Room/Lobby Animation Mappings):** Maps `(GroupID, SlotIdx)` (`ID = 0` slots `0..4` and `ID = 100..104` slots `0..9`) to skeletal room animation clips (`ROOM_B_H_3_2` .. `ROOM_B_H_5_4`).
- **`simulator.pak` (`shoot.bml` + `shoot_0.bml`–`shoot_32.bml`, `34` `XOR 0xFF` XML Tables):** Deterministic ballistic rim-bounce and swish solver (`CSimulator`) indexed by P2P shot trajectory/sector indices (`P2P 1004`, `1009`, `1019`, `1023`). Each `<success>` or `<fail>` branch specifies `<init><position>x0 y0 z0</position><velocity>vx0 vy0 vz0</velocity></init>`, `<time>`, `<airball>true|false</airball>`, `<fin>` terminal state, and one or more **`10`-float piecewise quadratic `<curve>` segments**:
  ```text
  <curve>t_end  a_x v_x x_0   a_y v_y y_0   a_z v_z z_0</curve>
  ```
  where airborne segments set $a_x = 0, a_y = -4.900000\ (= \tfrac{1}{2}g,\ g = -9.8\text{ m/s}^2), a_z = 0$ so peer clients evaluate $p(t) = a \cdot \Delta t^2 + v \cdot \Delta t + p_0$ identically without floating-point drift.

---

## 7. `libdfp.dll` Differential Binary Delta-Patching SDK

Alongside `JCPatchLib.dll`, the client directory ships **`libdfp.dll`** (`PE32`), a C library implementing **DeltaFile Patch (`DFP`)** binary differential patching so incremental updater packages can patch large `.pak` or `.exe` files in place without re-downloading full archives:

| Ordinal | Exported Symbol | Role in Differential Patch Pipeline |
| :---: | :--- | :--- |
| `0` | `dfApply` | Applies an open `.dfp` delta stream to a target file path on disk. |
| `1` | `dfApplyH` | Applies a `.dfp` delta using open Win32 `HANDLE` descriptors. |
| `2` | `dfApplyN` | Applies a named/indexed file entry from a multi-file `.dfp` patch container. |
| `3` | `dfCloseDfFile` | Releases the `.dfp` handle and internal decompression buffers. |
| `4` | `dfGetDfInfo` | Reads source/target file size, checksum, and header metadata from an open `.dfp` file. |
| `5` | `dfGetErrorName` | Maps numeric `DFP` status codes to human-readable ASCII error strings. |
| `6` | `dfGetExtraData` | Reads optional trailer/custom metadata embedded in the `.dfp` header. |
| `7` | `dfGetExtraDataSize` | Returns byte length of embedded extra metadata. |
| `8` | `dfOpenDfFile` | Opens and validates a `.dfp` differential patch file. |
| `9` | `dfTouch` | Synchronizes output file timestamps (`FILETIME`) after delta reconstruction. |

---

## 8. `CDump`, `S2C 5202` (`type == 26`) Endpoint Update, & `errorreport.dll` Crash-Upload TCP Protocol

`FreeStyleU_DEVM.exe` integrates two complementary crash/diagnostic telemetry pipelines:
1. **`BugTrap` (`BT_InstallSehFilter` @ `0x00A755A0`, `BugTrap.dll` `260,608` B)**: Optional third-party crash dialog/handler initialized with application title **`"FreeStyle_TWN"`** when `BugTrap.dll` is loaded.
2. **Built-in `CDump` (`0x00FD5E80`–`0x00FD8860`, global singleton `dword_12085A0`) + `errorreport.dll` (`40,960` B, `ImageBase = 0x10000000`, export `SendErrorReport` @ `0x10002780`)**:
   - Compiled defaults (`0x00B1C5B0` / `0x00A74F80`, active when `dword_11B69E0` `m_CrashReport_use == 1`): host **`"report.fsonline.com.tw"`**, port **`19001`** (`0x4A39`), app tag **`"FSB_TWN"`**, build version **`4101`** (`0x1005`).
   - **Dynamic Endpoint Override & SEH Installation via `S2C 5202` (`0x1452`, `noticeType == 26`, `26` Bytes @ `0x005F1330`):** When `+0x00 int32 == 26` (`+0x04 int32 popupFlag`, `+0x08 char szErrorReportIP[16]`, `+0x18 uint16 wErrorReportPort`), `sub_5F1330` updates `CInfoSys` (`sub_5A7CB0`) and the crash-report manager (`sub_A750F0` IP, `sub_A75180` port) and installs top-level Win32 exception filter `SetUnhandledExceptionFilter(sub_FD8860)` via `sub_A75060` (`0x00A75060`).
   - Maintains an in-memory diagnostic ring log (`CDump::Log` @ `0x00FD6D50`, e.g., `"Loading GameModeInfo 2: %d\n"`). On unhandled SEH exception (`0x00FD8860`) or explicit dump invocation (`0x00FD5E80`, `0x00FD6490`, `0x00FD7010`), compresses the `.dmp` + log archive via `minizip.dll!?Zip@@YAHPBDHPAPBD@Z` and calls **`errorreport.dll!SendErrorReport` (`0x10002780` → inner `0x100039A0`)**, opening an **unencrypted Lurker TCP socket** (`[uint32 0, uint16 opcode, uint16 payloadLen]`, `0x100010E0`).

### 8.1 `errorreport.dll` TCP Wire State Machine (`10001`–`24003`, Verified via `objdump -d`)

- **Dynamic Chunk Calculation (`0x10003564` & `0x100017FB`):** Queries `getsockopt(sock, SOL_SOCKET, SO_SNDBUF, ...)` (capped at `16,384` B / `0x4000` at `0x100017FB`) and subtracts `0x10C` (`268` B framing/header reserve), yielding `maxChunkBytes = min(SO_SNDBUF, 16384) - 0x10C` (**`16,116` B / `0x3EF4`** at `16 KB` `SO_SNDBUF`).
- **Worker Thread & Poll Timeout (`0x100038B0` & `0x100037A0`):** Background worker thread (`0x100038B0`) polls `S2C` packets (`0x10003720` switch) with an **`8.0f`-second** inactivity timeout (`float 8.0` @ `.rdata` `0x10005BF8`), logging results to `./error_report.log`.

```text
Client (errorreport.dll!SendErrorReport @ 0x10002780)    Crash / Error Report TCP Server (default :19001)
-----------------------------------------------------    ------------------------------------------------
 1. TCP Connect (0x100010E0) & Protocol Version Handshake:
    ERR C2S 10001 (0x2711, 4 B: [int32(108)]) ----------> Validate protocol version 108 (0x6C)
                                              <---------- ERR S2C 10004 (0x2714, 0 B) Slot ready

 2. Send Crash Metadata & Total Chunk Count (0x10002D40):
    ERR C2S 24000 (0x5DC0) -----------------------------> [str appTag("FSB_TWN"), int32 build(4101),
                                                           int32 mode, str userId, str descSysInfo,
                                                           int32 totalChunks]

 3. Server-Driven Pull Loop (S2C 24001 requests chunkIdx -> C2S 24002 sends chunk or EOF):
    loop for chunkIdx = 0 .. totalChunks:
                                              <---------- ERR S2C 24001 (0x5DC1, 4 B: [int32 chunkIdx])
      if chunkIdx < totalChunks:
        ERR C2S 24002 (0x5DC2, [int32(0), chunkIdx, ----> Write slice (len <= SO_SNDBUF - 0x10C = 16,116 B)
                                chunkLen, data[len]])
      else (chunkIdx >= totalChunks):
        ERR C2S 24002 (0x5DC2, 8 B: [int32(1), ---------> Commit EOF (totalChunks)
                                     int32(totalChunks)])

 4. Final Result & Disconnect (0x10003740 -> 0x10003690):
                                              <---------- ERR S2C 24003 (0x5DC3, 4 B: [int32 resultCode])
    (resultCode == 0 -> "Report Success"; else "Report Fail [ErrorCode : %d]" in ./error_report.log)
```

| Opcode | Hex | Dir | Exact Wire Payload Layout | `errorreport.dll` VA | Role & Behavior |
| :---: | :---: | :---: | :--- | :--- | :--- |
| **`10001`** | `0x2711` | **C2S** | `4` B: `[int32 protocolVer = 108]` (`0x0000006C`) | `0x10002BD0` | Initial crash-report version handshake sent immediately after `connect()`. |
| **`10004`** | `0x2714` | **S2C** | `0` B (Empty header-only signal) | `0x10003720` (`0x10003778`) | Server slot-ready grant; immediately triggers `C2S 24000` (`0x10002D40`). |
| **`24000`** | `0x5DC0` | **C2S** | `[LPSTR appTag, int32 buildVer, int32 mode, LPSTR userId, LPSTR descAndSysInfo, int32 totalChunks]` *(length-prefixed strings via `CPacketComposer`)* | `0x10002D40` | Transmits `"FSB_TWN"`, `4101`, crash mode, account ID, CPU/GPU/OS summary, and `totalChunks = ceil(zipBytes / maxChunkBytes)`. |
| **`24001`** | `0x5DC1` | **S2C** | `4` B: `[int32 requestedChunkIdx]` | `0x10003720` (`0x10003755`) | Server pull request for `requestedChunkIdx`; immediately invokes `0x10002FD0` (`C2S 24002`). |
| **`24002`** | `0x5DC2` | **C2S** | • **Data (`idx < totalChunks`):** `12 + len` B `[int32(0), int32 idx, int32 len, uint8 data[len]]` (`len <= 16,116`)<br>• **EOF (`idx >= totalChunks`):** `8` B `[int32(1), int32 totalChunks]` | `0x10002FD0` | Streams the requested `.zip` slice (`flag = 0`) or signals end-of-transfer (`flag = 1`) once `requestedChunkIdx >= totalChunks`. |
| **`24003`** | `0x5DC3` | **S2C** | `4` B: `[int32 resultCode]` | `0x10003720` (`0x10003740` → `0x10003690`) | Final server commit status (`0` logs `"Report Success"`, non-zero logs `"Report Fail [ErrorCode : %d]"` to `./error_report.log`) and closes the socket. |

---

## 9. In-Game Dynamic Advertising (`IGA`) HTTP/XML Protocol (`CADManager` and `CTricodClient` v2.5)

Because `dword_11B67F8` (`m_bIsAdvertisementEnabled == 1`) is compiled as `1` in `0x00AE8E10`, `FreeStyleU_DEVM.exe` embeds **`Tricod Client SDK v2.5` (`IGAWorks` / MadCow Korea)** (`CTricodClient`, region begins at entry `0x00CBA010`; no end bound verified) orchestrated by **`CADManager`** (`unk_11B5358`, `sub_9F17A0` @ `0x009F17A0`). This forms the client's **6th distinct network protocol** (*dormant at runtime in `TW 2013-04-16` because `sub_5B86D0()` reads `*(int32*)(CInfoSys + 6012)`, which has `0` writers in TW and always returns `0`, failing the `regionCode == 1 || regionCode == 3` gate in `sub_9F3D30` @ `0x009F3D30`*).

### 9.1 Bootstrap Configuration (`0x01191100` → `sub_CBF950` @ `0x00CBF950`) & `.bml` Map Binding

`CTricodClient` (`0x20238`-byte state object allocated in `0x00CBA010` → `sub_CBA710`) initializes its `28`-byte bootstrap descriptor from `.data` at `0x01191100`:

| `.data` VA | Offset | Type | Compiled TW Value | Meaning |
| :--- | :---: | :--- | :--- | :--- |
| `0x01191100` | `+0x00` | `uint32` | `250` (`0x000000FA`) | `VERSION` (`"250"` = Tricod SDK v2.50) |
| `0x01191104` | `+0x04` | `uint32` | `1` | SDK diagnostic log level |
| `0x01191108` | `+0x08` | `uint32` | `2000` (`0x07D0`) | Login HTTP timeout (`ms`) |
| `0x0119110C` | `+0x0C` | `uint32` | `3000` (`0x0BB8`) | Schedule / Impression HTTP timeout (`ms`) |
| `0x01191110` | `+0x10` | `char*` | `"worker.igaworks.com"` (`0x010C5D4C`) | Bootstrap HTTP host (`lpszServerName`) |
| `0x01191114` | `+0x14` | `char*` | `"IGAWebServer2.5/request_response.aspx"` (`0x010C5D60`) | Bootstrap HTTP endpoint (`lpszObjectName`) |
| `0x01191118` | `+0x18` | `uint32` | `80` (`0x50`) | Bootstrap TCP port (`INTERNET_PORT`) |

Upon Auth `S2C 1004` (`sub_72AF20` @ `0x0072AF20`), the client populates `CADManager` via `sub_9F3D30(mgr, regionCode, ukeyA, age, gender, ukeyB)` (active when `regionCode == 1 || regionCode == 3`) and calls `sub_9F1E60(mgr, *(uint8*)(CInfoSys + 6706))`:
- Loads `ad.pak` (`ad`) → `ui_advertisement.bml` (live, `*(CInfoSys + 6706) == 0`) or `ui_advertisement_test.bml` (test, `== 1`).
- `sub_9F2540` (`0x009F2540`) & `sub_9F2C20` parse `<ad>` child tags: `<mediaid>` (`MEDIA_KEY` stored at `mgr + 184`), `<setresourcepath>`, `<resource>`, and `<mapinfo>` (`./mapname`, `./mapid`, `./subspacesum`, `./creativesum`, `./spaceid`, `./subspace`), mapping 3D court textures (`0x00BAA300`) to Tricod ad `spaceId` slots.

### 9.2 `AsyncHttpRequester` Framing & `SIGN_KEY` MD5 MAC Algorithm (`0x00CBC120`)

All metadata transactions use asynchronous `WinInet` (`InternetOpenA` with `INTERNET_FLAG_ASYNC`, `0x20000`-byte = `128 KB` response buffer @ `0x00CC6C60` / `0x00CCB800`):
- **HTTP Request Line & Header:** `POST /<objectPath> HTTP/1.0` with `Content-Type:application/x-www-form-urlencoded,*/*`.
- **Common Form Parameters (`sub_CBAC10` @ `0x00CBAC10`):**
  - `STATUS`: Transaction opcode (`5`, `4`, `6`, or `2`).
  - `MEDIA_KEY`: Integer `<mediaid>` from `ui_advertisement.bml` (`*(mgr + 184)`).
  - `UKEY_A`: User/account identifier string (`mgr + 20`).
  - `UKEY_B`: Secondary session/channel integer (`0` default).
  - `AGE`: Player age (`uint8` → `%d`).
  - `GENDER`: Player gender code (`uint8` → `%d`).
  - `VERSION`: `"250"`.
  - `ETC_CODE`: `"000"`.
  - `SEND_TIME`: `17`-digit local timestamp `YYYYMMDDHHMMSSmmm` (`sprintf("%.4d%.2d%.2d%.2d%.2d%.2d%.3d")`, parsed via `_atoi64`).
  - **`SIGN_KEY` (`sub_CBC120` @ `0x00CBC120` → `sub_CC6D10` → `sub_CC6E00`):** `32`-character **UPPERCASE hexadecimal MD5** (`"%02X"`) computed over the exact ASCII preimage:
    ```text
    preimage = sprintf("2mad%s%d%I64dw0cdam", UKEY_A, MEDIA_KEY, SEND_TIME_int64 - (int64)MEDIA_KEY * (int64)AGE)
    SIGN_KEY = UPPERHEX(MD5(preimage))
    ```
    *(Note the hardcoded MadCow salts `"2mad"` prefix and reversed `"madc0w"` suffix `"w0cdam"`!)*

### 9.3 `STATUS` Opcodes, `IMP_DATA` Grammar, `<tricod_response>` XML, & Creative Downloads

| `STATUS` | SDK Function & VA | Request Extra Fields | Response `<tricod_response>` Elements & Client Action |
| :---: | :--- | :--- | :--- |
| **`5`** | `Login` (`sub_CBAA90` @ `0x00CBAA90`, `52`-byte `STricodLoginInit` `*a2 == 52`) | Common params only | Parses `<result>`/`<errorcode>` (`0x00CC2C20`) and `<server sendinterval="N">host:port/path</server>` (`0x00CC22C0`), redirecting future requests to the assigned worker endpoint. |
| **`4`** | `Request_Schedule` (`sub_CBADD0` @ `0x00CBADD0`, empty impression queue) | Common params only | Parses `<spaces sid="..." schedule_key="..." ckey="..." impduration="..." type="..." sizex="..." sizey="..."/>` and creative child attributes (`fname`, `uri`, `size`, `md5`) (`0x00CC2400`). |
| **`6`** | `Request_Schedule` + `Notify_Impression` (`sub_CBADD0` @ `0x00CBADD0`) | Common params + `IMP_DATA` | Atomically flushes queued ad impressions while fetching the next schedule. |
| **`2`** | `Notify_Impression` (`sub_CBB410` @ `0x00CBB410`, triggered by `SEND_SAVEDATA_SERVER` cmd `11`/`12`) | Common params + `IMP_DATA` | Flushes accumulated court ad exposure timers on match exit (`0x0068E7D0`), `Alt+F4` (`WM_SYSKEYDOWN` `VK_F4`), or `WM_DESTROY` (`0x00B1D1A0`). |

- **`IMP_DATA` Serialization Grammar (`0x00CBB0D0`–`0x00CBB240`):**
  - Static texture exposure: `impressionType=static:campaign=%d:time=%d:space=%d`
  - Dynamic stream start: `impressionType=dynamaic:mode=start:campaign=%d:space=%d` *(exact SDK spelling `"dynamaic"`)*
  - Dynamic stream end: `impressionType=dynamaic:mode=end:campaign=%d:space=%d:impressionTime=%d`
- **Creative Texture Download (`sub_CBB670` @ `0x00CBB670` / `sub_CBBA50`):** Issues `HTTP/1.0 GET <creative_uri>?aaa=<ckey>` (`?aaa=%s` / `?aaa=%d`), verifies `size` and lowercase `md5` (`"%02x"`), and writes the cached texture to `.\s<sid>_c<ckey>` (`"s%d_c%d"`) for D3D8 billboard substitution (`0x00BAA300`).

---

## 10. `HackShield.hsb` (`11,368` Bytes) Anti-Cheat Signature Container and `HSUpdate.exe`

The root workspace file **`HackShield.hsb` (`11,368` bytes)** is the AhnLab **`HSBGen`** server/client signature database consumed by `AntiCpXSvr.dll` to synthesize `S2C 6381` (`AHNHS_TRANS_BUFFER`) live memory/file challenges and validate `C2S 6382` responses:

### 10.1 Binary Header & `5`-Entry Section Directory (`+0x00..+0x69`)

| Offset | Size | Type | Value in `TW 2013-04-16` `HackShield.hsb` | Description |
| :--- | :---: | :--- | :--- | :--- |
| `+0x00` | `4` B | `uint32` | `0x000F7045` (`45 70 0F 00`) | `.hsb` container magic signature |
| `+0x04` | `16` B | `uint8[16]` | `47 D6 17 BD C9 EA C1 4F A9 FC 6F AA 87 5F E3 94` | Container integrity MD5/MAC |
| `+0x14` | `4` B | `uint32` | `0x00000000` | Container flags |
| `+0x18` | `2` B | `uint16` | `5` (`0x0005`) | Section directory entry count |
| `+0x1A` | `80` B | `SHsbSec[5]` | `5 × 16` B (`[char name[8], uint32 offset, uint32 size]`) | Section table (`+0x1A..+0x69`) |

| Entry | `name[8]` | `offset` | `size` | Exact Decoded Payload Layout |
| :---: | :--- | :---: | :---: | :--- |
| **`[0]`** | `"TOOLINFO"` | `0x0000006A` | `38` B | ASCII generator stamp: `"HSBGen.exe:1.0.5.8\|HSBGen.dll:1.0.11.0"`. |
| **`[1]`** | `"SVRCONF"` | `0x00000090` | `16` B | `00 51 00 03 01 00 11 18 18 10 00 03 02 03 05 03` (`AntiCpXSvr` policy flags & check intervals). |
| **`[2]`** | `"MEMCRC"` | `0x000000A0` | `8,808` B | **`20`-byte header** (`[uint32 ver=0x0A28, uint32 imageBase=0x00400000, uint32 regionCount=1, uint32 textRVA=0x00001000, uint32 textVirtualSize=0x008937A5]`) + **`2,197 × uint32` (`8,788` B)** per-`4 KB` `.text` page CRC table (`ceil(0x008937A5 / 0x1000) + 1 = 2,197` words; `20 + 8,788 = 8,808` B exact). *(Note: `0x008937A5` targets packed retail `FreeStyle.exe`, whereas `FreeStyleU_DEVM.exe` has unpacked `.text` size `0x00C6C000`.)* |
| **`[3]`** | `"FILEHASH"` | `0x00002308` | `2,400` B | **`100 × 24`-byte** (`2,400` B exact) allowed PE/module hash records: `[uint32 buildOrModuleId, uint32 fileByteLength, uint8 digest[16]]` (e.g. Record `0`: `id=0x002DA489`, `size=1,085,376` B; Record `1`: `id=0x002ED2A8`, `size=1,008,064` B). |
| **`[4]`** | `""` (`\0`) | `0x00000000` | `0` B | Null-terminator sentinel entry (`0x2308 + 2,400 = 0x2C68 = 11,368` B EOF). |

In addition, `FreeStyleU_DEVM.exe` statically links AhnLab's **`HSUpdate` bootstrapper (`[AHNHSUPDA]` / `[AHNHSUPDW]`, region beginning at entry `0x00CCD018`)**, which invokes `HackShield\HSUpdate.exe` (or `env\HSUpdate.env`) via `sub_5C87D0` (`0x005C87D0`, `GameCode = 1017`) with an event synchronization handle prior to `_AhnHS_InitializeA` (`0x005A4F80`; note `0x005A4BE0` is unreferenced dead code).

> **Note on how these strings exist (verified Pass 57).** `[AHNHSUPDA]`, `[AHNHSUPDW]`, `HSUpdate.exe`, `Software\AhnLab\Autoup\TemporarySettings`, `AlwaysShowRebootMsg` and the AhnLab diagnostic formats are **not present as contiguous bytes anywhere in the file**. They are assembled at run time by consecutive `movb $imm8,disp(%ebp)` instructions — one byte per instruction, into adjacent stack slots — then passed to a formatter. Thirteen such literals live in `sub_CCD686` alone.
>
> This has a practical consequence for anyone auditing this binary: **`grep`bing the executable, or scanning any section, will report these strings as absent even though they are compiled in.** Only an instruction-level search for immediate-byte runs finds them. Strings that *are* stored normally — the `24`-char license key at file offset `13123928`, `203.73.22.88` at `13123956`, `A187FC0631150D53` at `13140524` — are found by a plain byte scan, so a failed byte scan is not evidence of absence. See `AUDIT-inventory.md` §3.2.


### 10.2 `HackShield/HSUpdate.env` (`348` B) — **Fully Decrypted** AhnLab Update Journal

`HackShield/HSUpdate.env` (shadow copy probed as `\hshield\hsupdate.env`) is **not** an INI/XML file despite the extension, and — contrary to every earlier pass in this document — it is **not** opaque. Its container is `10` B header + `[u32 len][len payload]` records + a `[tag][records]` trailer, and both the cipher and its inverse are now fully recovered from the reader's own code. The decrypted contents are ordinary `cp949`/ASCII configuration text.

**The reader is not `HSUpdate.exe`.** `HSUpdate.exe` contains no `.env` string at all; the string `HSUpdate.env` (`0x10014140`) is referenced exactly once, from `HSInst.dll` `sub_100044D5` inside the dialog-proc path. The file is opened by **`sub_10003FF0` (`0x10003FF0`)**, which is the authoritative parser — every structural claim below is taken from it.

**Fixed header (`+0x000..+0x00A`, `10` B):**

| Offset | Size | Type | Value (`TW 2013-04-16`) | Meaning |
| :--- | :---: | :--- | :--- | :--- |
| `+0x000` | `2` B | `char[2]` | `55 45` (`"UE"`) | Magic, verified byte-wise at `0x10040B8`/`0x10040C2` |
| `+0x002` | `4` B | `uint32` LE | `0xFA48E60C` | `v1` — cipher parameter |
| `+0x006` | `4` B | `uint32` LE | `0xB2AEEA04` | `v2` — cipher parameter |

**The cipher (from `sub_10003640` `0x10003640`).** The parser reads `4` B into `v1` and `4` B into `v2`, then at `0x1004124`–`0x1004145` computes

```
key32 = v1 ^ ((v1 ^ v2) & 0xFF)          ; 0x100412A xor, 0x100412F and $0xff, 0x1004143 xor
```

For a record of `len` bytes it starts a `u32` seed at `len` (`0x1004190` pushes the running `u32`; `0x10041B3` seeds it) and then applies, per byte `i` (`0x10036F6`–`0x1003721`):

```
out[i] = in[i] ^ key32[i & 3] ^ (seed & 0xFF)
seed  += in[i]                            ; accumulates *ciphertext*, not plaintext
```

Two properties make this trivially invertible: the seed depends only on already-seen ciphertext bytes, and the per-byte key depends only on `i & 3`. Hence `out[i] ^ key32[i & 3]` is a pure function of position, which is exactly the "stateless per-byte, position-keyed" behaviour proven empirically in the previous pass. The inverse used to re-encrypt is `c = p ^ key32[i & 3] ^ (seed & 0xFF)`, `seed += c`.

For this file: `v1 = 0xFA48E60C`, `v2 = 0xB2AEEA04`, so **`key32 = 0xFA48E604`** — i.e. the key bytes are `04 E6 48 FA`. This is why `payload[4:8]` was constant `E6 6E 5E 4E` and `payload[3]` constant `4E` across records: the plaintext there is spaces (`0x20`), zero (`0x00`) and `=` (`0x3D`), and the low bytes of the seed at those offsets are invariant because the plaintext prefix is invariant.

**Record stream (`+0x00A..+0x12B`, `12` records).** Each record is `uint32 len` + `len` ciphertext bytes, decrypted with the seed initialised to `len`. Every value below is a **plaintext** string:

| `#` | Offset | `len` | Plaintext |
| :---: | :--- | :---: | :--- |
| `0` | `0x00A` | `6` | `131073` |
| `1` | `0x014` | `5` | `65536` |
| `2` | `0x01D` | `1` | `1` |
| `3` | `0x022` | `1` | `1` |
| `4` | `0x027` | `23` | `00000000_PROTOCOL    =1` |
| `5` | `0x042` | `23` | `00000000_AHNPRODUCTID=9` |
| `6` | `0x05D` | `56` | `00000000_ADDRESS     =hsupdate.fsonline.com.tw/hsupdate/` |
| `7` | `0x099` | `35` | `00000000_SERVER      =FS2008_Taiwan` |
| `8` | `0x0C0` | `24` | `00000000_PORT        =80` |
| `9` | `0x0DC` | `22` | `00000000_FTPUSERID   =` |
| `10` | `0x0F6` | `22` | `00000000_FTPUSERPASS =` |
| `11` | `0x110` | `23` | `00000000_SKIPUPDATE  =1` |

Records `4..11` are a `key=value` block with a shared `8`-digit zero prefix and space-padded keys — a normal INI section body. `ADDRESS` is the **live TW HackShield update endpoint** `hsupdate.fsonline.com.tw/hsupdate/` on `PORT=80`; `AHNPRODUCTID=9` and `PROTOCOL=1` are the AhnLab product/protocol selectors, and `SKIPUPDATE=1` tells `HSUpdate.exe` to skip the self-update on this build. `FTPUSERID`/`FTPUSERPASS` are present but empty.

**Trailer (`+0x12B..+0x15C`, `49` B).** Two literal untagged tokens delimit two more record groups: `48 4D` (`"HM"`) at `+0x12B` and `49 50` (`"IP"`) at `+0x150`. Each following record is again `[u32 len][ciphertext]` with the seed set to `len`:

| Group | Offset | `len` | Plaintext | Meaning |
| :--- | :--- | :---: | :--- | :--- |
| `HM` | `0x12D` | `10` | `-884402600` | Build identifier |
| `HM` | `0x13B` | `4` | `7999` | Product version |
| `HM` | `0x143` | `4` | `1017` | **`GameCode`** (`0x03F9`) — matches the `GameCode = 1017` passed to `_AhnHS_InitializeA` |
| `HM` | `0x14B` | `1` | `0` | Flag (HackShield disabled in this dump) |
| `IP` | `0x152` | `1` | `5` | Primary site slot |
| `IP` | `0x157` | `1` | `0` | Fallback site slot |

The `HM` group is the HackShield manifest `(buildId, version, gameCode, flag)` and the `IP` group is the `(primary, fallback)` site selector. The slot pair was also read back independently by `HSInst.dll` at `0x100044FC`–`0x10004516`, which clamps the first value to `1..5` before storing it at `0x100140E0`.

**Round-trip verified.** Re-encrypting all `12` records plus the `6` trailer records with the recovered inverse reproduces the original file **byte-for-byte (`348/348`)**, so the journal can now be both read and authored. Two framing chains are exact: records end at `+0x12B` (`299`) and the trailer consumes the remaining `49` B with no slack.

**Why earlier passes failed.** The previous analysis treated the payload as a whole-file blob and swept XOR/rotate/nibble/UTF-16 space, which cannot work because the keystream depends on the running ciphertext sum. It also recorded a "`60.9 %` printable single-byte-XOR" score that was an artefact of mapping the `54` zero bytes to `}`. Both the cipher and this correction are now in the binary, so no further cipher search is warranted: `key32` is derived from `v1`/`v2` in the header, and any other `HSUpdate.env` variant will decrypt with the same three-line rule.

**Emulator consequence.** `HSUpdate.exe` (`179,712` B, imports no `WININET`/`WS2_32`) is a progress-only stub; because `SKIPUPDATE=1`, the client never contacts `hsupdate.fsonline.com.tw` during the `mtx_hsupdate` bootstrap. Emulators should ship this file verbatim, and may now also synthesise one by writing the `key32` header and re-encrypting. A truncated or zero-length journal aborts the `mtx_hsupdate` bootstrap and leaves `HSSERVERINTERLOCK` retrying instead of failing fast.

### 10.3 Complete `HackShield/` Update-Stack Binary Inventory & String Map

The game links the AhnLab update stack in **two generations**: the legacy static one compiled into `FreeStyleU_DEVM.exe` (`[AHNHSUPDA]`/`[AHNHSUPDW]`, region beginning at entry `0x00CCD018`) and the **on-disk `HackShield/` + `HackShield/Update/` tree** actually shipped with `TW 2013-04-16`. The *update stack itself* — `HackShield/*.{dll,exe}` (`14`) plus `HackShield/Update/*.{dll,exe}` (`4`) — is **`18` PE32 modules totalling `3,220,084` B**, which is exactly the sum of the `18` per-file rows below. It is **not** the whole tree: `HackShield/asc/` adds `16` more PE32 modules (`1,106,248` B: the `asc_*`/`fse_*`/`gfs_*` memory-scanner plugins) and `6` `*.scd` signature databases (`2,408,383` B, §10.3.5), so the `HackShield/` subtree is **`34` PE32 modules / `4,326,332` B** and `85` files / `15,288,664` B in total. *(Pass 137: this sentence previously said the tree was `18` modules totalling `3,238,152` B — a number no subset of the tree sums to, `18,068` B above the `18` rows it counted, while the `16` `asc/` modules were never mentioned.)*

| Module | Bytes | MD5 | Role / Distinguishing Strings |
| :--- | ---: | :--- | :--- |
| `HackShield/ehsvc.dll` | `196,608` | `7577b7e32d1836b6760885f45395e857` | **`EhSvc` interlock service** consumed by `_AhnHS_InitializeA` (`0x005A4F80`). Probes `hshield\hsupdate.env` (offset `0x20551`). |
| `HackShield/HSInst.dll` | `208,216` | `5317592df2c9dca9848ac750b282b76b` | **The `.env` reader**: literal `"HSUpdate.env"` at `0x14140`; PDB `T:\AhnLab\Product\HackShield\Messiah\Trunk\Src\Update\HSINST\Release\HSInst.pdb` (build label `Messiah`). |
| `HackShield/AhnUpCtl.dll` | `166,632` | `ac9fcf6413bb1c121b28012ea125c10f` | **14 exports** (`AhnUpCtl_GetInfo`, `…GetInfo2`, `…GetInstalledPdList`, `…GetInstalledPdCount`, `…GetInstalledAndNeighborsPdList`, `…GetMainFile`, `…GetPPAuthInfo`, `…GetPd`, `…GetPdList`, `…GetSection`, `…GetSubPdList`, `…GetTList`, `…GetText`, `…GetType`). Contains the **AhnLab product-name registry map**: `HSUpdate.exe` → product `HackShield For Game Service`; plus `ASyncUpdate.exe` (`V3PPC1`), `XUpdate.exe` (`XUpdate`/`MyKeyDefense`), `MUpdate2.exe`, `SUpdate.exe` (`SUpdate5`), `MUpdate.cfg`, `MFAgent.exe` (`MyAntivirus`). |
| `HackShield/Update/ahnupctl.dll` | `166,632` | `ac9fcf6413bb1c121b28012ea125c10f` | **Byte-identical copy** of `HackShield/AhnUpCtl.dll` (same MD5) — the updater keeps a working copy under `Update/`. |
| `HackShield/AhnUpGS.dll` | `183,648` | `0611ecc4fe23d2967580cc80459d33f3` | **HTTP patch-URL engine**: exports `AhnUp_GetPatchURL`, `AhnUp_SetPatchURL`, `AhnUp_SetDefaultPatchURL`, `AhnUp_ClearPatchURL`; WinINet `HttpOpenRequestA`/`HttpSendRequestA`/`HttpQueryInfoA`/`InternetCrackUrlA`/`InternetCanonicalizeUrlA` + `URLDownloadToFileA` (urlmon); UA `HttpApp/1.0`; temp file `hsupdate.ex-`; log `supdate.log`; `AhnlabSecretKey`. |
| `HackShield/HSUpdate.exe` | `179,712` | `c7d13e72cfc78dfc3db71a3b819025fa` | Update bootstrapper (§10.4): `mtx_hsupdate`, `Global\EF81BA4B-4163-44f5-90E2-F05C1E49C12D`, class `hsupdate_class`, `Version 2.0 (hs version 5.7.6.502)`. |
| `HackShield/Update/autoup.exe` | `256,112` | `f38dfd2c5111bbbbe073f2579f19ed29` | **Legacy (2011-08-04) updater**, imports only `AhnUpCtl_GetInfo` from `AhnUpCtl.dll`; spawns `EndeSvc.exe`; no WinINet — all HTTP goes through `AhnUpGS`. |
| `HackShield/3n.mhe` | `486,091` | — | Encrypted HackShield module archive (`.mhe`) — server-side `MEMCRC`/`FILEHASH` source. |
| `HackShield/v3hunt.dll` | `142,048` | `81d15f4d059dfcf61feee9de5c2296f7` | Memory-scan engine (`v3` = V3 product line; `Hunt` = signature hunt). |
| `HackShield/v3warpds.v3d` / `v3warpns.v3d` | `48,808` / `70,911` | — | `.v3d` encrypted signature/pattern databases (desktop/service variants). |
| `HackShield/v3pro32s.dll` / `Update/v3bz32.dll` / `Bz32Ex.dll` | `88,800` / `88,824` / `88,808` | `3a8d7c37…` / `879c70dc…` / `dab96d25…` | V3 process/BZIP module set. |
| `HackShield/V3INetGS.dll` / `AspINet.dll` | `43,712` / `37,012` | `c42847fc…` / `ee2de1cd…` | Game-service (`GS`) network shims. |
| `HackShield/Update/ahni2.dll` | `80,584` | `ab66ed78dfb5f9d798df02944040372e` | Installer helper #2 (`AhnI2`). |
| `HackShield/hslogmgr.exe` | `113,344` | `ceb6c2c0d5601691d9f8d45c89c2bf77` | Log/report uploader: `www.ahnlab.com`, `www.ahnlab.co.jp`, `global.ahnlab.com`, `…/ahn_report.asp`, `…/securitycenter/vir`. |
| `HackShield/ahnrpt.exe` | `1,131,776` | `aaee15f57808d1bd42159d573768d54d` | Large report packer (MFC) driven by `ahnrpt.ini`. |
| `HackShield/mspatcha.dll` / `psapi.dll` | `27,136` / `20,480` | `c9a12496…` / `29d44581…` | Microsoft redistributables (`mspatcha` = binary-delta apply, `psapi` = process enumeration shim). |

#### 10.3.1 Non-PE State Files in `HackShield/`

| File | Bytes | Encoding | Exact Content |
| :--- | ---: | :--- | :--- |
| `bldinfo.ini` | `75` | ASCII INI | `[Build]` `BuildNumber=4.3.30.0` · `State=1` · `Registry=1` · `WindowTitle=0` · `UpdateFlag=1` |
| `hshield.dat` | `160` | **Opaque binary** | `dc 07 09 00 00 00 0d 00 0b 00 11 00 04 00 5d 01` then `144` high-entropy bytes. Header decodes as `uint16` LE: `2012` (`0x07DC`) · `9` · `0` · `13` · `11` · `17` · `4` · `349` (`0x015D`) — consistent with a `(year=2012, …)` build/session stamp followed by an encrypted blob. Not length-prefixed records. |
| `ahnrpt.ini` | `267` | ASCII INI | `[Info]` `SupporterEMail=hs_log@ahnlab.com` (empty `UserName/UserEMail/UserCompany/UserTel/Comment/MailSubject`); `[UserSuspiciousFiles] 00..` empty; `[Attach] 00..` empty; `[Manual]` `SupporterName=HackShield Customer Support`, `SupporterEMail=Customer@ahnlab.com` |
| `Update/user.dat` | `240` | **Opaque binary** | `7d ca f7 fc 91 87 62 33 …` — `240` high-entropy bytes, **no** ASCII or length framing; a per-install updater state token (regenerated, not protocol-relevant). |
| `Update/supdate.log` | `613,860` | **Opaque / encrypted log** | `AhnUpGS`'s `supdate.log`; body is a uniform high-entropy stream with a repeating `8`-byte record prefix `_ <Y $ T …` and a constant `15`-byte run visible near `+0x0F`. Written by the encrypted logger, not by `printf` — do **not** expect plaintext `[INFO]` lines. |
| `Update/patch/`, `Update/win/` | `5,152,838` / `2,180,351` (`9` / `27` files) | **bzip2** staged files | Staging trees for `Fullfileinfo.patch`-style downloads — **not empty** (corrected Pass 128: an earlier revision wrongly described this staging as empty). `patch/39/` holds `9` files, `8` of which are bzip2 streams (`BZh91AY&SY…`) with the last character of the extension replaced by `-`; `win/` holds `27` more. Decompressing **all `35` staged members** (`8` under `patch/39/`, `27` under `win/`) and resolving each against its installed copy is a test `hs-staging-check.py` and `hackshield-tree-check.py` both run on every invocation. **`30` inflate byte-identical, `2` differ only by line endings, and `3` are genuinely different** — *(Pass 137: this paragraph previously said `ehsvc.dl-` was "the **only** file that does not match". It was not: `3n.mh-` and one of the two `v3pro32s.dl-` copies do not match either. The old count also silently treated the `6` `.sc-` signature databases as non-payloads when they are ordinary bzip2 members.)*

* **Byte-identical (`30`)** — `patch/39/`: `ahnrpt.ex-`, `hshield.da-`, `hslogmgr.ex-`, `psapi.dl-`; `win/`: all `16` members of `e/b/b_echo_sl/` (`asc_*`/`fse_*`/`gfs_*`), all `6` of `e/b/b_sign_hs/` (`0asc.sc-` → `0asc.scd`, `0sccure.sc-`, `0sgame.sc-`, `0spe3f.sc-`, `moduler.sc-`, `option.sc-`), `e/b/v3_echo_hs/v3pro32s.dl-`, `e/hs_heuristic/3n.mh-`, and `e/v3/sign_hs/v3warpds.v3-` / `v3warpns.v3-`. So the `win/` tree is where `HackShield/asc/` comes from, and it is uniformly applied.
* **CRLF-only differences (`2`)** — `patch/39/ahnrpt.in-` (`287` → `267` B) and `patch/39/bldinfo.in-` (`81` → `75` B) inflate to the installed `ahnrpt.ini` / `bldinfo.ini` verbatim **after** `\r\n` → `\n`; the installer re-wrote them with DOS line endings.
* **Genuinely different (`3`)** — `patch/39/ehsvc.dl-` inflates to `3,917,520` B of the genuine `EHSvc.dll` while the installed `ehsvc.dll` is `196,608` B (§10.3.4); `patch/39/3n.mh-` inflates to `112,828` B against an installed `3n.mhe` of `486,091` B (an older module revision); and `win/e/v3/echo_sl/v3pro32s.dl-` inflates to `131,153` B against the installed `v3pro32s.dll` `88,800` B — the *same* DLL also ships byte-identical under `win/e/b/v3_echo_hs/`, so two revisions are staged and the installed one is the second.
* **One non-bzip2 member** — `patch/39/ahn.ui` (`1,131` B, `[UPD…` header) is a UI resource, not a module, and has no installed counterpart.

The `patch/39` marker is therefore **not** a uniform "already applied" stamp — it holds the `4`-of-`8` set that matches, the `2` line-ending rewrites and the 3 stragglers including the bypassed `ehsvc` — while `win/` is uniformly applied. `ahn.ui` is the one `patch/39/` member that is not bzip2 (plain `1,131` B). |

#### 10.3.2 `HSUpdate.exe` — Verified Call Graph & GUI Surface

Disassembly of `HSUpdate.exe` (`179,712` B, `ImageBase 0x00400000`, `.text` ≈ `0x1000`–`0x4A00`) shows the process is a **thin Win32 progress dialog** with no crypto and no sockets:

| Element | Value |
| :--- | :--- |
| Imports (`objdump -p`) | `KERNEL32` (`CreateMutexA`, `CreateEventA`, `SetEvent`, `ResetEvent`, `CloseHandle`, `SleepConditionVariableCS`, `WakeAllConditionVariable`, `GetLastError`, `GetCurrentDirectoryA`, `InitializeCriticalSectionAndSpinCount`, `LeaveCriticalSection`, `DeleteCriticalSection`), `USER32`, `GDI32`, plus MSVC runtime DLLs (`MSVCP140`, `VCRUNTIME140`, `api-ms-win-crt-*`). **No `WININET`, no `WS2_32`, no `urlmon`.** |
| Mutex | `CreateMutexA(0, FALSE, "mtx_hsupdate")` — per-process updater serialization |
| Global mutex | `CreateMutexA(0, FALSE, "Global\\EF81BA4B-4163-44f5-90E2-F05C1E49C12D")` — machine-wide; second instance blocks |
| UI strings | `hsupdate`, `hsupdate_class`, `ListBox`, `msctls_progress32`, `Tahoma`, `Error!`, `Failed to create user interface.`, `Exception!`, `An exception occured while trying to update`, `done!` |
| Version banner | `"Version 2.0 (hs version 5.7.6.502)"` @ `.rdata 0x4D24` |
| PDB | `C:\Windows.old\Users\kaokao\Desktop\_\HackShield-bypass-master\Release\hsupdate.pdb` |

#### 10.3.5 `HackShield/asc/` — the `30`-file scanner tree the inventory never mentioned (Pass 137)

§10.3 used to end at the `patch/` and `win/` staging rows, so the largest part of the shipped
`HackShield/` tree had no inventory entry at all. It is `22` files / `3,514,631` B in two halves.

**`16` PE32 modules, `1,106,248` B.** All are `MZ`-leading PE files that export the *same* `14`
symbols — `GetExPluginSpec`, `GetExportSpec`, `GetImPluginSpec`, `GetImportSpec`, `GetModuleId`,
`GetModuleVersion`, `MMApplyUpdate`, `MMFinalize`, `MMFiniThread`, `MMGetDate`, `MMGetVersion`,
`MMInitThread`, `MMInitialize`, `MMUpdateModules` — so they are plug-ins to one memory-module
manager, not independent services. They import only `KERNEL32.dll` and `MSVCRT.dll` (no WinINet, no
WinSock, no `AhnUpCtl`), and their PDB roots are the AhnLab build tree
(`D:\Build\_building\build\Engine\EngineNG\brahma\Trunk\build\msvc6\Release\asc\*.pdb`), i.e. these
are **AhnLab's own modules**, unlike the bypass `ehsvc.dll` of §10.3.4.

| Module | Bytes | MD5 | Family / role |
| :--- | ---: | :--- | :--- |
| `asc/asc_unp.dll` | `367,376` | `4875595fdc1c75f60342bdb85fd1238a` | `asc_` core: unpacker (`unp`) |
| `asc/asc_mmgr.dll` | `117,528` | `e74c49f0051be6644f1b17c340e9d808` | module manager — the only file naming `modules.scd` / `modulesb.scd` / `modulerb.scd` / `optionx.scd` |
| `asc/asc_com.dll` | `84,752` | `c420696d15e9c068e4ad360eb5c7eb3c` | common runtime |
| `asc/asc_dh.dll` | `76,560` | `f1a78c98b27c16d198c1f8a4ee3c9cd5` | `dh` helper |
| `asc/asc_intg.dll` | `47,896` | `3adec19dfb0a85e77a914a8e27e4627f` | integrity check |
| `asc/asc_fse.dll` | `31,504` | `be7a8a2fa93e53deba08d89846f690ff` | FreeStyle (`fse`) manifest |
| `asc/fse_pe.dll` | `60,176` | `f34826161e14b5fd4aa78a8d46037038` | `fse_` PE scanner (the real one) |
| `asc/fse_base.dll` / `fse_fact.dll` | `35,608` / `31,512` | `aba49c55…` / `a1c7f9e5…` | `fse_` base + factory stubs |
| `asc/gfs_file.dll` / `gfs_os.dll` | `39,704` / `39,696` | `a4ff65a9…` / `533bd8bd…` | `gfs_` file / OS scanners |
| `asc/gfs_base.dll`, `gfs_fact.dll`, `gfs_mem.dll`, `gfs_proc.dll`, `gfs_util.dll` | `35,608`, `31,512`, `35,600`, `35,608`, `35,608` | `82152bf5…`, `a078ff8a…`, `6a106947…`, `ac3373a7…`, `57256f0a…` | `gfs_` base, factory, memory, process, util |

`gfs_*` and `fse_*` are two parallel scanner families over the same five surfaces (base, factory,
file/mem/proc/os), so the `14`-export ABI is the contract, not the file name.

**`6` `*.scd` signature databases, `2,408,383` B — opaque, and stated as such.** Every one begins
with the literal `AhnLab, Inc.'s Security Core Data\0\0\0` and continues with a high-entropy body;
`strings` over them yields only short non-ASCII runs, and the last four bytes are a small LE tag
(`0x0389`, `0x0289`, `0x02bc`). Their container and cipher are **not** derived here: no binary in
the tree documents a `.scd` layout the way `HSInst.dll` documents `.env`, and guessing a format is
exactly the failure mode §2 warns about. What is established is only what is measurable — count,
size, magic, tag — and that `HackShield/Update/win/e/b/b_sign_hs/*.sc-` ships **byte-identical**
copies of all six, so they are updater-managed data rather than generated at install time.

| Database | Bytes | MD5 | Trailing tag |
| :--- | ---: | :--- | --- |
| `asc/0sgame.scd` | `2,080,112` | `5d91c296613c7c2be67948d9878e1e86` | `0x0389` |
| `asc/0sccure.scd` | `298,520` | `c3b72272424ce9998e5401272e267cba` | `0x0389` |
| `asc/0asc.scd` | `14,552` | `3417aaca6b08fff2688bab65b5766912` | `0x0389` |
| `asc/moduler.scd` | `12,936` | `c565002c0663fc6ecd30a7fbd0c20e12` | `0x0389` |
| `asc/option.scd` | `2,016` | `d85a8e85e77feb592297b949f48da85b` | `0x02bc` |
| `asc/0spe3f.scd` | `247` | `3e3a5ad058ca35c504d2e3f028f51778` | `0x02bc` |

**Why this matters for an emulator.** None of the `22` files is referenced by name from
`FreeStyleU_DEVM.exe`, `AntiCpXSvr.dll` or any `*.pak` entry (checked by byte search and by a full
archive-entry walk), so nothing in the protocol path loads them. They are loaded *by the scanner
itself*, which means the emulator's obligation is unchanged and total: ship the tree verbatim, or
accept that `ehsvc.dll`'s interlock answers differently. What changes is the audit's claim: the
`HackShield/` tree is `34` PE32 modules, not `18`, and `3.3` of its `14.6` MB had no row anywhere.

#### 10.3.4 The installed `ehsvc.dll` is a third-party bypass, not AhnLab's (Pass 128)

Everything in §10.3.2/§10.3.3 describes `HSUpdate.exe`, and the update-stack inventory listed
`ehsvc.dll` as the `EhSvc` interlock service merely because that is the name the client imports.
The staged update says otherwise. `Update/patch/39/ehsvc.dl-` is bzip2 and inflates to a
`3,917,520` B PE with AhnLab's own section layout (`EHSvc.dll` import, packed sections
`bhahmhmw` / `qsgoyutm`). The installed `HackShield/ehsvc.dll` is `196,608` B, has ordinary
`.text`/`.rdata`/`.data`/`.rsrc`/`.reloc` sections, and its PDB path is

`C:\Windows.old\Users\kaokao\Desktop\_\HackShield-bypass-master\Release\ehsvc.pdb`

It imports `imagehlp.dll`, strings `\\hshield\\ehsvc_old.dll`. `HSUpdate.exe` carries the matching
`...\HackShield-bypass-master\Release\hsupdate.pdb`. Both were built from one third-party
project directory, so **the `HackShield/` tree in this repository is a bypass-hardened drop, not a
stock AhnLab install.** The same applies to `HSUpdate.exe`: it is a genuine progress-dialog shell
(zero file, registry, or socket imports — §10.3.2 is correct about that) but its build provenance
is the bypass tree, not `T:\AhnLab\…` like `HSInst.dll`.

Consequences, and they are the opposite of "nothing to emulate":

* **`ehsvc.dll` is not the AhnLab service.** Any claim about `EhSvc` interlock behaviour drawn
  from the installed file describes the shim. The genuine module is available in the repository
  only as the bzip2 payload of `Update/patch/39/ehsvc.dl-`.
* **The `/ASRY` recovery path is exercised for real.** `sub_CCD686` (`0x00CCD686`) launches
  `"<cwd>\HSUpdate.exe" <arg>` via `CreateProcessA`, waits on a named event while pumping
  messages, times out as exit code `258` after `0x4B0` polls, and treats `805306608`
  (`0x300000F0`) as "no update"; on exit `0` it reads `<cwd>\Update` as a directory. That is a
  file-system side effect an emulator must either satisfy or fail cleanly, not a stub to ignore.

> **Emulator note:** the `.env` journal, `hshield.dat`, `user.dat`, and `supdate.log` are *state*, not protocol. Nothing in `HSUpdate.exe` reads the network: the only module that performs HTTP is `AhnUpGS.dll`, invoked from `AhnUpCtl.dll`-governed paths that in this build are **not reached** (no patch URL is configured — `AhnUp_SetDefaultPatchURL` is never called with a live host in the shipped tree). A private server can therefore ship the `HackShield/` tree verbatim, or stub `_AhnHS_HSUpdateEx` entirely as described in §10.2.

---

## 11. Master Hardcoded Constants, Cryptographic Seeds, URLs, & Developer Backdoors Reference

> **⚠ Read this first: these values are not compiled *into an executable*.** `23514` is derived at runtime by `RC4-MD5` and occurs **nowhere in the tree** — `0` byte-level occurrences across all `1,029` modules, archives and shipped configs (`60` `PE`/`.hsb` + `811` `.pak` + `158` `ini`/`cfg`/`patch`/`env`/`txt`/`.lub`), re-derived by `tools/corpus-occurrence-census.py`. `203.73.22.71` and `patch2k8.fsonline.com.tw` are **not** compiled either, but they are not absent: each occurs exactly once, in `Option.ini`, which is where the launcher reads the endpoints from (§11.0). `HSUpdate`'s version strings live inside the encrypted `HSUpdate.env` journal (§10.2), not as `.rdata` literals. **⚠ Corrected Pass 132 (defect `105`):** this sentence used to say "`0` byte-level occurrences across all `848` binaries and archives", naming a corpus size that matches no count this tree produces, and pairing `203.73.22.71` — which it described, in the same breath, as shipping in `Option.ini` — with the zero-occurrence claim.
>
> Two corrections to this notice, both verified by exhaustive scan:
>
> - **`"/ASRY"` has no `.rdata` footprint at all, yet it IS compiled** — it is assembled on the stack one byte per instruction: at `0x00CCEF45` through `0x00CCEF68`, six consecutive `movb $imm8,-0x534..-0x52f(%ebp)` spell `/ASRY\0`, then `lea`/`push $0x104` hands it to the formatter. No byte scan of any section, and no scan of the raw file, can find it. **Thirteen string literals in that function are built the same way** — `[AHNHSUPDA]`, `Software\AhnLab\Autoup\TemporarySettings`, `AlwaysShowRebootMsg`, `HSUpdate.exe`, and the AhnLab diagnostic formats. See `AUDIT-inventory.md` §3.2.
> - **The `wasabii.com.tw` URLs ARE shipped** — not in the executable, but as `text_data.pak` string resources (`4` occurrences): `T_URL_VSLOBBY_NOTICE1/2/3` = `http://fs.wasabii.com.tw/01_Notice/inGame/list.aspx`, and `T_URL_CLUB_002` = `http://www.wasabii.com.tw/freestyle/go.aspx?to=clubhome&clubid=%d`. They are data-plane configuration, so "not compiled" was true of the `.exe` and false of the corpus.
>
> In particular **`203.73.22.71:10001` ships in `Option.ini`, not in the executable** (`0` occurrences in `FreeStyleU_DEVM.exe` *and* `FSLauncher.exe`; the launcher references `Option.ini` `15` times). A re-implementation that hardcodes it works against this build only. Full provenance table: [`AUDIT-inventory.md`](AUDIT-inventory.md) §6.

Every hardcoded cryptographic constant, protocol magic, network endpoint, anti-cheat credential, registry path, and developer/QA backdoor compiled into `FreeStyleU_DEVM.exe` and its companion PE binaries (`TW 2013-04-16`) is consolidated below for rapid emulator and auditing lookup:

| Category | Exact Compiled Constant / Literal | Binary & Virtual Address | Exact Protocol / Runtime Role |
| :--- | :--- | :--- | :--- |
| **Protocol Build Magic** | `"A187FC0631150D53"` (`17` B w/ NUL) | `FreeStyleU_DEVM.exe` (`0x00728EC0`, `0x005F5330`, `0x00648340`, `0x006883D0`, `0x005FC500`) | Mandatory `17`-byte client protocol token embedded in `C2S 15001` (`+0x00`), `C2S 1003`/`1023` (`+0xBC` / `+0x76`), and `C2S 1031` (`+0x9B`). |
| **`CTCPPacketCoder` Masks** | `0x453AB2F9` (`skey`) · `0x177EEA12` (`ckey`) · `0xAAAAAAAA` / `0x55555555` · `0x0FFF` / `0x0CCC` | `FreeStyleU_DEVM.exe` (`0x005C8D60`, `0x00C72F40`, `0x00C78640`) | Unaligned `S2C 11` (`+3`, `+7`) XOR key recovery masks, TX/RX rolling-XOR stream state seeds, and `12`-bit initial sequence masks. |
| **Patch Manifest Master Key** | `"JCEntertainment"` (`15` B) → `MD5 = 92dbde952a9b3a38cd874ed79652c4b6` | `JCPatchLib.dll` (`.rdata` `0x1004E52C`; decryptor `0x100439F0`–`0x10043F90`) | Stage-1 128-bit `RC4-MD5` master key unwrapping the `64`-hex header of `Fullfileinfo.patch` / `Deltainfo.patch` / `Compress.patch`. **This is the only compiled literal in the chain.** |
| **Patch Build Password** | `"23514"` — **NOT a compiled literal; `0` occurrences in every binary** | recovered at runtime from `Fullfileinfo.patch` bytes `[0x00..0x3F]`: `P = RC4(MD5("JCEntertainment"), hex[0:64])` → `P[0..4] = "23514"` (verified) | Stage-2 key for the patch body. An emulator must read it from the patch header; there is nothing to find in the DLL. |
| **`.pak` / CLI XOR Keys** | `0xFF` (`*.bml`) · `0x98` (`sound.pak` licensed `.mp3` BGM → `AIL_quick_load_mem`; `text_data.pak` `cp950` & `curse.txt` `cp949` are plaintext) · `0x1E` (`CLI` `v73 == 4` hex ID/PW) | `FreeStyleU_DEVM.exe` (`0x0058E1D0`, `0x005610D0`, `0x007292D0`) | Single-byte XOR stream obfuscation keys for packed XML/BML configs, licensed `.mp3` audio streams, and CLI hex-encoded credentials. |
| **Single-Instance Mutex** | `"ghdtjddlf"` (`홍성일` on Korean 2-beolsik keyboard) | `FreeStyleU_DEVM.exe` (`WinMain` `0x005C9EF0`) | Win32 named mutex blocking multi-client execution (`ERROR_ALREADY_EXISTS`). |
| **HackShield Active TW Creds** | IP `"203.73.22.88"` · `GameCode = 1017` (`0x03F9`) · Key `"8AC69DCB2DC90E845A573344"` · `dwOption = 0x02883D5E` | `FreeStyleU_DEVM.exe` (`0x005C87D0`, `0x005A4F80`) & `hs_config.pak` | Active Taiwan AhnLab HackShield update server, game code, and 24-char license key (`m_Hsconfignouse == 1` hardcodes all three in `0x005A4F80`). |
| **HackShield Dead Fallback** | `GameCode = 1004` (`0x03EC`) · Key `"AE4E1F007A8D1700"` | `FreeStyleU_DEVM.exe` (`0x005A4BE0`, **`0` callers**) | Legacy Korean HackShield credentials inside unreferenced dead function `sub_5A4BE0`. |
| **HackShield QA Bypass File** | `"c:\\windows\\fsbtest\\fsbtest.txt"` starting with `"FSBTOURNAMETTEST"` · **recovery switch `"/ASRY"`** | `FreeStyleU_DEVM.exe` (`0x005A4F80`, `dword_11B69E4 == 1`; `"/ASRY"` at **`0x00CCD686`**) | Downgrades HackShield `dwOption` bitmask from `0x02883D5E` (`42483134`) to `0x00083DBE` (`540094`) for offline/LAN tournament machines. `"/ASRY"` is the **self-recovery relaunch switch**: `sub_CCD686` (`0x00CCD686`) calls `CreateProcessA`, and on failure (`LastError == 0x30000090`) calls `TerminateProcess`, rebuilds the command line, `strcpy(v33, "/ASRY")`, and relaunches. Reached from HackShield init `0x005C87D0` → `sub_CCFEE1` (timeout `600000`, GameCode `1017`) → `sub_CCD018` → `sub_CCD686`. The recovery engine’s string table carries AhnLab codes (`AU_MLWT`, `CE_SEHF`, `GECP_EC`, `CM_SMS`, …), confirming it is HackShield’s own recovery path. All three literals — path, prefix, switch — are present. |
| **Developer `$` Cheat Gate** | `"C:\\WINDOWS\\system32\\CheatSetting.txt"` → `$lv`, `$tr`, `$champ`, `$point`, `$cash`, `$train`, `$skill`, `$style`, `$buyskillslot`, `$tourn`, `$OMT` | `FreeStyleU_DEVM.exe` (`0x00AE7190` `byte_11B67E8`, `0x00AE71D0`, `0x00AE7560`–`0x00AE81E0`) | Local file-existence gate unlocking all `11` Lobby `$` cheat commands (`C2S 40001` `12` B `[cmdType, arg, -1]` ↔ `S2C 40000` `0x00AE81E0`); Operator `"//rt <gameID>"` (`bIsOperator != 0`) sends `C2S 40002` (`15` B) ↔ `S2C 40003` (`19`/`23` B MMR). |
| **SNSD 3D Plaza Emotes** | `1: "/런데빌런"` · `2: "/Oh!"` · `3: "/Hoot"` · `4: "/더보이즈"` · `5: "/Gee"` (`anim [45, 121..125]`) | `FreeStyleU_DEVM.exe` (`sub_A74210 @ 0x00A74210`, `.rdata` `0x010B1A90`) | Built-in Girls' Generation (SNSD) slash-command dance emotes registered in 3D VSLobby / Plaza (`C2S 9110`). |
| **Crash-Report TCP Defaults** | `"report.fsonline.com.tw"` : `19001` · `"FSB_TWN"` · build `4101` · ver `108` (`0x6C`) · `8.0f`s timeout · `"FreeStyle_TWN"` | `FreeStyleU_DEVM.exe` (`0x00B1C5B0`, `0x00A74F80`, `0x00A755A0`) & `errorreport.dll` (`0x10002BD0`, `0x10005BF8`) | Default Crash-Upload TCP server (`S2C 5202` `type == 26` overrides IP/port at runtime) and `BugTrap.dll` application title. |
| **`QuickConnection.bml` Dev LAN** | `<ip>10.255.255.153</ip>` · Login `<port>10001</port>` · Game `<port>10000</port>` · `<connect>0</connect>` | `FreeStyleU_DEVM.exe` (`0x00B1A350`–`0x00B1C1C0`, `0x011FA61C`) | Internal JoyCity developer LAN quick-login / auto-room configuration loader. |
| **`CTricodClient` IGA SDK v2.5** | `"worker.igaworks.com"` : `80` · `"IGAWebServer2.5/request_response.aspx"` · MD5 salts `"2mad"` ... `"w0cdam"` · `"250"` | `FreeStyleU_DEVM.exe` (`0x01191100`, `0x00CBC120`) | Embedded MadCow/IGAWorks HTTP ad client & `SIGN_KEY` MAC preimage salts (*dormant in TW: `CInfoSys+6012 == 0`*). |
| **Macro Option Default IDs** | `3910421, 3910431, 3910441, 3910451, 3910461, 3910471, 3910481`, and `5 × 3910491` (`v27[7..11]`) | `FreeStyleU_DEVM.exe` (`0x0077DBF0`, `C2S 7111`) | Hardcoded `12`-slot macro image item codes written at `+0x00..+0x2F` of `C2S 7111` (`172` B; note slots `7..11` repeat `3910491`). |
| **ENet Custom Protocol Cmd** | `0xFF82` · `MTU = 1400` · `2` channels | `FreeStyleU_DEVM.exe` (`FSP2PNetEnet*` `0x00C6FA00`) | Modified ENet UDP header signature selected when `S2C 32100 +0x08 == 2` (incompatible with stock vanilla ENet peers). |
| **Dormant / Legacy Artifacts** | • `0x005C85B0`: Hardcoded Korean `cp949` firewall prompt (`0` callers)<br>• `dpnet.dll` (`CLSID_DirectPlay8Peer`, `0` callers)<br>• `"http://gateway.fsbb.jp/game/sso.asp?session=%s&redirect=http%3A%2F%2Fclub%2Efsbb%2Ejp"` (dormant JP gateway URL at `.rdata` `0x0108B780`; stored with `%%` escapes, i.e. a `printf` format string)<br>• `"SOFTWARE\\JCEntertainment\\FreeStyle2008"` (Win32 Registry path)<br>• `"libdft.dll"` (`JCPatchLib.dll` `.rdata` diagnostic string typo for `libdfp.dll`) | `FreeStyleU_DEVM.exe` & `JCPatchLib.dll` | Verified dead/legacy cross-regional remnants retained by the MSVC linker; none are invoked during Taiwan `TW 2013-04-16` execution. |

### 11.1 Complete `TW 2013-04-16` Client PE Binary & Archive Corpus Inventory

All `10` PE32 executables and dynamic-link libraries (`FreeStyleU_DEVM.exe` + `9` companion `.exe`/`.dll` modules), `HackShield.hsb`, and the `811` `PGFN` v2 `.pak` archives in `/home/user/FSSB_TW_2013-04-16` are fingerprinted below:

| Binary / Artifact | Exact Byte Size | MD5 Digest | Architecture / Subsystem & Protocol Role |
| :--- | :---: | :---: | :--- |
| **`FreeStyleU_DEVM.exe`** | `14,745,600` B | `59ae92d0f97ca7867651fa80aeec8960` | Unpacked `x86` PE32 main game client (`ImageBase 0x00400000`, `59,141` functions): Primary TCP (`413` C2S / `526` S2C), Observer TCP (`9`), Match P2P UDP (`111` + `4` probes), `CTricodClient` HTTP (`4`), `CDump`, HackShield (`1017`), `CSecureManager`, `PGFN` `.pak` VFS. |
| **`FSLauncher.exe`** | `2,400,256` B | `8a330e42b6e7650a3b15923f1e4e1ef5` | MFC `x86` PE32 launcher: fetches `FSLauncherVck_TWN.vck` + `Launcher.mst`, embeds IE WebBrowser via `cwebpage.dll`, runs `JCPatchLib.dll` patcher, spawns `FreeStyle.exe <AuthIP>:<Port>`. |
| **`FSLauncherUpdator.exe`** | `24,576` B | `b2abe8452317a03ea6b5b7af33d4221d` | Self-updater helper spawned when `FSLauncherVck_TWN.vck` version exceeds `FSLauncher.exe`, replacing `FSLauncher.exe` and `interface.dll`, then relaunching. |
| **`JCPatchLib.dll`** | `413,696` B | `7b418f7cfed192bd21148cbaa507bc59` | Patch engine (`ImageBase 0x10000000`): two-stage `RC4-MD5` (`"JCEntertainment"` → `"23514"`) `.patch` decryptor, HTTP chunk fetcher, `minizip.dll` + `libdfp.dll` orchestrator, `PGFN` `.pak` repacker. |
| **`BugTrap.dll`** | `260,608` B | `250ae3506c25f3c1395a002ac90a1d34` | Third-party IntelleSoft crash-dialog / minidump helper (`"FreeStyle_TWN"` app title configured in `0x00A755A0`). |
| **`libdfp.dll`** | `163,840` B | `81eae3a9eac2a71c29f332b2241a25e6` | Binary delta-patch library (`dfOpenDfFile`, `dfApplyDiffToFile`, `dfCloseDfFile`) invoked by `JCPatchLib.dll` for `Deltainfo.patch` `.dfp` updates. |
| **`minizip.dll`** | `118,784` B | `994580c8089d38c59c09cb5899695c82` | `zlib` / PKZIP archive library used by `JCPatchLib.dll` (`.pak` / patch extraction) and `CDump` (`.dmp` + log `.zip` packaging before `SendErrorReport`). |
| **`DSETUP.dll`** | `60,416` B | `91865aec9c49bee70ed3ab5ec4365127` | Microsoft DirectX Setup helper (`DirectXSetupGetVersion`) invoked by `CInterfaceLayer_Login::sub_72C230` (`S2C 20001` → `C2S 20002` `error.log` crash telemetry); zero direct socket imports. |
| **`errorreport.dll`** | `40,960` B | `9d82711f496866782846fb4da52b2abf` | JoyCity Crash-Upload TCP client (`SendErrorReport @ 0x10002780`): `6` plaintext Lurker TCP opcodes (`10001, 10004, 24000..24003`, `SO_SNDBUF - 0x10C` chunks). |
| **`cwebpage.dll`** | `20,480` B | `4a157413b45164b775c7c065d243f714` | Plain-C Win32 `IWebBrowser2` OLE container (`EmbedBrowserObject`, `DisplayHTMLPage`) hosting launcher news/login web panes. |
| **`HackShield.hsb`** | `11,368` B | `893787ca00c4d7203be8636cd7b3b1e8` *(container header MAC `47d617bd...`)* | Server `AntiCpXSvr.dll` signature container (`magic = 0x000F7045`, `5` sections: `TOOLINFO`, `SVRCONF`, `MEMCRC` `8,808` B, `FILEHASH` `2,400` B, `\0`). |
| **`*.pak` Corpus (`811` files)** | `44` B (`gfx.pak`) – `38,939,225` B (`ActionSlot.pak`) | — | `811` `PGFN` v2 virtual-filesystem archives (`hs_config.pak`, `text_data.pak`, `script.pak`, `interface.pak`, `curse.pak`, `ActionSlot.pak`, `coachcard.pak`, `stage`/`item`/`icon`/`sound` packs). |

## 12. Replay (`.rep`) Recording & Playback Format — `CReplayDataHandle`

`CReplayDataHandle` (`vftable 0x010AFEC0`, base `CDataHandle` `0x010AFE6C`) is the `.rep` codec. Two virtuals do all the I/O and both are pure *byte observers* — they compile to `for each field: vtable[+4](archive, &field, size)`, i.e. one `DArchive` call per scalar, with **no length prefix and no field tags** anywhere:

| Function | VA | Serialises |
| :--- | :--- | :--- |
| `CDataHandle::sub_A010F0` | `0x00A010F0` | Session clock: `+524 = GetTickCount()`, `+528 = 0`, `+532 = 0` (playback frame cursor) |
| `sub_A012D0` | `0x00A012D0` | **Header**: `u32 @+0` (`1.1f` as float bits), `u32 @+4` (`stageId`), `u32 @+32`, `u32 @+36` (the two `6026` plaza group slots), then the two container walks `sub_A03670(@+20)` and `sub_A039F0(@+8)` |
| `sub_A01360` | `0x00A01360` | **Dead code.** Same `138` B layout as §12.2, but it has **zero call sites and no pointer reference** — see §12.2.1 |
| `sub_A022C0` | `0x00A022C0` | **Frame record**: `u16 opcode`, `u32 deltaMs`, `u32 len`, `payload[len]` |
| `sub_A025B0` | `0x00A025B0` | **Container-A element filler** — the live twin of `sub_A01360`: writes the identical `138` B layout into a `256` B slot (§12.2.1) |
| `sub_A02060` / `sub_A01FF0` / `sub_A020D0` | `0x00A02060` … | Heap record `{ u32 a, u32 len, u32 b, void* data }` (`16` B, deep copy) used by both containers |

### 12.1 Header (written once, `0x00A012D0`)

`sub_A012D0` (`0x00A012D0`) makes exactly **six** calls on the archive, in this order — the first **four** are direct `vtable + 4` writes and the last two are the container walks, which issue their own; `tools/rep-writer-premise-verify.py` section `[F]` counts both kinds separately — the order is the wire order, and the struct offsets are *not* monotonic:

```c
write(a2, this + 0x00, 4);   /* 0  float32 version   */
write(a2, this + 0x04, 4);   /* 1  uint32  stageId   */
write(a2, this + 0x20, 4);   /* 2  uint32  groupSlotA (6026 plaza sync, not a duration) */
write(a2, this + 0x24, 4);   /* 3  uint32  groupSlotB */
sub_A03670(a2, this + 0x14); /* 4  container A -- 256 B slots, 138 B records */
sub_A039F0(a2, this + 0x08); /* 5  container B -- 16 B slots  */
```

The header is therefore `16` B of scalars, then container A, then container B. The previous revision had the containers in the opposite order: `0x00A012D0` calls `sub_A03670` (`this + 0x14`, container A) **before** `sub_A039F0` (`this + 0x08`, container B), so a reader must consume A first even though A's struct offset is the higher one.

**⚠ `countA` is frequently `0` — handle it as a normal case, not an edge case.** Container A is filled by `sub_A023C0` (`0x00A023C0`, one `138` B element per call) from a loop in the recording-decision function `sub_AAB260` (`0x00AAB260`), and that loop only runs when **all** of the following hold:

| Condition | Effect if it fails |
| :--- | :--- |
| `*(state + 4830) != 0` | recording status set to `0` → loop skipped |
| `*(state + 4760) == 0` (`dwSelectedCourtID` / `dwActiveRoomState`) | recording status set to `0` → loop skipped |
| `*(state + 6744) == 0` (spectator-view flag) | recording status set to `0` → loop skipped; also tested again in the loop guard |
| the element list is non-empty (`*(this + 4496) != 0` in `sub_5A8B70`) | `sub_5A8B70` returns `0` immediately, loop body never executes |

So a valid `.rep` may legitimately have `countA == 0`, giving a header of `16` B scalars + `4` B count + container B. **A reader must not assume at least one container-A element.** (Verified Pass 58 from the writer; see `AUDIT-inventory.md` §28.)

**Both containers are `u32 count` + `count` fully-written elements.** The earlier claim that the writer emits "one call per element, no element body" was a misreading of the `else` branch. In `sub_A03670`/`sub_A039F0` the branch is on `archive[8]`:

- `archive[8] != 0` (**read** path — set to `1` by `DArchive::possible_ctor_or_dtor_1`, i.e. `DFileReader`; `sub_A03670` only): `read(count)`, pre-size the array via `sub_A03960`, then per element `sub_A03D10(256, …)` + `sub_A026B0` (zero-fill) + **`sub_A037F0(archive, elem)`**.
- `archive[8] == 0` (**write** path — left `0` by `DArchive::possible_ctor_or_dtor_3`, i.e. `DFileWriter`; the only path container B ever takes): `write(count)` from the struct's own count word, then for `j = 0 .. count-1` **`sub_A037F0(archive, base + (j << 8))`** / `sub_A03B80(archive, base + 16*j)`.

Either way the element body **is** serialised. `sub_A037F0` emits the `45`-field `138` B record of §12.2, so container A is **`4 + count × 138`** bytes on the wire, not `4 + count × 256`. Likewise `sub_A03B80` emits `u32 +0`, `u32 +4`, `u32 +8`, then `elem[+4]` bytes of inline blob (machine code at `a03bc5` checks `[[elem]+0xC]` and, if null, calls `sub_FDDE63(elem[+4])` to allocate it — so `+0xC` is a lazily-created backing buffer — then a byte-at-a-time loop at `a03bfb` copies `elem[+4]` bytes from it) (`elem[+12]` is the backing buffer), i.e. `12 + L` bytes per element with `L = elem[+4]`, so container B is **`4 + Σ(12 + L_k)`**.

**Reading, step by step (the exact inverse):**

| Step | Container A (`sub_A03670`) | Container B (`sub_A039F0`) |
| :--- | :--- | :--- |
| `1` | read `u32 countA` | read `u32 countB` |
| `2` | `countA ×` read `138` B → element | `countB ×` read `u32`, `u32`, `u32`, then `L = elem[+4]` bytes |

**The `138` B element layout, derived mechanically.** Concatenating the `45` writes of `sub_A037F0` — and `sub_A01360` (`0x00A01360`) issues the *identical* sequence, so the two agree byte for byte — gives the wire position of every field. Positions `0..13` are one byte each (struct `+0..+13`); then `14 → struct +16`, `18 → +20`, `22 → +188`, `26 → +204`, `30 → +180`, `34 → +28`, `38 → +184`; then `42..118` are `20 × u32` mapping to struct `+36 + 4·j`; then `122 → +32`, `126 → +24`, `130 → +116`, `134 → +200`. Total `14 + 7·4 + 20·4 + 4·4 = 138`.

**Why `256` slots carry `138` bytes.** `sub_A026B0` (`0x00A026B0`) zeroes `+36..+115` (`memset(this+9, 0, 0x50)`), `+120..+175` (`memset(this+30, 0, 0x38)`), plus the words at `+116`, `+188`, `+192`, `+196`, `+200`. The `45` emitted fields cover exactly `138` distinct byte offsets, all inside `+0..+207`; the gaps left uncovered are `+14`, `+15`, `+120..+179`, `+192..+199`, and `+208..+255` — i.e. precisely the bytes the constructor zeroes and the unused tail of the slot. Nothing that the client keeps in a container-A element is left on the floor.

**Executed reference encoder (header + both containers).** The write order of `sub_A012D0` / `sub_A037F0` / `sub_A03B80` was replayed to produce bytes; the run below reproduces the layout of this section exactly (`16` B scalars, `4 + 138` container A, `4 + Σ(12 + L_k)` container B):

```python
import struct

# sub_A037F0 write order: (width, struct_offset) -- 45 fields, 138 B
SEQ = ([(1, o) for o in range(14)]
       + [(4, o) for o in (16, 20, 188, 204, 180, 28, 184)]
       + [(4, 36 + 4 * j) for j in range(20)]
       + [(4, o) for o in (32, 24, 116, 200)])

def pack_elem(e):                      # 256 B slot -> 138 B record
    out = b"".join(e[o:o + w] for w, o in SEQ)
    assert len(out) == 138
    return out

def pack_B(el):                        # sub_A03B80: u32,u32,u32, then +4 bytes
    a, b, c, body = el
    assert len(body) == b              # elem[+4] IS the blob length
    return struct.pack("<III", a, b, c) + body

def build_header(version, stage, dur, flags, A, B):
    out  = struct.pack("<fIII", version, stage, dur, flags)   # 0x00, 0x04, 0x20, 0x24
    out += struct.pack("<I", len(A)) + b"".join(pack_elem(e) for e in A)
    out += struct.pack("<I", len(B)) + b"".join(pack_B(e) for e in B)
    return out

e = bytearray(256)
for i in range(14):
    e[i] = i + 1
struct.pack_into("<I", e, 16, 0xAAAA)
struct.pack_into("<I", e, 20, 7)
blob = build_header(1.1, 3, 120000, 5, [bytes(e)], [(1, 2, 3, b"AB"), (3, 0, 9, b"")])
# len(blob) == 16 + (4 + 138) + (4 + 16 + 12) == 188
# blob[0:4] == CD CC 8C 3F  (1.1f)
# blob[16:20] == 01 00 00 00 (container A count); A element starts at 20
# blob[20:34] == 01..0E     (the 14 flag bytes, struct +0..+13)
# container B count at 20+138 == 158, value 2
```

**Consequence.** Container A is fully replayable: every `138` B element of a captured `.rep` round-trips without needing the live `CReplayDataHandle`. The earlier note that container A "cannot be interpreted without the live object" is withdrawn — what is true is narrower: the slot headroom (`+208..+255`) and the zeroed gaps exist in memory but never reach the file, so a writer must re-zero them on read.

### 12.2 Container-A Element Record (`138` B, logged as `0x00A01360`)

Written with `1` call per byte for the first `14` and `1` call per `u32` thereafter — exactly `14 + 31 × 4 = 138`. Each row below gives both the **struct offset** and the **wire position** (`Δ`), because the two differ:

| Wire `Δ` | Struct offset | Size | Notes |
| :--- | :--- | :---: | :--- |
| `0x00..0x0D` | `+0x00..0x0D` | `14` B | One byte per slot — position / presence flags |
| `0x0E`, `0x12` | `+0x10`, `+0x14` | `2 × 4` B | `u32` pair (clock / id) |
| `0x16`, `0x1A` | `+0xBC` (`188`), `+0xCC` (`204`) | `2 × 4` B | Out-of-order on the wire |
| `0x1E`, `0x22` | `+0xB4` (`180`), `+0x1C` (`28`) | `2 × 4` B | Continues out of order |
| `0x26` | `+0xB8` (`184`) | `1 × 4` B | Ends the out-of-order block |
| `0x2A..0x79` | `+0x24..0x73` | `20 × 4` B | Per-slot `u32` array (`+36 + 4·j`, `j = 0..19`; last is `+0x70`) |
| `0x7A`, `0x7E` | `+0x20` (`32`), `+0x18` (`24`) | `2 × 4` B | Trailer scalars |
| `0x82`, `0x86` | `+0x74` (`116`), `+0xC8` (`200`) | `2 × 4` B | Final trailer scalars, last byte at `Δ0x89` |

`14 + 2 + 2 + 2 + 1 + 20 + 2 + 2 = 45` fields → `14 + 31 × 4 = 138` B. Two corrections against the previous revision: the per-slot array is `20 × u32` spanning struct `+0x24..+0x73` (wire `0x2A..0x79`), not `+0x24..0x70`; and the five out-of-order scalars were previously listed as one `5 × 4` row, which hides that the wire order splits them `2` / `2` / `1` around the array.

**Verified at instruction level, not just from the decompiler.** Disassembling `0x00A037F0` shows the emission order directly: a `14`-iteration byte loop over `+0..+13` (`a037ff`–`a03824`), then seven `push $4` / `vtable[+4]` pairs reading `+0x10`, `+0x14`, `+0xBC`, `+0xCC`, `+0xB4`, `+0x1C`, `+0xB8`, then a `20`-iteration loop `lea 0x24(%eax,%edx,4)` (`+0x24 + 4j`, `j = 0..19`), then four more dwords at `+0x20`, `+0x18`, `+0x74`, `+0xC8`. Counting the immediates: `14 + 31 × 4 = 138`. The table above was derived from the decompiler and is confirmed unchanged against the machine code.

That the element is a `256`-byte slot is also visible in code rather than inferred: `sub_A03960` iterates with `shl $0x8` (`a03992`) over the slot base and bounds the loop on the count word at `+4`.

These `138` B are what `sub_A037F0` puts on the wire for each container-A element, so the layout describes the elements of the header's container A (§12.1), **not** a standalone roster block — there is none (§12.2.1). Byte `+0..+13` is the record's `14`-byte name (`sub_A025B0` fills it with `strcpy`), which is why the wire form pads short names with NULs; the remaining `124` B are the `31` scalars and the `20`-word array. Note the element occupies a `256` B struct slot (§12.1) of which only these `138` bytes are serialised; the remaining bytes are constructor-zeroed.

#### 12.2.1 `sub_A01360` Is Dead Code — There Is No Separate Roster Block

An earlier revision of this volume listed `sub_A01360` as the roster writer with "`1` call site". That is wrong on both counts, and the error matters because it puts a block into the file that the writer never emits.

Three independent scans of `FreeStyleU_DEVM.exe` agree that `0x00A01360` is never entered:

| Scan | Method | Result |
| :--- | :--- | :--- |
| Direct call | every `E8` in `.text`, `target = VA(i) + 5 + rel32` (`81,774` distinct targets) | `0x00A01360` **absent** |
| Indirect | every `dword` in the image equal to `0x00A01360` (IAT/thunk/vtable slot) | **`0` hits** |
| Virtual | the `CReplayDataHandle` vtable at `0x010AFEC0` (`29` slots, `+0..+28`, immediately followed by the string `".rep"` at `+29`) | **absent** |

The live writer of a `256` B container-A slot is `sub_A025B0` (`0x00A025B0`), reached from `sub_A023C0` (`0x00A023C0`), which first zeroes the slot with `sub_A026B0` and then fills the fields. Its scalar write order is **identical** to the serialisation order of `sub_A037F0`:

```text
sub_A025B0:  strcpy(this, Src)             /* +0..+13, 14-byte name */
             +16, +20, +188, +204, +180, +28, +184
             +36 + 4*i   (i = 0..19)
             +32, +24, +116, +200
sub_A037F0:  +0..+13 bytewise              /* same 14 bytes */
             +16, +20, +188, +204, +180, +28, +184
             +36 + 4*j   (j = 0..19)
             +32, +24, +116, +200
```

The only difference is the head: `sub_A025B0` uses `strcpy` (writes a NUL-terminated name and stops), whereas `sub_A037F0` writes `14` bytes unconditionally, so a short name is space/NUL padded on the wire. `sub_A01360` is a third copy of this same list that nothing calls — dead code left over from a layout iteration.

**Consequence for the file format.** `sub_A012D0` emits `16` B of scalars, then container A, then container B, and nothing else. `sub_A012D0` has exactly **two** callers:

| Caller | Path | What follows |
| :--- | :--- | :--- |
| `0x00A021F5` in `sub_A02120` | **write / open**, after `sub_B37120` creates the file and `v9[10] = 0` | header is written, then `*(this+134)=1.1f`, `+135=0`, `+142=0`, `+143=0`, and `sub_A03020` / `sub_A02F20` reset both containers to `count = 0` |
| `0x00A018ED` in `sub_A01750` | **read**, after `DMemoryReader` is constructed over the whole file | header is decoded; no roster reader is invoked either |

Note the ordering inside `sub_A02120` precisely: `sub_A012D0` writes the counts **first**, and only then are `sub_A03020` / `sub_A02F20` called with `0`. Both helpers are "truncate to `count = a2`" and free element bodies, so that pair resets the **in-memory** containers for the new session; it cannot retroactively change the bytes already on disk. A freshly opened `.rep` therefore records whatever `countA`/`countB` held at open time (in the normal flow, `0`), and frames follow directly, appended by `sub_A022C0`. Either way there is no `N × 138` roster block between the header and the first frame — `sub_A012D0` emits nothing between the two containers and the frame stream.

**Where container A gets filled (resolved).** The previous revision recorded this as unresolved and guessed that `sub_A023C0`'s callers were "character/UI systems, not the replay path". Reading them shows otherwise: `0x00818590` and `0x00AAB840` are the two handlers Vol 5 §`S2C 6025` already names for `S2C_STARTGAME_REQ` (`Process_StartGame`), and `0x00AAB260` sits in the same family. Inside `0x00818590`, immediately after the replay handle is switched to state `1`, the code walks the roster with `sub_5A8B70` / `sub_5A8BC0` and calls `sub_A023C0(handle, entry)` once per entry. So container A is populated at match start, from the `S2C 6025` roster, via `sub_A023C0` → `sub_A025B0`.

The same handler also writes the header fields that the earlier revision thought were never set:

| Call | Struct offset | Header field |
| :--- | :---: | :--- |
| `sub_A02D90(handle, *(a2 + 4756))` | `+540` | `stageId` |
| `sub_A02DD0(handle, *(a2 + 6768), *(a2 + 6772))` | `+568`, `+572` | `groupSlotA`, `groupSlotB` (from `S2C 6026`, not match timing) |

All five offsets line up with what `sub_A012D0` serialises, which is the cross-check that makes this more than a plausible reading: `sub_A02120` passes `物件 + 0x218` (`536`) as the header base, and `sub_A012D0` writes `+0`, `+1`, `+8`, `+9`, `+5`, `+2` — i.e. `536` (version), `540` (stageId), `568`/`572` (the two group slots), `556` (container A) and `544` (container B). The producers write exactly those fields on the same base. `sub_A01020` returns `*(dword_11B5ED8 + 264)`, and that pointer **is** the header base (`536`), so `sub_A02D90` / `sub_A02DD0` / `sub_A023C0` / `sub_A022C0` address it as `+135`, `+142`/`+143`, `+139`, `+136` — i.e. `540`, `568`/`572`, `556`, `544`. (`sub_A02120` receives the owning object and adds `0x218` itself, which is why it passes `物件 + 536` into `sub_A012D0`.)

**Header written, then state reset — the order inside `sub_A02120` is the whole story.** This settles the question the previous two revisions argued about. The function serialises first and only then re-initialises:

```c
sub_A012D0((_DWORD *)this + 134, v9);   /* 1. serialise header + both containers */
*(this + 134) = 1.1f;                   /* 2. version := 1.1f */
*(this + 135) = 0.0;                    /* 3. stageId    := 0 */
*(this + 142) = 0.0;                    /* 4. group slot A := 0 */
*(this + 143) = 0.0;                    /* 5. group slot B := 0 */
sub_A03020((int)(this + 139), 0);       /* 6. container A := empty */
sub_A02F20((int)(this + 136), 0);       /* 7. container B := empty */
if ( v9 != nullptr )
  (**(void (__thiscall ***)(_BYTE *, int))v9)(v9, 1);   /* 8. close/flush */
```

So this is a **snapshot-then-reset**, not a reset-then-record. Step 1 captures whatever was already staged on the handle — the `S2C 6025` roster and header fields — and steps 2–7 wipe the live object so the frame stream starts clean. The previous revision claimed the write must therefore happen *after* `6025`; the code shows something stronger and simpler: the write and the reset are in the same function, in that order, so the ordering constraint is satisfied by construction as long as `6025` has been processed before the court layer is entered — which it has, because `6025` is the start-match command and `sub_986AA0` / `sub_A13B60` run on court entry.

This ordering is not a decompiler artefact. The disassembly at `0x00A02120` shows `call 0xa012d0` at `a021f5` (with `%ecx` biased by `add $0x218` at `a021ef`), and only afterwards `fstps 0x218(%eax)` at `a02206` (the `1.1f`), `movl $0x0,0x21c(…)` at `a02212` (`stageId`), `movl $0x0,0x238(…)` at `a02222` and `movl $0x0,0x23c(…)` at `a02232` for the two group slots, then `call 0xa03020` at `a0224a` clearing container A. The serialise call precedes every reset store.

**`+568` / `+572` are not a duration and not a mode flag.** `sub_A02DD0(handle, a, b)` stores `a` at `+568`, `b` at `+572`, fed from `*(a2 + 6768)` / `*(a2 + 6772)`. Those two fields are written by **`S2C 6026` (`0x178A`)** — the 3D VSLobby plaza 2-field sync — via `sub_80EEF0` (`0x0080EEF0`, reached from `CInterfaceLayer_Room::sub_80D250` `case 0x178A`) and `sub_A88DA0` (`0x00A88DA0`, from `CInterfaceLayer_VSLobby`). Two integers pushed by the plaza, not match timing.

Their single consumer proves the meaning. `sub_A0F0E0` (`0x00A0F0E0`) is the **only** reader of both fields, and it treats them strictly as group indices: it range-checks `v15 < 6` for `+568` and `6 <= v12 < 11` for `+572`, tags each character's `+960` with `1` or `6`, and `sub_A0E5C0` (`0x00A0E5C0`) dispatches on that tag to a per-group spawn position and facing — group 1 at `+632..+640`, group 6 at `+644..+652`, with `+4760` selecting the mirrored copies at `+572..` / `+584..`. These are the two sides' roster slots. Any statement that the header carries a match duration or a scrub-bar basis is withdrawn.

**The `6025` recording decision, exactly.** Inside `sub_818590`:

```c
if ( dword_11B69A8 != 0 )                       /* m_Replay */
  if ( *(_BYTE *)(v70 + 4830) == 0              /* special mode? */
    || (v68 = *(_DWORD *)(v69 + 4760)) != 0     /* non-home side? */
    || (v66 = *(_BYTE *)(v67 + 6744)) != 0      /* observer? */
    || v56[307] == 5 )                          /* group == 5? */
    sub_A00C90(dword_11B5ED8, 0);               /* -> do not record */
  else
    sub_A00C90(dword_11B5ED8, 1);               /* -> record */
```

`sub_A00C90` is the replay state-machine setter (`*(this + 67)`), read back by `sub_A01000`. The three observable states are `0` = off, `1` = recording, `2` = playback; `2` is set in exactly one place, `CInterfaceLayer_ReplayRoom::sub_7EC390` (`0x007EC390`), the replay-load handler which then calls `DArchive::possible_ctor_or_dtor` (the `.rep` loader, `0x00A01750`). Recording therefore begins only when `6025` takes the `else` branch, and `sub_986AA0` / `sub_A13B60` open the file only when the state is `1`.

**Frame timing lives in the frames, not the header.** Each frame is stamped at the tap: `sub_A022C0` computes `v8 = GetTickCount() - *(this + 131)` and hands `{u16 opcode, u32 len, u32 ms, blob}` to `sub_A02060`. Times are relative to `+524` and start near zero. Playback rebuilds the clock itself — `sub_A01D10` accumulates `*(this + 528) += a2 * 1000.0` and only pops a queued frame once `+584 + v12 - v9 >= +528` — so no header scalar is needed to drive a timeline. The replay entry point reads `stageId` (`sub_A02DB0`) and the containers, and never touches `+568`/`+572`.

**Container A really is the roster, and it is `138` B on the wire over a `256` B in-memory slot.** `sub_A01BF0` (`0x00A01BF0`), used on playback, copies elements with a `i << 8` stride (`v4[139] + (i << 8)`) bounded by `v4[140]` — the count word. That confirms the slot geometry independently of `sub_A037F0`, and confirms that a file written after `6025` populated the roster carries `countA = N` and `N × 138` bytes of roster. Combined with step 6 above, this also explains why the live handle is empty immediately afterwards: the roster was consumed into the file and then dropped.

**What remains genuinely open.** No `.rep` sample exists in this tree (`replay/` holds only an empty `FS.txt`), so the on-disk layout above is still a reading of the writer rather than an observation of a file. Specifically unverified: whether `countA` is non-zero in practice, i.e. whether `6025` reliably precedes court entry on every path that starts a recording.

### 12.3 Frame Records (`0x00A022C0` → `sub_A02060`)

```c
/* 0x00A022C0 -- tap called post-dispatch by the P2P RX paths */
Size = sub_C6F020(pkt);            /* = payloadLen + 5  (CPacketDecomposer::Remaining) */
v8   = GetTickCount() - *(this + 131);   /* ms since session start, NOT since last frame */
v6   = opcode;                     /* u16 */
copy = new byte[Size]; memcpy(copy, buf, Size);
idx  = sub_A03170(this + 136, 1);  /* grow vector by one 16-byte record  */
sub_A02060(record_ptr, &v6);       /* store {opcode, len=Size, delta=v8, data=copy} */
```

Three consequences that differ from a naive reading:

1. **`deltaTickMs` is cumulative-since-start, not inter-frame.** `GetTickCount() - coder[+0x131]` where `+131` is set once by `sub_A010F0`. A reader must subtract consecutive values to get frame spacing (or treat the value as an absolute timeline). Vol 8 §5.4 describes it as "measured against the previous recorded frame" — that is wrong and is corrected there.
2. **The stored payload includes the 5-byte inner header.** `Size = sub_C6F020(pkt) = payloadLen + 5`, and the copy starts at `unknown_libname_827(pkt)` = `pkt + 4` (the composer buffer), so the recorded blob is `[checksum][opcode][len][payload]` — i.e. a byte-identical copy of a valid `CPacketComposer` frame. A `.rep` player can therefore feed each frame straight into `CPacketDecomposer::sub_C6EF10` without re-framing, and the `u16 opcode` stored alongside is redundant with `blob[1..2]`.
3. **Frame order is dispatch order, and the tap is guarded three ways** (`0x00A022C0` call sites at `0x00661xxx`, `0x00668xxx`, `0x00A25xxx`):

   ```c
   if (dword_11B69A8 != 0                                  /* m_ReplaySave enabled  */
    && sub_A01000(dword_11B5ED8) == 1                       /* recorder state == 1   */
    && *(u8*)(CInfoSys + 6744) == 0)                        /* not already playing   */
     sub_A022C0(recorder, opcode, pkt);
   ```

   The `CInfoSys + 6744` clause is the anti-recursion guard: **playback never re-records**.

### 12.4 File Naming & Writer Opening (`0x00A02120`)

```c
mkdir("replay");
sub_B35C70(Destination);                       /* client root */
strcat(Destination, "\\replay\\");
sprintf(Buffer, "FsbReplay_%04d_%02d_%02d_%02d_%02d_%04d",
        (u16)a2, HIWORD(a2), HIWORD(a3), (u16)a4, HIWORD(a4), HIWORD(a5));
strcat(Destination, Buffer); strcat(Destination, ".rep");
v9 = sub_B37120(Destination);                  /* DFileWriter ctor */
v9[10] = 0;
sub_A012D0(this + 134, v9);                    /* header */
*(float*)(this + 536) = 1.1f;  *(this + 135) = 0.0f;
*(this + 142) = 0.0f;          *(this + 143) = 0.0f;
```

The six `%d` fields are calendar/clock components packed into `int` halves (`(u16)x`, `HIWORD(x)`), producing e.g. `replay\FsbReplay_2013_04_16_21_35_0412.rep`. Replay files always land in a `replay\` directory beside the client, and the `1.1f` version stamp is written twice — once through the header serialiser, once by a direct `*(float*)` store — so a reader may validate either copy.

### 12.5 Reference Codec (executed)

The frame layer was round-tripped against the `CPacketComposer` rules of Vol 1 §3.2 — the point of the test is that a `.rep` frame is a **verbatim** composer frame, so a replay reader can reuse the P2P decomposer unchanged:

```python
import struct

def compose(op, payload):                       # Vol 1 sec 3.2
    body = struct.pack("<HH", op, len(payload)) + payload
    return bytes([sum(body) & 0xFF]) + body     # checksum covers op+len+payload

def decompose(f):                               # sub_C6EF10
    if not (5 <= len(f) <= 0x4000):
        return None
    op, ln = struct.unpack_from("<HH", f, 1)
    if len(f) < 5 + ln or (sum(f[1:5 + ln]) & 0xFF) != f[0]:
        return None
    return op, f[5:5 + ln]

def write_record(op, payload, ms_since_start):  # sub_A022C0
    blob = compose(op, payload)                 # stored WITH the 5-byte header
    return struct.pack("<HII", op, len(blob), ms_since_start) + blob

def read_record(buf, off=0):                    # -> (op, payload, ms, next_off)
    op, ln, ms = struct.unpack_from("<HII", buf, off)
    blob = buf[off + 10: off + 10 + ln]
    got = decompose(blob)
    assert got is not None and got[0] == op, "corrupt .rep frame"
    return got[0], got[1], ms, off + 10 + ln
```

Executed cases (all pass): `1001` with a `9` B payload → `14` B blob, `6633` with `0` B → `5` B blob, `6621` with `48` B → `53` B blob; each round-trips through `decompose()` to the original `(opcode, payload)`.
