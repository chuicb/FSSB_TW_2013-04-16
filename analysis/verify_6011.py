# -*- coding: utf-8 -*-
"""Run the REAL packet-6011 parser and check every field against the model.

`sub_70D5E0` is a huge function (0x2ad0 bytes of locals, SEH frame).  This
script does not run it from its entry point - it sets up the stack frame the
function would have had and enters at the first field copy, so the pure payload
parsing runs without needing a working SEH.

The frame the parser expects:

    [ebp-0x2a68]  this                 (0x90 = this[36], the manager)
    [ebp-0x148]   v194 = player+0xFD8
    [ebp-0x14C]   v193 = player+0x588
    [ebp-0x10]    Src  - payload cursor
    [ebp-0x20]    v206 - the variant tag

We enter at 0x70D6C1, i.e. just before the `v203` copy, with Src = payload+4
(the variant tag at offset 0 has already been consumed by then).

Expected layout (analysis/09_player_info_6011.md):

      0  u32  variant (== 1)
      4  u32  field_a
      8  u32  field_b
     12  u32  field_c
     16  u32  field_d
     20  15B  name (NUL padded)
     35  u32  -> player+4236
     39  u32  -> player+4436
     43  u32  -> player+4248
     47  u32  -> player+4252
     51  u32  -> player+2496  BP
     55  u32  -> player+2500  SP
     59  u32  -> player+4256
     63  u32  -> player+4072
     67  u32  -> player+4076
     71  u16
     73  u16  -> player+4268
     75  u32  item count

Usage:  python3 analysis/verify_6011.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

from unicorn import UC_HOOK_CODE, UcError
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_ECX,
                               UC_X86_REG_EIP, UC_X86_REG_ESP)

from emu import Emu

ENTRY = 0x70D6C1        # first field copy (v203); Src must be payload+4
CHKSTK = 0xFE0DD0
PLAYER_4056 = 0x0FD8
PLAYER_1416 = 0x588

#: (payload offset, expected value, destination offset from player+0xFD8)
CHECKS = [
    (35, 0x5555, 0x0B4),
    (39, 0x6666, 0x17C),
    (43, 0x7777, 0x0C0),
    (47, 0x8888, 0x0C4),
    (59, 0x9999, 0x0C8),
    (63, 0xAAAA, 0x010),
    (67, 0xBBBB, 0x014),
]


def build_payload():
    name = b'HERO_NAME'
    out = bytearray()
    out += struct.pack('<I', 1)                  # 0  variant
    out += struct.pack('<IIII', 0x1111, 0x2222, 0x3333, 0x4444)   # 4..20
    out += name.ljust(15, b'\0')                 # 20 name
    out += struct.pack('<IIII', 0x5555, 0x6666, 0x7777, 0x8888)   # 35..51
    out += struct.pack('<II', 999, 777)          # 51 BP, 55 SP
    out += struct.pack('<III', 0x9999, 0xAAAA, 0xBBBB)            # 59..71
    out += struct.pack('<HH', 0xCCCC, 0xDDDD)    # 71, 73
    out += struct.pack('<I', 0)                  # 75 count
    out += struct.pack('<II', 0xEEEE, 0xFFFF)    # trailers
    return bytes(out)


def main():
    e = Emu()
    mu = e.mu
    mu.mem_write(CHKSTK, b'\xC3')                # __chkstk

    player = e.alloc(0x8000)
    this = e.alloc(0x4000)
    mgr = e.alloc(0x100)
    vt = e.alloc(0x400)
    getter = e.alloc(4)

    def stub_val(addr, value):
        """__thiscall getter: set EAX, pop the return address only."""
        def hook(uc, a, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            uc.reg_write(UC_X86_REG_EAX, value)
            uc.reg_write(UC_X86_REG_EIP,
                         struct.unpack('<I', uc.mem_read(sp, 4))[0])
            uc.reg_write(UC_X86_REG_ESP, sp + 4)
        mu.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)

    stub_val(getter, player)
    mu.mem_write(mgr, struct.pack('<I', vt))
    mu.mem_write(vt + 0x5C, struct.pack('<I', getter))   # vfn[23] -> player
    mu.mem_write(this + 0x90, struct.pack('<I', mgr))    # this[36]

    payload = e.alloc(0x400)
    raw = build_payload()
    mu.mem_write(payload, raw)

    # fabricate the frame sub_70D5E0 would have
    base = e.esp0 - 0x3000
    mu.mem_write(base - 0x2A68, struct.pack('<I', this))
    mu.mem_write(base - 0x148, struct.pack('<I', player + PLAYER_4056))
    mu.mem_write(base - 0x14C, struct.pack('<I', player + PLAYER_1416))
    mu.mem_write(base - 0x10, struct.pack('<I', payload + 4))   # Src

    mu.reg_write(UC_X86_REG_EBP, base)
    mu.reg_write(UC_X86_REG_ESP, base - 0x100)
    mu.reg_write(UC_X86_REG_ECX, this)
    try:
        mu.emu_start(ENTRY, 0x11111111, count=400000)
    except UcError:
        pass        # it runs into unmapped UI code once the copies are done

    name = bytes(mu.mem_read(player + PLAYER_4056 + 1, 15)).split(b'\0')[0]
    bp = struct.unpack('<I', mu.mem_read(player + PLAYER_1416 + 0x9C0, 4))[0]
    sp = struct.unpack('<I', mu.mem_read(player + PLAYER_1416 + 0x9C4, 4))[0]

    print('real sub_70D5E0 parser, payload = 87 bytes')
    print('  name @payload[20], 15 bytes -> %r   %s'
          % (name, 'OK' if name == b'HERO_NAME' else 'MISMATCH'))
    print('  payload[51] -> +2496 (BP) = %-5d %s'
          % (bp, 'OK' if bp == 999 else 'MISMATCH'))
    print('  payload[55] -> +2500 (SP) = %-5d %s'
          % (sp, 'OK' if sp == 777 else 'MISMATCH'))

    ok = name == b'HERO_NAME' and bp == 999 and sp == 777
    for off, want, dst in CHECKS:
        got = struct.unpack('<I', mu.mem_read(player + PLAYER_4056 + dst, 4))[0]
        good = got == want
        ok &= good
        print('  payload[%2d] -> +0x%-3X = %-8s %s'
              % (off, dst, hex(got), 'OK' if good else 'MISMATCH'))

    # ---- the definitive field-source test: a byte ramp -----------------
    # Give payload[i] the value 0x10+i for every real field position.  A byte
    # 0xNN in a destination then means "payload[0xNN-0x10]", which works no
    # matter how wide the destination field is.  This is the test that caught
    # two bogus "everything is shifted by 4" readings caused by writing 32-bit
    # unique markers into 16-bit slots.
    print()
    print('  byte-ramp field-source test:')
    ramp = bytearray(len(raw))
    struct.pack_into('<I', ramp, 0, 1)                 # variant
    for off in (4, 8, 12, 16, 35, 39, 43, 47, 51, 55, 59, 63, 67):
        for k in range(4):
            ramp[off + k] = (0x10 + off + k) & 0xFF
    for k in range(15):
        ramp[20 + k] = (0x10 + 20 + k) & 0xFF          # name
    for k in range(2):                                 # the two u16s
        ramp[71 + k] = (0x10 + 71 + k) & 0xFF
        ramp[73 + k] = (0x10 + 73 + k) & 0xFF
    struct.pack_into('<I', ramp, 75, 0)                # N = 0

    e2 = Emu()
    mu2 = e2.mu
    mu2.mem_write(CHKSTK, b'\xC3')
    p2 = e2.alloc(0x8000)
    this2 = e2.alloc(0x4000)
    mgr2 = e2.alloc(0x100)
    vt2 = e2.alloc(0x400)
    g2 = e2.alloc(4)

    def stub2(uc, a, size, ud):
        sp = uc.reg_read(UC_X86_REG_ESP)
        uc.reg_write(UC_X86_REG_EAX, p2)
        uc.reg_write(UC_X86_REG_EIP,
                     struct.unpack('<I', uc.mem_read(sp, 4))[0])
        uc.reg_write(UC_X86_REG_ESP, sp + 4)

    mu2.hook_add(UC_HOOK_CODE, stub2, begin=g2, end=g2)
    mu2.mem_write(mgr2, struct.pack('<I', vt2))
    mu2.mem_write(vt2 + 0x5C, struct.pack('<I', g2))
    mu2.mem_write(this2 + 0x90, struct.pack('<I', mgr2))
    pl2 = e2.alloc(0x400)
    mu2.mem_write(pl2, bytes(ramp))
    base2 = e2.esp0 - 0x3000
    mu2.mem_write(base2 - 0x2A68, struct.pack('<I', this2))
    mu2.mem_write(base2 - 0x148, struct.pack('<I', p2 + PLAYER_4056))
    mu2.mem_write(base2 - 0x14C, struct.pack('<I', p2 + PLAYER_1416))
    mu2.mem_write(base2 - 0x10, struct.pack('<I', pl2 + 4))
    mu2.reg_write(UC_X86_REG_EBP, base2)
    mu2.reg_write(UC_X86_REG_ESP, base2 - 0x100)
    mu2.reg_write(UC_X86_REG_ECX, this2)
    try:
        mu2.emu_start(ENTRY, 0x11111111, count=400000)
    except UcError:
        pass

    # (payload offset, base offset, width, label)
    SOURCES = [
        (35, PLAYER_4056 + 0x0B4, 4, '+0xFD8+0xB4'),
        (39, PLAYER_4056 + 0x17C, 4, '+0xFD8+0x17C'),
        (43, PLAYER_4056 + 0x0C0, 4, '+0xFD8+0xC0'),
        (47, PLAYER_4056 + 0x0C4, 4, '+0xFD8+0xC4'),
        (51, PLAYER_1416 + 0x9C0, 4, '+0x588+0x9C0  BP'),
        (55, PLAYER_1416 + 0x9C4, 4, '+0x588+0x9C4  SP'),
        (59, PLAYER_4056 + 0x0C8, 4, '+0xFD8+0xC8'),
        (63, PLAYER_4056 + 0x010, 4, '+0xFD8+0x10'),
        (67, PLAYER_4056 + 0x014, 4, '+0xFD8+0x14'),
        (73, PLAYER_4056 + 0x0D4, 2, '+0xFD8+0xD4'),
    ]
    for want_off, dst, width, label in SOURCES:
        got = bytes(mu2.mem_read(p2 + dst, width))
        src = got[0] - 0x10
        good = (src == want_off
                and got == bytes((0x10 + want_off + k) & 0xFF
                                 for k in range(width)))
        ok &= good
        print('    %-18s <- payload[%-2d]  %s'
              % (label, src, 'OK' if good else 'MISMATCH want %d' % want_off))

    nm = bytes(mu2.mem_read(p2 + PLAYER_4056 + 1, 15))
    good = nm == bytes((0x10 + 20 + k) & 0xFF for k in range(15))
    ok &= good
    print('    %-18s <- payload[20]  %s'
          % ('+0xFD8+1 name', 'OK' if good else 'MISMATCH'))

    # and the model in server/fssb/player_record.py must agree
    from fssb import player_record
    info = player_record.parse(raw)
    model_ok = (info is not None and info.name == 'HERO_NAME'
                and info.sp == 777 and info.bp == 999)
    ok &= model_ok
    print('  fssb.player_record agrees: %s' % ('OK' if model_ok else 'MISMATCH'))
    print('\n%s' % ('ALL PASS' if ok else 'FAILED'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
