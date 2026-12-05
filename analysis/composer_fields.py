# -*- coding: utf-8 -*-
"""Precise per-composer payload schema extraction (writer width table + ordered fields).

Writer widths, read off the actual machine code of each function:
   sub_C6F530(composer, src, size) -> bytes (variable)
   sub_C6F640/680/8C0(composer, val) -> u8
   sub_C6F580/5C0/600(composer, val) -> u16   (C6F580 takes a pointer)
   sub_C6F6C0/700/740/780/7C0/800(composer, val) -> u32
   sub_C6F840/880(composer, val) -> f32
"""
import re, json

WIDTH = {
    'sub_C6F530': 'bytes',
    'sub_C6F640': 'u8', 'sub_C6F680': 'u8', 'sub_C6F8C0': 'u8',
    'sub_C6F580': 'u16', 'sub_C6F5C0': 'u16', 'sub_C6F600': 'u16',
    'sub_C6F6C0': 'u32', 'sub_C6F700': 'u32', 'sub_C6F740': 'u32',
    'sub_C6F780': 'u32', 'sub_C6F7C0': 'u32', 'sub_C6F800': 'u32',
    'sub_C6F840': 'f32', 'sub_C6F880': 'f32',
}
SIZE = {'u8': 1, 'u16': 2, 'u32': 4, 'f32': 4}

src = open('FreeStyleU_DEVM.exe.c', encoding='utf-8', errors='replace').read()
lines = src.split('\n')

# ---- function boundaries -------------------------------------------------
starts = []
for i, ln in enumerate(lines):
    m = re.match(r'^//----- \(([0-9A-F]{8})\) ', ln)
    if m: starts.append((int(m.group(1), 16), i))
starts.sort()

def body(addr):
    for i, (a, li) in enumerate(starts):
        if a == addr:
            end = starts[i+1][1] if i+1 < len(starts) else len(lines)
            return lines[li:end]
    return None

def split_args(s):
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch == '(': depth += 1
        elif ch == ')': depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur.strip()); cur = ''
        else:
            cur += ch
    if cur.strip(): out.append(cur.strip())
    return out

def call_args(text, pos):
    """pos points just after the '(' of a call; return the argument list"""
    depth, i = 1, pos
    while i < len(text) and depth:
        if text[i] == '(': depth += 1
        elif text[i] == ')': depth -= 1
        i += 1
    return split_args(text[pos:i-1])

ctor_re = re.compile(r'CPacketComposer::possible_ctor_or_dtor_0\(\s*([A-Za-z_\d]+)\s*,\s*(\d+)\s*\)')

schemas = []
for addr, _ in starts:
    b = body(addr)
    if not b: continue
    text = '\n'.join(b)
    m = ctor_re.search(text)
    if not m: continue
    holder, pid = m.group(1), int(m.group(2))
    # A composer is a *sender* only if the function hands the buffer to the
    # send path.  There are exactly two such functions, found by looking for
    # every call that takes the composer as its second argument:
    #     sub_A1A8D0(this, composer, 1)   107 sites
    #     sub_A57890(this, composer, 1)    32 sites
    # 107 + 32 = 139 = the number of senders, which is the check that the set
    # is complete.  Testing only for sub_A1A8D0 classified 30 senders as
    # readers and dropped the sender count to 109.
    SEND_FNS = ('sub_A1A8D0(', 'sub_A57890(')
    is_reader = not any(f in text for f in SEND_FNS)
    # ordered writer calls on the composer object.
    # NOTE: IDA often emits the same field TWICE (once in an `if (dword_11B6A68!=0)`
    # branch with a converted value, once in the else branch).  We split the body
    # into segments per top-level branch and keep the FIRST segment that has fields.
    def seg_fields(seg):
        out = []
        for wm in re.finditer(r'\b(' + '|'.join(WIDTH) + r')\s*\(', seg):
            fn = wm.group(1)
            args = call_args(seg, wm.end())
            if len(args) < 2: continue
            a0 = args[0].replace(' ', '').replace('(int)', '')
            a0 = re.sub(r'^\([A-Za-z_ *]+\)', '', a0)
            if a0 != holder: continue
            if fn == 'sub_C6F530':
                out.append(dict(t='bytes', expr=(args[1] + ' len=' + args[2])[:120], size=None))
            else:
                out.append(dict(t=WIDTH[fn], expr=args[1][:120], size=SIZE[WIDTH[fn]]))
        return out
    # split into the two variants around the `else` that follows `if (dword_11B6A68 != 0)`
    variants = [text]
    i = text.find('dword_11B6A68 != 0')
    if i >= 0:
        # find the matching 'else' at brace depth 0 relative to the if
        j = text.find('{', i); depth = 0; k = j
        while k < len(text):
            if text[k] == '{': depth += 1
            elif text[k] == '}':
                depth -= 1
                if depth == 0: break
            k += 1
        else_pos = text.find('else', k)
        variants = [text[:else_pos], text[else_pos:]] if else_pos > 0 else [text]
    # Both branches matter.  A composer that writes
    #     u8 u16 u16 u16   when dword_11B6A68 != 0   (7 bytes)
    #     u8 f32 f32 f32   otherwise                 (13 bytes)
    # sends two different payload layouts under one packet id, and a server
    # that only knows the first one mis-parses every packet from a client in
    # the other mode.  The old code kept `variants[0]` and dropped the rest.
    branch_fields = []
    for idx, v in enumerate(variants):
        # an empty field list is a real outcome - some composers write nothing
        # the extractor can see - and dropping those entries loses ids.  The
        # first version of this patch did exactly that and 139 senders became
        # 82.
        f = seg_fields(v) or []
        nm = ('if(dword_11B6A68!=0)' if idx == 0 else 'else') \
            if len(variants) > 1 else 'only'
        fixed = (None if (not f or any(x['t'] == 'bytes' for x in f))
                 else sum(x['size'] for x in f))
        branch_fields.append(dict(variant=nm, nfields=len(f), fixed_size=fixed,
                                  fields=f))
    fields = branch_fields[0]['fields']
    variant_name = branch_fields[0]['variant']
    fixed = branch_fields[0]['fixed_size']
    # signature line
    sig = ''
    for ln in b:
        t = ln.strip()
        if t and not t.startswith('//'):
            sig = t
            break
    sizes = sorted({x['fixed_size'] for x in branch_fields
                    if x['fixed_size'] is not None})
    schemas.append(dict(addr='%08X' % addr, id=pid, is_reader=is_reader,
                        sig=sig[:200], variant=variant_name,
                        nfields=len(fields), fixed_size=fixed, fields=fields,
                        variants=branch_fields,
                        variant_sizes=sizes,
                        size_depends_on_branch=len(sizes) > 1))

schemas.sort(key=lambda d: (d['id'], d['addr']))
json.dump(schemas, open('analysis/composer_schemas.json', 'w'), indent=1)

print('composers:', len(schemas))
print('distinct ids:', len({s["id"] for s in schemas}))
nof = sum(1 for s in schemas if s['nfields'] == 0)
print('composers with 0 detected fields (different arg shape):', nof)
print()
for s in schemas[:6]:
    print('%s  id=%-5d fixed=%-4s  %s' % (s['addr'], s['id'], s['fixed_size'], s['sig'][:80]))
    for f in s['fields']: print('     %-5s %s' % (f['t'], f['expr']))
