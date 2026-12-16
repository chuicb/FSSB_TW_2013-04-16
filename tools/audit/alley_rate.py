"""Input to the last 4C8F20, not the success list or the score. The three defender queries are independent."""

from itertools import product
from typing import NamedTuple

from alley_cover import Person, Power, pressure
from alley_finish import count_adjust
from alley_probe import SHOTS, document
from client import instructions, require, row, table
from client import single as f
from creation_ui import witnesses
from jumper_draw import compare, limits
from jumper_route import follow
from passing_probe import CHAR, hx, slots
from passing_ranges import neighbor
from passing_skills import draw
from steal_probe import number
from step_probe import reals

TABLES = {
    'alley-base': 'no K pos R cutoff p88 formula base',
    'alley-142': 'K pos R guard C1780 add14 endGroup base factor mark clear1780 modified after14 cap limited plus product result',
    'alley-rate': 'no flag6A44 case area gate count firstVA first mark pre beforeCount adjusted effective B1372 call97 handoff',
    'alley-value': 'no flag6A44 odd raw draw limit passed B1360 B1372',
}


DEFAULT = Power()


def base(no, k, pos, r, p=DEFAULT):
    require(no in SHOTS and r >= 0 and 0 <= pos <= 6, 'selected shot')
    if no != 142:
        return p.short(no not in (53, 55))
    d = f(r)
    far = d > f(7.45 if pos == 6 else 7.1)
    slope = 0.5 if far else 0.42 if k == 1 else 0.45
    site = 0x4B7300 if far else 0x4B7250 if k == 1 else 0x4B7200
    left = (f(10.8) - (2 * d - 5.5 if far else d)) * (f(p.p88) * f(slope) + 10)
    value = (left + (d - 6.25) * f(4.9)) / f(4.55) + f(p.p196)
    return site, f(min(75, value) if site == 0x4B7250 else value)


class Rate(NamedTuple):
    site: int
    base: float
    factor: float | None
    mark: int
    reset: bool
    modified: float
    before: float
    cap: int | None
    limited: float
    plus: float
    gain: float
    result: float
    points: int

    def roll(self, odd, raw, *, enabled=False, l997=0, token=10000):
        h = limits(self.result, enabled, l997).effective
        ok = compare(h, odd, raw)
        return h, ok, token if ok else 0


def rate(
    no,
    *,
    k=2,
    pos=0,
    r=3,
    p=DEFAULT,
    flag=True,
    area=8,
    gate=False,
    count=0,
    first=None,
    near=False,
    bonus=0,
    add14=False,
    extra=0,
    last=None,
):
    """R held fixed across reads here. first = 1.8 cone result, near = 3.0 hit, last = 1.2 result's group."""
    site, h = base(no, k, pos, r, p)
    if no != 142 or not flag:
        v = pressure(no, h, p, first, three=False).apply()[-1]
        _, end = count_adjust(v, gate, area, count)
        return Rate(site, h, None, 0, False, v, v, None, v, 0, 1, end, 2)
    mark = 0
    plus = 0.0
    factor = 1.0
    reset = False
    gain = 1 if last is None else 0.85 if last == 28 else 0.6
    match = bonus in (1, 2)
    if not near and f(r) < 8:
        mark = 3 if match else 1
        plus = f(extra)
        if pos == 4:
            factor = f(1.4 if match else 1.3)
        if pos in (2, 5, 6):
            factor = (108 - p.p88) * f(0.008) + (1.25 if match else f(1.05))
    elif first is not None:
        v = pressure(no, h, p, first, three=True).apply()[-1]
        reset = True
        factor = None
    elif match and f(r) < 8:
        mark = 2
        if pos in (2, 4, 5, 6):
            factor = (108 - p.p88) * f(0.005 if bonus == 1 else 0.008) + f(1.05)
    if factor is not None:
        v = f(h * factor)
    before = f(v + 10) if add14 else v
    cap = 75 if k == 1 else 77
    limited = min(before, float(cap))
    end = f(f(limited + plus) * gain)
    return Rate(site, h, factor, mark, reset, v, before, cap, limited, plus, gain, end, 3)


def walk(c, no, flag, rate):
    """Empty at all three queries, p=0, r=6.5 for 142, no support or other modifiers. K=2."""
    take = set()
    if no == 53:
        take.add(0x4B5EAD)
    elif no != 55:
        take.add(0x4B5EB6)
        if no == 142:
            take.update((0x4B5F19, 0x4B5F3C, 0x4B5FBC))
        else:
            take.add(0x4B5EF8)
    if not flag:
        take.add(0x4B60CB)
    elif no != 142:
        take.add(0x4B60DB)
    if rate.points == 2:
        take.update((0x4B6BAE, 0x4B70E0))
        test, pick, call = 0x4B7139, 0x4B7156, 0x4B71C9
    else:
        take.update((0x4B61A6, 0x4B62D1, 0x4B6309, 0x4B69DC, 0x4B6A4E, 0x4B6A6F, 0x4B6AB5))
        test, pick, call = 0x4B6B0F, 0x4B6B2C, 0x4B6BA0
    route = list(follow(c.asm(0x4B5B90), 0x4B5E9D, 0x4B71CE, take))
    require([va for va, o, a, _ in route if o == 'call' and a == '0x4c8f20'] == [test], 'one last test')
    require(
        {test, pick, call} <= {va for va, *_ in route}
        and any(a == hex(rate.site) for _, o, a, _ in route if o == 'call'),
        'base and handoff',
    )
    return hx(pick), hx(call)


def verify(c):
    slots(c, CHAR, {97: 0x4CBED0})
    instructions(
        c,
        {
            0x4B5EAA: 'cmp ecx, 0x35',
            0x4B5EB3: 'cmp edx, 0x37',
            0x4B5EC5: 'fld dword ptr [ecx + 0x70]',
            0x4B5ED7: 'fild dword ptr [eax + 0x5c]',
            0x4B5EDE: 'call 0x49d890',
            0x4B5EE6: 'fstp dword ptr [ebp - 0x14]',
            0x4B5EF2: 'cmp ecx, 0x8e',
            0x4B5F04: 'call 0x53b480',
            0x4B5F09: 'fstp dword ptr [ebp - 0x20]',
            0x4B5F12: 'cmp dword ptr [edx + 0x594], 6',
            0x4B5F1B: 'fld dword ptr [0x107e8bc]',
            0x4B5F26: 'fld dword ptr [0x107e8b8]',
            0x4B5F2F: 'fld dword ptr [ebp - 0x20]',
            0x4B5F32: 'fld dword ptr [ebp - 0x24]',
            0x4B5F35: 'fcompp',
            0x4B5F39: 'test ah, 5',
            0x4B5F3C: 'jp 0x4b5f7e',
            0x4B5F4B: 'fld dword ptr [ecx + 0xc4]',
            0x4B5F67: 'fild dword ptr [eax + 0x58]',
            0x4B5F6E: 'call 0x4b7300',
            0x4B5FA9: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4B5FB5: 'cmp dword ptr [ebp - 0xa4], 1',
            0x4B5FCB: 'fld dword ptr [ecx + 0xc4]',
            0x4B5FE7: 'fild dword ptr [eax + 0x58]',
            0x4B5FEE: 'call 0x4b7250',
            0x4B6008: 'fld dword ptr [edx + 0xc4]',
            0x4B6024: 'fild dword ptr [ecx + 0x58]',
            0x4B602B: 'call 0x4b7200',
            0x4B6045: 'fld dword ptr [eax + 0x8c]',
            0x4B605A: 'fild dword ptr [edx + 0x5c]',
            0x4B6061: 'call 0x49d840',
            0x4B607D: 'mov byte ptr [eax + 0xe19], 0',
            0x49D847: 'fmul qword ptr [0x107e5e8]',
            0x49D84D: 'fadd qword ptr [0x107e5e0]',
            0x49D853: 'fadd dword ptr [ebp + 0xc]',
            0x49D856: 'fstp dword ptr [ebp - 4]',
            0x49D897: 'fmul qword ptr [0x107dda8]',
            0x49D89D: 'fadd qword ptr [0x107e5f8]',
            0x49D8A3: 'fadd dword ptr [ebp + 0xc]',
            0x49D8A6: 'fstp dword ptr [ebp - 4]',
            0x4B7209: 'fsubr qword ptr [0x107e8d8]',
            0x4B7212: 'fmul qword ptr [0x107e8d0]',
            0x4B7218: 'fadd qword ptr [0x111e370]',
            0x4B7223: 'fsub qword ptr [0x107e430]',
            0x4B7231: 'call 0x49d800',
            0x4B723C: 'fdiv qword ptr [0x107e8c8]',
            0x4B7242: 'fadd dword ptr [ebp + 0x10]',
            0x4B7259: 'fsubr qword ptr [0x107e8d8]',
            0x4B7262: 'fmul qword ptr [0x107e8e0]',
            0x4B7281: 'call 0x49d800',
            0x4B728C: 'fdiv qword ptr [0x107e8c8]',
            0x4B7298: 'call 0x4b71f0',
            0x4B729D: 'fcomp qword ptr [ebp - 0x18]',
            0x4B72A5: 'jp 0x4b72b1',
            0x4B72AC: 'fstp qword ptr [ebp - 0x20]',
            0x4B72DC: 'call 0x49d800',
            0x4B72F6: 'fstp dword ptr [ebp - 0x34]',
            0x4B7309: 'fmul qword ptr [0x111e350]',
            0x4B730F: 'fsub qword ptr [0x107e8e8]',
            0x4B7315: 'fsubr qword ptr [0x107e8d8]',
            0x4B731E: 'fmul qword ptr [0x107ab40]',
            0x4B733D: 'call 0x49d800',
            0x4B7348: 'fdiv qword ptr [0x107e8c8]',
            0x4B734E: 'fadd dword ptr [ebp + 0x10]',
            0x4B60C4: 'cmp dword ptr [0x11b6a44], 0',
            0x4B60CB: 'je 0x4b6baa',
            0x4B60D5: 'cmp edx, 0x8e',
            0x4B60DB: 'jne 0x4b6baa',
            0x4B60E1: 'fldz',
            0x4B60F0: 'push 1',
            0x4B610F: 'call 0x53ad80',
            0x4B6164: 'call 0x53a560',
            0x4B6170: 'jne 0x4b637a',
            0x4B6179: 'fcomp qword ptr [0x107ab28]',
            0x4B6184: 'jp 0x4b637a',
            0x4B6190: 'cmp dword ptr [edx + 0x6f4], 1',
            0x4B619F: 'cmp dword ptr [eax + 0x6f4], 2',
            0x4B61B2: 'cmp dword ptr [ecx + 0x594], 4',
            0x4B61D2: 'cmp dword ptr [edx + 0x594], 2',
            0x4B620A: 'cmp dword ptr [edx + 0x594], 6',
            0x4B6242: 'cmp dword ptr [edx + 0x594], 5',
            0x4B629A: 'mov byte ptr [edx + 0xe19], 3',
            0x4B62AC: 'cmp dword ptr [eax + 0x594], 2',
            0x4B62BB: 'cmp dword ptr [ecx + 0x594], 5',
            0x4B62CA: 'cmp dword ptr [edx + 0x594], 6',
            0x4B62DF: 'fild dword ptr [ecx + 0x58]',
            0x4B6302: 'cmp dword ptr [edx + 0x594], 4',
            0x4B633F: 'mov byte ptr [eax + 0xe19], 1',
            0x4B6353: 'call 0x545460',
            0x4B6358: 'fld dword ptr [eax + 8]',
            0x4B635B: 'fstp dword ptr [ebp - 0x2c]',
            0x54546A: 'add eax, 0x878',
            0x54547C: 'mov edx, dword ptr [eax + 8]',
            0x54547F: 'mov dword ptr [ecx + 8], edx',
            0x4B6822: 'cmp dword ptr [eax + 0x6f4], 1',
            0x4B6831: 'cmp dword ptr [ecx + 0x6f4], 2',
            0x4B688B: 'call 0x53a560',
            0x4B68A1: 'jp 0x4b69be',
            0x4B68AD: 'cmp dword ptr [edx + 0x594], 4',
            0x4B68BC: 'cmp dword ptr [eax + 0x6f4], 1',
            0x4B6920: 'cmp dword ptr [edx + 0x594], 6',
            0x4B692F: 'cmp dword ptr [eax + 0x594], 5',
            0x4B693E: 'cmp dword ptr [ecx + 0x594], 2',
            0x4B694D: 'cmp dword ptr [edx + 0x6f4], 1',
            0x4B69B7: 'mov byte ptr [ecx + 0xe19], 2',
            0x4B69D5: 'cmp dword ptr [0x11b6a78], 0',
            0x4B69E4: 'cmp dword ptr [edx + 0x6f8], 0xe',
            0x4B69F0: 'fadd qword ptr [0x111e370]',
            0x4B6A3B: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4B6A47: 'cmp dword ptr [ebp - 0xf4], 1',
            0x4B6A50: 'call 0x4b71f0',
            0x4B6A5A: 'call 0x4b71e0',
            0x4B6A62: 'fld dword ptr [ebp - 0x14]',
            0x4B6A65: 'fld dword ptr [ebp - 0x38]',
            0x4B6A68: 'fcompp',
            0x4B6A6C: 'test ah, 5',
            0x4B6A6F: 'jp 0x4b6a77',
            0x4B6A74: 'fstp dword ptr [ebp - 0x14]',
            0x4B6A7A: 'fadd dword ptr [ebp - 0x2c]',
            0x4B6A7D: 'fstp dword ptr [ebp - 0x14]',
            0x4B6A8A: 'push 1',
            0x4B6AA9: 'call 0x53ad80',
            0x4B6AC9: 'cmp dword ptr [ebp - 0xf8], 0x1c',
            0x4B6AF8: 'mov dword ptr [eax + 0x55c], 3',
            0x4B6B0F: 'call 0x4c8f20',
            0x4B6B26: 'mov edx, dword ptr [eax + 0x184]',
            0x4B6B2C: 'call edx',
            0x4B6B67: 'call 0x53b400',
            0x4B6B76: 'add edx, 0x4bc',
            0x4B6B91: 'movzx eax, byte ptr [ebp - 1]',
            0x4B6B96: 'mov ecx, dword ptr [ebp - 8]',
            0x4B6BA0: 'call 0x4e2e80',
            0x4B70CF: 'mov dword ptr [ecx + 0x55c], 2',
            0x4B70D9: 'cmp dword ptr [0x11b68a4], 0',
            0x4B70E8: 'cmp dword ptr [edx + 0x62c], 8',
            0x4B70F7: 'cmp dword ptr [eax + 0x77c], 6',
            0x4B7106: 'mov dword ptr [ecx + 0x77c], 6',
            0x4B7116: 'fild dword ptr [edx + 0x77c]',
            0x4B711C: 'fmul qword ptr [0x107dda8]',
            0x4B7124: 'fsubrp st(1)',
            0x4B7126: 'fmul dword ptr [ebp - 0x14]',
            0x4B7139: 'call 0x4c8f20',
            0x4B7150: 'mov eax, dword ptr [edx + 0x184]',
            0x4B7156: 'call eax',
            0x4B7191: 'call 0x53b400',
            0x4B71A0: 'add eax, 0x4bc',
            0x4B71BA: 'movzx ecx, byte ptr [ebp - 1]',
            0x4B71BF: 'mov edx, dword ptr [ebp - 8]',
            0x4B71C9: 'call 0x4e2e80',
            0x4CBEF1: 'mov edx, dword ptr [edx + 0x560]',
            0x4CBEF7: 'mov dword ptr [ecx + 0x550], edx',
            0x4CBF08: 'mov dword ptr [ecx + 0x550], 0',
        },
    )
    reals(
        c,
        {
            0x49D803: 4.9,
            0x49D847: f(0.19),
            0x49D84D: f(83.1),
            0x49D897: f(0.1),
            0x49D89D: 89,
            0x4B5F1B: 7.45,
            0x4B5F26: 7.1,
            0x4B71E3: 77,
            0x4B71F3: 75,
            0x4B7209: f(10.8),
            0x4B7212: f(0.45),
            0x4B7218: 10,
            0x4B7223: 6.25,
            0x4B723C: f(4.55),
            0x4B7259: f(10.8),
            0x4B7262: f(0.42),
            0x4B7268: 10,
            0x4B7273: 6.25,
            0x4B728C: f(4.55),
            0x4B72BD: f(0.42),
            0x4B7309: 2,
            0x4B730F: 5.5,
            0x4B7315: f(10.8),
            0x4B731E: 0.5,
            0x4B7324: 10,
            0x4B732F: 6.25,
            0x4B7348: f(4.55),
            0x4B6094: -1,
            0x4B60A0: 1.8,
            0x4B60E7: -1,
            0x4B60F3: 3,
            0x4B6179: 8,
            0x4B61BE: f(1.4),
            0x4B61EA: 108,
            0x4B61F0: f(0.008),
            0x4B61F6: 1.25,
            0x4B6228: f(0.008),
            0x4B6260: f(0.008),
            0x4B62E2: 108,
            0x4B62E8: f(0.008),
            0x4B62EE: f(1.05),
            0x4B630E: f(1.3),
            0x4B6896: 8,
            0x4B68DA: f(0.005),
            0x4B68E0: f(1.05),
            0x4B6903: f(0.008),
            0x4B696B: f(0.005),
            0x4B6994: f(0.008),
            0x4B69F0: 10,
            0x4B6A81: -1,
            0x4B6A8D: 1.2,
            0x4B6AD5: 0.85,
            0x4B6AE3: 0.6,
            0x4B711C: f(0.1),
        },
    )
    witnesses(
        c,
        {
            186858: '53',
            186869: '49D890',
            186917: '4B7250',
            186936: '4B7200',
            186956: '4B7300',
            186971: '49D840',
            186987: '6A44',
            187504: '3609',
            187607: '545460',
            187620: '1784',
            187698: '1372',
            187712: '4E2E80',
            188184: '1372',
            188213: '4E2E80',
            197232: '1376',
        },
    )
    for head in (0x4B6B2E, 0x4B7158):
        instructions(c, {head + 2 * i: 'push 0' for i in range(6)})


def report(c, record, check):
    verify(c)
    for no, k, pos, a in product(SHOTS, (1, 2), (0, 6), (50, 180)):
        edge = 7.45 if pos == 6 else 7.1
        for d in (6.5, neighbor(edge, -1), f(edge), neighbor(edge, 1), 8):
            fn, h = base(no, k, pos, d, Power(p88=a))
            record(
                'alley-base',
                no,
                k,
                pos,
                format(d, '.9g'),
                number(f(edge)) if no == 142 else '',
                a,
                hx(fn),
                number(h),
            )
    detail = []
    for k, pos, d, g, b, add, last in product(
        (1, 2), range(7), (6.5, 8), ('空', '近', '前'), (0, 1, 2), (0, 1), (None, 28, 1)
    ):
        u = rate(
            142,
            k=k,
            pos=pos,
            r=d,
            bonus=b,
            add14=add,
            first=Person(angle=45) if g == '前' else None,
            near=g != '空',
            last=last,
            extra=7,
        )
        record(
            'alley-142',
            k,
            pos,
            d,
            g,
            b,
            add,
            last,
            number(u.base),
            '' if u.factor is None else format(u.factor, '.10g'),
            u.mark,
            int(u.reset),
            number(u.modified),
            number(u.before),
            u.cap,
            number(u.limited),
            number(u.plus),
            u.gain,
            number(u.result),
        )
        if k == 2 and d == 6.5 and pos == 5 and (b, add) in ((0, 0), (1, 1)):
            detail.append(
                row(
                    g,
                    b,
                    add,
                    last or '無',
                    u.mark,
                    number(u.modified),
                    number(u.before),
                    number(u.limited),
                    u.plus,
                    number(u.result),
                )
            )
    rows = []
    for no, flag in product(SHOTS, (0, 1)):
        if not flag and no != 142:
            continue
        for name, opt in [
            ('空', {}),
            ('多次', {'gate': True, 'count': 8}),
            ('前26', {'first': Person(1, 26, 0), 'near': True, 'last': 1}),
        ]:
            u = rate(no, r=6.5 if no == 142 else 3, flag=flag, **opt)
            calls = walk(c, no, flag, u) if name == '空' else ('', '')
            h = limits(u.result).effective
            record(
                'alley-rate',
                no,
                flag,
                name,
                8,
                int(bool(opt.get('gate'))),
                opt.get('count', 0),
                hx(u.site),
                number(u.base),
                u.mark,
                number(u.modified),
                number(u.before),
                number(u.result),
                number(h),
                u.points,
                *calls,
            )
            if name != '空':
                continue
            rows.append(row(no, flag, hx(u.site), number(u.base), u.mark, number(h), u.points, *calls))
            for odd, raw in product((0, 1), (0, 5000, 10000, 20000, 30000, 30500, 30800, 32767)):
                value, ok, b = u.roll(odd, raw)
                record(
                    'alley-value', no, flag, odd, raw, number(draw(raw)), number(value), int(ok), b, u.points
                )
    document(
        'rate',
        '64 叫灌籃，但第一式和 56 相同',
        [
            [
                '## 先取底，再分二分與三分',
                '',
                '從[寫號](alley-finish.md)到 `4E2E80`。給 P+92、P+88 都 50，P+112、140、196 都零。除 142 給 R=6.5 外皆 3。K=2，所有 `53AD80` 都回空，+1780/+1784/+2176 零，68A4、6AF4 關。這些列逐一循 PE 驗取底呼點和最後一次 v97。',
                *table('11 號', '6A44', '第一式', '底', 'S3609', '比較值', 'B1372', 'v97', '套組'),
                *rows,
                '',
                '* 53/55：`49D890` 為 `f(P92×.1f+89+P112)`。54/56/**64**：`49D840` 為 `f(P92×.19f+83.1f+P140)`。注意不是按 `53ECE0` 分。',
                '* 142：令 `z=((10.8f−s)×(P88×a+10)+(R−6.25)×4.9f)/4.55f+P196`。R ≤ 7.1f（位置 6 改 7.45f）取 s=R，K=1 取 a=.42f、先限 75；其他 K 取 a=.45f。超出改 s=2R−5.5、a=.5。`alley-base` 的位置指 C+1428，K=1 是函式內比較，**不代表 K1 選了這個傳球**。',
                '* 先清 S+3609，`4B60BC` 查 1.8。只有 6A44 非零且號 142 才走三分支。其餘算[二分防守](alley-cover.md)，B+1372=2，再依 68A4/區 8 作[計數修正](alley-finish.md)。關旗 142 是換旗後單獨代值，不是沿入口不變。',
            ],
            [
                '## 142 如何過上限',
                '',
                '另取 C+1428=5，+2176=7。給查 3 空、查 3 有但 1.8 空（近）、或兩者都有（前，1:23、45°、對方 +76=50、+552=0）。末次查 1.2 的回人組另給，不要求空間相容。+10 指 6A78 非零且 +1784=14。',
                *table('前查', '1780', '+10', '末組', '3609', '修後', '加後', '限後', '另加', '交測'),
                *detail,
                '',
                '1. `4B610F` 查 3 的 a4=1，跟 1.8 的 0 不同。查空且 R<8，+1780=1/2 寫 3，其他寫 1。位置 4 乘 1.4f/1.3f；2/5/6 乘 `(108−P88)×.008f + (1.25 或 1.05f)`。**只這一支** `545460` 讀 +2176。',
                '2. 否則 1.8 有人，走[三分防守](alley-cover.md)，清 +1780 和 +1824；沒人、+1780=1/2 且 R<8，寫 2，位置 2/4/5/6 乘 `(108−P88)×(.005f 或 .008f)+1.05f`。',
                '3. 先可能加 10；K=1 限 75，其他限 77，**之後**加上保存的 +2176。`4B6AA9` 再查 1.2（a4=1），有回人且組 28 乘 .85，其他組 .6。寫 B+1372=3。',
                '4. 兩支都再 `4C8F20`（[存點與奇偶](jumper-draw.md)），v97 過寫 B+1376，否寫 0 到 B+1360。`alley-value` 給 10000。各推六個 0，`53B400` 回值在 a7，隨後才[套 11、選解](alley-aim.md)。',
            ],
        ],
        check,
    )
