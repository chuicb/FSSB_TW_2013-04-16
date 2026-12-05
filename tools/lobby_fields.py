#!/usr/bin/env python3
"""Extract S2C layouts for CLogicLayer_VSLobby::sub_A60CD0 handlers.

Reads are `sub_C6F0E0(a2, &x)` … in source order == wire order.
The 88 non-forwarding opcodes are listed in tools/lobby_handlers.json
(regenerated from tools/map_A60CD0.json).
"""
import re, json

SRC = "FreeStyleU_DEVM.exe.c"
R = {"C6F0E0": ("u8", 1), "C6F320": ("u8", 1), "C6F140": ("u16", 2),
     "C6F1A0": ("u32", 4), "C6F200": ("u32", 4),
     "C6F260": ("f32", 4), "C6F2C0": ("f32", 4), "C6F080": ("blob", 0)}


def load():
    d = open(SRC, errors="replace").read()
    b = [(m.start(), m.group(1)) for m in
         re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", d, re.M)]
    b.append((len(d), None))
    return {b[i][1]: d[b[i][0]:b[i + 1][0]] for i in range(len(b) - 1)}


def trim(body):
    """Drop `else { ... }` branches of the compressed/uncompressed switch."""
    out = body
    while True:
        m = re.search(r"^([ \t]*)else[ \t]*\n\1\{", out, re.M)
        if not m:
            return out
        i = out.index("{", m.start())
        depth = 0
        for j in range(i, len(out)):
            if out[j] == "{":
                depth += 1
            elif out[j] == "}":
                depth -= 1
                if depth == 0:
                    break
        k = j + 1
        while k < len(out) and out[k] in " \t":
            k += 1
        if k < len(out) and out[k] == "\n":
            k += 1
        out = out[:m.start()] + out[k:]


def main():
    m = json.load(open("tools/map_A60CD0.json"))
    B = load()
    out = {}
    for op, call, addr, strs in m:
        if not addr or "LABEL_133" in call or "LABEL_96" in call:
            continue
        body = B.get(addr)
        if not body:
            continue
        # payload variable is the 2nd arg of the handler
        sig = body[:body.find("{")]
        args = re.findall(r"(a\d+)\s*[,)]", sig)
        var = args[1] if len(args) > 1 else "a2"
        t = trim(body)
        fields = []
        for mm in re.finditer(r"sub_(C6F(?:0E0|320|140|1A0|200|260|2C0|080))\(\s*" +
                              re.escape(var) + r"\s*,\s*([^;]{0,70})\);", t):
            k = mm.group(1)
            if k not in R:
                continue
            ty, sz = R[k]
            fields.append({"t": ty, "sz": sz, "a": mm.group(2).strip()[:50]})
        ss = []
        for s in re.findall(r'"([^"\n]{5,80})"', body):
            if s not in ss:
                ss.append(s)
        out[op] = {"addr": addr, "var": var,
                   "fn": body.split("\n")[1][:110] if "\n" in body else "",
                   "fields": fields, "size": sum(f["sz"] for f in fields),
                   "strs": ss[:8]}
    json.dump(out, open("tools/lobby_fields.json", "w"), indent=1)
    print("handlers:", len(out),
          "with fields:", sum(1 for v in out.values() if v["fields"]))
    for op in sorted(out):
        v = out[op]
        print(f"{op:5d} {v['size']:3d} {v['addr']} {' '.join(f['t'] for f in v['fields'])}"
              f"  {' | '.join(v['strs'][:2])[:70]}")


main()
