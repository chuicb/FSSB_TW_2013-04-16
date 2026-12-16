"""Build-specific evidence shared by the opening and restart reports. No client or transport emulation."""

import struct
from math import isfinite

from client import BASE, instructions, publish, require


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        '[開場與復位](../opening.md) · [房內](../room.md) · [場上訊息](../peer.md) · [比賽](../match.md)',
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'opening-{name}.md', lines, check)


def slot(c, layer, index, expected):
    vt = c.vt['CLogicLayer_' + layer]
    require(c.u32(vt + 4 * index) == expected, f'{layer}.v{index}')
    return vt


def sites(c, fn, target):
    return tuple(pc for pc, op, arg in c.asm(fn) if op == 'call' and arg == hex(target))


def census(c, expected):
    """Check direct E8 sites in both directions; do not include vtable or inferred edges."""
    found = c.xrefs(set(expected))
    for target, pcs in expected.items():
        require(tuple(found.get(target, ())) == tuple(pcs), f'direct sites → {target:X}')
        instructions(c, {pc: f'call {target:#x}' for pc in pcs})


def string(c, pc, wide=False):
    _, arg = next((op, arg) for p, op, arg in c.asm(c.fn_at(pc)) if p == pc and op == 'push')
    address = int(arg, 0)
    require(0x106D000 <= address < 0x1181000, f'{pc:X}: expected literal')
    buf = c.pe[address - BASE : address - BASE + 256]
    if wide:
        end = next(i for i in range(0, len(buf), 2) if buf[i : i + 2] == b'\0\0')
        return buf[:end].decode('utf-16le')
    return buf[: buf.index(0)].decode('ascii')


def float32(bits):
    return struct.unpack('<f', struct.pack('<I', bits))[0]


def compact(x):
    """Short decimal for the TSV that still round-trips to the same stored float."""
    require(isfinite(x), 'not a finite binary32')
    raw = struct.pack('<f', x)
    for digits in range(1, 10):
        s = format(x, f'.{digits}g')
        if struct.pack('<f', float(s)) == raw:
            return s
    raise ValueError('not a finite binary32')


def direct(c, name, calls, record):
    """Export an audited call census. Names refer to the site, not the class of the object at runtime."""
    census(c, calls)
    for target, pcs in calls.items():
        for pc in pcs:
            record(name, f'{target:X}', f'{c.fn_at(pc):X}', f'{pc:X}')
