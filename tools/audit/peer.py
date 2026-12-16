"""Peer packet constructors, primitive read/write traces and independent selector trees."""

from __future__ import annotations

import re
from collections import Counter, defaultdict

from client import require
from dispatch import bits, walk
from wire import compress, integer, paths

HOST = 0xA4BE60
GAME = 0xA25300
SNAPSHOT = 0xA39B30
ROSTER = 0xA468A0  # 6601
WIDTHS = {'b': 1, 'w': 2, 'i': 4, 'd': 4, 'f': 4, 'raw15': 15}
LAYERS = {HOST: 'Host', GAME: 'Game', 0x989D30: 'GamePractice', 0x979E30: 'GamePlayGround'}
CREATE, RESET = 0xC6F3E0, 0xC6F480
WRITE = {
    0xC6F530: 'raw',
    0xC6F580: 'w',
    0xC6F5C0: 'w',
    0xC6F600: 'w',
    0xC6F640: 'b',
    0xC6F680: 'b',
    0xC6F6C0: 'i',
    0xC6F700: 'i',
    0xC6F740: 'i',
    0xC6F780: 'i',
    0xC6F7C0: 'd',
    0xC6F800: 'd',
    0xC6F840: 'f',
    0xC6F880: 'f',
    0xC6F8C0: 'b',
}
READ = {
    0xC6F080: 'raw',
    0xC6F0E0: 'b',
    0xC6F140: 'w',
    0xC6F1A0: 'i',
    0xC6F200: 'i',
    0xC6F260: 'd',
    0xC6F2C0: 'f',
    0xC6F320: 'b',
}
HELPERS = set(WRITE) | set(READ)
FIELD = re.compile(r'\bsub_(C6F[0-9A-F]{3})\(')
SINKS = {'sub_A1A8D0(': '→H', 'sub_A57890(': '→C', 'sub_A57A80(': '單送', 'sub_B0BD80(': '觀戰'}


def branches(c, fn):
    """Select matching if/else arms separately in machine code and the IDA text."""
    code = c.asm(fn)
    index = {va: i for i, (va, _, _) in enumerate(code)}
    pe, ida = {}, {}
    flags = set()
    for j, (va, ins, op) in enumerate(code):
        if ins != 'cmp' or op not in ('dword ptr [0x11b696c], 0', 'dword ptr [0x11b6a68], 0'):
            continue
        flags.add(op[16:20].upper())
        split = index[integer(code[j + 1][2])]
        require(code[j + 1][1] == 'je' and code[split - 1][1] == 'jmp', hex(va))
        stop = index[integer(code[split - 1][2])]
        for k in range(j + 2, stop):
            pe[code[k][0]] = k < split
    for j in range(c.line[fn], c.stops[fn]):
        line = c.lines[j]
        if line.strip() not in ('if ( dword_11B6A68 != 0 )', 'if ( dword_11B696C != 0 )'):
            continue
        prefix = line[: line.index('if')]
        k = j + 1
        for enabled in (True, False):
            if not enabled:
                require(c.lines[k] == prefix + 'else', f'else at {k}')
                k += 1
            if c.lines[k] == prefix + '{':
                k += 1
                while c.lines[k] != prefix + '}':
                    ida[k] = enabled
                    k += 1
            else:
                ida[k] = enabled
            k += 1
    return pe, ida, '/'.join(sorted(flags))


def roster_writes(c, sites, locs):
    """6601: compare paths to one loop latch, not counts of repeated physical call sites."""
    code = c.asm(ROSTER)
    index = {pc: j for j, (pc, _, _) in enumerate(code)}
    marks = {index[pc]: target for pc, target in locs}
    # In C the fourth per-object call is one of three sites. The optional
    # fifth is written at another three sites (including the shared LABEL_63).
    require(
        [line for line, _ in sites]
        == [839076, 839077, 839079, 839122, 839146, 839158, 839162, 839173, 839176, 839191, 839201, 839221],
        '6601 C groups',
    )
    helpers = tuple(dest for _, dest in sites)
    require(
        len(locs) == 13
        and set(helpers[6:]) == {0xC6F780}
        and all(0xA469C4 <= pc < 0xA46A08 or 0xA46C21 <= pc < 0xA47101 for pc, _ in locs),
        '6601 alternatives',
    )
    require('if ( i[8] != 0 )' in c.lines[839178] and 'if ( i[8] == 1 )' in c.lines[839180], '6601 C tail')
    require(
        (0xA46C1B, 'je', '0xa47106') in code
        and (0xA47101, 'jmp', '0xa46bfc') in code
        and (0xA46C09, 'call', '0x57b3e0') in code,
        '6601 iterator',
    )
    for pc, reg, value, dest in ((0xA46F0A, 'ecx', 0, 0xA47003), (0xA4700D, 'edx', 1, 0xA47101)):
        j = index[pc]
        require(
            [x[1:] for x in code[j - 2 : j + 1]]
            == [
                ('mov', f'{reg}, dword ptr [ebp - 0x4038]'),
                ('cmp', f'dword ptr [{reg} + 0x20], {value}'),
                ('jne', hex(dest)),
            ],
            f'6601 team test {pc:X}',
        )
    result = []

    def check(name, start, stop, expected, forced=None):
        actual = paths(code, index[start], index[stop], marks, marks.values(), forced)
        require(actual == {expected}, '6601 ' + name)
        result.append((name, start, stop, tuple(WRITE[k] for k in expected)))

    check('前綴', 0xA469C4, 0xA46A08, helpers[:3])
    for value in (0, 1, None):
        forced = {index[0xA46F0A]: value != 0, index[0xA4700D]: value != 1}
        name = f'每筆 i[8]={value}' if value is not None else '每筆 i[8] 其他值'
        check(name, 0xA46C21, 0xA47101, helpers[3:7] + (() if value is None else helpers[9:10]), forced)
    return result


def verify_primitives(c, refs):
    # The read and write routines have separate cursor types; verify the
    # actual machine increments, including the less common by-ref variants.
    for fn, kind in (READ | WRITE).items():
        increments = [
            arg.split(', ')[1] for _, op, arg in c.asm(fn) if op == 'add' and not arg.startswith('esp, ')
        ]
        expected = 'dword ptr [ebp + 0xc]' if kind == 'raw' else str(WIDTHS[kind])
        require(increments[-1] == expected, f'helper width {fn:X}')
    source = defaultdict(list)
    machine = defaultdict(list)
    for i, line in enumerate(c.lines):
        if line.startswith(' ') and 'sub_C6F' in line:
            for m in FIELD.finditer(line):
                dest = int(m[1], 16)
                if dest in HELPERS:
                    source[c.fn(i)].append((i, dest))
    for target in sorted(HELPERS):
        for va in refs[target]:
            machine[c.fn_at(va)].append((va, target))
    require(machine.keys() == source.keys(), 'missing P2P accessor function')
    diff, flags, profiles = [], Counter(), 0
    roster = []
    for fn, sites in sorted(source.items()):
        actual = {pc: arg for pc, op, arg in c.asm(fn) if op == 'call'}
        require(all(actual.get(pc) == hex(d) for pc, d in machine[fn]), f'P2P E8 boundaries {fn:X}')
        ab, cb, name = branches(c, fn)
        locs = sorted(machine[fn])
        if name:
            flags[name] += 1
        if len(sites) != len(locs):
            diff.append(fn)
        if fn == ROSTER:
            require(not name, 'unexpected 6601 mode')
            roster = roster_writes(c, sites, locs)
            profiles += 1  # one writing function profile, multiple paths; no reads here
            continue
        for on in (False, True) if name else (False,):
            for group in (READ, WRITE):
                a = [dest for pc, dest in locs if dest in group and ab.get(pc, on) == on]
                b = [dest for i, dest in sites if dest in group and cb.get(i, on) == on]
                # The dispatcher itself contains several independent cases, not one packet.
                if fn in LAYERS:
                    a.sort()
                    b.sort()
                require(a == b, f'P2P primitive mismatch {fn:X}/{on}: {a} != {b}')
                profiles += bool(a)
    return {
        'c_functions': len(source),
        'c_calls': sum(map(len, source.values())),
        'pe_calls': sum(map(len, machine.values())),
        'folded': diff,
        'flags': flags,
        'profiles': profiles,
        'roster': roster,
    }


def trace(c, fn, group, start=None, stop=None):
    _, conditions, flag = branches(c, fn)
    profiles = [[], []]
    for i in range(start or c.line[fn], stop or c.stops[fn]):
        line = c.lines[i]
        for m in FIELD.finditer(line):
            dest = int(m[1], 16)
            if dest not in group:
                continue
            token = group[dest]
            if token == 'raw' and line.endswith(', 0xFu);'):
                token = 'raw15'
            for enabled in (0, 1):
                if conditions.get(i, enabled) == enabled:
                    profiles[enabled].append(token)
    off, on = (compress(p) or '—' for p in profiles)
    return off if off == on else f'{flag}〔{off} / {on}〕'


def receivers(c):
    rows = []
    for fn, layer in LAYERS.items():
        if fn != HOST:
            require(c.u32(c.vt['CLogicLayer_' + layer] + 252) == fn, layer + ' v63')
        calls, _ = walk(c, fn)
        seen = defaultdict(list)
        for (pc, target, pos), mask in sorted(calls.items()):
            if mask.bit_count() > 512:
                continue
            for op in bits(mask):
                targets = seen[op]
                if isinstance(target, str) and target.startswith('v'):
                    target = c.u32(c.vt['CLogicLayer_' + layer] + 4 * int(target[1:]))
                if target in READ or (pos and isinstance(target, int)):
                    targets.append((pc, target))
        require(len(seen) == {HOST: 72, GAME: 83, 0x989D30: 58, 0x979E30: 63}[fn], layer + ' selector count')
        for op, targets in sorted(seen.items()):
            if not targets:
                require(op == 6633 and fn == 0x979E30, 'new inline case')
                rows.append((op, layer, fn, 'inline'))
            for _, target in targets:
                if target in READ:
                    rows.append((op, layer, fn, READ[target]))
                else:
                    rows.append((op, layer, target, trace(c, target, READ)))
    return rows


def composers(c, refs, rx):
    host = {fn: op for op, layer, fn, _ in rx if layer == 'Host'}
    require(len(host) == sum(layer == 'Host' for op, layer, fn, _ in rx), 'ambiguous Host IDs')
    rows = []
    starts = defaultdict(list)
    for i, line in enumerate(c.lines):
        if line.startswith(' ') and 'CPacketComposer::possible_ctor_or_dtor_0(' in line:
            starts[c.fn(i)].append(i)
    require(
        Counter({fn: len(v) for fn, v in starts.items()}) == Counter(c.fn_at(pc) for pc in refs[CREATE]),
        'composer xrefs',
    )
    literals = Counter()
    for pc in refs[CREATE]:
        fn = c.fn_at(pc)
        code = c.asm(fn)
        k = next(i for i, s in enumerate(code) if s == (pc, 'call', hex(CREATE)))
        op = next(a for _, m, a in reversed(code[k - 7 : k]) if m == 'push')
        literals[fn, integer(op)] += 1
    for fn, points in starts.items():
        for i, end in zip(points, points[1:] + [c.stops[fn]], strict=True):
            token = c.lines[i].split(', ')[-1][:-2]
            value = int(token) if token.isdecimal() else None
            literals[fn, value] -= 1
            if value is None:
                require(
                    any(
                        re.search(r'\b' + re.escape(token) + r' = .*sub_C6EFF0\(', s)
                        for s in c.lines[c.line[fn] : i]
                    ),
                    'dynamic peer ID',
                )
            op = value if value is not None else host.get(fn, -1)
            block = '\n'.join(c.lines[i:end])
            candidates = [
                (label, line) for call, label in SINKS.items() for line in c.lines[i:end] if call in line
            ]
            require(len(candidates) <= 1, 'multiple sinks in composer slice')
            sink = '僅建構'
            if candidates:
                sink, line = candidates[0]
                alias = re.search(r'\bv\d+\b', c.lines[i].split('tor_0(')[1].split(',')[0])
                require(alias and re.search(r'\b' + alias[0] + r'\b', line), f'composer variable at {i}')
            if not token.isdecimal():
                sink += ' 同號'
            if op == 6708:
                require('sub_A39B30(' in block, 'snapshot')
                fields = trace(c, SNAPSHOT, WRITE)
            else:
                fields = trace(c, fn, WRITE, i, end)
            rows.append((op, fn, i, sink, fields))
    require(not any(literals.values()), 'P2P literal mismatch')
    require(
        refs[RESET] == [0xA57AD5, 0xC6F3F8] and 'sub_C6F480((int)a3, 20006)' in c.lines[845440],
        'constructor plus 20006 reuse',
    )
    rows.append((20006, 0xA57A80, 845440, '單送 重設', trace(c, 0xA57A80, WRITE)))
    return sorted(rows)
