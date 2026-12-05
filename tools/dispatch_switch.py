import re, json
lines=open("FreeStyleU_DEVM.exe.c", errors='ignore').read().splitlines()
def find(addr):
    for i,l in enumerate(lines):
        if l.startswith(f"//----- ({addr})"):
            return i
    return None
def section(start):
    i=find(start); out=[]
    depth=0; started=False
    j=i
    while j<len(lines) and j<i+3000:
        l=lines[j]
        if l.startswith('//----- (') and started: break
        out.append((j+1,l))
        started=True
        j+=1
    return out
def cases(start, delta_map):
    """delta_map: var -> current offset applied before switch"""
    body=section(start)
    res=[]
    buf='\n'.join(l for _,l in body)
    # capture pattern: vNN -= K;  switch(vNN) { case N: HANDLER
    for m in re.finditer(r'(\w+)\s*-=\s*(\d+);[\s\S]{0,200}?switch\s*\(\s*\1\s*\)\s*\{(.*?)\n        \}', buf):
        var,base,blk=m.group(1),int(m.group(2)),m.group(3)
        for c in re.finditer(r'case\s+(\d+)\s*:([\s\S]*?)break;', blk):
            n=int(c.group(1)); body2=c.group(2)
            fn=re.findall(r'\b(sub_[0-9A-F]{6}|[A-Za-z_0-9:]+::[A-Za-z_0-9]+)\(', body2)
            name=re.findall(r'"([^"]{4,60})"', body2)
            res.append({'op':base+n,'handler':fn[0] if fn else None,'str':name[0] if name else None})
    return res
print(json.dumps(cases('00A25300',{}),indent=0)[:4000])
