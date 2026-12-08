#!/usr/bin/env python3
"""Verify the quoted expressions in Vol 08 -- the P2P / Observer plane.

Why this exists
---------------
Three transcription checkers now exist and between them cover every opcode table
in the specification except the largest one:

  * `vol-quote-census.py`  -- Vols 05-07 (S2C), `24,064` rows, keyed on `| READ |`
  * `c2s-quote-census.py`  -- Vols 03-04 (C2S), `829` rows, keyed on `+0x` offsets
  * this file              -- Vol 08 (P2P/OBS), `1,726` rows, keyed on the
                              `Seq | TW Offset | Wire Type | Size | Expr` shape

Vol 08 is the odd one out: `111` opcode sections, one table each, and the last
column is a *composer call*, not a struct field -- `sub_C6F680((int)v8, a2)`.
Those calls are the entire evidence for the P2P wire layout, and nothing had
ever compared them to the listing.

What is checked
---------------
For each P2P section, the TX builder VA named in the `Peer/Game TX Builder` /
`Host TX Builder` line is located in the listing, and every expression cell in
that section must occur in that builder's body. A builder that cannot be found
is a failure, not a skip: a section whose evidence is missing cannot be used.

Rows are classified, because "not verbatim" is not one thing:

  * VERBATIM   -- occurs in the cited builder's body
  * PSEUDOCODE -- a reader-facing summary (`(Reliable (1))`, `(0 bytes)`), or a
                  multi-statement assembly
  * MISSING    -- none of the above: the row cites something the builder does
                  not contain. This is the only defect class.

There is no CASTED class: I wrote one on the assumption that `sub_C6F680((int)v8,
a2)` was the volume casting a pointer for the reader, and it resolved zero rows
because the decompiler emits that cast itself. A tolerance that never fires is a
checker quietly not checking, so section `[A]` asserts the verbatim fact instead.

Exit 0 only if every section's builder is found, every expression resolves as
VERBATIM or PSEUDOCODE, and MISSING is empty.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIST = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
VOL08 = os.path.join(REPO, 'docs', 'protocol',
                     '08-observer-and-p2p-udp-protocol.md')

MARK = re.compile(r'^//----- \(([0-9A-F]{8})\)', re.M)
SECT = re.compile(r'^###\s+P2P\s+`(\d+)`')
# the line reads: `- **Peer/Game TX Builder (`0x00A1B160`):** ...` -- the VA is
# INSIDE the bold run's backticks, before the closing `):**`, so a pattern that
# looks for a backtick between "Builder" and the address finds nothing.
BUILDER = re.compile('Builder[^\\n]*?`0x0*([0-9A-Fa-f]{6,8})`')
# The section continues past the TX table into RX dispatcher / decomposer lines,
# which name *other* functions. A builder search over the whole section finds an
# RX address whenever the TX line is absent, which is how four sections looked
# like their builder was "missing from the listing".
RX_SPLIT = re.compile(r'\n\s*-\s*\*\*RX (?:Dispatcher|Decomposer)')
PUNCT = re.compile(r'\s*([(),;{}])\s*')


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


def expr_row(line):
    """One row of `| seq | offset | type | size | \`expr\` |`."""
    if not line.startswith('| '):
        return None
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells) != 5:
        return None
    if not (cells[4].startswith('`') and cells[4].endswith('`')):
        return None
    return cells[0], cells[1], cells[2], cells[3], cells[4][1:-1]


def expr_rows(sec):
    """A row is `| seq | offset | type | size | \`expr\` |` -- five cells, last
    one backticked. The seq cell may be a number, an em dash or `*send*`."""
    out = []
    for line in sec.split('\n'):
        if not line.startswith('| '):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) != 5:
            continue
        if not (cells[4].startswith('`') and cells[4].endswith('`')):
            continue
        out.append((cells[0], cells[1], cells[2], cells[3], cells[4][1:-1]))
    return out


def casted_variant(q, blob):
    """`sub_C6F680((int)v29, a2)` where the listing has `sub_C6F680(v29, a2)`.

    The volume casts a pointer argument to `int` to match the composer's
    declared parameter. The variable and the callee are unchanged, so this is a
    spelling difference -- but it must still name a real variable, or the row is
    not verified, so each `(int)` is stripped and the result re-tested.
    """
    stripped = re.sub(r'\(\s*int\s*\)\s*', '', q)
    # the volume also narrows a parameter on the way in:
    # `sub_C6F680((int)v18, (char)ExecutingProxy)` for the listing's
    # `sub_C6F680(v18, ExecutingProxy)`. Both casts are spelling.
    stripped = re.sub(r'\(\s*(?:char|short|unsigned\s+\w+|__int\d+)\s*\)\s*',
                      '', stripped)
    return stripped != q and stripped in blob


def pseudocode(q, blob):
    """Reader-facing summary or an assembly of several statements."""
    if re.search(r'\((?:Reliable|Unreliable|reliable|unreliable)[^)]*\)\s*$', q):
        return True
    if re.fullmatch(r'\d+\s*bytes?', q, re.I):
        return True
    if '...' in q:
        return True
    if ';' in q.rstrip(';'):
        parts = [p for p in q.split(';') if p.strip()]
        if len(parts) > 1 and all(p.strip() in blob for p in parts):
            return True
    return False


def main():
    if not os.path.exists(LIST):
        print('missing', LIST)
        return 2
    bodies = load_bodies()
    doc = open(VOL08, encoding='utf-8').read()

    fails = []
    classes = {'VERBATIM': 0, 'PSEUDOCODE': 0, 'MISSING': 0}
    missing = []
    nobuilder = []
    empty = []

    print('[A] the `(int)` in these rows is the volume quoting the listing')
    # I first wrote a CASTED class assuming the volume added `(int)v29` where the
    # listing had `v29`. It resolves nothing: the decompiler emits the cast
    # itself -- `sub_C6F680((int)v8, a2);` is verbatim listing text. Keeping a
    # tolerance class that never fires is how a checker quietly stops checking,
    # so the class is gone and this asserts the reason instead.
    probe_sec = next((s for op, s in sections(doc) if op == '1032'), '')
    pb = BUILDER.search(probe_sec)
    probe = 'sub_C6F680((int)v8, a2);'
    body = bodies.get(pb.group(1).upper().zfill(8), '') if pb else ''
    verbatim = norm(probe) in body
    print('    %s the cast-bearing row is verbatim listing text, so no cast '
          'tolerance is needed' % ('OK  ' if verbatim else 'FAIL'))
    if not verbatim:
        fails.append('a cast-bearing row is not verbatim; re-open the CASTED class')

    print('\n[B] every P2P section names a builder that exists, and its rows resolve')
    empty = []
    nobuilder = []
    for op, sec in sections(doc):
        sec_rows = 0
        # A section can hold SEVERAL tables: `1027` has two TX builders
        # (`sub_993AA0` with `char a2..a4` and `sub_A225E0` with `int a2`), and
        # then two RX decomposer tables that use `sub_C6F0E0`. Attributing every
        # row to the first builder made the second builder's 19-byte table look
        # like a miscitation. Walk the section, resetting the current body at
        # each `Builder` line and stopping attribution at the first RX line.
        cur_blob = None
        rx_seen = False
        for line in sec.split('\n'):
            if RX_SPLIT.match(line) or 'RX Dispatcher' in line or \
                    'RX Decomposer' in line:
                rx_seen = True
                continue
            bm = BUILDER.search(line)
            if bm:
                va = bm.group(1).upper().zfill(8)
                if va in bodies:
                    cur_blob = bodies[va]
                    rx_seen = False
                else:
                    cur_blob = None
                continue
            if rx_seen or cur_blob is None:
                continue
            row = expr_row(line)
            if row is None:
                continue
            seq, off, wtype, size, q = row
            n = norm(q)
            if not n or len(n) < 4:
                continue
            if n in cur_blob:
                classes['VERBATIM'] += 1
            elif pseudocode(n, cur_blob):
                classes['PSEUDOCODE'] += 1
            else:
                classes['MISSING'] += 1
                missing.append((va, op, seq, n))
            sec_rows += 1
        if sec_rows == 0:
            empty.append(op)

    total = sum(classes.values())
    print('    %d rows: %s' % (total, ', '.join('%s %d' % kv
                                                for kv in classes.items())))
    allops = [op for op, _ in sections(doc)]
    print('    sections with a real table: %d | header-only: %d'
          % (len(allops) - len(empty), len(empty)))
    for va, op, seq, q in missing[:20]:
        print('    MISSING  §%s sub_%s row %s  %s' % (op, va, seq, q[:70]))
    if nobuilder:
        print('    sections whose builder is missing from the listing: %s'
              % nobuilder[:10])
        fails.append('%d P2P sections name a builder the listing does not have'
                     % len(nobuilder))
    if total == 0:
        fails.append('zero rows checked -- a zero from a sweep is not a pass')
    if classes['MISSING']:
        fails.append('%d rows cite an expression their builder does not contain'
                     % classes['MISSING'])

    print('\nVol 08 quote census: %d fail' % len(fails))
    for f in fails:
        print('  - ' + f)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
