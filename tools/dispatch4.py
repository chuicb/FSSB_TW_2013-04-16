import re, json
lines=open("FreeStyleU_DEVM.exe.c", errors='ignore').read().splitlines()
def bounds(addr):
    for i,l in enumerate(lines):
        if l.startswith(f"//----- ({addr})"):
            j=i+1
            while j<len(lines) and not (lines[j].startswith('//----- (') and j>i+2): j+=1
            return i,j
def parse(addr):
    a,b=bounds(addr)
    depth=0; deltas=[]   # list of (var, base, depth)
    sw=[]; out=[]
    for k in range(a,b):
        l=lines[k]; st=l.strip()
        if not st or st.startswith('//'): continue
        opens=st.count('{'); closes=st.count('}')
        m=re.match(r'(\w+)\s*-=\s*(\d+);',st)
        if m: deltas.append([m.group(1), int(m.group(2)), depth]); 
        m2=re.match(r'(\w+)\s*\+=\s*(\d+);',st)
        if m2: deltas.append([m2.group(1), -int(m2.group(2)), depth])
        m3=re.match(r'(\w+)\s*=\s*a\d+\s*;',st)
        if m3: deltas=[d for d in deltas if d[0]!=m3.group(1)]
        m4=re.match(r'switch\s*\(\s*(?:\w+\)\s*\()?\s*(\w+)',st)
        if m4: sw.append([m4.group(1), depth]); 
        m5=re.match(r'case\s+(\d+)\s*:',st)
        if m5 and sw:
            var=sw[-1][0]
            base=0
            for v,bs,d in reversed(deltas):
                if v==var: base=bs; break
            n=int(m5.group(1))
            h=None;s=None;args=None
            for q in range(k+1,min(k+8,b)):
                t=lines[q].strip()
                if t.startswith('break') or t.startswith('case'): break
                mm=re.search(r'\b(\w+::\w+|sub_[0-9A-F]{6}|\w+)\s*\((.*)$',t)
                if mm and h is None and not t.startswith('if') and not t.startswith('return'):
                    h=mm.group(1); args=mm.group(2)[:90]
                ss=re.findall(r'"([^"]{4,90})"',t)
                if ss and s is None: s=ss[0]
            out.append({'op':base+n,'case':n,'base':base,'handler':h,'str':s,'args':args,'line':k+1})
        # brace tracking
        depth+=opens-closes
        if closes:
            deltas=[d for d in deltas if d[2]<=depth]
            sw=[x for x in sw if x[1]<=depth]
    return out
res={}
for addr in ['00A25300','00A4BE60','00B0B290']:
    out=parse(addr)
    seen={}
    for r in out:
        seen.setdefault(r['op'],r)
    # keep only unique handlers mapped
    seen=dict(sorted(seen.items()))
    print(f"\n#### {addr} cases={len(out)} ops={len(seen)}")
    print(sorted(seen))
    res[addr]=list(seen.values())
json.dump(res,open('tools/dispatch_final.json','w'),indent=0)
