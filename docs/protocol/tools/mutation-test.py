#!/usr/bin/env python3
"""Mutation test: do the verifiers FAIL when their evidence is corrupted?

Every claim in this audit rests on tools exiting 0. But a tool that always exits 0
is indistinguishable from one that checks nothing, and of the ~16 errors found
across Passes 63-75, nearly all were IN THE TOOLS rather than in the binary or the
volumes. Nobody had tested that a tool goes red when it should.

What a mutation test can and cannot show
----------------------------------------
CAN: a check is live — corrupt the evidence it claims to verify, and it fails.
CANNOT: that the evidence is the RIGHT evidence. A tool can reliably notice a
        mutation of something irrelevant. Green here means "not vacuous", not
        "correct".

The harness itself was wrong four times before it worked, which is the point:
 1. symlinked the inputs, so `os.makedirs` on a symlinked directory wrote
    THROUGH the link and corrupted the repository (caught by a hash check)
 2. redirected inputs by cwd, but the PE tools resolve the binary from `__file__`
    (`HERE/../../..`), so the corrupted copy was never opened
 3. computed the file offset from the section table, whose RawOff coincidentally
    equals its VA for `.text`; objdump's addresses are `file_offset + 0x400000`
 4. patched at the mnemonic's address instead of its immediate's

Each now has an explicit guard: a hash of every evidence file before and after
(the asset/pak tree is outside the replica and therefore outside this witness), a
`patch_missed` assertion, and a full layout replica so the path resolution used by
the tool under test is the same one used in production.

Usage:  mutation-test.py            # run everything
        mutation-test.py --list     # show the cases
Exit 0 only if every mutation was caught and every evidence file was left byte-identical.
The asset/pak archives are outside the replica and are not evidence for these tools.
"""
import subprocess, sys, os, shutil, hashlib, re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
TOOLS = os.path.join(REPO, 'docs', 'protocol', 'tools')
EXE = 'FreeStyleU_DEVM.exe'
LAUNCHER = 'FSLauncher.exe'
UPDATOR = 'FSLauncherUpdator.exe'
WORK = '/tmp/.mut-' + str(os.getpid())

# Hash every evidence file the suite could touch. Completeness is by
# ENUMERATION, not by a curated list: git tracks every file the audit can cite,
# and a curated list is exactly how Passes 81-92 kept missing things
# (work_dreamAI yes, the shipped .lub bytecode in dreamAI/ no; the PEs yes,
# HackShield/HSUpdate.env no -- the volumes cite both). The only exclusions are
# the multi-hundred-MB asset archives, which never appear in the replica and
# which no tool reads. Enumeration failure is a hard error, never a quiet
# fallback to a narrower set.
ASSET_RE = re.compile(r'\.(pak|zip)$|res\.zip\.\d{3}$', re.I)
MAX_WATCHED_BYTES = 16 * 1024 * 1024   # the listing (always watched) exceeds this

def watched():
    paths = [EXE, EXE + '.c', LAUNCHER, UPDATOR]
    p = subprocess.run(['git', 'ls-files', '-z'], cwd=REPO,
                       capture_output=True, check=False)
    if p.returncode != 0:
        raise SystemExit('git ls-files failed; refusing to watch a curated subset')
    for raw in p.stdout.split(b'\0'):
        rel = raw.decode('utf-8', 'surrogateescape')
        if not rel or ASSET_RE.search(rel):
            continue
        try:
            sz = os.path.getsize(os.path.join(REPO, rel))
        except OSError:
            raise SystemExit('tracked file vanished: %r' % rel)
        if sz > MAX_WATCHED_BYTES:   # only the listing exceeds this; already watched
            continue
        paths.append(rel)
    return sorted(set(paths))

def digest():
    h = hashlib.sha256()
    for rel in watched():
        fp = os.path.join(REPO, rel)
        h.update(rel.encode('utf-8', 'surrogateescape'))
        h.update(b'\0')
        h.update(open(fp, 'rb').read())
        h.update(b'\0')
    return h.hexdigest()

def replica(name, need_source=False):
    """A copy of the repo's exact shape, so __file__-relative paths still resolve."""
    root = os.path.join(WORK, name)
    shutil.rmtree(root, ignore_errors=True)
    os.makedirs(root)
    # copy the data trees FIRST, then refresh just the .py files, so a later
    # copytree never collides with an already-created directory
    if need_source:
        for d in ('docs', 'work_dreamAI', 'HackShield'):
            shutil.copytree(os.path.join(REPO, d), os.path.join(root, d))
        shutil.copy2(os.path.join(REPO, 'PROTOCOL_SPECIFICATION.md'),
                     os.path.join(root, 'PROTOCOL_SPECIFICATION.md'))
    # Every other tracked top-level file a tool might open (Option.ini,
    # HackShield.hsb, JCPatchLib.dll, the .pak-sibling manifests). Curating a
    # list here is how a case ends up 'BASELINE RED' for a reason that has
    # nothing to do with the mutation: the tool cannot even find its evidence.
    if need_source:
        tracked = subprocess.run(['git', 'ls-files', '-z'], cwd=REPO,
                                 capture_output=True, check=True).stdout
        for raw in tracked.split(b'\0'):
            rel = raw.decode('utf-8', 'surrogateescape')
            if not rel or os.sep in rel:
                continue
            if ASSET_RE.search(rel) or rel in (EXE, EXE + '.c', LAUNCHER, UPDATOR):
                continue
            src = os.path.join(REPO, rel)
            if not os.path.isfile(src):
                continue
            shutil.copy2(src, os.path.join(root, rel))
    tdir = os.path.join(root, 'docs', 'protocol', 'tools')
    os.makedirs(tdir, exist_ok=True)
    for f in os.listdir(TOOLS):
        if f.endswith('.py'):
            shutil.copy2(os.path.join(TOOLS, f), tdir)
    shutil.copy2(os.path.join(REPO, EXE), os.path.join(root, EXE))
    shutil.copy2(os.path.join(REPO, EXE + '.c'), os.path.join(root, EXE + '.c'))
    if os.path.exists(os.path.join(REPO, LAUNCHER)):
        shutil.copy2(os.path.join(REPO, LAUNCHER), os.path.join(root, LAUNCHER))
    if os.path.exists(os.path.join(REPO, UPDATOR)):
        shutil.copy2(os.path.join(REPO, UPDATOR), os.path.join(root, UPDATOR))
    # pak-census-check reads all 811 PGFN archives; without them its baseline is red
    n_pak = 0
    for f in os.listdir(REPO):
        if f.endswith('.pak'):
            os.symlink(os.path.join(REPO, f), os.path.join(root, f))
            n_pak += 1
    if os.path.exists(os.path.join(REPO, 'Fullfileinfo.patch')):
        shutil.copy2(os.path.join(REPO, 'Fullfileinfo.patch'),
                     os.path.join(root, 'Fullfileinfo.patch'))
    return root

def run(root, tool, args=()):
    p = subprocess.run([sys.executable, os.path.join(root, 'docs', 'protocol',
                                                     'tools', tool), *args],
                       capture_output=True, text=True, cwd=root, timeout=900)
    return p.returncode

def patch(root, va, new, old):
    """objdump was run with --adjust-vma=0x400000, so printed = offset + 0x400000."""
    p = os.path.join(root, EXE)
    b = bytearray(open(p, 'rb').read())
    off = va - 0x400000
    got = bytes(b[off:off + len(old)])
    if got != old:
        raise SystemExit('patch missed 0x%X: found %s, expected %s'
                         % (va, got.hex(), old.hex()))
    b[off:off + len(new)] = new
    open(p, 'wb').write(bytes(b))

def edit(root, rel, text, enc='utf-8'):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding=enc, errors='replace').write(text)

def portfolio(root):
    """Copy the non-archive files the census counts: 60 modules, 158 configs.

    Every replica symlinks the 811 `.pak` archives, because pak-census-check
    needs them. That is enough for a checker that reads a handful of named
    binaries, and not enough for one that counts FILES and states a total: a
    replica missing `work_dreamAI/*.txt`, `sound/*.txt` and the `HackShield/`
    configs measures 955 files where the tree has 1,029, so its baseline is red
    for a reason that is the harness's fault, and a suite run reads that as
    "the checker is broken". Copy by extension -- `.ini/.cfg/.txt/...` is 5 MB --
    and skip everything else, which would be 350 MB of `.mp3` and `.wav` that
    the census never counts. Files over 16 MB are hard-linked rather than
    copied: the 56 MB listing is watched by digest and must stay untouched.
    """
    cfg = ('.ini', '.cfg', '.patch', '.env', '.dat', '.log', '.txt', '.vs',
           '.lub', '.lua')
    tracked = subprocess.run(['git', 'ls-files', '-z'], cwd=REPO,
                             capture_output=True, check=True).stdout
    for raw in tracked.split(b'\0'):
        rel = raw.decode('utf-8', 'surrogateescape')
        if not rel or not rel.lower().endswith(cfg):
            continue
        src = os.path.join(REPO, rel)
        dst = os.path.join(root, rel)
        if os.path.exists(dst) or not os.path.isfile(src):
            continue
        os.makedirs(os.path.dirname(dst) or root, exist_ok=True)
        if os.path.getsize(src) > 16 * 1024 * 1024:
            os.link(src, dst)
        else:
            shutil.copy2(src, dst)
    # `replay/` is not tracked-by-extension but IS evidence: it is the directory
    # whose emptiness is the reason the `.rep` doubt stays open. A replica without
    # it reports "0 files where FS.txt should be", which reads as a broken check.
    rp = os.path.join(REPO, 'replay')
    if os.path.isdir(rp):
        shutil.copytree(rp, os.path.join(root, 'replay'), dirs_exist_ok=True)

# --------------------------------------------------------------------- cases
# (label, tool, setup(root) -> None)   each setup must corrupt one piece of evidence
def _b_push(r):   patch(r, 0xA03B86, b'\x6a\x02', b'\x6a\x04')
def _loop1(r):    patch(r, 0xA0380B, b'\x0d', b'\x0e')
def _loop1z(r):   patch(r, 0xA0380B, b'\x00', b'\x0e')
def _loop2(r):    patch(r, 0xA038DE, b'\x0d', b'\x14')
def _hdr(r):      patch(r, 0xA012D9, b'\x6a\x02', b'\x6a\x04')

def _inventory_stale_bound(r):
    # AUDIT-inventory's summary cell once said the register held "defects 17-76"
    # while the register had reached 94. A closed range is a claim that expires.
    p = 'docs/protocol/AUDIT-inventory.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = 'Defects `17` onward are recorded'
    assert o.count(a) == 1, 'inventory defect-range sentence not unique'
    edit(r, p, o.replace(a, 'Defects `17`\u2013`76` are recorded', 1))

def _addr_phantom(r):
    # Vol 02 once cited sub_4F540 as the MSXML node lookup; 0x4F540 is below the
    # image base and has no function boundary.
    p = VOL2
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = 'Both paths parse via the same MSXML `IXMLDOMDocument` (`vtable +232` `loadXML`).'
    assert o.count(a) == 1, 'vol02 xml sentence not unique'
    edit(r, p, o.replace(a, a[:-2] + ', `sub_4F540` node lookup).', 1))

def _composer_phantom(r):
    # Vol 11 §3 once labelled compose() with sub_C6F3E0, which is only the ctor
    # and never touches the checksum. The seal is sub_C6F4C0.
    p = VOL11
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = 'def compose(op, payload):                     # sub_C6F4C0 + sub_C6F480 + sub_C6F530'
    assert o.count(a) == 1, 'vol11 compose label not unique'
    edit(r, p, o.replace(a, 'def compose(op, payload):                     # sub_C6F3E0', 1))

def _float16_mask(r):
    # sub_9A7F70 shifts (v2+7)<<11 with no 4-bit mask, so 512.0 -> 0x8000 (sign
    # flip). Re-introducing the mask must fail float16-check.
    p = VOL1
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = 'return ((sign << 15) | (exp4 << 11) | mant11) & 0xFFFF'
    assert o.count(a) == 1, 'vol01 encoder return not unique'
    edit(r, p, o.replace(a, 'return ((sign << 15) | ((exp4 & 0x0F) << 11) | mant11) & 0xFFFF', 1))

def _bcomsend_phantom(r):
    # Vol 01 §7 once named sub_647E80 as a variable-opcode site; 0x647E80 is not a
    # function boundary, it lies inside sub_647D60. Restoring the phantom name
    # must fail bcomsend-census-check.
    p = VOL1
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '`sub_647D60` (`a1`) and its byte-identical sibling'
    assert o.count(a) == 1, 'vol01 variable-site sentence not unique'
    edit(r, p, o.replace(a, '`sub_647E80` (`a1`) and its byte-identical sibling', 1))

def _pak_camera_xml(r):
    # camera.pak's 11 .xml entries are 0xFF-obfuscated while the other 64 are
    # plaintext. Scattering that claim must fail pak-census-check.
    p = VOL9
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '**all `11` live in `camera.pak`**'
    assert o.count(a) == 1, 'vol09 camera.pak claim not unique'
    edit(r, p, o.replace(a, '**they are scattered across the archive set**', 1))

def _hs_staging_empty(r):
    # Vol 09 §10.3.1 once said the staging trees were empty. Restoring that claim
    # must fail hs-staging-check, which re-inflates the bzip2 payloads.
    p = VOL9
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '— **not empty** (corrected Pass 128'
    assert o.count(a) == 1, 'vol09 staging row not unique'
    edit(r, p, o.replace(a, '— **empty** (corrected Pass 128', 1))


def _hs_ehsvc_shim(r):
    # The ehsvc.dll in the tree is a bypass shim, not AhnLab's module. Renaming it
    # back to a plain interlock service must fail hs-staging-check section [D].
    p = VOL9
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '#### 10.3.4 The installed `ehsvc.dll` is a third-party bypass, not AhnLab\'s (Pass 128)'
    assert o.count(a) == 1, 'vol09 10.3.4 heading not unique'
    edit(r, p, o.replace(a, '#### 10.3.4 The installed `ehsvc.dll` is the EhSvc interlock service', 1))

def _hs_returncode_row(r):
    # The 258-rebased arm is the trap: code 261 -> T_MSG_HS_003 while code 3 ->
    # T_MSG_HS_035. Corrupting one documented row must fail hs-returncode-check.
    p = VOL2
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '| `261` | `T_MSG_HS_003` |'
    assert o.count(a) == 1, 'vol02 row 261 not unique'
    edit(r, p, o.replace(a, '| `261` | `T_MSG_HS_030` |', 1))

def _hackshield_polarity(r):
    # Vol 02 documented m_hackShield_off as 0 = ENABLED. Flipping that cell to the
    # inverted reading must fail gap-register-verify [G]; the register alone said
    # "skipped" for several passes while Vol 02 said the opposite, and nothing
    # compared them.
    p = VOL2
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '**`0` (HackShield ENABLED)**'
    assert o.count(a) == 1, 'vol02 hackshield polarity cell not unique'
    edit(r, p, o.replace(a, '**`0` (HackShield DISABLED)**', 1))

def _obs9009_condition(r):
    # Vol 08 said the broadcaster "sends 9009 when the match ends", flat. The code
    # gates it on *(this+1) (set by S2C 9001) plus dword_11B687C and CInfoSys+6744.
    # Removing the condition from the volume must fail observer-tcp-verify [E].
    p = VOL8
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = ' — **but only if the stream was actually registered**.'
    assert o.count(a) == 1, 'vol08 9009 condition clause not unique'
    edit(r, p, o.replace(a, '', 1))

def _pe_arm_set(r):
    # Vol 08 6633 documents arms 2 / 19 B. Deleting the 19 B arm from the volume
    # leaves every remaining number correct, so only an arm-SET check can see it --
    # which is exactly what Pass 126 added. A single-number doc() read passes this.
    p = VOL8
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '**`2` B** (`a2 != 1`) / **`19` B** (`a2 == 1`)'
    assert o.count(a) == 1, 'vol08 6633 arm line not unique'
    edit(r, p, o.replace(a, '**`2` B** (`a2 != 1`) / **`2` B** (`a2 == 1`)', 1))

def _op1000(r):
    # Mutate BOTH builders of opcode 1000. Three lessons are baked into this case:
    #  1. the width comes from the call TARGET (W[target]), not from the pushed
    #     argument - mutating the push is a no-op and survives, correctly;
    #  2. 1000 has two builders, so corrupting one only moves it into the
    #     "builders disagree" bucket, which is by design NOT a failure;
    #  3. only when every builder of a fixed-length opcode agrees on a WRONG value
    #     does it become a `mismatch` - which is the real corruption scenario.
    patch(r, 0x990F7B, b'\xe8\x00\xe7\x2d\x00', b'\xe8\x00\xe9\x2d\x00')
    patch(r, 0xA1B0F1, b'\xe8\x8a\x45\x25\x00', b'\xe8\x8a\x47\x25\x00')
def _slot158(r):  patch(r, 0x0, b'', b'')                            # placeholder, replaced below

def _width(r):
    # writer 0xC6F580 bumps the cursor by 2; make it 3 so the machine-code width and
    # the recorded table disagree.
    patch(r, 0xC6F5AF, b'\x03', b'\x02')

VOL5 = 'docs/protocol/05-tcp-s2c-opcodes-00010-06299.md'
VOL6 = 'docs/protocol/06-tcp-s2c-opcodes-06300-07999.md'
VOL7 = 'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'
VOL8 = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
VOL1 = 'docs/protocol/01-transports-framing-and-crypto.md'
VOL9 = 'docs/protocol/09-launcher-bootstrap-http-and-pak-formats.md'
VOL11 = 'docs/protocol/11-executable-reference-encode-decode-harness.md'
def _vol07_8002_quote(r):
    # Flip one quoted listing line inside the S2C 8002 schema-1 READ row to a
    # line that cannot occur in the listing; the vol 07 quote check must refuse.
    o = open(os.path.join(REPO, VOL7), encoding='utf-8').read()
    i = o.index('### S2C `8002`')
    j = o.index('### S2C `8004`', i)
    sec = o[i:j]
    new = sec.replace('`v32 = *a2;`', '`v32 = *a2 ***;`', 1)
    assert new != sec, '8002 READ anchor not found'
    edit(r, VOL7, o[:i] + new + o[j:])

def _vol07_9142_quote(r):
    # Same shape for the S2C 9142 table: the v6 = *a2; READ row is corrupted to
    # something the cited functions cannot contain; the check must refuse.
    o = open(os.path.join(REPO, VOL7), encoding='utf-8').read()
    i = o.index('### S2C `9142`')
    j = o.find('\n### ', i + 1)
    if j == -1:
        j = len(o)
    sec = o[i:j]
    new = sec.replace('`v6 = *a2;`', '`v6 = *a2 ***;`', 1)
    assert new != sec, '9142 READ anchor not found'
    edit(r, VOL7, o[:i] + new + o[j:])

def _vol_census_quote(r):
    # The whole-surface quote census (Vols 05-07, 24,064 code rows) must refuse a
    # single altered token inside any one quote. Vol 05 S2C 3016's READ row is the
    # anchor: `Src = a3 + 1` is what sub_89EA60 actually executes.
    o = open(os.path.join(REPO, VOL5), encoding='utf-8').read()
    a = '`v12 = *a3; Src = a3 + 1;`'
    assert o.count(a) == 1, 'vol-census quote anchor not unique'
    edit(r, VOL5, o.replace(a, '`v12 = *a3; Src = a3 + 2;`', 1))

def _vol_census_drop_anchor(r):
    # Removing a `**↳** Sub-Handler` anchor must move the rows below it back into
    # the outer context, where they can no longer be found. This is the check that
    # the anchor rule is load-bearing rather than decorative.
    o = open(os.path.join(REPO, VOL7), encoding='utf-8').read()
    a = '| **↳** | **Sub-Handler `sub_ADFC40`**'
    assert o.count(a) == 1, 'vol-census anchor not unique'
    edit(r, VOL7, o.replace(a, '| *note* | *not a sub-handler*', 1))

def _gate_site_census_flip(r):
    # `cmp dword ptr [0x11b6a68], 0` is `83 3d <imm32> 00 74` at VA 0x009921DC.
    # Retargeting the imm32 drops the gate2 census by one and must make the
    # newly-pinned tool refuse.
    # patch() offsets by VA-0x400000, which is correct only for a mapped image;
    # this compare lives in the file at VA-0x401000, so it is edited directly.
    q = os.path.join(r, EXE)
    bb = bytearray(open(q, 'rb').read())
    o = 0x9921DC - 0x401000
    assert bytes(bb[o:o + 2]) == b'\x83\x3d', bb[o:o + 2].hex()
    bb[o + 2:o + 6] = b'\x6c\x6a\x1b\x01'
    open(q, 'wb').write(bytes(bb))

def _slot_disp_census(r):
    # `mov byte ptr [ecx + 0x17c], 0` is `C6 81 <disp32> 00` at VA 0x0044BCD2, so the
    # displacement sits at 0x0044BCD4; moving it to 0x178 (slot 94) makes the slot-95
    # census lose an entry the tool has pinned.
    patch(r, 0x44BCD4, b'\x78\x01', b'\x7c\x01')

def _optkey_pak(r):
    # A byte flip inside the '.rdata' key string 'm_Client_pak_use' — the
    # documented slot-0 clientoption.opt key. Direct file offset (not the
    # .text va->fileoff formula patch() uses). The loader scan must report it.
    p = os.path.join(r, EXE)
    b = bytearray(open(p, 'rb').read())
    off = 0xC85DB8
    cur = bytes(b[off:off + len('m_Client_pak_use')])
    assert cur == b'm_Client_pak_use', cur
    b[off] = ord('n')
    open(p, 'wb').write(bytes(b))

def _singleton_loader_redirect(r):
    # Redirect the loader store's absolute operand bytes at 0x005C8FDC
    # (instruction starts at 0x005C8FDB: `a3 f4 67 1b 01` — `mov [0x011B67F4],
    # eax`) from 0x011B67F4 (inside the `828`-B singleton block) to
    # 0x011B7FF4 (outside it) — the documented absolute-store set no longer
    # re-derives; the census must refuse.
    patch(r, 0x005C8FDC, b'\xf4\x7f\x1b\x01', b'\xf4\x67\x1b\x01')
SPEC = 'PROTOCOL_SPECIFICATION.md'
REGISTER = 'docs/protocol/AUDIT-gap-register.md'
LIST = 'FreeStyleU_DEVM.exe.c'

def _spec_total(r):
    o = open(os.path.join(REPO, SPEC), encoding='utf-8').read()
    edit(r, SPEC, o.replace('covers **`1,074` distinct', 'covers **`1,075` distinct', 1))

def _audit_total(r):
    p = 'docs/protocol/AUDIT-inventory.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    edit(r, p, o.replace('`1,074` opcodes', '`1,073` opcodes', 1))

def _doc_len(r):
    # A first version of this case changed the DOCUMENTED length and survived,
    # correctly: p2p-tx-rx-crosscheck compares TX machine code against RX machine
    # code. It reads the volumes only to decide which opcodes have a documented
    # length, never to compare numbers. Mutating the prose cannot move it.
    # The real corruption is a reader that reads a different width from the writer.
    # NOTE: this tool's RX side is parsed from the C SOURCE, not machine code, so
    # patching the binary's `call` cannot move it. The source text is what counts.
    # And opcode 1000 still cannot be reached: its only decomposer (sub_A4E430)
    # does not open with sub_C6F0E0 or sub_C6F140, so the tool skips it entirely -
    # it is one of the "no paired decomposer" cases, not a failure.
    # Use opcode 1001, whose decomposer DOES qualify.
    p = 'FreeStyleU_DEVM.exe.c'
    o = open(os.path.join(REPO, p), encoding='cp936', errors='replace').read()
    edit(r, p, o.replace('sub_C6F0E0(a1, &v14);', 'sub_C6F1A0(a1, &v14);', 1), 'cp936')

def _disp_doc(r):
    # Delete the opcode-1000 rows from the P2P summary tables AND its section
    # heading. If 1000 is dispatched, dispatch-coverage must report it as
    # undocumented and exit 1.
    p = VOL8
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    # opcode 1000 appears in TWO tables: the master-index row AND the decomposer
    # map, plus a `### P2P `1000`` section heading. Deleting only the first left
    # it documented, which is why the first version of this case survived - the
    # tool was right, the mutation was incomplete. The tightened witness now
    # honours headings, so the heading must go too.
    lines = o.split('\n')
    out = [l for l in lines
           if not l.startswith('| **`1000`** | `0x03E8`')
           and not l.startswith('| `1000` | `0x00A4E430`')
           and not l.startswith('### P2P `1000`')]
    assert len(out) == len(lines) - 3, 'expected to drop 3 lines, dropped %d' % (len(lines) - len(out))
    edit(r, p, '\n'.join(out))

def _disp_obs9001(r):
    # Observer S2C opcodes exist ONLY as bold master-table rows in Vol 08 (no
    # `###` heading), and they carry the dispatcher under test (sub_B0B290).
    # Delete the 9001 row; the tightened witness must report it dispatched but
    # undocumented and exit 1.
    p = VOL8
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    lines = o.split('\n')
    out = [l for l in lines if not l.startswith('| **`9001`** |')]
    assert len(out) == len(lines) - 1, 'expected to drop 1 line, dropped %d' % (len(lines) - len(out))
    edit(r, p, '\n'.join(out))

def _plane_p2p(r):
    # plane-coverage reads the volumes; strip every 'TX Builder' mention from the
    # P2P volume so its builder detector finds nothing and must fail its guard.
    p = VOL8
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    # BUILDER matches any of FOUR labels; renaming only two left the pattern
    # matching Decomposer, which is why the first version of this case survived.
    for lbl in ('TX Builder', 'RX Dispatcher', 'Host TX Builder', 'Decomposer'):
        o = o.replace(lbl, 'Xx')
    edit(r, p, o)

def _pld(r):
    # opcode 1045 has ONE builder and TWO 1-byte writes (doc: 2 B). Widen the
    # second write to a 4-byte writer so the derived length becomes 5 and the
    # tool must report a difference instead of a match.
    p = 'FreeStyleU_DEVM.exe.c'
    o = open(os.path.join(REPO, p), encoding='cp936', errors='replace').read()
    # The bare two-line anchor occurs 7 times in the 55 MB source. Anchor on the
    # opcode literal instead, which is what makes this builder unique.
    # Changing ONE builder's width makes the value differ and the tool CORRECTLY
    # still exits 0: the `differ` bucket is deliberately not a failure, because the
    # 4 known variable-length cases live there. To trip a hard guard the deriver
    # must break wholesale, which is what the zero-agreement guard catches - and
    # that guard did not exist before this pass.
    # Strip every documented length so nothing can agree.
    import glob as _g
    for f in sorted(_g.glob(os.path.join(r, 'docs', 'protocol', '0*.md'))):
        t = open(f, encoding='utf-8').read()
        open(f, 'w', encoding='utf-8').write(t.replace('Active TW Payload Length', 'Len'))

def _gate_slot95(r):
    # slot 95 (m_Udpsizepacking) is stored twice; the highest address wins (=1).
    # Force that final store to 0 so the machine code disagrees with the table.
    patch(r, 0xAE9961, b'\x00', b'\x01')

def _gate_form(r):
    # pe-gate-compare-forms checks that every gate compare uses `cmpl $0x0` + je.
    # Turn one gate compare immediate into 1 so the form census must object.
    patch(r, 0x991052, b'\x01', b'\x00')

def _callseq(r):
    # Opcode 1000 is NOT gated, and pe-call-sequence analyses only the 32 GATED
    # builders. Mutating 1000 could never move it - the same "input you did not
    # reach" trap. Use 1001, which has two gated builders (gate=696C, if=9 else=15),
    # and widen the first 1-byte write in each so both report a wrong `if` arm.
    patch(r, 0x991027, b'\xe8\x54\xe8\x2d\x00', b'\xe8\x54\xe6\x2d\x00')
    patch(r, 0xA1B241, b'\xe8\x3a\x46\x25\x00', b'\xe8\x3a\x44\x25\x00')

def _spell(r):
    # The tool builds its hex/decimal sets from the C SOURCE, not from the volumes:
    # mutating the docs changed nothing (that was the first version of this case).
    # Replace the source with a tiny stub so almost every opcode lands in "neither
    # spelling" and the new >10 guard must fire. Before Pass 81 this tool had no
    # guard at all and would have exited 0 on exactly this corruption.
    edit(r, 'FreeStyleU_DEVM.exe.c', 'int main(void){return 0;}\n')

def _cited(r):
    # Reintroduce one of the seven interior addresses as if it were a function. The
    # resolver must fail; before Pass 83 nothing checked cited-name resolution at all.
    p = VOL8
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    edit(r, p, o.replace('sub_B0BE80', 'sub_B0C140', 1))

def _updator_string(r):
    # Pass 87: append a string-site claim to vol 09 under an Updator heading,
    # but with a literal that is not present at the cited Updator .data address.
    # The third PE makes this check possible; the existing Pass 86 case only covers
    # a game-side mid-instruction cite.
    p = VOL9
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    edit(r, p, o + '\n### FSLauncherUpdator string-site mutation\nLegacy note: `"Update Fail!!"` lives at `0x00403020`.\n')

def _harness_roundtrip(r):
    # Vol 11 was added without re-accounting for it; the front page advertised
    # `730` and everywhere else inflated the `38` header-only handlers. The new
    # verifier now re-derives the census from the master tables and pins the
    # SPEC's round-trip total. Drift it and the tool must go red.
    import re as _re
    o = open(os.path.join(REPO, SPEC), encoding='utf-8').read()
    o2 = _re.sub(r'`\d+` opcode round-trips', '`730` opcode round-trips', o, count=1)
    edit(r, SPEC, o2)

def _spec_tally(r):
    # PROTOCOL_SPECIFICATION.md §3A advertised stale defect totals for several
    # passes. The gap-register verifier now compares SPEC's current tally with
    # the register; corrupt SPEC's fixed-defect count and it must go red.
    import re as _re
    o = open(os.path.join(REPO, SPEC), encoding='utf-8').read()
    o2 = _re.sub(r'\*\*`\d+` fixed defects\*\*', '**`14` fixed defects**', o, count=1)
    edit(r, SPEC, o2)

def _register_const_count(r):
    # Register §3 says the telemetry opcode 0x7D76 occurs 968x at 2 B. Editing the
    # count to 969 must fail: before Pass 125 the gate only asked "appears at all",
    # so any number >= 1 passed.
    p = REGISTER
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '| `0x7D76` (`32118`) | `2` B | `sub_C72940` | `968` |'
    assert o.count(a) == 1, 'register const row not unique'
    edit(r, p, o.replace(a, a.replace('`968`', '`969`'), 1))

def _register_mutation_count(r):
    # The register is the advertised source of the executable suite's size; the
    # verifier now reads mutation-test.py's CASES length. Drift the register's
    # mutation count and the tool must go red.
    import re as _re
    o = open(os.path.join(REPO, REGISTER), encoding='utf-8').read()
    o2 = _re.sub(r'`\d+` mutation cases', '`0` mutation cases', o, count=1)
    edit(r, REGISTER, o2)

def _rep_a_wire(r):
    # No .rep sample exists. The tool's evidence is its transcription of the
    # writer's instructions; make the A-wire size self-contradict and the layout
    # check must go red.
    p = 'docs/protocol/tools/rep-roundtrip-verify.py'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    edit(r, p, o.replace('A_WIRE = 138', 'A_WIRE = 137', 1))

def _p2p_slot95_zero(r):
    # Pass 42's gate premise is load-bearing: changing the constructor's final
    # m_Udpsizepacking store must make p2p-gate-verify.py report a mismatch.
    p = LIST
    o = open(os.path.join(REPO, p), encoding='cp936', errors='replace').read()
    edit(r, p, o.replace('*(this + 95) = 1;', '*(this + 95) = 0;', 1), 'cp936')

def _field_writer_slot158(r):
    # field-writer-census.py now accepts --expect N and exits 1 when the writer
    # count differs. Append a dead same-slot write; the expected count must break.
    p = LIST
    o = open(os.path.join(REPO, p), encoding='cp936', errors='replace').read()
    synthetic = (
        '\n//----- (00FADE10) --------------------------------------------------------\n'
        'void sub_FADE10(int *a1)\n'
        '{\n'
        '  *(int *)(a1 + 632) = 7;\n'
        '}\n'
    )
    edit(r, p, o + synthetic, 'cp936')

def _byte_semantics_mask(r):
    # byte-semantics.py is a pass/fail verifier, not a census: one function that
    # reads a wire byte and then tests it against a mask is enough to make [1]
    # non-empty. Append a synthetic dead function and the tool must go red.
    p = LIST
    o = open(os.path.join(REPO, p), encoding='cp936', errors='replace').read()
    synthetic = (
        '\n//----- (00FADE00) --------------------------------------------------------\n'
        'int sub_FADE00(int a1)\n'
        '{\n'
        '  int v1 = 0;\n'
        '  sub_C6F0E0(a1, &v1);\n'
        '  return v1 & 0x80;\n'
        '}\n'
    )
    edit(r, p, o + synthetic, 'cp936')

def _p2p_singleton_write(r):
    # The no-write-through-the-singleton half of the gate proof is the part
    # that makes the constructor values reachable only at construction. Append
    # one same-object write and the tool must go red.
    p = LIST
    o = open(os.path.join(REPO, p), encoding='cp936', errors='replace').read()
    edit(r, p, o + '\n*(_DWORD *)(&dword_11B67F0 + 380) = 1;\n', 'cp936')

def _cited_addr(r):
    # Append an un-annotated mid-instruction bare citation to a volume. The
    # classifier must fail Part A; before Pass 84 nothing classified bare
    # addresses at all. The chosen address is mid-instruction of sub_C6E540
    # (+0x20), and the appended line deliberately carries no +0xNN delta.
    p = VOL1
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    edit(r, p, o + '\nLegacy note: the disconnect helper was once cited as `0x00C6E560`.\n')

def _launcher_classify(r):
    # Append a bare citation of a mid-instruction address inside FreeStyleU_DEVM.exe
    # to vol 09. Game-context .text citations must pass the boundary check; before
    # Pass 86 there was no check at all for vol 09's game citations.
    p = VOL9
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    edit(r, p, o + '\nLegacy note: the disconnect helper was once cited as `0x00C6E560`.\n')

def _cited_vtable(r):
    # Append an un-annotated vtable claim at an address whose dwords read as
    # ASCII (the defect-21 VSLobby failure). The checker must fail; before Pass
    # 85 nothing verified vtable-line data sites at all.
    p = VOL1
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    edit(r, p, o + '\nLegacy vtable note: the VSLobby vftable is `0x010B3C24`.\n')

LUA = 'work_dreamAI/Script/system_const.lua'
VOL2 = 'docs/protocol/02-anticheat-options-and-core-structs.md'

def _lua_val(r):
    o = open(os.path.join(REPO, LUA), encoding='cp949', errors='replace').read()
    edit(r, LUA, o.replace('STATE_STAND = 1', 'STATE_STAND = 99', 1), 'cp949')
def _lua_drop(r):
    o = open(os.path.join(REPO, LUA), encoding='cp949', errors='replace').read()
    edit(r, LUA, o.replace('STATE_MOVE = 2\n', '', 1), 'cp949')
def _lua_add(r):
    o = open(os.path.join(REPO, LUA), encoding='cp949', errors='replace').read()
    edit(r, LUA, o + '\nSTATE_BRANDNEW = 777\n', 'cp949')
def _option_slot_mutator(r):
    # Append a dead global store to dword_11B6A68 (CClientOption slot 158, byte
    # offset 632) at top level of the listing. The verifier enumerates every
    # store to a constructor slot outside the constructor and must fail the
    # {96,112} premise.
    p = LIST
    o = open(os.path.join(REPO, p), encoding='cp936', errors='replace').read()
    synthetic = (
        '\n//----- (00FADE20) --------------------------------------------------------\n'
        'void sub_FADE20(void)\n'
        '{\n'
        '  dword_11B6A68 = 1;\n'
        '}\n'
    )
    edit(r, p, o + synthetic, 'cp936')

def _pld2(r):
    # Delete the terminators of the 20005 composer window in sub_A15760
    # (the sender and the dtor). The window then runs into the 6708 ctor,
    # which the span guard must reject rather than derive a bogus length.
    p = LIST
    o = open(os.path.join(REPO, p), encoding='cp936', errors='replace').read()
    before = o.count('sub_A1A8D0((_DWORD **)a1, (unsigned __int16 *)v79, 1);')
    o = o.replace('          sub_A1A8D0((_DWORD **)a1, (unsigned __int16 *)v79, 1);\n', '', 1)
    o = o.replace('          CPacketComposer::possible_ctor_or_dtor_2(v79);\n', '', 1)
    edit(r, p, o, 'cp936')

def _s2c_cell(r):
    # The §2 plane table claimed 527 "distinct" opcodes while the headlines,
    # Vol 10 and the measured headings all say 526. Re-introduce the drift:
    # the tool must refuse its own breakdown.
    p = 'PROTOCOL_SPECIFICATION.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| **Primary Game TCP** | `S2C` | **`526`** (+ local `5`) |'
    new = '| **Primary Game TCP** | `S2C` | **`527`** (+ local `5`) |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, new, 1))

def _vol06_cell(r):
    # The Vol 06 coverage cell counts opcode-headings minus the whitelisted
    # 6030 duplicate (153 sections, 152 distinct S2C). Flip it to 153 and the
    # tool must refuse: the §1 table would then contradict its own total.
    p = 'PROTOCOL_SPECIFICATION.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| `152` S2C wire opcodes |'
    new = '| `153` S2C wire opcodes |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, new, 1))

def _s2c_zero(r):
    # S2C 1302 is one of the documented 38 header-only opcodes. Flip its
    # master-table cell to `4` B -- a server that trusts it corrupts the
    # frame boundary. The census tool must refuse.
    p = 'docs/protocol/05-tcp-s2c-opcodes-00010-06299.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| `0` B |'
    row = next(l for l in o.splitlines(keepends=True) if '| **`1302`** |' in l)
    assert row.rstrip('\n').endswith('| `0` B |')
    edit(r, p, o.replace(row, row.replace(old, '| `4` B |', 1), 1))

def _s2c_v10class(r):
    # Vol 10's class accounting claims 296 exact-fixed handlers. Nudge the
    # documented number; the census tool cross-checks Vol 10 against the
    # measured tables and must go red.
    p = 'docs/protocol/10-canonical-session-and-match-wire-schemas.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| Exact fixed | `296` |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| Exact fixed | `297` |', 1))

def _c2s_variant(r):
    # C2S 7900 is one of the 19 formula-cell senders excluded from Vol 11's
    # run. Make it look like a plain `4` B sender; the census
    # must notice the count went 394 -> 395.
    p = 'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| `4 + 4*count` B (`count <= 200`) | `0x00A2B7F0` |'
    new = '| `4` B (`0x4`) | `0x00A2B7F0` |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, new, 1))

def _c2s_cell_unsupported(r):
    # Pass 105, defect 40: 6053's master cell promised 15/19 B; both
    # senders stage into a 17-byte buffer (17/21 with the Room int32).
    # Re-introduce the 15 B literal; the detail-section coverage check
    # [E] must refuse.
    p = 'docs/protocol/03-tcp-c2s-opcodes-00002-07099.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| `17` B (`0x11`) or `21` B (`0x15`) | `0x0081BD40`, `0x00A95C90` |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| `15` B (`0x0F`) or `21` B (`0x15`) | `0x0081BD40`, `0x00A95C90` |', 1))

def _c2s_formula_drift(r):
    # Pass 105, defect 47: the 32107 subsystem formula drifted to
    # 12 + 23*N while the section and Vol 10 document 12 + 41*N
    # (41-byte per-peer records). Revert it; the subsystem-formula
    # check [F] must refuse.
    p = 'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = 'P2P Peer Mesh RTT & Reachability Matrix Report (`12 + 41*N` B) |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, 'P2P Peer Mesh RTT & Reachability Matrix Report (`12 + 23*N` B) |', 1))

def _p2p_cf_6707_23(r):
    # Pass 106, defect 49: 6707's per-peer record was decomposed as
    # "u32 playerId + u32 flag + 23 x u32 stats" = 100 B, contradicting
    # its own 104 B claim. Re-introduce it; the check [A] must refuse.
    p = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| `6707` | RX-Only | **`4 + 104·N`** | `sub_A31A50` — `int32 N` (`+0x00`), then at `+0x04 + 104*i` per peer: `uint32` (`+0x00`) + `int32` (`+0x04`) + `24 × float32` (`+0x08..+0x64`) = `26` fields × `4` B = `104` B per player |'
    new = '| `6707` | RX-Only | **`4 + 104·N`** | `sub_A31A50` — `u32 N`, then `N × (u32 playerId + u32 flag + 23 × u32 stats)` = `104` B per player |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, new, 1))

def _p2p_cf_vol01(r):
    # Pass 106: Vol 01's frame-table note carries every closed form.
    # Re-claim 6707 as 4 + 100·N; the surface cross-check [C] must refuse.
    p = 'docs/protocol/01-transports-framing-and-crypto.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '`6707` `4 + 104·N`'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '`6707` `4 + 100·N`', 1))

def _heading_hex(r):
    # Pass 107: flip one C2S detail heading's hex transcription
    # (### C2S `1003` (`0x03EB`) -> 0x03EC); the heading-hex check [B]
    # must refuse.
    p = 'docs/protocol/03-tcp-c2s-opcodes-00002-07099.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '### C2S `1003` (`0x03EB`)'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '### C2S `1003` (`0x03EC`)', 1))

def _vol08_hex(r):
    # Pass 107: flip one Vol 08 master-row hex (Observer 9001, 0x2329
    # -> 0x232A) — the only master table the suite hex-checked nowhere.
    # The new check [E] must refuse.
    p = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| **`9001`** | `0x2329` |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| **`9001`** | `0x232A` |', 1))

def _vol09_crash_hex(r):
    # Pass 108: flip one Vol 09 crash-TCP table hex (24001, 0x5DC1 ->
    # 0x5DC2). Cross-document check [A] must refuse.
    p = 'docs/protocol/09-launcher-bootstrap-http-and-pak-formats.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| **`24001`** | `0x5DC1` |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| **`24001`** | `0x5DC2` |', 1))

def _vol09_iga_status(r):
    # Pass 108: promote an IGA STATUS table row (**`6`** -> **`7`**).
    # The {2,4,5,6} set check [C] must refuse.
    p = 'docs/protocol/09-launcher-bootstrap-http-and-pak-formats.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| **`6`** | `Request_Schedule` + `Notify_Impression`'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| **`7`** | `Request_Schedule` + `Notify_Impression`', 1))

def _observer_hex(r):
    # Pass 109: flip Vol 08 sec 2.2's 9001 hex (0x2329 -> 0x232A).
    # The Observer identity check [A] must refuse.
    p = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| **`9001`** | `0x2329` | S2C |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| **`9001`** | `0x232A` | S2C |', 1))

def _observer_spec_cell(r):
    # Pass 109: shrink SPEC's Observer S2C component cell 5 -> 4 while
    # keeping the opcode list. The [B] cross-document check must refuse.
    p = 'PROTOCOL_SPECIFICATION.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| **Observer Broadcast TCP** | `S2C` | **`5`** (`9001, 9005..9008`) |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| **Observer Broadcast TCP** | `S2C` | **`4`** (`9001, 9005..9008`) |', 1))

def _c2s_hex(r):
    # C2S 15001 is the auth login packet. Nudge its hex one off; the
    # opcode<->hex transcription guard must refuse.
    p = 'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| **`15001`** | `0x3A99` |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| **`15001`** | `0x3A9A` |', 1))

def _sec2_total(r):
    # the §2 Total row reverts to a figure its own component cells cannot
    # produce; the totals-reconcile §2 check must refuse.
    p = 'PROTOCOL_SPECIFICATION.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '**`1,069` Wire / HTTP Opcodes**'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '**`1,070` Wire / HTTP Opcodes**', 1))

def _reg_table(r):
    # one defect-table row flips from fixed to open. Register and SPEC tallies
    # still agree, so only the new table re-derivation can catch it.
    p = 'docs/protocol/AUDIT-gap-register.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = 'to `527` and verifies the guard | **documentation / synchronization** | fixed |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, 'to `527` and verifies the guard | **documentation / synchronization** | open |', 1))

def _p2p6708_cell(r):
    # Vol 08 master-table cell reverts to the superseded formula the audit
    # removed; the 6708 schema verifier must refuse.
    p = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| `0` B (Req) / `102 + 48·N` B (Snapshot; `110 + 48·N` with the `dword_11B6A6C` TW tail) |'
    new = '| `0` B (Req) / `98 + 44·N` B (Snapshot, `+8` when `dword_11B6A6C`) |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, new, 1))

def _p2p6708_stride(r):
    # one actor-record offset stride silently narrows from 48 to 44; the
    # schema derivation (not the surface wording) must catch it.
    p = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| `28` | `+0x66+48*i+0x00` | `uint32` |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| `28` | `+0x66+44*i+0x00` | `uint32` |', 1))

def _pld3(r):
    # Append a dead builder whose only writer is a runtime-width memcpy.
    # The uncounted residual drifts 4 -> 5 and --expect-uncounted 4 must exit 1.
    p = LIST
    o = open(os.path.join(REPO, p), encoding='utf-8', errors='replace').read()
    dead = ('\n//----- (DEADBEEF) ------------------------------------------------\n'
            'int __thiscall sub_DEADBEEF(int this, _DWORD *a2)\n'
            '{\n'
            '  unsigned __int16 v4[8192];\n'
            '  int v5;\n'
            '  v5 = 0;\n'
            '  CPacketComposer::possible_ctor_or_dtor_0(v4, 1246);\n'
            '  sub_C6F530((int)v4, dword_11B6CEC, v5);\n'
            '  v5 = -1;\n'
            '  return CPacketComposer::possible_ctor_or_dtor_2(v4);\n'
            '}\n')
    open(os.path.join(r, 'FreeStyleU_DEVM.exe.c'), 'a', encoding='utf-8', errors='replace').write(dead)

def _vol2_slot(r):
    o = open(os.path.join(REPO, VOL2), encoding='utf-8').read()
    edit(r, VOL2, o.replace('| `35` |', '| `999` |', 1))

def _pak_carrier_trainingshop(r):
    # Pass 110: revert Vol 09's trainingshop carrier to a nonexistent band
    # member (S2C 6135 -> S2C 6138). The pak-carrier check [A] must refuse.
    p = 'docs/protocol/09-launcher-bootstrap-http-and-pak-formats.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = 'S2C 6135` result syncs'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, 'S2C 6138` result syncs', 1))

def _pak_carrier_9185_heading(r):
    # Pass 110: revert Vol 07's S2C 9185 heading to the old advisory title.
    # The pak-carrier check [D] must refuse.
    p = 'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = "### S2C `9185` (`0x23E1`) — Channel Select — Game Server IP/Port Redirect"
    assert o.count(old) == 1
    edit(r, p, o.replace(old, "### S2C `9185` (`0x23E1`) — Channel Select — Advisory", 1))

def _patch_manifest_flip(r):
    # Flip one byte of the stage-2 RC4 ciphertext at ciphertext offset 148
    # (== XML offset 84) — the first byte of the documented /ActionSlot.pak
    # crc ('1' of '19FE...'). RC4 is a stream cipher, so the corruption lands
    # exactly on that byte of the decrypted manifest; the pin must fail.
    p = os.path.join(r, 'Fullfileinfo.patch')
    b = bytearray(open(p, 'rb').read())
    off = 64 + 84
    assert b[off] == 0x3A, 'expected ciphertext byte at %d' % off
    b[off] = 0x3B   # '1' -> '0' lands on the decrypted crc's first hex digit
    open(p, 'wb').write(bytes(b))

def _asry_imm_flip(r):
    # Pass 114: flip the first immediate byte of the /ASRY stack run
    # ('/' -> '0'). asry-check must refuse: imm8 2F no longer spells '/'.
    patch(r, 0x00CCEF4B, b'\x30', b'\x2f')

def _crt_entry_flip(r):
    # Pass 113: flip the static-ctor table entry dword from 0x0105CE60
    # (sub_105CE60) to 0x0105CE61. The pinned crt-init-table evidence must
    # refuse: the sole file-wide occurrence no longer matches.
    patch(r, 0x0106DC00, b'\x61\xce\x05\x01', b'\x60\xce\x05\x01')

def _p2p_multi_tx_rx(r):
    # Pass 121: the two excluded multi-builder opcodes are no longer exempt from
    # checking. Corrupt BOTH named decomposers for 1027 in the replica listing
    # (the float32 reader sub_C6F2C0 -> the float16 reader sub_C6F140 in each
    # else-arm), so their RX arm totals become 3 + 4*2 = 11 B, which agrees with
    # NEITHER TX arm ({15, 19}). The new guard must refuse with exit 1.
    p = LIST
    o = open(os.path.join(REPO, p), encoding='cp936', errors='replace').read()
    a = '    sub_C6F2C0(a1, a5);\n    sub_C6F2C0(a1, (_DWORD *)a5 + 2);\n    sub_C6F2C0(a1, a6);\n    sub_C6F2C0(a1, a7);'
    b = '    sub_C6F140(a1, v8);\n    sub_C6F140(a1, v5);\n    sub_C6F140(a1, v6);\n    sub_C6F140(a1, v7);'
    a2 = '    sub_C6F2C0(a2, v9);\n    sub_C6F2C0(a2, &v10);\n    sub_C6F2C0(a2, v15);\n    sub_C6F2C0(a2, &v16);'
    b2 = '    sub_C6F140(a2, &v8);\n    sub_C6F140(a2, v5);\n    sub_C6F140(a2, v6);\n    sub_C6F140(a2, v7);'
    assert o.count(a) == 1 and o.count(a2) == 1
    edit(r, p, o.replace(a, b).replace(a2, b2), 'cp936')

def _p2p_multi_tx_no_evidence(r):
    # Pass 121: retarget Vol 08's two named 1027 decomposer VAs so no decomposer
    # can be located. Silence is a failure for an excluded opcode now, not a pass.
    p = VOL8
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    o = o.replace('0x00A22860', '0x00A2FF60').replace('0x00A542D0', '0x00A5FF70')
    edit(r, p, o)

def _adv_marker_flip(r):
    # Pass 121: every ADV row carries an inline ` **[CLASS]**` marker and
    # adv-convention-check.py enforces that the marker matches its classifier.
    # Flip one ABS marker to DYN; the tool must refuse.
    p = 'docs/protocol/05-tcp-s2c-opcodes-00010-06299.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| `ADV` | Advance `+128` B | `Src = (char *)Src + 128;` **[ABS]** |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| `ADV` | Advance `+128` B | `Src = (char *)Src + 128;` **[DYN]** |', 1))

def _adv_quote_flip(r):
    # Pass 112: Vol 07's lone parenthetical ADV row quotes `Src = a2 + 1;`;
    # flip its LHS to a second variable so the byte-cursor (absolute) census
    # drops by one. The pinned `adv-convention-check.py` must refuse.
    p = 'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    old = '| `ADV` | Advance `+4` B (`→ +0x04`) | `Src = a2 + 1;` (`a2` is `const void **`, so `a2 + 1` is `+4`) **[ABS]** |'
    assert o.count(old) == 1
    edit(r, p, o.replace(old, '| `ADV` | Advance `+4` B (`→ +0x04`) | `v99 = a2 + 1;` (`a2` is `const void **`, so `a2 + 1` is `+4`) **[ABS]** |', 1))

def _offset_handler_stub(r):
    # Pass 122: offset-handler-check.py derives every non-zero READ offset from
    # the handler bodies in the listing. Gut the listing and the tool must go
    # red -- it cannot locate anything, let alone hold its pinned floor.
    edit(r, LIST, 'int main(void){return 0;}\n')

def _offset_handler_vol_pin(r):
    # Pass 122: the tool pins the per-volume tested counts (1,849 non-zero READ
    # rows: 731/452/666). Strip the backticked offset from one READ row in
    # Vol 06 so the row no longer parses and the tested count drifts.
    p = VOL6
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    target = '| `READ` | `+0x18` · `int32/uint32` (`4` B) | `v80 = a2[6];` |'
    assert o.count(target) == 1, 'anchor row missing in Vol 06'
    edit(r, p, o.replace(target, '| `READ` | int32/uint32 | `v80 = a2[6];` |', 1))

def _literal_heading(r):
    # §5.1's heading advertised `274`, which no corpus rule reproduces. Putting a
    # stale distinct-count back must fail the literal census.
    p = 'docs/protocol/AUDIT-inventory.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '### 5.1 String literals: `280` distinct documented'
    assert o.count(a) == 1, 'inventory §5.1 heading not unique'
    edit(r, p, o.replace(a, '### 5.1 String literals: `274` distinct documented', 1))


def _literal_home(r):
    # The table filed `4.12` under a camera.pak fragment; the value really ships
    # in ui_login.pak/skin.bml. A wrong home must fail the row check.
    p = 'docs/protocol/AUDIT-inventory.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '| `PAK=ui_login.pak:skin.bml` | inside `[version]Ver4.12[/version]`'
    assert o.count(a) == 1, 'the 4.12 row is not unique'
    edit(r, p, o.replace(a, '| `FILE=camera.pak` | inside `[version]Ver4.12[/version]`', 1))


def _literal_section(r):
    # §5.3 put four `.rdata` literals in `.data`. The section table must catch it.
    p = 'docs/protocol/AUDIT-inventory.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '`1`× in `.rdata` `0x0108822C`'
    assert o.count(a) == 1, 'the build-token row is not unique'
    edit(r, p, o.replace(a, '`13`× in `.data` `0x0108822C`', 1))


def _rt_phantom(r):
    # Vol 02 cited 0x00811150 as the //rt gate; that address is not a boundary.
    p = VOL2
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = 'gates the `rt` chat command -> `C2S 40002` in `0x00702D30` and `0x00825E40`'
    assert o.count(a) == 1, 'the vol02 //rt gate sentence is not unique'
    edit(r, p, o.replace(a, 'gates `"//rt <gameID>"` -> `C2S 40002` in `0x00811150`', 1))


def _omt_phantom(r):
    # Vol 04 cited 0x00AE80A0 for "$OMT %d"; that function holds no such text.
    p = 'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '| `11` | `"$OMT %d"` | `0x00AE71D0` |'
    assert o.count(a) == 1, 'the $OMT row is not unique'
    edit(r, p, o.replace(a, '| `11` | `"$OMT %d"` | `0x00AE80A0` |', 1))


def _stub_discard(r):
    # §4.1 used to say the overridden opcodes could be discarded; the register
    # now scopes each to its empty base slot. Reinstating the blanket claim must
    # fail the census.
    p = 'docs/protocol/AUDIT-gap-register.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '**The three genuine ones are `7095`, `8302` and `9000`**'
    assert o.count(a) == 1, 'the genuine-stub sentence is not unique'
    edit(r, p, o.replace(a, 'A re-implementation `8204` `may be accepted and discarded`; '
                            'they change no state.\n\n' + a, 1))


def _stub_override_row(r):
    # Vol 01's dispatcher matrix is the evidence for the base slots. Marking one
    # override slot as the no-op instead must be caught.
    p = 'docs/protocol/01-transports-framing-and-crypto.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '| `+304` | `8202` | `0x00978AD0` *(no-op)* | `0x00978AD0` *(no-op)* |'
    assert o.count(a) == 1, 'the 8202 dispatcher row is not unique'
    edit(r, p, o.replace(a, '| `+304` | `8202` | `0x00978B30` *(no-op)* | `0x00978AD0` *(no-op)* |', 1))


def _c2s_size(r):
    # Vol 03's `memcpy(v13, Src, 0x29u)` is verbatim listing text; an off-by-one
    # in the size must not pass as a "size substitution".
    p = 'docs/protocol/03-tcp-c2s-opcodes-00002-07099.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    # the same first row appears in several variants; anchor on the section
    # heading so exactly one occurrence can be mutated
    # §1003 carries three variants and each opens with the same row; bound the
    # slice to variant 1 so exactly one occurrence can be mutated
    sec = o[o.index('### C2S `1003`'):o.index('- **Variant 2 Sender')]
    a = '| `+0x00` (`+0`) | `char[41]` (`41` B) | `memcpy(v13, Src, 0x29u);` |'
    assert sec.count(a) >= 1, 'the 1003 variant-1 first row is missing'
    edit(r, p, o.replace(sec, sec.replace(a, a.replace('0x29u', '0x2Au'), 1), 1))


def _c2s_var(r):
    # a fabricated decompiler local the cited function never declares
    p = 'docs/protocol/03-tcp-c2s-opcodes-00002-07099.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    sec = o[o.index('### C2S `1003`'):o.index('- **Variant 2 Sender')]
    a = '| `+0x00` (`+0`) | `char[41]` (`41` B) | `memcpy(v13, Src, 0x29u);` |'
    assert sec.count(a) >= 1, 'the 1003 variant-1 first row is missing'
    edit(r, p, o.replace(sec, sec.replace(a, a.replace('v13', 'v999'), 1), 1))


def _c2s_cites(r):
    # drop the sender VA line, so the section cites no function and its rows
    # cannot resolve at all
    p = 'docs/protocol/03-tcp-c2s-opcodes-00002-07099.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = ('- **Variant 1 Sender VA(s):** `0x005F5330`, `0x00623490`, '
         '`0x007117B0`, `0x00A735D0`  ')
    sec = o[o.index('### C2S `1003`'):o.index('- **Variant 2 Sender')]
    assert sec.count(a) == 1, 'the 1003 variant-1 sender line is not unique'
    edit(r, p, o.replace(sec, sec.replace(a, '- **Variant 1 Sender VA(s):** '
                                          '*(none)*  ', 1), 1))


def _p2p_row(r):
    # Vol 08's P2P tables are composer calls; a wrong local must fail.
    p = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    sec = o[o.index('### P2P `1032`'):o.index('### P2P `1033`',
                                              o.index('### P2P `1032`'))]
    a = '| `1` | `+0x00` | `uint8` | `1` | `sub_C6F680((int)v8, a2);` |'
    assert sec.count(a) == 1, 'the 1032 first row is not unique within its section'
    edit(r, p, o.replace(sec, sec.replace(a, a.replace('v8', 'v99'), 1), 1))


def _p2p_builder(r):
    # the section's evidence is the builder VA; moving it must fail.
    p = 'docs/protocol/08-observer-and-p2p-udp-protocol.md'
    o = open(os.path.join(REPO, p), encoding='utf-8').read()
    a = '- **Peer/Game TX Builder (`0x00A23D60`):**'
    assert o.count(a) == 1, 'the 1032 builder line is not unique'
    edit(r, p, o.replace(a, '- **Peer/Game TX Builder (`0x00A23D6A`):**', 1))


def _corpus_count(r):
    # §11's notice must name a corpus the tree actually has; `848` matches none.
    p = 'docs/protocol/09-launcher-bootstrap-http-and-pak-formats.md'
    o = open(os.path.join(r, p), encoding='utf-8').read()
    live = o.split('**⚠ Corrected Pass 132')[0]
    a = 'across all `1,029` modules'
    assert live.count(a) == 1, 'the corpus-size sentence is not unique'
    edit(r, p, o.replace(a, 'across all `848` modules', 1))


def _corpus_zero(r):
    # Restore the historical sentence (defect 105): one list that describes
    # `203.73.22.71` as shipping in `Option.ini` and then claims `0` byte-level
    # occurrences for it. The corrected text no longer contains that phrasing,
    # so the mutation has to PUT IT BACK -- rewriting the current sentence is not
    # a mutation of the defect, and an earlier version of this helper did exactly
    # that and killed nothing.
    p = 'docs/protocol/09-launcher-bootstrap-http-and-pak-formats.md'
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = ('`203.73.22.71` and `patch2k8.fsonline.com.tw` are **not** compiled '
         'either, but they are not absent: each occurs exactly once, in '
         '`Option.ini`')
    assert o.count(a) == 1, 'the endpoint placement sentence is not unique'
    edit(r, p, o.replace(a, '`203.73.22.71` (ships in `Option.ini`) and '
                            '`patch2k8.fsonline.com.tw` are external and occur '
                            '`0` times', 1))


def _vslot_cell(r):
    # Vol 01's matrix said slot `+328` of `CLogicLayer_GamePlayGround` dispatches
    # `sub_982800` (Process_FC_TeamMemberInfoInGame). Move the citation one slot:
    # the neighbouring slot holds a code pointer too, so cited-vtable-verify.py
    # still passes -- only a check that reads the dword at base+slot refuses it.
    p = VOL1
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '| `+328` | `6017`'
    assert o.count(a) == 1, 'the 6017 matrix row is not unique'
    edit(r, p, o.replace(a, '| `+324` | `6017`', 1))

def _vslot_noop(r):
    # A `no-op` mark on a cell that resolves to real code sends a reader looking
    # for a stub that does not exist. Mark the 6017 PlayGround override no-op.
    p = VOL1
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '**`0x00982800`** *(`Process_FC_TeamMemberInfoInGame`)*'
    assert o.count(a) == 1, 'the 6017 override cell is not unique'
    edit(r, p, o.replace(a, '`0x00982800` *(no-op)*', 1))

def _vslot_head(r):
    # The heading claims `vtable+320` of `CLogicLayer_GamePractice` is the 8264
    # override `0x0099F700`. Slot +320 of that table is not it; +320 is 8264's
    # BASE slot in `CLogicLayer_Game`. Move the slot by four.
    p = VOL7
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '#### Polymorphic `CLogicLayer_GamePractice` Override (`vtable+324` → `0x0099F910`)'
    assert o.count(a) == 1, 'the 8803 override heading is not unique'
    edit(r, p, o.replace(a, a.replace('+324', '+320'), 1))

def _vslot_forwards(r):
    # `sub_97C9A0` forwards with `cmdId = 20`, not `0`; the cmdId in the prose is
    # a literal in the body and nothing else reads it.
    p = VOL5
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = "notice payload via `vtable+160` (`cmdId = 20`) to Layer `60`"
    assert o.count(a) == 1, 'the 97C9A0 Forwards row is not unique'
    edit(r, p, o.replace(a, "notice payload via `vtable+160` (`cmdId = 0`) to Layer `60`", 1))

def _vslot_p2p(r):
    # Vol 08 says the Practice layer overrides `P2P 1300` at `vtable + 244`.
    # `CLogicLayer_GamePractice`+244 is `0x00989B00`; `CLogicLayer_Game`+244 is
    # `0x00A1CBE0`. Swap the quoted base so the cite points at the base class.
    p = VOL8
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = 'vtable `0x010AD484 + 244`'
    assert o.count(a) == 1, 'the P2P practice slot cite is not unique'
    edit(r, p, o.replace(a, 'vtable `0x010B00D4 + 244`', 1))

def _pair_count(r):
    # Vol 06's header said `153` for one pass. The count is of distinct opcodes,
    # not of `###` headings, and the difference only shows up when a section is
    # duplicated -- which is exactly how `6030` slipped in unnoticed.
    p = VOL6
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '**Opcodes in this Volume:** `152` wire opcodes.'
    assert o.count(a) == 1, 'the Vol 06 header count is not unique'
    edit(r, p, o.replace(a, '**Opcodes in this Volume:** `153` wire opcodes.', 1))

def _pair_title(r):
    # A volume whose title range stops matching its filename is how a section
    # ends up in a volume that disowns it. Move Vol 05's upper bound.
    p = VOL5
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '(`11`–`6299` + Internal Event `5`)'
    assert o.count(a) == 1, 'the Vol 05 title range is not unique'
    edit(r, p, o.replace(a, '(`11`–`6300` + Internal Event `5`)', 1))

def _pair_dangling(r):
    # Retarget `C2S 15001`'s counterpart at an opcode with no section. Nothing
    # reads this line: it is prose pointing at something that does not exist.
    p = 'docs/protocol/04-tcp-c2s-opcodes-07100-40002.md'
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '### C2S `15001`'
    i = o.index(a)
    j = o.index('**Paired S2C Counterpart:** `S2C 1004`', i)
    edit(r, p, o[:j] + '**Paired S2C Counterpart:** `S2C 1005`' + o[j + len('**Paired S2C Counterpart:** `S2C 1004`'):])

def _pair_duplicate(r):
    # The `6030` duplicate is documented and explained. A second, unexplained
    # one is the accident this check exists to catch: copy Vol 05's `6206`
    # section into Vol 06, where it is out of range and already documented.
    p5 = VOL5
    p6 = VOL6
    o5 = open(os.path.join(r, p5), encoding='utf-8').read()
    o6 = open(os.path.join(r, p6), encoding='utf-8').read()
    start = o5.index('### S2C `6206`')
    nxt = o5.index('\n### ', start + 1)
    block = o5[start:nxt + 1]
    # Vol 05's sections mostly carry a `Paired C2S Counterpart` line; only ~41 of
    # 139 do not. Pasting one of the 41 shifts the total edge count by one, and
    # [B]'s `668` gate fires on the count rather than on the duplicate, which is
    # a weaker signal than what this case is about. Strip the line so the only
    # thing that moves is [D].
    block = re.sub(r'\*\*Paired C2S Counterpart:\*\*[^\n]*\n', '', block)
    anchor = '\n### S2C `6300`'
    assert o6.count(anchor) == 1, 'the 6300 section anchor is not unique'
    edit(r, p6, o6.replace(anchor, '\n' + block + '\n### S2C `6300`', 1))

def _pair_note(r):
    # [C] accepts one out-of-range section BECAUSE the volume explains it. Delete
    # the explanation and the exception must stop being accepted.
    p = VOL6
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = 'Pass 50 added this section; Pass 60 corrected its provenance'
    assert o.count(a) == 1, 'the 6030 explanation is not unique'
    edit(r, p, o.replace(a, 'This section duplicates Volume 05', 1))

def _pair_internal(r):
    # Vol 05 counts `139` wire opcodes and one internal event, separately. Count
    # the event as wire traffic and the header stops matching the contents.
    p = VOL5
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '`139` wire opcodes + internal local disconnect event `5`'
    assert o.count(a) == 1, 'the Vol 05 internal-event header is not unique'
    edit(r, p, o.replace(a, '`140` wire opcodes + internal local disconnect event `5`', 1))

def _rep_gate(r):
    # §12.1's gate table says container A is filled only when the spectator flag
    # at `+6744` is clear. Drop that test from the recording decision and the
    # premise fails: the volume would be describing a guard the code does not have.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '| `*(state + 6744) == 0` (spectator-view flag) |'
    assert o.count(a) == 1, 'the spectator-flag gate row is not unique'
    edit(r, p, o.replace(a, '| `*(state + 6744) != 0` (spectator-view flag) |', 1))

def _rep_sample(r):
    # The doubt is "no sample exists". If the tool stopped noticing a sample, the
    # doubt would stay open for the wrong reason. Point it at a path with one.
    p = 'replay/FS.txt'
    edit(r, p, 'FSB_REPLAY_STUB')       # edit() makes the parent dirs

def _rep_header(r):
    # §12.1 says the four scalars are written at +0x00/+0x04/+0x20/+0x24. Swap
    # the first two: the struct offsets are non-monotonic on purpose, so a
    # re-sorted header is exactly the error the sentence exists to prevent.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = 'write(a2, this + 0x00, 4);   /* 0  float32 version   */'
    b = 'write(a2, this + 0x04, 4);   /* 1  uint32  stageId   */'
    assert o.count(a) == 1 and o.count(b) == 1, 'the first two header writes are not unique'
    o = o.replace(a, '@@A@@', 1).replace(b, a, 1).replace('@@A@@', b, 1)
    edit(r, p, o)

def _hsb_size(r):
    # §10.1 says `11,368` B. Change the printed size and only a tool that
    # re-reads the file can notice.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '**`HackShield.hsb` (`11,368` bytes)**'
    assert o.count(a) == 1, 'the .hsb size sentence is not unique'
    edit(r, p, o.replace(a, a.replace('11,368', '11,376'), 1))

def _hsb_digest(r):
    # The 16-B digest at +0x04 is printed byte for byte. Flip one printed byte.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '47 D6 17 BD C9 EA C1 4F A9 FC 6F AA 87 5F E3 94'
    assert o.count(a) == 1, 'the digest row is not unique'
    edit(r, p, o.replace(a, '47 D6 17 BD C9 EA C1 4F A9 FC 6F AA 87 5F E3 95', 1))

def _hsb_memcrc(r):
    # `2,197` words is the closed form ceil(0x008937A5/0x1000)+1. Change the
    # printed count to a number that still "looks right".
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '**`2,197 × uint32` (`8,788` B)**'
    assert o.count(a) == 1, 'the MEMCRC word-count sentence is not unique'
    edit(r, p, o.replace(a, '**`2,196 × uint32` (`8,788` B)**', 1))

def _hsb_filehash(r):
    # FILEHASH record 1 is id 0x002ED2A8 / 1,008,064 B. Change the id.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '`id=0x002ED2A8`, `size=1,008,064` B'
    assert o.count(a) == 1, 'the FILEHASH record-1 sentence is not unique'
    edit(r, p, o.replace(a, '`id=0x002ED2A9`, `size=1,008,064` B', 1))

def _hsb_dir(r):
    # SVRCONF starts at +0x90. Move it to +0x92 — the bytes are still there,
    # just not at the offset the table prints.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '| **`[1]`** | `"SVRCONF"` | `0x00000090` | `16` B |'
    assert o.count(a) == 1, 'the SVRCONF directory row is not unique'
    edit(r, p, o.replace(a, '| **`[1]`** | `"SVRCONF"` | `0x00000092` | `16` B |', 1))

def _hs_tree_count(r):
    # The subtitle the section opens with said "18 PE32 modules" for a tree
    # that holds 34. Reintroduce the scope slip.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = 'so the `HackShield/` subtree is **`34` PE32 modules / `4,326,332` B**'
    assert o.count(a) == 1, 'the subtree-scope sentence is not unique'
    edit(r, p, o.replace(a, 'so the `HackShield/` subtree is **`18` PE32 modules / '
                           '`4,326,332` B**', 1))

def _hs_tree_size(r):
    # One per-file size in the 18-module table. Only a re-read of the disk can
    # notice, and only if the tool keys on the row rather than the total.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '| `HackShield/AhnUpGS.dll` | `183,648` |'
    assert o.count(a) == 1, 'the AhnUpGS row is not unique'
    edit(r, p, o.replace(a, '| `HackShield/AhnUpGS.dll` | `183,684` |', 1))

def _hs_tree_scd(r):
    # The 6 signature databases were the invisible 2.4 MB. Perturb one MD5.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '`asc/0sgame.scd` | `2,080,112` | `5d91c296613c7c2be67948d9878e1e86`'
    assert o.count(a) == 1, 'the 0sgame.scd row is not unique'
    edit(r, p, o.replace(a, '`asc/0sgame.scd` | `2,080,112` | '
                           '`5d91c296613c7c2be67948d9878e1e87`', 1))

def _hs_tree_abi(r):
    # The "same 14 exports" claim is the only thing that makes the 16 modules
    # one family. Drop one symbol from the printed ABI.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '`MMInitThread`, `MMInitialize`, `MMUpdateModules`'
    assert o.count(a) == 1, 'the printed ABI list is not unique'
    edit(r, p, o.replace(a, '`MMInitThread`, `MMUpdateModules`', 1))

def _hs_tree_staging(r):
    # Re-assert the withdrawn "only one file does not match" sentence.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '**`30` inflate byte-identical'
    assert o.count(a) == 1, 'the staging breakdown is not unique'
    edit(r, p, o.replace(a, '**`34` inflate byte-identical', 1))

def _cfg_mst_row(r):
    # One text cell of the JcMsgList table. Only a re-read of the 613 B file
    # can notice, and only if the tool compares source to bytes escape-aware.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '| `10` | `00003_0` | `3` / `0` | `Connection Failure.` |'
    assert o.count(a) == 1, 'the Connection Failure row is not unique'
    edit(r, p, o.replace(a, '| `10` | `00003_0` | `3` / `0` | `Connection Failed.` |', 1))

def _cfg_mst_count(r):
    # recordCount is 12 and equals wTableVersion. Change one of them alone.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '| `+0x10` | `uint32` | `recordCount` | `12` (`0C 00 00 00`) |'
    assert o.count(a) == 1, 'the recordCount row is not unique'
    edit(r, p, o.replace(a, '| `+0x10` | `uint32` | `recordCount` | `13` (`0D 00 00 00`) |', 1))

def _cfg_xml_markup(r):
    # Re-introduce the invented markup the pass removed.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '  - `<Packer port="15555" algorithm="1"/>` — one self-closing element'
    assert o.count(a) == 1, 'the Packer bullet is not unique'
    edit(r, p, o.replace(a, '  - `<Packer><Network port="15555" />'
                           '<Compress algorithm="1" /></Packer>` — one parent element', 1))

def _cfg_gamecfg(r):
    # One of the 13 XML gates, flipped.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '<camerast>6</camerast>'
    assert o.count(a) == 1, 'the camerast gate is not unique'
    edit(r, p, o.replace(a, '<camerast>7</camerast>', 1))

def _cfg_env(r):
    # One plaintext record of the decrypted journal.
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '`00000000_SERVER      =FS2008_Taiwan`'
    assert o.count(a) == 1, 'the SERVER record is not unique'
    edit(r, p, o.replace(a, '`00000000_SERVER      =FS2009_Taiwan`', 1))

def _packed_prefix(r):
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '`T_MSG_VL_MINIGAME_*` `63`'
    assert o.count(a) == 1
    edit(r, p, o.replace(a, '`T_MSG_VL_MINIGAME_*` `57`', 1))

def _packed_encoding(r):
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = 'seven decode strictly as `cp950`'
    assert o.count(a) == 1
    edit(r, p, o.replace(a, 'all decode strictly as `cp950`', 1))

def _packed_item_doc(r):
    p = 'docs/protocol/10-canonical-session-and-match-wire-schemas.md'
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '`6,413` distinct `ItemCode` values'
    assert o.count(a) == 1
    edit(r, p, o.replace(a, '`6,414` distinct `ItemCode` values', 1))

def _packed_doc_row(r):
    p = VOL9
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '**`trainingshop.txt`** `96` rows'
    assert o.count(a) == 1
    edit(r, p, o.replace(a, '**`trainingshop.txt`** `95` rows', 1))

def _packed_payload(r):
    # The replica's pak is a symlink: unlink it BEFORE writing the local copy.
    p = os.path.join(r, 'text_data.pak')
    data = open(p, 'rb').read()
    a = b'T_MSG_VL_MINIGAME_REWORD_06'
    assert data.count(a) == 1
    os.unlink(p)
    with open(p, 'wb') as f:
        f.write(data.replace(a, b'T_MSG_VL_OTHERAME_REWORD_06', 1))

def _s2c_false_heading(r):
    p = 'docs/protocol/06-tcp-s2c-opcodes-06300-07999.md'
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '### S2C `6315` (`0x18AB`) — In-Game Match — Payload-Bearing Signal'
    assert o.count(a) == 1
    edit(r, p, o.replace(a, a.replace('Payload-Bearing', 'Header-Only'), 1))

def _s2c_false_layout(r):
    p = 'docs/protocol/10-canonical-session-and-match-wire-schemas.md'
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = '`6314`, `6315` and `6712` read `u8 + char[15] + char[21] + u32`'
    assert o.count(a) == 1
    edit(r, p, o.replace(a, '`6314`, `6315` and `6712` read `u32 + u32 + char[33]`', 1))

def _s2c_harness_claim(r):
    p = 'docs/protocol/11-executable-reference-encode-decode-harness.md'
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = 'this test does **not** execute client handlers'
    assert o.count(a) == 1
    edit(r, p, o.replace(a, 'this test executes client handlers', 1))

def _s2c_9157_branch(r):
    p = 'docs/protocol/07-tcp-s2c-opcodes-08000-40003.md'
    o = open(os.path.join(r, p), encoding='utf-8').read()
    a = 'only when `v26 == 0`: extra `4` B'
    assert o.count(a) == 1
    edit(r, p, o.replace(a, 'always: no extra bytes', 1))

def _s2c_listing_layout(r):
    p = EXE + '.c'
    o = open(os.path.join(r, p), encoding='cp936', errors='replace').read()
    marker = '//----- (005EEA30)'
    start = o.index(marker)
    end = o.index('//----- (', start + len(marker))
    body = o[start:end]
    a = 'memcpy(Source, (const void *)(a2 + 1), 0xFu);'
    assert body.count(a) == 1
    # Preserve original bytes outside the edited ASCII sequence, even if the
    # cp936 listing contains undecodable bytes.
    path = os.path.join(r, p)
    data = open(path, 'rb').read()
    begin = data.index(marker.encode('ascii'))
    finish = data.index(b'//----- (', begin + len(marker))
    segment = data[begin:finish]
    assert segment.count(a.encode('ascii')) == 1
    with open(path, 'wb') as f:
        f.write(data[:begin] + segment.replace(a.encode('ascii'), a.replace('0xFu', '0xEu').encode('ascii'), 1) + data[finish:])

CASES = [
    ('pe-rep-containers: B element push 4 -> 2', 'pe-rep-containers.py', _b_push),
    ('pe-rep-containers: header push 4 -> 2',     'pe-rep-containers.py', _hdr),
    ('pe-rep-element: loop1 trip 14 -> 13',       'pe-rep-element.py',    _loop1),
    ('pe-rep-element: loop1 trip 14 -> 0',        'pe-rep-element.py',    _loop1z),
    ('pe-rep-element: loop2 trip 20 -> 13',       'pe-rep-element.py',    _loop2),
    ('lua-const-verify: STATE_STAND 1 -> 99',     'lua-const-verify.py',  _lua_val),
    ('lua-const-verify: drop STATE_MOVE',         'lua-const-verify.py',  _lua_drop),
    ('lua-const-verify: add undocumented const',  'lua-const-verify.py',  _lua_add),
    ('option-table-verify: corrupt a slot',       'option-table-verify.py', _vol2_slot),
    ('option-table-verify: dead store to slot 158 (dword_11B6A68)', 'option-table-verify.py', _option_slot_mutator),
    ('pe-all-builders: builder 1000 writes 1->4', 'pe-all-builders.py',   _op1000),
    ('pe-all-builders: 6633 loses its 19 B arm in Vol 08', 'pe-all-builders.py', _pe_arm_set),
    ('observer-tcp-verify: 9009 condition clause removed', 'observer-tcp-verify.py', _obs9009_condition),
    ('gap-register-verify: HackShield polarity inverted in Vol 02', 'gap-register-verify.py', _hackshield_polarity),
    ('hs-returncode-check: 261 mapped to the wrong message', 'hs-returncode-check.py', _hs_returncode_row),
    ('hs-staging-check: staging described as empty again', 'hs-staging-check.py', _hs_staging_empty),
    ('pak-census-check: camera.pak .xml exception scattered', 'pak-census-check.py', _pak_camera_xml),
    ('bcomsend-census-check: phantom sub_647E80 restored', 'bcomsend-census-check.py', _bcomsend_phantom),
    ('float16-check: exponent mask re-introduced', 'float16-check.py', _float16_mask),
    ('composer-check: phantom sub_C6F3E0 seal restored', 'composer-check.py', _composer_phantom),
    ('addr-boundary-census: phantom sub_4F540 node lookup restored', 'addr-boundary-census.py', _addr_phantom),
    ('audit-doc-sync: stale defect upper bound restored', 'audit-doc-sync.py', _inventory_stale_bound),
    ('literal-provenance: §5.1 heading back to 274', 'literal-provenance-census.py', _literal_heading),
    ('literal-provenance: 4.12 routed to camera.pak again', 'literal-provenance-census.py', _literal_home),
    ('literal-provenance: build token back in .data with 13x', 'literal-provenance-census.py', _literal_section),
    ('literal-provenance: //rt gate phantom 0x00811150 restored', 'literal-provenance-census.py', _rt_phantom),
    ('literal-provenance: $OMT literal cited at sub_AE80A0', 'literal-provenance-census.py', _omt_phantom),
    ('stub-override: blanket discard claim restored', 'stub-override-census.py', _stub_discard),
    ('stub-override: base slot VA moved to a non-stub', 'stub-override-census.py', _stub_override_row),
    ('c2s-quote: size off by one', 'c2s-quote-census.py', _c2s_size),
    ('c2s-quote: fabricated decompiler local', 'c2s-quote-census.py', _c2s_var),
    ('c2s-quote: section cites no function', 'c2s-quote-census.py', _c2s_cites),
    ('p2p-quote: misquoted composer local', 'p2p-quote-census.py', _p2p_row),
    ('p2p-quote: builder VA moved off the function', 'p2p-quote-census.py', _p2p_builder),
    ('corpus-occurrence: stale 848 corpus size', 'corpus-occurrence-census.py', _corpus_count),
    ('corpus-occurrence: zero claim for a shipped value', 'corpus-occurrence-census.py', _corpus_zero),
    ('vtable-slot: matrix row moved one slot', 'vtable-slot-census.py', _vslot_cell),
    ('vtable-slot: override cell marked no-op', 'vtable-slot-census.py', _vslot_noop),
    ('vtable-slot: heading names the wrong slot', 'vtable-slot-census.py', _vslot_head),
    ('vtable-slot: Forwards cmdId altered', 'vtable-slot-census.py', _vslot_forwards),
    ('vtable-slot: P2P cite points at the base class', 'vtable-slot-census.py', _vslot_p2p),
    ('opcode-pairing: header count drift 152 -> 153', 'opcode-pairing-census.py', _pair_count),
    ('opcode-pairing: title range stops matching contents', 'opcode-pairing-census.py', _pair_title),
    ('opcode-pairing: counterpart names a missing section', 'opcode-pairing-census.py', _pair_dangling),
    ('opcode-pairing: a second undocumented duplicate', 'opcode-pairing-census.py', _pair_duplicate),
    ('opcode-pairing: the 6030 explanation deleted', 'opcode-pairing-census.py', _pair_note),
    ('opcode-pairing: internal event counted as wire', 'opcode-pairing-census.py', _pair_internal),
    ('rep-premise: spectator gate inverted in the volume', 'rep-writer-premise-verify.py', _rep_gate),
    ('rep-premise: a sample appears in replay/', 'rep-writer-premise-verify.py', _rep_sample),
    ('rep-premise: header writes re-sorted', 'rep-writer-premise-verify.py', _rep_header),
    ('packed-text: prefix count excludes REWORD', 'packed-text-inventory-verify.py', _packed_prefix),
    ('packed-text: misleading encoding claim', 'packed-text-inventory-verify.py', _packed_encoding),
    ('packed-text: unique items in Vol 10', 'packed-text-inventory-verify.py', _packed_item_doc),
    ('packed-text: training row count', 'packed-text-inventory-verify.py', _packed_doc_row),
    ('packed-text: archive key altered', 'packed-text-inventory-verify.py', _packed_payload),
    ('launcher-config: one JcMsgList text cell drifts', 'launcher-config-verify.py', _cfg_mst_row),
    ('launcher-config: recordCount no longer 12', 'launcher-config-verify.py', _cfg_mst_count),
    ('launcher-config: project.xml markup re-invented', 'launcher-config-verify.py', _cfg_xml_markup),
    ('launcher-config: one game.cfg gate flipped', 'launcher-config-verify.py', _cfg_gamecfg),
    ('launcher-config: one .env record drifts', 'launcher-config-verify.py', _cfg_env),
    ('hackshield-tree: subtree scope back to 18 modules', 'hackshield-tree-check.py', _hs_tree_count),
    ('hackshield-tree: one module size drifts', 'hackshield-tree-check.py', _hs_tree_size),
    ('hackshield-tree: one .scd MD5 byte flipped', 'hackshield-tree-check.py', _hs_tree_scd),
    ('hackshield-tree: ABI loses a symbol', 'hackshield-tree-check.py', _hs_tree_abi),
    ('hackshield-tree: staging count rewritten', 'hackshield-tree-check.py', _hs_tree_staging),
    ('hsb-container: printed size drifts', 'hsb-container-verify.py', _hsb_size),
    ('hsb-container: digest byte flipped', 'hsb-container-verify.py', _hsb_digest),
    ('hsb-container: MEMCRC word count off by one', 'hsb-container-verify.py', _hsb_memcrc),
    ('hsb-container: FILEHASH record id altered', 'hsb-container-verify.py', _hsb_filehash),
    ('hsb-container: SVRCONF offset moved', 'hsb-container-verify.py', _hsb_dir),
    ('hs-staging-check: ehsvc shim relabelled as the service', 'hs-staging-check.py', _hs_ehsvc_shim),
    ('pe-width-tables: writer 0xC6F580 width 2->3', 'pe-width-tables.py',  _width),
    ('totals-reconcile: spec headline 1,074->1,075', 'totals-reconcile.py', _spec_total),
    ('totals-reconcile: audit target 1,074->1,073', 'totals-reconcile.py', _audit_total),
    ('totals-reconcile: §2 S2C cell 526->527', 'totals-reconcile.py', _s2c_cell),
    ('totals-reconcile: §1 Vol 06 cell 152->153', 'totals-reconcile.py', _vol06_cell),
    ('s2c-payload: nonzero section called header-only', 's2c-payload-census.py', _s2c_false_heading),
    ('s2c-payload: 41-byte layouts conflated', 's2c-payload-census.py', _s2c_false_layout),
    ('s2c-payload: reference harness overclaimed', 's2c-payload-census.py', _s2c_harness_claim),
    ('s2c-payload: 9157 branch omitted', 's2c-payload-census.py', _s2c_9157_branch),
    ('s2c-payload: listing layout altered', 's2c-payload-census.py', _s2c_listing_layout),
    ('s2c-payload-census: header-only op 1302 -> 4 B', 's2c-payload-census.py', _s2c_zero),
    ('s2c-payload-census: Vol 10 exact-fixed class 296->297', 's2c-payload-census.py', _s2c_v10class),
    ('c2s-payload-census: variant cell op 7900 -> plain 4 B', 'c2s-payload-census.py', _c2s_variant),
    ('totals-reconcile: §2 Total 1069->1070', 'totals-reconcile.py', _sec2_total),
    ('gap-register-verify: defect-table drift 35->open', 'gap-register-verify.py', _reg_table),
    ('p2p-6708-verify: master cell reverts to 98+44', 'p2p-6708-verify.py', _p2p6708_cell),
    ('p2p-6708-verify: actor stride 48->44', 'p2p-6708-verify.py', _p2p6708_stride),
    ('payload-length-derive: uncounted residual 4->5', 'payload-length-derive.py', _pld3, ('--expect-uncounted', '4')),
    ('c2s-payload-census: hex⇔opcode 15001 0x3A99->0x3A9A', 'c2s-payload-census.py', _c2s_hex),
    ('c2s-payload-census: master cell re-promises 15 B (6053)', 'c2s-payload-census.py', _c2s_cell_unsupported),
    ('c2s-payload-census: 32107 subsystem formula 41->23*N', 'c2s-payload-census.py', _c2s_formula_drift),
    ('p2p-closedforms-verify: 6707 record reverts to 23 x u32 stats', 'p2p-closedforms-verify.py', _p2p_cf_6707_23),
    ('p2p-closedforms-verify: Vol 01 6707 closed form 104->100', 'p2p-closedforms-verify.py', _p2p_cf_vol01),
    ('heading-hex-verify: C2S heading hex drifted 0x03EB->0x03EC', 'heading-hex-verify.py', _heading_hex),
    ('heading-hex-verify: Vol 08 observer hex 0x2329->0x232A', 'heading-hex-verify.py', _vol08_hex),
    ('vol09-wire-verify: crash-TCP hex 0x5DC1->0x5DC2 (24001)', 'vol09-wire-verify.py', _vol09_crash_hex),
    ('vol09-wire-verify: IGA STATUS row 6 -> 7', 'vol09-wire-verify.py', _vol09_iga_status),
    ('observer-tcp-verify: 9001 hex 0x2329->0x232A', 'observer-tcp-verify.py', _observer_hex),
    ('observer-tcp-verify: SPEC S2C observer cell 5->4', 'observer-tcp-verify.py', _observer_spec_cell),
    ('p2p-tx-rx-crosscheck: RX reads 4 B where TX reads 1', 'p2p-tx-rx-crosscheck.py', _doc_len),
    ('dispatch-coverage: delete documented op 1000', 'dispatch-coverage.py', _disp_doc),
    ('dispatch-coverage: delete documented Observer op 9001', 'dispatch-coverage.py', _disp_obs9001),
    ('plane-coverage: strip P2P builder mentions', 'plane-coverage.py', _plane_p2p),
    ('payload-length-derive: corpus / derived-opcode census', 'payload-length-derive.py', _pld),
    ('payload-length-derive: window terminator removed (span guard)', 'payload-length-derive.py', _pld2),
    ('pe-gate-bytecode-verify: slot 95 final store 1->0', 'pe-gate-bytecode-verify.py', _gate_slot95),
    ('pe-gate-compare-forms: gate compare $0x0 -> $0x1', 'pe-gate-compare-forms.py', _gate_form),
    ('pe-call-sequence: builder 1000 writer width changed', 'pe-call-sequence.py', _callseq),
    ('opcode-spelling-census: source truncated to a stub', 'opcode-spelling-census.py', _spell),
    ('cited-va-resolve: reintroduce interior address B0C140', 'cited-va-resolve.py', _cited),
    ('cited-addr-classify: bare interior citation, no delta', 'cited-addr-classify.py', _cited_addr),
    ('gap-register-verify: §3 telemetry count 968 -> 969', 'gap-register-verify.py', _register_const_count),
    ('cited-vtable-verify: ASCII vtable claim', 'cited-vtable-verify.py', _cited_vtable),
    ('cited-launcher-classify: interior cite, no delta', 'cited-launcher-classify.py', _launcher_classify),
    ('cited-launcher-classify: Updator string-site mismatch', 'cited-launcher-classify.py', _updator_string),
    ('gap-register-verify: SPEC tally drift', 'gap-register-verify.py', _spec_tally),
    ('gap-register-verify: register mutation-count drift', 'gap-register-verify.py', _register_mutation_count),
    ('rep-roundtrip-verify: A wire size 138 -> 137', 'rep-roundtrip-verify.py', _rep_a_wire),
    ('p2p-gate-verify: slot 95 final store 1 -> 0', 'p2p-gate-verify.py', _p2p_slot95_zero),
    ('p2p-gate-verify: write through CClientOption singleton', 'p2p-gate-verify.py', _p2p_singleton_write),
    ('byte-semantics: decomposed byte used as a mask', 'byte-semantics.py', _byte_semantics_mask),
    ('field-writer-census: added slot-158 writer', 'field-writer-census.py', _field_writer_slot158, ['--slot', '158', '--expect', '16']),
    ('harness-accounting-verify: SPEC round-trip drift 729->730', 'harness-accounting-verify.py', _harness_roundtrip),
    ('pak-carrier-verify: trainingshop reverts to S2C 6138', 'pak-carrier-verify.py', _pak_carrier_trainingshop),
    ('pak-carrier-verify: 9185 heading reverts to Advisory', 'pak-carrier-verify.py', _pak_carrier_9185_heading),
    ('adv-convention-check: byte-cursor ADV quote flipped to second cursor', 'adv-convention-check.py', _adv_quote_flip),
    ('crt-init-table: static-ctor entry 0x0105CE60 -> 0x0105CE61', 'crt-init-table.py', _crt_entry_flip),
    ('asry-check: /ASRY immediate 0x2F -> 0x30', 'asry-check.py', _asry_imm_flip),
    ('vol07-8002-quote-check: READ quote no longer in function', 'vol07-8002-quote-check.py', _vol07_8002_quote),
    ('vol07-9142-quote-check: READ quote no longer in function', 'vol07-9142-quote-check.py', _vol07_9142_quote),
    ('vol-quote-census: one token of a Vol 05 quote altered', 'vol-quote-census.py', _vol_census_quote),
    ('slot-disp-scan: slot-95 store displacement moved to slot 94', 'slot-disp-scan.py', _slot_disp_census),
    ('vol-quote-census: a sub-handler anchor removed', 'vol-quote-census.py', _vol_census_drop_anchor),
    ('option-loader-keys: clientoption key byte flipped', 'option-loader-keys.py', _optkey_pak),
    ('singleton-store-scan: loader store redirected off the singleton', 'singleton-store-scan.py', _singleton_loader_redirect),
    ('patch-manifest-verify: stage-2 ciphertext byte flips /ActionSlot.pak CRC digit', 'patch-manifest-verify.py', _patch_manifest_flip),
    ('p2p-tx-rx-crosscheck: excluded-op RX agrees with no TX arm', 'p2p-tx-rx-crosscheck.py', _p2p_multi_tx_rx),
    ('p2p-tx-rx-crosscheck: excluded-op decomposer evidence removed', 'p2p-tx-rx-crosscheck.py', _p2p_multi_tx_no_evidence),
    ('adv-convention-check: ABS inline marker flipped to DYN', 'adv-convention-check.py', _adv_marker_flip),
    ('offset-handler-check: listing evidence removed', 'offset-handler-check.py', _offset_handler_stub),
    ('offset-handler-check: Vol 06 READ row offset no longer parses', 'offset-handler-check.py', _offset_handler_vol_pin),
    ('gate-site-census: gate2 compare displacement redirected', 'gate-site-census.py', _gate_site_census_flip),
]

def preflight():
    """Fail loudly on a missing THIRD-PARTY dependency.

    Pass 126: `capstone` was absent from the interpreter and five cases reported
    `BASELINE RED - case invalid` -- which reads as "the tools are broken" when the
    truth was "the environment is". A missing module is not a test result.
    """
    missing = []
    for mod in ('capstone',):
        try:
            __import__(mod)
        except ImportError:
            missing.append(mod)
    if missing:
        print('missing dependency: %s' % ', '.join(missing))
        print('install with: pip install --break-system-packages %s' % ' '.join(missing))
        print('refusing to run: a missing module is not a failing test')
        return False
    return True

def main():
    if '--list' in sys.argv:
        for case in CASES:
            lab, tool = case[:2]
            print('  %-44s %s' % (lab, tool))
        return 0
    if not preflight():
        return 2
    ev = watched()
    print('evidence files watched: %d' % len(ev))
    before = digest()
    print('repo digest before: %s' % before[:16])
    print('%d mutation cases\n' % len(CASES))

    survived = []
    for i, case in enumerate(CASES):
        label, tool, setup = case[:3]
        args = case[3] if len(case) > 3 else ()
        # baseline on an untouched replica must be green, or the case proves nothing
        rb = replica('b%d' % i, need_source=True)
        portfolio(rb)
        base = run(rb, tool, args)
        rm = replica('m%d' % i, need_source=True)
        portfolio(rm)
        setup(rm)
        got = run(rm, tool, args)
        if base != 0:
            verdict = 'BASELINE RED - case invalid'
            survived.append(label)
        elif got == 0:
            verdict = '*** SURVIVED ***'
            survived.append(label)
        else:
            verdict = 'caught'
        print('  %-44s base=%d mut=%d  %s' % (label, base, got, verdict))
        # free the replica now; accumulating them filled a 21 GB disk on a full run
        shutil.rmtree(rb, ignore_errors=True)
        shutil.rmtree(rm, ignore_errors=True)

    after = digest()
    clean = (before == after)
    print('\nevidence files byte-identical: %s' % clean)
    shutil.rmtree(WORK, ignore_errors=True)

    if survived:
        print('\n%d case(s) did not catch their mutation:' % len(survived))
        for s in survived:
            print('   ' + s)
    if not clean:
        print('*** THE HARNESS MODIFIED THE EVIDENCE SET ***')
    return 0 if (not survived and clean) else 1

if __name__ == '__main__':
    sys.exit(main())
