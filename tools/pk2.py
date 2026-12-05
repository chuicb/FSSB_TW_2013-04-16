#!/usr/bin/env python3
import re, json
data=open("FreeStyleU_DEVM.exe.c",errors="replace").read()
bounds=[(m.start(), m.group(1)) for m in re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
bounds.append((len(data),None))
W={"sub_C6F680":("u8",1),"sub_C6F8C0":("u8",1),"sub_C6F640":("u8*",1),
"sub_C6F5C0":("u16",2),"sub_C6F600":("u16",2),"sub_C6F580":("u16*",2),
"sub_C6F780":("u32",4),"sub_C6F800":("u32",4),"sub_C6F740":("u32",4),"sub_C6F6C0":("u32",4),
"sub_C6F700":("u32",4),"sub_C6F7C0":("u32",4),"sub_C6F880":("f32",4),"sub_C6F840":("f32*",4),
"sub_C6F530":("blob",0)}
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
def calls(text):
    r=[]
    for m in CALL.finditer(text):
        f=m.group(1)
        if f not in W: continue
        i=m.end(); d=1; j=i
        while j<len(text) and d:
            if text[j]=="(": d+=1
            elif text[j]==")": d-=1
            j+=1
        r.append((m.start(), f, split_args(text[i:j-1])))
    return r
def fnname(b):
    for ln in b.split("\n"):
        if ln.strip().startswith("//"): continue
        if "(" in ln: return ln.strip()
    return "?"
def comments(b):
    return [l.strip() for l in b.split("\n")[:4] if l.startswith("// [")]
send=[]
for i in range(len(bounds)-1):
    body=data[bounds[i][0]:bounds[i+1][0]]
    c=[(m.start(), int(m.group(1))) for m in re.finditer(r"CPacketComposer::possible_ctor_or_dtor_0\(\s*[A-Za-z_0-9\[\]]+\s*,\s*(\d+)\s*\)", body)]
    if not c: continue
    for k,(pos,op) in enumerate(c):
        end=c[k+1][0] if k+1<len(c) else len(body)
        seg=body[pos:end]
        fields=[]
        for (p,f,args) in calls(seg):
            t,sz=W[f]
            a=args[1] if len(args)>1 else ""
            fields.append({"t":t,"sz":sz,"arg":a})
        send.append({"addr":bounds[i][1],"fn":fnname(body),"op":op,"fields":fields,"cm":comments(body)})
json.dump(send, open("tools/send2.json","w"))
print("send sites",len(send))
# aggregate ops
from collections import defaultdict, Counter
g=defaultdict(list)
for s in send: g[s["op"]].append(s)
print("ops",len(g))
lines=[]
for op in sorted(g):
    lines.append(f"### OP {op}")
    for s in g[op]:
        strs=[f for f in s["fields"] if f["arg"].startswith('"')]
        tot=sum(f["sz"] for f in s["fields"])
        lines.append(f"  {s['addr']} {s['fn'][:120]}")
        for f in s["fields"]: lines.append(f"     {f['t']:4} {f['arg']}")
        lines.append(f"     total {tot}")
open("tools/send2.txt","w").write("\n".join(lines))
