#!/usr/bin/env python3
"""Extract C2S packet layouts.

Pattern (discovered 2016?/no -- see docs/05):
    CPacketComposer::possible_ctor_or_dtor_0(vN, <op>);
    sub_C6F800(vN, a2);        <- writer, order == wire order
    ...
    sub_A1A8D0(this, vN, 1);   <- send

Writers (from sub_C6F4C0..sub_C6F540 family, verified in docs/01-transport.md):
    C6F680 C6F8C0 C6F640  -> u8   (1)
    C6F5C0 C6F600         -> u16  (2)
    C6F780 C6F800 C6F740 C6F6C0 C6F700 C6F7C0 -> u32 (4)
    C6F880 C6F840         -> f32  (4)
    C6F050                        -> blob copy (len,ptr)
"""
import re, json, sys

SRC = "FreeStyleU_DEVM.exe.c"
W = {
    "C6F680": ("u8", 1), "C6F640": ("u8", 1), "C6F8C0": ("u8", 1), "C6F320": ("u8", 1),
    "C6F5C0": ("u16", 2), "C6F600": ("u16", 2), "C6F140": ("u16", 2),
    "C6F780": ("u32", 4), "C6F800": ("u32", 4), "C6F740": ("u32", 4),
    "C6F6C0": ("u32", 4), "C6F700": ("u32", 4), "C6F7C0": ("u32", 4),
    "C6F1A0": ("u32", 4), "C6F200": ("u32", 4),
    "C6F880": ("f32", 4), "C6F840": ("f32", 4), "C6F260": ("f32", 4), "C6F2C0": ("f32", 4),
}


def main():
    data = open(SRC, errors="replace").read()
    bounds = [(m.start(), m.group(1)) for m in
              re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", data, re.M)]
    bounds.append((len(data), None))
    out = []
    for i in range(len(bounds) - 1):
        body = data[bounds[i][0]:bounds[i + 1][0]]
        for m in re.finditer(r"possible_ctor_or_dtor_0\(\s*(\w+)\s*,\s*(\d+)\s*\)", body):
            var, op = m.group(1), int(m.group(2))
            tail = body[m.end():]
            fields = []
            for w in re.finditer(r"sub_(C6F[0-9A-F]{3})\(\s*(?:\(\w+\s*\*?\)\s*)?" + re.escape(var) + r"\s*,\s*([^;]{0,90})\);", tail):
                a = w.group(1)
                if a in W:
                    t, sz = W[a]
                    fields.append({"t": t, "sz": sz, "arg": w.group(2).strip()[:70],
                                   "reader": "sub_" + a})
                elif a == "C6F050":
                    fields.append({"t": "blob", "sz": 0, "arg": w.group(2).strip()[:70]})
            # find the send call
            snd = re.search(r"(sub_[0-9A-F]{6})\(\s*[^;]{0,60}?" + re.escape(var) + r"\s*[,)]", tail)
            out.append({
                "op": op, "addr": bounds[i][1],
                "fn": body.split("\n")[1][:110],
                "fields": fields,
                "send": snd.group(1) if snd else None,
            })
    json.dump(out, open("tools/c2s_build.json", "w"), indent=1)
    print("sites:", len(out), "ops:", len(set(e["op"] for e in out)),
          "with fields:", sum(1 for e in out if e["fields"]))


main()
