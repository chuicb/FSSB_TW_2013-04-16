"""Seven 4CBF20 sites. The second sample is consumed even with a zero limit. No live RNG state."""

import struct
from itertools import product

from client import BASE, instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import sites
from passing_probe import hx, ins
from passing_skills import draw, test_limit
from steal_odds import cuts
from steal_probe import TRY, document, number
from step_odds import Trial
from step_probe import reals

TABLES = {
    'steal-tests': 'path test push1 callVA failVA',
    'steal-boundaries': 'value odd effective threshold count minRaw maxRaw',
    'steal-samples': 'value odd raw draw threshold passed',
    'steal-trials': 'path label step callVA value odd raw x threshold passed total outcome',
}
TESTS = {
    '過三': (0x51B602,),
    '背框': (0x51BE49, 0x51BE96),
    '假動作': (0x51C9A2, 0x51C9EF),
    '一般': (0x51DCC5, 0x51DCE7),
}


def trial(pc, value, odd, raw):
    x = draw(raw)
    threshold, ok = test_limit(value, odd, x)
    return Trial(pc, value, True, odd, raw, x, threshold, ok)


def decide(path, limits, samples):
    """samples is an iterator of (odd,raw); no speculative advance past a failed first test."""
    log = []
    values = (limits.first,) if limits.next is None else (limits.first, limits.next)
    require(len(values) == len(TESTS[path]), 'number of possible tests')
    for i, (pc, v) in enumerate(zip(TESTS[path], values, strict=True)):
        sample = next(samples, None)
        require(sample is not None, f'missing test at {pc:X}')
        result = trial(pc, v, *sample)
        log.append(result)
        if not result.passed:
            return ('撥' if path == '過三' else '次未過' if i else '首未過'), tuple(log)
    return ('取' if path == '過三' else '雙過'), tuple(log)


def interval(value, odd, values):
    """Enumerate the 15-bit domain as a finite check; no uniformity or independence assumption."""
    accepted = [i for i, x in enumerate(values) if test_limit(value, odd, x)[1]]
    if not accepted:
        return 0, None, None
    require(accepted[-1] - accepted[0] + 1 == len(accepted), 'one interval')
    return len(accepted), accepted[0], accepted[-1]


def clock_import(c):
    """The thunk is in .rdata but the name is in .import (file offset != RVA). PE32 of this build only."""
    nt = c.u32(BASE + 60)
    require(c.pe[nt + 6 : nt + 8] == b'\x06\0', 'sections')
    label, _, va, size, raw = struct.unpack_from('<8sIIII', c.pe, nt + 248 + 5 * 40)
    require(label == b'.import\0' and va == c.u32(BASE + nt + 128) and size >= 11 * 20, 'import directory')
    original, _, _, library, start = struct.unpack_from('<5I', c.pe, raw + 10 * 20)
    require(
        not original
        and BASE + start + 3 * 4 == 0x106D110
        and all(c.u32(BASE + start + i * 4) for i in range(3)),
        'kernel IAT',
    )
    rva = c.u32(0x106D110)
    for p, name in ((library, b'kernel32.dll\0'), (rva + 2, b'GetTickCount\0')):
        require(va <= p <= va + size - len(name) and c.pe.startswith(name, raw + p - va), 'clock import')
    return rva, raw + rva - va + 2


def verify(c, record):
    require(clock_import(c) == (0xF636F8, 0xE0D6FA), 'GetTickCount name')
    require(sites(c, TRY, 0x4CBF20) == sum(TESTS.values(), ()), 'all steal trial sites')
    for path, pcs in TESTS.items():
        for i, pc in enumerate(pcs, 1):
            push = ins(c, pc, -5)
            _, op, addr = ins(c, pc, 3)
            require(push[1:] == ('push', '1') and op == 'je', 'floor and failure')
            record('steal-tests', path, i, hx(push[0]), hx(pc), hx(int(addr, 0)))
    instructions(
        c,
        {
            0x51B5F1: 'push 1',
            0x51B5F3: 'call 0x51e870',
            0x51B60C: 'je 0x51b61b',
            0x51BE37: 'push 1',
            0x51BE3A: 'fld dword ptr [ebp - 0xac]',
            0x51BE53: 'je 0x51c1b4',
            0x51BE84: 'push 1',
            0x51BE87: 'fld dword ptr [ebp - 0xac]',
            0x51BEA0: 'je 0x51c026',
            0x51C990: 'push 1',
            0x51C993: 'fld dword ptr [ebp - 0x11c]',
            0x51C9AC: 'je 0x51cd0d',
            0x51C9DD: 'push 1',
            0x51C9E0: 'fld dword ptr [ebp - 0x11c]',
            0x51C9F9: 'je 0x51cb7f',
            0x51DCB3: 'push 1',
            0x51DCB6: 'fld dword ptr [ebp - 0x1b0]',
            0x51DCCF: 'je 0x51e005',
            0x51DCD5: 'push 1',
            0x51DCD8: 'fld dword ptr [ebp - 0x1a4]',
            0x51DCF1: 'je 0x51de77',
            0x4CBF29: 'call 0xb33c60',
            0x4CBF2E: 'fmul qword ptr [0x107ddb0]',
            0x4CBF34: 'fstp dword ptr [ebp - 8]',
            0x4CBF37: 'mov byte ptr [ebp - 1], 0',
            0x4CBF3E: 'fcomp qword ptr [0x111e340]',
            0x4CBF46: 'test ah, 0x41',
            0x4CBF49: 'jp 0x4cbf51',
            0x4CBF4B: 'mov byte ptr [ebp - 1], 1',
            0x4CBF51: 'call 0x49d800',
            0x4CBF59: 'fcompp',
            0x4CBF5D: 'test ah, 5',
            0x4CBF60: 'jp 0x4cbf70',
            0x4CBF62: 'cmp dword ptr [ebp + 0xc], 0',
            0x4CBF66: 'je 0x4cbf70',
            0x4CBF68: 'call 0x49d800',
            0x4CBF6D: 'fstp dword ptr [ebp + 8]',
            0x4CBF70: 'cmp dword ptr [0x11b6ac0], 0',
            0x4CBF77: 'je 0x4cbf82',
            0x4CBF79: 'fld dword ptr [ebp + 8]',
            0x4CBF7C: 'fstp dword ptr [0x11b6030]',
            0x4CBF82: 'mov byte ptr [ebp - 2], 0',
            0x4CBF86: 'call dword ptr [0x106d110]',
            0x4CBF8C: 'xor edx, edx',
            0x4CBF8E: 'mov ecx, 2',
            0x4CBF93: 'div ecx',
            0x4CBF95: 'test edx, edx',
            0x4CBF97: 'je 0x4cbfc2',
            0x4CBF9C: 'fsubr qword ptr [0x107ddb0]',
            0x4CBFA2: 'fstp dword ptr [ebp + 8]',
            0x4CBFA8: 'fld dword ptr [ebp - 8]',
            0x4CBFAB: 'fcompp',
            0x4CBFAF: 'test ah, 1',
            0x4CBFB2: 'jne 0x4cbfc0',
            0x4CBFB4: 'movzx edx, byte ptr [ebp - 1]',
            0x4CBFBA: 'jne 0x4cbfc0',
            0x4CBFBC: 'mov byte ptr [ebp - 2], 1',
            0x4CBFC5: 'fld dword ptr [ebp - 8]',
            0x4CBFC8: 'fcompp',
            0x4CBFCC: 'test ah, 5',
            0x4CBFCF: 'jnp 0x4cbfe3',
            0x4CBFD4: 'fld qword ptr [0x107ddb0]',
            0x4CBFDA: 'fucompp',
            0x4CBFDE: 'test ah, 0x44',
            0x4CBFE1: 'jp 0x4cbfef',
            0x4CBFE3: 'movzx eax, byte ptr [ebp - 1]',
            0x4CBFE9: 'jne 0x4cbfef',
            0x4CBFEB: 'mov byte ptr [ebp - 2], 1',
            0x4CBFEF: 'mov al, byte ptr [ebp - 2]',
            0x49D803: 'fld dword ptr [0x107e5d0]',
            0xB33C66: 'call 0xaeaa00',
            0xB33C71: 'fdiv qword ptr [0x111e360]',
            0xB33C77: 'fstp dword ptr [ebp - 8]',
            0xAEAA21: 'sar ecx, 0x10',
            0xAEAA2A: 'and edx, 0x7fff',
            0xAEAA36: 'mov dword ptr [0x1189184], eax',
            0xAEAA3B: 'mov eax, dword ptr [0x1189184]',
        },
    )
    reals(c, {0x49D803: 4.9, 0xB33C71: 32767, 0x4CBF2E: 100, 0x4CBF3E: 0, 0x4CBF9C: 100, 0x4CBFD4: 100})
    witnesses(
        c,
        {
            175189: 'return 4.9f;',
            197246: 'v3 = sub_B33C60() * 100.0;',
            197248: 'if ( a1 > 0.0 )',
            197250: 'if ( a1 < sub_49D800() && a2 != 0 )',
            197255: 'v5 = 1;',
            197257: 'dword_11B6AC0',
            197258: 'flt_11B6030 = a1;',
            197260: 'if ( GetTickCount() % 2 != 0 )',
            197262: 'v6 = 100.0 - a1;',
            197263: 'if ( v3 >= (double)v6 )',
            197266: 'else if ( (v3 < (double)a1 || 100.0 == a1) && v5 == 0 )',
            231105: 'if ( sub_4CBF20(v103, 1) != 0 )',
            231110: 'if ( sub_4CBF20(v103, 1) != 0 )',
            231331: 'if ( sub_4CBF20(v84, 1) != 0 )',
            231336: 'if ( sub_4CBF20(v84, 1) != 0 )',
            231738: 'if ( sub_4CBF20(v56, 1) != 0 )',
            231740: 'if ( sub_4CBF20(v59, 1) != 0 )',
            231929: 'if ( sub_4CBF20(v7, 1) != 0 )',
            916954: 'signed int)(214013 * dword_1189184 + 2531011) >> 16) & 0x7FFF;',
            950409: 'return (float)((double)sub_AEAA00() / 32767.0);',
        },
    )


def report(c, record, check):
    verify(c, record)
    samples = tuple(map(draw, range(32768)))
    rows = table('給值', '有效值', '偶：通過的 raw', '奇：通過的 raw')
    values = (-1, 0, 2, 4.5, single(4.9), 5, cuts('一般', (1, 6), angle=30).first, 15, 25, 50, 100, 101)
    for v in values:
        good = []
        effective = max(v, single(4.9)) if v > 0 else None
        for odd in (0, 1):
            threshold = test_limit(v, odd, 0)[0]
            count, lo, hi = interval(v, odd, samples)
            good.append(f'{lo}…{hi}' if count else '無')
            record('steal-boundaries', number(v), odd, number(effective), number(threshold), count, lo, hi)
            for raw in sorted(
                {0, 32767, 16383, 16384}
                | {q + i for q in (lo, hi) if q is not None for i in (-1, 0, 1) if 0 <= q + i <= 32767}
            ):
                t, passed = test_limit(v, odd, samples[raw])
                record('steal-samples', number(v), odd, raw, number(samples[raw]), number(t), int(passed))
        rows.append(row(number(v), number(effective), *good))
    for (path, label, params), (a, b) in product(
        (
            ('過三', '25', {'flag': 1}),
            ('過三', '100', {}),
            ('假動作', '14', {}),
            ('背框', '14', {'code': 14}),
            ('背框', '15', {'code': 15}),
            ('一般', '同向', {'angle': 0}),
            ('一般', '相反', {'angle': 180}),
            ('一般', '另K0', {'angle': 180, 'mode': 0}),
        ),
        product((0, 1), repeat=2),
    ):
        h = cuts(path, (1, 6) if path == '一般' else None, **params)
        result, log = decide(path, h, iter(((a, 2000), (b, 16384))))
        for i, t in enumerate(log, 1):
            record(
                'steal-trials',
                path,
                label + str(a) + str(b),
                i,
                hx(t.site),
                number(t.value),
                t.odd,
                t.raw,
                number(t.x),
                number(t.threshold),
                int(t.passed),
                len(log),
                result,
            )
    document(
        'draw',
        '首值 4.5 實際比什麼？首過、次值 0 還會抽嗎？',
        [
            [
                '## 七處都交 1，先抽再看正負',
                '',
                '重用[傳球](passing-skills.md)的 `draw` 和 `test_limit`。`AEAA00` 結果在 0…32767；`B33C60 → 4CBF20` 先取 `x=f(f(raw/32767)×100)`。即使給 0 也走這兩步。',
                '',
                '* 非正設不過旗。正數若小於 `49D800` 且第二參非零，換 4.9f；抄截七處都是 1。令有效值 h。',
                '* `4CBF70` 若 `11B6AC0` 開，先把此時的引數抄到 `11B6030`（即使非正）；並不是從那裡取門檻。`4CBF86` 經 `106D110`，PE 的 kernel32.dll 第四格指向 RVA `F636F8`，跳過兩個位元組後檔位 `E0D6FA` 是 `GetTickCount`。',
                '* `GetTickCount` 偶：`x < h` 或 `h == 100`。奇：`x ≥ f(100−h)`。**兩條都要未設不過旗**。`steal-samples` 保留門檻兩側，`steal-boundaries` 對每個給值列舉 32,768 個整數。',
                *rows,
                '',
                '表是整數區間，不是機率。對每次實際到達的比較分別提供 raw 與奇偶；不假設均勻、獨立、連續或本局曾讀到。threshold 空白表示一定不過，不是略過該呼叫。',
            ],
            [
                '## 短路在哪一步',
                '',
                '`steal-trials` 把待用的兩個 raw 固定為 2000、16384，標籤尾兩位為兩次奇偶。一般支 [6049 非零](steal-modes.md)，θ=180°，第一步偶數 2000 可過 7.5000005；第二步不論奇偶都不過 0。改為 0° 先比 4.9f，首未過就連第二次 x 都沒有。',
                '',
                '過三只有一次；背框、假動作和一般若首過才問第二次。`%3` 與 F39 的 `%2` 是[另外取值](steal-calls.md)，不是重用最後一個 raw。',
            ],
        ],
        check,
    )
