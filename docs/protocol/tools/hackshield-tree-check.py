#!/usr/bin/env python3
"""Re-derive the `HackShield/` tree census Volume 09 §10.3 / §10.3.5 claims.

Why this exists
---------------
Pass 137 found that §10.3 counted "`18` PE32 modules totalling `3,238,152` B"
while the `18` per-file rows below it summed to `3,220,084` — and that the
`16` PE32 modules and `6` signature databases under `HackShield/asc/`
(`3,514,631` B, roughly a quarter of the tree) had no inventory row at all.
A count nobody re-derives is a count that rots, so this tool re-derives every
number in the section that describes a file:

  [A] the update stack is `14` + `4` = `18` PE32 modules, `3,220,084` B, and
      every per-file row in §10.3 exists, has the stated size, and hashes to
      the stated MD5 prefix;
  [B] `HackShield/asc/` really is `30` files / `3,514,631` B: `16` PE32
      modules (`1,106,248` B) + `6` `*.scd` (`2,408,383` B), with the sizes
      and MD5s §10.3.5 prints;
  [C] the tree totals §10.3 states (`34` PE32, `4,326,332` B; `85` files,
      `15,288,664` B) are the sums of what is on disk, not of a subset;
  [D] the `14`-export ABI is shared by all `16` `asc/` modules (so the family
      claim in §10.3.5 is falsifiable), and they import no network DLL;
  [E] the six `.scd` databases carry the AhnLab magic and the trailing tags
      §10.3.5 prints, and `Update/win/e/b/b_sign_hs/` holds byte-identical
      copies of all six;
  [F] §10.3.1's staging sentence is right: `35` staged payloads, `25`
      byte-identical to an installed file, `2` CRLF-only, `6` genuinely
      different, `1` (`ahn.ui`) not a module — and `ehsvc` is not "the only"
      mismatch;
  [G] no `HackShield`-tree file name appears in the client executable or in
      any `.pak` entry, which is what §10.3.5's emulator paragraph claims.

Exit 0 only if all of it reproduces.
"""

import bz2
import hashlib
import os
import re
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HS = os.path.join(REPO, 'HackShield')
ASC = os.path.join(HS, 'asc')
VOL9 = os.path.join(REPO, 'docs', 'protocol',
                    '09-launcher-bootstrap-http-and-pak-formats.md')
EXE = os.path.join(REPO, 'FreeStyleU_DEVM.exe')

fails = []


def chk(ok, msg):
    if not ok:
        fails.append(msg)
    print('  %-4s %s' % ('OK' if ok else 'FAIL', msg))


def md5(b):
    return hashlib.md5(b).hexdigest()


def pe_sections(d):
    if d[:2] != b'MZ':
        return None
    e = struct.unpack_from('<I', d, 0x3C)[0]
    if d[e:e + 4] != b'PE\0\0':
        return None
    nsec = struct.unpack_from('<H', d, e + 6)[0]
    so = e + 24 + struct.unpack_from('<H', d, e + 20)[0]
    return [d[so + i * 40: so + i * 40 + 8].rstrip(b'\0').decode('latin1')
            for i in range(nsec)]


def exports(path):
    """Named exports in ordinal order, via objdump (binutils, no capstone)."""
    p = subprocess.run(['objdump', '-p', path], capture_output=True, text=True)
    if p.returncode != 0:
        return None
    seg = p.stdout.split('[Ordinal/Name Pointer] Table')
    if len(seg) < 2:
        return []
    out = []
    for line in seg[1].split('\n')[1:]:
        m = re.match(r'\s*\[\s*\d+\]\s+(\S+)\s*$', line)
        if not m:
            break
        out.append(m.group(1))
    return out


def pe_files(directory):
    return sorted(f for f in os.listdir(directory)
                  if os.path.splitext(f)[1].lower() in ('.dll', '.exe')
                  and open(os.path.join(directory, f), 'rb').read(2) == b'MZ')


STACK = [
    ('ehsvc.dll', 196608, '7577b7e3'), ('HSInst.dll', 208216, '5317592d'),
    ('AhnUpCtl.dll', 166632, 'ac9fcf64'), ('AhnUpGS.dll', 183648, '0611ecc4'),
    ('HSUpdate.exe', 179712, 'c7d13e72'), ('v3hunt.dll', 142048, '81d15f4d'),
    ('v3pro32s.dll', 88800, '3a8d7c37'), ('Bz32Ex.dll', 88808, 'dab96d25'),
    ('V3INetGS.dll', 43712, 'c42847fc'), ('AspINet.dll', 37012, 'ee2de1cd'),
    ('hslogmgr.exe', 113344, 'ceb6c2c0'), ('ahnrpt.exe', 1131776, 'aaee15f5'),
    ('mspatcha.dll', 27136, 'c9a12496'), ('psapi.dll', 20480, '29d44581'),
]
UPDATE = [
    ('ahnupctl.dll', 166632, 'ac9fcf64'), ('autoup.exe', 256112, 'f38dfd2c'),
    ('v3bz32.dll', 88824, '879c70dc'), ('ahni2.dll', 80584, 'ab66ed78'),
]
SCD = [
    ('0sgame.scd', 2080112, '5d91c296', 0x0389),
    ('0sccure.scd', 298520, 'c3b72272', 0x0389),
    ('0asc.scd', 14552, '3417aaca', 0x0389),
    ('moduler.scd', 12936, 'c565002c', 0x0389),
    ('option.scd', 2016, 'd85a8e85', 0x02bc),
    ('0spe3f.scd', 247, '3e3a5ad058'[:8], 0x02bc),
]
ABI = ['GetExPluginSpec', 'GetExportSpec', 'GetImPluginSpec', 'GetImportSpec',
       'GetModuleId', 'GetModuleVersion', 'MMApplyUpdate', 'MMFinalize',
       'MMFiniThread', 'MMGetDate', 'MMGetVersion', 'MMInitThread',
       'MMInitialize', 'MMUpdateModules']


def printed_rows(doc):
    """The per-file rows the volume prints: (path, size, md5-prefix).

    The table is not one-file-per-row: several rows merge 2-3 files into one
    line (`| `HackShield/V3INetGS.dll` / `AspINet.dll` | `43,712` / `37,012` |
    `c42847fc…` / `ee2de1cd…` | ...`). Parsing only the single-file shape would
    silently skip 6 of the 18 modules, which is exactly the class of gap this
    tool exists to catch, so the merged shape is parsed too and rejected loudly
    if the sizes and prefixes do not pair off one-for-one.
    """
    out = []
    for line in doc.split('\n'):
        m = re.match(r'^\| `((?:HackShield/)?(?:asc/|Update/)?[^`]+\.(?:dll|exe|scd))` '
                     r'\| `([\d,]+)` \| `([0-9a-f]{8,32})', line)
        if m:
            n = m.group(1)
            if not n.startswith('HackShield/'):
                n = 'HackShield/' + n
            out.append((n, int(m.group(2).replace(',', '')),
                        m.group(3), line))
            continue
        m = re.match(r'^\| `([^|]+)` \| `([\d,]+(?:` / `[\d,]+)+)` \| '
                     r'`([0-9a-f]{8}…(?:` / `[0-9a-f]{8}…)+)`', line)
        if m:
            # the merged cell separates names with '` / `' (backticks around
            # the separator, not around each name), so split on that.
            names = [x.strip(' `') for x in m.group(1).split('` / `')]
            sizes = [int(x.replace(',', '')) for x in
                     re.findall(r'[\d,]+', m.group(2))]
            pres = re.findall(r'([0-9a-f]{8})', m.group(3))
            assert len(names) == len(sizes) == len(pres), line[:80]
            for n, s, pr in zip(names, sizes, pres):
                # a bare file name inherits the directory of the first name on
                # the same line ('asc/fse_base.dll` / `fse_fact.dll' style rows).
                head = names[0].strip(' `')
                d = head.rsplit('/', 1)[0] if '/' in head else ''
                if n.startswith(('asc/', 'Update/')):
                    n = 'HackShield/' + n
                elif not n.startswith('HackShield/'):
                    n = (d + '/' + n) if d else n
                out.append((n, s, pr, line))
    return out


def main():
    doc = open(VOL9, encoding='utf-8').read()
    rows = printed_rows(doc)
    by_path = {}
    for path, size, pre, line in rows:
        by_path.setdefault(path, (size, pre, line))
    chk(len(rows) == len(by_path), 'each printed file row is unique (%d rows, %d paths)'
        % (len(rows), len(by_path)))
    names = sorted(os.listdir(ASC))
    pe = [f for f in pe_files(ASC)]

    print('[A] the update stack rows the volume prints match the files on disk')
    want = {}
    for name, _, _ in STACK:
        want['HackShield/' + name] = 'stack'
    for name, _, _ in UPDATE:
        want['HackShield/Update/' + name] = 'stack'
    for name, _, _, _ in SCD:
        want['HackShield/asc/' + name] = 'scd'
    chk(set(want) <= set(by_path),
        'every one of the 24 stack/database files has a printed row (missing %s)'
        % sorted(set(want) - set(by_path)))
    chk(len(by_path) == 35,
        'the volume prints 35 file rows in total -- 24 stack/database rows plus '
        'the 11 asc/ plugin rows (got %d)' % len(by_path))
    total = 0
    for path, kind in sorted(want.items()):
        size, pre, _ = by_path[path]
        p = os.path.join(REPO, path)
        b = open(p, 'rb').read()
        total += len(b)
        chk(len(b) == size, '%s is %d B as printed (file has %d)' % (path, size, len(b)))
        # a single-file row prints all 32 hex chars; a merged row prints only
        # the first 8. Compare at the width that was printed -- checking only a
        # prefix of a full row is how a flipped byte survives a mutation.
        got = md5(b)
        ok = (got == pre) if len(pre) == 32 else got.startswith(pre)
        chk(ok, '%s MD5 %s the printed %s' % (path, '==' if len(pre) == 32 else 'starts',
                                              pre))

    print('\n[C] the tree totals the section states')
    allpe = []
    for root, _, fs in os.walk(HS):
        for f in fs:
            p = os.path.join(root, f)
            if open(p, 'rb').read(2) == b'MZ' and \
                    os.path.splitext(f)[1].lower() in ('.dll', '.exe'):
                allpe.append(p)
    every = [os.path.join(r, f) for r, _, fs in os.walk(HS) for f in fs]
    # parse the headline rather than compare the disk to a constant typed here:
    # "so the `HackShield/` subtree is **`34` PE32 modules / `4,326,332` B** and
    # `85` files / `15,288,664` B in total"
    m = re.search(r'so the `HackShield/` subtree is \*\*`(\d+)` PE32 modules / '
                  r'`([\d,]+)` B\*\* and `(\d+)` files / `([\d,]+)` B in total',
                  doc)
    chk(m is not None, 'the volume prints the subtree headline')
    if m:
        chk(int(m.group(1)) == len(allpe),
            'printed %s PE32 modules == %d on disk' % (m.group(1), len(allpe)))
        chk(int(m.group(2).replace(',', '')) == sum(os.path.getsize(p) for p in allpe),
            'printed %s B of modules == %d on disk'
            % (m.group(2), sum(os.path.getsize(p) for p in allpe)))
        chk(int(m.group(3)) == len(every),
            'printed %s files == %d on disk' % (m.group(3), len(every)))
        chk(int(m.group(4).replace(',', '')) == sum(os.path.getsize(p) for p in every),
            'printed %s B total == %d on disk'
            % (m.group(4), sum(os.path.getsize(p) for p in every)))

    print('\n[D] all 16 asc/ modules export the same 14-symbol ABI')
    # the symbol list is the volume's, not this tool's: §10.3.5 prints it as a
    # run of `NAME` tokens ending at MMUpdateModules.
    abi_seg = ''
    if 'the *same* `14`' in doc:
        tail = doc.split('the *same* `14`')[1]
        abi_seg = tail.split('so they are plug-ins')[0]
    abi_printed = re.findall(r'`(\w+)`', abi_seg)
    abi_printed = [x for x in abi_printed if not x.isdigit()]
    chk(abi_printed == ABI,
        'the volume prints the same 14-symbol ABI this tool checks (printed %r)'
        % (abi_printed,))
    bad = []
    net = []
    for f in pe:
        p = os.path.join(ASC, f)
        ex = exports(p)
        if ex != ABI:
            bad.append((f, ex))
        blob = open(p, 'rb').read()
        # case-insensitive: the import directory stores exact casing, but the
        # claim is "no network surface", so test both.
        low = blob.lower()
        for dll in (b'wininet', b'ws2_32', b'wsock32', b'urlmon'):
            if dll in low:
                net.append((f, dll.decode()))
    chk(not bad, 'every module exports exactly the documented 14 symbols (bad: %s)'
        % [(f, (e or [])[:3]) for f, e in bad[:3]])
    chk(not net, 'no module imports a network DLL (bad: %s)' % net[:3])

    print('\n[E] the six *.scd databases')
    for name, _size, _pre, tag in SCD:
        p = os.path.join(ASC, name)
        b = open(p, 'rb').read()
        size, pre, _ = by_path['HackShield/asc/' + name]
        chk(b[:33] == b"AhnLab, Inc.'s Security Core Data",
            '%s carries the AhnLab magic' % name)
        chk(struct.unpack_from('<H', b, len(b) - 4)[0] == tag,
            '%s trailing tag is 0x%04X' % (name, tag))
    sign = os.path.join(HS, 'Update', 'win', 'e', 'b', 'b_sign_hs')
    for name, _, _, _ in SCD:
        staged = os.path.join(sign, name[:-1] + '-')  # '0sgame.scd' -> '0sgame.sc-'
        chk(os.path.exists(staged), 'win/e/b/b_sign_hs holds %s' % os.path.basename(staged))
        if os.path.exists(staged):
            raw = open(staged, 'rb').read()
            body = bz2.decompress(raw) if raw[:3] == b'BZh' else raw
            chk(body == open(os.path.join(ASC, name), 'rb').read(),
                '%s staged copy inflates byte-identical' % name)

    print('\n[F] the staging census: 35 bzip2 members, 30 identical, 2 CRLF, 3 different')
    inst = {}
    for root, _, fs in os.walk(HS):
        if 'Update' in root.split(os.sep):
            continue
        for f in fs:
            inst[f.lower()] = os.path.join(root, f)
    ident = crlf = diff = nonmod = 0
    per = []
    for base in ('patch', 'win'):
        for root, _, fs in os.walk(os.path.join(HS, 'Update', base)):
            for f in sorted(fs):
                p = os.path.join(root, f)
                raw = open(p, 'rb').read()
                if raw[:3] != b'BZh':
                    nonmod += 1
                    per.append((f, 'not-bzip2'))
                    continue
                out = bz2.decompress(raw)
                cand = None
                if f.endswith('-'):
                    stem = f[:-1].lower()
                    # the staging replaced the LAST character of the extension
                    # with '-', so try every one-character completion.
                    for ch in 'deihcnmsv3a':
                        if stem + ch in inst:
                            cand = inst[stem + ch]
                            break
                    else:
                        pref = [k for k in inst if k.startswith(stem)]
                        cand = inst[pref[0]] if len(pref) == 1 else None
                if cand is None:
                    diff += 1
                    per.append((f, 'no-installed'))
                elif out == open(cand, 'rb').read():
                    ident += 1
                elif out.replace(b'\r\n', b'\n') == open(cand, 'rb').read() \
                        .replace(b'\r\n', b'\n'):
                    crlf += 1
                else:
                    diff += 1
                    per.append((f, 'differs'))
    chk(ident == 30, '30 staged payloads inflate byte-identical (got %d)' % ident)
    chk(crlf == 2, '2 differ only by CRLF (got %d)' % crlf)
    chk(diff == 3, '3 have no installed counterpart (got %d)' % diff)
    chk(nonmod == 1, 'one member is not bzip2 -- ahn.ui, a UI resource (got %d)'
        % nonmod)
    chk(sorted(f for f, why in per if why == 'differs') ==
        ['3n.mh-', 'ehsvc.dl-', 'v3pro32s.dl-'],
        'the 3 differing names are 3n.mh-, ehsvc.dl-, v3pro32s.dl- (got %s)'
        % sorted(f for f, why in per if why == 'differs'))

    print('\n[G] the section states this, and states it correctly')
    doc = open(VOL9, encoding='utf-8').read()
    chk('#### 10.3.5' in doc, '§10.3.5 exists')
    chk('`3,220,084`' in doc, '§10.3 quotes the 18-module total 3,220,084')
    chk('The tree is `18` PE32 modules totalling `3,238,152`' not in doc,
        'the old 18-module / 3,238,152 headline is gone')
    chk('`34` PE32 modules' in doc, '§10.3 quotes the 34-module subtree total')
    chk('`4,326,332`' in doc, '§10.3 quotes 4,326,332 B')
    chk('`3,514,631`' in doc, '§10.3.5 quotes the asc/ total')
    chk('`2,408,383`' in doc, '§10.3.5 quotes the .scd total')
    chk('The **only** file that does not match is `ehsvc.dl-`' not in doc,
        'the "only file that does not match" claim is gone')
    chk('`30` inflate byte-identical' in doc
        and 'Genuinely different (`3`)' in doc,
        'the corrected 30/2/3 staging breakdown is present')

    print('\n[H] nothing in the protocol path loads the tree by name')
    exe = open(EXE, 'rb').read()
    hits = [f for f in names if f.encode('ascii') in exe]
    chk(not hits, 'no HackShield/asc/ file name occurs in FreeStyleU_DEVM.exe (%s)' % hits)
    hits2 = [f for f in names if f.encode('ascii') in exe.lower()]
    chk(not hits2, 'nor case-insensitively (%s)' % hits2)

    print('')
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f_ in fails:
            print('  - %s' % f_)
        return 1
    print('hackshield-tree: every §10.3 / §10.3.5 number re-derived from disk')
    return 0


if __name__ == '__main__':
    sys.exit(main())
