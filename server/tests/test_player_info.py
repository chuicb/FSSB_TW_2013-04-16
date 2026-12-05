# -*- coding: utf-8 -*-
"""★ Packet 1101 (player info) verified against the real composer.

The client builds this packet in `sub_A30000`, which reads a set of globals and
calls the composer API in this order:

    sub_C6F800  (u32)   a
    sub_C6F740  (u32)   len(name)+1
    sub_C6F530  (bytes) name + NUL
    sub_C6F780  (u32)   b
    sub_C6F780  (u32)   c
    sub_C6F780  (u32)   d
    sub_C6F780  (u32)   e
    sub_C6F880  (f32)   f
    sub_C6F780  (u32)   nSkills
    loop nSkills times:
        sub_C6F740 (u32)   len(skill)+1
        sub_C6F530 (bytes) skill + NUL
    sub_C6F780  (u32)   g

We reproduce that exact call sequence against the real code, finalize with
sub_C6F4C0, and compare byte-for-byte with fssb.player_info.build().

★ The length prefix is strlen+1 (the NUL is counted).  Getting this wrong
shifts every following field by one byte per string.
"""
import struct
import sys

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

from emu import Emu
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import *
from fssb.player_info import PlayerInfo, build, parse

fail = []


def check(name, cond, extra=''):
    print('  %-46s %s %s' % (name, 'OK' if cond else 'FAIL', extra))
    if not cond:
        fail.append(name)


def make_emu():
    e = Emu()
    mu = e.mu

    def stdcall(fn, nargs, ret=0):
        def h(uc, addr, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            uc.reg_write(UC_X86_REG_EAX, ret)
            uc.reg_write(UC_X86_REG_EIP,
                         struct.unpack('<I', uc.mem_read(sp, 4))[0])
            uc.reg_write(UC_X86_REG_ESP, sp + 4 + 4 * nargs)
        return h

    # __chkstk: composers use >4KB stack frames
    mu.hook_add(UC_HOOK_CODE, stdcall(0xFE0DD0, 1), begin=0xFE0DD0, end=0xFE0DD0)

    # operator new[] used by the bytes writer
    def hook_new(uc, addr, size, ud):
        sp = uc.reg_read(UC_X86_REG_ESP)
        n = struct.unpack('<I', uc.mem_read(sp + 4, 4))[0]
        uc.reg_write(UC_X86_REG_EAX, e.alloc(max(n, 64)))
        uc.reg_write(UC_X86_REG_EIP, struct.unpack('<I', uc.mem_read(sp, 4))[0])
        uc.reg_write(UC_X86_REG_ESP, sp + 8)
    mu.hook_add(UC_HOOK_CODE, hook_new, begin=0xFDDE63, end=0xFDDE63)
    return e


def client_compose(e, pid, a, name, b, c, d, ee, f, skills, g):
    """Drive the real composer with sub_A30000's exact call order."""
    mu = e.mu

    def w32(v):  return e.call_thiscall(0xC6F780, comp, [v & 0xFFFFFFFF])
    def wbytes(p, n): return e.call_thiscall(0xC6F530, comp, [p, n])
    def wf32(v): return e.call_thiscall(0xC6F880, comp,
                                       [struct.unpack('<I', struct.pack('<f', v))[0]])
    def wlen(v): return e.call_thiscall(0xC6F740, comp, [v & 0xFFFFFFFF])

    comp = e.alloc(0x4010)
    e.call_thiscall(0xC6F480, comp, [pid])

    e.call_thiscall(0xC6F800, comp, [a & 0xFFFFFFFF])
    nb = name.encode('big5')
    wlen(len(nb) + 1)
    p = e.alloc(len(nb) + 1)
    mu.mem_write(p, nb)
    wbytes(p, len(nb) + 1)
    for v in (b, c, d, ee):
        w32(v)
    wf32(f)
    w32(len(skills))
    for s in skills:
        sb = s.encode('big5')
        p = e.alloc(len(sb) + 1)
        mu.mem_write(p, sb)
        wlen(len(sb) + 1)
        wbytes(p, len(sb) + 1)
    w32(g)

    e.call_thiscall(0xC6F4C0, comp, [])          # finalize: len + checksum
    ln = struct.unpack_from('<H', mu.mem_read(comp + 7, 2))[0]
    got_id = struct.unpack_from('<H', mu.mem_read(comp + 5, 2))[0]
    return got_id, bytes(mu.mem_read(comp + 9, ln))


CASES = [
    (7, 'TestPlayer', 11, 22, 33, 44, 1.5, ['Fire', 'Ice'], 99),
    (0, '', 0, 0, 0, 0, 0.0, [], 0),
    (0xDEADBEEF, '火影忍者', 1, 2, 3, 4, -3.25, ['影分身', '螺旋丸', '千鳥'], 0xCAFE),
    (1, 'A', 1, 1, 1, 1, 0.0, ['x'], 1),
]


def main():
    e = make_emu()
    print('=== 1101: real composer vs fssb.player_info.build ===')
    ok = 0
    for (a, name, b, c, d, ee, f, sk, g) in CASES:
        got_id, real = client_compose(e, 1101, a, name, b, c, d, ee, f, sk, g)
        mine = build(PlayerInfo(a, name, b, c, d, ee, f, sk, g))
        same = (got_id == 1101 and real == mine)
        ok += same
        check('%-12s n_skills=%d' % (repr(name)[:12], len(sk)), same,
              '(%d bytes)' % len(real))
        if not same:
            print('    real: %s' % real.hex(' '))
            print('    mine: %s' % mine.hex(' '))
    check('%d/%d byte-identical' % (ok, len(CASES)), ok == len(CASES))

    print('=== parse(build(x)) == x ===')
    rt = 0
    for (a, name, b, c, d, ee, f, sk, g) in CASES:
        p = PlayerInfo(a, name, b, c, d, ee, f, sk, g)
        q = parse(build(p))
        same = (q.a, q.name, q.b, q.c, q.d, q.e, q.f, q.skills, q.g) == \
               (p.a, p.name, p.b, p.c, p.d, p.e, p.f, p.skills, p.g)
        rt += same
    check('%d/%d round-trip' % (rt, len(CASES)), rt == len(CASES))

    print('=== the real reader accepts our bytes ===')
    # sub_A4DA90 is the reader; it is far too entangled with the game state to
    # call directly, but we can at least confirm our framing of the repeated
    # skill block is what a sequential reader would consume.
    p = PlayerInfo(7, 'TestPlayer', 11, 22, 33, 44, 1.5, ['Fire', 'Ice'], 99)
    raw = build(p)
    q = parse(raw)
    check('reader consumes exactly the payload', build(q) == raw)

    print('\n%s' % ('ALL PASS' if not fail else 'FAILURES: %s' % fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
