# -*- coding: utf-8 -*-
"""Packet 6011 - the full lobby player-info packet (S->C).

This is the packet that actually fills the whole `ui_userinfo_tag.bml` panel.
Its handler is `sub_70D5E0` (case 0x177B of `sub_6F4690`), which stores the
payload into the player-data block and then calls `sub_70F350` to push the
values into the lobby widgets:

    sub_70F350:
      sprintf(Buffer, T_INFO_LOBBY_USERINFO_01, ...)   # the name, from +4057
      sub_C440E0(v6[49], Buffer)   -> text_lobby_userinfo_name
      sprintf_s(Buffer, 0x100, "%d", v19+2500)  -> SP
      sub_C440E0(v6[50], Buffer)   -> text_lobby_userinfo_sp
      sprintf_s(Buffer, 0x100, "%d", v19+2496)  -> BP
      sub_C440E0(v6[51], Buffer)   -> text_lobby_userinfo_bp

which is exactly the SP/BP pair that packet 6077 also writes (see
`fssb/player_stats.py`), so the two agree.

Payload layout (variant tag == 1), all offsets from the start of the payload,
verified against the `memcpy` calls at 0x70D721..0x70DA3C:

    off  size  destination            meaning
      0    4   -                      variant tag, must be 1
      4    4   [ebp-0x20]             read into a local only, never stored
      8    4   [ebp-0x140]            read into a local only
     12    4   [ebp-0x13C]            read into a local only
     16    4   [ebp-0x2C]             read into a local only
     20   15   v129+4057              **name**, fixed 15 bytes, NUL padded
     35    4   v129+4236              unnamed player field
     39    4   v129+4436              unnamed player field
     43    4   v129+4248              unnamed player field
     47    4   v129+4252              unnamed player field
     51    4   v128+3912 (2496)       **BP**
     55    4   v128+3916 (2500)       **SP**
     59    4   v129+4256              unnamed player field
     63    4   v129+4072              **appearance id** (charactertype)
     67    4   v129+4076              **appearance id** (skincolor)
      71    2   [ebp-0x138]            read into a local only
     73    2   v129+4268              unnamed player field
     75    4   count                  item list length
     79   4*n item ids               (each looked up via sub_557630; FIXED_SIZE 79)
  79+4n   4   v194+184               unnamed player field
  83+4n   4   v194+188               unnamed player field

Every offset above was checked with a byte-ramp payload (payload[i] = 0x10+i):
a byte 0xNN landing at a destination proves the source is payload[0xNN-0x10].
That is immune to field width, unlike writing unique 32-bit markers into what
turned out to be 16-bit slots - which produced two bogus "off by 4" readings.
See analysis/verify_6011.py.

Offsets 63 and 67 feed `sub_90CC30`, which stores them in +0x714 / +0x718.
+0x718 is only ever used to build an appearance resource path
("customize\\item\\d%d%d.xml" / "c%d.xml"), so these two are customize
part ids, not stats. Which part is which is inferred, not proven.

The name is a **fixed 15-byte** field, not a length-prefixed string - that is
what the machine code does (`push 0xf; ...; call memcpy`), so a longer name is
truncated to 14 characters + NUL.

See analysis/09_player_info_6011.md
"""
import struct

ID = 6011
NAME_LEN = 15
HEADER_SIZE = 20          # everything before the name
FIXED_SIZE = 79           # header(20) + name(15) + 9 dwords(36) + 2 shorts(4) + count(4)
#: (offset, destination, meaning) for the fixed-width fields after the name.
#: destination None means "read but not stored anywhere we care about".
FIELDS = [
    (35, None, 'field_4236'),
    (39, None, 'field_4436'),
    (43, None, 'field_4248'),
    (47, None, 'field_4252'),
    (51, 3912, 'bp'),
    (55, 3916, 'sp'),
    (59, None, 'field_4256'),
    (63, 4072, 'charactertype'),   # an appearance/customize part id
    (67, 4076, 'skincolor'),       # an appearance/customize part id
]
TRAILER_AFTER_COUNT = 8   # two more u32 after the item list


class PlayerInfo(object):
    """Everything 6011 carries that we can name."""

    __slots__ = ('name', 'sp', 'bp', 'items', 'extra')

    def __init__(self, name='', sp=0, bp=0, items=None, extra=None):
        self.name = name
        self.sp = sp
        self.bp = bp
        self.items = list(items or [])
        self.extra = dict(extra or {})

    def __repr__(self):
        return 'PlayerInfo(name=%r, sp=%d, bp=%d, items=%r)' % (
            self.name, self.sp, self.bp, self.items)

    def __eq__(self, other):
        return (isinstance(other, PlayerInfo)
                and (self.name, self.sp, self.bp, self.items)
                == (other.name, other.sp, other.bp, other.items))


def build(info, variant=1):
    """Encode a 6011 payload.

    The unclassified dwords default to zero; `info.extra` may override them by
    name (e.g. {'field_4236': 5}).
    """
    name = info.name.encode('big5') if isinstance(info.name, str) else info.name
    if len(name) >= NAME_LEN:
        name = name[:NAME_LEN - 1]
    out = bytearray()
    out += struct.pack('<I', variant)
    out += struct.pack('<I', info.extra.get('a', 0))
    out += struct.pack('<I', info.extra.get('b', 0))
    out += struct.pack('<I', info.extra.get('c', 0))
    out += struct.pack('<I', info.extra.get('d', 0))
    out += name.ljust(NAME_LEN, b'\0')
    for off, _dst, key in FIELDS:
        val = info.sp if key == 'sp' else info.bp if key == 'bp' \
            else info.extra.get(key, 0)
        out += struct.pack('<I', val & 0xFFFFFFFF)
    out += struct.pack('<H', info.extra.get('field_198', 0))
    out += struct.pack('<H', info.extra.get('field_4268', 0))
    out += struct.pack('<I', len(info.items))
    for it in info.items:
        out += struct.pack('<I', it & 0xFFFFFFFF)
    out += struct.pack('<I', info.extra.get('trailer_184', 0))
    out += struct.pack('<I', info.extra.get('trailer_188', 0))
    return bytes(out)


def parse(payload):
    """Decode a 6011 payload into a PlayerInfo, or None if malformed."""
    if len(payload) < FIXED_SIZE:
        return None
    variant = struct.unpack_from('<I', payload, 0)[0]
    if variant != 1:
        return None
    raw = payload[HEADER_SIZE:HEADER_SIZE + NAME_LEN]
    name = raw.split(b'\0')[0]
    try:
        name = name.decode('big5')
    except UnicodeDecodeError:
        name = name.decode('latin1')
    vals = {}
    for off, dst, key in FIELDS:
        vals[key] = struct.unpack_from('<I', payload, off)[0]
    count = struct.unpack_from('<I', payload, 75)[0]
    if len(payload) < FIXED_SIZE + 4 * count + TRAILER_AFTER_COUNT:
        return None
    items = [struct.unpack_from('<I', payload, FIXED_SIZE + 4 * i)[0]
             for i in range(count)]
    return PlayerInfo(
        name=name,
        sp=vals['sp'],
        bp=vals['bp'],
        items=items,
        extra=dict((k, v) for k, v in vals.items() if k not in ('sp', 'bp')),
    )


def describe(payload):
    info = parse(payload)
    if info is None:
        return 'unparsed 6011 (%d bytes)' % len(payload)
    return '6011 name=%r sp=%d bp=%d items=%d' % (
        info.name, info.sp, info.bp, len(info.items))
