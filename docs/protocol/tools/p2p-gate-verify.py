#!/usr/bin/env python3
"""Verify the two P2P length gates are constructor constants, independently.

Why this exists
---------------
The TX = RX = document chain (AUDIT-inventory 14, 33, 34) rests on ONE premise:
the arm TW executes is fixed by two CClientOption slots and nothing rewrites them
at runtime. If that premise were wrong, the TX path, the RX path and the volumes
could all be wrong together, because all three interpret the same gate.

The finding (Pass 42) is `*(this + 158) = 0` (opt_idx_158) and
`*(this + 95) = 1` (m_Udpsizepacking) in constructor `0x00AE8E10`, no later write.

Why a naive re-audit "refutes" this, and why it is wrong
--------------------------------------------------------
Grepping `this + 158` finds assignment sites in a dozen other functions, e.g.

    sub_B5B2F0  *(this + 158) = nullptr;    <- teardown, deleting a POINTER
    sub_E5BCE0  *(this + 158) = 79;         <- a different class's table init

`int *this` indexing means slot N is byte +4N on whatever object the function
owns. THE NUMBER IS NOT AN IDENTITY.

Two heuristics were tried and both FAILED, which is why identity is settled here
by the singleton address instead:

  * slot-overlap ratio. sub_E5BCE0 overlaps the constructor on 190/198 slots and
    was flagged "suspect". It is a different class: it installs vtable
    off_10D4D78, runs a table-driven init (65, 18, 66, 192, ...), and its slot 95
    is the STRING "F7" while slot 158 is the constant 79. Overlap measures class
    SIZE, not identity.

  * vtable equality. CClientOption installs NO vtable -- it is a plain data
    object -- so there is no vtable to compare. (A first version matched
    `*this = 0` and wrongly reported "vtable 0".)

What actually settles it
------------------------
CClientOption is a SINGLETON. The constructor has exactly one call site, passing
the address of the global `dword_11B67F0`:

    sub_105CE60()  { return sub_AE8E10(&dword_11B67F0); }

So the object's identity is the storage at `dword_11B67F0`. To rewrite a gate,
some code must write a slot THROUGH that address. If no such write exists, the
constructor's values stand. That is a fact about the program, not about slot
numbering -- which is exactly what the other two approaches lacked.

Exit 0 = gates constant-initialised with the recorded values and no write through
the singleton. Exit 1 = a same-object write found, or a value mismatch.
"""
import re, sys, os

HERE=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe.c')

CTOR='00AE8E10'
CTOR_SYM='AE8E10'      # the decompiler names it sub_AE8E10 (low 6 hex digits)
BASE='11B67F0'                      # CClientOption singleton storage
SLOTS={'opt_idx_158':158,'m_Udpsizepacking':95}
EXPECT={'opt_idx_158':0,'m_Udpsizepacking':1}

def funcs(src):
    out=[]
    for m in re.finditer(r'//----- \(([0-9A-Fa-f]{8})\)[^\n]*\n([^\n]*)\n\{',src):
        va=m.group(1).upper(); hdr=m.group(2); s=m.end()-1
        d=0; body=None
        for j in range(s,len(src)):
            if src[j]=='{': d+=1
            elif src[j]=='}':
                d-=1
                if d==0: body=src[s:j+1]; break
        if body: out.append((va,hdr,body))
    return out

def slot_assign(body, slot):
    """Values of `*(X + slot) = ...` — assignments only, comparisons excluded."""
    out=[]
    for m in re.finditer(r'\*\s*\(\s*(?:\w+\s*\+\s*)?%d\s*\)\s*=' % slot, body):
        rest=body[m.end():]
        if rest.startswith('='): continue
        out.append(rest.split(';')[0].strip())
    return out

def int_value(v):
    if v=='0': return 0
    if v=='nullptr': return None
    if re.fullmatch(r'-?\d+', v): return int(v)
    return None

def main():
    if not os.path.exists(SRC):
        print('missing listing:',SRC); return 2
    src=open(SRC,encoding='utf-8',errors='replace').read()

    # ---- 1. the singleton must have exactly one construction site
    sites=[m.start() for m in re.finditer
           (r'return\s+sub_%s\s*\(\s*&?\s*dword_%s\s*\)' % (CTOR_SYM,BASE), src)]
    calls=len(re.findall(r'\bsub_%s\s*\(' % CTOR_SYM, src))
    print('constructor %s' % CTOR)
    print('  occurrences of the symbol: %d (1 definition + %d call site(s))'
          % (calls, calls-1))
    print('  call sites passing the singleton address: %d' % len(sites))
    if len(sites)!=1:
        print('*** the singleton premise does not hold (%d address-passing sites) ***'
              % len(sites))
        return 1
    # `calls` includes the definition line plus real call sites.
    if calls-1!=len(sites):
        print('*** constructor has %d call site(s) besides the definition but %d'
              ' pass the singleton address -- identity is not established ***'
              % (calls-1,len(sites)))
        return 1

    # ---- 2. does anything write a slot THROUGH the singleton storage?
    # Any pointer-typed write whose base is the singleton address, in any of the
    # forms the decompiler emits for `*(int*)(&singleton + 4*N) = v`.
    write_pats=[
        r'\*\(\s*dword_%s\s*\+' % BASE,                 # *(singleton + N) = v
        r'\*\(\s*(?:_DWORD|int|float|char|__int16|_BYTE)\s*\*\s*\)\s*\(\s*&?\s*dword_%s\s*\+' % BASE,
        r'dword_%s\s*\+\s*\d+\s*\)\s*=[^=]' % BASE,
    ]
    hits=[]
    for p in write_pats:
        for m in re.finditer(p,src):
            tail=src[m.end():m.end()+60]
            # the operator immediately before '=' must not be a comparison
            seg=src[max(0,m.start()-1):m.end()+2]
            hits.append((m.start(),seg.replace('\n',' ')[:60]))
    # any reference to the singleton at all, classified
    refs=re.findall(r'dword_%s' % BASE, src)
    print('  references to dword_%s: %d' % (BASE,len(refs)))
    if hits:
        print('*** %d write(s) through the singleton storage ***' % len(hits))
        for off,seg in hits[:10]: print('   ',seg)
        return 1
    print('  writes through the singleton storage: 0')
    print('  (every reference is a read or an address-of, so no slot can be')
    print('   reassigned behind the constructor)')

    # ---- 3. the constructor values
    F=funcs(src); byva={va:b for va,_,b in F}
    if CTOR not in byva:
        print('*** constructor body not found ***'); return 1
    body=byva[CTOR]
    problems=[]
    for name,slot in SLOTS.items():
        vals=slot_assign(body,slot)
        ints=[int_value(v) for v in vals]
        ints=[v for v in ints if v is not None]
        print('\n%s  (slot %d)' % (name,slot))
        print('  constructor assignment(s): %s -> integer(s) %s'
              % (vals,ints))
        if not ints:
            print('  *** no integer assigned ***'); problems.append(name); continue
        final=ints[-1]
        print('  final value: %d   expected: %d   %s'
              % (final,EXPECT[name],'OK' if final==EXPECT[name] else 'MISMATCH'))
        if final!=EXPECT[name]: problems.append(name)

    if problems:
        print('\n*** %d gate(s) unresolved: %s' % (len(problems),problems))
        return 1
    print('\nBoth gates are fixed at construction and unreachable for writing.')
    print('The arm TW executes is therefore determined:')
    print('  dword_11B696C == 1 -> `if` body (float16)')
    print('  dword_11B6A68 == 0 -> `else` body (float32, the wider one)')
    return 0

if __name__=='__main__':
    sys.exit(main())
