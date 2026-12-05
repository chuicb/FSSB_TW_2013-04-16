#!/usr/bin/env python3
"""For every CInterfaceLayer subclass: vtable slots 40/43/48 and the opcode tables
of the slot-43 (ReceivePacket) and slot-40 (ReceivePacket2) overrides."""
import re, json, struct, pefile, pickle, sys
import os
import dispatch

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
cur = None
for l in L:
    m = vt_re.match(l)
    if m:
        vts.setdefault(m.group(2), set()).add(int(m.group(1), 16)); continue
    if l.startswith("//----- ("):
        cur = l[8:16]; continue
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

out = []
for cls in sorted(D):
    for va in sorted(vts.get(cls, [])):
        S = slots(va)
        if not S: continue
        e = dict(cls=cls, vt=va, s40=S[40], s43=S[43], s48=S[48], s50=S[50])
        for k in ("s40", "s43"):
            a = "%08X" % S[int(k[1:])]
            if a in fm:
                r = dispatch.parse(a)
                e[k + "_fn"] = a
                e[k + "_n"] = len(r["table"])
                e[k + "_t"] = {str(kk): vv for kk, vv in r["table"].items()}
        out.append(e)
json.dump(out, open(ROOT + "/.rev/dispatch_all.json", "w"), indent=1)
with open(ROOT + "/.rev/dispatch_all.txt", "w") as f:
    for e in out:
        f.write("### %s  vt=%08X  s40=%08X(%s)  s43=%08X(%s)  s48=%08X\n" % (
            e["cls"], e["vt"], e["s40"], e.get("s40_n", "-"), e["s43"], e.get("s43_n", "-"), e["s48"]))
        for k in ("s40", "s43"):
            if k + "_t" in e:
                f.write("  [%s]\n" % k)
                for op in sorted(e[k + "_t"], key=lambda x: (x == "default", int(x) if x.isdigit() else 0)):
                    f.write("    %-8s %s\n" % (op, e[k + "_t"][op]))
print(len(out), "classes")
