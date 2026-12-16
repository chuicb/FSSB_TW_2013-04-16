"""Small witnesses shared by the 2013-04-16 pass reports. Offsets are byte offsets."""

import re
import struct

from client import BASE, publish, require
from room_probe import at

CHAR = 0x1082624


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        '[傳接球](../passing.md) · [開場與復位](../opening.md) · [能力與技能](../gameplay.md) · [場上訊息](../peer.md)',
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'passing-{name}.md', lines, check)


def hx(pc):
    return f'{pc:X}' if pc is not None else ''


def slots(c, vt, expected):
    for index, target in expected.items():
        require(c.u32(vt + 4 * index) == target, f'{vt:X}.v{index} → {target:X}')


def ins(c, pc, delta=0):
    code, i = at(c, pc)
    require(0 <= i + delta < len(code), f'{pc:X}: function boundary')
    return code[i + delta]


def indexed(c, table_va, key, indexes=None):
    """Optional byte remap, then a PE32 jump table. Caller checks key range, bias and instructions."""
    require(key >= 0, 'negative jump table index')
    if indexes is not None:
        key = c.pe[indexes - BASE + key]
    return c.u32(table_va + key * 4)


def literal(c, pc):
    """Read a real constant, including its actual operand width, not IDA's decimal rendering."""
    _, op, arg = ins(c, pc)
    m = re.fullmatch(r'([dq])word ptr \[(0x[0-9a-f]+)\]', arg)
    require(m and op.startswith('f') and not op.startswith('fi'), f'{pc:X}: expected real constant')
    ty = 'd' if m[1] == 'q' else 'f'
    addr = int(m[2], 0)
    require(0x106D000 <= addr < 0x1181000, f'{pc:X}: real literal address')
    return op, addr, ty, struct.unpack_from('<' + ty, c.pe, addr - BASE)[0]
