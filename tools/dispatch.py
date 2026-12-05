#!/usr/bin/env python3
"""Extract every dispatcher-like function: switch on opcode -> handler."""
import re, json
SRC="FreeStyleU_DEVM.exe.c"
data=open(SRC,errors="replace").read()
bounds=[(m.start(), m.group(1)) for m in re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
bounds.append((len(data),None))

def fnname(body):
    for ln in body.split("\n"):
        if ln.strip().startswith("//"): continue
        if "(" in ln: return ln.strip()
    return "?"

def cases(body):
    out=[]
    lines=body.split("\n")
    cur=[]
    for l in lines:
        m=re.match(r"\s*case (\w+):", l)
        if m:
            cur.append(m.group(1)); continue
        if cur:
            if l.strip().startswith("break") or l.strip().startswith("return"):
                continue
            if l.strip() in ("","{","}"): continue
            # handler line
            h=l.strip()
            for c in cur:
                out.append((c,h))
            cur=[]
        if l.strip()=="default:": cur=[]
    return out

res={}
for i in range(len(bounds)-1):
    body=data[bounds[i][0]:bounds[i+1][0]]
    cs=cases(body)
    if len(cs)>=8:
        res[bounds[i][1]]={"name":fnname(body),"cases":cs}
json.dump(res, open("tools/dispatchers.json","w"), indent=1)
for a,v in sorted(res.items(), key=lambda kv:-len(kv[1]["cases"]))[:15]:
    print(a, len(v["cases"]), v["name"][:100])
