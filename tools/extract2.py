#!/usr/bin/env python3
"""Linear scan: attribute every packet ctor to enclosing function; record write sequence."""
import re, json
SRC="FreeStyleU_DEVM.exe.c"
data=open(SRC,errors="replace").read()

# index function boundaries
bounds=[]
for m in re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M):
    bounds.append((m.start(), m.group(1)))
bounds.append((len(data), None))

W={"sub_C6F680":(1,"u8"),"sub_C6F8C0":(1,"u8"),"sub_C6F640":(1,"u8*"),
"sub_C6F6C0":(4,"u32"),"sub_C6F700":(4,"u32"),"sub_C6F740":(4,"u32"),"sub_C6F780":(4,"u32"),
"sub_C6F7C0":(4,"u32"),"sub_C6F800":(4,"u32"),"sub_C6F840":(4,"f32*"),"sub_C6F880":(4,"f32"),
"sub_C6F5C0":(2,"u16"),"sub_C6F600":(2,"u16"),"sub_C6F580":(2,"u16*")}
R={"sub_C6F0E0":(1,"u8"),"sub_C6F140":(2,"u16"),"sub_C6F1A0":(4,"u32"),
"sub_C6F200":(4,"u32"),"sub_C6F260":(4,"f32"),"sub_C6F2C0":(4,"f32"),"sub_C6F320":(1,"u8"),
"sub_C6F080":(0,"blob")}

def fbody(a,b):
    return data[a:b]

def sig(body):
    out=[]
    for ln in body.split("\n"):
        if ln.startswith("// ["): out.append(ln.strip())
        elif ln.strip().startswith("//"): continue
        else: break
    return out

res=[]
for i in range(len(bounds)-1):
    body=fbody(bounds[i][0], bounds[i+1][0])
    if "CPacketComposer::possible_ctor_or_dtor_0(" not in body and "CPacketDecomposer::possible_ctor_or_dtor_1(" not in body:
        continue
    # name
    inline=[l for l in body.split("\n") if not l.strip().startswith("//") and ("(" in l)][:1]
    res.append({"addr":bounds[i][1],"name":inline[0].strip()[:160],"comments":sig(body),"body":body})

out=[]
for r in res:
    body=r["body"]
    # find each composer construction, take until next ctor or end
    idxs=[(m.start(), m.group(1)) for m in re.finditer(r"CPacketComposer::possible_ctor_or_dtor_0\(\s*([A-Za-z_0-9\[\]]+)\s*,\s*(\d+)\s*\)", body)]
    cands=[(m.start(), int(m.group(1))) for m in re.finditer(r"CPacketComposer::possible_ctor_or_dtor_0\(\s*[A-Za-z_0-9\[\]]+\s*,\s*(\d+)\s*\)", body)]
    for j,(pos,op) in enumerate(cands):
        end = cands[j+1][0] if j+1<len(cands) else len(body)
        seg = body[pos:end]
        seq=[]
        for w in re.finditer(r"\b(sub_C6F[0-9A-F]{3})\(\s*(?:\(int\)|\(char\)|\(_DWORD\))?\s*([^,)]+)", seg):
            f=w.group(1)
            if f in W: seq.append({"w":f,"sz":W[f][0],"t":W[f][1],"arg":w.group(2).strip()})
        out.append({"func":r["addr"],"fname":r["name"],"op":op,"seq":seq,"comments":r["comments"],"seg":seg})

json.dump(out, open("tools/send.json","w"), indent=1)
print("sites",len(out))
from collections import Counter
c=Counter(o["op"] for o in out)
print("distinct",len(c))
print(sorted(c.items()))
