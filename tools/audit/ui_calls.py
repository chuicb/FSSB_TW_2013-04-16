"""PE call sites for UI loads, ID lookups and a deliberately narrow label-writing idiom."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

from client import BASE, require
from wire import integer

FLAT = 0x5E73C0
GROUP = 0x5E71C0
DIRECT = 0xC1D700
LOADS = {FLAT: '一般', GROUP: '群組', DIRECT: '另讀 DOM'}
FIND_GROUP = 0xC4A190
LOOKUPS = {0xC3B7F0: '容器', FIND_GROUP: '群組'}
ATOM = 0xB323E0
PAIR = 0x55CB70
READ_XML = 0x58E1D0
EVENT_LOADING = 0x6E824F
RANDOM_LOADING = 0x6E89E9
LOADING = {
    EVENT_LOADING: ('ui_EVENT_loading_%d.bml', 449799),
    RANDOM_LOADING: ('ui_loading_%d.bml', 449752),
}
# Calls in these two arms are physically present. Do NOT count them as observed executions.
EXTRA_LOADS = {0x8058E6: '常數分支', 0x78C21D: '重測同值'}
CALL = re.compile(r'sub_(5E73C0|5E71C0|C1D700|C3B7F0|C4A190)\(')


class Site(NamedTuple):
    fn: int
    va: int
    target: int
    args: tuple
    builder: str

    @property
    def path(self):
        if self.target in LOADS and all(self.args):
            return '/'.join(self.args).lower()
        return ''

    @property
    def token(self):
        return self.fn, self.target, self.args


class Label(NamedTuple):
    key: str
    key_va: int
    read_va: int
    fmt_va: int | None
    lookup_va: int
    write_va: int


def c_args(lines, i, target):
    """Match the two constructor idioms in this listing. Keep partial pairs partial."""
    if target in LOOKUPS:
        # Three long casts broke before the ID. Stop at this statement, not the next lookup.
        stmt = ' '.join(lines[i : i + 3]).split(';', 1)[0]
        match = re.search(r'sub_[0-9A-F]+\(.*?,\s*(?:\(size_t \*\))?"([^"\\]+)"\)', stmt)
        return (match[1] if match else None,)
    if target == DIRECT:
        i -= 8
        require('sub_58E1D0(' in lines[i], f'direct DOM producer L{i}')
    pair = re.search(r'sub_55CB70\([^,]+, "([^"]+)", "([^"]+)"\);', lines[i - 3])
    if pair:
        return pair.groups()
    args = []
    for line in lines[i - 7 : i]:
        if match := re.search(r'sub_B323E0\([^,]+, ([^),]+)\);', line):
            args.append(match[1][1:-1] if match[1].startswith('"') else None)
    require(len(args) == 2, f'UI constructors L{i}')
    return tuple(args)


def c_sites(c):
    sites = defaultdict(list)
    for i, line in enumerate(c.lines):
        if not line.startswith(' ') or 'sub_' not in line:
            continue
        for m in CALL.finditer(line):
            fn, target = c.fn(i), int(m[1], 16)
            if target == DIRECT and fn in (FLAT, 0xC1D4E0):
                continue  # already covered by the wrapper, or a separate file-based DOM path
            sites[fn, target, c_args(c.lines, i, target)].append(i)
    return sites


def literal(c, arg):
    addr = integer(arg)
    if addr is None or not 0x106D000 <= addr < 0x1181000:  # .rdata, this PE only
        return None
    buf = c.pe[addr - BASE : min(addr + 256, 0x1181000) - BASE]
    value, nul, _ = buf.partition(b'\0')
    if nul and value.isascii():
        return value.decode('ascii')
    return None


def arguments(c, code, at, n):
    """Immediate pushes only, within one short straight-line prefix, closest first."""
    args = []
    for _, op, arg in reversed(code[max(0, at - 11) : at]):
        if op in ('call', 'ret', 'int3') or op.startswith('j'):
            break
        if op == 'push':
            args.append(literal(c, arg))
            if len(args) == n:
                break
    return tuple(args + [None] * (n - len(args)))


def read_site(c, fn, code, at, target, preceding):
    va = code[at][0]
    if target in LOOKUPS:
        return Site(fn, va, target, arguments(c, code, at, 1), 'push')
    if target == DIRECT:
        # Conditional vtable +4 on the DOM pointer between the read and the consumer.
        require([t for _, t in preceding[-2:]] == [READ_XML, None], f'direct DOM read at {va:X}')
        preceding = preceding[:-2]
    require(preceding, f'no UI path producer at {va:X}')
    if preceding[-1][1] == PAIR:
        args = arguments(c, code, preceding[-1][0], 2)
        return Site(fn, va, target, args, '55CB70')
    require([t for _, t in preceding[-2:]] == [ATOM, ATOM], f'UI load pair at {va:X}')
    args = tuple(arguments(c, code, j, 1)[0] for j, _ in preceding[-2:])
    return Site(fn, va, target, args, 'B323E0×2')


def panel_at(c, fn, pc, target=FLAT):
    """Use the same argument check as ui.py. Only a *particular* load is evidence here."""
    code = c.asm(fn)
    calls = []
    for i, (va, op, arg) in enumerate(code):
        if va == pc:
            require((op, arg) == ('call', hex(target)), f'not a panel load at {pc:X}')
            return read_site(c, fn, code, i, target, calls).path
        if op == 'call':
            calls.append((i, integer(arg)))
    raise ValueError(f'missing panel load at {pc:X}')


def literal_lookups(c, fn):
    """Only immediate container lookups in this function. Do not resolve formatted or group IDs."""
    code = c.asm(fn)
    for i, (pc, op, arg) in enumerate(code):
        if (op, arg) == ('call', '0xc3b7f0'):
            (key,) = arguments(c, code, i, 1)
            if key:
                yield i, pc, key


def bound_lookup(c, fn, key, off):
    """Require a unique lookup and the observed store of its result two instructions later."""
    code = c.asm(fn)
    hits = [(i, pc) for i, pc, name in literal_lookups(c, fn) if name == key]
    require(len(hits) == 1, f'{fn:X} lookup {key}')
    i, pc = hits[0]
    require(
        i + 2 < len(code) and code[i + 2][1] == 'mov' and code[i + 2][2].endswith(f' + {off:#x}], eax'),
        f'{fn:X} offset {key}',
    )
    return pc


def label_at(c, code, i):
    """Key → localized string → [sprintf] → literal control → setter, in one instruction run.

    Do not take the nearest key or control in a function: the receiver and the pushed value
    must both flow into this call. Saved receivers and branch joins are out of scope.
    """
    if i < 15 or code[i][1:] != ('call', '0xc440e0'):
        return None
    if code[i - 2][1:] != ('call', '0xc3b7f0') or code[i - 1][1:] != ('mov', 'ecx, eax'):
        return None
    if code[i - 4][1] != 'push' or not code[i - 3][2].startswith('ecx, dword ptr [ebp - '):
        return None
    if code[i - 3][1] != 'mov':
        return None
    start = i - 12
    fmt = None
    if code[i - 8][1:] == ('call', '0xfe0cb2'):
        # sprintf(dst, format, ...); the same local buffer must be pushed for the setter.
        start -= 6
        if start < 3:
            return None
        before, after = code[i - 10], code[i - 6]
        a, sep, buf = before[2].partition(', ')
        b, _, other = after[2].partition(', ')
        if not (sep and buf == other and buf.startswith('[ebp - ') and before[1] == after[1] == 'lea'):
            return None
        if code[i - 9][1:] != ('push', a) or code[i - 5][1:] != ('push', b):
            return None
        if code[i - 7][1] != 'add' or code[i - 7][2] not in ('esp, 0xc', 'esp, 0x10', 'esp, 0x14'):
            return None
        fmt = code[i - 8][0]
    # 42FF80 builds a 28-byte by-value string argument on the stack for 9B9890.
    if (code[start - 3][1:], code[start - 2][1:]) != (('sub', 'esp, 0x1c'), ('mov', 'ecx, esp')):
        return None
    if code[start - 1][1] != 'mov' or not code[start - 1][2].endswith('], esp'):
        return None
    run = code[start : start + 8]
    if [op for _, op, _ in run] != ['push', 'call', 'mov', 'mov', 'call', 'mov', 'mov', 'push']:
        return None
    if (run[1][2], run[3][2], run[4][2]) != ('0x42ff80', 'ecx, 0x11b1c40', '0x9b9890'):
        return None
    if not run[2][2].endswith('], eax'):
        return None
    slot, _, value = run[5][2].partition(', ')
    if not slot.startswith('dword ptr [ebp - ') or value != 'eax' or run[6][2] != f'{run[7][2]}, {slot}':
        return None
    key = literal(c, run[0][2])
    if not key or not re.fullmatch(r'T_\w+', key) or not literal(c, code[i - 4][2]):
        return None
    return Label(key, run[1][0], run[4][0], fmt, code[i - 2][0], code[i][0])


def check_exceptions(c):
    room = {pc: (op, arg) for pc, op, arg in c.asm(0x8056B0)}
    require(
        [room[pc] for pc in (0x8057A8, 0x8057AD, 0x8057AF)]
        == [('mov', 'ecx, 1'), ('test', 'ecx, ecx'), ('je', '0x805853')],
        'Room constant branch',
    )
    popup = {pc: (op, arg) for pc, op, arg in c.asm(0x7883A0)}
    require(
        popup[0x78C042] == popup[0x78C1C9] == ('mov', 'eax, dword ptr [ebp - 0xec0]')
        and popup[0x78C048] == popup[0x78C1CF] == ('cmp', 'dword ptr [eax + 0x268], 0x1f')
        and popup[0x78C04F] == ('jne', '0x78c1c9')
        and popup[0x78C1D6] == ('jne', '0x78c350'),
        'Popup repeated comparison',
    )
    for pc, (fmt, line) in LOADING.items():
        # The two partial tokens are identical. Identify the preceding sprintf, not the C order.
        code = c.asm(0x6E76A0)
        i = max(j for j, (va, op, arg) in enumerate(code) if va < pc and (op, arg) == ('call', '0xfe0cb2'))
        j = max(j for j, (va, op, arg) in enumerate(code) if va < pc and (op, arg) == ('call', '0xb323e0'))
        require(
            arguments(c, code, i, 2) == (None, fmt)
            and code[i - 2][1] == code[j - 3][1] == 'lea'
            and code[i - 2][2].split(', ')[1] == code[j - 3][2].split(', ')[1]
            and code[i - 1][1:] == ('push', code[i - 2][2].split(', ')[0])
            and code[j - 2][1:] == ('push', code[j - 3][2].split(', ')[0])
            and any(f'"{fmt}"' in s for s in c.lines[line - 12 : line])
            and 'sub_5E73C0(' in c.lines[line],
            f'loading format at {pc:X}',
        )
    # FE0CB2 is an IAT thunk. Unlike .rdata, .import has raw offset != RVA.
    start = 0xFE0CB2 - BASE
    ptr = c.u32(0x106D4A0)
    name = 0xE0D000 + ptr - 0xF63000 + 2
    require(
        c.pe[start : start + 2] == b'\xff\x25'
        and c.u32(0xFE0CB4) == 0x106D4A0
        and 0xF63000 <= ptr < 0xF66000
        and c.pe[name : name + 8] == b'sprintf\0',
        'formatted UI labels',
    )


def sites(c):
    check_exceptions(c)
    lines = c_sites(c)
    refs = c.xrefs(set(LOADS) | set(LOOKUPS) | {0xC1E0C0, 0xC1D4E0, 0xC440E0})
    require(not refs[0xC1D4E0] and refs[0xC1E0C0] == [0x5E7304], 'other DOM callers')
    for target, producer, consumer, reader in (
        (FLAT, 0x5E7414, 0x5E745C, DIRECT),
        (GROUP, 0x5E721D, 0x5E7304, 0xC1E0C0),
    ):
        code = c.asm(target)
        require(
            (producer, 'call', hex(READ_XML)) in code and (consumer, 'call', hex(reader)) in code,
            'UI wrapper: XML → interface',
        )
    by_fn = defaultdict(dict)
    for target in (*LOADS, *LOOKUPS, 0xC440E0):
        for va in refs[target]:
            fn = c.fn_at(va)
            if target == DIRECT and fn in (FLAT, 0xC1D4E0):
                continue
            by_fn[fn][va] = target
    calls, labels = [], []
    for fn, expected in sorted(by_fn.items()):
        code = c.asm(fn)
        prev = []
        for j, (va, op, arg) in enumerate(code):
            if op != 'call':
                continue
            target = integer(arg)
            if va in expected:
                require(expected.pop(va) == target, f'wrong UI call {va:X}')
                if target == 0xC440E0:
                    if match := label_at(c, code, j):
                        labels.append(match)
                else:
                    # A short routine has no C block between the jump table at 880B00 and 880B70.
                    owner = 0x880B10 if va == 0x880B22 else fn
                    if owner != fn:
                        require(c.pe[owner - BASE : owner - BASE + 3] == b'\x55\x8b\xec', '880B10 prologue')
                    calls.append(read_site(c, owner, code, j, target, prev))
            prev.append((j, target))
        require(not expected, f'UI E8 not decoded in {fn:X}: {expected}')
    # Repeated equal keys can have different physical/C order. Preserve candidate sets.
    pe = Counter(s.token for s in calls)
    listing = Counter({token: len(nums) for token, nums in lines.items()})
    surplus = pe - listing
    require(not listing - pe, 'C call without PE counterpart')
    require(
        Counter(s.token for s in calls if s.va in EXTRA_LOADS)
        == Counter({k: n for k, n in surplus.items() if k[1] in LOADS})
        and sum(n for k, n in surplus.items() if k[1] in LOOKUPS) == 19,
        'UI PE/C differences',
    )
    return calls, labels, lines


def handlers(c):
    """Find all stricmp tag dispatches in both loaders, not just tags that occur on disk."""
    result = {}
    for fn in (DIRECT, 0xC1E0C0):
        mapping = {}
        for i in range(c.line[fn], c.stops[fn]):
            if m := re.search(r'stricmp\(Dest, "(\w+)"\)', c.lines[i]):
                tag = m[1].lower()
                if tag == 'version':
                    continue
                call = re.search(r'sub_(C[0-9A-F]+)\(', c.lines[i + 9])
                require(call and tag not in mapping, f'UI handler L{i}')
                mapping[tag] = int(call[1], 16)
        direct = Counter(integer(arg) for _, op, arg in c.asm(fn) if op == 'call')
        require(all(direct[target] == 1 for target in mapping.values()), f'UI tag calls in {fn:X}')
        require(not result or mapping == result, 'flat/group UI handlers')
        result = mapping
    require(len(result) == 14, 'UI component tags')
    return result


class Link(NamedTuple):
    layer: int
    slot: int
    entry: int
    fn: int
    chain: tuple  # ordered direct-call VAs, excluding the final load or lookup


def paths(slots, parents, fn):
    """At most two direct edges, one shortest witness per (layer, slot, destination)."""
    chosen = {}
    for first, chain in [(fn, ())] + [(src, (pc,)) for src, pc in parents.get(fn, ())]:
        for root, tail in [(first, chain)] + [(src, (pc, *chain)) for src, pc in parents.get(first, ())]:
            for layer, slot in slots.get(root, ()):
                key = layer, slot
                if key not in chosen or (len(tail), tail) < (len(chosen[key].chain), chosen[key].chain):
                    chosen[key] = Link(layer, slot, root, fn, tail)
    return sorted(chosen.values())


def screen_links(c, functions, registry):
    slots = defaultdict(list)
    for n, screen in registry.items():
        for slot in range(65):  # common prefix only, not a claim about the length of any class
            fn = c.u32(screen.vt + 4 * slot)
            require(fn in c.line, f'unknown UI method {n} v{slot}')
            slots[fn].append((n, slot))
    parents = defaultdict(list)
    seen, frontier = set(), set(functions)
    for _ in range(2):
        seen.update(frontier)
        refs = c.xrefs(frontier)
        frontier = set()
        for dest, addresses in refs.items():
            for at in addresses:
                src = c.fn_at(at)
                # E8 inside another instruction is not an edge.
                if (at, 'call', hex(dest)) in c.asm(src):
                    parents[dest].append((src, at))
                    frontier.add(src)
        frontier -= seen
    links = {fn: paths(slots, parents, fn) for fn in sorted(functions)}
    screens = {n: (screen.name, c.u32(screen.vt + 164)) for n, screen in registry.items()}
    return screens, links
