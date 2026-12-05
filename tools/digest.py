import re, json
d=json.load(open('tools/pk.json'))
src=open('FreeStyleU_DEVM.exe.c',errors='replace').read()
# dispatcher map
disp={}
m=re.search(r"//----- \(00A4BE60\)", src)
seg=src[m.start(): src.find("//----- (", m.start()+10)]
for mm in re.finditer(r"case (\d+):\s*\n\s*sub_([0-9A-F]+)", seg):
    disp[int(mm.group(1))]=mm.group(2)
json.dump(disp, open('tools/recv_map.json','w'), indent=1)
print(len(disp),"recv handlers")

from collections import defaultdict
g=defaultdict(list)
for s in d['send']: g[s['op']].append(s)
out=[]
for op in sorted(g):
    out.append(f"\n=== OP {op}  ({len(g[op])} site(s))")
    for s in g[op]:
        cm=" | ".join(c.replace("// [PyClassInformer] ","") for c in s['cm'])[:150]
        out.append(f"  @{s['f']} {s['name'][:130]}")
        if cm: out.append(f"      // {cm}")
        tot=0
        for f in s['seq']:
            out.append(f"      +{tot:<4} {f['t']:<5} {f['val']}")
            tot+=f['sz']
        out.append(f"      => payload {tot} bytes (hdr 5 => total {tot+5})")
open('tools/send_digest.txt','w').write("\n".join(out))
print("\n".join(out)[:1500])
