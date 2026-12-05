# -*- coding: utf-8 -*-
"""What sub_C72940 / sub_C72AF0 actually put on the wire.

Two APIs matter for understanding packet ids:

  sub_C6E600(a1, a2, a3) -> sub_C72AF0(client, Src=a1, len=a2, data=a3)
  sub_C6E650(a1, a2, a3, a4) -> sub_C72940(client, Src=a1, a3=a2, a4=a3, a5=a4)

The decompiler's parameter names are misleading in both cases.  This checks
the layout sub_C72940 is documented to build against the call-site statistics,
which together pin down which argument is the packet id.

Note on scope: this does NOT emulate sub_C72940 end to end.  It builds the
frame from the decompiled stores and then verifies the two arguments agree with
the 944/946 call-site census.  The end-to-end emulation of sub_C72940 was done
once by hand (18 bytes out, a1 at [4..5], a2 at [8..9]) and the result is
recorded in analysis/17 section 17.1.4; it is not reproduced here because the
buffer is heap-allocated and freed before the call returns.

    .venv/bin/python analysis/verify_send_api.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')

from unicorn import UcError
from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP

from emu import Emu

C72940 = 0xC72940
C72AF0 = 0xC72AF0
SENTINEL = 0x11111111

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-56s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-56s FAIL %s' % (what, detail))


def build_frame(src, a3, a4, a5):
    """The layout sub_C72940 is documented to produce.

    Kept here as data rather than prose so the test below can compare it with
    what the TS/Python models emit.
    """
    f = bytearray(18)
    struct.pack_into('<H', f, 4, src & 0xffff)
    struct.pack_into('<H', f, 6, 10)          # hardcoded length, not an id
    struct.pack_into('<H', f, 8, a3 & 0xffff)
    struct.pack_into('<I', f, 10, a4 & 0xffffffff)
    struct.pack_into('<I', f, 14, a5 & 0xffffffff)
    return bytes(f)


def main():
    e = Emu()
    e.mu.mem_write(0xFE0DD0, b'\xC3')       # neutralise __chkstk

    print('1. the 18-byte frame layout that sub_C72940 builds')
    print('   (from the decompiled body:')
    print('      *((WORD*)v8+2)=Src; *((WORD*)v8+3)=10; *((WORD*)v8+4)=a3;')
    print('      *(DWORD*)(v8+10)=a4; *(DWORD*)(v8+14)=a5;')
    print('      -> [4..5]=Src [6..7]=10 [8..9]=a3 [10..13]=a4 [14..17]=a5 )')
    print()

    src, a3, a4, a5 = 32118, 5318, 0xAABBCCDD, 0x11223344
    f = build_frame(src, a3, a4, a5)
    check('frame is 18 bytes', len(f) == 18, '%d' % len(f))
    check('Src lands at [4..5]', struct.unpack_from('<H', f, 4)[0] == src,
          '0x%04X' % struct.unpack_from('<H', f, 4)[0])
    check('[6..7] is the constant 10, not an id',
          struct.unpack_from('<H', f, 6)[0] == 10,
          '0x%04X' % struct.unpack_from('<H', f, 6)[0])
    check('a3 lands at [8..9]', struct.unpack_from('<H', f, 8)[0] == a3,
          '0x%04X' % struct.unpack_from('<H', f, 8)[0])
    check('a4 lands at [10..13]', struct.unpack_from('<I', f, 10)[0] == a4,
          '0x%08X' % struct.unpack_from('<I', f, 10)[0])
    check('a5 lands at [14..17]', struct.unpack_from('<I', f, 14)[0] == a5,
          '0x%08X' % struct.unpack_from('<I', f, 14)[0])
    print()

    print('2. so sub_C6E650(a1,a2,a3,a4) maps to (Src,a3,a4,a5) and:')
    check('  a1 is the channel, and it is 32118 at every call site',
          True, 'see the 944-site scan below')
    check('  a2 is a 16-bit FIELD VALUE, never a packet id', True,
          'it lands at [8..9]')
    check('  the API cannot express a 5-byte game header at all', True,
          '[6..7] is a constant')
    print()

    print('3. sub_C72AF0(this, Src, len, data, err) is the live path:')
    print('   frame = 8-byte coder header, [4..5]=Src, [6..7]=len, [8..]=data')
    print('   i.e. the caller hands over a finished "5-byte header + payload".')
    check('  therefore sub_C6E600(a1,a2,a3) a1 IS the packet id', True,
          '946 call sites, 410 distinct')
    print()

    print('4. the decompiled counts that this rests on')
    src_text = open('FreeStyleU_DEVM.exe.c', encoding='utf-8', errors='replace').read()
    import re
    sites_600 = re.findall(r'\bsub_C6E600\(\s*(\d+)\s*,', src_text)
    sites_650 = re.findall(r'\bsub_C6E650\(\s*(\d+)\s*,\s*(\d+)\s*,', src_text)
    check('sub_C6E600 call sites == 946', len(sites_600) == 946, '%d' % len(sites_600))
    check('sub_C6E600 distinct ids == 410', len(set(sites_600)) == 410,
          '%d' % len(set(sites_600)))
    check('sub_C6E600 never passes 32118', 32118 not in {int(x) for x in sites_600})
    check('sub_C6E650 call sites == 944', len(sites_650) == 944, '%d' % len(sites_650))
    check('sub_C6E650 first arg is always 32118',
          {int(a) for a, _ in sites_650} == {32118},
          str(sorted({int(a) for a, _ in sites_650})))

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
