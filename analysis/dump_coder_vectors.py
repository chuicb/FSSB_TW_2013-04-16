# -*- coding: utf-8 -*-
"""Emit golden vectors for the TypeScript coder port.

The Python model is the one that was cross-checked 300/300 against the real
client's EncodePacket/DecodePacket under unicorn (analysis/verify_coder.py).
So it is the oracle: the TS port has to reproduce these bytes exactly.

Writes ts/test/vectors/coder.json.  Deterministic - the payload bytes come
from a fixed LCG, not from `random`, so re-running never churns the file.

    .venv/bin/python analysis/dump_coder_vectors.py
"""
import json
import os
import struct
import sys

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

from tcp_coder import ServerCoder

SKEY, CKEY = 0x11223344, 0x55667788
OUT = os.path.join('ts', 'test', 'vectors', 'coder.json')


class LCG:
    """Same generator as the TS side so both can be compared without fixtures."""
    def __init__(self, seed):
        self.s = seed & 0xffffffff

    def next(self):
        self.s = (self.s * 1103515245 + 12345) & 0xffffffff
        return self.s

    def byte(self):
        return (self.next() >> 16) & 0xff


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)

    # --- S -> C: one coder, a run of packets so the key rolling is exercised
    enc = ServerCoder(SKEY, CKEY)
    s2c = []
    rng = LCG(0xC0FFEE)
    lengths = [0, 1, 2, 3, 4, 7, 8, 9, 11, 12, 16, 25, 40]
    for i, L in enumerate(lengths):
        body = bytes(rng.byte() for _ in range(L))
        num = (0x1000 + i * 7) & 0xffff
        s2c.append({
            'num': num,
            'body': body.hex(),
            'frame': enc.srv_encode(num, body).hex(),
        })

    # --- C -> S: build frames with a fresh coder using the client's layout
    #     (that is what the real EncodePacket does), then decode them.
    dec = ServerCoder(SKEY, CKEY)
    c2s = []
    rng = LCG(0xBEEF)
    client = _ClientSide(SKEY, CKEY)
    for i, L in enumerate(lengths):
        body = bytes(rng.byte() for _ in range(L))
        num = (0x2000 + i * 13) & 0xffff
        frame = client.encode(num, body)
        got = dec.srv_decode(frame)
        assert got is not None, 'C->S frame failed to decode at L=%d' % L
        assert got == (num, body), 'C->S mismatch at L=%d' % L
        c2s.append({
            'num': num,
            'body': body.hex(),
            'frame': frame.hex(),
        })

    # --- the masks the framer needs
    fresh = ServerCoder(SKEY, CKEY)
    masks = {
        'skey': SKEY,
        'ckey': CKEY,
        'tagMask_x': fresh.x,
        'inboundMaskWord_before_any_frame': fresh.k_dec['w2'],
    }

    doc = {
        'note': 'oracle: server/fssb/tcp_coder.py, itself checked 300/300 '
                'against the real client under unicorn (analysis/verify_coder.py)',
        'masks': masks,
        's2c': s2c,
        'c2s': c2s,
    }
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(doc, f, indent=2)
        f.write('\n')
    print('wrote %s: %d s2c, %d c2s' % (OUT, len(s2c), len(c2s)))


class _ClientSide(object):
    """The client's EncodePacket direction, expressed with the same schedule.

    The Python ServerCoder only exposes the two directions the *server* needs,
    so for fixtures we drive the shared Coder directly.  This is the same code
    path verify_coder.py exercises through the real binary.
    """

    def __init__(self, skey, ckey):
        from tcp_coder import Coder
        self.c = Coder().init_instance(skey, ckey)

    def encode(self, num, body):
        self.c.setb(0x5c, self.c.getb(0x5c))          # no-op, keeps linters quiet
        # reuse the model's own client-encode path
        return self.c.encode(num, body)


if __name__ == '__main__':
    main()
