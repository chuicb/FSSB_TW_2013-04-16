# 「Alleyoop」是動作通知、兩支 WAV，還是一個 album？

[空中接力](../alley.md) · [傳接球](../passing.md) · [搶板](../rebound.md) · [投籃與助攻](../assist.md) · [量表](../gauge.md) · [工具](../../tools/audit/alley_sound.py)

## 1. C 的 Alleyoop 不帶 Sn

C.v25 在[接力窗](alley-window.md)讀 +1772，**不是**按檔名出聲。`5201D1` 在 [24 的 PassOut](alley-lob.md) 就已交 `49B2A0(6,20,0)`；`4E47B8` 是另一個呼點，還要到期命中、未給 19、[判號過關](alley-score.md)。

## 2. D.v25 的 SnAlleyoop 直接查鍵

只取 D+7008 零、類相合、走到 `91C34F`。`91C386` 抽整數，偶 `91C3C0` 問 **36**，奇 `91C3EC` 問 **37**。查 [pick-handles](pick-render.md) 兩筆 `sound/cv_alleyoop_01.wav`、`_02.wav`（PCM、單聲道、44100 Hz）。`55F230` 的第二值 0，開關過才在 +484 取 handle、`55F283` 交播放參數 1。

表為**精確事件名**十處，格數用段長乘比率顯示到三位有效數；PassOut 僅對照同一份檔案，不表示 D 和 C 同步。清單前綴按[名字對照](alley-catalog.md)。

| 段 | 名 | 選號 | PassOut | SnAlleyoop |
| --- | --- | --- | --- | --- |
| sap/c_common_3.sap#104 | B_RUN_ALLEYOOP_PASS_1 | M9:59,M9:63,M24:1 | 4 | 5 |
| sap/c_common_3.sap#139 | B_RUN_DRIVEIN_HOOKUP_RIGHT_1 | M9:61 | 27 | 28 |
| sap/c_common_3.sap#140 | B_RUN_DRIVEIN_HOOKUP_RIGHT_1-1 | — | 21 | 22 |
| sap/c_common_3.sap#149 | B_STAND_ALLEYOOP_PASS_1 | M9:60,M9:64 | 4 | 5 |
| sap/c_common_3.sap#210 | B_STAND_LAYUP_HOOKUP_1 | M9:62 | 27 | 20 |
| sap_f/c_female_1.sap#0 | -B_RUN_DRIVEIN_HOOKUP_RIGHT_1 | — | 20 | 21 |
| sap_f/c_female_1.sap#104 | B_RUN_ALLEYOOP_PASS_1 | F9:59,F9:63,F24:1 | 4 | 5 |
| sap_f/c_female_1.sap#138 | B_RUN_DRIVEIN_HOOKUP_RIGHT_1 | F9:61 | 27 | 28 |
| sap_f/c_female_1.sap#147 | B_STAND_ALLEYOOP_PASS_1 | F9:60,F9:64 | 4 | 5 |
| sap_f/c_female_1.sap#207 | B_STAND_LAYUP_HOOKUP_1 | F9:62 | 26 | 28 |

有兩處 HOOKUP 旁名。24:1 與 9:59/63 同名，但本輪 K1 的 **24:7、8 都沒有這聲**，9:92 也沒有。

## 3. L+76 的 6 要先到 Render

在[佇列](gauge-sound.md)取到這筆，`11B6C74` 非零略過 Render 仍移出。否則給 Render 1.v1=`5E2520`。K=1 分到 `5E4D40`，還要 `561450` 回零；其他 K 取 `5E40B0`，**沒有這次忙碌檢查**。下表是抵達 `560270` 的情形，15 另列對照。

| K | 值 | 呼點 | C 行 | album | 節點 | 有檔／引用 | 缺序 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 14 | 5E466D | 334319 | cv_point | 25 | 8/8 | — |
| 2 | 15 | 5E46C8 | 334330 | cv_goodpoint | 26 | 5/5 | — |
| 2 | 17 | 5E477E | 334352 | cv_nogoal | 29 | 5/5 | — |
| 2 | 19 | 5E4834 | 334374 | cv_assist | 31 | 4/4 | — |
| 2 | 20 | 5E488F | 334385 | cv_alleyoop | 27 | 4/5 | 0 |
| 1 | 14 | 5E5329 | 334903 | st_cv_point | 838 | 12/12 | — |
| 1 | 15 | 5E5384 | 334914 | st_cv_goodpoint | 839 | 12/12 | — |
| 1 | 17 | 5E54F3 | 334962 | st_cv_nogoal | 842 | 9/9 | — |
| 1 | 19 | 5E55A9 | 334984 | st_cv_assist | 845 | 10/10 | — |
| 1 | 20 | 5E5604 | 334995 | st_cv_alleyoop | 840 | 5/7 | 4,5 |

* `cv_alleyoop` 五筆全是 `cv_goodpoint_*.wav`，缺序 0 的 `07`。名稱接近 `cv_goodpoint` 卻**沒有同一路徑**。`st_cv_alleyoop` 七筆全是 `st_cv_goodpoint_*.mp3`，缺序 4、5 的 `7`、`10`。找到的五筆 **全與 15 共用路徑**。
* 這兩個 album 都沒有前段的兩支 WAV。`alley-albums` 以 [sound/sound.bml](audio.md) 的字面檔名、小寫查包，序自零起，不補檔、不代入亂數，也不把查到檔案當成真的播出。

## 灌籃那一聲另看 J+32

選中的 51 段另有 17 個 `SnDunk`，其中 18:22…27 的 M、F 各一段。這十二段按最近整幀看，`ShootOut` 下一幀是 `SnDunk`，再下一幀是 `SnParrr`。`alley-dunk` 以組 18 為例：`49DE53` 的 J+20 是 +1748，`49DE65` 的 **J+32 是 B+1360**。D 抄 64 B 後分別在 +6896、+6908。`922938` 先播再查 +6896。[D 的 ShootOut](board-render.md) 在 18 用 +6896 擋，以下卻不看它。

1. `91BE9A` 偶先 11、奇先 26。`91BF36` 讀 **D+6908 有號 >0** 再問 14，否則 27、15。`SnParrr` 本身又在 `91C452` 問一次 15。這是呼點，不把重複鍵折成一筆。
2. 到 `9283C0` 的字串：正值另抽，偶 `R_S_DUNK_S_1`、奇 `R_S_DUNK_S_2`；非正 `R_S_DUNK_FAILED`。D+12 正取 `581680`，否則 `5816A0`。只追到入口；正值先問 `57F3B0`，首次有 V 才再問，兩次都有才帶 `FSB_eff_02` 到 `91C00A`。兩個空指標分支都跳 `91C012`，仍問鍵 14。
3. 所以[等五灌再擋](alley-follow.md)若保留該 J 到 D 的通知，即使第四值 0 擋離手，本機事前寫好的 B+1360 仍可讓 D 走正值支。別台回 0 時要看自己的舊值，不能假定也已抄了第八值。**音效不證已授球、離手或計分**。
