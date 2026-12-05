#!/usr/bin/env python3
"""sub_5ECE70 = the CInterfaceLayer base-class C2H pre-dispatcher (55 opcodes).

   * CInterfaceLayer::sub_5E77E0 (vtable slot 50, the TCP pump) calls it for every
     frame before vt[43]; only layers whose slot 50 calls the base pump reach it
     that way (36 of the 113 classes).
   * CInterfaceLayer_VSLobby::sub_A879E0 (s43) and CInterfaceLayer_Mission::sub_ADC410 (s43)
     call it explicitly before their own switch.
   * CLogicLayer_VSLobby's own pump (sub_A60CD0) routes 15005/15006 to it through
     sub_A70070 (layer 62 = CInterfaceLayer_VSLobby); CLogicLayer_Game*'s pump
     (sub_A28430) routes 1501-1503 and 3514 to it on layers 5 / 52 / 60.

   Layouts come from the same extractor the main merge uses (c2hcase + c2h.render);
   the cases whose handler signature defeats it are listed in MANUAL."""
import json, re
import os
import c2h, c2hcase

HERE = os.path.dirname(os.path.abspath(__file__))

FN = "005ECE70"
body_lines = [l.rstrip("\n") for l in c2h.lines[c2h.fnmap[FN][0] - 1:c2h.fnmap[FN][1]]]
cases = sorted(int(x, 16) for x in re.findall(r"case 0x([0-9A-F]+)u:", "\n".join(body_lines)))
FWD = json.load(open(os.path.join(HERE, "c2h_forward_resolved.json")))

# opcode -> (layout, note); handler is still taken from the case block
MANUAL = {
    1302: ("", "sub_5F5080 is a stub (return a1)"),
    6084: ("u32 u32", "virtual call vt[49] = CInterfaceLayer::sub_5EC880"),
    6877: ("", "sub_5EDC30 is a stub (return a1)"),
    8280: ("", "sub_5EE800 never touches the payload"),
    8302: ("", "unknown_libname_180 is an empty function"),
    8352: ("", "sub_5EEF70 only shows a message (T_MSG_HS_029)"),
    8719: ("u32", "sub_5F51B0: memcpy(dst + 3924, payload, 4)"),
    8805: ("pad[4] u32 u32", "virtual call vt[36] = CInterfaceLayer::sub_602C40 (reads payload+4 and payload+8)"),
    9366: (FWD["005FBEB0"]["layout"], "raw forward to layer 82 CInterfaceLayer_PopupNoticeMaxLevel iop 10001"),
    9450: ("", "sub_602930 never touches the payload"),
}
FWD_OPS = {
    6753: ("005FD970", "raw forward to layer 32 CInterfaceLayer_UserInfo iop 10003"),
    6762: ("005EE1E0", "raw forward to layer 32 CInterfaceLayer_UserInfo iop 10005"),
}
CALL = re.compile(r"\b(sub_[0-9A-F]+|unknown_libname_\d+)\s*\(|\(\*this\)\[(\d+)\]")

# direct callee of every case block
handler = {}
i = 0
while i < len(body_lines):
    m = re.search(r"case 0x([0-9A-F]+)u:", body_lines[i])
    if m:
        op = int(m.group(1), 16)
        j = i + 1
        while j < len(body_lines) and not re.match(r"^\s*(?:break|return);", body_lines[j]):
            mm = CALL.search(body_lines[j])
            if mm:
                handler[op] = mm.group(1) or ("vt[%s]" % mm.group(2))
                break
            j += 1
        i = j
    i += 1

out = []
for op in cases:
    h = handler.get(op, "")
    rec = {"op": op, "handler": h, "layout": "", "how": "", "notes": [], "src": "auto"}
    if op in MANUAL:
        rec["layout"], note = MANUAL[op]
        rec["notes"] = [note]
        rec["how"] = "manual"
        rec["src"] = "manual"
    elif op in FWD_OPS:
        k, note = FWD_OPS[op]
        rec["layout"] = FWD[k]["layout"]
        rec["notes"] = [note]
        rec["how"] = "forward"
        rec["src"] = "forward"
    else:
        try:
            r = c2hcase.extract_case_follow(FN, op)
        except Exception as ex:
            r = None
            rec["how"] = "extract failed: %s" % ex
        if r:
            rec["layout"] = c2h.render(r["seq"])
            rec["how"] = "case" + ((" -> " + r["via"]) if r.get("via") else "")
            rec["notes"] = list(r.get("notes") or [])[:4]
    out.append(rec)
json.dump(out, open(os.path.join(HERE, "sub_5ECE70.json"), "w"), indent=1)
with open(os.path.join(HERE, "sub_5ECE70.txt"), "w") as f:
    for r in out:
        f.write("%-6d %-22s %-6s %-62s %s\n" % (r["op"], r["handler"] or "-", r["src"],
                                               r["layout"] or "-", "; ".join(r["notes"])[:110]))
print("cases", len(out), "with layout", sum(1 for r in out if r["layout"]),
      "manual", sum(1 for r in out if r["src"] == "manual"), "forward", sum(1 for r in out if r["src"] == "forward"))
