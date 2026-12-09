#!/usr/bin/env python3
"""Re-derive Vol `09` §10's `HackShield.hsb` container claims from the file itself.

`HackShield.hsb` is the one shipped binary the volumes print *byte for byte*:
§10.1 gives the header, a five-entry section directory, and the exact contents of
two of those entries. `1,500` lines of Volume `09` rest on it, and until this
tool nothing re-read the file — the values were transcribed once and quoted
onwards. It is `11,368` bytes, so every claim in the section is cheap to check.

What is claimed and what is checked:

  [A] the container is `11,368` B with magic `0x000F7045`, and the section
      directory parses as `5` entries of `[name[8], u32 offset, u32 size]`
      starting at `+0x1A` — which is also why the first payload begins at
      `+0x6A` (`0x1A + 5 × 16`).
  [B] the `16`-B digest at `+0x04` is the value the volume prints, byte for
      byte. The volume calls it "container integrity MD5/MAC". It is **not** an
      MD5 of the file under any of the obvious constructions, so `[B]` records
      what is verifiable (the bytes and their position) and says plainly that
      the algorithm is unnamed. Guessing an algorithm and printing "verified"
      would be worse than saying "unknown".
  [C] the five directory entries are exactly `TOOLINFO`/`SVRCONF`/`MEMCRC`/
      `FILEHASH`/`""`, at the offsets and sizes the table gives, and each
      entry's bytes end where the next one begins (`+0x6A`, `+0x90`, `+0xA0`,
      `+0x2308`, `+0x2C68`).
  [D] `TOOLINFO` is the `HSBGen` stamp string, and `SVRCONF` is the `16` hex
      bytes printed for it.
  [E] `MEMCRC`'s `20`-B header is `{0x0A28, 0x00400000, 1, 0x1000, 0x008937A5}`
      and its body is exactly `2,197` words — `ceil(0x008937A5 / 0x1000) + 1`,
      i.e. `20 + 8,788 = 8,808` B. The closed form is checked against the
      section size, not asserted.
  [F] `FILEHASH` is `100 × 24` B exactly, and records `0` and `1` carry the
      `(id, byteLength)` pairs the volume prints.
  [G] every byte of the file is accounted for by a section or the header — no
      unreferenced tail, which is what makes `11,368` a real EOF rather than a
      truncated read.

Exit 0 only if every printed value re-derives from the file.
"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HSB = os.path.join(REPO, 'HackShield.hsb')
VOL09 = os.path.join(REPO, 'docs', 'protocol',
                     '09-launcher-bootstrap-http-and-pak-formats.md')

MAGIC = 0x000F7045
DIR_AT = 0x1A
ENTRIES = 5
ENTRY_SZ = 16
EXPECTED = [
    ('TOOLINFO', 0x006A, 38),
    ('SVRCONF', 0x0090, 16),
    ('MEMCRC', 0x00A0, 8808),
    ('FILEHASH', 0x2308, 2400),
    ('', 0x0000, 0),
]
DIGEST = bytes.fromhex('47D617BDC9EAC14FA9FC6FAA875FE394')
SVRCONF = bytes.fromhex('00510003010011181810000302030503')


def main():
    for p in (HSB, VOL09):
        if not os.path.exists(p):
            print('missing', p)
            return 2
    b = open(HSB, 'rb').read()
    vol = open(VOL09, encoding='utf-8').read()
    fails = []

    def chk(cond, msg):
        print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
        if not cond:
            fails.append(msg)

    def sec(name, off, size):
        return b[off:off + size]

    # ---- A. the container
    print('[A] the container header and section directory')
    chk(len(b) == 11368, 'HackShield.hsb is 11,368 B (got %d)' % len(b))
    # and the VOLUME's printed size must be that number. Without this, editing
    # "11,368" in §10.1 left the tool green: it compared the file to a constant
    # typed here, not to the sentence a reader sees.
    mc = re.search(r'\*\*`HackShield\.hsb` \(`([\d,]+)` bytes?\)\*\*', vol)
    chk(mc is not None, 'the volume still prints a size for HackShield.hsb')
    if mc:
        chk(int(mc.group(1).replace(',', '')) == len(b),
            'the printed size %s equals the file (%d)' % (mc.group(1), len(b)))
    chk(struct.unpack_from('<I', b, 0)[0] == MAGIC,
        'magic at +0x00 is 0x000F7045 (got 0x%08X)'
        % struct.unpack_from('<I', b, 0)[0])
    chk(struct.unpack_from('<I', b, 0x14)[0] == 0,
        'container flags at +0x14 are 0')
    n = struct.unpack_from('<H', b, 0x18)[0]
    chk(n == ENTRIES, 'entry count at +0x18 is 5 (got %d)' % n)
    chk(DIR_AT + ENTRIES * ENTRY_SZ == 0x6A,
        'the directory ends at +0x6A, where the first payload begins')

    # ---- B. the digest field
    print('\n[B] the 16-B digest field at +0x04')
    chk(sec('digest', 0x04, 16) == DIGEST,
        'the bytes are %s' % DIGEST.hex(' ').upper())
    # and the volume prints those bytes
    printed = re.search(r'`\+\x30?x04` \| `16` B \| `uint8\[16\]` \| `([0-9A-F ]+)`',
                        vol)
    chk(printed is not None, 'the volume prints a 16-B digest for +0x04')
    if printed:
        chk(bytes.fromhex(printed.group(1).replace(' ', '')) == DIGEST,
            'and the printed value equals the file (%s)' % printed.group(1))
    # The algorithm is NOT established. Say so rather than pretend.
    import hashlib
    zeroed = b[:4] + bytes(16) + b[20:]
    chk(hashlib.md5(zeroed).digest() != DIGEST,
        'it is not MD5(field zeroed) — the algorithm is unestablished, '
        'and [B] does not claim one')
    chk('integrity MD5/MAC' in vol,
        'the volume labels it "MD5/MAC", i.e. it names no single algorithm either')

    # ---- C. the directory entries
    print('\n[C] the five entries, their offsets and sizes')
    got = []
    for i in range(n):
        pos = DIR_AT + i * ENTRY_SZ
        name = b[pos:pos + 8].rstrip(b'\x00').decode('latin1')
        off, size = struct.unpack_from('<II', b, pos + 8)
        got.append((name, off, size))
    chk(got == EXPECTED, 'the directory is %r' % (got,))
    # [C2] the printed table must carry the same offsets. [C] alone compares the
    # file to EXPECTED, which is a second copy of the claim.
    rows = re.findall(r'^\| \*\*`\[(\d)\]`\*\* \| `"([^"]*)"` \| `0x([0-9A-F]{8})` \| `([\d,]+)` B \|',
                      vol, re.M)
    printed_dir = [(nm, int(off, 16), int(sz.replace(',', '')))
                   for _, nm, off, sz in rows]
    chk(printed_dir == [e for e in EXPECTED if e[2] or e[0]],
        'the printed directory table matches the file (%r)' % (printed_dir,))
    if got == EXPECTED:
        # contiguity: each payload ends where the next begins
        spans = [(e[1], e[1] + e[2]) for e in got if e[2]]
        for (o1, e1), (o2, _) in zip(spans, spans[1:]):
            chk(e1 == o2, '0x%04X ends at 0x%04X, the next begins there'
                % (o1, e1))
        chk(spans[-1][1] == len(b),
            'the last payload ends at EOF (0x%04X == 0x%04X)'
            % (spans[-1][1], len(b)))

    # ---- D. the two printable payloads
    print('\n[D] TOOLINFO and SVRCONF')
    tool = sec('TOOLINFO', 0x006A, 38)
    chk(tool == b'HSBGen.exe:1.0.5.8|HSBGen.dll:1.0.11.0',
        'TOOLINFO is the HSBGen stamp (%r)' % tool)
    # the volume escapes the separator for Markdown table syntax: `\\|`
    quote = tool.decode('latin1').replace('|', '\\|')
    chk(quote in vol,
        'and the volume quotes it verbatim, with the `|` escaped as `\\|`')
    chk(sec('SVRCONF', 0x0090, 16) == SVRCONF,
        'SVRCONF is %s' % SVRCONF.hex(' ').upper())
    chk(SVRCONF.hex(' ').upper() in vol, 'and the volume quotes those 16 bytes')

    # ---- E. MEMCRC
    print('\n[E] MEMCRC header and the 2,197-word closed form')
    m = sec('MEMCRC', 0x00A0, 8808)
    hdr = struct.unpack_from('<IIIII', m, 0)
    chk(hdr == (0x0A28, 0x00400000, 1, 0x1000, 0x008937A5),
        'header is 0x0A28/0x00400000/1/0x1000/0x008937A5 (got %r)'
        % ([hex(x) for x in hdr],))
    words = (0x008937A5 + 0xFFF) // 0x1000 + 1
    chk(words == 2197, 'ceil(0x008937A5 / 0x1000) + 1 = 2,197 (got %d)' % words)
    chk(20 + 4 * words == 8808,
        '20 + 4 × 2,197 = 8,808 == the section size')
    chk(len(m) == 8808, 'the section really is 8,808 B')
    # the body is not all zeros — i.e. it is a table, not padding
    body = m[20:]
    chk(any(body), 'the CRC table has non-zero words (it is not zero padding)')
    chk(sum(1 for i in range(0, len(body), 4)
            if body[i:i + 4] == b'\x00\x00\x00\x00') < words // 4,
        'fewer than a quarter of the words are zero')

    # ---- F. FILEHASH
    print('\n[F] FILEHASH: 100 records of 24 B')
    f = sec('FILEHASH', 0x2308, 2400)
    chk(len(f) == 2400, 'the section is 2,400 B')
    chk(2400 == 100 * 24, '100 × 24 = 2,400 exactly')
    recs = [struct.unpack_from('<II16s', f, i * 24) for i in range(100)]
    chk(recs[0][0] == 0x002DA489 and recs[0][1] == 1085376,
        'record 0 is id 0x002DA489, size 1,085,376 (got 0x%08X, %d)'
        % (recs[0][0], recs[0][1]))
    chk(recs[1][0] == 0x002ED2A8 and recs[1][1] == 1008064,
        'record 1 is id 0x002ED2A8, size 1,008,064 (got 0x%08X, %d)'
        % (recs[1][0], recs[1][1]))
    chk(len({r[0] for r in recs}) == 100, 'all 100 ids are distinct')
    chk(all(any(r[2]) for r in recs), 'every record carries a non-zero digest')
    chk('`2,197 × uint32`' in vol and '`100 × 24`' in vol,
        'the volume prints both closed forms')
    # [F2] the two printed records are the two records in the file
    for idx in (0, 1):
        m2 = re.search(r'Record `%d`: `id=0x([0-9A-F]+)`, `size=([\d,]+)` B'
                       % idx, vol)
        chk(m2 is not None, 'the volume prints FILEHASH record %d' % idx)
        if m2:
            chk(int(m2.group(1), 16) == recs[idx][0]
                and int(m2.group(2).replace(',', '')) == recs[idx][1],
                'record %d in the file is (0x%08X, %d), the volume prints %s/%s'
                % (idx, recs[idx][0], recs[idx][1], m2.group(1), m2.group(2)))

    # ---- G. nothing unaccounted for
    print('\n[G] every byte is inside a section or the header')
    covered = [(0, 0x6A)] + [(o, o + s) for _, o, s in EXPECTED if s]
    pos, gaps = 0, []
    for lo, hi in sorted(covered):
        if lo != pos:
            gaps.append((pos, lo))
        pos = max(pos, hi)
    if pos != len(b):
        gaps.append((pos, len(b)))
    chk(not gaps, 'no unreferenced byte range%s'
        % ('' if not gaps else ': %r' % [(hex(a), hex(c)) for a, c in gaps]))

    print()
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f_ in fails:
            print('  -', f_)
        return 1
    print('hsb container: every printed value in Vol 09 §10 re-derives from the file')
    return 0


if __name__ == '__main__':
    sys.exit(main())
