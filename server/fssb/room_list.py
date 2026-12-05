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

Outer kind 1 or 2 (rooms).  v109 lives at payload offset 8, so a ledger
index (relative to v109) becomes an absolute wire offset by adding 8:

      8    4   echo dword    v109[0], value is ignored
     12   33   name          v109[4], fixed 33 bytes, NUL padded
     45   17   password      v109[37], fixed 17 bytes, NUL padded
     62    4   room_id       v109[56]; the key the list is sorted/compared by
     66    4   field_15      also the item count  n  (the loop below uses it)
     70    4   field_16
     74    4   field_17
     78    4   field_42
     82    1   field_39      low byte only
     83    4   field_40
     87    4   field_41
     91    4   field_19
     95    2   field_18 low
     97    2   field_18 high
     99  10*n per-room entries:  u32 + u16 + u32  (10 bytes each)

Total = 8 + 91 + 10n = 99 + 10n.

Two notes that cost real time to establish:

  * The wire order is the ORDER OF THE READS, which is 4,33,17,4,4,4,4,4,
    1,4,4,4,2,2 - NOT the order of the v109 offsets.  field_42 sits at
    v109+168 but travels at offset 78, because the internal record groups
    fields by type and there is 2-byte padding between password (17 bytes)
    and room_id at v109+56.
  * An earlier version of this module had room_id at 8 and the fixed size at
    95.  Its own parser agreed with it, so round-trip tests passed while the
    wire layout was wrong.  analysis/verify_3002_rooms.py runs the real
    machine code and pins every offset.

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
KIND_ROOM = 1            # and 2
KIND_DELETE = 3          # removes a room by id (re-inserts it when 11B6904 is set)
KIND_RESTORE = 4         # payloadless; only re-runs the view transition

#: The inner selector for kind 0.
MODE_INNER_0 = 0
MODE_INNER_1 = 1

#: 3002 is not fire-and-forget: the handler's tail calls sub_709BA0 with `mode`,
#: which sends packet 3450 carrying one byte, `(mode + 1) & 0xFF`.
#: 0x70B5F6 is the only call site of sub_709BA0 in the whole binary, and it sits
#: inside sub_709E00, so every 3002 that parses successfully is answered.
ACK_ID = 3450
ACK_SIZE = 1
ACK_MODE = 0
ACK_REPLY = 1

#: The server answers a 3002 request with 3451 (channel) or 3461 (room).  Both
#: handlers are five bytes in: one prefix byte, then a dword.  They store that
#: dword in this+576 / this+584 and hand it to sub_7186F0 together with the
#: request value this+572 / this+580 that the preceding 3002 wrote - so the
#: 3002 `field` is a request tag and the 3451/3461 dword is the answer.
RESPONSE_ID = 3451
RESPONSE_ROOM_ID = 3461
RESPONSE_SIZE = 5
#: view states whose prev/next buttons are hidden and this+344 disabled.
NO_PAGING_VIEW = (2, 6, 10)

HEADER_SIZE = 8
NAME_LEN = 33
PASSWORD_LEN = 17
ROOM_FIXED = 99          # mode(4) + kind(4) + the 91-byte block
DELETE_SIZE = 12         # header + room_id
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


class RoomRemoval(object):
    """kind 3 - take room `room_id` out of the list.

    The handler walks the list for a matching id and, when it finds one,
    clears the record (sub_5A5F90), mirrors back the default password -1, and
    copies the 172-byte blank into the slot.  If dword_11B6904 is zero the node
    is re-inserted.  It then re-runs the view transition, so the row disappears
    without a full list refresh.
    """

    __slots__ = ('room_id',)

    def __init__(self, room_id=0):
        self.room_id = room_id

    def __repr__(self):
        return 'RoomRemoval(id=%d)' % self.room_id

    def __eq__(self, o):
        return isinstance(o, RoomRemoval) and self.room_id == o.room_id


class ViewRefresh(object):
    """kind 4 - payloadless, only re-applies the view transition."""

    __slots__ = ()

    def __repr__(self):
        return 'ViewRefresh()'

    def __eq__(self, o):
        return isinstance(o, ViewRefresh)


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
    """Encode a kind-0 payload: mode, kind, sub, field.

    Always 16 bytes, even for views 2 and 10 (sub=1).  Those views never read
    the field, so a 12-byte payload is accepted, but nothing requires it - and
    for the views that *do* read the field a short payload makes the handler
    copy whatever follows into this+572 without reporting anything.  See
    analysis/verify_3002_len.py.
    """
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
    """Build a single-room payload (kind 1 or 2).

    The parser at 0x70A055..0x70A28E fills v109, which lives at payload
    offset 8 (right after the mode/kind selectors).  So an index in the ledger
    table becomes an absolute wire offset by adding 8:

        8   4   echo dword (v109[0])        ledger 0
       12  33   name                       ledger 4
       45  17   password                   ledger 37
       62   4   room_id                    ledger 54
       66   4   n                          ledger 58
       70   4   field_16                   ledger 62
       78   4   field_17
       82   4   field_42
       86   1   field_39 (low byte only)
       87   4   field_40
       91   4   field_41
       95   4   field_19
       99   2   field_18 lo
      101   2   field_18 hi
      103  10n  items, u32 / u16 / u32

    Total 8 + 91 + 10n = 99 + 10n.

    Two things were previously wrong here: room_id was written at offset 8
    (before the name, which is where the echo dword belongs), and the fixed
    size was 95 instead of 99.  The builder and parser agreed with each
    other, so a round-trip test passed while the wire layout was wrong.
    """
    out = bytearray(struct.pack('<II', 0, kind))      # mode, kind
    out += struct.pack('<I', 0)                       # 8  echo dword, v109[0]
    out += _enc(room.name, NAME_LEN)                  # 12
    out += _enc(room.password, PASSWORD_LEN)          # 45
    out += struct.pack('<I', room.room_id)            # 62
    ex = room.extra
    out += struct.pack('<I', ex.get('field_15', len(room.items)))   # 66, n
    out += struct.pack('<III', ex.get('field_16', 0),               # 70
                       ex.get('field_17', 0),                       # 74
                       ex.get('field_42', 0))                       # 78
    out += struct.pack('<B', ex.get('field_39', 0) & 0xFF)          # 82
    out += struct.pack('<III', ex.get('field_40', 0),               # 83
                       ex.get('field_41', 0),                       # 87
                       ex.get('field_19', 0))                       # 91
    out += struct.pack('<HH', ex.get('field_18_lo', 0),             # 95
                       ex.get('field_18_hi', 0))                    # 97
    for a, b, c in room.items:                                      # 99
        out += struct.pack('<IHI', a, b, c)
    return bytes(out)


def parse_room(payload):
    if len(payload) < ROOM_FIXED:
        return None
    mode, kind = struct.unpack_from('<II', payload, 0)
    if kind not in (KIND_ROOM, 2):
        return None
    name = _dec(payload[12:12 + NAME_LEN])
    password = _dec(payload[45:45 + PASSWORD_LEN])
    room_id = struct.unpack_from('<I', payload, 62)[0]
    n = struct.unpack_from('<I', payload, 66)[0]
    f16, f17, f42 = struct.unpack_from('<III', payload, 70)
    f39 = payload[82]
    f40, f41, f19 = struct.unpack_from('<III', payload, 83)
    lo, hi = struct.unpack_from('<HH', payload, 95)
    f15 = n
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


def build_delete(removal):
    """Encode a kind-3 payload: header plus the room id."""
    return struct.pack('<III', 0, KIND_DELETE, removal.room_id)


def build_refresh():
    """Encode a kind-4 payload: just the two header dwords."""
    return struct.pack('<II', 0, KIND_RESTORE)


def build(payload_obj):
    """Encode any of the four payload kinds."""
    if isinstance(payload_obj, ChannelList):
        return build_channel(payload_obj)
    if isinstance(payload_obj, RoomRemoval):
        return build_delete(payload_obj)
    if isinstance(payload_obj, ViewRefresh):
        return build_refresh()
    if isinstance(payload_obj, RoomList):
        if not payload_obj.rooms:
            raise ValueError('a RoomList needs at least one room')
        return build_room(payload_obj.rooms[0], kind=payload_obj.kind)
    raise TypeError('expected ChannelList, RoomList, RoomRemoval or '
                    'ViewRefresh')


def parse(payload):
    """Decode whichever kind the payload claims; None when malformed."""
    if len(payload) < HEADER_SIZE:
        return None
    kind = struct.unpack_from('<I', payload, 4)[0]
    if kind == KIND_CHANNEL:
        return parse_channel(payload)
    if kind in (KIND_ROOM, 2):
        return parse_room(payload)
    if kind == KIND_DELETE:
        if len(payload) < DELETE_SIZE:
            return None
        return RoomRemoval(struct.unpack_from('<I', payload, 8)[0])
    if kind == KIND_RESTORE:
        return ViewRefresh()
    return None


def ack_payload(mode):
    """The one byte packet 3450 carries, given the 3002 `mode` that was parsed."""
    return bytes([(mode + 1) & 0xFF])


def parse_ack(payload):
    """Decode a 3450 payload back to the mode it names; None when malformed."""
    if len(payload) != ACK_SIZE:
        return None
    mode = payload[0] - 1
    return mode if mode in CHANNEL_VIEW else None


class Response(object):
    """A 3451 (channel) or 3461 (room) reply.

    The five bytes are a one-byte prefix then a dword.  Which byte the prefix
    is has not been pinned down, so it is kept verbatim.
    """

    __slots__ = ('packet_id', 'prefix', 'value')

    def __init__(self, value=0, prefix=0, packet_id=RESPONSE_ID):
        self.packet_id, self.prefix, self.value = packet_id, prefix, value

    def __repr__(self):
        return 'Response(%d, prefix=%d, value=%d)' % (
            self.packet_id, self.prefix, self.value)

    def __eq__(self, o):
        return (isinstance(o, Response)
                and (self.packet_id, self.prefix, self.value)
                == (o.packet_id, o.prefix, o.value))


def build_response(resp):
    """Encode a 3451 / 3461 payload: prefix byte then the value dword."""
    return bytes([resp.prefix & 0xFF]) + struct.pack('<I', resp.value)


def parse_response(payload, packet_id=RESPONSE_ID):
    if len(payload) != RESPONSE_SIZE:
        return None
    return Response(value=struct.unpack_from('<I', payload, 1)[0],
                    prefix=payload[0], packet_id=packet_id)


def describe_response(payload, packet_id=RESPONSE_ID):
    r = parse_response(payload, packet_id)
    if r is None:
        return 'unparsed %d (%d bytes)' % (packet_id, len(payload))
    return '%d prefix=%d value=%d' % (packet_id, r.prefix, r.value)


def describe_ack(payload):
    mode = parse_ack(payload)
    if mode is None:
        return 'unparsed 3450 (%d bytes)' % len(payload)
    return '3450 ack mode=%d' % mode


def describe(payload):
    obj = parse(payload)
    if obj is None:
        return 'unparsed 3002 (%d bytes)' % len(payload)
    if isinstance(obj, ChannelList):
        return '3002 channel mode=%d sub=%d field=%d (view=%s)' % (
            obj.mode, obj.sub, obj.field, obj.view)
    if isinstance(obj, RoomRemoval):
        return '3002 remove room id=%d' % obj.room_id
    if isinstance(obj, ViewRefresh):
        return '3002 view refresh' 
    if not obj.rooms:
        return '3002 room list (empty)'
    r = obj.rooms[0]
    return '3002 room id=%d name=%r password=%s items=%d' % (
        r.room_id, r.name, 'yes' if r.password else 'no', len(r.items))
