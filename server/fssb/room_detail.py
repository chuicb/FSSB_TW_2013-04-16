# -*- coding: utf-8 -*-
"""Packet 3012 - the detail view for one room.

Handler `sub_70CD10`, dispatched from `sub_6F4690` at case 0xBC4:

    0x6F474B  cmp  dword ptr [ebp-0x20], 0xBC4
    0x6F475B  je   0x6F4C1B
    0x6F4C1B  ...
    0x6F4C27  call sub_70CD10

Unusually, the body can be skipped entirely:

    70CD27  if ( *(this + 664) != 0 )  return sub_5E9130(this);
    70CD54  if ( *(this + 665) != 0 )  return;

so the payload may be ignored depending on lobby state.

The payload is a discriminant at offset 0, then one of three layouts.  The
lengths come straight from the machine code (`push 0x21`, `push 0xF`, `push 4`,
`push 2`):

  v21 == 0   (0x70CD85 -> 0x70CDBE)
     off  size  meaning
       0    4   v21 = 0
       4   15   15-byte block       (memcpy 0xF   -> v24)
      19    4   dword              (memcpy 4     -> v22[0])
     = 23 bytes

  v21 == 1   (0x70CDC6 -> 0x70CE79)   the full room record
     off  size  meaning
       0    4   v21 = 1
       4   33   room name          (memcpy 0x21  -> v24[10])
      37    4   dword              (memcpy 4     -> v23)
      41    2   word               (memcpy 2     -> v24[8])
      43   10*5 five (word, word) pairs   (the loop reads 2 + 2 five times)
     = 63 bytes

  v21 == 2   (0x70CE7B -> 0x70CEB4)
     off  size  meaning
       0    4   v21 = 2
       4   15   15-byte block       (same buffer as case 0)
      19    4   dword
     = 23 bytes

So cases 0 and 2 share a body; only the discriminant differs.

Both paths then converge on:

    if (byte_11B13FF == 0) {
        slot = interface(vtable[44])(22);
        build a 39-byte record: name(33) + dword + word + 5*(word+word)
        slot->vtable[160](slot, 0, record, length);
    } else {
        slot = interface(...)(19);
        show "T_MSG_MATCH_003" with the room name;
        sub_784EB0(slot, 6, 1);
        sub_7855F0(slot, this, 3, v22[0], v21);
    }

The 39-byte record is 33 + 4 + 2 = 39, then the loop appends ten more bytes,
so the buffer the vtable[160] call receives is 39 + 4 + 10 = 53 bytes - taller
than the payload, because it is the assembled UI record rather than the wire
format.

See analysis/13_room_status.md
"""
import struct

ID = 3012

DETAIL_BLOCK = 15          # the shared 15-byte blob in cases 0 and 2
ROOM_NAME = 33
PAIR_COUNT = 5

#: Discriminant values the handler branches on.
KIND_SHORT = 0
KIND_FULL = 1
KIND_SHORT_ALT = 2

SHORT_SIZE = 4 + DETAIL_BLOCK + 4          # 23
FULL_SIZE = 4 + ROOM_NAME + 4 + 2 + 4 * PAIR_COUNT   # 93


class RoomDetailShort(object):
    """3012 case 0 / 2 - a 15-byte block and one dword."""

    __slots__ = ('kind', 'block', 'value')

    def __init__(self, kind=KIND_SHORT, block=b'', value=0):
        self.kind = kind
        self.block = bytes(block)[:DETAIL_BLOCK].ljust(DETAIL_BLOCK, b'\0')
        self.value = value

    def __repr__(self):
        return 'RoomDetailShort(kind=%d, value=%d)' % (self.kind, self.value)

    def __eq__(self, o):
        return (isinstance(o, RoomDetailShort)
                and (self.kind, self.block, self.value)
                == (o.kind, o.block, o.value))


class RoomDetail(object):
    """3012 case 1 - the full room record."""

    __slots__ = ('kind', 'name', 'value', 'word', 'pairs')

    def __init__(self, name='', value=0, word=0, pairs=None):
        self.kind = KIND_FULL
        self.name = name
        self.value = value
        self.word = word
        self.pairs = [tuple(p) for p in (pairs or [])]

    def __repr__(self):
        return 'RoomDetail(name=%r, value=%d, word=%d, pairs=%d)' % (
            self.name, self.value, self.word, len(self.pairs))

    def __eq__(self, o):
        return (isinstance(o, RoomDetail)
                and (self.name, self.value, self.word, self.pairs)
                == (o.name, o.value, o.word, o.pairs))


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


def build(obj):
    if isinstance(obj, RoomDetailShort):
        return (struct.pack('<I', obj.kind) + obj.block
                + struct.pack('<I', obj.value))
    if isinstance(obj, RoomDetail):
        out = bytearray(struct.pack('<I', KIND_FULL))
        out += _enc(obj.name, ROOM_NAME)
        out += struct.pack('<I', obj.value)
        out += struct.pack('<H', obj.word)
        for a, b in obj.pairs[:PAIR_COUNT]:
            out += struct.pack('<HH', a, b)
        for _ in range(PAIR_COUNT - len(obj.pairs[:PAIR_COUNT])):
            out += struct.pack('<HH', 0, 0)
        return bytes(out)
    raise TypeError('expected RoomDetailShort or RoomDetail')


def parse(payload):
    if len(payload) < 8:
        return None
    kind = struct.unpack_from('<I', payload, 0)[0]
    if kind in (KIND_SHORT, KIND_SHORT_ALT):
        if len(payload) < SHORT_SIZE:
            return None
        return RoomDetailShort(kind=kind, block=payload[4:4 + DETAIL_BLOCK],
                               value=struct.unpack_from('<I', payload,
                                                        4 + DETAIL_BLOCK)[0])
    if kind == KIND_FULL:
        if len(payload) < FULL_SIZE:
            return None
        name = _dec(payload[4:4 + ROOM_NAME])
        value = struct.unpack_from('<I', payload, 4 + ROOM_NAME)[0]
        word = struct.unpack_from('<H', payload, 4 + ROOM_NAME + 4)[0]
        base = 4 + ROOM_NAME + 4 + 2
        pairs = [struct.unpack_from('<HH', payload, base + 4 * i)
                 for i in range(PAIR_COUNT)]
        return RoomDetail(name=name, value=value, word=word, pairs=pairs)
    return None


def describe(payload):
    obj = parse(payload)
    if obj is None:
        return 'unparsed 3012 (%d bytes)' % len(payload)
    if isinstance(obj, RoomDetailShort):
        return '3012 kind=%d value=%d (%d bytes)' % (
            obj.kind, obj.value, len(payload))
    return '3012 room %r value=%d word=%d pairs=%s' % (
        obj.name, obj.value, obj.word, obj.pairs)
