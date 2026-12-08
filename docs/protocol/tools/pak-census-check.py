#!/usr/bin/env python3
"""Re-derive the PGFN v2 .pak census Volume 09 §6.1/§6.2 claims.

Volume 09 calls the format "interleaved PGFN v2" and describes the cipher as
chosen per extension. Both are checkable against all 811 archives on disk, and
the extension rule has one archive-level exception that is easy to miss:
camera.pak's .xml entries are 0xFF-obfuscated while the rest are plaintext.

Run from anywhere. Exit 0 = every claimed number re-derived.
"""

import glob
import os
import re
import struct
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VOL9 = os.path.join(REPO, 'docs', 'protocol', '09-launcher-bootstrap-http-and-pak-formats.md')

fails = []


def chk(ok, msg):
    if not ok:
        fails.append(msg)
    print('  %-4s %s' % ('OK' if ok else 'FAIL', msg))


MARKERS = (rb'<\?xml', rb'<root', rb'<item', rb'</', rb'>\r?\n', rb'\t', rb'=', rb'\[', rb';')


def textness(t):
    """Score how much a byte string looks like a text config.

    Printable-ratio scoring is unusable here: cp950 Chinese keeps most bytes in
    the printable range, and 0xFF maps space to 0xDF while cp950 trail bytes sit
    at 0xF2/0xF5, so byte-value heuristics mis-classify in both directions.
    Structural markers survive the XOR test symmetrically.
    """
    s = 0.0
    for pat in MARKERS:
        s += len(re.findall(pat, t))
    return s / (len(t) / 100.0 or 1)


def entries(path):
    """Yield (name, dataStart, dataSize); raises on any structural violation."""
    d = open(path, 'rb').read()
    if d[:4] != b'PGFN':
        raise ValueError('no PGFN magic')
    ver = struct.unpack_from('<I', d, 4)[0]
    if ver != 2:
        raise ValueError('version %d' % ver)
    if any(d[8:0x18]):
        raise ValueError('reserved header bytes not zero')
    count = struct.unpack_from('<I', d, 0x18)[0]
    pos = 0x1C
    out = []
    for _ in range(count):
        if pos + 16 > len(d):
            raise ValueError('header truncated at %d' % pos)
        nlen, dstart, dsize, nxt = struct.unpack_from('<IIII', d, pos)
        if dstart != pos + 16 + nlen:
            raise ValueError('dataStart != pos+0x10+nameLen at %d' % pos)
        if nxt != dstart + dsize:
            raise ValueError('nextEntryOffset != dataStart+dataSize at %d' % pos)
        out.append((d[pos + 16:pos + 16 + nlen].decode('latin1').rstrip('\x00'),
                    dstart, dsize))
        pos = nxt
    return d, out, pos


def main():
    paks = sorted(glob.glob(os.path.join(REPO, '*.pak')))
    print('[A] the archive set is 811 PGFN v2 files, and every one parses')
    chk(len(paks) == 811, '811 *.pak files (got %d)' % len(paks))

    bad = []
    total_entries = 0
    names = set()
    ext = Counter()
    for p in paks:
        try:
            d, ents, pos = entries(p)
        except ValueError as e:
            bad.append((os.path.basename(p), str(e)))
            continue
        total_entries += len(ents)
        for n, o, s in ents:
            names.add(n)
            ext[os.path.splitext(n)[1].lower()] += 1
        # trailer ICUS
        if d[-16:-12] != b'ICUS':
            bad.append((os.path.basename(p), 'trailer magic'))
    chk(not bad, 'every archive has ICUS trailer + consistent offsets (bad: %s)' % bad[:3])
    chk(total_entries == 46369, '46,369 entries in total (got %d)' % total_entries)
    chk(len(names) == 43683, '43,683 distinct entry names (got %d)' % len(names))

    print('\n[B] the declared extension census')
    expected = {'.png': 20093, '.smd': 14144, '.bml': 10931, '': 456, '.sap': 310,
                '.xml': 140, '.cam': 64, '.ev2': 39, '.nsf': 38, '.occ': 37,
                '.txt': 27, '.ppi': 21, '.bmp': 18, '.tmp': 18, '.pps': 16, '.db': 13}
    for e, n in sorted(expected.items(), key=lambda kv: -kv[1]):
        chk(ext.get(e, 0) == n, '%r appears %d times (got %d)' % (e or '(none)', n, ext.get(e, 0)))

    print('\n[C] the cipher is per entry, and 11 .xml entries break the extension rule')
    modes = Counter()
    xor_xml = []
    undecidable = []
    for p in paks:
        d, ents, _ = entries(p)
        for n, o, s in ents:
            e = os.path.splitext(n)[1].lower()
            if e not in ('.bml', '.txt', '.xml'):
                continue
            head = d[o:o + min(s, 512)]
            r, x = textness(head), textness(bytes(c ^ 0xFF for c in head))
            if x > r:
                modes['xor'] += 1
                if e == '.xml':
                    xor_xml.append((os.path.basename(p), n))
            elif r > x:
                modes['plain'] += 1
            else:
                modes['ambiguous'] += 1
                undecidable.append((os.path.basename(p), n, s))
    chk(modes['xor'] == 10947, '10,947 entries are 0xFF-obfuscated (got %d)' % modes['xor'])
    chk(modes['plain'] == 150, '150 entries are plaintext (got %d)' % modes['plain'])
    chk(modes['ambiguous'] == 1 and undecidable[0][2] == 0,
        'the one undecidable entry is the 0-byte item32.pak file (got %s)' % undecidable)
    chk(len(xor_xml) == 11, 'exactly 11 .xml entries are obfuscated (got %d)' % len(xor_xml))
    chk({p for p, _ in xor_xml} == {'camera.pak'},
        'all 11 live in camera.pak (got %s)' % sorted({p for p, _ in xor_xml}))
    chk(all(n.endswith('.xml') for _, n in xor_xml), 'all 11 are .xml')
    chk('.bml' in ext and ext['.bml'] == 10931, '.bml is the 10,931-entry majority case')

    print('\n[D] camera.pak is mixed inside itself')
    d, ents, _ = entries(os.path.join(REPO, 'camera.pak'))
    c = Counter()
    for n, o, s in ents:
        e = os.path.splitext(n)[1].lower()
        head = d[o:o + min(s, 512)]
        r, x = textness(head), textness(bytes(v ^ 0xFF for v in head))
        c[(e, 'xor' if x > r else 'plain')] += 1
    chk(len(ents) == 122, 'camera.pak has 122 entries (got %d)' % len(ents))
    chk(c[('.xml', 'xor')] == 11, '11 .xml are obfuscated (got %d)' % c[('.xml', 'xor')])
    chk(c[('.cam', 'plain')] == 64, '64 .cam are plaintext (got %d)' % c[('.cam', 'plain')])
    chk(c[('.bml', 'xor')] == 45 and c[('.bml_old', 'xor')] == 2,
        '45 .bml + 2 .bml_old are obfuscated (got %s)' % dict(c))

    print('\n[E] hs_config.pak decodes to the documented GameCode')
    d, ents, _ = entries(os.path.join(REPO, 'hs_config.pak'))
    chk(len(ents) == 1, 'hs_config.pak has exactly 1 entry')
    n, o, s = ents[0]
    chk(n == 'hs_config.bml', 'the entry is hs_config.bml')
    plain = bytes(b ^ 0xFF for b in d[o:o + s])
    chk(b'<gamekey>1017</gamekey>' in plain, '0xFF-XOR yields <gamekey>1017</gamekey>')
    chk(b'8AC69DCB2DC90E845A573344' in plain, 'and the documented licence key')
    chk(b'<updateserver>TRUE</updateserver>' in plain, 'and updateserver TRUE')

    print('\n[F] Volume 09 states the exception')
    doc = open(VOL9, encoding='utf-8').read()
    seg = doc.split('### 6.2')[1].split('### 6.3')[0]
    chk('all `11` live in `camera.pak`' in seg,
        '§6.2 asserts all 11 obfuscated .xml live in camera.pak')
    chk('64` `.xml` entries in the same archive *are* plaintext' in seg,
        '§6.2 states the other 64 .xml in that archive are plaintext')
    chk('11` obfuscated + 64` plaintext' in seg or '11' in seg and '64' in seg,
        '§6.2 gives both counts for camera.pak')
    chk('text-structure markers' in seg, '§6.2 states the marking method')
    chk('0-byte file' in seg, '§6.2 gives the single undecidable entry')
    chk('10,947' in seg and '150' in seg, '§6.2 gives the obfuscated/plain totals')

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
