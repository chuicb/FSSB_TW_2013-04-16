#!/usr/bin/env python3
"""與原版 CTCPPacketCoder 的逐位元對照測試。

驗三件事：
  1. ref.encode_c2s  == 原版 sub_C78BA0（位元完全相同）
  2. ref.decode_c2s  == 原版 sub_C78BA0 的逆（還原出原 opcode/payload）
  3. ref.encode_s2c 能被原版 sub_C78740 正確解出（opcode 與 payload）
"""
import sys, os, struct, random
sys.path.insert(0, os.path.dirname(__file__))
import emu_coder as E
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import *
import ref_coder as R

OBJ, BUF, DST, OUT = 0x500000, 0x5100000, 0x5108000, 0x5109000


def new_mu():
    mu = E.setup()
    mu.hook_add(UC_HOOK_CODE, E.memcpy_hook, begin=E.MEMCPY, end=E.MEMCPY)
    E.call(mu, 0xC73070, OBJ, [0, 0])
    mu.mem_write(OBJ, bytes(R.SIZE))
    mu.mem_write(OBJ + 4, struct.pack('<I', 1))
    mu.mem_write(OBJ + 8, struct.pack('<I', 1))
    return mu


def force(mu, st):
    for o in (0xF8, 0xFA, 0x100, 0x108, 0xFC, 0xFE, 0x104, 0x10C):
        mu.mem_write(OBJ + o, bytes(4))
    for off, val in st.items():
        w = 1 if off in (0x5C, 0x64, 0x74, 0x78) else (2 if off in (0x5E, 0x76) else 4)
        mu.mem_write(OBJ + off, int(val).to_bytes(w, 'little'))


def main():
    random.seed(5)
    n = 0
    for trial in range(60):
        snd = {0x54: random.getrandbits(32), 0x8C: random.getrandbits(8),
               0x5C: random.getrandbits(8), 0x5E: random.getrandbits(16),
               0x64: random.getrandbits(8), 0x68: random.getrandbits(32)}
        plen = random.choice([0, 1, 2, 3, 4, 7, 8, 9, 12, 20, 33])
        payload = bytes(random.getrandbits(8) for _ in range(plen))
        op = random.choice([1001, 1003, 1007, 6600, 20005, 6501, 0x2AA])
        # 客戶端內層封包：[+4]=kind [+6]=bodylen [+8:]=本體(第 0 byte = len 高位)
        pkt = bytearray(8 + 1 + plen)
        struct.pack_into('<H', pkt, 4, op)
        struct.pack_into('<H', pkt, 6, plen + 1)
        pkt[9:] = payload

        # ---- 1/2: 客戶端編碼 & 伺服器反解 ------------------------------
        mu = new_mu()
        force(mu, snd)
        st0 = bytes(mu.mem_read(OBJ, R.SIZE))
        mu.mem_write(BUF, bytes(pkt))
        E.call(mu, 0xC78BA0, OBJ, [BUF, len(pkt)])
        wire = bytes(mu.mem_read(BUF, len(pkt)))

        ref = R.Coder(st0)
        mine = ref.encode_c2s(bytearray(pkt))
        if bytes(mine) != wire:
            print('ENC MISMATCH', trial, bytes(pkt).hex(), wire.hex(), bytes(mine).hex())
            return
        kind, ln, body = R.Coder.decode_c2s(
            wire, snd[0x5E], snd[0x5C], snd[0x64], snd[0x68], plen + 1)
        if kind != op or body != payload:
            print('DEC-C2S MISMATCH', trial, op, kind, payload.hex(), body.hex())
            return

        # ---- 3: 伺服器產生 S2C，給原版 sub_C78740 解 -------------------
        rcv = {0x54: random.getrandbits(32), 0x90: random.getrandbits(8),
               0x74: random.getrandbits(8), 0x76: random.getrandbits(16),
               0x78: random.getrandbits(8), 0x84: random.getrandbits(32)}
        srv = R.Coder()
        srv.p32(R.TAG, rcv[0x54])
        srv.p32(R.SEQ_R, rcv[0x90])
        srv.p8(R.R_B, rcv[0x74])
        srv.p16(R.R_W, rcv[0x76])
        srv.p8(R.R_B2, rcv[0x78])
        srv.p32(R.R_D, rcv[0x84])
        s2c = bytes(srv.encode_s2c(op, payload))

        mu2 = new_mu()
        force(mu2, {k: v for k, v in rcv.items() if k != 0x54} | {0x54: rcv[0x54]})
        # 讓 CheckTag 通過：++SEQ_R == TAGKEY ^ tag   → tag 已由 encode_s2c 依此產生
        mu2.mem_write(BUF, s2c)
        mu2.mem_write(DST, s2c[8:])
        mu2.mem_write(OUT, bytes(8))
        total = E.call(mu2, 0xC78660, OBJ, [BUF, 0, 0x100]).reg_read(UC_X86_REG_EAX)
        if total != len(s2c):
            print('FRAMING MISMATCH', trial, total, len(s2c))
            return
        E.call(mu2, 0xC78740, OBJ, [BUF, 0, DST, len(s2c) - 8, OUT])
        gop = struct.unpack('<H', mu2.mem_read(OUT, 2))[0]
        gpl = bytes(mu2.mem_read(DST, len(s2c) - 8))[1:]
        if gop != op or gpl != payload:
            print('DEC-S2C MISMATCH', trial, op, gop, payload.hex(), gpl.hex())
            return
        n += 1
    print(f'OK: {n} 組單封包通過（C2S 編碼位元一致、C2S 反解、S2C 編碼可被原版解出）')
    multi_packet_tests()


def multi_packet_tests():
    """同一條連線上連續多包：驗證增量（+0xF8/+0xFA/+0xFC/+0x108、
    +0x10C/+0x10E/+0x114/+0x118）的累加與初始化值。

    這一組原本會失敗：舊版把 recv 增量誤標成 +0xFC/+0xFE/+0x104/+0x10C，
    且把兩側初始增量當成同一組，導致第 2 個 S2C 封包被客戶端丟棄。
    """
    random.seed(11)
    lens = [0, 1, 2, 3, 4, 7, 8, 9, 16, 17, 33]
    ops = [1001, 0x044D, 20005, 6600, 1103, 6501, 1305, 1027, 6704, 5011, 6603]

    # --- 多包 C2S 編碼：位元必須完全一致 -----------------------------
    skey, ckey = random.getrandbits(32), random.getrandbits(32)
    mu = E.setup()
    mu.hook_add(UC_HOOK_CODE, E.memcpy_hook, begin=E.MEMCPY, end=E.MEMCPY)
    E.call(mu, 0xC73070, OBJ, [skey, ckey])
    mu.mem_write(OBJ + 4, struct.pack('<I', 1))
    mu.mem_write(OBJ + 8, struct.pack('<I', 1))
    ref = R.Coder().init(skey, ckey)
    for i, plen in enumerate(lens):
        payload = bytes(random.getrandbits(8) for _ in range(plen))
        pkt = bytearray(8 + 1 + plen)
        struct.pack_into('<H', pkt, 4, ops[i])
        struct.pack_into('<H', pkt, 6, plen + 1)
        pkt[9:] = payload
        mu.mem_write(BUF, bytes(pkt))
        E.call(mu, 0xC78BA0, OBJ, [BUF, len(pkt)])
        wire = bytes(mu.mem_read(BUF, len(pkt)))
        mine = bytes(ref.encode_c2s(bytearray(pkt)))
        if wire != mine:
            print(f'MULTI-C2S MISMATCH #{i} len={len(pkt)}')
            print('  emu', wire.hex())
            print('  ref', mine.hex())
            return
        es = bytes(mu.mem_read(OBJ, R.SIZE))
        for o in (0x5C, 0x5E, 0x64, 0x68, 0x8C, 0xF8, 0xFA, 0xFC, 0x108):
            w = 1 if o in (0x5C, 0x64, 0xF8, 0xFC) else (2 if o in (0x5E, 0xFA) else 4)
            if es[o:o + w] != ref.s[o:o + w]:
                print(f'MULTI-C2S STATE MISMATCH #{i} +0x{o:03X}')
                return

    # --- 多包 S2C：原版 sub_C78740 必須每一包都解得開 ------------------
    skey, ckey = random.getrandbits(32), random.getrandbits(32)
    mu = E.setup()
    mu.hook_add(UC_HOOK_CODE, E.memcpy_hook, begin=E.MEMCPY, end=E.MEMCPY)
    E.call(mu, 0xC73070, OBJ, [skey, ckey])
    mu.mem_write(OBJ + 4, struct.pack('<I', 1))
    mu.mem_write(OBJ + 8, struct.pack('<I', 1))
    srv = R.Coder().init(skey, ckey)
    for i, plen in enumerate(lens):
        payload = bytes(random.getrandbits(8) for _ in range(plen))
        wire = bytes(srv.encode_s2c(ops[i], payload))
        mu.mem_write(BUF, wire)
        mu.mem_write(DST, wire[8:])
        mu.mem_write(OUT, bytes(8))
        total = E.call(mu, 0xC78660, OBJ, [BUF, 0, 0x100]).reg_read(UC_X86_REG_EAX)
        if total != len(wire):
            print(f'MULTI-S2C FRAMING MISMATCH #{i}: 原版算出 {total}，實際 {len(wire)}')
            return
        if E.call(mu, 0xC78740, OBJ, [BUF, 0, DST, len(wire) - 8, OUT]).reg_read(UC_X86_REG_EAX) < 0:
            print(f'MULTI-S2C DECODE FAIL #{i}（客戶端會丟棄此包）')
            return
        gop = struct.unpack('<H', mu.mem_read(OUT, 2))[0]
        gpl = bytes(mu.mem_read(DST, len(wire) - 8))[1:]
        if gop != ops[i] or gpl != payload:
            print(f'MULTI-S2C MISMATCH #{i} op={ops[i]} got {gop}')
            return
    print(f'OK: 多封包連續 {len(lens)} 包通過（含增量累加與初始值驗證）')


if __name__ == '__main__':
    main()
