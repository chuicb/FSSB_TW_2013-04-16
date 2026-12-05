#!/usr/bin/env python3
"""Post-step for c2h_merge2.py: add the sub_5ECE70 pre-dispatch opcodes to the per-class
   table for every dispatcher that calls sub_5ECE70 explicitly before its own switch
   (CInterfaceLayer_VSLobby s43, CInterfaceLayer_Mission s43).  Opcodes that the
   dispatcher also handles itself are already in the table (the merge unions both)."""
import json, os, re
import c2h
import c2h_merge2 as M

HERE = os.path.dirname(os.path.abspath(__file__))
R = HERE + os.sep
D = json.load(open(R + "c2h_opcodes.json"))
S = json.load(open(R + "sub_5ECE70.json"))
disp = json.load(open(R + "dispatch_all.json"))

def body(fn):
    key = fn.upper().lstrip("0").rjust(8, "0")
    if key not in c2h.fnmap:
        return ""
    s, e, _ = c2h.fnmap[key]
    return "".join(c2h.lines[s - 1:e])

have = {(e["cls"], e["slot"], e["op"]) for e in D}
added = 0
for e in disp:
    for slot, k in (("s40", "s40_fn"), ("s43", "s43_fn")):
        fn = e.get(k) or ""
        if not fn or not re.search(r"\bsub_5ECE70\(", body(fn)):
            continue
        sw = fn.upper().lstrip("0").rjust(8, "0")
        for r in S:
            key = (e["cls"], slot, str(r["op"]))
            if key in have:
                continue
            head = M._split_ann(r["layout"])[0]
            D.append(dict(op=str(r["op"]), kind="pre", handler=r["handler"], cond=False, sub=True,
                          parts=["pre-dispatch: %s calls sub_005ECE70(this, op, payload, len) before its own switch" % sw],
                          notes=list(r["notes"]), layout=r["layout"],
                          total=M.total(M.parse_layout(head)) if head else 0,
                          how="pre-dispatch sub_005ECE70 op %d" % r["op"], conf="high", via="005ECE70",
                          cls=e["cls"], slot=slot, sw=sw))
            have.add(key)
            added += 1
json.dump(D, open(R + "c2h_opcodes.json", "w"), indent=1)
with open(R + "c2h_opcodes.txt", "w") as f:
    for r in sorted(D, key=lambda x: (x["cls"], x["slot"], x["op"] == "default",
                                      int(x["op"]) if x["op"].isdigit() else 0)):
        f.write("%-42s %s op=%-6s %-14s %-5s %s\n      %s\n" % (
            r["cls"], r["slot"], r["op"], r["handler"] or "-", r["conf"], r["how"], r["layout"][:900]))
        for p in r["parts"][1:]:
            f.write("      + %s\n" % p[:300])
        for n in r["notes"][:3]:
            f.write("      ? %s\n" % n[:200])
print("added", added, "entries; total", len(D), "with layout", sum(1 for r in D if r["layout"]))
