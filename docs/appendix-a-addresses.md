# 附錄 A — 位址 ↔ 語意對照表

> 全部位址都是**虛擬位址（VA）**；此 PE 的 `file offset == VA - 0x400000`，
> 可直接用 `xxd -s $((0xADDR-0x400000))` 或
> `python3 tools/xr.py 0x00ADDR 1` 取出。
>
> 「對照表」用 `tools/decls.json`（59,141 筆）自動產生，可用 `tools/xr.py` 複查。

---

## A.1 傳輸層（`docs/01-transport.md`）

| 位址 | 反編譯簽章 | 語意 |
|---|---|---|
| `00C72710` | `int sub_C72710(int this, char *cp, u_short a3)` | **Connect**（送出 op 10） |
| `00C71FA0` | `int sub_C71FA0(int this)` | **RecvPoll**（環形緩衝 `recv`） |
| `00C72330` | `int sub_C72330(int this, _WORD*, _WORD*, char*)` | **Framing**（切出一個封包） |
| `00C72AF0` | `int sub_C72AF0(int this, i16 op, u16 len, void *data, int*)` | **Send** |
| `00C728F0` | `int sub_C728F0(int this)` | **Disconnect**（注入 op 5） |
| `00C72F40` | `int CTCPClient::ProcessCoderPacket(int this, i16 op, u16 len…)` | **ProcessCoderPacket**（唯一有真名者） |
| `00C78ED0` | `CWSASocket::possible_ctor_or_dtor` | CreateSocket |
| `00C790A0` | `BOOL sub_C790A0(SOCKET, …)` | Setsockopt（RCVBUF 81960 / SNDBUF 245880） |
| `00C781E0` | `int sub_C781E0(SOCKET fd, int *a2, u32 a3)` | select wrapper |

## A.2 加解密（`docs/02-crypto.md`）

| 位址 | 簽章 | 語意 |
|---|---|---|
| `00C73070` | `int CTCPPacketCoder::InitializeInstance(int this, int skey, int ckey)` | **金鑰排程**（唯一有真名者）→ 呼叫 `C733E0/C73400/C73420/C73480` |
| `00C733E0` | `sub_C733E0(this, v)` | `coder[+0x04] = v`（**send_enable**） |
| `00C73400` | `sub_C73400(this, v)` | `coder[+0x08] = v`（**recv_enable**） |
| `00C73420` | `sub_C73420(this, skey)` | `coder[+0x3C]=skey`；`[+0x18]=rotl32(skey^0x1DA2C7,25)` |
| `00C73480` | `sub_C73480(this, ckey)` | `coder[+0x34]=ckey`；展開 `K/E/D` 與全部金鑰 |
| `00C78E50` | `BOOL sub_C78E50(this, seq)` | CheckTag（`++[0x90] == K^seq`） |
| `00C78E90` | `sub_C78E90(this)` | 推進 C2S 序號（`++[0x8C]`，`[0x24]=K^[0x8C]`） |
| `00C78740` | `int sub_C78740(int this, char *Src, u16 a3, int a4, u16 a5, int)` | **Decode**（S2C 解密 + tag 檢查） |
| `00C78BA0` | `int sub_C78BA0(int this, _WORD *a2, u16 a3)` | **Encode**（C2S 加密） |
| `00C78660` | — | CheckTag |
| `00C73070` 內部 | `sub_5C8D60` → `1161474809` | 握手常數 `0x453AB2F9` |
| 同上 | `394193426` | 握手常數 `0x177EEA12` |

## A.3 明文框架（`docs/01-transport.md` §5）

| 位址 | 簽章 | 語意 |
|---|---|---|
| `00C6EEF0` | `int sub_C6EEF0(_DWORD *this)` | Decomposer::IsValid |
| `00C6EF10` | `int sub_C6EF10(int this, void *Src, u16 a3)` | **Decomposer::Load**（驗 checksum，`5 ≤ n ≤ 0x4000`） |
| `00C6EFD0` | `sub_C6EFD0(this)` | Rewind（`pos = 5`） |
| `00C6EFF0` | `i16 sub_C6EFF0(int this)` | 取 opcode（`+5`） |
| `00C6F050` | `i16 sub_C6F050(int this)` | 取 payload 長度（`+7`） |
| `00C6F530` | `int sub_C6F530(int this, void *Src, size_t Size)` | **Composer::Append** |
| `00C6E600` | `int sub_C6E600(i16 op, u16 len, void *data)` | **Send::Raw**（C2S 統一入口） |
| `00C6E650` | `int sub_C6E650(i16 op, i16 ret, int a3, int a4)` | **Send::Error**（op 32118） |
| `00C6E700` | `int sub_C6E700(struct sockaddr *name)` | GetSockAddr |

### A.3.1 讀取原語（S2C / C2S 解析）

| 位址 | 讀出 | 大小 |
|---|---|---|
| `00C6F0E0` | u8 | 1 |
| `00C6F140` | u16 | 2 |
| `00C6F1A0` | u32 | 4 |
| `00C6F200` | u32 | 4（別名） |
| `00C6F260` | f32 | 4 |
| `00C6F2C0` | f32 | 4（別名） |
| `00C6F320` | u8 | 1（別名） |
| `00C6F080` | blob | `memcpy(n)` |

### A.3.2 寫入原語（C2S 組包）

| 位址 | 寫入 | 大小 |
|---|---|---|
| `00C6F680` / `00C6F8C0` / `00C6F640` | u8 | 1 |
| `00C6F5C0` / `00C6F600` | u16 | 2 |
| `00C6F780` / `00C6F800` / `00C6F740` / `00C6F6C0` / `00C6F700` / `00C6F7C0` | u32 | 4 |
| `00C6F880` / `00C6F840` | f32 | 4 |

## A.4 座標壓縮

| 位址 | 簽章 | 語意 |
|---|---|---|
| `009A7F70` | `int sub_9A7F70(int f32bits)` | **PackCoord**（f32 → u16 迷你浮點） |
| `00A424B0` | `double sub_A424B0(u16)` | **UnpackCoord**（u16 → f32） |
| `00A432C0` | `int sub_A432C0()` | 回傳 `1024`（= 2^10，尾數位數） |

## A.5 分發器

| 位址 | 簽章 | opcode 數 | 語意 |
|---|---|---:|---|
| `00A60CD0` | `_BYTE *sub_A60CD0(int this, int a2)` | 217 | **CLogicLayer_VSLobby::Dispatch** |
| `00A25300` | `void CLogicLayer_Game::sub_A25300(int*, u16, char*)` | 260 | **CLogicLayer_Game::Dispatch** |
| `00A4BE60` | `void sub_A4BE60(_DWORD *a1, …)` | 72 | CLogicLayer_Practice::Dispatch |
| `00A65900` | — | 102 | 迷你遊戲（大廳） |
| `00A64710` | — | 205 | 迷你遊戲（內部） |
| `00A65600` | — | 203 | 迷你遊戲（內部 2） |
| `005ECE70` | `void sub_5ECE70(_DWORD **this, u16 a2, i16 *Src, u16 a4)` | ~55 | **CInterfaceLayer::Dispatch** |
| `005EB290` | `void sub_5EB290(const char ****this, u16 a2, int *a3, u16 a4)` | 66 | CInterfaceLayer::Dispatch2 |
| `00A5E4E0` | `void CLogicLayer_VSLobby::sub_A5E4E0(int this, float a2)` | — | **每 frame 呼叫** |

## A.6 球賽邏輯（`docs/06-game-sync.md`）

| 位址 | 簽章 | 語意 |
|---|---|---|
| `00A17310` | `void sub_A17310(int this, int charID, int actionOp)` | **OnHaveBallTurn**（球權樞紐） |
| `00A3A220` | `int sub_A3A220(int this, _DWORD *a2)` | **S2C 6708 球場完整狀態** |
| `00A1B370` | `char sub_A1B370(…)` | S2C 1001 |
| `00A245B0` | `_BYTE *sub_A245B0(…)` | S2C 1003 |
| `00A30320` | `void sub_A30320(int *this, _DWORD *a2)` | S2C 1101（UserLogin） |
| `00A30B50` | `void sub_A30B50(_DWORD *this, _DWORD *a2)` | S2C 1102（UserLogout） |
| `00A30BF0` | `void sub_A30BF0(int *this, _DWORD *a2)` | S2C 1103（UserRequest） |
| `00A27E80` | `sub_A27E80(this, a2)` | S2C 20005（ping） |
| `00A27F70` | `sub_A27F70(this, a2)` | S2C 20006（pong） |
| `00A15760` | `void CLogicLayer_Game::sub_A15760(int, int, float)` | C2S 20005 組包 |
| `00579380` | `int *sub_579380(_DWORD *this, int a2, int a3, int a4, char a5)` | CWorld::CreateCharacter |
| `0057B2B0` | `int sub_57B2B0(_DWORD *this, int a2)` | CWorld::FindCharacter（by ID） |
| `0057B400` | `int sub_57B400(_DWORD *this, int a2)` | CWorld::FindCharacter2（by slot） |
| `00549600` | `int sub_549600(_DWORD *this, const void *a2)` | EventQueue::Push |
| `005499F0` | `int sub_5499F0(_DWORD *this, _DWORD *a2)` | EventQueue::Push2 |
| `0054BA40` | `void *sub_54BA40(int, void *a2, const void *a3)` | EventQueue::SetEvent |

## A.7 大廳（`docs/04-s2c-packets.md`）

| 位址 | 對應 opcode | 語意 |
|---|---|---|
| `00A71AC0` | S2C **1024** | Process_UserCertResult2 |
| `00A68840` | S2C 5002 | 角色/名稱資訊 |
| `00A68700` / `00A687F0` | S2C 5552 / 5562 | 俱樂部 |
| `00A6C920` | S2C 6007 | 伺服器狀態 |
| `00A72440` | S2C 6009 | League |
| `00A6C560` | S2C 6039 | 好友 007 |
| `00A65CA0` | S2C 6077 | |
| `00A72F90` | S2C **6082** | Process_EnterChannel |
| `00A71A60` | S2C 6122 | （轉送給 interface 6122） |
| `00A65D30` | S2C **6140** | Process_ChangeItemInfoApply |
| `00A66810` / `00A665F0` / `00A665A0` | 6331 / 6336 / 6340 | 好友 |
| `00A672D0` / `00A679D0` / `00A670C0` / `00A677C0` | 6344–6350 | 好友狀態 |
| `00A67EC0` / `00A68290` / `00A68380` / `00A685E0` | 6381–6392 | **HackShield** |
| `00A73FE0` | S2C **8304** | 3 × i32 |
| `00A65B80` | S2C **9101** | 賽季切換 |
| `00A6A040` | S2C **9111** | **ProcessTCPPacket_CharacterInfo** |
| `00A71950` | S2C 9142 | NPCMove |
| `00A71550` | S2C 9143 | NPCMoveEnd |
| `00A68BA0` / `00A68E50` | S2C 9157 / 9158 | 聊天 |
| `00A6F3E0` / `00A6FAA0` / `00A6EDE0` / `00A6EBF0` / `00A701B0` | 15008–15021 | 任務 |
| `00A70070` | 15010 / 15005 / 15006 | 任務轉發 |

## A.8 登入 / 帳號（`docs/05-c2s-packets.md` §6）

| 位址 | 簽章 | 語意 |
|---|---|---|
| `005F5330` | `int sub_5F5330(_DWORD **this, char a2)` | **送 op 1003（a2≠0）/ 1023（a2==0）** |
| `005A7E70` | `sub_5A7E70(src, dst)` | 產生 21-byte 機器指紋 |
| `005F5210` | `int sub_5F5210(_DWORD **this)` | 送 op 6078（InterLayer 查詢） |
| `005F4750` / `005F4A70` / `005F4B70` | — | op 15004/15009/15015 |
| `00A70250` | `_BYTE *sub_A70250(char *Str)` | **除錯後門**：op 15018/15019/15020 |

## A.9 系統 / 全域旗標（`docs/08-objects.md` §9）

| 位址 | 語意 |
|---|---|
| `011B69B0` | **TestMode**（=1 → 明文封包） |
| `011B696C` | **唯一的座標編碼開關** = `m_Udpsizepacking`（寫入點 `0x5C9A9E`） |
| `011B6A68` | **恆為 0**（無賦值指令） |
| `011B6A6C` | 讀取相機欄位 |
| `011B687C` | 封包轉錄（replay） |
| `011B69A8` | AI 模式 |
| `011B6960` | 顯示 `button_club` |
| `011B6968` | 顯示 `button_gacha` |
| `011B6970` | 俱樂部公告狀態 |
| `011B68B4` | 顯示儲值按鈕 |
| `011B5ED8` | AI 物件（`sub_A01000`） |
| `012085A0` | 除錯 log 物件（`sub_FD6D50`） |

---

## A.10 工具對照

| 想做的事 | 指令 |
|---|---|
| 取函式 | `python3 tools/xr.py 0x00ADDR 1` |
| 找呼叫點 | `python3 tools/callers.py sub_XXXXXX 30` |
| 重抽 C2S 欄位 | `python3 tools/layout.py` |
| 重抽 S2C 分派 | `python3 tools/dispatch2.py` |
| 重抽大廳 S2C 欄位 | `python3 tools/lobby_fields.py` |
| 重抽型別/消費方式統計 | `python3 tools/s2c_survey.py` |
| 密碼模型驗證 | `python3 tools/wire.py`（**權威**；`tools/sched.py` 已作廢） |
| 函式名索引 | `tools/decls.json`（59,141 筆） |
