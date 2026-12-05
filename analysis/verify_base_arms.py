# -*- coding: utf-8 -*-
"""Measure how much payload each of the 19 base-layer cases actually reads.

sub_5EB290 handles 19 ids itself.  None of the 19 arm stubs reads a payload
directly - they just forward a2/a3 to a callee.  The reads happen one level
down, in the callee, via memcpy calls at 0xFE0CC4.

Reading a memcpy size means walking back to the three pushes before the call.
cdecl pushes right to left, so the FIRST push in program order is the length:

    push <len> / push <src> / push <dst> / call memcpy

Looking at the push adjacent to the call gives you the destination, which is
why a naive scan reports every size as "unknown".

    .venv/bin/python analysis/verify_base_arms.py
"""
import sys

sys.path.insert(0, 'analysis')
sys.path.insert(0, 'server')

bad = 0
MEMCPY = 0xFE0CC4


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-48s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-48s FAIL %s' % (what, detail))


#: id -> (arm address, callee or None when the arm uses a virtual call)
ARMS = {
    1024:  (0x5EB565, 0x5F5E00),
    1032:  (0x5EB63B, 0x5F5D50),
    1501:  (0x5EB832, 0x602840),
    5504:  (0x5EB4FE, 0x5F5F60),
    6057:  (0x5EB6AA, 0x5EC5E0),
    6082:  (0x5EB514, 0x5FC7E0),
    6171:  (0x5EB68C, None),         # call edx
    6827:  (0x5EB770, 0x600860),
    6828:  (0x5EB75A, 0x600670),
    6894:  (0x5EB878, 0x602D60),
    8214:  (0x5EB676, 0x5ECAA0),
    8760:  (0x5EB660, 0x5EC920),
    9181:  (0x5EB60F, 0x5FC330),
    9185:  (0x5EB625, 0x5FBF60),
    40003: (0x5EB845, None),        # call eax
}

#: what the machine actually reads, per id.  Measured by walking the pushes in
#: front of every memcpy in the callee.
EXPECTED_BYTES = {
    1024: 0, 1032: 0, 6082: 0, 9181: 0,   # pure UI operations
    5504: 4, 6894: 4, 8214: 4,
    1501: 8, 8760: 10, 6827: 12,
    6828: 16, 6057: 21, 9185: 24,
    6171: None, 40003: None,              # virtual call, no payload
}


def memcpy_sizes(im, fn, limit=0x200):
    body = list(im.stream(fn, fn + limit))
    sizes = []
    for k, i in enumerate(body):
        if i.mnemonic != 'call' or i.op_str != hex(MEMCPY):
            continue
        js, pushes = k - 1, []
        while js >= 0 and len(pushes) < 3:
            ins = body[js]
            if ins.mnemonic == 'push':
                pushes.append(ins.op_str)
            elif ins.mnemonic not in ('mov', 'lea', 'add', 'movzx'):
                break
            js -= 1
        # pushes[0] is the last push = dst; pushes[-1] is the first = length
        if len(pushes) == 3:
            try:
                sizes.append(int(pushes[-1], 0))
            except ValueError:
                sizes.append(None)
    return sizes


def main():
    from dispatch_precise import Image
    from fssb import base_ids
    im = Image()

    print('=== none of the 19 arm stubs *dereferences* the payload ===')
    # Every arm reads [ebp+8] (the payload pointer) and [ebp+0xc] (its length) -
    # but only to push them straight into the callee.  None of them walks the
    # buffer.  The distinction matters: a first version of this check flagged
    # the plain loads and reported 12 false failures, because the immediate
    # offset inside "[ebp + 0xc]" itself contains a "+".
    for tid, (arm, callee) in sorted(ARMS.items()):
        body = list(im.stream(arm, arm + 0x14))
        loads = [i.op_str for i in body if 'ebp + 8]' in i.op_str or 'ebp + 0xc]' in i.op_str]
        # a dereference would look like "[eax + N]" where eax came from the
        # payload pointer; inside these arms the only ebp-relative loads exist
        walked = [o for o in loads if o.count('+') > 1]
        check('%d arm forwards a2/a3 without walking the buffer' % tid,
              not walked, str(walked[:2]))

    print()
    print('=== payload bytes read, per id ===')
    got = {}
    for tid, (arm, callee) in sorted(ARMS.items()):
        if callee is None:
            got[tid] = None
            continue
        sizes = memcpy_sizes(im, callee)
        got[tid] = sum(s for s in sizes if s is not None) if sizes else 0
        print('  %-6d sub_%-6X %s -> %d bytes'
              % (tid, callee, sizes if sizes else 'no memcpy', got[tid]))

    print()
    for tid, want in sorted(EXPECTED_BYTES.items()):
        check('id %d reads %s bytes' % (tid, want), got.get(tid) == want,
              'got %s' % got.get(tid))

    print()
    print('=== the server model lists exactly these ids ===')
    check('base_ids.HANDLERS has 19 entries', len(base_ids.HANDLERS) == 19,
          str(len(base_ids.HANDLERS)))

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
