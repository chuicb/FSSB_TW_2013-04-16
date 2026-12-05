#!/usr/bin/env python3
"""Structural opcode -> handler parser for the slot-40 / slot-43 dispatchers (v2).

Unlike dispatch.py it
  * never lets unassigned case labels leak into the next case,
  * records cases that contain no call at all (handled inline / no-op),
  * does not mistake the labels of a nested sub-opcode switch for top-level opcodes,
  * understands `if (opcode == N && ...)` conditions and switch-on-(opcode - K),
  * records whether the call sits inside an `if` of the case body (cond) and
    whether the case body contains a nested switch (sub).
usage: disp2.py <addr> [...]      text
"""
import re, sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c2hcase as C
from c2hcase import _clean, _num, _op_aliases, _sw_offset, guard_map, SWITCH_RE, DECL

SUBCALL = re.compile(r"\b(sub_[0-9A-F]{6})\s*\(")
VTCALL = re.compile(r"\*+\s*\(\s*_DWORD\s*\*+\s*\)\s*[^()]*?\+\s*(\d+)\s*\)\s*\)\s*\(")
VTCALL_N = re.compile(r"\(\s*_DWORD\s*\*+\s*\)\s*\([^()]*\+\s*(\d+)\s*\)\s*\+\s*(\d+)\s*\)\s*\)\s*\(")
CALLLINE = re.compile(r"^([A-Za-z_]\w*(?:::\w+)*)\s*\(")
# Hex-Rays macros look like calls but are not functions
MACROS = {"LOBYTE", "HIBYTE", "LOWORD", "HIWORD", "LODWORD", "HIDWORD", "SLODWORD", "SHIDWORD",
          "COERCE_FLOAT", "COERCE_DOUBLE", "LOQWORD", "HIQWORD", "BYTE1", "BYTE2", "BYTE3", "BYTE4",
          "BYTE5", "BYTE6", "BYTE7", "BYTE8", "WORD1", "WORD2", "WORD3", "DWORD1", "DWORD2"}
GOTO = re.compile(r"^goto\s+(LABEL_\d+)\s*;")
LABEL = re.compile(r"^(LABEL_\d+):")
IFLINE = re.compile(r"^(?:else\s+)?if\s*\((.*)\)\s*\{?\s*$")
NUM = r"(0x[0-9A-Fa-f]+u?|\d+)"
CMP = re.compile(r"(?<![\w.])(\w+)\s*(==|!=|<=|>=|<|>)\s*" + NUM + r"(?![\w])")
CMP_R = re.compile(r"(?<![\w.])" + NUM + r"\s*(==|!=|<=|>=|<|>)\s*(\w+)(?![\w])")
CAST_RE = C.CAST_RE


def switch_blocks(body, start):
    """-> [(labels, s, e)]  s = first statement line of the block, e = last line"""
    out = []
    i = start + 1
    if not body[start].rstrip().endswith("{"):
        while i < len(body) and body[i].strip() == "":
            i += 1
        if i < len(body) and body[i].strip() == "{":
            i += 1
    depth = paren = 0
    cur, s0, e0 = [], None, None

    def flush():
        nonlocal cur, s0, e0
        if cur and s0 is not None:
            out.append((list(cur), s0, e0))
        cur, s0, e0 = [], None, None

    while i < len(body):
        st = body[i].strip()
        if depth == 0:
            m = re.match(r"^case\s+(-?" + NUM + r")\s*\.\.\s*(-?" + NUM + r")\s*:", st)
            if m:
                if s0 is not None:
                    flush()
                cur.extend(str(x) for x in range(_num(m.group(1)), _num(m.group(2)) + 1))
                i += 1
                continue
            m = re.match(r"^case\s+(-?" + NUM + r")\s*:", st)
            if m:
                if s0 is not None:
                    flush()
                cur.append(str(_num(m.group(1))))
                i += 1
                continue
            if st.startswith("default:"):
                if s0 is not None:
                    flush()
                cur.append("default")
                i += 1
                continue
            if st == "break;":
                flush()
                i += 1
                continue
            if st == "}":
                flush()
                return out, i
        cl = _clean(body[i])
        depth += cl.count("{") - cl.count("}")
        paren += cl.count("(") - cl.count(")")
        if cur and st and not st.startswith("//"):
            if s0 is None:
                s0 = i
            e0 = i
            if depth == 0 and paren <= 0 and st.endswith(";") and re.match(r"^(return|goto)\b", st):
                flush()
        i += 1
    flush()
    return out, i


def _split_top(s, sep):
    out, d, cur = [], 0, ""
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "(":
            d += 1
        elif ch == ")":
            d -= 1
        if d == 0 and s.startswith(sep, i):
            out.append(cur)
            cur = ""
            i += len(sep)
            continue
        cur += ch
        i += 1
    out.append(cur)
    return out


def cond_ops(cond, env):
    """opcodes an if-condition pins down: list of ints, ('range', lo, hi) or None"""
    res = []
    for disj in _split_top(cond, "||"):
        conj = _split_top(disj, "&&")
        ops = []
        lo = hi = None
        neq = False
        unknown = False
        for c in conj:
            c = CAST_RE.sub("", c)
            ms = [m for m in CMP.finditer(c) if m.group(1) in env]
            mr = [m for m in CMP_R.finditer(c) if m.group(3) in env]
            if not ms and not mr:
                continue
            if len(ms) + len(mr) > 1:
                unknown = True
                break
            if ms:
                m = ms[0]
                off = env[m.group(1)]
                v = _num(m.group(3)) + off
                op = m.group(2)
            else:
                m = mr[0]
                off = env[m.group(3)]
                v = _num(m.group(1)) + off
                op = {"==": "==", "!=": "!=", "<": ">", ">": "<", "<=": ">=", ">=": "<="}[m.group(2)]
            if op == "==":
                ops.append(v)
            elif op == "!=":
                neq = True
            elif op in (">=", ">"):
                lo = v if op == ">=" else v + 1
            else:
                hi = v if op == "<=" else v - 1
        if unknown or neq:
            continue
        if ops:
            res.extend(ops)
        elif lo is not None and hi is not None and lo <= hi and hi - lo <= 64:
            res.append(("range", lo, hi))
    return res or None


_NOTCALL = MACROS | {"if", "for", "while", "switch", "return", "sizeof", "else", "do", "goto",
                     "int", "char", "void", "float", "double", "unsigned", "signed", "long", "short",
                     "const", "struct", "this", "_DWORD", "_BYTE", "_WORD", "_QWORD", "_OWORD", "_BOOL",
                     "__int8", "__int16", "__int32", "__int64", "__int128", "_BYTE4", "_DWORD4"}
# `LOBYTE(v4) = (unsigned __int8)memcpy(...)` / `return (void *)PostMessageA(...)`
_ANYCALL = re.compile(r"(?:\breturn|\breturn\s+[^;]*?|=)\s*(?:\(\s*[\w\s\*]+\s*\)\s*)*([A-Za-z_]\w*)\s*\(")
_RANK = {("sub", True): 0, ("vt", True): 1, ("sub", False): 2, ("call", True): 3,
         ("call", False): 4, ("vt", False): 5, ("plumb", True): 6, ("plumb", False): 6}


def _kind_of(name):
    """constructors / destructors that Hex-Rays could not name are plumbing, not handlers"""
    return "plumb" if "possible_ctor_or_dtor" in name else "call"


def _call_of(st, key):
    """-> (handler name, kind) for the call in line st; kind is sub / vt / call / goto"""
    sm = SUBCALL.search(st)
    vm = VTCALL.search(st) or VTCALL_N.search(st)
    if sm and sm.group(1)[4:].upper() != key:
        if not (re.search(re.escape(sm.group(1)) + r"\s*\(\s*\)", st) and not vm):
            return "sub_" + sm.group(1)[4:].upper(), "sub"
    if vm:
        if VTCALL.search(st):
            return "vt[%d]" % (int(VTCALL.search(st).group(1)) // 4), "vt"
        return "vt[%d]" % (int(VTCALL_N.search(st).group(2)) // 4), "vt"
    if not sm:
        cm = CALLLINE.match(st)
        if cm and cm.group(1) not in _NOTCALL:
            return cm.group(1), _kind_of(cm.group(1))
        gm = GOTO.match(st)
        if gm:
            return "goto:" + gm.group(1), "goto"
        m = _ANYCALL.search(st)
        if m and m.group(1) not in _NOTCALL:
            return m.group(1), _kind_of(m.group(1))
    return None, None


def _first_call(body, s, e, G, base_guards, fnkey, pv=None):
    """the call that handles the block, ranked:
    sub_ call with the payload > vtable call with the payload > sub_ call > named call with
    the payload > named call > vtable call without it.  A leading `goto` ends the block."""
    nbase = len([g for g in base_guards if g[0] in ("if", "else")])
    pvx = re.compile(r"(?<![\w])" + re.escape(pv) + r"(?![\w])") if pv else None
    best = None                       # (rank, result)
    for i in range(s, e + 1):
        st = body[i].strip()
        if not st or st.startswith("//"):
            continue
        h, kind = _call_of(st, fnkey)
        if not h:
            continue
        n = len([g for g in G[i] if g[0] in ("if", "else")])
        res = (h, (n > nbase), st)
        if kind == "goto":
            if best is None:
                return res
            continue
        rank = _RANK[(kind, bool(pvx and pvx.search(st)))]
        if best is None or rank < best[0]:
            best = (rank, res)
        if rank == 0:
            return res
    if best and best[0] >= 6:           # only constructors / destructors: no handler call
        return None, best[1][1], best[1][2]
    return best[1] if best else (None, False, "")


def _label_call(body, i, key, pv):
    """the call behind the label at line i (goto tails), same ranking as _first_call"""
    pvx = re.compile(r"(?<![\w])" + re.escape(pv) + r"(?![\w])") if pv else None
    best = None
    for j in range(i + 1, min(i + 60, len(body))):
        st = body[j].strip()
        if not st or st.startswith("//"):
            continue
        if re.match(r"^(?:case\b.*:|default:|LABEL_\d+:|break;)", st):
            break
        h, kind = _call_of(st, key)
        if not h or kind == "goto":
            continue
        rank = _RANK[(kind, bool(pvx and pvx.search(st)))]
        if best is None or rank < best[0]:
            best = (rank, h)
    return best[1] if best else None


def parse(addr):
    key = addr.upper().lstrip("0").rjust(8, "0")
    if key not in C.fnmap:
        return None
    s, e, sig = C.fnmap[key]
    body = C.join_conds([l.rstrip("\n") for l in C.lines[s - 1:e]])
    ov, pv = C.detect_params(addr)
    env = _op_aliases(body, ov)
    G = guard_map(body)
    sig_end = C._sig_end(body)
    # label -> first call after the label (goto tails)
    lab_call = {}
    for i in range(sig_end + 1, len(body)):
        m = LABEL.match(body[i].strip())
        if m:
            lab_call[m.group(1)] = _label_call(body, i, key, pv) or "?"
    out = {}
    stats = dict(case=0, default=0, if_=0, nocall=0, cond=0, sub=0)

    def add(op, ent):
        if op not in out or (out[op]["kind"] != "case" and ent["kind"] == "case"):
            out[op] = ent

    # ---- switches on the opcode
    for i, l in enumerate(body):
        m = SWITCH_RE.match(l)
        if not m:
            continue
        off = _sw_offset(m.group(1), env)
        if off is None:
            continue
        if any(g[0] == "case" and _sw_offset(g[1], env) is not None for g in G[i]):
            continue                      # nested in a case of another opcode switch
        blocks, end = switch_blocks(body, i)
        for labels, s0, e0 in blocks:
            base = G[s0] if s0 is not None else []
            sub = any(SWITCH_RE.match(body[j]) for j in range(s0, e0 + 1)) if s0 is not None else False
            h, cond, line = _first_call(body, s0, e0, G, base, key, pv) if s0 is not None else (None, False, "")
            if h and h.startswith("goto:"):
                h = lab_call.get(h[5:], "?") + " (via " + h[5:] + ")"
            for lab in labels:
                op = lab if lab == "default" else str(int(lab) + off)
                ent = dict(h=h, kind="default" if lab == "default" else "case", cond=cond, sub=sub,
                           line=line[:120], sw=i)
                add(op, ent)
                stats["default" if lab == "default" else "case"] += 1
                if h is None:
                    stats["nocall"] += 1
                if cond:
                    stats["cond"] += 1
                if sub:
                    stats["sub"] += 1
    # ---- if chains on the opcode
    for i, l in enumerate(body):
        m = IFLINE.match(l.strip())
        if not m:
            continue
        ops = cond_ops(m.group(1), env)
        if not ops:
            continue
        then, s1, e1 = C._block_after(body, i)
        k = e1 + 1
        while k < len(body) and body[k].strip() == "":
            k += 1
        els = None
        if k < len(body):
            st2 = body[k].strip()
            if st2 == "} else {":
                els, _, _ = C._block_after(body, k)
            elif st2 == "else" and k + 1 < len(body) and not body[k + 1].strip().startswith("if"):
                els, _, _ = C._block_after(body, k)
        base = G[s1] if s1 < len(G) else []
        sub = any(SWITCH_RE.match(x) for x in then)
        h, cond, line = _first_call(body, s1, e1, G, base, key, pv) if then else (None, False, "")
        if h and h.startswith("goto:"):
            h = lab_call.get(h[5:], "?") + " (via " + h[5:] + ")"
        for o in ops:
            if isinstance(o, tuple):
                keys = ["%d..%d" % (o[1], o[2])]
            else:
                keys = [str(o)]
            for op in keys:
                add(op, dict(h=h, kind="if", cond=cond, sub=sub, line=line[:120], sw=i))
                stats["if_"] += 1
        if els is not None and len(ops) == 1 and not isinstance(ops[0], tuple):
            # els lines are a copy, so scan by content
            eh = eline = None
            for x in els:
                sm = SUBCALL.search(x.strip())
                if sm and sm.group(1)[4:].upper() != key and not re.search(re.escape(sm.group(1)) + r"\s*\(\s*\)", x):
                    eh = "sub_" + sm.group(1)[4:].upper()
                    eline = x.strip()
                    break
            if eh and "default" not in out:
                out["default"] = dict(h=eh, kind="default", cond=False, sub=False, line=eline[:120], sw=i)
    return dict(fn=key, sig=sig, ov=ov, pv=pv, table=out, stats=stats)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        r = parse(a)
        print("== %s %s  ov=%s pv=%s  %s" % (r["fn"], r["sig"][:90], r["ov"], r["pv"], r["stats"]))
        for k in sorted(r["table"], key=lambda x: (x == "default", x if not x.isdigit() else int(x))):
            t = r["table"][k]
            print("   %-10s %-12s %s%s%s  %s" % (k, t["h"] or "-", t["kind"], " cond" if t["cond"] else "",
                                                " sub" if t["sub"] else "", t["line"][:70]))
