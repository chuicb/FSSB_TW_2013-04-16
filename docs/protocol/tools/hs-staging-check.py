#!/usr/bin/env python3
"""Verify the HackShield update-staging facts Volume 09 §10.3.1 / §10.3.4 claims.

Two claims are load-bearing and both were wrong once:

  * "Update/patch and Update/win are empty in this snapshot" -- they are not;
    patch/ holds 8 bzip2 streams whose payloads are byte-identical to the
    installed binaries, i.e. the staging has already been applied.
  * ehsvc.dll is "the EhSvc interlock service" -- the installed file is a
    third-party bypass shim; AhnLab's real module only exists as the bzip2
    payload of patch/39/ehsvc.dl-.

Run from anywhere. Exit 0 = every claim re-derived.
"""

import bz2
import hashlib
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HS = os.path.join(REPO, 'HackShield')
VOL9 = os.path.join(REPO, 'docs', 'protocol', '09-launcher-bootstrap-http-and-pak-formats.md')

fails = []


def chk(ok, msg):
    if not ok:
        fails.append(msg)
    print('  %-4s %s' % ('OK' if ok else 'FAIL', msg))


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def pe_sections(d):
    if d[:2] != b'MZ':
        return None
    e = struct.unpack_from('<I', d, 0x3C)[0]
    if d[e:e + 4] != b'PE\0\0':
        return None
    nsec = struct.unpack_from('<H', d, e + 6)[0]
    so = e + 24 + struct.unpack_from('<H', d, e + 20)[0]
    return [d[so + i * 40:so + i * 40 + 8].rstrip(b'\0').decode('latin1') for i in range(nsec)]


def main():
    print('[A] the staging trees are not empty')
    patch = os.path.join(HS, 'Update', 'patch')
    win = os.path.join(HS, 'Update', 'win')
    pfiles = [os.path.join(dp, f) for dp, _, fs in os.walk(patch) for f in fs]
    wfiles = [os.path.join(dp, f) for dp, _, fs in os.walk(win) for f in fs]
    chk(len(pfiles) == 9, 'Update/patch holds 9 files (got %d)' % len(pfiles))
    chk(len(wfiles) == 27, 'Update/win holds 27 files (got %d)' % len(wfiles))
    chk(sum(os.path.getsize(f) for f in pfiles) == 5152838,
        'Update/patch file bytes total 5,152,838 (du -sb counts the dir headers too)')
    chk(sum(os.path.getsize(f) for f in wfiles) == 2180351,
        'Update/win file bytes total 2,180,351')

    print('\n[B] patch/39 members are bzip2, and 8 of 9 inflate')
    d39 = os.path.join(patch, '39')
    names = sorted(os.listdir(d39))
    chk(len(names) == 9, 'patch/39 holds 9 members (got %d)' % len(names))
    inflated = {}
    notbz = []
    for n in names:
        raw = open(os.path.join(d39, n), 'rb').read()
        if raw[:3] == b'BZh':
            inflated[n] = bz2.decompress(raw)
        else:
            notbz.append(n)
    chk(len(inflated) == 8, '8 members are bzip2 streams (got %d)' % len(inflated))
    chk(notbz == ['ahn.ui'], 'the one non-bzip2 member is ahn.ui (got %s)' % notbz)
    for n in sorted(inflated):
        chk(inflated[n][:2] == b'MZ' or n in ('3n.mh-', 'ahnrpt.in-', 'bldinfo.in-', 'hshield.da-'),
            '%s inflates to a plausible payload' % n)

    print('\n[C] the staging is already applied (3 of 4 payloads byte-identical)')
    pairs = [('psapi.dl-', 'psapi.dll', '29d44581'),
             ('ahnrpt.ex-', 'ahnrpt.exe', 'aaee15f5'),
             ('hslogmgr.ex-', 'hslogmgr.exe', 'ceb6c2c0')]
    for pj, inst, pre in pairs:
        payload = inflated[pj]
        target = os.path.join(HS, inst)
        chk(os.path.exists(target), '%s is installed' % inst)
        chk(payload == open(target, 'rb').read(),
            '%s inflates byte-identical to %s' % (pj, inst))
        chk(hashlib.md5(payload).hexdigest().startswith(pre),
            '%s payload MD5 starts %s' % (pj, pre))

    print('\n[D] ehsvc is the exception, and the reason is a bypass shim')
    real = inflated['ehsvc.dl-']
    inst = open(os.path.join(HS, 'ehsvc.dll'), 'rb').read()
    chk(len(real) == 3917520, 'the genuine ehsvc payload is 3,917,520 B (got %d)' % len(real))
    chk(len(inst) == 196608, 'the installed ehsvc.dll is 196,608 B (got %d)' % len(inst))
    chk(real != inst, 'they are not the same file')
    rsec = pe_sections(real)
    isec = pe_sections(inst)
    chk(rsec is not None and isec is not None, 'both are valid PEs')
    chk(any(s.strip() and not s.startswith('.') for s in rsec),
        'the genuine module has packed/obfuscated section names: %s' % rsec)
    chk(isec == ['.text', '.rdata', '.data', '.rsrc', '.reloc'],
        'the installed shim has a plain MSVC section layout: %s' % isec)
    chk(b'EHSvc.dll' in real, 'the genuine module names EHSvc.dll')
    chk(b'ehsvc_old.dll' in inst, 'the shim references \\hshield\\ehsvc_old.dll')
    chk(b'imagehlp.dll' in inst, 'the shim imports imagehlp.dll')

    print('\n[E] both binaries carry the same third-party build root')
    bp = b'HackShield-bypass-master\\Release\\'
    for name, blob in (('ehsvc.dll', inst),
                       ('HSUpdate.exe', open(os.path.join(HS, 'HSUpdate.exe'), 'rb').read())):
        chk(bp in blob, '%s PDB sits under %s' % (name, bp.decode()))
        chk(b'T:\\AhnLab' not in blob, '%s does not carry an AhnLab build path' % name)

    print('\n[F] HSUpdate.exe really has no network surface')
    hsu = open(os.path.join(HS, 'HSUpdate.exe'), 'rb').read()
    for s in (b'WININET', b'WS2_32', b'WSOCK32', b'wininet', b'ws2_32', b'wsock32'):
        chk(hsu.count(s) == 0, 'no %s' % s.decode())
    for api in (b'CreateFile', b'WriteFile', b'ReadFile', b'RegOpenKey', b'URLDownload'):
        chk(hsu.count(api) == 0, 'no %s import string' % api.decode())
    chk(len(hsu) == 179712, 'HSUpdate.exe is 179,712 B')
    chk(md5(os.path.join(HS, 'HSUpdate.exe')) == 'c7d13e72cfc78dfc3db71a3b819025fa',
        'HSUpdate.exe MD5 unchanged')

    print('\n[G] Volume 09 states all of it')
    doc = open(VOL9, encoding='utf-8').read()
    seg = doc.split('#### 10.3.4')[1] if '#### 10.3.4' in doc else ''
    row = [l for l in doc.split('\n') if l.startswith('| `Update/patch/`, `Update/win/`')]
    chk(len(row) == 1 and 'empty in this snapshot' not in row[0],
        'the inventory row no longer claims the staging is empty')
    chk('not empty' in doc, 'the inventory row says the staging is not empty')
    chk('byte-identical' in doc, 'the applied-staging finding is documented')
    head = doc.split('#### 10.3.4')[1].split('\n')[0]
    chk('bypass' in head and 'not AhnLab' in head,
        '§10.3.4 heading states the module is a bypass, not AhnLab: %r' % head[:80])
    chk('HackShield-bypass-master' in seg, '§10.3.4 names the bypass build root')
    chk('3,917,520' in seg and '196,608' in seg, '§10.3.4 gives both sizes')
    chk('ehsvc_old.dll' in seg, '§10.3.4 explains the shim proxies to ehsvc_old.dll')

    print('')
    if fails:
        print('%d FAILURE(S)' % len(fails))
        for f in fails:
            print('  - %s' % f)
        return 1
    print('all checks passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
