# 三張 BML 和程式另外配的三片

[量表與加分](../gauge.md) · [投籃與助攻](../assist.md) · [移動](../movement.md) · [比分](../court.md) · [工具](../../tools/audit/gauge_atlas.py)

## 從 PE 回到包內

Game / GamePlayGround / GamePractice 共用畫面 G.v65 `688A30`。**A4 非零**才載入。`688B1C` 是 `ui_gaugesystem.bml`，兩組 `ui_gaugescore_*.bml` 另在 `688E75/688F20`。核對全部 C3B7F0 / C4A190 查名、格式字串展開、欄位寫入與三張 [BML](ui-assets.md) 的 21+8+8 個 id。三個圓底在 BML，沒有硬配查名 VA。

包 `ui_game`。矩形是左、上、寬、高；目標是檔中座標，不保證螢幕像素。`gauge-bind` 有物件、byte 位移及每次查名，`gauge-layout` 保留每個目標。

| G+ | 組 | 目標或來源 |
| --- | --- | --- |
| 792…800 | 三條 vertical | (405/477/549,695) 69²；bar，background render=false |
| 804 | 提示 | (392,682) 65×47；0 是 null.png 零矩形 |
| 808…816 | 三個說明 | (420/492/564,718) 42×24 |
| 820…828 | 滿格 | (406/478/550,696) 67² |
| 832 | active_user | x=760，y=100…253 每 17 一列，共十框 |
| 836…860 | 倒數底、六片 | 688D87 的 %d 從 1 到 6 |
| 864/868 | home/away 容器 | 各查兩底圖算寬；用檔中值是 414+48−330=132、616+79−562=133 |
| 872…916 | 每對 home 在前 | score / blink / plus_mark / point / type / guage_value |

## 不從字串猜加或乘

來源 `./ui_game/ingameNewMode.png` → `ingamenewmode.png`，256²。固定原包 SHA-256，**字形人工讀圖**，非零 alpha 數從 PNG 逐片計。`null.png` 不計，非零也不代表實際有畫。

| id | 索引 | 來源 | 目標 | 非零 | 讀圖 |
| --- | --- | --- | --- | --- | --- |
| vartexture_gaugebuf_desc_1 | 0 | 194 0 42 24 | 420 718 42 24 | 370 | +1pt |
| vartexture_gaugebuf_desc_1 | 1 | 194 24 42 24 | 420 718 42 24 | 400 | ×2pt |
| vartexture_gaugebuf_desc_1 | 2 | 194 48 42 24 | 420 718 42 24 | 607 | +2pt 1min |
| vartexture_gaugebuf_desc_1 | 3 | 194 72 42 24 | 420 718 42 24 | 438 | Fever |
| vartexture_notify_spacebar | 0 | 0 0 0 0 | 392 682 65 47 | — | null |
| vartexture_notify_spacebar | 1 | 124 180 65 47 | 392 682 65 47 | 1365 | SPACE BAR |
| vartexture_notify_spacebar | 2 | 190 180 65 47 | 392 682 65 47 | 1321 | SPACE BAR |
| vartexture_gauge_type_home | 0 | 132 0 14 12 | 363 24 14 12 | 79 | + |
| vartexture_gauge_type_home | 1 | 118 0 14 12 | 363 24 14 12 | 97 | × |
| sprite_nametag_gaugegrade | 0 | 0 180 14 14 | -15 -1 14 14 | 195 | 1 |
| sprite_nametag_gaugegrade | 1 | 15 180 14 14 | -15 -1 14 14 | 195 | 2 |
| sprite_nametag_gaugegrade | 2 | 30 180 14 14 | -15 -1 14 14 | 195 | 3 |

type 在 BML **先右再左**：0 是加、1 才是乘。小字 point 和原拼 `guage_value` 都是 0…3。score 與 blink 兩排 0…6，另有一對加號；[加分圖](gauge-hud.md)沒有靠字形計分。

`ABF220` 另配名牌，不在三張檔案。`ABF575` 配 3，`ABF662/ABF73D/ABF818` 加三片，物件 +16。建構先給 0 0 14 14，掛到 +4 後 `ABFB56` 另交 −15 −1 14 14，表列後者。見[名牌條件](gauge-tags.md)。`C407F0` 檢查有圖且索引 ≥0 並小於 `C409F0` 所取 +232，才走改圖。三片取 0…2，不是拿報格值當圖號。
