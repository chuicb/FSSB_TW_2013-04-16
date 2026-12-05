import re, json
lines=open("FreeStyleU_DEVM.exe.c", errors='ignore').read().splitlines()
R={'sub_C6F0E0':'u8','sub_C6F320':'u8','sub_C6F140':'u16','sub_C6F1A0':'u32',
'sub_C6F200':'u32','sub_C6F260':'u32','sub_C6F2C0':'u32','sub_C6F080':'bytes'}
def bounds(addr):
    for i,l in enumerate(lines):
        if l.startswith(f"//----- ({addr})"):
            j=i+1
            while j<len(lines) and not (lines[j].startswith('//----- (') and j>i+2): j+=1
            return i,j
    return None,None
def extract(addr):
    a,b=bounds(addr)
    if a is None: return None
    sig=lines[a+1].strip()
    ops=[]; depth=0
    for k in range(a+1,b):
        st=lines[k].strip()
        if not st or st.startswith('//'): continue
        m=re.match(r'(?:(\w+)\s*=\s*)?('+'|'.join(R)+r')\(\s*\(?[A-Za-z_0-9 *]*\)?\s*(\w+)\s*,\s*(.*?)\)\s*;',st)
        if m:
            tgt = m.group(3)
            if tgt in ('a2','a1'):
                ops.append({'t':R[m.group(2)],'dst':(m.group(1) or '?'),'arg':m.group(4)[:50],'line':k+1,'d':depth})
                continue
        if re.match(r'(for|while)\s*\(',st): ops.append({'t':'LOOP','dst':st[:90],'line':k+1,'d':depth})
        elif st.startswith('if') : ops.append({'t':'IF','dst':st[:90],'line':k+1,'d':depth})
        depth+=st.count('{')-st.count('}')
    return {'addr':addr,'sig':sig,'ops':ops}
res={}
d=json.load(open('tools/dispatch_final.json'))
for tbl in ['00A4BE60','00A25300']:
    for r in d[tbl]:
        op=r['op']; h=r['handler']
        if not h or not re.match(r'sub_[0-9A-F]{6}$',h): 
            res.setdefault(op,{'via':tbl,'handler':h,'note':'virtual/internal','sig':r['args']}); continue
        if h is None: continue
        e=extract(h)
        if e: res[op]={'via':tbl,'handler':h,**e}
json.dump(res,open('tools/recv_fields.json','w'),indent=0)
for op in sorted(res):
    e=res[op]
    print(f"\n### S2C {op} <- {e.get('handler')} {e.get('sig','')[:90]}")
    if 'ops' in e:
        for o in e['ops'][:40]:
            print(f"   {'  '*min(o['d'],6)}{o['t']:<6} {str(o.get('dst'))[:28]:<28} {o.get('arg','')}")
