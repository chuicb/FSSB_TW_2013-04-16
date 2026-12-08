#!/usr/bin/env python3
"""Verify every documented CClientOption value against its constructor.

CClientOption (0x011B67F0) is an array of int32 slots. Its static
constructor 0x00AE8E10 is BRANCH-FREE (no if / switch / ==), so the
assignments execute linearly and the LAST write to a slot is its final
value. That makes the whole 199-row table in Vol 02 mechanically
checkable.

Pitfalls encoded (see AUDIT-inventory.md §15):
 - the constructor indexes a _DWORD*, so *(this + N) is byte offset N*4.
   Searching for "+632" finds unrelated per-object fields (the Pass-42 bug).
 - slot 0 is written as *this = V, not *(this + 0) = V. A regex that only
   matches the latter silently loses slot 0 (the Pass-43 bug).
 - last write wins: slots 2,4,5,... are written twice (zero-fill then the
   country==2 non-zero pass) and only the final value counts.
 - the runtime-mutator premise is {96,112} -- anything else is a FAILURE, not
   a note; and a branchy constructor voids last-write-wins outright.
 - Pass 111: the loader `sub_5C8FB0` (called first by `WinMain`) re-reads
   119 int32 slots (incl. 95, 112, but NEVER 158) from `.\\clientoption.opt`
   `[CLIENTOPTION]` with the constructor value as GetPrivateProfileIntA's
   nDefault. Its body is empty in the listing, so this scan cannot see those
   re-reads; `tools/option-loader-keys.py` verifies them from machine code.
   {96,112} remains exactly the set of POST-CONSTRUCTION stores the listing
   can express.
"""
import re,sys

SRC='FreeStyleU_DEVM.exe.c'
DOC='docs/protocol/02-anticheat-options-and-core-structs.md'
CTOR='00AE8E10'

def ctor_final_values(src):
    L=src.split('\n')
    i=next(k for k,l in enumerate(L) if l.startswith('//----- (%s)'%CTOR))
    body=[]
    for j in range(i,min(i+400,len(L))):
        if L[j].startswith('//----- (') and j>i: break
        body.append(L[j])
    t='\n'.join(body)
    events=[]
    for m in re.finditer(r'\*this\s*=\s*([^;]+);',t):
        events.append((m.start(),0,m.group(1)))
    for m in re.finditer(r'\*\(this \+ (\d+)\)\s*=\s*([^;]+);',t):
        events.append((m.start(),int(m.group(1)),m.group(2)))
    events.sort()
    final={}
    for _,n,v in events: final[n]=v.strip()
    return final,t

def documented():
    s=open(DOC,encoding='utf-8').read()
    return re.findall(
        r'^\|\s*`(\d+)`\s*\|\s*`0x011B([0-9A-Fa-f]{4})`\s*\|\s*`\+(\d+)`[^|]*'
        r'\|\s*`([^`]+)`\s*\|\s*\*\*`([^`]+)`\*\*',s,re.M)

def main():
    src=open(SRC,encoding='utf-8',errors='replace').read()
    final,t=ctor_final_values(src)
    if re.search(r'\bif\s*\(|\bswitch\b|==',t):
        print('FAIL: constructor is not branch-free; last-write-wins is unsound')
        return 1
    rows=documented()
    agree=mism=missing=0; bad=[]
    for idx,va,off,name,val in rows:
        n=int(idx)
        if n not in final: missing+=1; continue
        try: same=float(final[n])==float(val)
        except ValueError: same=final[n]==val
        if same: agree+=1
        else: mism+=1; bad.append((n,name,final[n],val))
    undocumented=sorted(set(final)-{int(r[0]) for r in rows})
    print('constructor slots assigned : %d'%len(final))
    print('documented rows            : %d'%len(rows))
    print('  agree with constructor   : %d'%agree)
    print('  MISMATCH                 : %d'%mism)
    print('  no constructor assignment: %d'%missing)
    print('constructor slots with no doc row: %s'%(undocumented or 'none'))
    for b in bad: print('  MISMATCH slot %-4d %-32s ctor=%s doc=%s'%b)
    # Runtime mutators: any assignment to the slot's global outside the ctor.
    # Symbol form is dword_11BXXXX where XXXX is the LOW 16 bits of the VA
    # (NOT '11B'+the whole VA -- that produced '11B11B6970' and a false zero).
    # One pass over the listing, not one regex scan per slot (the old loop was
    # O(208 x 55 MB) and never finished inside any reasonable timeout).
    def sym(n):
        return '11B%04X'%((0x011B67F0+4*n) & 0xFFFF)
    targets={sym(n)[3:]: n for n in final}
    nl=[m.start() for m in re.finditer('\n', src)]
    import bisect as _b
    mut={}
    for m in re.finditer(r'\b(?:dword|byte|word|off)_11B([0-9A-F]{4})\s*=\s*[^=]', src):
        n=targets.get(m.group(1))
        if n is None: continue
        mut.setdefault(n, []).append(_b.bisect_right(nl, m.start()) + 1)
    print('runtime-mutable slots       : %d'%len(mut))
    for n,lns in sorted(mut.items()):
        print('  slot %-4d dword_%s  %d write(s) lines %s'%(n,sym(n),len(lns),lns[:6]))
    expected={96,112}
    if set(mut)!=expected:
        print('FAIL: expected exactly slots %s as runtime-mutable, found %s'
              %(sorted(expected),sorted(mut)))
        return 1
    return 0 if not bad and not missing and not undocumented else 1

if __name__=='__main__': sys.exit(main())
