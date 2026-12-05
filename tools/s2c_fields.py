import re, json
data=open("FreeStyleU_DEVM.exe.c",errors="replace").read()
bounds=[(m.start(), m.group(1)) for m in re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
bounds.append((len(data),None))
bodies={}
for i in range(len(bounds)-1): bodies[bounds[i][1]]=data[bounds[i][0]:bounds[i+1][0]]
d=json.load(open('tools/dispatchers2.json'))['00A60CD0']['map']
R={"sub_C6F0E0":("u8",1),"sub_C6F140":("u16",2),"sub_C6F1A0":("u32",4),
"sub_C6F200":("u32",4),"sub_C6F260":("f32",4),"sub_C6F2C0":("f32",4),
"sub_C6F320":("u8",1),"sub_C6F080":("blob",0)}
out={}
for op,h in d.items():
    m=re.search(r'\b(?:sub|unknown_libname)_([0-9A-Fa-f]+)', h)
    if not m: out[op]={"h":h[:60]}; continue
    a=m.group(1).zfill(8)
    b=bodies.get(a,"")
    seq=[]
    # simple sequential scan of reads in order of appearance
    for mm in re.finditer(r"\b(sub_C6F[0-9A-F]{3})\(\s*[^,]+,\s*([^,)]+)", b):
        f=mm.group(1)
        if f in R: seq.append({"t":R[f][0],"sz":R[f][1],"v":mm.group(2).strip()})
    out[op]={"addr":a,"h":h[:60],"seq":seq[:30],
             "strs":[x.group(1) for x in re.finditer(r'"([^"\n]{5,90})"', b)][:5]}
json.dump(out, open("tools/s2c_fields.json","w"), indent=1)
for op in sorted(out,key=lambda x:int(x)):
    e=out[op]
    if 1000<=int(op)<=1047:
        print(op, e.get('addr'), [ (s['t'],s['v']) for s in e.get('seq',[])][:12])
