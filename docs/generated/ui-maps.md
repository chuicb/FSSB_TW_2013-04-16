# 房間縮圖與場景包：同索引，兩個來源

[程式路徑與限制](../ui.md) · [原始表列](catalog.md) · [場景包內模型](stage-models.md) · [主線路由](primary-receive.md)

左側依 `StageIndex` 查 `StageName / StagePakNum`；右側依 `./stage` 的**文件順序**取 `./pakname`。表列輸入相同時的兩個候選，不等於實際發生過同一場比賽。
DOM 序號從 0 起，`type` 只列出核對，未拿來排序。PNG 是左包同名圖，NSF 是右包 `stage.nsf`，均列 SHA-256 前 12 碼。NoFlash 欄只看右包 `stage_noflash.nsf` 是否在。

## `ui_map/mapinfo.bml`

| 序號 | type | 輸入 | 文字表名稱 | 圖包 | PNG | 場景包 | NSF | NoFlash | 包鍵 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1 | 1 | 高架道路球場 | stage01 | ba2dcdbf3169 | stage01 | 3298ef13a63f | – | 相同 |
| 1 | 2 | 2 | 大操場 | stage53 | e156da8dabff | stage53 | a0f9ce3c218b | – | 相同 |
| 2 | 3 | 3 | 工業區球場 | stage03 | e32d7339eb73 | stage03 | 07fb21300b87 | – | 相同 |
| 3 | 4 | 4 | 鐵路 | stage04 | 9d38aae0d75c | stage04 | 8f09a0570f9f | – | 相同 |
| 4 | 5 | 5 | 黃金海岸球場 | stage54 | 9e7d2867364c | stage54 | d0bf0cc42586 | – | 相同 |
| 5 | 6 | 6 | 游泳池 | stage06 | fd245437df89 | stage06 | 7533929fc03f | – | 相同 |
| 6 | 7 | 7 | 灰色地帶 | stage10 | d8a48e6fefb7 | stage10 | 0ca5a50b6eb8 | – | 相同 |
| 7 | 8 | 8 | 長城腳下 | stage21 | 9a74f91701a3 | stage21 | 281f6aeb479f | – | 相同 |
| 8 | 9 | 9 | 台北夜場 | stage52 | 7cd0276fe7b0 | stage51 | 4fd17d453d9e | – | 不同 |
| 9 | 10 | 10 | 凱達格蘭大道 | stage15 | e31e15c3abad | stage15 | fc935250442f | – | 相同 |
| 10 | 11 | 11 | 漁人碼頭 | stage12 | 177416efb64d | stage12 | b0e64166c068 | – | 相同 |
| 11 | 12 | 12 | 行天宮 | stage13 | edd0a093e3bc | stage13 | 657c98f89376 | – | 相同 |
| 12 | 13 | 13 | 維多利亞港 | stage14 | 38ae84d0a36d | stage14 | ce5e454ee91c | – | 相同 |
| 13 | 14 | 14 | 台北夜間球場 | stage49 | 3e22be28e51b | stage49 | 2523421f4a7b | – | 相同 |
| 14 | 15 | 15 | 橫濱球場 | stage07 | 439a771e159c | stage07 | a8daf1560c30 | – | 相同 |
| 15 | 16 | 16 | 南大門球場 | stage44 | c21d2fb383ae | stage44 | 3bff98538de5 | – | 相同 |
| 16 | 17 | 17 | 美國街頭球場 | stage51 | 3bf2fb719f9d | stage52 | 02d3fcfdda4b | – | 不同 |
| 17 | 18 | 18 | 皇家花園球場 | stage45 | be57af16f643 | stage45 | 332e2f57cc24 | – | 相同 |
| 18 | 19 | 19 | 夜間大操場 | stage56 | 91189c88a739 | stage56 | 1f7926f57055 | – | 相同 |
| 19 | 20 | 20 | Showtime Live Hall | stage57 | 9f48afc8b4a7 | stage57 | d6f84616fc29 | ✓ | 相同 |

## `ui_map/vslobbymapinfo.bml`

| 序號 | type | 輸入 | 文字表名稱 | 圖包 | PNG | 場景包 | NSF | NoFlash | 包鍵 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 100 | 100 | – | – | – | stage100 | e38de0d37b65 | – | 表外 |

## 選取呼叫

Room v10 兩鍵分別傳 −1、+1 給 `82DAF0`（主線 6040）。v43 的 6041 分支呼叫 `81BAC0`，非零首值寫 `+4756`；`text_map` 查到才有取名與換圖路徑。這不是已證實的一問一答。
以下另由 PE 核對同一區域變數：一臂由 DOM 文字組鍵，另一臂用後備字面鍵，再作為 +56 或 +52 的第一個實參。所列 +56 呼叫後綴均為空，第二參數非零選 NoFlash。`5A1550` 是另一路天空選擇。
若選到的 stage 節點為空，這些分支另給包鍵。**不**表示缺包、缺 NSF、缺 `pakname` 或 DOM 失敗會走同一後備路徑。`A13610` 不在三個 v6 入口中，未證實啟用。

| 入口 | 函式 | ui_map 檔名 | 47F630 call | 序號 | 取 pakname 行 | 空節點 | +56 call / 第二參數 | +52 call | 5A1550 call |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Game v6 | A11CB0 | mapinfo.bml | A122D7 | 輸入 − 1 | 816646 | stage57 | A12615 / 1, A1266A / 0 | A1270C | A12723 |
| GamePractice v6 | 9883B0 | mapinfo.bml | 9887CE | 輸入 − 1 | 750312 | stage02 | 988AD4 / 1, 988B29 / 0 | 988BCB | 988BED |
| GamePlayGround v6 | 97CEB0 | mapinfo.bml | 97D2EF | 輸入 − 1 | 745719 | stage02 | 97D575 / 1, 97D5CA / 0 | – | 97D5DD |
| 另一路徑 | A13610 | mapinfo.bml | A13886 | 輸入 − 1 | 817217 | stage02 | A13A66 / 0 | – | A13A7E |
| VS | A5D770 | vslobbymapinfo.bml | A5D9D0 | 輸入 − 100 | 848567 | stage02 | A5DC54 / 0 | A5DD0A | A5DD95 |

初始圖 `ui_map/stage20.png` 與 `stage09/stage09.png` 位元組相同（SHA-256 `1d655eca96daf1e9e49eec21705a51a8c13a1c1d94c9775006d3981a3d4d5da8`）。圖檔名、圖像內容與索引 20 的 `stage57` 是三個不同線索。
上述 NSF 只驗存在與預設檔內容。`CGControlSys` 虛表 `1083ABC` 的 +56 為 `B79090`，+52 為 `B7A690`，不能對兩條分支都假設載入 `stage.nsf`。
後者用第一個鍵的文字再接 `.nsf`，第二個鍵另作包候選。按這兩份表的 21 個不同 `pakname` 組 `stageXX.nsf`（含 `stage100.nsf`），全部 PAK 都沒找到這些檔名。未推定該分支有被選中。
