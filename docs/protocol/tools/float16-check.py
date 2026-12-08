#!/usr/bin/env python3
"""Re-derive Volume 01 §4's custom float16 ([1s|4e bias7|11m]) against the binary.

The spec ships a Python encoder/decoder and a worked numeric table. Both are
executable claims, and the interesting failure mode is subtle: `sub_9A7F70`
shifts `(v2 + 7) << 11` with no 4-bit mask, so an exponent of 16 or more spills
into bit 15 and flips the sign instead of wrapping to a small positive number.
An earlier revision of the snippet masked with `& 0x0F`, which disagreed with
the binary for 512.0 (0x0000 vs 0x8000) while its own table on the same page
printed the correct value.

This tool parses the snippet out of the document, so the check follows the text
rather than a copy of it.

Run from anywhere. Exit 0 = snippet, table and binary all agree.
"""

import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LISTING = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
VOL1 = os.path.join(REPO, 'docs', 'protocol', '01-transports-framing-and-crypto.md')

fails = []


def chk(ok, msg):
    if not ok:
        fails.append(msg)
    print('  %-4s %s' % ('OK' if ok else 'FAIL', msg))


def f2u(v):
    return struct.unpack('<I', struct.pack('<f', v))[0]


def enc_binary(val):
    """Transliteration of sub_9A7F70 (0x009A7F70)."""
    a1 = f2u(val)
    v2 = ((a1 & 0x7F800000) >> 23) - 127
    if (v2 + 7) >= 0:
        return (((a1 & 0x7FFFFF) >> 12) | ((v2 + 7) << 11)
                | (((a1 >> 31) & 1) << 15)) & 0xFFFF
    return 0


def dec_binary(h):
    """Transliteration of sub_A424B0 (0x00A424B0)."""
    h &= 0xFFFF
    if h == 0:
        return 0.0
    sign32 = (h & 0x8000) << 16
    exp32 = (((h & 0x7FFF) >> 11) - 7 + 127) << 23
    mant32 = (h & 0x07FF) << 12
    return struct.unpack('<f', struct.pack('<I', (sign32 | exp32 | mant32) & 0xFFFFFFFF))[0]


def extract_snippet(doc):
    """Pull the encode/decode functions out of the markdown fence."""
    m = re.search(r'```python\n(.*?)```', doc, re.S)
    if not m:
        raise SystemExit('FATAL: no python fence in Volume 01')
    src = m.group(1)
    ns = {'struct': struct}
    exec(compile(src, '<vol01-f16>', 'exec'), ns)
    return ns


def main():
    src = open(LISTING, encoding='utf-8', errors='replace').read()

    print('[A] the binary functions exist and have the documented shape')
    i = src.find('//----- (009A7F70)')
    j = src.find('//----- (', i + 10)
    body = src[i:j]
    chk(i > 0, 'sub_9A7F70 is in the listing')
    chk((v2 := '((a1 & 0x7F800000u) >> 23) - 127') in body, 'it extracts the IEEE exponent')
    chk('(v2 + 7) << 11' in body, 'it shifts (v2 + 7) << 11 with NO 4-bit mask')
    chk('& 0x0F' not in body, 'no & 0x0F mask anywhere in the encoder')
    chk('(v2 + 7) >= 0' in body, 'it flushes to 0 when e4 < 0')
    chk('(a1 & 0x7FFFFF) >> 12' in body, 'it TRUNCATES the mantissa (>>12, not rounding)')

    k = src.find('//----- (00A424B0)')
    l = src.find('//----- (', k + 10)
    chk(k > 0, 'sub_A424B0 is in the listing')

    print('\n[B] the specimen table in §4 is arithmetically correct')
    doc = open(VOL1, encoding='utf-8').read()
    section = doc.split('### 4.1')[1].split('### 4.2')[0]
    ns = extract_snippet(section)
    enc, dec = ns['encode_fssb_f16'], ns['decode_fssb_f16']

    bounds = [('X_Rim', 12.0, 0x5400), ('X_ForeBound', 2.0, 0x4000),
              ('X_BackBound', 11.0, 0x5300), ('Z_LeftBound', -6.5, 0xCD00),
              ('Z_RightBound', 6.5, 0x4D00), ('Z_MiddleBorder', 3.0, 0x4400),
              ('DIST_Block', 2.0, 0x4000), ('Y_DivingMax', 2.5, 0x4200),
              ('GZMinX', 9.5, 0x5180), ('GZMaxX', 11.0, 0x5300),
              ('MZMinX', 6.0, 0x4C00), ('TZMinX', 4.0, 0x4800)]
    for name, v, h in bounds:
        chk(enc_binary(v) == h, '%s = %g -> 0x%04X (binary)' % (name, v, h))

    envelope = [(0.0, 0x0000, 0.0), (0.0078125, 0x0000, 0.0),
                (1.0, 0x3800, 1.0), (-1.0, 0xB800, -1.0),
                (12.0, 0x5400, 12.0), (-6.5, 0xCD00, -6.5),
                (7.2, 0x4E66, 7.199219), (2.425, 0x41B3, 2.424805),
                (1.7, 0x3D99, 1.699707), (-9.8, 0xD1CC, -9.796875),
                (511.875, 0x7FFF, 511.875), (512.0, 0x8000, -0.0078125),
                (600.0, 0x8160, -0.00915527), (8191.0, 0x9FFF, -0.124969)]
    for v, h, d in envelope:
        chk(enc_binary(v) == h, '%g encodes to 0x%04X (binary)' % (v, h))
        chk(abs(dec_binary(h) - d) < 1e-5,
            '0x%04X decodes to %g (binary gave %g)' % (h, d, dec_binary(h)))

    print('\n[C] the shipped snippet matches the binary (this is what broke)')
    for v, h, d in envelope:
        chk(enc(v) == enc_binary(v),
            'snippet encode(%g) == binary (snippet 0x%04X vs binary 0x%04X)'
            % (v, enc(v), enc_binary(v)))
    chk(enc(512.0) == 0x8000,
        'snippet gives 512.0 -> 0x8000, the sign-flip, not 0x0000')
    chk(enc(600.0) == 0x8160, 'snippet gives 600.0 -> 0x8160')
    chk(enc(8191.0) == 0x9FFF, 'snippet gives 8191.0 -> 0x9FFF')
    for h in (0x0000, 0x3800, 0x5400, 0xCD00, 0x7FFF, 0x8000, 0x9FFF, 0xFFFF):
        chk(abs(dec(h) - dec_binary(h)) < 1e-6,
            'snippet decode(0x%04X) == binary' % h)

    print('\n[D] the snippet and the binary agree over a wide random sweep')
    import random
    random.seed(7)
    diff = 0
    for _ in range(20000):
        v = random.uniform(-2000.0, 2000.0)
        if enc(v) != enc_binary(v):
            diff += 1
    chk(diff == 0, '20,000 random values in +/-2000: 0 disagreements (got %d)' % diff)

    print('\n[E] §4 documents the overflow caveat and no longer masks the exponent')
    chk('sign flip, not zero' in section, '§4 warns that 512.0 flips the sign')
    chk('do NOT mask exp4' in section, '§4 records that exp4 must not be masked')
    chk('& 0x0F' not in section.split('def encode_fssb_f16')[1].split('def decode')[0],
        'the encoder body in the document contains no & 0x0F')

    print('')
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f in fails:
            print('  - %s' % f)
        return 1
    print('all checks passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
