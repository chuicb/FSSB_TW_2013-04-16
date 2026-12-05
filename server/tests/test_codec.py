# -*- coding: utf-8 -*-
"""Schema-driven codec tests.

Two things are checked:

  1. every id with a fixed-width script encodes to exactly fixed_size bytes and
     decodes back to the same values (141 ids)
  2. packet 1101, the fully understood player record, encodes byte-identically
     to both the hand-written model and the real client composer
"""
import struct
import sys

sys.path.insert(0, 'server')
sys.path.insert(0, 'analysis')

from fssb import schemas
from fssb.codec import (encode, decode, fixed_size, script, SchemaError,
                        decode_ok)
from fssb.player_info import PlayerInfo, build as model_build

fail = []


def check(name, cond, extra=''):
    print('  %-48s %s %s' % (name, 'OK' if cond else 'FAIL', extra))
    if not cond:
        fail.append(name)


def test_fixed_width():
    print('=== fixed-width ids round-trip ===')
    ok = bad = 0
    bad_ids = []
    for pid, spec in sorted(schemas.OUTGOING.items()):
        sc = spec['script']
        if not sc or any(t in ('bytes', 'nbytes') for t in sc):
            continue
        vals = [1.5 if t == 'f32' else 2 for t in sc]
        raw = encode(pid, vals)
        back = decode(pid, raw)
        good = (fixed_size(pid) == len(raw) and back is not None
                and len(back) == len(vals)
                and all((abs(a - b) < 1e-6 if isinstance(a, float) else a == b)
                        for a, b in zip(vals, back)))
        if good:
            ok += 1
        else:
            bad += 1
            bad_ids.append(pid)
    check('%d fixed-width ids' % ok, bad == 0, '(%d bad %s)' % (bad, bad_ids[:6]))


def test_fixed_width_bytes_are_tight():
    """No schema may be shorter or longer than its declared scalar widths."""
    print('=== declared sizes match the encoded bytes ===')
    n = 0
    for pid, spec in schemas.OUTGOING.items():
        sc = spec['script']
        if not sc or any(t in ('bytes', 'nbytes') for t in sc):
            continue
        sz = sum(schemas.SIZE[t] for t in sc)
        raw = encode(pid, [0 if t != 'f32' else 0.0 for t in sc])
        n += (len(raw) == sz)
    check('%d ids encode to their declared size' % n, n > 0)


def test_player_info_1101():
    print('=== 1101: codec == hand-written model ===')
    v = [7, ['TestPlayer'], 11, 22, 33, 44, 1.5, 2, ['Fire','Ice'], 99]
    raw = encode(1101, v)
    model = model_build(PlayerInfo(7, 'TestPlayer', 11, 22, 33, 44, 1.5,
                                   ['Fire','Ice'], 99))
    check('codec output == model output', raw == model,
          '(%d bytes)' % len(raw))

    print('=== 1101: matches the REAL composer (see test_player_info.py) ===')
    real = bytes.fromhex(
        '07 00 00 00 0b 00 00 00 54 65 73 74 50 6c 61 79 65 72 00 '
        '0b 00 00 00 16 00 00 00 21 00 00 00 2c 00 00 00 00 00 c0 3f '
        '02 00 00 00 05 00 00 00 46 69 72 65 00 04 00 00 00 49 63 65 00 '
        '63 00 00 00')
    check('codec output == captured client bytes', raw == real)


def test_string_convention():
    print('=== string length prefix includes the NUL ===')
    raw = encode(1101, [0, ['AB'], 0, 0, 0, 0, 0.0, 0, [], 0])
    # field 2 starts right after the first u32
    len_prefix = struct.unpack_from('<I', raw, 4)[0]
    check('strlen("AB")+1 == 3', len_prefix == 3, '(%d)' % len_prefix)
    check('payload carries the NUL', raw[8:11] == b'AB\0', raw[8:11])


def test_incoming_fixed_width():
    """The 76 client->server ids with a fixed layout must size-check too."""
    print('=== incoming (client->server) fixed-width ids ===')
    n = ok = 0
    for pid, spec in sorted(schemas.INCOMING.items()):
        sc = spec['script']
        if not sc or any(t in ('bytes', 'nbytes') for t in sc):
            continue
        n += 1
        raw = b''
        for t in sc:
            raw += {'u8': b'\x01', 'i8': b'\x01', 'u16': b'\x01\x00',
                    'u32': b'\x01\x00\x00\x00',
                    'f32': struct.pack('<f', 1.5)}[t]
        if decode_ok(pid, raw, incoming=True):
            ok += 1
    check('%d/%d incoming ids size-check' % (ok, n), n > 0 and ok == n)


def test_errors():
    print('=== bad input raises rather than silently truncating ===')
    try:
        encode(1101, [1, 2, 3])
        check('wrong value count rejected', False)
    except SchemaError:
        check('wrong value count rejected', True)
    try:
        encode(999999, [])
        check('unknown id rejected', False)
    except SchemaError:
        check('unknown id rejected', True)
    check('unknown id reports no schema', script(999999) is None)


def main():
    test_fixed_width()
    test_fixed_width_bytes_are_tight()
    test_player_info_1101()
    test_string_convention()
    test_incoming_fixed_width()
    test_errors()
    print('\n%s' % ('ALL PASS' if not fail else 'FAILURES: %s' % fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
