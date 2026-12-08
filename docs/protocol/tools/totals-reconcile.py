#!/usr/bin/env python3
"""Verify that the documented opcode total equals the sum of its own parts.

The front-page of PROTOCOL_SPECIFICATION.md states a single grand total and
then enumerates the per-plane figure it is made of. Historically that total was
`1,070` while the enumeration summed to `1,075` -- a five-opcode self
inconsistency that stood for many passes because nobody added up the sentence.

This tool measures each part from the documents themselves and asserts the sum
matches the stated total. It cannot know the true number of opcodes a binary
implements; what it CAN do is refuse to let a headline disagree with its own
breakdown.

Measurements are taken from headings, not from prose:
  Primary TCP S2C   ### S2C `N` headings in Volumes 5-7
  P2P/UDP           ### P2P `N` headings in Volume 8
  Observer TCP      distinct `9___` rows in Volume 8 (NOT counted in P2P)
  errorreport TCP   the six documented opcodes (19001 is a PORT, not an opcode)
  Primary TCP C2S   stated as 413 in the summary; Vol 3-4 headings corroborate
  IGA STATUS        {2,4,5,6}   FSGameStart probes  {0x30,0x31,0x61,0x35}
"""
import re, sys, glob

SPEC = 'PROTOCOL_SPECIFICATION.md'

def headings(path, kind):
    t = open(path, encoding='utf-8').read()
    return set(re.findall(r'^###\s+' + kind + r'\s+`(\d+)`', t, re.M))

def main():
    fails = []

    # --- measure the planes that live in headings -------------------------
    s2c = set()
    s2c_by_file = {}
    for f in ('docs/protocol/05-tcp-s2c-opcodes-00010-06299.md',
              'docs/protocol/06-tcp-s2c-opcodes-06300-07999.md',
              'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'):
        got = headings(f, 'S2C')
        s2c_by_file[f] = len(got)
        print('  %-44s %4d S2C headings' % (f.split('/')[-1][:44], len(got)))
        dup = got & s2c
        if dup:
            print('       (also in an earlier volume, counted once: %s)' % sorted(dup))
        s2c |= got

    v8 = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
    p2p = headings(v8, 'P2P')
    print('  %-44s %4d P2P headings' % ('08-observer-and-p2p...', len(p2p)))

    rows = set(re.findall(r'^\|\s*\*\*`(\d{4})`\*\*\s*\|',
                          open(v8, encoding='utf-8').read(), re.M))
    observer = {r for r in rows if r.startswith('9')}
    print('  %-44s %4d distinct 9xxx rows' % ('08 ... observer 900x', len(observer)))

    # a plane must not be double counted: no 9xxx may appear among P2P headings
    both = observer & p2p
    if both:
        fails.append('observer opcodes also appear as P2P headings: %s'
                     % sorted(both))

    # errorreport: six opcodes; 19001 is the default PORT and must not be counted
    t9 = open('docs/protocol/09-launcher-bootstrap-http-and-pak-formats.md',
              encoding='utf-8').read()
    err_ops = [o for o in ('10001', '10004', '24000', '24001', '24002', '24003')
               if o in t9]
    if len(err_ops) != 6:
        fails.append('errorreport opcodes found %d, expected 6: %s'
                     % (len(err_ops), err_ops))
    if '19001' not in t9:
        fails.append('19001 (the port) vanished from Vol 09; check the section')

    # measure C2S too, rather than trusting the stated 413
    c2s = set()
    c2s_by_file = {}
    for f in ('docs/protocol/03-tcp-c2s-opcodes-00002-07099.md',
              'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md'):
        got = headings(f, 'C2S')
        c2s_by_file[f] = len(got)
        print('  %-44s %4d C2S headings' % (f.split('/')[-1][:44], len(got)))
        c2s |= got
    if len(c2s) != 413:
        fails.append('C2S headings total %d, expected 413' % len(c2s))

    # no opcode may be documented under two headings of the same kind
    from collections import defaultdict
    occ = defaultdict(list)
    for f in sorted(glob.glob('docs/protocol/0[3-8]*.md')):
        t = open(f, encoding='utf-8').read()
        for m in re.finditer(r'^###\s+(S2C|C2S|P2P)\s+`(\d+)`', t, re.M):
            occ[(m.group(1), m.group(2))].append(f.split('/')[-1][:9])
    dups = {k: v for k, v in occ.items() if len(v) > 1}
    KNOWN_DUPS = {('S2C', '6030')}   # Vol 05 authoritative + Vol 06 detail, by design
    unexpected = {k: v for k, v in dups.items() if k not in KNOWN_DUPS}
    if unexpected:
        fails.append('unexpected duplicate headings: %r' % unexpected)
    if dups:
        print('  duplicate headings (whitelisted): %s'
              % sorted('%s %s' % k for k in dups))

    parts = [
        ('Primary TCP C2S',        len(c2s)),
        ('Primary TCP S2C',        len(s2c)),
        ('local disconnect event', 1),
        ('Observer TCP',           len(observer)),
        ('errorreport TCP',        len(err_ops)),
        ('P2P/UDP',                len(p2p)),
        ('IGA STATUS',             4),
        ('FSGameStart probes',     4),
    ]
    total = sum(v for _, v in parts)

    print('\n=== parts  (S2C counted as DISTINCT opcodes, not headings)')
    for n, v in parts:
        print('  %-30s %5d' % (n, v))
    print('  %-30s %5d' % ('SUM', total))

    # --- compare with the stated headline ---------------------------------
    spec = open(SPEC, encoding='utf-8').read()
    # the bold span wraps the whole phrase, so `**` is NOT adjacent to the number
    m = re.search(r'covers \*\*`([\d,]+)` distinct wire/HTTP opcodes\*\*', spec)
    if not m:
        print('\nFAIL: could not find the headline total in %s' % SPEC)
        return 1
    stated = int(m.group(1).replace(',', ''))
    print('\n=== headline')
    print('  stated total   %5d' % stated)
    print('  sum of parts   %5d' % total)
    if stated != total:
        fails.append('headline says %d but the parts sum to %d (delta %+d)'
                     % (stated, total, stated - total))

    # --- the §1 volume coverage cells must equal the measured heading sets -
    print('\n=== §1 volume table')
    vol_cells = [
        ('03', 'C2S', c2s_by_file['docs/protocol/03-tcp-c2s-opcodes-00002-07099.md'], 0),
        ('04', 'C2S', c2s_by_file['docs/protocol/04-tcp-c2s-opcodes-07100-40002.md'], 0),
        ('05', 'S2C', s2c_by_file['docs/protocol/05-tcp-s2c-opcodes-00010-06299.md'], 0),
        ('06', 'S2C', s2c_by_file['docs/protocol/06-tcp-s2c-opcodes-06300-07999.md'], 1),  # 6030 retained from Vol 05
        ('07', 'S2C', s2c_by_file['docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'], 0),
    ]
    for vol, kind, measured, dups in vol_cells:
        m = re.search(r'\|\s*\*\*Vol\. ' + vol +
                      r'\*\*\s*\|[^|]*\|[^|]*\|\s*(?:\*\*)?`?(\d+)`? ' + kind + r' wire opcodes', spec)
        if not m:
            fails.append('§1 Vol %s coverage cell not found' % vol)
            print('  Vol %s %s cell: NOT FOUND' % (vol, kind))
            continue
        said = int(m.group(1))
        want = measured - dups
        ok = said == want
        print('  Vol %s %-3s stated %4d vs measured %4d - dup %d = %4d  %s'
              % (vol, kind, said, measured, dups, want, 'OK' if ok else 'MISMATCH'))
        if not ok:
            fails.append('§1 Vol %s cell says %d but the headings measure %d (dup %d)'
                         % (vol, said, want, dups))

    # --- the §2 plane table must state the same distinct count -----------
    print('\n=== §2 plane table')
    m3 = re.search(r'\|\s*\*\*Primary Game TCP\*\*\s*\|\s*`S2C`\s*\|\s*\*\*`(\d+)`\*\*', spec)
    if not m3:
        fails.append('§2 plane table S2C cell not found')
        print('  stated S2C distinct: cell missing')
    else:
        said = int(m3.group(1))
        print('  stated S2C distinct %5d vs measured %5d' % (said, len(s2c)))
        if said != len(s2c):
            fails.append('§2 plane table says %d distinct S2C opcodes but the headings measure %d'
                         % (said, len(s2c)))

    # --- the §2 'Total Across Client Suite' row must sum its cells -------
    print('\n=== §2 Total row')
    cell_res = {}
    cell_patterns = [
        ('Primary C2S', r'\|\s*\*\*Primary Game TCP\*\*\s*\|\s*`C2S`\s*\|\s*\*\*`(\d+)`'),
        ('Primary S2C', r'\|\s*\*\*Primary Game TCP\*\*\s*\|\s*`S2C`\s*\|\s*\*\*`(\d+)`'),
        ('Observer C2S', r'\|\s*\*\*Observer Broadcast TCP\*\*\s*\|\s*`C2S`\s*\|\s*\*\*`(\d+)`'),
        ('Observer S2C', r'\|\s*\*\*Observer Broadcast TCP\*\*\s*\|\s*`S2C`\s*\|\s*\*\*`(\d+)`'),
        ('crash TCP', r'\*\*Crash-Upload TCP \(`errorreport\.dll`\)\*\*[^|]*\|[^|]*\|\s*\*\*`(\d+)`\*\*'),
        ('IGA STATUS', r'\*\*In-Game Dynamic Ad \(`CTricodClient` v2\.5\)\*\*[^|]*\|[^|]*\|\s*\*\*`(\d+)`\*\*'),
        ('P2P/UDP', r'\*\*Match P2P / UDP \(`IFSP2PNet\*` / `Lurker`\)\*\*[^|]*\|[^|]*\|\s*\*\*`(\d+)`\*\*'),
    ]
    for name, pat in cell_patterns:
        m = re.search(pat, spec)
        if not m:
            fails.append('§2 cell for %s not found' % name)
            print('  %-14s NOT FOUND' % name)
            continue
        cell_res[name] = int(m.group(1))
        print('  %-14s %5d' % (name, cell_res[name]))
    if len(cell_res) != len(cell_patterns):
        print('  §2 component cells missing; total row not checked')
    else:
        want = {'Primary C2S': len(c2s), 'Primary S2C': len(s2c),
                'Observer C2S': 4, 'Observer S2C': 5,
                'crash TCP': len(err_ops), 'IGA STATUS': 4,
                'P2P/UDP': len(p2p)}
        for name, w in want.items():
            if cell_res[name] != w:
                fails.append('§2 %s cell says %d but measurement says %d'
                             % (name, cell_res[name], w))
        if len(observer) != 4 + 5:
            fails.append('observer rows measure %d, expected 4 + 5' % len(observer))
        srow = re.search(r'\|\s*\*\*Primary Game TCP\*\*\s*\|\s*`S2C`\s*\|[^\n]*', spec).group(0)
        if 'local `5`' not in srow:
            fails.append('§2 S2C row no longer names the excluded local event `5`')
        comp_sum = sum(cell_res.values())
        mtot = re.search(r'\*\*Total Across Client Suite\*\*[^|]*\|[^|]*\|\s*\*\*`([\d,]+)` Wire / HTTP Opcodes\*\*([^|]*)\|', spec)
        if not mtot:
            fails.append('§2 Total row not found')
            print('  Total row      NOT FOUND')
        else:
            stated_total = int(mtot.group(1).replace(',', ''))
            paren = mtot.group(2)
            print('  component cells sum to %5d' % comp_sum)
            print('  stated total          %5d' % stated_total)
            if comp_sum != stated_total:
                fails.append('§2 Total row says %d but its own component cells sum to %d'
                             % (stated_total, comp_sum))
            for token in ('local disconnect event', 'UDP probes'):
                if token not in paren:
                    fails.append('§2 Total row parenthetical omits the excluded %r' % token)
            mhead = re.search(r'covers \*\*`([\d,]+)` distinct wire/HTTP opcodes\*\*', spec)
            headline = int(mhead.group(1).replace(',', '')) if mhead else None
            if headline is not None:
                delta = headline - stated_total
                print('  headline              %5d  (delta %d)' % (headline, delta))
                if headline != stated_total + 1 + 4:
                    fails.append('§2 total %d + local event 5 + 4 probes = %d, but the headline says %d'
                                % (stated_total, stated_total + 5, headline))

    # --- the audit header must agree too ----------------------------------
    a = open('docs/protocol/AUDIT-inventory.md', encoding='utf-8').read()
    m2 = re.search(r'`([\d,]+)` opcodes, `(\d+)` rules', a)
    if m2:
        a_total = int(m2.group(1).replace(',', ''))
        print('  audit target   %5d' % a_total)
        if a_total != stated:
            fails.append('AUDIT-inventory target %d != spec headline %d'
                         % (a_total, stated))

    if fails:
        print('\n%d FAILURE(S):' % len(fails))
        for f in fails:
            print('  - ' + f)
        return 1
    print('\nOK: headline total equals the sum of its enumerated parts.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
