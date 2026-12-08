#!/usr/bin/env python3
"""Re-derive the B_COM_SEND call-site census Volume 01 §7 cites.

Volume 01 claims: 946 literal-opcode B_COM_SEND invocations covering 410
distinct opcodes, plus some variable-opcode sites. The variable sites are the
interesting part -- they are the only places where the opcode is not visible in
the call itself, so an implementer needs their addresses to be right.

Pass 128 found that list was wrong: it named sub_647E80 (not a function
boundary -- it lies inside sub_647D60) and two vague "sub_4xxxx" wrappers.

Run from anywhere. Exit 0 = the census and the document agree.
"""

import os
import re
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


def strip_fn(src, tag):
    i = src.find('//----- (%s)' % tag)
    if i < 0:
        raise SystemExit('FATAL: %s not in the listing' % tag)
    j = src.find('//----- (', i + 10)
    return src[:i] + src[j:]


def calls(src, name):
    """Yield (first_arg, caller_tag, line) for every real call to `name`."""
    for m in re.finditer(r'(?<![A-Za-z0-9_])%s\s*\(' % name, src):
        i = m.end()
        depth = 1
        j = i
        while depth and j < len(src):
            c = src[j]
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
            j += 1
        fn = src.rfind('//----- (', 0, m.start())
        yield (src[i:j - 1].split(',')[0].strip(),
               src[fn + 9:fn + 17] if fn >= 0 else '?',
               src.count('\n', 0, m.start()) + 1)


def main():
    src = open(LISTING, encoding='utf-8', errors='replace').read()

    print('[A] B_COM_SEND is sub_C6E600, and the two wrappers are distinct')
    chk('int __cdecl sub_C6E600(__int16 a1, unsigned __int16 a2, void *a3)' in src,
        'sub_C6E600 is the (opcode, len, buf) B_COM_SEND entry')
    chk('int __cdecl sub_C6E650(__int16 a1, __int16 a2, int a3, int a4)' in src,
        'sub_C6E650 is the 4-argument SendErrorTelemetry wrapper')
    body600 = src[src.find('//----- (00C6E600)'):src.find('//----- (00C6E650)')]
    chk('sub_C72AF0' in body600, 'sub_C6E600 exits via CTCPClient::Send (sub_C72AF0)')
    body650 = src[src.find('//----- (00C6E650)'):src.find('//----- (', src.find('//----- (00C6E650)') + 10)]
    chk('sub_C72940' in body650, 'sub_C6E650 exits via sub_C72940')

    work = strip_fn(strip_fn(src, '00C6E600'), '00C6E650')

    print('\n[B] literal call sites and distinct opcodes')
    lit = 0
    var = []
    ops = set()
    for first, tag, line in calls(work, 'sub_C6E600'):
        if re.fullmatch(r'\d+', first):
            lit += 1
            ops.add(int(first))
        else:
            var.append((first, tag, line))
    chk(lit == 946, '946 literal-opcode call sites (got %d)' % lit)
    chk(len(ops) == 410, '410 distinct literal opcodes (got %d)' % len(ops))
    chk(min(ops) == 2 and max(ops) == 40002,
        'opcode range is 2..40002 (got %d..%d)' % (min(ops), max(ops)))

    print('\n[C] the variable-opcode sites are exactly four, at real function boundaries')
    chk(len(var) == 4, '4 variable-opcode sites (got %d)' % len(var))
    names = sorted(t for _, t, _ in var)
    chk(names == ['00647D60', '00836BF0', '009898B0', '00A28000'],
        'they are sub_647D60 / sub_836BF0 / sub_9898B0 / sub_A28000 (got %s)' % names)
    chk([f for f, _, _ in var] == ['a1', 'a1', 'v8', 'v8'],
        'args are a1, a1, v8, v8 (got %s)' % [f for f, _, _ in var])
    for tag in names:
        chk('//----- (%s)' % tag in src, '%s is a real function boundary' % tag)

    print('\n[D] the address the old text named is not a function')
    chk('//----- (00647E80)' not in src,
        'sub_647E80 has no function boundary in the listing')
    i = src.find('//----- (00647D60)')
    j = src.find('//----- (', i + 10)
    chk('sub_647E80' not in src[i:j] and i < src.find('sub_C6E600', i) < j,
        '0x00647E80 lies inside sub_647D60, which holds the first variable call')

    print('\n[E] the P2P decomposers take the opcode from the v12 == 7 arm')
    for tag in ('009898B0', '00A28000'):
        i = src.find('//----- (%s)' % tag)
        j = src.find('//----- (', i + 10)
        b = src[i:j]
        chk('v12 == 7' in b and 'sub_C6E600(v8,' in b,
            '%s sends sub_C6E600 with v8 under v12 == 7' % tag)

    print('\n[F] Volume 01 states all of it')
    doc = open(VOL1, encoding='utf-8').read()
    seg = doc.split('Verification note (all `413` documented C2S opcodes)')[1][:1400]
    chk('`946` literal-opcode' in seg, '§7 states 946 literal sites')
    chk('`410` distinct opcodes' in seg, '§7 states 410 distinct opcodes')
    chk('`4` variable-opcode sites' in seg, '§7 states 4 variable-opcode sites')
    chk('sub_647E80' not in seg.split('Corrected Pass 128')[0].split('plus `4`')[1],
        'the corrected passage no longer lists sub_647E80 as valid')
    chk('sub_836BF0' in seg and 'sub_9898B0' in seg and 'sub_A28000' in seg,
        '§7 names all four call sites')
    chk('not a function boundary' in seg, '§7 records why sub_647E80 was wrong')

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
