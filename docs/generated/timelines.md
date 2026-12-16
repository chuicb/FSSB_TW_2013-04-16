# SAP 來源、片段時長與事件查詢

[判讀](../gameplay.md) · [動作碼](motions.md) · [預覽與角色](previews.md) · [事件與來源](timelines.md)

逐檔重讀 310 份 SAMF，4,630 段、2,258 種原名，1,421 段有事件。記憶體物件 `+8` 的 rate × 段數：30×4,630；物件 `+12` 的 frames 範圍 2–704。五個後續名稱欄皆為 `None`。
5-byte 區段（hex：段數）：`0000000000`：4,619、`0001010101`：11。
共 4,167 次事件、69 種逐字鍵、4,017 個「段、鍵」組合，126 組有多筆。`B3B450` 在一段內先遇到的同鍵即回傳，不是按時間排序。`AnimEnd` 是特判；`AniEnd` 是檔內另一個鍵。
相對 `timelines.tsv` 的段起點，檔內 rate、frames 分別在 `+69`、`+73`，不是物件位移。時間為 `frames × fraction / rate` 的估值，未加 `534CF0` 常數或播放倍率。`events.tsv` 另保留檔內順序、原始小端 4 bytes、同鍵第幾次與相對 SAP 開頭位移。

## 比例不在 0–1 的事件

不剪裁，不據此認定一定觸發或資料已損壞。

| 來源#段 | 段名 | 事件序 | 鍵 | 原值 | 比例 | 時間 | 段長 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `sap/c_common_3.sap#301` | N_DRIVEIN_DRIBBLE_D_FAIL_RIGHT_2 | 2 | SnSlip02 | 7dd68d3f | 1.10810816 | 1.36666673 | 1.23333333 |

## 逐鍵統計

段數只計含此鍵的段；重複指該段中此鍵多於一次。最小／最大只取各段檔內首筆。

| 鍵 | 出現 | 段數 | 重複 | 最小 | 最大 |
| --- | --- | --- | --- | --- | --- |
| `SnLanding` | 608 | 594 | 14 | 0.100000001 | 2 |
| `ShootOut` | 415 | 415 | 0 | 0.0666666672 | 1.70000001 |
| `SnJump` | 361 | 361 | 0 | 0.0333333323 | 1.33333329 |
| `SnSkid` | 348 | 264 | 69 | 0.0333333338 | 1.60000002 |
| `PassOut` | 262 | 262 | 0 | 0.0666666667 | 1.13333337 |
| `SnBounce` | 214 | 179 | 30 | 0.0666666672 | 0.466666669 |
| `BlockStart` | 181 | 181 | 0 | 0.0333333326 | 1.00000004 |
| `Block` | 177 | 177 | 0 | 0.266666661 | 1.33333337 |
| `SnDunk` | 133 | 133 | 0 | 0.366666667 | 1.29999995 |
| `SnCatch` | 127 | 127 | 0 | 0.0333333333 | 0.999999964 |
| `FakeEnd` | 103 | 103 | 0 | 0.0666666692 | 1.19999999 |
| `PassIn` | 92 | 92 | 0 | 0.0333333333 | 0.733333335 |
| `MDelay` | 90 | 89 | 1 | 0.1 | 0.333333341 |
| `DFakeEnd` | 80 | 80 | 0 | 0.099999996 | 0.200000003 |
| `SnRunLeft` | 79 | 79 | 0 | 0.0333333315 | 1.8333334 |
| `SnParrr` | 77 | 77 | 0 | 0.399999982 | 1.8666667 |
| `MDelay2` | 76 | 75 | 1 | 0.1 | 0.5 |
| `SnYell` | 71 | 71 | 0 | 0.300000005 | 1.00000004 |
| `BallIn` | 62 | 62 | 0 | 0.0333333333 | 0.433333335 |
| `SnRunRight` | 56 | 54 | 2 | 0.099999999 | 1.93333331 |
| `SnTouch` | 46 | 46 | 0 | 0 | 0.466666667 |
| `TipIn` | 37 | 37 | 0 | 0.0333333336 | 0.499999985 |
| `BTFakeEnd` | 36 | 36 | 0 | 0.266666667 | 0.700000012 |
| `BlockOk` | 36 | 36 | 0 | 0.233333333 | 0.600000014 |
| `SnBlock` | 34 | 34 | 0 | 0.0333333336 | 0.500000005 |
| `BlockIn` | 32 | 32 | 0 | 0.333333348 | 0.433333342 |
| `BlockOut` | 32 | 32 | 0 | 0.399999984 | 0.566666657 |
| `SFakeEnd` | 29 | 29 | 0 | 0.233333325 | 0.233333345 |
| `Sn3Point` | 28 | 23 | 1 | 0.133333333 | 0.7 |
| `StealIn` | 23 | 23 | 0 | 0.166666663 | 1.50000003 |
| `SnCol02` | 15 | 15 | 0 | 0.0333333336 | 0.499999982 |
| `SnDiving` | 14 | 14 | 0 | 0.0333333332 | 0.0666666629 |
| `SnFaceup01` | 13 | 11 | 2 | 0.133333329 | 0.599999984 |
| `SnFaceup02` | 13 | 11 | 2 | 0.133333329 | 0.5 |
| `BTFakeEnd2` | 12 | 12 | 0 | 0.466666667 | 0.533333337 |
| `SnGroaning` | 12 | 12 | 0 | 0.0333333333 | 0.100000001 |
| `SnPass` | 12 | 12 | 0 | 0.0333333335 | 0.300000003 |
| `SnAlleyoop` | 10 | 10 | 0 | 0.166666669 | 0.933333379 |
| `Clutch` | 9 | 9 | 0 | 0.566666675 | 0.766666662 |
| `Alleyoop` | 8 | 8 | 0 | 0.666666683 | 0.899999998 |
| `AniEnd` | 8 | 8 | 0 | 0.900000038 | 1.69999997 |
| `DcFake` | 8 | 8 | 0 | 0.200000001 | 0.433333322 |
| `SnCol01` | 8 | 8 | 0 | 0 | 0.0666666692 |
| `SnSKid` | 8 | 7 | 1 | 0.1 | 1.13333335 |
| `SnSlip02` | 8 | 8 | 0 | 0.333333322 | 1.53333331 |
| `TipOut` | 8 | 8 | 0 | 0.0666666672 | 0.366666663 |
| `SnHoldback` | 6 | 6 | 0 | 0.0333333343 | 0.233333345 |
| `CatchIn` | 5 | 5 | 0 | 0.166666671 | 0.200000006 |
| `DsFakeEnd` | 4 | 4 | 0 | 0.100000003 | 0.100000003 |
| `SlipEnd` | 4 | 4 | 0 | 0.666666687 | 0.666666687 |
| `SnLeft` | 4 | 4 | 0 | 0.733333325 | 1.66666664 |
| `SnSteal` | 4 | 4 | 0 | 0.0666666696 | 0.100000002 |
| `SoundBall` | 4 | 4 | 0 | 0.333333322 | 0.600000018 |
| `SoundFoot` | 4 | 2 | 2 | 0.0666666672 | 0.0666666679 |
| `SnGroaning ` | 3 | 2 | 1 | 0.1 | 0.100000001 |
| `BallDrop` | 2 | 2 | 0 | 0.233333345 | 0.233333345 |
| `SnCol01 ` | 2 | 2 | 0 | 0.0666666672 | 0.0666666692 |
| `SnRight` | 2 | 2 | 0 | 1.80000004 | 1.80000004 |
| `SnSlip01` | 2 | 2 | 0 | 0.0333333336 | 0.466666661 |
| `JumpIn` | 1 | 1 | 0 | 0.166666665 | 0.166666665 |
| `JumpOut` | 1 | 1 | 0 | 1.33333332 | 1.33333332 |
| `SnCollision02` | 1 | 1 | 0 | 1.30000003 | 1.30000003 |
| `SnFaceup` | 1 | 1 | 0 | 0.0333333333 | 0.0333333333 |
| `SnJumpp` | 1 | 1 | 0 | 0.233333329 | 0.233333329 |
| `SnKid` | 1 | 1 | 0 | 0.733333329 | 0.733333329 |
| `SnLanding ` | 1 | 1 | 0 | 0.633333321 | 0.633333321 |
| `SnParrrr` | 1 | 1 | 0 | 1.29999995 | 1.29999995 |
| `SnRun` | 1 | 1 | 0 | 1.29999996 | 1.29999996 |
| `SnSkd` | 1 | 1 | 0 | 0.0333333338 | 0.0333333338 |

## 直接呼叫 `534CF0` 的事件鍵

402 個 PE 呼叫點，59 個所在函式。取前一個 `B323E0` 的原鍵；只認直接 push 常數，兩參數皆固定時有 47 種不同碼對。按「所在函式、事件、兩參數常數或非定值」分組核對 C 的呼叫數，重複不硬配行。
M／F 欄按**點**計：固定碼對有對應選名，且該清單內至少一段同名、段內有此鍵。未知值不猜；缺鍵或多段同名時尤其不能當成實際回傳值。

| 事件 | PE 點 | 固定組 | 固定碼對 | 可選名 | M 有事件 | F 有事件 |
| --- | --- | --- | --- | --- | --- | --- |
| BallIn | 1 | 1 | 0 | 0 | 0 | 0 |
| Block | 6 | 5 | 0 | 0 | 0 | 0 |
| BlockIn | 13 | 13 | 0 | 0 | 0 | 0 |
| PassIn | 179 | 179 | 100 | 100 | 99 | 93 |
| PassOut | 152 | 152 | 56 | 56 | 55 | 55 |
| ShootOut | 35 | 6 | 0 | 0 | 0 | 0 |
| SnJump | 8 | 0 | 0 | 0 | 0 | 0 |
| TipIn | 8 | 8 | 6 | 6 | 6 | 6 |
| 合計 | 402 | 364 | 162 | 162 | 160 | 154 |

### 固定碼對中，未在兩清單都見同鍵或沒有 C 呼叫行者

「C 候選」為同組行數；0 表示 PE 獨有。完整明細見 `event-calls.tsv`。

| call | 所在 | 事件 | 碼對 | 名稱 | M | F | C 候選 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4B19D3 | 4B14C0 | PassOut | 9:50 | B_STAND_3SECOND_PASS_1 | ✓ | ✓ | 0 |
| 4B1A1E | 4B14C0 | PassIn | 7:1 | N_STAND_PASS_CHEST_1 | ✓ | ✓ | 0 |
| 4B1AFF | 4B14C0 | PassOut | 9:50 | B_STAND_3SECOND_PASS_1 | ✓ | ✓ | 0 |
| 4B1B4A | 4B14C0 | PassIn | 7:10 | N_STAND_INTERCEPT_LOW_1 | ✓ | ✓ | 0 |
| 4B2E63 | 4B2910 | PassIn | 7:18 | N_RUN_ALLEYOOP_JUMP_SHORT_1 | ✓ | – | 2 |
| 4B2FC9 | 4B2910 | PassIn | 7:18 | N_RUN_ALLEYOOP_JUMP_SHORT_1 | ✓ | – | 2 |
| 4B4309 | 4B3310 | PassIn | 7:18 | N_RUN_ALLEYOOP_JUMP_SHORT_1 | ✓ | – | 4 |
| 4B446F | 4B3310 | PassIn | 7:18 | N_RUN_ALLEYOOP_JUMP_SHORT_1 | ✓ | – | 4 |
| 4B45ED | 4B3310 | PassIn | 7:18 | N_RUN_ALLEYOOP_JUMP_SHORT_1 | ✓ | – | 4 |
| 4B4753 | 4B3310 | PassIn | 7:18 | N_RUN_ALLEYOOP_JUMP_SHORT_1 | ✓ | – | 4 |
| 4C6AB1 | 4C6920 | PassOut | 9:9 | B_STAND_ALLYOOP_PASS_1 | – | – | 1 |
| 4C6AEA | 4C6920 | PassIn | 7:3 | N_RUN_ALLYOOP_STAND_1 | – | – | 1 |

### 傳球實例：`4A84E0` 與 `4A852E`

`9:51` 與預覽 Kind 2、No 24 的 D 名都是 `B_RUN_DRIBBLE_PASS_BACK_1`，但預覽人段 `skill/skill_man.sap#34` 有 64 幀、0 個事件。下表只用 M／F 各自的場上候選。
只算 `4A6430` 收到 2 或 3、`53BCA0` 依角度落入 case 2、`v169 ≤ 0` 的臂。能走到這裡還取決於動作狀態、對象及距離；見[實例條件](../gameplay.md)。
`4A852E` 的號碼不是直接常數。只在這一例追到 `4A6949…4A695C` 的兩個寫入：`角色+1680` 為 −6 選 25，否則 10。`event-calls.tsv` 的 no 仍留空。
**25 僅作條件對照。** `4A3D70` 固定回 0，與 0 比較相等時 `4A6766` 跳過直接寫 −6 的 `4A676E`。其餘明寫值為 0／1、−4／−5 或 6…9。只循這些寫入支持 10，未排除間接改寫。
時間估值以秒列出。兩次 `534CF0` 在相減時各加的同一常數抵銷（未模擬浮點捨入）。末欄是 `4A8540…43` 加到原值的差，不是總時長。`51387B / 51388A` 分別存調整值與原值到 `角色+1648 / +1652`。保留 `7:25` 的同名段。

| 清單 | 9:51 段 | 幀數 | PassOut | 接球碼 | 接球段 | PassIn | 差 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M | `sap/c_common_3.sap#111` | 10 | 0.166666667 | 7:10 | `sap/c_common_3.sap#383` | 0.100000004 | +0.066667 |
| M | `sap/c_common_3.sap#111` | 10 | 0.166666667 | 7:25 | `sap2/c_common_3.sap#113` | 0.23333334 | -0.066667 |
| M | `sap/c_common_3.sap#111` | 10 | 0.166666667 | 7:25 | `sap3/c_common_3.sap#3` | 0.23333334 | -0.066667 |
| F | `sap_f/c_female_1.sap#111` | 10 | 0.133333335 | 7:10 | `sap_f/c_female_1.sap#386` | 0.100000004 | +0.033333 |
| F | `sap_f/c_female_1.sap#111` | 10 | 0.133333335 | 7:25 | `sap_f2/c_female_1.sap#254` | 0.23333334 | -0.100000 |
| F | `sap_f/c_female_1.sap#111` | 10 | 0.133333335 | 7:25 | `sap_f3/c_female_1.sap#14` | 0.23333334 | -0.100000 |

## 兩條選包路徑

M／F 分別指 `sap_list`／`sap_f_list`，man 是 `skill_list`，rim 是同包固定名。BML 順序從 1 起，`包.檔` 保留多檔；同一檔跨清單可重複計。
exact 按包／檔小寫，raw 另查 XML 的原始檔名 bytes，literal 是 `skill_rim.sap`。numbered 是非 BML 的連號探測，gap 是第一個未見候選。其餘五行是各有條件的附加包，不推定旗標開啟。
BML 各組的「重名」按名稱逐字、同名至少兩段計。未在這些清單出現的 SAP 仍納入全庫比對。

| 組 | filelist | 來源數 | 段數 | 不同名 | 重名 | 事件 |
| --- | --- | --- | --- | --- | --- | --- |
| M | 29 | 31 | 1534 | 1444 | 88 | 2133 |
| F | 27 | 33 | 1773 | 1543 | 228 | 2034 |
| man | 4 | 6 | 454 | 450 | 2 | 0 |
| rim | 4 | 4 | 325 | 319 | 4 | 0 |

| 組 | 途徑／旗標 | 序 | 包／檔 | 比對 | 段數 | 事件 |
| --- | --- | --- | --- | --- | --- | --- |
| M | BML | 1.1 | `sap/c_common_3.sap` | exact | 626 | 1171 |
| M | BML | 2.1 | `sap2/c_common_3.sap` | exact | 141 | 128 |
| M | BML | 3.1 | `sap3/c_common_3.sap` | exact | 63 | 167 |
| M | BML | 4.1 | `sap4/scene_ending_lose_5.sap` | exact | 1 | 0 |
| M | BML | 4.2 | `sap4/scene_ending_lose_6.sap` | exact | 1 | 0 |
| M | BML | 4.3 | `sap4/scene_ending_lose_7.sap` | exact | 1 | 0 |
| M | BML | 5.1 | `sap5/c_common_3.sap` | exact | 77 | 74 |
| M | BML | 6.1 | `sap6/c_common_3.sap` | exact | 63 | 124 |
| M | BML | 7.1 | `sap7/c_common_3.sap` | exact | 104 | 238 |
| M | BML | 8.1 | `sap8/c_common_3.sap` | exact | 70 | 231 |
| M | BML | 9.1 | `sap9/c_common_3.sap` | exact | 48 | 0 |
| M | BML | 10.1 | `sap_sp9/c_common_3.sap` | exact | 14 | 0 |
| M | BML | 11.1 | `sap_sp11/c_common_3.sap` | exact | 14 | 0 |
| M | BML | 12.1 | `sap_sp16/c_common_3.sap` | exact | 14 | 0 |
| M | BML | 13.1 | `sap_sp23/c_common_3.sap` | exact | 14 | 0 |
| M | BML | 14.1 | `sap_sp24/c_common_3.sap` | exact | 16 | 0 |
| M | BML | 15.1 | `sap_sp25/c_common_3.sap` | exact | 14 | 0 |
| M | BML | 16.1 | `sap_sp29/c_common_3.sap` | exact | 15 | 0 |
| M | BML | 17.1 | `sap_sp30/c_common_3.sap` | exact | 15 | 0 |
| M | BML | 18.1 | `sap_sp31/c_common_3.sap` | exact | 15 | 0 |
| M | BML | 19.1 | `sap_sp37/c_common_3.sap` | exact | 15 | 0 |
| M | BML | 20.1 | `sap_sp38/c_common_3.sap` | exact | 15 | 0 |
| M | BML | 21.1 | `sap_sp26/c_common_3.sap` | exact | 19 | 0 |
| M | BML | 22.1 | `sap_sp27/c_common_3.sap` | exact | 15 | 0 |
| M | BML | 23.1 | `sap_sp28/c_common_3.sap` | exact | 15 | 0 |
| M | BML | 24.1 | `sap_sp32/c_common_3.sap` | exact | 11 | 0 |
| M | BML | 25.1 | `sap_sp33/c_common_3.sap` | exact | 11 | 0 |
| M | BML | 26.1 | `sap_sp34/c_common_3.sap` | exact | 11 | 0 |
| M | BML | 27.1 | `sap_sp35/c_common_3.sap` | exact | 11 | 0 |
| M | BML | 28.1 | `sap_vslobby/c_common_3.sap` | exact | 64 | 0 |
| M | BML | 29.1 | `sap_new/c_common_3.sap` | exact | 21 | 0 |
| F | BML | 1.1 | `sap_f/c_female_1.sap` | exact | 628 | 1103 |
| F | BML | 2.1 | `sap_f2/c_female_1.sap` | exact | 263 | 125 |
| F | BML | 3.1 | `sap_f3/c_female_1.sap` | exact | 64 | 167 |
| F | BML | 4.1 | `sap_sp5/c_female_1.sap` | exact | 14 | 0 |
| F | BML | 5.1 | `sap_f4/scene_ending_lose_5.sap` | exact | 1 | 0 |
| F | BML | 5.2 | `sap_f4/scene_ending_lose_6.sap` | exact | 1 | 0 |
| F | BML | 5.3 | `sap_f4/scene_ending_lose_7.sap` | exact | 1 | 0 |
| F | BML | 6.1 | `sap_f5/c_female_1.sap` | exact | 77 | 74 |
| F | BML | 7.1 | `sap_f6/c_female_1.sap` | exact | 60 | 116 |
| F | BML | 8.1 | `sap_f7/c_female_1.sap` | exact | 109 | 226 |
| F | BML | 9.1 | `sap_f8/c_female_1.sap` | exact | 69 | 223 |
| F | BML | 10.1 | `sap_f9/c_female_1.sap` | exact | 48 | 0 |
| F | BML | 11.1 | `sap_sp8/c_female_1.sap` | exact | 14 | 0 |
| F | BML | 12.1 | `sap_sp10/c_female_1.sap` | exact | 14 | 0 |
| F | BML | 13.1 | `sap_sp12/c_female_1.sap` | exact | 14 | 0 |
| F | BML | 14.1 | `sap_sp13/c_female_1.sap` | exact | 16 | 0 |
| F | BML | 15.1 | `sap_sp14/c_female_1.sap` | exact | 16 | 0 |
| F | BML | 16.1 | `sap_sp15/c_female_1.sap` | exact | 16 | 0 |
| F | BML | 17.1 | `sap_sp17/c_female_1.sap` | exact | 14 | 0 |
| F | BML | 18.1 | `sap_sp18/c_female_1.sap` | exact | 14 | 0 |
| F | BML | 19.1 | `sap_sp19/c_female_1.sap` | exact | 14 | 0 |
| F | BML | 20.1 | `sap_sp20/c_female_1.sap` | exact | 14 | 0 |
| F | BML | 21.1 | `sap_sp21/c_female_1.sap` | exact | 14 | 0 |
| F | BML | 22.1 | `sap_sp22/c_female_1.sap` | exact | 14 | 0 |
| F | BML | 23.1 | `sap_sp36/c_female_1.sap` | exact | 15 | 0 |
| F | BML | 24.1 | `sap_kara/c_female_1.sap` | exact | 48 | 0 |
| F | BML | 25.1 | `sap_wondergirls/group.sap` | exact | 1 | 0 |
| F | BML | 25.2 | `sap_wondergirls/sohee.sap` | exact | 28 | 0 |
| F | BML | 25.3 | `sap_wondergirls/yeaun.sap` | exact | 28 | 0 |
| F | BML | 25.4 | `sap_wondergirls/sunye.sap` | exact | 28 | 0 |
| F | BML | 25.5 | `sap_wondergirls/ubin.sap` | exact | 28 | 0 |
| F | BML | 26.1 | `sap_vslobby/c_female_1.sap` | exact | 67 | 0 |
| F | BML | 27.1 | `sap_new/c_female_1.sap` | exact | 21 | 0 |
| man | BML | 1.1 | `skill/skill_man.sap` | exact | 191 | 0 |
| rim | BML | 1.1 | `skill/skill_rim.sap` | literal | 191 | 0 |
| man | BML | 2.1 | `skill2/skill_man.sap` | exact | 48 | 0 |
| rim | BML | 2.1 | `skill2/skill_rim.sap` | literal | 49 | 0 |
| man | BML | 3.1 | `skill3/skill_man.sap` | exact | 28 | 0 |
| rim | BML | 3.1 | `skill3/skill_rim.sap` | literal | 29 | 0 |
| man | BML | 4.1 | `actionslot/skill_man.sap` | exact | 63 | 0 |
| man | BML | 4.2 | `actionslot/skill_man(\xb1\xe2\xc1\xb8\xbc\xbc\xb7\xb9\xb8\xf0\xb4\xcf_01).sap` | raw | 57 | 0 |
| man | BML | 4.3 | `actionslot/skill_man(\xb1\xe2\xc1\xb8\xbc\xbc\xb7\xb9\xb8\xf0\xb4\xcf_02).sap` | raw | 67 | 0 |
| rim | BML | 4.1 | `actionslot/skill_rim.sap` | literal | 56 | 0 |
| M | numbered | 1.1 | `sap/c_common_3.sap` | exact | 626 | 1171 |
| M | numbered | 2.1 | `sap2/c_common_3.sap` | exact | 141 | 128 |
| M | numbered | 3.1 | `sap3/c_common_3.sap` | exact | 63 | 167 |
| M | numbered | 4.1 | `sap4/c_common_3.sap` | gap | 0 | 0 |
| F | numbered | 1.1 | `sap_f/c_female_1.sap` | exact | 628 | 1103 |
| F | numbered | 2.1 | `sap_f2/c_female_1.sap` | exact | 263 | 125 |
| F | numbered | 3.1 | `sap_f3/c_female_1.sap` | exact | 64 | 167 |
| F | numbered | 4.1 | `sap_f4/c_female_1.sap` | gap | 0 | 0 |
| man | numbered | 1.1 | `skill/skill_man.sap` | exact | 191 | 0 |
| man | numbered | 2.1 | `skill2/skill_man.sap` | exact | 48 | 0 |
| man | numbered | 3.1 | `skill3/skill_man.sap` | exact | 28 | 0 |
| man | numbered | 4.1 | `skill4/skill_man.sap` | gap | 0 | 0 |
| rim | numbered | 1.1 | `skill/skill_rim.sap` | exact | 191 | 0 |
| rim | numbered | 2.1 | `skill2/skill_rim.sap` | exact | 49 | 0 |
| rim | numbered | 3.1 | `skill3/skill_rim.sap` | exact | 29 | 0 |
| rim | numbered | 4.1 | `skill4/skill_rim.sap` | gap | 0 | 0 |
| M | 11B69AC | – | `sap_kbl/c_common_3.sap` | gap | 0 | 0 |
| M | 11B6A50 | – | `sap_mudo/c_common_3.sap` | gap | 0 | 0 |
| F | 11B69C0 | – | `sap_kara/c_female_1.sap` | exact | 48 | 0 |
| F | 11B6A4C | – | `sap_fx/c_female_1.sap` | gap | 0 | 0 |
| F | 11B6A54 | – | `sap_tara/c_female_1.sap` | gap | 0 | 0 |
