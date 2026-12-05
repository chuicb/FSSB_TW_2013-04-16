#!/usr/bin/env python3
"""Extract C2S packet field layouts around each sub_C6E600(op,size,buf) call."""
import re, json
data=open("FreeStyleU_DEVM.exe.c",errors="replace").read()
bounds=[(m.start(), m.group(1)) for m in re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
bounds.append((len(data),None))
W={"sub_C6F680":("u8",1),"sub_C6F8C0":("u8",1),"sub_C6F640":("u8",1),
"sub_C6F5C0":("u16",2),"sub_C6F600":("u16",2),"sub_C6F780":("u32",4),"sub_C6F800":("u32",4),
"sub_C6F740":("u32",4),"sub_C6F6C0":("u32",4),"sub_C6F700":("u32",4),"sub_C6F7C0":("u32",4),
"sub_C6F880":("f32",4),"sub_C6F840":("f32",4)}
out=[]
for i in range(len(bounds)-1):
    b=data[bounds[i][0]:bounds[i+1][0]]
    nm="?"
    for ln in b.split("\n"):
        if ln.strip().startswith("//"): continue
        if "(" in ln: nm=ln.strip(); break
    for m in re.finditer(r"sub_C6E600\(\s*(\d+)\s*,", b):
        op=int(m.group(1))
        # look backwards for field writes within this function (last 4000 chars)
        seg=b[max(0,m.start()-6000):m.start()]
        fields=[]
        for w in re.finditer(r"\b(sub_C6F[0-9A-F]{3})\(\s*(?:\(int\)|\(char\)|\(_DWORD\))?\s*([A-Za-z_0-9\[\]+*>. ]+?)\s*[,)]", seg):
            f=w.group(1)
            if f in W: fields.append((W[f][0],W[f][1],w.group(2).strip()))
        out.append({"op":op,"addr":bounds[i][1],"fn":nm[:120],
                    "fields":fields[-24:],
                    "strs":[x.group(1) for x in re.finditer(r'"([^"\n]{4,90})"', b)][:6]})
json.dump(out, open("tools/c2s.json","w"), indent=1)
print("sites", len(out))
from collections import Counter
print("ops", len(set(o['op'] for o in out)))
