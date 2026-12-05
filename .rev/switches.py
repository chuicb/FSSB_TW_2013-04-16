#!/usr/bin/env python3
"""Find every function that looks like a packet dispatcher:
>= MIN case labels, and >= 10 of them resolving to a handler called with
(this, <buf>, <len>) or (<buf>, <len>)."""
import pickle, re, sys, json
import os
import dispatch
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
funcs = pickle.load(open(ROOT + "/.rev/idx.pkl", "rb"))
L = open(ROOT + "/FreeStyleU_DEVM.exe.c", encoding="utf-8", errors="replace").readlines()
MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 12
CASE = re.compile(r"^\s*case\s+(0x[0-9A-Fa-f]+u?|\d+)\s*:")
res = []
for a, s, e, sig in funcs:
    body = L[s - 1:e]
    n = sum(1 for l in body if CASE.match(l))
    if n >= MIN:
        res.append((n, a, s, e, sig))
res.sort(reverse=True)
out = []
for n, a, s, e, sig in res:
    r = dispatch.parse(a)
    t = r["table"]
    hn = sum(1 for h in t.values() if h.startswith("sub_") or h.startswith("vt[") or h.startswith("unknown"))
    out.append(dict(fn=a, cases=n, ops=len(t), handlers=hn, sig=sig[:120],
                    cls=next((l[3:].split("]")[1].split("(")[0].strip() for l in L[s - 1:s + 3] if l.startswith("// [PyClassInformer] virtual method of")), "")))
json.dump(out, open(ROOT + "/.rev/switches.json", "w"), indent=1)
for o in out:
    print("%-8s cases=%-4d ops=%-4d h=%-4d %-40s %s" % (o["fn"], o["cases"], o["ops"], o["handlers"], o["cls"][:40], o["sig"][:70]))
