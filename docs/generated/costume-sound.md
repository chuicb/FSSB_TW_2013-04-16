# 從套裝組號到音效鍵：SnYell 與 SnGroaning

[判讀](../appearance.md) · [套裝計數](costumes.md) · [逐人試算](appearances.md) · [事件](timelines.md) · [聲音節點對照](audio.md)

## 事件文字與兩個物件

`91B7D0` L699247–699254、699771–700658。先要求接收者 G 的 +7008 為 0、第一個顯式引數等於 `11ED7B0` 所存值。以 `91B84D` 取得的事件值比 `B323E0` 登錄結果（`91CBA6 / 91D689`）；`B32410 → B32BC0` 用 `strcmp`。SAP 只查逐字名，不推論每一筆都會傳到這裡。

| 檔案 | SnYell | SnGroaning |
| --- | --- | --- |
| sap/c_common_3.sap | 21 | 4 |
| sap2/c_common_3.sap | 2 | 0 |
| sap3/c_common_3.sap | 2 | 0 |
| sap8/c_common_3.sap | 11 | 3 |
| sap_f/c_female_1.sap | 20 | 4 |
| sap_f2/c_female_1.sap | 2 | 0 |
| sap_f3/c_female_1.sap | 2 | 0 |
| sap_f8/c_female_1.sap | 11 | 1 |

共 71、12 次，分別涉及 35、7 種片段名。另有 **3 次尾隨空格** `SnGroaning␠`，在 `sap_f8/c_female_1.sap` 的片段/事件序號 11/2、11/3、12/1，未算入。可用 `events.tsv` 檢視原字串。

- 用 [Game 的名單 R 與場上紀錄 P](../gameplay.md) 對位：`A12B14/17` 複製 R+28 → P+4。`P+40` 指球員 F、F+1256 可指回 P。`A12E8C–9D → 917350` 用 P+44 的物件 G 作接收端，把 F 存到 **G+6868**。`90C5B0` 讀 G+1812 的 type，`540620` 卻讀 **F+2408** 的組號。
- R+720 若有舊角色，可取其 +1828 存 F+2408（L745854、750490、816871，例 `A12D06/21`）。沒有時另建物件以清單算 `90D4D0`，見 `97DA41/4F`、`98909B/A9`、`A12D92/A0`。這不是 +1824 的 d 檔尾數，也未從這個組號推出任何能力加成。
- 經虛表 +92 取得物件的 byte +4793，**等於 1** 才試套裝與角色名。`598B32/52`、`7281A4/CA` 給 `5AA590` 的是 `game.cfg`；`5AA710` 先寫 1，`5ABD86` 查 `root/notspecialvoice`，若有節點經 `589A20` 轉布林，`5ABE7A` 再寫。這份 GB2312 XML 的文字為 `true`。存檔方 L307997、308876–308898、310417 也用這個鍵。以比較方向為準，不從 not 字首倒推；不保證當時設定值。

## 一次只選一條路

1. 設定為 1：`91CC41 / 91D730` 取組號，減 2 後無號比較 14，再跳 `91E280 / 91E2BC` 兩份各 15 格的表。組 2、4、5、7、8、9、10 直取同號臂；6 依 type 1…3 走 6a，4…5 走 6b，其他落入 7。**9 跳 wan、10 跳 nyan**，和區塊排列相反。
2. 未選定才查臉。組 14、15、16 只各設一旗；其他無直選的值也走 `face` 查找。經 F+1256 找 P+4，`91D0B2 / 91DBDD → B13C70` 在管理器 +20 找鍵。`B10550 → B11540` L933094–933192 用 `specialcharacter_info/CharacterString.bml` 的 FaceID、CharacterName 填同一位置。對照已載入且未變動的情況。
3. 名稱查到就按 `69C060` 將 ASCII A…Z 轉小寫。組號與名稱要**同時**相合才在名字後接字：14 garcia→mask、15 lisa→cabesa、16 coco→headphones，再接 `_yell` 或 `_groaning`。格式字面如 `91D1D9` 的 `%smask_yell` 和 `91DE37` 的 `%scabesa_groaning`。
4. 設定不是 1，或前兩條路都沒有選鍵，才用預設：A 為 type 1/2，B 為 3，C 為其餘。**查到名字卻沒有同鍵，不是沒查到名字。** 直選或動態路徑呼叫 `560270` 後就設已處理 byte，不以播放成功為條件。

### 對照 `560270` 的實體呼叫

右側是逐字比對 sound.bml 的節點序號與該節點列出的散檔覆蓋。多節點列首→末；「全缺」不等於「無同鍵」。保留大寫 `G`。

| 臂 | Yell VA | album | 節點與路徑 | Groan VA | album | 節點與路徑 |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 91CCC9 | usb_yell | 292,611 全中→全缺 | 91D7B8 | usb_groaning | 288,607 全中→全缺 |
| 4 | 91CD2B | NIN_mv1_yell | 無同鍵 | 91D81D | NIN_mv1_Groaning | 無同鍵 |
| 5 | 91CD8D | NIN_gv1_yell | 無同鍵 | 91D882 | NIN_gv1_Groaning | 無同鍵 |
| 6a | 91CE1F | NIN_mv1_yell | 無同鍵 | 91D917 | NIN_mv1_Groaning | 無同鍵 |
| 6b | 91CEA6 | NIN_gv1_yell | 無同鍵 | 91D9A1 | NIN_gv1_Groaning | 無同鍵 |
| 7 | 91CF08 | geko_yell | 無同鍵 | 91DA06 | geko_Groaning | 無同鍵 |
| 8 | 91CF6A | geko_yell | 無同鍵 | 91DA6B | geko_Groaning | 無同鍵 |
| 10 | 91CFCC | nyan_yell | 576 全缺 | 91DAD0 | nyan_Groaning | 571 全缺 |
| 9 | 91D02B | wan_yell | 無同鍵 | 91DB35 | wan_Groaning | 無同鍵 |
| face | 91D4F9 | 動態 | 看 FaceID | 91E04B | 動態 | 看 FaceID |
| A | 91D5B6 | mv1_yell | 32 全中 | 91E14A | mv1_groaning | 35 全中 |
| B | 91D624 | mv2_yell | 33 全中 | 91E1B8 | mv2_groaning | 36 全中 |
| C | 91D67F | gv1_yell | 34 全中 | 91E213 | gv1_groaning | 37 全中 |

**26 點、25 個 C 呼叫起行。** L700619 的 `mv1_groaning` 用 `423B80` 而非 `42FF80`。L700643、700652 的 `mv2_groaning` 和 `gv1_groaning` 共用 L700658，PE 卻各有 `91E1B8` 和 `91E213`。`sound-sites.tsv` 並列本次逐臂和 [原六行法](../asset-loading.md) 的 nearbyKey，沒有改舊表。

## 同一件物品，圖層與聲音不是同一個欄位

自組輸入：驗這些 type 的 BML 分支、列檔內 channel（不含基底），假定 `90D4D0` 新算且值寫到 F+2408，+4793 為 1。末例試兩個組同時符合，並非搭配許可。

| 臉/type | 物品碼 | 檔內值 | 組 | SnYell | SnGroaning |
| --- | --- | --- | --- | --- | --- |
| 27/3 | 2115301 | 1 | 14 | garciamask_yell | garciamask_groaning |
| 28/5 | 2115591 | 1 | 15 | lisacabesa_yell | lisacabesa_groaning |
| 29/5 | 2115651 | 0 | 16 | cocoheadphones_yell | cocoheadphones_groaning |
| 27/3 | 2111671,2212281 | 1,28 | 2 | usb_yell | usb_groaning |
| 27/3 | 2111671,2212281,2115301 | 1,28,1 | 14 | garciamask_yell | garciamask_groaning |

動態拼名：104 個臉各以組 0 試兩個事件，**每個事件** 50 個末清單全中、19 個有鍵全缺、35 個無同鍵。另列三個加字條件，詳 `sound-faces.tsv`。只做名稱代換，不以模型、可選狀態或 CharacterOption 代替 +4793 的測試。

| 事件 | FaceID | 組 | 候選鍵 | 節點與路徑 |
| --- | --- | --- | --- | --- |
| SnYell | 9 | 0 | alice_yell | 67 全中 |
| SnYell | 27 | 0 | garcia_yell | 321 全中 |
| SnYell | 27 | 14 | garciamask_yell | 330 全中 |
| SnYell | 28 | 0 | lisa_yell | 339 全中 |
| SnYell | 28 | 15 | lisacabesa_yell | 348 全中 |
| SnYell | 29 | 0 | coco_yell | 357 全中 |
| SnYell | 29 | 16 | cocoheadphones_yell | 366 全中 |
| SnYell | 35 | 0 | chiyan_yell | 無同鍵 |
| SnYell | 44 | 0 | bigslam_yell | 876,885 全中→全中 |
| SnYell | 121 | 0 | hwayoung_yell | 474 全缺 |
| SnGroaning | 9 | 0 | alice_groaning | 63 全中 |
| SnGroaning | 27 | 0 | garcia_groaning | 316 全中 |
| SnGroaning | 27 | 14 | garciamask_groaning | 325 全中 |
| SnGroaning | 28 | 0 | lisa_groaning | 334 全中 |
| SnGroaning | 28 | 15 | lisacabesa_groaning | 343 全中 |
| SnGroaning | 29 | 0 | coco_groaning | 352 全中 |
| SnGroaning | 29 | 16 | cocoheadphones_groaning | 361 全中 |
| SnGroaning | 35 | 0 | chiyan_groaning | 無同鍵 |
| SnGroaning | 44 | 0 | bigslam_groaning | 872,881 全中→全中 |
| SnGroaning | 121 | 0 | hwayoung_groaning | 470 全缺 |

對照 [CharacterOption 的選值 2](previews.md#b13df0-選項查找)：原名 85 筆 `INGAMESOUND=0` 中每事件全中 50、全缺 5、無同鍵 30；19 筆值為 1 的對應數是 0、14、5。這兩個跳表至預設臂之間未見直接呼叫 `B13DF0`。不能把表裡的 0 當成「不取該角色名」，也沒有排除其他路徑使用該選項。

### 回到單人名單

沿 [出場鍵](appearances.md) 的 202 列，各給兩個事件。假定重新計組、+4793 為 1、名表完整。`sound-cases.tsv` 共 404 次選鍵，這組的末清單皆全中；只是假設觸發事件後可能問哪一鍵，沒有用 SAP 出現次數乘上人物數。

| 來源 | 事件 | face | A | B | C |
| --- | --- | --- | --- | --- | --- |
| E | SnYell | 114 | 33 | 10 | 9 |
| E | SnGroaning | 114 | 33 | 10 | 9 |
| T | SnYell | 0 | 0 | 0 | 1 |
| T | SnGroaning | 0 | 0 | 0 | 1 |
| M | SnYell | 0 | 15 | 6 | 14 |
| M | SnGroaning | 0 | 15 | 6 | 14 |

## 登錄和播放是兩件事

- `55C285–880` 按 sound 節點走訪，內圈 `55C5E0–7BC` 依 file 順序，沒有按 track 排。`55C729` 的載入結果寫到路徑表 +500；至 `55C78A` 把路徑放進暫存清單之間沒有跳躍指令。`55C80E → 561A20` 在 +32 查 album：`5638C0 / 562C00` 逐 byte 比到較短長度，再比長度。相等由 `561ACF` 跨過插入，回傳節點 +40。`55C815 → 561930` 非自身賦值先 `563690` 清空再 `569B10` 逐項接尾。因此若按檔內順序完成登錄，同鍵是**末清單取代前清單**，不是合併或保留先載到的檔。
- `5602AE` 還看另一個開關，再經 `561E00` 查鍵。這 26 點都先推兩個 0；有鍵且非空時 `56038A–3A6` 以取餘結果選步數，再問 +500。`560506/52A` 的播放、音量呼叫在 `560530` 的零值比較**之前**，不能用這個比較證明已成功。`usb_yell` 的 292 指 `usb_yell_01.wav`，611 指 `.mp3`；`usb_groaning` 的 288、607 也如此。兩對散檔都只見 `.wav`（PCM），沒有從未見的 `.mp3` 自動換回 `.wav` 的證據。
- 另外五個讀組號的點不在這兩段：`6974D0` L414362–414437、`93DE10` L715631–715701 各有兩點，另分 14…16 旗，`69814A / 93E88A → 6A9630` 的第二值來自解參照記錄 +36 的指標。`941AC0` L717913–718111 另有 `94230C` 的表，後段有 `_passme`。只比較分流，不把其他事件的播放行為套來。
- `sound-tests.tsv`：兩事件 × 設定 0/1/2 × 組 0…17 × type 0…6 × 查無／GARCIA，共 1,512 例。`codeIf6A9630` 是**若把同兩數另交該函式**的寫值（空為不寫）：2→102，4/5→201/202，6 依上面分法寫 201/202/301，7/8→301，9→501，10→401；不是 `91B7D0` 的中間值。
