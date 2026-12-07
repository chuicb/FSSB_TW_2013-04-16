#!/usr/bin/env python3
"""Reconcile every dispatcher's switch against the documentation, two ways.

Motivated by Pass 50 finding S2C 6030 entirely absent. This enumerates the
case labels of each known dispatcher and resolves arithmetic-biased ones back
to real opcodes, then reports any opcode the client can dispatch but the spec
does not list.

PITFALLS ENCODED (see AUDIT-inventory.md §23, four wrong answers were produced
before this was right):
 - 0x00A25300 has THREE switches and TWO biases. Locate the switch headers
   first and slice BETWEEN them; do not search for the bias lines independently
   (`k > b6501` selects the same switch and the segment scans empty).
 - segment B has NO bias: its case values (6500, 1305, 5011, 5013) are already
   absolute. Adding 6501 or 1001 to them creates 13001/11512/11514/11501.
 - `else if ( v32 == 1300 )` is not a case label but is a real opcode; the
   `== N` scan must allow values below 10000.
 - a literal-only sweep misses everything the decompiler printed in decimal.

The documented-opcode witness is tightened: bare first-column numbers are
NOT opcode documentation. Master-table opcode rows carry a bold first cell
(`| **`N`** |`) and `### KIND `N`` headings are a subset of them; bare
`| `1` |` cells are the `$lv..$OMT` cheat ids and Vol 08 field ordinals.
The Pass-51 scan printed `1,079` for the bare count; the opcode-bearing
set is `1,043` (1,033 distinct heading numbers + the nine Observer opcode
table rows + local disconnect event 5).
"""
import re,sys

SRC='FreeStyleU_DEVM.exe.c'
DOC_GLOB='docs/protocol/0[3-8]*.md'
DISPATCHERS={'Host':'00A4BE60','Game':'00A25300','PlayGround':'00979E30',
             'Practice':'00989D30','ClubLobby':'00642EC0','Observer':'00B0B290'}

def _body(lines,fnid):
    i=next(k for k,l in enumerate(lines) if l.startswith('//----- (%s)'%fnid))
    j=next(k for k in range(i+1,len(lines)) if lines[k].startswith('//----- ('))
    return lines[i:j]

def _caselabels(seg,a,b):
    out=set()
    for k in range(a,b):
        m=re.match(r'\s*case\s+(\d+)\s*:',seg[k])
        if m: out.add(int(m.group(1)))
        m=re.match(r'\s*case\s+(0x[0-9A-Fa-f]+)u?\s*:',seg[k])
        if m: out.add(int(m.group(1),16))
    return out

def game_ops(lines):
    seg=_body(lines,'00A25300')
    sws=[k for k,l in enumerate(seg) if re.search(r'switch \( v32 \)',l)]
    b6501=[k for k,l in enumerate(seg) if 'v32 -= 6501;' in l][0]
    b1001=[k for k,l in enumerate(seg) if 'v32 -= 1001;' in l][0]
    if len(sws)!=3: print('WARNING: expected 3 switches, found %d'%len(sws))
    ops=set()
    ops|={c+6501 for c in _caselabels(seg,b6501+1,sws[1])}   # segment A, biased
    ops|=_caselabels(seg,sws[1]+1,b1001)                     # segment B, absolute
    ops|={c+1001 for c in _caselabels(seg,b1001+1,len(seg))} # segment C, biased
    for m in re.finditer(r'v32 == (\d+)','\n'.join(seg)): ops.add(int(m.group(1)))
    return ops

def main():
    lines=open(SRC,encoding='utf-8',errors='replace').read().split('\n')
    real={}
    for name,va in DISPATCHERS.items():
        if name=='Game':
            real[name]=game_ops(lines)
        else:
            seg=_body(lines,va)
            real[name]=_caselabels(seg,0,len(seg))
    for name in DISPATCHERS:
        print('%-12s %4d opcodes'%(name,len(real[name])))
    union=set().union(*real.values())
    print('%-12s %4d'%('union',len(union)))
    import glob
    # "Documented" must mean the volumes document the opcode, not that its
    # number occurs somewhere in a table (see the docstring). Headings and
    # bold master-table rows only; bare first-column cells are cheat ids and
    # wire-layout field ordinals, and must not certify anything.
    doc=set()
    for f in sorted(glob.glob(DOC_GLOB)):
        t=open(f,encoding='utf-8').read()
        for m in re.finditer(r'^###\s+(S2C|C2S|P2P)\s+`(\d+)`',t,re.M):
            doc.add(int(m.group(2)))
        for m in re.finditer(r'^\|\s*\*\*`(\d{1,5})`\*\*\s*\|',t,re.M):
            doc.add(int(m.group(1)))
    doc.add(5)  # local disconnect event 5 (Vol 05 master-table row, italic)
    miss=sorted(union-doc)
    print('\ndocumented opcodes (headings + bold opcode rows + event 5): %d'%len(doc))
    print('dispatched but NOT documented: %d -> %s'%(len(miss),miss))
    # sanity: no opcode should be below 1000
    low=sorted(o for o in union if o<1000)
    if low: print('*** suspicious low opcodes (bias not applied?): %s'%low); return 1
    return 0 if not miss else 1

if __name__=='__main__': sys.exit(main())
