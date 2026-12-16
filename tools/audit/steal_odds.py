"""Stored thresholds before 4CBF20. Check each arithmetic chain against operand widths and origin registers."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import direct
from passing_probe import hx, ins, literal
from room_probe import at
from steal_modes import second
from steal_probe import document, number
from steal_space import band
from step_probe import reals

TABLES = {
    'steal-formulas': 'path firstVA load80 biasVA bias load68 factorVA factor halfVA load420 load424 saveVA home',
    'steal-formula-sites': 'target caller site',
    'steal-odds': 'group no degrees mode6049 AD8 P80 other68 P420 other424 C2172 C2240 branchVA raw min max clamped plus first second',
    'steal-other-odds': 'path sector flag698C mode6049 P80 other68 C2172 C2240 branchVA raw min max clamped plus first second',
}


class Stats(NamedTuple):
    steal: int = 50
    dribble: int = 50
    attack: float = 0
    defense: float = 0
    extra: float = 0
    penalty: bool = False


class Thresholds(NamedTuple):
    branch: int
    raw: float | None
    low: int | None
    high: int | None
    clamped: float | None
    added: float | None
    first: float
    next: float | None


STANDARD = Stats()
# First instruction is the load of C. +80 is the defender's; +68 belongs to the carrier.
FORMULAS = {
    0x51BC4E: ('背框15', 100, 0.30, False, 0xAC),
    0x51BD11: ('背框14', 100, 0.30, False, 0xAC),
    0x51C86A: ('假動作', 100, 0.30, False, 0x11C),
    0x51D82F: ('內6049', 50, 0.30, True, 0x1B0),
    0x51D8F7: ('內AD8', 100, 0.35, False, 0x1B0),
    0x51D93E: ('內其餘', 100, 0.30, False, 0x1B0),
    0x51DA35: ('外6049', 30, 0.30, True, 0x1B0),
    0x51DAFD: ('外AD8', 70, 0.35, False, 0x1B0),
    0x51DB44: ('外其餘', 70, 0.30, False, 0x1B0),
}


def limits(pair):
    if pair[0] == 25:
        if 114 <= pair[1] <= 167:
            return 20, 55
        if pair[1] in (169, 172):
            return 10, 15
        raise ValueError('no ordinary branch for this 25')
    require(pair[0] in (1, 2, 33), 'ordinary group')
    return 15, 45


def amount(pc, s):
    _, bias, ratio, half, _ = FORMULAS[pc]
    main = (s.steal + bias - s.dribble) * single(ratio)
    if half:
        main *= 0.5
    return single(main + single(s.attack) - single(s.defense))


def followup(s):
    return single((single(s.steal) + 99 - single(s.dribble)) * 0.5 + 0.5)


def cuts(route, pair, s=STANDARD, *, angle=None, code=None, mode=1, ad8=0, flag=0):
    """Only for a near result. next is the argument IF the second test is reached, None if absent."""
    if route == '過三':
        return Thresholds(0x51B5F3, None, None, None, None, None, 25 if flag == 1 else 100, None)
    nxt = followup(s)
    if route == '一般':
        lo, hi = limits(pair)
        inside = band(angle)
        pc, _, fn = second(mode, ad8, inside)
        if not fn:
            lo, hi, nxt = 5 if inside else 2, 25, 0.0
        elif ad8:
            lo = hi = None
    elif route == '假動作':
        pc, lo, hi = 0x51C86A, 15, 45
    else:
        require(route == '背框' and code in (0, 14, 15), 'only paired trials')
        pc, lo, hi = {0: (0x51BC3C, None, None), 14: (0x51BD11, 5, 15), 15: (0x51BC4E, 15, 45)}[code]
    raw = amount(pc, s) if pc in FORMULAS else 0.0
    base = raw if lo is None else max(lo, min(raw, hi))
    adjusted = single(base + single(s.extra))
    return Thresholds(
        pc, raw, lo, hi, base, adjusted, single(adjusted * single(0.3)) if s.penalty else adjusted, nxt
    )


def fields(t):
    return (hx(t.branch), *map(number, t[1:]))


def decode(c, pc):
    """Check a complete straight-line expression; registers rotate but producer/consumer links must match."""
    code, i = at(c, pc)
    label, bias, factor, half, home = FORMULAS[pc]

    def load(step, offset):
        va, op, arg = code[i + step]
        r = arg.split(',')[0]
        require(
            r in ('eax', 'edx', 'ecx') and op == 'mov' and arg == f'{r}, dword ptr [ebp - {offset:#x}]', hx(va)
        )
        return r

    def player(step, op, field):
        char = load(step, 0x2A0)
        va, _, arg = code[i + step + 1]
        actor = arg.split(',')[0]
        v = code[i + step + 2][0]
        require(actor in ('eax', 'ecx', 'edx'), 'defender register')
        instructions(
            c, {va: f'mov {actor}, dword ptr [{char} + 0x4e8]', v: f'{op} dword ptr [{actor} + {field:#x}]'}
        )
        return v

    def other(step, op, field):
        holder = load(step, 0x10)
        v = code[i + step + 1][0]
        instructions(c, {v: f'{op} dword ptr [{holder} + {field:#x}]'})
        return v

    def constant(step, op, expected):
        v = code[i + step][0]
        actual, _, kind, x = literal(c, v)
        require((actual, kind, x) == (op, 'd', single(expected)), hx(v))
        return v

    a = player(0, 'fild', 80)
    b = constant(3, 'fadd', bias)
    d = other(4, 'fisub', 68)
    r = constant(6, 'fmul', factor)
    h = constant(7, 'fmul', 0.5) if half else None
    add = player(7 + half, 'fadd', 420)
    sub = other(10 + half, 'fsub', 424)
    store = code[i + 12 + half][0]
    instructions(c, {store: f'fstp dword ptr [ebp - {home:#x}]'})
    return label, hx(pc), hx(a), hx(b), bias, hx(d), hx(r), factor, hx(h), hx(add), hx(sub), hx(store), -home


def verify(c, record):
    direct(
        c,
        'steal-formula-sites',
        {0x51E810: (0x51BE76, 0x51C9CF, 0x51DA13), 0x51E840: (0x51DC19,), 0x51E870: (0x51B5F3,)},
        record,
    )
    for pc in FORMULAS:
        record('steal-formulas', *decode(c, pc))
    instructions(
        c,
        {
            0x51BC3C: 'fldz',
            0x51BC3E: 'fstp dword ptr [ebp - 0xac]',
            0x51BC44: 'cmp dword ptr [ebp - 0x7c], 0xf',
            0x51BC48: 'jne 0x51bd07',
            0x51BC96: 'fcomp qword ptr [0x107e910]',
            0x51BCA1: 'jne 0x51bcb1',
            0x51BCA3: 'fld dword ptr [0x107e90c]',
            0x51BCCF: 'fcomp qword ptr [0x107e740]',
            0x51BCDA: 'jp 0x51bcea',
            0x51BCDC: 'fld dword ptr [0x107f4d4]',
            0x51BD02: 'jmp 0x51bdc5',
            0x51BD07: 'cmp dword ptr [ebp - 0x7c], 0xe',
            0x51BD0B: 'jne 0x51bdc5',
            0x51BD59: 'fcomp qword ptr [0x107e740]',
            0x51BD64: 'jne 0x51bd74',
            0x51BD66: 'fld dword ptr [0x107f4d4]',
            0x51BD92: 'fcomp qword ptr [0x107a3b8]',
            0x51BD9D: 'jp 0x51bdad',
            0x51BD9F: 'fld dword ptr [0x107a640]',
            0x51BDDA: 'call 0x545460',
            0x51BDDF: 'fld dword ptr [eax + 4]',
            0x51BDFD: 'call 0x53f370',
            0x51BE08: 'fadd dword ptr [ebp - 0xa8]',
            0x51BE0E: 'fstp dword ptr [ebp - 0xac]',
            0x51BE1A: 'movzx ecx, byte ptr [eax + 0x8c0]',
            0x51BE23: 'je 0x51be37',
            0x51BE2B: 'fmul qword ptr [0x107e420]',
            0x51BE31: 'fstp dword ptr [ebp - 0xac]',
            0x51BE5C: 'fild dword ptr [eax + 0x44]',
            0x51BE6F: 'fild dword ptr [edx + 0x50]',
            0x51BE76: 'call 0x51e810',
            0x51BE7E: 'fstp dword ptr [ebp - 0xac]',
            0x51C8B2: 'fcomp qword ptr [0x107e910]',
            0x51C8BD: 'jne 0x51c8cd',
            0x51C8BF: 'fld dword ptr [0x107e90c]',
            0x51C8EB: 'fcomp qword ptr [0x107e740]',
            0x51C8F6: 'jp 0x51c906',
            0x51C8F8: 'fld dword ptr [0x107f4d4]',
            0x51C933: 'call 0x545460',
            0x51C938: 'fld dword ptr [eax + 4]',
            0x51C956: 'call 0x53f370',
            0x51C961: 'fadd dword ptr [ebp - 0x118]',
            0x51C967: 'fstp dword ptr [ebp - 0x11c]',
            0x51C973: 'movzx ecx, byte ptr [eax + 0x8c0]',
            0x51C97C: 'je 0x51c990',
            0x51C984: 'fmul qword ptr [0x107e420]',
            0x51C98A: 'fstp dword ptr [ebp - 0x11c]',
            0x51C9B5: 'fild dword ptr [eax + 0x44]',
            0x51C9C8: 'fild dword ptr [edx + 0x50]',
            0x51C9CF: 'call 0x51e810',
            0x51C9D7: 'fstp dword ptr [ebp - 0x11c]',
            0x51D6D5: 'fld dword ptr [0x107e90c]',
            0x51D6DB: 'fstp dword ptr [ebp - 0x194]',
            0x51D6E1: 'fld dword ptr [0x107f4d4]',
            0x51D6E7: 'fstp dword ptr [ebp - 0x190]',
            0x51D6ED: 'cmp dword ptr [ebp - 0x1c], 0x19',
            0x51D6F1: 'jne 0x51d753',
            0x51D6FE: 'call 0x544a30',
            0x51D708: 'je 0x51d724',
            0x51D70A: 'fld dword ptr [0x107f4c0]',
            0x51D710: 'fstp dword ptr [ebp - 0x194]',
            0x51D716: 'fld dword ptr [0x107e480]',
            0x51D71C: 'fstp dword ptr [ebp - 0x190]',
            0x51D722: 'jmp 0x51d753',
            0x51D728: 'cmp eax, 0xa9',
            0x51D72D: 'je 0x51d73b',
            0x51D733: 'cmp ecx, 0xac',
            0x51D739: 'jne 0x51d753',
            0x51D73B: 'fld dword ptr [0x107f4d4]',
            0x51D741: 'fstp dword ptr [ebp - 0x194]',
            0x51D747: 'fld dword ptr [0x107cf14]',
            0x51D74D: 'fstp dword ptr [ebp - 0x190]',
            0x51D87D: 'fcomp qword ptr [0x107e478]',
            0x51D888: 'jne 0x51d898',
            0x51D88A: 'fld dword ptr [0x107e518]',
            0x51D8B6: 'fcomp qword ptr [0x107a3b8]',
            0x51D8C1: 'jp 0x51d8d1',
            0x51D8C3: 'fld dword ptr [0x107a640]',
            0x51D8E9: 'jmp 0x51da21',
            0x51D939: 'jmp 0x51d9f6',
            0x51D986: 'fld dword ptr [ebp - 0x194]',
            0x51D98C: 'fcompp',
            0x51D993: 'jp 0x51d9a3',
            0x51D9B5: 'fstp dword ptr [ebp - 0x1b0]',
            0x51D9C1: 'fld dword ptr [ebp - 0x190]',
            0x51D9C7: 'fcompp',
            0x51D9CE: 'jne 0x51d9de',
            0x51D9F0: 'fstp dword ptr [ebp - 0x1b0]',
            0x51D9F9: 'fild dword ptr [ecx + 0x44]',
            0x51DA0C: 'fild dword ptr [eax + 0x50]',
            0x51DA13: 'call 0x51e810',
            0x51DA21: 'jmp 0x51dc27',
            0x51DA83: 'fcomp qword ptr [0x107e478]',
            0x51DA8E: 'jne 0x51da9e',
            0x51DABC: 'fcomp qword ptr [0x111e350]',
            0x51DAC7: 'jp 0x51dad7',
            0x51DAC9: 'fld dword ptr [0x107a908]',
            0x51DAEF: 'jmp 0x51dc27',
            0x51DB3F: 'jmp 0x51dbfc',
            0x51DB8C: 'fld dword ptr [ebp - 0x194]',
            0x51DB92: 'fcompp',
            0x51DB99: 'jp 0x51dba9',
            0x51DBBB: 'fstp dword ptr [ebp - 0x1b0]',
            0x51DBC7: 'fld dword ptr [ebp - 0x190]',
            0x51DBCD: 'fcompp',
            0x51DBD4: 'jne 0x51dbe4',
            0x51DBF6: 'fstp dword ptr [ebp - 0x1b0]',
            0x51DBFF: 'fild dword ptr [edx + 0x44]',
            0x51DC12: 'fild dword ptr [ecx + 0x50]',
            0x51DC19: 'call 0x51e840',
            0x51DC3C: 'call 0x545460',
            0x51DC41: 'fld dword ptr [eax + 4]',
            0x51DC5F: 'call 0x53f370',
            0x51DC6A: 'fadd dword ptr [ebp - 0x1ac]',
            0x51DC70: 'fstp dword ptr [ebp - 0x1b0]',
            0x51DC7C: 'movzx ecx, byte ptr [eax + 0x8c0]',
            0x51DC85: 'je 0x51dc99',
            0x51DC8D: 'fmul qword ptr [0x107e420]',
            0x51DC93: 'fstp dword ptr [ebp - 0x1b0]',
            0x51DCAE: 'call 0x53f370',
            0x53F370: 'push ebp',
            0x53F371: 'mov ebp, esp',
            0x53F373: 'push ecx',
            0x53F374: 'mov dword ptr [ebp - 4], ecx',
            0x53F377: 'mov esp, ebp',
            0x53F379: 'pop ebp',
            0x53F37A: 'ret 8',
            0x51E814: 'fld dword ptr [ebp + 8]',
            0x51E817: 'fadd qword ptr [0x107e4e0]',
            0x51E81D: 'fsub dword ptr [ebp + 0xc]',
            0x51E820: 'fmul qword ptr [0x107ab40]',
            0x51E826: 'fadd qword ptr [0x107ab40]',
            0x51E82C: 'fstp dword ptr [ebp - 4]',
            0x51E82F: 'fld dword ptr [ebp - 4]',
            0x51E844: 'fld dword ptr [ebp + 8]',
            0x51E847: 'fadd qword ptr [0x107e4e0]',
            0x51E84D: 'fsub dword ptr [ebp + 0xc]',
            0x51E850: 'fmul qword ptr [0x107ab40]',
            0x51E856: 'fadd qword ptr [0x107ab40]',
            0x51E85C: 'fstp dword ptr [ebp - 4]',
            0x51E85F: 'fld dword ptr [ebp - 4]',
        },
    )
    reals(
        c,
        {
            0x51BC96: 45,
            0x51BCA3: 45,
            0x51BCCF: 15,
            0x51BCDC: 15,
            0x51BD59: 15,
            0x51BD66: 15,
            0x51BD92: 5,
            0x51BD9F: 5,
            0x51BE2B: single(0.3),
            0x51C8B2: 45,
            0x51C8BF: 45,
            0x51C8EB: 15,
            0x51C8F8: 15,
            0x51C984: single(0.3),
            0x51D6D5: 45,
            0x51D6E1: 15,
            0x51D70A: 55,
            0x51D716: 20,
            0x51D73B: 15,
            0x51D747: 10,
            0x51D87D: 25,
            0x51D88A: 25,
            0x51D8B6: 5,
            0x51D8C3: 5,
            0x51DA83: 25,
            0x51DABC: 2,
            0x51DAC9: 2,
            0x51DC8D: single(0.3),
            0x51E817: 99,
            0x51E820: 0.5,
            0x51E826: 0.5,
            0x51E847: 99,
            0x51E850: 0.5,
            0x51E856: 0.5,
        },
    )
    require(ins(c, 0x51DA83, 4)[1:] == ('fld', 'dword ptr [0x107e518]'), 'outside clamp at 25')
    witnesses(
        c,
        {
            231065: 'if ( v110 == 15 )',
            231067: 'ORD *)(a1 + 1256) + 80) + 100.0 - (double)*((int *)v128 + 17))',
            231076: 'if ( v30 >= 15.0 )',
            231082: 'else if ( v110 == 14 )',
            231088: 'if ( v103 <= 15.0 )',
            231093: 'if ( v28 >= 5.0 )',
            231102: 'v103 = v103 + *(float *)&v104;',
            231104: 'v103 = v103 * 0.30000001192092896;',
            231109: 'v103 = sub_51E810(v8, v12);',
            231311: 'ORD *)(a1 + 1256) + 80) + 100.0 - (double)*((int *)v128 + 17))',
            231315: 'if ( v84 <= 45.0 )',
            231320: 'if ( v25 >= 15.0 )',
            231328: 'v84 = v84 + *(float *)&v85;',
            231330: 'v84 = v84 * 0.30000001192092896;',
            231335: 'v84 = sub_51E810(v9, v13);',
            231569: 'v61 = 45.0;',
            231570: 'v62 = 15.0;',
            231573: 'if ( sub_544A30(v126) )',
            231575: 'v61 = 55.0;',
            231576: 'v62 = 20.0;',
            231578: 'else if ( v126 == 169 || v126 == 172 )',
            231580: 'v61 = 15.0;',
            231581: 'v62 = 10.0;',
            231636: 'WORD *)(a1 + 1256) + 80) + 30.0 - (double)*((int *)v128 + 17))',
            231641: 'if ( v56 <= 25.0 )',
            231646: 'if ( *(float *)&v19 >= 2.0 )',
            231656: 'WORD *)(a1 + 1256) + 80) + 70.0 - (double)*((int *)v128 + 17))',
            231663: 'WORD *)(a1 + 1256) + 80) + 70.0 - (double)*((int *)v128 + 17))',
            231667: 'if ( v61 >= (double)v56 )',
            231672: 'if ( v62 <= (double)v17 )',
            231680: 'v59 = sub_51E840(v11, v15);',
            231685: 'WORD *)(a1 + 1256) + 80) + 50.0 - (double)*((int *)v128 + 17))',
            231690: 'if ( v56 <= 25.0 )',
            231695: 'if ( *(float *)&v23 >= 5.0 )',
            231705: 'ORD *)(a1 + 1256) + 80) + 100.0 - (double)*((int *)v128 + 17))',
            231712: 'ORD *)(a1 + 1256) + 80) + 100.0 - (double)*((int *)v128 + 17))',
            231716: 'if ( v61 >= (double)v56 )',
            231721: 'if ( v62 <= (double)v21 )',
            231729: 'v59 = sub_51E810(v10, v14);',
            231732: 'v57 = sub_545460((_DWORD *)a1, v33)[1];',
            231734: 'v56 = v56 + *(float *)&v57;',
            231736: 'v56 = v56 * 0.30000001192092896;',
            231738: 'if ( sub_4CBF20(v56, 1) != 0 )',
            231740: 'if ( sub_4CBF20(v59, 1) != 0 )',
            232067: 'return (float)((a1 + 99.0 - a2) * 0.5 + 0.5);',
            232073: 'return (float)((a1 + 99.0 - a2) * 0.5 + 0.5);',
        },
    )


def report(c, record, check):
    verify(c, record)
    samples = (
        STANDARD,
        Stats(1, 99),
        Stats(99, 1),
        Stats(50, 50, 10, 3),
        Stats(50, 50, 100, 0, -2),
        Stats(50, 50, 0, 100, 7),
        Stats(0, 101),
        Stats(101, 0),
    )
    rows = table('對方', 'θ', '6049', 'AD8', '首式', '限幅', '首值', '次值')
    for pair, angle, mode, ad, s, flag in product(
        ((1, 6), (25, 114), (25, 169)), (0, 30, 180), range(2), range(2), samples, range(2)
    ):
        t = cuts('一般', pair, s._replace(penalty=flag), angle=angle, mode=mode, ad8=ad)
        record('steal-odds', *pair, angle, mode, ad, *s[:-1], flag, *fields(t))
        if (
            s == STANDARD
            and not flag
            and angle != 180
            and (pair == (1, 6) and not (mode and ad) or pair[0] == 25 and not mode and not ad)
        ):
            rows.append(
                row(
                    f'{pair[0]}:{pair[1]}',
                    angle,
                    mode,
                    ad,
                    number(t.raw),
                    f'{t.low}…{t.high}' if t.low else '無',
                    number(t.first),
                    number(t.next),
                )
            )
    for (path, code), v, mode, (a, b), extra, penalty in product(
        (('背框', 0), ('背框', 14), ('背框', 15), ('假動作', 14), ('過三', None)),
        (0, 1, 2),
        range(2),
        ((50, 50), (1, 99), (99, 1)),
        (0, 2.5),
        range(2),
    ):
        if path != '過三' and v:
            continue
        t = cuts(path, None, Stats(a, b, 0, 0, extra, penalty), code=code, flag=v, mode=mode)
        record('steal-other-odds', path, code, v, mode, a, b, extra, penalty, *fields(t))
    document(
        'odds',
        '抄截 50 對運球 50：先比幾，再比幾？',
        [
            [
                '## 先假設一般支、距離夠近',
                '',
                '令 s=自己 P+80、d=持球人 P+68，a=自己 P+420、b=對方 P+424，g=自己 C+2172。前兩個是 int，後三個是 float。`f` 表示寫回單精度。`steal-formulas` 從九段連續指令核 P 的來源、整數減項、浮點加減、常數寬度和結果槽。',
                '',
                '原值 `f((s + 偏移 − d) × 係數 + a − b)`；係數 .3f、.35f 都是單精度值延展到 8 B 常數。先套下表上下限得到 u，再 `v=f(u+g)`。若 [+2240](steal-zone.md) 非零，首值用 `f(v × .3f)`，否則 v。沒有再夾回原上下限。',
                '',
                '| 條件 | θ 在 30…180°，偏移／係數 | 其餘 | 限幅 | 第二關若走到 |',
                '| --- | --- | --- | --- | --- |',
                '| 6049 非零 | 50／.3f×½ | 30／.3f×½ | 內 5…25、外 2…25 | **0** |',
                '| 6049 零、AD8 非零 | 100／.35f | 70／.35f | 不夾 | W |',
                '| 兩者零 | 100／.3f | 70／.3f | 一般 15…45；對 25:114…167 用 20…55；25:169、172 用 10…15 | W |',
                '',
                '`W = f((f(s)+99−f(d))×½+½)`。`51E810` 與 `51E840` 算式相同。一般支若 6049 非零兩者都跳過，見[三處存值](steal-modes.md)。下例 s=d=50，a=b=g=0，+2240=0。',
                *rows,
            ],
            [
                '## 不套用一般式的四支',
                '',
                '* 背框：15 用偏移 100、.3f、15…45；14 同式夾 5…15。若碼 0 仍過前置，u 保留 0。假動作用前一種 15…45，不依碼再換。兩支都照加 g、看 +2240，首過再算 W，不看 6049。`steal-other-odds` 固定 a=b=0。',
                '* 滑停：近時直接交值 1，沒有這兩關。過三：只問一次 25 或 100，不讀 s、d 來定這一關，沒有第二關。',
                '* 這些是 `4CBF20` **之前**的數值。`53F370` 在這裡是空函式，不是另一次抽樣。正數低於 4.9f、非正值及時鐘奇偶的差別見[逐次判定](steal-draw.md)。',
            ],
        ],
        check,
    )
