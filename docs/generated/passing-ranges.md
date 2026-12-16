# 傳球長度、能力門檻與 12／18 兩個等號

[傳接球](../passing.md) · [開場與復位](../opening.md) · [能力與技能](../gameplay.md) · [場上訊息](../peer.md)

## 角色 +1492 到底指哪裡？

`Game.v1 A0C6D0` L814041 以 L+140 呼 `47E030 → 47E0B0`。`Game.v13 A0B870` 在 `A0BF54` 把同一位移的**地址**給 P+40 所指角色 v59。`483EA3` 存在 C+1492。下列位移相對這個地址，不是相對 C。

`47E113 / 47E134` 指向 script、LogicEdit.bml，讀者另傳 `11B67F0==1`。比對 `script.pak` 的 `logicedit.bml`，不假定包內版本必定生效。以下要求每個 UTF-16 路徑在該檔各命中一次；`58DFC0 → 58E060` 有字串轉數值，i 欄另有 `47E910`。

| 偏移 | root 下路徑 | 包內值 | 型 | XPath VA | 寫入 |
| --- | --- | --- | --- | --- | --- |
| 0 | move/velocity | 4 | f | 47E1BB | 47E299 |
| 4 | move/turn_keytime | 0.4 | f | 47E2A1 | 47E37F |
| 8 | move/angular_velocity_brun | 1.2 | f | 47E388 | 47E48A |
| 12 | move/angular_velocity_nrun | 0.8 | f | 47E496 | 47E5A7 |
| 16 | move/angular_velocity_bstop | 0.648 | f | 47E5B3 | 47E6CA |
| 20 | move/angular_velocity_nstop | 0.324 | f | 47E6D6 | 47E7ED |
| 24 | pass/pass_angle | 45 | i | 47E7F9 | 47E91B |
| 28 | pass/pass_length | 4 | f | 47E927 | 47EA3E |
| 32 | pass/pass_velocity | 2e+01 | f | 47EA4A | 47EB61 |

`pass_length` 讓兩倍長度 **2ℓ=8**。`pass_velocity` 節點為 20，並不是下文按 P+64 算的分母。`483F7B…87` 還以 +16 除 2π 得 C+1656 初值，會在[部分傳球延後量](passing-short.md)出現。

## 量的是 XZ，分支是嚴格比較

`53A510` L244628–244636 是前向量減後向量，第二軸清零，量長寫到最後參數，再正規化。`53A560` 同樣清零，儘管 C 寫 void，長度留在 x87。此表是 `4CD8B0` 的 **d**，不是後面 `53B2E0` 再查的 **D**。

t 僅 K=1 時使用，`4B28C0(p)` 約為 `max(8.2,11.5 − (100−p)×0.05)`，p 從 P+64 整數轉 float。`passing-routes.tsv` 包含 `4B14C0` 的 0/1 臂，以下只列[指定傳球的 2、3、7](passing-skills.md)。

| K | 有限值 | 目標 | 3/7 呼叫 | 2 呼叫 |
| --- | --- | --- | --- | --- |
| 1 | 2ℓ&lt;d&lt;t | 4AEA80 | 4CDEEE | 4CE05D |
| 1 | d≥t | 4A9EF0 | 4CDF14 | 4CE083 |
| 1 | 餘 | 4A6430 | 4CDF26 | 4CE095 |
| 非 1 | 2ℓ&lt;d&lt;12 | 4AEA80 | 4CDF65 | 4CE0D4 |
| 非 1 | 12&lt;d&lt;18 | 4AC950 | 4CDF97 | 4CE106 |
| 非 1 | d>18 | 4A9EF0 | 4CDFB9 | 4CE128 |
| 非 1 | 餘 | 4A6430 | 4CDFCB | 4CE13A |

p=50，x 兩側取相鄰的 binary32，並非任意加減小數。K≠1 的 12、18 **都回到 `4A6430`**；K=1 恰 t 走 `4A9EF0`。

| K | 切點 | x | 前一值 | 恰 x | 後一值 |
| --- | --- | --- | --- | --- | --- |
| 1 | 2ℓ | 8 | 4A6430 | 4A6430 | 4AEA80 |
| 1 | t | 9 | 4AEA80 | 4A9EF0 | 4A9EF0 |
| 2 | 2ℓ | 8 | 4A6430 | 4A6430 | 4AEA80 |
| 2 | 12 | 12 | 4AEA80 | 4A6430 | 4AC950 |
| 2 | 18 | 18 | 4AC950 | 4A6430 | 4A9EF0 |
