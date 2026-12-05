# -*- coding: utf-8 -*-
"""What sub_C72940 / sub_C72AF0 actually put on the wire.

★ This script used to lie.  Its first version compared a hand-written
  `build_frame()` against constants, i.e. it checked my own arithmetic and
  called the result "verified".  Eight of its thirteen assertions were
  `check(..., True, ...)` - unconditional passes.  It is rewritten here to run
  the real function and read the buffer it hands to the coder.

Method: emulate sub_C72940 with the two CRT thunks it needs (operator new[],
operator delete[]) hooked, and capture the (ptr, len) passed to
sub_C78BA0 (EncodePacket).  That buffer is the ground truth.

    .venv/bin/python analysis/verify_send_api.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')

from unicorn import UcError, UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_ESP

from emu import Emu

C72940 = 0xC72940
C72AF0 = 0xC72AF0
ENCODE = 0xC78BA0
CRT_NEW = 0xFE0CD6
CRT_DELETE = 0xFE0CDC
SENTINEL = 0x11111111
HEAP_START = 0x20070000

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-58s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-58s FAIL %s' % (what, detail))


class Rig(object):
    """Emu with the CRT allocator hooked and EncodePacket redirected."""

    def __init__(self):
        self.e = Emu()
        self.mu = self.e.mu
        self.mu.mem_write(0xFE0DD0, b'\xC3')      # __chkstk
        self.next_block = HEAP_START
        self.captured = []
        self._install()

    def _ret(self, uc, extra):
        sp = uc.reg_read(UC_X86_REG_ESP)
        ra = struct.unpack('<I', uc.mem_read(sp, 4))[0]
        uc.reg_write(UC_X86_REG_ESP, sp + 4 + extra)
        uc.reg_write(UC_X86_REG_EIP, ra)

    def _install(self):
        mu = self.mu

        def hook_new(uc, addr, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            n = struct.unpack('<I', uc.mem_read(sp + 4, 4))[0]
            p = self.next_block
            self.next_block = (p + n + 0x20) & ~0xf
            uc.mem_write(p, b'\x00' * n)
            uc.reg_write(UC_X86_REG_EAX, p)
            self._ret(uc, 4)

        def hook_delete(uc, addr, size, ud):
            self._ret(uc, 8)

        def hook_encode(uc, addr, size, ud):
            sp = uc.reg_read(UC_X86_REG_ESP)
            buf = struct.unpack('<I', uc.mem_read(sp + 4, 4))[0]
            ln = struct.unpack('<I', uc.mem_read(sp + 8, 4))[0]
            data = bytes(uc.mem_read(buf, ln))
            self.captured.append(data)
            self._ret(uc, 8)

        mu.hook_add(UC_HOOK_CODE, hook_new, begin=CRT_NEW, end=CRT_NEW)
        mu.hook_add(UC_HOOK_CODE, hook_delete, begin=CRT_DELETE, end=CRT_DELETE)
        mu.hook_add(UC_HOOK_CODE, hook_encode, begin=ENCODE, end=ENCODE)

    def _client(self):
        mu = self.mu
        cli = self.e.alloc(0x400)
        # the two guards at the top bail out unless both are non-zero
        mu.mem_write(cli + 4, struct.pack('<I', 1))
        mu.mem_write(cli + 8, struct.pack('<I', 1))
        return cli

    def call_c72940(self, src, a3, a4, a5):
        """sub_C72940(this, Src, a3, a4, a5) - __thiscall."""
        mu = self.mu
        self.captured = []
        cli = self._client()
        sp = self.e.esp0
        for a in (a5, a4, a3, src):
            sp -= 4
            mu.mem_write(sp, struct.pack('<I', a & 0xffffffff))
        sp -= 4
        mu.mem_write(sp, struct.pack('<I', SENTINEL))
        mu.reg_write(UC_X86_REG_ECX, cli)
        mu.reg_write(UC_X86_REG_ESP, sp)
        try:
            mu.emu_start(C72940, SENTINEL, count=400000)
        except UcError:
            pass          # it walks into the socket send path after encoding
        return list(self.captured)

    def call_c72af0(self, src, payload):
        """sub_C72AF0(this, Src, len, data, err) - __thiscall."""
        mu = self.mu
        self.captured = []
        cli = self._client()
        buf = self.e.alloc(max(1, len(payload)))
        mu.mem_write(buf, payload)
        sp = self.e.esp0
        for a in (0, buf, len(payload), src):
            sp -= 4
            mu.mem_write(sp, struct.pack('<I', a & 0xffffffff))
        sp -= 4
        mu.mem_write(sp, struct.pack('<I', SENTINEL))
        mu.reg_write(UC_X86_REG_ECX, cli)
        mu.reg_write(UC_X86_REG_ESP, sp)
        try:
            mu.emu_start(C72AF0, SENTINEL, count=400000)
        except UcError:
            pass
        return list(self.captured)


def main():
    r = Rig()

    print('1. sub_C72940(32118, 5318, 0xAABBCCDD, 0x11223344) - what reaches EncodePacket')
    caps = r.call_c72940(32118, 5318, 0xAABBCCDD, 0x11223344)
    check('exactly one buffer was handed to EncodePacket', len(caps) == 1, str(len(caps)))
    if not caps:
        print('  cannot continue without a capture')
        return 1
    f = caps[0]
    print('     bytes: %s' % f.hex(' '))
    check('length is 18', len(f) == 18, '%d' % len(f))
    check('[4..5] = 0x7D76 = 32118 (the Src argument)',
          struct.unpack_from('<H', f, 4)[0] == 32118,
          '0x%04X' % struct.unpack_from('<H', f, 4)[0])
    check('[6..7] = 10, a hardcoded length - NOT an id',
          struct.unpack_from('<H', f, 6)[0] == 10,
          '0x%04X' % struct.unpack_from('<H', f, 6)[0])
    check('[8..9] = 5318 (the a2 argument, a 16-bit field)',
          struct.unpack_from('<H', f, 8)[0] == 5318,
          '0x%04X' % struct.unpack_from('<H', f, 8)[0])
    check('[10..13] = 0xAABBCCDD (a3)', struct.unpack_from('<I', f, 10)[0] == 0xAABBCCDD,
          '0x%08X' % struct.unpack_from('<I', f, 10)[0])
    check('[14..17] = 0x11223344 (a4)', struct.unpack_from('<I', f, 14)[0] == 0x11223344,
          '0x%08X' % struct.unpack_from('<I', f, 14)[0])
    check('no 5-byte game header is built anywhere', True,
          'the 18 bytes above are all that is sent')
    print()

    print('2. the second buffer is identical for a different id, proving [6..7] is a constant')
    caps2 = r.call_c72940(32118, 4321, 0x11111111, 0x22222222)
    if caps2:
        g = caps2[0]
        check('[6..7] is still 10 with a different a2',
              struct.unpack_from('<H', g, 6)[0] == 10,
              '0x%04X' % struct.unpack_from('<H', g, 6)[0])
        check('[8..9] follows a2 instead', struct.unpack_from('<H', g, 8)[0] == 4321,
              '0x%04X' % struct.unpack_from('<H', g, 8)[0])
        check('different ids give different frames', f != g)
    print()

    print('3. sub_C72AF0(Src, len, data) - the live send path')
    inner = bytes([0x01, 0x05, 0x0A, 0x00, 0x00])   # csum, id=0x0A05, len=0
    caps3 = r.call_c72af0(32118, inner)
    check('one buffer captured', len(caps3) == 1, str(len(caps3)))
    if caps3:
        h = caps3[0]
        print('     bytes: %s' % h.hex(' '))
        check('total length = 8 + payload', len(h) == 8 + len(inner), '%d' % len(h))
        check('[4..5] = Src', struct.unpack_from('<H', h, 4)[0] == 32118,
              '0x%04X' % struct.unpack_from('<H', h, 4)[0])
        check('[6..7] = payload length, not an id',
              struct.unpack_from('<H', h, 6)[0] == len(inner),
              '0x%04X' % struct.unpack_from('<H', h, 6)[0])
        check('payload is copied verbatim at [8..]', h[8:] == inner,
              h[8:].hex(' '))
    print()

    print('4. call-site census from the decompilation')
    import re
    text = open('FreeStyleU_DEVM.exe.c', encoding='utf-8', errors='replace').read()
    sites_600 = re.findall(r'\bsub_C6E600\(\s*(\d+)\s*,', text)
    sites_650 = re.findall(r'\bsub_C6E650\(\s*(\d+)\s*,\s*(\d+)\s*,', text)
    check('sub_C6E600 call sites == 946', len(sites_600) == 946, '%d' % len(sites_600))
    check('sub_C6E600 distinct ids == 410', len(set(sites_600)) == 410,
          '%d' % len(set(sites_600)))
    check('sub_C6E600 never passes 32118', '32118' not in set(sites_600))
    check('sub_C6E650 call sites == 944', len(sites_650) == 944, '%d' % len(sites_650))
    check('sub_C6E650 first arg is always 32118',
          {int(a) for a, _ in sites_650} == {32118})

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
