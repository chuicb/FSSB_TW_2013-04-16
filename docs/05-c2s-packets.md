# 05 — C2S 封包欄位解析（客戶端 → 伺服器）

> 本章**只有**已經把「寫入順序 == 線路順序」驗證過的部分才算 **[A]**。
> 方法：`CPacketComposer::possible_ctor_or_dtor_0(buf, op)` 之後的每一個
> `sub_C6F6xx(buf, value)` / `sub_C6F8xx(buf, float)` / `sub_C6F5xx(buf, u16)` /
> `sub_C6F80x(buf, u32)` 就是一個欄位，**出現順序就是封包順序**（**[A]**，見 `01-transport.md` §5）。

---

## 1. 為什麼客戶端的 C2S 比 S2C 容易還原

* 客戶端**自己組封包**：組包函式就是「欄位表」。
* 客戶端**自己不解析**自己的封包，所以 C2S 沒有「sink object」問題。
* 反之 S2C 由虛擬介面接收（`vtbl+172(op, payload, len)`），欄位散落在 sink 物件裡。

本專案共 **146 個組包點**、**106 個 C2S opcode** 有可讀欄位（`tools/layout.json`）。

---

## 2. 座標編碼：`m_Udpsizepacking`（**極重要・已完全解出**）

### 2.1 真相：只有 `dword_11B696C` 一個開關，而且預設是 **0（關）**

早期版本把這裡寫成兩個獨立開關（`dword_11B6A68` = C2S、`dword_11B696C` = S2C），
**這是錯的**。以 asm 交叉驗證後的結論（**[A]**）：

| 全域 | 真實身份 | 寫入點 | 說明 |
|---|---|---|---|
| `0x11B696C` | `CLIENTOPTION / m_Udpsizepacking` | `0x5C9A9E` | **唯一**的座標編碼開關 |
| `0x11B6A68` | **沒有任何賦值指令** | 無 | 位在 `.text` 段的 BSS 尾巴，**恆為 0** |
| `0x11B69B0` | `CLIENTOPTION / m_LogicTestMode` | `0x5C9CD8`（寫回）、`0x727490`（`TestMode` 讀入時寫 1） | 與座標**無關** |

驗證方式（可重現）：

```bash
# 1. 找誰寫過這三個全域：只有這幾個 mov ds:…,reg
objdump -d -M intel FreeStyleU_DEVM.exe | grep -E "0x11b6a68|0x11b696c" | grep -v "cmp "
#   → 5c9a87/5c9a9e(696C)  5c9cc1/5c9cd8(69B0)  727490(69B0)   ← 沒有 11B6A68 的任何寫入
# 2. 讀出 119 筆 CLIENTOPTION 對照
python3 - <<'EOF'
import re,struct
d=open('FreeStyleU_DEVM.exe','rb').read()
def cs(v):
    o=v-0x400000; return d[o:d.index(b'\0',o)].decode('latin1')
for m in re.finditer(rb"\x8b\x0d(....)\x51\x68(....)\x68(....)\xff\x15\x6c\xd1\x06\x01\xa3(....)",d,re.S):
    print(hex(struct.unpack('<I',m.group(1))[0]), cs(struct.unpack('<I',m.group(2))[0]))
EOF
```

`m_Udpsizepacking` 由 `0x5C8FB0`（一個被 `WinMain` → `0x5C9EF0` 呼叫的
`CLIENTOPTION` 載入器）從 **`.\clientoption.opt`** 讀入：

```
CLIENTOPTION\0  …  m_bIsTestOptionEabled\0  .\clientoption.opt\0  ghdtjddlf\0   ← 解密金鑰
```

* **[A]** 該載入器（`0x5C8FB9`–`0x5C9E73`）的進入點被 `jmp 0x5C9E78`（即 `ret`）**跳過**，
  只能由 `0xFE13C7` 的 `call 0x5C9EF0`（`WinMain`）進來。
* **[A]** 檔案不存在時 `GetPrivateProfileIntA` 系列回傳 0 → 全表預設 **0**。
* **[A]** 這個檔案**不在**本目錄（只有 `game.cfg`、`Option.ini`，兩者都無此欄位）。
  ⇒ 本版客戶端 `m_Udpsizepacking == 0`。

### 2.2 兩條路徑都必須實作，但正式連線只會用到一條

```
開關 == 0  →  f32 原始值（sub_C6F880 寫 / sub_C6F2C0 讀）
開關 != 0  →  u16 迷你浮點（sub_C6F5C0 寫 / sub_C6F140 讀）
```

**迷你浮點（**[A]**，`sub_9A7F70` / `sub_A424B0`，互為反函式）**：

```c
// pack：float → u16
e = ((bits & 0x7F800000) >> 23) - 127;
if (e + 7 < 0) return 0;
return ((bits & 0x7FFFFF) >> 12) | ((e + 7) << 11) | ((sign) << 15);

// unpack：u16 → float
v2 = (2 * sub_A432C0() - 1) & u;      // sub_A432C0() 恆回 1024 → v2 = 0x7FF & u
if (u == 0) return 0.0f;
return COERCE_FLOAT((v2 << 12) | ((((u & 0x7FFF) >> 11) - 7 + 127) << 23) | ((u & 0x8000) >> 15 << 31));
```

即 **1 符號 + 4 指數（bias −7）+ 11 尾數** 的 16-bit 迷你浮點。
整數 `sub_A432C0()` 是**反編譯器把常數 1024 誤判成函式**的產物，**[A]** 唯一指令是 `mov eax,0x400; ret`。

### 2.3 補上一個重要事實：有些 opcode **沒有** 雙路徑

`1001 / 1013 / 1021 / 1028 / 1018` 等「練習場（`CLogicLayer_GamePractice`）」
的組包函式只檢查 `dword_11B6A68`（恆 0），因此**永遠送 f32**，即使
`m_Udpsizepacking == 1` 也一樣。對照表：

| opcode | 檢查的全域 | 實際行為 |
|---|---|---|
| 1001, 1013, 1021, 1028, 1018（練習場） | `dword_11B6A68` | **永遠 f32** |
| 1003, 1007, 1008, 1011, 1012, 1015, 1022, 1023, 1025, 1031, 1033, 1034, 1040, 1043 … | `dword_11B696C` | 依 `m_Udpsizepacking` |

> **[A]** 由 119 筆 CLIENTOPTION 對照 + `objdump` 寫入點掃描確定；
> 分類依據是「該函式內 `cmp ds:全域,0` 的位址」。

### 2.4 伺服器實作建議

```ts
// 依 opcode 決定座標格式；不要假設「整場只有一種」
const F32_ALWAYS = new Set([1001, 1013, 1018, 1021, 1028]);

function coordCodec(op: number, packing: boolean) {
  return (packing && !F32_ALWAYS.has(op))
    ? { size: 2, write: writeMiniFloat, read: readMiniFloat }
    : { size: 4, write: writeF32,       read: readF32 };
}
```

* 握手後**不要**去問客戶端「你用哪種模式」——**沒有任何封包攜帶這個資訊**（**[A]**：
  `m_Udpsizepacking` 只在本機檔案裡，見 `12-open-questions.md` Q5）。
* 預設 `packing = false`（f32）。若日後支援正式版 `clientoption.opt`，
  再依檔案內容切換。
* 兩條路徑都要有單元測試：`pack(unpack(x)) ≈ x`（尾數 11 bits ⇒ 相對誤差 < 2⁻¹¹）。

### 2.5 `CLIENTOPTION` 全表（119 個選項）★ 新增

`0x5C8FB0` 把 ``.\clientoption.opt`` 的每個鍵綁到一個 `0x11B67F0`–`0x11B6A04`
的全域。這張表是**所有「版本差異 / 地區差異」旗標的唯一來源**，
伺服器若要重現特定版本行為，就是要調這些值。

**這張表是機器產生的 —— 請勿手改**：

```bash
python3 tools/clientoption.py          # 印出全表 + 驗證 11B6A68 恆為 0
python3 tools/clientoption.py --json   # → tools/clientoption.json
```

| 全域 | 鍵名 | 全域 | 鍵名 |
|---|---|---|---|
| `1B67F0` | m_Client_pak_use | `1B68F0` | m_Hackshielduserutil |
| `1B67F4` | m_bIsTestOptionEabled | `1B68F4` | m_Hidecash |
| `1B67F8` | m_bIsAdvertisementEnabled | `1B68F8` | m_Hidepbuttonincharinfo |
| `1B6800` | m_bIsEchoPacketEnabled | `1B68FC` | m_Itemlock |
| `1B6804` | m_b3SecViolation | `1B6900` | m_Pauseitem |
| `1B6814` | m_Airball | `1B6904` | m_Privateroomview |
| `1B6818` | m_Bandwidthcheck | `1B6908` | m_Publisher |
| `1B681C` | m_Bannermode | `1B690C` | m_Readybutton |
| `1B6820` | m_Basicskillslotextension | `1B6910` | m_Specialteam |
| `1B6824` | m_Belittlenormalchat | `1B6914` | m_Statnum12 |
| `1B6828` | m_Blockeddunklocusmod | `1B6918` | m_Versioncheck |
| `1B682C` | m_Blockedshootlocusmod | `1B691C` | m_3pointshootprob |
| `1B6830` | m_Clubbutton | `1B6920` | m_Collisionslowcheck |
| `1B6834` | m_Decreasenicepassprob | `1B6924` | m_Courticoninvisible |
| `1B6838` | m_Dreamaifile | `1B6928` | m_Lagpivotend |
| `1B683C` | m_Driveinteamcheck | `1B692C` | m_Macrochatforcash |
| `1B6840` | m_Extendroompositionset | `1B6930` | m_Taiwanbalance |
| `1B6844` | m_Hsserverinterlock | `1B6934` | m_Taiwandivanim |
| `1B6848` | m_Hsupdateex | `1B6938` | m_Cashchargeweblink |
| `1B684C` | m_Hsconfignouse | `1B693C` | m_Defaultwindowmode |
| `1B6850` | m_Ingameadvantage | `1B6940` | m_Gacha |
| `1B6854` | m_Instanttournament | `1B6944` | m_Removeclubtatoopoint |
| `1B6858` | m_Interceptloseballevent | `1B6948` | m_Weblogin |
| `1B685C` | m_Intro | `1B694C` | m_Extendplaybgm |
| `1B6860` | m_Korlogic | `1B6950` | m_Fullcourtchange |
| `1B6864` | m_Koreafatigue | `1B6954` | m_Skillslot10addbugbix |
| `1B6868` | m_Levelemblem | `1B6958` | m_Thailoading |
| `1B686C` | m_Matchmaking | `1B695C` | m_Thairesultppl |
| `1B6870` | m_Maxshootprob | `1B6960` | m_Clubbuttonoff |
| `1B6874` | m_Newusersupport | `1B6964` | m_Clubresourceoff |
| `1B6878` | m_Reverseepisode | `1B6968` | m_Eportscardoff |
| `1B687C` | m_Observer | `1B696C` | **m_Udpsizepacking** ★ |
| `1B6880` | m_Quickjoin | `1B6970` | m_Onemanteam |
| `1B6884` | m_Shout | `1B6974` | m_SequentPopup |
| `1B6888` | m_Specialcharleveldivision | `1B6978` | m_EmoticonDefaultOn |
| `1B688C` | m_Specialsoundoff | `1B697C` | m_AlphabetUse |
| `1B6890` | m_Useresultex | `1B6980` | m_ChinaBackground |
| `1B6894` | m_Veil | `1B6984` | m_ChinaMDHackProtect |
| `1B6898` | m_Windowfullmodequickchange | `1B6988` | m_StealCompetitionLoseBallEvent |
| `1B689C` | m_Wintertest | `1B698C` | m_LowJumpRebound |
| `1B68A0` | m_Wondergirls | `1B6990` | m_Interceptloseballevent2 |
| `1B68A4` | m_Runandgun | `1B6994` | m_TwoStepModify |
| `1B68A8` | m_Sosimblock | `1B6998` | m_TurnAroundFadeAwayModify |
| `1B68AC` | m_Banneduserchat | `1B699C` | m_DoubleClutch2Modify |
| `1B68B0` | m_Billingerror | `1B69A0` | m_TipInModify |
| `1B68B4` | m_Cashbuttonoff | `1B69A4` | m_PowerForwardBalance |
| `1B68B8` | m_Channellistpage | `1B69A8` | m_Replay |
| `1B68BC` | m_Characterlock | `1B69AC` | m_KBLCharacter |
| `1B68C0` | m_Chatclipboard | `1B69B0` | **m_LogicTestMode** ★ |
| `1B68C4` | m_Chinabalance | `1B69B4` | m_FullObserver |
| `1B68C8` | m_Chinafatigue | `1B69B8` | m_NewBMVIP |
| `1B68CC` | m_Chinalogic | `1B69BC` | m_RankingResetItem |
| `1B68D0` | m_Chinarookie | `1B69C4` | m_ShoutLengthLimitBugFix |
| `1B68D4` | m_Chinashout | `1B69C8` | m_JapanIdolTeam |
| `1B68D8` | m_Chinabugfixlogic | `1B69D4` | m_GamemodeUnion |
| `1B68DC` | m_Chnppladidas | `1B69E0` | m_CrashReport_use |
| `1B68E0` | m_Clubleagueresult | `1B69E4` | m_release_complex_operation |
| `1B68E4` | m_Createcharlevel | `1B69E8` | m_hackShield_off |
| `1B68E8` | m_Edittextbox | `1B6A00` | m_DivideAnimation |
| `1B68EC` | m_Gmfunction | | |

> ★ = 與連線協定直接相關的兩個。
> **[A]** 由 `0x5C8FB9`–`0x5C9E73` 的
> `push <key>; push "CLIENTOPTION"; call GetPrivateProfileIntA; mov ds:<全域>,eax`
> 樣板機器抽出，**119/119 全部解析成功、零缺漏**。

對伺服器實作最相關的幾項：

| 鍵 | 影響 |
|---|---|
| `m_Udpsizepacking` | 座標 u16 / f32（§2.1–2.4） |
| `m_LogicTestMode` | 1 → 明文封包、免登入直進遊戲（`TestCharData.xml` 路徑） |
| `m_bIsEchoPacketEnabled` | 是否把收到的封包原樣回送（開發用） |
| `m_b3SecViolation` | 斷線寬限 |
| `m_hackShield_off` | 關閉 HackShield（`WinMain` `0x5CA0BD` 之後判斷） |
| `m_GamemodeUnion` | 是否啟用「聯盟模式」介面 |
| `m_Observer` / `m_FullObserver` | 觀戰者模式 |

---

## 3. 遊戲內 C2S 全表（1000–1244）

「大小」= 壓縮模式下的位元組數（`tools/build_fields.json`）。

| op | 大小 | 欄位 | 組包函式 | 語意 |
|---:|---:|---|---|---|
| **1000** | 20 | `u32 charID; u32 animID; f32 x; f32 y; f32 z` | `sub_990EE0` / `sub_A1AFF0` | **CHARACTER_MOVE** — 角色移動（客戶端回報位置） |
| **1001** | 9 | `u8 charID; u8 dir; u8 state; u16 x; u16 y; u16 z` | `sub_990FD0` / `sub_A1B160` | 移動結束／轉向 |
| **1003** | 21 | `u8 a;u8 b;u8 c;u8 d;u8 e;` + `u16 ×8` + `u8 f` | `sub_9940A0` / `sub_A241D0` | 動作（投籃/傳球…） |
| **1004** | 7 | `u8×3, u16×2` | `sub_9943F0` | |
| **1007** | 18 | `u8×3, u16×3, u32 animID, u8×5` | `sub_991450` / `sub_A1BDA0` | 動作 + 動畫 ID |
| **1008** | 22 | `u8×7, u16×8, u8` | `sub_991AE0` / `sub_A1D400` | 跳躍／灌籃 |
| **1009** | 9 | `u8×5, u16×2` | `sub_994570` | 碰撞 |
| **1011** | 14 | `u8×4, u16×5` | `sub_991ED0` | 撿球 |
| **1012** | 8 | `u8×4, u16×2` | `sub_992870` | |
| **1013** | 8 | `u8×4, u16×2` | `sub_9912B0` | |
| **1015** | 7 | `u8×3, u16×2` | `sub_994730` | |
| **1016** | 10 | `u8×4, u16×3` | `sub_992460` | |
| **1017** | 20 | `u8×4, u16×8, u8` | `sub_992130` | |
| **1018** | 21 | `u8×4, u16×9` | `sub_A1F5A0` | |
| **1019** | 7 | `u8×3, u16×2` | `sub_9926B0` | |
| **1020** | 9 | `u8×3, u16×3` | `sub_992A30` | |
| **1021** | 14 | `u8×4, u16×5` | `sub_992C10` | |
| **1022** | 10 | `u8×4, u16×3` | `sub_992E80` | |
| **1023** | 9 | `u8×3, u16×3` | `sub_993060` / `sub_993220` | |
| **1024** | 9 | `u8×3, u16×3` | `sub_A213A0` | |
| **1025** | 8 | `u8×4, u16×2` | `sub_9935A0` | |
| **1026** | 9 | `u8×3, u16×3` | `sub_9938E0` | |
| **1027** | 9 | `u8×3, u16×3` | `sub_993AA0` | |
| **1028** | 7 | `u8×3, u16×2` | `sub_991160` | |
| **1029** | 24 | `u32×3, f32×3` | `sub_9919E0` | 球的位置（uncompressed only） |
| **1030** | 32 | `u32×2, f32×6` | `sub_9916E0` | 兩個角色位置 |
| **1031** | 7 | `u8×3, u16×2` | `sub_993C60` | |
| **1032** | 2 | `u8×2` | `sub_993E70` | |
| **1033** | 7 | `u8, u16×3` | `sub_993F20` | |
| **1034** | 9 | `u8×3, u16×3, u8` | `sub_991800` | |
| **1035** | 2 | `u8×2` | `sub_990E30` | |
| **1036** | 28 | `u32, f32×6` | `sub_A1AAD0` | |
| **1038** | 15 | `u8×3, f32×3` | `sub_A1D070` | |
| **1039** | 15 | `u8×3, f32×3` | `sub_A22430` | |
| **1040** | 9 | `u8×3, u16×3` | `sub_9933E0` | |
| **1041** | 7 | `u8×3, u16×2` | `sub_A1BA90` | |
| **1042** | 10 | `u8×4, u16×3` | `sub_A1DB00` | |
| **1043** | 8 | `u8×4, u16×2` | `sub_993740` | |
| **1044** | 10 | `u8×4, u16×3` | `sub_A1DEB0` | |
| **1045** | 2 | `u8×2` | `sub_A38DF0` | |
| **1046** | 2 | `u8×2` | `sub_A38ED0` | |
| **1047** | 2 | `u8×2` | `sub_A40FE0` | |
| **1060** | 7 | `u8×3, f32` | `sub_A1CF10` | |

> **注意**：`1000` 的第一個 `u32` 在 `sub_A1AFF0` 裡是
> `ExecutingProxy`（＝如果拿不到角色就用「自己」當 charID），
> 第二個 `u32` 是 `a6`（動畫/動作 ID）。**兩者都是「ID」不是座標。**

### 3.1 交叉驗證結果（S2C 解析 vs C2S 組包）

把 `CLogicLayer_Game::sub_A25300` 的各 handler 的**讀取序列**與上表比對，
**38 個 opcode 完全一致**，9 個不一致（皆已解釋）：

| op | 差異 | 原因 |
|---|---|---|
| 1029 / 1030 | C2S 用 `u32` 讀 ID，S2C 用 `f32` 讀 | 同一個欄位在兩端型別不同（ID vs 座標） |
| 1027 | S2C 多 1 個 `u16` | 伺服器廣播時多帶一個欄位，客戶端組包時不送 |
| 1031 | S2C 多 1 個 `u32` | 同上 |
| 1042 / 1044 | S2C 少 1 個 `u16` | S2C 版本精簡 |
| 1101 / 1102 / 1103 | 完全不同 | 這三個是**教練/觀戰模式**（不同系統） |

> 這就是為什麼「C2S 與 S2C 的 opcode 表不能假設對稱」。
> 但對 40 個移動/動作 opcode 而言，**兩端欄位順序一致**，可直接共用一套序列化器。

---

## 4. 大廳／系統 C2S（非遊戲內）

以下 opcode 的 payload 直接由 `CPacketComposer` 組出，**沒有**壓縮座標分支。

| op | 大小 | 欄位 | 函式 | 語意 |
|---:|---:|---|---|---|
| **10** | 0 | — | `sub_C72AF0` | 上線通知（`01-transport.md` §3） |
| **11** | ≥16 | `u8 flag; u8 unk; u8 skey?; u32 skey; u32 ckey`（偏移見 §5） | `sub_C72AF0` | **C2S_KEY** |
| **1035** | 2 | `u8, u8` | `sub_A1AE70` | |
| **1230 / 1231** | 1 | `u8` | `sub_A38CA0` / `sub_A4CEE0` | |
| **1240 / 1241** | 3 | `u8×3` | `sub_A39400` / `sub_A4D080` | |
| **1242** | 7 | `u8,u8,u8,u16,u16` | `sub_A1F1B0` | |
| **1243** | 3 | `u8×3` | `sub_A1F4E0` | |
| **1244** | 2 | `u8, u8` | `sub_A15380` | |
| **1300** | 4 | `u8×4` | `sub_A1C920` / `sub_A4D770` | |
| **1301** | 1 | `u8` | `sub_9948B0` | |
| **1304 / 1305** | 2 | `u8, u8` | `sub_A38D40` / `sub_A4CFA0` | |
| **6500** | 36 | `u32×2, f32×7` | `sub_A4BC00` | 街頭球場（PG）位置 |
| **6501** | 25 | `u32×2, f32×3, u32, u8` | `sub_A4BB00` | PG 動作 |
| **6600** | 16 | `u32×4` | `sub_A46110` | |
| **6601** | 48 | `u32×12` | `sub_A468A0` | |
| **6602** | 16 | `u32×3, f32` | `sub_A47220` | |
| **6603** | 8 | `u8×8` | `sub_A47360` | |
| **6604 / 6605 / 6607 / 6610 / 6611 / 6631** | 4 | `u32` | `sub_A476A0` 等 | 單一 ID 請求 |
| **6617** | 8 | `u32×2` | `sub_A47920` | |
| **6619** | 4 | `u32` | `sub_A46070` | |
| **6620 / 6632** | 4 | `u32` | `sub_981440` / `sub_9814E0` | |
| **6621 / 6622 / 6623** | 8 | `u32×2` | `sub_981580` / `sub_981670` / `sub_A388F0` | |
| **6633** | 4 | `u8×4` | `sub_9848B0` | |
| **6702** | 8 | `u8×4, u32` | `sub_A37650` | **PG 相關** |
| **6703** | 2 | `u8, u8` | `sub_A37780` | |
| **6704** | 7 | `u8×3, u32` | `sub_A378D0` / `sub_A37AD0` | **C2H_PG_GAMEREADY** |
| **6705** | 1 | `u8` | `sub_A37830` | |
| **20005** | 4 or 8 | 遊戲內心跳 `u32 roundRobin`；PG 版 `u32 tickCount` + `u32` 回音 | `sub_A15760`(4) / `sub_A4CDC0`(8) | 兩種格式並存 |
| **32118** | 12 | `u16 failedOp; i32 ret; i32 wsaError` | `sub_C6E650` | 錯誤回報 |
| **40001** | 8 | `u32 opcode(10/11/…); i32 value` | `sub_AE80A0` 一帶 | 俱樂部/公告 |

---

## 5. `opcode 11`（C2S_KEY）精確位移

從 `sub_C72AF0` 反組譯（**[A]**，見 `01-transport.md` §3）：

| 位移 | 大小 | 內容 |
|---|---|---|
| 0 | 1 | `0x01`（固定） |
| 1 | 1 | 保留 |
| 2 | 1 | 保留 |
| 3 | 4 | **`skey`**（客戶端產生的 session key） |
| 7 | 4 | **`ckey`** |
| 11 | 5 | 保留/0 |
| 16 | … | （payload 長度至少 16） |

---

## 6. `opcode 1003` / `1023`（登入 / 帳號資訊）— **最重要的 C2S**

`sub_5F5330(this, char a2)`（**[A]** 完整反編譯），**同一個函式依 `a2` 送 1003 或 1023**：

```c
Src  = LogicLayer + 1416;        // 帳號緩衝
v10  = LogicLayer + 4056;        // 角色資料
strcpy(v11, "A187FC0631150D53"); // 16-byte 常數（版本/保護）
memcpy(v13,      Src,      0x29);            // [0..40]   帳號區 (41 bytes)
*(u32*)&v13[41] = ((u32*)Src)[611];          // [41..44]  4 bytes
memcpy(&v13[45], Src+2448, 0x15);            // [45..65]  21 bytes
*(u32*)&v13[66] = ((u32*)Src)[659];          // [66..69]  4 bytes
memcpy(&v13[70], v10+1,    0x0F);            // [70..84]  15 bytes（角色名）
memcpy(&v13[85], Src+41,   0x21);            // [85..117] 33 bytes
memcpy(&v13[118],Src+2197, 0x21);            // [118..150] 33 bytes
memcpy(&v13[151],Src+111,  0x25);            // [151..187] 37 bytes
memcpy(&v13[188],v11,      0x11);            // [188..204] 17 bytes（常數字串）
sub_5A7E70(Src, Destination);                // 產生 21-byte 機器指紋
```

之後：

```c
if (a2 != 0) {                       // → opcode 1003
    inet_ntoa(local_ip)  → 16 bytes  // 客戶端本機 IP 字串
    u32 v8 (Src+5600)                // 4 bytes
    memcpy(Destination, 21)          // 21 bytes 指紋
    send(1003, ...)
} else {                             // → opcode 1023
    u32 v8 + 21-byte 指紋
    send(1023, ...)
}
```

| op | payload |
|---|---|
| **1003** | `char[16] ipString` + `u32 key` + `char[21] fingerprint` + （**前置** `v13[205]` 一起送，因為 `(_BYTE*)v9 - v13` 從 `v13` 起算） |
| **1023** | `u32 key` + `char[21] fingerprint` |

> **結論（[A]）**：`v13[205]` 是 **1003/1023 的共同前綴**，205 bytes：
> 41 + 4 + 21 + 4 + 15 + 33 + 33 + 37 + 17 = 205。
> 也就是 **1003 的完整長度 = 205 + 16 + 4 + 21 = 246 bytes**，
> **1023 = 205 + 4 + 21 = 230 bytes**。
>
> 這個 205-byte 結構就是「帳號 + 密碼雜湊 + 版本 + 機器指紋」的複合結構。
> 伺服器只需驗證**前 41 bytes（帳號）**，其餘可忽略但**必須接受該長度**。

---

## 7. 尚未還原的 C2S opcode

`tools/c2s.json` 記錄了 **410 個 C2S opcode**，但有欄位資訊的只有 **106 個**。
剩下的 304 個是：

1. `sub_C6E600(op, len, buf)` 直呼、payload 由 `_DWORD v[2048]` 陣列手動填 → 需人工逐一看；
2. 由 `sub_C6E700` / `sub_C6E650` 包裝的錯誤回報；
3. 迷你遊戲/俱樂部的特定請求。

**優先順序**（實作伺服器前必補）：

| 順序 | opcode | 理由 |
|---|---|---|
| 1 | 1003 / 1023 | 登入，**已還原** |
| 2 | 6006 / 6007 | 選伺服器 |
| 3 | 6038 / 6069 / 6101 / 6151 | 選角 |
| 4 | 5001 | 聊天（已還原） |
| 5 | 6078 | InterLayer 查詢 |
| 6 | 6704 / 6702 / 6703 / 6705 | PG 球場 |
| 7 | 8001–8099 | 俱樂部 |
| 8 | 9001–9099 | VSLobby |
| 9 | 15001–15021 | 任務 |

工具：`python3 tools/layout.py` 會重新產生 `tools/layout.json`（146 組包點全欄位）。
