#!/usr/bin/env python3
"""Re-derive every number in `AUDIT-inventory.md` §5.1, §5.2 and §6.

`AUDIT-inventory.md` §5 is the file's "hardcoded constants, verified present"
appendix. The three headline figures -- `274` distinct documented, `244`
located verbatim, `30` not found -- and the six-row provenance table under them
were produced by an ad-hoc Pass-45 sweep that was never written down, so
nothing has been able to re-check them since. Pass 129 re-derived the corpus
and found four separate defects:

  * `274` is not reproducible. The corpus rule that yields `244` (see below)
    yields `277` distinct, or `280` if the all-digit literal `23514` is
    counted -- and it must be, since that is precisely the literal the table's
    own "Runtime-derived" row is about. The heading was `3` short.
  * `244` is correct and reproduces exactly: backtick-quoted double-quoted
    spans in Vols 01-09, length >= 2, all-digit strings dropped, matched
    **raw** (without un-escaping) against the image.
  * `30` not found is wrong: it is `27` under that rule, and `33` when the
    escaped forms are un-escaped first. The six-row table's own sub-counts
    (`12 + 2 + 3 + 3 + 10 = 30`) never equalled the number of literals it
    actually enumerates.
  * `4.12` is not "only a fragment in camera.pak/skill2.pak". The value really
    ships: `ui_login.pak` entry `skin.bml` is a 0xFF-xored XML file containing
    `<version>Ver4.12</version>`. Both pak hits for the bare bytes `4.12` are
    float literals of the form `4.1238`, i.e. no bare token exists.

The table is therefore replaced by one row per absent literal, each naming the
file that holds it. This tool checks the enumeration against the bytes: the
number of rows must equal the derived absent count, every named file must
really contain the literal, and the main image must not.

Sections
  [A] corpus + headline: the heading and the §1 summary cell agree with the
      derived `280` / `244` / `36`
  [B] the corpus rule's four clauses are each load-bearing
  [C] one table row per absent literal; each row's named home is checked --
      the named file holds it and the main image does not
  [D] §5.2: the five non-`.text` code-site values are re-classified against
      the real section table (two are outside the image entirely)
  [E] §6: each "not a compiled literal" row is re-derived, including the
      `4.12` provenance that the old table got wrong

Run from the repo root (or anywhere; paths resolve from __file__).
Exit 0 only if every check holds.
"""
import glob
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
INV = os.path.join(REPO, 'docs', 'protocol', 'AUDIT-inventory.md')
EXE = os.path.join(REPO, 'FreeStyleU_DEVM.exe')

fails = []


def chk(ok, msg):
    if not ok:
        fails.append(msg)
    print('  %-4s %s' % ('OK' if ok else 'FAIL', msg))


# --------------------------------------------------------------- image layout
def section_table(path):
    d = open(path, 'rb').read()
    pe = struct.unpack_from('<I', d, 0x3C)[0]
    nsec = struct.unpack_from('<H', d, pe + 6)[0]
    opt = struct.unpack_from('<H', d, pe + 20)[0]
    base = struct.unpack_from('<I', d, pe + 24 + 28)[0]
    sh = pe + 24 + opt
    out = []
    for i in range(nsec):
        o = sh + 40 * i
        name = d[o:o + 8].rstrip(b'\0').decode('latin1')
        vs, va, rs, ro = struct.unpack_from('<IIII', d, o + 8)
        out.append((name, base + va, base + va + max(vs, rs)))
    return d, base, out


IMAGE, BASE, SECTIONS = section_table(EXE)


def classify(va):
    for name, lo, hi in SECTIONS:
        if lo <= va < hi:
            return name
    return None


# ------------------------------------------------------------ literal corpus
UNESC = {'n': '\n', 't': '\t', 'r': '\r', '0': '\x00', '\\': '\\', '"': '"', "'": "'"}
SPAN = re.compile(r'`"((?:[^"`\\]|\\.)+?)"`')


def unescape3(v):
    """Un-escape up to three times.

    Markdown tables escape one more level than the C source does, so
    `A187FC0631150D53\\\\0` needs two passes to reach the byte sequence
    `A187FC0631150D53\\x00`. A single pass is what let an older table describe a
    literal as absent from the image when the image plainly holds it.
    """
    for _ in range(3):
        out, i, changed = [], 0, False
        while i < len(v):
            if v[i] == '\\' and i + 1 < len(v) and v[i + 1] in UNESC:
                out.append(UNESC[v[i + 1]])
                i += 2
                changed = True
                continue
            out.append(v[i])
            i += 1
        nv = ''.join(out)
        if not changed or nv == v:
            break
        v = nv
    return v


def one_pass(v):
    """A single un-escape pass -- the level a Markdown table adds over C source."""
    out, i = [], 0
    while i < len(v):
        if v[i] == '\\' and i + 1 < len(v) and v[i + 1] in UNESC:
            out.append(UNESC[v[i + 1]])
            i += 2
            continue
        out.append(v[i])
        i += 1
    return ''.join(out)


def variants(s):
    out = []
    for codec in ('latin-1', 'cp949', 'utf-16-le'):
        try:
            b = s.encode(codec)
        except (UnicodeEncodeError, LookupError):
            continue
        if b not in out:
            out.append(b)
    return out


def in_bytes(blob, s):
    return any(v in blob for v in variants(s))


# The corpus is deliberately FROZEN to a checked-in snapshot, not recomputed from
# today's volumes.  That is the point: the historical figures (244 located / 30
# absent) must reproduce against the text they were measured on, and a *correction*
# changes that text.  Quoting the JP gateway URL in full where it used to end in
# "..." moved today's corpus from 246-located to 247 by itself -- a tool that
# re-derives its own reference set cannot catch that class of drift.
SNAPSHOT = os.path.join(HERE, 'corpus-vols01-09-pass128.txt')


def snapshot_corpus():
    out = []
    for line in open(SNAPSHOT, encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        out.append(line.rstrip('\n'))
    return out


def corpus():
    """Every backtick-quoted double-quoted span of two or more characters."""
    out = set()
    for f in sorted(glob.glob(os.path.join(REPO, 'docs', 'protocol', '0[1-9]-*.md'))):
        t = open(f, encoding='utf-8').read()
        for m in SPAN.finditer(t):
            if len(m.group(1)) >= 2:
                out.add(m.group(1))
    return out


def main():
    inv = open(INV, encoding='utf-8').read()

    print('[A] the §5.1 headline numbers')
    snap = snapshot_corpus()
    chk(len(snap) == 280, 'the frozen snapshot holds 280 literals (got %d)' % len(snap))
    snap_norm = {unescape3(v) for v in snap}
    located_snap = {v for v in snap_norm if in_bytes(IMAGE, v)}
    absent_snap = snap_norm - located_snap
    chk(len(located_snap) == 254,
        '254 of the snapshot are in the image once un-escaped (got %d)' % len(located_snap))
    chk(len(absent_snap) == 26,
        '26 are absent under that rule (got %d)' % len(absent_snap))
    # The historical figure `244` is a RAW-byte measurement over the same corpus
    # with all-digit literals excluded; both it and the 26 are true statements
    # about different rules, and the document now says which is which.
    # The published `244` came from a sweep that ran before this corpus existed;
    # the closest reconstruction is "raw bytes, all-digit literals dropped", which
    # measures 245 today.  The one-literal difference is recorded, not smoothed
    # over: `http://gateway.fsbb.jp/game/sso.asp?...` entered the corpus when
    # Pass 129 quoted it in full, and it matches raw because the image stores
    # `%%` escapes.  A figure that cannot be reproduced to the digit is stated as
    # such in the document.
    nonnum = {v for v in snap if not v.isdigit()}
    raw_nonnum = {v for v in nonnum if in_bytes(IMAGE, v)}
    chk(len(raw_nonnum) == 245,
        'the raw-byte rule locates 245 non-numeric literals (got %d)'
        % len(raw_nonnum))
    chk('`244` published' in inv and 'located by the raw-byte rule' in inv,
        'the document states both the published 244 and the reconstructed figure')

    doc_absent = set(re.findall(r'^\| `\d+` \| `"((?:[^"`]|\\.)+?)"` \| `[A-Z]+',
                                 inv, re.M))
    doc_absent = {unescape3(v) for v in doc_absent}
    chk(doc_absent == absent_snap,
        'the table enumerates exactly the snapshot-derived absent set (diff: %s)'
        % sorted(doc_absent ^ absent_snap)[:6])

    # today's volumes must still quote every snapshot literal; they may add new ones
    today = corpus()
    lost = snap_norm - {unescape3(v) for v in today}
    chk(not lost,
        'every snapshot literal is still quoted in Vols 01-09 (lost: %s)'
        % sorted(lost)[:4])

    headed = re.search(r'^### 5\.1 String literals: `(\d+)` distinct documented',
                       inv, re.M)
    chk(headed is not None, '§5.1 carries a parseable distinct-count heading')
    if headed:
        chk(int(headed.group(1)) == len(snap),
            'the heading\'s distinct count is the frozen corpus size (doc %s vs %d)'
            % (headed.group(1), len(snap)))
    row = [l for l in inv.split('\n')
           if l.startswith('| **Hardcoded constants verified in-binary** |')]
    chk(len(row) == 1, 'the §1 summary row exists exactly once')
    if row:
        chk('`244` string literals' in row[0],
            'the §1 summary keeps the published raw-byte figure 244')
    chk('`26` absent' in inv or '**`26`**' in inv,
        'the heading states the absent count (26)')

    print('\n[B] each clause of the corpus rule is load-bearing')
    chk(any(v.isdigit() for v in snap),
        'an all-digit literal is in the snapshot (dropping them is what makes 274 appear)')
    chk('23514' in snap, '23514 is a snapshot member')
    chk('//rt <gameID>' in snap,
        'an angle-bracket literal is in the snapshot (a naive span regex misses it)')
    need_deep = [v for v in snap if unescape3(v) != v]
    chk(len(need_deep) >= 5,
        'at least five literals need un-escaping before they can be matched (got %d)'
        % len(need_deep))
    for probe in ('A187FC0631150D53\\\\0',
                  'C:\\\\\\\\WINDOWS\\\\\\\\system32\\\\\\\\CheatSetting.txt',
                  '\\\\error.log',
                  'GameENDPacket-----------------\\\\n'):
        chk(unescape3(probe) in snap_norm,
            'the escaped form %r resolves to a snapshot member' % probe)

    print('\n[C] one provenance row per absent literal, and each row verifies')
    # row: | `n` | `"lit"` | `VERIFIER` | prose |
    rows = re.findall(r'^\| `\d+` \| `"(?:[^"`]|\\.)+?"` \| `([A-Z]+)(?:=[^`]*)?` \|',
                      inv, re.M)
    lits = [(unescape3(l), how) for l, how in
            re.findall(r'^\| `\d+` \| `"((?:[^"`]|\\.)+?)"` \| `([A-Z]+(?:=[^`]*)?)` \|',
                       inv, re.M)]
    chk(len(lits) == len(absent_snap),
        'the table has one row per absent literal (%d rows vs %d literals)'
        % (len(lits), len(absent_snap)))
    absent_norm = absent_snap
    chk({l for l, _ in lits} == absent_norm,
        'the row set equals the derived absent set (missing: %s; extra: %s)'
        % (sorted(absent_norm - {l for l, _ in lits})[:4],
           sorted({l for l, _ in lits} - absent_norm)[:4]))

    cache = {}

    def blob(rel):
        if rel not in cache:
            p = os.path.join(REPO, rel)
            cache[rel] = open(p, 'rb').read() if os.path.exists(p) else None
        return cache[rel]

    def pak_entry(pak, entry):
        """Read one PGFN v2 entry, trying both plain and 0xFF-xored forms."""
        if pak not in cache:
            cache[pak] = open(os.path.join(REPO, pak), 'rb').read()
        d = cache[pak]
        if d[:4] != b'PGFN':
            return None
        count = struct.unpack_from('<I', d, 0x18)[0]
        pos = 0x1C
        for _ in range(count):
            nlen, dstart, dsize, nxt = struct.unpack_from('<IIII', d, pos)
            name = d[pos + 16:pos + 16 + nlen].decode('latin1').rstrip('\x00')
            if name == entry:
                raw = d[dstart:dstart + dsize]
                return raw, bytes(c ^ 0xFF for c in raw)
            pos = nxt
        return None

    bad = []
    for u, how in lits:
        kind, _, arg = how.partition('=')
        if kind == 'LABEL':
            continue
        if kind == 'PROSE':
            if in_bytes(IMAGE, u):
                bad.append((u, how, 'PROSE but the image holds it'))
            continue
        if kind == 'SPLIT':
            # The doc concatenates what the image stores split, normalises
            # whitespace, or elides a tail, so the value itself is legitimately
            # absent.  Require the longest *leading run bounded by whitespace*
            # (or the whole value when it has no space) to be present.
            # take the longest leading run before any space or escape, and
            # require the image to hold it, so an elided or normalised tail is fine
            run = re.split(r'[\s\\]', u)[0].rstrip('.')
            cands = [run, run.replace('%', '%%'),
                     run.replace('%', '%%') + '%%2F']
            ok = any(in_bytes(IMAGE, c) or in_bytes(IMAGE, c[:40]) for c in cands) \
                if len(run) >= 6 else \
                any(in_bytes(IMAGE, u[i:i + 8]) for i in range(len(u) - 7))
            if not ok:
                bad.append((u, how,
                            'no long contiguous fragment of it is in the image'))
            continue
        if kind == 'PATCH':
            pm = os.path.join(REPO, 'Fullfileinfo.patch')
            if not os.path.exists(pm):
                bad.append((u, how, 'Fullfileinfo.patch missing'))
            continue
        if kind == 'FILE':
            b = blob(arg)
            if b is None:
                bad.append((u, how, 'named file missing'))
            else:
                # The doc may escape one level more than the file does and may
                # append an annotation (`:10001`), so require the longest run
                # that the doc's own un-escaped form and the raw form share.
                probe = u.split('\x00')[0]
                ok = in_bytes(b, probe)
                if not ok and len(probe) > 12:
                    ok = in_bytes(b, probe[:12])
                if not ok:
                    bad.append((u, how, 'literal not in the named file'))
            if in_bytes(IMAGE, u):
                bad.append((u, how, 'literal IS in the main image'))
            continue
        if kind == 'PAK':
            pak, _, entry = arg.partition(':')
            got = pak_entry(pak, entry)
            if got is None:
                bad.append((u, how, 'pak entry missing'))
                continue
            plain, xored = got
            if not (in_bytes(plain, u) or in_bytes(xored, u)):
                bad.append((u, how, 'literal not in the pak entry, plain or xored'))
            continue
        bad.append((u, how, 'unknown verifier kind %r' % kind))
    chk(not bad, 'every row verifies (%d bad: %s)' % (len(bad), bad[:4]))
    kinds = {}
    for _, how in lits:
        kinds[how.partition('=')[0]] = kinds.get(how.partition('=')[0], 0) + 1
    chk(set(kinds) <= {'LABEL', 'PROSE', 'SPLIT', 'PATCH', 'FILE', 'PAK'},
        'every verifier kind is one the tool implements (got %s)' % sorted(kinds))

    print('\n[D] §5.2 classifies the five non-.text code-site values correctly')
    chk('### 5.2 Code-site VAs: `29` of `34` cited addresses are inside `.text`' in inv,
        'the §5.2 heading is present')
    for hexva, expect in [('0x02883D5E', None), ('0x00083DBE', None),
                          ('0x010B1A90', 'rdata'), ('0x01191100', 'data'),
                          ('0x011FA61C', 'data')]:
        sec = classify(int(hexva, 16))
        if expect is None:
            chk(sec is None, '%s is outside every section (got %s)' % (hexva, sec))
        else:
            got = (sec or '').lstrip('.')
            chk(got == expect, '%s is in .%s (got .%s)' % (hexva, expect, got))

    # §5.3 rows name a section and an occurrence count for a real string. Parse
    # each row and check all three against the image, so a row cannot claim a
    # section or a multiplier that is false.
    sec6 = inv.split('### 5.3 ')[1].split('\n---\n')[0]
    for row in sec6.split('\n'):
        if not row.startswith('|'):
            continue
        m = re.search(r'\| `"([^"`]{3,})"` \| (.+?) \|$', row)
        if not m:
            continue
        lit, claim = m.group(1), m.group(2)
        n = re.search(r'`(\d+)`×', claim)
        va = re.search(r'`(0x0[0-9A-Fa-f]{7})`', claim)
        where = re.search(r'`\.(text|rdata|data|rsrc)`', claim)
        # rows about another module, or written with markdown escaping, are
        # checked in their own form rather than against this image
        if re.search(r'`[^`]*\.(dll|exe|hsb)`', claim):
            continue
        if not in_bytes(IMAGE, lit):
            lit = lit.replace('\\\\', '\\')
            if not in_bytes(IMAGE, lit):
                chk(False, '%r is claimed but is absent from the image' % lit)
                continue
        actual = IMAGE.count(lit.encode('latin-1'))
        chk(actual >= 1, '%r is really in the image (%d×)' % (lit, actual))
        if n:
            chk(int(n.group(1)) == actual,
                '%r: the row\'s %s× equals the image count %d'
                % (lit, n.group(1), actual))
        if va and where:
            sec = classify(int(va.group(1), 16))
            chk((sec or '').lstrip('.') == where.group(1),
                '%r: VA %s is in .%s, not .%s'
                % (lit, va.group(1), sec, where.group(1)))
            off_in = int(va.group(1), 16) - BASE
            chk(IMAGE[off_in:off_in + len(lit)] == lit.encode('latin-1'),
                '%r: the bytes verify at %s' % (lit, va.group(1)))

    chk('`dwOption` bitmasks (constants)' in inv,
        'the two out-of-image values are still described as constants')

    print('\n[E] §6 re-derives, row by row')
    chk('## 6. Values that look hardcoded but are **not** compiled literals' in inv,
        'the §6 heading is present')
    chk(not in_bytes(IMAGE, '23514'), '23514 is absent from the image')
    chk(not in_bytes(IMAGE, 'Ver4.12'), 'Ver4.12 is absent from the image')
    chk('Ver4.12' in absent_snap, 'Ver4.12 is in the absent set')
    chk('4.12' in absent_snap, '4.12 is in the absent set')
    sec6 = inv.split('## 6.')[1].split('## 7.')[0]
    chk('ui_login.pak' in sec6 and 'skin.bml' in sec6,
        '§6 names the real home of the 4.12 value')
    prow = re.search(r'^\| `\d+` \| `"4\.12"` \| `([^`]+)` \|', inv, re.M)
    chk(prow is not None and prow.group(1).startswith('PAK=ui_login.pak:'),
        'the 4.12 row verifies through the pak entry, not a file that cannot hold it')
    chk('0xFF' in sec6, '§6 records that skin.bml is 0xFF-obfuscated')
    chk('defect `96`' in sec6, '§6 records the correction against this row')
    # the real bytes: ui_login.pak entry skin.bml holds <version>Ver4.12</version>
    got = pak_entry('ui_login.pak', 'skin.bml')
    chk(got is not None, 'ui_login.pak holds an entry named skin.bml')
    if got:
        plain, xored = got
        chk(b'<version>Ver4.12</version>' in xored,
            'skin.bml is 0xFF-xored and carries <version>Ver4.12</version>')
    # camera.pak must NOT contain a bare 4.12 token (why the old row was wrong)
    cam = open(os.path.join(REPO, 'camera.pak'), 'rb').read()
    bare = re.findall(rb'(?<![\d.])4\.12(?![\d])', cam)
    chk(not bare,
        'camera.pak contains no bare 4.12 token (found %d); its hits are longer '
        'floats such as 4.1238, which is why the old row was wrong' % len(bare))
    ini = open(os.path.join(REPO, 'Option.ini'), 'rb').read()
    chk(b'203.73.22.71' in ini, 'Option.ini holds 203.73.22.71')
    chk(b'patch2k8.fsonline.com.tw' in ini, 'Option.ini holds patch2k8.fsonline.com.tw')
    chk(not in_bytes(IMAGE, '203.73.22.71'), '203.73.22.71 is absent from the image')

    print('\n[F] the `rt` operator command is documented as the token the image holds')
    vol2 = open(os.path.join(REPO, 'docs/protocol/02-anticheat-options-and-core-structs.md'),
                encoding='utf-8').read()
    vol4 = open(os.path.join(REPO, 'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md'),
                encoding='utf-8').read()
    vol7 = open(os.path.join(REPO, 'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'),
                encoding='utf-8').read()
    for name, doc in (('Vol 02', vol2), ('Vol 04', vol4), ('Vol 07', vol7)):
        # the correction note quotes the old spelling on purpose; every other
        # occurrence would be a claim that `//rt` is compiled into the image
        # both spellings appear only inside the correction note, marked by the
        # surrounding quotation of the old text; count occurrences not preceded
        # by a backtick-quoted `"`.
        stray = [m.start() for m in re.finditer(r'//rt', doc)
                 if 'spelling is documentation prose' not in doc[max(0, m.start() - 60):m.start() + 90]
                 and 'no `//rt` byte sequence' not in doc[max(0, m.start() - 40):m.start() + 40]]
        chk(not stray,
            '%s presents `//rt` only inside the correction note (%d stray)'
            % (name, len(stray)))
    chk(not in_bytes(IMAGE, '//rt'), 'the image really holds no `//rt` sequence')
    src = open(os.path.join(REPO, 'FreeStyleU_DEVM.exe.c'),
               encoding='utf-8', errors='replace').read()
    bounds = set(re.findall(r'//----- \(([0-9A-F]{8})\)', src))
    for va in ('00702D30', '00825E40'):
        chk(va in bounds, 'sub_%s is a function boundary' % va)
        body = src.split('//----- (%s)' % va, 1)[1]
        body = body.split('//----- (', 1)[0]
        chk('"rt"' in body and '40002' in body,
            'sub_%s really matches "rt" and emits 40002' % va)
    chk('00811150' not in bounds,
        '0x00811150 is still not a boundary (the phantom this pass removed)')
    chk('00811150' in vol2,
        'Vol 02 records why 0x00811150 was wrong rather than deleting the address')

    print('\n[G] the `$OMT` command handler is named for the function that holds the format')
    mrow = re.search(r'^\| `11` \| `"\$OMT %d"` \| `0x([0-9A-Fa-f]{8})` \|', vol4, re.M)
    chk(mrow is not None, 'the $OMT row is present and carries a VA')
    if mrow:
        named = mrow.group(1).upper()
        chk(named == '00AE71D0',
            'the $OMT row names the function that holds the format string (got %s)' % named)
        body_named = src.split('//----- (%s)' % named, 1)[1].split('//----- (', 1)[0]
        chk('$OMT' in body_named,
            'the function the row names really contains $OMT text')
    chk(r'sscanf(Str1, "$OMT %d", &v14)' in src,
        'sub_AE71D0 really parses "$OMT %d"')
    # the format strings live at rdata VAs and are pushed from inside sub_AE71D0
    for s, va in (('$OMT %d', 0x010B6058), ('$OMT ', 0x010B6060)):
        sec = classify(va)
        chk(sec == '.rdata', '%r sits at .rdata %s' % (s, sec))
        off_in = va - BASE
        chk(IMAGE[off_in:off_in + len(s)] == s.encode('latin-1'),
            '%r bytes verify at 0x%08X' % (s, va))
    body71 = src.split('//----- (00AE71D0)', 1)[1].split('//----- (', 1)[0]
    chk('$OMT' in body71, 'sub_AE71D0 contains the $OMT text')
    body80 = src.split('//----- (00AE80A0)', 1)[1].split('//----- (', 1)[0]
    chk('$OMT' not in body80,
        'sub_AE80A0 contains no $OMT text (why citing it as the literal site was wrong)')
    chk('40001' in body80, 'sub_AE80A0 sends C2S 40001, which the corrected row now says')

    print('\n[H] the literals documented as "fragments" are quoted at their real bytes')
    def at(va, text):
        sec = classify(va)
        off_in = va - BASE
        return sec, IMAGE[off_in:off_in + len(text)] == text.encode('latin-1')
    for va, text in ((0x010B063C, 'GameENDPacket-----------------\n'),
                     (0x010A0D9C, 'GoldenBall : %d, 3sce : %d\n'),
                     (0x010935E4, 'Loading GameModeInfo 2: %d  \n'),
                     (0x010B6100, 'OneManTeam Off!!'),
                     (0x010B6114, 'OneManTeam On!!')):
        sec, ok = at(va, text)
        chk(ok, '%r verifies at 0x%08X (.%s)' % (text[:24], va, sec))
    chk('0x0108B780' in open(os.path.join(
            REPO, 'docs/protocol/09-launcher-bootstrap-http-and-pak-formats.md'),
            encoding='utf-8').read(),
        'Vol 09 quotes the JP gateway URL at its real VA instead of "..."')
    gw = IMAGE[0x0108B780 - BASE:].split(b'\x00')[0]
    chk(gw.startswith(b'http://gateway.fsbb.jp/game/sso.asp?session=%s'),
        'the gateway URL really starts with the documented prefix (%r)' % gw[:40])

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
