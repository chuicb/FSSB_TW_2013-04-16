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

W={'sub_C6F530':'bytes','sub_C6F580':'u16','sub_C6F5C0':'i16','sub_C6F600':'i16',
'sub_C6F640':'i8','sub_C6F680':'i8','sub_C6F8C0':'i8',
'sub_C6F6C0':'u32','sub_C6F700':'u32','sub_C6F740':'i32','sub_C6F780':'i32',
'sub_C6F7C0':'u32','sub_C6F800':'i32','sub_C6F840':'f32','sub_C6F880':'f32'}
R={'sub_C6F0E0':'u8','sub_C6F320':'u8','sub_C6F140':'u16','sub_C6F1A0':'u32',
'sub_C6F200':'u32','sub_C6F260':'u32','sub_C6F2C0':'u32','sub_C6F080':'bytes'}
out=[]
for i,l in enumerate(lines):
    m=re.match(r'\s*CPacketComposer::possible_ctor_or_dtor_0\(\s*&?([A-Za-z_0-9]+)\s*,\s*([0-9A-Za-z_]+)\s*\)', l)
    if not m: continue
    var,pid=m.group(1),m.group(2)
    fs,addr,fe=fnof(i)
    if not pid.isdigit():
        v=None
        for j in range(i-1,fs-1,-1):
            mm=re.search(r'\b'+re.escape(pid)+r'\s*=\s*(\d+)\s*;',lines[j])
            if mm: v=int(mm.group(1)); break
        pid=str(v) if v is not None else pid
    seq=[]  # ordered ops
    for j in range(i+1, min(fe,i+400)):
        st=lines[j].strip()
        if re.search(r'possible_ctor_or_dtor_2\(\s*&?'+re.escape(var)+r'\s*\)',st): break
        mw=re.match(r'(?:.*=\s*)?('+'|'.join(W)+r')\(\s*\(?[A-Za-z_ ]*\)?\s*&?'+re.escape(var)+r'\s*,\s*(.*?)\)\s*;',st)
        if mw:
            seq.append({'k':'W','t':W[mw.group(1)],'a':mw.group(2)[:70],'line':j+1,'ind':len(lines[j])-len(lines[j].lstrip())})
            continue
        mr=re.match(r'(?:.*=\s*)?('+'|'.join(R)+r')\(\s*(?:\([^)]*\)\s*)?([A-Za-z_0-9]+)\s*,\s*&?([A-Za-z_0-9\[\]+* ]*)\s*,?',st)
        if mr and ('a2' in st or 'a1' in st):
            seq.append({'k':'R','t':R[mr.group(1)],'a':mr.group(2),'line':j+1})
            continue
        if re.match(r'(if|for|while|else|switch|case|do\b)',st):
            seq.append({'k':'C','a':st[:90],'line':j+1,'ind':len(lines[j])-len(lines[j].lstrip())})
    out.append({'op':pid,'func':addr,'line':i+1,'sig':lines[fs+1].strip()[:130],'seq':seq,
                'caller':lines[fs+2].strip()[:160] if fs+2<len(lines) else ''})
json.dump(out,open('tools/composer_seq.json','w'))
print("sites",len(out))

def render(o):
    s=f"op **{o['op']}** @0x{o['func']} (L{o['line']}) `{o['sig']}`\n"
    n=0
    for q in o['seq']:
        if q['k']=='W':
            n+=1; s+=f"  {n}. `{q['t']}` ← `{q['a']}`\n"
        elif q['k']=='R':
            s+=f"  (in `{q['t']}` → `{q['a']}`)\n"
        else:
            s+=f"  - {q['a']}\n"
    return s
# group
import collections
g=collections.defaultdict(list)
for o in out: g[o['op']].append(o)
with open('tools/composer_seq.txt','w') as f:
    for op in sorted((k for k in g if k.isdigit()), key=int):
        for o in g[op]:
            f.write(render(o)+"\n")
print(open('tools/composer_seq.txt').read()[:2500])
