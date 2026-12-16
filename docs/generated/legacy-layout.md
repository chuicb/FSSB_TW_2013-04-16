# 同一個 +1748，舊名是秒，台版用作結果

[跨版判讀](../legacy.md) · [類別與動作](legacy-court.md) · [搶板套用](board-apply.md) · [第二下](board-second.md) · [封阻](block-apply.md) · [球](ball-states.md) · [工具](../../tools/audit/legacy_layout.py)

下面是按**用途**選的比對點，不是兩版共用的結構宣告。C 指邏輯角色，B 指邏輯球。每行先查台版操作，再列舊欄名、第一份宣告 H 行與註記的 Offset / Size；差值是台版位移減舊位移。

最右欄另按**位移相等**查同一類別的舊欄，只列 `m_` 起點。— 不排除該位移在舊欄中間、陣列或填補內。`legacy-layout` 另存第二份 H 行和舊宣告文字型別。`m_nBlockSucess` 是舊拼法。

| 台版 | 寬 B | 用途（對讀候選） | 舊名 | H 行 | 舊 + / B | 差 | 舊同址起始欄 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C+1256 | 4 | P 指標，這裡再取 +56 | m_pCharacter | 40299 | 1216 / 4 | +40 | — |
| C+1404 | 4 | 管理物件，再查 v12 | m_pGSystem | 40303 | 1336 / 4 | +68 | m_nShootType |
| C+1424 | 4 | 封阻的對象鍵 | m_dwDestUserID | 40306 | 1352 / 4 | +72 | m_eCurState |
| C+1484 | 4 | 層指標，另見 v89 | m_pLogicLayer_Game | 40314 | 1408 / 4 | +76 | m_dwZPlayer |
| C+1488 | 4 | 球指標，排球 1 | m_pLogicBall | 40315 | 1412 / 4 | +76 | m_dwCPlayer |
| C+1492 | 4 | 再索引四個 float 的表，僅位置候選 | m_pLogicAttribute | 40316 | 1416 / 4 | +76 | m_nCharPosState |
| C+1496 | 4 | 前組 | m_ePreState | 40317 | 1420 / 4 | +76 | m_bChangeHand |
| C+1500 | 4 | 現組 | m_eCurState | 40318 | 1424 / 4 | +76 | m_nDribbleHand |
| C+1508 | 1 | 前號 | m_ePreStateType | 40319 | 1428 / 4 | +80 | m_nCurKeyCode |
| C+1509 | 1 | 現號 | m_eCurStateType | 40320 | 1432 / 4 | +77 | — |
| C+1724 | 4 | 出手到期門檻 | m_fShootFlyTime | 40367 | 1632 / 4 | +92 | m_fElapNicePassTime |
| C+1738 | 1 | 出手鐘開關 | m_bShootFlyStart | 40372 | 1646 / 1 | +92 | — |
| C+1744 | 4 | 封阻值，7 可改成 6 | m_nBlockSucess | 40378 | 1652 / 4 | +92 | m_fBlockElapsedTime |
| C+1748 | 4 | 搶板／補投值 | m_nReboundSuccess | 40379 | 1656 / 4 | +92 | m_fReboundElapsedTime |
| C+1752 | 4 | 抄截值 | m_nStealSuccess | 40380 | 1660 / 4 | +92 | m_fCrossOverElapsedTime |
| C+1820 | 4 | 組內共用秒 | m_fElapsedTime | 40403 | 1728 / 4 | +92 | — |
| C+1828 | 4 | 出手累計秒 | m_fShootElapsedTime | 40366 | 1628 / 4 | +200 | — |
| C+1844 | 4 | 封阻秒 | m_fBlockElapsedTime | 40407 | 1744 / 4 | +100 | — |
| C+1848 | 4 | 搶板秒 | m_fReboundElapsedTime | 40408 | 1748 / 4 | +100 | — |
| B+1272 | 4 | 主狀態 | m_eCurState | 75923 | 1232 / 4 | +40 | m_dbLoseBallElapsedTime |
| B+1276 | 4 | 備狀態 | m_ePreState | 75924 | 1236 / 4 | +40 | — |
| B+1280 | 4 | 球秒 | m_fTimeElapsed | 75925 | 1240 / 4 | +40 | m_dbUseBallElapsedTime |
| B+1284 | 4 | 現鍵，不保證仍持球 | m_dwHaveCharID | 75926 | 1244 / 4 | +40 | — |
| B+1288 | 4 | 前鍵 | m_dwPreHaveCharID | 75927 | 1248 / 4 | +40 | m_fElapCantGetTime |
| B+1304 | 4 | 解指標 | m_pShootSolution | 75929 | 1264 / 4 | +40 | m_nNicePass |
| B+1312 | 8 | 球 2 累計秒 | m_dbLoseBallElapsedTime | 75931 | 1272 / 8 | +40 | m_nSectorNum |
| B+1320 | 8 | 球 1 累計秒 | m_dbUseBallElapsedTime | 75932 | 1280 / 8 | +40 | m_nGoalPoint |
| B+1360 | 4 | 三值之值，非布林承諾 | m_nIsGoal | 75943 | 1308 / 4 | +52 | — |
| B+1364 | 4 | 三值之區 | m_nSectorNum | 75944 | 1312 / 4 | +52 | — |
| B+1368 | 4 | 三值之序 | m_nCurveType | 75945 | 1316 / 4 | +52 | — |
| B+1372 | 4 | 分值 | m_nGoalPoint | 75946 | 1320 / 4 | +52 | — |
| B+1376 | 4 | 與 +1360 比較的另一值 | m_nShootValue | 75947 | 1324 / 4 | +52 | — |
| B+1404 | — | 球狀態待辦，只列取址 | m_BallStateDeque | 75973 | 1352 / 20 | +52 | — |

* `50F6AC/AF` 把 `1011` 第四值（Q+88、第三個堆疊引數 `[ebp+10h]`）存入 C+1748，`50F7AE` 的另一臂明寫零。`49DC4D` 讀它到 J+20；`52FB75` 在組 16 的 `TipIn` 檢查它。`511ABF`、`5126A9` 還有補投路徑。
* `50F9C0 → 50F9C6 → 50F9CC` 才是 +1848 加本輪秒。`4C7289/8F` 在另一處和 .2 比。另看 [通知與片尾](board-touch.md)。
* 舊 `m_dbLoseBallElapsedTime`、`m_dbUseBallElapsedTime` 的文字型別雖是 `float`，註記 Size 卻是 8；右側台版球秒請以實際 `dword` / `qword` 為準。舊名不能把 +1360 限成 0/1。

## 讀寫抽查

`legacy-access` 每列一條實際指令，按 VA 從函式界線解碼；對相同函式的 C 行檢查位移或下標。索引單位只用於核 C 的下標，例如 `462 × 4 = 1848`，不是指令寬度。表列舉例而非全客戶端所有讀寫。

| 台版 | 讀寫 | VA | 指令 | C 行 | 索引單位 B |
| --- | --- | --- | --- | --- | --- |
| C+1256 | 讀 | 4C72B9 | `mov eax, dword ptr [edx + 0x4e8]` | 195243 | 1 |
| C+1404 | 讀 | 4E42AB | `mov ecx, dword ptr [eax + 0x57c]` | 207988 | 1 |
| C+1424 | 寫 | 4F4ACC | `mov dword ptr [edx + 0x590], 0` | 214719 | 1 |
| C+1484 | 讀 | 4D6A3A | `mov ecx, dword ptr [eax + 0x5cc]` | 202036 | 1 |
| C+1484 | 讀 | 4F4417 | `mov eax, dword ptr [edx + 0x5cc]` | 214568 | 1 |
| C+1488 | 讀 | 4D6A29 | `mov ecx, dword ptr [edx + 0x5d0]` | 202035 | 1 |
| C+1492 | 讀 | 486D56 | `mov ecx, dword ptr [eax + 0x5d4]` | 166397 | 1 |
| C+1496 | 寫 | 50F6C7 | `mov dword ptr [ecx + 0x5d8], eax` | 225415 | 1 |
| C+1496 | 讀 | 49DC18 | `mov edx, dword ptr [ecx + 0x5d8]` | 175311 | 1 |
| C+1500 | 寫 | 50F6EE | `mov dword ptr [ecx + 0x5dc], edx` | 225417 | 1 |
| C+1500 | 讀 | 49DC24 | `mov ecx, dword ptr [eax + 0x5dc]` | 175312 | 1 |
| C+1508 | 寫 | 50F6DF | `mov byte ptr [ecx + 0x5e4], al` | 225416 | 1 |
| C+1508 | 讀 | 49DC30 | `mov al, byte ptr [edx + 0x5e4]` | 175313 | 1 |
| C+1509 | 寫 | 50F6FD | `mov byte ptr [eax + 0x5e5], cl` | 225418 | 1 |
| C+1509 | 讀 | 49DC3C | `mov dl, byte ptr [ecx + 0x5e5]` | 175314 | 1 |
| C+1724 | 讀 | 4E430B | `fld dword ptr [eax + 0x6bc]` | 207992 | 4 |
| C+1724 | 寫 | 4E4357 | `fstp dword ptr [edx + 0x6bc]` | 208042 | 4 |
| C+1738 | 讀 | 4E42CF | `movzx edx, byte ptr [ecx + 0x6ca]` | 207989 | 1 |
| C+1738 | 寫 | 4E4324 | `mov byte ptr [ecx + 0x6ca], 0` | 208040 | 1 |
| C+1744 | 寫 | 50D4D8 | `mov dword ptr [eax + 0x6d0], ecx` | 224482 | 1 |
| C+1744 | 讀 | 4F43AE | `cmp dword ptr [edx + 0x6d0], 7` | 214557 | 1 |
| C+1744 | 寫 | 4F4ABC | `mov dword ptr [ecx + 0x6d0], 6` | 214718 | 1 |
| C+1748 | 寫 | 50F6AF | `mov dword ptr [edx + 0x6d4], eax` | 225414 | 1 |
| C+1748 | 寫 | 50F7AE | `mov dword ptr [ecx + 0x6d4], 0` | 225431 | 1 |
| C+1748 | 讀 | 49DC4D | `mov ecx, dword ptr [eax + 0x6d4]` | 175316 | 1 |
| C+1748 | 讀 | 52FB75 | `cmp dword ptr [eax + 0x6d4], 0` | 239948 | 1 |
| C+1748 | 讀 | 511ABF | `cmp dword ptr [ecx + 0x6d4], 0` | 226462 | 1 |
| C+1748 | 寫 | 5126A9 | `mov dword ptr [edx + 0x6d4], eax` | 226744 | 1 |
| C+1752 | 寫 | 51E901 | `mov dword ptr [edx + 0x6d8], eax` | 232141 | 1 |
| C+1820 | 寫 | 50F9B7 | `fstp dword ptr [ecx + 0x71c]` | 225475 | 4 |
| C+1820 | 寫 | 50FA07 | `fstp dword ptr [eax + 0x71c]` | 225494 | 1 |
| C+1828 | 寫 | 4E6ABD | `fstp dword ptr [ecx + 0x724]` | 208934 | 1 |
| C+1828 | 讀 | 4E42E4 | `fld dword ptr [eax + 0x724]` | 207991 | 4 |
| C+1828 | 寫 | 4E42F3 | `fstp dword ptr [ecx + 0x724]` | 207991 | 4 |
| C+1844 | 讀 | 50DAC1 | `fld dword ptr [ecx + 0x734]` | 224595 | 4 |
| C+1844 | 寫 | 50DACD | `fstp dword ptr [edx + 0x734]` | 224595 | 4 |
| C+1844 | 讀 | 4E8B68 | `fld dword ptr [ecx + 0x734]` | 209800 | 1 |
| C+1848 | 讀 | 50F9C0 | `fld dword ptr [edx + 0x738]` | 225476 | 4 |
| C+1848 | 寫 | 50F9CC | `fstp dword ptr [eax + 0x738]` | 225476 | 4 |
| C+1848 | 讀 | 4C7289 | `fld dword ptr [edx + 0x738]` | 195240 | 1 |
| C+1848 | 寫 | 4C7339 | `fstp dword ptr [ecx + 0x738]` | 195254 | 1 |
| B+1272 | 讀 | 4807EB | `mov ecx, dword ptr [eax + 0x4f8]` | 163709 | 4 |
| B+1272 | 寫 | 4807FD | `mov dword ptr [edx + 0x4f8], 2` | 163710 | 4 |
| B+1276 | 寫 | 4807F1 | `mov dword ptr [edx + 0x4fc], ecx` | 163709 | 4 |
| B+1280 | 寫 | 480771 | `fstp dword ptr [edx + 0x500]` | 163703 | 4 |
| B+1280 | 寫 | 480CBA | `fstp dword ptr [ecx + 0x500]` | 163854 | 1 |
| B+1280 | 寫 | 480D29 | `fstp dword ptr [edx + 0x500]` | 163859 | 1 |
| B+1284 | 讀 | 4D6A61 | `mov eax, dword ptr [eax + 0x504]` | 202038 | 1 |
| B+1284 | 寫 | 4D6A7E | `mov dword ptr [edx + 0x504], ecx` | 202039 | 1 |
| B+1288 | 寫 | 4D6A67 | `mov dword ptr [edx + 0x508], eax` | 202038 | 1 |
| B+1304 | 寫 | 49DEE5 | `mov dword ptr [edx + 0x518], eax` | 175390 | 1 |
| B+1304 | 讀 | 480CF1 | `mov ecx, dword ptr [edx + 0x518]` | 163856 | 1 |
| B+1312 | 寫 | 4806AC | `fstp qword ptr [eax + 0x520]` | 163672 | 1 |
| B+1312 | 寫 | 480D44 | `fstp qword ptr [ecx + 0x520]` | 163860 | 1 |
| B+1320 | 寫 | 480763 | `fstp qword ptr [ecx + 0x528]` | 163702 | 8 |
| B+1320 | 寫 | 480C8B | `fstp qword ptr [ecx + 0x528]` | 163851 | 1 |
| B+1360 | 寫 | 4F4A14 | `mov dword ptr [eax + 0x550], ecx` | 214709 | 1 |
| B+1360 | 讀 | 49DE5F | `mov ecx, dword ptr [eax + 0x550]` | 175382 | 1 |
| B+1360 | 讀 | 4E43DF | `mov eax, dword ptr [eax + 0x550]` | 208052 | 1 |
| B+1364 | 寫 | 4F4A32 | `mov dword ptr [ecx + 0x554], edx` | 214710 | 1 |
| B+1364 | 讀 | 49DE71 | `mov ecx, dword ptr [eax + 0x554]` | 175383 | 1 |
| B+1368 | 寫 | 4F4A50 | `mov dword ptr [edx + 0x558], eax` | 214711 | 1 |
| B+1368 | 讀 | 49DE83 | `mov ecx, dword ptr [eax + 0x558]` | 175384 | 1 |
| B+1372 | 寫 | 4F4A62 | `mov dword ptr [eax + 0x55c], 2` | 214712 | 1 |
| B+1372 | 寫 | 51266B | `mov dword ptr [eax + 0x55c], 2` | 226742 | 1 |
| B+1372 | 寫 | 512683 | `mov dword ptr [edx + 0x55c], 3` | 226740 | 1 |
| B+1376 | 讀 | 4E43E5 | `cmp eax, dword ptr [edx + 0x560]` | 208052 | 1 |
| B+1404 | 取址 | 480660 | `add ecx, 0x57c` | 163660 | 4 |
| B+1404 | 取址 | 480B81 | `add ecx, 0x57c` | 163819 | 1 |
