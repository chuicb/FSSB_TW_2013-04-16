"""Narrow PE idioms shared by the profile, shop and inventory audits. Nothing is decoded from traffic."""

import re
from itertools import pairwise
from typing import NamedTuple

import wire
from client import require
from result_values import text_field
from ui_calls import literal


def frame(d):
    require(d < 0, 'expected local')
    return f'[ebp - {-d if d > -10 else hex(-d)}]'


def info_base(code, load, reg):
    """Backtrack a spill of the system v23 result, optionally with one constant add.

    Only used at reviewed stack locals. Check the most recent explicit definition
    in physical order, not a general reaching-definitions or alias analysis.
    """
    off = 0
    for _ in range(2):
        pc, op, arg = code[load]
        r, _, local = arg.partition(', ')
        require(op == 'mov' and r == reg and local.startswith('dword ptr [ebp - '), f'{pc:X}: pointer load')
        j = next((i for i in range(load - 1, 1, -1) if code[i][2].startswith(local + ', ')), None)
        require(j and code[j][1] == 'mov', f'{pc:X}: base definition')
        reg = code[j][2].split(', ')[1]
        source, op, arg = code[j - 1]
        if op == 'call':
            require(
                reg == 'eax'
                and code[j - 2][1] == 'mov'
                and re.fullmatch(arg + r', dword ptr \[e.x \+ 0x5c\]', code[j - 2][2]),
                f'{source:X}: not v23',
            )
            return source, off
        r, _, amount = arg.partition(', ')
        require(op == 'add' and r == reg and wire.integer(amount) in (1416, 4056), f'{source:X}: info base')
        off += int(amount, 0)
        load = j - 2
    raise ValueError('unrecognized info spill')


class Field(NamedTuple):
    pc: int
    width: int
    loop: bool
    offset: int  # negative = frame local; positive = offset into info
    origin: int | None

    @property
    def base(self):
        return 'EBP' if self.origin is None else 'info'


def destination(code, i):
    pc, op, arg = code[i - 2]
    reg, _, src = arg.partition(', ')
    require(code[i - 1][1:] == ('push', reg), f'{pc:X}: dest push')
    if op == 'lea':
        m = re.fullmatch(r'\[ebp - (0x[0-9a-f]+|\d+)\]', src)
        require(m, f'{pc:X}: local destination')
        return -int(m[1], 0), None
    require(op == 'add' and wire.integer(src) is not None, f'{pc:X}: offset')
    origin, base = info_base(code, i - 3, reg)
    return base + int(src, 0), origin


def fields(c, r):
    code = c.asm(r.fn)
    pos = {pc: i for i, (pc, _, _) in enumerate(code)}
    return [
        Field(pc, int(w.removeprefix('↻')), w.startswith('↻'), *destination(code, pos[pc]))
        for pc, w in wire.reads(c, r.fn, r.arg)
    ]


def at(c, pc, op):
    ((o, arg),) = ((o, a) for v, o, a in c.asm(c.fn_at(pc)) if v == pc)
    require(o == op, f'{pc:X}: {op}')
    return arg


def message(c, sc, pc, line):
    key = literal(c, at(c, pc, 'push'))
    require(key and f'"{key}"' in c.lines[line] and c.fn(line) == c.fn_at(pc), f'{pc:X}/L{line}: text')
    return key, *text_field(sc, key)


TABLES = {
    'shop-reads': 'id scope callVA function index pc Cline bytes loop destination',
    'shop-labels': 'context function Cline pushVA key textLine value',
}


class Site(NamedTuple):
    pc: int
    width: int
    loop: bool
    line: int
    dest: str


def source_steps(c, fn):
    """The reviewed direct readers use 32-bit elements of a2, then one or two byte cursors.
    PopupSkillBag is one hop further, with a byte pointer even for the header.

    The special-clothes case discarded a value in C. ClubLobby hoisted three
    identical reads out of a two-arm branch. Do not drop the corresponding PCs.
    """
    if fn == 0x469F10:
        for line, expression in (
            (152926, '*a2;'),
            (152933, 'Src + 1;'),
            (152934, '*Srca++;'),
            (152936, '*Srca;'),
        ):
            require(c.lines[line].endswith(expression), f'L{line} Srca')
            yield line, 4
        return
    steps = []
    match = re.search(r'(_BYTE|_DWORD|int) \*a2,', c.sigs[fn])
    require(match, f'{fn:X}: source type')
    head = 1 if match[1] == '_BYTE' else 4
    for i in range(c.line[fn], c.stops[fn]):
        text = c.lines[i].strip()
        if re.search(r' = (?:(?:\(_DWORD \*\))?\*a2|a2\[\d+\]);$', text):
            steps.append((i, head))
            continue
        m = re.search(r' = \*(?:\([\w ]+\*+\))?(Src|v54);$', text)
        if m and (m[1] == 'Src' or fn == 0x762260):
            name = m[1]
        elif 'memcpy(' in text and ', Src, ' in text:
            name = 'Src'
        else:
            continue
        j = i + 1
        if c.lines[j].strip() == 'result = (char *)Src + 4;':
            j += 1
        m = re.fullmatch(name + r' = \(char \*\)' + name + r' \+ (\d+);', c.lines[j].strip())
        require(m, f'{fn:X} L{i}: cursor step')
        steps.append((i, int(m[1])))
    if fn == 0x643D60:
        require(steps[9:12] == [(379455, 4), (379457, 4), (379459, 1)], 'ClubLobby repeated arm')
        steps[12:12] = steps[9:12]
    if fn == 0x858540:
        # C lists the error arm (-3) before the 0 / 11 arm. The PE lays it out last.
        require(steps[3:] == [(609300, 4), (609374, 4), (609376, 4)], 'SkillShop result arms')
        steps.append(steps.pop(3))
    yield from steps


def sites(c, routes, record, op, scope):
    (r,) = (r for r in routes if r.op == op and r.scope == scope)
    require(r.arg == 1, f'{scope}: direct argument')
    return copy_sites(c, record, op, scope, r.pc, r.fn, wire.reads(c, r.fn, r.arg))


def copy_sites(c, record, op, scope, call, fn, reads):
    code = c.asm(fn)
    pos = {pc: i for i, (pc, _, _) in enumerate(code)}
    result = []
    for i, ((pc, hint), (line, w)) in enumerate(zip(reads, source_steps(c, fn), strict=True)):
        require(hint.removeprefix('↻') == str(w), f'{pc:X}/L{line}: shop width')
        at = pos[pc]
        _, inst, operand = code[at - 2]
        dst, _, src = operand.partition(', ')
        require(inst in ('lea', 'add') and code[at - 1][1:] == ('push', dst), f'{pc:X}: shop destination')
        dest = src if inst == 'lea' else '+' + str(int(src, 0))
        site = Site(pc, w, hint.startswith('↻'), line, dest)
        result.append(site)
        record('shop-reads', op, scope, f'{call:X}', f'{fn:X}', i, f'{pc:X}', line, w, int(site.loop), dest)
    require(result, f'{op}: missing sites')
    return result


def copy_edges(code, pcs):
    """Possible successive read ordinals, using only direct jumps and fall-throughs.

    Only for the reviewed single-function readers with no indirect jump.
    None on the left is entry, None on the right is return. Stop at the
    next copy, even when jumping back to the same copy. Take both sides
    of comparisons: adjacency is necessary, not proof of a feasible path.
    """
    pos = {pc: i for i, (pc, _, _) in enumerate(code)}
    indices = {pc: i for i, pc in enumerate(pcs)}
    require(len(indices) == len(pcs) and pcs, 'read ordinals')
    for pc in pcs:
        require(pc in pos and code[pos[pc]][1:] == ('call', wire.COPY), f'{pc:X}: not a copy')
    edges = set()
    starts = [(None, 0)] + [(i, pos[pc] + 1) for i, pc in enumerate(pcs)]
    for source, start in starts:
        pending = [start]
        seen = set()
        while pending:
            i = pending.pop()
            if i in seen:
                continue
            seen.add(i)
            require(i < len(code), 'shop cursor outside function')
            pc, op, arg = code[i]
            if pc in indices or op == 'ret':
                edges.add((source, indices.get(pc)))
                continue
            if op.startswith('j'):
                target = wire.integer(arg)
                require(target in pos, f'{pc:X}: unknown jump')
                pending.append(pos[target])
            if op != 'jmp':
                pending.append(i + 1)
    return edges


def check_order(edges, path):
    for pair in pairwise((None, *path, None)):
        require(pair in edges, f'non-adjacent shop reads {pair}')


def labels(c, sc, record, entries):
    """Join a reviewed branch to one literal push, its IDA line and exact table value."""
    rows = []
    for context, pc, line in entries:
        key, number, value = message(c, sc, pc, line)
        record('shop-labels', context, f'{c.fn_at(pc):X}', line, f'{pc:X}', key, number, value)
        rows.append((context, f'{pc:X}', key, number, value))
    return rows


def sent(c, pc, op, line, length):
    """Cross-check a UI action against the existing direct-send index, not a live exchange."""
    hit = wire.describe_write(c, pc, wire.SEND)
    require(
        hit.op == op and hit.length == length and hit.fn == c.fn(line) and f'sub_C6E600({op},' in c.lines[line],
        f'{pc:X} action {op}',
    )
    return hit
