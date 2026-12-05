# 欄位語意人工核對紀錄（v19）

本檔記錄「逐行對照反編譯碼」確認的欄位語意；機器產出的全表在 `c2h_field_sem.json` / `.txt`
（由 `sem.py` 產生），本檔是其中已人工確認的部分。標示：

* **已驗證** — 對照 `FreeStyleU_DEVM.exe.c` 的反編譯碼（行號為該檔行號）。
* **推論** — 由結構或命名推得，未經實機封包確認。

---

## 1. Room s43 8024 — 房間資訊（`sub_8132F0`，行 496632–496813）

layout：`u32 u32 bytes[33] bytes[17] u32 {u16 u16}x5 pad[4] u32 u16 u8 u32 u32 u32`（105 bytes）

| 位移 | 欄位 | 語意 | 依據 |
|---|---|---|---|
| +0 | u32 | **房間 id**（已驗證） | `itoa(Value, Buffer, 10)` → `sub_C440E0(text_roomid, Buffer)` |
| +4 | u32 | 存入 `this+1960`（房間流水號，推論） | `*(_DWORD *)(this + 1960) = a2[1];` |
| +8 | bytes[33] | **房間標題**（已驗證） | `sprintf(Buffer, "%s", Source)` → `textinput_roomtitle`；`strcpy(this+1718, Source)` |
| +41 | bytes[17] | **房間密碼**（已驗證） | `strlen(Str) != 0` → `this+232`；`textinput_roompass`；`strcpy(this+1269, Str)` |
| +58 | u32 | 存入 `this+212`（class 內以 `!= 0` 判斷） | `*(_DWORD *)(this + 212) = *(_DWORD *)Src;` |
| +62 | u16 ×5（每組第 1 個） | **5 個 slot 的位置碼**（已驗證） | `*(&v27 + i)`；`>= 10` / `< 3` / `== 7` / `== 17` 特殊映射後 `switch` → `sub_C407F0(this+72*i+316, 1..11)` |
| +64 | u16 ×5（每組第 2 個） | **未使用**（dead store） | `*(&v18 + i)` 讀入後無任何使用 |
| +82 | pad[4] | 跳過 | `Src = (char *)Src + 4;` |
| +86 | u32 | 與 game state `+4752` 比較，不同則更新並 `sub_829260(this)` 重繪（推論：自己的角色 / 隊伍 id） | `if ( v23 != *(_DWORD *)(v6 + 4752) )` |
| +90 | u16 | 存入 game state `+4728+100` | `*(_BYTE *)(v17 + 100) = v14;` |
| +92 | u8 | 存入 `this+224` | |
| +93 | u32 | 存入 `this+228` | |
| +97 | u32 | **未使用** | `v25` 讀入後無使用 |
| +101 | u32 | **未使用** | `v15` 讀入後無使用 |

## 2. Lobby s43 7108 — 加入房間 / 對戰結果（`sub_71A320`，行 389286–389600）

layout：`u32 u32 | v95: {0: u32 bytes[33] bytes[17] u32 u32 u32 u32 u32 u8 u32 u16 u16 {u32 u16 u32}xv86}`

| 位移 | 欄位 | 語意 | 依據 |
|---|---|---|---|
| +0 | u32 | **類型**（已驗證）：0 / 2 → 房間路徑；1 → 另一路徑；其他 → 忽略 | `if ( v94 == 0 \|\| v94 == 2 )` / `if ( v94 != 1 ) goto LABEL_39` |
| +4 | u32 | **子 opcode**（已驗證）：0 → 房間資訊；-1 → `T_MSG_MATCH_044`；-20 → `T_MSG_TOURNAMENT_014`（v94 ≠ 1）；v94 == 1 時 -1 → `T_MSG_MATCH_045` | `switch ( v95 )` |
| +8 | u32 | **結果碼**（已驗證）：3 → `T_MSG_MATCH_042`；2 → `T_MSG_MATCH_043` | `if ( *(_DWORD *)v83 == 3 )` / `== 2` |
| +12 | bytes[33] | 33 bytes（與 Room 8024 的房間標題同型；此處讀入 local 後未使用） | `memcpy(&v83[4], Src, 0x21u)` |
| +45 | bytes[17] | **房間密碼**（已驗證） | `strlen(Str) != 0` → 建立密碼輸入；`sub_848030(cmd, v85, Str)` |
| +62 | u32 | **房間 id**（已驗證） | `sub_7127C0(this, v85)`（無密碼）/ `sub_848030(v79, v85, Str)` |
| +66 | u32 | **記錄數**（已驗證） | `for ( i = 0; i < v86; ++i )` |
| +70 | u32 ×3 | 未使用 | `v87`、`v88`、`v93` |
| +82 | u8 | 未使用 | `v92[76]` |
| +83 | u32 | 未使用 | `v91` |
| +87 | u16 | **門檻**（已驗證）：`-1` 表示不檢查，否則 `labs(v90 - game+4236) <= v89` | `if ( v89 == -1 \|\| ... )` |
| +89 | u16 | 與 game state `+4236` 比較（推論：等級） | `labs(v90 - *(_DWORD *)(v52 + 4236))` |
| +91 | {u32 u16 u32} × v86 | 每筆 10 bytes，讀入 local 後未使用（仍決定封包長度） | `v92[12*i]`、`v92[12*i+4]`、`v92[12*i+8]` |

## 3. PopupClub s40 1 — 社團成員列表（`CInterfaceLayer_PopupClub::sub_790710` + `sub_791CC0`，行 439902–439949、440497–440606）

layout：`u8 {bytes[15] u8 u8 u8 u8 u16}xv9`（每筆 21 bytes；記憶體內是 22 bytes 的 struct，u16 對齊到 +20）

| 位移 | 欄位 | 語意 | 依據 |
|---|---|---|---|
| +0 | u8 | **成員數**（已驗證） | `for ( i = 0; i < v9; ++i )` |
| +1 | bytes[15] | **角色名稱**（已驗證） | `sub_C41F80(text_clubmembername, row, node + 8)` |
| +16 | u8 | **社團階級**（已驗證）：2 → `T_INFO_CLUB_013`、4 → `T_INFO_CLUB_014`、9 → `T_INFO_CLUB_015` | `switch ( v26[23] )` |
| +17 | u8 | **位置**（已驗證）：0 C、1 F、2 G、3 PF、4 SF、5 PG、6 SG | `switch ( v26[24] )` |
| +18 | u8 | **等級**（已驗證） | `itoa(v26[25], Buffer, 10)` → 第 3 欄 |
| +19 | u8 | 未在此 UI 使用 | `v26[26]` |
| +20 | u16 | 未在此 UI 使用 | `v26[28]` |

## 4. Lobby s43 5002 — 聊天訊息（`sub_70C350`，行 383685–384025）

layout：`u32 u8 | v37: {v37 == 5: u32 bytes[15] u32 str; else: bytes[15] u32 str}`

| 位移 | 欄位 | 語意 | 依據 |
|---|---|---|---|
| +0 | u32 | **頻道**（已驗證）：0 大廳、2 社團、3 密語、5 系統、12 團體戰；其他不顯示 | `switch ( v60 )`；`sprite_message_alarm_lobby` / `_club` / `_groupbattle` |
| +4 | u8 | **顏色旗標**（已驗證） | `if ( v68 != 0 ) v39 = v63; else v39 = -16711936;` |
| +5 | u32（僅頻道 5） | 系統訊息種類（≠ 0 → `T_MSG_CHAT_001`） | `if ( v66 != 0 )` |
| +5 / +9 | bytes[15] | **發送者名稱**（已驗證） | `"(Club:%s) %s"`、`"(%s>%s:) %s"`；密語會記住 `strncpy(::Destination, Source, 0xFu)` |
| +20 / +24 | u32 | 傳給 `sub_585E40(Destination, v62)`（文字轉換；推論：樣式 / 顏色） | |
| +24 / +28 | str | **訊息本文**（已驗證：NUL 結尾、無長度前綴） | `strcpy(Destination, Src); Src += strlen(Destination) + 1;` |

## 5. ClubList s43 6446 — 社團資訊（`sub_637AC0`，行 292289–292587）

layout：`u8 u32 bytes[17] u32 bytes[15] u8 u32 u8 u8 u8 u8 u8 bytes[v79] u8 bytes[v79] u8 u8 u32 u32 u32 u32 u32`

| 位移 | 欄位 | 語意 | 依據 |
|---|---|---|---|
| +0 | u8 | 旗標（== 1 → 後面多 5 個 u32） | `if ( v73 == 1 )` |
| +1 | u32 | 存入 `this+260`（社團 id，推論） | |
| +5 | bytes[17] | **社團名稱**（已驗證） | `sub_C440E0(text_clubname, this + 264)` |
| +22 | u32 | 存入 `this+284` | |
| +26 | bytes[15] | **社長名稱**（已驗證） | `T_INFO_CLUB_001` → `text_master` |
| +41 | u8 | **社團等級**（已驗證，`<= 9`） | `vartex_clubgrade_select` |
| +42 | u32 | 數值 → `text_clubinfo3` | |
| +46 | u8 | **年 − 2000**（已驗證） | `LODWORD(v18) = v80 + 2000;` |
| +47 | u8 | **月**（已驗證） | `HIDWORD(v18) = v58;` |
| +48 | u8 | **日**（已驗證） | `LODWORD(v19) = v61;` → `T_INFO_CLUB_002` → `text_opendate` |
| +49 | u8 | 旗標 → `text_clubinfo5`（1 → `T_INFO_CLUB_008`） | `if ( v66 != 0 )` |
| +50 | u8 | 第 1 段文字長度 | `v79 = *(_BYTE *)Src; memcpy(v65, Src, v79);` |
| +51 | bytes[len] | **社團簡介**（已驗證：長度前綴、內容仍須 NUL 結尾） | `sub_4459C0(this + 288, v65)`（以 `strlen + 1` 配置）→ `textrect_clubinfo` |
| +51+len | u8 | 第 2 段文字長度 | |
| +52+len | bytes[len2] | 第 2 段文字 → `text_clubinfo1` / `text_clubinfo2` | `sub_445920(v67, v59)` |
| … | u8 | 數值 → `text_clubinfo4`（`T_INFO_CLUB_006`） | `v81` |
| … | u8 | 未使用 | `v64` |

## 6. Popup s40 1 / 2 / 3 / 4 / 5 / 28 — setter（`CInterfaceLayer_Popup::sub_782BA0`，行 434394–434486）

這個 handler 只把 payload 寫進 `this+N`，語意在呼叫端（vtable slot 的呼叫者）；`dword_11B6974`
決定寫到哪一組成員（`this+356..` 或 `this+788..`），也就是兩種 Popup 版面。

* op 1：`u32×7 bytes[41] u32` → `this+356..431`（或 `this+788..863`），整段 73 bytes 的結構。
* op 2：`u8 u8 {u8}x6` → `this+436..443`（或 `this+891..898`）。
* op 3 / 4 / 5 / 28：各一個 `u32` → `this+352` / `364` / `432` / `364`（或 `612` / `796` / `864` / `796`）。

## 7. 字串欄位規則（限已核對使用點）

* `bytes[n]` 本身只表示固定 byte 數，不保證文字、字元數或 NUL；例如 Rename 的定長 memcpy 不驗證終止字元。
* 若具體使用點交給 `strcpy`／`strlen`／`strcmp`，則該路徑需要可安全終止的字串；這是使用需求，不是所有同寬欄位都已具備 NUL 的證明。
* `str` 在 DSL 表示變長、NUL 結尾、無長度前綴；§4 聊天本文有直接使用證據。
* §5 ClubList 的 `u8 len` + `bytes[len]` 會被字串函式使用，因此須追蹤 NUL；不能外推到所有長度前綴 bytes。
* 符號 `bytes[expr]` 是工具尚未具體求值的長度，可能來自前綴、算式或其他狀態；reader 的「讀剩餘全部」只是分析退路，不是 wire 規格。
* 客戶端文字編碼仍未確認，不能從上述寬度推論 UTF-8／Big5。

## 8. 推論（待實機確認）

* `bytes[21]`（ClubList / ClubLobby）可能是日期時間字串。
* `bytes[33]` 在 AllUserPaper s43 83xx 系列（`Source`）可能是公告 / 紙條標題。
* Room 8024 的 +86 u32、Lobby 7108 的 +89 u16 與 game state 的比較值（+4752、+4236）推測是角色 id 與等級。
* 「存入 this+N 但 class 內找不到其他用法」的欄位，多半是只被外部呼叫者讀取的成員。


## 9. `count` 角色的判讀（v19，已驗證）

| 項目 | 變數 / 位移 | 程式碼 | 判讀 |
|---|---|---|---|
| Lobby s43 6354、RandomCardShop s43 6354（`006F5F90`） | `v27` u16@62 | `for (j < v27)` 讀 u8 旗標，為 1 時再讀 5×u32 | 真正的數量；layout 的標籤是 `xv20`（沒把名字標在純量上） |
| Channel s43 7418（`00624120`） | `v18` u16@0、`v17` u16@2 | `if (i < v18)` / `if (i < v17)`，在 `for (i < v14)` 內 | 上限；`v14` u16@4 才是 `{u32}xv14` 的界限 |
| Rank s43 6154（`007D3550`） | `v98` u32@20 | `for (j < 15) if (j >= v98) 清空 else 讀 4 + 15 bytes` | 固定表格要填幾筆 |
| PopupItemBag s40 0（`007A20F0`） | `v95` u16@25 | 與 0 / 7 / 701–799 比較，`for (k < v95 && k < 2)` | 列舉 + 有上限的迴圈；`v106` u32@31 是 `{u32 u32 u32}xv106` 的界限 |
| Room_AI s43 8252（`00951350`） | `count` u8@0 → `this+1320` | `for (i < *(this + 1320))` | 群組 `{u8 u8 u8 u32 u8}xcount` 的界限 |
| 同上 | `v11` u8@3 | `for (j < v11) *(this + j + 80*v9 + 768) = (v6 & v8) > 0` | bitmask `v8`（u32@4）要展開的位元數，不是筆數 |
| MySkillShop s43 6116（`00762260`） | `v62` u32@0 | `(v62 - 1) / 20 + 1` | 總數（頁數由它算出）；`count` u32@4 是 `{u32}xcount` 的界限 |
| CreateChar_PCBang s43 8503（`008996E0`） | `v18` u32@16 | `for (i < v18)` | `{u32}xv18` 的界限 |
| 同上 | `v19` u32@20 | `sprintf(Buffer, "customize\\item\\i%4d.xml", v19)` | 道具 id（在 `xv18` 群組內） |
| 同上 | `v16` u32@(20+4*v18)、`v17[j]` u32@(R[j]+8) | `for (j < v16)`、`if (k >= v17) break;` | 外層 / 內層群組的界限 |
| ClubLobby s40 8、Lobby s40 7 / 8 / 26 / 32（`00644C40`） | `v44 = *(_DWORD *)a3` | `sub_646280(obj, 1, v44)`；callee：`if (a3 < 6 && *(this + 320) > a3) for (i < a3) v7 = *v7;` | 只有 callee 在用：走 linked list 的步數 |
| MySpecialTeam s43 6714、PopupSpecialTeam s40 0、PopupClubJoinManage s40 0 | `v16` u8@4（`x3`）、`v9` u8@6（`x6`） | — | 固定次數群組的界限（layout 沒有 `xvN`） |

## 10. v19 修正的具體案例（已驗證）

* **群組界限與群組內第 1 筆被併成同一列**（兩者的常數位移相同，舊版只按位移與大小分組）：
  * CreateChar_PCBang s43 8503：`{u32}xv18` 內的 `v19`（u32@20）與迴圈外的 `v16` 已拆列；v20 確認後者位於 `20+4*v18`，+24 是記錄起點常數，詳見 `verified_layout_notes.md`。
  * Channel s43 3512 `u32 {u32}xv7 u32`：群組內的 `v8`（loop `v7`）與群組後的 `v6`（loop 無）→ 拆成兩列。
  * AllUserPaper s43 6222：`{u32 u32}xv28` 的兩筆與後面的 `u32 u32` → 拆成四列。
* **typed `count`**：Room_AI s43 8252 的 `u8 count {u8 u8 u8 u32 u8}xcount`——`count` 是 u8 純量的名字，不是 4 bytes 的 count token。
* **`this` 成員的讀取形式**：`*(T *)(this + N)` 與 `*((T *)this + n)` 都要能當成同一個成員；
  Room_AI s43 8252 的 `this+1320` 因此才被認出是 `for (i < *(this + 1320))` 的界限。
* **文字位移（C 語意）**：`*(T *)(pv + N)` = `N * sizeof(*pv)`、`*(T *)((char *)pv + N)` = byte 位移；
  handler 自己推進 payload 游標時（Game s40 1 `0069C910` 的 `a2 = Srca + 1`）不列入。
* **逐 part 對應**：Result s40 1 / 2（`case` + `sub_007FF510@0`）等 union 項目。

## 11. layout 界限與 handler 界限不一致（v19 發現）

`layout.ts` 讀 `{…}xvN` 的次數時，若沒有純量叫 `vN`，會取**群組前最後一個純量**。
但提取器只在群組上標 `xvN`，沒有把讀進 `vN` 的那個純量命名，所以當 `vN` 與群組之間還有其他純量時，
reader 會讀到錯的欄位：

| 項目 | layout | reader 會用的界限 | handler 實際用的界限 |
|---|---|---|---|
| Channel s43 3510 | `u32 u32 u32 u32 {u32×7}xv18 u32 u32` | u32@12 | `v18 = *a2`（u32@0） |
| Channel s43 3506 | `u32 u32 u32 u32 {u32×7}xv19` | u32@12 | `v19 = *a2`（u32@0） |
| AllUserPaper s43 8367 | `u32×5 {…}xv28` | u32@16 | `v28 = a2[3]`（u32@12） |

這是**表檔（v17c）的問題**，不是欄位語意表能修的；`c2h_field_sem.json` 的 `bounds` 欄位逐項列出
（`label` / `reader` / `handler`），`handler` 僅供定位，實作前仍須回查來源。修表的做法是在 layout 字串裡
把界限純量命名（`u32 v18 u32 u32 u32 {…}xv18`）。

## 12. 推論（v19 新增，待實機確認）

* PopupRenameConfirm s40 0：v20 已完成分支靜態核對。`a3` 為 `_DWORD *`；0/1 複製 byte +8/+23，2/3 複製 +4/+21，4/5 複製 +4/+19。舊表錯把互斥分支串接；詳見 `verified_layout_notes.md`，不再列為純推論。
* Result s40 1 / 2：目的地是 `v30[15 * i + N]` 這類帶迴圈索引的運算式，同一句陳述句以不同位移重複出現；
  只靠線上位移無法分開，需要「目的地運算式」規則。
* `||` 替代臂（ClubLobby s40 6、ClubList s40 6、ItemShop s40 0、UserInfo s40 0）：兩臂讀同一組欄位約 8 次，
  陳述句完全相同，需要迭代索引；VSLobby s43 5002 的 case-body 讀取在兩臂都能對上時，「不在 `if` 內 → else 臂」僅是待驗證假設。

## 13. 本輪交叉檢查的適用範圍

- 目前交付資料為完整 v15 分析結果（文件版本 v19）；不包含尚未完成驗證的群組界限演算法調整。
- count 的 69 筆結構警示分為：32 筆 handler／reader 界限不同，以及 37 筆分支前綴、重複群組路徑或更深層純量的對應問題。
- 兩套工具都可能遺漏註解分支外的界限，或合併重複路徑；它們一致不代表符合實際封包。
- MySpecialTeam s43 6714 的 +6 `v9` 在目前表中缺列；§9 的人工觀察不代表已成功映射。
- CreateChar_PCBang s43 8503：v20 已追蹤游標，`v16` 在 `20+4*v18`；每筆內層長度須逐筆累加，不能用單一 v17 代表全部。
- 3 個文字位移矛盾：MySpecialTeam s43 6420（4／21），PopupRenameConfirm s40 0（21／55、19／87）。
- 3 個分支欄位警示與 1 個位移公式警示都涉及 VSLobby s43 5002；另有 8 個旗標差異。
- 完整統計與實作優先順序見 `PROTOCOL.md` §12.6–12.7；沒有語意列不等於客戶端沒有讀取。

## 14. v20 後續核對

Rename／PCBang 與後續 Login 案例的 byte 位移、分支及合成測試見 `verified_layout_notes.md`（亦併入 `PROTOCOL.md` §12.8）。
主表與語意表未自動套用人工修正，因此 §13 的警示統計維持原分析基準。
