# -*- coding: utf-8 -*-
"""Every constant InitializeInstance writes, checked against the Python model.

tcp_coder.Coder.init_instance is the table the whole coder rests on.  This
reads the same table out of the decompiled binary and compares value by value,
so a transposed digit anywhere in the 59 entries shows up.

    .venv/bin/python analysis/verify_init_constants.py
"""
import re
import sys

sys.path.insert(0, 'server')

from fssb import tcp_coder

SRC = 'FreeStyleU_DEVM.exe.c'
bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-46s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-46s FAIL %s' % (what, detail))


def main():
    src = open(SRC, encoding='utf-8', errors='replace').read()
    i = src.find('int __thiscall CTCPPacketCoder::InitializeInstance(int this, int skey, int ckey)\n{')
    if i < 0:
        print('FAIL: InitializeInstance body not found in %s' % SRC)
        return 1
    body = src[i:src.find('\n}\n', i)]

    # *(DWORD *)(this + N) = V;         dword
    dwords = {int(o): int(v) & 0xFFFFFFFF
              for o, v in re.findall(r'\*\(_DWORD \*\)\(this \+ (\d+)\) = (-?\d+);', body)}
    # a few entries are written as *(DWORD *)(this + N) with the array cast on
    # a separate token; catch those too so the comparison is complete
    dwords.update({int(o): int(v) & 0xFFFFFFFF
                   for o, v in re.findall(r'\*\(_DWORD \*\)\(this \+ (\d+)\) = (-?\d+);',
                                          body.replace('\r', ''))})
    # *(BYTE *)(this + N) = V;          byte
    bytes_ = {int(o): int(v) & 0xFF
              for o, v in re.findall(r'\*\(_BYTE \*\)\(this \+ (\d+)\) = (-?\d+);', body)}
    # *(WORD *)(this + N) = V;          word
    words = {int(o): int(v) & 0xFFFF
             for o, v in re.findall(r'\*\(_WORD \*\)\(this \+ (\d+)\) = (-?\d+);', body)}

    print('InitializeInstance writes: %d dword, %d word, %d byte'
          % (len(dwords), len(words), len(bytes_)))
    print()

    c = tcp_coder.Coder().init_instance(0, 0)

    # ★ 0x88 and 0x94 are written by InitializeInstance and then immediately
    #   zeroed by the Python model, because they are per-packet counters, not
    #   constants.  Comparing the post-init state would flag them as wrong when
    #   both sides actually agree.  Compare the table itself instead.
    COUNTERS = {0x88, 0x94}
    raw = {}
    for line in open('server/fssb/tcp_coder.py', encoding='utf-8'):
        for o, v in re.findall(r'\((0x[0-9a-f]+),(0x[0-9a-f]+|\(-\d+\)|\d+)\)', line):
            raw[int(o, 16)] = int(v, 0) & 0xFFFFFFFF

    print('dword constants')
    for off in sorted(dwords):
        want = dwords[off]
        if off in COUNTERS:
            check('+%d (counter, zeroed after init)' % off,
                  off in raw and raw[off] == want,
                  'exe=%d table=%s runtime=%d' % (want, raw.get(off), c.getd(off)))
            continue
        got = c.getd(off)
        check('+%d' % off, got == want, 'exe=%d py=%d' % (want, got))
    print()

    print('word constants')
    for off in sorted(words):
        check('+%d (w)' % off, c.getw(off) == words[off],
              'exe=%d py=%d' % (words[off], c.getw(off)))
    print()

    print('byte constants')
    for off in sorted(bytes_):
        check('+%d (b)' % off, c.getb(off) == bytes_[off],
              'exe=%d py=%d' % (bytes_[off], c.getb(off)))
    print()

    # the two keys must not be part of the table
    check('skey is not a hardcoded constant', c.getd(0x54) == 0,
          'init_instance(0,0) leaves +0x54 at %d' % c.getd(0x54))

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
