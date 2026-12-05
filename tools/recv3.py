import re, json, sys
sys.path.insert(0,'tools')
import fnidx
lines,idx=fnidx.load()
R={'sub_C6F0E0':'u8','sub_C6F320':'u8','sub_C6F140':'u16','sub_C6F1A0':'u32',
'sub_C6F200':'u32','sub_C6F260':'u32','sub_C6F2C0':'u32','sub_C6F080':'bytes','sub_C6F3B0':'guid16'}
PAT=re.compile(r'(?:([\w\[\]{}.>&+ -]+?)\s*=\s*)?('+'|'.join(R)+r')\(\s*[A-Za-z_0-9]*\s*,\s*(.*)$')
def extract(addr):
    addr=addr[4:] if addr.startswith('sub_') else addr
    addr=addr.zfill(8)
    a,b=fnidx.bounds(idx,addr)
    if a is None: return None
    sig=lines[a+1].strip()
    args=[x.strip() for x in sig[sig.find('(')+1:sig.rfind(')')].split(',')]
    pk=args[0] if args else 'a1'
    pk=pk.replace('*','').strip()
    ops=[];depth=0
    for k in range(a+1,b):
        st=lines[k].strip()
        if not st or st.startswith('//'): continue
        m=PAT.match(st)
        if m:
            ty=R[m.group(2)]; dst=(m.group(1) or '?').strip(); rest=m.group(3)
            # get first arg of call
            second=rest.rsplit(')',1)[0].strip()
            ops.append({'t':ty,'dst':second,'line':k+1,'d':depth})
            depth+=st.count('{')-st.count('}')
            continue
        if re.match(r'(for|while)\s*\(',st): ops.append({'t':'LOOP','dst':st[:85],'line':k+1,'d':depth})
        elif st.startswith('if'): ops.append({'t':'IF','dst':st[:85],'line':k+1,'d':depth})
        depth+=st.count('{')-st.count('}')
    return {'addr':addr,'sig':sig,'ops':ops}
d=json.load(open('tools/dispatch_final.json'))
res={}
for tbl in ['00A4BE60','00A25300']:
    for r in d[tbl]:
        op=r['op']
        e={'via':tbl,'handler':r['handler'],'args':r['args'],'str':r['str']}
        if r['handler'] and re.match(r'sub_[0-9A-F]{6}$',r['handler']):
            x=extract(r['handler'])
            if x: e.update({'sig':x['sig'],'ops':x['ops']})
        res[op]=e
json.dump(res,open('tools/recv.json','w'),indent=0)
def show(ops,lim=60):
    for o in ops[:lim]:
        print(f"   {'  '*min(o['d'],8)}{o['t']:<6} {str(o.get('dst'))[:34]:<34}")
for op in sorted(res):
    if not (1000<=op<=1047): continue
    e=res[op]
    print(f"\n=== S2C {op}  {e.get('handler')}  `{e.get('sig','')[:110]}`")
    show(e.get('ops',[]))
