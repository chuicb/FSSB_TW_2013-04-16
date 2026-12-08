#!/usr/bin/env python3
"""Derive payload lengths for EVERY P2P builder from machine code, gated or not.

Why this exists
---------------
`pe-call-sequence.py` covers the 32 gated opcodes. The remaining builders were
still measured only from the IDA listing, so the "no link passes through the
listing" claim in AUDIT-inventory 39.4 held for the gated set and not beyond.
This tool extends the machine-code method to every builder, including the ones
with no gate at all.

Method
------
Each builder is delimited by its own composer session:

    call possible_ctor_or_dtor_0   (0xC6F3E0)   <- session opens
    ... writer calls ...
    call possible_ctor_or_dtor_2   (0xC6F460)   <- session closes

Between those two addresses:

  * NO gate  -> the length is every writer call in the range.
  * a gate   -> count the pre-gate calls plus the arm TW takes
                (dword_11B696C == 1 -> `if` body; dword_11B6A68 == 0 -> `else`).

The ctor_2 address is a HARD UPPER BOUND. Builders sit back to back, and a
join-point search without that bound runs into the next function.

What this does not attempt
--------------------------
Four opcodes have lengths that depend on runtime data (a loop count, a slot
count, a string length, a header-only form). Machine code yields their FIXED
part, which is not their documented length, so they are excluded from the
agreement count and listed separately rather than counted as mismatches:
1300 (2+2*slotCount), 6621 (a 6-iteration loop), 6704, 6708 (header-only).

Exit 0 = every fixed-length builder matches its documented length.
"""
import subprocess, re, bisect, glob, sys, os

HERE=os.path.dirname(os.path.abspath(__file__))
EXE=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe')
LISTING=os.path.join(HERE,'..','..','..','FreeStyleU_DEVM.exe.c')
BASE=0x00400000

W={0xC6F580:2,0xC6F5C0:2,0xC6F600:2,0xC6F640:1,0xC6F680:1,0xC6F6C0:4,
   0xC6F700:4,0xC6F740:4,0xC6F780:4,0xC6F7C0:4,0xC6F800:4,0xC6F840:4,
   0xC6F880:4,0xC6F8C0:1}
# `sub_C6F530(composer, src, len)` is a variable-length memcpy, not a fixed writer.
# Pass 126: it was simply absent from W, so every call to it was dropped from the
# length instead of being counted. That is what made 6633 report 4 B for a
# documented 2/19 B (the `0x0F` push in its if-arm, 15 B, vanished).
MEMCPY=0xC6F530
CTOR0=0xC6F3E0; CTOR2=0xC6F460
G_6A68=0x011B6A68; G_696C=0x011B696C
# documented as a formula / bounded above by runtime data
VARIABLE={1300:'2+2*slotCount', 6621:'6-iteration loop', 6704:'runtime',
          6708:'header-only'}

def disasm(va,span=0x600):
    return subprocess.run(['objdump','-D','-b','binary','-m','i386',
                           '--adjust-vma=%d'%BASE,
                           '--start-address=%d'%va,'--stop-address=%d'%(va+span),
                           EXE], capture_output=True,text=True).stdout

def calls(t):
    return [(int(m.group(1),16),int(m.group(2),16)) for m in re.finditer(
        r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*call\s+0x([0-9a-f]+)',t)]

def memcpy_len(lines, call_addr, lo, hi):
    """Constant pushed as the memcpy length, or None if it is not a literal."""
    last = None
    for l in lines:
        m = re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*push\s+\$0x([0-9a-f]+)', l)
        if not m: continue
        a = int(m.group(1), 16)
        if lo < a < call_addr:
            last = int(m.group(2), 16)
    return last

def simple_arms(lines, c0, c2, sizes):
    """Candidate fixed lengths when the session branches only on its OWN arguments.

    Machine code cannot say which arm runs (`if ( a2 == 1 )` is a payload-shape
    switch the caller decides), so the honest answer is the SET of arms.

    One `jcc target` inside the session: the arm body (jcc..target) may or may not
    run, so the set is {before, before+arm+tail}. Zero branches: one plain sum.
    Two or more, or a target outside the session: one plain sum, and the
    `builders disagree` bucket catches a shape that then fails the volume.
    """
    plain = sum(sizes.values())
    brs = []
    for l in lines:
        m = re.match(r'\s*([0-9a-f]+):', l)
        if not m: continue
        a = int(m.group(1), 16)
        if not (c0 < a < c2): continue
        if re.search(r'\b(j(e|ne|a|ae|b|be|z|nz|g|ge|l|le))\s+0x', l):
            tgt = int(re.search(r'\b\w+\s+0x([0-9a-f]+)', l).group(1), 16)
            if c0 < tgt < c2:
                brs.append((a, tgt))
    if len(brs) != 1:
        # Pass 126: with 0 or >=2 branches the model cannot say which arm runs, so
        # the answer is "unknown", NOT "the plain sum". Returning the sum read as a
        # definite length and produced a phantom mismatch for 6633 (4 B).
        return [None] if len(brs) == 0 else [plain]
    ja, jt = brs[0]
    pre  = sum(v for a, v in sizes.items() if a < ja)
    arm  = sum(v for a, v in sizes.items() if ja < a < jt)   # may be skipped
    post = sum(v for a, v in sizes.items() if a >= jt)       # always runs
    # Two arms exist and both are needed:
    #   jcc -> SKIP : the conditional body sits in (ja, jt) and may not run
    #                 (6633: `if ( a2 == 1 )` writes 15+1+1 B, else nothing)
    #   jcc -> JOIN : the conditional work sits at/after jt and may be fallen into
    #                 (1102/1244/6619: `if (x) memset(...); send();`)
    # Computing "the arm runs" as pre+tail is WRONG in the second shape, because
    # tail is post itself -- that collapsed the set to {pre, pre+post} and lost the
    # `4` arm. The always-run tail must be in both arms, and only `arm` varies.
    return sorted({pre + arm + post, pre + post})

def length(va):
    """(bytes, has_gate) or (None, None)."""
    t=disasm(va); cs=calls(t); lines=t.split('\n')
    # A function may open several sessions; the 1-argument form `ctor_0(v)` is a
    # different overload that carries no opcode. Pass 127: taking the FIRST ctor_0
    # matched that overload in sub_A46110 / sub_A15760 / sub_A31960, so the session
    # boundaries landed on the wrong pair and 6600 / 20005 were reported as "not a
    # composer-session builder" when both are ordinary ones.
    c0=next((a for a,tg in cs if tg==CTOR0), None)
    if c0 is None: return None,None
    c2=next((a for a,tg in cs if tg==CTOR2 and a>c0), None)
    if c2 is None: return None,None
    inrange=[(a,tg) for a,tg in cs if c0<a<c2 and (tg in W or tg==MEMCPY)]
    # size of one writer call; a memcpy contributes the literal length it was
    # handed, and is unresolvable (0) when that length is not a constant.
    sizes={}
    for a,tg in inrange:
        if tg in W:
            sizes[a]=W[tg]
        else:
            n=memcpy_len(lines,a,c0,c2)
            # A memcpy whose length operand is not a literal has no fixed size;
            # the whole session then has no fixed length. Recording it as 0 would
            # invent a 0 B arm -- that is what produced the phantom [0, 2] / [0, 4]
            # arms for 1244 / 6619 / 1102.
            if n is None:
                return None, None
            sizes[a]=n
    gate=None; ga=None; je=None; jt=None
    for l in lines:
        m=re.match(r'\s*([0-9a-f]+):',l)
        if not m: continue
        a=int(m.group(1),16)
        if not (c0<a<c2): continue
        if 'cmpl' in l and ('0x11b6a68' in l or '0x11b696c' in l):
            gate = G_6A68 if '0x11b6a68' in l else G_696C; ga=a
        elif gate is not None and ga is not None and a>ga and re.search(r'\bje\s+0x',l):
            je=a; jt=int(re.search(r'\bje\s+0x([0-9a-f]+)',l).group(1),16); break
    if gate is None:
        # A builder may still branch on its OWN arguments (`if ( a2 == 1 )`), which
        # is a payload-shape switch, not an opt-index gate. Machine code cannot say
        # which arm runs, so report the set of arms instead of silently summing one.
        arms = simple_arms(lines, c0, c2, sizes)
        if len(arms) > 1:
            return arms, False
        return sum(sizes[a] for a,_ in inrange), False
    pre=[sizes[a] for a,_ in inrange if a<ga]
    # The `jmp` that ends the if arm. The if body is (je, jmp_addr) -- NOT
    # (je, join). Using the jmp TARGET as the boundary lets the else body in,
    # because the else body sits between the jmp instruction and its target.
    # That is what made 1001 report 21 (3 pre + 18) for a documented 9.
    jmp_addr=None; join=None
    for l in lines:
        m=re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*jmp\s+0x([0-9a-f]+)',l)
        if m:
            a=int(m.group(1),16)
            if je<a<c2: jmp_addr=a; join=int(m.group(2),16); break
    ub=lambda a:(c2 is None or a<c2)
    ifb=[sizes[a] for a,_ in inrange if je<a<(jmp_addr or c2) and ub(a)]
    els=[sizes[a] for a,_ in inrange if a>=jt and ub(a) and (join is None or a<join)]
    arm=els if gate==G_6A68 else ifb
    return sum(pre+arm), True

def doc_arms(op, docs):
    """Every length the volume states for this opcode, as a sorted set.

    Pass 126: `doc()` takes only the FIRST number on the `Active TW Payload Length`
    line. Seven builders legitimately have two or three arms (per-builder tables),
    and a single-number read cannot notice a wrong or missing arm. This collects
    the whole line so the multi-arm bucket is checked as a set, not just counted.
    """
    m = re.search(r'###\s+P2P\s+`' + str(op) + r'`(?:(?!\n###)[\s\S])*', docs)
    if not m: return None
    ln = re.search(r'Active TW Payload Length:([^\n]*)', m.group(0))
    if not ln: return None
    # `**\`19\` B**` puts a backtick and emphasis between the number and `B`.
    return sorted({int(x) for x in
                   re.findall(r'(?<![\w.])(\d+)[`*]*\s*B(?![A-Za-z0-9])', ln.group(1))})

def _one(op):
    """Debug helper: `python3 pe-all-builders.py <opcode>`.

    Pass 127: this re-implemented the length logic inline and drifted from
    `length()` -- it summed both gate arms (22 for `1019`) while `length()` returns
    the 13 B TW arm. It now calls `length()` so the helper can never disagree with
    the tool.
    """
    src = open(LISTING, encoding='utf-8', errors='replace').read()
    Ls = src.split('\n'); bounds = []; va_at = {}
    for i, l in enumerate(Ls):
        mm = re.match(r'//----- \(([0-9A-Fa-f]{8})\)', l)
        if mm: bounds.append(i + 1); va_at[i + 1] = mm.group(1).upper()
    import bisect as B
    found = False
    for mm in re.finditer(r'possible_ctor_or_dtor_0\(\s*\w+\s*,\s*(\d+)\s*\)', src):
        if int(mm.group(1)) != op:
            continue
        found = True
        ln = src.count('\n', 0, mm.start()) + 1
        va = int(va_at[bounds[B.bisect_right(bounds, ln) - 1]], 16)
        r, gated = length(va)
        print('fn %08X  length=%s  gated=%s' % (va, r, gated))
    if not found:
        print('op %d has no literal ctor_0 site (see the buckets in a full run)' % op)
    return 0

# Documented arms that only an echo builder can produce. Each entry is
# (arm bytes, function that composes it, why the literal scan cannot see it).
ECHO_ARMS = {
    # Vol 08 6633: Host-Client -> CLogicLayer_Host is 2/19 B (sub_9848B0, literal);
    # CLogicLayer_Host -> All PlayGround Peers is 0 B, and that path re-stamps the
    # opcode it received (`v2 = sub_C6EFF0(a2)` then ctor_0(v14, v2)), so the
    # opcode never appears as a literal in that function.
    6633: [(0, 'sub_A580D0', 'opcode re-stamped from sub_C6EFF0(a2)')],
}

def split_args(s):
    """Split a C argument list on top-level commas."""
    depth = 0; args = []; cur = ''
    for ch in s:
        if ch == ',' and depth == 0:
            args.append(cur.strip()); cur = ''; continue
        if ch == '(': depth += 1
        elif ch == ')': depth -= 1
        cur += ch
    args.append(cur.strip())
    return args

def ctor0_sites(src):
    """Every `possible_ctor_or_dtor_0(...)` call as (function VA, opcode expr).

    Pass 127: matching `ctor_0(ident, op)` textually misses the offset-buffer form
    `ctor_0((char *)v7 + 1, v2)`, which is how two real echo builders pass their
    composer. Parsing with balanced parentheses removes the guessing.
    """
    out = []
    for m in re.finditer(r'possible_ctor_or_dtor_0\(', src):
        i = m.end(); depth = 1; j = i
        while j < len(src) and depth:
            if src[j] == '(': depth += 1
            elif src[j] == ')': depth -= 1
            j += 1
        args = split_args(src[i:j - 1])
        st = src.rfind('//----- (', 0, m.start())
        out.append((src[st + 9: st + 17], args[1] if len(args) > 1 else ''))
    return out

def echo_builders(src):
    """Builders whose opcode arrives at run time: `v = sub_C6EFF0(reader)` then
    `possible_ctor_or_dtor_0(buf, v)`.

    Pass 126 found that these were invisible to a literal-opcode scanner; Pass 127
    found the matcher itself had missed the offset-buffer form, so the census reads
    54, not 52.
    """
    seen = set(); out = []
    for va, opexpr in ctor0_sites(src):
        if not re.fullmatch(r'v\d+', opexpr.split('(')[0].strip()):
            continue
        if va in seen:
            continue
        seen.add(va)
        st = src.rfind('//----- (' + va, 0)
        out.append((int(va, 16), 'sub_C6EFF0' in src[st: st + 1500]))
    return out

# Echo entries proven to be *host rebroadcast* paths rather than passive copies.
ECHO_PROVEN = {
    # Received-1019 handler: reads 7 fields per arm, re-stamps the opcode it
    # received and broadcasts. `reads` counts decompiler calls, so the two-arm
    # gate counts 7 x 2 = 14.
    0xA52CC0: {'op': '1019', 'reads': 14, 'broadcast': 'sub_A57890'},
}

def main():
    if not os.path.exists(EXE):
        print('missing binary:',EXE); return 2
    src=open(LISTING,encoding='utf-8',errors='replace').read()
    L=src.split('\n'); bounds=[]; va_at={}
    for i,l in enumerate(L):
        m=re.match(r'//----- \(([0-9A-Fa-f]{8})\)',l)
        if m: bounds.append(i+1); va_at[i+1]=m.group(1).upper()
    sites={}
    for m in re.finditer(r'possible_ctor_or_dtor_0\(\s*\w+\s*,\s*(\d+)\s*\)',src):
        op=int(m.group(1)); ln=src.count('\n',0,m.start())+1
        k=bisect.bisect_right(bounds,ln)-1
        if k<0: continue
        sites.setdefault(op,set()).add(int(va_at[bounds[k]],16))

    docs=''
    for f in sorted(glob.glob(os.path.join(HERE,'..','0*.md'))):
        docs+=open(f,encoding='utf-8').read()
    def doc(op):
        m=re.search(r'###\s+P2P\s+`'+str(op)+r'`(?:(?!\n###)[\s\S])*',docs)
        if not m: return None
        # Bold-first forms like ``**`19` B**`` put the backtick AFTER the emphasis
        # markers; the old pattern required ``\**`` immediately followed by an
        # optional backtick, so it read None and the opcode landed in a bucket
        # named "no documented length" that contained nothing of the sort.
        mm=re.search(r'Active TW Payload Length:[\s*`]*(\d+)',m.group(0)[:400])
        return int(mm.group(1)) if mm else None

    print('builders found: %d opcodes' % len(sites))
    agree=0; mism=[]; nodoc=[]; multi=[]; var=[]; gated_ok=0; ungated_ok=0; other=[]
    for op in sorted(sites):
        vals=set(); g=None; unknown=False
        for va in sites[op]:
            r,has=length(va)
            if r is None: continue
            for one in (r if isinstance(r, list) else [r]):
                if one is None:
                    unknown = True
                    continue
                vals.add(one)
            g=has
        if op in VARIABLE:
            var.append((op,sorted(vals),VARIABLE[op])); continue
        if not vals or unknown:
            # No ctor_0/ctor_2 session in this builder: some opcodes construct the
            # composer through a different helper pair. Not a length result, and
            # not a mismatch -- reported separately so it is never mistaken for
            # either.
            other.append((op,doc(op))); continue
        if len(vals)!=1:
            multi.append((op,sorted(vals),doc(op))); continue
        tw=next(iter(vals)); d=doc(op)
        if d is None: nodoc.append(op); continue
        if d==tw:
            agree+=1
            if g: gated_ok+=1
            else: ungated_ok+=1
        else:
            mism.append((op,tw,d))

    print('  agree with the volume : %d  (gated %d, ungated %d)'
          % (agree,gated_ok,ungated_ok))
    print('  mismatches            : %d' % len(mism))
    print('  documented as variable: %d %s' % (len(var),[v[0] for v in var]))
    print('  builders disagree     : %d %s' % (len(multi),[m[0] for m in multi]))
    print('  no documented length  : %d %s' % (len(nodoc), nodoc))
    print('  not a composer-session builder: %d %s'
          % (len(other),[o[0] for o in other]))
    for m in mism: print('    MISMATCH op %-6d machine %-4d doc %s' % m)
    multi_bad = []
    for op, vals, d in multi:
        arms = doc_arms(op, docs) or []
        # `vals` is the union over every builder of this opcode, so the volume's
        # arms must all be witnessed by SOME builder; the reverse is not required,
        # because a builder whose session has no fixed write yields no arm at all
        # (see the `unknown` path) while its documented length comes from code
        # outside the session.
        # An arm the literal builders cannot witness may still be real if the
        # opcode is re-emitted from an echo builder (`v = sub_C6EFF0(reader)`),
        # whose length is whatever it was handed. Those arms are reported here
        # rather than silently accepted.
        # An arm the literal builders cannot witness is still real when the opcode
        # is re-emitted through an echo builder (`v = sub_C6EFF0(reader)`), whose
        # length is whatever it was handed. ECHO_ARMS records the one documented
        # case, with the function that produces it, so it is evidence rather than
        # an unexplained exception.
        echo = ECHO_ARMS.get(op, ())
        # Direction 1: every arm the VOLUME states must be witnessed, unless it is
        # an echo arm (see ECHO_ARMS).
        unwitnessed = sorted(set(arms) - set(vals))
        # Direction 2: every NON-ZERO arm the MACHINE found must appear in the
        # volume. Zero arms are excluded because an unresolved memcpy length and an
        # echo re-stamp both legitimately surface as 0 (1244/6619). Without this
        # direction, deleting an arm from the volume is invisible -- that is what
        # the 6633 mutation case proves.
        unstated = sorted(v for v in vals if v and v not in arms)
        ok = (bool(arms)
              and (not unwitnessed or set(unwitnessed) <= {e[0] for e in echo})
              and not unstated)
        if not ok:
            multi_bad.append((op, vals, arms, unwitnessed, unstated))
        if unstated:
            note = '*** machine arm %s absent from volume ***' % unstated
        elif not unwitnessed:
            note = 'arms covered'
        else:
            note = 'arm %s via echo builder %s' % (
                unwitnessed, ', '.join(e[1] for e in ECHO_ARMS[op]))
        print('    MULTI    op %-6d machine %-12s volume %-14s %s'
              % (op, vals, arms, note))
    for m in multi_bad:
        print('    ARMS     op %-6d machine %s volume %s unwitnessed %s unstated %s' % m)

    # Pass 126: the buckets must partition the documented P2P set. Before this the
    # tool printed five totals (106, 93, 4, 5, 2, 2) that nobody added up, and the
    # `5` opcodes with no ctor_0 at all were a silent sixth bucket.
    p2p_doc = {int(m.group(1)) for m in
               re.finditer(r'^###\s+P2P\s+`(\d+)`', docs, re.M)}
    nob = sorted(p2p_doc - set(sites))
    total = (agree + len(var) + len(multi) + len(nodoc) + len(other) + len(nob))
    print('  no ctor_0 builder     : %d %s' % (len(nob), nob))
    eb = echo_builders(src)
    n_echo = sum(1 for _, h in eb if h)
    print('  echo builders (opcode from sub_C6EFF0, not statically known): %d'
          % n_echo)
    other = sorted({v for v, h in eb if not h})
    print('  other variable-opcode functions: %d %s'
          % (len(other), ['%08X' % v for v in other]))
    print('  --- buckets sum to    : %d  (documented P2P opcodes: %d)'
          % (total, len(p2p_doc)))
    # every ECHO_PROVEN entry must actually look like what it claims
    for va, spec in ECHO_PROVEN.items():
        body = src[src.find('//----- (%08X)' % va):]
        body = body[:body.find('//----- (', 10)]
        chk = ('sub_C6EFF0' in body)
        reads = len(re.findall(r'sub_C6F(0E0|140|1A0|260|2C0)\(', body))
        sends = spec['broadcast'] in body
        print('  echo-proven %-8s %08X: re-stamps=%s reads=%d/%d broadcast=%s'
              % (spec['op'], va, chk, reads, spec['reads'], sends))
        if not (chk and reads >= spec['reads'] and sends):
            print('\n*** echo-proven entry %08X no longer matches its claim ***' % va)
            return 1
    if n_echo != 54:
        print('\n*** echo-builder census changed (%d, was 54) ***' % n_echo)
        return 1
    if total != len(p2p_doc) or nob != [1200, 6616, 6706, 6707, 20006]:
        print('\n*** the buckets do not partition the documented P2P set ***')
        return 1

    if agree==0:
        print('\n*** zero agreements -- scan is broken, not the code ***'); return 1
    if mism:
        print('\n*** %d fixed-length builder(s) disagree with the volume' % len(mism))
        return 1
    if multi_bad:
        print('\n*** %d builder(s) whose arm set differs from the volume' % len(multi_bad))
        return 1
    print('\nEvery fixed-length P2P builder matches its documented length,')
    print('derived from machine code alone (gated and ungated alike).')
    return 0

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1].isdigit():
        sys.exit(_one(int(sys.argv[1])))
    sys.exit(main())
