#!/usr/bin/env python3
"""Parse the Hex-Rays listing into functions, then extract packet send/recv layouts."""
import re, json, sys, os
SRC = "FreeStyleU_DEVM.exe.c"

FUNC_RE = re.compile(r"^//----- \(([0-9A-F]{8})\) -+\n(.*?)(?=^//----- \([0-9A-F]{8}\)|\Z)", re.S|re.M)

# composer writer primitives -> (size, kind)
W = {
 "sub_C6F680": (1,"u8"),     # 'char' by value
 "sub_C6F8C0": (1,"u8"),
 "sub_C6F640": (1,"u8p"),    # *char
 "sub_C6F6C0": (4,"u32p"),
 "sub_C6F700": (4,"u32p"),
 "sub_C6F740": (4,"u32"),
 "sub_C6F780": (4,"u32"),
 "sub_C6F7C0": (4,"u32p"),
 "sub_C6F800": (4,"u32"),
 "sub_C6F840": (4,"f32p"),
 "sub_C6F880": (4,"f32"),
 "sub_C6F5C0": (2,"u16"),
 "sub_C6F600": (2,"u16"),
 "sub_C6F580": (2,"u16p"),
}

def load():
    data = open(SRC, errors="replace").read()
    funcs = {}
    for m in FUNC_RE.finditer(data):
        funcs[m.group(1)] = m.group(2)
    return funcs

def sig_lines(body):
    # first lines of body: comment lines then signature
    lines = body.split("\n")
    out=[]
    for ln in lines:
        if ln.startswith("// ["):
            out.append(ln)
        elif ln.strip().startswith("//"):
            continue
        else:
            break
    return out

def serialize_sites(funcs):
    sites=[]
    for addr, body in funcs.items():
        for m in re.finditer(r"CPacketComposer::possible_ctor_or_dtor_0\(\s*[A-Za-z_0-9\[\]]+\s*,\s*(\d+)\s*\)", body):
            op = int(m.group(1))
            # find end of this function-ish scope: just take 6000 chars after
            seg = body[m.start(): m.start()+9000]
            fields=[]
            for w in re.finditer(r"\b(sub_C6F[0-9A-F]{3})\(\s*\(?(?:int|_DWORD\*?|char\*?|__int16)\s*\)?\s*([A-Za-z_0-9]+)", seg):
                fn=w.group(1); arg=w.group(2)
                if fn in W:
                    fields.append((fn, W[fn][0], W[fn][1], arg))
            sites.append({"func":addr, "op":op, "fields":fields, "sig":sig_lines(body)})
    return sites

if __name__=="__main__":
    funcs=load()
    print("functions:", len(funcs))
    sites=serialize_sites(funcs)
    print("composer sites:", len(sites))
    ops={}
    for s in sites:
        ops.setdefault(s["op"],0)
        ops[s["op"]]+=1
    print("distinct ops:", len(ops))
    json.dump(sites, open("tools/send_sites.json","w"))
    json.dump(ops, open("tools/send_ops.json","w"))
