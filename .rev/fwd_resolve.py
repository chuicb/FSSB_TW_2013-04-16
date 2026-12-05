#!/usr/bin/env python3
"""Resolve C2H handlers that forward the raw payload to a sub-layer:
   handler -> vt[44](mgr, layer_id) -> layer->vt[160](internal_opcode, buf, len)
   layer_id -> class (CGameFactoryImp::sub_59B7B0 switch)
   class + internal_opcode -> slot-40 handler (dispatch_all.json s40_t)
   handler -> payload layout (c2h_layouts.json / c2h.extract_follow)
"""
import json, re, sys, pickle
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R = ROOT + "/.rev/"
idmap = {int(k): v for k, v in json.load(open(R + "layer_ids.json")).items()}
disp = {e["cls"]: e for e in json.load(open(R + "dispatch_all.json"))}
lay = json.load(open(R + "c2h_layouts.json"))
fwd = json.load(open(R + "c2h_forward.json"))
import c2h

def hkey(name):
    if isinstance(name, dict):          # all_dispatch2.py stores handlers as dicts;
        # rebuild the string form the first all_dispatch.py produced ("sub_X" / "sub_X (cond)"),
        # so that conditional / non-sub_ first calls keep falling through to the inline case
        name = (name.get("h") or "") + (" (cond)" if name.get("cond") else "")
    m = re.match(r"^(?:sub_|unknown_libname_\d+)", name or "")
    if name and name.startswith("sub_"):
        return name[4:].rjust(8, "0")
    return None

MANUAL = {
    ("CInterfaceLayer_PopupPaper", "0"): "u8 subop bytes[15]",
    ("CInterfaceLayer_PopupPaper", "2"): "bytes[15]",
    ("CInterfaceLayer_PopupClub", "1"): "u8 count {bytes[15] u8 u8 u8 u8 u16}xcount",
    ("CInterfaceLayer_PopupClub", "2"): "u32 u32 u32",
    ("CInterfaceLayer_VSLobby", "998"): "",   # see MANUAL_NOTE
    ("CInterfaceLayer_GroupBattleList", "1"): "u32 subop; subop0: u32; subop1: u32 bytes[15] u32 u32 u32 u8 u32 u32 u32 u8 u32 u32 u32 bytes[15] u32",
    ("CInterfaceLayer_PopupNoticeMaxLevel", "10001"): "u8 count {u8 u32 u32}xcount",
    # CInterfaceLayer_Result::sub_7FE1C0 remaps internal opcodes 9/10 to 1/2 and parses them inline;
    # every other internal opcode goes through sub_7FF510 (general handler, same switch shape).
    ("CInterfaceLayer_Result", "2"): ("u16 flag; if flag==1: u32 u16 u16 bytes[33] u16 n1 {bytes[15] u16x6 u32}xn1 bytes[33] u16 n2 {bytes[15] u16x6 u32}xn2; "
        "else: u16 u16 [bytes[33] if iop==2] u16 n1 {bytes[15] u16x6 u32}xn1 [bytes[33] if iop==2] u16 n2 {bytes[15] u16x6 u32}xn2 "
        "and if flag!=0: u16 u16 {u32x10}x3 u32 u32 u32 u8 [if u8!=0: u32 u32 u32 u32 n3 {u16 u16}xn3] "
        "[if dword_11B6A90!=0: u32 u32 u32 u32 u8 [if u8!=0: u32 u32]] bytes[15] bytes[15] u32 u32; "
        "then u16x5 {u16x5}x4"),
    ("CInterfaceLayer_Result", "9"): ("u16 flag [u32 if flag==1] u16 u16 u16 n1 {bytes[15] u16x6}xn1 u16 n2 {bytes[15] u16x6}xn2 "
        "[if flag!=0: u16 u16 u32 u16x9 u32 u16x9 u32 u32 u32 u8 [if u8!=0: u32 u32 u32 u32 n3 {u16 u16}xn3] bytes[15] bytes[15] u32] "
        "u16x5 {u16x5}x4"),
    ("CInterfaceLayer_Game", "28"): "",      # see MANUAL_NOTE
    ("CInterfaceLayer_Game", "58"): "",      # see MANUAL_NOTE
    ("CInterfaceLayer_VSLobby", "2"): "u32",
    ("CInterfaceLayer_Loading", "4"): "",    # see MANUAL_NOTE
    # s40 op 0 = u32 sub-opcode switch (case 0 itself only calls sub_60B050(this + 188));
    # same string as the main table's own entry for UserListClub s40 op 0
    ("CInterfaceLayer_UserListClub", "0"): ("u32 bytes[15] u32 u32 u32 u8 u32 u32 u32 u8 u32 u32 bytes[15] {u32 u32 u8}x? bytes[15] | "
        "sub 1: bytes[15] u32 u32 u32 u8 u32 u32 u32 u8 u32 u32; sub 2: bytes[15] {u32 u32 u8}x?; sub 3: bytes[15]"),
}
# targets whose payload is NOT parsed from the network: empty layout + a note
MANUAL_NOTE = {
    ("CInterfaceLayer_VSLobby", "998"): "target builds its 1-byte payload locally; nothing is read from the network",
    ("CInterfaceLayer_Game", "28"): "payload not parsed: sub_69D690 force-out",
    ("CInterfaceLayer_Game", "58"): "payload not parsed: sub_6881D0 disconnect/relay",
    ("CInterfaceLayer_Loading", "4"): "payload not parsed",
    ("CInterfaceLayer_UserListClub", "0"): "u32 sub-opcode; sub 0 reads nothing more; sub 2 reads u32 u32 u8 only when the 15-byte name matches a local entry",
}
out = {}
miss = []
for fn, (lid, iop) in sorted(fwd.items()):
    cls = idmap.get(lid, "?")
    e = disp.get(cls)
    target = None
    if e:
        target = (e.get("s40_t") or {}).get(str(iop))
        if isinstance(target, dict):
            h = target.get("h") or ""
            m = re.match(r"^(sub_[0-9A-F]+) \(via LABEL_\d+\)$", h)   # disp2 followed a `goto LABEL_N`
            if m:
                target = m.group(1)
            else:
            # only a direct, unconditional call that receives the payload (a3) / length (a4)
            # is a real handler; anything else falls through to the inline case extraction
                if h.startswith("sub_") and not target.get("cond") and re.search(r"\b(?:a3|a4)\b", target.get("line") or ""):
                    target = h
                else:
                    target = None
    rec = dict(layer=lid, cls=cls, iop=iop, s40_fn=e.get("s40_fn") if e else None,
               target=target, ops=lay.get(fn, {}).get("ops", []))
    k = hkey(target) if target else None
    if k and k in lay and lay[k]["layout"]:
        rec["layout"] = lay[k]["layout"]
        rec["via"] = lay[k].get("via", "")
        rec["how"] = "handler " + k
    elif k:
        r = c2h.extract_follow(k)
        if r and c2h.render(r["seq"]):
            rec["layout"] = c2h.render(r["seq"])
            rec["via"] = r.get("via", "")
            rec["how"] = "handler " + k
    if not rec.get("layout") and rec["s40_fn"]:
        import c2hcase
        r = c2hcase.extract_case_follow(rec["s40_fn"], iop)
        if r:
            rec["layout"] = c2h.render(r["seq"])
            rec["how"] = "inline case " + rec["s40_fn"]
            if r.get("via"):
                rec["via"] = r["via"]
            rec["notes"] = r["notes"][:3]
    man = MANUAL.get((cls, str(iop)))
    if man is not None:
        rec["layout"] = man
        rec["how"] = "manual"
    note = MANUAL_NOTE.get((cls, str(iop)))
    if note is not None:
        if not rec.get("layout"):
            rec["layout"] = ""
        rec["how"] = "manual"
        rec["notes"] = list(rec.get("notes") or []) + [note]
    if not rec.get("layout"):
        miss.append((fn, lid, cls, iop, target))
    out[fn] = rec
json.dump(out, open(R + "c2h_forward_resolved.json", "w"), indent=1)
print("forward handlers:", len(out), "resolved layout:", sum(1 for v in out.values() if v.get("layout")))
seen = set()
for fn, lid, cls, iop, target in miss:
    key = (cls, iop, str(target))
    if key in seen: continue
    seen.add(key)
    print("  MISS %-42s iop=%-6s s40=%s target=%s" % (cls, iop, out[fn]["s40_fn"], target))
