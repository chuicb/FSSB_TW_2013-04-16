# 聽到 SnSteal 能證明換手嗎？

[主動抄截](../steal.md) · [掉球與爭搶](../pickup.md) · [移動與碰撞](../movement.md) · [能力與技能](../gameplay.md)

## D.v25 的七個聲音名

不能。沿 [SnBounce](step-bounce.md) 的同一個 `91B7D0`，D+7008 要零、事件類別要符。只限 21 和 22；`SnCatch` 另有組 7 特例，這裡不走。旗指 **D+6896**，來自 [J+20](steal-history.md)。

| 事件 | 比名用字串 | 55F230 呼址 | 要旗 | 鍵 | 檔 | 資料 bytes |
| --- | --- | --- | --- | --- | --- | --- |
| SnTouch | 91BCB0 | 91BD0C | 1 | 23 | sound/touch_01.wav | 14510 |
| SnCatch | 91BD11 | 91BDF4 | 1 | 8 | sound/catch_01.wav | 6108 |
| SnSkid | 91C612 | 91C66E | 0 | 22 | sound/skid_01.wav | 10180 |
| SnLanding | 91C678 | 91C6D4 | 0 | 12 | sound/landing_01.wav | 10180 |
| SnSteal | 91C6DE | 91C73A | 0 | 28 | sound/steal_01.wav | 15262 |
| SnJump | 91C7AA | 91C806 | 0 | 30 | sound/jump_01.wav | 61568 |
| SnHoldback | 91C8DC | 91C938 | 0 | 33 | sound/holdback_01.wav | 37262 |

重用 [54 鍵載入表](pick-render.md) 的實際讀值，七個路徑皆有散檔。呼 `55F230(鍵,0)` 後仍要物件 +560 開，才從 +484 取 handle 交 `AIL_quick_play(handle,1)`；不把有檔當成一定播出。

## 假定標記都收到，未中不重選

用 M 段，不跨演員排序。`steal-listen` 也列 F 和假設旗值相反的對照。

| 號、值 | 自己 | 旗 | 聲音鍵（檔序） | 對方 | 對方聲音鍵 |
| --- | --- | --- | --- | --- | --- |
| 1、0 | 21:2 | 0 | 28 | — | — |
| 1、1 | 21:1 | 1 | 28,8,23 | 22:1 | 33,22 |
| 1、3 | 21:1 | 0 | 28 | 22:1 | 33,22 |
| 3、1 | 21:3 | 1 | — | 22:2 | — |
| 6、1 | 21:6 | 1 | 28,8,23 | 22:1 | 33,22 |
| 9、5 | 21:9 | 0 | 22 | 22:3 | 33,30,12 |

21:1、2、6 的 `SnSteal` 都不必有旗；`SnCatch` 和 `SnTouch` 則都要，與 [StealIn](steal-event.md) 的授球判斷完全不同。號 9 的段含 `SnTouch`，但值 5…7 寫的旗為零。反過來，21:3 即使授球，這段也沒有一個 Sn 標記。
