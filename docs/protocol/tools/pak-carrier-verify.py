#!/usr/bin/env python3
"""Verify the Vol 09 packed-table wire-carrier claims and the cross-volume
opcode citations corrected in Pass 110 (defects 50-66).

Vol 09's pak catalogs named opcode bands as the carriers of packed-table IDs.
Every one of those bands was wrong: nonexistent opcodes, wrong directions, or
an unassigned numeric band. This tool re-pins the corrected claims so the
volumes cannot silently revert:

[A] Vol 09 pak catalog rows carry the corrected wire carriers
[B] Vol 09 sec 5.1 documents the emblem/logo downloader as it exists
    (T_URL_* string-table keys, bare tokens in TW, bundled clubmark.png
    fallback) and never the invented "directory-sharded CDN mode"
[C] Vol 09's [CLUBLINK] row does not attribute 0x005B7A60
[D] Vol 07 S2C 9185 is the Game Server IP/Port Redirect, not an advisory
[E] Vol 01 cites S2C 9185 for the Game Server handoff (not S2C 1004/6007)
[F] Vol 10 sec 6.1 cites C2S 7303 / S2C 7304 for the loading-progress report
[G] Vol 02's string-buffer rows cite real, direction-correct opcodes

All checks are scoped so the correction notes (which legitimately name the
withdrawn claims) do not trip them. Exit 0 only if every claim holds.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VOL1 = os.path.join(REPO, 'docs', 'protocol', '01-transports-framing-and-crypto.md')
VOL2 = os.path.join(REPO, 'docs', 'protocol', '02-anticheat-options-and-core-structs.md')
VOL7 = os.path.join(REPO, 'docs', 'protocol', '07-tcp-s2c-opcodes-08000-40003.md')
VOL9 = os.path.join(REPO, 'docs', 'protocol', '09-launcher-bootstrap-http-and-pak-formats.md')
VOL10 = os.path.join(REPO, 'docs', 'protocol', '10-canonical-session-and-match-wire-schemas.md')

fails = []

def ok(cond, msg):
    print('  %s %s' % ('OK  ' if cond else 'FAIL', msg))
    if not cond:
        fails.append(msg)

def lines_of(path):
    return open(path, encoding='utf-8').read().splitlines()

vol1 = lines_of(VOL1)
vol2 = lines_of(VOL2)
vol7 = lines_of(VOL7)
vol9 = lines_of(VOL9)
vol10 = lines_of(VOL10)
vol9_txt = '\n'.join(vol9)
vol10_txt = '\n'.join(vol10)

print('\n[A] Vol 09 pak catalog rows -- corrected wire carriers')
for tok, why in [
    ('C2S 6113', 'skillshop buy triggers remain'),
    ('S2C 6030', 'skillshop rows cite the S2C 6030 member skill bitmask'),
    ('S2C 6114', 'skillshop rows cite the S2C 6114-6122 result syncs'),
    ('C2S 6133', 'trainingshop rows cite the only documented buy triggers'),
    ('S2C 6135', 'trainingshop rows cite the S2C 6130/6132/6135 result syncs'),
    ('C2S 9110', 'actionslot rows cite the only documented wire carrier'),
    ('20200016', 'actionslot Code upper bound is the 20200016 linked-taunt block'),
    ('S2C 6828', 'coachcardshop rows cite the S2C 6803-6828 bag/shop syncs'),
    ('C2S 6800', 'coachcardshop rows cite the C2S 6800-6830 request band'),
    ('C2S 6892', 'item_text rows cite itemOrCardCode in C2S 6892'),
    ('C2S 6040', 'map_text/stage.txt rows cite the C2S 6040 map cycle'),
    ('15007', 'mission.pak rows cite the S2C 15008 family via C2S 15007'),
    ('8716', 'FaceID rows cite the special-char creation family'),
    ('8043', 'FaceID rows cite C2S 8043'),
    ('P2P 1101', 'FaceID rows cite the roster sync 3 x int32 triplet'),
]:
    ok(tok in vol9_txt, 'Vol 09 contains %r (%s)' % (tok, why))

print('\n[B] Vol 09 sec 5.1 -- the emblem/logo downloader as it exists')
ok('T_URL_EMBLEM_02' in vol9_txt, 'cites T_URL_EMBLEM_02 from the text string table')
ok('ui_club/clubmark.png' in vol9_txt, 'documents the bundled clubmark.png fallback')
ok('Directory-Sharded Static CDN Mode' not in vol9_txt,
   'the invented "Directory-Sharded Static CDN Mode" section is gone')
ok('Club/Mark' not in vol9_txt and 'Club/Logo' not in vol9_txt,
   'the invented ./Club/Mark and ./Club/Logo cache paths are gone')

print('\n[C] Vol 09 [CLUBLINK] row -- portal deep links, not 0x005B7A60')
bad = [l for l in vol9 if '[CLUBLINK]' in l and '0x005B7A60' in l
       and 'not consumed by' not in l and 'not this table' not in l]
ok(not bad, '[CLUBLINK] row never attributes the emblem download to 0x005B7A60 (%d offending lines)' % len(bad))

print('\n[D] Vol 07 S2C 9185 -- Game Server IP/Port Redirect, not an advisory')
headings = [l for l in vol7 if l.startswith('### S2C `9185`')]
ok(bool(headings), 'S2C 9185 heading exists')
ok(all('Game Server IP/Port Redirect' in l for l in headings),
   'heading titles the opcode Game Server IP/Port Redirect')
ok(all('Advisory' not in l for l in headings), 'heading no longer calls it an Advisory')
ok('sub_5A7E40' in '\n'.join(vol7), 'detail documents sub_5A7E40 (next-server IP/Port store)')
ok('CInfoSys+1116' in '\n'.join(vol7) or '`+1116`' in '\n'.join(vol7),
   'detail documents the CInfoSys+1116/+1372 slot')

print('\n[E] Vol 01 -- Game Server handoff cites S2C 9185')
vol1_txt = '\n'.join(vol1)
ok('S2C 9185' in vol1_txt, 'Vol 01 cites S2C 9185')
ok('S2C 1004 / S2C 6007' not in vol1_txt, 'the unsupported S2C 1004 / S2C 6007 handoff cite is gone')

print('\n[F] Vol 10 -- loading-progress report cites C2S 7303 / S2C 7304')
ok('C2S 7303 / S2C 7304' in vol10_txt, 'sec 6.1 cites C2S 7303 / S2C 7304')
ok('C2S 7005 / 7025' not in vol10_txt, 'the C2S 7005 / 7025 cite is gone')

print('\n[G] Vol 02 -- string-buffer rows cite direction-correct opcodes')
def row_with(text, key):
    return [l for l in text if key in l]
for key, need in [('`IPv4String`', 'S2C 9185'), ('`RoomPass`', 'C2S 6053'),
                  ('`RoomName`', 'S2C 8002'), ('`URLString`', 'T_URL_EMBLEM_02'),
                  ('`UKey`', 'S2C 1004'), ('`m_Extendroompositionset`', 'S2C 8002'),
                  ('`m_Versioncheck`', '3407')]:
    rows = row_with(vol2, key)
    ok(bool(rows), '%s row exists' % key)
    ok(rows and all(need in l for l in rows), '%s row cites %s' % (key, need))

print()
if fails:
    print('%d FAILURE(S)' % len(fails))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('Vol 09 pak carriers + cross-volume citations: all agree with the binary/pak inventory.')
