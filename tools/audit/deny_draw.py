"""First D only. Inputs to 4CBF20, optional branches and 1008 call sites. Do not count 546C20 as a test."""

from itertools import product
from typing import NamedTuple

import block_draw as jumps
import block_drive as drives
from assist_probe import display
from block_drive import DRIVE
from block_prior import text
from block_probe import EMPTY, SHORT
from block_second import strength
from client import instructions, require, row, table
from client import single as f
from creation_ui import csv
from deny_gate import Test
from deny_probe import RECEIVE, TIP, document
from opening_probe import sites, slot
from passing_probe import hx
from steal_probe import number
from step_probe import reals

TABLES = {
    'deny-power': 'fn own60 other60 B1356 other668 K minus effects weak tail base factor before C2180 own308 own392 other116 other144 plus adjusted main',
    'deny-cuts': 'fn use site h odd threshold min max count',
    'deny-draw': 'case fn N K passTime passSpace back locked pool power ultimate index candidate swap rawFirst rawMain rawSide rescue Qno calls sendVA no value tail backField set1341 afterPair',
}


class Power(NamedTuple):
    tail: float | None
    base: float
    factor: float
    before: float
    plus: float
    adjusted: float
    main: float


def power(
    fn,
    own=40,
    other=40,
    *,
    state=0,
    pos=0,
    k=2,
    minus=False,
    weak=False,
    c2180=0,
    p308=0,
    p392=0,
    other116=0,
    other144=0,
):
    """F=0. Only groups 7 and 18: the three arms with a clamped .6 differential."""
    require(fn in (RECEIVE, DRIVE, TIP) and min(own, other) > 0, 'positive P60, not class 1')
    a = min(85.0, max(10.0, f((own + 100 - other) * f(0.6))))
    factor = 1.0
    if state in (1, 2):
        if fn == DRIVE and pos in (0, 1, 3, 4):
            factor = f(0.4)
        if fn == TIP:
            factor = 0.5
    before = f(f(a * factor) - 5 * (minus and fn != RECEIVE))
    add = f(c2180) + f(p392 if fn == DRIVE else p308) - f(other144 if fn == TIP else other116)
    v = f(before + add)
    h = f(v * f(0.3)) if weak else v
    if fn == DRIVE and k == 1:
        h = min(90.0, f(h * f(1.2)))
    return Power(None if fn == TIP else strength(own, other), a, factor, before, add, v, h)


class Call(NamedTuple):
    code: int
    value: int
    tail: int
    back: bool
    site: int
    draws: tuple
    query: int | None = None


def inside(test, n=1, *, code=10, own=40, other=40, first=0, main=0, odd=False, tail_odd=None, **mods):
    """502840. One height-independent tail comparison, then N==5 can skip the main comparison."""
    require(n in (1, 5) and code in (10, 13, 18), '7 case')
    if not test.core:
        return Call(code, 0, -1, False, 0x504150, ())
    h = power(RECEIVE, own, other, **mods)
    tail = int(not jumps.roll(h.tail, first, odd if tail_odd is None else tail_odd).passed)
    draws = (0x502F96,)
    if n == 5:
        return Call(code, 0, -1, False, 0x503360, draws)
    draws += (0x503379,)
    if not jumps.roll(h.main, main, odd).passed:
        return Call(code, 0, -1, False, 0x503EEF, draws)
    # Even when test.back changes the lookup, +44 on the receiver's stack is a literal zero here.
    return Call(code, 2, tail, False, 0x503887, draws)


def dunk(test, *, own=40, other=40, k=2, **options):
    """Stable group 18. Reuse the 4FFD50 call tree only AFTER replacing its main input and excluding 7."""
    a = drives.rate(own, other, k=k)
    h = power(DRIVE, own, other, k=k)
    require(a.tail == h.tail, 'initial comparison')
    lane = drives.Lane(test.back, test.side, '過' if test.draw else test.reason, test.core)
    d = drives.decide(lane, a._replace(main=h.main), will=False, **options)
    require(d.value in (0, 2) and 0x500B82 not in d.draws, 'group 18 rejects retry')
    return Call(d.code, d.value, d.tail, test.back and bool(d.value), d.site, d.draws)


def shot(fn, test, *, code=8, main=0, side=0, odd=False, swap=False, late=False, far=True):
    """11:142 or 18:28..31. F=0, abilities 40, heights 180, B1356=0 and corrections zero."""
    require(fn in (SHORT, TIP) and code in jumps.pool(test.back, True, True, 0), 'class-1 / tip candidate')
    tip = fn == TIP
    at = 0x509217 if tip else 0x4FC5DB
    if not test.core:
        return Call(jumps.fail(code, swap), 0, -1, test.back, at, ())
    h = power(TIP).main if tip else jumps.rate(far, no=142).final
    trials = ()
    ok = False
    if test.draw:
        require(test.draw == (0x506E03 if tip else 0x4F9773 if far else 0x4F9296), 'selected draw')
        trials = (test.draw,)
        ok = jumps.roll(h, main, odd).passed
    val = int(ok and not late)
    n = code if ok else jumps.fail(code, swap)
    if tip:
        # Height can change the vectors, but not the number. Only reached on a surviving value.
        final = n if val else jumps.fail(n, swap)
        if val and n != 18:
            trials += (0x507861,)
    else:
        asked = n != 18
        extra = asked and jumps.roll(jumps.weight(), side, odd).passed
        reply = jumps.style(code, ok, late, extra, swap)
        require((reply.query, reply.value) == (n, val), 'class 1 style')
        final = reply.code
        if asked:
            trials += (0x4FA12B,)
    return Call(final, val, -1, test.back, at, trials, n)


def clean(fn, test, n=1, k=2):
    """Given successful even tests, no flags and first candidate. Single standing example for each branch."""
    if fn == RECEIVE:
        return inside(test, n)
    if fn == DRIVE:
        return dunk(test, k=k)
    return shot(fn, test, code=19 if test.back else 8)


def verify(c):
    slot(c, 'Game', 29, 0xA1D400)
    for fn, pcs in {
        RECEIVE: (0x502F96, 0x503379),
        TIP: (0x506E03, 0x507861),
        DRIVE: (0x500726, 0x500ACC, 0x500B82, 0x50124F, 0x501E84),
        SHORT: (0x4F9296, 0x4F9773, 0x4FA12B),
    }.items():
        require(sites(c, fn, 0x4CBF20) == pcs, '4CBF20 list')
    instructions(
        c,
        {
            0x502F69: 'fild dword ptr [eax + 0x3c]',
            0x502F6F: 'fidiv dword ptr [ecx + 0x3c]',
            0x502F72: 'fmul qword ptr [0x107e450]',
            0x502F78: 'fsub qword ptr [0x107e448]',
            0x502F84: 'push 1',
            0x502FA0: 'je 0x502fae',
            0x502FA2: 'mov dword ptr [ebp - 0x9c], 0',
            0x502FAE: 'mov dword ptr [ebp - 0x9c], 1',
            0x502FC4: 'fild dword ptr [ecx + 0x3c]',
            0x502FD0: 'fisub dword ptr [edx + 0x3c]',
            0x502FD3: 'fmul qword ptr [0x107e940]',
            0x502FE5: 'fcomp qword ptr [0x111e370]',
            0x503006: 'fcomp qword ptr [0x107ea30]',
            0x503034: 'call 0x545460',
            0x503039: 'fld dword ptr [eax + 0xc]',
            0x503078: 'fld dword ptr [edx + 0x134]',
            0x503087: 'fld dword ptr [eax + 0x74]',
            0x5030A2: 'fsub dword ptr [ebp - 0x98]',
            0x5030B4: 'movzx edx, byte ptr [ecx + 0x8c0]',
            0x5030C5: 'fmul qword ptr [0x107e420]',
            0x5030EC: 'call 0x4cc1a0',
            0x5030F1: 'cmp eax, 5',
            0x5030F4: 'jne 0x503367',
            0x50326A: 'mov dword ptr [ecx + 0x6d0], 0',
            0x50327A: 'mov byte ptr [edx + 0x70b], 0',
            0x5032AC: 'push -1',
            0x503360: 'call eax',
            0x503367: 'push 1',
            0x503383: 'je 0x503c89',
            0x5033B3: 'mov byte ptr [eax + edx + 2], cl',
            0x5033BD: 'mov dword ptr [ecx + 0x6d0], 2',
            0x5033DF: 'mov eax, 1',
            0x5033E4: 'test eax, eax',
            0x5033E6: 'je 0x50388e',
            0x5037CA: 'push 0',
            0x5037CC: 'push 0',
            0x5037CE: 'mov edx, dword ptr [ebp - 0x9c]',
            0x5037D4: 'push edx',
            0x50384C: 'push 0x13',
            0x503887: 'call eax',
            0x503DF9: 'mov dword ptr [ecx + 0x6d0], 0',
            0x503E09: 'mov byte ptr [edx + 0x70b], 0',
            0x503E3B: 'push -1',
            0x503EEF: 'call eax',
            0x50405A: 'mov dword ptr [eax + 0x6d0], 0',
            0x50406A: 'mov byte ptr [ecx + 0x70b], 0',
            0x50409C: 'push -1',
            0x504150: 'call eax',
            0x5005AD: 'push 0',
            0x5005AF: 'push 0',
            0x501829: 'setne cl',
            0x50182F: 'push edx',
            0x501830: 'push 0',
            0x5020FD: 'setne al',
            0x502103: 'push ecx',
            0x50210B: 'setne dl',
            0x502111: 'push eax',
            0x502395: 'push 0',
            0x502397: 'push 0',
            0x50266B: 'push 0',
            0x50266D: 'push 0',
            0x500732: 'mov dword ptr [ebp - 0xa0], 0',
            0x50073E: 'mov dword ptr [ebp - 0xa0], 1',
            0x500751: 'mov dword ptr [ebp - 0xa0], 1',
            0x5007C8: 'cmp dword ptr [ebp - 0x5c], 0x12',
            0x5007CC: 'jne 0x500835',
            0x5007E9: 'fmul qword ptr [0x107e940]',
            0x5007FB: 'fcomp qword ptr [0x111e370]',
            0x50081C: 'fcomp qword ptr [0x107ea30]',
            0x500875: 'fmul qword ptr [0x107e618]',
            0x5008AC: 'fld dword ptr [0x107a8b4]',
            0x500904: 'fmul qword ptr [0x107e618]',
            0x50096A: 'fsub qword ptr [0x107a3b8]',
            0x5009DB: 'fld dword ptr [edx + 0x188]',
            0x5009EA: 'fld dword ptr [eax + 0x74]',
            0x500A28: 'fmul qword ptr [0x107e420]',
            0x500A6B: 'cmp dword ptr [ebp - 0x360], 1',
            0x500A7A: 'fmul qword ptr [0x107ea70]',
            0x500A8C: 'fcomp qword ptr [0x107e558]',
            0x500AD6: 'je 0x501e2a',
            0x500B1C: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x500B28: 'cmp dword ptr [ebp - 0x364], 0x12',
            0x500B2F: 'je 0x50108e',
            0x501094: 'mov dword ptr [ecx + 0x6d0], 2',
            0x5010C9: 'call 0x546c20',
            0x5010DB: 'cmp edx, 0x12',
            0x5010DE: 'jne 0x50123d',
            0x50123D: 'push 1',
            0x50124F: 'call 0x4cbf20',
            0x501832: 'mov eax, dword ptr [ebp - 0xa0]',
            0x501E34: 'cmp dword ptr [0x11b6af8], 0',
            0x501E49: 'movzx eax, byte ptr [edx + 0x332]',
            0x501E73: 'call 0x5027c0',
            0x501F61: 'mov dword ptr [edx + 0x6d0], 2',
            0x502112: 'push 2',
            0x502725: 'push 6',
            0x502727: 'push 0x13',
            0x50272F: 'call 0x52cf00',
            0x506BFC: 'call 0x509240',
            0x506C0A: 'cmp dword ptr [ebp - 0x48], 0x12',
            0x506C0E: 'jne 0x506c77',
            0x506C1C: 'fild dword ptr [eax + 0x3c]',
            0x506C28: 'fisub dword ptr [ecx + 0x3c]',
            0x506C2B: 'fmul qword ptr [0x107e940]',
            0x506C3D: 'fcomp qword ptr [0x111e370]',
            0x506C5E: 'fcomp qword ptr [0x107ea30]',
            0x506CA7: 'fmul qword ptr [0x107ab40]',
            0x506CD7: 'fsub qword ptr [0x107a3b8]',
            0x506CF2: 'cmp dword ptr [ebp - 0x2c], 0x102',
            0x506D16: 'cmp dword ptr [ebp - 0x2c], 0x8002',
            0x506D3C: 'call 0x545460',
            0x506D80: 'fld dword ptr [eax + 0x134]',
            0x506D8F: 'fld dword ptr [ecx + 0x90]',
            0x506DBF: 'movzx eax, byte ptr [edx + 0x8c0]',
            0x506DD0: 'fmul qword ptr [0x107e420]',
            0x506E15: 'mov dword ptr [edx + 0x6d0], 1',
            0x506E4D: 'mov dword ptr [edx + 0x6d0], 0',
            0x506F45: 'jne 0x507579',
            0x5076C0: 'mov dword ptr [edx + 0x6d0], 0',
            0x5076F5: 'cmp dword ptr [edx + 0x6d0], 0',
            0x5076FC: 'je 0x508e4b',
            0x5077AA: 'cmp eax, 0x12',
            0x507861: 'call 0x4cbf20',
            0x50786B: 'je 0x508acf',
            0x508E4B: 'jmp 0x509159',
            0x50912A: 'mov dword ptr [ecx + 0x6d0], 0',
            0x509159: 'cmp dword ptr [ebp - 0x68], 0',
            0x509164: 'push 0',
            0x509166: 'push -1',
            0x509217: 'call eax',
            0x4F9785: 'mov dword ptr [ecx + 0x6d0], 1',
            0x4F97BD: 'mov dword ptr [ecx + 0x6d0], 0',
            0x4F9801: 'mov dword ptr [edx + 0x6d0], 0',
            0x4F992A: 'jne 0x4f9e81',
            0x4F9FAF: 'mov dword ptr [ecx + 0x6d0], 0',
            0x4FA086: 'cmp ecx, 0x12',
            0x4FA135: 'je 0x4fbbfd',
            0x4FBBFD: 'mov byte ptr [ebp - 0x2d], 9',
            0x4FC501: 'cmp dword ptr [ecx + 0x6d0], 0',
            0x4FC516: 'mov byte ptr [eax + 0x53d], 1',
            0x4FC5DB: 'call eax',
        },
    )
    reals(
        c,
        {
            0x502F72: 37.5,
            0x502F78: 12.5,
            0x502FD3: f(0.6),
            0x502FE5: 10,
            0x503006: 85,
            0x5030C5: f(0.3),
            0x5007E9: f(0.6),
            0x5007FB: 10,
            0x50081C: 85,
            0x506C2B: f(0.6),
            0x506C3D: 10,
            0x506C5E: 85,
            0x506CA7: 0.5,
            0x506CD7: 5,
            0x506DD0: f(0.3),
            0x507794: f(0.8),
            0x50779A: 80,
        },
    )


def temporary(fn):
    """Direct stores before a reply. Initial 1:19. Setting the group does not set the number."""
    return {RECEIVE: (1, 19), DRIVE: (19, 6), SHORT: (19, 19), TIP: (19, 19), EMPTY: (19, 19)}[fn]


def examples():
    for name, fn, n in [
        ('接', RECEIVE, 1),
        ('掉', RECEIVE, 5),
        ('灌', DRIVE, 1),
        ('補', TIP, 1),
        ('遠', SHORT, 1),
    ]:
        for case, (powerful, ultimate, i) in product(
            ('全過', '首敗', '主敗', '後敗', '早', '背後', '後換', '補救', '有鎖', '偏角', '太晚'),
            ((0, 0, 0), (0, 0, 1), (0, 0, 2), (1, 0, 3), (0, 1, 7)),
        ):
            if (
                case in ('補救', '有鎖')
                and fn != DRIVE
                or case == '偏角'
                and fn != SHORT
                or case == '太晚'
                and fn != SHORT
                or case in ('後敗', '後換')
                and fn == RECEIVE
            ):
                continue
            back = case == '背後'
            k = 1 if back else 2
            choices = jumps.pool(back, powerful, ultimate, int(fn in (RECEIVE, DRIVE)))
            code = choices[i % len(choices)]
            first = 32767 if case == '首敗' else 0
            main = 32767 if case in ('主敗', '補救', '後換') else 0
            side = 32767 if case in ('後敗', '後換') else 0
            swap = case == '後換'
            a = case not in ('早', '偏角', '有鎖')
            draw = {RECEIVE: 0x502F96, DRIVE: 0x500726, TIP: 0x506E03, SHORT: 0x4F9773}[fn] if a else None
            test = Test(
                case != '早',
                True,
                back,
                None,
                {'早': '秒', '有鎖': '1768', '偏角': '角度'}.get(case, '抽值'),
                draw,
            )
            if fn == RECEIVE:
                d = inside(test, n, code=code, first=first, main=main)
            elif fn == DRIVE:
                d = dunk(
                    test,
                    k=k,
                    first=first,
                    main=main,
                    flavor=side,
                    power=powerful,
                    ultimate=ultimate,
                    index=i,
                    rescue=case == '補救',
                )
            else:
                d = shot(fn, test, code=code, main=main, side=side, swap=swap, late=case == '太晚')
            prev = text(temporary(fn))
            yield (
                name,
                case,
                d,
                (
                    hx(fn),
                    n,
                    k,
                    int(test.time),
                    int(test.space),
                    int(back),
                    int(case == '有鎖'),
                    csv(choices),
                    powerful,
                    ultimate,
                    i,
                    code,
                    int(swap),
                    first,
                    main,
                    side,
                    int(case == '補救'),
                    d.query,
                    csv(map(hx, d.draws)),
                    hx(d.site),
                    d.code,
                    d.value,
                    d.tail,
                    int(d.back),
                    int(fn == SHORT and d.value == 1),
                    prev,
                ),
            )


def report(c, record, check):
    verify(c)
    for fn, (a, b), s, p, k, x, e, u in product(
        (RECEIVE, DRIVE, TIP),
        ((40, 40), (10, 100), (100, 10)),
        (0, 1),
        (0, 2),
        (1, 2),
        range(2),
        range(2),
        range(2),
    ):
        change = tuple(q * e for q in (2, 3, 7, 1, 5))
        h = power(
            fn,
            a,
            b,
            state=s,
            pos=p,
            k=k,
            minus=x,
            weak=u,
            c2180=change[0],
            p308=change[1],
            p392=change[2],
            other116=change[3],
            other144=change[4],
        )
        record('deny-power', hx(fn), a, b, s, p, k, x, e, u, *h[:4], *change, *h[4:])
    cuts = [
        (RECEIVE, '尾', 0x502F96, power(RECEIVE).tail),
        (RECEIVE, '主', 0x503379, power(RECEIVE).main),
        (DRIVE, '尾', 0x500726, power(DRIVE).tail),
        (DRIVE, '主 K2', 0x500ACC, power(DRIVE).main),
        (DRIVE, '主 K1', 0x500ACC, power(DRIVE, k=1).main),
        (DRIVE, '方向', 0x50124F, 75),
        (DRIVE, '補救', 0x501E84, drives.rate().fail),
        (TIP, '主', 0x506E03, power(TIP).main),
        (TIP, '身高', 0x507861, jumps.weight()),
        (SHORT, '遠', 0x4F9773, jumps.rate(True, no=142).final),
        (SHORT, '身高', 0x4FA12B, jumps.weight()),
    ]
    view = []
    for fn, r, pc, v in cuts:
        y = []
        for odd in (0, 1):
            lo, hi, count = jumps.interval(v, odd)
            y.append(f'{lo}…{hi}')
            record('deny-cuts', hx(fn), r, hx(pc), v, odd, jumps.roll(v, 0, odd).threshold, lo, hi, count)
        view.append(row(hx(fn), r, hx(pc), number(v), *y))
    chosen = []
    for name, case, d, fields in examples():
        record('deny-draw', name + case, *fields)
        if fields[10] == 0 and (
            case in ('全過', '首敗', '主敗', '後敗', '背後')
            and name in ('接', '灌')
            or name == '掉'
            and case == '全過'
            or name in ('遠', '補')
            and case in ('主敗', '後敗', '後換')
            or case in ('補救', '偏角', '有鎖')
        ):
            chosen.append(
                row(
                    name + case,
                    fields[18] or '—',
                    display(d.query),
                    hx(d.site),
                    d.code,
                    d.value,
                    d.tail,
                    int(d.back),
                    fields[-1],
                )
            )
    document(
        'draw',
        '兩次比較，哪一次決定第五值？',
        [
            [
                '## 先把比較輸入分開',
                '',
                '給能力欄 40、兩個身高欄 180、其他修正及 B+1356 零、F=0。列出每一呼點獨立的 [4CBF20](block-draw.md) 通過原數，不是機率。未含選號或分向用的取餘。',
                *table('函式', '用途', '呼點', '傳入', '偶支', '奇支'),
                *view,
                '',
                '* 接／灌／補：X=f((我 P60+100−對 P60)×.6f)，夾 10…85，等值例 **60.000003814697266**。接加 C+2180、己 P308，減對 P116。灌換己 P392，補換對 P144。末尾 C+2240 非零乘 .3f。`deny-power` 的 effects=1 給這欄 C2180、own308、own392、other116、other144 依序 2、3、7、1、5。',
                '* 前置修正：B+1356=1/2，灌在對 P668=0/1/3/4 乘 .4f，補不問位置乘 .5；兩者才有 6A78 且 B+1352=7 再扣 5。灌在所有加減及弱化後 K=1 乘 1.2f，頂 90。`506BFC` 的另一式遇組 18 又被覆蓋。遠 142 不用 X，另走 [P88、對 P200 式](block-draw.md)。',
            ],
            [
                '## 先後和去處',
                '',
                '接／掉：7:19 的 N=1／5；灌：18:22；補：18:28；遠：11:142。首敗改尾抽，主敗改主抽，後敗改方向或身高，後換另讓主抽敗且開 68A8。背後給 K1、已在窗內。初 1:19，取餘 0。末欄限函式內直接寫或明確 `52CF00`；不外推到下一輪。',
                *table('例', '比較呼點', '查 19', 'v29', '號', '值', '尾', '背欄', '暫組號'),
                *chosen,
                '',
                '* `502840` 門外不用抽。門內先比 P60 比值×37.5−12.5；過記 0、敗記 1。`5030EC` 才看對手 N；N=5 直接零，否則主抽過給 2 並帶尾。背後可改取點，**沒有** `500751` 強制尾 1，交出的背欄仍是零。`5033DF` 的常數 1 令 `503C82` 那套不走。',
                '* `4FFD50` 讀對手 +1768 非零固定 10／0，否則沿[原樹](block-drive.md)換組 18 的輸入。主抽過重讀組仍為 18，`500B2F` 跳過改投，沒有 7。敗時 6AF8 與己 P818 同開仍可補救到 2 尾 2，第六欄另由 `545D00` 決定。',
                '* `4F80F0` 的主門內不是候選 18 就有身高比較，敗可改號 9，值不靠它翻正。`5060C0` 在 `5076F5` **先查值**，零不比；非零非 18 即使比敗不強改 9。兩支過門才另比 Q，太晚清值。`deny-draw` raw 欄是給定輸入，實際有問才在 calls 欄；有鎖也不使用候選池。',
            ],
        ],
        check,
    )
