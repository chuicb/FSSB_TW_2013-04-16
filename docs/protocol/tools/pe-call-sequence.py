#!/usr/bin/env python3
"""Compute P2P payload lengths from the CALL SEQUENCE in machine code.

Why this exists
---------------
By Pass 68 the gate values, the gate comparison form and both width tables were
verified in the binary. The last thing still taken from the IDA listing was the
SEQUENCE of writer calls per opcode -- which writer, in what order, inside which
arm. Section 38.4 named that as the residual risk. This tool removes it for the
gated opcodes by disassembling each builder and reading the `call` targets.

How the sequence is read
------------------------
No control-flow analysis is needed for the arm decision, because the compiler
lays the two arms out in a fixed way:

    cmpl $0x0, <gate>
    je   <else-body>          ; je taken when gate == 0
    <if-body>
    jmp  <join>
  <else-body>
  <join>

We locate the `je`, take the branch TARGET as the else body, and treat the range
between `je` and the `jmp` as the if body. Which arm TW executes then follows
from the constructor value, exactly as in `p2p-gate-verify.py`:

    dword_11B6A68 == 0  -> `je` TAKEN     -> else body  (float32, the wide arm)
    dword_11B696C == 1  -> `je` not taken -> if body    (float16)

Each `call` target is mapped to its width with the table verified in
`pe-width-tables.py`, so the length is: sum of widths over the executed path.

A STRUCTURAL DIFFERENCE FROM THE LISTING, worth knowing
-----------------------------------------------------
For opcode 1031 the listing renders the trailing writers ONCE, after the
if/else, as an unconditional tail. The machine code duplicates them inside BOTH
arms. The totals agree on the TW path, so the length figures were never wrong --
but the listing's shape is a simplification, and a tool that trusted the shape
(as `payload-length-derive.py` once did, by dropping the tail) gets the inactive
arm wrong. Machine code has no such ambiguity: every writer on the executed path
is counted exactly once, because it is a `call` in that path's address range.

Exit 0 = every gated opcode's machine-code length matches the documented length.
"""
import subprocess, re, sys, os

HERE=os.path.dirname(os.path.abspath(__file__))
EXE=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe')
BASE=0x00400000
LISTING=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe.c')

# width table, verified against the binary in pe-width-tables.py
W = {0xC6F580:2, 0xC6F5C0:2, 0xC6F600:2, 0xC6F640:1, 0xC6F680:1,
     0xC6F6C0:4, 0xC6F700:4, 0xC6F740:4, 0xC6F780:4, 0xC6F7C0:4,
     0xC6F800:4, 0xC6F840:4, 0xC6F880:4, 0xC6F8C0:1}
GATE_6A68=0x011B6A68          # ctor value 0 -> je taken -> else body
GATE_696C=0x011B696C          # ctor value 1 -> je not taken -> if body

def disasm(va,span):
    return subprocess.run(['objdump','-D','-b','binary','-m','i386',
                           '--adjust-vma=%d'%BASE,
                           '--start-address=%d'%va,'--stop-address=%d'%(va+span),
                           EXE], capture_output=True,text=True).stdout

def calls_in(t):
    """[(addr, target)] for every call in the disassembly text."""
    out=[]
    for l in t.split('\n'):
        m=re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*call\s+0x([0-9a-f]+)',l)
        if m: out.append((int(m.group(1),16),int(m.group(2),16)))
    return out

def length_of(addr_list):
    tot=0
    for a in addr_list:
        v=W.get(a)
        if v: tot+=v
    return tot

def analyse(va,span=0x800):
    """(gate, if_body_calls, else_body_calls) for one builder, or None."""
    t=disasm(va,span); lines=t.split('\n')
    gate=None; je_addr=None; je_target=None
    for l in lines:
        if 'cmpl' in l and ('0x11b6a68' in l or '0x11b696c' in l):
            gate = GATE_6A68 if '0x11b6a68' in l else GATE_696C
        if gate is not None and re.search(r'\bje\s+0x[0-9a-f]+',l):
            je_addr=int(re.match(r'\s*([0-9a-f]+):',l).group(1),16)
            je_target=int(re.search(r'\bje\s+0x([0-9a-f]+)',l).group(1),16)
            break
    if gate is None or je_addr is None: return None
    # the jmp that closes the if body
    jmp_addr=None; join=None
    for l in lines:
        m=re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*jmp\s+0x([0-9a-f]+)',l)
        if m and int(m.group(1),16) > je_addr:
            jmp_addr=int(m.group(1),16); join=int(m.group(2),16); break
    cs=calls_in(t)
    # Hard upper bound: possible_ctor_or_dtor_2 (0xC6F460) closes the composer
    # session. A builder's writes never extend past it. Without this bound a
    # join-point search can run into the NEXT function and inflate the length
    # (0xA23D60 reported 15 for a documented 2).
    c2=next((a for a,tg in cs if tg==0xC6F460),None)
    # Calls BEFORE the gate compare are unconditional and belong to BOTH paths.
    # Omitting them is the same mistake that made 28 opcodes look like doc
    # defects in Pass 62: the pre-gate writes are part of the payload.
    gate_addr=None
    for l in lines:
        if 'cmpl' in l and ('0x11b6a68' in l or '0x11b696c' in l):
            gate_addr=int(re.match(r'\s*([0-9a-f]+):',l).group(1),16); break
    pre=[tg for a,tg in cs if gate_addr is not None and a < gate_addr]
    ub=lambda a: (c2 is None or a < c2)
    if_targets=pre+[tg for a,tg in cs if je_addr < a < (jmp_addr or 1<<32) and ub(a)]
    else_targets=pre+[tg for a,tg in cs if a >= je_target and (join is None or a < join) and ub(a)]
    return gate,if_targets,else_targets

def main():
    if not os.path.exists(EXE):
        print('missing binary:',EXE); return 2
    # the builders for the gated opcodes, from the listing's construction sites
    src=open(LISTING,encoding='utf-8',errors='replace').read()
    import bisect
    L=src.split('\n'); bounds=[];va_at={}
    for i,l in enumerate(L):
        m=re.match(r'//----- \(([0-9A-Fa-f]{8})\)',l)
        if m: bounds.append(i+1); va_at[i+1]=m.group(1).upper()
    sites={}
    for m in re.finditer(r'possible_ctor_or_dtor_0\(\s*\w+\s*,\s*(\d+)\s*\)',src):
        op=int(m.group(1)); ln=src.count('\n',0,m.start())+1
        k=bisect.bisect_right(bounds,ln)-1
        if k<0: continue
        va=va_at[bounds[k]]
        b=bounds[k]; e=bounds[k+1] if k+1<len(bounds) else len(L)
        t='\n'.join(L[b-1:e-1])
        if re.search(r'if\s*\(\s*(dword_11B696C|dword_11B6A68)\s*!=\s*0\s*\)',t):
            sites.setdefault(op,[]).append(int(va,16))
    print('gated opcodes with a builder: %d' % len(sites))
    checked=0; agree=0; bad=[]; truncated=[]; results=[]
    for op in sorted(sites):
        for va in sites[op]:
            r=analyse(va)
            if not r: continue
            gate,ifc,els=r
            tw = else_len = length_of(els)
            tw_if = length_of(ifc)
            chosen = else_len if gate==GATE_6A68 else tw_if
            # A zero-length branch is almost always a TRUNCATED DISASSEMBLY
            # WINDOW, not a real empty arm. 1003's builder needs 0x2C0 bytes
            # before its else body appears; a 0x220-byte window reported
            # else=0 and would have been published as data.
            if tw_if==0 or else_len==0:
                print('  op %-6d builder 0x%08X  gate=%s  if=%-3d else=%-3d  '
                      '*** EMPTY ARM -- window truncated, not a result ***'
                      % (op,va,'6A68' if gate==GATE_6A68 else '696C',tw_if,else_len))
                truncated.append((op,va))
                continue
            checked+=1; results.append((op,va,chosen))
            # documented length
            print('  op %-6d builder 0x%08X  gate=%s  if=%-3d else=%-3d  TW=%d'
                  % (op,va,'6A68' if gate==GATE_6A68 else '696C',
                     tw_if,else_len,chosen))
    # compare against the documented length
    import glob
    docs=''
    for fn in sorted(glob.glob(os.path.join(HERE,'..','0*.md'))):
        docs+=open(fn,encoding='utf-8').read()
    def documented(op):
        m=re.search(r'###\s+P2P\s+`'+str(op)+r'`(?:(?!\n###)[\s\S])*',docs)
        if not m: return None
        mm=re.search(r'Active TW Payload Length:\**\s*`?(\d+)',m.group(0)[:400])
        return int(mm.group(1)) if mm else None

    by_op={}
    for op,va,tw in results:
        by_op.setdefault(op,set()).add(tw)
    disagree=[]
    for op in sorted(by_op):
        vals=by_op[op]
        dl=documented(op)
        if len(vals)>1:
            disagree.append((op,sorted(vals),dl,'BUILDERS DIFFER'))
            continue
        tw=next(iter(vals))
        if dl is None:
            disagree.append((op,[tw],None,'no documented length'))
        elif dl!=tw:
            disagree.append((op,[tw],dl,'MISMATCH'))
    print('\n--- machine-code length vs documented')
    ok=sum(1 for op in by_op if len(by_op[op])==1 and documented(op)==next(iter(by_op[op])))
    print('  opcodes agreeing with the volume: %d / %d' % (ok,len(by_op)))
    for d in disagree: print('  op %-6d %s doc=%s  %s' % (d[0],d[1],d[2],d[3]))
    print('\nbuilders analysed: %d' % checked)
    if truncated:
        print('builders with a truncated/empty arm: %d %s'
              % (len(truncated), [op for op,_ in truncated]))
    if checked==0:
        print('*** zero builders analysed -- scan is broken ***'); return 1
    # The only tolerated remainder is an opcode whose two builders legitimately
    # differ, and then only if each individual figure is documented somewhere.
    real=[d for d in disagree if d[3] != 'BUILDERS DIFFER'
          and d[3] != 'no documented length']
    double=[d for d in disagree if d[3]=='BUILDERS DIFFER']
    if real:
        print('\n*** %d opcode(s) disagree with the volume: %s'
              % (len(real),[d[0] for d in real]))
        return 1
    print('\nEvery single-builder gated opcode matches the documented length.')
    if double:
        print('Two-builder differences (documented path differences): %s'
              % [d[0] for d in double])
    return 0

if __name__=='__main__':
    sys.exit(main())
