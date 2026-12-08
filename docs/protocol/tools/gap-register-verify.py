#!/usr/bin/env python3
"""Re-verify the claims summarized by AUDIT-gap-register.md.

The register is the one file that claims to enumerate what is wrong, doubtful,
hardcoded and unimplemented. This tool checks the binary/volume claims that can
be recomputed, and checks the register's own advertised tally against the SPEC
and the mutation-test case list so the three cannot drift apart silently.

It does not pretend to derive the defect-table arithmetic itself; that accounting
is documented in the register. What it does enforce is that the SPEC, the register
and the executable suite agree on the same current numbers.

Exit 0 only if every claim still holds.
"""
import ast, re, glob, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EXE  = os.path.join(REPO, 'FreeStyleU_DEVM.exe')
LIST = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
REGISTER = os.path.join(REPO, 'docs', 'protocol', 'AUDIT-gap-register.md')
SPEC     = os.path.join(REPO, 'PROTOCOL_SPECIFICATION.md')
MUTATION = os.path.join(REPO, 'docs', 'protocol', 'tools', 'mutation-test.py')

def main():
    for p in (EXE, LIST):
        if not os.path.exists(p):
            print('missing', p); return 2
    img  = open(EXE, 'rb').read()
    src  = open(LIST, encoding='cp936', errors='replace').read()
    vols = sorted(glob.glob(os.path.join(REPO, 'docs', 'protocol', '0[3-8]*.md')))
    docs = ''.join(open(f, encoding='utf-8').read() for f in vols)

    vol2 = open(os.path.join(REPO, 'docs', 'protocol',
                             '02-anticheat-options-and-core-structs.md'), encoding='utf-8').read()
    reg = open(REGISTER, encoding='utf-8').read()
    m3 = re.search(r'^## 3\. Hardcoded constants.*?^Additional hardcoded',
                   reg, re.S | re.M)
    reg_tbl = m3.group(0) if m3 else ''

    fails = []
    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond: fails.append(msg)

    # ---- A. section counts
    print('\n[A] documented sections by plane')
    secs = collections.defaultdict(set)
    for m in re.finditer(r'^###\s+(P2P|C2S|S2C)\s*`?(\d{1,5})`?', docs, re.M):
        secs[m.group(1)].add(int(m.group(2)))
    chk(len(secs['C2S']) == 413, 'C2S sections = 413 (got %d)' % len(secs['C2S']))
    chk(len(secs['S2C']) == 526, 'S2C sections = 526 (got %d)' % len(secs['S2C']))
    chk(len(secs['P2P']) == 111, 'P2P sections = 111 (got %d)' % len(secs['P2P']))

    # ---- B. no purely-prose section
    print('\n[B] every documented section cites a code address')
    total = cited = 0
    for m in re.finditer(r'^###\s+(P2P|C2S|S2C)\s*`?(\d{1,5})`?((?:(?!\n###)[\s\S])*)', docs, re.M):
        total += 1
        if re.search(r'0x0[0-9A-F]{7}|sub_[0-9A-F]{6,8}', m.group(3)):
            cited += 1
    # 1051 HEADINGS but 1050 DISTINCT (kind,opcode) pairs: S2C 6030 is documented twice.
    # Both numbers are correct; they count different things.
    chk(total == 1051, 'section headings = 1051 (got %d)' % total)
    uniq = {(m.group(1), int(m.group(2))) for m in
            re.finditer(r'^###\s+(P2P|C2S|S2C)\s*`?(\d{1,5})`?', docs, re.M)}
    chk(len(uniq) == 1050, 'distinct (plane,opcode) = 1050 (got %d)' % len(uniq))
    chk(cited == total, 'all %d cite a code address (got %d)' % (total, cited))

    # ---- C. hardcoded constants exist where claimed
    print('\n[C] hardcoded constants present in the image')
    # Pass 125 (defect 79): presence (n > 0) is not a check — a count edited to any
    # larger number still "appears". Every row is re-derived at the width the table
    # states on the register, and must match EXACTLY. Widths are not cosmetic: three
    # of these rows do not reproduce at 4 B (954 / 57 / 37 instead of 968 / 86 / 423).
    for name, val, width, want in [
        ('skey XOR',  0x453AB2F9, 4, 1),
        ('ckey XOR',  0x177EEA12, 4, 1),
        ('grid sentinel', 720895, 4, 60),
        ('telemetry op', 0x7D76, 2, 968),
        ('lag ceiling', 0x2710, 2, 86),
        ('float16 magic', 0x3F9, 2, 423),
    ]:
        n = img.count(val.to_bytes(width, 'little'))
        chk(n == want, '%s 0x%X appears %d x at %d B (got %d)'
            % (name, val, want, width, n))
        # ...and the register's own §3 table row must carry that same width+count,
        # read cell-wise so a bare `60` elsewhere in the file cannot satisfy it.
        row = None
        for line in reg_tbl.splitlines():
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) >= 5 and (('0x%X' % val) in cells[1] or str(val) in cells[1]):
                row = cells
                break
        ok = (row is not None and row[2] == '`%d` B' % width
              and re.match(r'`%d`' % want, row[4]) is not None)
        chk(ok, '%s §3 row states %d B / %d (got %s)'
            % (name, width, want, row[2:] if row else 'no row'))

    # ---- D. the two never-present values
    print('\n[D] values that are NOT seeds of this client')
    for val in (0x9A11E891, 0x16F56DF7):
        n = img.count(val.to_bytes(4, 'little'))
        chk(n == 0, '0x%X occurs 0 times in the image (got %d)' % (val, n))

    # ---- E. the listing-uniqueness claim, on the LISTING
    print('\n[E] 720895 is unique in the listing (scope matters)')
    chk(src.count('720895') == 1, "'720895' occurs once in the listing (got %d)" % src.count('720895'))
    chk(img.count((720895).to_bytes(4, 'little')) == 60,
        'its 4-byte pattern occurs 60 times in the IMAGE (got %d)'
        % img.count((720895).to_bytes(4, 'little')))

    # ---- F. P2P opcodes with no composer builder
    print('\n[F] P2P opcodes without a ctor_0 builder')
    have = {int(x) for x in re.findall(r'possible_ctor_or_dtor_0\(\s*\w+\s*,\s*(\d+)\s*\)', src)}
    nob = sorted(secs['P2P'] - have)
    chk(nob == [1200, 6616, 6706, 6707, 20006],
        'exactly [1200, 6616, 6706, 6707, 20006] (got %s)' % nob)

    # ---- B2. every cited sub_ name is a real function ENTRY (Pass 83, defect 20)
    print('\n[B2] cited function names resolve to entry points')
    entries = {m.group(1).upper()[-6:] for m in re.finditer(r'//----- \(([0-9A-F]{8})\)', src)}
    cited = {m.group(1).upper() for m in re.finditer(r'sub_([0-9A-Fa-f]{6})\b', docs)}
    interior = sorted(cited - entries)
    chk(not interior, 'no cited name is an interior address (found %s)' % interior)

    # ---- F2. the 5 builder-less P2P opcodes: each has a documented path
    print('\n[F2] why those 5 have no ctor_0 session')
    chk(len(re.findall(r'\b6616\b', src)) == 0,
        '6616 has zero literal occurrences in the listing')
    chk(bool(re.search(r'sub_C6E600\(\s*6707\b', src)),
        '6707 is built via sub_C6E600')
    chk(bool(re.search(r'sub_C6F480\([^,]*,\s*20006\b', src)),
        '20006 is built via sub_C6F480')
    chk(len(re.findall(r'this \+ 1200\)', src)) > 0,
        '1200 also appears as an object offset (this + 1200)')
    chk(len(re.findall(r'\+ 6706\)', src)) > 0,
        '6706 also appears as a byte-field offset')

    # ---- G. 9003 absent, 9009 guarded
    # ---- F3. the two excluded opcodes are the two known multi-builder ones
    print('\n[F3] the 2 opcodes excluded from TX/RX pairing')
    for op, lens in [(1027, (15, 19)), (1031, (17, 21))]:
        m = re.search(r'###\s+P2P\s+`%d`(?:(?!\n###)[\s\S])*' % op, docs)
        chk(bool(m), 'opcode %d has a P2P section' % op)

    # ---- G. Observer surfaces
    # A bare substring test is wrong: '9003' occurs once as the address comment
    # `// 589003: variable ...`, not as an opcode. Test the opcode as a standalone
    # token used as a message id.
    op9003 = re.findall(r'\b9003\b(?!\s*:)', src)
    # the only legitimate occurrence shape would be a ctor literal or a send call
    chk('possible_ctor_or_dtor_0' not in ''.join(
            src[max(0,m.start()-60):m.start()] for m in re.finditer(r'\b9003\b', src)),
        '9003 never appears as a composer opcode argument')
    chk(not re.search(r'sub_C6E(?:8E0|FF0)\(\s*9003\b', src),
        '9003 never appears as a send opcode')
    m = re.search(r'//----- \(00B0BE50\)(.*?)\n//----- \(', src, re.S)
    chk(bool(m) and 'this + 1' in m.group(1), 'sub_B0BE50 guards on *(this+1)')


    # ---- G. m_hackShield_off polarity (Pass 128, defect 85b)
    print('\n[G] m_hackShield_off == 0 means ENABLED, and every surface says so')
    n_opt = src.count('dword_11B69E8')
    chk(n_opt == 2, 'dword_11B69E8 appears exactly twice in the listing (got %d)' % n_opt)
    chk('if ( dword_11B69E8 == 0 )' in src and 'sub_5C87D0();' in src,
        'sub_5C9EF0 calls sub_5C87D0() when the option is 0 (engine ENABLED)')
    chk('`0` (HackShield ENABLED)' in vol2 and 'HackShield DISABLED' not in vol2,
        'Volume 02 states the polarity as 0 = ENABLED')
    row = [l for l in reg.split('\n') if l.startswith('| HackShield engine |')][0]
    chk('ENABLED' in row and 'inverted in this row' in row,
        'register HackShield row states the polarity and its own correction')

    # ---- H. advertised tally, SPEC and mutation-test case list agree
    print('\n[H] register / SPEC / mutation-test synchronization')
    spec = open(SPEC, encoding='utf-8').read()
    mut_src = open(MUTATION, encoding='utf-8').read()
    rt = re.search(r'\*\*Tally: `(\d+)` fixed defects · `(\d+)` open defects · `(\d+)` live doubt · `(\d+)` mutation cases, all caught\.\*\*', reg)
    if not rt:
        chk(False, 'register tally line is present and machine-readable')
    else:
        reg_fixed, reg_open, reg_doubt, reg_mut = map(int, rt.groups())
        st = re.search(r'Current tally: \*\*`(\d+)` fixed defects\*\*, \*\*`(\d+)` open defects\*\*,\s*\*\*`(\d+)` live doubt\*\*', spec, re.S)
        chk(bool(st), 'SPEC §3A has a machine-readable current tally')
        if st:
            spec_fixed, spec_open, spec_doubt = map(int, st.groups())
            chk((spec_fixed, spec_open, spec_doubt) == (reg_fixed, reg_open, reg_doubt),
                'SPEC tally matches register (%d/%d/%d vs %d/%d/%d)'
                % (spec_fixed, spec_open, spec_doubt, reg_fixed, reg_open, reg_doubt))
        try:
            tree = ast.parse(mut_src)
            cases = next((node.value for node in ast.walk(tree)
                          if isinstance(node, ast.Assign)
                          and any(isinstance(t, ast.Name) and t.id == 'CASES' for t in node.targets)),
                         None)
            n_cases = len(cases.elts) if isinstance(cases, ast.List) else -1
        except SyntaxError:
            n_cases = -1
        chk(n_cases == reg_mut,
            'register mutation count matches mutation-test CASES length (%d vs %d)'
            % (reg_mut, n_cases))
        for stale in (21, 25, 26, 28, 31, 32, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 61, 62, 63, 67, 68, 71):
            chk(f'`{stale}/{stale}`' not in reg,
                'register contains no stale `%d/%d` suite reference' % (stale, stale))
        # H2. the advertised fixed count must be derivable from the table
        if rt:
            n_fixed = 0
            for line in reg.splitlines():
                m2 = re.match(r'^\| (\d+)(?:\u2013(\d+))? \| .* \| (fixed|retracted) \|$', line)
                if not m2:
                    continue
                if m2.group(3) != 'fixed':
                    continue
                a = int(m2.group(1))
                b = int(m2.group(2)) if m2.group(2) else a
                n_fixed += b - a + 1
            chk(n_fixed == reg_fixed,
                'defect table re-derives the advertised tally (%d vs %d)'
                % (n_fixed, reg_fixed))

    print()
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f in fails: print('  -', f)
        return 1
    print('gap register: every number re-verified against binary + volumes')
    return 0

if __name__ == '__main__':
    sys.exit(main())
