# -*- coding: utf-8 -*-
"""Packet 1101 — the player-info record, and its siblings.

Discovered from a symmetric pair:
    composer sub_A30000   (id 1101, 12 fields)
    reader   sub_A4DA90   (ids 1047/1060/1101, same 12 field shapes)

The reader unpacks straight into the game's player structure, which makes the
semantics unusually clear:

    v15 +   0  <- v20          (u32)
    v15 +   4  <- v18          (u32)
    v15 +   8  <- v10          (u32)
    v15 +  12  <- dword_1188668 (a monotonic slot/generation counter, NOT sent)
    v15 +  16  <- Src          (char[260], the player name -> "%s")
    v15 +  40  <- v21          (u32)
    v15 +  44  <- v12          (u32)
    v15 +  48  <- v14          (f32)
    v15 + 292  <- v13          (u32, number of skill entries)
    v15 + 52 + 12*i  <- skill string block   (u32 len + bytes, v13 times)
    v15 + 300  <- flt_11B6C98[3*n + 0..2]  (position, x/y/z)

Field order on the wire (identical in both directions):

    1  u32                 a
    2  u32                 nameLen
    3  bytes[nameLen]      name
    4  u32                 b
    5  u32                 c        (SP-ish: lobby shows sp/bp/trophy)
    6  u32                 d
    7  u32                 e
    8  f32                 f
    9  u32                 nSkills
  *10 u32                 skillLen
  *11 bytes[skillLen]     skill                  (repeated nSkills times)
   12  u32                 g

`*` = the repeated block.  A flat 12-field reading (as the extractor reports)
is correct only when nSkills <= 1; with nSkills > 1 fields 10/11 repeat, so the
record is really 11 fields plus a loop.

Packet id mapping (which id carries this record):
    1101  both directions, the canonical case
    1047  P2P receiver, 2-byte outgoing composer  -> different shape
    1060  P2P receiver, 7-byte outgoing composer  -> different shape
So the *reader* is shared but the ids are not interchangeable: only 1101 has the
matching 12-field composer.  Treat 1047/1060 as separate, smaller packets.
"""
import struct


class PlayerInfo(object):
    __slots__ = ('a', 'name', 'b', 'c', 'd', 'e', 'f', 'skills', 'g')

    def __init__(self, a=0, name='', b=0, c=0, d=0, e=0, f=0.0,
                 skills=(), g=0):
        self.a = a
        self.name = name
        self.b = b
        self.c = c
        self.d = d
        self.e = e
        self.f = f
        self.skills = list(skills)
        self.g = g

    def __repr__(self):
        return ('PlayerInfo(a=%d, name=%r, b=%d, c=%d, d=%d, e=%d, f=%g, '
                'skills=%r, g=%d)' % (self.a, self.name, self.b, self.c, self.d,
                                      self.e, self.f, self.skills, self.g))


def parse(buf):
    """Decode a 1101 payload (the loop form)."""
    pos = 0
    a, name_len = struct.unpack_from('<II', buf, pos)
    pos += 8
    # name_len includes the NUL terminator
    name = buf[pos:pos + name_len].split(b'\0')[0].decode('big5', 'replace')
    pos += name_len
    b, c, d, e = struct.unpack_from('<IIII', buf, pos)
    pos += 16
    f = struct.unpack_from('<f', buf, pos)[0]
    pos += 4
    n_skills = struct.unpack_from('<I', buf, pos)[0]
    pos += 4
    skills = []
    for _ in range(n_skills):
        ln = struct.unpack_from('<I', buf, pos)[0]
        pos += 4
        skills.append(buf[pos:pos + ln].split(b'\0')[0].decode('big5', 'replace'))
        pos += ln
    g = struct.unpack_from('<I', buf, pos)[0]
    pos += 4
    if pos != len(buf):
        raise ValueError('trailing %d bytes' % (len(buf) - pos))
    return PlayerInfo(a, name, b, c, d, e, f, skills, g)


def build(p):
    """Encode a PlayerInfo into a 1101 payload."""
    name = p.name.encode('big5', 'replace')
    out = bytearray()
    # ★ the length prefix counts the terminating NUL: the client writes
    #   strlen(s)+1 bytes (sub_A30000 does `if (len) v = len-1; else v = 0`
    #   then sub_C6F740(v+1) + sub_C6F530(ptr, v+1)).
    out += struct.pack('<II', p.a, len(name) + 1)
    out += name + b'\0'
    out += struct.pack('<IIII', p.b, p.c, p.d, p.e)
    out += struct.pack('<f', p.f)
    out += struct.pack('<I', len(p.skills))
    for sk in p.skills:
        b = sk.encode('big5', 'replace')
        out += struct.pack('<I', len(b) + 1)
        out += b + b'\0'
    out += struct.pack('<I', p.g)
    return bytes(out)
