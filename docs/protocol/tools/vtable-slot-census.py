#!/usr/bin/env python3
"""Every `vtable+N -> fun` citation in the books, resolved against the vtable dword.

The volumes make one kind of claim that no checker has ever read: **a virtual
slot holds this function**. It appears in three shapes, and all three are
load-bearing:

  1. Vol 01's dispatcher matrix -- `20` rows x `3` columns
     (`CLogicLayer_Game` / `GamePlayGround` / `GamePractice`). Each cell says
     slot `+NNN` of that class's vtable is a specific function. This table is the
     only place the specification says which class handles which of the `20`
     in-match S2C opcodes; `stub-override-census.py` verifies the `10` base
     `{ ; }` slots and their overrides, but never reads the other `40` cells.
  2. `#### Polymorphic ... Override (`vtable+N` -> `0x00ABCDEF`)` headings --
     `11` of them across Vols `05` and `07`. Each is a per-opcode claim about
     where dispatch lands in a subclass.
  3. Vol 08's P2P peer-RX dispatch, which cites `vtable 0x010B00D4 + 244` and
     `vtable 0x010AD484 + 244` for `P2P 1300`.

`cited-vtable-verify.py` looks at these lines but asks a weaker question: is the
cited address *a .text pointer site*? An address one slot over from the real
handler passes that check, because the neighbouring slot is also a code pointer.
The question here is the one the prose actually asks: **is the dword AT
vtable_base + N the function the row names?**

  [A] the three vtable bases Vol 01 prints are real tables: slot 0 is a .text
      pointer, and the three are distinct.
  [B] all `60` matrix cells: the cited VA equals the dword at base + slot.
  [C] every `no-op` annotation in the matrix is an empty `{ ; }` body, and every
      cell that is NOT annotated resolves to a non-empty function. This is the
      check that makes the `40` override cells mean something: a `no-op` mark on
      a cell that dispatches real code would send a reader looking for a stub
      that isn't there.
  [D] all `11` override headings: the trailing VA equals the dword at
      `that class` + slot, including the `3` headings that name two classes.
  [E] Vol 08's two `vtable + 244` P2P cites, and the Host layer's
      `+0x04 IFSP2PNetEventHandler` pointer Vol 08 quotes as `0x00A58E70`.
  [F] the `6` `Forwards ... cmdId = N ... Layer M` rows in Vol 05: the two
      literals in the prose are the two literals in the body.
  [G] every VA any of the above cites is a real function boundary in the
      listing -- the defect-20 class (interior addresses named as functions).

Exit 0 only if every slot citation matches the bytes in the image.
"""
import glob, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EXE = os.path.join(REPO, 'FreeStyleU_DEVM.exe')
LIST = os.path.join(REPO, 'FreeStyleU_DEVM.exe.c')
VOL01 = os.path.join(REPO, 'docs', 'protocol', '01-transports-framing-and-crypto.md')
VOL05 = os.path.join(REPO, 'docs', 'protocol', '05-tcp-s2c-opcodes-00010-06299.md')
VOL07 = os.path.join(REPO, 'docs', 'protocol', '07-tcp-s2c-opcodes-08000-40003.md')
VOL08 = os.path.join(REPO, 'docs', 'protocol', '08-observer-and-p2p-udp-protocol.md')

IMG_BASE = 0x400000
MARK = re.compile(r'^//----- \(([0-9A-F]{6,8})\)', re.M)


def bodies():
    src = open(LIST, encoding='cp936', errors='replace').read()
    marks = list(MARK.finditer(src))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(src)
        out[m.group(1)] = src[m.end():end]
    return out


def inner(body):
    """The statements, without the signature or the brace comments."""
    if '{' not in body:
        return ''
    return body.split('{', 1)[1].rsplit('}', 1)[0]


def is_empty(body):
    return inner(body).strip() in ('', ';')


def main():
    for p in (EXE, LIST, VOL01, VOL05, VOL07, VOL08):
        if not os.path.exists(p):
            print('missing', p)
            return 2
    img = open(EXE, 'rb').read()

    def dword(va):
        off = va - IMG_BASE
        if off < 0 or off + 4 > len(img):
            return None
        return struct.unpack_from('<I', img, off)[0]

    body = bodies()
    vol01 = open(VOL01, encoding='utf-8').read()
    vol05 = open(VOL05, encoding='utf-8').read()
    vol07 = open(VOL07, encoding='utf-8').read()
    vol08 = open(VOL08, encoding='utf-8').read()

    fails = []

    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond:
            fails.append(msg)

    # ---- A. the three vtable bases
    print('[A] the three dispatcher vtables Vol 01 prints are real tables')
    hdr = re.search(r'^\| Vtable Slot \| S2C Opcode \| `CLogicLayer_Game` \(`(0x[0-9A-F]+)`\)'
                    r' \| `CLogicLayer_GamePlayGround` \(`(0x[0-9A-F]+)`\)'
                    r' \| `CLogicLayer_GamePractice` \(`(0x[0-9A-F]+)`\)', vol01, re.M)
    chk(hdr is not None, 'the matrix header names three vtable bases')
    if not hdr:
        print('\nvtable slot census: cannot continue without the header')
        return 1
    names = ['CLogicLayer_Game', 'CLogicLayer_GamePlayGround', 'CLogicLayer_GamePractice']
    bases = [int(x, 16) for x in hdr.groups()]
    chk(len(set(bases)) == 3, 'the three bases are distinct (%s)'
        % ', '.join('0x%08X' % b for b in bases))
    for nm, b in zip(names, bases):
        d0 = dword(b)
        chk(d0 is not None and 0x00401000 <= d0 < 0x0106D000,
            '%s vtable 0x%08X: slot 0 is a .text pointer (0x%08X)'
            % (nm, b, d0 or 0))
    # the Host table Vol 08 names in the same role
    host_vt = 0x010B0A20
    chk(re.search(r'`CLogicLayer_Host`.*?`0x010B0A20`', vol08) is not None,
        'Vol 08 names `CLogicLayer_Host` vtable 0x010B0A20')
    d0 = dword(host_vt)
    chk(d0 is not None and 0x00401000 <= d0 < 0x0106D000,
        'CLogicLayer_Host vtable 0x%08X: slot 0 is a .text pointer (0x%08X)'
        % (host_vt, d0 or 0))

    # ---- B. every matrix cell
    print('\n[B] all 60 matrix cells: the dword at base+slot IS the cited function')
    cells, rows = [], 0
    for line in vol01.split('\n'):
        if not line.startswith('| `+'):
            continue
        parts = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(parts) != 5:
            continue
        m = re.fullmatch(r'`\+(\d+)`', parts[0])
        if not m:
            continue
        op = parts[1].strip('`')
        if not op.isdigit():
            continue
        rows += 1
        slot = int(m.group(1))
        for k in range(3):
            va = re.search(r'0x([0-9A-Fa-f]{8})', parts[2 + k])
            cells.append((op, slot, k, int(va.group(1), 16) if va else None,
                          parts[2 + k]))
    chk(rows == 20, 'the matrix has 20 opcode rows (got %d)' % rows)
    chk(len(cells) == 60, 'that is 60 cells (got %d)' % len(cells))
    wrong = []
    for op, slot, k, cited, cell in cells:
        actual = dword(bases[k] + slot)
        if cited is None or actual != cited:
            wrong.append((op, slot, names[k], cited, actual))
    chk(not wrong, 'every cell matches the image'
        + ('' if not wrong else ' -- %d disagree, first: %s +%d says 0x%08X, holds 0x%08X'
           % (len(wrong), wrong[0][2], wrong[0][1], wrong[0][3] or 0, wrong[0][4] or 0)))

    # ---- C. the no-op annotation means an empty body
    print('\n[C] a `no-op` cell is an empty `{ ; }` body, and only those are')
    unverified = annotated = plain = 0
    for op, slot, k, cited, cell in cells:
        if cited is None:
            continue
        b = body.get('%08X' % cited)
        if b is None:
            unverified += 1
            chk(False, '%s +%d: sub_%s is not a function boundary in the listing'
                % (op, slot, '%08X' % cited))
            continue
        marked = 'no-op' in cell
        empty = is_empty(b)
        ok = (marked == empty)
        if not ok:
            chk(False, '%s +%d (%s): prose says %s, body is %s'
                % (op, slot, names[k], 'no-op' if marked else 'real',
                   'empty' if empty else 'real code'))
        annotated += marked
        plain += not marked
    chk(annotated + plain + unverified == 60,
        'all 60 cells classified (%d no-op, %d real, %d unverifiable)'
        % (annotated, plain, unverified))
    chk(annotated and plain, 'the matrix marks some cells no-op and leaves others real')

    # ---- D. the override headings
    print('\n[D] the 11 `vtable+N -> VA` override headings')
    HEAD = re.compile(r'^####\s+Polymorphic\s+`(CLogicLayer_\w+)`'
                      r'(?:\s*&\s*`(CLogicLayer_\w+)`)?\s+Overrides?'
                      r'\s+\(`vtable\+(\d+)`(?:\s*→\s*`(0x0[0-9A-F]{7})`)?\)')
    vt = {'CLogicLayer_Game': 0x010B00D4,
          'CLogicLayer_GamePlayGround': 0x010ACF9C,
          'CLogicLayer_GamePractice': 0x010AD484}
    heads = 0
    for f in (vol05, vol07):
        for line in f.split('\n'):
            m = HEAD.match(line)
            if not m:
                continue
            heads += 1
            c1, c2, slot, target = m.groups()
            slot = int(slot)
            for cls in [c1] + ([c2] if c2 else []):
                actual = dword(vt[cls] + slot)
                if target:
                    chk(actual == int(target, 16),
                        '`%s`+%d holds %s (image 0x%08X)'
                        % (cls, slot, target, actual or 0))
                else:
                    chk(actual is not None and 0x00401000 <= actual < 0x0106D000,
                        '`%s`+%d (no VA in the heading) holds a .text pointer '
                        '(0x%08X)' % (cls, slot, actual or 0))
    chk(heads == 11, 'there are 11 override headings (got %d)' % heads)

    # ---- E. Vol 08's P2P slot cites
    print('\n[E] Vol 08 `vtable 0x… + 244` and the Host interface pointer')
    # Parse the claim out of the prose: the line names the class and the handler
    # it lands on, then quotes the base table and the slot. Comparing only the
    # quoted base against a hardcoded handler (the first version of this block)
    # passed whenever the base was right and never looked at which slot the row
    # was about -- and swapping the base in the prose killed it through the
    # "is the cite still there" guard instead of through the slot comparison.
    P2P = re.compile(r'`(CLogicLayer_\w+)::P2P@0x0?[0-9A-F]+`[^\n]*?'
                     r'\*\*`(CLogicLayer_\w+)::(sub_[0-9A-F]+) @ (0x0[0-9A-F]{7})`\*\*'
                     r'[^\n]*?vtable `(0x0[0-9A-F]{7}) \+ (\d+)`')
    p2p = P2P.findall(vol08)
    chk(len(p2p) == 2, 'Vol 08 prints 2 P2P slot cites (got %d)' % len(p2p))
    for disp_cls, tgt_cls, fn, handler, base, slot in p2p:
        base, slot, handler = int(base, 16), int(slot), int(handler, 16)
        actual = dword(base + slot)
        chk(actual == handler,
            'Vol 08: `%s` vtable 0x%08X + %d lands on `%s::%s` 0x%08X (image 0x%08X)'
            % (disp_cls, base, slot, tgt_cls, fn, handler, actual or 0))
        chk(dword(vt[tgt_cls] + slot) == handler,
            'and 0x%08X is where the `%s` table itself puts that slot'
            % (handler, tgt_cls))
    iface = 0x010B0A18
    chk(dword(iface) == 0x00A58E70,
        'Vol 08: `0x010B0A18` (+0x04 of the Host table) holds 0x00A58E70 '
        '(image 0x%08X)' % (dword(iface) or 0))

    # ---- F. the Forwards rows
    print('\n[F] the 6 `Forwards ... cmdId = N ... Layer M` rows resolve to the body')
    FW = re.compile(r'`(CLogicLayer_\w+)::(sub_\w+)` \(`0x0*([0-9A-F]{6,8})`\):\*\*'
                    r'\s+Forwards.*?`cmdId = (\d+)`.*?Layer `(\d+)`')
    fw = 0
    for line in vol05.split('\n'):
        if 'Forwards' not in line:
            continue
        m = FW.search(line)
        chk(m is not None, 'a Forwards row parses: %s' % line[:60])
        if not m:
            continue
        fw += 1
        cls, fn, va, cmd, layer = m.groups()
        b = body.get('%08X' % int(va, 16))
        if b is None:
            chk(False, 'sub_%s cited by a Forwards row exists' % va)
            continue
        got_cmd = re.search(r'\)\)\(v6, (\d+),', b)
        got_layer = re.search(r'\)\)\(v5, (\d+)\)', b)
        chk(got_cmd is not None and got_cmd.group(1) == cmd,
            '%s: cmdId %s is in the body (%s)' % (fn, cmd,
                                                  got_cmd.group(1) if got_cmd else 'absent'))
        chk(got_layer is not None and got_layer.group(1) == layer,
            '%s: Layer %s is in the body (%s)' % (fn, layer,
                                                  got_layer.group(1) if got_layer else 'absent'))
    chk(fw == 6, 'there are 6 Forwards rows (got %d)' % fw)

    # ---- G. every cited VA is a function boundary
    print('\n[G] every VA cited above is a function boundary in the listing')
    cited_vas = sorted({cited for _, _, _, cited, _ in cells if cited})
    # the matrix cells are the `20` dispatcher functions; add the override
    # headings' targets and Vol 08's two P2P handlers
    cited_vas += [0x009A0780, 0x00982FE0, 0x00982800, 0x009822F0, 0x009A4BE0,
                  0x009A4DD0, 0x009A0F80, 0x0099F910, 0x00A1CBE0, 0x00989B00]
    cited_vas = sorted(set(cited_vas))
    interior = [v for v in cited_vas if '%08X' % v not in body]
    chk(not interior,
        'all %d cited VAs are `//----- (VA)` boundaries%s'
        % (len(cited_vas),
           '' if not interior else ' -- not boundaries: '
           + ', '.join('0x%08X' % v for v in interior)))
    # the rule is only worth anything if it can fail: one byte off must miss
    if cited_vas:
        probe = cited_vas[0] + 1
        chk('%08X' % probe not in body,
            'the boundary test is not vacuous: 0x%08X+1 is not a boundary' % cited_vas[0])

    print()
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f in fails:
            print('  -', f)
        return 1
    print('vtable slot census: every slot citation resolves to the function it names')
    return 0


if __name__ == '__main__':
    sys.exit(main())
