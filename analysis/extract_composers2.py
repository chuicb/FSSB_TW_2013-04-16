# -*- coding: utf-8 -*-
"""For each of the 145 composers: id, declared signature, ordered fields, and every
call site (caller address + surrounding context) so we know which command emits it."""
import re, json
src = open('FreeStyleU_DEVM.exe.c', encoding='utf-8', errors='replace').read()
lines = src.split('\n')
pat_fn = re.compile(r'^//----- \(([0-9A-F]{8})\) ')
starts=[]
for i,ln in enumerate(lines):
    m=pat_fn.match(ln)
    if m: starts.append((int(m.group(1),16), i))
starts.sort()
idx={a:i for i,(a,_) in enumerate(starts)}
def body(addr):
    i=idx[addr]; a0,l0=starts[i]
    l1=starts[i+1][1] if i+1<len(starts) else len(lines)
    return '\n'.join(lines[l0:l1])
# also index by name for lowercase hex lookups
name2addr={}
for a,_ in starts: name2addr['sub_%08X'%a]=a

composers=json.load(open('analysis/composer_schemas.json'))
byaddr={c['addr']:c for c in composers}
# call sites: find "sub_XXXXXXXX(" in the whole file, count per composer
cs_cache={}
for c in composers:
    nm='sub_'+c['addr']
    sites=[]
    for m in re.finditer(r'\b'+nm+r'\s*\(', src):
        # which function are we inside? find last preceeding "//----- (ADDR)"
        pos=m.start()
        ln = src.count('\n', 0, pos)
        lo,hi=0,len(starts)-1; best=0
        while lo<=hi:
            mid=(lo+hi)//2
            if starts[mid][1] <= ln: best=mid; lo=mid+1
            else: hi=mid-1
        sites.append('%08X'%starts[best][0])
    c['callers']=sites
    # signature: take the declaration line
    decl=re.search(r'^(?:[A-Za-z_][\w \*:&]*?)\b'+nm+r'\s*\(([^;{)]*)\)', src, re.M)
    c['sig']=decl.group(1).strip() if decl else ''
json.dump(composers, open('analysis/composer_schemas.json','w'), indent=1)
withcalls=sum(1 for c in composers if c['callers'])
print('composers:',len(composers),' with >=1 caller:',withcalls)
for c in composers:
    if c['ids'] and c['ids'][0] in (1000,1001,1003,1004,1230,1300,5011,6500,6600,20005):
        print('%s id=%s callers=%s' % (c['addr'], c['ids'], c['callers'][:4]))
