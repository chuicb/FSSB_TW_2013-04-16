import re, json, bisect
lines=open("FreeStyleU_DEVM.exe.c", errors='ignore').read().splitlines()
hdr=[]
for i,l in enumerate(lines):
    m=re.match(r'//----- \(([0-9A-F]{8})\)', l)
    if m: hdr.append((i,m.group(1)))
hidx=[h[0] for h in hdr]
def fnof(i):
    j=bisect.bisect_right(hidx,i)-1
    return hdr[j][0], hdr[j][1], (hdr[j+1][0] if j+1<len(hidx) else len(lines))
decl=re.compile(r'^\s*(?:unsigned )?(char|int|__int8|__int16|__int32|__int64|float|double|_BYTE|_WORD|_DWORD|_QWORD|bool|short|long)\s+(\*{0,2})([A-Za-z_0-9]+)(?:\[\s*(\d+)\s*\])?;\s*//\s*\[esp\+?(-?[0-9A-F]+)h\]\s*\[ebp-?([0-9A-F]+)h\]')
SZ={'char':1,'_BYTE':1,'__int8':1,'bool':1,'_WORD':2,'__int16':2,'short':2,'int':4,'_DWORD':4,'__int32':4,'long':4,'float':4,'double':8,'__int64':8,'_QWORD':8}
out=[]
for i,l in enumerate(lines):
    m=re.match(r'\s*(\w+)\s*=\s*sub_C6E(?:600|8E0)\(\s*(\d+)\s*,\s*(.*)\)\s*;', l)
    if not m: continue
    fs,addr,fe=fnof(i)
    op=int(m.group(2)); sizeexpr=m.group(3)
    vars={}
    for j in range(fs, min(fe, fs+500)):
        d=decl.match(lines[j])
        if d:
            ty,star,name,arr,es,eoff=d.groups()
            base=SZ.get(ty,4); n=int(arr) if arr else 1
            sz = 4 if star else base*n
            vars[name]=(int(eoff,16), sz, ty+('*' if star else '')+(f'[{n}]' if arr else ''))
    refs=[r for r in re.findall(r'&([A-Za-z_0-9]+)', sizeexpr) if r in vars]
    if len(refs)<1:
        out.append({'op':op,'func':addr,'line':i+1,'size':sizeexpr,'fields':[]}); continue
    hi=max(vars[r][0] for r in refs)   # buffer start (lowest address)
    lo=min(vars[r][0] for r in refs)   # end marker
    if lo==hi: lo=0
    flds=[]
    for name,(o,sz,ty) in vars.items():
        if lo< o <=hi:
            flds.append(((hi-o),sz,ty,name))
    flds.sort()
    out.append({'op':op,'func':addr,'line':i+1,'size':sizeexpr,'fields':flds})
json.dump(out,open('tools/rawsend.json','w'),indent=0)
print("sites",len(out))
from collections import Counter,defaultdict
byop=defaultdict(list)
for r in out: byop[r['op']].append(r)
print("ops",len(byop))
# write readable summary
with open('tools/send_schema.txt','w') as f:
    for op in sorted(byop):
        f.write(f"\n=== OP {op} ({len(byop[op])} sites) ===\n")
        for r in byop[op]:
            tot=sum(x[1] for x in r['fields'])
            f.write(f"  @{r['func']} L{r['line']} sizeexpr={r['size']}  fieldsTotal={tot}\n")
            for off,sz,ty,name in r['fields']:
                f.write(f"      +{off:<4} {ty:<12} {name}\n")
print(open('tools/send_schema.txt').read()[:3000])
