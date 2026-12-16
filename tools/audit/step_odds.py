"""The eighteen tests in the current carrier arm have independent inputs; a cut is not an observed rate."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, string
from passing_probe import hx, ins
from passing_ranges import neighbor
from passing_skills import draw, test_limit
from step_probe import document, reals

TABLES = {
    'step-duel-flags': 'owner array slot P mode bit testVA setVA readVA row name',
    'step-odds': 'power dribble otherPower otherSteal C2248 A B D E E30 E20',
    'step-trials': 'case step callVA value floor odd raw x threshold accepted',
    'step-verdict': 'case path kind F s61 otherF9 otherF58 paired early C2248 tests code targetVA useAngle',
    'step-contacts': 'path noVA groupVA callVA no angleVA useAngle',
    'step-hold': 'K phase role dt before after',
}
ORDINARY = '一般'
# The first index distinguishes success (0) from failure (1) on the first test.
NEXT = (0x490334, 0x490764)
# Only 9, only 58, both: reroll sites in order.
SKILLS = ((0x4904C0, 0x490596, 0x490377), (0x4908F1, 0x4909C7, 0x4907A7))
BOTH = (0x4903EB, 0x49081B)
# B fails, no skill, just 9: pass/fail, just 58: pass/fail, both: pass or 50 yes/no.
CHOICES = (
    (0x4906E7, 0x490694, 0x490518, 0x49056B, 0x4905EE, 0x490641, 0x4903CF, 0x490443, 0x490495),
    (0x490B18, 0x490AC5, 0x490949, 0x49099C, 0x490A1F, 0x490A72, 0x4907FF, 0x490873, 0x4908C6),
)
FACE = ((0x491349, 0x4913E8, 0x4913A1, 0x491440, 0x491493), (0x490F00, 0x490F9F, 0x490F58, 0x490FF7, 0x49104A))
CHECKS = (0x48F9E4, 0x48FA51, 0x48FAE0)
HITS = {
    '53': {0x48FA33: 7, 0x48FAA0: 9, 0x48FB45: 3, 0x48FB8F: 1},
    '指定3': {0x48FF6F: 3},
    ORDINARY: {
        site: number
        for sites, numbers in zip(
            CHOICES, ((2, 1, 1, 11, 1, 16, 1, 16, 11), (4, 3, 3, 12, 3, 17, 3, 17, 12)), strict=True
        )
        for site, number in zip(sites, numbers, strict=True)
    },
    '29': {site: number for sites in FACE for site, number in zip(sites[2:], (10, 9, 8), strict=True)},
}
FLAGS = {
    'S61': (0x541ACA, 0x541B13),
    'F9': (0x490347, 0x4904A2, 0x490777, 0x4908D3),
    'F58': (0x490359, 0x490578, 0x490789, 0x4909A9),
}


class Duel(NamedTuple):
    power: int = 50
    dribble: int = 50
    other_power: int = 50
    other_steal: int = 50
    held: float = 0.0


EVEN = Duel()


class Cuts(NamedTuple):
    first: float
    second: float
    face: float
    shoulder: float


class Trial(NamedTuple):
    site: int
    value: float
    floor: bool
    odd: bool
    raw: int
    x: float
    threshold: float | None
    passed: bool


class Verdict(NamedTuple):
    code: int
    site: int
    angle: bool
    trials: tuple


def hold(value, dt, k, phase, role):
    if k != 1 or phase != 1:
        return value
    if role != 1:
        return 0.0 if value > 0 else value
    return min(3.0, single(value + single(dt)))


def cuts(stats):
    a, d, b, s, t = map(single, stats)
    require(min(a, d, b) > 0, 'positive ability denominators')
    return Cuts(
        single(min(s / d * 7.5 + 7.5, 40)),
        single(min(a / b * 1.875 - single(0.6251), 10)),
        single(min(b / d * 4.5 + 6.5, 25)),
        single(0.3 if t <= 1 else b * 3 / a + t * 10),
    )


def verdict(
    path, inputs, stats=EVEN, *, kind=1, mode=0, upgrade=0, f9=False, f58=False, paired=False, early=False
):
    """Supply each (clock parity, 15-bit sample) at the call where it is used, not per frame."""
    values = iter(inputs)
    log = []

    def accepted(pc, h):
        pair = next(values, None)
        require(pair is not None, 'missing sample at ' + hx(pc))
        odd, raw = pair
        floor = pc not in CHECKS
        x = draw(raw)
        threshold, ok = test_limit(h, odd, x, floor=floor)
        log.append(Trial(pc, h, floor, odd, raw, x, threshold, ok))
        return ok

    def finish(site):
        if site == 0x48FD55:
            return Verdict(25, site, False, tuple(log))
        return Verdict(HITS[path][site], site, site != 0x490495, tuple(log))

    if path == '指定3':
        return finish(0x48FF6F)
    a, b, d, e = cuts(stats)
    if path == '29':
        p, q, hit, stun, miss = FACE[int(early)]
        if accepted(p, d):
            return finish(hit)
        return finish(stun if accepted(q, d) else miss)
    if path == '53':
        if accepted(CHECKS[0], min(e, 30)):
            return finish(0x48FA33)
        if accepted(CHECKS[1], min(e, 30)):
            return finish(0x48FAA0)
        if accepted(CHECKS[2], min(e, 20)):
            return finish(0x48FB8F if paired else 0x48FB45)
        return finish(0x48FD55)
    require(path == ORDINARY, 'no contact test for ' + path)
    forced = kind == 0 and mode in (514, 1026, 4098)
    i = int(not accepted(0x4902E7, 0 if forced else a))
    sites = CHOICES[i]
    if not accepted(NEXT[i], 100 if forced and i else b):
        return finish(sites[0])
    mask = int(f9) + 2 * int(f58)
    if not mask:
        return finish(sites[1])
    if accepted(SKILLS[i][mask - 1], single(20 - upgrade)):
        return finish(sites[2 * mask])
    return finish(sites[2 * mask + 1 + int(mask == 3 and not accepted(BOTH[i], 50))])


def verify(c, record):
    instructions(
        c,
        {
            0x4852E7: 'call 0x5487f0',
            0x548818: 'mov edx, dword ptr [ecx + 0x1298]',
            0x548821: 'cmp dword ptr [ebp - 8], 1',
            0x548827: 'jmp 0x5488a4',
            0x548832: 'cmp dword ptr [ecx + 0x80], 1',
            0x548839: 'jne 0x5488a4',
            0x54883E: 'cmp dword ptr [edx + 0x5a4], 1',
            0x548845: 'jne 0x548883',
            0x54884A: 'fld dword ptr [eax + 0x8c8]',
            0x548850: 'fadd dword ptr [ebp + 8]',
            0x548856: 'fstp dword ptr [ecx + 0x8c8]',
            0x548870: 'jne 0x548881',
            0x54887B: 'fstp dword ptr [eax + 0x8c8]',
            0x548886: 'fld dword ptr [ecx + 0x8c8]',
            0x548897: 'jne 0x5488a4',
            0x54889E: 'fstp dword ptr [edx + 0x8c8]',
            0x48F677: 'push 4',
            0x48F67F: 'call 0x5417c0',
            0x48F68A: 'fsub dword ptr [ebp - 0x28]',
            0x48F693: 'fadd dword ptr [ebp - 0x28]',
            0x541AB8: 'cmp dword ptr [0x11b6a9c], 0',
            0x541ACA: 'movzx edx, byte ptr [ecx + 0x2dd]',
            0x541AEF: 'call dword ptr [0x106d11c]',
            0x541B13: 'movzx ecx, byte ptr [eax + 0x2dd]',
            0x541B1C: 'je 0x541b27',
            0x4CBF29: 'call 0xb33c60',
            0x4CBF49: 'jp 0x4cbf51',
            0x4CBF51: 'call 0x49d800',
            0x4CBF62: 'cmp dword ptr [ebp + 0xc], 0',
            0x4CBF66: 'je 0x4cbf70',
            0x4CBF86: 'call dword ptr [0x106d110]',
            0x4CBF97: 'je 0x4cbfc2',
            0x4CBFA2: 'fstp dword ptr [ebp + 8]',
            0x4CBFB2: 'jne 0x4cbfc0',
            0x4CBFCF: 'jnp 0x4cbfe3',
            0x4CBFE1: 'jp 0x4cbfef',
        },
    )
    instructions(
        c,
        {
            0x48F97F: 'fld dword ptr [eax + 0x8c8]',
            0x48F98E: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x48F994: 'fild dword ptr [edx + 0x3c]',
            0x48F99B: 'mov eax, dword ptr [ebp - 0x48]',
            0x48F99E: 'fild dword ptr [eax + 0x3c]',
            0x48F9A5: 'call 0x48a190',
            0x48A1A2: 'jp 0x48a1ae',
            0x48A1B7: 'fdiv dword ptr [ebp + 0xc]',
            0x48A1C3: 'faddp st(1)',
            0x48F9CA: 'jne 0x48f9d5',
            0x48F9EE: 'je 0x48fa42',
            0x48FA5B: 'je 0x48faaf',
            0x48FAC6: 'jne 0x48fad1',
            0x48FAEA: 'je 0x48fb9e',
            0x48FAF6: 'call 0x53ec60',
            0x48FB00: 'jne 0x48fb4c',
            0x497FA7: 'fdiv dword ptr [ebp + 0xc]',
            0x497FC1: 'jne 0x497fcd',
            0x497FF7: 'fdiv dword ptr [ebp + 0xc]',
            0x498011: 'jne 0x49801d',
            0x498047: 'fdiv dword ptr [ebp + 0xc]',
            0x498061: 'jne 0x49806d',
            0x498097: 'fdiv dword ptr [ebp + 0xc]',
            0x4980B1: 'jne 0x4980bd',
            0x49027E: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x490284: 'fild dword ptr [edx + 0x44]',
            0x49028B: 'mov eax, dword ptr [ebp - 0x48]',
            0x49028E: 'fild dword ptr [eax + 0x50]',
            0x490295: 'call 0x497fa0',
            0x4902A9: 'cmp dword ptr [ecx + 0x568], 0',
            0x4902B2: 'cmp dword ptr [ebp - 0x24], 0x202',
            0x4902BB: 'cmp dword ptr [ebp - 0x24], 0x1002',
            0x4902C4: 'cmp dword ptr [ebp - 0x24], 0x402',
            0x4902CD: 'fldz',
            0x4902F1: 'je 0x4906f1',
            0x4902F7: 'mov eax, dword ptr [ebp - 0x48]',
            0x4902FA: 'fild dword ptr [eax + 0x3c]',
            0x490307: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x49030D: 'fild dword ptr [edx + 0x3c]',
            0x490314: 'call 0x497ff0',
            0x49033E: 'je 0x49069b',
            0x490344: 'mov ecx, dword ptr [ebp - 0x48]',
            0x490350: 'je 0x49049f',
            0x490362: 'je 0x49049f',
            0x490381: 'je 0x4903d9',
            0x4903F5: 'je 0x49044a',
            0x49044B: 'fldz',
            0x4904AB: 'je 0x490575',
            0x4904CA: 'je 0x49051f',
            0x490581: 'je 0x490648',
            0x4905A0: 'je 0x4905f5',
        },
    )
    instructions(
        c,
        {
            0x4906F4: 'fild dword ptr [ecx + 0x3c]',
            0x490707: 'fild dword ptr [eax + 0x3c]',
            0x49070E: 'call 0x497ff0',
            0x490722: 'cmp dword ptr [ecx + 0x568], 0',
            0x49072B: 'cmp dword ptr [ebp - 0x24], 0x202',
            0x490734: 'cmp dword ptr [ebp - 0x24], 0x1002',
            0x49073D: 'cmp dword ptr [ebp - 0x24], 0x402',
            0x49076E: 'je 0x490acc',
            0x490780: 'je 0x4908d0',
            0x490792: 'je 0x4908d0',
            0x4907B1: 'je 0x490809',
            0x490825: 'je 0x49087a',
            0x4908DC: 'je 0x4909a6',
            0x4908FB: 'je 0x490950',
            0x4909B2: 'je 0x490a79',
            0x4909D1: 'je 0x490a26',
            0x490EC9: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x490ECF: 'fild dword ptr [edx + 0x44]',
            0x490ED6: 'mov eax, dword ptr [ebp - 0x48]',
            0x490ED9: 'fild dword ptr [eax + 0x3c]',
            0x490EE0: 'call 0x498040',
            0x490F0A: 'je 0x490f62',
            0x490F6E: 'fild dword ptr [eax + 0x44]',
            0x490F78: 'fild dword ptr [ecx + 0x3c]',
            0x490F7F: 'call 0x498090',
            0x490FA9: 'je 0x490ffe',
            0x491318: 'fild dword ptr [edx + 0x44]',
            0x491322: 'fild dword ptr [eax + 0x3c]',
            0x491329: 'call 0x498040',
            0x491353: 'je 0x4913ab',
            0x4913B7: 'fild dword ptr [eax + 0x44]',
            0x4913C1: 'fild dword ptr [ecx + 0x3c]',
            0x4913C8: 'call 0x498090',
            0x4913F2: 'je 0x491447',
        },
    )
    reals(
        c,
        {
            0x548865: 3,
            0x548875: 3,
            0x54888C: 0,
            0x48F665: 20,
            0x48F66E: 80,
            0x541B1E: 7,
            0x48A197: 1,
            0x48A1A4: 0.3,
            0x48A1B1: 3,
            0x48A1BD: 10,
            0x48F9BF: 30,
            0x48F9CC: 30,
            0x48FABB: 20,
            0x48FAC8: 20,
            0x497FAA: 7.5,
            0x497FB0: 7.5,
            0x497FB6: 40,
            0x497FC3: 40,
            0x497FFA: 1.875,
            0x498000: single(0.6251),
            0x498006: 10,
            0x498013: 10,
            0x49804A: 4.5,
            0x498050: 6.5,
            0x498056: 25,
            0x498063: 25,
            0x49809A: 4.5,
            0x4980A0: 6.5,
            0x4980A6: 25,
            0x4980B3: 25,
            0x4903DC: 50,
            0x49080C: 50,
            0x490746: 100,
        },
    )
    witnesses(
        c,
        {
            167653: '1.0',
            170722: '48A190',
            170728: 'LOBYTE(v2) = sub_4DCCC0(this, *i, 4, 7, v785, v786, v787, v794, v795, v796, v808);',
            170741: '53EC60',
            170959: '0.0',
            170970: '497FF0',
            170971: '514',
            171088: '498040',
            171097: '498090',
            248152: 'SLIPING_UPGRADE1',
            248159: '7.0',
            251787: '2248',
            251789: '3.0',
            251793: '0.0',
        },
    )
    require(
        [string(c, k) for k in (0x541AD5, 0x541AE5, 0x541AEA)]
        == [r'.\FameSkillTest.ini', 'PROB', 'SLIPING_UPGRADE1'],
        'spelling',
    )
    code = [(v, o, z) for v, o, z in c.asm(0x48F5C0) if v < 0x491D81]
    calls = {v for v, o, z in code if (o, z) == ('call', '0x4cbf20')}
    expected = {*CHECKS, 0x4902E7, *NEXT, *SKILLS[0], *SKILLS[1], *BOTH, *FACE[0][:2], *FACE[1][:2]}
    require(calls == expected and len(calls) == 18, '18 tests')
    for site in calls:
        require(ins(c, site, -5)[1:] == ('push', str(int(site not in CHECKS))), hx(site))
    require(
        {v for v, o, z in code if (o, z) == ('call', '0x4dccc0')}
        == {v for entries in HITS.values() for v in entries},
        '29 outcomes',
    )
    for path, entries in HITS.items():
        for site, no in sorted(entries.items()):
            no_pc, op, z = ins(c, site, -6)
            group_pc, op2, y = ins(c, site, -5)
            angle_pc, load, x = ins(c, site, -24)
            use = site != 0x490495
            require(op == op2 == 'push' and int(z, 0) == no and y == '4', hx(site))
            require((load, x) == (('fld', 'dword ptr [ebp - 0x10]') if use else ('fldz', '')), hx(angle_pc))
            record('step-contacts', path, hx(no_pc), hx(group_pc), hx(site), no, hx(angle_pc), int(use))


def flags(c, shop, decoded, record):
    for key, sites in FLAGS.items():
        slot = int(key[1:])
        own = key[0] == 'S'
        p = (672 if own else 736) + slot
        mode = (3 if own else 0) + slot // 32
        bit = decoded[mode][slot]
        line, name = shop[(2 if own else 3, slot)]
        owner = 'C' if own else 'O'
        require(bit.bit == slot % 32 and all(ins(c, v)[2].endswith(f'+ {p:#x}]') for v in sites), key)
        record(
            'step-duel-flags',
            owner,
            key[0],
            slot,
            p,
            mode,
            bit.bit,
            hx(bit.test),
            hx(bit.op),
            csv(map(hx, sites)),
            line,
            name,
        )
        yield row(owner, key, p, f'{mode}:{bit.bit}', name, csv(map(hx, sites)))


def examples(record):
    cases = []

    def example(path, raw, *, odd=0, stats=EVEN, **options):
        result = verdict(path, ((odd, x) for x in raw), stats, **options)
        i = len(cases) + 1
        cases.append((i, result))
        for j, t in enumerate(result.trials, 1):
            record(
                'step-trials',
                i,
                j,
                hx(t.site),
                compact(t.value),
                int(t.floor),
                int(t.odd),
                t.raw,
                compact(t.x),
                '' if t.threshold is None else compact(t.threshold),
                int(t.passed),
            )
        record(
            'step-verdict',
            i,
            path,
            options.get('kind', 1),
            options.get('mode', 0),
            int(bool(options.get('upgrade'))),
            int(options.get('f9', 0)),
            int(options.get('f58', 0)),
            int(options.get('paired', 0)),
            int(options.get('early', 0)),
            compact(single(stats.held)),
            len(result.trials),
            result.code,
            hx(result.site),
            int(result.angle),
        )

    for inputs in ((0, 0), (0, 5000), (5000, 0), (5000, 5000)):
        example(ORDINARY, inputs)
    for h in (0, 7):
        example(ORDINARY, (0, 0, 5000, 0), upgrade=h, f9=True, f58=True)
    for inputs in ((3604,), (3605, 3604), (3605, 3605)):
        example('29', inputs)
    for inputs in ((98,), (99, 98), (99, 99, 98), (99, 99, 99)):
        example('53', inputs)
    example('指定3', (), kind=0, mode=258)
    example('53', (99, 99, 98), paired=True)
    for mode in (514, 1026):
        example(ORDINARY, (0, 32767), kind=0, mode=mode)
    rows = [
        row(i, csv(t.raw for t in r.trials), csv(int(t.passed) for t in r.trials), r.code, hx(r.site))
        for i, r in cases[:13]
    ]
    for h, f9, f58, first, second, third, last in product(
        (0, 7), *((False, True),) * 2, *((0, 32767),) * 2, (0, 5000, 32767), (0, 32767)
    ):
        example(ORDINARY, (first, second, third, last), upgrade=h, f9=f9, f58=f58)
    for odd, early, a, b in product(range(2), range(2), (3604, 3605, 29162, 29163), (0, 32767)):
        example('29', (a, b), odd=odd, early=early)
    for odd, paired, elapsed, a in product(
        range(2), range(2), (1, neighbor(1, 1), 3), (0, 98, 99, 5000, 30000, 32767)
    ):
        example('53', (a, a, a), odd=odd, paired=paired, stats=Duel(held=elapsed))
    require(
        {v.site for i, v in cases} == {v for entries in HITS.values() for v in entries} | {0x48FD55},
        'examples reach every call',
    )
    return rows


def report(c, shop, decoded, record, check):
    verify(c, record)
    for k, phase, role, t in product((1, 2), (1, 4), (1, 2, 3), (0, 1, 2.95, 3)):
        t = single(t)
        record('step-hold', k, phase, role, 0.125, compact(t), compact(hold(t, 0.125, k, phase, role)))
    for a, d, b, s, t in product((10, 50, 90), (10, 50), (10, 50, 90), (10, 50, 90), (1, neighbor(1, 1), 2, 3)):
        values = cuts(Duel(a, d, b, s, t))
        record(
            'step-odds',
            a,
            d,
            b,
            s,
            compact(t),
            *map(compact, (*values, min(values.shoulder, 30), min(values.shoulder, 20))),
        )
    rows = examples(record)
    document(
        'odds',
        '正面撞上：兩次同門檻也不是一次測試',
        [
            [
                '## 先確認是誰的欄位',
                '',
                '[已進角色 1 的跑碰](step-contact.md)。C 是移動者，O 是另一人。下表對讀[技能位元](skill-flags.md)，名稱是商店同號，不靠字面推斷效果。',
                *table('誰', '欄', 'P+', 'mode:bit', '同號名', '讀點'),
                *flags(c, shop, decoded, record),
                '',
                '`48F67F → 5417C0(C,4)` 在列舉前讀一次，正常支 S61 有則 h=7，否則 0；測試支另讀 `SLIPING_UPGRADE1 / PROB`。算出 `20−h` 也有 `80+h`，**下面持球支用前者**。對方兩欄經名單指標讀，不能以[相鄰指令統計](skill-flags.md)為 0 就判定未用。',
            ],
            [
                '## 數值是傳給測試的引數',
                '',
                'a、b 分別是 C、O 的 P60 衝撞力，d=C.P68 運球，s=O.P80 抄截。[能力](abilities.md)代入正數，四者都 50，沒有把等級或技能名稱當數值。',
                *table('記號', '函式', '算式，上限另列', '上限', '例'),
                row('A', '497FA0', 's/d × 7.5 + 7.5', 40, 15),
                row('B', '497FF0', 'a/b × 1.875 − float(.6251)', 10, '1.2499'),
                row('D', '498040、498090', 'b/d × 4.5 + 6.5', 25, 11),
                row('E', '48A190', 't ≤1 時 .3；否則 3b/a + 10t', '30、30、20', 't=1 時 .3'),
                '',
                '`4CBF20` 每次各取一次 [B33C60](passing-skills.md)，x 約為 raw/32767×100。值 ≤0 不通過。正值且第二引數為 1 才至少取 4.9，記有效值 v。時鐘偶：x<v 或 v=100；奇：x≥float(100−v)。逐次時鐘和 raw 未知；不是實測機率。',
            ],
            [
                '## 從測試序列到 4DCCC0 的引數',
                '',
                '* 一般：先 A，後 B（第二引數皆 1）。A 通過／未過分兩欄看。B 未過直接給 2／4。B 過且 O 沒兩旗給 1／3。有旗再測 20−h，過仍給 1／3；不過時只有 F9 給 11／12，只有 F58 給 16／17；兩旗都有再測 50，過如只有 F58，不過如只有 F9。',
                '* C+1384=0 且 F=514、1026 或 4098 時，A 改 0，走失敗側的 B 改 100。**4098 已在更早分支選 3**；不能把局部條件直接當成可達。',
                '* 組 29：第二引數皆 1。先測 D，過給 10，不過再算 D、再測，過給 9，都不過給 8。`11B68A4` 變更角門與呼叫點，兩段公式相同。',
                '* 組 53：第二引數皆 **0**。依序測 min(E,30)、同值、min(E,20)，首過依次給 7、9、[53EC60](step-turn.md) 成立給 1 否則 3。全未過走分離 25，不交 `4DCCC0`。t=C+2248；本表另列 `4852E7 → 5487F0` 在 K1 階段 1 角色 1 累 dt、最多 3；其他角色在相同 K、階段且舊值正才清。',
                '',
                '每次指定偶、t=0，1…4 無旗，5…6 對方兩旗、h=0／7，7…9 對 29，10…13 對 53 且未配對。',
                *table('例', 'raw 依序', '通過', '號', '呼叫點'),
                *rows,
                '',
                '`step-contacts` 逐一核 29 個直接呼叫的組、號和角欄。`490495` 送 **0**，同號 11 的 `49056B` 送 O.v37(0)。**這些還不是最後的動作號**，見[結果改寫](step-result.md)。',
            ],
        ],
        check,
    )
