# -*- coding: utf-8 -*-
"""Slot 43 is where received game packets go.  This pins it down.

The chain, end to end:

  CInterfaceLayer::sub_5E77E0            game tick
    sub_C6E5E0()                         recv()
    sub_C6E6A0(&id, &len, buf)           decrypt -> id, len, payload
    if ((u16)id == 20000)                heartbeat, handled inline
    else
      sub_5ECE70(this, id, buf, len)     layer-1 dispatch
      (*(vfn[43]))(this, (u16)id, buf, (u16)len)   <-- HERE
    sub_C6E600(20000, 0, buf)            20 s keepalive

The id is CAST TO u16 before the call.  That is why the slot-43 tables are
keyed on a 16-bit value, and why slot 40 (an `int` id) is a different entry
point entirely.  An earlier version of the ledger mixed the two.

    .venv/bin/python analysis/verify_slot43.py
"""
import struct
import sys

sys.path.insert(0, 'analysis')

from emu import Emu

VT = {
    'Lobby': 0x1093684,
    'Room': 0x109F1CC,
    'Tournament': 0x10A52CC,
}
SLOT_43 = {'Lobby': 0x6F4690, 'Room': 0x80D250, 'Tournament': 0x8A9510}
SLOT_40 = {'Lobby': 0x6F1310, 'Room': 0x82DBC0}

bad = 0


def check(what, cond, detail=''):
    global bad
    if cond:
        print('  %-54s OK   %s' % (what, detail))
    else:
        bad += 1
        print('  %-54s FAIL %s' % (what, detail))


def find_definition(src, signature):
    """Offset of the definition (not the forward declaration) of `signature`."""
    pos = 0
    while True:
        i = src.find(signature, pos)
        if i < 0:
            raise AssertionError('definition not found: %s' % signature)
        j = src.find('\n{', i)
        # a definition has its opening brace within a few characters of the
        # prototype's end (multi-line parameter lists are the only slack)
        if 0 <= j - i < 400:
            return i
        pos = i + 1


def extract_body(src, start):
    """Source text of the function whose definition begins at `start`.

    Brace-matched so nested blocks do not truncate the body - a plain search
    for the first newline-brace-newline stops at the first inner block.
    """
    i = src.find('{', start)
    if i < 0:
        return ''
    depth = 0
    for j in range(i, len(src)):
        c = src[j]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[start:j + 1]
    return src[start:]


def main():
    e = Emu()
    mu = e.mu

    print('1. slot 43 of each interface vtable')
    for name, va in VT.items():
        ptr = struct.unpack('<I', mu.mem_read(va + 43 * 4, 4))[0]
        check('%s  vfn[43] == sub_%06X' % (name, SLOT_43[name]),
              ptr == SLOT_43[name], 'got %08X' % ptr)
    print()

    print('2. slot 40 is a different entry point')
    for name, ptr in SLOT_40.items():
        got = struct.unpack('<I', mu.mem_read(VT[name] + 40 * 4, 4))[0]
        check('%s  vfn[40] == sub_%06X' % (name, ptr), got == ptr,
              'got %08X' % got)
    print()

    print('3. the two slots have different a2 types')
    import re
    src = open('FreeStyleU_DEVM.exe.c', encoding='utf-8', errors='replace').read()
    cases = [
        ('Lobby slot 43', 0x6F4690, 'unsigned __int16 a2'),
        ('Lobby slot 40', 0x6F1310, 'int a2'),
        ('Room slot 43', 0x80D250, 'unsigned __int16 a2'),
        ('Room slot 40', 0x82DBC0, 'int a2'),
    ]
    for label, addr, want in cases:
        i = src.find('//----- (%08X)' % addr)
        proto = src[src.find('\n', i) + 1:
                    src.find('\n{', i)]
        proto = ' '.join(proto.split())
        check('%s takes %s' % (label, want), want in proto, proto[-70:])
    print()

    print('4. sub_5E77E0 dispatches through slot 43 and casts to u16')
    # ★ There are two occurrences of each prototype: a forward declaration
    #   near the top of the file and the definition much later.  Searching for
    #   the bare name finds the declaration, whose "body" is the next
    #   unrelated function.  Anchor on the definition by requiring "{" after
    #   the closing paren.
    i = find_definition(src, 'int __thiscall CInterfaceLayer::sub_5E77E0')
    body = extract_body(src, i)
    check('calls sub_5ECE70 (layer 1)', 'sub_5ECE70' in body)
    check('calls through vfn[43] (offset 172)', '+ 172' in body)
    check('casts the id to unsigned __int16', '(unsigned __int16)v19' in body)
    check('handles 20000 inline as a heartbeat', '== 20000' in body)
    check('sends a 20000 keepalive',
          'sub_C6E600(20000' in body)
    print()

    print('5. ProcessCoderPacket is NOT the game path')
    i = find_definition(src, 'int __thiscall CTCPClient::ProcessCoderPacket')
    pcp = extract_body(src, i)
    check('it rejects everything except #11', 'usPacketNum != 11' in pcp)
    check('it sends #12', 'sub_C72AF0(this, 12' in pcp)
    print()

    print('=> received game packets reach the interface layer via slot 43,')
    print('   with the packet id truncated to 16 bits.  Slot 40 is a distinct')
    print('   entry point and must not be conflated with it.')

    print()
    print('%s' % ('ALL PASS' if bad == 0 else 'FAILED (%d)' % bad))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
