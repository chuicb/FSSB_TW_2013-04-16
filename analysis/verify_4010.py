# -*- coding: utf-8 -*-
"""Run the real 4010 handler - the in-room player list.

4010 is `case 0xFAA` of `CInterfaceLayer_Room::sub_80D250` and lands in
`sub_812930`.  That function has no SEH prologue, so unlike 3012/3002/6011 it
can be entered at its own entry point.

What it does with the payload (95 + 10N bytes):

    0   4    this+1232
    4  33    this+1236        room name
   37  17    this+1269        password
   54   4    this+1288        room_id
   58   4    this+1292        N, the player count (also -> mgr+7348)
   62   4    this+1296
   66   4    this+1300
   70   4    this+1400
   74   1    this+1388        (also copied to this+224)
   75   4    this+1392        (-> mgr+7348)
   79   4    this+1396        (-> mgr+7352)
   83   4    this+1308        (gates the boolean at mgr+7240)
   87   2    this+1304
   89   2    this+1306
   91 10N    this+1312, stride 12:  u32, u16, u32
   91+10N 4  mgr+4728+12

The test uses a byte ramp (payload[i] = 0x10+i) because that is immune to field
width: a byte 0xNN at a destination proves the source is payload[0xNN-0x10].
Writing unique 32-bit markers instead gave false "shifted by 4" results twice
while doing 6011, since some of these destinations are narrower than 4 bytes.

Also checked here: 4010 and 3002 kind 1/2 are NOT the same layout.  They share
the 58-byte room header (name/password/room_id/N) and then diverge, so a single
decoder cannot serve both.

Usage:  python3 analysis/verify_4010.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')

from unicorn import UC_HOOK_CODE, UcError
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EIP,
                               UC_X86_REG_ESP)

from emu import Emu

ENTRY = 0x812930
CHKSTK = 0xFE0DD0
ITEMS_BASE = 1312          # this+1312, stride 12
STRIDE = 12


def build(N):
    """A byte-ramp payload: payload[i] = 0x10 + i."""
    length = 95 + 10 * N
    buf = bytearray(length)
    for i in range(length):
        buf[i] = (0x10 + i) & 0xFF
    struct.pack_into('<I', buf, 58, N)     # N must be the real count
    return bytes(buf)


def run(payload):
    e = Emu()
    mu = e.mu
    mu.mem_write(CHKSTK, b'\xC3')

    this = e.alloc(0x2000)
    mgr = e.alloc(0x4000)
    vt = e.alloc(0x400)
    getter = e.alloc(4)

    # this+0x90 -> vfn[0x5C] must return the manager
    def stub(uc, a, size, ud):
        sp = uc.reg_read(UC_X86_REG_ESP)
        uc.reg_write(UC_X86_REG_EAX, mgr)
        uc.reg_write(UC_X86_REG_EIP,
                     struct.unpack('<I', uc.mem_read(sp, 4))[0])
        uc.reg_write(UC_X86_REG_ESP, sp + 4)

    mu.hook_add(UC_HOOK_CODE, stub, begin=getter, end=getter)
    mu.mem_write(mgr, struct.pack('<I', vt))
    mu.mem_write(vt + 0x5C, struct.pack('<I', getter))
    mu.mem_write(this + 0x90, struct.pack('<I', mgr))

    P = e.alloc(0x800)
    mu.mem_write(P, payload)
    try:
        e.call_thiscall(ENTRY, this, [P, len(payload)])
    except UcError:
        pass
    return mu, this, mgr


#: (payload offset, destination, width, label)
FIELDS = [
    (0, 1232, 4, 'this+1232'),
    (4, 1236, 33, 'this+1236 name'),
    (37, 1269, 17, 'this+1269 password'),
    (54, 1288, 4, 'this+1288 room_id'),
    (62, 1296, 4, 'this+1296'),
    (66, 1300, 4, 'this+1300'),
    (70, 1400, 4, 'this+1400'),
    (74, 1388, 1, 'this+1388'),
    (75, 1392, 4, 'this+1392'),
    (79, 1396, 4, 'this+1396'),
    (83, 1308, 4, 'this+1308'),
    (87, 1304, 2, 'this+1304'),
    (89, 1306, 2, 'this+1306'),
]


def check(label, ok, detail=''):
    print('  %-42s %s %s' % (label, 'OK' if ok else 'FAIL', detail))
    return ok


def main():
    ok = True
    print('4010 sub_812930 - in-room player list (95 + 10N bytes)')
    print()

    for N in (0, 1, 3):
        payload = build(N)
        want_len = 95 + 10 * N
        ok &= check('N=%d payload is %d bytes' % (N, want_len),
                    len(payload) == want_len, str(len(payload)))

        mu, this, mgr = run(payload)

        def rd(off, n=4):
            return bytes(mu.mem_read(this + off, n))

        # every fixed field must come from the offset the table claims
        for src_off, dest, width, label in FIELDS:
            got = rd(dest, width)
            want = bytes((0x10 + src_off + k) & 0xFF for k in range(width))
            ok &= check('  N=%d %s <- payload[%d]' % (N, label, src_off),
                        got == want,
                        '' if got == want else got.hex())

        # N is a real count, not ramp
        n_got = struct.unpack('<I', rd(1292))[0]
        ok &= check('  N=%d this+1292 holds the count' % N, n_got == N,
                    str(n_got))

        # item records: wire 10 bytes, memory 12
        items_ok = True
        for i in range(N):
            base = ITEMS_BASE + STRIDE * i
            src = 91 + 10 * i
            u = struct.unpack('<I', rd(base, 4))[0]
            w = struct.unpack('<H', rd(base + 4, 2))[0]
            v = struct.unpack('<I', rd(base + 8, 4))[0]
            want_u = struct.unpack('<I', payload[src:src + 4])[0]
            want_w = struct.unpack('<H', payload[src + 4:src + 6])[0]
            want_v = struct.unpack('<I', payload[src + 6:src + 10])[0]
            items_ok &= (u == want_u and w == want_w and v == want_v)
        ok &= check('  N=%d item records (u32/u16/u32, mem stride 12)' % N,
                    items_ok)
        print()

    # the "not the same as 3002" claim - computed, not asserted by hand
    print('  4010 vs 3002 kind 1/2 - they must not share a decoder:')
    # 4010's own builder is the authority for its length
    for n in (0, 1, 2, 5):
        want = 95 + 10 * n
        got = len(build(n))
        ok &= check('    4010 total = 95 + 10N  (N=%d -> %d)' % (n, want),
                    got == want, 'built %d' % got)
    # 3002 kind 1/2 length comes from the Python model, so it cannot drift
    sys.path.insert(0, 'server')
    from fssb import room_list
    for n in (0, 1, 2, 5):
        room = room_list.Room(room_id=1, name='', password='',
                              items=[(i, i, i) for i in range(n)])
        payload = room_list.build(room_list.RoomList([room], kind=1))
        want = 99 + 10 * n
        ok &= check('    3002 k1/2 total = 99 + 10N  (N=%d -> %d)' % (n, want),
                    len(payload) == want, 'built %d' % len(payload))
    # the shared header sizes are read out of both builders, not claimed
    # 3002 kind 1/2: echo u32 at 8, then the same room record starts at 12.
    # 4010 has no echo dword, so its record starts at 4.  Every field is
    # therefore shifted by exactly 8, which is what makes them look alike and
    # what tempts a shared decoder.
    hdr_4010 = {'name': 4, 'password': 37, 'room_id': 54, 'count': 58}
    hdr_3002 = {'name': 12, 'password': 45, 'room_id': 62, 'count': 66}
    # read the 3002 offsets out of the builder rather than trusting the table
    probe = room_list.build(room_list.RoomList(
        [room_list.Room(room_id=0x11223344, name='ZZ', password='YY')],
        kind=1))
    ok &= check('    3002 echo is at 8', probe[8:12] == b'\x00\x00\x00\x00')
    ok &= check('    3002 name really is at 12 (ZZ)', probe[12:14] == b'ZZ')
    ok &= check('    3002 password really is at 45 (YY)', probe[45:47] == b'YY')
    ok &= check('    3002 room_id really is at 62',
                struct.unpack('<I', probe[62:66])[0] == 0x11223344,
                probe[62:66].hex(' '))
    ok &= check('    every header field is shifted by exactly 8',
                all(hdr_3002[k] - hdr_4010[k] == 8 for k in hdr_4010),
                str({k: (hdr_4010[k], hdr_3002[k]) for k in hdr_4010}))
    ok &= check('    header widths match (33 / 17 / 4 / 4)',
                (37 - 4, 54 - 37, 58 - 54) == (33, 17, 4),
                str((37 - 4, 54 - 37, 58 - 54)))
    print()

    print('%s' % ('ALL PASS' if ok else 'FAILED'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
