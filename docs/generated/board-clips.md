# 同一個 18:16，查到 TipIn 卻播出 BallIn

[投失搶板](../rebound.md) · [上一球](../jumper.md) · [掉球與撿球](../pickup.md) · [出手與場上動作](../court.md)

## 44 個直選名，78 個段

`43E550` 三組分別減 1、1、9 查 14、7、23 個跳點。依[M、F 各自掛組順序](passing-playback.md)查所有精確同名；不是看技能預覽。`board-motion` 包括兩表皆缺的 LOW 等號碼；缺段不由缺鍵推時間。表中列 16 全部、另兩組節選；數字是同組各檔從零數的 index，完整鍵帶 source。

| 組:號 | 動作名 | M 順序 | F 順序 | 末段欄名（M／F） |
| --- | --- | --- | --- | --- |
| 16:1 | N_REBOUND_FRONT_HIGH | 320 | 327 | TipIn／TipIn |
| 16:2 | N_REBOUND_FRONT_LOW | — | — | — |
| 16:3 | N_REBOUND_BACK_HIGH | 318 | 325 | TipIn／TipIn |
| 16:4 | N_REBOUND_BACK_LOW | — | — | — |
| 16:5 | N_REBOUND_LEFT_HIGH | 322 | 329 | TipIn／TipIn |
| 16:6 | N_REBOUND_LEFT_LOW | — | — | — |
| 16:7 | N_REBOUND_RIGHT_HIGH | 324 | 331 | TipIn／TipIn |
| 16:8 | N_REBOUND_RIGHT_LOW | — | — | — |
| 16:9 | N_REBOUND_FRONT_HIGH_2 | 321 | 328 | TipIn／TipIn |
| 16:10 | N_REBOUND_BACK_HIGH_2 | 319 | 326 | TipIn／TipIn |
| 16:11 | N_REBOUND_LEFT_HIGH_2 | 323 | 330 | TipIn／TipIn |
| 16:12 | N_REBOUND_RIGHT_HIGH_2 | 325 | 332 | TipIn／TipIn |
| 16:13 | N_JUMP_LOSEBALL_1 | 137,23 | 262,23 | TipIn／TipIn |
| 16:14 | N_JUMP_LOSEBALL_2 | 138,24 | 261,24 | TipIn／TipIn |
| 17:1 | N_STAND_TIPOUT_FRONT_1 | 408 | 409 | TipIn,TipOut／TipIn,TipOut |
| 17:5 | N_STAND_TIPOUT_FRONT_2 | 28 | 28 | TipIn,TipOut／TipIn,TipOut |
| 17:6 | N_STAND_JUMPBALL_FRONT_1 | 43 | 38 | TipIn,TipOut／TipIn,TipOut |
| 18:9 | B_TIPIN_FRONT_1 | 253 | 256 | BallIn,ShootOut／BallIn,ShootOut |
| 18:13 | N_STAND_TAPDUNK_1 | 407 | 408 | BallIn,ShootOut／BallIn,ShootOut |
| 18:14 | N_RUN_TAPDUNK_1 | 368,95 | 371,98 | BallIn,ShootOut／BallIn,ShootOut |
| 18:16 | B_TIPIN_FRONT_2 | 125,21 | 249,21 | BallIn,ShootOut／BallIn,ShootOut |
| 18:17 | B_TIPIN_FRONT_3 | 126,22 | 250,22 | BallIn,ShootOut／BallIn,ShootOut |
| 18:18 | B_TIPIN_FRONT_4 | 36 | 35 | BallIn,ShootOut／BallIn,ShootOut |
| 18:22 | B_RUN_ALLEYOOP_DUNK_1 | 59 | 49 | BallIn,ShootOut／BallIn,ShootOut |

## 先問首段，另交末段

* 限一個符合的組、零延後。`B3B450` 問首段的第一筆同鍵；`534CF0` 即使沒問到也會加 .1f。`board-choice` 把四種查詢**假設各做一次**，不表示有四個呼叫點。`B40680` 交末段，和 [B3B080 取骨軌](board-shape.md) 不一定同一份。
* `16:13/14` 在 sap2 和 sap3 都有。普通[方向分支](board-style.md)不選它們。`18:16/17` 兩表及 `18:14` 的 F，首段是 TipIn、末段是 BallIn。末段 **18 全有 BallIn**；在邏輯角色，[TipIn 不給組 18 授球](board-touch.md)。
* `board-events` 依檔序保留 raw 與第一個比例 byte 的位移。`board-notices`、`board-ticks` 對每個實檔段單獨跑[一次槽](passing-notices.md)，不循環、倍率 1、零偏移，有等組舊段用 .1f，否則無過渡。每欄記首次通知，步數從交付後第一次推進起。是時窗對照，不假設每個 17／18 都這樣交付。
* [16:1 的查詢](board-predict.md)M #320 第 3 格，F #327 第 4 格。改選 F 的 5、7 或 9…12，實播 TipIn 是第 3 格。即使用同份清單，預測也不能直接改成這一格。
