# 07 — 系統語意（大廳 / 房間 / 俱樂部 / 商店 / 任務 / 小遊戲）

> 本章回答「**這個 opcode 屬於哪個系統、做什麼**」，
> 欄位細節請對照 `04-s2c-packets.md` / `05-c2s-packets.md`。
>
> 方法：`tools/c2s_owner.json` 把 **410 個 C2S opcode** 對應到**發送它的類別**。
> 這是本章最硬的證據 —— 不是猜的，是「哪個 UI 類別按下按鈕時會送這個 opcode」。
> 用法：`python3 tools/c2s_owner.json`（JSON）；下表為整理結果。

---

## 1. 由類別反推的系統歸屬

| 類別 | C2S opcode 集合 | 系統 |
|---|---|---|
| `CInterfaceLayer_ItemShop` | 6061, 6069, 6073, 6095, 6101, 6151, 6411, 6735, 6764, 6766, 6812 | **商店（共用按鈕集）** |
| `CInterfaceLayer_MyItemShop` | 5043, 6061, 6069, 6073, 6101, 6125, 6151, 6213, 6411, 6735, 6766, 6812, 7087 | 我的道具 / 背包 |
| `CInterfaceLayer_SkillShop` | 6061, 6101, 6151, 6411, 6735, 6766, 6812 | 技能商店 |
| `CInterfaceLayer_MySkillShop` | 6061, 6101, 6151, 6411, 6735, 6766, 6812 | 我的技能 |
| `CInterfaceLayer_RandomCardShop` | 6061, 6073, 6101, 6151, 6411, 6766, 6812 | **轉蛋 / 隨機卡** |
| `CInterfaceLayer_CoachCardShop` | 6061, 6101, 6151, 6411, 6766 | 教練卡商店 |
| `CInterfaceLayer_MyCoachCard` | 6061, 6101, 6151, 6411, 6766, 6826 | 我的教練卡 |
| `CInterfaceLayer_SpecialClothesShop` | 6061, 6073, 6095, 6101, 6151, 6411, 6812 | 特殊服裝 |
| `CInterfaceLayer_ClubList` / `_ClubManage` / `_ClubLobby` / `_MyClub` | 6038, 6151, 6165, 6167, 6413, 6444, 6452, 6462, 6472, 6505, 6812 | **俱樂部** |
| `CInterfaceLayer_PopupMailBox` | 6065, 6115, 6305, 6307, 6309, 6316, 6727, 6729 | **信箱** |
| `CInterfaceLayer_Room` | 4003, 5060, 5503, 6038, 6053, 6133, 6141, 6143, 6147, 6173, 6175, 7091, 7093, 8009, … | **房間（開局/換隊/準備）** |
| `CInterfaceLayer_Channel` | 6069, 6211, 8314 | 頻道切換 |
| `CInterfaceLayer_TournamentMatchList` / `_TOTournamentWholeList` / `_Tournament` | 5060, 6141, 6143, 6145, 6147, 8065, 8368, 8616, 8617 | **錦標賽** |
| `CInterfaceLayer_Game` | 2, 4129, 5001, 5033, 7074, 7101, 8057, 8063 | 開局中 |
| `CHalfCourt/CFullCourt/CShowTime/CTournamentCourt` | 6153, 6157, 8438 | **球場型別（4 種）+ 比賽模式** |
| `CInterfaceLayer_IDCheck` / `_PopupRename` / `_PopupRenameConfirm` | 8100, 8102, 8104, 10010, 10012, 10014 | **改名 / 身分驗證** |
| `CInterfaceLayer_VSLobby` | 5060, 5503, 6038, 6053, 6133, 6141, 6145, 7093, 7107, 8011, 8702, 12001 | VSLobby 大廳 |
| `CInterfaceLayer_VSLobbyMiniGame` | 9232, 9315 | 迷你遊戲 |
| `CInterfaceLayer_Lobby` | 5503, 5505, 5507, 6038, 6167, 6735, 7415, 9444, 40002 | 主大廳 |
| `CInterfaceLayer_Loading` | 7303, 9210 | 讀取畫面 |
| `CInterfaceLayer_Popup*`（各彈窗） | 6069, 6357, 6428, 6450, 6492, 8307, 8393, … | 各種對話框 |

### 1.1 共用按鈕集（**極重要**）

> **6061 / 6101 / 6151 / 6411 / 6735 / 6766 / 6812** 這 7 個 opcode
> 幾乎在**所有商店類別**都出現 → 它們不是「商店專屬」，而是
> **`CInterfaceLayer` 基底類別的共用按鈕處理**（`sub_6D2230` / `sub_747B40` / `sub_457080` …）。

**[B] 判讀**：這 7 個是「**分類查詢**」：
`6061`（道具清單）、`6101`（技能清單）、`6151`（教練卡清單）、`6411`（俱樂部清單）、
`6735`/`6766`（我的持有）、`6812`（購買）。

---

## 2. 大廳與房間

### 2.1 房間（`CInterfaceLayer_Room`）

從 `sub_823C60` 的 UI 元素清單（**[A]** 字串）：

```text
button_teamchange    button_gamestart   button_Ready      button_ReadyCancel
button_autoteamselect button_automatch  button_cancleautomatch  button_cancelfind
button_gamepause     button_quickinventory
```

→ 房間的操作：**換隊 / 開始 / 準備 / 取消準備 / 自動選隊 / 自動配對 / 取消配對 / 暫停 / 快速道具**。

從 `sub_82DBC0`：
```text
textinput_chat   "Loading Complete"   start.log   T_MSG_MENTOR_001
```
→ 房間內可聊天、顯示讀取完成。

### 2.2 聊天（`opcode 5001`，**[A]**）

`sub_5E8D70(char* Src, char* Source, void* a3)`：

| 順序 | 大小 | 內容 |
|---:|---:|---|
| 1 | 4 | `u32 len`（訊息長度） |
| 2 | len+1 | `char text[]`（NUL 終止） |

另有一個變體（`sub_5E8BC0`，opcode 5031）帶額外的目標/類型。
聊天頻道（**[B]** 由 `sub_702D30` 的 UI）：`button_chat_all`（全體）、
`button_chat_whisper`（密語）、`button_chat_tab_lobby`（大廳分頁）。

### 2.3 頻道（`CInterfaceLayer_Channel`）

| opcode | 用途 |
|---:|---|
| 6069 | 頻道清單查詢（30 個發送點，最高頻） |
| 6211 | 進入頻道 |
| 8314 | 頻道內玩家同步 |

---

## 3. 俱樂部（Club）

| opcode（C2S） | 用途 **[B]** |
|---:|---|
| 6038 | **俱樂部資訊查詢**（27 個發送點 — 開啟任何俱樂部 UI 都會送） |
| 6151 | 俱樂部清單 |
| 6165 / 6167 | 俱樂部建立 / 加入 |
| 6413 | 俱樂部成員清單 |
| 6444 / 6452 | 成員權限變更 |
| 6462 / 6472 | 俱樂部公告 |
| 6505 | 離開俱樂部 |
| 6812 | 捐獻 / 購買 |

S2C 側：**5552 / 5562**（`sub_A68700` / `sub_A687F0`）、
**8006/8008/8010/8014/8017/8020/8024/8028**（全部轉發）、
**40001/40002**（公告：`sub_AE7560`，11 個發送點）。

`40001` 的固定格式（**[A]** `sub_AE80A0`）：

```c
v2[0] = 11;          // 動作碼（見下表）
v2[1] = a1;          // 參數
v2[2] = -1;          // 保留
send(40001, 12 bytes)
```

| `v2[0]` | 語意 **[C]** |
|---:|---|
| 10 | 俱樂部公告上線 |
| 11 | 俱樂部公告下線（`a1==1` → `dword_11B6970=1`） |

---

## 4. 信箱（PopupMailBox）

| opcode | 用途 |
|---:|---|
| 6065 | 信箱清單查詢 |
| 6115 | 讀取信件 |
| 6305 / 6307 / 6309 / 6316 | 信件操作（附件領取 / 回覆 / 刪除） |
| 6727 / 6729 | 寄件 / 禮物 |

UI 元素（**[A]** `sub_7AE380`）：
`button_whole_choose`、`button_left/right`、`button_message_reply`、
`button_receive_gift`、`text_comment`、`button_message_radio`、`button_del_choice`、`button_check%d`

---

## 4.5 好友（Friend）— 伺服器端語意

### 4.5.1 伺服器需要維護的狀態（**[A]**，由 `0x5B71C0` 一族反推）

好友清單不是單純陣列，每一筆是**「15-byte ID + 5 個狀態位元組 + 2 個 dword」**：

```text
0   char[15] friendID      ← strcmp 主鍵             → 記錄 +8
15  u8       category      ← 清單來源 2/5/4          → 記錄 +23
16  u8       0
17  u8       0
18  u8       status        ← 線路帶入的狀態碼          → 記錄 +26
19  u8       subStatus     ← 6331 專用附加狀態        → 記錄 +27
24  u32      level         （6331 才填）              → 記錄 +32
40  u32      location      （6331 才填）              → 記錄 +48
```

> `category` 值是**寫死的常數**（`6331`→`2`、`6344`→`5`、`6346`→`4`），代表好友清單的分類；
> `status`（offset 18）才是會變動的線上狀態。各 `status` 數值的名稱仍是 **[?]**。

### 4.5.2 七個 S2C opcode 的分工

| 用途 | opcode | 伺服器要做的事 |
|---|---|---|
| 回覆「查詢好友清單」 | `6039` | `u8 0` = 查無；`u8 1` + blob |
| 好友事件（邀請/接受/拒絕/刪除） | `6331` | 依 `eventType` 決定是否改清單 |
| 移除好友 | `6336` | 從 DB 刪除，送 `char[15]` |
| 好友狀態變化 | `6344` | 更新類別 `category=5` 的記錄，送 16/17 B |
| 好友下線 / 另一類狀態 | `6346` | 更新類別 `category=4` 的記錄，送 16/17 B |
| 阻擋 | `6348` | 移出清單，送 15 B |
| 解除阻擋 | `6350` | 確保在清單，送 15 B |

### 4.5.3 C2S 端

`6344`/`6346`/`6348`/`6350` 等號碼在 `tools/c2s_owner.json` 中**沒有發送點**，
代表客戶端送出的好友請求用的是**另一組 opcode**（`6300`/`6311`/`6340`/`6381`/`6390` 一帶）。
**[?]** 尚未把 C2S 好友請求與 S2C 這 7 個 opcode 一一配對 —— 這是實作好友功能的**唯一缺口**。

詳細欄位見 `04-s2c-packets.md` §6。

---

## 5. 商店 / 轉蛋 / 教練卡

| opcode | 用途 |
|---:|---|
| 6061 / 6101 / 6151 | 分類清單查詢（道具 / 技能 / 教練卡） |
| 6073 | 道具詳細資料 |
| 6095 | 特殊服裝清單 |
| 6125 / 6213 | 我的道具 / 購買確認 |
| 6411 | 俱樂部商店清單 |
| 6735 / 6766 | 我的持有查詢 / 出售 |
| 6812 | **購買**（通用） |
| 6826 | 教練卡相關 |
| 7087 | 我的道具擴充 |

**轉蛋（RandomCard）**：`CRandomCardSlot` 送 6069（開啟槽位）；
結果由 S2C **7xxx** 回傳（`7` 系列在 `sub_A60CD0` 中全為轉發）。

---

## 6. 任務（Quest，15000 系列）

| opcode | 方向 | handler | 說明 |
|---:|---|---|---|
| 15001 | C2S | `sub_728EC0` | 任務清單查詢 |
| 15003 | C2S | `CFrameTask::sub_597000` | 任務進度回報 |
| 15004 | C2S | `sub_5F4750` | |
| 15007 / 15009 / 15011 | C2S | `sub_A6F920` / `sub_5F4A70` / `sub_A6FEF0` | 任務接受 / 放棄 / 完成 |
| 15013 | C2S | `sub_A6F310` | |
| 15015 | C2S | `sub_5F4B70` | |
| 15017 | C2S | `sub_A700C0` | |
| 15018 / 15019 / 15020 | C2S | `sub_A70250(str)` | **除錯指令**：字串 `clear`、`clear %d`、`add %d %d %d`、`%d %d %f` |
| 15008 / 15010 / 15012 / 15014 / 15016 / 15021 | S2C | `sub_A6F3E0` 等 | 任務狀態下發 |
| 15021 | S2C | `sub_A701B0` | **反作弊**：`[cheat] Quest Cheat Failed!!` |

> **[A] 重點**：`sub_A70250` 的三個 opcode（15018/15019/15020）是**開發者除錯後門**，
> 客戶端可直接送 `add <questID> <count> <x>` 修改任務進度。
> 正式伺服器**必須封鎖**這三個 opcode，否則玩家可任意完成任務。

---

## 7. 小遊戲（MiniGame，9230–9362）★ 已還原

`CInterfaceLayer_VSLobbyMiniGame`（UI 常常是 child 65）+ `CLogicLayer_VSLobby`。
完整欄位表與長度在 `04-s2c-packets.md` §17。

### 7.1 玩法

**[A]** 由程式內字串確定，這是**「鬼抓人 + 機智問答」**的多回合小遊戲：

```text
StageInfo:iMyMiniGameState %d iCurUserNum %d     ← 9259
ChangeState: %d                                   ← 9250
RoundDetailState: %d                              ← 9310
Touch: %s, Caught: %s                             ← 9263
Runaway_Result: %d                                ← 9269
CaughtCount total : %d, now : %d                  ← 9334
QuestionResult  iResult : %d  iResultType: %d     ← 9313
Answer O / Answer X                               ← 9312
T_MSG_VL_MINIGAME_002 / 004–018 / 054
T_MSG_VL_MINIGAME_REWORD_01–04
```

### 7.2 狀態機（**[A]** 由 `sub_A74C80()` 單例的寫入點反推）

`sub_A74C80()+4` = **目前 gameID**、`+8` = **目前 stage**。

```text
9256 (S2C，0 B)   客戶端 this+100 = 1
   ↓ 下一 frame
9257 (C2S，0 B)   「我準備好了」，送完自動清零
   ↓
9230 (S2C，6 B)   設定 gameID = u32@0，sub_ADFC40(gameID-1)
9259 (S2C，12 B)  StageInfo: state@0, ?@4, iCurUserNum@8
9261 (S2C)        名單 count × {u32,u32,u32,char[15]}
9250 (S2C，4 B)   ChangeState
   ↓
9310 (S2C，4 B)   RoundDetailState → 寫 A74D10()+24
9312 (S2C，1 B)   出題：0 = Answer X，1 = Answer O
9313 (S2C，8 B)   QuestionResult: iResult@0, iResultType@4
9334 (S2C，8 B)   CaughtCount: total@0, now@4
9263 (S2C，34 B)  Touch/Caught: 兩個 char[15] + u32
   ↓
9346 (S2C，8 B)   獎勵：類型@0（1/2/4），數量@4
9348 (S2C，4 B)   REWORD_04
9254 (S2C，4 B)   0 = 清畫面、1 = 結束訊息、2 = 另一訊息
```

### 7.3 伺服器實作最小集

只要實作 **9230 → 9259 → 9261 → 9250 → 9310 → 9312 → 9313 → 9334 → 9346 → 9254**
這 10 個，客戶端就能完整跑完一輪。其餘 29 個是 UI 細節 / 除錯同步。

### 7.4 C2S（**[A]**）

| opcode | 長度 | 觸發 |
|---|---:|---|
| **9232** | 0 | 按「參加大廳迷你遊戲」（`button_minigame_join`） |
| **9315** | 0 | 按「放棄」（`button_giveup`） |
| **9257** | 0 | 每 frame、`this+100` 為 1 時送一次（＝準備完成） |
| 9234 / 9270 | 4 | `u32` |
| 9340 | 4 | `float`（秒 × 1000） |
| 9300 | 4 | 玩家 id |
| 9236 / 9238 / 9320 / 9323 / 9362 | 0 | — |

> ⚠️ 這些 opcode **一對多**：`sub_C6E600` 的呼叫點在 `c2s_owner.json` 裡沒有類別歸屬，
> `9232` 更同時出現在 `sub_913250`（舊 UI）與 `AE5940`/`AE59F0`（VSLobby）三個地方。

---

## 8. 錦標賽（Tournament）

| opcode | 方向 | 說明 |
|---:|---|---|
| 3501 / 3503 / 3505 / 3507 / 3509 / 3511 | C2S | 錦標賽報名/查詢（`CInterfaceLayer_PopupGroupbattleInfo` 等） |
| 5060 | C2S | **賽程查詢**（4 種類別共用：Room / TournamentMatchList / TOTournamentWholeList / VSLobby） |
| 6141 / 6143 / 6145 / 6147 | C2S | 賽程細節（4 種球場類別共用） |
| 8065 / 8368 / 8393 / 8616 / 8617 | C2S | 報名 / 加入 |
| S2C | — | `S2C_TOURNAMENT_GAME_END` 字串存在；`ProcessTCPPacket_TournamentChief` / `_TournamentEnter_Res` / `_TournamentStart_Res` |

---

## 9. 四種球場（`CHalfCourt` / `CFullCourt` / `CShowTime` / `CTournamentCourt`）

這四個類別送**完全相同**的 3 個 opcode：**6153 / 6157 / 8438**。

→ **[A] 結論**：**球場型別不是 opcode，而是客戶端內部的類別**。
伺服器只需在「進入房間」時告知球場型別（在 6038 或類似封包裡），
客戶端會自己切換類別。**不要**為每種球場做不同 opcode。

`opcode 1300` 也走 `vtbl+244`（各球場不同實作），同理。

---

## 10. 未歸類的 286 個 C2S opcode

`tools/c2s_owner.json` 中 `cls == []` 的有 **286 個**，原因是：

1. 發送點在 `__stdcall` 自由函式（無類別）；
2. 發送點在 `CInterfaceLayer` 的**虛擬方法**（`PyClassInformer` 只在部分函式加註）；
3. 發送點在 `CLogicLayer_*`。

**[C] 可用啟發法**：opcode 號碼 `N` 與「對應 S2C `N±1`」配對（見 `03-opcode-map.md` §4），
例如 `6006`（C2S）↔ `6007`（S2C）、`6078`（C2S）↔ `6076/6079`。
