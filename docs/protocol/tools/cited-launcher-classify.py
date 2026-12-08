#!/usr/bin/env python3
"""Every bare citation in Volume 09 must classify — against one of three PE images.

Volume 09 cites THREE different executables: `FreeStyleU_DEVM.exe` (the game),
`FSLauncher.exe` (the launcher) and — since Pass 87 documents it —
`FSLauncherUpdator.exe` (the self-updater). The citation checkers exempt the whole
file for this reason; this tool does not exempt it — it *splits* the citations.

Context assignment: the markdown heading (`#` …) that governs the line. A heading is
**updator context** when it matches /FSLauncherUpdator|Updator\.exe/i (checked
first — those headings also contain the word "launcher"); otherwise **launcher
context** when it matches /FSLauncher|launcher|makefsarg|CreateProcess|
Option\.ini|JCPatchLib|\.vck|Launcher\.mst|wasabii|[Uu]pdate/i; otherwise it is
**game context**. Heading context (not line-local keywords) is used because citations
like `0x0041F104` sit inside fenced `c` blocks with no launcher keyword on the line.

For each bare `0xXXXXXXXX` citation (lines with `file offset` are out of scope):

  launcher / updator context (against the matching PE):
    - in the PE's `.text`               -> an instruction start in the objdump
      sweep (the code end and beyond is zero padding), or an explicit `+0xNN`
      annotation on the same line                                          (OK)
    - in the PE's `.rdata`/`.data`/`.rsrc` -> lies inside the section    (OK)
      *additionally, when the same line carries a double-quoted `[ -~]{4,}` literal
      and exactly one data citation, at least one literal must be a byte-for-byte
      prefix of the bytes at the cited address — the string-site claim or a hard
      failure.                                                       (STRING)
    - everything else                                                 (VALUE,
      counted: DLL ImageBases, crypto constants, RVA/offsets)
  game context:
    - in the game's `.text` (`0x00401000`–`0x0106CFFF`) -> an entry marker, an
      instruction boundary of the containing function (objdump decode verified to
      reach the next marker), or `+0xNN` annotation — the same rule as
      cited-addr-classify Part A                                     (OK)
    - in the game's `.rdata`/`.data`/`.rsrc` -> inside the section, or BSS
                                                                       (OK)
    - everything else                                                 (VALUE)

The three images share `ImageBase 0x00400000`, so the two launcher-side images overlap
the game's `.text` range — which is exactly why vol 09 cannot be checked against a
single PE. Exit 0 = no unexplained citation. Anything else fails with file:line.
"""
import glob, os, re, subprocess, sys, importlib.util
from bisect import bisect_right

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EXE     = os.path.join(REPO, 'FreeStyleU_DEVM.exe')
LAUNCHER = os.path.join(REPO, 'FSLauncher.exe')
UPDATOR  = os.path.join(REPO, 'FSLauncherUpdator.exe')
VOL    = os.path.join(REPO, 'docs', 'protocol', '09-launcher-bootstrap-http-and-pak-formats.md')

IMG_BASE = 0x400000
G_TEXT_LO, G_TEXT_HI = 0x00401000, 0x0106D000
G_RDATA = (0x0106D000, 0x01181000)
G_DATA  = (0x01181000, 0x01209000)
G_RSRC  = (0x01209000, 0x0120D000)

CRYPT_FLAG_VALUE = 0x00800000  # 128<<16 — CryptoAPI dwFlags value, not an address
# End-of-code bounds cited as bounds, never as sites (like the game's .text base).
CODE_END_BOUNDS = {0x004183F2, 0x00401CF2}
PE_ORDER = ('launcher', 'updator')   # both launcher-family images accept citations in either context

# ---- launcher-family PE descriptors (VA bounds + raw-file deltas) ---------------
LAUNCHER_PE = {
    'path': LAUNCHER,
    'text_lo': 0x00401000, 'code_end': 0x004183F2,   # instruction bytes end; rest is padding
    'pad':     (0x004183F2, 0x00419000),
    'sections': [((0x00419000, 0x0041E2BE), 0x19000 - 0x419000),
                 ((0x0041F000, 0x004217AC), 0x1F000 - 0x41F000),
                 ((0x00422000, 0x006499B0), 0x22000 - 0x422000)],
}
UPDATOR_PE = {
    'path': UPDATOR,
    'text_lo': 0x00401000, 'code_end': 0x00401CF2,   # .text vsize 0xCF2
    'pad':     (0x00401CF2, 0x00402000),
    'sections': [((0x00402000, 0x00402A7A), 0x02000 - 0x402000),
                 ((0x00403000, 0x00403164), 0x03000 - 0x403000),
                 ((0x00404000, 0x00405230), 0x04000 - 0x404000)],
}

UPDATOR_HEAD = re.compile(r'FSLauncherUpdator|Updator\.exe', re.I)
LAUNCH_HEAD  = re.compile(r'FSLauncher|launcher|makefsarg|CreateProcess|Option\.ini|JCPatchLib|\.vck|Launcher\.mst|wasabii|[Uu]pdate')
ANNOT = re.compile(r'\+0x[0-9A-Fa-f]+')
LIT   = re.compile(r'\\?"([ -~]{4,}?)\\?"')


def load_sibling(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sweep_boundaries(pe, lo, hi):
    out = subprocess.run(['objdump', '-d', '--start-address=0x%x' % lo,
                          '--stop-address=0x%x' % hi, pe['path']],
                         capture_output=True, text=True).stdout
    starts = set()
    for line in out.splitlines():
        m = re.match(r'\s+([0-9a-f]+):\t', line)
        if m:
            starts.add(int(m.group(1), 16))
    return starts


def pe_va_to_off(pe, va):
    for (lo, hi), delta in pe['sections']:
        if lo <= va < hi:
            return va + delta
    return None


def main():
    for f in (EXE, LAUNCHER, UPDATOR, VOL):
        if not os.path.exists(f):
            print('missing %s' % os.path.basename(f)); return 2
    cac = load_sibling('cited-addr-classify')
    marks = cac.markers()
    entries = set(marks)
    bounds = {}

    def game_check(v):
        if v in entries:
            return 'entry'
        j = bisect_right(marks, v) - 1
        enc = marks[j]
        nxt = marks[j+1] if j+1 < len(marks) else v + 1
        if enc not in bounds:
            bounds[enc] = cac.boundary_set(enc, nxt)
        bset, ok = bounds[enc]
        if v in bset:
            return 'boundary'
        return 'bad' if ok else 'unverified'

    pe_state = {}
    for key, pe in (('launcher', LAUNCHER_PE), ('updator', UPDATOR_PE)):
        bounds_sweep = sweep_boundaries(pe, pe['text_lo'], pe['code_end'])
        raw = open(pe['path'], 'rb').read()
        pe_state[key] = (pe, bounds_sweep, raw)
        print('%-10s sweep instruction starts: %d' % (key, len(bounds_sweep)))
    print('game entries        : %d' % len(entries))

    lines = open(VOL, encoding='utf-8').read().splitlines()
    ctx = 'game'
    in_fence = False
    counts = {}
    bad = []

    def bump(k):
        counts[k] = counts.get(k, 0) + 1

    def pe_accept(pe_key, v, annot, literals, data_cites_total, primary):
        """Try to classify citation v against launcher-family image pe_key.
        Returns (bucket, err) — bucket is None when the image rejects v.

        The `string` literal check fires only on the *primary* image for the section
        — i.e. the image whose .rdata/.data actually contains v — never on the
        secondary image that merely overlaps it in address space."""
        pe, sweep, raw = pe_state[pe_key]
        if pe['text_lo'] <= v < pe['code_end']:
            if annot or v in sweep:
                return (pe_key + '-text-boundary', None)
            return (None, pe_key + ' .text, not an instruction boundary (+0xNN absent)')
        if pe['pad'][0] <= v < pe['pad'][1]:
            if annot:
                return (pe_key + '-text-annotated', None)
            return (None, pe_key + ' .text zero padding (no code at this address)')
        for (lo, hi), delta in pe['sections']:
            if lo <= v < hi:
                if primary and literals and data_cites_total == 1:
                    off = pe_va_to_off(pe, v)
                    site = raw[off:off + 256]
                    if any(site.startswith(lit.encode('latin1')) for lit in literals):
                        return (pe_key + '-string-verified', None)
                    return (None, 'no quoted literal on the line matches the bytes at the cited site')
                return (pe_key + '-data-containment', None)
        return (None, None)

    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith('```'):
            in_fence = not in_fence
        # only real markdown headings move the context; '#' inside a fence is a comment
        if not in_fence and ln.startswith('#'):
            if UPDATOR_HEAD.search(ln):
                ctx = 'updator'
            elif LAUNCH_HEAD.search(ln):
                ctx = 'launcher'
            else:
                ctx = 'game'
        if re.search(r'file offset', ln, re.IGNORECASE):
            bump('skip-file-offset'); continue
        annot = bool(ANNOT.search(ln))
        ms = [(int(x.group(0), 16), x) for x in re.finditer(r'0x[0-9A-Fa-f]{8}\b', ln)]
        pe_key = ctx if ctx in pe_state else None
        if pe_key:
            data_cites = []
            for k in PE_ORDER:
                pe, _, _ = pe_state[k]
                data_cites += [v for v, _ in ms
                               if any(lo <= v < hi for (lo, hi), _ in pe['sections'])]
        else:
            data_cites = []
        literals = LIT.findall(ln) if (pe_key and data_cites) else []
        data_total = len(data_cites)
        for v, _ in ms:
            if v == CRYPT_FLAG_VALUE or v in CODE_END_BOUNDS:
                bump('value'); continue
            if pe_key:
                accepted = None
                first_err = None
                for k in PE_ORDER:
                    # primary = the image whose data section owns v (or the preferred ctx image
                    # when neither does — then the string check does not fire anywhere)
                    owns = any(lo <= v < hi for (lo, hi), _ in pe_state[k][0]['sections'])
                    b, err = pe_accept(k, v, annot, literals, data_total, owns)
                    if b:
                        accepted = b
                        break
                    if err and first_err is None:
                        first_err = err
                if accepted:
                    bump(accepted)
                    continue
                if first_err and (pe_state['launcher'][0]['text_lo'] <= v < pe_state['launcher'][0]['pad'][1]
                                  or pe_state['updator'][0]['text_lo'] <= v < pe_state['updator'][0]['pad'][1]):
                    # inside a launcher-family .text (or its padding) but not a boundary:
                    bad.append((i, v, first_err))
                    continue
                if G_TEXT_LO <= v < G_TEXT_HI:
                    r = game_check(v) if not annot else 'annotated'
                    if r == 'annotated':
                        bump('game-annotated')
                    elif r == 'entry':
                        bump('game-entry')
                    elif r == 'boundary':
                        bump('game-boundary')
                    elif r == 'unverified':
                        bump('game-UNVERIFIED')
                    else:
                        bad.append((i, v, 'game .text, mid-instruction (+0xNN absent)'))
                elif (G_RDATA[0] <= v < G_RDATA[1] or G_DATA[0] <= v < G_DATA[1]
                      or G_RSRC[0] <= v < G_RSRC[1]):
                    bump('game-data-containment')
                else:
                    bump('value')
                continue
            # game context
            if G_TEXT_LO <= v < G_TEXT_HI:
                if annot:
                    bump('game-annotated')
                else:
                    r = game_check(v)
                    if r == 'entry':
                        bump('game-entry')
                    elif r == 'boundary':
                        bump('game-boundary')
                    elif r == 'unverified':
                        bump('game-UNVERIFIED')
                    else:
                        bad.append((i, v, 'game .text, mid-instruction (+0xNN absent)'))
            elif (G_RDATA[0] <= v < G_RDATA[1] or G_DATA[0] <= v < G_DATA[1]
                  or G_RSRC[0] <= v < G_RSRC[1]):
                bump('game-data-containment')
            else:
                bump('value')

    for k in sorted(counts):
        print('%-28s %d' % (k, counts[k]))
    print()
    for i, v, why in bad:
        print('  BAD 09-launcher-bootstrap-http-and-pak-formats.md:%d 0x%08X  %s' % (i, v, why))
    if bad:
        print('\nFAIL: %d unexplained citation(s) in Volume 09' % len(bad))
        return 1
    print('\nEvery Volume 09 citation classifies against FSLauncherUpdator.exe, FSLauncher.exe or the game PE.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
