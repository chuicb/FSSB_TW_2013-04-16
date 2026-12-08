#!/usr/bin/env python3
"""Cross-check P2P payload lengths between the TX writer path and the RX reader path.

Why this exists
---------------
`payload-length-derive.py` compares TX-derived lengths against the documented
"Active TW Payload Length". That is necessary but not sufficient: a TX table and
the prose length could be wrong together, in the same direction, and the check
would still pass. This tool removes the documentation from the loop entirely and
compares two INDEPENDENT code paths:

    TX: sub_C6F6xx / sub_C6F5C0 ...   writer widths from the composer cursor
    RX: sub_C6F0E0 / sub_C6F140 ...   reader widths from the reader cursor

The reader widths are not copied from the writer table -- they are measured from
each reader's cursor increment, `*(this + 4097) += N`, which is how many bytes
that call consumes from the frame. The two families are separate functions in
the binary; agreement between them is therefore real evidence, and disagreement
localises a real bug on one side.

Method
------
 1. writer_widths(): reuses payload-length-derive.py's table (cursor @16388).
 2. reader_widths(): scraped here, cursor @4097, including the `++` form (=1).
 3. Gate resolution is the Pass-63 rule: dword_11B696C == 1 -> `if` body,
    dword_11B6A68 == 0 -> `else` body. Both are only ever written `!= 0`.
 4. TX totals come from each `possible_ctor_or_dtor_0(vN, op)` function.
    RX totals come from the decomposers the volume names under that opcode's
    "Decomposer" lines -- located by VA, then sliced from the listing.
 5. Report per-opcode agreement, and fail if any opcode has zero agreeing
    decomposers.
 6. An opcode with two TX builders of DIFFERENT length (`1027`, `1031`) is
    excluded from the "all builders confirmed" headline, but since Pass 121 it
    is NOT excluded from checking: the RX figure(s) must still agree with at
    least one TX arm, and at least one decomposer must be found. Silence is a
    failure, not a pass.

Pitfalls encoded (all of these produced wrong results before):
 - Do NOT bound a section regex with `{0,N}`: the bounded quantifier satisifies
   before the `(?=\\n###)` lookahead is tried, so it silently over-reads into the
   next section. Use `(?:(?!\\n)###)[\\s\\S])*`. This made opcode 1009 report
   opcode 1011's decomposer (13 vs 24) and looked like a documentation error.
 - Slice a function as L[b-1 : e-1]; `e` is the next marker's line index, so
   `L[b-1:e]` includes one line of the following function.
 - The TX counter must use the writer table and the RX counter the reader table.
   Using one table for both silently yields all-zero TX lengths.
 - `float16` occupies 2 bytes on the wire (reader sub_C6F140 reads a uint16 and
   then unpacks via sub_A424B0); it is not a 4-byte read.
"""
import re, bisect, glob, sys, importlib.util, os

HERE=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe.c')

def load_derive():
    spec=importlib.util.spec_from_file_location(
        'pld', os.path.join(HERE,'payload-length-derive.py'))
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def reader_widths(src):
    """Reader width = bytes consumed from the frame, from the cursor increment."""
    R={}
    for m in re.finditer(r'//----- \((00C6F[0-9A-Fa-f]{3})\)[^\n]*\n[^\n]*\n\{',src):
        va=m.group(1).upper(); s=m.end()-1; d=0; body=None
        for j in range(s,len(src)):
            if src[j]=='{': d+=1
            elif src[j]=='}':
                d-=1
                if d==0: body=src[s:j+1]; break
        if not body or '4097' not in body: continue
        inc=re.search(r'\*\(this \+ 4097\) \+= (\d+)',body)
        if inc: R[va]=int(inc.group(1)); continue
        if re.search(r'\(\*\(this \+ 4097\)\)\+\+',body): R[va]=1
    return R

def split_functions(src):
    L=src.split('\n'); bounds=[]; va_at={}
    for i,l in enumerate(L):
        m=re.match(r'//----- \(([0-9A-Fa-f]{8})\)',l)
        if m: bounds.append(i+1); va_at[i+1]=m.group(1).upper()
    return L,bounds,va_at

def main():
    if not os.path.exists(SRC):
        print('missing listing:',SRC); return 2
    src=open(SRC,encoding='utf-8',errors='replace').read()
    pld=load_derive()
    W=pld.writer_widths(src); R=reader_widths(src)
    L,bounds,va_at=split_functions(src)
    byw=lambda n: W.get(n[4:].upper().zfill(8))
    byr=lambda n: R.get(n[4:].upper().zfill(8))

    def text_of(va):
        for k,b in enumerate(bounds):
            if va_at[b]==va:
                e=bounds[k+1] if k+1<len(bounds) else len(L)
                return '\n'.join(L[b-1:e-1])      # exclusive of next marker
        return None

    def gate(rest):
        g=re.search(r'if\s*\(\s*(dword_11B696C|dword_11B6A68)\s*!=\s*0\s*\)',rest)
        if not g: return None
        var=g.group(1); pre=rest[:g.start()]
        blk,after=pld.brace(rest,g.end()); tail=rest[after:]; eb=''
        em=re.match(r'\s*else\b',tail)
        if em: eb,a2=pld.brace(tail,em.end()); tail=tail[a2:]
        arm = blk if var=='dword_11B696C' else eb
        return pre,arm,tail

    def tally(s,table):
        t=0
        for c in re.finditer(r'\b(sub_C6F[0-9A-Fa-f]{3})\s*\(',s):
            v=table(c.group(1))
            if v: t+=v
        return t

    # --- TX side
    tx={}
    for m in re.finditer(r'possible_ctor_or_dtor_0\(\s*\w+\s*,\s*(\d+)\s*\)',src):
        op=int(m.group(1))
        ln=src.count('\n',0,m.start())+1
        k=bisect.bisect_right(bounds,ln)-1
        if k<0: continue
        b=bounds[k]; e=bounds[k+1] if k+1<len(bounds) else len(L)
        t='\n'.join(L[b-1:e-1])
        c0=re.search(r'possible_ctor_or_dtor_0\(\s*\w+\s*,\s*\d+\s*\)',t)
        g=gate(t[c0.end():])
        if not g: continue
        pre,arm,tail=g
        tx.setdefault(op,set()).add(tally(pre,byw)+tally(arm,byw)+tally(tail,byw))

    # --- docs: map opcode -> named decomposer VAs
    docs=''
    for f in sorted(glob.glob(os.path.join(HERE,'..','0*.md'))):
        docs+=open(f,encoding='utf-8').read()

    pairs=[]; no_rx=[]; rx_spread=[]; multi_tx=[]; excluded_fail=[]

    def rx_figures(op):
        """Decomposer VAs named in the op's P2P section, with RX arm totals."""
        m=re.search(r'###\s+P2P\s+`'+str(op)+r'`(?:(?!\n###)[\s\S])*',docs)
        if not m: return None
        vas=[]
        for line in m.group(0).split('\n'):
            if 'ecomposer' in line:
                for x in re.findall(r'0x(00[0-9A-F]{6})',line):
                    if x.upper() not in vas: vas.append(x.upper())
        got=[]
        for va in vas:
            t=text_of(va)
            if not t or ('sub_C6F0E0' not in t and 'sub_C6F140' not in t): continue
            g=gate(t)
            if not g: continue
            pre,arm,tail=g
            tot=tally(pre,byr)+tally(arm,byr)+tally(tail,byr)
            if tot: got.append((va,tot))
        return got

    for op in sorted(tx):
        # An opcode with two TX builders of DIFFERENT length cannot be paired against
        # a single RX figure. This was a bare `continue` until Pass 81, which made the
        # 30-of-32 coverage gap invisible in the output - the same "computed and then
        # discarded" shape as the unprinted impls-disagree list.
        #
        # Pass 121: the exclusion still applies to the "all confirmed" headline, but
        # the RX side is no longer ignored. The decomposers the volume names are
        # measured, and the opcode FAILS if none is found or none of their figures
        # agrees with at least one TX arm. Silence is not a pass.
        got = rx_figures(op)
        if len(tx[op])!=1:
            multi_tx.append((op, sorted(tx[op])))
            if not got:
                excluded_fail.append('op %d: no decomposer evidence found for the two TX builders %s'
                                     % (op, sorted(tx[op])))
                continue
            if not any(tot in tx[op] for _,tot in got):
                excluded_fail.append('op %d: RX figures %s agree with NONE of the TX arms %s'
                                     % (op, sorted({tot for _,tot in got}), sorted(tx[op])))
            continue
        tv=next(iter(tx[op]))
        if got is None: continue   # no P2P section documented for this opcode
        if not got: no_rx.append(op); continue
        if len({x[1] for x in got})>1: rx_spread.append((op,sorted({x[1] for x in got})))
        for va,tot in got: pairs.append((op,tv,tot,va))

    ok=[p for p in pairs if p[1]==p[2]]; bad=[p for p in pairs if p[1]!=p[2]]
    ops_ok={p[0] for p in ok}; ops_all={p[0] for p in pairs}

    print('reader functions          : %d' % len(R))
    print('writer functions          : %d' % len(W))
    print('gated TX opcodes          : %d' % len(tx))
    print('TX/RX pairs compared      : %d' % len(pairs))
    print('  TX length == RX length  : %d' % len(ok))
    print('  TX length != RX length  : %d' % len(bad))
    print('opcodes with a decomposer : %d' % len(ops_all))
    print('  opcode confirmed by RX  : %d' % len(ops_ok))
    if rx_spread:
        print('opcodes whose decomposers disagree with each other:')
        for op,vals in rx_spread: print('   op %-6s %s' % (op,vals))
    for p in bad[:20]: print('  MISMATCH op %-6s tx %-4s rx %-4s %s' % p)
    if multi_tx:
        print('opcodes EXCLUDED (two TX builders of different length):')
        for op,vals in multi_tx: print('   op %-6s tx lengths %s' % (op,vals))
    if no_rx: print('  no decomposer found for:',no_rx)
    if multi_tx:
        for op, lens in multi_tx:
            got=rx_figures(op) or []
            figs=sorted({tot for _,tot in got})
            match=sorted({tot for _,tot in got if tot in set(lens)})
            print('excluded multi-TX op %-6s tx arms %s  RX figures %s  RX matches arm(s) %s'
                  % (op, lens, figs, match))

    if excluded_fail:
        print('\n*** excluded multi-TX opcodes failed their RX evidence check:')
        for x in excluded_fail: print('    '+x)
        return 1
    if not pairs:
        print('\n*** ZERO pairs compared -- the doc lookup is broken, not the code. ***')
        print('    A confident zero is not evidence; refusing to report success.')
        return 1
    missing=ops_all-ops_ok
    if missing:
        print('\n*** %d gated opcodes have no decomposer agreeing with TX: %s'
              % (len(missing),sorted(missing)))
        return 1
    if bad:
        print('\n*** %d TX/RX pairs disagree' % len(bad)); return 1
    print('\nAll %d gated opcodes confirmed by an independent RX decomposer.'
          % len(ops_ok))
    return 0

if __name__=='__main__':
    sys.exit(main())
