import re,json,sys
sys.path.insert(0,'tools')
import fnidx
lines,idx=fnidx.load()
def strings(addr):
    a,b=fnidx.bounds(idx,addr)
    if a is None: return []
    out=[]
    for k in range(a,b):
        for m in re.finditer(r'"([^"\\]{4,120})"',lines[k]):
            s=m.group(1)
            if s not in out: out.append(s)
    return out
d=json.load(open('tools/dispatch_final.json'))
extra={'6600':'00A31CB0','6601':'00A32A90','6602':'00A35060','6603':'00A35800','6604':'00A35DF0',
'6605':'00A361A0','6606':'00A368B0','6607':'00A37120','6611':'00A34AC0','6612':'00A363B0',
'6614':'00A36C90','6615':'00A36AB0','6616':'00A36680','6617':'00A36280','6625':'00A36570','6631':'00A367C0'}
res={}
for tbl in ['00A4BE60','00A25300']:
    for r in d[tbl]:
        h=r['handler']
        addr=None
        if h and re.match(r'sub_[0-9A-F]{6}$',h): addr='00'+h[4:]
        elif str(r['op']) in extra: addr=extra[str(r['op'])]
        if addr:
            ss=strings(addr)
            if ss: res[r['op']]={'handler':h or ('sub_'+addr[2:]),'strings':ss}
json.dump(res,open('tools/handler_strings.json','w'),indent=0,ensure_ascii=False)
for op in sorted(res):
    print(f"\n## {op} {res[op]['handler']}")
    for s in res[op]['strings'][:12]: print("   ",s)
