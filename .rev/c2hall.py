#!/usr/bin/env python3
import json, pickle, re, sys
import os
import c2h, disp2
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
d = json.load(open(ROOT + "/.rev/dispatch_all.json"))
handlers = {}
def add(op, fn, src):
    if not re.match(r"^[0-9A-F]{6,8}$", fn or ""): return
    fn = fn.rjust(8, "0")
    handlers.setdefault(fn, []).append((src, op))
for e in d:
    for k in ("s40", "s43"):
        for op, h in (e.get(k + "_t") or {}).items():
            h = (h.get("h") or "") if isinstance(h, dict) else h.split(" ")[0]
            if h.startswith("sub_"):
                add(op, h[4:], e["cls"] + "/" + k)
# global dispatcher + extra dispatchers
extra = ["5ECE70", "600990", "A25300", "979E30", "989D30", "A28430", "A4BE60", "771D00",
         "868730", "65B650", "7733E0", "7218A0", "A28000", "A60CD0", "A64710", "A65600",
         "A65900", "933F60", "937D00", "685F30", "A879E0", "A30320", "A30BF0", "A594B0",
         "A580D0", "A4DA90", "946A10", "998DE0", "979240", "986C80", "A898B0", "A28230"]
for a in extra:
    try:
        r = disp2.parse(a)
    except Exception as ex:
        print("parse failed", a, ex)
        continue
    if not r:
        continue
    for op, ent in r["table"].items():
        h = ent["h"] or ""
        if h.startswith("sub_"):
            add(op, h[4:], "disp_" + a)
out = {}
with open(ROOT + "/.rev/c2h_layouts.txt", "w") as f:
    for fn in sorted(handlers):
        r = c2h.extract_follow(fn)
        if not r:
            continue
        lay = c2h.render(r["seq"])
        ops = sorted(set(o for _, o in handlers[fn] if o.isdigit()), key=lambda x: int(x))
        srcs = sorted(set(s for s, _ in handlers[fn]))
        out[fn] = dict(layout=lay, ops=ops, srcs=srcs, notes=r["notes"], sig=r["sig"], via=r.get("via", ""))
        f.write("%s  ops=%s  [%s]%s\n    %s\n" % (fn, ",".join(ops)[:120], ";".join(srcs)[:120], (" via " + r["via"]) if r.get("via") else "", lay[:400]))
        for n in r["notes"][:4]:
            f.write("    ? %s\n" % n)
json.dump(out, open(ROOT + "/.rev/c2h_layouts.json", "w"), indent=1)
print("handlers:", len(out), "with layout:", sum(1 for v in out.values() if v["layout"]))
