"""Time each clip from its own first step. Then illustrate a replacement before C and after D advances."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import csv
from passing_notices import trace, window
from passing_probe import CHAR, slots
from pick_notices import at
from steal_event import event
from steal_history import flagged, speed
from steal_probe import document, number
from step_render import D
from step_spatial import FILE

TABLES = {
    'steal-notices': 'group no list P80 P428 previous dt speed blend start slope20 slope24 threshold SnSteal SnCatch SnTouch StealIn AnimEnd',
    'steal-ticks': 'group no list P80 P428 previous dt step old afterTransition positiveDt probe end notices',
    'steal-shift': 'list value Dprevious replaceAt step Cno Cstep Cnotices request Dno Dstep Dnotices D6896 relink J Dafter',
}
CASES = ((0, 0), (50, 0), (90, 0), (50, 0.125))


def sweep(clip, group=21, p80=50, p428=0, previous=True, dt=0.125, blend=0.1):
    w = window(clip.frames, clip.rate, speed(group, p80, p428), blend, previous, True)
    return w, tuple(trace(w, dt, clip.events))


def shift(old, drawing, new, change, value):
    """21:3 and one replacement with 21:5. Old D content at step 0 is outside this sample."""
    require(1 < change <= min(len(old), len(drawing)) and new and value in (0, 1), 'replacement')

    def slot(j, ticks):
        if not j:
            return None, 0, ()
        if j < change:
            return 3, j, ticks[j - 1].notices
        step = j - change + 1
        return 5, step, new[step - 1].notices

    for i in range(1, change + len(new)):
        cn, cs, ce = slot(i, old)
        dn, ds, de = slot(i - 1, drawing)
        flag = flagged(21, value) if dn == 3 else 0 if dn == 5 else None
        request = event((21, cn)).queue if 'StealIn' in ce else None
        yield (
            i,
            cn,
            cs,
            csv(ce),
            request,
            dn,
            ds,
            csv(de),
            flag,
            int('StealIn' in de and flag),
            cn if i in (1, change) else None,
            cn,
        )


def report(c, sc, steal_clips, record, check):
    slots(c, CHAR, {25: 0x52EF50, 26: 0xB40A80, 62: 0x484EC0})
    slots(c, D, {23: 0x919710, 25: 0x91B7D0, 26: 0xB40A80})
    instructions(
        c,
        {
            0x485273: 'call 0xb40ec0',
            0x9198AE: 'call 0xb8ff30',
            0x9198BF: 'add eax, 0x4d0',
            0xB41347: 'call edx',
            0xB4147C: 'call eax',
        },
    )
    blend = single(sc.game_config[FILE].findtext('blendIn'))
    require(blend == single(0.1), 'blend')
    rows = table('組號', '表', 'P+80', '倍率', '有前段', 'SnSteal', 'StealIn', 'AnimEnd')
    for (g, n, tag), q in steal_clips.items():
        for (s, u), prev, dt in product(CASES if g == 21 else ((50, 0),), range(2), (0.0625, 0.125)):
            key = g, n, tag, s, u, prev, dt
            w, ticks = sweep(q, g, s, u, prev, dt, blend)
            require(
                tuple(k for t in ticks for k in t.notices) == tuple(e.name for e in q.events) + ('AnimEnd',),
                q.key,
            )
            when = tuple(at(ticks, k) for k in ('SnSteal', 'SnCatch', 'SnTouch', 'StealIn', 'AnimEnd'))
            r = number(speed(g, s, u))
            record('steal-notices', *key, r, *map(number, w), *when)
            for i, t in enumerate(ticks, 1):
                record('steal-ticks', *key, i, *map(number, t[:4]), int(t.end), csv(t.notices))
            if (
                dt == 0.125
                and not u
                and (
                    tag == 'M'
                    and (s == 50 and (prev or n in (1, 3, 9)) or n == 3 and prev)
                    or tag == 'F'
                    and g == 21
                    and n == 5
                    and prev
                    and s == 50
                )
            ):
                rows.append(
                    row(
                        f'{g}:{n}', tag, s if g == 21 else '—', r, prev, when[0] or '—', when[3] or '—', when[4]
                    )
                )
    cross = table(
        'D 原槽有段', '換段輪', '輪', 'C 號／步', 'C 通知', '排 B', 'D 號／步', 'D 通知', 'D 重連', '取 J'
    )
    for tag, v, prev, change in product(('M', 'F'), range(2), range(2), (12, 13, 14)):
        old = sweep(steal_clips[21, 3, tag])[1]
        drawing = sweep(steal_clips[21, 3, tag], previous=prev)[1]
        new = sweep(steal_clips[21, 5, tag])[1]
        for values in shift(old, drawing, new, change, v):
            record('steal-shift', tag, v, prev, change, *values)
            i, cn, cs, ce, queue, dn, ds, de, _, link, j, _ = values
            if tag == 'M' and v and change in (13, 14) and i in (13, 14):
                cross.append(
                    row(
                        prev,
                        change,
                        i,
                        f'{cn}／{cs}',
                        ce or '—',
                        queue or '—',
                        f'{dn}／{ds}',
                        de or '—',
                        link,
                        j or '—',
                    )
                )
    document(
        'notices',
        'StealIn 與 AnimEnd 是第幾次更新？',
        [
            [
                '## 從這筆段自己的第一步算',
                '',
                '沿用[單槽演算](passing-notices.md)：非循環、位移零、通知開，有前段且 +984=+128 時保留 .1f，否則直接從 0 起。檔內鍵先於片尾，按原順序，不把回呼的副作用、餘下時間或其他換段再送回。這裡取 dt=.125、P+428=0；`steal-ticks` 另列 .0625 和 +.125。',
                *rows,
                '',
                '21:3 的約第 45 幀並不固定是 1.5 秒。當 P+80=50、有過渡，C 的第 13 步跨過它；到第 17 步才送片尾。22:2 沒有事件鍵，片尾仍可到。21:5 的 M 在同一步先交 StealIn 再片尾，F 只有片尾。',
            ],
            [
                '## 兩邊都播 3，若改成 5',
                '',
                '取[逐員再畫面](step-frame.md)，兩邊 M，P+80=50、P+428=0。第 1 輪開始前 C 已收到 21:3 值 1。另給一次[直呼](steal-pop.md)，假設它也在某輪 C 更新前，將原段換成 21:5 值 0。C 有前段。D 先推舊段才讀 J，所以 D 的第 1 步是第 2 輪。只在此例變動 D 首次有無過渡。',
                *cross,
                '',
                '**D 無過渡、換在 13**：C 已推 5，D 還能對 3 的 StealIn [重連](steal-view.md)；這時沒有 C 授球。若 D 有過渡，第 13 輪也只推完第 12 步，兩邊都趕不上。換在 14 是刻意對照先後：此時 C 已交 1，不假定另一次直呼在真實對局必能發生，也不把改段當撤回。',
                '',
                '`steal-shift` 另列原值 0、兩邊 F 和第 12 輪換號，到新 C 第一次片尾止。D 首輪第零步不列更早的通知。這不是延遲估計。',
            ],
        ],
        check,
    )
