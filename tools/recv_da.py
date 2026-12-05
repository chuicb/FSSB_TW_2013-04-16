import re,json,sys
sys.path.insert(0,'tools')
import fnidx
lines,idx=fnidx.load()
R={'sub_C6F0E0':'u8','sub_C6F320':'u8','sub_C6F140':'u16','sub_C6F1A0':'u32',
'sub_C6F200':'u32','sub_C6F260':'u32','sub_C6F2C0':'u32','sub_C6F080':'bytes','sub_C6F3B0':'guid16'}
PAT=re.compile(r'(?:([\w\[\]{}.>&+ -]+?)\s*=\s*)?('+'|'.join(R)+r')\(\s*[A-Za-z_0-9]*\s*,\s*(.*)$')
def readseq(addr, pk=('a1','a2','a3')):
    a,b=fnidx.bounds(idx,addr)
    if a is None: return None
    sig=lines[a+1].strip()
    if sig.startswith('//'): sig=lines[a+2].strip()
    ops=[];depth=0;pending_if=[]
    for k in range(a+1,b):
        st=lines[k].strip()
        if not st or st.startswith('//'): continue
        if st.startswith('if') or st.startswith('}') or st.startswith('else'):
            if st.startswith('if'): pending_if.append(st)
            depth+=st.count('{')-st.count('}')
            continue
        m=PAT.match(st)
        if m:
            ty=R[m.group(2)]; dst=(m.group(1) or '?').strip()
            rest=m.group(3)
            # find which pointer the call reads from
            mm=re.match(r'\(?[A-Za-z_0-9]+\s*,\s*',rest)
            if mm:
                rest2=rest[mm.end():]
            else:
                rest2=rest
            ops.append({'t':ty,'dst':dst,'arg':rest2[:40],'line':k+1,'d':depth})
        depth+=st.count('{')-st.count('}')
    return {'sig':sig,'ops':ops}
def describe(addr):
    r=readseq(addr)
    if not r: return None
    # group by depth-1 branches
    out=[]; cur=None
    for o in r['ops']:
        out.append(o)
    return out
if __name__=='__main__':
    d=json.load(open('tools/dispatch_final.json'))
    extra={'6600':'00A31CB0','6601':'00A32A90','6602':'00A35060','6603':'00A35800','6604':'00A35DF0',
'6605':'00A361A0','6606':'00A368B0','6607':'00A37120','6611':'00A34AC0','6612':'00A363B0',
'6614':'00A36C90','6615':'00A36AB0','6616':'00A36680','6617':'00A36280','6625':'00A36570','6631':'00A367C0'}
    res={}
    for tbl in ['00A4BE60','00A25300']:
        for r in d[tbl]:
            h=r['handler']; addr=None
            if h and re.match(r'sub_[0-9A-F]{6}$',h): addr='00'+h[4:]
            elif str(r['op']) in extra: addr=extra[str(r['op'])]
            if addr:
                rr=readseq(addr)
                if rr: res[r['op']]={'handler':'sub_'+addr[2:],'via':tbl,'sig':rr['sig'],'ops':rr['ops']}
    json.dump(res,open('tools/recv_da.json','w'),indent=0,ensure_ascii=False)
    print(len(res),"handlers")
