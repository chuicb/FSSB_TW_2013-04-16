#!/usr/bin/env python3
"""Extract C2S packet layouts (build-side), de-duplicating the
`if (dword_11B6xxxx) {...u16...} else {...f32...}` compressed/uncompressed pair
by keeping only the TRUE branch.

Usage: python3 tools/build_fields.py > tools/build_fields.json
"""
import re, json

SRC = "FreeStyleU_DEVM.exe.c"
W = {
    "C6F680": ("u8", 1), "C6F640": ("u8", 1), "C6F8C0": ("u8", 1), "C6F320": ("u8", 1),
    "C6F5C0": ("u16", 2), "C6F600": ("u16", 2), "C6F140": ("u16", 2),
    "C6F780": ("u32", 4), "C6F800": ("u32", 4), "C6F740": ("u32", 4),
    "C6F6C0": ("u32", 4), "C6F700": ("u32", 4), "C6F7C0": ("u32", 4),
    "C6F1A0": ("u32", 4), "C6F200": ("u32", 4),
    "C6F880": ("f32", 4), "C6F840": ("f32", 4), "C6F260": ("f32", 4), "C6F2C0": ("f32", 4),
}
R = {
    "C6F0E0": ("u8", 1), "C6F320": ("u8", 1),
    "C6F140": ("u16", 2),
    "C6F1A0": ("u32", 4), "C6F200": ("u32", 4),
    "C6F260": ("f32", 4), "C6F2C0": ("f32", 4),
}


def trim_branch_old(body):
    """Cut the body at the `else` matching the first `if ( dword_11B6...`."""
    m = re.search(r"^([ \t]*)if \( dword_11B6\w+ != 0 \)[ \t]*$", body, re.M)
    if not m:
        return body
    ind = m.group(1)
    e = re.search(r"^" + ind + r"else[ \t]*$", body[m.end():], re.M)
    if not e:
        return body
    return body[:m.end() + e.start()]


def trim_branch(body):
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


def scan(body, table, var):
    out = []
    pat = re.compile(r"sub_(C6F[0-9A-F]{3})\(\s*(?:\(\s*\w+\s*\*?\s*\)\s*)?" + re.escape(var) + r"\s*,\s*([^;]{0,90})\);")
    for mm in pat.finditer(body):
        a = mm.group(1)
        if a in table:
            t, sz = table[a]
            out.append({"t": t, "sz": sz, "arg": mm.group(2).strip()[:70], "f": "sub_" + a})
    return out


def main():
    data = open(SRC, errors="replace").read()
    bounds = [(m.start(), m.group(1)) for m in
              re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
    bounds.append((len(data), None))
    build, parse = [], []
    for i in range(len(bounds) - 1):
        body = data[bounds[i][0]:bounds[i + 1][0]]
        fn = body.split("\n")[1][:120]
        for m in re.finditer(r"possible_ctor_or_dtor_0\(\s*(\w+)\s*,\s*(\d+)\s*\)", body):
            var, op = m.group(1), int(m.group(2))
            tail = trim_branch(body[m.end():])
            f = scan(tail, W, var)
            snd = re.search(r"(sub_[0-9A-F]{6})\(\s*[^;]{0,60}?" + re.escape(var) + r"\s*[,)]", tail)
            build.append({"op": op, "addr": bounds[i][1], "fn": fn,
                          "fields": f, "size": sum(x["sz"] for x in f),
                          "send": snd.group(1) if snd else None})
    json.dump(build, open("tools/build_fields.json", "w"), indent=1)
    print("build sites:", len(build), "ops:", len(set(e["op"] for e in build)),
          "with fields:", sum(1 for e in build if e["fields"]))


main()
