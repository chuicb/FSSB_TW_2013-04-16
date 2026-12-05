#!/usr/bin/env python3
"""Batch driver for rawwalk2: every sub_C6E600(num, len, buf) site in the binary."""
import pickle, re, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rawwalk2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
funcs = pickle.load(open(ROOT + "/.rev/idx.pkl", "rb"))
L = open(ROOT + "/FreeStyleU_DEVM.exe.c", encoding="utf-8", errors="replace").readlines()
SEND = re.compile(r"\bsub_C6E600\(\s*(.+?)\s*,\s*(.+?)\s*,\s*(.+?)\s*\)\s*;")
ONLY = [a.upper().lstrip("0") or "0" for a in sys.argv[1:]]


def split_args(s):
    out, depth, cur = [], 0, []
    for ch in s:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            if depth == 0:
                break
            depth -= 1
        if ch == "," and depth == 0:
            out.append("".join(cur).strip()); cur = []
        else:
            cur.append(ch)
    if cur:
        out.append("".join(cur).strip())
    return out


res = []
for a, s, e, sig in funcs:
    if ONLY and a.upper().lstrip("0") not in ONLY:
        continue
    body = [l.rstrip("\n") for l in L[s - 1:e]]
    if not any("sub_C6E600(" in l for l in body):
        continue
    chains, blocks = rawwalk2.parse_blocks(body)
    for i, l in enumerate(body):
        m = SEND.search(l)
        if not m:
            continue
        args = split_args(l[m.start() + len("sub_C6E600("):])
        if len(args) < 3:
            continue
        op, ln, buf = args[0], args[1], args[2]
        if not re.match(r"^\d+$", op):
            continue
        try:
            r = rawwalk2.walk(body, i, buf, ln)
            lay = rawwalk2.layout(r, body, blocks)
        except Exception as ex:
            r = dict(total=None, fields=[], flags=["exc:" + type(ex).__name__ + ":" + str(ex)[:60]])
            lay = ""
        r.update(op=int(op), fn=a, line=s + i, len=ln, buf=buf, layout=lay)
        res.append(r)

if ONLY:
    for r in res:
        print("%-6d fn=%s L%d len=%s total=%s buf=%s\n    %s\n    flags=%s" % (
            r["op"], r["fn"], r["line"], r["len"], r["total"], r["buf"], r["layout"], r["flags"]))
        for f in r["fields"]:
            print("      @%-4s %-6s %-40s loop=%s" % (f[0], f[1], f[2], f[3]))
else:
    json.dump(res, open(ROOT + "/.rev/h2c_raw_walk2.json", "w"))
    by = {}
    for r in res:
        by.setdefault(r["op"], []).append(r)
    with open(ROOT + "/.rev/h2c_raw_walk2.txt", "w") as f:
        for op in sorted(by):
            for r in by[op]:
                f.write("%-6d fn=%s L%d total=%s :: %s%s\n" % (
                    op, r["fn"], r["line"], r["total"], r["layout"],
                    ("   [" + ",".join(r["flags"]) + "]") if r["flags"] else ""))
    print("sites", len(res), "ops", len(by),
          "with fields", sum(1 for r in res if r["fields"]),
          "total known", sum(1 for r in res if r["total"] is not None))
