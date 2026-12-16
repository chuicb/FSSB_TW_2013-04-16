# 序列化內容與引用核對

[回資源筆記](../assets.md) · [明細](packs.md) · [鏡頭、特效與散檔](media.md)

## 二進位

讀完的欄位數量，不代表每個欄位的語意都已解出。

- SSKF：19,394，骨數範圍 0–194，材質記錄 20,618；最後一個 name65 的尾碼：.png=8,276、無副檔名=7,319、.psd=4,762、.tif=220、.bmp=17、.ifl=8、.dds=6、.jpg=5、.tga=5。
- FEC0B0 的 7-byte 元素 10,441,886；DCollisionMesh 第三組陣列非空 3,431。
- SAMF：310，clip 4,630（ASCII 小寫名 2,258 種）、事件陣列 4,167 筆、軌 275,823、32-byte key 17,186,895。額外區塊 17，詳見下表。
- NeoStage：38，物件 type 分布 1=1,881。
- PAK 外聲音起始位元組：.wav RIFF/WAVE=856、.mp3 ID3=584、.wav FF FB=127、.wav ID3=45、.mp3 FF FB=39。

## 標記文件

嚴格嘗試的第一種可解碼字集，非編碼鑑定。含 `.bml_old`、`.bak`，不含自動修復。

| 副檔名 | 逐 byte 取反 | 解碼 | 文件 |
| --- | --- | --- | --- |
| .bak | 否 | ascii | 1 |
| .bml | 是 | ascii | 10908 |
| .bml | 是 | binary | 1 |
| .bml | 是 | cp949 | 4 |
| .bml | 是 | cp950 | 18 |
| .bml_old | 是 | ascii | 2 |
| .xml | 否 | ascii | 128 |
| .xml | 否 | cp950 | 1 |
| .xml | 是 | ascii | 11 |

成功 11,070 份；root：root=10,076、interface=986、CharacterList=2、mapinfo=2、CharacterMotionList=1、GroupList=1、TeamList=1、skin=1。

未通過 4 份，保留原始診斷；另見[兩個標記假設、空檔與動畫片段的隔離試讀](markup.md)。

| 來源 | bytes | 診斷 |
| --- | --- | --- |
| `item120/c116.bml` | 324 | not well-formed (invalid token): line 1, column 6 |
| `item32/i0\xbb\xe8\xc1\xa6\xb1\xdd\xc1\xf6.bml` | 0 | no element found: line 1, column 0 |
| `item50/i2216173.bml` | 1475 | mismatched tag: line 1, column 1085 |
| `sap8/window.bml` | 14474829 | 無法嚴格解碼 |

### XML 根節點下一層（各族按出現次數取前 12 種）

| 系列 | 直接子標籤次數 |
| --- | --- |
| animation_list | npc=27、sap_f_list=1、sap_list=1、skill_list=1 |
| camera | cut=66、time=55、camera=23、endingWin=15、endingLose=11、openingHome=11、openingAway=7、endingResult=2、djburning=1、draw=1 |
| crowd_info | crowd=5、stage=2 |
| effect | effect=137、camera=10、pattern=5、key=3、add=1、height=1、life=1、systeminfo=1、texture=1、width=1 |
| episode | spritevartexgroup=4、type=2、version=2、characterlist=1、default=1、stages=1 |
| hs_config | gamekey=1、licensekey=1、updateserver=1 |
| icon | character=191、channel=52 |
| item | character=35,907、channel=9,675 |
| macro8 | sprite=12、spritevartexgroup=4、type=2、version=2 |
| minigame | gametype=3、zonelist=1 |
| npc | npc=7、special=1、sprite=1、spritevartexture=1、stage=1、type=1、version=1 |
| res | character=8、channel=2 |
| script | character=5、angVel=1、blendIn=1、camera=1、cartoon=1、drawid=1、drawnpc=1、invite=1、normal=1、posVel=1、shadow=1、silhouette=1 |
| simulator | fail=278、success=135、sector=31、angle_range=1、ball=1、character=1、distance_range=1、stage=1 |
| sound | sound=932、bgm=48、clubbgm=48、gamebgm=48、lobbybgm=48、channelbgm=10、classicbgm=9、episode=9、karabgm=2、showtimebgm=2、vslobbybgm=2、endingbgm=1 |
| specialcharacter_info | Character=2,415、Team=39、Group=9 |
| stage | rim=54、pi=45、theta=45、sound=43、posVel=42、sap=42、smd=42、texture=42、environment=11、mapinfo=2、objlist=2、rangelist=2 |
| ui | sprite=3,461、button=1,873、text=1,036、version=982、type=981、spritevartexture=980、spritevartexgroup=532、progressbar=528、textgroup=316、textrect=131、textinput=86、combobox=50 |

## 參照統計

以引用次數計，含重複。僅比對認得的標記文字尾碼、NSF 名稱、EV2/PPS/PPI 部分欄位與 C 中 DreamAI、Shader 字面路徑；非完整執行期載入圖。
「轉 bml」限兩個見到改副檔名的入口；異包同名不當成命中。未見不表示一定損壞。

NSF.path 未精確對到、但同一 stage 包有該檔名 470 次；音檔僅改副檔名可找到 22 次，仍列缺口。

共有 69,344 種（來源、類型、候選目標）組合。

| 引用來源 | 總次 | 命中 | 轉 bml | 異包同名 | 未見 |
| --- | --- | --- | --- | --- | --- |
| DreamAI.literal | 40 | 40 | 0 | 0 | 0 |
| EV2.AmbientMap | 39 | 0 | 0 | 0 | 39 |
| EV2.FogColorMap | 16 | 0 | 0 | 0 | 16 |
| EV2.MeshFile | 103 | 23 | 0 | 0 | 80 |
| NSF.local | 2160 | 2132 | 0 | 26 | 2 |
| NSF.path | 1881 | 1409 | 0 | 470 | 2 |
| PPI.dress_image | 21 | 20 | 0 | 0 | 1 |
| PPS.key_info | 128 | 127 | 0 | 0 | 1 |
| Shader.literal | 36 | 36 | 0 | 0 | 0 |
| animation_list.files | 97 | 86 | 0 | 0 | 11 |
| camera.djburning | 1 | 0 | 0 | 0 | 1 |
| camera.draw | 1 | 1 | 0 | 0 | 0 |
| camera.endingLose | 11 | 11 | 0 | 0 | 0 |
| camera.endingResult | 2 | 2 | 0 | 0 | 0 |
| camera.endingWin | 15 | 11 | 0 | 0 | 4 |
| camera.file | 67 | 66 | 0 | 0 | 1 |
| camera.openingAway | 7 | 7 | 0 | 0 | 0 |
| camera.openingHome | 11 | 7 | 0 | 0 | 4 |
| effect.file | 37 | 0 | 36 | 0 | 1 |
| effect.smd | 10 | 9 | 0 | 0 | 1 |
| effect.texture | 92 | 89 | 0 | 0 | 3 |
| episode.texture | 277 | 275 | 0 | 1 | 1 |
| icon.mesh | 298 | 298 | 0 | 0 | 0 |
| icon.texture | 248 | 248 | 0 | 0 | 0 |
| item.mesh | 57589 | 57488 | 0 | 33 | 68 |
| item.texture | 45703 | 45526 | 0 | 56 | 121 |
| macro8.texture | 24 | 24 | 0 | 0 | 0 |
| npc.smd | 4 | 4 | 0 | 0 | 0 |
| npc.texture | 5 | 5 | 0 | 0 | 0 |
| res.mesh | 8 | 3 | 0 | 5 | 0 |
| res.texture | 8 | 3 | 0 | 5 | 0 |
| script.pack | 5 | 3 | 0 | 2 | 0 |
| script.path | 2 | 0 | 0 | 0 | 2 |
| simulator.animation | 2 | 0 | 0 | 1 | 1 |
| simulator.item | 5 | 0 | 0 | 0 | 5 |
| simulator.path | 31 | 0 | 31 | 0 | 0 |
| simulator.smd | 1 | 0 | 0 | 1 | 0 |
| simulator.texture | 1 | 0 | 0 | 1 | 0 |
| sound | 2935 | 1903 | 0 | 0 | 1032 |
| stage.anim | 22 | 0 | 0 | 0 | 22 |
| stage.path | 126 | 82 | 0 | 2 | 42 |
| stage.sap | 73 | 72 | 0 | 1 | 0 |
| stage.smd | 95 | 72 | 0 | 1 | 22 |
| ui.bgname | 1 | 1 | 0 | 0 | 0 |
| ui.texture | 27966 | 27784 | 0 | 88 | 94 |
| 合計 | 140204 | 137867 | 67 | 693 | 1577 |

### 聲音來源拆分（僅識別路徑尾碼，非所有標籤）

| 來源 | 引用 | 不同目標 | 未命中次數 | 未命中不同目標 |
| --- | --- | --- | --- | --- |
| sound/bgm.bml | 222 | 59 | 70 | 16 |
| sound/sound.bml | 2659 | 2445 | 962 | 962 |
| stage01/env.bml | 1 | 1 | 0 | 0 |
| stage01/env.xml | 1 | 1 | 0 | 0 |
| stage02/config.bml | 1 | 1 | 0 | 0 |
| stage02/config.xml | 1 | 1 | 0 | 0 |
| stage02/env.bml | 1 | 1 | 0 | 0 |
| stage02/env.xml | 1 | 1 | 0 | 0 |
| stage03/env.bml | 1 | 1 | 0 | 0 |
| stage03/env.xml | 1 | 1 | 0 | 0 |
| stage04/env.bml | 1 | 1 | 0 | 0 |
| stage05/config.bml | 1 | 1 | 0 | 0 |
| stage05/env.bml | 1 | 1 | 0 | 0 |
| stage05/env.xml | 1 | 1 | 0 | 0 |
| stage06/env.bml | 1 | 1 | 0 | 0 |
| stage07/env.bml | 1 | 1 | 0 | 0 |
| stage08/config.bml | 1 | 1 | 0 | 0 |
| stage08/env.bml | 1 | 1 | 0 | 0 |
| stage08/env.xml | 1 | 1 | 0 | 0 |
| stage09/env.bml | 1 | 1 | 0 | 0 |
| stage09/env.xml | 1 | 1 | 0 | 0 |
| stage10/env.bml | 1 | 1 | 0 | 0 |
| stage10/env.xml | 1 | 1 | 0 | 0 |
| stage100/env.bml | 1 | 1 | 0 | 0 |
| stage100/env.xml | 1 | 1 | 0 | 0 |
| stage12/env.bml | 1 | 1 | 0 | 0 |
| stage13/env.bml | 1 | 1 | 0 | 0 |
| stage14/env.bml | 1 | 1 | 0 | 0 |
| stage15/env.bml | 1 | 1 | 0 | 0 |
| stage21/config.bml | 1 | 1 | 0 | 0 |
| stage21/env.bml | 1 | 1 | 0 | 0 |
| stage21/env.xml | 1 | 1 | 0 | 0 |
| stage44/env.bml | 1 | 1 | 0 | 0 |
| stage44/env.xml | 1 | 1 | 0 | 0 |
| stage45/env.bml | 1 | 1 | 0 | 0 |
| stage45/env.xml | 1 | 1 | 0 | 0 |
| stage49/env.bml | 1 | 1 | 0 | 0 |
| stage49/env.xml | 1 | 1 | 0 | 0 |
| stage51/env.bml | 1 | 1 | 0 | 0 |
| stage51/env.xml | 1 | 1 | 0 | 0 |
| stage52/env.bml | 1 | 1 | 0 | 0 |
| stage52/env.xml | 1 | 1 | 0 | 0 |
| stage53/config.bml | 1 | 1 | 0 | 0 |
| stage53/env.bml | 1 | 1 | 0 | 0 |
| stage53/env.xml | 1 | 1 | 0 | 0 |
| stage54/config.bml | 1 | 1 | 0 | 0 |
| stage54/env.bml | 1 | 1 | 0 | 0 |
| stage54/env.xml | 1 | 1 | 0 | 0 |
| stage56/config.bml | 1 | 1 | 0 | 0 |
| stage56/config.xml | 1 | 1 | 0 | 0 |
| stage56/env.bml | 1 | 1 | 0 | 0 |
| stage56/env.xml | 1 | 1 | 0 | 0 |
| stage57/config.bml | 1 | 1 | 0 | 0 |
| stage57/config.xml | 1 | 1 | 0 | 0 |
| stage57/env.bml | 1 | 1 | 0 | 0 |
| stage57/env.xml | 1 | 1 | 0 | 0 |

## 場景群組

| 包/檔 | Geometry | Object | EventVolume | Effect | PathNode | LightSource |
| --- | --- | --- | --- | --- | --- | --- |
| stage01/stage.nsf | 137 | 0 | 0 | 0 | 0 | 0 |
| stage01/stage01-.nsf | 139 | 0 | 0 | 0 | 0 | 0 |
| stage02/\xbb\xe7\xba\xbb - stage02-.nsf | 68 | 0 | 0 | 0 | 0 | 0 |
| stage02/st02_rim.nsf | 2 | 0 | 0 | 0 | 0 | 0 |
| stage02/stage.nsf | 77 | 0 | 0 | 0 | 0 | 0 |
| stage02/stage02--.nsf | 78 | 0 | 0 | 0 | 0 | 0 |
| stage03/stage.nsf | 69 | 0 | 0 | 0 | 0 | 0 |
| stage03/stage03-.nsf | 67 | 0 | 0 | 0 | 0 | 0 |
| stage04/stage.nsf | 58 | 0 | 0 | 0 | 0 | 0 |
| stage05/stage.nsf | 93 | 0 | 0 | 0 | 0 | 0 |
| stage05/stage05-.nsf | 93 | 0 | 0 | 0 | 0 | 0 |
| stage06/stage.nsf | 43 | 0 | 0 | 0 | 0 | 0 |
| stage07/stage.nsf | 23 | 0 | 0 | 0 | 0 | 0 |
| stage08/stage.nsf | 34 | 0 | 0 | 0 | 0 | 0 |
| stage09/stage.nsf | 31 | 0 | 0 | 0 | 0 | 0 |
| stage09/stage09_n.nsf | 31 | 0 | 0 | 0 | 0 | 0 |
| stage10/stage.nsf | 8 | 0 | 0 | 0 | 0 | 0 |
| stage10/stage_10-.nsf | 11 | 0 | 0 | 0 | 0 | 0 |
| stage100/stage.nsf | 23 | 0 | 0 | 0 | 0 | 0 |
| stage12/stage.nsf | 34 | 0 | 0 | 0 | 0 | 0 |
| stage13/stage.nsf | 38 | 0 | 0 | 0 | 0 | 0 |
| stage14/stage.nsf | 36 | 0 | 0 | 0 | 0 | 0 |
| stage15/stage.nsf | 42 | 0 | 0 | 0 | 0 | 0 |
| stage21/stage.nsf | 41 | 0 | 0 | 0 | 0 | 0 |
| stage44/stage.nsf | 26 | 0 | 0 | 0 | 0 | 0 |
| stage45/stage.nsf | 24 | 0 | 0 | 0 | 0 | 0 |
| stage49/stage.nsf | 49 | 0 | 0 | 0 | 0 | 0 |
| stage51/stage.nsf | 48 | 0 | 0 | 0 | 0 | 0 |
| stage52/stage.nsf | 47 | 0 | 0 | 0 | 0 | 0 |
| stage53/\xbb\xe7\xba\xbb - stage02-.nsf | 68 | 0 | 0 | 0 | 0 | 0 |
| stage53/st02_rim.nsf | 2 | 0 | 0 | 0 | 0 | 0 |
| stage53/stage.nsf | 78 | 0 | 0 | 0 | 0 | 0 |
| stage53/stage02--.nsf | 78 | 0 | 0 | 0 | 0 | 0 |
| stage54/stage.nsf | 96 | 0 | 0 | 0 | 0 | 0 |
| stage56/stage.nsf | 34 | 0 | 0 | 0 | 0 | 0 |
| stage57/\xb9\xe8\xc0\xd6\xbe\xee.nsf | 9 | 0 | 0 | 0 | 0 | 0 |
| stage57/stage.nsf | 23 | 0 | 0 | 0 | 0 | 0 |
| stage57/stage_noflash.nsf | 23 | 0 | 0 | 0 | 0 | 0 |

## 動畫段

`+` 為額外結構；key 不重計尾段。

| 包/檔 | 骨 | 片段 | key | 尾段 |
| --- | --- | --- | --- | --- |
| actionslot/skill_man(\xb1\xe2\xc1\xb8\xbc\xbc\xb7\xb9\xb8\xf0\xb4\xcf_01).sap | 61 | 57 | 212097 |  |
| actionslot/skill_man(\xb1\xe2\xc1\xb8\xbc\xbc\xb7\xb9\xb8\xf0\xb4\xcf_02).sap | 61 | 67 | 341356 |  |
| actionslot/skill_man.sap | 61 | 63 | 386923 |  |
| actionslot/skill_rim.sap | 60 | 56 | 144480 |  |
| sap/c_common_3.sap | 61 | 626 | 1638765 |  |
| sap2/c_common_3.sap | 61 | 141 | 544303 |  |
| sap3/c_common_3.sap | 61 | 63 | 116022 |  |
| sap4/scene_ending_lose_5.sap | 61 | 1 | 3721 |  |
| sap4/scene_ending_lose_6.sap | 61 | 1 | 3721 |  |
| sap4/scene_ending_lose_7.sap | 61 | 1 | 3721 |  |
| sap5/c_common_3.sap | 61 | 77 | 315614 |  |
| sap6/c_common_3.sap | 61 | 63 | 96563 |  |
| sap7/c_common_3.sap | 61 | 104 | 123891 |  |
| sap8/c_common_3.sap | 61 | 70 | 173392 |  |
| sap9/c_common_3.sap | 61 | 48 | 242597 |  |
| sap_f/c_female_1.sap | 61 | 628 | 1626565 |  |
| sap_f2/c_female_1.sap | 61 | 263 | 1890146 |  |
| sap_f3/c_female_1.sap | 61 | 64 | 122793 |  |
| sap_f4/scene_ending_lose_5.sap | 61 | 1 | 3721 |  |
| sap_f4/scene_ending_lose_6.sap | 61 | 1 | 3721 |  |
| sap_f4/scene_ending_lose_7.sap | 61 | 1 | 3721 |  |
| sap_f5/c_female_1.sap | 61 | 77 | 319213 |  |
| sap_f6/c_female_1.sap | 61 | 60 | 94672 |  |
| sap_f7/c_female_1.sap | 61 | 109 | 132612 |  |
| sap_f8/c_female_1.sap | 61 | 69 | 166530 |  |
| sap_f9/c_female_1.sap | 61 | 48 | 242902 |  |
| sap_kara/c_female_1.sap | 61 | 48 | 409188 |  |
| sap_new/c_common_3.sap | 61 | 21 | 146888 |  |
| sap_new/c_female_1.sap | 61 | 21 | 143045 |  |
| sap_npc/c_common_3.sap | 61 | 21 | 104981 |  |
| sap_npc/c_female_1.sap | 61 | 21 | 107543 |  |
| sap_npc/n_dog_1.sap | 56 | 21 | 106960 |  |
| sap_npc/n_etc1.sap | 61 | 4 | 21228 |  |
| sap_npc/n_etc1_w.sap | 61 | 4 | 21716 |  |
| sap_npc/n_etc2.sap | 60 | 3 | 12060 |  |
| sap_npc/n_etc3.sap | 60 | 1 | 6060 |  |
| sap_npc/n_etc4.sap | 60 | 1 | 11460 |  |
| sap_npc/n_etc5.sap | 60 | 1 | 26040 |  |
| sap_npc/n_etc6.sap | 60 | 1 | 10560 |  |
| sap_npc/n_etc7.sap | 60 | 1 | 4680 |  |
| sap_npc/n_fx.sap | 60 | 5 | 35520 |  |
| sap_npc/n_info_1.sap | 60 | 2 | 16980 |  |
| sap_npc/n_minigame1.sap | 60 | 8 | 24300 |  |
| sap_npc/n_minigame1_w.sap | 60 | 8 | 24300 |  |
| sap_npc/n_quest_1.sap | 88 | 6 | 82720 |  |
| sap_npc/n_showtime_dj.sap | 39 | 10 | 78390 |  |
| sap_sp10/c_female_1.sap | 61 | 14 | 53802 |  |
| sap_sp11/c_common_3.sap | 61 | 14 | 62464 |  |
| sap_sp12/c_female_1.sap | 61 | 14 | 72712 |  |
| sap_sp13/c_female_1.sap | 61 | 16 | 86498 |  |
| sap_sp14/c_female_1.sap | 61 | 16 | 91622 |  |
| sap_sp15/c_female_1.sap | 61 | 16 | 87962 |  |
| sap_sp16/c_common_3.sap | 61 | 14 | 69906 |  |
| sap_sp17/c_female_1.sap | 61 | 14 | 69906 |  |
| sap_sp18/c_female_1.sap | 61 | 14 | 74176 |  |
| sap_sp19/c_female_1.sap | 61 | 14 | 55388 |  |
| sap_sp20/c_female_1.sap | 61 | 14 | 62098 |  |
| sap_sp21/c_female_1.sap | 61 | 14 | 85278 |  |
| sap_sp22/c_female_1.sap | 61 | 14 | 65392 |  |
| sap_sp23/c_common_3.sap | 61 | 14 | 80642 |  |
| sap_sp24/c_common_3.sap | 61 | 16 | 111386 |  |
| sap_sp25/c_common_3.sap | 61 | 14 | 129442 |  |
| sap_sp26/c_common_3.sap | 61 | 19 | 139507 |  |
| sap_sp27/c_common_3.sap | 61 | 15 | 111691 |  |
| sap_sp28/c_common_3.sap | 61 | 15 | 108153 |  |
| sap_sp29/c_common_3.sap | 61 | 15 | 141215 |  |
| sap_sp30/c_common_3.sap | 61 | 15 | 92415 |  |
| sap_sp31/c_common_3.sap | 61 | 15 | 90951 |  |
| sap_sp32/c_common_3.sap | 61 | 11 | 54351 |  |
| sap_sp33/c_common_3.sap | 61 | 11 | 74481 |  |
| sap_sp34/c_common_3.sap | 61 | 11 | 61671 |  |
| sap_sp35/c_common_3.sap | 61 | 11 | 72041 |  |
| sap_sp36/c_female_1.sap | 61 | 15 | 110898 |  |
| sap_sp37/c_common_3.sap | 61 | 15 | 100223 |  |
| sap_sp38/c_common_3.sap | 61 | 15 | 113521 |  |
| sap_sp5/c_female_1.sap | 61 | 14 | 78324 |  |
| sap_sp8/c_female_1.sap | 61 | 14 | 67954 |  |
| sap_sp9/c_common_3.sap | 61 | 14 | 69784 |  |
| sap_vslobby/c_common_3.sap | 61 | 64 | 214781 |  |
| sap_vslobby/c_female_1.sap | 61 | 67 | 220820 |  |
| sap_wondergirls/group.sap | 61 | 1 | 18361 |  |
| sap_wondergirls/sohee.sap | 61 | 28 | 279380 |  |
| sap_wondergirls/sunye.sap | 61 | 28 | 277916 |  |
| sap_wondergirls/ubin.sap | 61 | 28 | 278282 |  |
| sap_wondergirls/yeaun.sap | 61 | 28 | 280600 |  |
| skill/skill_man.sap | 61 | 191 | 589809 |  |
| skill/skill_rim.sap | 60 | 191 | 590460 |  |
| skill2/skill_man.sap | 61 | 48 | 127002 |  |
| skill2/skill_rim.sap | 60 | 49 | 141600 |  |
| skill3/skill_man.sap | 61 | 28 | 93696 |  |
| skill3/skill_rim.sap | 60 | 29 | 88020 |  |
| stage01/cat01.sap | 13 | 1 | 1105 |  |
| stage01/cat02.sap | 13 | 1 | 1105 |  |
| stage01/npc01.sap | 34 | 1 | 2074 |  |
| stage01/npc05.sap | 34 | 1 | 1054 |  |
| stage01/npc06.sap | 34 | 1 | 2074 |  |
| stage01/npc07.sap | 34 | 1 | 714 |  |
| stage01/npc08.sap | 34 | 1 | 3094 |  |
| stage01/npc12.sap | 34 | 1 | 2720 |  |
| stage01/npc14.sap | 34 | 1 | 2278 |  |
| stage01/rim.sap | 60 | 9 | 15120 |  |
| stage02/cat01.sap | 13 | 1 | 1105 |  |
| stage02/cat02.sap | 13 | 1 | 1105 |  |
| stage02/flag.sap | 57 | 1 | 10032 |  |
| stage02/npc02.sap | 34 | 1 | 3434 |  |
| stage02/npc04.sap | 34 | 1 | 2006 |  |
| stage02/npc05.sap | 34 | 1 | 1054 |  |
| stage02/npc06.sap | 34 | 1 | 2074 |  |
| stage02/npc08.sap | 34 | 1 | 3094 |  |
| stage02/npc13.sap | 34 | 1 | 2006 |  |
| stage02/npc14.sap | 34 | 1 | 2278 |  |
| stage02/rim.sap | 60 | 9 | 15060 |  |
| stage03/cat01.sap | 13 | 1 | 1105 |  |
| stage03/cat02.sap | 13 | 1 | 1105 |  |
| stage03/npc04.sap | 34 | 1 | 2006 |  |
| stage03/npc05.sap | 34 | 1 | 1054 |  |
| stage03/npc06.sap | 34 | 1 | 2074 |  |
| stage03/npc08.sap | 34 | 1 | 3094 |  |
| stage03/npc11.sap | 34 | 1 | 2754 |  |
| stage03/npc13.sap | 34 | 1 | 2006 |  |
| stage03/rim.sap | 60 | 9 | 15120 |  |
| stage04/npc01.sap | 34 | 1 | 2074 |  |
| stage04/npc02.sap | 34 | 1 | 3434 |  |
| stage04/npc03.sap | 34 | 1 | 1394 |  |
| stage04/npc04.sap | 34 | 1 | 2006 |  |
| stage04/npc05.sap | 34 | 1 | 1054 |  |
| stage04/npc06.sap | 34 | 1 | 2074 |  |
| stage04/npc07.sap | 34 | 1 | 714 |  |
| stage04/npc08.sap | 34 | 1 | 3094 |  |
| stage04/npc09.sap | 34 | 1 | 714 |  |
| stage04/npc10.sap | 34 | 1 | 2720 |  |
| stage04/npc11.sap | 34 | 1 | 2754 |  |
| stage04/npc12.sap | 34 | 1 | 2720 |  |
| stage04/npc13.sap | 34 | 1 | 2006 |  |
| stage04/npc14.sap | 34 | 1 | 2278 |  |
| stage04/rim.sap | 60 | 9 | 15120 |  |
| stage05/cat01.sap | 13 | 1 | 1105 |  |
| stage05/cat02.sap | 13 | 1 | 1105 |  |
| stage05/npc01.sap | 34 | 1 | 2074 |  |
| stage05/npc04.sap | 34 | 1 | 2006 |  |
| stage05/npc06.sap | 34 | 1 | 2074 |  |
| stage05/npc07.sap | 34 | 1 | 714 |  |
| stage05/npc08.sap | 34 | 1 | 3094 |  |
| stage05/npc11.sap | 34 | 1 | 2754 |  |
| stage05/npc12.sap | 34 | 1 | 2720 |  |
| stage05/npc13.sap | 34 | 1 | 2006 |  |
| stage05/npc14.sap | 34 | 1 | 2278 |  |
| stage05/rim.sap | 60 | 9 | 14880 |  |
| stage05/sea02.sap | 33 | 1 | 3333 |  |
| stage05/sea03.sap | 29 | 1 | 5829 |  |
| stage06/cat01.sap | 13 | 1 | 1105 |  |
| stage06/cat02.sap | 13 | 1 | 1105 |  |
| stage06/npc02.sap | 34 | 1 | 3434 |  |
| stage06/npc04.sap | 34 | 1 | 2006 |  |
| stage06/npc05.sap | 34 | 1 | 1054 |  |
| stage06/npc06.sap | 34 | 1 | 2074 |  |
| stage06/npc08.sap | 34 | 1 | 3094 |  |
| stage06/npc13.sap | 34 | 1 | 2006 |  |
| stage06/npc14.sap | 34 | 1 | 2278 |  |
| stage06/rim.sap | 60 | 9 | 15360 |  |
| stage07/npc02.sap | 34 | 1 | 3434 |  |
| stage07/npc04.sap | 34 | 1 | 2006 |  |
| stage07/npc05.sap | 34 | 1 | 1054 |  |
| stage07/npc06.sap | 34 | 1 | 2074 |  |
| stage07/npc08.sap | 34 | 1 | 3094 |  |
| stage07/npc13.sap | 34 | 1 | 2006 |  |
| stage07/npc14.sap | 34 | 1 | 2278 |  |
| stage07/rim.sap | 60 | 9 | 15120 |  |
| stage08/cat01.sap | 13 | 1 | 1105 |  |
| stage08/cat02.sap | 13 | 1 | 1105 |  |
| stage08/npc01.sap | 34 | 1 | 2074 |  |
| stage08/npc04.sap | 34 | 1 | 2006 |  |
| stage08/npc06.sap | 34 | 1 | 2074 |  |
| stage08/npc07.sap | 34 | 1 | 714 |  |
| stage08/npc08.sap | 34 | 1 | 3094 |  |
| stage08/npc11.sap | 34 | 1 | 2754 |  |
| stage08/npc12.sap | 34 | 1 | 2720 |  |
| stage08/npc13.sap | 34 | 1 | 2006 |  |
| stage08/npc14.sap | 34 | 1 | 2278 |  |
| stage08/rim.sap | 60 | 9 | 15120 |  |
| stage09/cat01.sap | 13 | 1 | 1105 |  |
| stage09/cat02.sap | 13 | 1 | 1105 |  |
| stage09/npc01.sap | 34 | 1 | 2074 |  |
| stage09/npc02.sap | 34 | 1 | 3434 |  |
| stage09/npc03.sap | 34 | 1 | 1394 |  |
| stage09/npc08.sap | 34 | 1 | 3094 |  |
| stage09/npc14.sap | 34 | 1 | 2278 |  |
| stage09/rim.sap | 60 | 9 | 19440 |  |
| stage10/cat01.sap | 13 | 1 | 1105 |  |
| stage10/dj.sap | 85 | 4 | 30430 |  |
| stage10/dog.sap | 45 | 5 | 16335 |  |
| stage10/rim.sap | 60 | 9 | 15060 |  |
| stage10/stage_10.sap | 60 | 9 | 19440 |  |
| stage12/npc01.sap | 34 | 1 | 2074 |  |
| stage12/npc02.sap | 34 | 1 | 3434 |  |
| stage12/npc03.sap | 34 | 1 | 1394 |  |
| stage12/npc08.sap | 34 | 1 | 3094 |  |
| stage12/npc14.sap | 34 | 1 | 2278 |  |
| stage12/rim.sap | 60 | 9 | 15120 |  |
| stage13/npc01.sap | 34 | 1 | 2074 |  |
| stage13/npc02.sap | 34 | 1 | 3434 |  |
| stage13/npc03.sap | 34 | 1 | 1394 |  |
| stage13/npc08.sap | 34 | 1 | 3094 |  |
| stage13/npc14.sap | 34 | 1 | 2278 |  |
| stage13/rim.sap | 60 | 9 | 19440 |  |
| stage14/npc01.sap | 34 | 1 | 2074 |  |
| stage14/npc02.sap | 34 | 1 | 3434 |  |
| stage14/npc03.sap | 34 | 1 | 1394 |  |
| stage14/npc08.sap | 34 | 1 | 3094 |  |
| stage14/npc14.sap | 34 | 1 | 2278 |  |
| stage14/rim.sap | 60 | 9 | 19440 |  |
| stage15/npc01.sap | 34 | 1 | 2074 |  |
| stage15/npc02.sap | 34 | 1 | 3434 |  |
| stage15/npc03.sap | 34 | 1 | 1394 |  |
| stage15/npc08.sap | 34 | 1 | 3094 |  |
| stage15/npc14.sap | 34 | 1 | 2278 |  |
| stage15/rim.sap | 60 | 9 | 19440 |  |
| stage21/cat01.sap | 13 | 1 | 1105 |  |
| stage21/cat02.sap | 13 | 1 | 1105 |  |
| stage21/npc02.sap | 34 | 1 | 3434 |  |
| stage21/npc04.sap | 34 | 1 | 2006 |  |
| stage21/npc05.sap | 34 | 1 | 1054 |  |
| stage21/npc06.sap | 34 | 1 | 2074 |  |
| stage21/npc08.sap | 34 | 1 | 3094 |  |
| stage21/npc12.sap | 34 | 1 | 2720 |  |
| stage21/npc13.sap | 34 | 1 | 2006 |  |
| stage21/npc14.sap | 34 | 1 | 2278 |  |
| stage21/rim.sap | 60 | 9 | 15060 |  |
| stage44/npc02.sap | 34 | 1 | 3434 |  |
| stage44/npc04.sap | 34 | 1 | 2006 |  |
| stage44/npc05.sap | 34 | 1 | 1054 |  |
| stage44/npc06.sap | 34 | 1 | 2074 |  |
| stage44/npc08.sap | 34 | 1 | 3094 |  |
| stage44/npc13.sap | 34 | 1 | 2006 |  |
| stage44/npc14.sap | 34 | 1 | 2278 |  |
| stage44/rim.sap | 60 | 9 | 15120 |  |
| stage45/npc02.sap | 34 | 1 | 3434 |  |
| stage45/npc04.sap | 34 | 1 | 2006 |  |
| stage45/npc05.sap | 34 | 1 | 1054 |  |
| stage45/npc06.sap | 34 | 1 | 2074 |  |
| stage45/npc08.sap | 34 | 1 | 3094 |  |
| stage45/npc13.sap | 34 | 1 | 2006 |  |
| stage45/npc14.sap | 34 | 1 | 2278 |  |
| stage45/rim.sap | 60 | 9 | 15120 |  |
| stage49/npc02.sap | 34 | 1 | 3434 |  |
| stage49/npc04.sap | 34 | 1 | 2006 |  |
| stage49/npc05.sap | 34 | 1 | 1054 |  |
| stage49/npc06.sap | 34 | 1 | 2074 |  |
| stage49/npc08.sap | 34 | 1 | 3094 |  |
| stage49/npc13.sap | 34 | 1 | 2006 |  |
| stage49/npc14.sap | 34 | 1 | 2278 |  |
| stage49/rim.sap | 60 | 9 | 19440 |  |
| stage51/npc01.sap | 34 | 1 | 2074 |  |
| stage51/npc02.sap | 34 | 1 | 3434 |  |
| stage51/npc03.sap | 34 | 1 | 1394 |  |
| stage51/npc08.sap | 34 | 1 | 3094 |  |
| stage51/npc14.sap | 34 | 1 | 2278 |  |
| stage51/rim.sap | 60 | 9 | 19440 |  |
| stage52/npc02.sap | 34 | 1 | 3434 |  |
| stage52/npc04.sap | 34 | 1 | 2006 |  |
| stage52/npc05.sap | 34 | 1 | 1054 |  |
| stage52/npc06.sap | 34 | 1 | 2074 |  |
| stage52/npc08.sap | 34 | 1 | 3094 |  |
| stage52/npc13.sap | 34 | 1 | 2006 |  |
| stage52/npc14.sap | 34 | 1 | 2278 |  |
| stage52/rim.sap | 60 | 9 | 19440 |  |
| stage53/cat01.sap | 13 | 1 | 1105 |  |
| stage53/cat02.sap | 13 | 1 | 1105 |  |
| stage53/flag.sap | 57 | 1 | 10032 |  |
| stage53/npc02.sap | 34 | 1 | 3434 |  |
| stage53/npc04.sap | 34 | 1 | 2006 |  |
| stage53/npc05.sap | 34 | 1 | 1054 |  |
| stage53/npc06.sap | 34 | 1 | 2074 |  |
| stage53/npc08.sap | 34 | 1 | 3094 |  |
| stage53/npc13.sap | 34 | 1 | 2006 |  |
| stage53/npc14.sap | 34 | 1 | 2278 |  |
| stage53/rim.sap | 60 | 9 | 15060 |  |
| stage54/cat01.sap | 13 | 1 | 1105 |  |
| stage54/cat02.sap | 13 | 1 | 1105 |  |
| stage54/npc01.sap | 34 | 1 | 2074 |  |
| stage54/npc04.sap | 34 | 1 | 2006 |  |
| stage54/npc06.sap | 34 | 1 | 2074 |  |
| stage54/npc07.sap | 34 | 1 | 714 |  |
| stage54/npc08.sap | 34 | 1 | 3094 |  |
| stage54/npc11.sap | 34 | 1 | 2754 |  |
| stage54/npc12.sap | 34 | 1 | 2720 |  |
| stage54/npc13.sap | 34 | 1 | 2006 |  |
| stage54/npc14.sap | 34 | 1 | 2278 |  |
| stage54/rim.sap | 60 | 9 | 15120 | + |
| stage54/sea02.sap | 33 | 1 | 3333 |  |
| stage54/sea03.sap | 29 | 1 | 5829 |  |
| stage56/flag.sap | 57 | 1 | 10032 |  |
| stage56/npc_ani_01.sap | 4 | 1 | 564 | + |
| stage56/npc_ani_02.sap | 9 | 1 | 954 | + |
| stage56/npc_ani_03.sap | 7 | 1 | 637 | + |
| stage56/npc_ani_04.sap | 8 | 1 | 808 | + |
| stage56/npc_ani_05.sap | 7 | 1 | 658 | + |
| stage56/npc_ani_06.sap | 5 | 1 | 405 | + |
| stage56/npc_ani_07.sap | 17 | 1 | 2040 | + |
| stage56/npc_ani_08.sap | 12 | 1 | 1140 | + |
| stage56/npc_ani_09.sap | 7 | 1 | 840 | + |
| stage56/npc_ani_10.sap | 17 | 1 | 1717 | + |
| stage56/rim.sap | 60 | 9 | 15060 |  |
| stage57/crane_camera.sap | 2 | 1 | 162 | + |
| stage57/crane_camera_l.sap | 2 | 1 | 162 | + |
| stage57/crane_camera_r.sap | 2 | 1 | 162 | + |
| stage57/dj.sap | 38 | 1 | 14478 | + |
| stage57/rim.sap | 60 | 9 | 15060 |  |
| stage57/stage57_npca.sap | 18 | 1 | 1098 | + |
| stage57/star_neon.sap | 7 | 1 | 448 | + |

## 引用缺口

共 1,566 個（來源類型、目標、結果）組合。路徑為正規化候選；僅列一個來源，完整逐邊表用 `--export`。

| 來源類型 | 目標 | 結果 | 次數 | 來源示例 |
| --- | --- | --- | --- | --- |
| EV2.AmbientMap | `stage01/ambient.png` | 未見 | 2 | stage01/default.ev2 |
| EV2.AmbientMap | `stage02/ambient.png` | 未見 | 2 | stage02/default.ev2 |
| EV2.AmbientMap | `stage03/ambient.png` | 未見 | 2 | stage03/default.ev2 |
| EV2.AmbientMap | `stage04/ambient.png` | 未見 | 2 | stage04/default.ev2 |
| EV2.AmbientMap | `stage05/ambient.png` | 未見 | 2 | stage05/default.ev2 |
| EV2.AmbientMap | `stage06/ambient.png` | 未見 | 2 | stage06/default.ev2 |
| EV2.AmbientMap | `stage07/ambient.png` | 未見 | 1 | stage07/stage.ev2 |
| EV2.AmbientMap | `stage09/ambient.png` | 未見 | 2 | stage09/default.ev2 |
| EV2.AmbientMap | `stage10/ambient.png` | 未見 | 2 | stage10/default.ev2 |
| EV2.AmbientMap | `stage12/ambient.png` | 未見 | 1 | stage12/stage.ev2 |
| EV2.AmbientMap | `stage13/ambient.png` | 未見 | 1 | stage13/stage.ev2 |
| EV2.AmbientMap | `stage14/ambient.png` | 未見 | 1 | stage14/stage.ev2 |
| EV2.AmbientMap | `stage15/ambient.png` | 未見 | 1 | stage15/stage.ev2 |
| EV2.AmbientMap | `stage21/ambient.png` | 未見 | 2 | stage21/default.ev2 |
| EV2.AmbientMap | `stage44/ambient.png` | 未見 | 1 | stage44/stage.ev2 |
| EV2.AmbientMap | `stage45/ambient.png` | 未見 | 1 | stage45/stage.ev2 |
| EV2.AmbientMap | `stage49/ambient.png` | 未見 | 2 | stage49/default.ev2 |
| EV2.AmbientMap | `stage51/ambient.png` | 未見 | 2 | stage51/default.ev2 |
| EV2.AmbientMap | `stage52/ambient.png` | 未見 | 2 | stage52/default.ev2 |
| EV2.AmbientMap | `stage53/ambient.png` | 未見 | 2 | stage53/default.ev2 |
| EV2.AmbientMap | `stage54/ambient.png` | 未見 | 2 | stage54/default.ev2 |
| EV2.AmbientMap | `stage56/ambient.png` | 未見 | 2 | stage56/default.ev2 |
| EV2.AmbientMap | `stage57/ambient.png` | 未見 | 2 | stage57/default.ev2 |
| EV2.FogColorMap | `stage01/fogcolor.png` | 未見 | 1 | stage01/stage.ev2 |
| EV2.FogColorMap | `stage02/fogcolor.png` | 未見 | 1 | stage02/stage.ev2 |
| EV2.FogColorMap | `stage03/fogcolor.png` | 未見 | 1 | stage03/stage.ev2 |
| EV2.FogColorMap | `stage04/fogcolor.png` | 未見 | 1 | stage04/stage.ev2 |
| EV2.FogColorMap | `stage05/fogcolor.png` | 未見 | 1 | stage05/stage.ev2 |
| EV2.FogColorMap | `stage06/fogcolor.png` | 未見 | 1 | stage06/stage.ev2 |
| EV2.FogColorMap | `stage09/fogcolor.png` | 未見 | 1 | stage09/stage.ev2 |
| EV2.FogColorMap | `stage10/fogcolor.png` | 未見 | 1 | stage10/stage.ev2 |
| EV2.FogColorMap | `stage21/fogcolor.png` | 未見 | 1 | stage21/stage.ev2 |
| EV2.FogColorMap | `stage49/fogcolor.png` | 未見 | 1 | stage49/stage.ev2 |
| EV2.FogColorMap | `stage51/fogcolor.png` | 未見 | 1 | stage51/stage.ev2 |
| EV2.FogColorMap | `stage52/fogcolor.png` | 未見 | 1 | stage52/stage.ev2 |
| EV2.FogColorMap | `stage53/fogcolor.png` | 未見 | 1 | stage53/stage.ev2 |
| EV2.FogColorMap | `stage54/fogcolor.png` | 未見 | 1 | stage54/stage.ev2 |
| EV2.FogColorMap | `stage56/fogcolor.png` | 未見 | 1 | stage56/stage.ev2 |
| EV2.FogColorMap | `stage57/fogcolor.png` | 未見 | 1 | stage57/stage.ev2 |
| EV2.MeshFile | `stage01/cloud2.smd` | 未見 | 1 | stage01/stage.ev2 |
| EV2.MeshFile | `stage01/fogband.smd` | 未見 | 1 | stage01/stage.ev2 |
| EV2.MeshFile | `stage01/moon.smd` | 未見 | 1 | stage01/stage.ev2 |
| EV2.MeshFile | `stage01/skybox.smd` | 未見 | 1 | stage01/stage.ev2 |
| EV2.MeshFile | `stage01/sun.smd` | 未見 | 1 | stage01/stage.ev2 |
| EV2.MeshFile | `stage02/cloud2.smd` | 未見 | 1 | stage02/stage.ev2 |
| EV2.MeshFile | `stage02/fogband.smd` | 未見 | 1 | stage02/stage.ev2 |
| EV2.MeshFile | `stage02/moon.smd` | 未見 | 1 | stage02/stage.ev2 |
| EV2.MeshFile | `stage02/skybox.smd` | 未見 | 1 | stage02/stage.ev2 |
| EV2.MeshFile | `stage02/sun.smd` | 未見 | 1 | stage02/stage.ev2 |
| EV2.MeshFile | `stage03/cloud2.smd` | 未見 | 1 | stage03/stage.ev2 |
| EV2.MeshFile | `stage03/fogband.smd` | 未見 | 1 | stage03/stage.ev2 |
| EV2.MeshFile | `stage03/moon.smd` | 未見 | 1 | stage03/stage.ev2 |
| EV2.MeshFile | `stage03/skybox.smd` | 未見 | 1 | stage03/stage.ev2 |
| EV2.MeshFile | `stage03/sun.smd` | 未見 | 1 | stage03/stage.ev2 |
| EV2.MeshFile | `stage04/cloud2.smd` | 未見 | 1 | stage04/stage.ev2 |
| EV2.MeshFile | `stage04/fogband.smd` | 未見 | 1 | stage04/stage.ev2 |
| EV2.MeshFile | `stage04/moon.smd` | 未見 | 1 | stage04/stage.ev2 |
| EV2.MeshFile | `stage04/skybox.smd` | 未見 | 1 | stage04/stage.ev2 |
| EV2.MeshFile | `stage04/sun.smd` | 未見 | 1 | stage04/stage.ev2 |
| EV2.MeshFile | `stage05/cloud2.smd` | 未見 | 1 | stage05/stage.ev2 |
| EV2.MeshFile | `stage05/fogband.smd` | 未見 | 1 | stage05/stage.ev2 |
| EV2.MeshFile | `stage05/moon.smd` | 未見 | 1 | stage05/stage.ev2 |
| EV2.MeshFile | `stage05/skybox.smd` | 未見 | 1 | stage05/stage.ev2 |
| EV2.MeshFile | `stage05/sun.smd` | 未見 | 1 | stage05/stage.ev2 |
| EV2.MeshFile | `stage06/cloud2.smd` | 未見 | 1 | stage06/stage.ev2 |
| EV2.MeshFile | `stage06/fogband.smd` | 未見 | 1 | stage06/stage.ev2 |
| EV2.MeshFile | `stage06/moon.smd` | 未見 | 1 | stage06/stage.ev2 |
| EV2.MeshFile | `stage06/skybox.smd` | 未見 | 1 | stage06/stage.ev2 |
| EV2.MeshFile | `stage06/sun.smd` | 未見 | 1 | stage06/stage.ev2 |
| EV2.MeshFile | `stage09/cloud2.smd` | 未見 | 1 | stage09/stage.ev2 |
| EV2.MeshFile | `stage09/fogband.smd` | 未見 | 1 | stage09/stage.ev2 |
| EV2.MeshFile | `stage09/moon.smd` | 未見 | 1 | stage09/stage.ev2 |
| EV2.MeshFile | `stage09/skybox.smd` | 未見 | 1 | stage09/stage.ev2 |
| EV2.MeshFile | `stage09/sun.smd` | 未見 | 1 | stage09/stage.ev2 |
| EV2.MeshFile | `stage10/cloud2.smd` | 未見 | 1 | stage10/stage.ev2 |
| EV2.MeshFile | `stage10/fogband.smd` | 未見 | 1 | stage10/stage.ev2 |
| EV2.MeshFile | `stage10/moon.smd` | 未見 | 1 | stage10/stage.ev2 |
| EV2.MeshFile | `stage10/skybox.smd` | 未見 | 1 | stage10/stage.ev2 |
| EV2.MeshFile | `stage10/sun.smd` | 未見 | 1 | stage10/stage.ev2 |
| EV2.MeshFile | `stage21/cloud2.smd` | 未見 | 1 | stage21/stage.ev2 |
| EV2.MeshFile | `stage21/fogband.smd` | 未見 | 1 | stage21/stage.ev2 |
| EV2.MeshFile | `stage21/moon.smd` | 未見 | 1 | stage21/stage.ev2 |
| EV2.MeshFile | `stage21/skybox.smd` | 未見 | 1 | stage21/stage.ev2 |
| EV2.MeshFile | `stage21/sun.smd` | 未見 | 1 | stage21/stage.ev2 |
| EV2.MeshFile | `stage49/cloud2.smd` | 未見 | 1 | stage49/stage.ev2 |
| EV2.MeshFile | `stage49/fogband.smd` | 未見 | 1 | stage49/stage.ev2 |
| EV2.MeshFile | `stage49/moon.smd` | 未見 | 1 | stage49/stage.ev2 |
| EV2.MeshFile | `stage49/skybox.smd` | 未見 | 1 | stage49/stage.ev2 |
| EV2.MeshFile | `stage49/sun.smd` | 未見 | 1 | stage49/stage.ev2 |
| EV2.MeshFile | `stage51/cloud2.smd` | 未見 | 1 | stage51/stage.ev2 |
| EV2.MeshFile | `stage51/fogband.smd` | 未見 | 1 | stage51/stage.ev2 |
| EV2.MeshFile | `stage51/moon.smd` | 未見 | 1 | stage51/stage.ev2 |
| EV2.MeshFile | `stage51/skybox.smd` | 未見 | 1 | stage51/stage.ev2 |
| EV2.MeshFile | `stage51/sun.smd` | 未見 | 1 | stage51/stage.ev2 |
| EV2.MeshFile | `stage52/cloud2.smd` | 未見 | 1 | stage52/stage.ev2 |
| EV2.MeshFile | `stage52/fogband.smd` | 未見 | 1 | stage52/stage.ev2 |
| EV2.MeshFile | `stage52/moon.smd` | 未見 | 1 | stage52/stage.ev2 |
| EV2.MeshFile | `stage52/skybox.smd` | 未見 | 1 | stage52/stage.ev2 |
| EV2.MeshFile | `stage52/sun.smd` | 未見 | 1 | stage52/stage.ev2 |
| EV2.MeshFile | `stage53/cloud2.smd` | 未見 | 1 | stage53/stage.ev2 |
| EV2.MeshFile | `stage53/fogband.smd` | 未見 | 1 | stage53/stage.ev2 |
| EV2.MeshFile | `stage53/moon.smd` | 未見 | 1 | stage53/stage.ev2 |
| EV2.MeshFile | `stage53/skybox.smd` | 未見 | 1 | stage53/stage.ev2 |
| EV2.MeshFile | `stage53/sun.smd` | 未見 | 1 | stage53/stage.ev2 |
| EV2.MeshFile | `stage54/cloud2.smd` | 未見 | 1 | stage54/stage.ev2 |
| EV2.MeshFile | `stage54/fogband.smd` | 未見 | 1 | stage54/stage.ev2 |
| EV2.MeshFile | `stage54/moon.smd` | 未見 | 1 | stage54/stage.ev2 |
| EV2.MeshFile | `stage54/skybox.smd` | 未見 | 1 | stage54/stage.ev2 |
| EV2.MeshFile | `stage54/sun.smd` | 未見 | 1 | stage54/stage.ev2 |
| EV2.MeshFile | `stage56/cloud2.smd` | 未見 | 1 | stage56/stage.ev2 |
| EV2.MeshFile | `stage56/fogband.smd` | 未見 | 1 | stage56/stage.ev2 |
| EV2.MeshFile | `stage56/moon.smd` | 未見 | 1 | stage56/stage.ev2 |
| EV2.MeshFile | `stage56/skybox.smd` | 未見 | 1 | stage56/stage.ev2 |
| EV2.MeshFile | `stage56/sun.smd` | 未見 | 1 | stage56/stage.ev2 |
| EV2.MeshFile | `stage57/cloud2.smd` | 未見 | 1 | stage57/stage.ev2 |
| EV2.MeshFile | `stage57/fogband.smd` | 未見 | 1 | stage57/stage.ev2 |
| EV2.MeshFile | `stage57/moon.smd` | 未見 | 1 | stage57/stage.ev2 |
| EV2.MeshFile | `stage57/skybox.smd` | 未見 | 1 | stage57/stage.ev2 |
| EV2.MeshFile | `stage57/sun.smd` | 未見 | 1 | stage57/stage.ev2 |
| NSF.local | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/cat01.sap` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.local | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/cat02.sap` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.local | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/npc02.sap` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.local | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/npc04.sap` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.local | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/npc05.sap` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.local | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/npc06.sap` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.local | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/npc08.sap` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.local | `stage01/npc02.sap` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.local | `stage01/npc04.sap` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.local | `stage04/cat01.sap` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.local | `stage04/cat02.sap` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.local | `stage07/npc01.sap` | 異包同名 | 2 | stage04/stage.nsf |
| NSF.local | `stage07/npc03.sap` | 異包同名 | 2 | stage04/stage.nsf |
| NSF.local | `stage07/npc11.sap` | 異包同名 | 2 | stage04/stage.nsf |
| NSF.local | `stage07/npc12.sap` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.local | `stage10/rs.smd` | 未見 | 2 | stage10/stage_10-.nsf |
| NSF.local | `stage11/npc01.sap` | 異包同名 | 2 | stage15/stage.nsf |
| NSF.local | `stage11/npc03.sap` | 異包同名 | 2 | stage15/stage.nsf |
| NSF.local | `stage11/npc08.sap` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.local | `stage11/npc14.sap` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/01.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/02.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/03.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/04.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/05.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/06.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/07.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/08.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/09.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/10.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/11.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/12.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/13.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/14.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/cat01.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/cat02.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/jang_test1206.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/npca03.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/npcb01.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/npcb02.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/npcb03.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/npcb04.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_01.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_02.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_05.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_07.smd` | 異包同名 | 2 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_08.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_09.smd` | 異包同名 | 2 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_10.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_11.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_13.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_14.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_15.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_16.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_17.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_18.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_19.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_20.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `@\xb8\xb8\xb8\xae\xc0\xe5\xbc\xba\xb8\xca_\xc3\xd6\xc1\xbe/st02_npc_22.smd` | 異包同名 | 1 | stage21/stage.nsf |
| NSF.path | `stage01/01.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/02.smd` | 異包同名 | 2 | stage44/stage.nsf |
| NSF.path | `stage01/03.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/04.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/05.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/06.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/07.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/08.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/09.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/10.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/11.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/12.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/13.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/14.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/15.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/16.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/npcb02.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/st02_npc_02.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/st02_npc_04.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/st02_npc_08.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/st02_npc_09.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/st02_npc_10.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage01/st02_npc_17.smd` | 異包同名 | 1 | stage44/stage.nsf |
| NSF.path | `stage02/01.smd` | 異包同名 | 2 | stage07/stage.nsf |
| NSF.path | `stage02/02.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/03.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/04.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/05.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/06.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/07.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/08.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/09.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/10.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/11.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/12.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/13.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/14.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/15.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/16.smd` | 異包同名 | 1 | stage07/stage.nsf |
| NSF.path | `stage02/ppl.smd` | 異包同名 | 1 | stage53/stage.nsf |
| NSF.path | `stage04/a1.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/a2.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/a3.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/a4.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/b1.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/b2.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/b3.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/b4.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/b5.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/c1.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/c2.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/c3.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/cat01.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/cat02.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/d1.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/d3.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/d4.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/grass_l01.smd` | 異包同名 | 16 | stage01/stage.nsf |
| NSF.path | `stage04/grass_l02.smd` | 異包同名 | 22 | stage01/stage.nsf |
| NSF.path | `stage04/grass_l03.smd` | 異包同名 | 20 | stage01/stage.nsf |
| NSF.path | `stage04/grass_r01.smd` | 異包同名 | 18 | stage01/stage.nsf |
| NSF.path | `stage04/grass_r02.smd` | 異包同名 | 18 | stage01/stage.nsf |
| NSF.path | `stage04/grass_r03.smd` | 異包同名 | 14 | stage01/stage.nsf |
| NSF.path | `stage04/obj_a.smd` | 異包同名 | 28 | stage01/stage.nsf |
| NSF.path | `stage04/obj_b.smd` | 異包同名 | 8 | stage01/stage.nsf |
| NSF.path | `stage04/obj_c.smd` | 異包同名 | 20 | stage01/stage.nsf |
| NSF.path | `stage04/obj_d.smd` | 異包同名 | 30 | stage01/stage.nsf |
| NSF.path | `stage04/obj_e.smd` | 異包同名 | 4 | stage01/stage.nsf |
| NSF.path | `stage04/plane.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/s1sam.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_01.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_02.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_03.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_04.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_05.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_06.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_08.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_09.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_11.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_12.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_16.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_17.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage04/st04_npc_19.smd` | 異包同名 | 2 | stage01/stage.nsf |
| NSF.path | `stage05/ppl_courtsidel.smd` | 異包同名 | 1 | stage54/stage.nsf |
| NSF.path | `stage05/ppl_courtsider.smd` | 異包同名 | 1 | stage54/stage.nsf |
| NSF.path | `stage05/ppl_wall.smd` | 異包同名 | 1 | stage54/stage.nsf |
| NSF.path | `stage06_test/pool.smd` | 異包同名 | 1 | stage06/stage.nsf |
| NSF.path | `stage06_test/poolside_01.smd` | 異包同名 | 1 | stage06/stage.nsf |
| NSF.path | `stage06_test/poolside_02.smd` | 異包同名 | 1 | stage06/stage.nsf |
| NSF.path | `stage07/np01.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/np03.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/np05.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/np07.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/np08.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/np09.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/np11.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/np14.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/npca01.smd` | 異包同名 | 2 | stage04/stage.nsf |
| NSF.path | `stage07/npca02.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/npca04.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/npcc02.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/npcc04.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/npcd03.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/npcd04.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_0.smd` | 異包同名 | 3 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_1.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_10.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_11.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_12.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_13.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_14.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_15.smd` | 異包同名 | 3 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_18.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_19.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_2.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_20.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_21.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_22.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_23.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_24.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_25.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_26.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_27.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_28.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_29.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_3.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_30.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_31.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_32.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_33.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_34.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_35.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_36.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_37.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_38.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_4.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_7.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_8.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage07/reconstruction_9.smd` | 異包同名 | 1 | stage04/stage.nsf |
| NSF.path | `stage10/rs.smd` | 未見 | 2 | stage10/stage_10-.nsf |
| NSF.path | `stage11/npca01.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/npca03.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/npca04.smd` | 異包同名 | 2 | stage15/stage.nsf |
| NSF.path | `stage11/npcb01.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/npcb02.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_01.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_02.smd` | 異包同名 | 2 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_05.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_06.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_07.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_08.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_09.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_14.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_15.smd` | 異包同名 | 2 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_16.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_17.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_19.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/st02_npc_20.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_00.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_01.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_02.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_03.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_04.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_05.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_06.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_07.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_08.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_09.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_10.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_11.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_12.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_13.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_14.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_15.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_16.smd` | 異包同名 | 2 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_17.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_18.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage11/taiwan_19.smd` | 異包同名 | 1 | stage15/stage.nsf |
| NSF.path | `stage14/01.smd` | 異包同名 | 2 | stage12/stage.nsf |
| NSF.path | `stage14/02.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/03.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/04.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/05.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/06.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/07.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/08.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/09.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/10.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/11.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/12.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/13.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/14.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/15.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/16.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage14/17.smd` | 異包同名 | 1 | stage12/stage.nsf |
| NSF.path | `stage44/17.smd` | 異包同名 | 1 | stage45/stage.nsf |
| NSF.path | `stage44/18.smd` | 異包同名 | 1 | stage45/stage.nsf |
| NSF.path | `stage52/and1_frontppl.smd` | 異包同名 | 1 | stage49/stage.nsf |
| NSF.path | `stage52/and1_sideppl.smd` | 異包同名 | 1 | stage49/stage.nsf |
| PPI.dress_image | `effect/fsb_eff_01b.png` | 未見 | 1 | effect/fsb_eff_02b.ppi |
| PPS.key_info | `effect/fsb_razer02.ppi` | 未見 | 1 | effect/st_end_intro_2_scene.pps |
| animation_list.files | `actionslot/skill_man(晦襄撮溯賅棲_01).sap` | 未見 | 1 | animation_list/amin_list.bml |
| animation_list.files | `actionslot/skill_man(晦襄撮溯賅棲_02).sap` | 未見 | 1 | animation_list/amin_list.bml |
| animation_list.files | `sap_npc/npc_sosi.sap` | 未見 | 9 | animation_list/npc_amin_list.bml |
| camera.djburning | `camera/st_djburning_scene.bml` | 未見 | 1 | camera/sceneinfolist.bml |
| camera.endingWin | `camera/st_end_intro_1_scene.bml` | 未見 | 1 | camera/sceneinfolist.bml |
| camera.endingWin | `camera/st_end_intro_2_scene.bml` | 未見 | 1 | camera/sceneinfolist.bml |
| camera.endingWin | `camera/st_end_win_2_scene.bml` | 未見 | 1 | camera/sceneinfolist.bml |
| camera.endingWin | `camera/st_end_win_3_scene.bml` | 未見 | 1 | camera/sceneinfolist.bml |
| camera.file | `camera/test88.cam` | 未見 | 1 | camera/camera.bml |
| camera.openingHome | `camera/st_ent_dj_3_1_scene.bml` | 未見 | 1 | camera/sceneinfolist.bml |
| camera.openingHome | `camera/st_ent_home_1_2_scene.bml` | 未見 | 1 | camera/sceneinfolist.bml |
| camera.openingHome | `camera/st_ent_homeaway_2_1_scene.bml` | 未見 | 1 | camera/sceneinfolist.bml |
| camera.openingHome | `camera/st_ent_intro_1_1_scene.bml` | 未見 | 1 | camera/sceneinfolist.bml |
| effect.file | `camera/test88.cam` | 未見 | 1 | effect/camera.bml |
| effect.smd | `effect/eff_ballclear_st08.smd` | 未見 | 1 | effect/ballclear_g8.bml |
| effect.texture | `effect/cline.png` | 未見 | 3 | effect/cline.bml |
| episode.texture | `episode/button_special_char_kamome4.png` | 異包同名 | 1 | episode/special_char.bml |
| episode.texture | `episode/maya-fuyutsuki_b01.png` | 未見 | 1 | episode/special_char.bml |
| item.mesh | `fs2test/body.smd` | 未見 | 1 | item/fs2test.bml |
| item.mesh | `fs2test/lower.smd` | 未見 | 1 | item/fs2test.bml |
| item.mesh | `fs2test/shoe.smd` | 未見 | 1 | item/fs2test.bml |
| item.mesh | `fs2test/upper.smd` | 未見 | 1 | item/fs2test.bml |
| item.mesh | `res/f_argentinah_n_low01.smd` | 未見 | 1 | item/test2.bml |
| item.mesh | `res/f_argentinah_t_low01.smd` | 未見 | 1 | item/test2.bml |
| item.mesh | `res/f_nike_china_af5dongdan.smd` | 未見 | 2 | item/i2510571.bml |
| item.mesh | `res/f_nike_china_aj22.smd` | 未見 | 2 | item/i2510581.bml |
| item.mesh | `res/m_argentinah_f_low01.smd` | 未見 | 1 | item/test2.bml |
| item.mesh | `res/m_argentinah_n_low01.smd` | 未見 | 1 | item/test2.bml |
| item.mesh | `res/m_argentinah_t_low01.smd` | 未見 | 1 | item/test2.bml |
| item.mesh | `res/m_ecko within＊ denim_f.smd` | 未見 | 2 | item/i2411121.bml |
| item.mesh | `res/m_ecko within＊ denim_n.smd` | 未見 | 2 | item/i2411121.bml |
| item.mesh | `res/m_ecko within＊ denim_t.smd` | 未見 | 2 | item/i2411121.bml |
| item.mesh | `res00/f_upp_e01_n.smd` | 異包同名 | 1 | item45/i2314711.bml |
| item.mesh | `res00/f_upp_e01_t.smd` | 異包同名 | 1 | item45/i2314711.bml |
| item.mesh | `res00/m_upp_e01_f.smd` | 異包同名 | 1 | item45/i2314711.bml |
| item.mesh | `res00/m_upp_e01_n.smd` | 異包同名 | 1 | item45/i2314711.bml |
| item.mesh | `res00/m_upp_e01_t.smd` | 異包同名 | 1 | item45/i2314711.bml |
| item.mesh | `res07/f_novice_n.smd` | 異包同名 | 1 | item45/i2314711.bml |
| item.mesh | `res07/f_novice_t.smd` | 異包同名 | 1 | item45/i2314711.bml |
| item.mesh | `res07/m_novice_f.smd` | 異包同名 | 1 | item45/i2314711.bml |
| item.mesh | `res07/m_novice_n.smd` | 異包同名 | 1 | item45/i2314711.bml |
| item.mesh | `res07/m_novice_t.smd` | 異包同名 | 1 | item45/i2314711.bml |
| item.mesh | `res08/cm-butterfly wing-nt.smd` | 未見 | 3 | item8/i2710831.bml |
| item.mesh | `res117/c113_00.smd` | 未見 | 1 | item/c113.bml |
| item.mesh | `res117/c113_01.smd` | 未見 | 1 | item/c113_1.bml |
| item.mesh | `res117/c113_02.smd` | 未見 | 1 | item/c113_2.bml |
| item.mesh | `res117/c113_03.smd` | 未見 | 1 | item/c113_3.bml |
| item.mesh | `res117/c113_04.smd` | 未見 | 1 | item/c113_4.bml |
| item.mesh | `res117/c114_01_don.smd` | 未見 | 1 | item/c114_1.bml |
| item.mesh | `res117/c114_02_don.smd` | 未見 | 1 | item/c114_2.bml |
| item.mesh | `res117/c114_03_don.smd` | 未見 | 1 | item/c114_3.bml |
| item.mesh | `res117/c114_04_don.smd` | 未見 | 1 | item/c114_4.bml |
| item.mesh | `res117/c114_don.smd` | 未見 | 1 | item/c114.bml |
| item.mesh | `res117/c115.smd` | 未見 | 1 | item/c115.bml |
| item.mesh | `res117/c115_1.smd` | 未見 | 1 | item/c115_1.bml |
| item.mesh | `res117/c115_2.smd` | 未見 | 1 | item/c115_2.bml |
| item.mesh | `res117/c115_3.smd` | 未見 | 1 | item/c115_3.bml |
| item.mesh | `res117/c115_4.smd` | 未見 | 1 | item/c115_4.bml |
| item.mesh | `res131/2413591_f_s.smd` | 未見 | 4 | item131/i2413591.bml |
| item.mesh | `res131/2413591_m_s.smd` | 未見 | 6 | item131/i2413591.bml |
| item.mesh | `res33/i2810911_m_f.smd` | 異包同名 | 1 | item33/i2810901.bml |
| item.mesh | `res33/i2810911_m_n.smd` | 異包同名 | 1 | item33/i2810901.bml |
| item.mesh | `res33/i2810911_m_t.smd` | 異包同名 | 1 | item33/i2810901.bml |
| item.mesh | `res40/c38_梯團熱.smd` | 未見 | 2 | item/c110.bml |
| item.mesh | `res40/i2113921_f_nt.smd` | 異包同名 | 8 | item42/i2113921.bml |
| item.mesh | `res40/i2113921_m_fnt.smd` | 異包同名 | 12 | item42/i2113921.bml |
| item.mesh | `res60/c201.smd` | 未見 | 1 | item/c201.bml |
| item.mesh | `res60/c202.smd` | 未見 | 1 | item/c202.bml |
| item.mesh | `res60/c203.smd` | 未見 | 1 | item/c203.bml |
| item.mesh | `res60/c204.smd` | 未見 | 1 | item/c204.bml |
| item.mesh | `res60/c205.smd` | 未見 | 1 | item/c205.bml |
| item.mesh | `res97/c100_runa.smd` | 未見 | 1 | item/c100.bml |
| item.mesh | `res97/c96.smd` | 未見 | 1 | item/c96.bml |
| item.mesh | `res97/c97.smd` | 未見 | 1 | item/c97.bml |
| item.mesh | `res97/c98_amber.smd` | 未見 | 1 | item/c98.bml |
| item.mesh | `res97/i2115851_amber.smd` | 未見 | 8 | item528/i50410861.bml |
| item.mesh | `temp/test_gp.smd` | 未見 | 2 | item/test_gp.bml |
| item.texture | `fs2test/body.png` | 未見 | 1 | item/fs2test.bml |
| item.texture | `fs2test/jumper.png` | 異包同名 | 1 | item/fs2test.bml |
| item.texture | `fs2test/sneakers.png` | 未見 | 1 | item/fs2test.bml |
| item.texture | `fs2test/trousers.png` | 異包同名 | 1 | item/fs2test.bml |
| item.texture | `res/ecko within＊ denim.png` | 未見 | 6 | item/i2411121.bml |
| item.texture | `res/i2313271_f_00.png` | 未見 | 2 | item/i2313271.bml |
| item.texture | `res/i2313271_m_00.png` | 未見 | 3 | item/i2313271.bml |
| item.texture | `res/sho_a01_mp01_1.png` | 未見 | 2 | item/i2112741.bml |
| item.texture | `res/unf_a04_mp00.png` | 未見 | 5 | item/iu13007.bml |
| item.texture | `res/unf_a04_mp01.png` | 未見 | 5 | item/iu13108.bml |
| item.texture | `res/unf_a10_mp00.png` | 未見 | 5 | item/iu19019.bml |
| item.texture | `res/unf_a10_mp01.png` | 未見 | 5 | item/iu19119.bml |
| item.texture | `res09/f_face_n07_mp01.png` | 異包同名 | 2 | item/d62.bml |
| item.texture | `res09/f_face_n07_mp02.png` | 異包同名 | 6 | item/d71.bml |
| item.texture | `res09/f_face_t07_mp01.png` | 異包同名 | 6 | item/d61.bml |
| item.texture | `res117/c113_00.png` | 未見 | 2 | item/c113.bml |
| item.texture | `res117/c113_01.png` | 未見 | 2 | item/c113_1.bml |
| item.texture | `res117/c113_02.png` | 未見 | 2 | item/c113_2.bml |
| item.texture | `res117/c113_03.png` | 未見 | 2 | item/c113_3.bml |
| item.texture | `res117/c113_04.png` | 未見 | 2 | item/c113_4.bml |
| item.texture | `res117/c113_low.png` | 未見 | 5 | item/c113.bml |
| item.texture | `res117/c114_01_don.png` | 未見 | 2 | item/c114_1.bml |
| item.texture | `res117/c114_02_don.png` | 未見 | 2 | item/c114_2.bml |
| item.texture | `res117/c114_03_don.png` | 未見 | 2 | item/c114_3.bml |
| item.texture | `res117/c114_04_don.png` | 未見 | 2 | item/c114_4.bml |
| item.texture | `res117/c114_don.png` | 未見 | 2 | item/c114.bml |
| item.texture | `res117/c114_low_don.png` | 未見 | 5 | item/c114.bml |
| item.texture | `res117/c115_00.png` | 未見 | 2 | item/c115.bml |
| item.texture | `res117/c115_01.png` | 未見 | 5 | item/c115.bml |
| item.texture | `res117/c115_1.png` | 未見 | 2 | item/c115_1.bml |
| item.texture | `res117/c115_2.png` | 未見 | 2 | item/c115_2.bml |
| item.texture | `res117/c115_3.png` | 未見 | 2 | item/c115_3.bml |
| item.texture | `res117/c115_4.png` | 未見 | 2 | item/c115_4.bml |
| item.texture | `res40/c111_함지훈.png` | 未見 | 2 | item/c112.bml |
| item.texture | `res40/c111_함지훈_low.png` | 未見 | 1 | item/c112.bml |
| item.texture | `res40/i2113921.png` | 異包同名 | 5 | item42/i2113921.bml |
| item.texture | `res40/i2113921_00.png` | 異包同名 | 5 | item42/i2113921.bml |
| item.texture | `res40/i2113922.png` | 異包同名 | 5 | item42/i2113922.bml |
| item.texture | `res40/i2113922_00.png` | 異包同名 | 5 | item42/i2113922.bml |
| item.texture | `res40/i2113923.png` | 異包同名 | 5 | item42/i2113923.bml |
| item.texture | `res40/i2113923_00.png` | 異包同名 | 5 | item42/i2113923.bml |
| item.texture | `res40/i2113924.png` | 異包同名 | 5 | item42/i2113924.bml |
| item.texture | `res40/i2113924_00.png` | 異包同名 | 5 | item42/i2113924.bml |
| item.texture | `res60/c201.png` | 未見 | 2 | item/c201.bml |
| item.texture | `res60/c201_l.png` | 未見 | 1 | item/c201.bml |
| item.texture | `res60/c202.png` | 未見 | 2 | item/c202.bml |
| item.texture | `res60/c202_l.png` | 未見 | 1 | item/c202.bml |
| item.texture | `res60/c203.png` | 未見 | 2 | item/c203.bml |
| item.texture | `res60/c203_l.png` | 未見 | 1 | item/c203.bml |
| item.texture | `res60/c204.png` | 未見 | 2 | item/c204.bml |
| item.texture | `res60/c204_l.png` | 未見 | 1 | item/c204.bml |
| item.texture | `res60/c205.png` | 未見 | 2 | item/c205.bml |
| item.texture | `res60/c205_l.png` | 未見 | 1 | item/c205.bml |
| item.texture | `res97/c100_low_runa.png` | 未見 | 1 | item/c100.bml |
| item.texture | `res97/c100_runa.png` | 未見 | 2 | item/c100.bml |
| item.texture | `res97/c96_face.png` | 未見 | 2 | item/c96.bml |
| item.texture | `res97/c96_lowbody.png` | 未見 | 1 | item/c96.bml |
| item.texture | `res97/c97_face.png` | 未見 | 2 | item/c97.bml |
| item.texture | `res97/c97_low.png` | 未見 | 1 | item/c97.bml |
| item.texture | `res97/c98_low_amber.png` | 未見 | 1 | item/c98.bml |
| item.texture | `res97/c98_upp_amber.png` | 未見 | 2 | item/c98.bml |
| item.texture | `res97/i2115851_amber.png` | 未見 | 8 | item528/i50410861.bml |
| item.texture | `res97/i2115911_runa.png` | 未見 | 1 | item113/i2116451.bml |
| item.texture | `temp/girl2.png` | 未見 | 2 | item/test_gp.bml |
| res.mesh | `res_192/i2810621_f_00.smd` | 異包同名 | 2 | res07/i2810621.bml |
| res.mesh | `res_192/i2810621_m_f.smd` | 異包同名 | 1 | res07/i2810621.bml |
| res.mesh | `res_192/i2810621_m_n.smd` | 異包同名 | 2 | res07/i2810621.bml |
| res.texture | `res_192/i2810621_00.png` | 異包同名 | 5 | res07/i2810621.bml |
| script.pack | `sap/c_female_1.sap` | 異包同名 | 2 | script/char_type_anim.bml |
| script.path | `script/unit_hood_01.bml` | 未見 | 1 | script/quickconnection.bml |
| script.path | `script/unit_pants_01.bml` | 未見 | 1 | script/quickconnection.bml |
| simulator.animation | `simulator/c_common_3.sap` | 異包同名 | 1 | simulator/simulator.bml |
| simulator.animation | `simulator/test.sap` | 未見 | 1 | simulator/simulator.bml |
| simulator.item | `simulator/c2.xml` | 未見 | 1 | simulator/simulator.bml |
| simulator.item | `simulator/i1102.xml` | 未見 | 1 | simulator/simulator.bml |
| simulator.item | `simulator/i3303.xml` | 未見 | 1 | simulator/simulator.bml |
| simulator.item | `simulator/i4103.xml` | 未見 | 1 | simulator/simulator.bml |
| simulator.item | `simulator/i5028.xml` | 未見 | 1 | simulator/simulator.bml |
| simulator.smd | `object/ball.smd` | 異包同名 | 1 | simulator/simulator.bml |
| simulator.texture | `object/ball.png` | 異包同名 | 1 | simulator/simulator.bml |
| sound | `sound/4minute1_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute1_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute2_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute3_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute4_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute5_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/4minute_ceremony_union.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cheer_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_chipout_1.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_chipout_2.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_chipout_3.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_chipout_4.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_dribble_1.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_dribble_10.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_dribble_11.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_dribble_12.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_dribble_3.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_dribble_4.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_dribble_5.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_dribble_6.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_dribble_7.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_dribble_8.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/cv_goodpoint_07.wav` | 未見 | 1 | sound/sound.bml |
| sound | `sound/fx_01.mp3` | 未見 | 1 | sound/bgm.bml |
| sound | `sound/ingameui_sosi1.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/ingameui_sosi2.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/ingameui_sosi3.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/ingameui_sosi4.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/ingameui_sosi5.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/ingameui_sosi6.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/ingameui_sosi7.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/ingameui_sosi8.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/ingameui_sosi9.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_01_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_01_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_02_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_02_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_03_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_03_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_04_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_04_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_05_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_05_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_06_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_06_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_07_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi1_07_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_01_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_01_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_02_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_02_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_03_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_03_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_04_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_04_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_05_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_05_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_06_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_06_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_07_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi2_07_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_01_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_01_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_02_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_02_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_03_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_03_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_04_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_04_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_05_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_05_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_06_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_06_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_07_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi3_07_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_01_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_01_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_02_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_02_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_03_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_03_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_04_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_04_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_05_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_05_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_06_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_06_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_07_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi4_07_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_01_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_01_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_02_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_02_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_03_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_03_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_04_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_04_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_05_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_05_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_06_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_06_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_07_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi5_07_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_01_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_01_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_02_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_02_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_03_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_03_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_04_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_04_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_05_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_05_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_06_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_06_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_07_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi6_07_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_01_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_01_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_02_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_02_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_03_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_03_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_04_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_04_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_05_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_05_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_06_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_06_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_07_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi7_07_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_01_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_01_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_02_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_02_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_03_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_03_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_04_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_04_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_05_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_05_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_06_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_06_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_07_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi8_07_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_01_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_01_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_02_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_02_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_03_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_03_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_04_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_04_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_05_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_05_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_06_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_06_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_07_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/loby_sosi9_07_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/lupin.mp3` | 未見 | 1 | sound/bgm.bml |
| sound | `sound/md_01.mp3` | 未見 | 1 | sound/bgm.bml |
| sound | `sound/minigame_ox_answer_wait.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/minigame_ox_correct.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/minigame_ox_count_ex.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/minigame_ox_count_normal.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/minigame_ox_go.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/minigame_ox_start.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/minigame_ox_winner.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/minigame_ox_wrong.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/minigame_runaway_touch_fail.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/minigame_runaway_touch_succeed.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/music_27.mp3` | 未見 | 4 | sound/bgm.bml |
| sound | `sound/music_28.mp3` | 未見 | 4 | sound/bgm.bml |
| sound | `sound/music_45.mp3` | 未見 | 6 | sound/bgm.bml |
| sound | `sound/music_46.mp3` | 未見 | 6 | sound/bgm.bml |
| sound | `sound/music_47.mp3` | 未見 | 6 | sound/bgm.bml |
| sound | `sound/music_48.mp3` | 未見 | 6 | sound/bgm.bml |
| sound | `sound/music_49.mp3` | 未見 | 6 | sound/bgm.bml |
| sound | `sound/music_50.mp3` | 未見 | 6 | sound/bgm.bml |
| sound | `sound/music_51.mp3` | 未見 | 6 | sound/bgm.bml |
| sound | `sound/music_52.mp3` | 未見 | 6 | sound/bgm.bml |
| sound | `sound/music_53.mp3` | 未見 | 6 | sound/bgm.bml |
| sound | `sound/nyan_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/nyan_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/roomin.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sigh_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sigh_02.wav` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_defeat_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_defeat_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_entrance_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_entrance_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_win_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_win_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi1_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_defeat_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_defeat_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_entrance_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_entrance_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_win_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_win_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi2_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_defeat_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_defeat_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_entrance_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_entrance_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_win_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_win_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi3_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_defeat_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_defeat_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_entrance_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_entrance_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_win_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_win_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi4_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_defeat_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_defeat_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_entrance_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_entrance_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_win_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_win_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi5_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_defeat_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_defeat_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_entrance_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_entrance_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_win_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_win_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi6_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_defeat_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_defeat_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_entrance_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_entrance_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_win_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_win_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi7_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_defeat_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_defeat_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_entrance_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_entrance_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_win_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_win_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi8_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_ceremony_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_ceremony_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_defeat_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_defeat_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_entrance_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_entrance_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_win_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_win_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/sosi9_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/st_cv_goodpoint_10.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/st_cv_goodpoint_7.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara3_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara4_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara5_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara6_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_backcourt_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_backcourt_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_backcourt_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_boxout_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_boxout_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_boxout_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_goodjob_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_goodjob_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_goodjob_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_groaning_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_groaning_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_groaning_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_niceassist_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_niceassist_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_niceassist_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_passme_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_passme_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_passme_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_screen_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_screen_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_screen_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_sorry_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_sorry_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_sorry_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_yell_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_yell_03.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/tara7_yell_04.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/the dream team - neva lose 2010.mp3` | 未見 | 4 | sound/bgm.bml |
| sound | `sound/time_02.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/usb_backcourt_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/usb_boxout_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/usb_goodjob_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/usb_groaning_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/usb_niceassist_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/usb_passme_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/usb_screen_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/usb_sorry_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/usb_yell_01.mp3` | 未見 | 1 | sound/sound.bml |
| sound | `sound/xmas_aya.wav` | 未見 | 1 | sound/sound.bml |
| sound | `sound/yayaya_cut.mp3` | 未見 | 1 | sound/bgm.bml |
| stage.anim | `stage02/stage_2.sap` | 未見 | 4 | stage02/config.bml |
| stage.anim | `stage05/stage_2.sap` | 未見 | 2 | stage05/config.bml |
| stage.anim | `stage08/stage_2.sap` | 未見 | 2 | stage08/config.bml |
| stage.anim | `stage21/stage_2.sap` | 未見 | 2 | stage21/config.bml |
| stage.anim | `stage53/stage_2.sap` | 未見 | 2 | stage53/config.bml |
| stage.anim | `stage54/stage_2.sap` | 未見 | 2 | stage54/config.bml |
| stage.anim | `stage56/stage_2.sap` | 未見 | 4 | stage56/config.bml |
| stage.anim | `stage57/stage_2.sap` | 未見 | 4 | stage57/config.bml |
| stage.path | `sap/test.sap` | 未見 | 42 | stage01/ball.bml |
| stage.path | `stage100/ball.png` | 異包同名 | 1 | stage100/ball.xml |
| stage.path | `stage100/ball.smd` | 異包同名 | 1 | stage100/ball.xml |
| stage.sap | `stage100/rim.sap` | 異包同名 | 1 | stage100/rim.xml |
| stage.smd | `stage02/rim_stage_2.smd` | 未見 | 4 | stage02/config.bml |
| stage.smd | `stage05/rim_stage_2.smd` | 未見 | 2 | stage05/config.bml |
| stage.smd | `stage08/rim_stage_2.smd` | 未見 | 2 | stage08/config.bml |
| stage.smd | `stage100/rim.smd` | 異包同名 | 1 | stage100/rim.xml |
| stage.smd | `stage21/rim_stage_2.smd` | 未見 | 2 | stage21/config.bml |
| stage.smd | `stage53/rim_stage_2.smd` | 未見 | 2 | stage53/config.bml |
| stage.smd | `stage54/rim_stage_2.smd` | 未見 | 2 | stage54/config.bml |
| stage.smd | `stage56/rim_stage_2.smd` | 未見 | 4 | stage56/config.bml |
| stage.smd | `stage57/rim_stage_2.smd` | 未見 | 4 | stage57/config.bml |
| ui.texture | `../ui_totalicon/null.png` | 異包同名 | 34 | ui_room/ui_room_teamlist.bml |
| ui.texture | `totalicon/null.png` | 異包同名 | 18 | ui_game_playground/ui_practice_menu.bml |
| ui.texture | `ui_background/4minute_loading_bg01.png` | 未見 | 1 | ui_loading/ui_loading_7.bml |
| ui.texture | `ui_background/4minute_loading_bg02.png` | 未見 | 1 | ui_loading/ui_loading_7.bml |
| ui.texture | `ui_background/4minute_loading_bg03.png` | 未見 | 2 | ui_loading/ui_loading_7.bml |
| ui.texture | `ui_channel/aya_button_special_eventbutton02.png` | 未見 | 5 | ui_channel/ui_channel.bml |
| ui.texture | `ui_channel/joon_button_special_eventbutton.png` | 未見 | 2 | ui_channel/ui_channel.bml |
| ui.texture | `ui_channel/mission_eventbutton.png` | 未見 | 5 | ui_channel/ui_channel.bml |
| ui.texture | `ui_channel/wondergirls_eventbutton.png` | 未見 | 5 | ui_channel/ui_channel.bml |
| ui.texture | `ui_coachcard/caracter_top.png` | 未見 | 4 | ui_coachcard/ui_coachcardshop.bml |
| ui.texture | `ui_createchar/special_lv16.png` | 異包同名 | 10 | ui_createchar_add/ui_createchar_special_wondergirls.bml |
| ui.texture | `ui_createchar_tara/tara_info01.png` | 未見 | 4 | ui_createchar_kara/boram_description.bml |
| ui.texture | `ui_createchar_tara/tara_info02.png` | 未見 | 2 | ui_createchar_kara/boram_info.bml |
| ui.texture | `ui_createchar_tara/tara_make.png` | 未見 | 2 | ui_createchar_kara/boram_button_enable.bml |
| ui.texture | `ui_createchar_tara/tara_make_lv.png` | 未見 | 12 | ui_createchar_kara/boram_lv_16_disable.bml |
| ui.texture | `ui_createchar_tara/tara_nametag.png` | 未見 | 2 | ui_createchar_kara/boram_description.bml |
| ui.texture | `ui_createchar_tara/tara_special_char05_b.png` | 未見 | 1 | ui_createchar_kara/soyeon_description.bml |
| ui.texture | `ui_createchar_tara/tara_special_char06.png` | 未見 | 1 | ui_createchar_kara/soyeon_button_disable.bml |
| ui.texture | `ui_createchar_tara/tara_special_char06_02.png` | 未見 | 1 | ui_createchar_kara/soyeon_button_enable.bml |
| ui.texture | `ui_createchar_tara/tara_special_char07_02.png` | 未見 | 1 | ui_createchar_kara/boram_button_enable.bml |
| ui.texture | `ui_createchar_tara/tara_special_char07_b.png` | 未見 | 1 | ui_createchar_kara/boram_description.bml |
| ui.texture | `ui_game/clubmark.png` | 異包同名 | 20 | ui_game/ui_halftime.bml |
| ui.texture | `ui_game/mento.png` | 未見 | 12 | ui_game/ui_game.bml |
| ui.texture | `ui_loading/loading_pcroom.png` | 未見 | 2 | ui_loading/ui_loading_12.bml |
| ui.texture | `ui_loading/premium_mark.png` | 未見 | 1 | ui_loading/ui_loading_vslobby.bml |
| ui.texture | `ui_lobby/kara_button_special_eventbutton_s.png` | 異包同名 | 5 | ui_lobby/ui_lobby_main.bml |
| ui.texture | `ui_pop_itembuy/popup_infoadd02.png` | 異包同名 | 1 | ui_pop_itembuy/ui_pop_itembuy_single_set.bml |
| ui.texture | `ui_pop_itembuy/popup_subtext.png` | 未見 | 6 | ui_pop_itembuy/ui_pop_retract.bml |
| ui.texture | `ui_room/ready.png` | 未見 | 10 | ui_room/ui_room_ready.bml |
| ui.texture | `ui_shop/popup_pcbangitem.png` | 未見 | 2 | ui_coachcard/ui_pop_ppcroomitem_set.bml |
| ui.texture | `ui_shop/sosi_itemshop_button01.png` | 未見 | 9 | ui_shop/ui_itemshop.bml |
