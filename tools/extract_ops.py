import re, json, bisect, sys
lines=open("FreeStyleU_DEVM.exe.c", errors='ignore').read().splitlines()
hdr=[]
for i,l in enumerate(lines):
    m=re.match(r'//----- \(([0-9A-F]{8})\)', l)
    if m: hdr.append((i,m.group(1)))
hidx=[h[0] for h in hdr]
def fnof(i):
    j=bisect.bisect_right(hidx,i)-1
    return hdr[j][0], hdr[j][1], (hdr[j+1][0] if j+1<len(hdr) else len(lines))

# 1. all send sites: sub_C6E600(op,len,buf) and sub_C6E8E0(op,len,buf)
sends=[]
for i,l in enumerate(lines):
    for fn in ('sub_C6E600','sub_C6E8E0'):
        for m in re.finditer(re.escape(fn)+r'\s*\(\s*(\d+)\s*,', l):
            fs,addr,fe=fnof(i)
            sends.append({'op':int(m.group(1)),'wrap':fn,'line':i+1,'func':addr,
                          'sig':lines[fs+1].strip()[:120]})
# 2. composer sites
comp=[]
for i,l in enumerate(lines):
    m=re.match(r'\s*CPacketComposer::possible_ctor_or_dtor_0\(\s*&?([A-Za-z_0-9]+)\s*,\s*([0-9A-Za-z_]+)\s*\)', l)
    if m:
        fs,addr,fe=fnof(i)
        op=m.group(2)
        if not op.isdigit():
            v=None
            for j in range(i-1,fs-1,-1):
                mm=re.search(r'\b'+re.escape(op)+r'\s*=\s*(\d+)\s*;',lines[j])
                if mm: v=int(mm.group(1)); break
            op=v
        comp.append({'op':op,'line':i+1,'func':addr,'var':m.group(1)})
# cross check
byfunc={}
for c in comp:
    byfunc.setdefault(c['func'],set()).add(c['op'])
ok=bad=unk=0; report=[]
for s in sends:
    s2=byfunc.get(s['func'])
    if not s2: unk+=1; s['verdict']='no-composer-in-func'
    elif s['op'] in s2: ok+=1; s['verdict']='match'
    else: bad+=1; s['verdict']='MISMATCH %s'%sorted(x for x in s2 if isinstance(x,int))
    report.append(s)
print(f"sends={len(sends)} composer={len(comp)} match={ok} mismatch={bad} nocomposer={unk}")
from collections import Counter
c=Counter(s['verdict'] for s in report)
for k,v in c.most_common(): print(' ',k,v)
json.dump({'sends':report,'composers':comp},open('tools/ops_raw.json','w'))
