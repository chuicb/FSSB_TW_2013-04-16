# 23 的十個號：相同比例不表示通知鍵相同

[掉球與爭搶](../pickup.md) · [移動與碰撞](../movement.md) · [球狀態](ball-states.md) · [發球與復位](restarts.md)

## 一個組表，三個 v11 呼叫點

[49BCC0](pick-history.md) 先到 `534ED0`。`534F58` 組減一，查 `539EDC → 539E94`；組 23 在 `53585D` 從號 byte 減一，0…9 查 `539F44 → 539F38`。超出這個範圍走 `535FFB`，不能讀成也呼叫了播放。

| 號 | 選名 | 43E550 呼叫 | C.v11 | 段名 |
| --- | --- | --- | --- | --- |
| 1 | 43F84F | 5358A9 | 535933 | N_RUN_LOSEBALL_1 |
| 2 | 43F861 | 5358A9 | 535933 | N_STAND_LOSEBALL_HIGH_1 |
| 3 | 43F870 | 5358A9 | 535933 | N_RUN_LOSEBALL_HIGH_1 |
| 4 | 43F87F | 535976 | 535C81 | N_DIVECATCH_DIVE_1 |
| 5 | 43F88E | 535976 | 535C81 | N_DIVECATCH_DIVE_2 |
| 6 | 43F89D | 535976 | 535C81 | N_DIVECATCH_DIVE_3 |
| 7 | 43F8AC | 5358A9 | 535933 | N_RUN_LOSEBALL_3 |
| 8 | 43F8BB | 5358A9 | 535933 | N_RUN_LOSEBALL_2 |
| 9 | 43F8CA | 535CC4 | 535FCF | N_DIVECATCH_DIVE_PASS_2 |
| 10 | 43F8D9 | 5358A9 | 535933 | N_DIVECATCH_DIVE_PASS_FAIL_2 |

三支都以當前組、號、0 選名，以 `(0, C+1536, 名鍵, 1, .1f, 0, 0, 0)` 交 `C.v11 = B40680`。`922650` 用 D 的欄位也查同一選名表。**5、6 不是 4 的播放別名**；[另查 4 的 CatchIn](pick-sample.md) 是另一件事。這裡只從選名表列全域；[普通](pick-normal.md)和[撲球](pick-dive.md)所列的呼叫裡沒有號 8。

## 將 M 和 F 分開代入

依 [SAP 名單](timelines.md) 比完整段名，這 20 組各得一段，rate 都是 30。M、F 是兩份名單，**不是**欄位 I+4740 的 F；不假定實際載入。索引從 0 起，位置是幀數乘事件比例，近似顯示，不為了本表更改比例或排序。

| 號 | 表 | SAP#段 | 幀數 | 按原順序：事件／約幀位 |
| --- | --- | --- | --- | --- |
| 1 | M | sap/c_common_3.sap#346 | 23 | BallIn／1、SnLanding／5 |
| 1 | F | sap_f/c_female_1.sap#351 | 23 | BallIn／1、SnLanding／5 |
| 2 | M | sap/c_common_3.sap#388 | 8 | SnCatch／5、BallIn／5 |
| 2 | F | sap_f/c_female_1.sap#391 | 8 | SnCatch／6、BallIn／6 |
| 3 | M | sap/c_common_3.sap#349 | 21 | SnCatch／1、BallIn／1 |
| 3 | F | sap_f/c_female_1.sap#353 | 21 | BallIn／1、SnCatch／1 |
| 4 | M | sap/c_common_3.sap#294 | 46 | SnDiving／1、BallIn／6、SnCatch／8 |
| 4 | F | sap_f/c_female_1.sap#301 | 46 | SnDiving／1.27778、CatchIn／6、SnCatch／8 |
| 5 | M | sap/c_common_3.sap#295 | 40 | SnDiving／1、BallIn／6、SnCatch／9、SnCol02／12 |
| 5 | F | sap_f/c_female_1.sap#302 | 40 | SnDiving／1、BallIn／6、SnCatch／8、SnCol02／12 |
| 6 | M | sap/c_common_3.sap#296 | 43 | SnDiving／1、BallIn／6、SnBounce／12、SnCol02／15、SnCatch／30 |
| 6 | F | sap_f/c_female_1.sap#303 | 43 | SnDiving／1、BallIn／6、SnBounce／12、SnCol02／14、SnCatch／29 |
| 7 | M | sap/c_common_3.sap#348 | 19 | BallIn／1 |
| 7 | F | sap_f/c_female_1.sap#352 | 19 | BallIn／1 |
| 8 | M | sap/c_common_3.sap#347 | 35 | BallIn／1 |
| 8 | F | sap_f7/c_female_1.sap#97 | 35 | 無 |
| 9 | M | sap8/c_common_3.sap#24 | 16 | SnDiving／1、BallIn／6、SnCatch／9、SnCol02／12 |
| 9 | F | sap_f8/c_female_1.sap#31 | 16 | SnDiving／1、BallIn／6、SnCatch／9、SnCol02／12 |
| 10 | M | sap8/c_common_3.sap#25 | 40 | SnDiving／1 |
| 10 | F | sap_f8/c_female_1.sap#30 | 40 | SnDiving／1 |

* 4 的 M 是 `BallIn`，F 是 `CatchIn`；`SnDiving` 的位置也不同。5、6、9 的 M、F 都只有前一種 In。8 的 F 沒有列出的事件；10 只有 `SnDiving`。**都不能用有無 In 反推旗**。
* 3 的兩件事位置約相同，兩表順序相反。`pick-atoms` 保留比例原四位元組與段內順序，offset 是 SAP 內比例開頭。`AnimEnd` 不靠這些列，另看[進度門檻](pick-notices.md)。
