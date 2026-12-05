#!/usr/bin/env python3
"""Enumerate CInterfaceLayer subclasses and their vtable slots 36/40/43/48/50."""
import re, sys, pickle, struct
import os
import pefile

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

vts = {}      # class -> set(va)
bases = {}    # class -> [bases]
func_cls = {} # func va -> class
cur = None
for i, l in enumerate(L, 1):
    m = vt_re.match(l)
    if m:
        vts.setdefault(m.group(2), set()).add(int(m.group(1), 16))
        continue
    if l.startswith("//----- ("):
        cur = l[8:16]
        continue
    if l.startswith("// [PyClassInformer] virtual method of"):
        m = pci_re.match(l[3:])
        if m and cur:
            cls = m.group(1)
            bs = [b.strip() for b in m.group(3).split(",")]
            bases.setdefault(cls, set()).update(bs)
            func_cls[cur] = cls

# transitive descendants of CInterfaceLayer
def desc(root):
    out = {root}
    changed = True
    while changed:
        changed = False
        for c, bs in bases.items():
            if c in out:
                continue
            if any(b in out for b in bs):
                out.add(c); changed = True
    return out

D = desc("CInterfaceLayer")
pe = pefile.PE(PEF, fast_load=True)
base = pe.OPTIONAL_HEADER.ImageBase
def rd(va, n):
    try:
        return pe.get_data(va - base, n)
    except Exception:
        return None

def slots(va, n=65):
    d = rd(va, n * 4)
    if not d:
        return None
    return list(struct.unpack("<%dI" % n, d))

base_vt = sorted(vts["CInterfaceLayer"])[0]
BS = slots(base_vt)
print("CInterfaceLayer vtable %08X:" % base_vt)
for k in (36, 40, 43, 48, 50):
    print("  slot %d = %08X" % (k, BS[k]))
print()
rows = []
for cls in sorted(D):
    for va in sorted(vts.get(cls, [])):
        S = slots(va)
        if not S:
            continue
        ov = [k for k in (36, 40, 43, 48, 50) if S[k] != BS[k]]
        rows.append((cls, va, S, ov))
print("classes:", len(D), "vtables:", len(rows))
for cls, va, S, ov in rows:
    f43 = fm.get("%08X" % S[43])
    print("%-40s %08X ov=%s  s43=%08X %s  s40=%08X s48=%08X s50=%08X" % (
        cls, va, ",".join(map(str, ov)), S[43], (func_cls.get("%08X" % S[43], "?")), S[40], S[48], S[50]))
