# 第 7 章：收包派發鏈（決定伺服器能送什麼）

> 第 6 章的流程建立在「伺服器送 10007 / 1 / 10032」的假設上。
> 本章把客戶端**真正**的接收路徑挖出來，並修正那個假設。
> 全部由反編譯碼 + 機器碼交叉確認。

---

## 7.1 架構總覽：三層派發

客戶端的收包路徑比想像中複雜得多，共有 **三層**：

```
        TCP socket
             │  WSARecv
             ▼
      sub_C71FA0            把位元組讀進環形緩衝
             │
             ▼
    sub_C72330              取幀：sub_C78660 算長度、
             │               sub_C78740 解密標頭 + 原地解密 payload
             │              輸出 (id, len+8, payload)
             ▼
    sub_C72710 迴圈          ★ 只在「初次握手」時跑：
             │                  sub_C72F40 == ProcessCoderPacket
             │                  只認 num==11 ＋ len>=16，其餘 return 0 → 斷線
             │                  成功後切換到加密模式
             ▼
   ═══════════ 遊戲層（不是網絡層）═══════════
             │
             ▼
  CInterfaceLayer::sub_5E77E0     ★ 握手後每幀呼叫的 pump
             │
             ├─ while(sub_C6E6D0(&ev))   取控制事件（5=斷線）
             │
             └─ do {
                  sub_C6E6A0(&id,&len,buf)   取一個已解析的遊戲包
                  if (id == 20000) { 心跳 }
                  else {
                    sub_5ECE70(this, id, buf, len)      ← 第 1 層派發
                    (*(vfn+172))(this, id, buf, len)    ← 第 2 層派發
                  }
                } while (連線中)
```

**⇒ 握手之後，伺服器送出的封包 id 會原封不動地流入 `sub_5ECE70`
與 `vfn+172`（= `sub_6F4690`）。第 6 章的假設在方向上完全正確。**

「只認 num=11」僅適用於 `sub_C72710` 這一條**初次握手**路徑。
握手成功後（`*(this+32860+8) == 1`），`sub_C78740` 走的是解密分支，
`sub_C72F40` 就不會再被呼叫（`v3 = *(WORD*)(this+32800)` 的檢查只對握手包成立）。

> 這是我一度誤判的地方：把「握手階段的限制」當成「永久限制」。
> 實際上 `sub_5E77E0` 是每幀都跑的，而且它直接對 socket 解幀。

---

## 7.2 ★修正：10007 / 10032 確實是網路封包

我一度以為它們只是本地 UI 事件，因為搜尋只在 `sub_84C9D0`、`sub_601100` 等處
找到「以字面量 10007 呼叫 vfn+160」的程式碼。

真正的解釋是：

- `vfn+160`（vtable[40]）= `CInterfaceLayer_Lobby::sub_6F1310`
  （vtable 基底 `0x1093684`，`[40]` 位址 `0x1093724` → `0x6F1310`）
- 網路層在 `sub_5E77E0` 裡以 **`vfn+172`（vtable[43] → `sub_6F4690`）** 派發網路包
- 但 `sub_6F4690` 的 84 個 case **不含 10007 / 10032**

也就是說 10007/10032 只能從**其他呼叫者**進來。我找到的那些 `vfn+160` 呼叫點
（`sub_84C9D0`、`sub_601100`、`sub_601230` …）是**進程內事件**，不是網路。

**結論（修正版）：10007 / 10032 在客戶端裡只有「本機事件」的呼叫點，
但這不代表伺服器不能送。** 既然握手後 `sub_5E77E0` 會把任何 id 交給
`vfn+172`，伺服器送的 10007 / 10032 會走的是**同一條路徑**的最後一步。

真正的問題是：**哪一層會處理它們？**
- `sub_6F4690`（84 個 case）→ 不含
- `sub_5ECE70`（第一層）→ 不含
- `sub_6F1310`（vtable[40]，本機事件用）→ **含**

所以伺服器送 10007 時，客戶端**不會**呼叫 `sub_6F1310`，
而是兩層都 miss、靜靜丟掉。**送它們沒有作用（但也不會斷線）。**

⇒ 第 6 章 §6.4 的「10007 / 10032 開場」仍然作廢，但原因是
「不在派發表裡」而不是「不是網路封包」。

---

## 7.3 ★精確的派發 id 表（用機器碼解出來的）

**不要相信從反編譯碼數 `case` 的結果。** `sub_6F4690` 有 4 層嵌套 switch，
字面解析會同時抓到別人的 `sub_x(` 呼叫（例如 `7112 -> sub_779C80` 就是假陽性）。

正確做法是解編譯器的跳表。`analysis/dispatch_table.py` 會：

1. 找出 id 的存放槽（這裡是 `[ebp-0x20]`，被 `cmp` 了 68 次）
2. 解出所有 byte-indexed jump table（`movzx ecx,[eax+tbl]` + `jmp [ecx*4+t]`）
3. 把落在 default 位址的槽丟掉

```
sub_6F4690  0x6f4690 .. 0x6f58ba  (4650 bytes)
id slot: dword ptr [ebp - 0x20]   (68 compares)
jump table: ids 6017..6220  targets@0x6f5470  bytes@0x6f54ac  (204 slots)
jump table: ids 6302..6421  targets@0x6f5578  bytes@0x6f55c4  (120 slots)
jump table: ids 6726..6896  targets@0x6f563c  bytes@0x6f5668  (171 slots)
jump table: ids 8002..8081  targets@0x6f5714  bytes@0x6f5730  ( 80 slots)
total slots: 627   live cases: 96   default: 0x6f5469
```

同樣的方法跑第一層：

```
sub_5ECE70  0x5ece70 .. 0x5efe70  (12288 bytes)
id slot: dword ptr [ebp - 0xc]    (55 compares)
jump table: ids 5032..5205  targets@0x5ed760  bytes@0x5ed780  (174 slots)
jump table: ids 6758..6901  targets@0x5ed830  bytes@0x5ed848  (144 slots)
jump table: ids 8302..8551  targets@0x5ed8d8  bytes@0x5ed908  (250 slots)
total slots: 611   live cases: 63   default: 0x5ed759
```

### 兩層的分工

| 層 | 函式 | vtable 槽 | 有效 id | 角色 |
|---|---|---|---|---|
| 1 | `sub_5ECE70` | `[36]` (+144) | **63** | `CInterfaceLayer` 共用 |
| 2 | `sub_6F4690` | `[43]` (+172) | **96** | `CInterfaceLayer_Lobby` |

- **兩層都接（8 個）**：`1004, 1501, 3514, 5202, 5504, 6077, 6084, 8280`
- **只有第一層（55 個）**：`1302, 1502, 1503, 3016, 3018, 3515, 5032, 5034,
  5046, 5051, 5203, 5205, 5314, 5552, 5562, 6056, 6110, 6122, 6300, 6315,
  6352, 6381, 6383, 6751, 6753, 6757, 6758, 6760, 6762, 6877, 6901, 8302,
  8304, 8306, 8309, 8313, 8322, 8352, 8497, 8498, 8500, 8551, 8713, 8719,
  8725, 8727, 8805, 9366, 9445, 9450, `10023`, `10024`, 15005, 15006, 15010`
- **只有第二層（88 個）**：`3002, 3004, 3006, 3008, 3012, 3451, 3461, 3502,
  3506, 4010, 5002, 5042, 5317, 5319, 5506, 5508, 5510, 6011, 6017, 6030,
  6039, 6041, 6045, 6062, 6068, 6102, 6152, 6168, 6172, 6220, 6301, 6302,
  6306, 6308, 6311, 6314, 6317, 6331, 6336, 6340, 6341, 6344, 6346, 6348,
  6350, 6354, 6412, 6420, 6421, 6712, 6726, 6728, 6730, 6736, 6740, 6767,
  6773, 6813, 6835, 6896, 7077, 7100, 7101, 7108, 7112, 7201, 7301, 7420,
  7422, 8002, 8006, 8020, 8066, 8070, 8081, 8083, 8212, 8262, 8281, 8437,
  8613, 8619, 8801, 9301, 9303, `10022`, `32100`, `40000`*

**合計 151 個 id** → `analysis/lobby_ids.json` → `server/fssb/lobby_ids.py`

★ 注意 `10022`（第二層）與 `10023`/`10024`（第一層）**確實**在派發表裡，
但 `10007` / `10032` / `1101` **不在**。這解釋了為什麼在客戶端只找得到
10007/10032 的「本地事件」呼叫點。

## 7.4 第一層 `sub_5ECE70`（示範：三個跳表）

不需要逐個列出——`analysis/dispatch_5ECE70.json` 有全部對照。摘錄：

| id | 落點 | id | 落點 |
|---|---|---|---|
| 5032 | `0x5ED1EB` | 5034 | `0x5ED1D5` |
| 5046 | `0x5ED377` | 5051 | `0x5ED3A3` |
| 5202 | `0x5ED217` | 5203 | `0x5ED29B` |
| 5205 | `0x5ED2C7` | 6758 | `0x5ED580` |
| 6760 | `0x5ED596` | 6762 | `0x5ED5AC` |
| 6877 | `0x5ED622` | 6901 | `0x5ED335` |

立即數比較的那些（`1302, 1502, 1503, 3016, 3018, 3514, 3515, 5314, 5504,
5552, 5562, 6056, 6077, 6084, 6110, 6122, 6300, 6315, 6352, 6381, 6383,
6751, 6753, 6757, 6901 …`）沒有跳表落點，但同樣是有效 case。

## 7.5 大廳 handler 不自己解析 payload

這是很重要的一點。以 `sub_5FFB60`（id 3004）、`sub_722FD0`（id 5026 家族）、
`sub_722EF0`（id 3506）為例：

```c
int __thiscall sub_5FFB60(_DWORD **this, int a2, unsigned __int16 a3)
{
  v7  = (*(this[36]->vfn[44]))(this[36]);          // 介面管理器
  v12 = (*(v7->vfn[44]))(v7, 28);                  // 子介面 #28
  v11 = (*(v7->vfn[44]))(v7, 23);                  // 子介面 #23
  if ( sub_5F7F20(v11) == 1 ) {                    // 活著嗎
      memcpy(&v9, (void*)a2, 4);                   // 只讀了前 4 bytes
      switch (v9) { case 0: case 1: … 
          (*(v11->vfn[160]))(v11, 1, a2, a3);      // 整個 payload 轉發
```

**⇒ 大廳派的 handler 只做「路由」，payload 的欄位格式屬於被轉發到的
子介面（`slot 44` 的編號 23/28/99/100 …），不屬於大廳。**

所以「把 84/96 個 id 全部當成獨立 schema」是錯的方向。
真正的 schema 在子介面上，而子介面是一組 GUI 控制器。

---

## 7.6 大廳玩家資訊：還沒接上

`text_lobby_userinfo_name / sp / bp` 三個文字由 `sub_6ED600` **初始化**
（它只建立 UI 元素，不是資料更新）：

```c
*(this + 196) = sub_C4A190(ui_lobby, "text_lobby_userinfo_name");
*(this + 200) = sub_C4A190(ui_lobby, "text_lobby_userinfo_sp");
*(this + 204) = sub_C4A190(ui_lobby, "text_lobby_userinfo_bp");
*(this + 208) = sub_C4A190(ui_lobby, "text_lobby_userinfo_trophy");
*(this + 212) = sub_C4A190(ui_lobby, "text_remain_skill_point");
```

真正的寫入者是 `sub_6EDE30`（146 行）與 `sub_6ED5D0`。
**把 `sub_6EDE30` 對回封包 id 是下一步的首要工作。**

---

## 7.7 伺服器目前的狀態（誠實版）

| 項目 | 狀態 |
|---|---|
| TCP 握手 #10 → #11 → #12 | ✅ 已驗證，60/60 |
| 3005 登入包（74 bytes 雙變體） | ✅ 與真實機器碼逐位元組相同 |
| 派發 id 表 | ✅ 151 個，機器碼解出 |
| 送 10007 / 10032 / 1101 | ❌ 不做（客戶端兩層都 miss） |
| 大廳玩家資訊包 | ⬜ 未接上（§7.6） |

`server/lobby/session.py` 現在**握手完畢後只記錄，不主動推送**。
這是刻意的：在還沒確認大廳第一個必要封包之前，亂送只會誤導。

### 下一步

> 部分已由第八章完成，見 `analysis/08_part7_ui_interfaces.md`。

1. ~~找大廳玩家資訊的 handler~~ → **6077 = `sub_71A0B0`，格式已由機器碼驗證**
   （SP = payload[4]、BP = payload[8]）。★ 注意：`sub_6EDE30` 猜錯了，
   它是羣體戰面板，不是玩家資訊。
2. ~~反推大廳進入時有沒有 client → server 的「我進來了」封包~~
   → **已解：6167（空包）與 7415（`FF FF FF FF`）**，
   由 `CInterfaceLayer_Lobby::sub_6EE640`（vtable[41]）送出，
   兩者在兩個派發器裡都**沒有 case**（單向）。
   見 `analysis/10_lobby_entry.md`。
3. 子介面編號已對回類別（第八章 108 項表）：23 / 28 / 99 / 100 都是
   `CGUIContainer`，真正的畫面層是 **28 = `CInterfaceLayer_UserList`**、
   **32 = `CInterfaceLayer_UserInfo`**。這兩個的 payload 仍未展開。
4. ~~玩家**名字**的 setter~~ → **已解：6011（`sub_70D5E0`）**，
   名字在 payload[20..35]（固定 15 bytes），
   由 `sub_70F350` 以 `T_INFO_LOBBY_USERINFO_01` 寫入
   `text_lobby_userinfo_name`。見 `analysis/09_player_info_6011.md`。

> ⚠ **本章的 id 數量算錯了，已修正（見第 9 章）。**
>
> `dispatch_table.py` 只解「位元組跳表」的槽，漏掉 `sub_6F4690` 裡
> **71 個直接寫成 `case 0xNNNNu:` 的內聯 arm**（body 就在
> `cmp [slot], imm` 之後，沒有跳表可解）。
>
> | | 跳表 | 內聯 | 合計 |
> |---|---|---|---|
> | `sub_6F4690` | 79 | 21 | **100** |
> | `sub_5ECE70` | 23 | 43 | **66** |
> | 聯集 | 102 | 63 | **158** |
>
> 所以下面寫的「96 / 63 / 151」全部要換成「100 / 66 / 158」。
> `server/fssb/lobby_ids.py` 已重生成。
>
> 6011（`0x177B`）就是被漏掉的一個——它是**完整的玩家資訊包**。

---

## 7.8 工具

| 檔案 | 用途 |
|---|---|
| `analysis/dispatch_table.py` | ★ 從機器碼解 switch 跳表，輸出 `dispatch_<addr>.json` |
| `analysis/dispatch_6F4690.json` | 大廳層 96 個有效 id + 落點 |
| `analysis/dispatch_5ECE70.json` | 共用層 63 個有效 id + 落點 |
| `analysis/lobby_ids.json` | 兩層合併（151）+ 交集（8） |
| `analysis/lobby_incoming.py` | ⚠ 早期嘗試（字面解析），結論已被 `dispatch_table.py` 取代 |
| `server/fssb/lobby_ids.py` | 生成檔，`is_lobby_packet(pid)` |

重新生成：

```sh
python3 analysis/dispatch_table.py 5ECE70
python3 analysis/dispatch_table.py 6F4690
```
