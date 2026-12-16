"""Small, build-specific witnesses for the create-character screens. No UI or network I/O."""

import re
from collections import Counter
from typing import NamedTuple

from client import require
from dispatch import factory
from ui_assets import widgets
from ui_calls import literal

TOP = 'button_character_top_'
NORMAL = 'ui_createchar/ui_createchar_2.bml'
PC = 'ui_pcbang/ui_pcbang_createpage_top.bml'
# slot 10 (name comparison), 40 (local), 41 (setup), 43 (dispatch)
SCREENS = {
    1: (0x61B360, 0x618C30, 0x6125F0, 0x617160),
    8: (0x65FE70, 0x65F7C0, 0x65F220, 0x65FDC0),
    9: (0x663280, 0x6615D0, 0x6605A0, 0x662810),
    10: (0x669320, 0x668510, 0x667100, 0x668C50),
    11: (0x672A00, 0x671420, 0x670AE0, 0x671E00),
    12: (0x898520, 0x897FC0, 0x8976B0, 0x8984B0),
    30: (0x79E060, 0x79BCA0, 0x795440, 0x7953E0),
    31: (0x7CD830, 0x7CD6C0, 0x7CD320, 0x7953E0),
}


def registry(c):
    types = factory(c)
    for key, targets in SCREENS.items():
        vt = c.vt[types[key]]
        require(tuple(c.u32(vt + 4 * n) for n in (10, 40, 41, 43)) == targets, f'layer {key}: creation vtable')
        yield key, types[key].removeprefix('CInterfaceLayer_'), vt, *targets


def witnesses(c, lines):
    for n, part in lines.items():
        require(part in c.lines[n], f'L{n}: expected {part}')


def controls(sc, source, tag='button'):
    pairs = [(w.findtext('id'), i) for i, w in widgets(source, sc.interfaces[source]) if w.tag == tag]
    require(len(pairs) == len(dict(pairs)), f'{source}: duplicate {tag} IDs')
    return dict(pairs)


def text(sc, key):
    ((number, value),) = sc.strings[key]
    return number, value


def csv(values):
    return ','.join(map(str, values))


class Compare(NamedTuple):
    line: int
    push: int
    call: int
    name: str
    prefix: bool


def clicks(c, layer):
    """C switch order is not always PE order. Match by exact literal and occurrence, not ordinal."""
    return comparisons(c, layer, SCREENS[layer][0])


def comparisons(c, layer, fn, *, partial=None):
    """The same literal comparison idiom is also used by radio and list handlers."""
    partial = dict(partial or {})
    source = {}
    for n in range(c.line[fn], c.stops[fn]):
        # Channel can have an exact and a prefix test on the same C line.
        for m in re.finditer(r'str(n?)cmp\(Str1, "([^"]+)"', c.lines[n]):
            source.setdefault((m[2], bool(m[1])), []).append(n)
    code = c.asm(fn)
    calls = []
    for i, (pc, op, arg) in enumerate(code):
        if op != 'call' or arg not in ('0xfe0dc6', '0xfe0e86'):
            continue
        push, inst, operand = code[i - 3]
        name = literal(c, operand)
        if not name:  # Non-IDs on Channel and VSLobby (L876494); mode 14 has runtime labels.
            require(
                (layer == 30 and pc > 0x79FF3C)
                or (layer == 1 and pc in (0x61C8AB, 0x61C92A))
                # Room fields at +1269, +1718 and +1751, not Str1 button names.
                or (layer == 3 and pc in (0x81D4B1, 0x81DF74, 0x81E24C))
                or (layer == 62 and pc == 0xA98618),
                f'{pc:X}: nonliteral ID',
            )
            continue
        require(inst == 'push' and code[i - 1][1] == 'push', f'{pc:X}: comparison')
        prefix = arg == '0xfe0e86'
        line = source[name, prefix].pop(0)
        if pc in partial:  # A983E9: only 21 bytes of a 22-byte literal. Not a full prefix match.
            size = partial.pop(pc)
            require(
                prefix
                and 0 < size < len(name)
                and code[i - 4][1:] == ('push', hex(size))
                and f'strncmp(Str1, "{name}", 0x{size:X}u)' in c.lines[line],
                f'{pc:X}: partial prefix',
            )
            name = name[:size]
        elif prefix:
            length = code[i - 4][1:]
            from_strlen = (
                length == ('push', 'eax')
                and code[i - 5][1:] == ('add', 'esp, 4')
                and code[i - 6][1:] == ('call', '0xfe0cac')
                and code[i - 7][1:] == ('push', operand)
            )
            require(from_strlen or length == ('push', hex(len(name))), f'{pc:X}: prefix length')
        calls.append(Compare(line, push, pc, name, prefix))
    require(not partial and not any(source.values()), f'layer {layer}: unmatched C comparisons')
    return calls


def buttons(c, layer):
    result = [site for site in clicks(c, layer) if not site.name.startswith('button_icon_')]
    require(max(Counter(site.name for site in result).values()) == 1, f'layer {layer}: repeated button')
    return {site.name: site for site in result}


def received(c, routes, scope, op, fn, widths):
    """A handler can be shared by several layers. Widths are physical sites, not a message grammar."""
    from wire import reads

    (r,) = [item for item in routes if (item.scope, item.op) == (scope, op)]
    require(r.fn == fn, f'{scope} {op}: handler')
    sites = reads(c, fn, r.arg)
    require([width for _, width in sites] == widths, f'{fn:X}: read sites')
    return r.pc, tuple(va for va, _ in sites)
