#!/usr/bin/env python3
"""Dispatcher map for every CInterfaceLayer subclass (vtable slots 40/43/48/50) using the
ranked handler parser disp2.py.

writes  dispatch_all.json / dispatch_all.txt   per class: opcode -> handler (slot 40 and 43)
       net_opcodes.json                        opcode -> [[class, handler], ...] incl. GLOBAL
                                                (GLOBAL = sub_5ECE70, the transport level
                                                dispatcher that runs for every opcode)
"""
import re, json, struct, pefile, pickle, sys, collections
import os
import disp2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CFILE = ROOT + "/FreeStyleU_DEVM.exe.c"
PEF = ROOT + "/FreeStyleU_DEVM.exe"
IDX = ROOT + "/.rev/idx.pkl"
funcs = pickle.load(open(IDX, "rb"))
fm = {a: (s, e, n) for a, s, e, n in funcs}
L = open(CFILE, encoding="utf-8", errors="replace").readlines()

vt_re = re.compile(r"^// ([0-9A-F]{7,8}): using guessed type void \*([A-Za-z_0-9:]+)::`vftable';")
pci_re = re.compile(r"^\[PyClassInformer\] virtual method of ([A-Za-z_0-9:]+) \(([A-Za-z_0-9:]+): ([^)]*)\)")
vts, bases = {}, {}
for l in L:
    m = vt_re.match(l)
    if m:
        vts.setdefault(m.group(2), set()).add(int(m.group(1), 16)); continue
    if l.startswith("// [PyClassInformer] virtual method of"):
        m = pci_re.match(l[3:])
        if m:
            bases.setdefault(m.group(1), set()).update(b.strip() for b in m.group(3).split(","))


def desc(root):
    out = {root}; ch = True
    while ch:
        ch = False
        for c, bs in bases.items():
            if c not in out and any(b in out for b in bs):
                out.add(c); ch = True
    return out


D = desc("CInterfaceLayer")
pe = pefile.PE(PEF, fast_load=True)
base = pe.OPTIONAL_HEADER.ImageBase


def slots(va, n=65):
    try:
        return list(struct.unpack("<%dI" % n, pe.get_data(va - base, n * 4)))
    except Exception:
        return None


def opkey(x):
    return (x == "default", int(x) if x.lstrip("-").isdigit() else 0)


out = []
net = collections.defaultdict(list)
for cls in sorted(D):
    for va in sorted(vts.get(cls, [])):
        S = slots(va)
        if not S:
            continue
        e = dict(cls=cls, vt=va, s40=S[40], s43=S[43], s48=S[48], s50=S[50])
        for k in ("s40", "s43"):
            a = "%08X" % S[int(k[1:])]
            if a in fm:
                try:
                    r = disp2.parse(a)
                except Exception as ex:
                    print("parse failed", cls, k, a, ex)
                    continue
                e[k + "_fn"] = a
                e[k + "_n"] = len(r["table"])
                e[k + "_t"] = {str(kk): vv for kk, vv in r["table"].items()}
                for op, ent in r["table"].items():
                    if op == "default":
                        continue
                    net[str(op)].append([cls, ent["h"] or "(inline)"])
        out.append(e)

# transport level: sub_5ECE70 runs for every opcode before the layer dispatcher
g = disp2.parse("005ECE70")
for op, ent in g["table"].items():
    if op != "default":
        net[str(op)].append(["GLOBAL", ent["h"] or "(inline)"])

json.dump(out, open(ROOT + "/.rev/dispatch_all.json", "w"), indent=1)
with open(ROOT + "/.rev/dispatch_all.txt", "w") as f:
    for e in out:
        f.write("### %s  vt=%08X  s40=%08X(%s)  s43=%08X(%s)  s48=%08X  s50=%08X\n" % (
            e["cls"], e["vt"], e["s40"], e.get("s40_n", "-"), e["s43"], e.get("s43_n", "-"),
            e["s48"], e["s50"]))
        for k in ("s40", "s43"):
            if k + "_t" in e:
                f.write("  [%s] %s\n" % (k, e[k + "_fn"]))
                for op in sorted(e[k + "_t"], key=opkey):
                    t = e[k + "_t"][op]
                    f.write("    %-8s %-46s %s%s%s\n" % (
                        op, t["h"] or "(inline)", t["kind"],
                        " cond" if t["cond"] else "", " sub" if t["sub"] else ""))
json.dump({k: net[k] for k in sorted(net, key=opkey)}, open(ROOT + "/.rev/net_opcodes.json", "w"), indent=1)
print(len(out), "classes;", len(net), "opcodes;", sum(len(v) for v in net.values()), "pairs")
