#!/usr/bin/env python3
"""List call sites (with 25 lines of context) of a given sub_XXXX."""
import re,sys
SRC="FreeStyleU_DEVM.exe.c"
data=open(SRC,errors="replace").read()
bounds=[(m.start(), m.group(1)) for m in re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
bounds.append((len(data),None))
target=sys.argv[1]; ctx=int(sys.argv[2]) if len(sys.argv)>2 else 6
limit=int(sys.argv[3]) if len(sys.argv)>3 else 200
n=0
for i in range(len(bounds)-1):
    body=data[bounds[i][0]:bounds[i+1][0]]
    # function header line
    hdr=[l for l in body.split("\n")[:6] if not l.strip().startswith("//")]
    if re.search(r"\b%s\s*\("%target, body):
        if re.search(r"^(?:[a-zA-Z_].*?)\b%s\s*\("%target, body, re.M) and "(00" in body[:200] and body.count("\n")<6:
            continue
        lines=body.split("\n")
        for j,l in enumerate(lines):
            if re.search(r"\b%s\s*\("%target,l) and not l.strip().startswith("//") and not re.match(r"\s*(int|void|char|bool|_DWORD|_BYTE|unsigned|BOOL|float|double|size_t|_WORD)\b", l):
                print(f"--- in {bounds[i][1]}: {hdr[0].strip()[:110]}")
                print("\n".join(lines[max(0,j-ctx):j+ctx]))
                n+=1
                if n>limit: sys.exit()
