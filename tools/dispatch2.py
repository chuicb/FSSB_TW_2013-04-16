import re, json
lines=open("FreeStyleU_DEVM.exe.c", errors='ignore').read().splitlines()
def bounds(addr):
    for i,l in enumerate(lines):
        if l.startswith(f"//----- ({addr})"):
            j=i+1
            while j<len(lines) and not (lines[j].startswith('//----- (') and j>i+2): j+=1
            return i,j
    return None,None
def parse(addr, initial=None):
    a,b=bounds(addr)
    delta={}      # var -> value to add to case number
    sw=[]         # stack of (var)
    out=[]
    for k in range(a,b):
        l=lines[k]; st=l.strip(); ind=len(l)-len(l.lstrip())
        m=re.match(r'(\w+)\s*-=\s*(\d+);',st)
        if m: delta[m.group(1)]=int(m.group(2)); continue
        m=re.match(r'(\w+)\s*\+=\s*(\d+);',st)
        if m: delta[m.group(1)]=-int(m.group(2)); continue
        m=re.match(r'switch\s*\(\s*(\w+)',st)
        if m: sw.append((m.group(1),ind)); continue
        m=re.match(r'case\s+(\d+)\s*:',st)
        if m and sw:
            n=int(m.group(1)); var=sw[-1][0]
            base=delta.get(var,0)
            # find handler in next few lines
            h=None; s=None
            for q in range(k+1,min(k+6,b)):
                t=lines[q].strip()
                mm=re.findall(r'\b(sub_[0-9A-F]{6}|[A-Za-z_0-9:]+::[A-Za-z_0-9]*sub_[0-9A-F]{6})\s*\(',t)
                if mm and h is None: h=mm[0]
                ss=re.findall(r'"([^"]{4,80})"',t)
                if ss and s is None: s=ss[0]
            out.append({'case':n,'base':base,'op':base+n,'handler':h,'str':s,'line':k+1})
            continue
        # close switch heuristically
        if st=='}' and sw and (len(l)-len(l.lstrip()))==sw[-1][1]:
            sw.pop()
    return out
for addr in ['00A25300','00A4BE60']:
    r=parse(addr)
    print(f"\n#### {addr}: {len(r)} cases")
    for x in r[:200]:
        print(f"  op={x['op']:<6} case={x['case']:<5} base={x['base']:<5} {x['handler']}   {x['str'] or ''}")
    json.dump(r,open(f'tools/disp_{addr}.json','w'),indent=0)
