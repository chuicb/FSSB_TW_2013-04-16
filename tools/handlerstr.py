import re, json
data=open("FreeStyleU_DEVM.exe.c",errors="replace").read()
bounds=[(m.start(), m.group(1)) for m in re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
bounds.append((len(data),None))
bodies={}
for i in range(len(bounds)-1):
    bodies[bounds[i][1]]=data[bounds[i][0]:bounds[i+1][0]]
disp=json.load(open("tools/dispatchers2.json"))

def strs(b, lim=14):
    out=[]
    for m in re.finditer(r'"([^"\n]{4,120})"', b):
        s=m.group(1)
        if s not in out: out.append(s)
        if len(out)>=lim: break
    return out

tables={}
for daddr in ["00A60CD0","00A4BE60","00A25300","00A65900","00A64710","00A65600"]:
    tbl={}
    src=disp.get(daddr)
    if not src: continue
    for op,h in src["map"].items():
        m=re.search(r"\b(sub|unknown_libname)_([0-9A-Fa-f]+)", h)
        ent={"h":h[:90]}
        if m and m.group(2) in bodies:
            ent["strs"]=strs(bodies[m.group(2)])
            ent["addr"]=m.group(2)
        tbl[op]=ent
    tables[daddr]={"name":src["name"],"ops":tbl}
json.dump(tables, open("tools/tables.json","w"), indent=1)
for a,v in tables.items():
    print(a, len(v["ops"]), v["name"][:80])
