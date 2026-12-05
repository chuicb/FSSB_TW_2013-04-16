# -*- coding: utf-8 -*-
"""Prove that raw sends sub_C6E650(32118, id, a, b) put <u32 a><u32 b> on the wire
by executing sub_C72940 (the 18-byte send path) and reading what EncodePacket emits."""
import struct, sys
sys.path.insert(0,'analysis')
from emu import Emu
SKEY, CKEY = 0x11223344, 0x55667788
e = Emu()
cli = e.alloc(0x8300)          # fake CTCPClient (coder lives at +32860)
e.call_thiscall(0xC73070, cli+32860, [SKEY, CKEY])
e.mu.mem_write(cli+4, struct.pack('<I',1))   # [+4] = connected
e.mu.mem_write(cli+8, struct.pack('<I',1))   # [+8] = socket handle (non-zero)
# stub WSASend (sub_C79280) so the send path returns success without a socket
import pefile
pe=pefile.PE('FreeStyleU_DEVM.exe')
# find a 'ret' we can borrow: use 0xFE0C9C (already a ret)
ok_wsasend = 0xFE0C9C
# We can't easily fake sub_C79280; instead call sub_C72940 and let it fail on send,
# but capture the buffer it built *before* sending by hooking sub_C78BA0.
captured = {}
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import *
def hook_encode(uc, addr, size, ud):
    sp = uc.reg_read(UC_X86_REG_ESP)
    buf  = struct.unpack('<I', uc.mem_read(sp+4,4))[0]
    ln   = struct.unpack('<H', uc.mem_read(sp+8,2))[0]
    captured['buf'] = buf; captured['len'] = ln
e.mu.hook_add(UC_HOOK_CODE, hook_encode, begin=0xC78BA0, end=0xC78BA0)
PID, A, B = 6073, 0x11223344, 0xDEADBEEF
e.call_thiscall(0xC72940, cli, [PID, 0, A, B])
plain = bytes(e.mu.mem_read(captured['buf'], captured['len']))
print('sub_C72940 built %d bytes (pre-encoding):' % captured['len'])
print('  ', plain.hex(' '))
inner = plain[8:]                       # skip the 8-byte coder header
print('\n 5-byte game header :', inner[:5].hex(' '))
print('   id  =', struct.unpack('<H', inner[1:3])[0], ' (want %d)' % PID)
print('   len =', struct.unpack('<H', inner[3:5])[0])
print(' payload (8 bytes)  :', inner[5:].hex(' '))
print('   dword a = %08X   (want %08X)' % (struct.unpack('<I', inner[5:9])[0], A))
print('   dword b = %08X   (want %08X)' % (struct.unpack('<I', inner[9:13])[0], B))
print(' checksum = %02x  (sum(bytes[1:]) = %02x)' % (inner[0], sum(inner[1:])&0xff))
print('\n=> raw send payload is EXACTLY 8 bytes: <u32 a><u32 b>  (confirmed)' if
      struct.unpack('<I',inner[5:9])[0]==A and struct.unpack('<I',inner[9:13])[0]==B else '=> MISMATCH')
