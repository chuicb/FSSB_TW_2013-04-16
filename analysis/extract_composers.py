# -*- coding: utf-8 -*-
"""Statically extract, for every CPacketComposer-based outgoing packet builder,
the packet id and the ordered list of payload fields (type + source expression).

Field writers (from the CTCPPacketComposer vtable/section):
   sub_C6F680(u8)  sub_C6F580/5C0/600(u16)  sub_C6F6C0/740/780/7C0/800(u32)
   sub_C6F880(float)  sub_C6F530(bytes, len)  sub_C6F950 -> remaining
"""
import re, json, sys

SRC = 'FreeStyleU_DEVM.exe.c'
src = open(SRC, encoding='utf-8', errors='replace').read()
lines = src.split('\n')

# index of function starts  "//----- (00XXXXXX) ---"
starts = []
pat_fn = re.compile(r'^//----- \(([0-9A-F]{8})\) ')
for i, ln in enumerate(lines):
    m = pat_fn.match(ln)
    if m: starts.append((int(m.group(1),16), i))
starts.sort()
start_idx = {a:i for i,(a,_) in enumerate(starts)}

def body_of(addr):
    if addr not in start_idx: return None
    i = start_idx[addr]
    a0, l0 = starts[i]
    l1 = starts[i+1][1] if i+1 < len(starts) else len(lines)
    return '\n'.join(lines[l0:l1])

# find functions that create a composer with an explicit id:
#   CPacketComposer::possible_ctor_or_dtor_0(v, 1003);
ctor = re.compile(r'CPacketComposer::possible_ctor_or_dtor_0\(\s*([A-Za-z_0-9]+)\s*,\s*(\d+)\s*\)')

WRITERS = {
 'sub_C6F680':'u8', 'sub_C6F580':'u16', 'sub_C6F5C0':'u16', 'sub_C6F600':'u16',
 'sub_C6F6C0':'u32', 'sub_C6F740':'u32', 'sub_C6F7C0':'u32', 'sub_C6F800':'u32',
 'sub_C6F780':'u32', 'sub_C6F880':'float', 'sub_C6F530':'bytes',
}
out = []
for addr, li in starts:
    b = body_of(addr)
    if not b: continue
    ms = ctor.findall(b)
    if not ms: continue
    ids = sorted({int(x[1]) for x in ms})
    # collect write calls in source order, with the expression for the value
    fields = []
    for m in re.finditer(r'(sub_C6F[0-9A-F]{3})\(', b):
        fn = m.group(1)
        if fn not in WRITERS: continue
        # grab the arg text
        i = m.end(); depth = 1; j = i
        while j < len(b) and depth:
            if b[j] == '(': depth += 1
            elif b[j] == ')': depth -= 1
            j += 1
        args = b[i:j-1]
        # value = last argument
        parts = [p.strip() for p in args.split(',')]
        val = parts[-1] if parts else ''
        if WRITERS[fn] == 'bytes' and len(parts) >= 2:
            val = 'bytes:' + parts[1] + ' len=' + parts[0]
        fields.append([WRITERS[fn], val[:160]])
    out.append(dict(addr='%08X' % addr, ids=ids, nfields=len(fields), fields=fields))
out.sort(key=lambda d: (min(d['ids']) if d['ids'] else 0, d['addr']))
json.dump(out, open('analysis/composer_schemas.json','w'), indent=1)
print('composers with explicit id:', len(out))
byid = {}
for d in out:
    for i in d['ids']: byid.setdefault(i, []).append(d['addr'])
print('distinct packet ids:', len(byid))
print('ids:', ', '.join(str(k) for k in sorted(byid)))
# show a couple of examples
for d in out[:3]:
    print('\n%s ids=%s' % (d['addr'], d['ids']))
    for f in d['fields'][:12]: print('   ', f[0], f[1])
