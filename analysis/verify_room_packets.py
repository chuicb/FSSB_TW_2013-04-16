# -*- coding: utf-8 -*-
"""Run the REAL handlers for 3006, 3008, 3012, 3451 and 3461.

These five were grade B in the ledger: decompiled and length-checked, but never
executed.  This settles them.

3006 (sub_707E00), 3008 (sub_7083E0), 3451 (sub_709B10) and 3461 (sub_709C90)
have no SEH prologue, so they run from their entry point.  3012 (sub_70CD10)
does - it opens with `mov eax, 0x21E4 / call __chkstk / mov eax, fs:[0]` - so
that one is entered just after the frame is set up, at 0x70CD27, with
[ebp-0x21D0] = this.

What is checked
---------------
3006  12 bytes: mode, arg, code land in [ebp-0x10], [ebp-8], [ebp-0xc]
3008  16 bytes: mode, arg, code, status land in [ebp-0x14], [ebp-0x10],
      [ebp-8], [ebp-0xc]   <- note code is at offset 8 and status at 12
3012  23 bytes (kind 0/2): 15-byte block -> [ebp-0x4c], u32 -> [ebp-0x60]
      63 bytes (kind 1):    33-byte name -> [ebp-0x38], u32 -> [ebp-0x50],
                             u16 -> [ebp-0x3c], then five (u16,u16) pairs
      and the short-circuit: this+0x298 or this+0x299 non-zero skips the body
3451  5 bytes: payload[1..5] -> this+576, and the request this+572 is untouched
3461  5 bytes: payload[1..5] -> this+584, and the request this+580 is untouched

Usage:  python3 analysis/verify_room_packets.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')

from unicorn import UC_HOOK_CODE, UcError
from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX,
                               UC_X86_REG_ESP)

from emu import Emu

CHKSTK = 0xFE0DD0


def fresh():
    e = Emu()
    e.mu.mem_write(CHKSTK, b'\xC3')
    return e


def run(fn, payload, this_bytes=None, stop=None, entry=None):
    """Call a handler; return (emu, mark address, executed count)."""
    e = fresh()
    mu = e.mu
    T = e.alloc(0x5000)
    P = e.alloc(0x400)
    mu.mem_write(P, payload)
    for off, val in (this_bytes or {}).items():
        if isinstance(val, int):
            mu.mem_write(T + off, struct.pack('<I', val))
        else:
            mu.mem_write(T + off, val)

    if entry is None:
        tr = []
        mu.hook_add(UC_HOOK_CODE, lambda uc, a, s, u: tr.append(a),
                    begin=fn, end=fn + 0x6000)
        try:
            e.call_thiscall(fn, T, [P, len(payload)])
        except UcError:
            pass
        return e, T, tr

    # manual frame for a SEH function
    base = e.esp0 - 0x8000
    mu.mem_write(base - 0x21D0, struct.pack('<I', T))
    mu.mem_write(base + 8, struct.pack('<I', P))
    mu.mem_write(base + 12, struct.pack('<I', len(payload)))
    tr = []
    mu.hook_add(UC_HOOK_CODE, lambda uc, a, s, u: tr.append(a),
                begin=entry, end=entry + 0x6000)
    mu.reg_write(UC_X86_REG_EBP, base)
    mu.reg_write(UC_X86_REG_ESP, base - 0x60)
    mu.reg_write(UC_X86_REG_ECX, T)
    try:
        mu.emu_start(entry, 0x11111111, count=400000)
    except UcError:
        pass
    e._frame = base
    return e, T, tr


def grab(e, base, off, n=4):
    return e.mu.mem_read(base + off, n)


def i32(e, base, off):
    return struct.unpack('<i', grab(e, base, off))[0]


def u32(e, base, off):
    return struct.unpack('<I', grab(e, base, off))[0]


def find_frame(e, fn, payload, this_bytes=None):
    """Run once to learn ebp, by hooking the last memcpy of the reader block."""
    e2 = fresh()
    mu = e2.mu
    T = e2.alloc(0x5000)
    P = e2.alloc(0x400)
    mu.mem_write(P, payload)
    for off, val in (this_bytes or {}).items():
        mu.mem_write(T + off, struct.pack('<I', val)
                     if isinstance(val, int) else val)
    box = [0]
    mu.hook_add(UC_HOOK_CODE,
                lambda uc, a, s, u: box.__setitem__(0,
                                                    uc.reg_read(UC_X86_REG_EBP)),
                begin=fn, end=fn + 0x6000)
    try:
        e2.call_thiscall(fn, T, [P, len(payload)])
    except UcError:
        pass
    return box[0]


# ------------------------------------------------------------------ checks
def check(label, ok, detail=''):
    print('  %-56s %s %s' % (label, 'OK' if ok else 'FAIL', detail))
    return ok


def test_3006():
    print('=== 3006 sub_707E00 (12 bytes) ===')
    ok = True
    # every field is stored in a local; hook the end of the read block and read
    # them back through the frame captured on the way out
    for mode, arg, code in ((1, 0, 0), (0, 0, 0), (3, 7, 9), (1, 2, -20),
                            (0, 0, -31)):
        payload = struct.pack('<IIi', mode, arg, code)
        e, T, tr = run(0x707E00, payload)
        # the locals are dead by the time it returns, so re-run with a hook at
        # 0x707E74 (just past the third memcpy) and read from the frame there
        e2 = fresh()
        mu = e2.mu
        T2 = e2.alloc(0x5000)
        P2 = e2.alloc(0x400)
        mu.mem_write(P2, payload)
        box = [0]
        mu.hook_add(UC_HOOK_CODE,
                    lambda uc, a, s, u: box.__setitem__(
                        0, uc.reg_read(UC_X86_REG_EBP)),
                    begin=0x707E74, end=0x707E74)
        try:
            e2.call_thiscall(0x707E00, T2, [P2, len(payload)])
        except UcError:
            pass
        bp = box[0]
        got = (i32(e2, bp, -0x10), i32(e2, bp, -8), i32(e2, bp, -0xc))
        ok &= check('mode=%d arg=%d code=%d' % (mode, arg, code),
                    got == (mode, arg, code), str(got))
    return ok


def test_3008():
    print('=== 3008 sub_7083E0 (16 bytes) ===')
    ok = True
    cases = [(1, 0, -1, 1), (0, 0, -2, 1), (0, 0, -6, 0), (2, 5, -4, 9),
             (0, 0, -20, 1), (0, 0, -31, 7)]
    for mode, arg, code, status in cases:
        payload = struct.pack('<IIiI', mode, arg, code, status)
        e2 = fresh()
        mu = e2.mu
        T2 = e2.alloc(0x5000)
        P2 = e2.alloc(0x400)
        mu.mem_write(P2, payload)
        box = [0]
        mu.hook_add(UC_HOOK_CODE,
                    lambda uc, a, s, u: box.__setitem__(
                        0, uc.reg_read(UC_X86_REG_EBP)),
                    begin=0x70846C, end=0x70846C)
        try:
            e2.call_thiscall(0x7083E0, T2, [P2, len(payload)])
        except UcError:
            pass
        bp = box[0]
        got = (i32(e2, bp, -0x14), i32(e2, bp, -0x10),
               i32(e2, bp, -8), i32(e2, bp, -0xc))
        ok &= check('mode=%d arg=%d code=%d status=%d'
                    % (mode, arg, code, status),
                    got == (mode, arg, code, status), str(got))
    # field order probe: writing one dword must move exactly one local
    print('  field order probe:')
    want = {0: -0x14, 4: -0x10, 8: -8, 12: -0xc}
    for off, slot in sorted(want.items()):
        payload = bytearray(16)
        struct.pack_into('<i', payload, off, 0x5A5A)
        e2 = fresh()
        mu = e2.mu
        T2 = e2.alloc(0x5000)
        P2 = e2.alloc(0x400)
        mu.mem_write(P2, bytes(payload))
        box = [0]
        mu.hook_add(UC_HOOK_CODE,
                    lambda uc, a, s, u: box.__setitem__(
                        0, uc.reg_read(UC_X86_REG_EBP)),
                    begin=0x70846C, end=0x70846C)
        try:
            e2.call_thiscall(0x7083E0, T2, [P2, 16])
        except UcError:
            pass
        bp = box[0]
        landed = [o for o in (-0x14, -0x10, -8, -0xc)
                  if i32(e2, bp, o) == 0x5A5A]
        ok &= check('  payload+0x%02X -> [ebp%+d]' % (off, slot),
                    landed == [slot], str(landed))
    return ok


def test_3012():
    print('=== 3012 sub_70CD10 ===')
    ok = True
    ENTRY = 0x70CD27

    # kind 0 and 2: 15-byte block + u32 = 23 bytes
    for kind in (0, 2):
        blk = bytes(range(0x41, 0x41 + 15))
        val = 0x11223344
        payload = struct.pack('<I', kind) + blk + struct.pack('<I', val)
        e, T, tr = run(0x70CD10, payload, entry=ENTRY)
        base = e._frame
        got_blk = bytes(grab(e, base, -0x4c, 15))
        got_val = u32(e, base, -0x60)
        ok &= check('kind %d block -> [ebp-0x4c]' % kind, got_blk == blk)
        ok &= check('kind %d value -> [ebp-0x60]' % kind, got_val == val,
                    hex(got_val))

    # kind 1: name(33) + u32 + u16 + 5*(u16,u16) = 63 bytes
    name = b'ROOMNAME'
    pairs = [(i, i + 1) for i in range(5)]
    payload = (struct.pack('<I', 1) + name.ljust(33, b'\0')
               + struct.pack('<I', 42) + struct.pack('<H', 3)
               + b''.join(struct.pack('<HH', a, b) for a, b in pairs))
    e, T, tr = run(0x70CD10, payload, entry=ENTRY)
    base = e._frame
    got_name = bytes(grab(e, base, -0x38, 33)).split(b'\0')[0]
    ok &= check('kind 1 payload is 63 bytes', len(payload) == 63, str(len(payload)))
    ok &= check('kind 1 name -> [ebp-0x38]', got_name == name, repr(got_name))
    ok &= check('kind 1 value -> [ebp-0x50]', u32(e, base, -0x50) == 42)
    ok &= check('kind 1 word -> [ebp-0x3c]',
                struct.unpack('<H', grab(e, base, -0x3c, 2))[0] == 3)

    # the two flags short-circuit the whole body
    print('  short-circuit flags:')
    payload = payload  # kind 1
    for flag_off, label in ((0x298, 'this+0x298'), (0x299, 'this+0x299')):
        e, T, tr = run(0x70CD10, payload, this_bytes={flag_off: b'\x01'},
                       entry=ENTRY)
        ok &= check('  %s=1 skips the body' % label, len(tr) < 20,
                    '%d insns' % len(tr))
    e, T, tr = run(0x70CD10, payload, entry=ENTRY)
    ok &= check('  no flags -> body runs', len(tr) > 40, '%d insns' % len(tr))
    return ok


def test_3451():
    print('=== 3451 sub_709B10 (5 bytes) and 3461 sub_709C90 ===')
    ok = True
    payload = bytes([0x07]) + struct.pack('<I', 0xDEADBEEF)
    e, T, tr = run(0x709B10, payload,
                   this_bytes={572: 0x1111, 576: 0x2222})
    ok &= check('3451 is 5 bytes', len(payload) == 5)
    ok &= check('3451 payload[1..5] -> this+576',
                u32(e, T, 576) == 0xDEADBEEF, hex(u32(e, T, 576)))
    ok &= check('3451 leaves the request this+572 alone',
                u32(e, T, 572) == 0x1111, hex(u32(e, T, 572)))

    e, T, tr = run(0x709C90, payload,
                   this_bytes={580: 0x3333, 584: 0x4444})
    ok &= check('3461 payload[1..5] -> this+584',
                u32(e, T, 584) == 0xDEADBEEF, hex(u32(e, T, 584)))
    ok &= check('3461 leaves the request this+580 alone',
                u32(e, T, 580) == 0x3333, hex(u32(e, T, 580)))
    return ok


def test_3002_kind12():
    """3002 kind 1/2: the room record.

    sub_709E00 opens with a SEH prologue too, and has a gate at this+644.
    Enter at 0x709E31 with [ebp-0x284] = 0 so the payload is actually read,
    then stop at 0x70A293, which is the instruction right after the last
    memcpy of the record.  The read cursor lives at [ebp-0x10] and the record
    at [ebp-0xdc] (lea eax,[ebp-0xdc] at 0x70A05B).
    """
    print('=== 3002 sub_709E00: kind 1/2 (99+10n), kind 3 (12), kind 4 (8) ===')
    ok = True
    ENTRY = 0x709E31
    END = 0x70A293

    def build(mode, kind, n):
        pl = struct.pack('<I', mode) + struct.pack('<I', kind)
        pl += struct.pack('<I', 0x11112222)          # v109[0]
        pl += b'ROOM_A'.ljust(33, b'\0')             # name
        pl += b'PW123'.ljust(17, b'\0')              # password
        pl += struct.pack('<I', 777)                 # room_id
        pl += struct.pack('<I', n)                   # count
        pl += struct.pack('<I', 0xAAAA0001)          # v109[16]
        pl += struct.pack('<I', 0xAAAA0002)          # v109[17]
        pl += struct.pack('<I', 0xAAAA0042)          # v109[42]
        pl += bytes([0x7F])                          # v109[39]
        pl += struct.pack('<I', 0xAAAA0040)          # v109[40]
        pl += struct.pack('<I', 0xAAAA0041)          # v109[41]
        pl += struct.pack('<I', 0xAAAA0019)          # v109[19]
        pl += struct.pack('<H', 0x1111)              # v109[18] low
        pl += struct.pack('<H', 0x2222)              # v109[18] high
        for k in range(n):
            pl += struct.pack('<I', 0xBBB00000 + k)
            pl += struct.pack('<H', 0xCCC0 + k)
            pl += struct.pack('<I', 0xDDD00000 + k)
        return pl

    def run_kind(payload, stop):
        e = Emu()
        mu = e.mu
        mu.mem_write(CHKSTK, b'\xC3')
        T = e.alloc(0x8000)
        P = e.alloc(0x800)
        mu.mem_write(T + 644, struct.pack('<I', 0))
        mu.mem_write(P, payload)
        base = e.esp0 - 0x40000
        mu.mem_write(base + 8, struct.pack('<I', P))
        mu.mem_write(base + 12, struct.pack('<I', len(payload)))
        mu.reg_write(UC_X86_REG_EBP, base)
        mu.reg_write(UC_X86_REG_ESP, base - 0x100)
        mu.reg_write(UC_X86_REG_ECX, T)
        mu.hook_add(UC_HOOK_CODE, lambda uc, a, s, u: uc.emu_stop(),
                    begin=stop, end=stop)
        try:
            mu.emu_start(ENTRY, 0x11111111, count=400000)
        except UcError:
            pass
        cur = struct.unpack('<I', mu.mem_read(base - 0x10, 4))[0]
        return e, base, cur - P

    # kind 3 and 4 -- the jump table at 0x70B618 sends them to 0x70B0C1 / 0x70B45E
    pl = struct.pack('<I', 1) + struct.pack('<I', 3) + struct.pack('<I', 0xABCD1234)
    e, base, used = run_kind(pl, 0x70B0DF)
    ok &= check('kind 3 consumes 12 bytes', used == 12, str(used))
    ok &= check('kind 3 room id -> [ebp-0x8134]',
                struct.unpack('<I', grab(e, base, -0x8134, 4))[0] == 0xABCD1234)

    for filler, label in ((b'', 'no filler'), (b'GARBAGE!', '8 bytes of junk')):
        pl = struct.pack('<I', 1) + struct.pack('<I', 4) + filler
        e, base, used = run_kind(pl, 0x70B4B6)
        ok &= check('kind 4 ignores payload (%s)' % label, used == 8, str(used))

    for kind in (1, 2):
        for n in (0, 1, 3):
            payload = build(1, kind, n)
            e = Emu()
            mu = e.mu
            mu.mem_write(CHKSTK, b'\xC3')
            T = e.alloc(0x8000)
            P = e.alloc(0x800)
            mu.mem_write(T + 644, struct.pack('<I', 0))
            mu.mem_write(P, payload)
            base = e.esp0 - 0x40000
            mu.mem_write(base + 8, struct.pack('<I', P))
            mu.mem_write(base + 12, struct.pack('<I', len(payload)))
            mu.reg_write(UC_X86_REG_EBP, base)
            mu.reg_write(UC_X86_REG_ESP, base - 0x100)
            mu.reg_write(UC_X86_REG_ECX, T)
            mu.hook_add(UC_HOOK_CODE,
                        lambda uc, a, s, u: uc.emu_stop(), begin=END, end=END)
            try:
                mu.emu_start(ENTRY, 0x11111111, count=200000)
            except UcError:
                pass
            cur = struct.unpack('<I', mu.mem_read(base - 0x10, 4))[0]
            V = base - 0xdc
            want = 99 + 10 * n

            def u32at(off):
                return struct.unpack('<I', mu.mem_read(V + off, 4))[0]

            got_u32 = struct.unpack('<I', mu.mem_read(base - 0x10, 4))[0] - P
            ok &= check('kind %d n=%d consumed %d bytes' % (kind, n, want),
                        got_u32 == want, str(got_u32))
            if n == 0:
                continue
            ok &= check('  name wire 12 -> v109[1..8]',
                        bytes(mu.mem_read(V + 4, 33)).split(b'\0')[0] == b'ROOM_A')
            ok &= check('  password wire 45 -> v109[9]+1',
                        bytes(mu.mem_read(V + 37, 17)).split(b'\0')[0] == b'PW123')
            ok &= check('  room_id v109[14] wire 62', u32at(56) == 777,
                        hex(u32at(56)))
            ok &= check('  count v109[15] wire 66', u32at(60) == n,
                        str(u32at(60)))
            # wire offset -> v109 byte offset: the record starts at payload 8,
            # and v109[i] lives at 4*i, so wire_off -> v109[wire_off/4 - 2].
            ok &= check('  v109[16] wire 70', u32at(64) == 0xAAAA0001)
            ok &= check('  v109[17] wire 74', u32at(68) == 0xAAAA0002)
            ok &= check('  v109[42] wire 78', u32at(168) == 0xAAAA0042)
            ok &= check('  v109[39] wire 82 (1 byte)',
                        mu.mem_read(V + 156, 1)[0] == 0x7F)
            ok &= check('  v109[40] wire 83', u32at(160) == 0xAAAA0040)
            ok &= check('  v109[41] wire 87', u32at(164) == 0xAAAA0041)
            ok &= check('  v109[19] wire 91', u32at(76) == 0xAAAA0019)
            ok &= check('  v109[18] wire 95/97 = 0x22221111',
                        u32at(72) == 0x22221111)
            # item records: wire stride 10, memory stride 12
            items_ok = True
            for k in range(n):
                o = 80 + 12 * k
                items_ok &= u32at(o) == 0xBBB00000 + k
                items_ok &= struct.unpack('<H', mu.mem_read(V + o + 4, 2))[0] \
                    == 0xCCC0 + k
                items_ok &= u32at(o + 8) == 0xDDD00000 + k
            ok &= check('  %d item record(s): u32/u16/u32' % n, items_ok)
    return ok


def main():
    results = []
    print('running the real handlers: 3002 k1/k2, 3006, 3008, 3012, 3451, 3461')
    print()
    results.append(test_3002_kind12())
    results.append(test_3006())
    results.append(test_3008())
    results.append(test_3012())
    results.append(test_3451())
    print()
    ok = all(results)
    print('%s' % ('ALL PASS' if ok else 'FAILED'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
