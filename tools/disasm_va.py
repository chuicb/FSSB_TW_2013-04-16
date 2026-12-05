#!/usr/bin/env python3
"""用 capstone 反組譯指定 VA 範圍（給「Hex-Rays 說的可信嗎」這類問題用）。"""
import struct, sys
import capstone

DATA = open('FreeStyleU_DEVM.exe', 'rb').read()
PE = struct.unpack_from('<I', DATA, 0x3c)[0]
NSEC = struct.unpack_from('<H', DATA, PE + 6)[0]
OPTSZ = struct.unpack_from('<H', DATA, PE + 20)[0]
BASE = struct.unpack_from('<I', DATA, PE + 24 + 28)[0]
SEC = PE + 24 + OPTSZ
SECTIONS = []
for i in range(NSEC):
    off = SEC + i * 40
    name = DATA[off:off + 8].rstrip(b'\0').decode('latin1')
    vsz, va, rsz, roff = struct.unpack_from('<IIII', DATA, off + 8)
    SECTIONS.append((name, BASE + va, vsz, roff, rsz))


def read_va(va, n):
    for name, sva, vsz, roff, rsz in SECTIONS:
        if sva <= va < sva + max(vsz, rsz):
            d = va - sva
            if d + n > rsz:
                return None
            return DATA[roff + d: roff + d + n]
    return None


def disasm(va, count=40):
    code = read_va(va, 0x400)
    if code is None:
        return f'{va:#x}: 不在任何節區'
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    out = []
    for ins in md.disasm(code, va):
        out.append(f'{ins.address:08X}  {ins.mnemonic:<7} {ins.op_str}')
        if len(out) >= count:
            break
    return '\n'.join(out)


if __name__ == '__main__':
    va = int(sys.argv[1], 16)
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    print(disasm(va, n))
