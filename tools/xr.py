#!/usr/bin/env python3
"""Helper: extract decompiled functions from FreeStyleU_DEVM.exe.c by address or name."""
import sys, re, os
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "FreeStyleU_DEVM.exe.c")

def build_index():
    idx = {}
    order = []
    with open(SRC, "r", errors="replace") as f:
        pos = 0
        for line in f:
            if line.startswith("//----- ("):
                m = re.match(r"//----- \(([0-9A-Fa-f]{8})\)", line)
                if m:
                    idx[int(m.group(1), 16)] = pos
                    order.append(int(m.group(1), 16))
            pos += len(line)
    return idx, order

def main():
    idx, order = build_index()
    reg = re.compile(sys.argv[1], re.I)
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    hits = []
    with open(SRC, "r", errors="replace") as f:
        data = f.read()
    for i, a in enumerate(order):
        start = idx[a]
        end = idx[order[i+1]] if i+1 < len(order) else len(data)
        body = data[start:end]
        if a if sys.argv[1].startswith("0x") else True:
            pass
        if sys.argv[1].startswith("0x") and a == int(sys.argv[1],16):
            hits.append(body); break
        if not sys.argv[1].startswith("0x") and reg.search(body):
            hits.append(body)
    for b in hits[:n]:
        print(b)

main()
