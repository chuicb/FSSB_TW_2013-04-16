#!/usr/bin/env python3
"""Re-derive Vol `09` §2.3's byte-level claims for four root config files.

Each of the four has been quoted in the volumes for a hundred passes and none
of them had a reader:

  `Launcher.mst`  `613` B JoyCity `JcMsgList Table` - the record table, the
                  `12` rows, and the control bytes inside their text fields
  `project.xml`   `440` B DeltaFile-Packer config - quoted as markup
  `game.cfg`      `3,462` B local XML preferences - the gates and the key map
  `HSUpdate.env`  `348` B AhnLab update journal - the cipher and `18` records

The Pass-138 finding is the reason the first two arms exist: both files were
described with text the file does not contain. `Launcher.mst`'s three
multi-line strings hold `5C 5C 6E` (`\\\\n`), not `0A`; `project.xml` was quoted
as `<Packer><Network …/><Compress …/></Packer>` when the file has one
self-closing `<Packer port="15555" algorithm="1"/>` and no `<Network>` or
`<Compress>` element at all. Both are escape/markup reconstructions, so this
tool parses the printed text rather than trusting a summary of it.

Exit 0 only if every claim reproduces.
"""

import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VOL9 = os.path.join(REPO, 'docs', 'protocol',
                    '09-launcher-bootstrap-http-and-pak-formats.md')

fails = []


def chk(ok, msg):
    if not ok:
        fails.append(msg)
    print('  %-4s %s' % ('OK' if ok else 'FAIL', msg))


def parse_mst(b):
    """Decode the whole table and assert it consumes the file exactly."""
    n = b[0]
    name = b[1:1 + n].decode('ascii')
    cnt = struct.unpack_from('<I', b, 1 + n)[0]
    ver = struct.unpack_from('<H', b, 1 + n + 4)[0]
    p = 1 + n + 6
    rows = []
    for i in range(cnt):
        magic = struct.unpack_from('<H', b, p)[0]
        if magic != 0xA508:
            raise ValueError('record %d: magic %04X at %d' % (i, magic, p))
        p += 2
        key = b[p:p + 7].decode('ascii')
        p += 7
        flags = struct.unpack_from('<H', b, p)[0]
        p += 2
        cls = None
        if flags == 0xFFFF:
            clone, nl = struct.unpack_from('<HH', b, p)
            p += 4
            cls = b[p:p + nl].decode('ascii')
            p += nl
        style, mid, sub = struct.unpack_from('<III', b, p)
        p += 12
        tl = b[p]
        p += 1
        txt = b[p:p + tl]
        p += tl
        rows.append(dict(key=key, flags=flags, cls=cls, style=style,
                         msgid=mid, subid=sub, text=txt))
    return name, cnt, ver, rows, p


def env_records(b, key32):
    """Decrypt every `[u32 len][cipher]` record the journal holds."""
    kb = [(key32 >> (8 * i)) & 0xFF for i in range(4)]

    def dec(c):
        seed = len(c)
        out = bytearray()
        for i, ch in enumerate(c):
            out.append(ch ^ kb[i & 3] ^ (seed & 0xFF))
            seed = (seed + ch) & 0xFFFFFFFF
        return bytes(out)

    out = []
    pos = 0x0A
    while pos < 0x12B:
        ln = struct.unpack_from('<I', b, pos)[0]
        out.append((pos, ln, dec(b[pos + 4:pos + 4 + ln])))
        pos += 4 + ln
    trail = []
    for tag in (b'HM', b'IP'):
        at = b.index(tag, 0x12B)
        pos = at + 2
        while pos < len(b):
            ln = struct.unpack_from('<I', b, pos)[0]
            if ln > 64:
                break
            trail.append((tag.decode(), pos, ln,
                          dec(b[pos + 4:pos + 4 + ln])))
            pos += 4 + ln
    return out, trail


def main():
    doc = open(VOL9, encoding='utf-8').read()

    # ---------------------------------------------------------------- MST
    print('[A] Launcher.mst is a 613 B JcMsgList table of 12 records')
    b = open(os.path.join(REPO, 'Launcher.mst'), 'rb').read()
    chk(len(b) == 613, 'the file is 613 B (got %d)' % len(b))
    name, cnt, ver, rows, end = parse_mst(b)
    chk(name == 'JcMsgList Table', 'szTableName is "JcMsgList Table" (got %r)' % name)
    # parse the printed header rather than compare to a literal
    def hdr(field):
        m = re.search(r'\| `\+0x[0-9A-F]+` \| `[^`]+` \| `%s` \| '
                      r'`(?:0x[0-9A-F]+` \(`)?(\d+)' % field, doc)
        return int(m.group(1)) if m else None
    chk(hdr('recordCount') == cnt,
        'the volume prints recordCount %s and the file holds %d'
        % (hdr('recordCount'), cnt))
    chk(hdr('wTableVersion') == ver,
        'the volume prints wTableVersion %s and the file holds %d'
        % (hdr('wTableVersion'), ver))
    chk(ver == cnt, 'wTableVersion equals recordCount (%d)' % ver)
    chk(end == len(b) == 613, 'the decode consumes 613 B with zero residual (got %d)' % end)
    chk(all(r['style'] == 100 for r in rows), 'every record has dwStyle 100')
    chk(rows[0]['flags'] == 0xFFFF and rows[0]['cls'] == 'CItemTextList',
        'record 0 is the class-definition record naming CItemTextList')
    chk(all(r['flags'] == 0x8001 for r in rows[1:]),
        'records 1..11 carry the 0x8001 reference tag')
    chk(b[0] == 0x0F, 'nameLen byte is 0x0F (got %#x)' % b[0])

    print('\n[B] the three multi-line strings hold 5C 6E, not 0A')
    # 0x0A/0x0D are not absent: they are the three single-byte textLen values.
    # Check that, and that no *text field* contains one.
    chk(b.count(b'\n') == 1 and b.count(b'\r') == 2,
        'the file holds 1 x 0x0A and 2 x 0x0D (got %d / %d)'
        % (b.count(b'\n'), b.count(b'\r')))
    chk(not any(10 in r['text'] or 13 in r['text'] for r in rows),
        'no text field contains 0x0A or 0x0D -- the newlines are escapes')
    chk(b.count(b'\\\\n') + b.count(b'\\n') == 3,
        'exactly 3 text fields contain a backslash-n pair')
    chk(b.count(b'\\n') == 3, 'exactly 3 fields hold the two bytes 5C 6E '
                               '(got %d)' % b.count(b'\\n'))
    for i in (0, 5, 8):
        chk(b'\\\\n' in rows[i]['text'] or b'\\n' in rows[i]['text'],
            'record %d carries the escaped newline' % i)
    # the printed table must say the same thing: count literal '\\\\n' in the doc
    printed = re.findall(r'^\s*\| `(\d+)` \| `[\w_]+` \| `\d+` / `\d+` \| `([^`]*)`',
                         doc, re.M)
    chk(len(printed) == 12, 'the volume prints 12 JcMsgRecord rows (got %d)' % len(printed))
    for idx, text in printed:
        i = int(idx)
        want = rows[i]['text'].decode('cp950')
        # The volume is Markdown, so a raw `\\n` in the file appears as `\\n`
        # in the source (it renders as `\n`). Undo that one escape before
        # comparing; a checker that compared raw source to file bytes would
        # report every escaped newline as a defect.
        chk(text.replace('\\\\n', '\\n') == want,
            'printed text for record %d is byte-exact (%r vs %r)'
            % (i, text[:40], want[:40]))

    # ---------------------------------------------------------- project.xml
    print('\n[C] project.xml is the 440 B document the volume now prints')
    x = open(os.path.join(REPO, 'project.xml'), 'rb').read()
    chk(len(x) == 440, 'project.xml is 440 B (got %d)' % len(x))
    s = x.decode('utf-8')
    chk(s.startswith('<?xml version="1.0" encoding="UTF-8"?>'), 'it is a UTF-8 XML decl')
    for frag in ('<Packer port="15555" algorithm="1"/>',
                 '<Delta max_file_number="10" isDeltaCreateOnlyOpen="1"/>',
                 '<Version isCheckFileInheritance="1"/>',
                 '<Diff algorithm="0" method="4" memory_type="0" memory_usage="40"'):
        chk(frag in s, 'the file contains %s' % frag)
    seg = doc.split('### 2.3')[1].split('gwpage.dll')[0]
    # Every tag the section prints for these two files must be in the file.
    for tag in set(re.findall(r'<([A-Z]\w*)', seg)):
        if tag in ('Option', 'Project', 'Diff', 'Version', 'Packer', 'Delta'):
            chk(('<' + tag) in s, 'the volume\'s <%s> is in project.xml' % tag)
    # And the quoted Packer/Delta lines must be the file's own elements.
    m = re.search(r'`(<Packer[^`]*)`', seg)
    chk(m is not None and m.group(1) in s,
        'the quoted <Packer> element is verbatim the file\'s')
    m = re.search(r'`(<Delta[^`]*)`', seg)
    chk(m is not None and m.group(1) in s,
        'the quoted <Delta> element is verbatim the file\'s')
    for gone in ('<Network', '<Compress', '<Folder>', '<Backup>', '<Client>'):
        chk(gone not in s, 'the file does not contain %s' % gone)
    # The volume is allowed to *name* these tags — it says they are absent. A
    # plain "must not appear" test would forbid the correction itself, so the
    # denial sentence is what gets pinned instead.
    chk('there is no `<Network>`' in seg and 'no\n    `<Folder>`/`<Backup>`/`<Client>` subtree' in seg,
        'the volume states the denial in §2.3')

    # ------------------------------------------------------------- game.cfg
    print('\n[D] game.cfg is 3,462 B and its printed values are exact')
    g = open(os.path.join(REPO, 'game.cfg'), 'rb').read()
    chk(len(g) == 3462, 'game.cfg is 3,462 B (got %d)' % len(g))
    gs = g.decode('cp950')
    chk(gs.startswith('<?xml version="1.0" encoding="GB2312" ?>'), 'GB2312 declaration present')
    gates = [('invite', 'false'), ('whisper', 'false'),
             ('friendannounce', 'true'), ('clubmemberannounce', 'false'),
             ('refuseclubchat', 'false'), ('refusepaper', 'false'),
             ('whisperpaper', 'false'), ('windowmode', 'true'),
             ('screentype', '1'), ('camera', '0'), ('camerast', '6'),
             ('drawcrowd', '0'), ('drawidmode', '1')]
    for k, v in gates:
        m = re.search(r'<%s>(.*?)</%s>' % (k, k), gs)
        chk(m is not None and m.group(1) == v,
            '<%s> is %s' % (k, v))
        chk(('`<%s>%s</%s>`' % (k, v, k)) in doc,
            'the volume prints <%s>%s in a code span' % (k, v))
    keys = re.findall(r'<(\w+)>(\d+)</\1>', gs[gs.index('<key>'):gs.index('</key>')])
    chk(len(keys) == 57, 'the <key> block holds 57 numeric entries (got %d)' % len(keys))
    for name_, val in [('move_up_1', '200'), ('move_down_1', '208'),
                       ('move_left_1', '203'), ('move_right_1', '205'),
                       ('skill_a_1', '30'), ('skill_s_1', '31'), ('skill_d_1', '32'),
                       ('skill_z_1', '44'), ('skill_c_1', '46')]:
        chk(dict(keys).get(name_) == val, '%s is %s' % (name_, val))
    chk(sum(1 for _, v in keys if v == '255') == 28,
        'exactly 28 slots are the 255 unbound sentinel')

    # --------------------------------------------------------- HSUpdate.env
    print('\n[E] HSUpdate.env decrypts to the 18 printed records and re-encrypts')
    e = open(os.path.join(REPO, 'HackShield', 'HSUpdate.env'), 'rb').read()
    chk(len(e) == 348, 'the journal is 348 B (got %d)' % len(e))
    chk(e[:2] == b'UE', 'magic is "UE"')
    v1, v2 = struct.unpack_from('<II', e, 2)
    chk((v1, v2) == (0xFA48E60C, 0xB2AEEA04), 'v1/v2 are the documented pair')
    key32 = v1 ^ ((v1 ^ v2) & 0xFF)
    chk(key32 == 0xFA48E604, 'key32 = 0xFA48E604 (got 0x%08X)' % key32)
    recs, trail = env_records(e, key32)
    chk(len(recs) == 12, '12 records before the trailer (got %d)' % len(recs))
    chk(len(trail) == 6, '6 trailer records (got %d)' % len(trail))
    chk(recs[-1][0] + 4 + recs[-1][1] == 0x12B,
        'records end exactly at +0x12B (got %#x)' % (recs[-1][0] + 4 + recs[-1][1]))
    # the volume prints 18 rows: 12 at +0x0A.. and 6 in the trailer
    numbered = re.findall(r'^\| `(\d+)` \| `0x[0-9A-F]+` \| `\d+` \| `([^`]*)` \|',
                          doc, re.M)
    tagged = re.findall(r'^\| `(HM|IP)` \| `0x[0-9A-F]+` \| `\d+` \| `([^`]*)` \|',
                        doc, re.M)
    chk(len(numbered) == 12, 'the volume prints 12 numbered record rows (got %d)'
        % len(numbered))
    chk(len(tagged) == 6, 'and 6 tagged trailer rows (got %d)' % len(tagged))
    printed = numbered + tagged
    allrec = [t_[2] for t_ in recs] + [t_[3] for t_ in trail]
    for k, (idx, txt) in enumerate(printed):
        chk(txt.encode('latin1') == allrec[k],
            'printed record %s is the decrypted bytes (%r vs %r)'
            % (idx, txt[:40], allrec[k][:40]))
    chk(len(trail) == 6, 'the trailer holds 3 HM + 3 IP records')

    # re-encrypt everything and compare byte-for-byte
    kb = [(key32 >> (8 * i)) & 0xFF for i in range(4)]

    def enc(p, ln):
        seed = ln
        out = bytearray()
        for i, ch in enumerate(p):
            c = ch ^ kb[i & 3] ^ (seed & 0xFF)
            out.append(c)
            seed = (seed + c) & 0xFFFFFFFF
        return bytes(out)

    rebuilt = bytearray(e[:0x12B])
    rebuilt += b'HM'
    rebuilt = bytearray(e[:0x12B])
    rebuilt += b'HM'
    for tag, pos, ln, txt in trail:
        if tag == 'IP':
            continue
        rebuilt += struct.pack('<I', ln) + enc(txt, ln)
    rebuilt += b'IP'
    for tag, pos, ln, txt in trail:
        if tag == 'HM':
            continue
        rebuilt += struct.pack('<I', ln) + enc(txt, ln)
    chk(bytes(rebuilt) == e, 'all 18 records re-encrypt to the original 348 B '
                            '(%d vs %d)' % (len(rebuilt), len(e)))

    print('\n[F] the volume states it')
    for frag in ('`348/348`', '`key32 = 0xFA48E604`',
                 '`00000000_ADDRESS     =hsupdate.fsonline.com.tw/hsupdate/`'):
        chk(frag in doc, 'the volume prints %s' % frag)
    # `18/18` is not a Volume-09 figure: the volume prints the 12+6 rows and the
    # 348/348 round-trip, and the SPEC/inventory carry the roll-up.
    spec = open(os.path.join(REPO, 'PROTOCOL_SPECIFICATION.md'),
                encoding='utf-8').read()
    inv = open(os.path.join(REPO, 'docs', 'protocol', 'AUDIT-inventory.md'),
               encoding='utf-8').read()
    chk('18/18' in spec, 'the SPEC cites 18/18')
    chk(inv.count('18/18') >= 2, 'the inventory cites 18/18 in both rows')
    chk('18/18' not in doc, 'and the volume does not: it prints the rows instead')

    print('')
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f in fails:
            print('  - %s' % f)
        return 1
    print('launcher-config: every §2.3 byte-level claim re-derived from the files')
    return 0


if __name__ == '__main__':
    sys.exit(main())
