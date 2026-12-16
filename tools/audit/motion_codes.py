"""Compare two PE name selectors with the listing, including branches lost by a simple case regex."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

from client import instructions, require
from dispatch import Selector, bits, follow
from ui_calls import ATOM, arguments
from wire import integer, push_args

MOTION = 0x43E550
PREVIEW = 0x445B00
COPY_NAME = 0x4459C0
EVENT_QUERY = 0x534CF0
VARIANTS = {'W2': 0x445B5D, 'W3': 0x445F5F, 'D2': 0x446526, 'D3': 0x446928}


class Assignment(NamedTuple):
    name: str
    aux: int | None
    line: int
    va: int
    condition: str


class Query(NamedTuple):
    va: int
    fn: int
    atom: int
    event: str
    group: int | None
    number: int | None
    lines: tuple


def c_arm(lines, start, stop, labels):
    """Only the short inner arms in this build. Preserve assignment order and guard against goto loops."""
    found = []
    aux = None
    conditional = False
    i = start + 1
    visited = set()
    while True:
        require(i < stop and i not in visited, f'unterminated case L{start}')
        visited.add(i)
        s = lines[i].strip()
        if s in ('break;', 'default:') or s.startswith('else if ( a3'):
            break
        if s.startswith('goto '):
            require(s[5:-1] in labels, f'unknown goto L{i}')
            i = labels[s[5:-1]]
            continue
        if m := re.fullmatch(r'sub_4459C0\(\(int\)v5, "([^"]+)"\);', s):
            found.append((m[1], i))
        elif m := re.fullmatch(r'\*a4 = ([012]);', s):
            require(aux is None and 'if ( a4 != nullptr )' in lines[i - 1], f'aux output L{i}')
            aux = int(m[1])
        elif s == 'if ( sub_445880()[193] != 0 )':
            conditional = True
        else:
            require(
                s in ('{', '}', 'else', 'if ( a4 != nullptr )') or s.startswith(('case ', 'LABEL_')),
                f'unexpected arm L{i}: {s}',
            )
        i += 1
    require(found and (not conditional or len(found) == 2), f'empty or partial case L{start}')
    return [(name, aux, line) for name, line in found], conditional


def c_selectors(lines, start, stop, preview):
    labels = {lines[i][:-1]: i for i in range(start, stop) if lines[i].startswith('LABEL_')}
    out = {}
    groups = []
    new_group = True
    branches = []
    for i in range(start, stop):
        # Hex-Rays rendered some numbers as character constants (including punctuation).
        s = re.sub(r"case '(.)':", lambda m: f'case {ord(m[1])}:', lines[i])
        if preview:
            if s.strip() == 'switch ( a4 )':
                kind = re.fullmatch(r' +(?:else )?if \( a3 == ([23]) \)', lines[i - 2])
                require(kind, f'preview Kind L{i}')
                group = ('W' if s.startswith('      ') else 'D') + kind[1]
                branches.append(group)
                groups = [group]
            match = re.fullmatch(r' +case (\d+):', s)
        else:
            if outer := re.fullmatch(r'    case (\d+):', s):
                if new_group:
                    groups = []
                groups.append(int(outer[1]))
                new_group = False
            match = re.fullmatch(r'        case (\d+):', s) or re.fullmatch(
                r'      (?:else )?if \( a3 == (\d+) \)', s
            )
        if match:
            new_group = True
            require(groups, f'missing outer case L{i}')
            arm = c_arm(lines, i, stop, labels)
            for group in groups:
                key = group, int(match[1])
                require(key not in out, f'repeated selector {key}')
                out[key] = arm
    require(not preview or branches == list(VARIANTS), 'preview branch order')
    return out


def starts(c, fn):
    if fn == MOTION:
        instructions(
            c,
            {
                0x43E59A: 'mov eax, dword ptr [ebp + 0xc]',
                0x43E5A9: 'sub ecx, 1',
                0x43E5B2: 'cmp dword ptr [ebp - 0x174], 0x36',
                0x43E5B9: 'ja 0x444474',
                0x43E5C5: 'jmp dword ptr [edx*4 + 0x4444a8]',
                0x445883: 'mov eax, 0x11b67f0',
            },
        )
        return {i + 1: c.u32(0x4444A8 + 4 * i) for i in range(55)}
    require(fn == PREVIEW and '  if ( a2 == 4 || a2 == 5 )' in c.body(fn), 'preview outer test')
    instructions(
        c,
        {
            0x445B43: 'cmp dword ptr [ebp + 0xc], 4',
            0x445B47: 'je 0x445b53',
            0x445B49: 'cmp dword ptr [ebp + 0xc], 5',
            0x445B4D: 'jne 0x44651c',
            0x445B53: 'cmp dword ptr [ebp + 0x10], 2',
            0x445B57: 'jne 0x445f55',
            0x445F55: 'cmp dword ptr [ebp + 0x10], 3',
            0x445F59: 'jne 0x446517',
            0x44651C: 'cmp dword ptr [ebp + 0x10], 2',
            0x446520: 'jne 0x44691e',
            0x44691E: 'cmp dword ptr [ebp + 0x10], 3',
            0x446922: 'jne 0x446ee0',
        },
    )
    return VARIANTS


def output_value(code, index, at):
    # A jump at the end of one arm may lead to a shared *a4 = n.
    i = at + 1
    if code[i][1] == 'jmp':
        i = index[int(code[i][2], 0)]
    if code[i][1] != 'mov' or not code[i][2].startswith('dword ptr [ebp - 0x1c], '):
        return None
    branch, value, store = code[i + 2 : i + 5]
    require(
        code[i + 1][1:] == ('cmp', 'dword ptr [ebp + 0x14], 0')
        and branch[1:] == ('je', hex(code[i + 6][0]))
        and value[1] == store[1] == 'mov',
        'aux guard',
    )
    ptr, src = value[2].split(', ')
    tmp, val = store[2].split(', ')
    require(
        src == 'dword ptr [ebp + 0x14]'
        and val == 'dword ptr [ebp - 0x1c]'
        and code[i + 5][1:] == ('mov', f'dword ptr [{ptr}], {tmp}'),
        'aux write',
    )
    return int(code[i][2].split(', ')[1])


def paths(code, index, va, conditional):
    if len(va) == 1:
        require(not conditional, 'missing second name')
        return ['direct']
    first, second = (index[pc] for pc in va)
    if conditional:
        require(
            code[first - 5][1:] == ('call', '0x445880')
            and code[first - 4][1:] == ('cmp', 'dword ptr [eax + 0x304], 0')
            and code[first - 3][1:] == ('je', hex(code[second - 2][0]))
            and code[first + 1][1:] == ('jmp', hex(code[second + 1][0])),
            'motion alternatives',
        )
        return ['flag!=0', 'flag=0']
    require(second == first + 3, 'not a sequential overwrite')
    return ['overwritten', 'fallthrough']


def selectors(c, fn):
    """Walk each outer arm over all 16-bit candidates, not just the cases found in C."""
    preview = fn == PREVIEW
    code = c.asm(fn)
    index = {va: i for i, (va, _, _) in enumerate(code)}
    slot = '[ebp + 0x14]' if preview else '[ebp + 0x10]'
    end = 0x446F24 if preview else 0x4444A8
    init = next(i for i, (_, op, s) in enumerate(code) if (op, s) == ('call', '0x445920'))
    require(
        arguments(c, code, init, 1) == ('NULL',) and '  sub_445920((int)v5, "NULL");' in c.body(fn),
        'name default',
    )
    listing = c_selectors(c.lines, c.line[fn], c.stops[fn], preview)
    tables = set() if preview else {0x43E5C5}
    found = defaultdict(list)
    entries = starts(c, fn)
    for group, pc in entries.items():
        calls, jumps = follow(c, fn, pc, {slot: Selector()})
        tables.update(jumps)
        for (site, target, _), mask in sorted(calls.items()):
            if target != COPY_NAME:
                continue
            i = index[site]
            (name,) = arguments(c, code, i, 1)
            require(
                name and mask.bit_count() < 256 and code[i - 1][1:] == ('lea', 'ecx, [ebp - 0x18]'),
                f'motion name at {site:X}',
            )
            aux = None if preview else output_value(code, index, i)
            for no in bits(mask):
                found[group, no].append((name, aux, site))
    require(found.keys() == listing.keys(), f'C / PE keys differ {found.keys() ^ listing.keys()}')
    all_calls = {va for va, op, s in code if va < end and (op, s) == ('call', hex(COPY_NAME))}
    all_tables = {va for va, op, s in code if va < end and op == 'jmp' and '*4 +' in s}
    require(tables == all_tables and len(tables) == (4 if preview else 36), f'table coverage {fn:X}')
    sites = {}
    result = {}
    for key in sorted(found):
        evidence, conditional = listing[key]
        vas = [va for _, _, va in found[key]]
        conditions = paths(code, index, vas, conditional)
        result[key] = []
        for (name, aux, va), (label, output, line), condition in zip(
            found[key], evidence, conditions, strict=True
        ):
            require(
                (name, aux) == (label, output) and sites.setdefault(va, line) == line,
                f'{key} L{line} vs {va:X}',
            )
            result[key].append(Assignment(name, aux, line, va, condition))
    need = {n for n in range(c.line[fn], c.stops[fn]) if 'sub_4459C0(' in c.lines[n]}
    require(sites.keys() == all_calls and set(sites.values()) == need, f'{fn:X} name coverage')
    return result


def c_queries(c):
    out = defaultdict(list)
    for n, s in enumerate(c.lines):
        if not s.startswith(' ') or 'sub_534CF0(' not in s:
            continue
        _, group, no, event = s.split(', ')
        var = event.split(')')[0].removeprefix('*')
        match = re.search(rf' {var} = sub_B323E0\([^,]+, "(\w+)"\);', ' '.join(c.lines[n - 5 : n]))
        require(match, f'event name L{n}')
        out[c.fn(n), match[1], integer(group), integer(no.removesuffix('u').lower())].append(n)
    return out


def event_calls(c):
    """Keep line candidates grouped by function, event and the two *literal* arguments."""
    listing = c_queries(c)
    actual = Counter()
    sites = []
    for pc in c.xrefs({EVENT_QUERY})[EVENT_QUERY]:
        fn = c.fn_at(pc)
        code = c.asm(fn)
        i = next(j for j, (va, _, _) in enumerate(code) if va == pc)
        require(code[i][1:] == ('call', hex(EVENT_QUERY)), f'event call {pc:X}')
        group, no, _ = push_args(code, i, 4)
        atom = next(j for j in range(i - 1, i - 17, -1) if code[j][1] == 'call')
        (event,) = arguments(c, code, atom, 1)
        require(
            code[atom][2] == hex(ATOM) and event and not any(op.startswith('j') for _, op, _ in code[atom:i]),
            f'event literal {pc:X}',
        )
        key = fn, event, integer(group), integer(no)
        actual[key] += 1
        sites.append(Query(pc, fn, code[atom][0], *key[1:], tuple(listing.get(key, ()))))
    # In one function both exits of a test jump over four physical E8s.
    instructions(c, {0x4B1714: 'jne 0x4b171b', 0x4B1716: 'jmp 0x4b28ad', 0x4B171B: 'jmp 0x4b28ad'})
    extra = {s.va for s in sites if not s.lines and s.fn == 0x4B14C0}
    require(
        extra == {0x4B19D3, 0x4B1A1E, 0x4B1AFF, 0x4B1B4A}
        and actual.total() == 402
        and all(actual[k] == len(v) for k, v in listing.items())
        and sum(map(len, listing.values())) == 398,
        'event call coverage',
    )
    return sites
