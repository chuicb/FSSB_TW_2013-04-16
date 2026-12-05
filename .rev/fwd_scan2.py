#!/usr/bin/env python3
"""Find functions that forward (opcode, payload, len) to another layer's slot-40/43
dispatcher through the vtable:  v5 = vt[44](mgr, layer_id); vt[160|172](v5, op, buf, len)."""
import sys, re, json
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c2h, c2hcase
R = HERE + os.sep
VT = re.compile(r"\(\s*\*\s*\(\s*_DWORD\s*\*\s*\)\s*(\w+)\s*\+\s*(160|172)\s*\)\s*\)\s*\(")
VT2 = re.compile(r"\(\s*\*\s*\w+\s*\+\s*(160|172)\s*\)\s*\)\s*\(")
LAYER = re.compile(r"^(\w+)\s*=\s*.*\+\s*44\s*\)\s*\)\s*\([^,]+,\s*(0x[0-9A-Fa-f]+u?|\d+)\s*\)\s*;")
out = {}
for key, (s, e, sig) in c2h.fnmap.items():
    if e - s > 400:
        continue
    body = [l.rstrip("\n") for l in c2h.lines[s - 1:e]]
    if not any(("+ 160)" in l or "+ 172)" in l) for l in body):
        continue
    params = c2h.param_types(c2hcase.full_sig(key))
    pnames = [p for p in params if p != "this"]
    for i, l in enumerate(body):
        m = VT.search(l) or VT2.search(l)
        if not m:
            continue
        obj = m.group(1) if m.re is VT else None
        slot = int(m.group(2) if m.re is VT else m.group(1)) // 4
        argstr, _ = c2h.bal(l, m.end() - 1)
        args = [a.strip() for a in c2h.split_args(argstr)]
        if len(args) < 4:
            continue
        if obj is None and re.match(r"^[A-Za-z_]\w*$", args[0]):
            obj = args[0]
        op, buf = args[1], args[2]
        if re.match(r"^-?(?:0x[0-9A-Fa-f]+u?|\d+)$", op):
            kind = "const"
        elif op in pnames:
            kind = "param"
        else:
            continue
        if buf not in pnames:
            continue
        lid = None
        for j in range(i - 1, -1, -1):
            mm = LAYER.match(body[j].strip())
            if mm and mm.group(1) == obj:
                lid = c2hcase._num(mm.group(2))
                break
        if obj == "this":
            continue
        if lid is None:
            ids = set()
            for j in range(i - 1, -1, -1):
                mm = LAYER.match(body[j].strip())
                if mm:
                    ids.add(c2hcase._num(mm.group(2)))
            if len(ids) == 1:
                lid = ids.pop()
        out.setdefault(key, []).append(dict(slot=slot, layer=lid, op=op, kind=kind, buf=buf, obj=obj,
                                             line=l.strip()[:150]))
json.dump(out, open(R + "c2h_forward_vt.json", "w"), indent=1)
print("functions:", len(out), "entries:", sum(len(v) for v in out.values()))
print("no layer id:", sorted(k for k, v in out.items() if any(x["layer"] is None for x in v)))
import collections
print("slot43:", [(k, [(x["layer"], x["op"], x["kind"]) for x in v]) for k, v in sorted(out.items()) if any(x["slot"] == 43 for x in v)])
print("param-op:", [(k, [(x["slot"], x["layer"], x["op"]) for x in v if x["kind"] == "param"]) for k, v in sorted(out.items()) if any(x["kind"] == "param" for x in v)])
