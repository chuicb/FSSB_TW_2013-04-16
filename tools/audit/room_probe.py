"""Evidence shared by the Room audits. These idioms refer to this build, not a packet parser."""

import re

from client import instructions, publish, require
from creation_ui import received, text
from lobby_ui import Copy
from ui_calls import literal
from wire import COPY, integer, push_args

MAIN = 'ui_room/ui_room_2e_twn.bml'
FREE = 'ui_room/ui_room_freecourt_2e.bml'
READY = 'ui_room/ui_room_ready.bml'
MODE = 0x805F10
ENTER = 0x806050
BUTTON = 0x81BD40
ACTION = 0x823C60
COMMAND = 0x596190


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        '[房內流程](../room.md) · [大廳](../lobby.md) · [選場](../ui.md) · [比賽](../match.md)',
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'room-{name}.md', lines, check)


def at(c, pc):
    code = c.asm(c.fn_at(pc))
    return code, next(i for i, ins in enumerate(code) if ins[0] == pc)


def immediate(c, pc, target, arg=1):
    """Numbered from one, closest push first. No evaluation of register-valued arguments."""
    code, i = at(c, pc)
    require(code[i][1:] == ('call', hex(target)), f'{pc:X}: callee')
    args = push_args(code, i, arg)
    require(len(args) == arg and integer(args[-1]) is not None, f'{pc:X}: literal argument {arg}')
    return integer(args[-1])


def dispatch(c, routes, op, fn, widths, loops=(), scope='Room'):
    expected = [('↻' if i in loops else '') + str(w) for i, w in enumerate(widths)]
    pc, sites = received(c, routes, scope, op, fn, expected)
    instructions(c, {pc: f'call {fn:#x}'})
    return pc, sites


def destination(code, i, bases):
    """Decode the reviewed memcpy destinations: local, field, or indexed array.

    bases maps the size of a negative EBP displacement to (symbol, bias), e.g.
    the pointer already holding I+4728. Field offsets below are from I, not I+4728.
    """
    pc, op, arg = code[i]
    require(i >= 2 and (op, arg) == ('call', COPY), f'{pc:X}: copy')
    _, kind, expression = code[i - 2]
    reg, _, value = expression.partition(', ')
    require(code[i - 1][1:] == ('push', reg), f'{pc:X}: destination push')
    if kind == 'lea' and value.startswith('[ebp'):
        m = re.fullmatch(r'\[ebp(?: \+ (e.x)\*([24]))? - (0x\w+|\d+)\]', value)
        require(m, f'{pc:X}: local address')
        if m[1]:
            require(
                i >= 3 and code[i - 3][1] == 'mov' and code[i - 3][2].startswith(m[1] + ', dword ptr [ebp - '),
                f'{pc:X}: index',
            )
        return 'EBP', -int(m[3], 0), int(m[2] or 0)
    require(i >= 3, f'{pc:X}: missing base pointer')
    _, load, args = code[i - 3]
    m = re.fullmatch(r'(e.x), dword ptr \[ebp - (0x\w+|\d+)\]', args)
    require(load == 'mov' and m and int(m[2], 0) in bases, f'{pc:X}: base pointer')
    name, bias = bases[int(m[2], 0)]
    if kind == 'add':
        require(reg == m[1], f'{pc:X}: field base')
        return name, bias + int(value, 0), 0
    indexed = re.fullmatch(r'\[(e.x) \+ (e.x)(\*4)? \+ (0x\w+)\]', value)
    require(kind == 'lea' and indexed and indexed[1] == m[1], f'{pc:X}: field array')
    index = indexed[2]
    if indexed[3]:
        step = 4
    elif i >= 4 and code[i - 4][1:] == ('shl', f'{index}, 6'):
        step = 64  # PopupRelax.v40, separate team loops
    else:
        require(i >= 4 and code[i - 4][1:] == ('imul', f'{index}, {index}, 0xc'), f'{pc:X}: local row stride')
        step = 12
    return name, bias + int(indexed[4], 0), step


def copied(c, sites, widths, lines, bases):
    """The PE can keep a copy whose result IDA omitted. For those sites do not invent a C read."""
    for pc, width, line in zip(sites, widths, lines, strict=True):
        code, i = at(c, pc)
        if line:
            require(
                c.fn(line) == c.fn_at(pc) and ('a2' in c.lines[line] or 'Src' in c.lines[line]),
                f'L{line}: read',
            )
        yield Copy(pc, line, width, *destination(code, i, bases))


def address(p):
    return f'{p.base}{p.offset:+}' + (f'+{p.step}i' if p.step else '')


def translated(c, sc, pc):
    code, i = at(c, pc)
    key = literal(c, code[i][2])
    require(
        code[i][1] == 'push' and key and key.startswith('T_') and code[i + 1][1:] == ('call', '0x42ff80'),
        f'{pc:X}: text key',
    )
    require(
        any((op, arg) == ('call', '0x9b9890') for _, op, arg in code[i + 2 : i + 8]), f'{pc:X}: text lookup'
    )
    return key, *text(sc, key)


def command_case(c, key):
    """The small nonnegative values of Room.v40, not network IDs."""
    instructions(
        c,
        {
            0x82DC2E: 'cmp dword ptr [ebp - 0x103c0], 0x29',
            0x82DC41: 'movzx edx, byte ptr [ecx + 0x82f864]',
            0x82DC48: 'jmp dword ptr [edx*4 + 0x82f80c]',
        },
    )
    require(0 <= key <= 41, 'Room command')
    return c.u32(0x82F80C + 4 * (c.u32(0x82F864 + key) & 255))


def setter(c, pc):
    """Room's one-argument button calls. Negative source = lookup local, positive = S field.

    Accept only the reviewed EBP loads and double member loads with the same base local.
    None as argument is the specific 1853==0 idiom, not an unknown register.
    """
    code, i = at(c, pc)
    _, op, target = code[i]
    _, load, expr = code[i - 1]
    vt = re.fullmatch(r'(e.x), dword ptr \[(e.x) \+ (0x2[04])\]', expr)
    require(op == 'call' and load == 'mov' and vt and vt[1] == target, f'{pc:X}: control v8/v9')
    j = next((j for j in range(i - 2, max(-1, i - 10), -1) if code[j][1] == 'push'), None)
    require(j is not None and i - j in (5, 7, 8), f'{pc:X}: button argument')

    def mem(k):
        _, inst, operand = code[j + k]
        m = re.fullmatch(r'(e.x), dword ptr \[(e.x|ebp)(?: ([+-]) (0x[0-9a-f]+|\d+))?\]', operand)
        require(inst == 'mov' and m, f'{pc:X}: button pointer')
        return m[1], m[2], (-1 if m[3] == '-' else 1) * int(m[4] or '0', 0)

    reg, base, local = mem(1)
    require(base == 'ebp' and local < 0, f'{pc:X}: button local')
    if i - j == 5:
        require(mem(2) == (vt[2], reg, 0) and mem(3) == ('ecx', base, local), f'{pc:X}: lookup result')
        source = local
    else:
        a, x, source = mem(2)
        b, y, z = mem(3)
        other, u, v = mem(4)
        require(
            x == reg and (y, z) == (base, local) and (u, v) == (b, source) and source > 0, f'{pc:X}: same field'
        )
        if i - j == 7:
            require(other == 'ecx' and mem(5) == (vt[2], a, 0), f'{pc:X}: field result')
        else:
            require(
                mem(5) == (vt[2], a, 0) and code[i - 2][1:] == ('mov', f'ecx, {other}'),
                f'{pc:X}: indirect field',
            )
    value = code[j][2]
    if value == 'edx':
        require(
            j >= 4
            and code[j - 4][1:] == ('movzx', 'edx, byte ptr [ecx + 0x73d]')
            and [r[1:] for r in code[j - 3 : j]] == [('neg', 'edx'), ('sbb', 'edx, edx'), ('add', 'edx, 1')],
            f'{pc:X}: !1853',
        )
        arg = None
    else:
        require(value in ('0', '1'), f'{pc:X}: control literal')
        arg = int(value)
    return source, int(vt[3], 0) // 4, arg
