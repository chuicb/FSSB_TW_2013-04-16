"""Cross-check the UI ID → resource map → factory case → constructed vtable for this build."""

import re
from typing import NamedTuple

from client import instructions, require
from dispatch import factory
from wire import integer

TABLES = {
    'ui-registry': 'factory class order Cline mapVA factoryCall storeVA caseVA ctorCall ctor setVT vtable v40 v41 v43',
}


class Screen(NamedTuple):
    name: str
    order: int
    line: int
    mapping: int
    create: int
    store: int
    case: int
    call: int
    ctor: int
    set_vt: int
    vt: int


def registration(code, i, *, mapping=0xB20390):
    """B1D780: the map key and factory ID must match, as must both object offsets."""
    offset, factory_slot = {
        0xB20010: (8, 16),  # Render
        0xB201D0: (24, 32),  # Logic
        0xB20390: (40, 40),  # Interface
    }[mapping]
    disp = '8' if offset == 8 else hex(offset)
    require(14 <= i < len(code) - 8, 'truncated screen registration')
    pc = code[i][0]
    key, _, val = code[i - 14][2].partition(', ')
    number = integer(val)
    slot = code[i - 5][2].split(', ')[0]
    require(
        code[i - 14][1] == 'mov'
        and key.startswith('dword ptr [ebp - ')
        and code[i - 13][1:] == ('mov', 'eax, dword ptr [ebp - 0x7e4]')
        and code[i - 12][1:] == ('mov', 'ecx, dword ptr [eax + 4]')
        and code[i - 11][1:] == ('mov', 'edx, dword ptr [ebp - 0x7e4]')
        and code[i - 10][1:] == ('mov', 'eax, dword ptr [edx + 4]')
        and code[i - 9][1:] == ('mov', 'edx, dword ptr [ecx]')
        and code[i - 8][1:] == ('mov', 'ecx, eax')
        and code[i - 7][1:] == ('mov', 'eax, dword ptr [edx + 0x20]')
        and code[i - 6][1:] == ('call', 'eax')
        and slot.startswith('dword ptr [ebp - ')
        and code[i - 5][1:] == ('mov', f'{slot}, eax')
        and code[i - 4][1:] == ('lea', f'ecx, {key.removeprefix("dword ptr ")}')
        and code[i - 3][1:] == ('push', 'ecx')
        and code[i - 2][1:] == ('mov', 'ecx, dword ptr [ebp - 0x7e4]')
        and code[i - 1][1:] == ('add', f'ecx, {disp}')
        and code[i][1:] == ('call', hex(mapping))
        and code[i + 1][1:] == ('mov', 'esi, eax')
        and number is not None
        and code[i + 2][1:] == ('push', val)
        and code[i + 3][1:] == ('mov', f'edx, {slot}')
        and code[i + 4][1:] == ('mov', 'eax, dword ptr [edx]')
        and code[i + 5][1:] == ('mov', f'ecx, {slot}')
        and code[i + 6][1:] == ('mov', f'edx, dword ptr [eax + {factory_slot:#x}]')
        and code[i + 7][1:] == ('call', 'edx')
        and code[i + 8][1:] == ('mov', 'dword ptr [esi], eax'),
        f'screen registration {pc:X}',
    )
    return number, pc, code[i + 7][0], code[i + 8][0]


def verify(c):
    for vt, offset, target in (
        (0x10B9FCC, 32, 0xB24F20),  # system → system factory
        (0x10B9FCC, 44, 0xB24F80),  # system → resource system
        (0x10BA114, 12, 0xB25EB0),  # assign game factory
        (0x10BA114, 40, 0xB25FB0),  # make screen
        (0x10BA114, 48, 0xB260A0),  # create resource system
        (0x10838F8, 28, 0x59B7B0),  # game factory
        (0x10BA2D0, 44, 0xB1FF60),  # resource system → screen by key
    ):
        require(c.u32(vt + offset) == target, f'screen vtable {vt:X}+{offset}')
    instructions(
        c,
        {
            0x598597: 'mov dword ptr [eax], 0x10838f8',
            0x598607: 'mov eax, dword ptr [edx + 0xc]',
            0x59884F: 'mov eax, dword ptr [edx + 0x2c]',
            0x598860: 'call 0xb1d780',
            0xB24F2A: 'mov eax, dword ptr [eax + 0xc]',
            0xB24F8A: 'mov eax, dword ptr [eax + 0x28]',
            0xB2545E: 'mov eax, dword ptr [edx + 0x30]',
            0xB2546C: 'mov dword ptr [ecx + 0x28], edx',
            0xB260E5: 'call 0xb26170',
            0xB261AB: 'mov dword ptr [ecx], 0x10ba2d0',
            0xB1D78A: 'mov dword ptr [ebp - 0x7e4], ecx',
            0xB1FF70: 'add ecx, 0x28',
            0xB1FF73: 'call 0xb20440',
            0xB1FF78: 'mov eax, dword ptr [eax]',
            0xB203A0: 'call 0xb20900',
            0xB20433: 'add eax, 0x10',
            0xB20450: 'call 0xb20900',
            0xB204DD: 'add eax, 0x10',
            0xB25EBD: 'mov dword ptr [eax + 8], ecx',
            0xB25FBC: 'cmp dword ptr [eax + 8], 0',
            0xB25FD4: 'mov eax, dword ptr [edx + 0x1c]',
            0xB25FE2: 'mov dword ptr [ecx + 0xa8], edx',
            0x59B7E7: 'cmp dword ptr [ebp - 0x374], 0x6b',
            0x59B7FA: 'jmp dword ptr [ecx*4 + 0x59e0f4]',
        },
    )


def registry(c):
    verify(c)
    cases = factory(c)
    # Unlike the Layer_ classes, case 29 is not in the TCP vtable index.
    require('10A398C:' in c.lines[635107] and 'CInterfacePopupSelect' in c.lines[635107], 'UI case 29')
    vts = {**c.vt, 'CInterfacePopupSelect': 0x10A398C}
    code = c.asm(0xB1D780)
    regs = [registration(code, i) for i, (_, op, arg) in enumerate(code) if (op, arg) == ('call', '0xb20390')]
    lines = [n for n in range(c.line[0xB1D780], c.stops[0xB1D780]) if 'sub_B20390(' in c.lines[n]]
    # Neither the physical order of factory arms nor the order of insertions is numeric.
    starts = {n: c.u32(0x59E0F4 + 4 * n) for n in cases}
    order = sorted(starts.values())
    require(len(set(order)) == len(regs) == len(cases), 'screen factory branches')
    stops = dict(zip(order, [*order[1:], 0x59E0F4], strict=True))
    calls = [(va, integer(arg)) for va, op, arg in c.asm(0x59B7B0) if op == 'call']
    result = {}
    for j, (line, (n, mapping, create, store)) in enumerate(zip(lines, regs, strict=True)):
        text = c.lines[line - 2 : line + 2]
        var = text[0].split(' = ')[0].strip()
        require(
            n in cases
            and n not in result
            and text[0].endswith(f' = {n};')
            and f'sub_B20390(this + 10, &{var});' in text[2]
            and re.search(rf' \+ 40\)\)\(v\d+, {n}\);$', text[3]),
            f'C/PE screen ID L{line}',
        )
        start = starts[n]
        (_, alloc), (call, ctor) = [s for s in calls if start <= s[0] < stops[start]]
        vt = vts[cases[n]]
        (set_vt,) = (va for va, op, arg in c.asm(ctor) if (op, arg) == ('mov', f'dword ptr [eax], {vt:#x}'))
        require(alloc == 0xFE0CD6 and start < call < stops[start], f'screen constructor {n}')
        result[n] = Screen(
            cases[n].removeprefix('CInterfaceLayer_'),
            j,
            line,
            mapping,
            create,
            store,
            start,
            call,
            ctor,
            set_vt,
            vt,
        )
    return result


def emit(c, screens, record):
    for key, screen in screens.items():
        methods = [c.u32(screen.vt + 4 * slot) for slot in (40, 41, 43)]
        record('ui-registry', key, *screen[:3], *(f'{va:X}' for va in (*screen[3:], *methods)))
