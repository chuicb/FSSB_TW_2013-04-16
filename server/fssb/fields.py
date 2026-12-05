# -*- coding: utf-8 -*-
"""Typed field readers/writers for game payloads.

These mirror the client's decomposer (analysis/04) and composer (analysis/03)
so packet layouts can be expressed once and used in both directions.

Client reader  ->  here            width
  sub_C6F0E0 / C6F320   u8          1
  sub_C6F140            u16         2
  sub_C6F1A0 / C6F260   u32         4
  sub_C6F2C0            f32         4   (u16 when coords are compressed)
  sub_C6F080            bytes       n

Coordinate compression: when the global `dword_11B6A68` is non-zero the client
sends/receives an int16 instead of a float, produced by sub_9A7F70.  A server
must therefore decide per packet which layout to use.  The safe rule is to look
at the declared payload length: the two layouts differ in size.  Both variants
are implemented below.
"""
import struct

COORD_SCALE = 32.0          # sub_9A7F70 quantisation step (see analysis/03 §3.2)


class Reader(object):
    """Sequential payload reader, mirroring the client's decomposer cursor."""

    __slots__ = ('buf', 'pos')

    def __init__(self, buf, pos=0):
        self.buf = buf
        self.pos = pos

    def _take(self, n):
        if self.pos + n > len(self.buf):
            raise ValueError('payload underrun: need %d at %d, have %d'
                             % (n, self.pos, len(self.buf)))
        v = self.buf[self.pos:self.pos + n]
        self.pos += n
        return v

    def u8(self):
        return self._take(1)[0]

    def i8(self):
        return struct.unpack('<b', self._take(1))[0]

    def u16(self):
        return struct.unpack('<H', self._take(2))[0]

    def i16(self):
        return struct.unpack('<h', self._take(2))[0]

    def u32(self):
        return struct.unpack('<I', self._take(4))[0]

    def i32(self):
        return struct.unpack('<i', self._take(4))[0]

    def f32(self):
        return struct.unpack('<f', self._take(4))[0]

    def bytes(self, n):
        return self._take(n)

    def rest(self):
        v = self.buf[self.pos:]
        self.pos = len(self.buf)
        return v

    # ---- coordinate helpers ----
    def coord(self, compressed):
        """Read one coordinate in whichever layout the client used."""
        if compressed:
            return self.i16() / COORD_SCALE
        return self.f32()

    def coords(self, n, compressed):
        return [self.coord(compressed) for _ in range(n)]

    def done(self):
        return self.pos == len(self.buf)


class Writer(object):
    """Sequential payload writer."""

    __slots__ = ('parts',)

    def __init__(self):
        self.parts = []

    def _put(self, fmt, v):
        self.parts.append(struct.pack(fmt, v))
        return self

    def u8(self, v):
        return self._put('<B', v & 0xFF)

    def i8(self, v):
        return self._put('<b', v)

    def u16(self, v):
        return self._put('<H', v & 0xFFFF)

    def i16(self, v):
        return self._put('<h', v)

    def u32(self, v):
        return self._put('<I', v & 0xFFFFFFFF)

    def i32(self, v):
        return self._put('<i', v)

    def f32(self, v):
        return self._put('<f', v)

    def bytes(self, v):
        self.parts.append(bytes(v))
        return self

    def coord(self, v, compressed):
        if compressed:
            return self.i16(int(round(v * COORD_SCALE)))
        return self.f32(v)

    def coords(self, vs, compressed):
        for v in vs:
            self.coord(v, compressed)
        return self

    def build(self):
        return b''.join(self.parts)
