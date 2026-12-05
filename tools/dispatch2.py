#!/usr/bin/env python3
"""Extract dispatcher opcode -> handler maps, handling both switch and if-compare trees."""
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

PAIR_CASE=re.compile(r"case\s+(\w+)\s*:\s*(?:\n\s*case\s+\w+\s*:\s*)*(.{0,200}?)(?=\n\s*(?:case|default|}))", re.S)
IFCMP=re.compile(r"if\s*\(\s*\(\s*(?:unsigned\s+)?__?int(?:16)?\s*\)\s*(\w+)\s*==\s*(\d+)\s*\)\s*\n\s*\{?\s*\n?\s*([^\n;]*;?)")
CMP2=re.compile(r"if\s*\(\s*(\w+)\s*==\s*(\d+)\s*\)\s*\n?\s*([^\n;]*;?)")

out={}
for i in range(len(bounds)-1):
    body=data[bounds[i][0]:bounds[i+1][0]]
    m={}
    for mm in re.finditer(r"case\s+(\w+)\s*:", body):
        try: k=int(mm.group(1),0)
        except: continue
        seg=body[mm.end():mm.end()+400]
        st=seg.strip().split("\n")
        st=[s.strip() for s in st if s.strip() and not s.strip().startswith("//")]
        # skip chained cases
        h=""
        for s in st:
            if s.startswith("case") or s.startswith("default"): break
            h=s; break
        m.setdefault(k,h[:160])
    for mm in IFCMP.finditer(body):
        k=int(mm.group(2)); m.setdefault(k, mm.group(3).strip()[:160])
    for mm in CMP2.finditer(body):
        k=int(mm.group(2)); m.setdefault(k, mm.group(3).strip()[:160])
    if len(m)>=8:
        out[bounds[i][1]]={"name":fnname(body),"map":m}
json.dump(out, open("tools/dispatchers2.json","w"), indent=1)
for a,v in sorted(out.items(), key=lambda kv:-len(kv[1]["map"]))[:20]:
    print(a, len(v["map"]), v["name"][:100])
