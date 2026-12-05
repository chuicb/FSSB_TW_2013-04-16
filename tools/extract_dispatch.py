import re, json, bisect
lines=open("FreeStyleU_DEVM.exe.c", errors='ignore').read().splitlines()
hdr=[]
for i,l in enumerate(lines):
    m=re.match(r'//----- \(([0-9A-F]{8})\)', l)
    if m: hdr.append((i,m.group(1)))
hidx=[h[0] for h in hdr]
def fnof(i):
    j=bisect.bisect_right(hidx,i)-1
    return hdr[j][0], hdr[j][1], (hdr[j+1][0] if j+1<len(hidx) else len(lines))
R={'sub_C6F0E0':'u8','sub_C6F320':'u8','sub_C6F140':'u16','sub_C6F1A0':'u32',
'sub_C6F200':'u32','sub_C6F260':'u32','sub_C6F2C0':'u32','sub_C6F080':'bytes'}
W={'sub_C6F530':'bytes','sub_C6F580':'u16','sub_C6F5C0':'i16','sub_C6F600':'i16',
'sub_C6F640':'i8','sub_C6F680':'i8','sub_C6F8C0':'i8',
'sub_C6F6C0':'u32','sub_C6F700':'u32','sub_C6F740':'i32','sub_C6F780':'i32',
'sub_C6F7C0':'u32','sub_C6F800':'i32','sub_C6F840':'f32','sub_C6F880':'f32'}
def seq_of(addr):
    """ordered read/write ops inside a handler taking (this, a2/_DWORD* packet)"""
    tgt=None
    for i,l in enumerate(lines):
        if l.startswith(f"//----- ({addr})"):
            tgt=i; break
    if tgt is None: return None,None
    fs,_,fe=fnof(tgt+1)
    sig=lines[fs+1].strip()
    seq=[]
    for j in range(tgt+1,fe):
        st=lines[j].strip()
        mr=re.match(r'(?:.*=\s*)?('+'|'.join(R)+r')\(\s*\(?[A-Za-z_ *]*\)?\s*(a2|a1)\s*,\s*(.*?)\)\s*;',st)
        if mr:
            seq.append({'k':'R','t':R[mr.group(1)],'a':mr.group(3)[:60]}); continue
        mw=re.match(r'(?:.*=\s*)?('+'|'.join(W)+r')\(\s*\(?[A-Za-z_ *]*\)?\s*(?:\w+|\w+\[\w+\])\s*,\s*(.*?)\)\s*;',st)
        if mw: seq.append({'k':'W','t':W[mw.group(1)],'a':mw.group(2)[:60]}); continue
        if re.match(r'(if|for|while|switch|case)',st):
            seq.append({'k':'C','a':st[:80]})
    return sig,seq
# 1. dispatch tables: find functions containing "sub_C6EFF0" + "switch"
disp={}
for i,l in enumerate(lines):
    if 'sub_C6EFF0(' in l:
        fs,addr,fe=fnof(i)
        body='\n'.join(lines[fs:fe])
        cases=re.findall(r'case\s+(\d+)\s*:\s*\n\s*([A-Za-z_0-9]+)\(', body)
        if cases and addr not in disp:
            disp[addr]=cases
print("dispatchers:")
for k,v in disp.items(): print(' ',k,len(v))
res={}
for addr,cases in disp.items():
    for op,fn in cases:
        sig,seq=seq_of(fn)
        res.setdefault(int(op),[]).append({'via':addr,'handler':fn,'sig':sig,'seq':seq})
json.dump(res,open('tools/recv.json','w'))
print("ops handled:",len(res))
for op in sorted(res)[:3]:
    print(op,res[op][0]['handler'],res[op][0]['sig'])
