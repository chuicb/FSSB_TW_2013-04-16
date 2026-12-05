#!/usr/bin/env python3
import re, json
data=open("FreeStyleU_DEVM.exe.c",errors="replace").read()
bounds=[(m.start(), m.group(1)) for m in re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
bounds.append((len(data),None))
bodies={}
for i in range(len(bounds)-1):
    bodies[bounds[i][1]]=data[bounds[i][0]:bounds[i+1][0]]
disp=json.load(open("tools/dispatchers2.json"))
R={"sub_C6F0E0":("u8",1),"sub_C6F140":("u16",2),"sub_C6F1A0":("u32",4),
"sub_C6F200":("u32",4),"sub_C6F260":("f32",4),"sub_C6F2C0":("f32",4),
"sub_C6F320":("u8",1),"sub_C6F080":("blob",0)}
CALL=re.compile(r"\b(sub_C6F[0-9A-F]{3})\s*\(")
def split_args(s):
    out=[];d=0;cur=""
    for ch in s:
        if ch in "([{": d+=1
        if ch in ")]}": d-=1
        if ch=="," and d==0: out.append(cur.strip()); cur=""
        else: cur+=ch
    if cur.strip(): out.append(cur.strip())
    return out
def reads(body):
    r=[]
    for m in CALL.finditer(body):
        f=m.group(1)
        if f not in R: continue
        i=m.end(); d=1; j=i
        while j<len(body) and d:
            if body[j]=="(": d+=1
            elif body[j]==")": d-=1
            j+=1
        a=split_args(body[i:j-1])
        r.append({"t":R[f][0],"sz":R[f][1],"var":a[1] if len(a)>1 else ""})
    return r
def strs(body):
    return [m.group(1) or m.group(2) for m in re.finditer(r'"([^"\n]{6,})"', body)]
out={}
for op,h in disp["00A60CD0"]["map"].items():
    m=re.search(r"sub_([0-9A-F]{6})", h)
    ent={"handler":h}
    if m:
        a="00"+m.group(1) if len(m.group(1))==6 else m.group(1)
        a=m.group(1).zfill(8)
        if a in bodies:
            ent["reads"]=reads(bodies[a])[:40]
            ent["strs"]=strs(bodies[a])[:8]
            ent["addr"]=a
    out[op]=ent
json.dump(out, open("tools/recv2.json","w"), indent=1)
print(len(out),"ops mapped")
cnt=sum(1 for k,v in out.items() if v.get("reads"))
print("with reads:",cnt)
for op in sorted(out, key=lambda x:int(x))[:6]:
    print(op, out[op])
