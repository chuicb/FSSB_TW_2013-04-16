import re, json
lines=open("FreeStyleU_DEVM.exe.c", errors='ignore').read().splitlines()
def bounds(addr):
    for i,l in enumerate(lines):
        if l.startswith(f"//----- ({addr})"):
            j=i+1
            while j<len(lines) and not (lines[j].startswith('//----- (') and j>i+2): j+=1
            return i,j
def handler_at(k,b):
    h=None; s=None; args=None
    for q in range(k+1,min(k+8,b)):
        t=lines[q].strip()
        if t.startswith('break'): break
        m=re.search(r'\b(\w+::\w+|sub_[0-9A-F]{6})\s*\((.*)$',t)
        if m and h is None:
            h=m.group(1); args=m.group(2)[:80]
        ss=re.findall(r'"([^"]{4,90})"',t)
        if ss and s is None: s=ss[0]
    return h,s,args
def parse(addr):
    a,b=bounds(addr)
    delta={}; sw=[]; out=[]
    for k in range(a,b):
        l=lines[k]; st=l.strip(); ind=len(l)-len(l.lstrip())
        m=re.match(r'(\w+)\s*-=\s*(\d+);',st)
        if m: delta[m.group(1)]=int(m.group(2)); continue
        m=re.match(r'(\w+)\s*\+=\s*(\d+);',st)
        if m: delta[m.group(1)]=-int(m.group(2)); continue
        m=re.match(r'switch\s*\(\s*(?:\w+\)\s*\()?\s*(\w+)',st)
        if m: sw.append((m.group(1),ind)); continue
        m=re.match(r'case\s+(\d+)\s*:',st)
        if m and sw:
            var=sw[-1][0]; base=delta.get(var,0); n=int(m.group(1))
            h,s,args=handler_at(k,b)
            out.append({'op':base+n,'case':n,'base':base,'handler':h,'str':s,'args':args,'line':k+1})
        if st=='}' and sw and ind==sw[-1][1]: sw.pop()
    # dedupe by op keeping first
    seen={}; 
    for r in out:
        if r['op'] not in seen: seen[r['op']]=r
    return out,seen
allres={}
for addr in ['00A25300','00A4BE60','00B0B290']:
    out,seen=parse(addr)
    print(f"\n#### {addr}  cases={len(out)} distinct_ops={len(seen)}")
    print("  ops:",sorted(seen))
    allres[addr]=seen
json.dump(allres,open('tools/dispatch_all.json','w'),indent=0)
