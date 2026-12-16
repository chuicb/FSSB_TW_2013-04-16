"""Compare the two Host end tests against their forward branches; keep peer/TCP/UI IDs separate."""

from collections import Counter
from itertools import product
from typing import NamedTuple

import wire
from client import BASE, instructions, publish, require, row, table
from clocks import OTHER, PHASE, SHOT, number, primary_reads

TABLES = {
    'period-tests': 'entry court period mode H160 home away feature golden phase phasePC gameWrites shotWrite add160 peer peerCall primary primaryCall',
}
END = 0xA59150
OVERTIME = 0xA47F10
STOP = 0xA47CA0
EXTRA = 0xA488F0


class Situation(NamedTuple):
    court: int = 1  # M = R+32
    period: int = 1
    mode: int = 0  # K = H+264
    gate: int = 0  # H+160, not the overtime marker
    home: int = 5
    away: int = 4
    feature: int = 0  # 11B6A6C
    golden: int = 0  # 808D30() + 500


class Decision(NamedTuple):
    phase: int
    game_writes: tuple = ()
    shot: int | None = None
    increment: bool = False


def target(s, full, half):
    """A59430; caller decides whether to invoke this predicate at all."""
    threshold = half if s.court == 2 and s.period == 1 else full
    return s.home >= threshold or s.away >= threshold


def decision(entry, s):
    """C predicates, **after** the entry guards. No timing or simulation of a match."""
    tied = s.home == s.away
    if entry == OTHER:
        return Decision(12, (60,), 20) if tied and not s.gate else Decision(11)
    require(entry == END, 'end branch')
    last = 2 if s.court == 2 else 1
    if s.period != last or s.mode or s.gate or (not tied and s.home + s.away >= 10):
        return Decision(11)
    if s.court == 2:
        return Decision(12, (60,), 24)
    if s.feature and s.golden == 1:
        return Decision(12, (60, 30), 20, True)
    return Decision(12, (60,), 20)


def forward(code, start, stop, operands):
    """Choose only reviewed signed Jcc edges. Stop before the common return and don't enter calls."""
    index = {pc: i for i, (pc, _, _) in enumerate(code)}
    require(start in index and stop in index and start <= stop, 'end bounds')
    i = index[start]
    while code[i][0] != stop:
        pc, op, arg = code[i]
        require(pc < stop and op != 'ret', f'end region {pc:X}')
        yield code[i]
        jump = op == 'jmp'
        if op.startswith('j') and not jump:
            require(
                i > 0 and pc in operands and code[i - 1][1] == 'cmp' and op in ('je', 'jne', 'jge'),
                f'unmapped period test {pc:X}',
            )
            left, right = operands[pc]
            jump = {'je': left == right, 'jne': left != right, 'jge': left >= right}[op]
        if jump:
            dest = int(arg, 0)
            require(pc < dest <= stop and dest in index, f'end edge {pc:X}')
            i = index[dest]
        else:
            i += 1


def period_path(c, entry, s):
    # The map supplies operands, not destinations, polarity, constants being stored, or call order.
    if entry == OTHER:
        start, stop = 0xA57E5A, 0xA57ED0
        tests = {0xA57E6C: (s.home, s.away), 0xA57E78: (s.gate, 0)}
    else:
        start, stop = END, 0xA5942B
        tests = {
            0xA59181: (s.court, 2),
            0xA59191: (s.period, 2),
            0xA591A1: (s.mode, 0),
            0xA591B1: (s.gate, 0),
            0xA591C9: (s.home, s.away),
            0xA591E0: (s.home + s.away, 10),
            0xA59226: (s.court, 2),
            0xA592C4: (s.period, 1),
            0xA592D4: (s.mode, 0),
            0xA592E4: (s.gate, 0),
            0xA592FC: (s.home, s.away),
            0xA59313: (s.home + s.away, 10),
            0xA5935D: (s.court, 2),
            0xA5938C: (s.feature, 0),
            0xA593A0: (s.golden, 1),
        }
    path = list(forward(c.asm(entry), start, stop, tests))
    writes = [(pc, *arg.split(', ')) for pc, op, arg in path if op == 'mov' and arg.startswith('dword ptr [')]
    [(pc, phase)] = [(v, int(src, 0)) for v, dst, src in writes if dst == f'dword ptr [{PHASE:#x}]']
    game = tuple(int(src, 0) for _, dst, src in writes if dst.endswith(' + 0xc0]'))
    shot = [int(src, 0) for _, dst, src in writes if dst == f'dword ptr [{SHOT:#x}]']
    calls = [
        (v, wire.integer(a)) for v, op, a in path if op == 'call' and wire.integer(a) in (STOP, OVERTIME, EXTRA)
    ]
    require([n for _, n in calls] == ([STOP] if phase == 11 else [OVERTIME, EXTRA]), 'end call order')
    require(len(shot) == (phase == 12), 'end shot reset')
    increment = any(v == 0xA593BE for v, _, _ in writes)
    if increment:
        require(calls[-1][0] < 0xA593A5, '30s override after notification')
    return Decision(phase, game, shot[0] if shot else None, increment), pc, calls


def verify_decisions(c):
    instructions(
        c,
        {
            0xA57E66: 'cmp edx, dword ptr [ecx + 0xd4]',
            0xA57E71: 'cmp dword ptr [eax + 0xa0], 0',
            0xA57EC1: 'mov eax, dword ptr [edx + 0xc8]',
            0xA59174: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA5917D: 'cmp dword ptr [ebp - 4], 2',
            0xA5918A: 'cmp dword ptr [eax + 0xc8], 2',
            0xA5919A: 'cmp dword ptr [ecx + 0x108], 0',
            0xA591AA: 'cmp dword ptr [edx + 0xa0], 0',
            0xA591BD: 'mov edx, dword ptr [eax + 0xd0]',
            0xA591C3: 'cmp edx, dword ptr [ecx + 0xd4]',
            0xA591D7: 'add ecx, dword ptr [edx + 0xd4]',
            0xA591DD: 'cmp ecx, 0xa',
            0xA59222: 'cmp dword ptr [ebp - 0x10], 2',
            0xA5928F: 'mov dword ptr [ecx + 0xc4], 0x14',
            0xA592BD: 'cmp dword ptr [ecx + 0xc8], 1',
            0xA592CD: 'cmp dword ptr [edx + 0x108], 0',
            0xA592DD: 'cmp dword ptr [eax + 0xa0], 0',
            0xA592F0: 'mov eax, dword ptr [ecx + 0xd0]',
            0xA592F6: 'cmp eax, dword ptr [edx + 0xd4]',
            0xA5930A: 'add edx, dword ptr [eax + 0xd4]',
            0xA59310: 'cmp edx, 0xa',
            0xA59359: 'cmp dword ptr [ebp - 0x18], 2',
            0xA59385: 'cmp dword ptr [0x11b6a6c], 0',
            0xA5938E: 'call 0x808d30',
            0xA59399: 'cmp dword ptr [edx + 0x1f4], 1',
            0xA593A5: 'mov dword ptr [eax + 0xc0], 0x1e',
            0xA593B8: 'add edx, 1',
            0xA593BE: 'mov dword ptr [eax + 0xa0], edx',
            0xA59405: 'mov dword ptr [edx + 0xc4], 0x14',
            0xA59465: 'mov ecx, dword ptr [eax + 0x10c]',
            0xA5946E: 'cmp dword ptr [ebp - 4], 2',
            0xA59477: 'cmp dword ptr [edx + 0xc8], 1',
            0xA59483: 'mov ecx, dword ptr [eax + 0x110]',
            0xA59492: 'jle 0xa5949c',
            0xA5949A: 'jg 0xa594a3',
            0xA5949C: 'mov dword ptr [ebp - 8], 1',
        },
    )
    require(
        ' + 208)' in c.lines[846082] and '>= 10' in c.lines[846107] and ' + 160)' in c.lines[845532],
        'C score tests',
    )


def cases(c, record):
    verify_decisions(c)
    counts = Counter()
    lines = table('入口', 'M／節', 'K／H+160', '主:客', '兩旗', '階段 @ PC', 'G 寫入', 'S 寫入', 'H+160 操作')
    # Include each branch independently: caller preconditions are deliberately not applied to this grid.
    for entry, (m, p), mode, gate, (home, away), (feat, gold) in product(
        (END, OTHER),
        ((1, 1), (2, 1), (2, 2)),
        (0, 1),
        (0, 1),
        ((5, 4), (6, 4), (5, 5)),
        product((0, 1), repeat=2),
    ):
        s = Situation(m, p, mode, gate, home, away, feat, gold)
        d, pc, calls = period_path(c, entry, s)
        require(decision(entry, s) == d, f'end tests {entry:X} {s}')
        counts[d.phase] += 1
        game = '→'.join(map(str, d.game_writes))
        record(
            'period-tests',
            f'{entry:X}',
            *s,
            d.phase,
            f'{pc:X}',
            game,
            d.shot,
            int(d.increment),
            6607 if d.phase == 11 else 6609,
            f'{calls[0][0]:X}',
            7003 if len(calls) == 2 else '',
            f'{calls[1][0]:X}' if len(calls) == 2 else '',
        )
        if (m == 1 and not feat and not gold and not mode and (not gate or home == away)) or (
            entry == END and not gate and feat and gold and (not mode or home == away and m == 1)
        ):
            lines.append(
                row(
                    f'{entry:X}',
                    f'{m}/{p}',
                    f'{mode}/{gate}',
                    f'{home}:{away}',
                    f'{feat}/{gold}',
                    f'{d.phase} @ {pc:X}',
                    game or '—',
                    d.shot or '—',
                    '+1' if d.increment else '—',
                )
            )
    return counts, lines


def refs(c, expected):
    direct = c.xrefs(set(expected))
    for fn, pcs in expected.items():
        require(direct[fn] == pcs, f'{fn:X} direct callers')
        instructions(c, {v: f'call {fn:#x}' for v in pcs})
    return direct


def verify_flags(c):
    for pc, f in ((0x80DE08, 0x83E120), (0xA880E4, 0xAA61B0)):
        copy = primary_reads(c, 32112, pc, f, (4, 4, 2, 16, 2, 4, 4, 4, 4))
        code = c.asm(f)
        for v, local in zip(copy[-3:], ('58', '54', '50'), strict=True):
            i = next(i for i, item in enumerate(code) if item[0] == v)
            require(
                code[i - 2][1:] == ('lea', f'eax, [ebp - 0x{local}]') and code[i - 1][1:] == ('push', 'eax'),
                '32112 locals',
            )
    require(c.pe[0x10A0D9C - BASE :].startswith(b'GoldenBall : %d, 3sce : %d\n\0'), 'flag log literal')
    instructions(
        c,
        {
            0x83E3EF: 'mov edx, dword ptr [ebp - 0x50]',
            0x83E3F2: 'push edx',
            0x83E3F3: 'mov eax, dword ptr [ebp - 0x54]',
            0x83E3F6: 'push eax',
            0x83E3F7: 'push 0x10a0d9c',
            0x83E42B: 'cmp eax, dword ptr [ebp - 0x30]',
            0x83E466: 'mov dword ptr [edx + 0x1f0], eax',
            0x83E480: 'mov dword ptr [ecx + 0x1f4], edx',
            0x83E49A: 'mov dword ptr [eax + 0x1f8], ecx',
            0x83E4A0: 'cmp dword ptr [ebp - 0x3c], 0',
            0x83E54B: 'mov ecx, dword ptr [ebp - 0x58]',
            0xAA6403: 'cmp ecx, dword ptr [ebp - 0x34]',
            0xAA643E: 'mov dword ptr [eax + 0x1f0], ecx',
            0xAA6458: 'mov dword ptr [edx + 0x1f4], eax',
            0xAA6472: 'mov dword ptr [ecx + 0x1f8], edx',
            0xAA6521: 'mov ecx, dword ptr [ebp - 0x58]',
            0xA57815: 'mov byte ptr [0x11b6080], 1',
            0xA5781F: 'mov edx, dword ptr [ebp + 0xc]',
            0xA57822: 'mov dword ptr [ecx + 0xa0], edx',
        },
    )
    for n in (460348, 478261, 564344, 709827, 732050):
        require('sub_A57800(' in c.lines[n] and c.lines[n].endswith(', 0);'), f'Host 0 at L{n}')


def verify_entrances(c):
    primary_reads(c, 7075, 0xA295A1, 0xA29FD0, [2, 4])
    refs(
        c,
        {
            END: [0xA485BE, 0xA4B1C8, 0xA4CA35, 0xA4CA93],
            0xA59430: [0xA485AD],
            0xA57800: [0x7013E9, 0x72AB68, 0x7EFE69, 0x83E556, 0x931472, 0x95E530, 0xAA652C],
            0xA15430: [0xA2A03E],
            0xA154C0: [0xA347A5],
            STOP: [0xA57ECB, 0xA59267, 0xA59285, 0xA592B0, 0xA593DD, 0xA593FB, 0xA59426],
            OVERTIME: [0xA57EA5, 0xA59241, 0xA59378],
        },
    )
    instructions(
        c,
        {
            0xA47FE3: 'cmp dword ptr [eax + 0x108], 0',
            0xA47FEF: 'cmp dword ptr [ecx + 0xc0], 0',
            0xA48008: 'movzx eax, byte ptr [edx + 0x64]',
            0xA48096: 'mov dword ptr [ecx + 0xb8], 1',
            0xA48352: 'movzx ecx, byte ptr [0x11b6081]',
            0xA48542: 'mov dword ptr [ecx + 0xb8], 0',
            0xA4858D: 'cmp dword ptr [edx + 0x108], 1',
            0xA48599: 'mov ecx, dword ptr [eax + 0xd4]',
            0xA485A3: 'mov eax, dword ptr [edx + 0xd0]',
            0xA4CA16: 'mov dword ptr [ecx + 0xc0], 0',
            0xA4CA26: 'cmp dword ptr [edx + 0x108], 0',
            0xA4CA7A: 'mov dword ptr [eax + 0xc0], 0',
            0xA4CA87: 'cmp dword ptr [ecx + 0x108], 1',
            0xA2A022: 'movsx edx, word ptr [ebp - 8]',
            0xA2A02D: 'call 0xa38a50',
            0xA2A039: 'je 0xa2a043',
            0xA3465B: 'cmp dword ptr [ebp - 0x2030], 6',
            0xA34664: 'cmp dword ptr [ebp - 0x2030], 0xd',
            0xA346AA: 'cmp dword ptr [0x11b6a6c], 0',
            0xA346E2: 'mov cl, byte ptr [eax + 0x19cc]',
            0xA34704: 'movzx ecx, byte ptr [eax + 0x3b3]',
            0xA3473E: 'mov cl, byte ptr [eax + 0x1a58]',
            0xA34767: 'sub edx, dword ptr [ecx + 0x2f4]',
            0xA3478B: 'call 0xa38a50',
            0xA34796: 'cmp dword ptr [ebp - 0x20f4], 1',
            0xA38AC2: 'call 0x5a8980',
            0xA38AD3: 'mov ecx, dword ptr [eax + 0x2e0]',
            0xA3716A: 'mov dword ptr [eax + 0x354], ecx',
            0xA37173: 'mov dword ptr [edx + 0x80], 0xb',
            0x99FDF6: 'mov dword ptr [ecx + 0x80], 0xb',
            0x99FE2E: 'mov dword ptr [ebp - 8], 0xffffffff',
            0xA37542: 'mov dword ptr [eax + 0x80], 0xc',
            0xA3754F: 'mov byte ptr [ecx + 0x3b3], 1',
        },
    )


def verify_intermission(c):
    """Connect the 6600 reason to the 6610 countdown and the separate 6611 exit in phase 2."""
    refs(c, {0xA47740: [0xA49157], 0xA47180: [0xA49FA8]})
    require(number(c, 0x111E330) == 1 and number(c, 0x111E340) == 0, 'intermission constants')
    instructions(
        c,
        {
            0xA4B3D1: 'push 8',
            0xA4B3D6: 'call 0xa46110',
            0xA4614B: 'mov ecx, dword ptr [ebp + 8]',
            0xA4614E: 'mov dword ptr [eax + 0xdc], ecx',
            0xA4B3DB: 'fld dword ptr [0x107e530]',
            0xA4B3E1: 'fstp dword ptr [0x11b6088]',
            0xA490CF: 'cmp dword ptr [0x11b6084], 2',
            0xA490E8: 'fadd dword ptr [ebp + 8]',
            0xA490F1: 'fstp dword ptr [eax + 0xec]',
            0xA490FD: 'fld dword ptr [ecx + 0xec]',
            0xA49103: 'fcomp qword ptr [0x111e330]',
            0xA4910B: 'test ah, 0x41',
            0xA4910E: 'jne 0xa4915c',
            0xA49116: 'fsub qword ptr [0x111e330]',
            0xA4911C: 'fstp dword ptr [0x11b6088]',
            0xA49128: 'fldz',
            0xA4912A: 'fstp dword ptr [edx + 0xec]',
            0xA49136: 'cmp dword ptr [eax + 0xdc], 8',
            0xA4913D: 'jne 0xa4915c',
            0xA4913F: 'fld dword ptr [0x11b6088]',
            0xA49145: 'call 0xfe0cf0',
            0xA49150: 'push ecx',
            0xA4778C: 'mov eax, dword ptr [ebp + 8]',
            0xA47796: 'call 0xc6f780',
            0xA49162: 'movzx eax, byte ptr [edx + 0xdb]',
            0xA49169: 'test eax, eax',
            0xA4916B: 'je 0xa49e36',
            0xA49E36: 'fld dword ptr [0x11b6088]',
            0xA49E3C: 'fcomp qword ptr [0x111e340]',
            0xA49E44: 'test ah, 0x41',
            0xA49E47: 'jp 0xa49fad',
            0xA49F20: 'mov dword ptr [0x11b6084], 4',
            0xA49F97: 'cmp dword ptr [edx + 0xdc], 8',
            0xA49F9E: 'jne 0xa49fad',
            0xA49FA0: 'push 2',
            0xA471CC: 'mov eax, dword ptr [ebp + 8]',
            0xA471D6: 'call 0xc6f780',
        },
    )


def conclude(c):
    verify_intermission(c)
    direct = refs(
        c,
        {
            EXTRA: [0xA57EAD, 0xA59249, 0xA59380],
            0xA48CA0: [0xA59136],
            0xA48BD0: [0xA491D8, 0xA4B3CC],
            0xA2B660: [],
            0xA48B00: [0xA490BA],
            0xA47E60: [0xA490C5],
        },
    )
    for va, label in (
        (0x10B0C2C, b'SendTCPPacket_GameResultRequest'),
        (0x10B0C50, b'SendTCPPacket_QuarterEnd(1)'),
    ):
        require(c.pe[va - BASE :].startswith(label + b'\n\0'), 'Host log literals')
    instructions(
        c,
        {
            0xA4A720: 'cmp dword ptr [0x11b6084], 0xb',
            0xA4A736: 'call 0xa4b220',
            0xA4A6DC: 'push 5',
            0xA4A6E4: 'call 0xa46110',
            0xA4A6EB: 'push 5',
            0xA4A6F3: 'call 0xa468a0',
            0xA4B27A: 'cmp dword ptr [edx + 0xc8], 2',
            0xA4B2B1: 'mov byte ptr [eax + 0xdb], 1',
            0xA4B329: 'mov dword ptr [eax + 0xc8], edx',
            0xA4B332: 'mov dword ptr [ecx + 0x104], 0',
            0xA4B33F: 'cmp dword ptr [edx + 0x108], 0',
            0xA4B34B: 'mov eax, dword ptr [eax + 0x24c]',
            0xA4B354: 'sar eax, 1',
            0xA4B359: 'mov dword ptr [ecx + 0xc0], eax',
            0xA4B3C7: 'push 0',
            0xA4B3EF: 'cmp dword ptr [edx + 0xc8], 1',
            0xA4B4A9: 'and edx, 0x20',
            0xA4B572: 'mov byte ptr [edx + 0xdb], 1',
            0xA4905E: 'cmp dword ptr [0x11b6084], 0xd',
            0xA4906D: 'fsub dword ptr [ebp + 8]',
            0xA4907C: 'fcomp qword ptr [0x111e340]',
            0xA49087: 'jp 0xa490ca',
            0xA49089: 'push 0x10b0c50',
            0xA490B2: 'push 1',
            0xA49171: 'push 0x10b0c2c',
            0xA4918F: 'fld dword ptr [0x107cf14]',
            0xA491A3: 'fld dword ptr [0x107a640]',
            0xA491BF: 'call 0xa47d40',
            0xA491C4: 'mov ecx, 1',
            0xA491CD: 'movzx edx, word ptr [ebp - 0x18]',
            0xA491E3: 'call 0xa47dd0',
            0xA491E8: 'fld dword ptr [0x109f87c]',
            0xA491EE: 'fstp dword ptr [0x11b6088]',
            0xA48C11: 'push 2',
            0xA48C13: 'lea ecx, [ebp + 8]',
            0xA2B67D: 'mov dword ptr [ebp - 0x2014], 0',
            0xA2B6AB: 'push 4',
            0xA2B6AD: 'lea ecx, [ebp - 0x2014]',
        },
    )
    require(
        [number(c, v, 'f') for v in (0x107E530, 0x109F87C, 0x107CF14, 0x107A640)] == [40, 19, 10, 5],
        'time constants',
    )
    for pc, op, size, notes in (
        (0xA48D24, 7067, 4, '經過計數 E，每 5 一次的條件'),
        (0xA48950, 7003, 0, '延長分支，緊接場上 6609 建構函式'),
        (0xA48C54, 7051, 2, '節間取 0；階段 2 收尾取 1'),
        (0xA2B6F1, 7051, 4, '另一函式的局部零值，未定位 E8 直接呼叫者'),
        (0xA48B84, 7012, 4, '階段 13 倒數到期，傳 1'),
        (0xA47EC0, 6200, 0, '接在上一列之後；只列這一個 6200 送點'),
    ):
        d = wire.describe_write(c, pc, wire.SEND)
        [line] = [n for n in range(c.line[d.fn], c.stops[d.fn]) if f'sub_C6E600({op},' in c.lines[n]]
        require(
            (d.op, d.length) == (op, size) and wire.ida_length(c, d.fn, line) == size and d.fn in direct,
            f'primary {pc:X}',
        )
        yield row(op, size, f'{d.fn:X} → {pc:X}', ', '.join(f'{v:X}' for v in direct[d.fn]) or '—', notes)


def report(c, record, check):
    verify_flags(c)
    verify_entrances(c)
    counts, lines = cases(c, record)
    publish(
        'periods.md',
        [
            '# 節間、延長與收尾：不要由 6607 直接推成完場',
            '',
            '[判讀與算例](../match.md) · [兩座鐘](clocks.md) · [發球與違例](restarts.md) · [結果頁](result-layouts.md)',
            '',
            '## 哪裡會到結束判斷',
            '',
            '沿用 `H` Host、`L` Game 邏輯層、`M=R+32`、`K=H+264`、`G=H+192`、`S=1188620`。`P=H+200` 為節碼，非球員資料。',
            *table('上游', '到達條件', '判斷點'),
            row('一般時鐘', 'K=0 且 G≤0，先歸 0；11B6081=0', 'A4B1C8 → A59150'),
            row('場上 6702', 'A481F0 外臂尾；K=1 且 A59430 成立。不以這次確實加分為必要', 'A485BE → A59150'),
            row('場上 6660', 'A4C9B0 建 6661、G=0；K=0 才到', 'A4CA35 → A59150'),
            row('場上 1245', 'A4CA70 寫 G=0；只在 K=1 到。PE 的 +C0h、+108h 才是 byte 位移', 'A4CA93 → A59150'),
            row('另臂時鐘', 'G≤0，先歸 0；11B6081=0。這裡沒查 K', 'A57E5A 起，沒有呼叫 A59150'),
            '',
            (
                'A59430 取 H+268 當目標，只有 `M=2 且 P=1` 改取 +272；任一方**達到或超過**即成立。'
                '例如 R+596=21、+600=10（8727 的除二臂），第一節 10 分足夠，第二節要 21，此處沒有再除二。'
            ),
            '',
            (
                '- `6703 → A47FA0`：K=0 且 G≤0，或 H+100 非零時清 `11B6081`，否則設 1；只要 H+100=0 就會設 H+184=1。兩者不是同一開關。'
                '`6702` 的外臂會清兩者，還有 [A50180 等寫點](clocks.md)。計時制在尾端仍待判時，不能光看 G=0 宣告比賽已結束。'
            ),
            (
                '- `7075 → A29FD0` 讀 2、4；首值非零且 `A38A50` 非零可到 `A2A03E → A15430` 建場上 6660。'
                '`A38A50` 由本機名字查資料，取 +736，未找到回 0。不能推定每個 7075 都會結束。'
            ),
            (
                '- `6601 → A32A90`（Game）：L+957=0，首欄 6 或 13 有一路再查 `11B6A6C≠0`、共用物件 +6604=1、L+947 非零、'
                '共用 +6744=0、L+752/756 分差非零、`A38A50=1`，才 `A347A5 → A154C0` 建 1245（L830725–830736）。'
                '**這與 Host 的 K=1 又是兩道條件**，不能把延長後第一個進球直接叫作結束。'
            ),
            '',
            '## 分出兩種延長',
            '',
            (
                '- `A59150` L846076–846130：`M=2` 看 `P=2`，其餘看 `P=1`。只有符合節碼、K=0、H+160=0，且（平手或主客合計 <10）才進 12。'
                '不符節碼另寫 H+196=20，**不是 S**。`A57C60` L845527–845544 則只要求平手且 H+160=0。'
            ),
            (
                '- 進 12 先設 `11B6082=1`、G=60，寫 S，呼叫 `A47F10`（場上 6609）再 `A488F0`（主線 7003）。'
                '一般且 M≠2 才可能在兩個呼叫**之後**把 G 改寫 30、H+160 加 1。不能由 `11B6082` 推出一定只延長一次。'
            ),
            (
                '- 其餘進 11，`A47CA0` 以 P 建場上 6607。`A37120` 於 L+852 收下，L+128=11；Practice `99FDD0` 沒有相同讀取。'
                '`6609 → A37510` 則寫 L+128=12、L+947=1。見[分層差異](../peer.md)。'
            ),
            '',
            '### 兩旗與 H+160 的來源',
            '',
            (
                '`32112` 的 Room `83E120`、VSLobby `AA61B0` 兩個處理點各見 `4,4,2,16,2,4,4,4,4`。'
                '首欄等於 `808D30()` 所指管理物件 +276 的路徑，末三欄分寫該物件 +496、+500、+504。'
                'Room `83E3EF–83E3FC` 以後兩個局部值對到字串 `GoldenBall : %d, 3sce : %d`（原拼法）。這是讀取與命名證據，不假定事件一定來自遠端。'
            ),
            '',
            (
                '第 2 欄為 0 的這一側，`83E556 / AA652C → A57800` 傳的是**第 7 欄**給 H+160，同時寫 `11B6080=1`；'
                '另五個 E8 來源此參數是 0。第 8 欄才是下表兩旗的第二個（+500），第 9 欄 +504 見三秒判斷。'
            ),
            '',
            '### 小輸入交叉檢查',
            '',
            (
                f'假設進入判斷後 M 穩定，兩旗依序為 `11B6A6C` 和管理物件 +500。下表抽列，`period-tests.tsv` 完整 {sum(counts.values())} 組：'
                f'階段 11 共 {counts[11]}、12 共 {counts[12]}。以已核定的 cmp 運算元選 PE 前向邊，從實際通過的分支取寫值與直接呼叫，再和 C 條件分開計算比對。'
                '並非斷言所有組合都能由上游到達。`—` 表示判斷區內沒寫，不是 0。'
            ),
            *lines,
            '',
            '## Host 更新的下一段',
            *table('階段', '條件', '動作（僅列相關支線）'),
            row(
                12,
                'H+204 減 Δ 到期',
                '→2；M=2 走 6600(5)，其餘 6601(5)，11B6088 取 5D8AE0。不是等 G 從 60 減到 0',
            ),
            row(
                11,
                'A4B220，M=2 且 P≠2，等待到期',
                'P 加 1、E 歸零；K=0 再取 R+588/2。→2，7051(0)、6600(8)、11B6088=40；此段未清 H+208/212',
            ),
            row(11, 'M=2 且 P=2，等待到期', 'H+219=1、→2；F & 4 時另見 6600(2)'),
            row(
                11,
                'M≠2 且 P=1',
                '一般到期設 H+219、→2；F & 4 可見 6601(2)。F & 0x20 另查 +10300，不可補上相同轉移（L840813–840863）',
            ),
            row(
                2,
                'H+219≠0',
                '→13；依序建場上 6640、主線 7051(1)、場上 6608。另有 F & 4 的本機畫面 52 命令 36',
            ),
            row(
                13,
                '11B6088 從 19.0 減 Δ 到 ≤0',
                '→14；7012(1)、6200。此處倒數不是上一階段寫到 H+204 的 5 或 10',
            ),
            '',
            (
                '節間 `A4B3D6 → A46110(8)` 在 A4614E 把 8 留在 H+220，回來才寫 `11B6088=40`。'
                '階段 2 的 H+236 加 Δ，嚴格超過 1 才把 11B6088 減 1、清累加器。H+220=8 時 `A49157 → A47740` 以**減後值**建 6610；'
                '例 40 變 39，不能由起值推出第一次交 40。'
            ),
            '',
            (
                '接著才檢查 H+219。為 0、11B6088 已到 0 或以下就有進 4 的路徑，H+220=8 時 `A49FA8 → A47180(2)` 建 6611。'
                '從 1 減到 0 的一輪可以先有 6610(0) 再有 6611(2)，兩者在 [Result](result-ui.md#三個容易混用的數字) 的效果不同。'
            ),
            '',
            '`A49171` 的 `SendTCPPacket_GameResultRequest` 與 `A49089` 的 `SendTCPPacket_QuarterEnd(1)` 是 PE 字串。並未由此證明回應 ID、送達或逾時重試。',
            '',
            '## 選定主線送點',
            *table('ID', 'body B', '函式 → 送點', '進到該函式的 E8', '判讀'),
            *conclude(c),
            '',
            (
                '4 B 的 7051 不能與 2 B 那支混成一個固定格式；未見 E8 不排除間接路徑。'
                '以上是按條件呼叫的客戶端程式，不能以號碼相鄰補出 7052。工具：[periods.py](../../tools/audit/periods.py)。'
            ),
        ],
        check,
    )
