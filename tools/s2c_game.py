#!/usr/bin/env python3
"""Extract in-game S2C layouts from CLogicLayer_Game::sub_A25300 handlers.

Each handler is `sub_Axxxxx(pkt, &out..., ...)` and begins with a run of
payload readers.  The pair

    if (dword_11B696C != 0) { ...u16... } else { ...f32... }

is a compressed/uncompressed coordinate switch, so we keep only the TRUE branch.
"""
import re, json

SRC = "FreeStyleU_DEVM.exe.c"
R = {"C6F0E0": ("u8", 1), "C6F320": ("u8", 1), "C6F140": ("u16", 2),
     "C6F1A0": ("u32", 4), "C6F200": ("u32", 4),
     "C6F260": ("f32", 4), "C6F2C0": ("f32", 4)}

# opcode -> handler, extracted from CLogicLayer_Game::sub_A25300 (see docs/06)
MAP = {}


def bodies():
    data = open(SRC, errors="replace").read()
    bounds = [(m.start(), m.group(1)) for m in
              re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
    bounds.append((len(data), None))
    return {bounds[i][1]: data[bounds[i][0]:bounds[i + 1][0]] for i in range(len(bounds) - 1)}


def trim(body, var):
    m = re.search(r"^([ \t]*)if \( dword_11B6\w+ != 0 \)[ \t]*$", body, re.M)
    if not m:
        return body
    ind = m.group(1)
    e = re.search(r"^" + ind + r"else[ \t]*$", body[m.end():], re.M)
    if not e:
        return body
    return body[:m.end() + e.start()]


def main():
    B = bodies()
    disp = B["00A25300"]
    # walk the first switch (opcodes 1001..1242) - collect case -> handler
    seg = disp[disp.find("v32 -= 1001;"):]
    seg = seg[:seg.find("default:")]
    cur = None
    for line in seg.split("\n"):
        m = re.match(r"\s*case (\d+):", line)
        if m:
            cur = int(m.group(1)) + 1001
            MAP[cur] = None
            continue
        h = re.search(r"\b(sub_[0-9A-F]{6})\(", line)
        if h and cur and MAP.get(cur) is None:
            MAP[cur] = h.group(1)
    out = {}
    for op, h in sorted(MAP.items()):
        if not h:
            continue
        b = B.get(h[4:].upper().join(["00", ""])) or B.get("00" + h[4:].upper())
        if not b:
            continue
        t = trim(b, "x")
        fields = []
        for m in re.finditer(r"sub_(C6F[0-9A-F]{3})\(", t):
            k = m.group(1)
            if k in R:
                fields.append(R[k][0])
        out[op] = {"handler": h, "fields": fields, "n": len(fields)}
    json.dump(out, open("tools/s2c_game.json", "w"), indent=1)
    for op in sorted(out):
        print(op, out[op]["handler"], " ".join(out[op]["fields"]))


main()
