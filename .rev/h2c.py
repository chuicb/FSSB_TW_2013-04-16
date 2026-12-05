#!/usr/bin/env python3
"""Extract every client->server (H2C) send site.

1) CPacketComposer sites:  CPacketComposer::possible_ctor_or_dtor_0(var, opcode)
   followed by Put* calls -> wire order.
2) raw sites: sub_C6E600(num, len, buf) -> opcode, length expr, buffer, and a
   best-effort field walk of the stack buffer.
"""
import pickle, re, sys, json, bisect
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CFILE = ROOT + "/FreeStyleU_DEVM.exe.c"
funcs = pickle.load(open(ROOT + "/.rev/idx.pkl", "rb"))
fm = {a: (s, e, n) for a, s, e, n in funcs}
starts = [f[1] for f in funcs]
L = open(CFILE, encoding="utf-8", errors="replace").readlines()

PUT = {
    "sub_C6F530": "bytes",
    "sub_C6F580": "u16", "sub_C6F5C0": "u16", "sub_C6F600": "u16",
    "sub_C6F640": "u8", "sub_C6F680": "u8", "sub_C6F8C0": "u8",
    "sub_C6F6C0": "u32", "sub_C6F700": "u32", "sub_C6F740": "u32",
    "sub_C6F780": "u32", "sub_C6F7C0": "u32", "sub_C6F800": "u32",
    "sub_C6F840": "f32", "sub_C6F880": "f32",
}
CTOR = re.compile(r"CPacketComposer::possible_ctor_or_dtor_0\(\s*([^,]+?)\s*,\s*(.+?)\s*\)\s*;")
PUTRE = re.compile(r"\b(sub_C6F[0-9A-F]{3})\(\s*([^,]+?)\s*(?:,\s*(.*))?\)\s*;")
SEND = re.compile(r"\bsub_C6E600\(\s*(.+?)\s*,\s*(.+?)\s*,\s*(.+?)\s*\)\s*;")
CALL = re.compile(r"^([A-Za-z_]\w*(?:::\w+)*)\s*\(\s*(.*?)\s*\)\s*;")
END = re.compile(r"CPacketComposer::possible_ctor_or_dtor_2|possible_ctor_or_dtor_1\(")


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


def fn_of(i):
    k = bisect.bisect_right(starts, i) - 1
    return funcs[k][0] if k >= 0 else "?"


def composer_sites():
    res = []
    for i, l in enumerate(L, 1):
        m = CTOR.search(l)
        if not m:
            continue
        var, op = m.group(1), m.group(2)
        seq = []
        for j in range(i, min(i + 220, len(L))):
            st = L[j].strip()
            if j > i and END.search(st):
                break
            pm = PUTRE.search(st)
            if pm and pm.group(1) in PUT and re.sub(r"^\(\w+\)\s*", "", pm.group(2)) == var:
                kind = PUT[pm.group(1)]
                rest = pm.group(3) or ""
                if kind == "bytes":
                    a = split_args(rest)
                    seq.append("bytes(%s, %s)" % (a[0] if a else "?", a[1] if len(a) > 1 else "?"))
                else:
                    seq.append("%s(%s)" % (kind, rest))
                continue
            # composer handed to another function
            cm = CALL.match(st)
            if cm and re.search(r"\b" + re.escape(var) + r"\b", cm.group(2) or ""):
                seq.append("-> %s(%s)" % (cm.group(1), cm.group(2)[:60]))
                if not cm.group(1).startswith("sub_C6F"):
                    break
            # reassignment of the composer variable to another composer
            if re.match(r"^" + re.escape(var) + r"\s*=\s*", st):
                break
        res.append(dict(line=i, fn=fn_of(i), var=var, op=op, seq=seq))
    return res


def raw_sites():
    res = []
    for i, l in enumerate(L, 1):
        m = SEND.search(l)
        if not m:
            continue
        args = split_args(l[m.start() + len("sub_C6E600("):])
        if len(args) < 3:
            continue
        res.append(dict(line=i, fn=fn_of(i), op=args[0], len=args[1], buf=args[2], text=l.strip()[:160]))
    return res


if __name__ == "__main__":
    cs = composer_sites()
    rs = raw_sites()
    json.dump(dict(composer=cs, raw=rs), open(ROOT + "/.rev/h2c.json", "w"), indent=1)
    ops = {}
    for c in cs:
        ops.setdefault(c["op"], []).append(c)
    lit = [o for o in ops if re.match(r"^\d+$", o)]
    print("composer sites:", len(cs), "distinct opcodes:", len(ops), "literal:", len(lit))
    print("raw sites:", len(rs))
    rops = {}
    for r in rs:
        rops.setdefault(r["op"], []).append(r)
    rlit = [o for o in rops if re.match(r"^\d+$", o)]
    print("raw distinct opcodes:", len(rops), "literal:", len(rlit))
    with open(ROOT + "/.rev/h2c_composer.txt", "w") as f:
        for o in sorted(lit, key=int):
            for c in ops[o]:
                f.write("%-6s fn=%s L%d  %s\n" % (o, c["fn"], c["line"], " ".join(c["seq"])[:400]))
    with open(ROOT + "/.rev/h2c_raw.txt", "w") as f:
        for o in sorted(rlit, key=int):
            for r in rops[o]:
                f.write("%-6s fn=%s L%d len=%s buf=%s\n" % (o, r["fn"], r["line"], r["len"], r["buf"]))
