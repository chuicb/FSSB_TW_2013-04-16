#!/usr/bin/env python3
"""Produce a full layout table for C2S builders and in-game S2C parsers.

For builders: writers in source order == wire order; each writer's 2nd argument
is a function parameter, and the parameter name/type from the signature gives a
first hint at semantics.

For parsers: readers in source order == wire order; each reader's 2nd argument
is the destination, which is one of the handler's output parameters.
"""
import re, json

SRC = "FreeStyleU_DEVM.exe.c"
W = {"C6F680": "u8", "C6F640": "u8", "C6F8C0": "u8", "C6F320": "u8",
     "C6F5C0": "u16", "C6F600": "u16", "C6F140": "u16",
     "C6F780": "u32", "C6F800": "u32", "C6F740": "u32", "C6F6C0": "u32",
     "C6F700": "u32", "C6F7C0": "u32", "C6F1A0": "u32", "C6F200": "u32",
     "C6F880": "f32", "C6F840": "f32", "C6F260": "f32", "C6F2C0": "f32"}
SZ = {"u8": 1, "u16": 2, "u32": 4, "f32": 4}


def load():
    data = open(SRC, errors="replace").read()
    bounds = [(m.start(), m.group(1)) for m in
              re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
    bounds.append((len(data), None))
    return {bounds[i][1]: data[bounds[i][0]:bounds[i + 1][0]] for i in range(len(bounds) - 1)}


def sig_params(body):
    """Return {name: type} for the function signature."""
    i = body.find("{")
    head = body[:i]
    out = {}
    for m in re.finditer(r"([A-Za-z_][\w:<>,\s\*]*?)\s+(\*{0,2}\s*)(a\d+|\w+)\s*(?:,|\))", head):
        t = m.group(1).strip()
        if t.endswith("__thiscall") or t.endswith("__stdcall") or t.endswith("__cdecl"):
            continue
        out[m.group(3)] = (t + " " + m.group(2)).strip()
    return out


def trim(body):
    """Drop the `else { ... }` branch of the compressed/uncompressed switch."""
    out = body
    while True:
        m = re.search(r"^([ \t]*)else[ \t]*\n\1\{", out, re.M)
        if not m:
            return out
        # find matching close brace of the else block
        i = out.index("{", m.start())
        depth = 0
        for j in range(i, len(out)):
            if out[j] == "{":
                depth += 1
            elif out[j] == "}":
                depth -= 1
                if depth == 0:
                    break
        # also skip trailing newline
        k = j + 1
        while k < len(out) and out[k] in " \t":
            k += 1
        if k < len(out) and out[k] == "\n":
            k += 1
        out = out[:m.start()] + out[k:]


def fields(body, table, var, skip_if=False):
    """Collect writer/reader calls in source order.

    Reads come first (so they are the wire order); then application code that
    writes back into the same composer buffer is skipped.  `skip_if` drops
    everything after the first `if ( dword_... )` guard for the S2C handlers.
    """
    out = []
    pat = re.compile(r"sub_(C6F[0-9A-F]{3})\(\s*(?:\(\s*[\w:]+\s*\*?\s*\)\s*)?" +
                     re.escape(var) + r"\s*,\s*([^;]{0,90})\);")
    for m in pat.finditer(body):
        k = m.group(1)
        if k in table:
            out.append({"t": table[k], "sz": SZ[table[k]], "a": m.group(2).strip()[:60]})
        if skip_if and "C6F0" in k[:4] and k in ("C6F080",):
            break
    return out


def main():
    B = load()
    builders, parsers = [], []
    for a, body in B.items():
        pnames = sig_params(body)
        for m in re.finditer(r"possible_ctor_or_dtor_0\(\s*(\w+)\s*,\s*(\d+)\s*\)", body):
            var, op = m.group(1), int(m.group(2))
            f = fields(trim(body[m.end():]), W, var)
            builders.append({"op": op, "addr": a, "fn": body.split("\n")[1][:100],
                             "fields": [dict(x, p=pnames.get(x["a"], "")) for x in f],
                             "size": sum(x["sz"] for x in f)})
    # in-game S2C
    disp = B["00A25300"]
    seg = disp[disp.find("v32 -= 1001;"):]
    seg = seg[:seg.find("default:")]
    cur, hmap = None, {}
    for line in seg.split("\n"):
        m = re.match(r"\s*case (\d+):", line)
        if m:
            cur = int(m.group(1)) + 1001
            continue
        h = re.search(r"\b(sub_[0-9A-F]{6})\(", line)
        if h and cur and cur not in hmap:
            hmap[cur] = h.group(1)
    for op, h in sorted(hmap.items()):
        body = B.get("00" + h[4:])
        if not body:
            continue
        pn = sig_params(body)
        f = fields(trim(body), W, "a1")
        parsers.append({"op": op, "hdl": h, "fn": body.split("\n")[1][:100],
                        "fields": [dict(x, p=pn.get(x["a"], "")) for x in f],
                        "size": sum(x["sz"] for x in f)})
    json.dump({"builders": builders, "parsers": parsers},
              open("tools/layout.json", "w"), indent=1)
    print("builders", len(builders), "parsers", len(parsers))


main()
