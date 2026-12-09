#!/usr/bin/env python3
"""Pin the reachability premises under the `.rep` layout — the one live doubt.

`AUDIT-gap-register.md` §2 records exactly one doubt: no `.rep` sample exists in
this tree, so the on-disk layout in Vol `09` §12 is a reading of the *writer*
rather than an observation of a *file*. §43.2 says the residual risk precisely:
the hand count, the encoder/decoder round-trip, and the instruction derivation
all read the same writer function, so if that function is not the one that
produces shipping files, all three are wrong together.

A file cannot be conjured, so the doubt stays open. What *can* be closed is the
part of it that is not about bytes: **does the recording path actually reach the
header writer with the gate conditions §12.1 says it needs?** That part was prose
in §12.1 -- a table of four conditions with no reader. It is a property of the
listing, and it either holds or it does not.

  [A] the sample really is absent: `0` `.rep` entries across all `811` archives,
      `replay/` holds only an empty `FS.txt`, and the patch manifest names no
      `.rep`. If a sample ever appears, this tool says so and the doubt should
      be revisited rather than silently staying open.
  [B] the state setter is `*(this + 67) = a2`, so "state 1" really is a slot
      write and the three states `0`/`1`/`2` are readable at one place.
  [C] state `2` (playback) is set in exactly one function, `0x007EC390`, and
      that function also calls the `.rep` loader `0x00A01750` — so "playback" and
      "opens a replay file" are the same call site, not two independent claims.
  [D] the four conditions §12.1 says gate the container-A fill are the four
      conditions the *listing* tests before setting state to `1` — in
      `0x00AAB840` (the P2P) and `0x00818590` (the same shape plus a `== 5`
      clause). State `1` cannot be reached with a condition missing.
  [E] the container-A fill really happens after the state check: `sub_A023C0`
      (the element writer) is called only inside `if (sub_A01000(...) == 1)`,
      and `sub_5A8B70` is the element-list iterator in that same block.
  [F] the tape writer `sub_A022C0` is reached from the frame tap only, and the
      header writer `sub_A012D0` is called from the file-open path — so the
      layout of §12.1 and the layout of §12.3 are separate code paths, which is
      what the volume says.

Exit 0 only if every premise above holds in the listing.
"""
import glob
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LIST = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
MANIFEST = os.path.join(REPO, 'Fullfileinfo.patch')
MARK = re.compile(r'^//----- \(([0-9A-F]{6,8})\)', re.M)


def sub_5A8B70_gate(vol09):
    """The 4th gate row names `sub_5A8B70`, not a struct offset."""
    return re.search(r'element list is non-empty \(`\*\(this \+ 4496\) != 0` '
                     r'in `sub_5A8B70`\)', vol09) is not None


def bodies():
    src = open(LIST, encoding='cp936', errors='replace').read()
    marks = list(MARK.finditer(src))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(src)
        out[m.group(1)] = src[m.end():end]
    return out


def pak_entries(path):
    """Minimal PGFN v2 reader: (name, dataStart, dataSize) per entry."""
    d = open(path, 'rb').read()
    if d[:4] != b'PGFN' or struct.unpack_from('<I', d, 4)[0] != 2:
        raise ValueError('not PGFN v2')
    count = struct.unpack_from('<I', d, 0x18)[0]
    pos, out = 0x1C, []
    for _ in range(count):
        nlen, dstart, dsize, nxt = struct.unpack_from('<IIII', d, pos)
        out.append((d[pos + 16:pos + 16 + nlen].decode('latin1').rstrip('\x00'),
                    dstart, dsize))
        pos = nxt
    return d, out


def main():
    for p in (LIST, MANIFEST):
        if not os.path.exists(p):
            print('missing', p)
            return 2
    b = bodies()
    fails = []

    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond:
            fails.append(msg)

    # ---- A. the sample is really absent
    print('[A] no `.rep` sample exists anywhere in the tree')
    paks = sorted(glob.glob(os.path.join(REPO, '*.pak')))
    chk(len(paks) == 811, '811 archives are present (got %d)' % len(paks))
    rep_entries = []
    for p in paks:
        d, ents = pak_entries(p)
        for n, o, s in ents:
            if n.lower().endswith('.rep'):
                rep_entries.append((os.path.basename(p), n, s))
    chk(not rep_entries, '0 `.rep` entries across all 811 archives'
        + ('' if not rep_entries else ' -- found %r' % rep_entries[:3]))
    replay = os.path.join(REPO, 'replay')
    names = sorted(os.listdir(replay)) if os.path.isdir(replay) else []
    chk(names == ['FS.txt'], '`replay/` holds only `FS.txt` (got %r)' % names)
    if names == ['FS.txt']:
        sz = os.path.getsize(os.path.join(replay, 'FS.txt'))
        chk(sz == 0, 'and it is empty (%d B)' % sz)
    man = open(MANIFEST, 'rb').read()
    chk(b'.rep' not in man.lower(), 'the patch manifest names no `.rep`')
    # the two .rep strings in the image are the file filter and the extension
    img = open(os.path.join(REPO, 'FreeStyleU_DEVM.exe'), 'rb').read()
    hits = [m.start() for m in re.finditer(rb'\.rep', img)]
    chk(len(hits) == 2, 'the image carries exactly 2 `.rep` literals (got %d)'
        % len(hits))
    chk(b'*.rep' in img and b'Replay File' in img,
        'they are the save-dialog filter (`Replay File`, `*.rep`)')

    # ---- B. the state setter
    print('\n[B] the replay state is one slot, written in one place')
    st = b.get('00A00C90')
    chk(st is not None, 'sub_A00C90 (0x00A00C90) is a function boundary')
    body = re.sub(r'\s+', ' ', st or '')
    chk('*(this + 67) = a2' in body,
        'its body is `*(this + 67) = a2` (got %r)' % body[:80])
    chk(b.get('00A01000') is not None, 'the reader sub_A01000 (0x00A01000) exists')

    # ---- C. playback is set once, and that site opens a replay file
    print('\n[C] state `2` is set at exactly one site, which also loads a file')
    setters = {}
    for va, src in b.items():
        for m in re.finditer(r'sub_A00C90\(dword_11B5ED8,\s*(\d)\)', src):
            setters.setdefault(int(m.group(1)), set()).add(va)
    chk(setters.get(2) == {'007EC390'},
        'state 2 is set only in 0x007EC390 (got %r)' % sorted(setters.get(2, ())))
    # the loader is reached by its decompiler NAME here, not as `sub_A01750`:
    # the listing labels 0x00A01750 `DArchive::possible_ctor_or_dtor`, and that
    # is the text in 0x007EC390's body. Requiring the numeric alias failed.
    chk('DArchive::possible_ctor_or_dtor' in b.get('007EC390', ''),
        'and 0x007EC390 calls the loader by name, `DArchive::possible_ctor_or_dtor`')
    chk(re.search(r'^char __thiscall DArchive::possible_ctor_or_dtor',
                  b.get('00A01750', '').lstrip(), re.M) is not None,
        'and `DArchive::possible_ctor_or_dtor` IS the function at 0x00A01750')
    chk(b.get('00A01750') is not None, 'the loader 0x00A01750 is a real boundary')
    chk(setters.get(1) and setters.get(1) >= {'00AAB260', '00AAB840', '00818590'},
        'state 1 is set from the recording-decision functions (%r)'
        % sorted(setters.get(1, ())))

    # ---- D. the gate conditions
    print('\n[D] §12.1\'s four conditions are the conditions the listing tests')
    gates = (('+ 4830', 'recording-status byte'), ('+ 4760', 'court / room state'),
             ('+ 6744', 'spectator flag'))
    for va in ('00818590', '00AAB840'):
        src = b.get(va, '')
        chk(bool(src), 'the recording decision %s is a function boundary' % va)
        for needle, what in gates:
            chk(needle in src, '%s tests `%s` (%s)' % (va, needle.strip(), what))
        # and the disjunction really leads to state 0, with 1 in the else
        m = re.search(r'sub_A00C90\(dword_11B5ED8, 0\);\s*\}\s*else\s*\{\s*'
                      r'sub_A00C90\(dword_11B5ED8, 1\);', src)
        chk(m is not None,
            '%s: every failed gate sets state 0, the else sets 1' % va)
    chk('sub_5A8B70' in b.get('00AAB840', ''),
        'the element-list iterator sub_5A8B70 is in the recording decision')
    # [D2] and the VOLUME's table says the same thing. Without this the block
    # above checks the listing against a list of offsets I typed here, which is
    # a second copy of the claim rather than a check of the printed one: moving
    # the `6744` row in the volume left every assertion above green.
    vol09 = open(os.path.join(REPO, 'docs', 'protocol',
                              '09-launcher-bootstrap-http-and-paf-formats.md'
                              if False else
                              '09-launcher-bootstrap-http-and-pak-formats.md'),
                 encoding='utf-8').read()
    rows = re.findall(r'^\| `\*\(state \+ (\d+)\) ([=!]=) (\d)`[^|]*\|',
                      vol09, re.M)
    chk(rows == [('4830', '!=', '0'), ('4760', '==', '0'), ('6744', '==', '0')],
        'the volume\'s gate table lists +4830 != 0, +4760 == 0, +6744 == 0 (%r)'
        % (rows,))
    for off, op, val in rows:
        chk('+ %s' % off in b.get('00AAB840', ''),
            'and the recording decision really tests `+ %s`' % off)
    # the fourth row is not a struct offset but an element-list emptiness test
    chk(sub_5A8B70_gate(vol09),
        'the table\'s 4th row is the element-list check, not a `state + N` gate')

    # ---- E. the fill happens only after the state check
    print('\n[E] the container-A fill runs only when the state is 1')
    src = b.get('00AAB840', '')
    m = re.search(r'sub_A01000\(dword_11B5ED8\);\s*if \(\s*result == 1 \)\s*\{'
                  r'(.*?)\n    \}\n', src, re.S)
    chk(m is not None, 'the state check `if (sub_A01000(...) == 1)` guards a block')
    if m:
        blk = m.group(1)
        chk('sub_A023C0' in blk,
            'the block calls sub_A023C0 (container-A element writer)')
        chk('sub_5A8B70' in blk and 'sub_5A8BC0' in blk,
            'and iterates the element list with sub_5A8B70 / sub_5A8BC0')
        chk('6744' in blk, 'and re-tests the spectator flag inside the block')

    # ---- F. header writer and frame tap are separate paths
    print('\n[F] the header writer and the frame tap are different call paths')
    hdr = b.get('00A012D0', '')
    # Four scalars written inline, then the two container walks. The volume said
    # "exactly six calls through `vtable + 4`"; four of them are, and the other
    # two are the walks that issue their own. Measured, not assumed.
    # the first write passes `this` bare (offset +0), the rest `this + N`
    inline = re.findall(r'\(\*\(void \(__thiscall \*\*\)\(_BYTE \*, _DWORD \*, int\)\)'
                        r'\(\*\(_DWORD \*\)a2 \+ 4\)\)\(a2, this(?: \+ (\d+))?, (\d+)\)', hdr)
    inline = [(o or '0', w) for o, w in inline]
    chk(len(inline) == 4, 'sub_A012D0 writes 4 scalars inline (got %d)' % len(inline))
    chk([int(o) for o, _ in inline] == [0, 1, 8, 9],
        'at this+0, +1, +8, +9 == +0x00, +0x04, +0x20, +0x24 (got %r)'
        % [('+%s' % o) for o, _ in inline])
    chk([int(w) for _, w in inline] == [4, 4, 4, 4], 'each 4 B wide')
    # and the two container walks, in the documented order: A (this+5) then B (this+2)
    walks = re.findall(r'sub_A0(3670|39F0)\(\w+, this \+ (\d+)\)', hdr)
    # [F2] and the VOLUME prints that same order. §12.1's code block is the
    # claim; without this the block above compares the listing to a list I typed
    # here, and swapping two rows of the printed block left it green.
    vol09 = open(os.path.join(REPO, 'docs', 'protocol',
                              '09-launcher-bootstrap-http-and-pak-formats.md'),
                 encoding='utf-8').read()
    printed = re.findall(r'write\(a2, this \+ 0x([0-9A-F]{2}), 4\)', vol09)
    chk(printed == ['00', '04', '20', '24'],
        'the volume prints the four scalar offsets as 0x00/0x04/0x20/0x24 (%r)'
        % (printed,))
    pw = re.findall(r'sub_A0(3670|39F0)\(a2, this \+ 0x([0-9A-F]{2})\)', vol09)
    chk(pw == [('3670', '14'), ('39F0', '08')],
        'and the two walks as A (+0x14) then B (+0x08) (%r)' % (pw,))
    chk(walks == [('3670', '5'), ('39F0', '2')],
        'then container A (this+5 = +0x14) and container B (this+2 = +0x08): %r'
        % (walks,))
    tap = b.get('00A022C0', '')
    chk('sub_A02060' in tap, 'the frame tap sub_A022C0 hands off to sub_A02060')
    chk('sub_A012D0' not in tap,
        'and does not touch the header writer')

    print()
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f in fails:
            print('  -', f)
        return 1
    print('rep writer premise: the layout\'s reachability premises hold; '
          'the byte-level doubt stays open for lack of a sample')
    return 0


if __name__ == '__main__':
    sys.exit(main())
