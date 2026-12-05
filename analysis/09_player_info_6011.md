# 第 9 章：6011 —— 真正的玩家資訊包

> 第 8 章確認了 6077 只是 SP/BP 的「輕量更新」。
> 這一章找到**完整**的玩家資訊包：**6011**。
> 它一次填滿整個 `ui_userinfo_tag.bml` 面板——名字、SP、BP、道具列表。

---

## 9.1 找到的過程（兩次誤判）

我在第 8 章結尾寫「名字 setter 未定位」。這章一開始也走了兩條錯路：

**錯路①**：以為名字在 `this+196`（`text_lobby_userinfo_name` 的快取指標）。
所以全檔搜 `sub_C440E0`（`SetText`）的第 1 個參數是不是 `[49]`/`+196`。
1304 個呼叫點，其中 7 個命中，逐一檢查後**全是誤報**：

| 命中 | 實際是什麼 |
|---|---|
| `sub_6ED600` | 只是取 widget 指標，不是設定 |
| `sub_89DDE0` `v14+196` | `CInterfaceLayer_PopupGroupBattleBuff` 的 `text_groupscore` |
| 其餘 | 各自介面的同偏移欄位 |

**錯路②**：以為名字由某個 lobby handler 寫入。
把 `sub_6F4690` 的 46 個 handler 全解出來，檢查誰碰 `[49]`——**一個都沒有**。

⇒ 推論：名字不是由「大廳這一層」設定的。

---

## 9.2 突破：`sub_70F350`

改成反過來找：**誰把 `text_lobby_userinfo_name` 的快取槽當成 `SetText` 目標**。
結果只有一個是真正的：

```
384560  sub_C440E0((int)v6[49], Buffer);
```

它所在的函式是 **`sub_70F350`**，而且整段一看就懂：

```c
v12 = (*(this[36]->vfn[92]))(this[36]);
v20 = v12 + 4056;          // 0xFD8
v19 = v12 + 1416;          // 0x588
sprintf(Buffer, T_INFO_LOBBY_USERINFO_01, ...);
sub_C440E0(v6[49], Buffer);                  // text_lobby_userinfo_name
sprintf_s(Buffer, 0x100, "%d", *(v19 + 2500));
sub_C440E0(v6[50], Buffer);                  // text_lobby_userinfo_sp
sprintf_s(Buffer, 0x100, "%d", *(v19 + 2496));
sub_C440E0(v6[51], Buffer);                  // text_lobby_userinfo_bp
sprintf_s(Buffer, 0x100, "%d", v20[54]);
sub_C440E0(v6[52], Buffer);                  // text_lobby_userinfo_trophy
sprintf_s(Buffer, 0x100, "%d", v20[96]);
sub_C440E0(v6[53], Buffer);                  // text_remain_skill_point
sub_C407F0(v6[54], v20[49]);                 // vartexture_position
```

注意 `+2500` = SP、`+2496` = BP——**跟第 8 章 6077 驗證過的完全一樣**。
兩條路徑寫的是同一組欄位，互相印證。

名字用的是格式 token `T_INFO_LOBBY_USERINFO_01`，資料來源是
`v20 = player + 4056` 的**記憶體內容**，不是任何封包欄位的字串長度前綴。

---

## 9.3 `sub_70D5E0` = id 6011

`sub_70F350` 有 6 個呼叫者。其中一個是 `sub_70D5E0`，
而它在 `sub_6F4690` 的位置是：

```c
case 0x177Bu:                       // 0x177B = 6011
  sub_70D5E0((_DWORD **)this, a3, a4);
  return;
```

**6011 就是完整的玩家資訊包**。

> ⚠ **第 7 章的跳表本身有洞，這不只影響 6011。**
>
> `dispatch_table.py` 只解「位元組索引跳表」的槽。但 `sub_6F4690` 還有
> **71 個直接寫成 `case 0xNNNNu:` 的 arm**（`0x1582`–`0x2726` 這一大段，
> 包含 `a2 > 0x177B` 的分支）。那些 case 的 body 是**內聯**在
> `cmp [ebp-0x20], imm` 之後，沒有跳表可解，所以整段被漏掉了。
>
> 修正後的數字（`dispatch_table.case_arms()`）：
>
> | 來源 | 跳表落點 | 內聯 case | 合計 |
> |---|---|---|---|
> | `sub_6F4690` | 79 | 21 | **100** |
> | `sub_5ECE70` | 23 | 43 | **66** |
> | 聯集 | 102 | 63 | **158** |
>
> 舊文件寫「96 / 63 / 151」是**兩處都算錯**：96 漏了內聯 arm，
> 而 63 其實是「內聯 case 的聯集」而不是 `5ECE70` 的總數。
> `server/fssb/lobby_ids.py` 已重生成為 158 個 id，並保留
> `LOBBY_LAYER` / `SHARED_LAYER` / `*_INLINE` 的分層。

---

## 9.4 payload 格式

`sub_70D5E0` 用 `Src` 游標逐欄位 `memcpy`。變體標記在 offset 0，
**只有 `v206 == 1` 會走完整解析**（其他值直接跳過）。

| 位移 | 大小 | 目的地 | 意義 |
|---|---|---|---|
| 0 | 4 | `v206` | **變體標記，必須是 1** |
| 4 | 4 | `[ebp-0x140]` | 未分類 |
| 8 | 4 | `[ebp-0x13C]` | 未分類（只用低 16 位） |
| 12 | 4 | `[ebp-0x138]` | 未分類 |
| 16 | 4 | `[ebp-0x2C]` | 未分類 |
| **20** | **15** | **`player+4057`** | ★ **名字**（固定 15 bytes，NUL 補滿） |
| 35 | 4 | `player+4236` | 未分類 |
| 39 | 4 | `player+4436` | 未分類 |
| 43 | 4 | `player+4248` | 未分類 |
| 47 | 4 | `player+4252` | 未分類 |
| **51** | **4** | **`player+2496`** | ★ **BP** |
| **55** | **4** | **`player+2500`** | ★ **SP** |
| 59 | 4 | `player+4256` | 未分類 |
| 63 | 4 | `player+4072` | 未分類 |
| 67 | 4 | `player+4076` | 未分類 |
| 71 | 2 | `[ebp-0x134]` | 未分類 |
| 73 | 2 | `player+4268` | 未分類 |
| **75** | **4** | **`v202`** | ★ **道具列表長度 n** |
| 79 | 4n | 迴圈 | `n` × 道具 id（各經 `sub_557630` 查表） |
| 79+4n | 4 | `player+184` | 未分類 |
| 83+4n | 4 | `player+188` | 未分類 |

⇒ 固定部分 **79 bytes**（`FIXED_SIZE`），加上 `4n + 8`。
名字是**固定 15 bytes**，不是長度前綴字串——這是機器碼
（`push 0xf; ...; call memcpy`）實際做的事，所以超過 14 個字元會被截斷。

### ⚠ 一個容易踩的陷阱

`vfn[92]` 在機器碼裡是 **`mov eax, [edx+0x5c]; call eax`**。
`0x5c` 是**位元組位移** = 第 23 個 vtable 槽，**不是** `vfn[92]`。
反編譯器把它印成 `vfn[92]` 是誤導（看起來像索引）。

我第一次跑 EMU 驗證時就是踩這個：把 slot 寫在 `vt+92*4`，
結果 getter 沒被呼叫，函式只跑了 14 條指令就結束。

---

## 9.5 機器碼驗證（`analysis/verify_6011.py`）

`sub_70D5E0` 有將近 11KB 的區域變數（`__chkstk` 探測 `0x2ad0`）和 SEH 框架。
unicorn 的 x86 不支援設定 FS 段基底，所以**不能從函式入口跑**。

做法：手工搭好它期望的堆疊框架，直接從 **`0x70D6C1`**（第一個欄位複製）
進入，讓純解析邏輯跑完：

```
    [ebp-0x2a68]  this
    [ebp-0x148]   player+0xFD8
    [ebp-0x14C]   player+0x588
    [ebp-0x10]    Src = payload+4
```

結果（191 條指令）：

```
real sub_70D5E0 parser, payload = 87 bytes
  name @payload[20], 15 bytes -> b'HERO_NAME'   OK
  payload[51] -> +2496 (BP) = 999   OK
  payload[55] -> +2500 (SP) = 777   OK
  payload[35] -> +0xB4  = 0x5555   OK
  payload[39] -> +0x17C = 0x6666   OK
  payload[43] -> +0xC0  = 0x7777   OK
  payload[47] -> +0xC4  = 0x8888   OK
  payload[59] -> +0xC8  = 0x9999   OK
  payload[63] -> +0x10  = 0xaaaa   OK
  payload[67] -> +0x14  = 0xbbbb   OK
  fssb.player_record agrees: OK
```

⇒ **每個偏移都是執行機器碼之後讀出來的，不是從反編譯碼猜的。**

---

## 9.6 伺服器現在送什麼

`lobby/session.py` 在 3005 成功之後依序送：

1. **6011** —— 完整玩家面板，名字取自 3005 的帳號欄位
2. **6077** —— SP/BP 輕量刷新

```python
info = PlayerInfo(name=conn.player_name, sp=0, bp=0)
conn.send_packet(6011, player_record.build(info))
conn.send_packet(6077, player_stats.build(Stats(sp=0, bp=0)))
```

拿到兩個封包而且都解碼成功：

```
server pushes 6011 after 3005     OK 6011
6011 payload decodes              OK 87
6011 carries the account name     OK 'testacct'
then 6077                         OK 6077
6077 payload decodes              OK '00 00 ...'
and nothing else                  OK None
```

---

## 9.7 仍然未解

1. **6011 的 13 個「未分類」dword 分別是什麼**（`+4236`、`+4436`、
   `+4248`、`+4252`、`+4256`、`+4072`、`+4076`、`+184`、`+188`、`+4268`…）。
   目前全部送 0。
2. **`player+4072`/`+4076` 為什麼傳兩次 `+0xD4`**（`0x20` 那個複製是陣列）。
3. **道具 id 的查表格式**（`sub_557630`）。
4. **大廳是否會主動發「我進來了」封包**——仍未確認；如果有的話，
   那才是伺服器最該先回的東西。
5. 6011 的**變體 2**（`v206 != 1`）走哪條路徑。

---

## 9.8 檔案

| 路徑 | 內容 |
|---|---|
| `analysis/verify_6011.py` | 跑真實 `sub_70D5E0` 解析段，驗證全部偏移 |
| `server/fssb/player_record.py` | 6011 的 build / parse / describe |
| `analysis/09_player_info_6011.md` | 本章 |
| `server/fssb/player_stats.py` | 6077（第 8 章） |
| `analysis/verify_6077.py` | 6077 的機器碼驗證 |
