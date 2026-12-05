# -*- coding: utf-8 -*-
"""Packet 6077 - the lobby SP/BP update (S->C).

This is the first lobby packet with a confirmed meaning *and* a place in the
client's dispatch table.  Handler `sub_71A0B0` (case 6077 of `sub_6F4690`):

    v12 = player-data block
    *(DWORD*)(v12 + 3916) = a2[1];        // payload[4..7]
    *(DWORD*)(v12 + 3912) = a2[2];        // payload[8..11]
    sprintf("%d", v15[625]);  -> text_lobby_userinfo_sp     (v15 = v12+1416)
    sprintf("%d", v15[624]);  -> text_lobby_userinfo_bp

because
    1416 + 625*4 = 3916   ->  SP
    1416 + 624*4 = 3912   ->  BP

So the payload is three u32:

    off  size  meaning
      0    4   unused (read into *a2 and discarded)
      4    4   SP
      8    4   BP

See analysis/08_part7_ui_interfaces.md §8.3.
"""
import struct

ID = 6077
SIZE = 12


class Stats(object):
    __slots__ = ('sp', 'bp', 'pad')

    def __init__(self, sp=0, bp=0, pad=0):
        self.sp, self.bp, self.pad = sp, bp, pad

    def __repr__(self):
        return 'Stats(sp=%d, bp=%d)' % (self.sp, self.bp)

    def __eq__(self, other):
        return (isinstance(other, Stats)
                and (self.sp, self.bp) == (other.sp, other.bp))


def build(stats):
    """Encode the 12-byte payload."""
    if not 0 <= stats.sp <= 0xFFFFFFFF or not 0 <= stats.bp <= 0xFFFFFFFF:
        raise ValueError('sp/bp must fit in u32')
    return struct.pack('<III', stats.pad & 0xFFFFFFFF,
                       stats.sp & 0xFFFFFFFF, stats.bp & 0xFFFFFFFF)


def parse(payload):
    """Decode a 6077 payload; None when the length is wrong."""
    if len(payload) != SIZE:
        return None
    pad, sp, bp = struct.unpack('<III', payload)
    return Stats(sp=sp, bp=bp, pad=pad)


def describe(payload):
    st = parse(payload)
    if st is None:
        return 'unparsed 6077 (%d bytes)' % len(payload)
    return '6077 sp=%d bp=%d' % (st.sp, st.bp)
