#!/usr/bin/env python3
"""Re-derive every "N occurrences across the corpus" claim in the volumes.

Why this exists
---------------
The specification is full of negative claims -- "0 byte-level occurrences",
"absent from the image", "not a compiled literal". Those are the claims an
emulator author acts on, and the ones a scan can check. Nothing checked them
against the *corpus*: the scans behind them were run once, by hand, and the
sentence that records the result names a file count (`848`) that nothing
re-derives.

Pass 132 found the failure mode this tool exists for. Vol 09 §11 said:

    `23514` ..., `203.73.22.71` (ships in `Option.ini`), `patch2k8...`, and the
    `HSUpdate` version strings are external or runtime-derived -- `0` byte-level
    occurrences across all `848` binaries and archives in the tree.

Two things are wrong in that one sentence. `203.73.22.71` **does** occur in the
tree -- in `Option.ini`, which the same sentence says it ships in, so the
paragraph contradicts itself in nine words. And `848` is not the corpus: the tree
holds `871` binaries and archives (60 `PE`/`.hsb` + `811` `.pak`), and `822` if
"binaries and archives" means the shipped modules and paks only.

What is checked
---------------
  [A] the corpus is counted, not asserted: PE/`.hsb` count, `.pak` count, total
  [B] each literal the notice calls "0 occurrences across the corpus" really is
      absent from every module body and every `.pak`
  [C] each literal the notice says ships in a named file really is in that file
  [D] the notice's own file count equals the measured corpus

The search covers the shipped modules and archives. `Option.ini`, `game.cfg` and
the other plain-text configs are *included* -- that is the whole point, since the
`203.73.22.71` claim is about a value that lives in one of them -- and the
documentation tree is excluded, because a volume quoting a literal is not the
corpus containing it. That exclusion is stated here because getting it wrong is
how the original count was reported as zero while the literal sat in `Option.ini`.

Exit 0 only if every claim re-derives.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VOL09 = os.path.join(REPO, 'docs', 'protocol',
                     '09-launcher-bootstrap-http-and-pak-formats.md')

# Shipped module and archive extensions. This is the "binaries and archives"
# corpus, plus the plain-text configs the endpoints actually live in.
MODULE_EXT = ('.exe', '.dll', '.hsb')
ARCHIVE_EXT = ('.pak',)
CONFIG_EXT = ('.ini', '.cfg', '.patch', '.env', '.dat', '.log', '.txt', '.vs',
              '.lub', '.lua')
SKIP_DIRS = {'.git', '__pycache__', 'docs', '.arena', '.cache', 'node_modules'}

# (literal, where it must be per the volume's own wording, or None = absent)
CLAIMS = [
    (b'23514', None),                      # "NOT a compiled literal"
    (b'patch2k8.fsonline.com.tw', 'Option.ini'),
    (b'203.73.22.71', 'Option.ini'),
    # "ships in Option.ini, not in the executable" -- the two-file negative
    (b'203.73.22.71:10001', None),
    # "4 occurrences, as text_data.pak string resources"
    (b'http://fs.wasabii.com.tw', 'text_data.pak'),
    (b'http://www.wasabii.com.tw', 'text_data.pak'),
]


def corpus():
    """Walk the tree and bucket files. Docs are excluded on purpose: a volume
    quoting a literal is not the corpus containing it."""
    mods, paks, cfgs = [], [], []
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, REPO)
            low = f.lower()
            if low.endswith(MODULE_EXT):
                mods.append(rel)
            elif low.endswith(ARCHIVE_EXT):
                paks.append(rel)
            elif low.endswith(CONFIG_EXT):
                cfgs.append(rel)
    return sorted(mods), sorted(paks), sorted(cfgs)


def in_modules(lit, mods):
    """Which shipped modules contain `lit`. Used for the claims that are
    specifically about the executables, not the whole tree."""
    out = []
    for rel in mods:
        try:
            if lit in open(os.path.join(REPO, rel), 'rb').read():
                out.append(rel)
        except OSError:
            pass
    return out


def main():
    if not os.path.exists(VOL09):
        print('missing', VOL09)
        return 2
    doc = open(VOL09, encoding='utf-8').read()
    fails = []

    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond:
            fails.append(msg)

    mods, paks, cfgs = corpus()
    print('[A] the corpus is counted, not asserted')
    print('    modules (.exe/.dll/.hsb): %d' % len(mods))
    print('    archives (.pak):          %d' % len(paks))
    print('    configs (ini/cfg/...):    %d' % len(cfgs))
    total = len(mods) + len(paks)
    print('    modules + archives:       %d' % total)
    chk(len(paks) == 811, 'the tree holds 811 `.pak` archives (got %d)' % len(paks))

    print('\n[B]-[C] every literal is where the notice says it is')
    blobs = {}
    for rel in mods + paks + cfgs:
        p = os.path.join(REPO, rel)
        try:
            blobs[rel] = open(p, 'rb').read()
        except OSError:
            continue
    for lit, where in CLAIMS:
        hits = [rel for rel, b in blobs.items() if lit in b]
        if where is None:
            chk(not hits, '%r is absent from all %d corpus files (found in %s)'
                % (lit, len(blobs), hits[:3]))
        else:
            chk(where in hits, '%r really is in %s (found in %s)'
                % (lit, where, hits[:3]))
            stray = [h for h in hits if h != where]
            print('    note: %r also occurs in %s' % (lit, stray) if stray
                  else '    note: %r occurs only in %s' % (lit, where))

    print('\n[C2] `203.73.22.71:10001` ships in Option.ini, not in an executable')
    in_exe = in_modules(b'203.73.22.71:10001', mods)
    chk(not in_exe,
        '`203.73.22.71:10001` is absent from all %d modules (found in %s)'
        % (len(mods), in_exe[:3]))
    # `Option.ini` writes the endpoint as TWO lines (`IP=203.73.22.71` under
    # `[GAME]`, `PORT=10001`); the colon-joined form the volume prints does not
    # occur in the file. Checking the joined form would have failed against a
    # correct document, so the check is the two keys, in the same section.
    ini = blobs.get('Option.ini', b'')
    game = ini.split(b'[GAME]')[1].split(b'[')[0] if b'[GAME]' in ini else b''
    chk(b'IP=203.73.22.71' in game and b'PORT=10001' in game,
        '`[GAME]` carries `IP=203.73.22.71` and `PORT=10001` (the volume\'s '
        'colon-joined form is a rendering of those two keys)')
    print('\n[C3] the wasabii URLs are shipped as text_data.pak resources, not `.rdata`')
    was = [l for l in (b'http://fs.wasabii.com.tw', b'http://www.wasabii.com.tw')]
    for lit in was:
        chk(lit in blobs.get('text_data.pak', b''),
            '%r is in text_data.pak' % lit)
        chk(not in_modules(lit, mods),
            '%r is absent from every module' % lit)

    print('\n[D] the notice\'s file count is the measured corpus')
    # Read the CURRENT claim, not the historical record. The corrected paragraph
    # quotes the old `848` inside an explicit defect note, and a tool that
    # re-scanned the whole file would re-flag its own correction forever. The
    # live claim is the one outside the `Corrected Pass 132` clause.
    live = re.split(r'\*\*⚠ Corrected Pass 132', doc)[0]
    m = re.search(r'`(\d+)` byte-level occurrences across all `([\d,]+)`',
                  live)
    chk(m is not None, 'the notice still carries a parseable file count')
    if m:
        claimed = int(m.group(2).replace(',', ''))
        print('    notice says %d; measured modules+archives = %d, '
              'with configs = %d' % (claimed, total, total + len(cfgs)))
        # The claim is compared against the size measured IN THIS TREE, which
        # is the only thing the tool can honestly know. Pinning a literal 871
        # here would make the tool fail inside any replica that carries a
        # different subset, and the failure would say nothing about the volume.
        # The literal size belongs in the mutation harness, not in the checker.
        chk(claimed == total or claimed == total + len(cfgs),
            'the notice\'s `%d` matches the corpus this tree has '
            '(modules+archives %d, with configs %d)'
            % (claimed, total, total + len(cfgs)))
        # A value cannot both be described as shipping in `Option.ini` and have
        # `0` occurrences. Guard the SHAPE, not the wording: defect (105) was one
        # sentence listing `203.73.22.71` as "(ships in `Option.ini`)" and then
        # claiming `0` byte-level occurrences for the same list. An exact-phrase
        # guard written against the corrected text never sees that sentence, so
        # restoring the defect left the check green.
        # Three failed attempts before this worked, all of them splitting wrong:
        # `[^.]+\.` matches "a literal backslash then any char" once a heredoc
        # halves the backslashes, and even written correctly it cuts INSIDE
        # `Option.ini` -- leaving "`Option." in one piece and "ini`" in the next,
        # so a piece that straddles the token is the one case the guard misses.
        # Split after a period only when whitespace follows; `Option.ini` has a
        # period followed by a letter and stays whole.
        ZERO = re.compile('`0`[^.]{0,16}?(?:byte-level occurrences|'
                          'occurrences?|times)')
        spans = re.split(r'(?<=[.])\s+', live)
        assert len(spans) > 100, 'sentence split failed: %d' % len(spans)
        bad = [s for s in spans if 'Option.ini' in s and ZERO.search(s)]
        chk(not bad,
            'no sentence both places a literal in `Option.ini` and claims zero '
            'occurrences: %r' % (bad[0][:100] if bad else ''))


    print('\ncorpus occurrence census: %d fail' % len(fails))
    for f in fails:
        print('  - ' + f)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
