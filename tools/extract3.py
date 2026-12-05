#!/usr/bin/env python3
"""Robust extraction of packet construction/parse sites with full arg text."""
import re, json, sys

SRC="FreeStyleU_DEVM.exe.c"
data=open(SRC,errors="replace").read()

W={"sub_C6F680":"u8","sub_C6F8C0":"u8","sub_C6F640":"u8*",
"sub_C6F6C0":"u32","sub_C6F700":"u32","sub_C6F740":"u32","sub_C6F780":"u32",
"sub_C6F7C0":"u32","sub_C6F800":"u32","sub_C6F840":"f32*","sub_C6F880":"f32",
"sub_C6F5C0":"u16","sub_C6F600":"u16","sub_C6F580":"u16*",
"sub_C6F530":"blob","sub_C6F4C0":"finalize"}
SZ={"u8":1,"u8*":1,"u32":4,"f32":4,"f32*":4,"u16":2,"u16*":2}
R={"sub_C6F0E0":"u8","sub_C6F140":"u16","sub_C6F1A0":"u32","sub_C6F200":"u32",
"sub_C6F260":"f32","sub_C6F2C0":"f32","sub_C6F320":"u8","sub_C6F080":"blob"}

bounds=[(m.start(), m.group(1)) for m in re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
bounds.append((len(data), None))

def split_args(s):
    out=[];depth=0;cur=""
    for ch in s:
        if ch in "([{": depth+=1
        if ch in ")]}": depth-=1
        if ch=="," and depth==0:
            out.append(cur.strip()); cur=""
        else: cur+=ch
    if cur.strip(): out.append(cur.strip())
    return out

CALL=re.compile(r"\b(sub_C6F[0-9A-F]{3})\s*\(")
NAMES=set(W)|set(R)

def calls_in(text):
    res=[]
    for m in CALL.finditer(text):
        f=m.group(1)
        if f not in NAMES: continue
        i=m.end(); depth=1; j=i
        while j<len(text) and depth:
            if text[j]=="(": depth+=1
            elif text[j]==")": depth-=1
            j+=1
        res.append((m.start(), f, split_args(text[i:j-1])))
    return res

def sig(body):
    out=[]
    for ln in body.split("\n"):
        if ln.startswith("// ["): out.append(ln.strip())
        elif ln.strip().startswith("//"): continue
        else: break
    return out

def fnname(body):
    for ln in body.split("\n"):
        if ln.strip().startswith("//"): continue
        if "(" in ln: return ln.strip()
    return "?"

send=[]; recv=[]
for i in range(len(bounds)-1):
    body=data[bounds[i][0]:bounds[i+1][0]]
    if not ("CPacketComposer::possible_ctor_or_dtor_0(" in body or "CPacketDecomposer::possible_ctor_or_dtor_1(" in body):
        continue
    a=bounds[i][1]; nm=fnname(body); cm=sig(body)
    ctor=[(m.start(), int(m.group(1))) for m in re.finditer(r"CPacketComposer::possible_ctor_or_dtor_0\(\s*[A-Za-z_0-9\[\]]+\s*,\s*(\d+)\s*\)", body)]
    for k,(pos,op) in enumerate(ctor):
        end=ctor[k+1][0] if k+1<len(ctor) else len(body)
        seg=body[pos:end]
        seq=[]
        for (p,f,args) in calls_in(seg):
            if f not in W: continue
            t=W[f]; seq.append({"t":t,"sz":SZ.get(t,0),"val":args[1] if len(args)>1 else ""})
        send.append({"f":a,"name":nm,"op":op,"cm":cm,"seq":seq})
    # decomposers
    dec=[(m.start()) for m in re.finditer(r"CPacketDecomposer::possible_ctor_or_dtor_1\(", body)]
    for k,pos in enumerate(dec):
        end=dec[k+1] if k+1<len(dec) else len(body)
        seg=body[pos:end]
        seq=[]
        for (p,f,args) in calls_in(seg):
            if f in R:
                t=R[f]; seq.append({"t":t,"sz":SZ.get(t,0),"var":args[1] if len(args)>1 else ""})
        recv.append({"f":a,"name":nm,"cm":cm,"seq":seq})

json.dump({"send":send,"recv":recv}, open("tools/pk.json","w"), indent=1)
print("send sites",len(send),"recv sites",len(recv))
print('send ops',len(set(s['op'] for s in send)),'recv sites',len(recv))
