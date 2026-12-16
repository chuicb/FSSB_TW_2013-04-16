"""Four timing tests, three using the two-distance fan. Keep raw time and the actual operand separate."""

from itertools import product
from math import acos, isfinite, sin
from typing import NamedTuple

from block_drive import DRIVE, reach, window
from block_probe import SHORT
from block_range import Place, band, gate, place
from client import instructions, require, row, table
from client import single as f
from creation_ui import csv
from deny_keys import CALLS
from deny_probe import DT, RECEIVE, TIP, document
from passing_probe import hx
from passing_ranges import neighbor
from passing_timing import LISTS
from releases import query_time
from steal_probe import number
from step_probe import reals

TABLES = {
    'deny-limits': 'group no own fn raw Q delta lower loClosed extra upper hiClosed multiple16',
    'deny-edge': 'group no field center delta read compared low high time space behind side j reason testVA',
    'deny-fan': 'fn K pair position bonus firstDistance dot secondDistance side sideLimit distanceLimit back space j reason',
    'deny-angle': 'case K C2 x7minus2 y z dot d degrees back near core j testVA reason',
}


class Timing(NamedTuple):
    q: float
    shift: float
    low: float
    high: float
    left: bool = False
    right: bool = False
    extra: float | None = None

    def read(self, t):
        return f(f(t) + self.shift)

    def allows(self, t):
        v = self.read(t)
        return (
            (v >= self.low if self.left else v > self.low)
            and (v <= self.high if self.right else v < self.high)
            and (self.extra is None or v > self.extra)
        )


def limits(fn, raw):
    """Only group 7, 11:142 F=0 or group 18. The two ShootOut queries are separate late tests."""
    q = query_time(raw)
    if fn == RECEIVE:
        w = window(raw)
        # 502840 has no additional 0.2 floor. Never call Window.allows here.
        return Timing(w.q, 0, w.low, w.high)
    if fn == DRIVE:
        high = f(q - f(0.1))
        return Timing(q, f(0.2), f(high - f(0.6)), high, extra=f(0.2))
    if fn == TIP:
        return Timing(q, 0, f(0.1), f(0.4), True, True)
    require(fn == SHORT, 'unsupported handler')
    b = band(142)
    return Timing(q, 0, b.start, b.end, right=True)


def ask(clips, fn, g, n, own):
    require((fn, g) in ((RECEIVE, 7), (SHORT, 11), (DRIVE, 18), (TIP, 18)), 'wrong query group')
    q = clips.get((g, n, own))
    require(q is not None or (g, n, own) == (7, 18, 'F'), 'missing lookup')
    return limits(fn, q.event_time(CALLS[fn][1]) if q else None)


def bonus(pair, position):
    """549020 with role != 1. Use the current pair here, not the previous pair."""
    return (1.0 if position in (2, 5, 6) else 0.5) if pair in ((2, 38), (2, 39)) else 0.0


class Test(NamedTuple):
    time: bool
    space: bool
    back: bool
    side: float | None
    reason: str
    draw: int | None

    @property
    def j(self):
        return 1 + int(not self.space) + 2 * int(not self.time)

    @property
    def core(self):
        return self.time and self.space


def fan(fn, w, t, *, d=1, cosine=1, again=None, k=2, locked=False, bounds=None):
    """Tests on +1768 belong to 4FFD50 only. Valid acos input; XZ readings can differ."""
    front = {RECEIVE: 0x502F96, DRIVE: 0x500726, TIP: 0x506E03}
    require(fn in front, 'fan variant')
    d, h, u = map(f, (d, cosine, d if again is None else again))
    require(-1 <= h <= 1 and min(d, u) >= 0 and all(map(isfinite, (d, u, t))), 'finite fan')
    a, b = reach() if bounds is None else bounds
    back = k == 1 and h < 0
    side = f(f(sin(f(acos(h)))) * d)
    time = w.allows(t)
    space = (k == 1 or h >= 0) and 0 <= side <= a and u < b
    for reject, reason in (
        (fn == DRIVE and locked, '1768'),
        (k != 1 and h < 0, '方向'),
        (not 0 <= side <= a, '側距'),
        (not time, '秒'),
        (not u < b, '總距'),
    ):
        if reject:
            return Test(time, space, back, side, reason, None)
    return Test(time, space, back, side, '抽值', front[fn])


FRONT = Place(6.5, 1, 1, False, True, 0)


def three(w, t, p=FRONT, *, jump=40, block=40, extra=0):
    b = band(142, p.far, jump, block, extra)
    r = gate(p, b, t)
    y = w.allows(t)
    x = p.allowed and b.lo <= p.gap <= b.hi
    require(r.core == (x and y), '142 before angle')
    return Test(y, x, p.back, None, r.reason, r.draw)


def check_at(fn, w, t, *, k=2, locked=False):
    return three(w, t) if fn == SHORT else fan(fn, w, t, k=k, locked=locked)


def verify(c):
    instructions(
        c,
        {
            0x53A524: 'call 0x477f30',
            0x53A52B: 'fstp dword ptr [ebp - 8]',
            0x53A531: 'call 0x487d10',
            0x53A539: 'fstp dword ptr [edx]',
            0x53A53E: 'call 0x487d60',
            0x53A574: 'call 0x477f30',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
            0x53A586: 'mov esp, ebp',
            0x53A589: 'ret 0x18',
            0x487D50: 'fld dword ptr [ebp - 8]',
            0x54902A: 'fldz',
            0x549032: 'cmp dword ptr [eax + 0x5a4], 1',
            0x5490EB: 'cmp dword ptr [eax + 0x5dc], 2',
            0x5490FE: 'cmp edx, 0x26',
            0x54910D: 'cmp ecx, 0x27',
            0x549115: 'cmp dword ptr [edx + 0x594], 2',
            0x549121: 'cmp dword ptr [eax + 0x594], 6',
            0x54912D: 'cmp dword ptr [ecx + 0x594], 5',
            0x549136: 'fld1',
            0x54913D: 'fld dword ptr [0x107a8e8]',
            0x549146: 'fld dword ptr [ebp - 4]',
            0x50295E: 'call 0x53a510',
            0x5029BB: 'call 0x53a510',
            0x5029E7: 'fstp dword ptr [ebp - 0x18]',
            0x5029F3: 'call 0xfe0eb6',
            0x5029FB: 'fstp dword ptr [ebp - 0x2c8]',
            0x502A13: 'call 0xfe0e98',
            0x502A1B: 'fstp dword ptr [ebp - 0x2cc]',
            0x502A33: 'fmul dword ptr [ebp - 0x38]',
            0x502A36: 'fstp dword ptr [ebp - 0x58]',
            0x502A81: 'cmp dword ptr [ebp - 0x22c], 1',
            0x502A8A: 'mov dword ptr [ebp - 0x20], 1',
            0x502AA1: 'mov dword ptr [ebp - 0x84], 1',
            0x502ABD: 'mov dword ptr [ebp - 0x20], 1',
            0x502B03: 'call 0x534cf0',
            0x502B08: 'fsub qword ptr [0x107dda8]',
            0x502B0E: 'fstp dword ptr [ebp - 0x1c]',
            0x502B1B: 'fsub qword ptr [0x107e618]',
            0x502B21: 'fstp dword ptr [ebp - 0x1c]',
            0x502B27: 'fsub qword ptr [0x107e420]',
            0x502B2D: 'fstp dword ptr [ebp - 0x60]',
            0x502B36: 'mov byte ptr [ecx + 0x70b], 1',
            0x502B63: 'call 0x502750',
            0x502B6B: 'fstp dword ptr [ebp - 0x80]',
            0x502BAA: 'call 0x502780',
            0x502BBE: 'call 0x549020',
            0x502BC3: 'fadd qword ptr [ebp - 0x2dc]',
            0x502BC9: 'fstp dword ptr [ebp - 0x90]',
            0x502BEA: 'call eax',
            0x502C30: 'call edx',
            0x502C4D: 'call 0x53a560',
            0x502C52: 'fstp dword ptr [ebp - 0x8c]',
            0x502EED: 'cmp dword ptr [ebp - 0x20], 0',
            0x502EF1: 'je 0x503ef6',
            0x502EFA: 'fcomp qword ptr [0x111e340]',
            0x502F02: 'test ah, 1',
            0x502F05: 'jne 0x503ef6',
            0x502F0B: 'fld dword ptr [ebp - 0x58]',
            0x502F0E: 'fld dword ptr [ebp - 0x80]',
            0x502F15: 'test ah, 1',
            0x502F18: 'jne 0x503ef6',
            0x502F1E: 'fld dword ptr [ebp - 0x60]',
            0x502F21: 'fld dword ptr [ebp - 0x34]',
            0x502F28: 'test ah, 0x41',
            0x502F2B: 'jne 0x503ef6',
            0x502F31: 'fld dword ptr [ebp - 0x34]',
            0x502F34: 'fld dword ptr [ebp - 0x1c]',
            0x502F3B: 'test ah, 0x41',
            0x502F3E: 'jne 0x503ef6',
            0x502F44: 'fld dword ptr [ebp - 0x8c]',
            0x502F4A: 'fld dword ptr [ebp - 0x90]',
            0x502F54: 'test ah, 0x41',
            0x502F57: 'jne 0x503ef6',
            0x4FFDF9: 'call 0x4cc180',
            0x4FFFCA: 'cmp dword ptr [ebp - 0x5c], 0x12',
            0x4FFFCE: 'jne 0x4ffff0',
            0x4FFFD9: 'fsub qword ptr [0x107e940]',
            0x4FFFDF: 'fstp dword ptr [ebp - 0x64]',
            0x4FFFE5: 'fadd qword ptr [0x107ddb8]',
            0x4FFFEB: 'fstp dword ptr [ebp - 0x34]',
            0x4FFFEE: 'jmp 0x500008',
            0x5000A4: 'fstp dword ptr [ebp - 0x94]',
            0x500128: 'call 0x53a560',
            0x50012D: 'fstp dword ptr [ebp - 0x90]',
            0x5004CB: 'mov eax, dword ptr [edx + 0x6e8]',
            0x5004DE: 'je 0x500666',
            0x5006A7: 'jne 0x502456',
            0x5006BA: 'jne 0x502456',
            0x5006C3: 'fcomp qword ptr [0x107ddb8]',
            0x5006CE: 'jne 0x502456',
            0x5006E7: 'jne 0x502456',
            0x506189: 'mov dword ptr [eax + 0x5dc], 0x13',
            0x5061B3: 'call 0x4cc180',
            0x506237: 'call 0x53a510',
            0x506294: 'call 0x53a510',
            0x5062CC: 'call 0xfe0eb6',
            0x5062EC: 'call 0xfe0e98',
            0x50630C: 'fmul dword ptr [ebp - 0x28]',
            0x50630F: 'fstp dword ptr [ebp - 0x44]',
            0x506357: 'cmp dword ptr [ebp - 0x474], 1',
            0x506377: 'mov dword ptr [ebp - 0x68], 1',
            0x506390: 'mov dword ptr [ebp - 0x1c], 1',
            0x5063A7: 'call 0x546c20',
            0x5063D9: 'jne 0x506600',
            0x506676: 'call 0x502750',
            0x5066C0: 'call 0x502780',
            0x5066DF: 'fstp dword ptr [ebp - 0x11c]',
            0x506763: 'call 0x53a560',
            0x506768: 'fstp dword ptr [ebp - 0x118]',
            0x506774: 'fstp dword ptr [ebp - 0x84]',
            0x506780: 'fstp dword ptr [ebp - 0x78]',
            0x506794: 'jne 0x50681d',
            0x506B2E: 'cmp dword ptr [ebp - 0x1c], 0',
            0x506B32: 'je 0x508e50',
            0x506B43: 'test ah, 1',
            0x506B46: 'jne 0x508e50',
            0x506B59: 'test ah, 1',
            0x506B5C: 'jne 0x508e50',
            0x506B62: 'fld dword ptr [ebp - 0x84]',
            0x506B68: 'fld dword ptr [ebp - 0x24]',
            0x506B6F: 'test ah, 1',
            0x506B72: 'jne 0x508e50',
            0x506B78: 'fld dword ptr [ebp - 0x24]',
            0x506B7B: 'fld dword ptr [ebp - 0x78]',
            0x506B82: 'test ah, 1',
            0x506B85: 'jne 0x508e50',
            0x506B8B: 'fld dword ptr [ebp - 0x118]',
            0x506B91: 'fld dword ptr [ebp - 0x11c]',
            0x506B9B: 'test ah, 0x41',
            0x506B9E: 'jne 0x508e50',
            0x4F8F26: 'test ah, 0x41',
            0x4F8F3C: 'test ah, 1',
            0x4F8F48: 'fcomp qword ptr [0x107e430]',
            0x4F931E: 'cmp ecx, 0x8e',
            0x4F9388: 'call 0x53de10',
            0x4F949E: 'cmp dword ptr [ebp - 0x78], 0',
            0x4F94B6: 'fcomp qword ptr [0x107e7c8]',
            0x4F94BE: 'test ah, 5',
            0x4F94C1: 'jp 0x4f94cd',
            0x4F94D4: 'je 0x4f97ee',
            0x4F9773: 'call 0x4cbf20',
        },
    )
    reals(
        c,
        {
            0x502757: 3,
            0x502760: 4,
            0x502766: f(0.008),
            0x50276C: f(0.52),
            0x502787: 1.5,
            0x502790: 1.5,
            0x502798: 4,
            0x50279E: f(0.012),
            0x5027A4: f(1.1),
            0x54913D: 0.5,
            0x502B08: f(0.1),
            0x502B1B: f(0.4),
            0x502B27: f(0.3),
            0x4FFF9E: f(0.1),
            0x4FFFD9: f(0.6),
            0x4FFFE5: f(0.2),
            0x5006C3: f(0.2),
            0x50676E: 0.1,
            0x50677A: 0.4,
            0x4F94B6: 22.5,
        },
    )


def edges(fn, w):
    if fn == SHORT:
        b = band(142, True)
        probes = {'低': w.low, '高': w.high, '最近': b.lo, '最遠': b.hi, '角': 22.5}
    else:
        a, b = reach()
        probes = {'側': a, '總': b, '低': w.low, '高': w.high}
        if w.extra is not None:
            probes['額外'] = w.extra
    for name, center in probes.items():
        for delta in (-1, 0, 1):
            # Probe the stored comparison operand, NOT an inverse of the two rounded additions.
            u = neighbor(center, delta) if center > 0 else -neighbor(-center, -delta) if center else 0.0
            measured = name in ('低', '高', '額外')
            t = u if measured else (0.75 if fn == RECEIVE else 0.125 + w.shift)
            if fn == SHORT:
                d = u if name in ('最近', '最遠') else 1
                p = Place(6.5, d, 1, False, True, u if name == '角' else 0)
                v = three(w, t, p)
            else:
                d = u if name in ('側', '總') else 1
                v = fan(fn, w._replace(shift=0), t, d=d, cosine=int(name != '側'))
            yield name, center, delta, u, t, v


def report(c, clips, record, check):
    verify(c)
    rows = []
    for fn, g, nums in (
        (RECEIVE, 7, (18, 19, 20)),
        (SHORT, 11, (142,)),
        (DRIVE, 18, range(22, 28)),
        (TIP, 18, range(28, 32)),
    ):
        for n, own in product(nums, LISTS):
            q = clips.get((g, n, own))
            raw = q.event_time(CALLS[fn][1]) if q else None
            w = ask(clips, fn, g, n, own)
            slots = tuple(i for i in range(25) if w.allows(i * DT))
            record(
                'deny-limits',
                g,
                n,
                own,
                hx(fn),
                number(raw),
                number(w.q),
                number(w.shift),
                number(w.low),
                int(w.left),
                number(w.extra),
                number(w.high),
                int(w.right),
                csv(slots),
            )
            if own == 'M' or n in (18, 31):
                rows.append(
                    row(
                        f'{g}:{n}',
                        own,
                        hx(fn),
                        number(w.q),
                        number(w.shift),
                        ('[' if w.left else '(')
                        + number(w.low)
                        + ', '
                        + number(w.high)
                        + (']' if w.right else ')'),
                        csv(slots) or '—',
                    )
                )
            if own == 'M' and n in (19, 20, 142, 22, 25, 28):
                for field, a, delta, u, t, r in edges(fn, w):
                    record(
                        'deny-edge',
                        g,
                        n,
                        field,
                        a,
                        delta,
                        u,
                        t,
                        w.low,
                        w.high,
                        int(r.time),
                        int(r.space),
                        int(r.back),
                        r.side,
                        r.j,
                        r.reason,
                        hx(r.draw),
                    )
    for fn, g, n, t in ((RECEIVE, 7, 19, 0.625), (DRIVE, 18, 22, 0.125), (TIP, 18, 28, 0.125)):
        w = ask(clips, fn, g, n, 'M')
        for k, p, pos, (d, h, u) in product(
            (1, 2),
            ((1, 19), (2, 38), (2, 39)),
            (0, 2),
            [(1, 1, 1), (1, 1, 1.5), (2, 1, 1), (1, 0, 1), (0.8, 0, 0.8), (1, -0.75, 1), (1, -1, 1), (0, 0, 0)],
        ):
            add = bonus(p, pos) if fn != TIP else 0.0
            ab = reach(bonus=add)
            v = fan(fn, w, t, d=d, cosine=h, again=u, k=k, bounds=ab)
            record(
                'deny-fan',
                hx(fn),
                k,
                ':'.join(map(str, p)),
                pos,
                add,
                d,
                h,
                u,
                v.side,
                *ab,
                int(v.back),
                int(v.space),
                v.j,
                v.reason,
            )
    angle = []
    for label, k, r, x, y, z in [
        ('正面', 2, 6.5, 1, 0, 0),
        ('抬高', 2, 6.5, 1, 2, 0),
        ('偏側', 2, 6.5, 1, 0, 0.5),
        ('近偏', 2, 6.24, 1, 0, 0.5),
        ('恰界', 2, 6.25, 1, 0, 0.5),
        ('背後', 2, 6.5, -1, 0, 0),
        ('另 K', 1, 6.5, -1, 0, 0),
    ]:
        a = (f(10.5 - r), 0, 0)
        p = place(a, (a[0] + x, y, z), (10.5, 2.9, 0), no=142, k=k)
        u = three(ask(clips, SHORT, 11, 142, 'M'), 0.125, p)
        record(
            'deny-angle',
            label,
            k,
            a[0],
            x,
            y,
            z,
            p.cosine,
            p.gap,
            p.angle,
            int(u.back),
            int(not p.far),
            int(u.core),
            u.j,
            hx(u.draw),
            u.reason,
        )
        angle.append(
            row(label, k, number(p.radius), number(p.gap), number(p.angle) or '—', u.j, hx(u.draw) or u.reason)
        )
    document(
        'gate',
        '四種時間比較，兩道距離',
        [
            [
                '## 時間單獨過關，不代表有這一步',
                '',
                't 是呼 `4CC180` 時對手 +1828。Q 查[防方清單](deny-keys.md)。表列 `u=f(t+加)`，`(` 或 `)` 不含等號。**4FFD50 還要 u>.2f**。末欄是只看時間、給 t=i/16，列 i=0…24 中合格者，未套用離手、換段或清鐘。',
                *table('對手', '防方', '函式', 'Q', '加', 'u 範圍', 'i'),
                *rows,
                '',
                '* `502840`：H=f(f(Q−.1f)−.4f)，L=f(H−.3f)。`4FFD50` 遇組 18 **跳過** `4FFFF0`，H=f(Q−.1f)，L=f(H−.6f)。這兩個 Q 都查 Block。',
                '* `5060C0` 組 18 不走 `11:162`。`4F80F0` 只取無映射 142，F=0。這兩組用固定界，Q 欄是後面另比的 ShootOut，不參與此窗。`deny-edge` 直接改比較用的單精度值（含 u），不反解 t。',
            ],
            [
                '## 反編譯的同一個 v5，其實是兩筆數',
                '',
                '角色 3、P+56=P+76=40、P+320=0、1:19。除 142 之外，`53A510` 以接者為頂點，清 Y 求到框及到防方兩方向的內積 h、初距 d。K≠1 要 h≥0，K=1 允許 h<0 並標背後。',
                '* `0 ≤ f(f(sin(f(acos(h)))) × d) ≤ A`；A=f((P56+3P76)/4 × .008f + .52f)≈.84。h=−1、d=1 時，單精度 π 令側距略負，本算例 K=1 也不過；無域外修正假設。',
                '* `502BAA → 502BC9` 算 B=f(f(1.5(P56+P76)/4 × .012f + 1.1f + P320) + 加值)≈1.46 存 `[ebp−90h]`。`502BEA / 502C30` **重取**雙方位置，`502C4D → 53A560` 清 Y，`53A581 → 487D10` 回長度，`502C52` 存到 `[ebp−8Ch]`。`502F44…57` 要重讀距 **嚴格小於** B，不是 L220377、220384 表面的 v5 跟自己比。`500128 / 506763` 也如此。',
                '* `deny-fan` 分開給 d 及重讀距。`549020` 非持球時當前 2:38/39 才加，位置碼 2/5/6 加 1，其餘 .5。`506189` 已改 19，不代入原姿勢加值。',
            ],
            [
                '## 142：過計次門仍能被角擋',
                '',
                'R=投者到框的水平距離。`deny-angle` 向 +X 的框，t=.125。近、遠兩條[總距式](block-range.md)皆含上下界，P 取同前。R≥6.25 才用 `4F9388 → 53DE10`，不是其他遠投的朝向角。j=1 是時間空間俱過，不保證抽值。',
                *table('讀值', 'K', 'R', 'd', '角', 'j', '首抽或止因'),
                *angle,
            ],
        ],
        check,
    )
