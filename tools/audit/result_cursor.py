"""Result UI reads: reconcile cursor sites and compare finite path lengths without constructing any messages."""

import re
from collections import Counter
from itertools import product
from typing import NamedTuple

import wire
from client import instructions, require

PRIMARY = 0x7FF510
LOCAL = 0x7FE1C0
# End of the commands 1/2 arm in each routine (after normalising 9/10 for LOCAL).
END = {PRIMARY: 0x8017DC, LOCAL: 0x7FF175}
LINES = {PRIMARY: (571139, 571598), LOCAL: (570674, 570891)}
OFFSET_COLUMNS = 'gateOffset countOffset secondGateOffset namesOffset tailOffset'
TABLES = {
    'result-copies': 'reader index section field repeat width pc Cline destination displacement stride',
    'result-sizes': 'reader cmd T home away gate count globalA90 secondGate roster extra common bytes copies '
    + OFFSET_COLUMNS,
}
# Copy PCs in output order. The local reader has no second gate.
MARKS = {
    PRIMARY: (0x800F3B, 0x80105A, 0x8011DE, 0x8012D8, 0x80162C),
    LOCAL: (0x7FEDDA, 0x7FEEE1, None, 0x7FEF77, 0x7FEFE0),
}


class Case(NamedTuple):
    cmd: int
    tag: int
    home: int
    away: int
    gate: int = 0
    count: int = 0
    feature: int = 0
    second: int = 0

    @property
    def fn(self):
        require(self.cmd in (1, 2, 9, 10), 'not a Result roster command')
        return PRIMARY if self.cmd <= 2 else LOCAL


def sizes(x):
    """Equation from the C branches. Use nonnegative example counts, not an input validator."""
    main = x.fn == PRIMARY
    require(min(x.home, x.away, x.count) >= 0, 'negative example count')
    label = x.cmd in (2, 10) or (main and x.tag == 1)
    roster = 10 + 4 * (x.tag == 1) + 66 * label + (31 if main else 27) * (x.home + x.away)
    extra = 0
    if x.tag:
        extra = 175 if main else 95
        if x.gate:
            extra += 16 + 4 * x.count
        if main and x.feature:
            extra += 17 + 8 * bool(x.second)
    return roster, extra, 50


class Copy(NamedTuple):
    pc: int
    line: int
    width: int
    base: str
    offset: int
    stride: int


def c_width(line, writing=False):
    if line.startswith('memcpy('):
        return int(line.rsplit(', ', 1)[-1].removesuffix('u);'), 0)
    if line == 'v66 = Src;' and writing:
        return 2
    expr = line.split(' = ')[0 if writing else 1]
    m = re.fullmatch(r'\*\(_(BYTE|WORD|DWORD) \*\)(?:v47|Src|a3);?', expr)
    require(m, f'Result scalar type: {expr}')
    return {'BYTE': 1, 'WORD': 2, 'DWORD': 4}[m[1]]


def c_steps(c, first, last, writing=False):
    cursor = 'v47' if writing else 'Src'
    for line in range(first, last + 1):
        s = c.lines[line + 1].strip()
        if writing and s == 'v47 = &v67;':
            step = 2
        elif s.startswith(cursor + ' = '):
            m = re.fullmatch(r'\w+ = \(char \*\)(\w+) \+ (\d+);', s)
            require(m and m[1] == ('a3' if line == first else cursor), f'cursor at L{line + 1}')
            step = int(m[2])
        else:
            continue
        require(c_width(c.lines[line].strip(), writing) == step, f'cursor width at L{line}')
        yield line, step


def plan(fn):
    """Physical sites, including mutually exclusive C arms. Repeat is a label, not expansion."""
    main = fn == PRIMARY
    require(main or fn == LOCAL, 'unreviewed Result function')
    yield '首值', '', (2,)
    for arm in ('T=1', 'T≠1') if main else ('本機',):
        if arm != 'T≠1':
            yield 'T=1 額外值', '', (4,)
        yield arm + ' 兩分數', '', (2, 2)
        for team in ('主', '客'):
            yield arm + ' ' + team + ('標籤' if arm == 'T=1' else '標籤（2/10）'), '', (33,)
            yield arm + ' ' + team + '人數', '', (2,)
            yield arm + ' ' + team + '逐人', team, (15,) + (2,) * 6 + ((4,) if main else ())
    yield 'T≠0 判斷', '', (2, 2)
    if main:
        yield 'T≠0 十欄', '3', (4,) * 10
    else:
        for i in (1, 2):
            yield f'T≠0 本機第{i}組', '', (4,) + (2,) * 9
    yield 'T≠0 Exp、開關 A', '', (4, 4, 4, 1)
    yield 'A 非零', '', (4,) * 4
    yield 'A 非零 逐對', 'n', (2, 2)
    if main:
        yield 'T≠0 且 11B6A90 非零、開關 B', '', (4, 4, 4, 4, 1)
        yield 'B 非零', '', (4, 4)
    yield 'T≠0 兩名與後值', '', (15, 15, 4, 4) if main else (15, 15, 4)
    yield '共用尾前五個', '', (2,) * 5
    yield '共用尾逐列', '4', (2,) * 5


def destination(fn, code, i):
    """Offsets relative to the destination object or EBP; never body offsets."""
    pc = code[i][0]
    reg, op, arg = code[i - 1][2], *code[i - 2][1:]
    require(code[i - 1][1] == 'push' and arg.startswith(reg + ', '), f'copy target {pc:X}')
    expr = arg.split(', ')[1]
    obj = '0x388' if fn == PRIMARY else '0x220'
    if op == 'add':
        extra = pc == 0x801378
        slot = '0xf0' if extra else obj
        require(code[i - 3][1:] == ('mov', f'{reg}, dword ptr [ebp - {slot}]'), f'object {pc:X}')
        return ('共用' if extra else 'Result', int(expr, 0) + (0x588 if extra else 0), 0)
    require(op == 'lea', f'target expression {pc:X}')
    stack = re.fullmatch(r'\[ebp(?: \+ (e\w+))? - (0x\w+|\d+)\]', expr)
    if stack:
        index = stack[1]
        if index:
            require(code[i - 3][1:] == ('imul', f'{index}, {index}, 0x28'), 'percentage stride')
        return 'EBP', -int(stack[2], 0), 40 if index else 0
    m = re.fullmatch(r'\[(e\w+) \+ (e\w+) \+ (0x\w+)\]', expr)
    require(m and code[i - 3][1:] == ('mov', f'{m[1]}, dword ptr [ebp - {obj}]'), f'indexed base {pc:X}')
    j = m[2]
    factor = code[i - 4][2].split(', ')[-1]
    require(code[i - 4][1:] == ('imul', f'{j}, {j}, {factor}') and factor in ('0x3c', '0x28'), 'row stride')
    return 'Result', int(m[3], 0), int(factor, 0)


def copies(c, fn, record):
    code = c.asm(fn)
    pos = {v: i for i, (v, *_) in enumerate(code)}
    fields = [(s, k, r, size) for s, r, part in plan(fn) for k, size in enumerate(part, 1)]
    source = c_steps(c, *LINES[fn])
    physical = [(pc, text) for pc, text in wire.reads(c, fn, 2) if pc < END[fn]]
    require(
        [pc for pc, _ in physical] == [v for v, m, t in code if (m, t) == ('call', wire.COPY) and v < END[fn]],
        'result cursor coverage',
    )
    result = []
    for i, ((section, k, repeat, size), (line, step), (pc, text)) in enumerate(
        zip(fields, source, physical, strict=True)
    ):
        require(size == step and text == ('↻' if repeat else '') + str(size), f'{pc:X} / L{line}')
        target = destination(fn, code, pos[pc])
        result.append(Copy(pc, line, size, *target))
        record('result-copies', f'{fn:X}', i, section, k, repeat, size, f'{pc:X}', line, *target)
    for first, offset in (
        [(6, 352), (16, 652), (28, 352), (38, 652)] if fn == PRIMARY else [(6, 352), (15, 652)]
    ):
        part = (0, 42, 44, 46, 48, 50, 52) + ((56,) if fn == PRIMARY else ())
        require(
            [e[3:] for e in result[first : first + len(part)]] == [('Result', offset + d, 60) for d in part],
            'player destinations',
        )
    require(
        [r.offset for r in result[-10:]] == [1822, 1824, 1826, 1832, 1834, 994, 996, 998, 1000, 1002],
        'result common tail',
    )
    return result


# Conditional jumps that change *what is read*. Other branches and loops must reconverge
# before another copy or decision. Check the preceding test before assigning a meaning.
GATES = {
    PRIMARY: {
        0x7FF72A: ('non1', 'cmp eax, 1'),
        0x7FF83A: ('home', 'cmp edx, dword ptr [ecx + 0x158]'),
        0x7FFBEC: ('away', 'cmp eax, dword ptr [edx + 0x15c]'),
        0x8001AC: ('omit', 'cmp dword ptr [ebp + 8], 2'),
        0x800215: ('home', 'cmp dword ptr [ebp - 0x58], edx'),
        0x8004F1: ('omit', 'cmp dword ptr [ebp + 8], 2'),
        0x80055A: ('away', 'cmp dword ptr [ebp - 0x60], edx'),
        0x8007AE: ('zero', 'test eax, eax'),
        0x8008F0: (3, 'cmp dword ptr [ebp - 0xfc], 3'),
        0x800F79: ('gate', 'cmp dword ptr [eax + 0x6d4], 0'),
        0x801092: ('count', 'cmp ecx, dword ptr [ebp - 0x108]'),
        0x801109: ('feature', 'cmp dword ptr [0x11b6a90], 0'),
        0x80120F: ('second', 'cmp dword ptr [edx + 0x6f4], 0'),
        0x8016EB: (4, 'cmp dword ptr [ebp - 0x12c], 4'),
    },
    LOCAL: {
        0x7FE3AA: ('non1', 'cmp eax, 1'),
        0x7FE42A: ('omit', 'cmp dword ptr [ebp + 8], 2'),
        0x7FE483: ('home', 'cmp dword ptr [ebp - 0x18], eax'),
        0x7FE71D: ('omit', 'cmp dword ptr [ebp + 8], 2'),
        0x7FE776: ('away', 'cmp dword ptr [ebp - 0x18], eax'),
        0x7FE988: ('zero', 'test eax, eax'),
        0x7FEE15: ('gate', 'cmp dword ptr [edx + 0x6d4], 0'),
        0x7FEF0A: ('count', 'cmp eax, dword ptr [ebp - 0x48]'),
        0x7FF093: (4, 'cmp dword ptr [ebp - 0x58], 4'),
    },
}


def next_node(code, pos, nodes, start):
    """All finite exits of this non-reading region must reach the same milestone."""
    seen, frontier, hits = set(), [start], set()
    while frontier:
        i = frontier.pop()
        require(0 <= i < len(code), 'unterminated Result region')
        if i in seen:
            continue
        seen.add(i)
        pc, op, arg = code[i]
        if pc in nodes:
            hits.add(pc)
            continue
        require(op != 'ret', f'early exit {pc:X}')
        if op.startswith('j'):
            dest = wire.integer(arg)
            require(dest in pos, f'unknown Result edge {pc:X}')
            frontier.append(pos[dest])
        if op != 'jmp':
            frontier.append(i + 1)
    require(len(hits) == 1, f'non-unique Result successor {code[start][0]:X}: {hits}')
    return hits.pop()


def graph(c, fn, reads):
    code = c.asm(fn)
    pos = {pc: i for i, (pc, *_) in enumerate(code)}
    nodes = {v.pc for v in reads} | set(GATES[fn]) | {END[fn]}
    edges = {}
    for pc in sorted(nodes - {END[fn]}):
        i = pos[pc]
        after = next_node(code, pos, nodes, i + 1)
        if pc in GATES[fn]:
            key, test = GATES[fn][pc]
            op = (
                'jne'
                if key in ('non1', 'omit')
                else 'je'
                if key in ('zero', 'gate', 'feature', 'second')
                else 'jge'
            )
            require(i > 0 and ' '.join(code[i - 1][1:]) == test and code[i][1] == op, f'Result gate {pc:X}')
            dest = wire.integer(code[i][2])
            require(dest in pos, f'unknown Result edge {pc:X}')
            taken = next_node(code, pos, nodes, pos[dest])
            edges[pc] = (after, taken)
        else:
            edges[pc] = (after,)
    return edges


def path(x, reads, edges):
    """Walk only copy-relevant branches. Finite test cases only, no claim of reachability."""
    fn = x.fn
    by_pc = {v.pc: v for v in reads}
    visits = Counter()
    pc = reads[0].pc
    result = []
    # Every reviewed loop has a gate. An erroneous copy-only cycle must fail, not hang the audit.
    between_gates = set()
    while pc != END[fn]:
        if pc in by_pc:
            require(pc not in between_gates, f'ungated Result cycle {pc:X}')
            between_gates.add(pc)
            result.append(by_pc[pc])
            (pc,) = edges[pc]
            continue
        between_gates.clear()
        key, _ = GATES[fn][pc]
        if key == 'non1':
            take = x.tag != 1
        elif key == 'omit':
            take = x.cmd not in (2, 10)
        elif key == 'zero':
            take = x.tag == 0
        elif key in ('gate', 'feature', 'second'):
            take = not getattr(x, key)
        else:
            limit = key if isinstance(key, int) else getattr(x, key)
            take = visits[pc] >= limit
        visits[pc] += 1
        require(visits[pc] <= 10, f'unreviewed example bound {pc:X}')
        pc = edges[pc][take]
    return result


def examples():
    for cmd, tag, (home, away) in product((1, 2, 9, 10), (0, 1, 2), ((0, 0), (1, 0), (2, 3), (3, 3), (5, 5))):
        for gate, n in [(0, 0), (1, 0), (1, 2)] if tag else [(0, 0)]:
            for feat, second in [(0, 0), (1, 0), (1, 1)] if tag and cmd <= 2 else [(0, 0)]:
                yield Case(cmd, tag, home, away, gate, n, feat, second)


class Reading(NamedTuple):
    parts: tuple[int, int, int]
    copies: int
    offsets: tuple[int | None, ...]


def measure(x, items):
    """Compare progress at each selected copy, not just the lengths of the three regions."""
    main = x.fn == PRIMARY
    extra_line, tail_line = (571384, 571577) if main else (570764, 570870)
    anchors = MARKS[x.fn]
    marks = {}
    pos = 0
    parts = [0, 0, 0]
    for item in items:
        if item.pc in anchors:
            require(item.pc not in marks, f'repeated Result mark {item.pc:X}')
            marks[item.pc] = pos
        parts[(item.line >= extra_line) + (item.line >= tail_line)] += item.width
        pos += item.width
    require(tuple(parts) == sizes(x), f'PE vs C length {x}')

    # From the C layout, work forwards from the roster to A/n and backwards from
    # the tail to the two names and B. None (empty TSV field) means not read.
    roster, extra, _ = parts
    tail = roster + extra
    gate = count = second = names = None
    if x.tag:
        gate = roster + 4 + (120 if main else 44) + 12
        if x.gate:
            count = gate + 1 + 12
        names = tail - (38 if main else 34)
        if main and x.feature:
            second = names - (9 if x.second else 1)
    offsets = tuple(marks.get(pc) for pc in anchors)
    require(offsets == (gate, count, second, names, tail), f'PE vs C positions {x}')
    return Reading(tuple(parts), len(items), offsets)


def verify(c, record):
    instructions(
        c,
        {
            0x7FF53C: 'mov dword ptr [ebp - 0x388], ecx',
            0x7FE1EB: 'mov dword ptr [ebp - 0x220], ecx',
            0x7FF720: 'movsx eax, word ptr [edx + 0x4ea]',
            0x8007A5: 'movsx eax, word ptr [edx + 0x4ea]',
            0x7FE3A0: 'movsx eax, word ptr [edx + 0x4ea]',
            0x7FE97F: 'movsx eax, word ptr [edx + 0x4ea]',
            0x7FF809: 'movsx ecx, word ptr [ebp - 0x28]',
            0x7FF813: 'mov dword ptr [edx + 0x158], ecx',
            0x7FFBBB: 'movsx edx, word ptr [ebp - 0x30]',
            0x7FFBC5: 'mov dword ptr [eax + 0x15c], edx',
            0x80020E: 'movsx edx, word ptr [ebp - 0x24]',
            0x800553: 'movsx edx, word ptr [ebp - 0x20]',
            0x7FE47C: 'movsx eax, word ptr [ebp - 0x1c]',
            0x7FE76F: 'movsx eax, word ptr [ebp - 0x14]',
            0x800F4C: 'movzx eax, byte ptr [ebp - 0xf1]',
            0x7FEDEB: 'movzx edx, byte ptr [ebp - 0x3d]',
            0x8010E2: 'movsx ecx, word ptr [ebp - 0x104]',
            0x8010EA: 'movsx edx, word ptr [ebp - 0x110]',
            0x8010F8: 'call 0x7fcea0',
            0x7FEF5E: 'call 0x7fcea0',
            0x8011EF: 'movzx eax, byte ptr [ebp - 0x115]',
            0x801349: 'mov edx, dword ptr [eax + 0x5c]',
            0x80135A: 'add eax, 0x588',
            0x80135F: 'mov dword ptr [ebp - 0xf0], eax',
            0x801371: 'add edx, 0x9c0',
        },
    )
    layouts = {}
    for fn in (PRIMARY, LOCAL):
        reads = copies(c, fn, record)
        layouts[fn] = reads, graph(c, fn, reads)
    rows = {}
    seen = set()
    for x in examples():
        items = path(x, *layouts[x.fn])
        seen.update(v.pc for v in items)
        reading = measure(x, items)
        rows[x] = reading
        record(
            'result-sizes',
            f'{x.fn:X}',
            *x,
            *reading.parts,
            sum(reading.parts),
            reading.copies,
            *reading.offsets,
        )
    require(len(seen) == sum(len(v[0]) for v in layouts.values()) == 156, 'Result case coverage')
    return layouts, rows
