# 碰框也能進球，FAILED 不是投失判決

[被抄時的投籃](../jumper.md) · [上一步](../steal.md) · [出手與得分](../court.md) · [軌跡庫](solutions.md)

## `914780` 只比三個名字

沿[取段窗](jumper-edges.md)的 .125 例，**每解跑一遍**。末兩欄數 `55F230(鍵,0)` 的候選呼叫。ΔV 跟解的末速度有關，方向改變時可換鍵；不是拿球高選。`jumper-sounds` 連到[同一批固定鍵](pick-render.md)的實檔。仍有[聲音開關](pick-ground.md)，未執行播放。

| 字串 | ΔV 長 | 鍵 | 呼叫 | 路徑 | 資料 B | 原側 | 反側 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CollBoard | >8 | 0 | 91503C | sound/backboard_01.wav | 10176 | 36 | 28 |
| CollBoard | ≤8 | 1 | 915068 | sound/backboard_02.wav | 16000 | 177 | 185 |
| GoalIn | 任 | 14 | 9150E4 | sound/net_01.wav | 15100 | 130 | 130 |
| CollRim | >8 | 17 | 914F6E | sound/rim_01.wav | 8898 | 228 | 227 |
| CollRim | ≤8 | 18 | 914F9A | sound/rim_02.wav | 16738 | 303 | 304 |

* `DunkGoalIn`、`DunkNoGoal`、未寫（這批是單段 air）都不命中三次比較。`CollBoard` 可以給 **0**，不是空白；它不走下面兩支 `9283C0`。
* `jumper-cues` 合併單窗，不反 X，事件順序不變。28 success 1 第 14 次可連問板、框、網三個鍵；即使中途見 FAILED 仍有 GoalIn。

## 哪個籃框，哪個字面鍵？

1. `CollRim` 先取 `R_S_SHOT_FAILED`，`GoalIn` 先給聲音 14，再看 `9150E9` 的一次 `AEAA00()%4`，0…3 各給 `R_S_SHOT_S_FRONT / LEFT / RIGHT / BACK`（同前綴）。是另一次抽值，不是 [540830](jumper-pool.md) 或 [4C8F20](jumper-draw.md)。
2. `jumper-sign` 的 oldX 是當下 V+12，**還沒**到這輪 `9154DF` 以下換位。嚴格正用 `581680` 取 M+180，含零的另側用 `5816A0` 取 M+184；同一窗這裡未見按段末 x 改側。表設各次讀值穩定。
3. C L705417 看似只交 0；PE `928407…928422` 確實另壓傳入值與 +1832，呼 v11。五個名稱另可對[場地包的 rim.sap](stage-models.md)。這些都不是把分加到 [H+208/212](jumper-score.md) 的位置。
