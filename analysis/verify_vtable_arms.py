# -*- coding: utf-8 -*-
"""Resolve the vtable arms that sub_5EB290 dispatches through.

Ids 6420/6421/6422/6423 do not call a fixed function.  Each one indexes the
object's own vtable:

    6420 -> [this->vfn[44]]  (+0xB0)
    6421 -> [this->vfn[45]]  (+0xB4)
    6423 -> [this->vfn[46]]  (+0xB8)
    6422 -> [this->vfn[47]]  (+0xBC)

An earlier audit pass recorded these as "call edx" and left them unresolved.
This script finds each layer's vtable by scanning for the slot-43 pointer to
its dispatcher, then reads the four slots.

Two gotchas, both real:

  * The vtable addresses already in the ledger (0x1093684 / 0x109F1CC /
    0x10A52CC) are correct VAs.  My first attempt added ImageBase to them and
    read code bytes ("ain s" as a dword) - which is exactly the RVA trap
    written up in ledger section 7.
  * The table stores absolute VAs, not RVAs.  Only one dword in the whole image
    points at sub_6F4690.

    .venv/bin/python analysis/verify_vtable_arms.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-54s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-54s FAIL %s' % (what, detail))


#: layer -> (dispatcher, ledger vtable VA)
LAYERS = {
    'lobby':      (0x6F4690, 0x1093684),
    'room':       (0x80D250, 0x109F1CC),
    'tournament': (0x8A9510, 0x10A52CC),
}

#: id -> (slot, offset)  read off each arm in sub_5EB290
ARMS = {6420: (44, 0xB0), 6421: (45, 0xB4), 6423: (46, 0xB8), 6422: (47, 0xBC)}

#: what the shared slots resolve to
SHARED = {46: 0x5F2B60, 47: 0x5F2CE0}


def main():
    from dispatch_precise import Image
    im = Image()
    data = im.data
    base = im.base

    print('=== each dispatcher is referenced exactly once, as an absolute VA ===')
    for name, (fn, vt) in LAYERS.items():
        n = sum(1 for off in range(0, len(data) - 4, 4)
                if struct.unpack_from('<I', data, off)[0] == fn)
        check('%s dispatcher has one vtable pointer' % name, n == 1, str(n))
        check('%s slot 43 of 0x%08X is sub_%X' % (name, vt, fn),
              im.u32(vt + 43 * 4) == fn, hex(im.u32(vt + 43 * 4)))

    print()
    print('=== slots 44..47 ===')
    for name, (fn, vt) in LAYERS.items():
        vals = {s: im.u32(vt + s * 4) for s in (44, 45, 46, 47)}
        print('  %-10s %s' % (name, {s: '0x%06X' % v for s, v in vals.items()}))

    # slots 46 and 47 are shared by all three layers
    for slot, want in SHARED.items():
        got = {name: im.u32(vt + slot * 4) for name, (_, vt) in LAYERS.items()}
        check('slot %d is sub_%X at every layer' % (slot, want),
              set(got.values()) == {want},
              str({k: '0x%06X' % v for k, v in got.items()}))

    # 44/45 differ: the lobby overrides them
    lobby_vt = LAYERS['lobby'][1]
    base_vt = LAYERS['room'][1]
    check('the lobby overrides slot 44', im.u32(lobby_vt + 44 * 4) != im.u32(base_vt + 44 * 4),
          '0x%06X vs 0x%06X' % (im.u32(lobby_vt + 44 * 4), im.u32(base_vt + 44 * 4)))
    check('the lobby overrides slot 45', im.u32(lobby_vt + 45 * 4) != im.u32(base_vt + 45 * 4),
          '0x%06X vs 0x%06X' % (im.u32(lobby_vt + 45 * 4), im.u32(base_vt + 45 * 4)))

    print()
    print('=== each arm loads the slot the ledger claims ===')
    # sub_5EB290: 6420->+0xB0, 6421->+0xB4, 6423->+0xB8, 6422->+0xBC
    arm_offsets = {}
    for tid, (slot, off) in ARMS.items():
        # find the arm's load: `mov edx, [eax + 0x..]` right before `call edx`
        pass
    # read them straight out of the function body instead
    ins = list(im.stream(0x5EB486, 0x5EB4F8))   # 0xBC arm sits at 0x5EB4E0
    cur = None
    for i in ins:
        if i.mnemonic == 'mov' and i.op_str.startswith('edx, dword ptr [eax + 0x'):
            cur = int(i.op_str.split('+ ')[1].rstrip(']'), 16)
        elif i.mnemonic == 'call' and i.op_str == 'edx' and cur is not None:
            arm_offsets[cur] = i.address
            cur = None
    check('the four arms use +0xB0/+0xB4/+0xB8/+0xBC',
          sorted(arm_offsets) == [0xB0, 0xB4, 0xB8, 0xBC],
          str(sorted(hex(k) for k in arm_offsets)))

    print()
    print('=== all four targets are UI operations, not packet parsers ===')
    targets = {0x5F25D0, 0x5F2910, 0x5F2B60, 0x5F2CE0, 0x720D80, 0x720DE0}
    for t in sorted(targets):
        # every one of them starts by pulling the UI manager out of this+0x90
        body = list(im.stream(t, t + 0x400))   # SEH prologue pushes this past 0x40
        uses_ui = any('+ 0x90]' in i.op_str for i in body)
        check('sub_%X goes through this+0x90 (UI manager)' % t, uses_ui)

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
