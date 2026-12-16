# 按鈕｜從 enable、visible 到兩個 Room 方法

[房內流程](../room.md) · [大廳](../lobby.md) · [選場](../ui.md) · [比賽](../match.md)

## 兩種按鈕、兩個不同的開關

`C200E0` 的 button 讀取段先分 check、radio、anim；本表的 normal 走餘下的 `CGUIButton`。`C43960` 把類型值存到按鈕物件 +152，`C43980` 取值，不是 BML 子號。

| 類型 | 值 | 建構呼叫 | 虛表 | enable → v8 | visible → v9 | 狀態欄 | 放開 → Room |
| --- | --- | --- | --- | --- | --- | --- | --- |
| normal | 1 | C24DD1 | 10C0F5C | C24F87 → C45740 | C2507B → C3CBA0 | +164 | v10 81BD40 |
| anim | 2 | C23741 | 10C1C0C | C2392D → C65200 | C23A75 → C3CBA0 | +176 | v11 823C60 |

- **v8（虛表 +32）**：讀 BML 的 `./enable` 有值才呼叫。兩種實作都寫物件 +64；傳入非 1 都會要求狀態 1。傳 1 時 anim 要求 0，normal 若原狀態是 2 不在這裡改回 0。
- **v9（+36）**：`./visible` 對應 +68。兩種 v11（`C452B0 / C64E20`）都先看它再呼 `C50AC0`。同樣編號的 **Room.v11** 則是另一個物件的方法。
- 這是用讀取器命名兩個欄，不假定每個 BML 都有 `enable / visible` 節點。後面的表記最後一次要求的值，不能取代當時完整的狀態。

## 左鍵按下和放開

| Room v53 | 分支 | 呼叫 → 走訪 | 群組 / 單件 | 測試 | 按鈕方法 | 名稱 |
| --- | --- | --- | --- | --- | --- | --- |
| 0x201 | 810418 | 81045E → C39F90 | C3A109 / C3A13B | C3A160 | v2 | C3A218 |
| 0x202 | 810490 | 8104D7 → C3A6A0 | C3A819 / C3A861 | C3A8D0 | v3 | C3A978 |

按下命中時在 S+32 留名字。放開走訪看物件 +68，按鈕 v3 通過才比先前的名字。v3 經基類轉 v32（虛表 +128）：`C452E0 / C64E50` 都比當時 +120 起的四界，**含邊界**。這和[右鍵選人](room-chief.md)不同。另取狀態，等於 1 會回 0。

名稱相同再由 `C3AAD8` 跳表以類型值減 1 查分支：`C3A9CC` 呼 Room.v10、`C3A9E6` 呼 Room.v11。這不是按下時 `C3A31C` 的跳表，也不是[大廳的 radio](lobby-selection.md)放開時的 v13。

## 同座標不等於相同動作

用按鈕種類決定要在哪個函式比對**完整** ID。S+ 只列 v41 查名後存指標的五個欄；– 不排除其他查找。

| 版面 | 子號 | ID | normal 目標 x y w h | S+ | 比較 | C 行 |
| --- | --- | --- | --- | --- | --- | --- |
| TWN | 68 | button_players_left | 0 0 0 0 | – | v10 81C9FC | 582963 |
| TWN | 69 | button_players_right | 0 0 0 0 | – | v10 81CB46 | 582988 |
| TWN | 76 | button_map_left | 823 546 18 35 | – | v10 81C9AE | 582953 |
| TWN | 77 | button_map_right | 984 546 18 35 | – | v10 81C9D5 | 582958 |
| TWN | 82 | button_teamchange | 775 621 70 58 | – | v11 823C94 | 586295 |
| TWN | 84 | button_gamestart | 923 621 70 58 | 1784 | v11 823DE3 | 586319 |
| TWN | 86 | button_gamepause | 923 621 70 58 | 1788 | v11 824777 | 586486 |
| TWN | 91 | button_cancelteamgame | 849 621 70 58 | 1792 | v11 824AD3 | 586555 |
| Free | 27 | button_players_left | 691 520 15 16 | – | v10 81C9FC | 582963 |
| Free | 28 | button_players_right | 797 520 15 16 | – | v10 81CB46 | 582988 |
| Free | 35 | button_map_left | 823 546 18 35 | – | v10 81C9AE | 582953 |
| Free | 36 | button_map_right | 984 546 18 35 | – | v10 81C9D5 | 582958 |
| Free | 38 | button_gamestart | 923 621 70 58 | 1784 | v11 823DE3 | 586319 |
| Free | 39 | button_gamepause | 923 621 70 58 | 1788 | v11 824777 | 586486 |
| Ready | 8 | button_Ready | 885 621 78 63 | 1844 | v11 823EF9 | 586335 |
| Ready | 9 | button_ReadyCancel | 885 621 78 63 | 1848 | v11 823F48 | 586344 |

TWN #84 與 #86 重疊，Ready #8 與 #9 也重疊。TWN #68、69 定義的四個目標都是零矩形，但 Free #27、28 有尺寸。不能由名字比較或矩形單獨推出可以點。

`room-buttons.tsv` 另列 TWN #38…42 [位置選單](room-dropdown.md)。[面板開關](room-gates.md)、[準備重畫](room-ready.md)、[按鍵動作](room-actions.md)分段核對，箭頭另見[選場與人數](room-options.md)。
