# 第 8 章：介面工廠與大廳 UI 樹

> 第 7 章找到兩層封包派發器（151 個 id）。這一章回答「派發之後，
> payload 到底交給了誰」。
>
> 結論先講：**大廳 handler 幾乎不解析 payload，它們只是把整包轉發給
> 某個 UI 子介面。** 所以封包格式屬於那些子介面，而子介面由一個
> 108 項的介面工廠統一建立。

---

## 8.1 介面工廠 `sub_59B7B0`

```c
_DWORD *__thiscall sub_59B7B0(int this, int layer_id)
{
    if (layer_id > 0x6B) return 0;                 // 108 個介面
    jmp dword ptr [layer_id*4 + 0x59E0F4];         // 跳表
  case 2:
    p = operator new(0x37C);                       // 892 bytes
    return CInterfaceLayer_Lobby::ctor(p);
  ...
}
```

每個 case 都是同一個形狀：

```
push <size>          ; operator new
call 0xFE0CD6        ; operator new
mov  ecx, eax
call <ctor>          ; 建構子（內部會 mov [eax], <vtable>）
```

所以只要讀「pushes 的立即數」與「呼叫的建構子」，就能把 108 個介面全部
列出來；再用建構子寫入的 vtable 反查類別名（`PyClassInformer` 有註記）。

產出：`analysis/interface_factory.json`

---

## 8.2 完整表（108 項）

`CGUIContainer` = 純 GUI 元件（按鈕、彈窗、清單列），不是「畫面層」。
其餘 28 個是 `CInterfaceLayer_*`：

| id | 類別 | 大小 | 角色 |
|---|---|---|---|
| **2** | **`CInterfaceLayer_Lobby`** | `0x37C` | ★ 大廳主畫面 |
| 3 | `CInterfaceLayer_Room` | `0x8D0` | 房間 |
| 7 | `CInterfaceLayer_Rank` | `0xA94` | 排名 |
| 15 | `CInterfaceLayer_ItemShop` | `0x14C0` | 道具店 |
| 16 | `CInterfaceLayer_MyItemShop` | `0x53C` | 我的道具 |
| 17 | `CInterfaceLayer_ItemPopup` | `0x9EC` | 道具提示 |
| 20 | `CInterfaceLayer_SkillShop` | `0x700` | 技能店 |
| 21 | `CInterfaceLayer_Option` | `0x518` | 設定 |
| 27 | `CInterfaceLayer_MySkillShop` | `0x745C` | 我的技能 |
| **28** | **`CInterfaceLayer_UserList`** | `0x120` | ★ 玩家列表 |
| **32** | **`CInterfaceLayer_UserInfo`** | `0x4E0` | ★ 玩家資訊面板 |
| 43 | `CInterfaceLayer_ClubList` | `0x1A8` | 社團列表 |
| 51 | `CInterfaceLayer_ChannelList` | `0x140` | 頻道列表 |
| 56 | `CInterfaceLayer_Episode` | `0x1DC` | 劇情 |
| 57 | `CInterfaceLayer_ClubLobby` | `0x2A8` | 社團大廳 |
| 58 | `CInterfaceLayer_UserListClub` | `0x108` | 社團玩家列表 |
| 59 | `CInterfaceLayer_MatchRecord` | `0xE0` | 對戰記錄 |
| 62 | `CInterfaceLayer_VSLobby` | `0x9CC` | VS 大廳 |
| 63 | `CInterfaceLayer_VisualLobbyList` | `0x12C` | VS 列表 |
| 66 | `CInterfaceLayer_Mission` | `0x16C` | 任務 |
| 76 | `CInterfaceLayer_Tournament` | `0x24C` | 錦標賽 |
| 88 | `CInterfaceLayer_RandomCardShop` | `0x2590` | 隨機卡店 |
| 90 | `CInterfaceLayer_SpecialClothesShop` | `0xB44` | 特殊服裝店 |
| 92 | `CInterfaceLayer_CoachCardShop` | `0x1220` | 教練卡店 |
| 93 | `CInterfaceLayer_MyCoachCard` | `0x2DC` | 我的教練卡 |
| 100 | `CInterfaceLayer_GroupBattleList` | `0x120` | 羣體戰列表 |
| 101 | `CInterfaceLayer_PopupBuyMultiStatItem` | `0xA6C` | 多屬性道具購買 |
| 105 | `CInterfaceLayer_GroupBattleResult` | `0xE0` | 羣體戰結果 |

★ 三個關鍵：**2（大廳）、28（玩家列表）、32（玩家資訊面板）**。

---

## 8.3 ★6077 就是大廳玩家資訊包（已確認格式）

`sub_71A0B0`（`sub_6F4690` 的 case 6077）全文只有 61 行：

```c
int __thiscall sub_71A0B0(_DWORD **this, int *a2, int a3)
{
  v12 = (*(this[36]->vfn[92]))(this[36]);   // 玩家資料區
  v15 = (_DWORD *)(v12 + 1416);             // 欄位基底

  *(_DWORD *)(v12 + 3916) = a2[1];          // payload[4..7]
  *(_DWORD *)(v12 + 3912) = a2[2];          // payload[8..11]

  sprintf_s(Buffer, 0x40, "%d", v15[625]);
  sub_C440E0(v7[50], Buffer);               // this[50] = text_lobby_userinfo_sp

  sprintf_s(Buffer, 0x40, "%d", v15[624]);
  sub_C440E0(v7[51], Buffer);               // this[51] = text_lobby_userinfo_bp

  /* 若 +6698 非 0，再寫 text_lobby_userinfo_champion_count = v15[627] */
}
```

`v7[50]` / `v7[51]` 就是 `sub_6ED600` 建立 UI 時存下的
`text_lobby_userinfo_sp` / `text_lobby_userinfo_bp`（`this+200` / `this+204`）。

### 封包 6077 的格式

| 位移 | 大小 | 內容 |
|---|---|---|
| 0 | 4 | 未使用（`*a2` 讀了但沒存） |
| 4 | 4 | → `+3916` 的 dword |
| 8 | 4 | → `+3912` 的 dword |
| 合計 | 12 | |

`SP` 來自 `v15[625]`（即 `+1416+2500 = +3916`），
`BP` 來自 `v15[624]`（即 `+1416+2496 = +3912`）。

⇒ **`+3916` = SP、`+3912` = BP，兩者都是 u32，以十進位字串顯示。**

**⇒ 伺服器送 6077 的三個 u32 就能更新大廳的 SP / BP。**
這是第一個有實際語意、且確定在派發表裡的大廳封包。

### 機器碼驗證

`analysis/verify_6077.py` 用 unicorn 直接跑**真實的 `sub_71A0B0`**
（樁掉 vfn[`0x5c`] 的 getter 與 UI setter）：

```
payload = (0xDEAD, 1234, 5678)
  [0] 0xDEAD -> 丟棄 (by design)
  [1] 1234   -> +3916 = 1234    OK
  [2] 5678   -> +3912 = 5678    OK
```

⇒ 偏移不是從反編譯猜的，是執行機器碼後讀出來的。

---

## 8.4 玩家資訊面板（id 32 `CInterfaceLayer_UserInfo`）

> ✅ 後續：第 9 章找到了完整的玩家資訊包 **6011**
> （`sub_70D5E0` → `sub_70F350`），名字／SP／BP／道具全都在裡面。
> 見 `analysis/09_player_info_6011.md`。

`analysis/interface_factory.json` 給了類別，但 `CInterfaceLayer_UserInfo`
的欄位仍在挖。已知 `sub_86EDA0`（`CInterfaceLayer_UserInfo` 的方法）
用 `vfn+160` 派發 id 12 與 14。

---

## 8.5 大廳生命週期

| 事件 | 函式 | 說明 |
|---|---|---|
| 物件建立 | `sub_59B7B0(2)` → `sub_6ED1D0` | 892 bytes，vtable `0x1093684` |
| 進入 | `sub_6EE640`（vtable[41]，743 行） | 重置狀態、建 UI |
| 建 UI | `sub_6ED600`（只在 `this+192 == 0` 時） | `ui_lobby` + `ui_userinfo_tag.bml` |
| 逐幀 pump | `CInterfaceLayer::sub_5E77E0` | 收包 → `sub_5ECE70` + `sub_6F4690` |
| 離開 | `sub_6F0C70` | 切換畫面 |

### 6077 的實際寫入位置（`0x71A0F7`）

```
mov  edx, [ebp+8]        ; a2 = payload
mov  [ebp-4], edx
... memcpy(&[ebp-0x4C], a2, 4)          ; *a2      -> 丟棄
... memcpy([ebp-0x50]+0x9C4, a2+4, 4)   ; payload[4] -> v12+1416+2500 = +3916 (SP)
... memcpy([ebp-0x50]+0x9C0, a2+8, 4)   ; payload[8] -> v12+1416+2496 = +3912 (BP)
```

⇒ `+0x9C0 = 2496 = 624*4`、`+0x9C4 = 2500 = 625*4`，與顯示端的
`v15[624]` / `v15[625]` 對得上，是同一組欄位。

---

## 8.6 工具

| 檔案 | 內容 |
|---|---|
| `analysis/interface_factory.py` | 解介面工廠跳表（若要重跑） |
| `analysis/interface_factory.json` | 108 項：id / size / ctor / vtable / class |
| `server/fssb/interfaces.py` | 生成檔，`name_of(2) == 'CInterfaceLayer_Lobby'` |

重新生成：

```sh
python3 analysis/interface_factory.py
```
