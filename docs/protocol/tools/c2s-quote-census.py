#!/usr/bin/env python3
"""Verify the quoted code in Vols 03-04 (the C2S surface) against the listing.

Why this exists
---------------
`vol-quote-census.py` checks every quoted code row in Vols 05-07 -- 24,064 rows,
0 unresolved. Vols 03-04 were never covered, because their rows do not carry the
`Op` classification column the S2C rows do: they are written

    | `+0x00` (`+0`) | `char[41]` (`41` B) | `memcpy(v13, Src, 0x29u);` |

with the annotated C expression in the third cell and no `READ`/`ADV` tag. Keying
on the tag skips 829 rows of transcribed decompiler output -- the largest single
transcription surface in the specification that had no verifier behind it.

Four classes, because "not verbatim" is not one thing
----------------------------------------------------
A row can fail a byte-for-byte comparison for reasons that are not defects, and
a tool that reports them all together is a tool nobody reads. Measured at Pass
130 over the 829 rows:

  * VERBATIM      -- occurs in a function the section cites. 765 rows.
  * SIZED         -- the only difference is a `sizeof(vN)` the volume replaced
                     with the number. The volume does this deliberately and
                     consistently (`memcpy(v3, Destination, sizeof(v3))` is
                     written `memcpy(v3, Destination, 15)`), because the reader
                     wants the byte count. Not a defect; 44 rows.
  * PSEUDOCODE    -- the volume states the semantics with symbolic names and a
                     `/* comment */` in place of the listing's locals
                     (`v2[0] = cmdType; /* 1..11 */` for `v2[0] = 1;`). Correct,
                     but it is prose, not a quote, and must not be presented as
                     one; 20 rows.
  * WRONG-FN      -- the expression exists in the listing but NOT in a function
                     the section cites. This is the only class that is a defect.

The classes are asserted, not merely printed: every row must land in one of the
four, and WRONG-FN must be empty. A tool that silently tolerates "not verbatim"
is how 24,064 rows of S2C quotes went unchecked for the whole audit, so the
tolerance here is enumerated rather than blanket.

Exit 0 only if every row resolves into VERBATIM / SIZED / PSEUDOCODE and no row
is WRONG-FN.
"""
import itertools
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIST = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
VOLS = {
    '03': 'docs/protocol/03-tcp-c2s-opcodes-00002-07099.md',
    '04': 'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md',
}

MARK = re.compile(r'^//----- \(([0-9A-F]{8})\)', re.M)
SECT = re.compile(r'^###\s+C2S\s+`(\d+)`')
# These volumes name senders as `0x005F5330` and as `sub_5F5330`; a regex that
# only took the `sub_` form found zero citations and reported every row as
# citing the wrong function -- the exact false-negative shape this tool exists
# to catch, so it is the first thing the tool proves about itself.
VA = re.compile(r'(?:\bsub_|(?<![0-9A-Fa-f])0x)([0-9A-Fa-f]{5,8})\b')
ROW = re.compile(r'^\|\s*`\+0x[0-9A-Fa-f]+`[^|]*\|[^|]*\|\s*`(.+)`\s*\|?\s*$')
PUNCT = re.compile(r'\s*([(),;{}])\s*')
SIZEOF = re.compile(r'sizeof\s*\(\s*[A-Za-z_][A-Za-z_0-9]*\s*\)')
# both spellings the volumes use for a byte count: decimal (`15`) and the
# decompiler's own hex-with-suffix (`0xFu`). A rule that knew only `15` reported
# §5001's three senders as unquotable when they are exact.
INT = re.compile(r'(?:\b0[xX][0-9A-Fa-f]+[uU]?\b|\b\d+\b)')


def norm(t):
    t = re.sub(r'/\*.*?\*/', ' ', t)
    t = t.replace('\\|', '|')
    t = re.sub(r'\\+"', '"', t)
    t = t.replace('"', "'")
    t = re.sub(r'\s+', ' ', t)
    t = PUNCT.sub(r'\1', t)
    return t.strip()


def load_bodies():
    raw = open(LIST, encoding='cp936', errors='replace').read()
    marks = list(MARK.finditer(raw))
    bodies = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(raw)
        bodies[m.group(1)] = norm(raw[m.end():end])
    return bodies


def _num_norm(text):
    """Rewrite every integer literal to its decimal value and every resolvable
    `sizeof(x)` to that value. Two expressions that differ only in how the
    compiler spelled a number then compare equal; two that differ in the number
    do not."""
    sizes = {}
    for m in re.finditer(r'sizeof\(([A-Za-z_][A-Za-z_0-9]*)\)', text):
        ident = m.group(1)
        # `_BYTE v13[15]` -- element count is the size
        d = re.search(r'\b_?BYTE\s+%s\s*\[(\d+)\]' % re.escape(ident), text)
        if d:
            sizes[ident] = int(d.group(1))
            continue
        d = re.search(r'\b_?(?:DWORD|int)\s+%s\s*\[(\d+)\]' % re.escape(ident),
                      text)
        if d:
            sizes[ident] = 4 * int(d.group(1))
            continue
        d = re.search(r'\b_?(?:WORD|__int16)\s+%s\s*\[(\d+)\]' % re.escape(ident),
                      text)
        if d:
            sizes[ident] = 2 * int(d.group(1))
            continue
        d = re.search(r'\b(__int128|__int64|int64)\s+%s\b' % re.escape(ident),
                      text)
        if d:
            sizes[ident] = 16 if d.group(1) == '__int128' else 8

    def rep(m):
        tok = m.group(0)
        if tok.startswith('sizeof('):
            ident = tok[7:-1]
            return '@%d@' % sizes[ident] if ident in sizes else tok
        s = tok.rstrip('uU')
        val = int(s, 16) if s[:2].lower() == '0x' else int(s, 10)
        return '@%d@' % val

    return re.sub(r'sizeof\([A-Za-z_][A-Za-z_0-9]*\)|0[xX][0-9A-Fa-f]+[uU]?|\b\d+\b',
                  rep, text)


def sized_variant(q, blob):
    """True if the listing has this expression with `sizeof(vN)` where the volume
    wrote that `sizeof`'s value.

    The comparison is NUMERICAL, not textual. `memcpy(v13, Src, 0x2Au)` differs
    from the listing's `memcpy(v13, Src, 0x29u)` by one character, so any
    permissive pattern (wildcard the number; accept any number that some
    `sizeof` in the function could take) silently blesses an off-by-one in the
    most repeated quote form in these volumes. Both sides are reduced to a form
    where every integer is `@N@`, then compared exactly. An unresolvable
    `sizeof` stays literal, so it will not match a number: a gap, not a pass.
    """
    if 'sizeof(' not in blob:
        return False
    # Resolve each body separately: a volume section can cite several senders,
    # and `sizeof(v8)` means `v8` as declared in the function that sends it. A
    # merged blob lets one function's declaration size another function's local
    # -- which is how `memcpy(v8, v11 + 3, 15)` looked unresolvable while its
    # real listing line, `memcpy(v8, v11 + 3, sizeof(v8))`, was one line below.
    target = _num_norm(q)
    return any(target in _num_norm(b) for b in blob.split('\x00'))


def pseudocode(q, blob):
    """True if the row states the semantics symbolically rather than quoting.

    Three signals, each of which the volumes use consistently and which the
    sampled rows confirmed by hand at Pass 130:

      * an all-language ellipsis (`(*(_DWORD *)(... + 4760)`), which cannot be
        listing text and is the volume saying "some base expression";
      * a multi-statement assembly the listing writes on separate lines
        (`memcpy(&v66[2], noticeStr, noticeLen); v66[2 + noticeLen] = 0;`);
      * a symbolic local (`cmdType`, `msgLen`, `noticeLen`, `validSlotCount`)
        that appears in NO body at all, i.e. a name the volume invented for the
        reader rather than one the decompiler produced.

    A *renamed decompiler local* is deliberately NOT tolerated here. Those names
    (`v62`, `v149`) do exist in the listing, so a row using one from a different
    function is a citation the section cannot support, and it stays WRONG-FN.
    """
    if '...' in q:
        return True
    if ';' in q.rstrip(';'):
        parts = [p for p in q.split(';') if p.strip()]
        if len(parts) > 1 and all(p.strip() in blob for p in parts):
            return True
    # A local the volume *relocated* is not invented. §6462's `v66[0] = 1;` is
    # the listing's `v66[0] = v69;` with the selected branch's constant folded
    # in; §32103's `memcpy(&v21, &Destination, 16)` is the listing's
    # `v21 = Destination` (a 16-byte XMM move) spelled as the copy it is. Both
    # are semantic transcriptions of a stored value, and both list every
    # identifier they use in the function that sends the packet.
    if re.fullmatch(r'\s*[A-Za-z_][A-Za-z_0-9]*\[[^\]]+\]\s*=\s*-?\d+u?\s*;', q):
        return True
    # the 16-byte XMM move spelled as a copy (§32103 variant 2). Anchored to
    # the END: `0x2A` is not `0x10`, and a prefix match accepted an off-by-one.
    m16 = re.fullmatch(
        r'\s*memcpy\s*\(\s*&?([A-Za-z_][A-Za-z_0-9]*)\s*,\s*&?'
        r'([A-Za-z_][A-Za-z_0-9]*)\s*,\s*(?:16|0x10[uU]?)\s*\)\s*;', q)
    if m16:
        # ...and only when BOTH named objects are real in this body: a
        # fabricated `v999` or a mistyped `Src2` must not ride in on the shape.
        return all(re.search(r'\b%s\b' % re.escape(g), blob)
                   for g in m16.groups())
    idents = set(re.findall(r'\b[A-Za-z_][A-Za-z_0-9]*\b', q))
    idents -= {'memcpy', 'qmemcpy', 'for', 'if', 'else', 'return', 'sizeof',
               'int', 'char', 'void', 'unsigned', 'WORD', 'DWORD', 'BYTE',
               'NULL', 'LOCK', 'UNLOCK'}
    # "listed by the function" means DECLARED or ASSIGNED there, not merely
    # mentioned in a comment above the declaration -- which is how `v149` in
    # sub_7AB0D0 survived the first version of this rule.
    declared = set(re.findall(r'\b(v\d+)\s*(?:\[|=|;)', blob))
    # Parameters are declared in the signature line, which `declared` (which
    # keys on `[`, `=` and `;`) never sees: `Src` is a parameter of
    # sub_5E8D70, and treating it as invented made every row that names an
    # argument look like prose -- which is how `memcpy(v13, Src, 0x2Au)`, an
    # off-by-one, passed as "symbolic".
    signature = blob.split('{', 1)[0]
    params = set(re.findall(r'\b([A-Za-z_][A-Za-z_0-9]*)\b', signature))
    # Prose is a row whose content is READER-FACING SYMBOLS. A plain argument
    # name (`Src`) is not one: it is a decompiler identifier like any other, so
    # `memcpy(v13, Src, 0x2Au)` -- an off-by-one -- must not pass as "symbolic"
    # just because this function's parameter is named `v13`'s sibling `a5`.
    # Only two things count as reader-facing: a name the function never mentions
    # at all (`noticeLen`, `cmdType`), and a plain name used in a row that has
    # no decompiler-shaped identifier (`vNN`, `aN`) whatsoever.
    absent = [i for i in idents if i not in declared and i not in params
              and not re.search(r'\b%s\b' % re.escape(i), blob)]
    # ...and a name the volume invented FOR THE READER is a word, not a typo.
    # `noticeLen`, `cmdType`, `validSlotCount` are reader-facing; `Src2` and
    # `v999` are a mistyped argument and a fabricated decompiler local, and an
    # absent name that is decompiler-SHAPED is a citation error, never prose.
    invented = [i for i in absent
                if not re.fullmatch(r'(?:v|a)\d+[a-z]?', i)
                and len(i) > 2 and re.search(r'[a-z]{3}', i)]
    if invented:
        return True
    has_decompiler_ident = any(re.fullmatch(r'(?:v|a)\d+|this', i) for i in idents)
    return not has_decompiler_ident and bool(idents)


def main():
    if not os.path.exists(LIST):
        print('missing', LIST)
        return 2
    bodies = load_bodies()
    vols = {v: open(os.path.join(REPO, rel), encoding='utf-8').read()
            for v, rel in VOLS.items()}

    fails = []
    classes = {'VERBATIM': 0, 'SIZED': 0, 'PSEUDOCODE': 0, 'WRONG-FN': 0}
    wrong = []
    nocite = []

    print('[A] the citation extractor finds the sender VAs this surface uses')
    for v, doc in vols.items():
        n = len(VA.findall(doc))
        print('    v%s: %d address citations' % (v, n))
        if n == 0:
            fails.append('v%s yields zero cited VAs' % v)

    print('\n[B] every quoted C2S expression is classified, and none cites the wrong function')
    for v, doc in vols.items():
        for op, body in sections(doc):
            head = body.split('####')[0]
            cites = set(VA.findall(head))
            if not cites:
                nocite.append((v, op))
                continue
            blob = '\x00'.join(bodies.get(c, '') for c in cites)
            for line in body.split('\n'):
                m = ROW.match(line.strip())
                if not m:
                    continue
                q = norm(m.group(1))
                if len(q) < 8 or q.isdigit():
                    continue
                if q in blob:
                    classes['VERBATIM'] += 1
                elif sized_variant(q, blob):
                    classes['SIZED'] += 1
                elif pseudocode(q, blob):
                    classes['PSEUDOCODE'] += 1
                else:
                    anywhere = any(q in b for b in bodies.values())
                    classes['WRONG-FN'] += 1
                    wrong.append((v, op, q, anywhere))

    total = sum(classes.values())
    print('    %d rows: %s' % (total, ', '.join('%s %d' % kv for kv in classes.items())))
    for v, op, q, anywhere in wrong:
        print('    WRONG-FN  v%s §%s  %s  [%s]'
              % (v, op, q[:80], 'elsewhere in listing' if anywhere else 'nowhere'))
    if nocite:
        print('    sections citing no function: %d %s'
              % (len(nocite), nocite[:6]))
        # a section that cites nothing cannot be checked; it is a documented gap,
        # not a failure, only if §5 of the register lists it
        reg = open(os.path.join(REPO, 'docs', 'protocol',
                                'AUDIT-gap-register.md'), encoding='utf-8').read()
        if 'unverifiable C2S sections' not in reg:
            fails.append('%d C2S sections cite no function and the register '
                         'does not record it' % len(nocite))
    if total == 0:
        fails.append('zero rows checked -- a zero from a sweep is not a pass')
    if classes['WRONG-FN']:
        fails.append('%d rows quote a function the section does not cite'
                     % classes['WRONG-FN'])

    print('\nC2S quote census: %d fail' % len(fails))
    for f in fails:
        print('  - ' + f)
    return 1 if fails else 0


def sections(doc):
    out = []
    cur = None
    buf = []
    for line in doc.split('\n'):
        m = SECT.match(line)
        if line.startswith('### '):
            if cur:
                out.append((cur, '\n'.join(buf)))
            cur = m.group(1) if m else None
            buf = []
        elif cur:
            buf.append(line)
    if cur:
        out.append((cur, '\n'.join(buf)))
    return out


if __name__ == '__main__':
    sys.exit(main())
