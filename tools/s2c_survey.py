#!/usr/bin/env python3
"""Survey every S2C handler reachable from the four main dispatchers and
report *how* it consumes its payload.

Three consumption styles exist in this client:

  A) `sub_C6F0E0/140/1A0/260/2C0/320/080(pkt, ...)` — packet-decomposer style.
     Source order == wire order.  (games, PG, quest, minigame)
  B) `int *a2` + `a2[N]` / `*a2` — handler receives a raw pointer and grabs
     fixed offsets.  Max index + 1 gives the dword count.
  C) pure forwarding — handler re-dispatches to a UI object
     (`vtbl+172` / `sub_A93EC0` …), so the real parser is elsewhere.

Output: tools/s2c_survey.json
"""
import re, json

SRC = "FreeStyleU_DEVM.exe.c"
READERS = ("C6F0E0", "C6F320", "C6F140", "C6F1A0", "C6F200", "C6F260", "C6F2C0", "C6F080")
RSZ = {"C6F0E0": ("u8", 1), "C6F320": ("u8", 1), "C6F140": ("u16", 2),
       "C6F1A0": ("u32", 4), "C6F200": ("u32", 4), "C6F260": ("f32", 4),
       "C6F2C0": ("f32", 4), "C6F080": ("blob", 0)}


def load():
    d = open(SRC, errors="replace").read()
    b = [(m.start(), m.group(1)) for m in
         re.finditer(r"^//----- \(([0-9A-F]{8})\) -+$", d, re.M)]
    b.append((len(d), None))
    return {b[i][1]: d[b[i][0]:b[i + 1][0]] for i in range(len(b) - 1)}


def trim(body):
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


def sig_params(body):
    i = body.find("(", body.find(")"))
    depth = 0
    for j in range(i, len(body)):
        if body[j] == "(":
            depth += 1
        elif body[j] == ")":
            depth -= 1
            if depth == 0:
                break
    inner = body[i + 1:j]
    parts, depth, cur = [], 0, ""
    for ch in inner:
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    out = []
    for p in parts:
        m = re.search(r"([\w\s\*]+?)\s+(\*?\s*\w+)\s*$", p.strip())
        if m:
            out.append((m.group(1).strip(), m.group(2).replace(" ", "")))
    return out


def survey(body, op):
    params = sig_params(body)
    payload = (params[1][1] if len(params) > 1 else (params[0][1] if params else "")).lstrip("*") or None
    ptype = params[1][0] if len(params) > 1 else (params[0][0] if params else "")
    t = trim(body)

    # style A
    fields = []
    if payload:
        for m in re.finditer(r"sub_(C6F[0-9A-F]{3})\(\s*" + re.escape(payload) +
                             r"\s*,\s*([^;]{0,60})\);", t):
            if m.group(1) in RSZ:
                ty, sz = RSZ[m.group(1)]
                fields.append({"t": ty, "sz": sz, "a": m.group(2).strip()[:40]})

    # style B
    dwords = 0
    if payload:
        idx = [int(x) for x in re.findall(r"\b" + re.escape(payload) + r"\[(\d+)\]", t)]
        if idx:
            dwords = max(idx) + 1
        if re.search(r"(?<![\w>\]])\*" + re.escape(payload) + r"(?![\w\[])", t):
            dwords = max(dwords, 1)

    # style C: forwarding calls that take the payload
    fwd = []
    if payload:
        for m in re.finditer(r"\b(sub_[0-9A-F]{6})\([^;]{0,80}?" + re.escape(payload) + r"\s*[,)]", t):
            if m.group(1) not in fwd:
                fwd.append(m.group(1))

    return {"payload_param": payload, "ptype": ptype,
            "fields": fields, "size": sum(f["sz"] for f in fields),
            "dwords": dwords, "forward": fwd[:3]}


def main():
    B = load()
    m = json.load(open("tools/map_A60CD0.json"))
    out = {}
    for op, call, addr, strs in m:
        if not addr:
            continue
        body = B.get(addr)
        if not body:
            continue
        r = survey(body, op)
        r["addr"] = addr
        r["strs"] = strs.split(" ; ")[:4] if strs else []
        r["fwd_ui"] = "LABEL_133" in call
        out[op] = r
    # game-side (sub_A25300)
    g = {}
    if "tools/s2c_game.json" in __import__("os").listdir("tools"):
        g = json.load(open("tools/s2c_game.json"))
    json.dump({"lobby": out, "game": g}, open("tools/s2c_survey.json", "w"), indent=1)

    a = sum(1 for v in out.values() if v["fields"])
    b = sum(1 for v in out.values() if v["dwords"] and not v["fields"])
    print(f"lobby handlers {len(out)}: styleA={a} styleB={b} other={len(out)-a-b}")


main()
