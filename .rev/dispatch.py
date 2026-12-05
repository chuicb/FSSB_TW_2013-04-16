#!/usr/bin/env python3
"""Parse a decompiled packet dispatcher into opcode -> handler.

Handles: switch/case (with offset switch vars), if/else-if equality chains,
if/else-if range tests, goto LABEL_n tails, virtual calls (vt[slot]),
and conditional handlers (first call inside an if inside the case body).
usage: dispatch.py <addr> [...]        text
       dispatch.py --json <addr> [...] JSON
"""
import pickle, re, sys, json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CFILE = ROOT + "/FreeStyleU_DEVM.exe.c"
IDX = ROOT + "/.rev/idx.pkl"
funcs = pickle.load(open(IDX, "rb"))
fm = {a.lstrip("0").rjust(8, "0"): (s, e, n) for a, s, e, n in funcs}
L = open(CFILE, encoding="utf-8", errors="replace").readlines()

CASE = re.compile(r"^case\s+(0x[0-9A-Fa-f]+u?|\d+)\s*:")
SUBCALL = re.compile(r"\b(sub_[0-9A-F]{6})\s*\(")
VTCALL = re.compile(r"\*+\s*\(\s*_DWORD\s*\*+\s*\)\s*[^()]*?\+\s*(\d+)\s*\)\s*\)\s*\(")
VTCALL_N = re.compile(r"\(\s*_DWORD\s*\*+\s*\)\s*\([^()]*\+\s*(\d+)\s*\)\s*\+\s*(\d+)\s*\)\s*\)\s*\(")
CALLLINE = re.compile(r"^([A-Za-z_]\w*(?:::\w+)*)\s*\(")
VTCALL2 = re.compile(r"\(\*\([^)]*\)\(\*+_DWORD\s*\*+\)[^)]*\+\s*(\d+)\)\)\(")
GOTO = re.compile(r"^goto\s+(LABEL_\d+)\s*;")
LABEL = re.compile(r"^(LABEL_\d+):")
SWITCH = re.compile(r"^switch\s*\(\s*(.+?)\s*\)\s*\{?\s*$")
ASSIGN_SUB = re.compile(r"^(\w+)\s*=\s*(\w+)\s*-\s*(\d+)\s*;$")
ASSIGN_MOV = re.compile(r"^(\w+)\s*=\s*(a2|a3)\s*;$")
IFLINE = re.compile(r"^(?:else\s+)?if\s*\((.*)\)\s*\{?\s*$")
NUM = r"(0x[0-9A-Fa-f]+u?|\d+)"


def num(s):
    s = s.rstrip("u")
    return int(s, 16) if s.startswith("0x") else int(s)


def cond_ops(cond, opvars, offs):
    """return list of opcodes (ints) or a (lo,hi) range, or None"""
    c = cond.strip()
    if not any(re.search(r"\b" + v + r"\b", c) for v in opvars):
        return None
    m = re.match(r"^(\w+)\s*==\s*" + NUM + r"$", c)
    if m and m.group(1) in opvars:
        n = num(m.group(2))
        return [n + offs.get(m.group(1), 0)]
    m = re.match(r"^" + NUM + r"\s*==\s*(\w+)$", c)
    if m and m.group(2) in opvars:
        return [num(m.group(1)) + offs.get(m.group(2), 0)]
    # ranges
    lo = hi = None
    for mm in re.finditer(r"(\w+)\s*(>=|<=|>|<)\s*" + NUM, c):
        if mm.group(1) not in opvars:
            continue
        v = num(mm.group(3)) + offs.get(mm.group(1), 0)
        op = mm.group(2)
        if op == ">=": lo = v
        elif op == ">": lo = v + 1
        elif op == "<=": hi = v
        elif op == "<": hi = v - 1
    for mm in re.finditer(NUM + r"\s*(>=|<=|>|<)\s*(\w+)", c):
        if mm.group(2) not in opvars:
            continue
        v = num(mm.group(1)) + offs.get(mm.group(2), 0)
        op = mm.group(2)
        if op == "<=": lo = v
        elif op == "<": lo = v + 1
        elif op == ">=": hi = v
        elif op == ">": hi = v - 1
    if lo is not None and hi is not None and lo <= hi and hi - lo <= 64:
        return (lo, hi)
    return None


def parse(addr):
    key = addr.upper().lstrip("0").rjust(8, "0")
    if key not in fm:
        return None
    s, e, sig = fm[key]
    body = [l.rstrip("\n") for l in L[s - 1:e]]
    offs = {}
    opvars = {"a2"}
    for l in body:
        st = l.strip()
        m = ASSIGN_SUB.match(st)
        if m:
            offs[m.group(1)] = int(m.group(3))
            opvars.add(m.group(1))
        m = ASSIGN_MOV.match(st)
        if m:
            opvars.add(m.group(1))
    # label -> handler
    label_handler = {}
    cur_label = None
    for l in body:
        st = l.strip()
        m = LABEL.match(st)
        if m:
            cur_label = m.group(1); continue
        if cur_label and (SUBCALL.search(st) or VTCALL.search(st)):
            sm = SUBCALL.search(st)
            if sm:
                label_handler[cur_label] = sm.group(1)
            else:
                vm = VTCALL.search(st) or VTCALL2.search(st)
                label_handler[cur_label] = "vt[%d]" % (int(vm.group(1)) // 4)
            cur_label = None
    # payload param name (3rd parameter of the dispatcher)
    pvname = None
    mm = re.search(r"\((.*)\)\s*$", sig)
    if mm:
        ps = [x.strip() for x in mm.group(1).split(",")]
        if len(ps) >= 3:
            pvname = ps[2].split()[-1].lstrip("*")
    out = {}
    pending = []          # list of opcodes or ('range', lo, hi)
    pend_depth = None     # brace depth at which pending was set
    depth = 0
    assigned = False
    sw_stack = []         # depths of open switch blocks
    cond_depths = []      # depths of open if-blocks that carry a pending cond
    assigned_depth = None
    for l in body:
        st = l.strip()
        before = depth
        if st.startswith("//") or not st:
            depth += l.count("{") - l.count("}")
            continue
        m = SWITCH.match(st)
        if m:
            sw_stack.append(depth)
            pending = []
            depth += l.count("{") - l.count("}")
            continue
        if sw_stack:
            m = CASE.match(st)
            if m:
                if assigned:
                    pending = []
                pending.append(num(m.group(1)))
                pend_depth = depth
                assigned = False
                depth += l.count("{") - l.count("}")
                continue
            if st.startswith("default:"):
                pending = ["default"]
                pend_depth = depth
                assigned = False
                depth += l.count("{") - l.count("}")
                continue
        else:
            m = IFLINE.match(st)
            if m:
                ops = cond_ops(m.group(1), opvars, offs)
                if ops is not None:
                    if isinstance(ops, tuple):
                        pending = [("range", ops[0], ops[1])]
                    else:
                        pending = list(ops)
                    pend_depth = depth
                    assigned = False
                    cond_depths.append(depth)
                    depth += l.count("{") - l.count("}")
                    continue
        if pending and not assigned and not st.startswith(("if ", "if(", "while ", "switch ", "else if", "for ")):
            sm = SUBCALL.search(st)
            vm = VTCALL.search(st)
            vn = VTCALL_N.search(st)
            cm = CALLLINE.match(st)
            gm = GOTO.match(st)
            h = None
            if sm and sm.group(1) != key:
                h = sm.group(1)
                # a 0-arg singleton getter is not the handler: defer to the next call
                if re.search(r"\b" + re.escape(sm.group(1)) + r"\s*\(\s*\)", st) and not vm:
                    h = None
            elif vm:
                h = "vt[%d]" % (int(vm.group(1)) // 4)
            elif vn:
                h = "vt[%d]" % (int(vn.group(2)) // 4)
            elif cm and cm.group(1) not in ("if", "for", "while", "switch", "return"):
                h = cm.group(1)
            elif gm:
                h = label_handler.get(gm.group(1), "?") + " (via %s)" % gm.group(1)
            if h:
                if depth > pend_depth:
                    h += " (cond)"
                for p in pending:
                    if p == "default":
                        out["default"] = h
                    elif isinstance(p, tuple):
                        out["%d..%d" % (p[1], p[2])] = h
                    else:
                        out[str(p)] = h
                assigned = True
                pending = []
        depth += l.count("{") - l.count("}")
        if sw_stack and depth <= sw_stack[-1] and st.startswith("}"):
            sw_stack.pop()
            pending = []
        if cond_depths and depth <= cond_depths[-1] and st.startswith("}"):
            cond_depths.pop()
            if not sw_stack and not cond_depths:
                pending = []
    return dict(fn=key, sig=sig, table=out)


if __name__ == "__main__":
    js = "--json" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    res = []
    for a in args:
        r = parse(a)
        if not r:
            print(a, "not found"); continue
        res.append(r)
        if not js:
            print("== %s  (%d opcodes)  %s" % (r["fn"], len(r["table"]), r["sig"][:100]))
            for k in sorted(r["table"], key=lambda x: (not x.isdigit(), x if not x.isdigit() else int(x))):
                print("   %-8s %s" % (k, r["table"][k]))
    if js:
        print(json.dumps(res))
