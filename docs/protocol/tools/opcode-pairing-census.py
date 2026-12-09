#!/usr/bin/env python3
"""Are the volumes' opcode sections, ranges, and `Paired Counterpart` lines consistent?

Vols `03`-`07` document `939` distinct wire opcodes in `940` sections, and `668`
of those sections carry a line saying which opcode on the *other* plane they
answer or request. Every checker in this directory reads the **body** of a
section: its offset rows, its quoted decompiler lines, its slot citations. None
of them reads the sections as a set, so none of them can see:

  * a volume documenting an opcode outside the range its own title declares
  * two volumes documenting the same opcode
  * a `Paired … Counterpart` line pointing at a section that does not exist
  * a volume's "Opcodes in this Volume" header drifting from its contents

The `6030` case is why this matters. Vol `06` is titled `6300`-`7999` and carries
a full `### S2C 6030` section, which is outside that range and already documented
in Vol `05`. It is *deliberate* -- the section says so, in a note that survives
three passes -- but until now nothing distinguished a deliberate duplicate from
an accident, and nothing would notice the second one appearing.

  [A] each volume's `Opcodes in this Volume: N` equals the number of DISTINCT
      in-range opcodes it documents, and the five values sum to the `939`
      distinct opcodes across the corpus. This is why the headers can all be
      right while one volume carries an extra section: the count is of opcodes,
      not of `###` headings.
  [B] every `Paired … Counterpart` line parses, names a section that exists, and
      crosses planes. `668` lines, `0` dangling.
  [C] every section falls inside its volume's declared range, with exactly one
      documented exception, and that exception's explanation must still be in
      the volume -- if someone deletes the note, this fails rather than
      silently accepting the duplicate.
  [D] no opcode is documented twice on the same plane, except the one explained
      cross-volume duplicate: `940` sections, `939` distinct opcodes.
  [E] Vol `05`'s non-wire `Internal Event 5` section exists and is excluded from
      the wire count its header advertises.

Reciprocity is deliberately NOT checked. The two planes use "Paired" with
different meanings -- a C2S section's pair is the S2C that answers it (many C2S
can share one S2C: `7070` and `7072` both name `S2C 7071`), an S2C section's pair
is the C2S it solicits. `12` of the `668` edges are therefore one-directional by
design, and a reciprocity gate would fail on correct text.

Exit 0 only if every count, range, and pairing above holds.
"""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VOLS = os.path.join(REPO, 'docs', 'protocol')

# volume -> (plane, declared title range, header-claimed wire opcode count)
VOLUMES = [
    ('03-tcp-c2s-opcodes-00002-07099.md', 'C2S', (2, 7099), 247),
    ('04-tcp-c2s-opcodes-07100-40002.md', 'C2S', (7100, 40002), 166),
    ('05-tcp-s2c-opcodes-00010-06299.md', 'S2C', (11, 6299), 139),
    ('06-tcp-s2c-opcodes-06300-07999.md', 'S2C', (6300, 7999), 152),
    ('07-tcp-s2c-opcodes-08000-40003.md', 'S2C', (8000, 40003), 235),
]

# the one documented exception: an out-of-range duplicate that the volume itself
# explains. Its explanation is part of the contract -- see check [C].
KNOWN_OUT_OF_RANGE = ('06-tcp-s2c-opcodes-06300-07999.md', 'S2C', 6030)
KNOWN_EXPLANATION = 'Pass 50 added this section; Pass 60 corrected its provenance'

HEAD = re.compile(r'^###\s+(C2S|S2C)\s+`(\d{1,5})`', re.M)
TITLE = re.compile(r'^#\s+Volume\s+\d+:.*?\(`?(\d{1,5})`?\s*[–-]\s*`?(\d{1,5})`?', re.M)
INTERNAL = re.compile(r'^###\s+Internal Event `(\d+)`', re.M)
CLAIM = re.compile(r'\*\*Opcodes in this Volume:\*\*\s*`(\d+)` wire opcodes')
PAIR = re.compile(r'\*\*Paired (C2S|S2C) Counterpart:\*\*\s*`(C2S|S2C) (\d{1,5})`')


def main():
    if not os.path.isdir(VOLS):
        print('missing', VOLS)
        return 2
    texts, sections = {}, {}
    for fn, plane, rng, claim in VOLUMES:
        p = os.path.join(VOLS, fn)
        if not os.path.exists(p):
            print('missing', fn)
            return 2
        texts[fn] = open(p, encoding='utf-8').read()
        ms = list(HEAD.finditer(texts[fn]))
        sections[fn] = []
        for i, m in enumerate(ms):
            body = texts[fn][m.end():ms[i + 1].start() if i + 1 < len(ms) else len(texts[fn])]
            sections[fn].append({'plane': m.group(1), 'op': int(m.group(2)),
                                 'body': body, 'line': texts[fn].count('\n', 0, m.start()) + 1})

    # The range must come from the volume's own title, not from the table above:
    # a table-vs-table comparison cannot see a title that drifted away from its
    # contents, which is exactly how a volume ends up documenting an opcode its
    # own filename disowns.
    fails = []

    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond:
            fails.append(msg)

    # ---- 0. the titles
    print('[0] each volume\'s title range matches the range its contents are checked against')
    for fn, plane, rng, claim in VOLUMES:
        m = TITLE.search(texts[fn])
        chk(m is not None, '%s carries a `Volume N: ... (lo-hi)` title' % fn[:2])
        if not m:
            continue
        lo, hi = int(m.group(1)), int(m.group(2))
        chk((lo, hi) == rng,
            '%s: title says %d-%d, this census checks %d-%d'
            % (fn[:2], lo, hi, rng[0], rng[1]))

    # ---- A. the per-volume header counts
    print('[A] each volume\'s `Opcodes in this Volume` equals what it documents')
    total_claim = 0
    for fn, plane, rng, claim in VOLUMES:
        m = CLAIM.search(texts[fn])
        chk(m is not None, '%s carries a parseable `Opcodes in this Volume`' % fn[:2])
        if not m:
            continue
        stated = int(m.group(1))
        in_range = {s['op'] for s in sections[fn]
                    if s['plane'] == plane and rng[0] <= s['op'] <= rng[1]}
        total_claim += stated
        chk(stated == claim,
            '%s: the file says %d, this census expects %d' % (fn[:2], stated, claim))
        chk(stated == len(in_range),
            '%s: header %d == %d distinct in-range opcodes'
            % (fn[:2], stated, len(in_range)))
    distinct = {(s['plane'], s['op']) for fn in sections for s in sections[fn]}
    chk(total_claim == len(distinct),
        'the five headers sum to %d, the corpus documents %d distinct opcodes'
        % (total_claim, len(distinct)))
    chk(len(distinct) == 939, 'the corpus documents 939 distinct wire opcodes (got %d)'
        % len(distinct))

    # ---- B. the pairing lines
    print('\n[B] every `Paired ... Counterpart` line names a section that exists')
    pairs, dangling, same_plane = 0, [], []
    for fn, plane, rng, claim in VOLUMES:
        for s in sections[fn]:
            m = PAIR.search(s['body'])
            if not m:
                continue
            pairs += 1
            tgt = (m.group(2), int(m.group(3)))
            if tgt[0] == s['plane']:
                same_plane.append((fn[:2], s['op'], tgt))
            if tgt not in distinct:
                dangling.append((fn[:2], s['op'], tgt))
    chk(pairs == 668, 'the corpus carries 668 pairing lines (got %d)' % pairs)
    chk(not same_plane, 'every pairing line crosses planes'
        + ('' if not same_plane else ' -- %d stay on one plane, first %s'
           % (len(same_plane), same_plane[0])))
    chk(not dangling, 'every named counterpart is a documented section'
        + ('' if not dangling else ' -- %d dangle, first %s -> %s %d'
           % (len(dangling), dangling[0][0], dangling[0][2][0], dangling[0][2][1])))
    # the asymmetry is a documented property, not an accident: assert it exists,
    # so a tool that started demanding reciprocity would fail here first
    edge = {}
    for fn, plane, rng, claim in VOLUMES:
        for s in sections[fn]:
            m = PAIR.search(s['body'])
            if m:
                edge[(s['plane'], s['op'])] = (m.group(2), int(m.group(3)))
    rev = {v: k for k, v in edge.items()}
    one_way = [k for k, v in edge.items() if rev.get(k) != v]
    chk(len(one_way) == 12,
        '12 pairing edges are one-directional by design (got %d)' % len(one_way))
    chk(edge.get(('C2S', 7070)) == ('S2C', 7071)
        and edge.get(('C2S', 7072)) == ('S2C', 7071),
        'two C2S sections share one S2C counterpart (7070 and 7072 -> 7071)')

    # ---- C. ranges
    print('\n[C] every section falls inside its volume\'s declared range')
    out = []
    for fn, plane, rng, claim in VOLUMES:
        for s in sections[fn]:
            if s['plane'] != plane or not (rng[0] <= s['op'] <= rng[1]):
                out.append((fn, s['plane'], s['op'], s['line']))
    chk(len(out) == 1, 'exactly one section is out of range (got %d)' % len(out))
    if out:
        fn, plane, op, line = out[0]
        chk((fn, plane, op) == KNOWN_OUT_OF_RANGE,
            'it is the documented one: %s `%s %d` at line %d' % (fn[:2], plane, op, line))
        chk(KNOWN_EXPLANATION in texts[fn],
            'the volume still explains it ("%s...")' % KNOWN_EXPLANATION[:40])
        # and it really is a duplicate of a section on the same plane elsewhere
        copies = [(f, s['line']) for f in sections for s in sections[f]
                  if s['plane'] == plane and s['op'] == op]
        chk(len(copies) == 2, '`%s %d` is documented twice (%d sections)'
            % (plane, op, len(copies)))
        chk(all('05' == f[:2] or '06' == f[:2] for f, _ in copies),
            'both copies are the 05/06 pair')

    # ---- D. no same-plane duplicate beyond the explained one
    print('\n[D] `940` sections, `939` distinct opcodes: only one duplicate')
    n_sections = sum(len(v) for v in sections.values())
    chk(n_sections == 940, 'the five volumes carry 940 opcode sections (got %d)'
        % n_sections)
    seen = {}
    dups = []
    for fn, plane, rng, claim in VOLUMES:
        for s in sections[fn]:
            key = (s['plane'], s['op'])
            if key in seen:
                dups.append((key, seen[key], fn[:2]))
            else:
                seen[key] = fn[:2]
    chk(len(dups) == 1, 'exactly one opcode is documented twice (got %d)' % len(dups))
    if dups:
        chk(dups[0][0] == (KNOWN_OUT_OF_RANGE[1], KNOWN_OUT_OF_RANGE[2]),
            'and it is `%s %d`, in %s and %s'
            % (dups[0][0][0], dups[0][0][1], dups[0][1], dups[0][2]))

    # ---- E. the non-wire section Vol 05 counts separately
    print('\n[E] Vol `05`\'s `Internal Event 5` is not a wire opcode')
    v05 = texts['05-tcp-s2c-opcodes-00010-06299.md']
    chk(INTERNAL.search(v05) is not None,
        'Vol 05 carries the `Internal Event 5` section')
    chk('internal local disconnect event `5`' in v05,
        'and its header says so ("`139` wire opcodes + internal local disconnect event `5`")')
    chk(not any(s['op'] == 5 and s['plane'] == 'S2C'
                for s in sections['05-tcp-s2c-opcodes-00010-06299.md']),
        'the internal event is not counted as an S2C section')

    print()
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f in fails:
            print('  -', f)
        return 1
    print('opcode pairing census: ranges, headers, and 668 counterpart lines agree')
    return 0


if __name__ == '__main__':
    sys.exit(main())
