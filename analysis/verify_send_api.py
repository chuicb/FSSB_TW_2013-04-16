# -*- coding: utf-8 -*-
"""Ground truth for the two send APIs, run against the real exe code.

  sub_C6E600(id, len, data)  -> payload = data[0..len)          (5-byte hdr written by coder)
  sub_C6E650(id, f16, a, b)  -> payload = u16 f16, u32 a, u32 b (18-byte coder frame)
"""
import struct, sys
sys.path.insert(0,'analysis')
from emu import Emu
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import *
SKEY, CKEY = 0x11223344, 0x55667788

e = Emu()
cli = e.alloc(0x8300)
e.call_thiscall(0xC73070, cli+32860, [SKEY, CKEY])
e.mu.mem_write(cli+4, struct.pack('<I',1))
e.mu.mem_write(cli+8, struct.pack('<I',1))

# stub operator new[] used by sub_C72940
def hook_new(uc, addr, size, ud):
    sp = uc.reg_read(UC_X86_REG_ESP)
    n  = struct.unpack('<I', uc.mem_read(sp+4,4))[0]
    uc.reg_write(UC_X86_REG_EAX, e.alloc(max(n, 64)))
    uc.reg_write(UC_X86_REG_EIP, struct.unpack('<I', uc.mem_read(sp,4))[0])
    uc.reg_write(UC_X86_REG_ESP, sp+8)
e.mu.hook_add(UC_HOOK_CODE, hook_new, begin=0xFDDE63, end=0xFDDE63)

cap = {}
def hook_enc(uc, addr, size, ud):
    sp = uc.reg_read(UC_X86_REG_ESP)
    buf = struct.unpack('<I', uc.mem_read(sp+4,4))[0]
    ln  = struct.unpack('<H', uc.mem_read(sp+8,2))[0]
    cap['buf'], cap['len'] = buf, ln
    cap['pre'] = bytes(uc.mem_read(buf, ln))
e.mu.hook_add(UC_HOOK_CODE, hook_enc, begin=0xC78BA0, end=0xC78BA0)

print('=== sub_C6E600 / sub_C72AF0(id, len, data) ===')
for pid, body in ((6069, b'\xAB\xCD\x01\x02'), (6038, b''), (7103, bytes(range(8)))):
    cap.clear()
    buf = e.alloc(0x200); e.mu.mem_write(buf, body)
    e.call_thiscall(0xC72AF0, cli, [pid, len(body), buf, 0])
    p = cap['pre']
    got_id  = struct.unpack('<H', p[4:6])[0]
    got_len = struct.unpack('<H', p[6:8])[0]
    ok = (got_id == pid and got_len == len(body) and p[8:8+len(body)] == body)
    print('  id=%-5d body=%-20s -> id=%d len=%d payload_match=%s  %s' % (
        pid, body.hex(' ') or '(empty)', got_id, got_len, p[8:8+len(body)]==body, 'OK' if ok else 'FAIL'))

print('\n=== sub_C6E650 / sub_C72940(id, f16, a, b) : fixed 10-byte payload ===')
for pid, f16, a, b in ((6069,0x0001,0x11223344,0xDEADBEEF), (3007,0xFFFF,0,0x7FFFFFFF)):
    cap.clear()
    e.call_thiscall(0xC72940, cli, [pid, f16, a, b])
    p = cap['pre']
    got_id  = struct.unpack('<H', p[4:6])[0]
    got_len = struct.unpack('<H', p[6:8])[0]
    got_f16 = struct.unpack('<H', p[8:10])[0]
    got_a   = struct.unpack('<I', p[10:14])[0]
    got_b   = struct.unpack('<I', p[14:18])[0]
    print('  id=%-5d f16=%04X a=%08X b=%08X' % (pid,f16,a,b))
    print('     -> frame: id=%d len=%d(fixed 10) f16=%04X a=%08X b=%08X  %s' % (
        got_id, got_len, got_f16, got_a, got_b,
        'OK' if (got_id==pid and got_len==10 and got_f16==f16 and got_a==a and got_b==b) else 'FAIL'))
