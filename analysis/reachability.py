# -*- coding: utf-8 -*-
"""Which send sites sit on a path the client can reach?

Three methods were tried, and the first two are recorded here because they are
the obvious wrong answers.

  1. Address-taken == every function.  The `//----- (XXXXXXXX)` marker line
     contains the function's own address, so scanning it makes everything
     address-taken and everything reachable.  A 100% reachable result is the
     tell that the analysis is broken, not a finding.

  2. Direct calls only, from WinMain.  Reaches 235 of 59,141 functions (0.4%)
     and zero send sites.  This client is driven by virtual dispatch, so a
     direct-call graph sees almost nothing.  Reporting "all 410 send ids are
     unreachable" would have been catastrophically wrong.

  3. What is used here.  An edge exists when one function can transfer control
     to another by any mechanism the decompiler spells out:

         sub_X(...)              a direct call
         = sub_X;  = &sub_X      stored into a slot the client later calls
         (sub_X)                 cast to a function pointer
         { &sub_X, ... }         a static table such as a vtable

     Roots are: WinMain, the CRT startup that calls it, and every function
     whose address is stored anywhere (those are exactly the things that get
     called through a slot).

A third of the image is still genuinely unreachable - the client ships a lot
of code for game modes that are not the login/lobby/room path.  What this
gives is a lower bound with a defensible method, and a list of the send ids
that no reachable path touches.
"""
import json
import re
import sys
from collections import defaultdict, deque

sys.path.insert(0, 'analysis')

SRC = 'FreeStyleU_DEVM.exe.c'

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-58s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-58s FAIL %s' % (what, detail))


def main():
    src = open(SRC, encoding='utf-8', errors='replace').read()
    lines = src.split('\n')

    starts = []
    for i, ln in enumerate(lines):
        m = re.match(r'^//----- \(([0-9A-F]{8})\) ', ln)
        if m:
            starts.append((int(m.group(1), 16), i))
    starts.sort()

    print('=== functions ===')
    check('59,141 functions', len(starts) == 59141, str(len(starts)))

    # the marker line is not part of the body - see note 1 in the docstring
    bodies = {}
    proto = {}
    for k, (a, i) in enumerate(starts):
        end = starts[k + 1][1] if k + 1 < len(starts) else len(lines)
        bodies[a] = '\n'.join(lines[i + 1:end])
        proto[a] = lines[i + 1] if i + 1 < len(lines) else ''
    addrs = set(bodies)

    print()
    print('=== edges ===')
    CALL = re.compile(r'\b(sub_[0-9A-F]{6})\s*\(')
    TAKEN = re.compile(r'(?:=\s*|&\s*|\(\s*|,\s*)(sub_[0-9A-F]{6})\s*(?=[;,)}])')

    edges = defaultdict(set)
    taken = set()
    n_call = n_taken = 0
    for a, b in bodies.items():
        for m in CALL.finditer(b):
            t = int(m.group(1)[4:], 16)
            if t in addrs and t != a:
                edges[a].add(t)
                n_call += 1
        for m in TAKEN.finditer(b):
            t = int(m.group(1)[4:], 16)
            if t in addrs:
                edges[a].add(t)
                taken.add(t)
                n_taken += 1
    print('  direct call edges : %d' % n_call)
    print('  address-taken     : %d functions (%d sites)'
          % (len(taken), n_taken))
    check('address-taken is a minority',
          len(taken) < len(addrs) // 2, '%d of %d' % (len(taken), len(addrs)))

    print()
    print('=== vtable slots, read from the PE image ===')
    # A vtable is a run of code pointers in .rdata.  The decompiler shows some
    # of them as `{ &sub_A, &sub_B }` but most are filled in at run time by a
    # constructor, so the source alone under-reports them badly: the symbol
    # heuristic found 319 functions, the image contains 33,312 slots.
    from dispatch_precise import Image
    im = Image()
    pe = im.pe
    base = im.base
    secs = {s.Name.rstrip(b'\x00'): s for s in pe.sections}
    tlo = base + secs[b'.text'].VirtualAddress
    thi = tlo + secs[b'.text'].Misc_VirtualSize
    rlo = base + secs[b'.rdata'].VirtualAddress
    rhi = rlo + secs[b'.rdata'].Misc_VirtualSize

    vtable_roots = set()
    runs = []
    a = rlo
    run_start = None
    while a < rhi:
        v = im.u32(a)
        if tlo <= v < thi:
            if run_start is None:
                run_start = a
            vtable_roots.add(v)
        else:
            if run_start is not None and (a - run_start) >= 16:
                runs.append((run_start, (a - run_start) // 4))
            run_start = None
        a += 4
    print('  vtable runs (>=4 code pointers): %d' % len(runs))
    print('  distinct vtable slots         : %d' % len(vtable_roots))
    check('the known lobby vtable is one of them',
          any(s0 <= 0x1093684 < s0 + n * 4 for s0, n in runs),
          '0x1093684 must fall inside a run')

    print()
    print('=== roots ===')
    roots = set(taken) | vtable_roots
    for a, pr in proto.items():
        if re.search(r'\b(WinMain|main|DllMain|WinMainCRTStartup|'
                     r'mainCRTStartup)\s*\(', pr):
            roots.add(a)
    wm = [a for a, pr in proto.items()
          if re.match(r'^int __stdcall WinMain\b', pr)]
    check('WinMain found', len(wm) == 1, str(['%X' % x for x in wm]))
    print('  roots: %d (vtable %d + address-taken %d + entries)'
          % (len(roots), len(vtable_roots), len(taken)))
    check('roots are a real set', len(roots) > 100, str(len(roots)))

    print()
    print('=== walk ===')
    seen = set(roots)
    q = deque(roots)
    while q:
        a = q.popleft()
        for t in edges.get(a, ()):
            if t not in seen:
                seen.add(t)
                q.append(t)
    pct = 100.0 * len(seen) / len(bodies)
    print('  reachable: %d of %d (%.1f%%)' % (len(seen), len(bodies), pct))
    check('reachable is a meaningful fraction, not ~0 and not ~100',
          5.0 < pct < 95.0, '%.1f%%' % pct)

    print()
    print('=== send sites ===')
    SEND = re.compile(r'\bsub_C6E600\(\s*(\d+)\s*,')
    live, dead = {}, {}
    for a, b in bodies.items():
        for m in SEND.finditer(b):
            pid = int(m.group(1))
            (live if a in seen else dead).setdefault(pid, set()).add(a)
    live_ids, dead_ids = set(live), set(dead) - set(live)
    print('  reachable sites  : %d ids' % len(live_ids))
    print('  unreachable only : %d ids' % len(dead_ids))
    print('  both             : %d ids' % len(set(dead) & set(live)))
    check('every db send id is classified',
          live_ids | dead_ids == {p['id'] for p in
                                  json.load(open('analysis/packet_db.json'))
                                  if p['n_blob_sends']},
          '%d + %d' % (len(live_ids), len(dead_ids)))

    print()
    print('=== the unreachable ones, by caller ===')
    for pid in sorted(dead_ids)[:15]:
        callers = sorted(dead[pid])
        pr = ' '.join(proto[callers[0]].split())[:70]
        print('  %-6d %s' % (pid, pr))

    json.dump(dict(
        functions=len(bodies), reachable=len(seen), pct=round(pct, 2),
        roots=len(roots), address_taken=len(taken),
        live_ids=sorted(live_ids), dead_only_ids=sorted(dead_ids),
        both_ids=sorted(set(dead) & set(live)),
    ), open('analysis/send_reachability.json', 'w'), indent=1)
    print()
    print('  wrote analysis/send_reachability.json')

    print()
    print('=' * 70)
    if bad:
        print('FAILED (%d)' % bad)
        return 1
    print('ALL PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
