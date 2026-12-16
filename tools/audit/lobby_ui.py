"""Small shared probes for the channel and lobby audits of this PE, C and BML set."""

import re
from typing import NamedTuple

from client import instructions, require
from dispatch import factory
from shop_fields import destination, source_steps
from ui_assets import layout, textures, widgets
from wire import SEND, describe_write, reads

POP = 'ui_pop_channel_list/ui_pop_channel_list.bml'
VS = 'ui_vslobby/ui_vslobby_match_channel_list.bml'
CLASSIC = 'ui_lobby/ui_lobby_roomlist_twn_classic.bml'
SHOWTIME = 'ui_lobby/ui_lobby_roomlist_twn_showtime.bml'


def screen(c, number, name, methods):
    cls = factory(c)[number]
    require(cls == 'CInterfaceLayer_' + name, f'layer {number}: class')
    for slot, fn in methods.items():
        require(c.u32(c.vt[cls] + 4 * slot) == fn, f'{name}.v{slot}')


def sends(c, sites):
    for pc, (op, size) in sites.items():
        tx = describe_write(c, pc, SEND)
        require((tx.op, tx.length) == (op, size), f'{pc:X}: primary write')


def viewport(count, current, proposed, window):
    """C3EF60, step 1 only. A zero count skips the store, even for a new target."""
    require(count >= 0 and current >= 0 and window > 0, 'scroll bar example')
    return max(0, min(proposed, count - window)) if count else current


class Control(NamedTuple):
    index: int
    tag: str
    kind: str
    sources: tuple
    targets: tuple
    children: int | None


def panel(sc, path):
    result = {}
    for i, w in widgets(path, sc.interfaces[path]):
        name, kind = w.findtext('id'), w.findtext('type').strip()
        require(name not in result, f'{path}#{i}: duplicate id')
        src, dest = w.find('source'), w.find('target')
        count = None
        if kind == 'radio':
            require(len(src) == len(dest) and all(e.tag == 'child' for e in [*src, *dest]), name)
            count = len(src)
        result[name] = Control(i, w.tag, kind, tuple(textures(src)), tuple(layout(dest)), count)
    return result


class Copy(NamedTuple):
    pc: int
    line: int
    width: int
    base: str  # EBP-relative local, or a page field on the screen, not the information object
    offset: int
    step: int = 0


def advances(c, fn):
    if fn != 0xA8B1B0:
        yield from source_steps(c, fn)
        return
    # VSLobby uses int a2 rather than int *a2, and a memcpy even in C for the header.
    require(
        'memcpy(&v44, (const void *)a2, sizeof(v44))' in c.lines[870619] and 'a2 + 4' in c.lines[870620],
        'VS team header',
    )
    yield 870619, 4
    for i in range(870621, c.stops[fn]):
        if m := re.fullmatch(r'Src = \(char \*\)Src \+ (\d+);', c.lines[i].strip()):
            require('Src' in c.lines[i - 1], f'L{i}: team advance')
            yield i - 1, int(m[1])


def copies(c, fn, widths, loops=()):
    """Join C cursor advances to PE copies in the channel and room list and shortcut readers, not a generic parser.

    All take their data as the first stack argument. Loop membership is independent
    of an indexed destination: the channel reader reuses one temporary row.
    """
    code = c.asm(fn)
    pos = {pc: i for i, (pc, _, _) in enumerate(code)}
    result = []
    for j, ((pc, size), (line, width), expected) in enumerate(
        zip(reads(c, fn, 1), advances(c, fn), widths, strict=True)
    ):
        require(size == ('↻' if j in loops else '') + str(width) and width == expected, f'{pc:X}: advance')
        i = pos[pc]
        _, op, arg = code[i - 2]
        reg, _, expr = arg.partition(', ')
        require(code[i - 1][1:] == ('push', reg), f'{pc:X}: destination')
        if op == 'add':  # page number in case 0; check receiver separately from stack locals
            base, slot = {
                0x709E00: ('Lobby', '0x8484'),
                0x719430: ('Lobby', '0x21c'),
                0x649F70: ('ClubLobby', '0x1b8'),
                0xA8B1B0: ('VSLobby', '0x1c4'),
            }[fn]
            require(code[i - 3][1:] == ('mov', f'{reg}, dword ptr [ebp - {slot}]'), f'{pc:X}: Lobby')
            result.append(Copy(pc, line, width, base, int(expr, 0)))
        elif m := re.fullmatch(r'\[ebp \+ (e.x)(\*2)? - (0x\w+)\]', expr):
            require(op == 'lea' and j in loops, f'{pc:X}: indexed local')
            if m[2]:
                step, load, local = 2, i - 3, '0x8c' if fn == 0xA8B1B0 else '0x94'
            else:
                step, load, local = 12, i - 4, {0x709E00: '0xf0', 0x71A320: '0xe0'}[fn]
                require(code[i - 3][1:] == ('imul', f'{m[1]}, {m[1]}, 0xc'), f'{pc:X}: row stride')
            require(code[load][1:] == ('mov', f'{m[1]}, dword ptr [ebp - {local}]'), f'{pc:X}: index')
            result.append(Copy(pc, line, width, 'EBP', -int(m[3], 0), step))
        else:
            offset, origin = destination(code, i)
            require(origin is None, f'{pc:X}: expected local')
            result.append(Copy(pc, line, width, 'EBP', offset))
    return result


def calls(c, targets):
    """Verify selected direct edges (target -> reviewed sites), without asserting reachability."""
    instructions(c, {pc: f'call {fn:#x}' for fn, sites in targets.items() for pc in sites})
