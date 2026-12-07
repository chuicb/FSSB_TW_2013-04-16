#!/usr/bin/env python3
"""Derive P2P payload lengths from CPacketComposer write calls.

Method (see AUDIT-inventory.md §14):
 1. Locate every `possible_ctor_or_dtor_0(v, N)` construction site.
 2. Read the writer-call widths between the construction and the hand-off.
 3. Resolve the gate to the arm TW actually takes, plus every unconditional
    write before and after it:
        dword_11B696C (m_Udpsizepacking) is constructor-set to 1
          -> `if (dword_11B696C != 0)` is TRUE  -> count the `if` body
        dword_11B6A68 (opt_idx_158)       is constructor-set to 0
          -> `if (dword_11B6A68 != 0)` is FALSE -> count the `else` body
    Both gates appear ONLY in the `!= 0` form, so this is unambiguous.
 4. Compare against the volume's documented "Active TW Payload Length".
    Opcodes with several TX builders may legitimately disagree; those are
    reported in the `impls disagree` bucket, not as length mismatches.

Pitfalls this encodes, all of which produced wrong answers before:
 - the function index must include `// [PyClassInformer]` bodies, not just
   `//----- (VA)` markers (5,782 functions are only reachable the first way);
 - hex keys must be zfilled to 8 chars ('C6F800' -> '00C6F800');
 - the gate has TWO arms; count the one TW takes, not both (see step 3);
 - writes BEFORE the gate and AFTER the else-block are unconditional --
   dropping the tail is what made 28 opcodes look like documentation gaps
   between Pass 38 and Pass 62 (only `8` of those gaps were multiples of 4,
   which is the giveaway: a dropped tail is 1- and 4-byte writes, not a
   clean float16->float32 width change);
 - the writer table must be complete (00C6F880 was once missing);
 - writes whose size is a call-site argument, not a function constant
   (00C6F530 == memcpy, 3rd arg Size), are counted from the literal argument;
   Call sites whose Size is NOT a literal are collected and now PRINTED as
   the uncounted residual: `1101` (fn 0x00A30000, two `sub_C6F530` calls) is
   the stage blob L_s and per-lobby L_p of the documented formula
   `40 + L_s + sum(4 + L_p)`; `1244` (fn 0x00A4C900, two `sub_C6F0E0`
   decomposer reads inside a TX window) is the echo builder that opens a
   composer, reads two bytes of the incoming frame, stashes one in this+64
   and emits zero composer writes. The expected residual is 4 writer calls;
   `--expect-uncounted N` exits 1 when the count drifts.
 - a `for ( i = 0; i < CONST; ++i )` around writer calls multiplies the body by
   CONST -- 6621's 48 B is 6 x 8 B of straight-looking loop code;
 - ZERO-WRITE builders are reported, not dropped; an opcode with an empty
   Peer builder and a 4-byte Host relay has TWO builders and must be seen
   from both sides.

The Pass-97 derivation also fixes the per-opcode span: the previous code
anchored every ctor match to the FIRST ctor in the function, so a function
with two ctor calls (sub_A15760: 20005 then 6708) reported the 20005 span
for BOTH opcodes -- the 6708 "4 bytes" was really the 20005 Ping's write.
"""
import re,json,glob,sys,bisect

SRC='FreeStyleU_DEVM.exe.c'
def writer_widths(src):
    W={}
    for m in re.finditer(r'//----- \((00C6F[0-9A-Fa-f]{3})\)[^\n]*\n([^\n]*)\n\{',src):
        va=m.group(1).upper(); s=m.end()-1
        d=0; body=None
        for j in range(s,len(src)):
            if src[j]=='{': d+=1
            elif src[j]=='}':
                d-=1
                if d==0: body=src[s:j+1]; break
        if not body or '16388' not in body: continue
        mm=(re.search(r'16388\)\]\s*\+\s*(\d+)',body) or
            re.search(r'16388\)\s*\+\s*(\d+)',body) or
            re.search(r'16388\)\s*\+=\s*(\d+)',body))
        if mm: W[va]=int(mm.group(1))
    return W

def brace(s,i):
    j=s.find('{',i)
    if j<0: return '',len(s)
    d=0
    for k in range(j,len(s)):
        if s[k]=='{': d+=1
        elif s[k]=='}':
            d-=1
            if d==0: return s[j:k+1],k+1
    return s[j:],len(s)

def derive(src,L,W):
    bounds=[];va_at={}
    for i,l in enumerate(L):
        m=re.match(r'//----- \(([0-9A-Fa-f]{8})\)',l)
        if m: bounds.append(i+1); va_at[i+1]=m.group(1).upper()
    by=lambda n: W.get(n[4:].upper().zfill(8))
    out={}
    for m in re.finditer(r'possible_ctor_or_dtor_0\(\s*\w+\s*,\s*(\d+)\s*\)',src):
        ln=src.count('\n',0,m.start())+1
        k=bisect.bisect_right(bounds,ln)-1
        if k<0: continue
        va=va_at[bounds[k]]; b=bounds[k]; e=bounds[k+1] if k+1<len(bounds) else len(L)
        f_start = sum(len(l)+1 for l in L[:b-1])
        t='\n'.join(L[b-1:e])
        op=int(m.group(1))
        # anchor the span to THIS ctor match, not the first one in the
        # function: shift the match into function-local coordinates.
        rel = m.start() - f_start
        cend = rel + len(m.group(0))
        rest=t[cend:]
        # ---- gate handling, corrected Pass 63 -------------------------------
        # Two independent bugs lived here and together produced every one of the
        # 28 phantom "gated" mismatches in AUDIT-inventory 14.4:
        #
        #  1. ARM CHOICE.  The code always took the `if` branch.  But the two
        #     gates have OPPOSITE live arms: m_Udpsizepacking (dword_11B696C) is
        #     constructor-set to 1, so `if (dword_11B696C != 0)` is TRUE; while
        #     opt_idx_158 (dword_11B6A68) is constructor-set to 0, so
        #     `if (dword_11B6A68 != 0)` is FALSE and TW runs the `else` arm.
        #     The `else` arm is the float32 (wider) one, which is why every
        #     6A68-gated opcode came out "derived < documented".
        #  2. TAIL DROPPED.  Writes after the whole if/else were parsed into
        #     `tail` and then never counted, so unconditional trailing fields
        #     were silently omitted.  This is why the gaps were not multiples of
        #     4 (a pure float16->float32 swap would move by 2 per field, and
        #     pairs by 4); the dropped tails are 1- and 4-byte writes.
        #
        # Live arms, from the Pass-42 constructor constants:
        #     dword_11B696C == 1  ->  take the `if` body
        #     dword_11B6A68 == 0  ->  take the `else` body
        gate=re.search(r'if\s*\(\s*(!?)\s*(dword_11B696C|dword_11B6A68)\s*(!=\s*0|==\s*0)?\s*\)',rest)
        if gate:
            pre=rest[:gate.start()]
            blk,after=brace(rest,gate.end())
            tail=rest[after:]
            eblk=''
            em=re.match(r'\s*else\b',tail)
            if em:
                eblk,a2=brace(tail,em.end()); tail=tail[a2:]
            var=gate.group(2)
            if var=='dword_11B696C':
                arm=blk          # constructor value 1 -> `!= 0` is TRUE
            else:
                arm=eblk         # constructor value 0 -> `!= 0` is FALSE
            seq=pre+arm+tail
        else:
            seq=rest
        stop=len(seq)
        for p in (r'possible_ctor_or_dtor_2',r'sub_A1A8D0'):
            mm=re.search(p,seq)
            if mm: stop=min(stop,mm.start())
        seq=seq[:stop]
        # Structural invariant: a composer window must never contain another
        # composer ctor. The Pass-97 span fix exists because such a window was
        # silently produced and happily "derived" 4 bytes for op 6708.
        if re.search(r'possible_ctor_or_dtor_0\(', seq):
            print('\n*** window for op %d (fn 0x%s) contains another composer ctor; bailing out rather than emitting garbage ***' % (op, va))
            sys.exit(1)
        # Variable-width writers: sub_C6F530(this, Src, Size) is a memcpy whose
        # Size is a call-site argument, not a function constant. Count the
        # literal argument (hex or decimal); anything not a literal stays
        # uncounted and is reported.
        LIT=r'(?:0x[0-9A-Fa-f]+|\d+)'
        def call_width(cm):
            if cm.group(1).upper() != 'SUB_C6F530': return None
            seg=seq[cm.start():cm.start()+260]
            mm2=re.match(r'sub_C6F530\s*\(\s*[^,]{1,80}?,\s*[^,]{1,160}?,\s*('+LIT+r')', seg, re.S)
            return int(mm2.group(1), 0) if mm2 else None
        def body_sum(s):
            tot=0;n=0;unknown=[]
            for cm in re.finditer(r'\b(sub_C6F[0-9A-Fa-f]{3})\s*\(', s):
                v=by(cm.group(1))
                if v is not None: tot+=v; n+=1; continue
                w=call_width(cm)
                if w is not None: tot+=w; n+=1; continue
                unknown.append(cm.group(1))
            return tot,n,unknown
        # Multiply writer calls inside a constant-bound for-loop by the trip
        # count. 6621's payload is 6 x 8 B. Non-constant bounds are counted
        # once and flagged, never silently multiplied.
        tot=0;n=0;unknown=[];undecidable=0
        pos=0
        for fm in re.finditer(r'for\s*\([^)]{0,200}?;\s*\w+\s*<\s*('+LIT+r')\s*;[^)]{0,80}?\)\s*\{', seq):
            pre=seq[pos:fm.start()]
            p_tot,p_n,p_unk=body_sum(pre); tot+=p_tot; n+=p_n; unknown+=p_unk
            body,after_end = brace(seq, fm.end()-1)
            b_tot,b_n,b_unk=body_sum(body)
            trip=int(fm.group(1), 0)
            tot += b_tot*trip; n += b_n*trip
            if b_unk: unknown.append(b_unk[0])
            pos = after_end
        rem=seq[pos:]
        r_tot,r_n,r_unk=body_sum(rem); tot+=r_tot; n+=r_n; unknown+=r_unk
        # Loop counts are constants in the listing; record them so an
        # op whose writes sit inside `for (...)` can be distinguished from
        # straight-line code -- the sum of a loop body's writes over-counts
        # nothing, but ALSO under-counts by the trip count, and a 6621-shaped
        # mismatch is only decidable with both.
        loops=re.findall(r'for\s*\([^;]{0,120};[^;]{0,120}<\s*(\d+)\s*;', t)
        varbranch=False
        for bm in re.finditer(r'if\s*\(', seq):
            # depth-aware: find the closing paren of this condition
            depth=0; j=bm.end()-1
            while j < len(seq):
                c=seq[j]
                if c=='(': depth+=1
                elif c==')':
                    depth-=1
                    if depth==0: break
                j+=1
            cond=seq[bm.end():j]
            if re.search(r'dword_11B696C|dword_11B6A68', cond): continue  # known gates
            after=seq[j+1:j+64]
            km=re.match(r'\s*\{', after)
            if not km: continue
            blk,_=brace(seq, j)
            bt,bn,_ = body_sum(blk)
            if bn: varbranch=True; break
        out.setdefault(op,[]).append({'fn':va,'bytes':tot,'writes':n,'loops':loops,
                                      'unknown':unknown,'undecidable':varbranch})
    return out

def documented():
    docs=''
    for f in glob.glob('docs/protocol/0*.md'): docs+=open(f,encoding='utf-8').read()
    def get(op):
        m=re.search(r'###\s+P2P\s+`'+str(op)+r'`(.{0,1200})',docs,re.S)
        if not m: return None,None
        b=m.group(1)
        mm=re.search(r'Active TW Payload Length:\**\s*`(\d+)`',b[:400])
        g=('opt_idx_158' if 'dword_11B6A68' in b else
           'm_Udpsizepacking' if 'dword_11B696C' in b else 'none')
        return (int(mm.group(1)) if mm else None),g
    return get

def main():
    src=open(SRC,encoding='utf-8',errors='replace').read()
    W=writer_widths(src)
    print(f'writer functions: {len(W)}')
    out=derive(src,src.split('\n'),W)
    get=documented()
    agree=[];mism=[];nodoc=[];dis=[];und=[]
    for op in sorted(out):
        entries=out[op]
        if any(e.get('undecidable') for e in entries):
            und.append((op, [(e['fn'],e['bytes'],e['writes']) for e in entries])); continue
        vals={x['bytes'] for x in entries}
        dl,g=get(op)
        if len(vals)>1: dis.append((op,sorted(vals),dl,g)); continue
        dv=vals.pop()
        if dl is None: nodoc.append((op,dv,g)); continue
        (agree if dl==dv else mism).append((op,dv,dl,g))
    print(f'opcodes derived   : {len(out)}')
    print(f'  agree with doc  : {len(agree)}')
    print(f'  differ          : {len(mism)}')
    print(f'  no doc length   : {len(nodoc)}')
    print(f'  impls disagree  : {len(dis)}')
    print(f'  undecidable arm : {len(und)}')
    for op, lens, dl, g in sorted(dis):
        print(f'    op {op:<6} builders give {lens}  doc={dl}  gate={g}')
    import collections
    print('  differ by gate  :',dict(collections.Counter(r[3] for r in mism)))
    # the four buckets must account for every derived opcode -- a silent
    # arithmetic break here is what let "31" survive in the audit text while
    # the tool reported 32. Assert the identity and the gate split.
    # A deriver that agrees with nothing is broken, not a finding. pe-all-builders
    # has this guard; this tool did not, so a wholesale parse failure would have
    # printed "agree 0" and exited 0 -- the exact shape of a green run over
    # nothing. (Found by mutation testing, Pass 80.)
    if len(out) and not agree:
        print('\n*** zero agreements -- the deriver is broken, not the volumes ***')
        return 1
    total_check = len(agree)+len(mism)+len(nodoc)+len(dis)+len(und)
    if total_check != len(out):
        print('\n*** BUCKET TOTAL %d != %d derived opcodes ***'
              % (total_check, len(out)))
        return 1
    gated = sum(1 for r in mism if r[3] != 'none')
    if gated + len([r for r in mism if r[3] == 'none']) != len(mism):
        print('\n*** gate split does not sum to the difference count ***')
        return 1
    print('  buckets sum to %d derived opcodes (identity holds)' % total_check)
    print('  documented split: %d gated + %d non-gated = %d'
          % (gated, len(mism)-gated, len(mism)))
    ng=[r for r in mism if r[3]=='none']
    if ng:
        print('\nnon-gated differences (inspect these):')
        for r in sorted(ng): print(f'  op {r[0]:<6} derived {r[1]:<4} doc {r[2]}')
    for op, det in und:
        print(f'    op {op:<6} arm-dependent  {det}')
    total_unknown = sum(len(e['unknown']) for entries in out.values() for e in entries)
    print('\n=== uncounted non-literal widths (RX-family reads and runtime-width memcpys)')
    print('  writer calls in composer windows whose size is not a literal: %d' % total_unknown)
    for op in sorted(out):
        for e in out[op]:
            if e['unknown']:
                print('    op %-6s fn 0x%s  %dx %s' % (op, e['fn'], len(e['unknown']), ', '.join(e['unknown'])))
    if '--expect-uncounted' in sys.argv:
        want = int(sys.argv[sys.argv.index('--expect-uncounted') + 1])
        if total_unknown != want:
            print('\n*** uncounted writes = %d, expected %d ***' % (total_unknown, want))
            return 1
        print('  expectation met: %d uncounted' % total_unknown)

    if '--explain' in sys.argv:
        print('\nper-builder detail for the unresolved ops:')
        for op in (6619,6621,6704,6708,1027,1031,20005):
            for e in out.get(op, []):
                print(f'  op {op:<6} fn 0x{e["fn"]}  writes={e["writes"]}  bytes={e["bytes"]}  loops={e.get("loops")}')
    return 0

if __name__=='__main__': sys.exit(main())
