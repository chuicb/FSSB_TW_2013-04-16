#!/usr/bin/env python3
"""`Src`-walker extractor.

Many VSLobby / interface-layer S2C handlers do NOT use the packet-decomposer
helpers (`sub_C6F0E0` …).  Instead they walk a raw pointer manually:

    Src = a2;            v144 = *a2;              Src = a2 + 1;
    v133 = *(void **)Src; Src = (char *)Src + 4;

This tool replays those statements **in source order** and turns them into a
field list:  [{off, size, kind, stmt}].

Caveats (documented in docs/04):
  * branches are ignored — a read that only happens in one `if` arm shows up as
    if it were unconditional; the tool records the enclosing branch depth so the
    reader can judge.
  * size comes from the cast (`_BYTE`=1, `_WORD`=2, `_DWORD`/`void*`=4,
    `float`=4, `memcpy(.., N)`=N, `strcpy`/`strlen`=variable).

Usage:  python3 tools/walker.py 0x00A6A040
        python3 tools/walker.py --all      (dumps every handler in lobby_fields.json)
"""
import re
import sys
import json

M32 = r"(?:_DWORD|int|unsigned int|void|void \*|_DWORD \*|int \*|float)"

SZ = {"_BYTE": 1, "char": 1, "bool": 1, "_WORD": 2,
      "unsigned __int16": 2, "short": 2, "__int16": 2,
      "_DWORD": 4, "int": 4, "unsigned int": 4, "float": 4,
      "void": 4, "void *": 4, "_DWORD *": 4, "int *": 4, "double": 8}


def load():
    d = open("FreeStyleU_DEVM.exe.c", errors="replace").read()
    b = [(m.start(), m.group(1)) for m in
         re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", d, re.M)]
    b.append((len(d), None))
    return {b[i][1]: d[b[i][0]:b[i + 1][0]] for i in range(len(b) - 1)}


def base_size(body, arg="a2"):
    """Size of `*arg` — 1 for char*, 4 for int*/_DWORD*/void*."""
    sig = body[:body.find("\n{")]
    m = re.search(r"([\w\s]+?)\s*\*\s*" + arg + r"\s*[,)]", sig)
    if not m:
        return 1
    t = m.group(1).strip()
    return 4 if t.split()[-1] in ("int", "_DWORD", "void", "unsigned", "__int32") else 1


def walk(body, arg="a2"):
    """Return [(offset, size, kind, indent, text)] in source order."""
    BS = base_size(body, arg)
    out = []
    cur = None
    pending = False
    depth = 0
    for raw in body.split("\n"):
        line = raw.strip()
        depth += line.count("{") - line.count("}")
        # cursor assignment
        m = re.match(r"Src\s*=\s*" + arg + r"\s*;\s*$", line)
        if m:
            cur = 0
            continue
        m = re.match(r"Src\s*=\s*\(\s*(?:const\s+)?(?:char|void)\s*\*\s*\)\s*" + arg + r"\s*\+\s*(\d+)", line)
        if m:                       # explicit byte cast → byte offset, no scaling
            cur = int(m.group(1))
            continue
        m = re.match(r"Src\s*=\s*" + arg + r"\s*\+\s*(\d+)", line)
        if m:                       # bare `a2 + K` on a T* → C pointer arithmetic
            cur = int(m.group(1)) * BS
            continue
        m = re.match(r"Src\s*=\s*\(\s*char\s*\*\s*\)\s*Src\s*\+\s*(.+?);", line)
        if m and pending:
            pending = False
            continue
        if m:
            c = m.group(1).strip()
            if cur is not None and c.isdigit():
                cur += int(c)
            else:
                out.append((cur, 0, "advance", depth, c))
                cur = None
            continue
        # loops consume a payload count -> the following read is per-element
        ml = re.match(r"for \(\s*\w+\s*=\s*0\s*;\s*\w+\s*<\s*(\w+)\s*;\s*\+\+\w+\s*\)\s*$", line)
        if ml and cur is not None:
            out.append((cur, 0, "loop[%s]" % ml.group(1), depth, line[:90]))
            continue
        # absolute reads a2 + K
        for mm in re.finditer(r"\*\(\s*(" + M32 + r")\s*\*+\s*\)\s*\(\s*" + arg + r"\s*\+\s*(\d+)\s*\)", line):
            out.append((int(mm.group(2)), SZ.get(mm.group(1).strip(), 0),
                        "read-abs", depth, line[:90]))
        for mm in re.finditer(r"\*\s*" + arg + r"\s*;", line):
            out.append((0, BS, "read", depth, line[:90]))
        m = re.match(r"Src\s*=\s*" + arg + r",?\s*$", line)
        if m:
            cur = 0
            continue
        for mm in re.finditer(r"\b" + arg + r"\[(\d+)\]", line):
            out.append((BS * int(mm.group(1)), BS, "read[]", depth, line[:90]))
        # cursor-relative scalar read
        m = re.search(r"\*\(\s*(?:const\s+)?(" + M32 + r")\s*\*+\s*\)\s*Src", line) or \
            re.search(r"\*\(\s*(?:const\s+)?([\w ]+?)\s*\*+\s*\)\s*Src", line)
        if m and cur is not None:
            out.append((cur, SZ.get(m.group(1).strip(), 0), "read", depth, line[:90]))
            continue
        m = re.search(r"\*\s*Src\s*;", line)
        if m and cur is not None:
            out.append((cur, 1, "read", depth, line[:90]))
            continue
        # variable-length blobs
        m = re.search(r"memcpy\(\s*\w+\s*,\s*(?:\(const char \*\)\s*)?Src\s*,\s*([^)]+)\)", line)
        if m and cur is not None:
            n = m.group(1).strip().rstrip("uUlL")
            if n.startswith("0x"):
                n = str(int(n, 16))
            out.append((cur, int(n) if n.isdigit() else 0,
                        "blob" + ("" if n.isdigit() else "?"), depth, line[:90]))
            cur += int(n) if n.isdigit() else 0
            pending = n.isdigit()
            continue
        m = re.search(r"strcpy\(\s*\w+\s*,\s*(?:\(const char \*\)\s*)?Src\s*\)", line)
        if m and cur is not None:
            out.append((cur, 0, "cstr", depth, line[:90]))
            cur = None
            continue
    return out


def fmt(fields):
    lines = []
    for off, sz, kind, d, txt in fields:
        ind = "  " * max(d - 1, 0)
        lines.append(f"{ind}{off if off is not None else '?':>4}  {sz:>2}  {kind:<8} {txt}")
    return "\n".join(lines)


def main():
    B = load()
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        d = json.load(open("tools/s2c_survey.json"))["lobby"]
        res = {}
        for op, v in sorted(d.items(), key=lambda x: int(x[0])):
            f = walk(B[v["addr"]])
            res[op] = {"addr": v["addr"], "strs": v["strs"],
                       "fields": [dict(off=o, size=s, kind=k, depth=dp, src=t)
                                  for o, s, k, dp, t in f]}
            tot = sum(s for o, s, k, dp, t in f)
            print(f"\n#### op {op}  {v['addr']}  ~{tot}B  {' '.join(v['strs'][:2])[:50]}")
            print(fmt(f))
        json.dump(res, open("tools/walker.json", "w"), indent=1)
        n = sum(1 for v in res.values() if v["fields"])
        print(f"\n\n== {n}/{len(res)} handlers have recoverable field walks")
    elif len(sys.argv) > 1:
        a = sys.argv[1].replace("0x", "").upper()
        print(fmt(walk(B[a])))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
