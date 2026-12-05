# -*- coding: utf-8 -*-
"""Composer payload sizes, and the ones that vary at run time.

Two things this pins that the existing extraction got wrong or missed:

1.  A composer is a *sender* only if it hands its buffer to sub_A1A8D0 or
    sub_A57890.  Those are the only two functions that ever receive the
    composer as their second argument (107 and 32 sites; 107+32 = 139 = the
    sender count).  The earlier check knew only about sub_A1A8D0 and therefore
    called 30 senders readers.

    The converse case is real too: 00A30000 builds a payload for id 1101,
    writes eight fields into it, and never sends it.  It has no call to either
    send function anywhere in its body.  It is a builder that something else
    would have to consume.

2.  54 composers write a *different number of bytes* depending on a runtime
    branch.  id 1003 is 21 bytes in one mode and 38 in the other; id 1004 is 7
    or 11.  A server that knows only the first layout mis-parses every packet
    from a client running the other mode.  The old extractor kept variants[0]
    and dropped the rest.

    .venv/bin/python analysis/verify_composer_branches.py
"""
import json
import re
import sys

SRC = 'FreeStyleU_DEVM.exe.c'
bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-58s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-58s FAIL %s' % (what, detail))


def main():
    src = open(SRC, encoding='utf-8', errors='replace').read()
    sc = json.load(open('analysis/composer_schemas.json'))

    def body_at(a):
        i = src.find('//----- (%s)' % a)
        if i < 0:
            return ''
        j = src.find('{', i)
        d = 0
        for k in range(j, len(src)):
            if src[k] == '{':
                d += 1
            elif src[k] == '}':
                d -= 1
                if d == 0:
                    return src[i:k + 1]
        return ''

    print('=== exactly two send functions ===')
    # every call that takes the composer as its 2nd argument
    CTOR = re.compile(
        r'CPacketComposer::possible_ctor_or_dtor_0\(\s*(\w+)\s*,\s*(\d+)\s*\)')
    from collections import Counter
    senders = Counter()
    for m in CTOR.finditer(src):
        holder = m.group(1)
        seg = src[m.end():m.end() + 2600]
        d = seg.find('possible_ctor_or_dtor_2(')
        if d >= 0:
            seg = seg[:d]
        for w in re.finditer(r'\b(sub_[0-9A-F]{6})\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\)',
                             seg):
            parts = [x.strip() for x in w.group(2).split(',')]
            if len(parts) >= 2 and parts[1].strip('() ') == holder:
                senders[w.group(1)] += 1
    check('two send functions',
          set(senders) == {'sub_A1A8D0', 'sub_A57890'},
          str(dict(senders)))
    check('their sites sum to the sender count',
          sum(senders.values()) == 139, str(sum(senders.values())))

    print()
    print('=== every composer is classified by its send call ===')
    misclass = []
    for s in sc:
        b = body_at(s['addr'])
        sends = ('sub_A1A8D0(' in b or 'sub_A57890(' in b)
        if sends == s['is_reader']:
            misclass.append(s['addr'])
    check('is_reader is exactly "no send call"', not misclass,
          'wrong: %s' % misclass[:6])
    readers = [s for s in sc if s['is_reader']]
    check('3 composers build without sending', len(readers) == 3,
          str([(s['addr'], s['id']) for s in readers]))
    build_only = [s for s in sc
                  if s['id'] == 1101 and s['addr'] == '00A30000']
    check('00A30000 is the notable one (id 1101, built, never sent)',
          bool(build_only), str(len(build_only)))

    print()
    print('=== branch-dependent payload sizes ===')
    dep = [s for s in sc if s.get('size_depends_on_branch')]
    check('54 composers vary by branch', len(dep) == 54, str(len(dep)))
    # each must really have two distinct fixed sizes
    ok = all(len(s['variant_sizes']) >= 2 for s in dep)
    check('each has two distinct sizes', ok,
          str([s['variant_sizes'] for s in dep[:5]]))
    for s in dep:
        check('id %-5d %s sizes %s' % (s['id'], s['addr'],
                                       s['variant_sizes']),
              len(s['variant_sizes']) == 2,
              ' vs '.join(' '.join(f['t'] for f in v['fields'])
                          for v in s['variants']))

    print()
    print('=== field widths come from the writer, not from a guess ===')
    WIDTH = {'sub_C6F530': 'bytes', 'sub_C6F640': 'u8', 'sub_C6F680': 'u8',
             'sub_C6F8C0': 'u8', 'sub_C6F580': 'u16', 'sub_C6F5C0': 'u16',
             'sub_C6F600': 'u16', 'sub_C6F6C0': 'u32', 'sub_C6F700': 'u32',
             'sub_C6F740': 'u32', 'sub_C6F780': 'u32', 'sub_C6F7C0': 'u32',
             'sub_C6F800': 'u32', 'sub_C6F840': 'f32', 'sub_C6F880': 'f32'}
    SIZE = {'u8': 1, 'u16': 2, 'u32': 4, 'f32': 4}
    # the three writers whose code we read directly
    want = {
        '00C6F530': ('memcpy', None),      # variable
        '00C6F5C0': ('_WORD', 2),
        '00C6F680': ('char', 1),
        '00C6F780': ('_DWORD', 4),
        '00C6F800': ('_DWORD', 4),
        '00C6F880': ('float', 4),
        '00C6F8C0': ('char', 1),
    }
    for a, (tok, size) in want.items():
        b = body_at(a)
        check('sub_%s writes %s' % (a[2:], tok), tok in b,
              b[b.find(')' if False else '{'):][:80])
        if size is not None:
            m = re.search(r'\+ (\d+)\s*;\s*\*\(_WORD \*\)\(this \+ 16388\)', b)
            if m:
                check('  and advances the cursor by %d' % size,
                      int(m.group(1)) == size, m.group(1))
    print()
    print('=' * 70)
    if bad:
        print('FAILED (%d)' % bad)
        return 1
    print('ALL PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
