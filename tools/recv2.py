import re, json, sys
sys.path.insert(0,'tools')
import fnidx
lines,idx=fnidx.load()
R={'sub_C6F0E0':'u8','sub_C6F320':'u8','sub_C6F140':'u16','sub_C6F1A0':'u32',
'sub_C6F200':'u32','sub_C6F260':'u32','sub_C6F2C0':'u32','sub_C6F080':'bytes','sub_C6F3B0':'guid16'}
def extract(addr):
    a,b=fnidx.bounds(idx,addr)
    if a is None: return None
    sig=lines[a+1].strip()
    ops=[]; depth=0
    for k in range(a+1,b):
        st=lines[k].strip()
        if not st or st.startswith('//'):
            continue
        m=re.match(r'(?:(\w+)\s*=\s*)?('+'|'.join(R)+r')\(\s*\(?[A-Za-z_0-9 *]*\)?\s*(\w+)\s*,\s*(.*?)\)\s*;',st)
        if m and m.group(3) in ('a2','a1','a3'):
            ops.append({'t':R[m.group(2)],'dst':(m.group(1) or '?'),'arg':m.group(4)[:44],'line':k+1,'d':depth})
        elif re.match(r'(for|while)\s*\(',st):
            ops.append({'t':'LOOP','dst':st[:80],'line':k+1,'d':depth})
        elif st.startswith('if'):
            ops.append({'t':'IF','dst':st[:80],'line':k+1,'d':depth})
        depth+=st.count('{')-st.count('}')
    return {'addr':addr,'sig':sig,'ops':ops}
d=json.load(open('tools/dispatch_final.json'))
res={}
for tbl in ['00A4BE60','00A25300']:
    for r in d[tbl]:
        op=r['op']
        res[op]={'via':tbl,'handler':r['handler'],'args':r['args'],'str':r['str']}
        if r['handler'] and re.match(r'sub_[0-9A-F]{6}$',r['handler']):
            e=extract(r['handler'])
            if e: res[op].update({'sig':e['sig'],'ops':e['ops']})
json.dump(res,open('tools/recv.json','w'),indent=0)
def show(ops,lim=48):
    for o in ops[:lim]:
        print(f"   {'  '*min(o['d'],7)}{o['t']:<6} {str(o.get('dst'))[:26]:<26} {o.get('arg','')}")
for op in sorted(res):
    if op<1000 or op>1047: continue
    e=res[op]
    print(f"\n=== S2C {op}  {e.get('handler')}  `{e.get('sig','')[:100]}`")
    show(e.get('ops',[]))
