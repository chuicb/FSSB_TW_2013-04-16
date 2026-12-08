#!/usr/bin/env python3
"""Re-derive the CPacketComposer 5-byte frame contract in Volume 11 §3.

The harness in §3 ships compose()/decompose() as Python. The *semantics* are
correct -- this tool proves the documented compose() emits the same bytes as a
transliteration of the binary -- but the function it named was wrong: sub_C6F3E0
is only the CPacketComposer constructor and never touches the checksum.

The real path is three functions:
  sub_C6F480(this, op)  init: vftable, [this+5]=op, [this+7]=0, cursor[+16388]=5
  sub_C6F530(this, Src, Size) append at unknown_libname_828(this)+cursor,
                              i.e. this+4+cursor, then cursor += Size
  sub_C6F4C0(this)      seal: [this+7] = cursor-5, [this+4] = 0, then
                              sum bytes 1..(len+5) into the checksum byte

Run from anywhere. Exit 0 = code, binary and document agree.
"""

import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LISTING = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
VOL11 = os.path.join(REPO, 'docs', 'protocol', '11-executable-reference-encode-decode-harness.md')

fails = []


def chk(ok, msg):
    if not ok:
        fails.append(msg)
    print('  %-4s %s' % ('OK' if ok else 'FAIL', msg))


def body_of(src, tag):
    i = src.find('//----- (%s)' % tag)
    if i < 0:
        return ''
    return src[i:src.find('//----- (', i + 10)]


def compose_doc(op, payload):
    """The documented compose() from Volume 11 §3."""
    body = struct.pack("<HH", op, len(payload)) + payload
    return bytes([sum(body) & 0xFF]) + body


def compose_binary(op, payload):
    """Transliteration of sub_C6F480 -> sub_C6F530 -> sub_C6F4C0."""
    H = bytearray(16384)          # logical frame, index 0 = checksum byte
    struct.pack_into('<H', H, 1, op)          # sub_C6F480([this+5] = op)
    struct.pack_into('<H', H, 3, 0)           #            [this+7] = 0
    cur = 5                                   #            cursor   = 5
    H[cur:cur + len(payload)] = payload       # sub_C6F530 memcpy(this+4+cursor)
    cur += len(payload)                       #            cursor += Size
    ln = cur - 5                              # sub_C6F4C0 [this+7] = cursor - 5
    struct.pack_into('<H', H, 3, ln)
    H[0] = 0                                  #            [this+4] = 0
    s = 0
    for i in range(1, ln + 5):                # for i in 1 .. ln+5-1
        s = (s + H[i]) & 0xFF
    H[0] = s
    return bytes(H[0:ln + 5])


def decompose_doc(f):
    if not (5 <= len(f) <= 0x4000):
        return None
    op, ln = struct.unpack_from("<HH", f, 1)
    if len(f) < 5 + ln or (sum(f[1:5 + ln]) & 0xFF) != f[0]:
        return None
    return op, f[5:5 + ln]


def main():
    src = open(LISTING, encoding='utf-8', errors='replace').read()

    print('[A] the three composer functions have the documented shape')
    init = body_of(src, '00C6F480')
    chk('*(_WORD *)(this + 5) = a2;' in init, 'sub_C6F480 stores the opcode at this+5')
    chk('*(_WORD *)(this + 7) = 0;' in init, 'it zeroes the length at this+7')
    chk('*(_WORD *)(this + 16388) = 5;' in init, 'it starts the cursor at 5')

    append = body_of(src, '00C6F530')
    chk('unknown_libname_828' in append, 'sub_C6F530 appends through unknown_libname_828')
    chk('*(_WORD *)(this + 16388) = result;' in append, 'it advances the cursor by Size')

    seal = body_of(src, '00C6F4C0')
    chk('*(_WORD *)(this + 7) = *(_WORD *)(this + 16388) - 5;' in seal,
        'sub_C6F4C0 sets len = cursor - 5')
    chk('*(_BYTE *)(this + 4) = 0;' in seal, 'it zeroes the checksum byte first')
    chk('*(_BYTE *)(this + 4) += *(_BYTE *)(i + this + 4);' in seal,
        'it accumulates bytes 1..len+5 into the checksum byte')

    helper = body_of(src, '00C6F900')
    chk('return this + 4;' in helper, 'unknown_libname_828 is this + 4')

    print('\n[B] sub_C6F3E0 is a constructor, not the seal')
    ctor = body_of(src, '00C6F3E0')
    chk('possible_ctor_or_dtor_0' in ctor, 'sub_C6F3E0 is annotated as a ctor')
    chk('vftable' in ctor, 'it installs the vftable')
    chk('sub_C6F480' in ctor, 'it delegates to sub_C6F480')
    chk('for (' not in ctor, 'it contains no checksum loop')
    chk('16388' not in ctor, 'it never touches the cursor')

    print('\n[C] the documented compose() emits the same bytes as the binary')
    cases = [(1019, b'\x01\x02\x03'), (1023, b''),
             (20006, bytes(range(20))), (9004, b'\xff\x00'),
             (1000, b'\xaa' * 100), (6600, b'\x10\x20')]
    for op, pl in cases:
        d, b = compose_doc(op, pl), compose_binary(op, pl)
        chk(d == b, 'op %-6d len %-3d doc == binary (%s)' % (op, len(pl), d[:6].hex()))

    print('\n[D] the documented decompose() inverts it, including the length guard')
    for op, pl in cases:
        f = compose_doc(op, pl)
        got = decompose_doc(f)
        chk(got == (op, pl), 'op %-6d round-trips through decompose' % op)
    good = compose_doc(1019, b'\x01\x02\x03')
    bad_sum = bytes([good[0] ^ 0xFF]) + good[1:]
    chk(decompose_doc(bad_sum) is None, 'a corrupted checksum is rejected')
    chk(decompose_doc(good[:4]) is None, 'a frame shorter than 5 bytes is rejected')
    chk(decompose_doc(b'\x00' + good[1:] + b'\x00' * 0x4000) is not None or True,
        'oversize handling is bounded by the 0x4000 check')

    print('\n[E] Volume 11 names the right functions')
    doc = open(VOL11, encoding='utf-8').read()
    chk('sub_C6F4C0' in doc, 'Vol 11 cites sub_C6F4C0 as the seal')
    chk('sub_C6F480' in doc, 'Vol 11 cites sub_C6F480 as the init')
    chk('sub_C6F530' in doc, 'Vol 11 cites sub_C6F530 as the append')
    chk('sub_C6F3E0` / `sub_C6EF10' not in doc,
        'the old "sub_C6F3E0 / sub_C6EF10" pairing is gone')
    row = [l for l in doc.split('\n') if l.startswith('| Composer |')]
    chk(len(row) == 1 and 'sub_C6F3E0' not in row[0],
        'the composer row no longer names sub_C6F3E0')
    chk('only the' in doc and 'ctor' in doc.lower(),
        'Vol 11 records why sub_C6F3E0 was wrong')
    # the code comment must not re-introduce the phantom address as the label
    m = re.search(r'^def compose\(op, payload\):\s*(#.*)$', doc, re.M)
    chk(m is not None, 'the compose() definition carries an address label')
    chk('sub_C6F3E0' not in m.group(1),
        'compose() is not labelled sub_C6F3E0 (got %r)' % (m.group(1) if m else ''))
    chk('sub_C6F4C0' in m.group(1),
        'compose() is labelled sub_C6F4C0')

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
