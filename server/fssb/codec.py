# -*- coding: utf-8 -*-
"""Schema-driven payload encoding and decoding.

For the ~150 ids whose layout the client's own reader reveals, this builds a
correct payload without hand-writing every packet:

    payload = encode(1101, [7, ['Ash'], 11, 22, 33, 44, 1.5, ['Fire','Ice'], 99])

Field script tokens (see schemas.py):
    u8 i8 u16 u32 f32   one scalar
    bytes               [u32 strlen+1][data][NUL]      one blob
    nbytes              [u32 count] then count x bytes

Text is Big5-encoded; the length prefix counts the trailing NUL.
"""
import struct

from . import schemas

SIZE = schemas.SIZE


class SchemaError(Exception):
    pass


def script(pid, variant='plain'):
    """The field script for an id, or None when unknown."""
    spec = schemas.OUTGOING.get(pid)
    if spec is None:
        return None
    if variant == 'compressed' and spec.get('compressed'):
        return spec['compressed']
    return spec['script'] or None


def _text(s):
    b = s.encode('big5', 'replace') if isinstance(s, str) else bytes(s)
    return struct.pack('<I', len(b) + 1) + b + b'\0'


def _as_list(v):
    if isinstance(v, (list, tuple)):
        return list(v)
    return [] if v is None else [v]


def encode(pid, values, variant='plain'):
    """Serialise one record.  `values` has one entry per script token."""
    sc = script(pid, variant)
    if sc is None:
        raise SchemaError('no outgoing schema for id %d' % pid)
    if len(values) != len(sc):
        raise SchemaError('id %d: %d tokens but %d values'
                          % (pid, len(sc), len(values)))
    out = bytearray()
    for tok, v in zip(sc, values):
        if tok == 'bytes':
            for it in _as_list(v):
                out += _text(it)
        elif tok == 'nbytes':
            items = _as_list(v)
            out += struct.pack('<I', len(items))
            for it in items:
                out += _text(it)
        elif tok == 'u8':
            out += struct.pack('<B', v & 0xFF)
        elif tok == 'i8':
            out += struct.pack('<b', v)
        elif tok == 'u16':
            out += struct.pack('<H', v & 0xFFFF)
        elif tok == 'u32':
            out += struct.pack('<I', v & 0xFFFFFFFF)
        elif tok == 'f32':
            out += struct.pack('<f', float(v))
        else:
            raise SchemaError('id %d: unknown token %r' % (pid, tok))
    return bytes(out)


def decode(pid, buf, variant='plain'):
    """Parse one record.  Returns None when the payload does not fit."""
    sc = script(pid, variant)
    if sc is None:
        raise SchemaError('no outgoing schema for id %d' % pid)
    pos = 0
    out = []
    for tok in sc:
        try:
            if tok == 'bytes':
                ln = struct.unpack_from('<I', buf, pos)[0]
                pos += 4
                raw = buf[pos:pos + ln]
                pos += ln
                out.append(raw.split(b'\0')[0].decode('big5', 'replace'))
            elif tok == 'nbytes':
                n = struct.unpack_from('<I', buf, pos)[0]
                pos += 4
                items = []
                for _ in range(n):
                    ln = struct.unpack_from('<I', buf, pos)[0]
                    pos += 4
                    raw = buf[pos:pos + ln]
                    pos += ln
                    items.append(raw.split(b'\0')[0].decode('big5', 'replace'))
                out.append(items)
            else:
                sz = SIZE[tok]
                if pos + sz > len(buf):
                    return None
                raw = buf[pos:pos + sz]
                pos += sz
                if tok == 'u8':
                    out.append(raw[0])
                elif tok == 'i8':
                    out.append(struct.unpack('<b', raw)[0])
                elif tok == 'u16':
                    out.append(struct.unpack('<H', raw)[0])
                elif tok == 'u32':
                    out.append(struct.unpack('<I', raw)[0])
                else:
                    out.append(struct.unpack('<f', raw)[0])
        except struct.error:
            return None
    if pos != len(buf):
        return None
    return out


def fixed_size(pid, variant='plain'):
    """Bytes per record when the layout is fixed-width, else None."""
    sc = script(pid, variant)
    if sc is None:
        return None
    if any(t in ('bytes', 'nbytes') for t in sc):
        return None
    return sum(SIZE[t] for t in sc)


def decode_ok(pid, payload, incoming=False):
    """True when `payload` matches the known schema for that direction.

    Returns None when the layout contains a variable-length field (we cannot
    judge a size then).
    """
    spec = (schemas.INCOMING if incoming else schemas.OUTGOING).get(pid)
    if spec is None:
        return False
    sc = spec['script']
    if any(t in ('bytes', 'nbytes') for t in sc):
        return None
    return len(payload) == sum(SIZE[t] for t in sc)


def fits(pid, payload):
    """True when `payload` parses cleanly against the known schema."""
    try:
        return decode(pid, payload) is not None
    except SchemaError:
        return False
