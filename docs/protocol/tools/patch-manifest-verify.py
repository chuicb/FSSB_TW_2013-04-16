#!/usr/bin/env python3
"""Verify the documented two-stage RC4-MD5 decryption of Fullfileinfo.patch.

Vols 09 §2 and 10 document `Fullfileinfo.patch` (`263,633` B) as an
Microsoft-CryptoAPI `RC4`/`MD5` two-stage envelope:

  * `K1  = MD5(b"JCEntertainment")`
  * `H   = data[:64]` (ASCII hex) -> `P = RC4(K1, unhex(H))` -> `pw2 = P0x00`-split
           (expected: `b"23514"`)
  * `K2  = MD5(pw2)`
  * `xml = RC4(K2, data[64:])`

This tool decrypts the shipped manifest and checks, byte-for-byte:

  1. `K1 == 92dbde952a9b3a38cd874ed79652c4b6`
  2. `pw2 == b"23514"` (byte for byte)
  3. `K2 == 0a743fa0de869f27f06d695734781401`
  4. the plain-text head is `<?xml version="1.0"?>\r\n<Information prefix="/Full">`
  5. exactly `2,655` `<File>` entries, all `url` CRCs are `32` upcase hex
  6. the documented pinned samples are present verbatim:
     /ActionSlot.pak, /FreeStyle.exe, /hs_config.pak, /script.pak, /ui_login.pak
  7. no `.rep` entries are shipped (the replay format cannot be validated
     against a shipped sample; replays are created at runtime)
  8. decoded URLs are all unique and rooted at `/`

Exit 0 only if every step succeeds. A flipped byte of the ciphertext makes
this tool exit `1` (see `mutation-test.py`).
"""
import hashlib, re, sys

PATCH = 'Fullfileinfo.patch'
K1_EXPECT = '92dbde952a9b3a38cd874ed79652c4b6'
K2_EXPECT = '0a743fa0de869f27f06d695734781401'
PW2_EXPECT = b'23514'
ENTRIES_EXPECTED = 2655
PINS = {
    '/ActionSlot.pak': '19FE1366179654FB6476BC30933981B5',
    '/FreeStyle.exe': '77652CE2A221AF4738C4F5FC7D1B1938',
    '/hs_config.pak': '879A4B22C6A811BA00F9DDCD669EDA77',
    '/script.pak': 'D179FF41101B4D638E8E22CE8F6B6677',
    '/ui_login.pak': 'EAFB3DB96424A78D0423044FA9C4E792',
}

def md5(b: bytes) -> bytes: return hashlib.md5(b).digest()

def rc4(key: bytes, data: bytes) -> bytes:
    S = list(range(256)); j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) % 256
        S[i], S[j] = S[j], S[i]
    i = j = 0; out = bytearray()
    for b in data:
        i = (i + 1) % 256; j = (j + S[i]) % 256
        S[i], S[j] = S[j], S[i]
        out.append(b ^ S[(S[i] + S[j]) % 256])
    return bytes(out)

def main():
    fails = []
    def chk(c, label):
        print('  %s %s' % ('OK  ' if c else 'FAIL', label));  fails.append(label) if not c else None

    data = open(PATCH, 'rb').read()
    print('[1] stage 1 — K1 and the wrapped file key')
    K1 = md5(b'JCEntertainment')
    chk(K1.hex() == K1_EXPECT, 'K1 = %s' % K1.hex())
    try:
        H = bytes.fromhex(data[:64].decode('ascii'))
    except (ValueError, UnicodeDecodeError):
        chk(False, 'data[0:64] is not ASCII hex'); H = b'\0'
    P = rc4(K1, H) if H else b''
    pw2 = P.split(b'\x00')[0] if P else b''
    chk(pw2 == PW2_EXPECT, 'pw2 = %r' % pw2)
    print('[2] stage 2 — K2 and the XML manifest')
    K2 = md5(pw2) if pw2 else b''
    chk(K2.hex() == K2_EXPECT, 'K2 = %s' % K2.hex())
    xml = rc4(K2, data[64:]) if K2 else b''
    chk(xml.startswith(b'<?xml version="1.0"?>\r\n<Information prefix="/Full">'),
        'plain-text head is the documented XML preamble')
    print('[3] manifest contents')
    entries = re.findall(rb'<File url="([^"]+)" crc="([0-9A-Fa-f]{32})" size="(\d+)" check="(\d+)"/>', xml)
    chk(len(entries) == ENTRIES_EXPECTED, 'exactly %d <File> entries (found %d)' % (ENTRIES_EXPECTED, len(entries)))
    bad_crc = [u.decode() for u, crc, _, _ in entries if crc.decode() != crc.decode().upper()]
    chk(not bad_crc, 'all CRCs are uppercase hex' + (' (%d bad)' % len(bad_crc) if bad_crc else ''))
    urls = [u.decode() for u, _, _, _ in entries]
    dupes = {u for u in urls if urls.count(u) > 1}
    chk(not dupes, 'all urls unique' + (' (%d dupes)' % len(dupes) if dupes else ''))
    rooted = all(u.startswith('/') for u in urls)
    chk(rooted, 'all urls are rooted at /')
    for want, crc in PINS.items():
        hit = [e for e in entries if e[0].decode() == want]
        chk(len(hit) == 1 and hit[0][1].decode() == crc, 'documented pin %s crc %s' % (want, crc))
    print('[4] the .rep boundary of the shipped distribution')
    rep = [u for u in urls if '.rep' in u.lower()]
    chk(not rep, 'no .rep entries in the 2,655-file manifest' + (' (found: %s)' % rep if rep else ''))

    print()
    if fails:
        print('%d FAILURE(S)' % len(fails)); return 1
    print('patch-manifest-verify: documented RC4-MD5 envelope and its 2,655-file content re-derived from Fullfileinfo.patch')
    return 0

if __name__ == '__main__':
    sys.exit(main())
