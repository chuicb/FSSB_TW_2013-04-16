# 08 — 客戶端物件記憶體佈局（逆向用索引）

> 這章的目的是讓你能**自己繼續逆向**：知道 `this+xxx` 是什麼，
> 就能讀懂 handler 在做什麼。所有位移都是 **[A]**（從 `this` 是 `int` 的函式直接讀出）。

---

## 1. `CTCPClient`（`sub_C72xxxx` 家族）

| 位移 | 型別 | 內容 |
|---:|---|---|
| `+0x00` | vtbl | |
| `+0x04` | i32 | **`connected`**（0 = 未連線；`sub_C71FA0` 開頭檢查） |
| `+0x08` | ptr | `CWSASocket*`（`unknown_libname_837` 取得 raw `SOCKET`） |
| `+0x0C` | | `SOCKADDR_IN`（`sub_C6E700(&name)` 取得） |
| `+0x1E` | char[32768] | **接收環形緩衝**（`this+30`，長度 `0x8000`） |
| `+0x801E` | u16 | `rd`（讀取指標／已消費位元組） |
| `+0x8020` | u16 | `avail`（可用位元組） |
| `+0x8024` | | `CPacketDecomposer`（明文解包器，見 §3） |
| `+0x8054` | | `CTCPPacketCoder`（加解密器，見 §2） |
| `+0x81A4` | | 讀取鎖（`CRITICAL_SECTION`） |
| `+0x81C0` | | 寫入鎖 |
| `+0x8200` | | 待送 deque |

### 1.1 環形緩衝演算法（**[A]** `sub_C71FA0`）

```c
v3  = avail + rd;                       // 已用位元組
len = 0x8000 - v3;                      // 可寫長度
if (v3 >= 0x8000) len += rd;            // 回繞
v7  = (char*)this + ((rd + avail) & 0x7FFF) + 30;
v15 = recv(sock, v7, len, 0);
avail += v15;
```

→ 這是**標準的環形緩衝**，`rd + avail` 超過 0x8000 時回繞。
**實作 TypeScript 版時，直接用 Node 的 `net.Socket` 就不需要這個**，
但要保留「一次 `recv` 可能只有部分封包」的處理（見 `01-transport.md` §4）。

---

## 2. `CTCPPacketCoder`（`+0x8054`，共 0x150 bytes）

| 位移 | 型別 | 內容 |
|---:|---|---|
| `+0x04` | u32 | **`send_enable`**（`sub_C733E0`；`sub_C78BA0` 的閘門） |
| `+0x08` | u32 | **`recv_enable`**（`sub_C73400`；`sub_C78660/78740` 的閘門） |
| `+0x18` | u32 | `hdr_key_seed = rotl32(skey ^ 0x1DA2C7, 25)` —— **死欄位** |
| `+0x24` | u32 | `c2s_seq_out = K ^ c2s_seq_acc`（最新序號副本，僅供參考） |
| `+0x34` | u32 | **`ckey`**（`sub_C73070` 第 2 參數） |
| `+0x3C` | u32 | **`skey`**（`sub_C73070` 第 1 參數） |
| `+0x54` | u32 | **`K = skey ^ ckey`** |
| `+0x5C` | u8 | C2S 金鑰 1（`E>>5`） |
| `+0x5E` | u16 | C2S 金鑰 2（`E>>9`） |
| `+0x64` | u8 | C2S 金鑰 3（`E>>17`） |
| `+0x68` | u32 | C2S 金鑰 4 |
| `+0x74` | u8 | S2C 金鑰 1（`D>>3`） |
| `+0x76` | u16 | S2C 金鑰 2（`D>>7`） |
| `+0x78` | u8 | S2C 金鑰 3（`D>>2`） |
| `+0x84` | u32 | S2C 金鑰 4 |
| `+0x8C` | u32 | `c2s_seq_acc`（初值 `(K & 0xFFF) ^ 0xCCC`，每送 +1） |
| `+0x90` | u32 | `s2c_tag_acc`（初值 `K & 0xFFF`，每收 +1） |
| `+0xF8/FA/FC` | u8/u16/u8 | C2S 步進 5 / 1 / 9（自身也 +1） |
| `+0x108` | u32 | C2S 步進 1023 |
| `+0x10C/10E/114` | u8/u16/u8 | S2C 步進 31 / 12 / 3 |
| `+0x118` | u32 | S2C 步進 11 |

> **正確性**：本表依 `objdump -d` 逐條讀出，與 `02-crypto.md` §6/§7 一致。
> 舊版把 `+0x04` 與 `+0x08` 當成同一個 `enable`、並把 `+0x18` 的來源寫成 `skey`，皆已修正。
| `+0xF8/0xFA/0xFC/0x108` | u16 | C2S 步進值（5, 1, 9, 1023） |
| `+0x10C/0x10E/0x114/0x118` | u16 | S2C 步進值（31, 12, 3, 11） |

詳細金鑰排程見 `02-crypto.md`。

---

## 3. `CPacketDecomposer`（明文模式的解包器，`+0x8024`）

| 位移 | 型別 | 內容 |
|---:|---|---|
| `+0x00` | vtbl | |
| `+0x04` | u8 | **`checksum`**（所有位元組之和 & 0xFF） |
| `+0x05` | u16 | **`opcode`** |
| `+0x07` | u16 | **`len`**（payload 長度，不含 5-byte 標頭） |
| `+0x09` | char[0x4000] | payload |
| `+0x4004` | u16 | **`pos`**（讀取位置，初值 5） |
| `+0x400C` | char[16] | 保留 |

驗證（**[A]** `sub_C6EF10`）：
```c
if (len > 0x4000 || len < 5) return 0;
pos = 5;
checksum_actual = Σ buf[1 .. len+5] & 0xFF;
if (checksum_actual != buf[0]) return 0;
```

`CPacketComposer`（送出的組包器）**同一個佈局**，只是 `pos` 從 5 往上寫。

---

## 4. `CInterfaceLayer`

| 位移 | 用途 |
|---:|---|
| `+0x00` | vtbl（`vtbl+44` = `GetLayer(id)`、`vtbl+172` = `OnPacket(op,payload,len)`、`vtbl+160` = `SendToLayer`） |
| `+0x08` | `CLogicLayer*` 目前場景 |
| `+0x24` | `CTCPClient*` |
| `+0x8C` | `ctcp`（在 `sub_5ECE70` 中 `this+140`） |
| `+0x90` | `CTCPClient`（`this+144`） |

**InterfaceLayer 的 layer id**（`vtbl+44` 的參數）：

| id | 類別 |
|---:|---|
| 1 | 主 UI（`CInterfaceLayer_Game`） |
| 5 | 大廳 UI（`CInterfaceLayer_Lobby`） |
| 52 | 俱樂部 UI |
| 57 | 小遊戲 UI |
| 60 | 錦標賽 UI |
| 62 | 通用/其他 |

> **[A]** 由 `sub_A39030`、`sub_A394C0` 等處的 `(*(vtbl+44))(layer, id)` 直接讀出。

---

## 5. `CLogicLayer`（所有 LogicLayer 的基底）

| 位移 | 用途 |
|---:|---|
| `+0x00` | vtbl |
| `+0x08` | `CPacketQueue` 事件佇列（`sub_549600`） |
| `+0x0C` | 同上 |
| `+0x84` | `CLogicWorld*`（`vtbl+44/48/52/56/68/72/92`） |
| `+0x1D0` | 帳號資料本體（`LogicLayer + 1416`） |
| `+0x1E4` | `LogicLayer + 4728`（狀態旗標） |
| `+0x1E8` | `LogicLayer + 4740`（**連線/大廳狀態位元遮罩**） |
| `+0x1EC` | `LogicLayer + 4744` |
| `+0x1F0` | `+4748` |
| `+0x1388` | `+5000` 角色資料區 |
| `+0x15E0` | `+5600`（`u8`，登入時送出的 key） |

### 5.1 `LogicLayer + 4740` 位元遮罩（**[B]**）

```c
if ((*(_DWORD *)(v7 + 4740) & 0x10) != 0)  → 用 layer 60（錦標賽）
else if (*(_DWORD *)(v14 + 12) != 0)       → 用 layer 52（俱樂部）
else                                       → 用 layer 5（大廳）
```

其他被引用的位元：`& 0x2F`（明文模式判定，見 `01-transport.md`）、`& 0x2`、`& 0x4`。

---

## 6. `CLogicCharacter`

| 位移 | 用途 |
|---:|---|
| `+0x00` | vtbl |
| `+0x20` | `u32 charID`（`v25[8]`） |
| `+0x28` | `char name[]`（`v25[10]` 之前） |
| `+0x28` | `CNode*` |
| `+0x34` | `+0x34` = `m_pModel` |
| `+0x38` | vtbl 化的 `CLogicCharacterModel`（`v25[10]`；`vtbl+192/196/200/212/220/224/236/268/272` = 設位置/速度/動作/朝向） |
| `+0x3C` | `+0x3C` = `m_pSound`（`v25[11]`） |
| `+0x40` | `+0x40` = `m_pAnim`（`v25[12]`） |
| `+0x34+...` | |
| `+0x644` (`+1604`) | 14 bytes 的 `+22` 標記（`v25[13..26] = 22`） |
| `+0x6A0` (`+1696`) | |
| `+0x700` | |
| `+0x710` (`+1808`) | **`f32 x`** |
| `+0x714` (`+1812`) | **`f32 y`** |
| `+0x718` (`+1816`) | **`f32 z`** |
| `+0x7B0` | |
| `+0x7C0` (`+1984`) | |
| `+0x7D0` | |
| `+0x7D8` (`+2008`) | |

> **[A]** `+1808/+1812/+1816` 由 `sub_A17310` 的 `v16 = *(float*)(v9+1808)` 直接確認。

---

## 7. `CLogicLayer_VSLobby`（大廳）

| 位移 | 用途 |
|---:|---|
| `+0x00` | vtbl |
| `+0x08` | 角色清單 |
| `+0x1D0` | |
| `+0x1388` | |
| `+0x1548` | |
| `+0x1A90` | |

（**[A]** `9111` 的 handler `sub_A6A040` 已完整走完，對應欄位見 `04-s2c-packets.md` §11.1；
其餘物件的 setter 仍在 `sub_579380` / `sub_90CC30` 一帶，**[?]** 尚未逐一列出。）

---

## 8. `CLogicLayer_Game`

見 `06-game-sync.md` §8（已完整）。

---

## 9. 全域旗標（`dword_11B6xxx`）

這是一個 **247 個全域 `dword` 的叢集**（`0x11B6008 … 0x11B6E78`），
全部由 `TestCharData.xml` / `Option.ini` / `GameOption` 讀入。
從 `.data` 段讀取**全部為 0**（因為是 runtime 才填），所以**無法從檔案得知預設值**。

**[A] 已確認語意的（由使用處反推）**：

| 全域 | 語意 | 證據 |
|---|---|---|
| `dword_11B69B0` | **TestMode 旗標**（=1 時走明文封包） | `LoadLogicTestMode` 中 `if (atoi("TestMode") != 1) return 0; dword_11B69B0 = 1;` |
| `dword_11B696C` | **唯一**的座標編碼開關 = `CLIENTOPTION/m_Udpsizepacking`（1 = u16 迷你浮點） | 寫入點 `0x5C9A9E`；119 筆 CLIENTOPTION 對照；見 `05` §2 |
| `dword_11B6A68` | **恆為 0**（無任何賦值指令，`.text` BSS 尾巴） | objdump 全檔掃描：0 個 `mov ds:0x11b6a68,reg` |
| `dword_11B69B0` | `CLIENTOPTION/m_LogicTestMode`（與座標**無關**） | 寫入點 `0x5C9CD8`、`0x727490` |
| `dword_11B6A6C` | **是否讀取相機/視角欄位** | `sub_A3A220` 最後的條件式讀取 |
| `dword_11B687C` | **封包轉錄（replay/debug）旗標** | `sub_A25300` 開頭複製整包到 `CPacketComposer` 並送 `sub_B0BD80` |
| `dword_11B69A8` | AI 模式 | `sub_A01000(dword_11B5ED8) == 1` |
| `dword_11B6960` | 顯示 `button_club` | UI 建立處 |
| `dword_11B6968` | 顯示 `button_gacha` | UI 建立處 |
| `dword_11B6970` | 俱樂部公告狀態 | `sub_AE80A0` |
| `dword_11B68B4` | 顯示 `button_charge` / `button_cash_charge` | UI 建立處 |

> **實作建議**：伺服器**不需要**模擬這些旗標；
> 它們全是**客戶端本機設定**。**重點：客戶端不會用任何封包告知這些設定**
> （**[A]**，`m_Udpsizepacking` 只來自本機 `clientoption.opt`）。
> 伺服器端請自行決定並**兩條路徑都實作**，見 `05-c2s-packets.md` §2。

---

## 10. 如何自己繼續逆向

```bash
# 1. 取某個位址的函式
python3 tools/xr.py 0x00A3A220 1

# 2. 找某個函式的所有呼叫點
python3 tools/callers.py sub_A17310 20

# 3. 找某個 opcode 的處理函式
python3 -c "import json;m=json.load(open('tools/map_A60CD0.json'));print([x for x in m if x[0]==9111])"

# 4. 重新抽取所有 C2S 組包欄位
python3 tools/layout.py

# 5. 重新抽取所有 S2C 分派
python3 tools/dispatch2.py
```
