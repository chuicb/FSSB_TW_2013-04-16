# -*- coding: utf-8 -*-
"""Extract the S->C (incoming) field layout of each packet handler.

Client-side incoming handlers are plain `__stdcall` functions called from a
dispatcher case as:

    sub_A1B370(a3, &this->field_a, &this->field_b, &this->field_c, ...)
       ^^        ^^^^^^^^^^^^^ output destinations (NOT packet fields)
       the raw packet buffer (the "decomposer"), i.e. the CPacketComposer
       that sub_C6EF10 validated.

Inside the handler the packet fields are popped in order with:
    sub_C6F080(a1, buf)   int8/raw bytes   (rare)
    sub_C6F0E0(a1, &u8)   u8
    sub_C6F140(a1, &u16)  u16
    sub_C6F1A0(a1, &u32)  u32
    sub_C6F260(a1, &u32)  u32 (alias)
    sub_C6F2C0(a1, &f32)  f32     <-- coordinate, when dword_11B6A68 == 0
    and the matching compressed variant when dword_11B6A68 != 0:
    sub_C6F2C0 -> read u16 then sub_A424B0(u16) decompresses to float

So the read order == the wire order.  We just walk the function body and
record each reader call in source order, keeping both if/else branches
labelled so the two wire variants can be reconstructed.
"""
import json
import re
import sys

SRC = 'FreeStyleU_DEVM.exe.c'

READERS = {
    'sub_C6F080': ('bytes', 0),   # memcpy(dst, buf+cursor, Size); size is the
                                  # preceding field, so it is NOT a fixed width

    'sub_C6F0E0': ('u8', 1),
    'sub_C6F140': ('u16', 2),
    'sub_C6F1A0': ('u32', 4),
    'sub_C6F260': ('u32', 4),
    'sub_C6F2C0': ('f32', 4),     # or u16 when the compressed variant is taken
    'sub_C6F320': ('u8', 1),      # bounds-checked variant of sub_C6F0E0
}

READER_RE = re.compile(r'\b(' + '|'.join(READERS) + r')\s*\(')
# a function definition line, e.g.
#   char __stdcall sub_A1B370(_DWORD *a1, _DWORD *a2, ...)
DEF_RE = re.compile(r'^[\w \*]+(?:__thiscall|__stdcall|__cdecl)\s+(sub_[0-9A-F]{6})\s*\(', re.M)


def funcs(src):
    """Yield (name, body) for every function that mentions a reader."""
    starts = [(m.start(), m.group(1)) for m in DEF_RE.finditer(src)]
    starts.append((len(src), None))
    for i in range(len(starts) - 1):
        beg, name = starts[i]
        end = starts[i + 1][0]
        body = src[beg:end]
        if READER_RE.search(body):
            yield name, body


def _block(body, open_pos):
    """Return (start,end) of the { } block starting at or after open_pos."""
    k = body.find('{', open_pos)
    if k < 0:
        return None
    d = 0
    e = k
    while e < len(body):
        if body[e] == '{':
            d += 1
        elif body[e] == '}':
            d -= 1
            if d == 0:
                return (k, e)
        e += 1
    return None


def _reads(seg):
    return [(m.start(), m.group(1)) for m in READER_RE.finditer(seg)]


def extract(body):
    """Return the ordered field list, keeping the two coordinate variants apart.

    Every handler of this shape has exactly one `if ( dword_11B6A68 != 0 )`
    whose two arms read the same *logical* fields in the same order, differing
    only in the coordinate encodings (u16 compressed vs f32 raw).  So we take
    the `if` arm as the wire layout when the flag is set, the `else` arm when
    it is clear, and expose both.
    """
    m = re.search(r'if\s*\(\s*dword_11B6(?:A68|96C)\s*!=\s*0\s*\)', body)
    if not m:
        return dict(plain=[_field(n) for _, n in _reads(body)], compressed=None, variant=False)

    blk_if = _block(body, m.end())
    tail = body[blk_if[1] + 1:] if blk_if else ''
    em = re.search(r'^\s*else\b', tail, re.M)
    blk_else = None
    if em:
        blk_else = _block(tail, em.end())
    comp = [_field(n) for _, n in _reads(body[blk_if[0]:blk_if[1]])] if blk_if else []
    plain = [_field(n) for _, n in _reads(tail[blk_else[0]:blk_else[1]])] if blk_else else []
    return dict(plain=plain, compressed=comp, variant=True)


def _field(name):
    t, sz = READERS[name]
    return dict(t=t, size=sz, reader=name)


def main():
    src = open(SRC, encoding='utf-8', errors='replace').read()
    disps = json.load(open('analysis/dispatchers.json'))
    # map handler addr -> packet id(s) from every dispatcher
    h2id = {}
    for dn, d in disps.items():
        for c in d['cases']:
            if c['id'] == 0:          # switch default, not a packet
                continue
            for t in c['targets']:
                h2id.setdefault(t, set()).add((dn, c['id']))

    res = []
    seen = set()
    for name, body in funcs(src):
        if name not in h2id:
            continue
        if name in seen:
            continue
        seen.add(name)
        lay = extract(body)
        if not lay['plain'] and not lay['compressed']:
            continue
        sig = ''
        for ln in body.split('\n'):
            t = ln.strip()
            if t and not t.startswith('//'):
                sig = t
                break
        res.append(dict(
            handler=name,
            packets=sorted([dict(disp=d, id=i) for d, i in h2id[name]], key=lambda x: x['id']),
            sig=sig[:180],
            has_coord_variant=lay['variant'],
            fields_plain=lay['plain'],          # dword_11B6A68 == 0 : raw f32 coords
            fields_compressed=lay['compressed'],# dword_11B6A68 != 0 : u16 compressed coords
        ))

    res.sort(key=lambda r: r['packets'][0]['id'] if r['packets'] else 0)
    json.dump(res, open('analysis/incoming_packets.json', 'w'), indent=1)

    print('handlers with field reads :', len(res))
    tot = sum(len(r['fields_plain']) for r in res)
    print('total field reads (plain) :', tot)
    ids = {p['id'] for r in res for p in r['packets']}
    print('packet ids covered        :', len(ids))
    print('handlers with coord branch:', sum(1 for r in res if r['has_coord_variant']))
    print('handlers w/o coord branch :', sum(1 for r in res if not r['has_coord_variant']))

    print('\n--- samples ---')
    for r in res[:6]:
        fs = ', '.join(f['t'] for f in r['fields_plain'])
        print('  %s  ids=%-18s %s' % (r['handler'],
              ','.join(str(p['id']) for p in r['packets'])[:18], fs[:90]))


if __name__ == '__main__':
    main()
