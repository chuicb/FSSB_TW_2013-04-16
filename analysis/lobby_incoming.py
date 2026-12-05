# -*- coding: utf-8 -*-
"""Map the lobby dispatcher to the UI sub-interface that receives each packet.

`analysis/incoming_fields.py` only covers handlers reachable from the P2P
dispatchers.  The lobby chain is different (chapter 7):

    CInterfaceLayer::sub_5E77E0                        per-frame pump
        sub_5ECE70(this, id, buf, len)                  layer 1 (shared ids)
        vfn+172 -> sub_6F4690(this, id, buf, len)       layer 2 (lobby ids)
            -> sub_XXXXXX(this, buf, len)               per-id handler

★ The per-id handlers do NOT parse the payload themselves.  They look up a UI
  sub-interface and forward the whole buffer:

      v4 = (*(this[36]->vfn[44]))(this[36])     // the interface manager
      v5 = (*(v4->vfn[44]))(v4, 28)             // sub-interface #28
      if (sub_5F7F20(v5) == 1)                  // is it alive?
          (*(v5->vfn[160]))(v5, 1, buf, len);   // forward the packet

  So the payload layout belongs to the *sub-interface*, not to the lobby.

This script records, for every id in sub_6F4690:
    analysis/lobby_packets.json
        { "3002": {"handler": "sub_709E00", "targets": [28, 23], "forwards": True},
          ... }

`targets` are the sub-interface numbers passed to slot 44; the actual field
layout has to be read out of those interfaces separately.

Run:  python3 analysis/lobby_incoming.py
"""
import json
import re

SRC = 'FreeStyleU_DEVM.exe.c'

# (*(...))(x, 28)  -> capture 28
SLOT44_RE = re.compile(r'\*\s*\(\s*\w+\s*\*\s*\+\s*44\s*\)\s*\)\s*\([^,]+,\s*(\d+)\s*\)')
FORWARD_RE = re.compile(r'\+\s*160\s*\)\s*\)\s*\(')
MEMCPY_RE = re.compile(r'memcpy\s*\(')


def body_of(src, name):
    m = re.search(r'\n[\w \*]+(?:__thiscall|__stdcall|__cdecl)\s+'
                  r'(?:[A-Za-z_]\w*::)?' + re.escape(name)
                  + r'\s*\([^;]*?\)\s*\{', src)
    if not m:
        return None
    start = m.end() - 1
    depth = 0
    i = start
    while i < len(src):
        if src[i] == '{':
            depth += 1
        elif src[i] == '}':
            depth -= 1
            if depth == 0:
                return src[m.start():i + 1]
        i += 1
    return None


def dispatcher_map(src):
    """{id: handler} for every case in sub_6F4690 (all nesting levels)."""
    b = body_of(src, 'sub_6F4690')
    if b is None:
        raise SystemExit('sub_6F4690 not found')
    # Walk the braces so nested switches are attributed to the innermost case.
    out = {}
    stack = []
    depth = 0
    for m in re.finditer(r'case\s+(0x[0-9A-Fa-f]+|\d+)u?\s*:|'
                         r'\b(sub_[0-9A-F]{6})\s*\(|'
                         r'[{}]', b):
        tok = m.group(0)
        if tok == '{':
            depth += 1
        elif tok == '}':
            depth = max(0, depth - 1)
            while stack and stack[-1][0] > depth:
                stack.pop()
        elif tok.startswith('case'):
            stack.append((depth, int(m.group(1), 0)))
        else:
            if stack:
                cur = stack[-1][1]
                if cur not in out:
                    out[cur] = m.group(2)
    return out


def analyse(src, handler):
    b = body_of(src, handler)
    if b is None:
        return None
    targets = sorted({int(x) for x in SLOT44_RE.findall(b)})
    return {
        'handler': handler,
        'targets': targets,
        'forwards': bool(FORWARD_RE.search(b)),
        'copies': bool(MEMCPY_RE.search(b)),
        'lines': b.count('\n'),
    }


def main():
    src = open(SRC, encoding='utf-8', errors='replace').read()
    dm = dispatcher_map(src)
    print('sub_6F4690 cases: %d' % len(dm))

    out = {}
    plain = []
    forward = []
    for pid in sorted(dm):
        info = analyse(src, dm[pid])
        if info is None:
            continue
        out[str(pid)] = info
        (forward if info['forwards'] else plain).append(pid)

    print('handlers analysed: %d' % len(out))
    print('\nforward the payload to a sub-interface (%d):' % len(forward))
    for pid in forward:
        i = out[str(pid)]
        print('  %-6d %-12s targets=%-14s copies=%s'
              % (pid, i['handler'], i['targets'] or '-', i['copies']))
    print('\nno forward (%d): %s' % (len(plain), plain))

    with open('analysis/lobby_packets.json', 'w') as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
    print('\nwrote analysis/lobby_packets.json')


if __name__ == '__main__':
    main()
