"""Compare C expressions with x87 data flow and recover the argument order at each direct call."""

import ast
import re
import struct
from collections import Counter, defaultdict
from typing import NamedTuple

from client import BASE, instructions, publish, require, row, single, table

TABLES = {
    'shot-inputs': 'target fn call argc a1 a2 a3 a4 loadVAs baseVAs storeVAs Clines',
}
# Scope: these short float helpers, not every arithmetic expression in a character method.
HELPERS = {
    '投籃': (
        0x4BA570,
        0x49D920,
        0x4B7200,
        0x4B7250,
        0x4B7300,
        0x49D840,
        0x49D890,
        0x4BA5C0,
    ),
    '再包一層': (0x49D810, 0x49D860, 0x49D8B0, 0x49D8E0),
    '另組': (0x96E440, 0x96E370, 0x96E3D0, 0x96E490, 0x96E420, 0x96E4F0),
    '火鍋': (0x4EBFC0,),
    '籃板': (0x50ECB0, 0x50ECE0, 0x50ED10, 0x50ED40),
}
CAP = 0x4B7250
CST = {0x49D800: 4.9, 0x96E360: 4.9, 0x4B71F0: 75, 0x4B71E0: 77, 0x4BA510: 88}
SLOT = re.compile(r'dword ptr \[ebp \+ (0x\w+|\d+)\]')
FIELD = re.compile(r'dword ptr \[(e[acd]x) \+ (0x\w+)\]')
LOCAL = re.compile(r'dword ptr \[ebp - \w+\]')


def argument(loc):
    offset = int(SLOT.fullmatch(loc)[1], 0)
    require(offset >= 8 and not offset % 4, loc)
    return f'a{offset // 4 - 1}'


def expression(pe, code):
    """Symbolic expression of a straight line. Keep grouping, not the rounding at spills."""
    stack, outgoing, temps = [], [], {}

    def operand(arg):
        if arg in temps:
            return temps[arg]
        if SLOT.fullmatch(arg):
            return argument(arg)
        m = re.fullmatch(r'([dq])word ptr \[(0x\w+)\]', arg)
        require(m, f'unknown x87 operand {arg}')
        value = struct.unpack_from('<d' if m[1] == 'q' else '<f', pe, int(m[2], 16) - BASE)[0]
        return format(value, '.6g')

    for pc, op, arg in code:
        if op in ('push', 'mov', 'pop', 'sub', 'add', 'int3', 'ret'):
            continue
        if op == 'fldz':
            stack.append('0')
        elif op == 'fld':
            stack.append(operand(arg))
        elif op == 'fstp':
            if arg == 'dword ptr [esp]':
                outgoing.insert(0, stack.pop())
            else:
                require('ptr [ebp - ' in arg, f'{pc:X} spill')
                temps[arg] = stack.pop()
        elif op == 'fxch' and arg == 'st(1)':
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif op == 'call':
            stack.append(f'sub_{int(arg, 16):X}({", ".join(outgoing)})')
            outgoing.clear()
        elif op in ('fmul', 'fadd', 'fdiv', 'fsub', 'fsubr', 'fmulp', 'faddp'):
            if op.endswith('p'):
                require(arg == 'st(1)', f'{pc:X} stack target')
                right = stack.pop()
            else:
                right = operand(arg)
            left = stack.pop()
            if op == 'fsubr':
                left, right = right, left
            operator = {'fmul': '*', 'fadd': '+', 'fdiv': '/', 'fsub': '-'}[op[:4]]
            stack.append(f'({left} {operator} {right})')
        else:
            raise ValueError(f'{pc:X}: unexpected {op} {arg}')
    require(len(stack) == 1 and not outgoing, 'unbalanced float expression')
    return stack[0]


def normalized(text):
    # Parse arithmetic syntax only. Never evaluate anything from the listing or run PE code.
    text = text.replace('(float)', '').replace('(double)', '')
    text = re.sub(r'\d+\.\d+f?', lambda m: format(float(m[0].rstrip('f')), '.6g'), text)
    return ast.unparse(ast.parse(text, mode='eval'))


def formula(c, fn):
    code = c.asm(fn)
    body = ' '.join(s.strip() for s in c.body(fn))
    written = re.findall(r'return ([^;]+);', body)
    if fn == CAP:
        # Compare the stored expression, its recomputation, and the other return separately.
        instructions(
            c,
            {
                0x4B7295: 'fstp qword ptr [ebp - 0x18]',
                0x4B7298: 'call 0x4b71f0',
                0x4B729D: 'fcomp qword ptr [ebp - 0x18]',
                0x4B72A2: 'test ah, 5',
                0x4B72A5: 'jp 0x4b72b1',
                0x4B72A7: 'call 0x4b71f0',
                0x4B72AC: 'fstp qword ptr [ebp - 0x20]',
                0x4B72AF: 'jmp 0x4b72f3',
                0x4B72F0: 'fstp qword ptr [ebp - 0x20]',
                0x4B72F3: 'fld qword ptr [ebp - 0x20]',
            },
        )
        left = normalized(expression(c.pe, [i for i in code if i[0] < 0x4B7295]))
        right = normalized(expression(c.pe, [i for i in code if 0x4B72B1 <= i[0] < 0x4B72F0]))
        require(
            'if ( sub_4B71F0() >= v6 )' in body
            and normalized(re.search(r'v6 = ([^;]+);', body)[1]) == left == right
            and list(map(normalized, written)) == [right, 'sub_4B71F0()'],
            '4B7250 cap',
        )
        return f'min(75, {left})'
    text = normalized(expression(c.pe, code))
    require(list(map(normalized, written)) == [text], f'{fn:X} C / x87: {written} vs {text}')
    return text


class Input(NamedTuple):
    name: str
    load: int
    base: int = 0
    stores: tuple = ()


def local_sources(code, stop, local):
    """List *all* syntactic stores into a pointer local before a read. No preferred branch."""
    paths, sites = set(), []
    for j in range(1, stop):
        pc, op, arg = code[j]
        if op != 'mov' or not arg.startswith(local + ', '):
            continue
        reg = arg.split(', ')[1]
        prev = code[j - 1][1:]
        if reg == 'eax' and prev == ('call', '0x5807f0'):
            paths.add('G')
        elif prev[0] == 'mov' and re.fullmatch(rf'{reg}, dword ptr \[e[acd]x \+ 0x4e8\]', prev[1]):
            paths.add('P')
        else:
            raise ValueError(f'unresolved pointer at {pc:X}')
        sites.append(pc)
    require(sites, f'no store to {local}')
    return '/'.join(sorted(paths)), tuple(sites)


def inputs(code, stop, count):
    """Cdecl arguments: start at the last store to [esp], i.e. a1, not the first load."""
    for _ in range(count):
        stop -= 3
        require(
            stop >= 0 and code[stop + 2][1:] == ('fstp', 'dword ptr [esp]'),
            'missing float argument',
        )
        a, b = code[stop : stop + 2]
        if b[1] == 'push':
            a, b = b, a
        pc, op, src = b
        require(a[1:] == ('push', 'ecx'), f'float slot at {pc:X}')
        if op == 'fldz':
            yield Input('0', pc)
        elif (op, src) == ('call', '0x53b480'):
            yield Input('D', pc)
        elif op == 'fld' and SLOT.fullmatch(src):
            yield Input(argument(src), pc)
        elif op == 'fld' and LOCAL.fullmatch(src):
            stores = [j for j in range(1, stop) if code[j][1:] == ('fstp', src)]
            require(len(stores) == 1, f'ambiguous scalar at {pc:X}')
            j = stores[0]
            dist, call, fn = code[j - 1]
            require(call == 'call' and fn in ('0x53b480', '0x53a560'), f'distance {pc:X}')
            yield Input('D' if fn == '0x53b480' else 'D2', pc, dist, (code[j][0],))
        else:
            m = FIELD.fullmatch(src)
            require(m and op in ('fld', 'fild') and stop, f'{pc:X}: {op} {src}')
            offset = int(m[2], 16)
            require((op == 'fild') == (offset in range(52, 108, 4)), f'field type {pc:X}')
            stop -= 1
            base, mov, addr = code[stop]
            require(
                mov == 'mov' and addr.startswith(m[1] + ', '),
                f'base register at {base:X}',
            )
            ptr = addr.split(', ')[1]
            stores = ()
            if LOCAL.fullmatch(ptr):
                name, stores = local_sources(code, stop, ptr)
            elif SLOT.fullmatch(ptr):
                name = 'arg' + argument(ptr)[1:]
            else:
                char = re.fullmatch(r'dword ptr \[(e[acd]x) \+ 0x4e8\]', ptr)
                require(char and stop, f'pointer at {base:X}')
                stop -= 1
                _, op, arg = code[stop]
                register, _, saved = arg.partition(', ')
                require(
                    op == 'mov'
                    and register == char[1]
                    and LOCAL.fullmatch(saved)
                    and any((op, args) == ('mov', saved + ', ecx') for _, op, args in code[: min(24, stop)]),
                    f'character local at {base:X}',
                )
                name = 'P'
            yield Input(f'{name}+{offset}', pc, base, stores)


def sites(c, helpers):
    xrefs = c.xrefs(set(helpers))
    require(xrefs.keys() == helpers.keys(), 'missing helper')
    for target, count in helpers.items():
        for pc in xrefs[target]:
            fn = c.fn_at(pc)
            code = c.asm(fn)
            stop = code.index((pc, 'call', hex(target)))
            require(
                code[stop + 1][1:] == ('add', f'esp, {hex(count * 4) if count >= 3 else count * 4}'),
                f'argc {pc:X}',
            )
            args = tuple(inputs(code, stop, count))
            lines = [i for i in range(c.line[fn] + 2, c.stops[fn]) if f'sub_{target:X}(' in c.lines[i]]
            require(lines, f'no C call at {pc:X}')
            yield target, fn, pc, args, lines


def verify(c):
    for fn, n in CST.items():
        require(formula(c, fn) == str(n), f'float constant {fn:X}')
    instructions(
        c,
        {
            0x4868C5: 'call 0x53a560',
            0x4868CA: 'fstp dword ptr [ebp - 0x10]',
            0x4868D0: 'fcomp qword ptr [0x107e440]',
            0x4868DB: 'jp 0x4868f2',
            0x4868E3: 'mov dword ptr [ecx + 0x62c], 6',
            0x4868F5: 'fcomp qword ptr [0x107e438]',
            0x486900: 'jne 0x486927',
            0x486905: 'fcomp qword ptr [0x107e430]',
            0x486910: 'jp 0x486927',
            0x486918: 'mov dword ptr [edx + 0x62c], 8',
            0x486AF0: 'mov dword ptr [edx + 0x62c], 0xc',
            0x96A472: 'call 0x53a560',
            0x96A477: 'fstp dword ptr [ebp - 0x10]',
            0x96A47D: 'fcomp qword ptr [0x107e440]',
            0x96A488: 'jp 0x96a49f',
            0x96A490: 'mov dword ptr [eax + 0x62c], 6',
            0x96A4A2: 'fcomp qword ptr [0x107e438]',
            0x96A4AD: 'jne 0x96a4d4',
            0x96A4B2: 'fcomp qword ptr [0x107e430]',
            0x96A4BD: 'jp 0x96a4d4',
            0x96A4C5: 'mov dword ptr [ecx + 0x62c], 8',
            0x96A5F9: 'mov dword ptr [ecx + 0x62c], 0xc',
            0x4B7917: 'call 0x4d4080',
            0x4B791C: 'cmp eax, 0xf',
            0x4B792D: 'movzx ecx, byte ptr [eax + 0x2a3]',
            0x4B7934: 'neg ecx',
            0x4B7936: 'sbb ecx, ecx',
            0x4B7938: 'and ecx, 0xfffffffe',
            0x4B793B: 'add ecx, 0x1e',
            0x4B793E: 'mov dword ptr [ebp - 0xc], ecx',
            0x4B82A6: 'mov dword ptr [edx + 0x5c8], eax',
            0x4B82B6: 'call 0x53f280',
            0x53F28A: 'movzx ecx, byte ptr [eax + 0x96e]',
            0x53F295: 'call 0xaeaa00',
            0x53F2AD: 'mov dword ptr [edx], 0x17',
            0x53F2B8: 'mov dword ptr [eax], 0x19',
            0x53F2C3: 'movzx edx, byte ptr [ecx + 0x96f]',
            0x53F2CE: 'call 0xaeaa00',
            0x53F2E6: 'mov dword ptr [eax], 0x18',
            0x53F2F1: 'mov dword ptr [ecx], 0x1a',
            0x4B82E6: 'call 0x5807f0',
            0x4B8305: 'call 0x53b480',
            0x4B830A: 'fstp dword ptr [ebp - 0x94]',
            0x4B847A: 'sub ecx, 0x16',
            0x4B8496: 'movzx eax, byte ptr [edx + 0x4ba48c]',
            0x4B849D: 'jmp dword ptr [eax*4 + 0x4ba450]',
            0x4B8635: 'cmp dword ptr [eax + 0x62c], 6',
            0x4B868B: 'cmp dword ptr [ecx + 0x62c], 8',
            0x4B86E1: 'cmp dword ptr [edx + 0x62c], 0xc',
            0x4B86EE: 'cmp dword ptr [0x11b68a4], 0',
            0x4B8701: 'cmp dword ptr [eax + 0x594], 6',
            0x4B870A: 'fld dword ptr [0x107e8bc]',
            0x4B8718: 'fld dword ptr [0x107e8b8]',
            0x4B874A: 'fld dword ptr [ebp - 0x94]',
            0x4B8842: 'fcomp qword ptr [0x107e700]',
            0x4B8CC8: 'cmp dword ptr [0x11b68a4], 0',
            0x4B8D0D: 'fmul qword ptr [0x107e948]',
            0x4B8D57: 'fmul qword ptr [0x107e958]',
            0x4B9316: 'call 0x4ba510',
            0x4B9361: 'call 0x4b71f0',
            0x4B936E: 'call 0x4b71e0',
            0x4B9404: 'call 0x53ad80',
            0x4B9415: 'cmp dword ptr [ecx + 0x62c], 0xc',
            0x4B943C: 'cmp dword ptr [ebp - 0x170], 0x1c',
            0x4B944B: 'fmul qword ptr [0x107e750]',
            0x4B945F: 'fmul qword ptr [0x107e748]',
            0x4B947E: 'call 0x53b480',
            0x4B9483: 'fcomp qword ptr [0x107e438]',
            0x4B954A: 'call 0x53b480',
            0x4B954F: 'fcomp qword ptr [0x107e438]',
            0x4B9613: 'call 0x4c8f20',
            0x4B962A: 'mov edx, dword ptr [eax + 0x184]',
            0x4B9687: 'cmp dword ptr [ecx + 0x62c], 0xc',
            0x4B968E: 'sete dl',
            0x4B9691: 'add edx, 2',
            0x4B96A0: 'mov dword ptr [ecx + 0x55c], edx',
            0x4B96B5: 'sub eax, 0x16',
            0x4B96D1: 'movzx edx, byte ptr [ecx + 0x4ba4f0]',
            0x4B96D8: 'jmp dword ptr [edx*4 + 0x4ba4a8]',
            0x4B9C9B: 'push 0x8d',
            0x4B9CA0: 'push 0xb',
            0x4B9CA8: 'call 0x4e2e80',
            0x4B9DAD: 'mov byte ptr [ecx + 0x5f8], 1',
            0x4B9DBA: 'mov dword ptr [edx + 0x5f4], 0xc',
            0x4B9DCA: 'mov dword ptr [eax + 0x5dc], 0x21',
            0x4B9DDA: 'mov byte ptr [ecx + 0x5e5], 6',
            0x4B9DE9: 'call 0x4a0c20',
            0x4B97DC: 'call 0x4c8f20',
            0x4B9F28: 'call 0x4c8f20',
            0x4C8F5B: 'fmul qword ptr [0x107d9d0]',
            0x4C8F6A: 'call 0xb0f600',
            0x4C8F75: 'fdiv qword ptr [0x111e360]',
            0x4C8F81: 'fmul qword ptr [0x107ddb0]',
            0x4C8F8A: 'call 0x49d800',
            0x4C8FB0: 'call dword ptr [0x106d110]',
            0x4C8FC6: 'fsubr qword ptr [0x107ddb0]',
            0x4C8FD3: 'test ah, 1',
            0x4C8FD6: 'jne 0x4c8fdc',
            0x4C8FEB: 'jnp 0x4c8fff',
            0x4C8FF6: 'fucompp',
            0x4CBF29: 'call 0xb33c60',
            0x53F74A: 'call 0x53b480',
            0x53F74F: 'fstp dword ptr [ebp - 8]',
            **dict.fromkeys((0x53F7CA, 0x53F881, 0x53F945), 'cmp dword ptr [0x11b68a4], 0'),
            0x53F803: 'fmul qword ptr [0x107e578]',
            0x53F8BA: 'fmul qword ptr [0x107e578]',
            0x53F8F5: 'fmul qword ptr [0x107e730]',
            0x53F97E: 'fmul qword ptr [0x107e948]',
            0x53F9B9: 'fmul qword ptr [0x107f6b0]',
            0x53FA91: 'call 0x53a560',
            0x53FA96: 'fstp dword ptr [ebp - 0xc]',
            0x53FAAB: 'fcomp qword ptr [0x107ab28]',
        },
    )
    # The new listing at L190061 folds both x87 returns into a single expression using 'a3'.
    # Each arm actually scales ST(0) after the call, before the common compare.
    require(c.lines[190061].strip() == 'v111 = a3 * 0.5;', '4BA640 folded x87 expression')
    instructions(
        c,
        {
            0x4BB1CC: 'jne 0x4bb201',
            0x4BB1EE: 'call 0x4b7250',
            0x4BB1F3: 'add esp, 0xc',
            0x4BB1F6: 'fmul qword ptr [0x107ab40]',
            0x4BB1FC: 'fstp dword ptr [ebp - 0x20]',
            0x4BB1FF: 'jmp 0x4bb232',
            0x4BB221: 'call 0x4b7200',
            0x4BB226: 'add esp, 0xc',
            0x4BB229: 'fmul qword ptr [0x107ab40]',
            0x4BB22F: 'fstp dword ptr [ebp - 0x20]',
            0x4BB232: 'fld dword ptr [ebp - 0x20]',
            0x4BB235: 'fcomp qword ptr [0x107e968]',
        },
    )
    # A single C call for some alternatives expands into different PE call sites.
    instructions(
        c,
        {
            0x49C960: 'cmp dword ptr [ecx + 0x5f4], 0xb',
            0x49C976: 'cmp eax, 0x73',
            0x49C988: 'cmp edx, 0x74',
            0x49C99A: 'cmp ecx, 0x75',
            0x49C9AC: 'cmp eax, 0x76',
            0x49C9B7: 'cmp dword ptr [ecx + 0x5f4], 0xc',
            0x49C9D1: 'cmp eax, 0x15',
            0x49C9E3: 'cmp edx, 0x16',
            0x49C9EC: 'cmp dword ptr [0x11b68a4], 0',
            0x49C9FF: 'cmp dword ptr [eax + 0x62c], 8',
            0x49CA0E: 'cmp dword ptr [ecx + 0x77c], 6',
            0x49CA1D: 'mov dword ptr [edx + 0x77c], 6',
            0x49CA38: 'fild dword ptr [eax + 0x77c]',
            0x49CA3E: 'fmul qword ptr [0x107dda8]',
            0x49CA46: 'fsubrp st(1)',
            0x49CA48: 'fmulp st(1)',
            **dict.fromkeys((0x49CA2D, 0x49CA87, 0x49CABD), 'call 0x53f730'),
            **dict.fromkeys((0x49CA60, 0x49CA96, 0x49CACC), 'call 0x4c8f20'),
            0x49CA77: 'mov edx, dword ptr [eax + 0x184]',
            0x49CAAD: 'mov eax, dword ptr [edx + 0x184]',
            0x49CAE3: 'mov edx, dword ptr [eax + 0x184]',
            0x49CAF1: 'call 0x53f300',
            0x49CB09: 'call 0x540830',
            0x49CB1B: 'mov ecx, dword ptr [eax + 0x550]',
            0x49CB4D: 'add edx, 0x558',
            0x49CB60: 'add ecx, 0x554',
            0x49CB88: 'call 0x553d10',
        },
    )
    for i, first, second in [(22, 0x4B862F, 0x4B96DF), (28, 0x4B8CC8, 0x4B9D8F), (46, 0x4B862F, 0x4B9C39)]:
        require(
            c.u32(0x4BA450 + 4 * c.pe[0x4BA48C + i - 22 - BASE]) == first
            and c.u32(0x4BA4A8 + 4 * c.pe[0x4BA4F0 + i - 22 - BASE]) == second,
            f'4B73C0 target {i}',
        )
    for va, n in ((0x107E8BC, 7.45), (0x107E8B8, 7.1)):
        require(struct.unpack_from('<f', c.pe, va - BASE)[0] == single(n), f'long range {va:X}')
    for pc, value in [
        (0x107AB40, 0.5),
        (0x107E968, 33.0),
        (0x107E440, 2.425),
        (0x107E438, 2.424999952316284),
        (0x107E430, 6.25),
        (0x107E700, single(7.1)),
        (0x107E578, single(1.1)),
        (0x107E730, single(0.95)),
        (0x107F6B0, 0.68),
        (0x107AB28, 8),
        (0x107E948, single(0.92)),
        (0x107E958, single(0.65)),
        (0x107E750, 0.85),
        (0x107E748, 0.6),
        (0x107D9D0, 0.7),
        (0x111E360, 32767),
        (0x107DDB0, 100),
    ]:
        require(struct.unpack_from('<d', c.pe, pc - BASE)[0] == value, f'threshold {pc:X}')


def report(c, tags, reads, record, check):
    verify(c)
    names = {52 + 4 * i: name for i, (name, _, _) in enumerate(tags)}
    previous = {r.pc: r.offset for v in reads.values() for r in v}
    helpers = {fn: c.sigs[fn].count('float a') for group in HELPERS.values() for fn in group}
    calls, groups = defaultdict(list), defaultdict(list)
    offsets, direct = defaultdict(set), Counter()
    lines = set()
    for target, fn, pc, args, clines in sites(c, helpers):
        values = tuple(v.name for v in args)
        calls[target].append(pc)
        groups[target, values].append((fn, pc))
        lines.update(clines)
        for v in args:
            if '+' in v.name:
                offset = int(v.name.split('+')[1])
                offsets[offset].add(v.load)
                if v.load in previous:
                    require(previous[v.load] == offset, f'ability offset {v.load:X}')
                    direct[offset] += 1
        record(
            'shot-inputs',
            f'{target:X}',
            f'{fn:X}',
            f'{pc:X}',
            len(args),
            *values,
            *([''] * (4 - len(args))),
            ','.join(f'{v.load:X}' for v in args),
            ','.join(f'{v.base:X}' if v.base else '-' for v in args),
            ','.join('/'.join(f'{i:X}' for i in v.stores) or '-' for v in args),
            ','.join(map(str, clines)),
        )
    reversed_args = groups[0x49D920, ('G+88', 'G+84', 'D', 'G+168')]
    require(
        reversed_args == [(0x53F730, pc) for pc in (0x53F7FB, 0x53F836, 0x53F8B2, 0x53F8ED)],
        '53F730 order',
    )
    count = sum(map(len, calls.values()))
    out = [
        '# 投籃、火鍋、籃板：運算式和實參',
        '',
        '[判讀](../court.md) · [場上能力欄](abilities.md) · [工具](../../tools/audit/shot_inputs.py)',
        '',
        f'對 **{len(helpers)} 個指定函式**核對 x87 算術和 C 的括號，回查 {count} 個 PE 直接呼叫、{len(lines)} 個 C 呼叫行。不是完整命中模型。尤其注意 `49D920`：`53F730` 四處的前兩個欄和 `4B86C8` 相反。',
        '',
        '## 只到這個函式的回傳值',
        '',
        '由 PE 沿 x87 堆疊重組運算，對 `fsubr` 反轉運算元，`4B7250` 的兩次同式和上限分開檢查。與 C 消除轉型後的算術結構對讀；**常數取六位有效數字**，不還原暫存捨入。a1 起是形式參數，非固定位移。`49D800()`、`96E360()` 都約 4.9。',
    ] + table('組', '函式', 'C 起行', '算術結構（約）', 'PE 呼叫')
    for section, fns in HELPERS.items():
        for fn in fns:
            text = formula(c, fn).replace('sub_', 'fn')
            out.append(row(section, f'{fn:X}', c.line[fn] + 1, f'`{text}`', len(calls[fn])))
    out += [
        '',
        '## 逐呼叫點回讀堆疊',
        '',
        '從 call 向前找寫入 `[esp]` 的連續實參，最後一次寫入是 a1。`fild` 讀有號整數、`fld` 讀浮點。`0` 要見到 `fldz`。下列同形列合併，以 `shot-inputs.tsv` 的 call 查原讀值點。',
        '',
        '- P：經角色 +1256（0x4E8），G：`5807F0` 以管理器 +104 查表的回傳值。G/P 表示局部槽在此之前可見兩種來源的寫入，**未選定執行分支或假定兩者相同**。arg1 是呼叫者自己的第一個顯式參數指標，不另命名。',
        '- D：`53B480`，D2：`53A560`，皆先將 y 差歸零再呼叫 `487D10`。只認緊接的 x87 回傳值或之前只有一次 `fstp` 的區域槽。a1 等單獨出現表示原樣轉交。',
        '- `loadVAs / baseVAs / storeVAs` 各自按參數順序，後兩欄列取基底或取距離的指令、暫存來源寫點（多筆以 / 分）。`Clines` 是同一呼叫者和目標的 C 候選行，不按出現次序硬配。',
        '- `4BA640` L190054/059 分別呼 `4B7250` 和 `4B7200`。L190061 合成 `a3 * 0.5`；看 PE 的 `4BB1EE → 4BB1F6` 和 `4BB221 → 4BB229`，兩臂各把**回傳的 ST(0)** 乘 `0.5`，存 float 到 EBP−32，再在 `4BB235` 與 `33.0` 比。不能據此把折半的來源當成另一個外來引數。',
    ] + table('目標', '實參順序', '數量', '所在函式', '呼叫 VA')
    for (target, values), points in groups.items():
        out.append(
            row(
                f'{target:X}',
                ', '.join(values),
                len(points),
                ', '.join(f'{i:X}' for i in sorted({f for f, _ in points})),
                ', '.join(f'{i:X}' for _, i in points),
            )
        )
    out += [
        '',
        '## 與舊讀點取交集',
        '',
        '以下只數呼叫前的欄位載入指令 VA。不含式內再讀、後續修正等其他位置。`player-reads.tsv` 限定區間與三指令形狀，只收部分直接讀，沒有命中不表示該欄沒用。',
    ] + table('十進位位移', '讀法', '場上能力候選', '此處讀點', '舊表也有')
    for offset, pcs in sorted(offsets.items()):
        out.append(
            row(
                offset,
                'fild' if offset in names else 'fld',
                names.get(offset, '–'),
                len(pcs),
                direct[offset],
            )
        )
    out += (
        [
            '',
            '例：`53F74A` 的距離存在 `[ebp−8]`，C L247173–247174 看似寫死 1。L247178–247195 的條件是請求 11 且子碼 115–118；四次 `49D920` 以 +88 開頭，+84 第二。L247198–247205 另一臂的 `4BA570` 則以 +84 開頭。按 115/116、117/118、12:21/22 三組看，`11B68A4` 為 0 時起始倍率約為 1、0.95、0.68；非零為 1.1、1.1、0.92。其後仍有修正；`53FA91…53FAAB` 又是距離，不是 L247218 的 3。',
            '',
            '`4868C5–486AF0`、`96A472–96A5F9` 以水平距離判斷角色 +1580。對有限值，小於 2.425 寫 6，否則在 6.25 以內寫 8，超出寫 12。這與[軌跡分區](solutions.md)不同。`4B73C0` 的第一張表把 22 和 46 都導到 `4B862F`。還有倍率、上限、判定、第二張分派表、部分支路再判等；不能從上表直接換算某招命中率。',
            '',
            '## 兩次分派與另一次判定',
            '',
            '`4B73C0` 的兩張跳表都減 22，但分別用 `4BA48C → 4BA450` 和 `4BA4F0 → 4BA4A8`。`4B82A6` 把局部碼存到角色 +1480，`4B82B6` 仍可經 `53F280` 改局部碼：角色 +2414 非零改 23 或 25，否則 +2415 非零改 24 或 26（L246933–246956）。下表以進入各表時的碼為準。',
        ]
        + table('碼', '第一表', '第二表', '後一處的例子')
        + [
            row(22, '4B862F', '4B96DF', '另看方向；可寫請求 11:0，也可修正後再判'),
            row(28, '4B8CC8', '4B9D8F', '請求 12:1，當前 33:6，再呼叫 4A0C20'),
            row(46, '4B862F', '4B9C39', '4B9CA8 以 11:141 進 4E2E80'),
            '',
            '`49BDC0(0)` L174947–174978 有另一組條件：11:115…118 或 12:21…22。PE 在 `49CA2D / 49CA87 / 49CABD` 三處呼叫 `53F730`，對到 C 兩行；`11B68A4` 非零且角色 +1580 為 8 的一支將 +1916 上限設為 6，再乘 `1−0.1×此欄`。三支均見 `4C8F20 → v97`，再到 `49CAF1 → 53F300`、`49CB09 → 540830`、`49CB88 → 553D10`。詳見[動作條件](court-events.md)、[球欄位](ball-states.md)和[分區選表](solutions.md)。',
        ]
    )
    publish('shot-inputs.md', out, check)
