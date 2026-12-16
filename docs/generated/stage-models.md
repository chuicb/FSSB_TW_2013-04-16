# 場景：對照 NSF 原路徑與場地包內檔名

[欄位與呼叫證據](../asset-loading.md) · [原統計](references.md) · [同名 XML/BML](markup.md) · [音效](audio.md)

只試 B79090 的一般物件分支。SMD 取記憶體 +8 的末段、SAP 取非空 +136 的末段，回到 NSF 所在包比對；+112 只作對照。命中指找到檔，不表示實際載入。

三組範圍相互包含：全體、只取 stage.nsf、只取表列場地的 stage.nsf。次數含重複；跨包同／異內容都要求兩邊各有一份，再比完整 SHA-256。

| 範圍 | NSF | 欄 | 次數 | 同路徑 | 僅場地包 | 跨包同內容 | 跨包異內容 | 僅原路徑 | 皆缺 | 場地包命中 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 全體 | 38 | SMD | 1881 | 981 | 470 | 365 | 63 | 0 | 2 | 1879 |
| 全體 | 38 | SAP | 279 | 175 | 26 | 49 | 29 | 0 | 0 | 279 |
| 預設 | 25 | SMD | 1212 | 601 | 339 | 217 | 55 | 0 | 0 | 1212 |
| 預設 | 25 | SAP | 187 | 107 | 24 | 35 | 21 | 0 | 0 | 187 |
| 表列預設 | 20 | SMD | 954 | 343 | 339 | 217 | 55 | 0 | 0 | 954 |
| 表列預設 | 20 | SAP | 147 | 67 | 24 | 35 | 21 | 0 | 0 | 147 |

## 場地包未命中

以下序號從 0 起。ID 是物件 +104 的值，不拿序號替代；offset 從 NSF 起算，指向 type DWORD。

| NSF | 序號 | ID | offset | 原路徑 | 場地包候選 |
| --- | --- | --- | --- | --- | --- |
| `stage10/stage_10-.nsf` | 5 | 6 | 0x357 | stage10/rs.smd | stage10/rs.smd |
| `stage10/stage_10-.nsf` | 7 | 8 | 0x47b | stage10/rs.smd | stage10/rs.smd |

## 原路徑也存在但內容不同：每個 NSF、每欄各取首例

末兩欄是 SHA-256 前 10 碼。

| NSF | 序號 | ID | offset | 原路徑 | 場地包 | 原 SHA | 場 SHA |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `stage01/stage.nsf` | 87 | 88 | 0x33ca | stage04/npca03.smd | stage01/npca03.smd | d24bb74f6f | b70435172f |
| `stage01/stage.nsf` | 87 | 88 | 0x33ca | stage04/npc01.sap | stage01/npc01.sap | f9e9804705 | fd16407c0d |
| `stage01/stage01-.nsf` | 87 | 88 | 0x33ca | stage04/npca03.smd | stage01/npca03.smd | d24bb74f6f | b70435172f |
| `stage01/stage01-.nsf` | 87 | 88 | 0x33ca | stage04/npc01.sap | stage01/npc01.sap | f9e9804705 | fd16407c0d |
| `stage04/stage.nsf` | 27 | 28 | 0x128b | stage07/npc13.sap | stage04/npc13.sap | c1cbcdf071 | 520e408512 |
| `stage04/stage.nsf` | 43 | 44 | 0x1d4d | stage07/npcb01.smd | stage04/npcb01.smd | 6064373369 | 2b12a6764a |
| `stage07/stage.nsf` | 16 | 17 | 0x942 | stage02/npca03.smd | stage07/npca03.smd | 2dfd73a9c7 | 383f859ede |
| `stage07/stage.nsf` | 16 | 17 | 0x942 | stage02/npc02.sap | stage07/npc02.sap | 79640e966b | badd41d024 |
| `stage12/stage.nsf` | 17 | 18 | 0x9d2 | stage14/npca01.smd | stage12/npca01.smd | e39e4f8acf | d4b97040d0 |
| `stage12/stage.nsf` | 17 | 18 | 0x9d2 | stage14/npc01.sap | stage12/npc01.sap | b8cb4acb3b | 108299aa56 |
| `stage44/stage.nsf` | 13 | 14 | 0x7ab | stage01/npcb01.smd | stage44/npcb01.smd | fba717e385 | 3cd2c0648d |
| `stage44/stage.nsf` | 18 | 19 | 0xadc | stage01/npc06.sap | stage44/npc06.sap | 297986b910 | b6e2fe4d2a |
| `stage45/stage.nsf` | 0 | 1 | 0x42 | stage44/01.smd | stage45/01.smd | e932f914a9 | fab6c21c58 |
| `stage45/stage.nsf` | 14 | 15 | 0x822 | stage44/npc02.sap | stage45/npc02.sap | 65ab4f99ed | 78d29b9794 |

## +112 若被當成模型名

忽略 ASCII 大小寫與頭尾空白後，仍有 31 筆不同；原欄位帶空白 30 筆。+124 全空。下表每個有差異的 NSF 取首例。

| NSF | 序號 | ID | offset | +8 末段 | +112 對照 |
| --- | --- | --- | --- | --- | --- |
| `stage02/\xbb\xe7\xba\xbb - stage02-.nsf` | 1 | 2 | 0xde | stage02/s2baseside2.smd | stage02/s2baseside1.smd |
| `stage02/stage.nsf` | 1 | 2 | 0xde | stage02/s2baseside2.smd | stage02/s2baseside1.smd |
| `stage02/stage02--.nsf` | 1 | 2 | 0xde | stage02/s2baseside2.smd | stage02/s2baseside1.smd |
| `stage04/stage.nsf` | 51 | 55 | 0x2256 | stage04/np03.smd | stage04/np07.smd |
| `stage100/stage.nsf` | 0 | 1 | 0x42 | stage100/23.smd | stage100/22.smd |
| `stage53/\xbb\xe7\xba\xbb - stage02-.nsf` | 1 | 2 | 0xde | stage53/s2baseside2.smd | stage53/s2baseside1.smd |
| `stage53/stage.nsf` | 1 | 2 | 0xde | stage53/s2baseside2.smd | stage53/s2baseside1.smd |
| `stage53/stage02--.nsf` | 1 | 2 | 0xde | stage53/s2baseside2.smd | stage53/s2baseside1.smd |

## 同場 SMD / SAP 主骨架

279 對中 270 對的每骨兩個 name65（截到 NUL）逐筆同序。其餘列在下表，共通數按兩名組合取重數交集。只比較名稱，未驗矩陣、軌道映射或播放。

| NSF | 序號 | ID | offset | SMD | SAP | 模型骨 | 動畫骨 | 共通 | 對照 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `stage04/stage.nsf` | 27 | 28 | 0x128b | reconstruction_9.smd | npc13.sap | 1 | 34 | 0 | 無交集 |
| `stage10/stage.nsf` | 5 | 6 | 0x357 | dj.smd | dj.sap | 86 | 85 | 85 | 動畫子集 |
| `stage10/stage_10-.nsf` | 9 | 10 | 0x5ab | dj.smd | dj.sap | 86 | 85 | 85 | 動畫子集 |
| `stage10/stage_10-.nsf` | 10 | 11 | 0x649 | dj.smd | dj.sap | 86 | 85 | 85 | 動畫子集 |
| `stage56/stage.nsf` | 21 | 22 | 0xd54 | npc_ani_04.smd | npc_ani_04.sap | 9 | 8 | 8 | 動畫子集 |
| `stage56/stage.nsf` | 29 | 30 | 0x130a | npc_ani_04_01.smd | npc_ani_04.sap | 9 | 8 | 8 | 動畫子集 |
| `stage57/\xb9\xe8\xc0\xd6\xbe\xee.nsf` | 2 | 16 | 0x1be | star_neon.smd | star_neon.sap | 56 | 7 | 7 | 動畫子集 |
| `stage57/stage.nsf` | 15 | 16 | 0x92e | star_neon.smd | star_neon.sap | 56 | 7 | 7 | 動畫子集 |
| `stage57/stage_noflash.nsf` | 15 | 16 | 0x932 | star_neon.smd | star_neon.sap | 56 | 7 | 7 | 動畫子集 |

## 逐檔明細

「僅場地」與「異內容」依 SMD / SAP 排列；末欄為 +112 與 +8 的末段異名筆數。

| NSF | SMD | SAP | 僅場地 | 異內容 | 場地包缺 | 異名 |
| --- | --- | --- | --- | --- | --- | --- |
| `stage01/stage.nsf` | 137 | 8 | 131 / 2 | 6 / 6 | 0 | 0 |
| `stage01/stage01-.nsf` | 139 | 10 | 131 / 2 | 8 / 8 | 0 | 0 |
| `stage02/\xbb\xe7\xba\xbb - stage02-.nsf` | 68 | 3 | 0 / 0 | 0 / 0 | 0 | 1 |
| `stage02/st02_rim.nsf` | 2 | 0 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage02/stage.nsf` | 77 | 11 | 0 / 0 | 0 / 0 | 0 | 1 |
| `stage02/stage02--.nsf` | 78 | 11 | 0 / 0 | 0 / 0 | 0 | 1 |
| `stage03/stage.nsf` | 69 | 9 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage03/stage03-.nsf` | 67 | 9 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage04/stage.nsf` | 58 | 12 | 55 / 7 | 3 / 5 | 0 | 3 |
| `stage05/stage.nsf` | 93 | 19 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage05/stage05-.nsf` | 93 | 19 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage06/stage.nsf` | 43 | 8 | 3 / 0 | 0 / 0 | 0 | 0 |
| `stage07/stage.nsf` | 23 | 4 | 17 / 0 | 6 / 4 | 0 | 0 |
| `stage08/stage.nsf` | 34 | 5 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage09/stage.nsf` | 31 | 5 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage09/stage09_n.nsf` | 31 | 5 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage10/stage.nsf` | 8 | 2 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage10/stage_10-.nsf` | 11 | 3 | 0 / 0 | 0 / 0 | 2 | 0 |
| `stage100/stage.nsf` | 23 | 0 | 0 / 0 | 0 / 0 | 0 | 22 |
| `stage12/stage.nsf` | 34 | 3 | 18 / 0 | 16 / 3 | 0 | 0 |
| `stage13/stage.nsf` | 38 | 5 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage14/stage.nsf` | 36 | 5 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage15/stage.nsf` | 42 | 6 | 42 / 6 | 0 / 0 | 0 | 0 |
| `stage21/stage.nsf` | 41 | 7 | 41 / 7 | 0 / 0 | 0 | 0 |
| `stage44/stage.nsf` | 26 | 3 | 24 / 2 | 2 / 1 | 0 | 0 |
| `stage45/stage.nsf` | 24 | 2 | 2 / 0 | 22 / 2 | 0 | 0 |
| `stage49/stage.nsf` | 49 | 5 | 2 / 0 | 0 / 0 | 0 | 0 |
| `stage51/stage.nsf` | 48 | 8 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage52/stage.nsf` | 47 | 5 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage53/\xbb\xe7\xba\xbb - stage02-.nsf` | 68 | 3 | 0 / 0 | 0 / 0 | 0 | 1 |
| `stage53/st02_rim.nsf` | 2 | 0 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage53/stage.nsf` | 78 | 11 | 1 / 0 | 0 / 0 | 0 | 1 |
| `stage53/stage02--.nsf` | 78 | 11 | 0 / 0 | 0 / 0 | 0 | 1 |
| `stage54/stage.nsf` | 96 | 19 | 3 / 0 | 0 / 0 | 0 | 0 |
| `stage56/stage.nsf` | 34 | 16 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage57/\xb9\xe8\xc0\xd6\xbe\xee.nsf` | 9 | 9 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage57/stage.nsf` | 23 | 9 | 0 / 0 | 0 / 0 | 0 | 0 |
| `stage57/stage_noflash.nsf` | 23 | 9 | 0 / 0 | 0 / 0 | 0 | 0 |

### stage57 的 NoFlash 對照

兩版各 23 筆。只比 type、ID 與四個字串，差別只見於序號 2（ID 3）：+8、+112 的檔名由 `03_flash.smd` 改為 `03_noflash.smd`。未比較未解數值或判定實際選路。

## 表列、縮圖與環境檔

索引來自 map_text/stage.txt，– 為沒列出或沒找到；縮圖按 `{包}/{包}.png`。環境檔欄是各檔 SHA-256 前 10 碼，不是載入順序。

| 索引 | 表名 | 包 | 縮圖 | stage.occ | default.ev2 | stage.ev2 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 高架道路球場 | stage01 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 2 | 大操場 | stage53 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 3 | 工業區球場 | stage03 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 4 | 鐵路 | stage04 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 5 | 黃金海岸球場 | stage54 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 6 | 游泳池 | stage06 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 7 | 灰色地帶 | stage10 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 8 | 長城腳下 | stage21 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 9 | 台北夜場 | stage52 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 10 | 凱達格蘭大道 | stage15 | 227×114 | ✓ | – | a3fa565b02 |
| 11 | 漁人碼頭 | stage12 | 227×114 | ✓ | – | a3fa565b02 |
| 12 | 行天宮 | stage13 | 227×114 | ✓ | – | a3fa565b02 |
| 13 | 維多利亞港 | stage14 | 227×114 | ✓ | – | a3fa565b02 |
| 14 | 台北夜間球場 | stage49 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 15 | 橫濱球場 | stage07 | 227×114 | ✓ | – | a3fa565b02 |
| 16 | 南大門球場 | stage44 | 227×114 | ✓ | – | a3fa565b02 |
| 17 | 美國街頭球場 | stage51 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 18 | 皇家花園球場 | stage45 | 227×114 | ✓ | – | a3fa565b02 |
| 19 | 夜間大操場 | stage56 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| 20 | Showtime Live Hall | stage57 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| – | – | stage02 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| – | – | stage05 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| – | – | stage08 | 227×114 | ✓ | – | – |
| – | – | stage09 | 227×114 | ✓ | a3fa565b02 | 20fc440922 |
| – | – | stage100 | – | ✓ | – | – |

EV2 仍按寫明的檔名查同包，不套 NSF 規則。未區分環境開關。

| 欄位 | 檔名 | 結果 | 次 |
| --- | --- | --- | --- |
| EV2.AmbientMap | ambient.png | 未見 | 39 |
| EV2.FogColorMap | fogcolor.png | 未見 | 16 |
| EV2.MeshFile | cloud2.smd | 未見 | 16 |
| EV2.MeshFile | fogband.smd | 未見 | 16 |
| EV2.MeshFile | moon.smd | 未見 | 16 |
| EV2.MeshFile | s2cloud.smd | 命中 | 23 |
| EV2.MeshFile | skybox.smd | 未見 | 16 |
| EV2.MeshFile | sun.smd | 未見 | 16 |

## 球、籃框及其他場景標記

原參照按來源檔名拆開，仍去頭尾空白。裸名按同包，保留寫明的路徑。`ball` 的 sap/path 只見讀值，不把文字缺口升格成載入失敗。

| 來源檔名 | 欄位 | 目標 | 次數 | 命中 | 異包同名 | 未見 |
| --- | --- | --- | --- | --- | --- | --- |
| ball.bml | stage.path | ball.png, ball.smd, sap/test.sap | 72 | 48 | 0 | 24 |
| ball.xml | stage.path | ball.png, ball.smd, sap/test.sap | 54 | 34 | 2 | 18 |
| config.bml | stage.anim | stage_2.sap | 16 | 0 | 0 | 16 |
| config.bml | stage.smd | rim_stage_2.smd | 16 | 0 | 0 | 16 |
| config.xml | stage.anim | stage_2.sap | 6 | 0 | 0 | 6 |
| config.xml | stage.smd | rim_stage_2.smd | 6 | 0 | 0 | 6 |
| rim.bml | stage.sap | rim.sap | 47 | 47 | 0 | 0 |
| rim.bml | stage.smd | rim.smd | 47 | 47 | 0 | 0 |
| rim.xml | stage.sap | rim.sap | 26 | 25 | 1 | 0 |
| rim.xml | stage.smd | rim.smd | 26 | 25 | 1 | 0 |

### 籃框動畫：包內有 SAP 也要再核對片段鍵

24 份 rim.bml 含 home 24、away 23。每包的 rim.smd / rim.sap 主骨架皆為 60 骨且兩名欄逐筆同序。
以 C 中 B323E0 的 R_S_SHOT_* / R_S_DUNK_* 字面鍵與這批 rim.sap 的 clip 首名逐 byte 比較；各包計一次，不按 home、away 加倍。只對照名稱，不推論播放。

| 鍵 | C 行 | 命中包 | 表列場地命中包 | 未命中位置 |
| --- | --- | --- | --- | --- |
| `R_S_DUNK_FAILED` | 699440, 699450 | 24 | 20 | – |
| `R_S_DUNK_S_1` | 699527, 699537 | 24 | 20 | – |
| `R_S_DUNK_S_2` | 699499, 699511 | 24 | 20 | – |
| `R_S_SHOT_FAILED` | 695810, 695818 | 24 | 20 | – |
| `R_S_SHOT_STOP` | 705269 | 23 | 20 | stage09 |
| `R_S_SHOT_S_BACK` | 695773, 695782 | 24 | 20 | – |
| `R_S_SHOT_S_FRONT` | 695710, 695719 | 24 | 20 | – |
| `R_S_SHOT_S_LEFT` | 695733, 695742 | 24 | 20 | – |
| `R_S_SHOT_S_RIGHT` | 695753, 695762 | 24 | 20 | – |

另見 `stage09/rim.sap` 第 8 段（從 0 起）為 `R_S_SHOT_S_STOP`，未列入上述 C 字面鍵。
