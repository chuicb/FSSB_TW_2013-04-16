"""Follow both 4E4270 arms through the queue site. Isolate the optional 549CA0 object from T."""

from itertools import product
from typing import NamedTuple

from assist_ball import Ball
from assist_paths import CELLS, choose_due
from assist_probe import display, document
from assist_records import Due, Shot, due, game
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_expiry import HIT, MISS, labels
from jumper_route import follow
from opening_probe import census, sites
from passing_probe import hx
from pick_award import Possession
from steal_probe import number
from step_probe import reals

TABLES = {
    'assist-aux': 'points equal local former B1344 C1395 R4 B1350 sub6 v88 arg T peer v110 asks clear1350 after1350 steps',
    'assist-other': 'K group B1272 equal points local former B1344 C1395 R4 B1350 first6 ask4 ask0 ask1 ask2 add64 ask8 clearVA clockVA seconds',
    'assist-level': 'case order action raw R72 R76 R56 from68 from64 delta temp68 to68 to64 rem quot changed',
}
# These indexes are consumed by 438E30. The 438EF0 call is a separate operation, not index 64.
OPS = {0x4E4598: 4, 0x4E4F11: 0, 0x4E4F36: 1, 0x4E4F65: '另加', 0x4E5581: 8, 0x4E57F1: 2}
LABELS = {0x4E4446: 19, 0x4E4885: 14, 0x4E4872: 14, 0x4E56D3: 17}
CLOCKS = {0x4E5671: 24, 0x4E567D: 20, 0x4E59A2: 24, 0x4E59AE: 20}


def seconds(k):
    return 24 if k == 2 else 20


def effects(shot, local, owner, former, short, enabled, aux, toss):
    """At strict expiry, equal/unequal arms, F=0, kind=1. Return the operations and the +1350 store."""
    if shot.value != shot.reference:
        return ((2,), 0x4E5876) if local and aux else ((), None)
    calls = []
    if aux:
        if short and local and owner and former:
            calls.append(4)
        if local and owner and enabled:
            if shot.points in (2, 3):
                calls.append(shot.points - 2)
            calls.append('另加')
        if enabled and toss and former:
            calls.append(8)
    return tuple(calls), 0x4E5592 if enabled else None


def jumps(k, shot, local, former, b, mark, group, enabled, aux, toss):
    equal = shot.value == shot.reference
    if equal:
        take = choose_due(
            game(k),
            k,
            local,
            True,
            former,
            1,
            enabled,
            mark,
            aux,
            group=group,
            points=shot.points,
            held=b.held,
            flag=b.flag,
        )
        if aux:
            take.update((0x4E5187 if shot.points == 2 else 0x4E5149, 0x4E53F2))
        else:
            take.update((0x4E5130, 0x4E53CF))
        if not enabled:
            take.add(0x4E551A)
        elif not aux:
            take.add(0x4E553D)
        elif not toss:
            take.add(0x4E5554)
        elif not former:
            take.add(0x4E5576)
    else:
        take = {0x4E439B, 0x4E43EB}
        if not local:
            take.add(0x4E5786)
        else:
            take.add(0x4E5835 if aux else 0x4E57E2)
    if group != 18:
        take.add(0x4E561A if equal else 0x4E594B)
    elif b.keys.state == 2:
        take.add(0x4E562F if equal else 0x4E5960)
        return take
    if k != 2:
        take.add(0x4E566F if equal else 0x4E59A0)
    return take


class Trail(NamedTuple):
    result: Due
    pcs: tuple
    sub: int
    site: int
    ops: tuple
    clear: int | None
    clock: int | None

    @property
    def seconds(self):
        return CLOCKS.get(self.clock)


def walk(c, k, shot, local, former, b, mark, *, group=1, enabled=True, aux=False, toss=False):
    """Only 1:19 or group 18; owner 2, nonair, F=0, +2024 off, R+60=R+84, R lookup=0.

    `toss` is the separately given B+1350. Follow instructions independently of the two verdicts.
    """
    require(
        group in (1, 18) and k in (1, 2) and b.keys.key == 2 and shot.points in (2, 3), 'full expiry fixture'
    )
    take = jumps(k, shot, local, former, b, mark, group, enabled, aux, toss)
    pcs = tuple(p for p, *_ in follow(c.asm(0x4E4270), 0x4E4392, 0x4E59CB, take))
    present = set(pcs)
    eq = shot.value == shot.reference
    r = due(game(k), shot, local, True, b.keys.prev, former, b.held, b.flag, mark, enabled=enabled, aux=aux)
    label, _, v88 = labels(eq, 0, False, b.flag, b.held, local, True)
    ops, clear = effects(shot, local, True, former, b.flag and b.held < 3, enabled, aux, toss)
    require(tuple(CELLS[p] for p in pcs if p in CELLS) == r.stores, 'T order')
    require(
        (0x4E44E3 in present) == r.v88 == v88
        and present & {HIT, MISS, 0x4E4FF7, 0x4E58BF} == {r.peer, r.v110} - {None},
        'scores and v88',
    )
    require(tuple(OPS[p] for p in pcs if p in OPS) == ops and (4 in ops) == r.other, 'aux order')
    require(present & {0x4E5592, 0x4E5876} == {clear} - {None}, 'B+1350 clear')
    (site,) = present & LABELS.keys()
    require(LABELS[site] == label and r.tag == (label == 19), 'first 6 command')
    clocks = present & CLOCKS.keys()
    skip = group == 18 and b.keys.state == 2
    require(
        [CLOCKS[p] for p in clocks] == ([] if skip else [seconds(k)]) and pcs[-1] == 0x4E59C6, 'tail stores'
    )
    return Trail(r, pcs, label, site, ops, clear, next(iter(clocks), None))


class Level(NamedTuple):
    meter: float = 8.0  # R+68
    pending: int = 4  # R+64
    changed: bool = False  # R+80, initialized zero in examples


def delta(value, a, b):
    return single(single(value) * (a * 0.0034000000450760126 + 0.9967) + b * 0.1)


def level(state, unit, inc=None):
    """R+84=0. Stored +52 already consistent, positive small divisor. None is 438EF0."""
    require(0 < unit <= 10000, 'example divisor')
    old = single(state.meter)
    raw = single(old + (state.pending if inc is None else single(inc)))
    y = single(min(raw, 3 * unit))
    require(min(old, y) >= 0, 'nonnegative example')
    q, r = divmod(int(y), unit)
    return raw, r, q, Level(y, 0 if inc is None else state.pending, state.changed or q != int(old) // unit)


def verify(c):
    require(sites(c, 0x4E4270, 0x438E30) == tuple(pc for pc in OPS if pc != 0x4E4F65), 'five indexed sites')
    census(c, {0x438EF0: (0x4E4F65,)})
    instructions(
        c,
        {
            0x4E4411: 'je 0x4e464b',
            0x4E458F: 'push 4',
            0x4E4598: 'call 0x438e30',
            0x4E47E3: 'je 0x4e4879',
            0x4E47FF: 'call 0x438f80',
            0x4E4868: 'push 0xe',
            0x4E4872: 'call 0x49b2a0',
            0x4E4EFF: 'cmp dword ptr [eax + 0x55c], 2',
            0x4E4F06: 'jne 0x4e4f18',
            0x4E4F08: 'push 0',
            0x4E4F11: 'call 0x438e30',
            0x4E4F24: 'cmp dword ptr [edx + 0x55c], 3',
            0x4E4F2B: 'jne 0x4e4f3b',
            0x4E4F2D: 'push 1',
            0x4E4F36: 'call 0x438e30',
            0x4E4F5C: 'je 0x4e4f6a',
            0x4E4F65: 'call 0x438ef0',
            0x4E4F94: 'call 0x5813c0',
            0x4E4F9E: 'je 0x4e510f',
            0x4E5142: 'cmp dword ptr [edx + 0x55c], 2',
            0x4E5149: 'jne 0x4e52cc',
            0x4E517D: 'call 0x53ee00',
            0x4E5187: 'je 0x4e51b1',
            0x4E51D4: 'xor ecx, dword ptr [ebp - 0x42b0]',
            0x4E5207: 'jmp 0x4e52b4',
            0x4E52C2: 'call 0x5def40',
            0x4E52D8: 'cmp dword ptr [edx + 0x55c], 3',
            0x4E5308: 'xor eax, dword ptr [ebp - 0x42e0]',
            0x4E53EB: 'call 0x438f80',
            0x4E53F2: 'je 0x4e550b',
            0x4E5511: 'movzx edx, byte ptr [ecx + 0x573]',
            0x4E551A: 'je 0x4e5599',
            0x4E553D: 'je 0x4e5586',
            0x4E554B: 'movzx ecx, byte ptr [eax + 0x546]',
            0x4E5554: 'je 0x4e5586',
            0x4E5562: 'mov ecx, dword ptr [eax + 0x508]',
            0x4E556C: 'call 0x581290',
            0x4E5576: 'je 0x4e5586',
            0x4E5578: 'push 8',
            0x4E5581: 'call 0x438e30',
            0x4E5592: 'mov byte ptr [ecx + 0x546], 0',
            0x4E5628: 'cmp dword ptr [edx + 0x4f8], 2',
            0x4E562F: 'je 0x4e5687',
            0x4E57E2: 'je 0x4e587d',
            0x4E57E8: 'push 2',
            0x4E57F1: 'call 0x438e30',
            0x4E5819: 'xor edx, dword ptr [ebp - 0x436c]',
            0x4E582C: 'je 0x4e5837',
            0x4E5835: 'jne 0x4e586a',
            0x4E5876: 'mov byte ptr [edx + 0x546], 0',
            0x4E5959: 'cmp dword ptr [eax + 0x4f8], 2',
            0x4E5960: 'je 0x4e59b8',
            0x438E3C: 'mov ecx, dword ptr [eax + 8]',
            0x438E42: 'fild dword ptr [ecx + edx*4]',
            0x438E45: 'fstp dword ptr [ebp - 8]',
            0x438E4E: 'fild dword ptr [eax + 0x48]',
            0x438E51: 'fmul qword ptr [0x1072698]',
            0x438E57: 'fadd qword ptr [0x1072690]',
            0x438E62: 'fild dword ptr [ecx + 0x4c]',
            0x438E65: 'fmul qword ptr [0x1072688]',
            0x438E6D: 'fstp dword ptr [ebp - 4]',
            0x438E76: 'fadd dword ptr [ebp - 4]',
            0x438E7C: 'fstp dword ptr [eax + 0x44]',
            0x438E82: 'call 0x438d70',
            0x438EFA: 'fild dword ptr [eax + 0x40]',
            0x438F00: 'fadd dword ptr [ecx + 0x44]',
            0x438F06: 'fstp dword ptr [edx + 0x44]',
            0x438F0C: 'call 0x438d70',
            0x438F14: 'mov dword ptr [eax + 0x40], 0',
            0x438D7C: 'mov ecx, dword ptr [eax + 0x34]',
            0x438D85: 'mov eax, dword ptr [edx + 0x38]',
            0x438D88: 'imul eax, eax, 3',
            0x438D94: 'fld dword ptr [ecx + 0x44]',
            0x438D97: 'fcompp',
            0x438D9E: 'jne 0x438db5',
            0x438DB2: 'fstp dword ptr [ecx + 0x44]',
            0x438DBB: 'call 0xfe0cf0',
            0xFE0D05: 'cvttsd2si eax, qword ptr [esp]',
            0x438DC4: 'idiv dword ptr [ecx + 0x38]',
            0x438DD6: 'xor ecx, dword ptr [ebp - 8]',
            0x438DDC: 'mov dword ptr [edx + 0x30], ecx',
            0x438DE5: 'call 0xfe0cf0',
            0x438DEE: 'idiv dword ptr [ecx + 0x38]',
            0x438E00: 'xor ecx, dword ptr [ebp - 0x10]',
            0x438E06: 'mov dword ptr [edx + 0x34], ecx',
            0x438E18: 'je 0x438e24',
            0x438E1D: 'mov dword ptr [eax + 0x50], 1',
        },
    )
    witnesses(
        c,
        {
            208075: '438E30',
            208083: '1350',
            208133: '581290',
            208293: '1395',
            208298: '1350',
            208299: '1288',
            208301: '8',
            208303: '438E30',
            208305: '1350',
            208490: '438E30',
            208495: '438E30',
            208503: '438EF0',
            130106: '>=',
            130108: '%',
            130109: '/',
            130113: '80',
            130125: '4 * a2',
            130126: '0.9967',
            130127: '68',
            130148: '64',
            130150: '64',
        },
    )
    reals(c, {0x438E51: 0.0034000000450760126, 0x438E57: 0.9967, 0x438E65: 0.1})


def examples(record):
    rows = table('例', '入', '取值', '這次加', '上限前', '新 +68', '餘', '商', '+80')
    for name, eq, points, toss, base in [
        ('同鍵', 1, 2, 1, 8),
        ('三分', 1, 3, 0, 8),
        ('不等', 0, 2, 1, 8),
        ('近頂', 1, 2, 0, 29),
    ]:
        ops, _ = effects(Shot(eq * 10000, points=points), True, True, True, True, True, True, toss)
        state = Level(base)
        for i, op in enumerate(ops, 1):
            value = {0: 2, 1: 3, 2: -1, 4: 5, 8: 7}.get(op)
            d = delta(value, 1, 0) if value is not None else None
            raw, r, q, last = level(state, 10, d)
            x = number(state.pending if d is None else d)
            record(
                'assist-level',
                name,
                i,
                op,
                value,
                1,
                0,
                10,
                number(state.meter),
                state.pending,
                x,
                number(raw),
                number(last.meter),
                last.pending,
                r,
                q,
                int(last.changed),
            )
            if name != '三分':
                rows.append(
                    row(
                        name,
                        op,
                        state.pending if d is None else value,
                        x,
                        number(raw),
                        number(last.meter),
                        r,
                        q,
                        int(last.changed),
                    )
                )
            state = last
    return rows


def report(c, record, check):
    verify(c)
    rows = table('相等', '本機', '前鍵', '旗', '1395', '1350', '7030 值', '加 T', '按序查 R', '清 1350')
    for pts, eq, local, former, flag, h, aux, toss in product((2, 3), *([range(2)] * 7)):
        s = Shot(eq * 10000, points=pts)
        # Give prev=2 iff the two local questions agree. Otherwise put the passer's key 1 there.
        prev = 2 if local == former else 1
        b = Ball(Possession(2, prev, 3, 4), 0.875, bool(flag))
        t = walk(c, 1, s, local, former, b, 2, enabled=h, aux=aux, toss=toss)
        a = t.result
        record(
            'assist-aux',
            pts,
            eq,
            local,
            former,
            flag,
            h,
            aux,
            toss,
            t.sub,
            int(a.v88),
            a.arg,
            csv(a.stores),
            hx(a.peer),
            hx(a.v110),
            csv(t.ops),
            hx(t.clear),
            int(toss and not t.clear),
            len(t.pcs),
        )
        if (
            aux
            and pts == 2
            and (eq, local, former, flag, h, toss)
            in (
                (1, 1, 1, 1, 1, 1),
                (1, 1, 1, 1, 0, 1),
                (1, 1, 0, 1, 1, 1),
                (1, 0, 1, 1, 1, 1),
                (1, 0, 1, 0, 1, 1),
                (1, 1, 1, 1, 1, 0),
                (0, 0, 1, 1, 1, 1),
                (0, 1, 1, 1, 1, 1),
            )
        ):
            rows.append(
                row(
                    eq,
                    local,
                    former,
                    flag,
                    h,
                    toss,
                    display(a.arg),
                    display(a.stores),
                    display(t.ops),
                    display(hx(t.clear) or None),
                )
            )
    for k, (group, state), eq, pts, local, former, flag, h, aux, toss in product(
        (1, 2), ((18, 1), (18, 2), (18, 3)), range(2), (2, 3), *([range(2)] * 6)
    ):
        # For the full group 18 walk, use fixed readings, not playback inferred from the number.
        b = Ball(Possession(2, 2 if local == former else 1, state, 1), 0.75, bool(flag))
        t = walk(
            c, k, Shot(10000 * eq, points=pts), local, former, b, 0, group=group, enabled=h, aux=aux, toss=toss
        )
        record(
            'assist-other',
            k,
            group,
            state,
            eq,
            pts,
            local,
            former,
            flag,
            h,
            aux,
            toss,
            t.sub,
            *(int(x in t.ops) for x in (4, 0, 1, 2, '另加', 8)),
            hx(t.clear),
            hx(t.clock),
            t.seconds,
        )
    document(
        'extra',
        '同一顆球，另有一個物件讀前鍵兩次',
        [
            [
                '## 兩個物件，不共用條件',
                '',
                '這裡把 `549CA0()` 的回值叫 R，不是 [S 和 T](play-modes.md)。`R+4` 有表示該格非零。`4E4270` 有五處直接呼 `438E30`，括號的數字是**索引**。另有一次 `438EF0`，下表記作「另加」。',
                '',
                '設 Game，F=0、K=1、組 1、隊 0、球主符、種類 1、C+2024 零、球上有非 air 解。T 在、S+3609=2、`R+4` 有、+60=+84、`438F80` 回 0。2 分、秒 .875。「本機」為投者門，「前鍵」為 581290 結果，兩者相同就給前鍵 2，否則給 1；「旗」是 B+1344。',
                *rows,
            ],
            [
                '* 相等且[前鍵窗](assist-records.md)過、投者和前鍵門都過，先 `4E4598` 問 4。這一步沒有讀 +1395 或 +1350。',
                '* 進到 `4E4E20` 後，分值 2/3 會問 0/1，接著才 `4E4F65` 另加。`4E4F94` 還會重問投者；表給前後一致。',
                '* 相等臂尾 **+1395 非零**，若 R+4 有、**B+1350** 非零、前鍵門過，`4E5581` 再問 **8**。不以 +1344 或投者門為條件。+1395 非零走到這段即使沒問 8 也在 `4E5592` 清 +1350。',
                '* 不等臂反而只在投者門過、R+4 有才問 2、`4E5876` 清 +1350。沒有這次另加。',
                '',
                '`assist-aux` 另換 3 分、R+4 零；`assist-other` 固定當前組 18、mark=0、K=1/2、持球秒 .75，比球狀態 1/2/3。兩表逐路核 PE 到 `4E59C6`。只有組 18 且球 2 略回鐘，仍排 2。它們是獨立讀值，並非所有列都能由某個動作自然接出。另查[按檔案段推的前鍵](assist-board.md)。',
            ],
            [
                '## 索引 4 不表示加四',
                '',
                '設 `f` 是存 float。`438E42` 從 R+8 所指表讀 signed DWORD `v`，以 `f(f(v) × (R72 × 0.0034000000450760126 + 0.9967) + R76 × 0.1)` 加到 R+68，存 float。「另加」則加 R+64 的整數，最後清 +64。',
                '',
                '每次各進一次 `438D70`，**先限在 3 × R56 以下或相等**，再取整數對 R56 除，餘、商各 XOR R84 後存 +48、+52。+52 變了就置 +80；這裡沒見變回 0。沒有把 +52 當作 `6702` 取的 +60。',
                '',
                '以下是另給的**算術例**，非資源值：索引 0/1/2/4/8 分別給 2/3/−1/5/7，R56=10、64=4、72=1、76=84=0。初 +68 為 8（近頂給 29），+52 相符、+80=0。取 `FE0D05` 截向零、正除數、非負累計。只算到期段，不代表整回合 R 的所有加減或畫面。',
                *examples(record),
            ],
        ],
        check,
    )
