"""The later defender is a new lookup at the receiver. Four clipping rules do not reduce to a single clamp."""

from itertools import product
from typing import NamedTuple

from alley_probe import SHOTS, document
from client import instructions, require, row, table
from client import single as f
from creation_ui import witnesses
from passing_probe import hx
from passing_ranges import neighbor
from steal_probe import number
from step_probe import reals

TABLES = {
    'alley-cover': 'three shot group no angle attack block sub552 family formula input x low high rule factor less after offer23',
    'alley-band': 'min max lowPct highPct position x factor actual',
}


class Person(NamedTuple):
    g: int = 1
    no: int = 23
    angle: float = 0.0
    block: int = 50
    less: float = 0.0

    def family(self):
        if self.g == 1 and self.no in (23, 25, 26) or self.g == 52:
            return '甲'
        if self.g in (4, 21, 1, 2, 19, 29) or (self.g, self.no) == (34, 3):
            return '乙'
        return '外'


class Power(NamedTuple):
    p92: int = 50
    p112: float = 0.0
    p140: float = 0.0
    p88: int = 50
    p196: float = 0.0

    def short(self, shot):
        if shot:
            return 0x49D840, f(f(self.p92) * f(0.19) + f(83.1) + f(self.p140))
        return 0x49D890, f(f(self.p92) * f(0.1) + 89 + f(self.p112))


class Band(NamedTuple):
    low: float
    high: float
    under: float
    over: float

    def scale(self, x):
        if f(x) < self.low:
            return '下', f(self.under / 100)
        if f(x) > self.high:
            return '上', f(self.over / 100)
        return '內', f(x) * f(0.01)


class Effect(NamedTuple):
    site: int | None
    base: float
    x: float | None = None
    band: Band | None = None
    offer: int | None = None
    minus: float = 0.0

    def apply(self):
        if not self.band:
            return '略', 1.0, self.base
        tier, factor = self.band.scale(self.x)
        return tier, factor, f(f(self.base * factor) - self.minus)


def pressure(no, base, power, player, *, three):
    """The caller decides whether 4B637A or 4B6BAA checks this pointer. Angle is the 53DEA0 result."""
    require(no in SHOTS and (not three or no == 142), 'finish and defense arm')
    unchanged = Effect(None, f(base))
    if player is None or player.family() == '外':
        return unchanged
    a = player.family() == '甲'
    special = player.no == 26
    angle = f(player.angle)
    diff = (power.p88 if three else power.p92) + 100 - player.block
    cut = f(player.less)
    if three:
        if a and special and angle < 75:
            return Effect(None, f(base), f(f(diff * f(0.1)) + 5), Band(7.5, 50, 7.5, 50), 0x4B656A)
        # Both are strict. Exactly 22.5 falls into neither branch.
        if angle == 22.5 or angle >= 90:
            return unchanged
        if a:
            band = Band(5, 10, 5, 10) if angle < 22.5 else Band(5, 10, 10, 20)
            return Effect(None, f(base), f(diff * f(0.1)), band, minus=cut)
        band = Band(10, 20, 10, 20) if angle < 22.5 else Band(20, 30, 20, 30)
        return Effect(None, f(base), f(diff * f(0.1) + 10), band)
    if angle >= 60:
        return unchanged
    shot = no in (54, 56)
    if a:
        x = f(diff * 0.5)
        band = Band(20, 90, 20, 90)
        if special:
            x = f(x + (15 if shot else 20))
            low = 30 if shot else 35
            band = Band(low, 95, low, 95)
        return Effect(*power.short(shot), x, band, 0x4B6E07 if shot else None, cut)
    return Effect(
        *power.short(False),
        f(diff * 0.5 + (40 if shot else 30)),
        Band(50, 100, 50, 100) if shot else Band(40, 100, 40, 100),
    )


def verify(c):
    instructions(
        c,
        {
            0x4B60BC: 'call 0x53ad80',
            0x4B60C1: 'mov dword ptr [ebp - 0xc], eax',
            0x4B637A: 'cmp dword ptr [ebp - 0xc], 0',
            0x4B637E: 'je 0x4b681c',
            0x4B63BE: 'cmp dword ptr [ebp - 0x40], 1',
            0x4B63C8: 'cmp ecx, 0x17',
            0x4B63D1: 'cmp edx, 0x19',
            0x4B63DA: 'cmp eax, 0x1a',
            0x4B63DF: 'cmp dword ptr [ebp - 0x40], 0x34',
            0x4B644C: 'call 0x53dea0',
            0x4B6451: 'fstp dword ptr [ebp - 0x50]',
            0x4B6457: 'fild dword ptr [eax + 0x58]',
            0x4B6463: 'fisub dword ptr [ecx + 0x4c]',
            0x4B6466: 'fmul qword ptr [0x107dda8]',
            0x4B6472: 'fld dword ptr [edx + 0x228]',
            0x4B647F: 'cmp eax, 0x1a',
            0x4B648B: 'fcomp qword ptr [0x107e808]',
            0x4B6496: 'jp 0x4b6574',
            0x4B649F: 'fadd qword ptr [0x107a3b8]',
            0x4B64AB: 'fcomp qword ptr [0x107e568]',
            0x4B64D4: 'jne 0x4b64e4',
            0x4B6555: 'call 0x5813c0',
            0x4B6561: 'push 0x17',
            0x4B656A: 'call 0x438e30',
            0x4B6577: 'fcomp qword ptr [0x107e7c8]',
            0x4B6582: 'jp 0x4b65da',
            0x4B65B0: 'jne 0x4b65c0',
            0x4B65D2: 'fsub dword ptr [ebp - 0x54]',
            0x4B65DD: 'fcomp qword ptr [0x107e7c8]',
            0x4B65E5: 'test ah, 0x41',
            0x4B65E8: 'jne 0x4b664e',
            0x4B65ED: 'fcomp qword ptr [0x107e558]',
            0x4B65F5: 'test ah, 5',
            0x4B65F8: 'jp 0x4b664e',
            0x4B6608: 'jp 0x4b6618',
            0x4B6626: 'jne 0x4b6636',
            0x4B6648: 'fsub dword ptr [ebp - 0x54]',
            0x4B6653: 'cmp dword ptr [ebp - 0x40], 4',
            0x4B6659: 'cmp dword ptr [ebp - 0x40], 0x15',
            0x4B665F: 'cmp dword ptr [ebp - 0x40], 1',
            0x4B6665: 'cmp dword ptr [ebp - 0x40], 2',
            0x4B666B: 'cmp dword ptr [ebp - 0x40], 0x13',
            0x4B6671: 'cmp dword ptr [ebp - 0x40], 0x1d',
            0x4B6677: 'cmp dword ptr [ebp - 0x40], 0x22',
            0x4B6685: 'cmp edx, 3',
            0x4B66F1: 'call 0x53dea0',
            0x4B66FC: 'fild dword ptr [edx + 0x58]',
            0x4B6708: 'fisub dword ptr [eax + 0x4c]',
            0x4B670B: 'fmul qword ptr [0x107dda8]',
            0x4B6711: 'fadd qword ptr [0x111e370]',
            0x4B6728: 'jp 0x4b6777',
            0x4B6738: 'jp 0x4b6748',
            0x4B6756: 'jne 0x4b6766',
            0x4B6782: 'test ah, 0x41',
            0x4B6785: 'jne 0x4b67e2',
            0x4B6795: 'jp 0x4b67e2',
            0x4B67A5: 'jp 0x4b67b5',
            0x4B67C3: 'jne 0x4b67d3',
            0x4B67E8: 'mov dword ptr [ecx + 0x6f4], 0',
            0x4B67FA: 'fstp dword ptr [edx + 0x720]',
            0x4B6BAA: 'cmp dword ptr [ebp - 0xc], 0',
            0x4B6BAE: 'je 0x4b70c3',
            0x4B6C33: 'call 0x53dea0',
            0x4B6C38: 'fcomp qword ptr [0x107e4a8]',
            0x4B6C43: 'jp 0x4b70c3',
            0x4B6C67: 'cmp dword ptr [ebp - 0x78], 1',
            0x4B6C71: 'cmp eax, 0x17',
            0x4B6C7A: 'cmp ecx, 0x19',
            0x4B6C83: 'cmp edx, 0x1a',
            0x4B6C88: 'cmp dword ptr [ebp - 0x78], 0x34',
            0x4B6C95: 'fld dword ptr [eax + 0x228]',
            0x4B6CA2: 'cmp ecx, 0x36',
            0x4B6CAB: 'cmp edx, 0x38',
            0x4B6CB7: 'fild dword ptr [eax + 0x5c]',
            0x4B6CC3: 'fisub dword ptr [ecx + 0x4c]',
            0x4B6CD3: 'fld dword ptr [edx + 0x8c]',
            0x4B6CDF: 'fild dword ptr [eax + 0x5c]',
            0x4B6CE6: 'call 0x49d840',
            0x4B6CF5: 'cmp ecx, 0x1a',
            0x4B6D14: 'jp 0x4b6d24',
            0x4B6D32: 'jne 0x4b6d42',
            0x4B6D61: 'jp 0x4b6d71',
            0x4B6D7F: 'jne 0x4b6d8f',
            0x4B6DA1: 'fsub dword ptr [ebp - 0x7c]',
            0x4B6DF2: 'call 0x5813c0',
            0x4B6DFE: 'push 0x17',
            0x4B6E07: 'call 0x438e30',
            0x4B6E14: 'fild dword ptr [edx + 0x5c]',
            0x4B6E20: 'fisub dword ptr [eax + 0x4c]',
            0x4B6E33: 'fld dword ptr [ecx + 0x70]',
            0x4B6E3C: 'fild dword ptr [edx + 0x5c]',
            0x4B6E43: 'call 0x49d890',
            0x4B6E52: 'cmp eax, 0x1a',
            0x4B6E7E: 'jp 0x4b6e8e',
            0x4B6E9F: 'jne 0x4b6eaf',
            0x4B6EEE: 'jp 0x4b6efe',
            0x4B6F0F: 'jne 0x4b6f1f',
            0x4B6F34: 'fsub dword ptr [ebp - 0x7c]',
            0x4B6F3F: 'cmp dword ptr [ebp - 0x78], 4',
            0x4B6F45: 'cmp dword ptr [ebp - 0x78], 0x15',
            0x4B6F4B: 'cmp dword ptr [ebp - 0x78], 1',
            0x4B6F51: 'cmp dword ptr [ebp - 0x78], 2',
            0x4B6F57: 'cmp dword ptr [ebp - 0x78], 0x13',
            0x4B6F5D: 'cmp dword ptr [ebp - 0x78], 0x1d',
            0x4B6F63: 'cmp dword ptr [ebp - 0x78], 0x22',
            0x4B6F71: 'cmp ecx, 3',
            0x4B6F7E: 'cmp edx, 0x36',
            0x4B6F87: 'cmp eax, 0x38',
            0x4B6F9F: 'fisub dword ptr [edx + 0x4c]',
            0x4B6FB8: 'fld dword ptr [eax + 0x70]',
            0x4B6FC8: 'call 0x49d890',
            0x4B6FE4: 'jp 0x4b6ff4',
            0x4B7005: 'jne 0x4b7015',
            0x4B703B: 'fisub dword ptr [eax + 0x4c]',
            0x4B7054: 'fld dword ptr [ecx + 0x70]',
            0x4B7064: 'call 0x49d890',
            0x4B7080: 'jp 0x4b7090',
            0x4B70A1: 'jne 0x4b70b1',
        },
    )
    reals(
        c,
        {
            0x4B645A: 100,
            0x4B6466: f(0.1),
            0x4B648B: 75,
            0x4B649F: 5,
            0x4B64AB: 7.5,
            0x4B64BB: f(0.075),
            0x4B64C9: 50,
            0x4B64D9: 0.5,
            0x4B64EA: f(0.01),
            0x4B6577: 22.5,
            0x4B6587: 5,
            0x4B6597: f(0.05),
            0x4B65A5: 10,
            0x4B65B5: f(0.1),
            0x4B65C6: f(0.01),
            0x4B65DD: 22.5,
            0x4B65ED: 90,
            0x4B65FD: 5,
            0x4B660D: f(0.1),
            0x4B661B: 10,
            0x4B662B: f(0.2),
            0x4B663C: f(0.01),
            0x4B66FF: 100,
            0x4B670B: f(0.1),
            0x4B6711: 10,
            0x4B671D: 22.5,
            0x4B672D: 10,
            0x4B673D: f(0.1),
            0x4B674B: 20,
            0x4B675B: f(0.2),
            0x4B676C: f(0.01),
            0x4B677A: 22.5,
            0x4B678A: 90,
            0x4B679A: 20,
            0x4B67AA: f(0.2),
            0x4B67B8: 30,
            0x4B67C8: f(0.3),
            0x4B67D9: f(0.01),
            0x4B6C38: 60,
            0x4B6CBA: 100,
            0x4B6CC6: 0.5,
            0x4B6CFD: 15,
            0x4B6D09: 30,
            0x4B6D19: f(0.3),
            0x4B6D27: 95,
            0x4B6D37: f(0.95),
            0x4B6D48: f(0.01),
            0x4B6D56: 20,
            0x4B6D66: f(0.2),
            0x4B6D74: 90,
            0x4B6D84: f(0.9),
            0x4B6D95: f(0.01),
            0x4B6E17: 100,
            0x4B6E23: 0.5,
            0x4B6E61: 20,
            0x4B6E73: 35,
            0x4B6E83: f(0.35),
            0x4B6E94: 95,
            0x4B6EA4: f(0.95),
            0x4B6EB8: f(0.01),
            0x4B6EE3: 20,
            0x4B6EF3: f(0.2),
            0x4B6F04: 90,
            0x4B6F14: f(0.9),
            0x4B6F28: f(0.01),
            0x4B6F96: 100,
            0x4B6FA2: 0.5,
            0x4B6FA8: 40,
            0x4B6FD9: 50,
            0x4B6FE9: 0.5,
            0x4B6FFA: 100,
            0x4B700A: 1,
            0x4B701E: f(0.01),
            0x4B7032: 100,
            0x4B703E: 0.5,
            0x4B7044: 30,
            0x4B7075: 40,
            0x4B7085: f(0.4),
            0x4B7096: 100,
            0x4B70A6: 1,
            0x4B70BA: f(0.01),
        },
    )
    witnesses(
        c,
        {
            187031: '53DEA0',
            187255: '549CA0',
            187261: '23',
            187274: '53DEA0',
            187732: '53DEA0',
            187751: '52',
            187756: '228h',
            187770: '4Ch',
            187783: '49D840',
            187892: '23',
            187920: '49D890',
            188037: '34',
            188064: '49D890',
        },
    )


def report(c, record, check):
    verify(c)
    rows = []
    bands = set()
    rivals = (
        (1, 23),
        (1, 25),
        (1, 26),
        (52, 1),
        (52, 26),
        (4, 25),
        (21, 1),
        (1, 19),
        (2, 1),
        (19, 1),
        (29, 1),
        (34, 3),
        (34, 4),
        (28, 1),
    )
    for (g, m), (three, no), angle in product(
        rivals,
        [(0, n) for n in SHOTS] + [(1, 142)],
        (0, neighbor(22.5, -1), 22.5, neighbor(22.5, 1), 59, 60, 74, 75, 89, 90),
    ):
        p = Person(g, m, angle, less=2)
        d = pressure(no, 40, Power(), p, three=three)
        rule, factor, v = d.apply()
        lo = hi = None
        if d.band:
            bands.add(d.band)
            lo, hi = d.band[:2]
        record(
            'alley-cover',
            three,
            no,
            g,
            m,
            format(angle, '.9g'),
            50,
            50,
            2,
            p.family(),
            hx(d.site),
            number(d.base),
            number(d.x),
            lo,
            hi,
            rule,
            format(factor, '.10g'),
            d.minus,
            number(v),
            hx(d.offer),
        )
        if (g, m) in ((1, 23), (1, 26), (34, 3)) and (
            (not three and no == 64 and angle == 0) or (three and angle in (0, 22.5, 59, 75))
        ):
            rows.append(
                row(
                    no,
                    f'{g}:{m}',
                    angle,
                    p.family(),
                    hx(d.site) or '—',
                    number(d.x) or '—',
                    format(factor, '.6g'),
                    d.minus,
                    number(v),
                    hx(d.offer) or '—',
                )
            )
    for band in sorted(bands):
        for i, x in enumerate([neighbor(t, k) for t in band[:2] for k in (-1, 0, 1)]):
            rule, y = band.scale(x)
            record('alley-band', *band, i, format(x, '.9g'), format(y, '.10g'), rule)
    document(
        'cover',
        '22.5° 不進兩側，卻還能清接球值',
        [
            [
                '## 先確認問的是誰',
                '',
                '沿[選號](alley-finish.md)。`4B60BC` 再向 **接者**問 `53AD80(1.8,0,−1)`，不是[傳者分類](alley-guard.md)留下的人。以下給這次回人和 `53DEA0` 回角；三分還給已進 `4B637A`。這些是假設的比較輸入，非斷言相鄰浮點值皆有對應座標。',
                '',
                '* 甲：組 1 的 23、25、26，或組 52。乙：其餘組 1、4、21、2、19、29 或 34:3。提到 26 只看號，所以組 52 也可以按號測。兩組外不乘。',
                '* 記 H=操作方 P+92（兩分支）或 +88（三分支），J=對手 P+76。`x` 先由 H+100−J 算出。帶內含兩端，乘 x×.01f，兩側則乘**另讀的常數**。`alley-band` 比較各帶相鄰 float，不能把它寫成一般的 min/max。',
            ],
            [
                '## 兩分支可能換底',
                '',
                '只在角 <60。x=(H+100−J)/2。`54/56` 記投，其餘（包括關旗的 142）記非投。`alley-cover` 的 formula 是這裡的**重算**位址，不是[最先選的式](alley-rate.md)。',
                '',
                '* 甲：投重取 `49D840`，非投重取 `49D890`。帶 20…90。26 改投 x+15、30…95，非投 x+20、35…95。乘後再減對手 P+552。投另可到 `4B6E07`。',
                '* 乙：都重取 `49D890`。投 x+40、帶 50…100，非投 x+30、帶 40…100。不扣 +552。',
            ],
            [
                '## 三分支不換底',
                '',
                '角 22.5 與 90 兩側用 `test ah,5` 和 `41h`，不是一個 if/else。x=(H+100−J)×.1f。',
                '',
                '* 甲的 26 且角 <75 先改 x+5，帶 7.5…50，不扣 +552，可到 `4B656A`。其餘甲：角 <22.5 或 22.5<角<90 才乘，帶都是 5…10，後者的帶外常數卻是 **.1f 和 .2f**。有乘才另扣 +552。',
                '* 乙：x 再加 10，前角帶 10…20、側角帶 20…30。不扣 +552。已從 `4B637A` 進入有人支，即使沒乘，`4B67E8` 仍清 +1780，並清 +1824。',
                '',
                '給進入值 40，H=J=50，兩個近框加值 0，對方 +552=2。「23」列到達[量表來源 23](gauge-source.md)的候選呼點，仍要物件及本機測試。',
                *table('號', '對手', '角', '類', '重算', 'x', '乘', '減', '得', '23'),
                *rows,
            ],
        ],
        check,
    )
