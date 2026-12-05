#!/usr/bin/env python3
import pickle, re, json, sys
import os
import rawwalk
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
funcs = pickle.load(open(ROOT + "/.rev/idx.pkl", "rb"))
fm = {a: (s, e, n) for a, s, e, n in funcs}
L = open(ROOT + "/FreeStyleU_DEVM.exe.c", encoding="utf-8", errors="replace").readlines()
SEND = re.compile(r"\bsub_C6E600\(\s*(.+?)\s*,\s*(.+?)\s*,\s*(.+?)\s*\)\s*;")
def split_args(s):
    out, depth, cur = [], 0, []
    for ch in s:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            if depth == 0: break
            depth -= 1
        if ch == "," and depth == 0:
            out.append("".join(cur).strip()); cur = []
        else: cur.append(ch)
    if cur: out.append("".join(cur).strip())
    return out
res = []
for a, s, e, sig in funcs:
    body = [l.rstrip("\n") for l in L[s - 1:e]]
    for i, l in enumerate(body):
        m = SEND.search(l)
        if not m: continue
        args = split_args(l[m.start() + len("sub_C6E600("):])
        if len(args) < 3: continue
        op, ln, buf = args[0], args[1], args[2]
        if not re.match(r"^\d+$", op): continue
        try:
            seq = rawwalk.walk(body, i, buf, ln)
        except Exception as ex:
            seq = []
        res.append(dict(op=int(op), fn=a, line=s + i, len=ln, buf=buf, seq=seq))
json.dump(res, open(ROOT + "/.rev/h2c_raw_walk.json", "w"))
by = {}
for r in res: by.setdefault(r["op"], []).append(r)
with open(ROOT + "/.rev/h2c_raw_walk.txt", "w") as f:
    for op in sorted(by):
        for r in by[op]:
            f.write("%-6d fn=%s L%d len=%s :: %s\n" % (op, r["fn"], r["line"], r["len"], rawwalk.render(r["seq"])[:300]))
print("sites", len(res), "ops", len(by), "with fields", sum(1 for r in res if r["seq"]))
