# -*- coding: utf-8 -*-
"""Random round-trip vectors for the field reader/writer.

Not a layout check - a check that the TypeScript port of fields.py is the same
arithmetic.  The expectations are the bytes the Python Writer produces for a
seeded pseudo-random sequence, so a transposed branch shows up immediately.

    .venv/bin/python analysis/dump_field_vectors.py
"""
import json
import sys

sys.path.insert(0, 'server')

from fssb.fields import Reader, Writer, COORD_SCALE

OUT = 'ts/test/vectors/fields.json'
SEED = 0xC0FFEE


def lcg(seed):
    state = seed & 0xFFFFFFFF

    def nxt(n):
        nonlocal state
        state = (state * 1103515245 + 12345) & 0xFFFFFFFF
        return (state >> 8) % n if n else 0

    return nxt


def main():
    nxt = lcg(SEED)
    cases = []

    # --- every scalar type, at its boundaries ---------------------------
    boundaries = {
        'u8': [0, 1, 0x7f, 0x80, 0xfe, 0xff],
        'i8': [-128, -1, 0, 1, 127],
        'u16': [0, 1, 0x7fff, 0x8000, 0xfffe, 0xffff],
        'i16': [-32768, -1, 0, 1, 32767],
        'u32': [0, 1, 0x7fffffff, 0x80000000, 0xfffffffe, 0xffffffff],
        'i32': [-2147483648, -1, 0, 1, 2147483647],
    }
    for kind, values in boundaries.items():
        w = Writer()
        for v in values:
            getattr(w, kind)(v)
        buf = w.build()
        r = Reader(buf)
        got = [getattr(r, kind)() for _ in values]
        assert got == values, (kind, got, values)
        assert r.done
        cases.append({'kind': kind, 'values': values, 'bytes': buf.hex()})

    # --- floats ---------------------------------------------------------
    floats = [0.0, 1.0, -1.0, 0.5, 123.456, -9.876, 1e-8, 3.5e7]
    w = Writer()
    for v in floats:
        w.f32(v)
    cases.append({'kind': 'f32', 'values': floats, 'bytes': w.build().hex()})

    # --- coordinates, both layouts --------------------------------------
    import struct
    coords = [0.0, 1.0, -1.0, 32.0, -32.0, 3.5]
    for mode in ('float', 'compressed'):
        w = Writer()
        w.coords(coords, compressed=(mode == 'compressed'))
        buf = w.build()
        r = Reader(buf)
        got = r.coords(len(coords), compressed=(mode == 'compressed'))
        if mode == 'compressed':
            coords2 = [struct.unpack('<h', struct.pack('<h', v))[0] / COORD_SCALE for v in
                       [int(round(c * COORD_SCALE)) for c in coords]]
            # int16 wraps, so compare against what the writer actually stored
            got_expected = coords2
        else:
            got_expected = [struct.unpack('<f', struct.pack('<f', c))[0] for c in coords]
        assert got == got_expected, (mode, got, got_expected)
        cases.append({'kind': 'coords-' + mode, 'values': got_expected,
                      'bytes': buf.hex()})

    # --- bytes and rest --------------------------------------------------
    w = Writer()
    payload = bytes(nxt(256) for _ in range(17))
    w.bytes(payload).u32(0xDEADBEEF)
    buf = w.build()
    r = Reader(buf)
    assert r.bytes(17) == payload
    assert r.u32() == 0xDEADBEEF
    assert r.done
    cases.append({'kind': 'bytes-u32', 'bytes': buf.hex(), 'blob': payload.hex()})

    w = Writer()
    blob = bytes(nxt(256) for _ in range(9))
    w.u8(7).bytes(blob)
    buf = w.build()
    r = Reader(buf)
    assert r.u8() == 7
    assert r.rest() == blob
    assert r.done
    cases.append({'kind': 'rest', 'bytes': buf.hex(), 'blob': blob.hex()})

    # --- a mixed record, to catch ordering errors ----------------------
    w = Writer()
    w.u32(0x12345678).u16(0xABCD).u8(9).i32(-77).f32(2.5).bytes(b'ABC')
    buf = w.build()
    r = Reader(buf)
    rec = [r.u32(), r.u16(), r.u8(), r.i32(), r.f32(), r.bytes(3).decode()]
    assert rec == [0x12345678, 0xABCD, 9, -77, 2.5, 'ABC'], rec
    assert r.done
    cases.append({'kind': 'mixed', 'bytes': buf.hex()})

    # --- underrun must raise, not silently return zeros ----------------
    short = b'\x01\x02'
    try:
        Reader(short).u32()
    except ValueError:
        pass
    else:
        raise AssertionError('u32 on a 2-byte buffer must raise')

    with open(OUT, 'w') as f:
        json.dump({'note': 'generated; do not hand-edit', 'coord_scale': COORD_SCALE,
                   'cases': cases}, f, indent=2, sort_keys=True)
        f.write('\n')
    print('wrote %s: %d cases' % (OUT, len(cases)))


if __name__ == '__main__':
    main()
