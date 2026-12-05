#!/usr/bin/env python3
"""從原版二進位產生 TypeScript 測試用的固定向量。

輸出 server/test/vectors.json：
  - c2s：原版 sub_C78BA0（Unicorn 實際執行）的輸出位元組
  - s2c：Python 參考實作 encode_s2c（已被原版 sub_C78740 驗證可解）

用法：python3 tools/gen_vectors.py
"""
import sys, os, json, struct, random
sys.path.insert(0, os.path.dirname(__file__))
import emu_coder as E
from unicorn import UC_HOOK_CODE
import ref_coder as R

OBJ, BUF = 0x500000, 0x5100000
OUT = os.path.join(os.path.dirname(__file__), '..', 'server', 'test', 'vectors.json')


def main():
    random.seed(2024)
    cases = []
    ops = [1001, 1103, 6600, 20005, 6501, 6704, 1305]
    lens = [3, 0, 9, 2, 20, 1, 33]
    for i, (op, plen) in enumerate(zip(ops, lens)):
        skey = random.getrandbits(32)
        ckey = random.getrandbits(32)
        payload = bytes(random.getrandbits(8) for _ in range(plen))

        # 原版 C2S 編碼
        mu = E.setup()
        mu.hook_add(UC_HOOK_CODE, E.memcpy_hook, begin=E.MEMCPY, end=E.MEMCPY)
        E.call(mu, 0xC73070, OBJ, [skey, ckey])
        mu.mem_write(OBJ + 4, struct.pack('<I', 1))
        mu.mem_write(OBJ + 8, struct.pack('<I', 1))
        # 同一連線先送 i 個封包，讓增量累加（原版行為）
        for _ in range(i):
            pre = bytearray(9)
            struct.pack_into('<H', pre, 4, 1001)
            struct.pack_into('<H', pre, 6, 1)
            mu.mem_write(BUF, bytes(pre))
            E.call(mu, 0xC78BA0, OBJ, [BUF, len(pre)])
        pkt = bytearray(8 + 1 + plen)
        struct.pack_into('<H', pkt, 4, op)
        struct.pack_into('<H', pkt, 6, plen + 1)
        pkt[9:] = payload
        mu.mem_write(BUF, bytes(pkt))
        E.call(mu, 0xC78BA0, OBJ, [BUF, len(pkt)])
        wire_c2s = bytes(mu.mem_read(BUF, len(pkt)))

        # 伺服器 S2C（Python 參考實作）
        srv = R.Coder().init(skey, ckey)

        wire_s2c = bytes(srv.encode_s2c(op, payload))

        cases.append({
            'pre': i,                 # 第 i 組之前先送過 i 個封包（測增量累加）
            'skey': skey, 'ckey': ckey,
            'op': op,
            'payload': payload.hex(),
            'c2s': wire_c2s.hex(),
            's2c': wire_s2c.hex(),
        })
    with open(OUT, 'w') as f:
        json.dump(cases, f, indent=1)
    print(f'wrote {OUT} ({len(cases)} vectors)')


if __name__ == '__main__':
    main()
