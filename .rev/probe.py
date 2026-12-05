#!/usr/bin/env python3
"""Show the dispatcher case block(s) for one class / slot / opcode.

  python3 probe.py <class-substring> <40|43> <opcode> [maxlines] [handlerlines]
"""
import sys, json
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c2h, c2hcase as C, disp2

DA = json.load(open(os.path.join(HERE, "dispatch_all.json")))


def find_cls(name):
    out = [e for e in DA if name.lower() in e['cls'].lower()]
    if len(out) != 1:
        print("matches:", [e['cls'] for e in out])
    return out[0]


def show(name, slot, op, maxlines=60, hlines=0, verbose=True):
    e = find_cls(name)
    sk = 's%d' % slot
    fn = e[sk + '_fn']
    r = disp2.parse(fn)
    if r is None:
        print("disp2.parse -> None for", fn)
        return None
    t = e[sk + '_t'].get(str(op)) or r['table'].get(str(op))
    print("== %s s%d op=%s fn=%s ov=%s pv=%s" % (e['cls'], slot, op, fn, r['ov'], r['pv']))
    print("   table:", t)
    sels = C._select(fn, op, r['pv'], r['ov'], handler=(t or {}).get('h'), all_=True) or []
    for k, (sig, decls, pre, blk, isdef) in enumerate(sels):
        print("   -- cand %d isdef=%s pre=%d blk=%d" % (k, isdef, len(pre), len(blk)))
        for l in pre[:maxlines]:
            print("      P", l[:160])
        for l in blk[:maxlines]:
            print("      B", l[:160])
    h = (t or {}).get('h')
    if h and h.startswith('sub_'):
        h = '00' + h[4:].upper()
    if hlines and h and h in c2h.fnmap:
        s, en, hsig = c2h.fnmap[h]
        body = [l.rstrip('\n') for l in c2h.lines[s - 1:en]]
        print("   handler %s %s (%d lines)" % (h, hsig[:120], len(body)))
        n = 0
        for l in body:
            st = l.strip()
            if not st or st.startswith('//') or C.DECL.match(l):
                continue
            n += 1
            if n > hlines:
                break
            print("      H", l[:160])
    return sels


if __name__ == '__main__':
    name, slot, op = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    ml = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    hl = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    show(name, slot, op, ml, hl)
