"""An explicit six-key witness through the reviewed branches. No runtime state or game assets needed."""

from math import dist

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_pairs import SIX
from opening_probe import compact
from opening_toss import permitted
from passing_flight import seconds, speed
from passing_inputs import allowed, attempt, extras, window, wrapper
from passing_intercept import Trial, offset, span, walk, width
from passing_keys import KEYS, match
from passing_marks import Cache, eligible, update
from passing_outcomes import loss, original
from passing_probe import document, hx
from passing_ranges import SHORT, horizontal, route
from passing_selection import relation
from passing_short import bearing, checked, near
from passing_skills import choose, draw, test_limit, upgrade
from passing_timing import LISTS, adjusted
from passing_weights import branch, margin, score, weight

TABLES = {
    'passing-six': 'sample key team x z access mark teamTest sameTest radius angle case offset visited result',
    'passing-choice': 'sample targets input original d caller p raw x limit final D kind N case launch outNo inNo',
    'passing-example': 'sample list arm D seconds outClip inClip outTime inTime combined delta',
}
# x,z of key 7; raw inputs refer to 53CED5 only, not the separate 4CDDD8.
SAMPLES = {
    '通過': (0, 4.05, 3277),
    '只移7': (0.62, 4.0, 3277),
    '只改測試': (0, 4.05, 5000),
    '恰三': (0, 3.0, 3277),
}
FACING = (0.6, 0.0, -0.8)


def positions(x, z):
    return {
        1: (0, 0, 0),
        2: (0, 0, 6.75),
        3: (6, 0, 0),
        6: (0, 0, single(2.7)),
        7: (single(x), 0, single(z)),
        8: (-6, 0, 0),
    }


def local(key):
    return permitted(0, False, 0, False, 1, False, key == 1)


def members():
    valid = [k for k in SIX if eligible(1, 1, 0, 0, k, int(k >= 6), local(k))]
    cache, command = update(Cache(), local(1), True, False, 1, valid)
    require(command == (1, 2, 3, 0, 0), 'command 18')
    mapping = [255] * 56
    for index, code, *_ in KEYS.values():
        mapping[index] = code
    require(match(16, mapping) == 16 and KEYS['Q'][-2] == 16, 'normal Q')
    require(window(True, False, 1, 0, 0) and wrapper(1, 1, 2, 1, 0), 'wrapper example')
    key = cache.keys[0]
    legal = allowed(2, 2, extras(0, False))
    require(attempt(access=local(1), key=key, legal=legal) == (True, '量距離'), 'attempt')
    return cache.keys, key


def test_value(p, extra):
    _, base = weight(branch(True, 2, 0, 4.05), 50, p, extra, 4.05)
    _, _, addition = margin(True, 1, 0, 0, 0)
    return score(base, 0, addition)


def witness(sample, x, z, raw, pairs, record, *, extra=0):
    targets, key = members()
    coords = positions(x, z)
    p = 50
    d = horizontal(coords[key])
    fn = route(2, p, d, 4)
    flag = upgrade(False, False, False)
    _, passed = test_limit(flag, False, draw(15))
    _, _, kind = choose(False, 0, passed, False, False, False)
    require(fn == SHORT and kind == 2, 'branch 2')
    # The draw is tested only after a candidate passes geometry.
    h = test_value(p, extra)
    _, ok = test_limit(h, False, draw(raw))
    limit = width(span(2, 0, 0, single(0.45)))
    people = []
    for player in SIX:
        team, same = relation(0, False, player < 6, player < 6, player == 1, player == 1)
        pos = coords[player]
        r = single(horizontal(pos))
        u = single(pos[2] / r) if r else 0
        people.append(Trial(player, r, u, dist(coords[key], pos), 1, ok, team, same))
    trace = list(walk(2, d, people, limit))
    visited = {a.key: s for a, s, _ in trace}
    final = trace[-1][2] or key
    changed = final != key
    for person in people:
        k = person.key
        a, i = bearing(FACING, coords[k]) if person.r else (None, None)
        record(
            'passing-six',
            sample,
            k,
            int(k >= 6),
            compact(coords[k][0]),
            compact(coords[k][2]),
            int(local(k)),
            int(k in targets),
            int(person.team),
            int(person.same),
            compact(person.r),
            compact(a) if a is not None else '',
            i,
            compact(offset(person.r, person.dot)) if person.r else '',
            int(k in visited),
            visited.get(k, ''),
        )
    D = single(horizontal(coords[final]))
    n = loss(fn, 2, False, False) if changed else original(False, False, 0, 0, False, 0)
    _, case = bearing(FACING, coords[key])
    choice = near(fn, kind, n, case, d)
    checked(pairs, fn, choice)
    record(
        'passing-choice',
        sample,
        csv(targets),
        16,
        key,
        compact(d),
        hx(fn),
        p,
        raw if person_tested(visited) else '',
        compact(draw(raw)) if person_tested(visited) else '',
        compact(h),
        final,
        compact(D),
        kind,
        n,
        case,
        hx(choice.pc),
        choice.out,
        choice.take,
    )
    return final, D, choice


def person_tested(visited):
    return visited.get(7) in ('測試不過', '換鍵')


def timing(times, record, sample, distance, changed, out, take):
    t = seconds(distance, speed(SHORT, 2, 50, 0, changed))
    both = []
    for g in LISTS:
        (a,), (b,) = times[9, out, g], times[7, take, g]
        final = adjusted(t, 0, a.returned, b.returned)
        record(
            'passing-example',
            sample,
            g,
            '換' if changed else '原',
            compact(distance),
            compact(t),
            a.key,
            b.key,
            compact(a.returned),
            compact(b.returned),
            compact(final),
            f'{a.returned - b.returned:.9g}',
        )
        both.append(f'{final:.6f}')
    return f'{t:.6f}', *both


def report(c, pairs, times, record, check):
    instructions(
        c,
        {
            0x4CE1A0: 'movzx edx, byte ptr [ecx + 0x2b8]',
            0x4CE1C8: 'call 0x4cd8b0',
            0x4CD953: 'call 0x541b60',
            0x4CDD84: 'call 0x53a510',
            0x4CDDD8: 'call 0x4cbf20',
            0x4A65EC: 'call 0x53b2e0',
            0x4A6941: 'call 0x53bca0',
            0x4A84E0: 'call 0x534cf0',
            0x4A852E: 'call 0x534cf0',
            0x4A85CA: 'call 0x5137e0',
            0x51387B: 'fstp dword ptr [ecx + 0x670]',
            0x51388A: 'fstp dword ptr [edx + 0x674]',
            0x53CED5: 'call 0x4cbf20',
            0x53CF04: 'mov dword ptr [eax], edx',
        },
    )
    witnesses(
        c,
        {
            198197: '4CBF20',
            179961: 'a3 == 2 || a3 == 3',
            179969: 'v170',
            179985: 'v172',
            227335: 'a10',
            227336: 'a11',
        },
    )
    rows = []
    for sample, args in SAMPLES.items():
        key, d, ch = witness(sample, *args, pairs, record)
        rows.append(
            row(
                sample,
                key,
                compact(d),
                hx(ch.pc),
                f'{ch.out}/{ch.take}',
                *timing(times, record, sample, d, key != 2, ch.out, ch.take),
            )
        )
    label = '僅代式'
    rows.append(row(label, '—', 2.7, '—', '51/10', *timing(times, record, label, 2.7, True, 51, 10)))
    document(
        'example',
        '把條件接起來：按 Q 找到 2，為何最後寫的是 7？',
        [
            [
                '## 一組可同時通過所列條件的數值',
                '',
                '以下是逐門代值，不是實測一場。沿[六人鍵](opening-pairs.md) `1,2,3,6,7,8`，前三人隊 0，後三人隊 1。舉 F=0、K=2，非回放，M+104=1、M+132=0，各鍵唯一、座標不變。之前的輸入沒有改狀態。',
                '',
                '1. 1 持球，在原角色表 v62 建表支，C+1540 非零、+1384=1、+1444=1、+1560=0。只有 1 通過本機測試，S24 開，得 `[2,3,0,0]`。L+128=1、G+324=P+836=0、B+1272=1，狀態/子號 2/2，待播 0、+1912=1、+1480=40、+2252=0。假設預設通常 Q 已置、未被先消耗，故 `4CE150 → 4CD8B0(16)` 取 2。',
                '2. S19、S54…56 關，走一般設定，所以 `4CBF20(0,1)` 不過，給型 2。傳者原點、原目標 `(0,0,6.75)`，ℓ=4，p=50，b=0。d=6.75 進 `4A6430`。',
                '3. 6 同方向卻只有 2.7，略過。7 同方向 r=4.05，狀態 1，過幾何。`11B6049` 非零、候選 P+80=50、P+448=0、傳者 +2168=0、比分 0:0、舊旗 0，得約 12.99。偶數臂 raw=3277，x≈10.0009，故 `53CF04` 寫 7。兩個後續開關 `11B6858 / 11B6A2C` 設為 0。',
                '4. `4A65EC` 以 7 重算 D=4.05；`4A6941` 卻仍按 2。朝向 `(0.6,0,−0.8)` 與原方向夾角約 143.13°，case 2、N=0，查 `9:51` 和 `7:10`，`4A85CA` 傳動作 51、鍵 7。',
            ],
            [
                '## 改一項就能分辨原目標和最後的鍵',
                '',
                '第二例只把 7 移至 `(0.62,0,4)`，垂距仍小於約 0.675，指向 7 的角度已不足 135°，**查詢卻不變**。第三例只換 raw=5000，x 約 15.26。第四例 7 的 r=3，8 在橫向，不換鍵。後兩例改查 `7:1`，分母多 b，沒有外加 0.1。另可用 [6835](passing-matrix.md) 分別改傳者與候選的加值。',
                *table('例', '最後鍵', 'D', '呼叫', '查出/入', 'T', 'M 合成', 'F 合成'),
                *rows,
                '',
                'T 先存入傳者 +1652，合成值先存 +1648，都是 `5137E0` 入口的寫點。最後一列僅保留原算式，以[幾何條件](passing-intercept.md)排除同座標的換鍵。**寫鍵不等於球已換手**，還要看[雙方排程](passing-sender.md)和事件。',
            ],
        ],
        check,
    )
