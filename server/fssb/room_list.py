# -*- coding: utf-8 -*-
"""Packet 3002 - the room list (S->C).

Handler `sub_709E00`, dispatched from `sub_6F4690` at case 0xBB8:

    cmp  dword ptr [ebp-0x20], 0xbba
    jg   ...
    je   0x6F4B29
    ...
    0x6F4B29  mov  ecx, [ebp-0x1c]
    0x6F4B35  call sub_709E00

The payload is a **header plus a discriminant**, and the discriminant picks
between two completely different bodies:

    off  size  meaning
      0    4   mode        inner selector, 0 or 1
      4    4   kind        outer selector, 0 / 1 / 2 / 3 / 4

Outer kind 0 (channel lists) - then `mode` picks which switch is used:

      8    4   sub          0..3, drives this+648 (the view state)
     12    4   field        this+572 (skipped for the one view state below)

Outer kind 1 or 2 (rooms):

      8    4   room_id       v109[14]; the key the list is sorted/compared by
     12   33   name          v109[1..8], fixed 33 bytes, NUL padded
     45   17   password      v109[9..13], fixed 17 bytes, NUL padded
     62    4   field_15      also the item count  n  (the loop below uses it)
     66    4   field_16
     70    4   field_17
     74    4   field_42
     78    1   field_39
     79    4   field_40
     83    4   field_41
     87    4   field_19
     91    2   field_18 low
     93    2   field_18 high
     95    4*n per-room entries:  u32 + u16 + u32  (10 bytes each)

The 172-byte internal record is filled with `qmemcpy(v108 + 2, v109, 172)` and
the list is capped at ten rooms (`if (*(this+396) > 0xA) sub_726300(...)`).

Layout read off `sub_709E00`; the 0x21/0x11 memcpy sizes are confirmed in the
machine code (push 0x21 at 0x70A073, push 0x11 at 0x70A091).

See analysis/11_room_list_3002.md
"""
import struct

ID = 3002

#: Offsets 0 and 4 carry two different selectors; the decompiler calls them
#: v110 and v111.  v111 is the outer one (this module's `kind`).
KIND_CHANNEL = 0
KIND_ROOM = 1            # and 2; 3 and 4 are further branches not yet decoded

#: The inner selector for kind 0.
MODE_INNER_0 = 0
MODE_INNER_1 = 1

HEADER_SIZE = 8
NAME_LEN = 33
PASSWORD_LEN = 17
ROOM_FIXED = 95          # header + room_id + name + password + the fixed dwords
ROOM_ENTRY_SIZE = 10     # u32 + u16 + u32

CHANNEL_SIZE = 16        # header + sub + field

#: `sub` -> view state (this+648), keyed by the inner `mode`.  The two modes map
#: to different ranges, which the first draft of this file got wrong twice;
#: verified by running the real sub_709E00.  Note this only applies when the
#: outer kind is 0 - kinds 1..4 have their own branches.
CHANNEL_VIEW = {
    0: {0: 1, 1: 2, 2: 3, 3: 4},     # mode 0
    1: {0: 9, 1: 10, 2: 11, 3: 12},  # mode 1
}

#: The view state that suppresses the trailing `this+572 = field` read.
CHANNEL_VIEW_NO_FIELD = {0: 2, 1: 10}


class ChannelList(object):
    """kind 0 - which channel list to show.

    `mode` is the inner selector (offset 0) and `sub` the value at offset 8;
    together they decide the view state.  The naming follows the payload
    layout, not the decompiler's v110/v111/v112.
    """

    __slots__ = ('kind', 'mode', 'sub', 'field')

    def __init__(self, kind=0, mode=0, sub=0, field=0):
        self.kind, self.mode, self.sub, self.field = kind, mode, sub, field

    @property
    def view(self):
        """The this+648 view state this payload drives the lobby to."""
        return CHANNEL_VIEW.get(self.mode, {}).get(self.sub)

    @property
    def field_read(self):
        """True when the handler also consumes the trailing field dword."""
        return self.view != CHANNEL_VIEW_NO_FIELD.get(self.mode)

    def __repr__(self):
        return 'ChannelList(kind=%d, mode=%d, sub=%d, field=%d)' % (
            self.kind, self.mode, self.sub, self.field)

    def __eq__(self, o):
        return (isinstance(o, ChannelList)
                and (self.kind, self.mode, self.sub, self.field)
                == (o.kind, o.mode, o.sub, o.field))


class Room(object):
    """One room in a mode-1/2 payload."""

    __slots__ = ('room_id', 'name', 'password', 'items', 'extra')

    def __init__(self, room_id=0, name='', password='', items=None, extra=None):
        self.room_id = room_id
        self.name = name
        self.password = password
        self.items = list(items or [])
        self.extra = dict(extra or {})

    def __repr__(self):
        return 'Room(id=%d, name=%r, password=%r, items=%d)' % (
            self.room_id, self.name, self.password, len(self.items))

    def __eq__(self, o):
        return (isinstance(o, Room)
                and (self.room_id, self.name, self.password, self.items)
                == (o.room_id, o.name, o.password, o.items))


class RoomList(object):
    """mode 1/2 - one or more rooms."""

    __slots__ = ('kind', 'rooms')

    def __init__(self, rooms=None, kind=1):
        self.kind, self.rooms = kind, list(rooms or [])

    def __repr__(self):
        return 'RoomList(kind=%d, %d room(s))' % (self.kind, len(self.rooms))

    def __eq__(self, o):
        return isinstance(o, RoomList) and self.rooms == o.rooms


def _enc(text, width):
    raw = text.encode('big5') if isinstance(text, str) else bytes(text)
    if len(raw) >= width:
        raw = raw[:width - 1]
    return raw.ljust(width, b'\0')


def _dec(raw):
    raw = raw.split(b'\0')[0]
    try:
        return raw.decode('big5')
    except UnicodeDecodeError:
        return raw.decode('latin1')


# ---------------------------------------------------------------- channels
def build_channel(ch):
    """Encode a kind-0 payload: mode, kind, sub, field."""
    return struct.pack('<IIII', ch.mode, ch.kind, ch.sub, ch.field)


def parse_channel(payload):
    if len(payload) < CHANNEL_SIZE:
        return None
    mode, kind, sub, field = struct.unpack_from('<IIII', payload, 0)
    if kind != KIND_CHANNEL:
        return None
    return ChannelList(kind=kind, mode=mode, sub=sub, field=field)


# ------------------------------------------------------------------- rooms
def build_room(room, kind=1):
    """Build a single-room payload (kind 1 or 2)."""
    out = bytearray(struct.pack('<II', 0, kind))
    out += struct.pack('<I', room.room_id)
    out += _enc(room.name, NAME_LEN)
    out += _enc(room.password, PASSWORD_LEN)
    ex = room.extra
    out += struct.pack('<IIII', ex.get('field_15', len(room.items)),
                       ex.get('field_16', 0), ex.get('field_17', 0),
                       ex.get('field_42', 0))
    out += struct.pack('<B', ex.get('field_39', 0))
    out += struct.pack('<III', ex.get('field_40', 0), ex.get('field_41', 0),
                       ex.get('field_19', 0))
    out += struct.pack('<HH', ex.get('field_18_lo', 0), ex.get('field_18_hi', 0))
    for a, b, c in room.items:
        out += struct.pack('<IHI', a, b, c)
    return bytes(out)


def parse_room(payload):
    if len(payload) < ROOM_FIXED:
        return None
    mode, kind = struct.unpack_from('<II', payload, 0)
    if kind not in (KIND_ROOM, 2):
        return None
    room_id = struct.unpack_from('<I', payload, 8)[0]
    name = _dec(payload[12:12 + NAME_LEN])
    password = _dec(payload[45:45 + PASSWORD_LEN])
    f15, f16, f17, f42 = struct.unpack_from('<IIII', payload, 62)
    f39 = payload[78]
    f40, f41, f19 = struct.unpack_from('<III', payload, 79)
    lo, hi = struct.unpack_from('<HH', payload, 91)
    n = f15
    need = ROOM_FIXED + ROOM_ENTRY_SIZE * n
    if len(payload) < need:
        return None
    items = []
    for i in range(n):
        base = ROOM_FIXED + ROOM_ENTRY_SIZE * i
        a, b, c = struct.unpack_from('<IHI', payload, base)
        items.append((a, b, c))
    return RoomList([Room(room_id=room_id, name=name, password=password,
                          items=items,
                          extra={'field_15': f15, 'field_16': f16,
                                 'field_17': f17, 'field_42': f42,
                                 'field_39': f39, 'field_40': f40,
                                 'field_41': f41, 'field_19': f19,
                                 'field_18_lo': lo, 'field_18_hi': hi})],
                    kind=kind)


def build(payload_obj):
    """Encode either a ChannelList or a RoomList."""
    if isinstance(payload_obj, ChannelList):
        return build_channel(payload_obj)
    if isinstance(payload_obj, RoomList):
        if not payload_obj.rooms:
            raise ValueError('a RoomList needs at least one room')
        return build_room(payload_obj.rooms[0], kind=payload_obj.kind)
    raise TypeError('expected ChannelList or RoomList')


def parse(payload):
    """Decode whichever kind the payload claims; None when malformed."""
    if len(payload) < HEADER_SIZE:
        return None
    kind = struct.unpack_from('<I', payload, 4)[0]
    if kind == KIND_CHANNEL:
        return parse_channel(payload)
    if kind in (KIND_ROOM, 2):
        return parse_room(payload)
    return None


def describe(payload):
    obj = parse(payload)
    if obj is None:
        return 'unparsed 3002 (%d bytes)' % len(payload)
    if isinstance(obj, ChannelList):
        return '3002 channel mode=%d sub=%d field=%d (view=%s)' % (
            obj.mode, obj.sub, obj.field, obj.view)
    if not obj.rooms:
        return '3002 room list (empty)'
    r = obj.rooms[0]
    return '3002 room id=%d name=%r password=%s items=%d' % (
        r.room_id, r.name, 'yes' if r.password else 'no', len(r.items))
