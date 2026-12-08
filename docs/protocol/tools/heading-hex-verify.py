#!/usr/bin/env python3
"""Check that every detail-section heading's hex states its own opcode.

Why this exists
---------------
The §1 master tables' `hex == opcode` guard catches transcription drift in
the table, but the detail headings (`### S2C `1302` (`0x0516`)`) are a
second, independent hex transcription of the same number — a heading could
carry `0x0517` while opcode, master cell and every cross-reference agree,
and nothing would notice. This tool reads all `1051` headings in Vols 03-08
and asserts:

  [A] the heading census by plane: `413` C2S + `527` S2C (the whitelisted
      `6030` duplicate) + `111` P2P headings;
  [B] every heading's `hex` is exactly its opcode;
  [C] the distinct (plane, opcode) heading set equals the union of the
      three §1 master-table opcode sets — so a heading that names an
      opcode no master row carries is also caught.

  [D] every TCP-tagged Vol 08 master row names an opcode documented
      somewhere (Vols 03-07, or Vol 08 sec 2.2 for the Observer range);
  [E] every Vol 08 master-row hex is its own opcode (the only master
      table the suite did not otherwise hex-check).

Exit 0 only if every check holds.
"""
import re, sys, os

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
VOLS = {'C2S': ['docs/protocol/03-tcp-c2s-opcodes-00002-07099.md',
                'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md'],
        'S2C': ['docs/protocol/05-tcp-s2c-opcodes-00010-06299.md',
                'docs/protocol/06-tcp-s2c-opcodes-06300-07999.md',
                'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'],
        'P2P': ['docs/protocol/08-observer-and-p2p-udp-protocol.md']}
HEAD = re.compile(r'^### (C2S|S2C|P2P) `(\d+)` \(`0x([0-9A-Fa-f]+)`\)', re.M)
MASTER = re.compile(r'^\| \*\*`(\d+)`\*\* \| `0x([0-9A-Fa-f]+)` \|')
def master_rows(text):
    for line in text.splitlines():
        m = MASTER.match(line)
        if m:
            yield int(m.group(1)), m.group(2), line

def main():
    fails = []
    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond: fails.append(msg)

    counts = {'C2S': 0, 'S2C': 0, 'P2P': 0}
    bad = []
    distinct = set()
    n = 0
    for plane, files in VOLS.items():
        for f in files:
            t = open(os.path.join(REPO, f), encoding='utf-8').read()
            for m in HEAD.finditer(t):
                p, op, hx = m.groups()
                n += 1
                counts[p] += 1
                distinct.add((p, int(op)))
                if int(hx, 16) != int(op):
                    bad.append((f, p, int(op), '0x' + hx))
    print('[A] heading census by plane')
    chk(n == 1051, 'headings = 1051 (got %d)' % n)
    chk(counts == {'C2S': 413, 'S2C': 527, 'P2P': 111},
        'plane split C2S/S2C/P2P = 413/527/111 (got %s)' % counts)
    chk(len(distinct) == 1050, 'distinct (plane, opcode) = 1050 (got %d)' % len(distinct))

    print('\n[B] every heading hex is its own opcode')
    chk(not bad, 'hex == opcode on all 1051 headings' +
        ('' if not bad else ' — mismatches: %s' % bad))

    print('\n[C] heading set equals the master-table set')
    for plane, files in VOLS.items():
        if plane == 'P2P':
            # Vol 08's combined master table also carries the TCP-tagged
            # observer / P2P-bootstrap rows; those are documented elsewhere.
            continue
        ops = set()
        for f in files:
            t = open(os.path.join(REPO, f), encoding='utf-8').read()
            ops |= {op for op, _, _ in master_rows(t)}
        got = {o for p, o in distinct if p == plane}
        missing, extra = sorted(ops - got), sorted(got - ops)
        chk(not missing and not extra,
            '%s heading set == master set (missing %s, extra %s)' % (plane, missing, extra))

    t8 = open(os.path.join(REPO, 'docs/protocol/08-observer-and-p2p-udp-protocol.md'),
              encoding='utf-8').read()
    p2p_ops = {op for op, _, line in master_rows(t8)
               if line.split('|')[3].strip().strip('*').upper() not in ('C2S', 'S2C')}
    got = {o for p, o in distinct if p == 'P2P'}
    missing, extra = sorted(p2p_ops - got), sorted(got - p2p_ops)
    chk(not missing and not extra,
        'P2P heading set == P2P-plane master rows (missing %s, extra %s)' % (missing, extra))

    print('\n[D] every TCP-tagged Vol 08 master row is documented somewhere')
    c_docs = ''.join(open(os.path.join(REPO, f), encoding='utf-8').read()
                     for f in VOLS['C2S'] + VOLS['S2C'])
    obs = t8[t8.find('### 2.2 Complete Observer TCP Opcode Specification'):
             t8.find('### 2.3')]
    for op, _, line in master_rows(t8):
        plane = line.split('|')[3].strip().strip('*').upper()
        if plane not in ('C2S', 'S2C'):
            continue
        hdr = '### %s `%d` (' % (plane, op)
        ok = (hdr in c_docs) or ('`%d`' % op in obs)
        chk(ok, 'Vol 08 `%d` (%s) documented in %s' % (op, plane,
            'Vols 03-07' if hdr in c_docs else 'Vol 08 sec 2.2'))

    print('\n[E] every Vol 08 master-row hex is its own opcode')
    bad = [(line.split('|')[1].strip(), line.split('|')[2].strip())
           for op, hx, line in master_rows(t8) if int(hx, 16) != op]
    chk(not bad, 'Vol 08 master hex == opcode on all rows' +
        ('' if not bad else ' — mismatches: %s' % bad))

    if fails:
        print('\n%d FAILURE(S):' % len(fails))
        for f in fails: print('  -', f)
        return 1
    print('\nHeading hex: every detail heading states its own opcode;')
    print('the heading set is exactly the master-table set.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
