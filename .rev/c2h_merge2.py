#!/usr/bin/env python3
"""Final per-(layer, slot, opcode) C2H payload table.

For every CInterfaceLayer subclass and both dispatch slots (s40 / s43):
  1. the opcode table of the dispatcher comes from disp2.parse() (structural parser),
     extended with the opcodes of the sub-dispatchers it calls first
     (sub_5EB290 = shared layer opcodes, sub_600990 = global helper);
  2. the payload layout of one opcode is the UNION of
       * what the case body itself reads (c2h.extract on the synthesized path),
       * what every callee reads that receives the payload pointer (or a pointer
         derived from it, at offset k) - handlers, forwarded functions, and
         sub-dispatchers that get the opcode as well,
       * for UI-forward callees the layout resolved in c2h_forward_resolved.json.
"""
import sys, json, re, collections, itertools
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
import c2h, c2hcase, disp2

R = HERE + os.sep
D = json.load(open(R + "dispatch_all.json"))
CLS = {e["cls"]: e for e in D}
FWDRES = json.load(open(R + "c2h_forward_resolved.json"))
FWDVT = json.load(open(R + "c2h_forward_vt.json"))
IDMAP = {int(k): v for k, v in json.load(open(R + "layer_ids.json")).items()}
LAY = json.load(open(R + "c2h_layouts.json"))
ENTRY = {}
VISIT = set()
DUMMY = dict(layout="", how="forward cycle", conf="low", total=0, notes=[])

SZ = {"u8": 1, "u16": 2, "u32": 4, "u64": 8, "u128": 16, "f32": 4, "count": 4}


# ----------------------------------------------------------------- seq helpers
def offsets(seq):
    """start offset of every seq entry (None once it can no longer be derived)"""
    out = []
    pos = 0
    n = len(seq)
    i = 0
    while i < n:
        kind, size, loop = seq[i]
        if loop:
            j = i
            while j < n and seq[j][2] == loop:
                j += 1
            grp = seq[i:j]
            if pos is not None:
                p = pos
                for k, sz, _ in grp:
                    out.append(p)
                    if not isinstance(sz, int):
                        p = None
                    elif p is not None:
                        p += sz
                pos = None
            else:
                out.extend([None] * len(grp))
            i = j
            continue
        out.append(pos)
        if pos is not None:
            if isinstance(size, int) and kind in ("pad", "skip", "bytes", "vbytes", "u8", "u16", "u32", "u64",
                                                   "u128", "f32", "count", "idx"):
                pos += size
            else:
                pos = None
        i += 1
    return out


FIXED_KINDS = ("pad", "skip", "bytes", "vbytes", "u8", "u16", "u32", "u64", "u128", "f32", "count", "idx")


def expand(seq, pi=0):
    """-> [(offset|None, (kind, size, loop), gid|None, iteration|None)]; fixed-count loops are unrolled"""
    out = []
    pos = 0
    i = 0
    n = len(seq)
    while i < n:
        kind, size, loop = seq[i]
        if loop:
            j = i
            while j < n and seq[j][2] == loop:
                j += 1
            grp = seq[i:j]
            gid = (pi, i)
            if loop.isdigit() and pos is not None and int(loop) <= 256 and \
                    all(isinstance(s, int) and k in FIXED_KINDS for k, s, _ in grp):
                cnt = int(loop)
                gsz = sum(s for _, s, _ in grp)
                for it in range(cnt):
                    p = pos + it * gsz
                    for k, s, _ in grp:
                        out.append((p, (k, s, loop), gid, it))
                        p += s
                pos += cnt * gsz
            else:
                for e in grp:
                    out.append((None, e, gid, 0))
                pos = None
            i = j
            continue
        out.append((pos, (kind, size, loop), None, None))
        if pos is not None:
            if isinstance(size, int) and kind in FIXED_KINDS:
                pos += size
            else:
                pos = None
        i += 1
    return out


def total(seq):
    t = 0
    for off, (kind, size, loop), gid, it in expand(seq):
        if off is None or not isinstance(size, int):
            return None
        t = max(t, off + size)
    return t


def parse_layout(s):
    """layout string -> seq"""
    out = []
    i = 0
    while i < len(s):
        if s[i].isspace():
            i += 1
            continue
        if s[i] == "{":
            depth = 0
            j = i
            while j < len(s):
                if s[j] == "{":
                    depth += 1
                elif s[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            inner = parse_layout(s[i + 1:j])
            m = re.match(r"x(\S+)", s[j + 1:])
            loop = m.group(1) if m else "?"
            # nested groups keep their own label as a path (outer/inner)
            out.extend((k, sz, (loop + "/" + il) if il else loop) for k, sz, il in inner)
            i = j + 1 + (m.end() if m else 0)
            continue
        m = re.match(r"(u8|u16|u32|u64|u128|f32|str|count)(?![\w\[])", s[i:])
        if m:
            out.append((m.group(1), SZ.get(m.group(1)), None))
            i += m.end()
            continue
        m = re.match(r"bytes\[([^\]]*)\]", s[i:])
        if m:
            v = m.group(1)
            out.append(("bytes", int(v) if v.isdigit() else v, None))
            i += m.end()
            continue
        m = re.match(r"pad\[([^\]]*)\]", s[i:])
        if m:
            v = m.group(1)
            out.append(("pad", int(v) if v.isdigit() else v, None))
            i += m.end()
            continue
        m = re.match(r"rd\[\+([^\]]*)\]", s[i:])
        if m:
            v = m.group(1)
            out.append(("idx", int(v) if v.isdigit() else v, None))
            i += m.end()
            continue
        j = s.find(" ", i)
        j = len(s) if j < 0 else j
        out.append((s[i:j], None, None))
        i = j
    return out


def _subtract(ps, pe, rs, re_):
    """[ps, pe) minus [rs, re_)"""
    if re_ <= ps or rs >= pe:
        return [(ps, pe)]
    out = []
    if rs > ps:
        out.append((ps, rs))
    if re_ < pe:
        out.append((re_, pe))
    return out


def merge_parts(parts):
    """parts: [(name, seq, k)] -> (seq, notes); pads are trimmed/split by real fields"""
    fields = []      # [start, end|None, entry, src, is_pad, gid, it]
    tail = []        # (entry, src, gid, it)
    notes = []
    broken = set()
    for pi, (name, seq, k) in enumerate(sorted(parts, key=lambda p: p[2])):
        for off, entry, gid, it in expand(seq, pi):
            kind, size, loop = entry
            if off is None:
                tail.append((entry, name, gid, it))
                continue
            start = off + k
            end = start + size if isinstance(size, int) else None
            ispad = kind in ("pad", "skip", "skipv")
            if ispad:
                if end is None:
                    fields.append([start, None, entry, name, True, gid, it])
                    continue
                segs = [(start, end)]
                hit = False
                for f in fields:
                    if f[4] or f[1] is None or f[0] >= end or f[1] <= start:
                        continue
                    nxt = []
                    for a, b in segs:
                        nxt.extend(_subtract(a, b, f[0], f[1]))
                    if nxt != segs:
                        hit = True
                    segs = nxt
                for a, b in segs:
                    absorbed = False
                    for f in fields:
                        if not f[4] or f[1] is None or b <= f[0] or f[1] <= a:
                            continue
                        # an existing pad already covers (part of) these bytes: union
                        if f[0] != min(f[0], a) or f[1] != max(f[1], b):
                            broken.add(f[5])
                        f[0] = min(f[0], a)
                        f[1] = max(f[1], b)
                        f[2] = ("pad", f[1] - f[0], None)
                        f[5] = None
                        f[6] = None
                        absorbed = True
                    if not absorbed:
                        if not hit and (a, b) == (start, end):
                            fields.append([start, end, entry, name, True, gid, it])
                        else:
                            fields.append([a, b, ("pad", b - a, None), name, True, None, None])
                continue
            keep = True
            nf = []
            for f in fields:
                if not keep:
                    nf.append(f)
                    continue
                s2, e2, ent2, n2, pad2, g2, it2 = f
                if pad2:
                    if e2 is None or end is None:
                        nf.append(f)
                        continue
                    segs = _subtract(s2, e2, start, end)
                    if segs == [(s2, e2)]:
                        nf.append(f)
                    else:
                        broken.add(g2)
                        for a, b in segs:
                            nf.append([a, b, ("pad", b - a, None), n2, True, None, None])
                    continue
                if e2 is None or end is None:
                    if s2 == start:
                        keep = False
                    nf.append(f)
                    continue
                if end <= s2 or e2 <= start:
                    nf.append(f)
                    continue
                if s2 == start and e2 == end:
                    keep = False
                    nf.append(f)
                    continue
                if s2 <= start and end <= e2:
                    keep = False
                    nf.append(f)
                    continue
                if start <= s2 and e2 <= end:
                    notes.append("%s covers %s@%d" % (name, n2, s2))
                    broken.add(g2)
                    continue
                nf.append(f)
                notes.append("partial overlap: %s vs %s@%d" % (name, n2, s2))
            fields = nf
            if keep:
                fields.append([start, end, entry, name, False, gid, it])
    fields.sort(key=lambda f: f[0])
    # keep the offsets: unread bytes in front of / between fields become explicit pads
    filled = []
    pos = 0
    for f in fields:
        if pos is not None and f[0] > pos:
            if filled and filled[-1][4] and filled[-1][1] == pos and filled[-1][5] is None:
                p = filled[-1]
                p[1] = f[0]
                p[2] = ("pad", f[0] - p[0], None)
            else:
                filled.append([pos, f[0], ("pad", f[0] - pos, None), "gap", True, None, None])
        filled.append(f)
        if f[1] is None:
            pos = None
        elif pos is not None:
            pos = max(pos, f[1])
    fields = filled
    out = [[f[2], f[5], f[6]] for f in fields]
    for entry, name, gid, it in tail:
        out.append([entry, gid, it])
    # a loop group survives only when it is intact and contiguous; an unrolled
    # fixed-count group is collapsed back to one labelled iteration
    pos = {}
    for i, (entry, gid, it) in enumerate(out):
        if gid is not None:
            pos.setdefault(gid, []).append(i)
    keep = [True] * len(out)
    clear = set()
    for gid, ii in pos.items():
        its = [out[i][2] for i in ii]
        contiguous = ii == list(range(ii[0], ii[0] + len(ii)))
        ordered = all(its[k] <= its[k + 1] for k in range(len(its) - 1))
        intact = gid not in broken and contiguous and ordered and its[0] == 0
        if not intact:
            clear.update(ii)
        elif len(set(its)) > 1:
            for i in ii:
                if out[i][2] != 0:
                    keep[i] = False
    final = []
    for i, (entry, gid, it) in enumerate(out):
        if not keep[i]:
            continue
        if i in clear:
            entry = (entry[0], entry[1], None)
        final.append([entry, gid])
    # adjacent runs that share a label but belong to different groups would be merged by render()
    for i in range(1, len(final)):
        a, b = final[i - 1], final[i]
        if a[0][2] and a[0][2] == b[0][2] and a[1] != b[1]:
            for x in (a, b):
                e = x[0]
                x[0] = (e[0], e[1], None)
    return [e for e, _ in final], notes


# ----------------------------------------------------------------- call analysis
def parse_ptr(expr, aliases, decl_el):
    s = expr.strip()
    CAST = r"^\(\s*(?:const\s+)?(?:unsigned\s+|signed\s+)?[A-Za-z_0-9]+(?:\s+[A-Za-z_0-9]+)*\s*\*+\s*\)\s*"
    CASTV = r"^\(\s*(?:const\s+)?(?:unsigned\s+|signed\s+)?[A-Za-z_0-9]+(?:\s+[A-Za-z_0-9]+)*\s*\)\s*"
    for _ in range(4):
        m = re.match(CAST, s) or re.match(CASTV, s)
        if not m:
            break
        s = s[m.end():].strip()
    for _ in range(3):
        if not (s.startswith("(") and s.endswith(")")):
            break
        d = 0
        ok = True
        for i, ch in enumerate(s):
            if ch == "(":
                d += 1
            elif ch == ")":
                d -= 1
                if d == 0 and i < len(s) - 1:
                    ok = False
                    break
        if not ok:
            break
        s = s[1:-1].strip()
        m = re.match(CAST, s) or re.match(CASTV, s)
        if m:
            s = s[m.end():].strip()
    if s.startswith("&"):
        m = re.match(r"^&\s*([A-Za-z_]\w*)\s*\[\s*(\d+)\s*\]$", s)
        if m and m.group(1) in aliases:
            return aliases[m.group(1)] + int(m.group(2)) * decl_el.get(m.group(1), 1)
        return None
    m = re.match(r"^([A-Za-z_]\w*)$", s)
    if m and m.group(1) in aliases:
        return aliases[m.group(1)]
    m = re.match(r"^([A-Za-z_]\w*)\s*\+\s*(\d+)$", s)
    if m and m.group(1) in aliases:
        return aliases[m.group(1)] + int(m.group(2))
    m = re.match(r"^([A-Za-z_]\w*)\s*\+\s*(\d+)\s*\*\s*(\d+)$", s)
    if m and m.group(1) in aliases:
        return aliases[m.group(1)] + int(m.group(2)) * int(m.group(3))
    return None


def is_deref(expr, aliases):
    s = expr.strip()
    for v in aliases:
        V = re.escape(v)
        if (re.search(r"\*\s*\(?\s*[A-Za-z_0-9 ]+?\s*\*\s*\)?\s*" + V + r"\b", s)
                or re.search(r"(?<![\w&])\*" + V + r"\b", s)
                or re.search(r"(?<![\w&])" + V + r"\s*\[\s*\d+\s*\]", s)):
            return True
    return False


VT_RE = re.compile(r"\(\s*\*\s*(?:\(\s*_DWORD\s*\*\s*\)\s*)?(\w+)\s*\+\s*(\d+)\s*\)\s*\)\s*\(")
VT_RE2 = re.compile(r"\(\s*\*\s*(\w+)\s*\)\s*\[\s*(\d+)\s*\]\s*\)\s*\(")


def _load_vtables():
    """class -> tuple of vtable slot targets (read from the PE)"""
    import struct
    import pefile
    pe = pefile.PE(os.path.join(ROOT, "FreeStyleU_DEVM.exe"), fast_load=True)
    base = pe.OPTIONAL_HEADER.ImageBase
    out = {}
    for cls, e in CLS.items():
        try:
            out[cls] = struct.unpack("<96I", pe.get_data(e["vt"] - base, 4 * 96))
        except Exception:
            pass
    return out


VT = _load_vtables()
LAYER_RE = re.compile(r"^(\w+)\s*=\s*.*\+\s*44\s*\)\s*\)\s*\([^,]+,\s*(0x[0-9A-Fa-f]+u?|\d+)\s*\)\s*;")
NUM_RE = re.compile(r"^-?(?:0x[0-9A-Fa-f]+u?|\d+)$")


def analyze_calls(lines_, pv, opvars, decl_el, fnkey, lobjs=None):
    aliases = {pv: 0}
    calls = []
    for li_, l in enumerate(lines_):
        st = l.strip()
        if not st or st.startswith("//"):
            continue
        m = re.match(r"^([A-Za-z_]\w*)\s*=\s*(.+);\s*$", st)
        if m:
            v = parse_ptr(m.group(2), aliases, decl_el)
            if v is not None:
                aliases[m.group(1)] = v
            elif is_deref(m.group(2), aliases):
                aliases.pop(m.group(1), None)
        m = re.match(r"^([A-Za-z_]\w*)\s*\+=\s*(\d+)\s*;$", st)
        if m and m.group(1) in aliases:
            aliases[m.group(1)] += int(m.group(2))
        for mm in re.finditer(r"\b(sub_[0-9A-F]{6})\s*\(", st):
            callee = mm.group(1)[4:].upper().rjust(8, "0")
            if callee == fnkey:
                continue
            argstr, _ = c2h.bal(st, mm.end() - 1)
            args = [a.strip() for a in c2h.split_args(argstr)]
            k = None
            k_idx = None
            val = False
            op_idx = None
            for i, a in enumerate(args):
                if a in opvars:
                    if op_idx is None:
                        op_idx = i
                    continue
                v = parse_ptr(a, aliases, decl_el)
                if v is not None:
                    if k is None:
                        k, k_idx = v, i
                elif is_deref(a, aliases):
                    val = True
            op_arg = None
            if k_idx is not None:
                if op_idx is not None and op_idx < k_idx:
                    op_arg = "op"
                elif op_idx is None and k_idx >= 1 and re.match(r"^-?(?:0x[0-9A-Fa-f]+u?|\d+)$", args[k_idx - 1]):
                    op_arg = c2hcase._num(args[k_idx - 1])
            calls.append(dict(callee=callee, k=k, val=val, op_arg=op_arg, args=args, line=st[:150],
                              opvars=opvars, idx=li_, lobjs=lobjs or {}, pv=pv, decl_el=decl_el))
        vts = [(mm, int(mm.group(2)) // 4) for mm in VT_RE.finditer(st)]
        vts += [(mm, int(mm.group(2))) for mm in VT_RE2.finditer(st)]
        for mm, slot in vts:
            obj = mm.group(1)
            if slot < 36 or slot > 90:
                continue
            argstr, _ = c2h.bal(st, mm.end() - 1)
            args = [a.strip() for a in c2h.split_args(argstr)]
            if len(args) < 2:
                continue
            k = k_idx = None
            val = False
            op_idx = None
            for i, a in enumerate(args):
                if a in opvars:
                    if op_idx is None:
                        op_idx = i
                    continue
                v = parse_ptr(a, aliases, decl_el)
                if v is not None:
                    if k is None:
                        k, k_idx = v, i
                elif is_deref(a, aliases):
                    val = True
            if k is None:
                continue
            if obj == "this":
                callee = "vt[%d]" % slot
            elif lobjs and obj in lobjs:
                callee = "vt[%d]@%d" % (slot, lobjs[obj])
            else:
                continue
            op_arg = None
            if op_idx is not None and op_idx < k_idx:
                op_arg = "op"
            elif k_idx >= 1 and NUM_RE.match(args[k_idx - 1]):
                op_arg = c2hcase._num(args[k_idx - 1])
            calls.append(dict(callee=callee, k=k, val=val, op_arg=op_arg, args=args, line=st[:150],
                              opvars=opvars, idx=li_, lobjs=lobjs or {}, pv=pv, decl_el=decl_el))
    return calls


_CAST_RE = re.compile(r"^\(\s*[A-Za-z_][\w\s]*\**\s*\)\s*")


def _obj_cls(args, lobjs, this_cls):
    """class of the object a callee is called on: a layer object (`v8 = vt[11](mgr, 76)`)
    or `this` (then it is the caller's own class)"""
    if not args:
        return None
    a0 = _CAST_RE.sub("", args[0]).strip()
    if a0 in (lobjs or {}):
        return IDMAP.get(lobjs[a0])
    if a0 == "this":
        return this_cls
    return None


def _via_obj_cls(info, sfn):
    """class of the object the sub-dispatcher `sfn` is called on inside `info`'s function"""
    # the object may be cast: sub_5EB290((const char ****)this, ...), sub_600990((int)this, ...)
    rx = re.compile(r"\bsub_" + sfn.upper().lstrip("0").rjust(6, "0") + r"\s*\(\s*"
                    r"(?:\(\s*[A-Za-z_][\w\s]*\**\s*\)\s*)?([A-Za-z_]\w*)")
    for l in info["body"]:
        m = rx.search(l)
        if m:
            c = _obj_cls([m.group(1)], info.get("lobjs"), info.get("cls"))
            if c:
                return c
    return None


def callee_param_index(callee, pname):
    allp = c2hcase._callee_params(c2hcase.full_sig(callee))
    return allp.index(pname) if pname in allp else None


# ----------------------------------------------------------------- per-function info
FN = {}


def fn_info(fn):
    if fn in FN:
        return FN[fn]
    r = disp2.parse(fn)
    body, sig, decls, blocks, ranges = c2hcase.case_blocks(fn, r["ov"], r["pv"])
    decl_el = {}
    for l in decls:
        m = c2hcase.DECL.match(l)
        if m:
            decl_el[m.group(2)] = c2h.elem_of(m.group(1).strip())
    opvars = set(c2hcase._op_aliases(body, r["ov"]))
    table = dict(r["table"])
    # sub-dispatchers called with (opcode, payload): their opcodes belong to this layer as well
    subs = []
    for c in analyze_calls(body, r["pv"], opvars, decl_el, fn):
        if c["k"] == 0 and c["op_arg"] == "op" and c["callee"] not in subs and c["callee"] not in FWDVT:
            subs.append(c["callee"])
    for callee in subs:
        try:
            sr = disp2.parse(callee)
        except Exception:
            continue
        for op, ent in sr["table"].items():
            if op == "default" or op in table:
                continue
            table[op] = dict(h=ent["h"], kind="sub", cond=ent["cond"], sub=ent["sub"], line=ent["line"],
                             sw=ent["sw"], via=callee)
    lobjs = {}
    for l in body:
        m = LAYER_RE.match(l.strip())
        if m:
            lobjs[m.group(1)] = c2hcase._num(m.group(2))
    FN[fn] = dict(ov=r["ov"], pv=r["pv"], body=body, decls=decls, decl_el=decl_el, opvars=opvars,
                  table=table, subs=subs, lobjs=lobjs)
    return FN[fn]


CALLEE = {}


def robust_extract(callee):
    """c2h.extract_follow + a retry with the scored payload parameter when the
    type-based pick (first pointer parameter) produced nothing"""
    try:
        r = c2h.extract_follow(callee)
    except Exception:
        r = None
    if r is not None and not c2h.render(r["seq"]):
        try:
            ov, pv = c2hcase.detect_params(callee)
            if pv and pv != r.get("pv"):
                r2 = c2h.extract(callee, pv=pv)
                if r2 is not None and c2h.render(r2["seq"]):
                    return r2
        except Exception:
            pass
    return r


def entry_for(cls, slot, op):
    """merged record for (class, slot, opcode); None when the opcode is not in that table"""
    key = (cls, slot, str(op))
    if key in ENTRY:
        return ENTRY[key]
    e = CLS.get(cls)
    fn = e.get(slot + "_fn") if e else None
    if not fn:
        return None
    info = fn_info(fn)
    info.setdefault("cls", cls)
    ent = info["table"].get(str(op))
    if ent is None:
        # not an explicit case: the opcode takes the default / else path (or an if-chain
        # branch) of the dispatcher -> run the full pipeline on that block
        if key in VISIT:
            return DUMMY
        VISIT.add(key)
        try:
            rec = build(fn, info, str(op), dict(kind="default", h="", cond=False, sub=False))
        except Exception as ex:
            rec = dict(op=str(op), kind="default", handler="", cond=False, sub=False, parts=[],
                       notes=["build failed: %s" % ex], layout="", total=0,
                       how="unresolved (build failed)", conf="low")
        VISIT.discard(key)
        if rec.get("how", "").startswith("unresolved"):
            return None
        rec.update(cls=cls, slot=slot, sw=fn)
        ENTRY[key] = rec
        return rec
    if key in VISIT:
        return DUMMY
    VISIT.add(key)
    rec = build(fn, info, str(op), ent)
    VISIT.discard(key)
    rec.update(cls=cls, slot=slot, sw=fn)
    ENTRY[key] = rec
    return rec


def _split_ann(layout):
    """layout string -> (head layout, annotation after the first ' | ' or None)"""
    if " | " in layout:
        head, ann = layout.split(" | ", 1)
        return head, ann
    return layout, None


def _layout_seq(layout):
    return parse_layout(_split_ann(layout)[0])


def _target_seq(rec):
    """(seq, annotation, extra notes, alternative seqs) for a forwarded target record"""
    layout = rec["layout"] or ""
    notes = []
    if " || " in layout:
        alts = rec.get("alts") or [dict(label="?", layout=a) for a in layout.split(" || ")]
        seqs = [parse_layout(_split_ann(a["layout"])[0]) for a in alts]
        anns = [_split_ann(a["layout"])[1] for a in alts]
        head = []
        for els in zip(*seqs):
            if all(x == els[0] for x in els):
                head.append(els[0])
            else:
                break
        cases = []
        for a, sq, an in zip(alts, seqs, anns):
            rem = c2h.render(sq[len(head):])
            lab = a["label"] + ((" | " + an) if an else "")
            if cases and cases[-1][1] == rem:
                cases[-1] = (cases[-1][0] + " || " + lab, rem)
            else:
                cases.append((lab, rem))
        ann = None
        if len(cases) > 1:
            ann = "alt: {%s}" % "; ".join("%s: %s" % (k, v) for k, v in cases)
        notes.append("the target has payload dependent alternatives; the common part is the layout, "
                     "the annotation lists the variants")
        return head, ann, notes, seqs
    head, ann = _split_ann(layout)
    return parse_layout(head), ann, notes, None


def extract_subs(callee):
    """handler level extraction that splits a payload-derived inner switch
    -> (head_seq, {subop: layout}, var, head_layout) or None"""
    key = callee.upper().lstrip("0").rjust(8, "0")
    if key not in c2h.fnmap:
        return None
    s, e, sig0 = c2h.fnmap[key]
    body = [l.rstrip("\n") for l in c2h.lines[s - 1:e]]
    sig = c2h.full_sig(key, s, e, sig0)
    inner = body[c2hcase._sig_end(body) + 1:]
    if inner and inner[0].strip() == "{":
        inner = inner[1:]
    if inner and inner[-1].strip() == "}":
        inner = inner[:-1]
    decls = [l for l in inner if c2hcase.DECL.match(l)]
    pv = None
    try:
        r0 = robust_extract(key)
        if r0:
            pv = r0.get("pv")
    except Exception:
        pv = None
    if not pv:
        ov, pv = c2hcase.detect_params(key)
    r = c2hcase._run(key, sig, decls, [], inner, pv)
    if r is None or not r.get("subs"):
        return None
    head = r.get("head") or ""
    return (parse_layout(head) if head else []), r["subs"], r.get("subvar") or "?", head


def _subs_note(es):
    _, cases, var, head = es[:4]
    if cases is None:
        return None
    if isinstance(cases, list):
        return "%s: {%s}" % (var, "; ".join("%s: %s" % (k, v) for k, v in cases))
    order = sorted(cases.items(), key=lambda kv: (kv[0] == "default",
                                                  int(kv[0]) if kv[0].lstrip("-").isdigit() else 0, kv[0]))
    return "%s: {%s}" % (var, "; ".join("%s: %s" % (k, v) for k, v in order if v))


ARM = {}


def extract_arms(callee):
    """handler level extraction for an if / else-if chain on a value read from the payload
    -> (head_seq, [(condition, layout)], var, head_layout) or None"""
    key = callee.upper().lstrip("0").rjust(8, "0")
    if key not in c2h.fnmap:
        return None
    if key in ARM:
        return ARM[key]
    res = None
    try:
        s, e, sig0 = c2h.fnmap[key]
        body = [l.rstrip("\n") for l in c2h.lines[s - 1:e]]
        sig = c2h.full_sig(key, s, e, sig0)
        inner = body[c2hcase._sig_end(body) + 1:]
        if inner and inner[0].strip() == "{":
            inner = inner[1:]
        if inner and inner[-1].strip() == "}":
            inner = inner[:-1]
        decls = [l for l in inner if c2hcase.DECL.match(l)]
        r0 = robust_extract(key)
        pv = r0.get("pv") if r0 else None
        if pv:
            sigs, conds, parent = arm_sigs(inner)
            pvv = c2hcase.payload_vars(inner, pv)
            read_arms = {}
            for i, l in enumerate(inner):
                st = l.strip()
                if not st or st.startswith("//") or c2hcase.DECL.match(l):
                    continue
                if _has_read(l, pvv):
                    for ch, a in sigs.get(i, ()):
                        read_arms.setdefault(ch, set()).add(a)
            multi = sorted(ch for ch, a in read_arms.items() if len(a) > 1)
            if not multi and len(read_arms) == 1:
                # a single `if (payload value == N) { read }` in the whole handler
                multi = sorted(read_arms)
            vars_ = set()
            for ch in multi:
                for a in range(max(read_arms[ch]) + 1):
                    m = re.match(r"^\*?\s*(?:\([^)]*\)\s*)?(\w+)\s*(?:==|!=|<=|>=|<|>)", conds.get((ch, a), ""))
                    if m:
                        vars_.add(m.group(1))
            pvals = payload_value_vars(inner, pv)
            pall = c2hcase.payload_vars(inner, pv)
            if multi and len(vars_) == 1 and vars_ <= pvv:
                var = vars_.pop()
                arms_of = {}
                for ch in multi:
                    a = set(read_arms[ch])
                    mx = max(a)
                    if not conds.get((ch, mx), "").startswith("else (not"):
                        a.add(mx + 1)
                    arms_of[ch] = sorted(a)
                struct = re.compile(r"^(?:\{|\}|else\b|if\b|switch\b|case\b.*:|default:|while\b|for\b|do\b|LABEL_\d+:$)")
                seqs = []
                ncomb = 1
                for ch in multi:
                    ncomb *= len(arms_of[ch])
                if ncomb > 16:
                    raise ValueError("too many arms")
                for asg in _enum_assign(multi, arms_of, parent):
                    keep = [l for i, l in enumerate(inner)
                            if struct.match(l.strip()) or _compat(sigs.get(i, frozenset()), asg, multi)]
                    rr = c2h.extract(key, body=c2hcase._synth(decls, [], keep), pv=pv, sig=sig)
                    if rr is None:
                        continue
                    label = _arm_label(asg, conds, parent, multi)
                    seqs.append((label, rr["seq"]))
                if seqs:
                    head = []
                    for els in zip(*[sq for _, sq in seqs]):
                        if all(x == els[0] for x in els):
                            head.append(els[0])
                        else:
                            break
                    cases = []
                    for label, sq in seqs:
                        rem = c2h.render(sq[len(head):])
                        if cases and cases[-1][1] == rem:
                            cases[-1] = (cases[-1][0] + " || " + label, rem)
                        else:
                            cases.append((label, rem))
                    if len(cases) > 1:
                        state = [c for c in sorted(set(conds.get((ch, a), "") for ch in multi for a in arms_of[ch]))
                                 if not cond_is_payload(c, pvals, pall)]
                        if state:
                            uni = union_arms([sq for _, sq in seqs])
                            res = (uni, None, var, c2h.render(uni))
                        else:
                            res = (head, cases, var, c2h.render(head))
    except Exception:
        res = None
    ARM[key] = res
    return res


def _arm_label(asg, conds, parent, multi):
    """short description of an arm assignment: the conditions that select it"""
    def _top(ch):
        p = (parent or {}).get(ch)
        while p is not None and p[0] not in multi:
            p = (parent or {}).get(p[0])
        return p
    cs = []
    for ch, a in sorted(asg.items()):
        t = (conds or {}).get((ch, a), "else")
        if t.startswith("else (not"):
            t = "else"
        if _top(ch) is not None and t == "else":
            continue            # implied by the enclosing arm
        cs.append(t)
    return " && ".join(cs) if cs else "else"


def _enum_assign(multi, arms_of, parent):
    """all assignments of arms to the multi chains that respect their nesting"""
    def _top(ch):
        p = (parent or {}).get(ch)
        while p is not None and p[0] not in multi:
            p = (parent or {}).get(p[0])
        return p

    def _enum(assign, todo):
        if not todo:
            return [assign]
        ch, rest = todo[0], todo[1:]
        out = []
        for arm in arms_of[ch]:
            a2 = dict(assign)
            a2[ch] = arm
            kids = [c for c in multi if _top(c) == (ch, arm)]
            out.extend(_enum(a2, kids + rest))
        return out

    return _enum({}, [c for c in multi if _top(c) is None])


def _compat(sg, asg, multi):
    for ch, arm in sg:
        if ch in asg:
            if asg[ch] != arm:
                return False
        elif ch in multi:
            return False        # inside a chain that is not active for this assignment
    return True


def callee_seq(c, op):
    """-> (seq, how, conf, notes, subs, alts) for the payload pointer passed in call c"""
    res = _callee_seq(c, op)
    if len(res) == 4:
        res = res + (None, None)
    elif len(res) == 5:
        res = res + (None,)
    return res


def _fwd_targets(callee, c, op):
    """targets of the FWDVT forwarder `callee` for the call c -> [(cls, slot, opcode)].
    Only rows whose buffer parameter is the payload pointer of this call are kept."""
    tg = []
    for x in FWDVT.get(callee) or ():
        if x["layer"] is None:
            continue
        slot = {40: "s40", 43: "s43"}.get(x["slot"])
        if slot is None:
            continue
        cls = IDMAP.get(x["layer"])
        if x["kind"] == "const":
            top = str(int(x["op"], 0))
        else:
            idx = callee_param_index(callee, x["op"])
            if idx is None or idx >= len(c["args"]):
                continue
            a = c["args"][idx]
            if re.match(r"^-?(?:0x[0-9A-Fa-f]+u?|\d+)$", a):
                top = str(c2hcase._num(a))
            elif a in (c.get("opvars") or ()):
                top = str(op)
            else:
                continue
        bidx = callee_param_index(callee, x.get("buf") or "")
        if bidx is None or bidx >= len(c["args"]):
            continue
        if c.get("pv") and parse_ptr(c["args"][bidx], {c["pv"]: 0}, c.get("decl_el") or {}) != 0:
            continue          # the forwarder gets something else than the payload buffer
        tg.append((cls, slot, top))
    return tg


def _fwd_one(callee, tgt, own, notes):
    """one forward target -> (seq, how, conf, notes, annotation, alternative seqs)"""
    cls, slot, top = tgt
    man = FWDRES.get(callee)
    if man and man.get("how") == "manual" and str(man.get("iop")) == top:
        tseq, ann, xn, alts = _target_seq(dict(layout=man["layout"]))
        how = "forward(manual) -> %s %s op %s" % (cls, slot, top)
        conf = "high"
        notes += list(man.get("notes") or []) + xn
    else:
        rec = entry_for(cls, slot, top)
        if rec is None:
            tseq, ann, alts = [], None, None
            how = "forward -> %s %s op %s (target has no such opcode)" % (cls, slot, top)
            conf = "low"
        else:
            tseq, ann, xn, alts = _target_seq(rec)
            how = "forward -> %s %s op %s [%s]" % (cls, slot, top, rec["how"])
            conf = rec["conf"]
            notes += list(rec.get("notes") or [])[:2] + xn
    merged, mn = merge_parts([("own", own, 0), ("target", tseq, 0)])
    notes += mn
    return merged, how, conf, notes, ann, alts


def _fwd_one_of(tg, own, notes, callee=None):
    """the forwarder picks one of several targets from the payload.
    -> (seq, how, conf, notes, annotation, alternative seqs): the layout is what every
    target shares (after merging the forwarder's own reads), the annotation lists the
    variants and the alternative seqs are the complete layouts (own + one target each)."""
    cases = []
    seen = set()
    for cls, slot, top in tg:
        if (cls, slot, top) in seen:
            continue                      # the same target reached from two call sites
        seen.add((cls, slot, top))
        rec = entry_for(cls, slot, top)
        if rec is None:
            continue
        tseq, ann, xn, _talts = _target_seq(rec)
        m, mn = merge_parts([("own", own, 0), ("target", tseq, 0)])
        man = FWDRES.get(callee) if callee else None
        if man and man.get("how") == "manual" and str(man.get("iop")) == top:
            # the target has a hand written description (flag dependent branches): keep the
            # table's flattened layout as the sequence and quote the description in a note
            xn = xn + ["target %s %s op %s, hand written: %s" % (cls, slot, top, man.get("layout", ""))]
        cases.append(("%s %s op %s" % (cls, slot, top), m, ann, xn + mn))
    if not cases:
        return own, "forward to ONE OF (no target has the opcode)", "low", notes, None, None
    head = []
    for els in zip(*[c[1] for c in cases]):
        if all(x == els[0] for x in els):
            head.append(els[0])
        else:
            break
    variants = []
    for label, m, ann, _xn in cases:
        rem = c2h.render(m[len(head):])
        lab = label + ((" | " + ann) if ann else "")
        if variants and variants[-1][1] == rem:
            variants[-1] = (variants[-1][0] + " || " + lab, rem)
        else:
            variants.append((lab, rem))
    ann = None
    if len(variants) > 1:
        ann = "alt: {%s}" % "; ".join("%s: %s" % (k, v or "(nothing more)") for k, v in variants)
        notes.append("the forwarder picks the target from the payload; the layout is the part "
                     "every target shares, the annotation lists the variants")
    for c in cases:
        notes.extend(c[3])
    how = "forward to ONE OF (depends on the payload): " + " | ".join(
        "%s: %s" % (c[0], c2h.render(c[1])[:120]) for c in cases)
    return head, how, ("med" if ann else "high"), notes, ann, [c[1] for c in cases]


def _callee_seq(c, op):
    callee = c["callee"]
    op_arg = c["op_arg"]
    objcls = _obj_cls(c.get("args"), c.get("lobjs"), c.get("cls"))
    key = (callee, op if op_arg == "op" else op_arg, c["k"],
           (c.get("cls") or objcls) if callee.startswith("vt[") else objcls)
    if key in CALLEE:
        return CALLEE[key]
    notes = []
    if callee.startswith("vt["):
        m = re.match(r"^vt\[(\d+)\](?:@(\d+))?$", callee)
        slot, layer = int(m.group(1)), m.group(2)
        cls = (IDMAP.get(int(layer)) if layer is not None else None) or c.get("cls") or ""
        if slot in (40, 43):
            sl = "s40" if slot == 40 else "s43"
            cls2 = IDMAP.get(int(layer)) if layer is not None else cls
            top = str(op if op_arg == "op" else op_arg) if op_arg is not None else None
            if top is None:
                res = ([], "forward -> %s %s (opcode unknown)" % (cls2, sl), "low", [])
            else:
                rec = entry_for(cls2, sl, top)
                if rec is None:
                    res = ([], "forward -> %s %s op %s (target has no such opcode)" % (cls2, sl, top), "low", [])
                else:
                    tseq, ann, xn, alts = _target_seq(rec)
                    res = (tseq, "forward -> %s %s op %s [%s]" % (cls2, sl, top, rec["how"]),
                           rec["conf"], list(rec.get("notes") or [])[:2] + xn, ann, alts)
        else:
            vt = VT.get(cls)
            a = ("%08X" % vt[slot]) if vt and slot < len(vt) else None
            if a and a in c2h.fnmap:
                r = robust_extract(a)
                seq = list(r["seq"]) if r else []
                subs = None
                try:
                    es = extract_subs(a) or extract_arms(a)
                    if es and es[1] is None:
                        seq = es[0]
                        notes.append("handler branches on %s, which is not a payload value (client state / call "
                                     "result): the layout is a union (upper bound)" % es[2])
                    elif es:
                        seq, subs = es[0], _subs_note(es)
                except Exception as ex:
                    notes.append("extract_subs failed: %s" % ex)
                conf = "high"
                if multi_arm_reads(a):
                    conf = "med"
                    notes.append("handler reads the payload in mutually exclusive branches: "
                                 "the layout is a union (upper bound)")
                how = "this->vt[%d] = sub_%s" % (slot, a)
                if FWDVT.get(a):
                    # the slot handler reads nothing itself: it hands the payload to another
                    # layer through vt[160] / vt[172] (`vt[44]` of ClubLobby / Lobby / MyClub)
                    tg = _fwd_targets(a, c, op)
                    if len(tg) == 1:
                        seq, fhow, fconf, notes, fann, falts = _fwd_one(a, tg[0], seq, notes)
                        res = (seq, how + ": " + fhow, fconf, notes, fann, falts)
                        CALLEE[key] = res
                        return res
                    if len(tg) > 1:
                        seq, fhow, fconf, notes, fann, falts = _fwd_one_of(tg, seq, notes, a)
                        res = (seq, how + ": " + fhow, fconf, notes, fann, falts)
                        CALLEE[key] = res
                        return res
                res = (seq, how, conf, notes, subs)
            else:
                res = ([], "this->vt[%d] (not a function)" % slot, "low", notes, None)
        CALLEE[key] = res
        return res
    if op_arg is not None:
        # the callee is itself an opcode dispatcher (it receives the opcode): follow the case
        # for THIS opcode.  The whole-function union and the forwards found in its other cases
        # (FWDVT / FWDRES below) must not leak into an opcode that never reaches them.
        o = op if op_arg == "op" else op_arg
        k2 = ("subdisp", callee, str(o))
        if k2 in VISIT:
            return ([], "sub-dispatch sub_%s op %s (cycle)" % (callee, o), "low", notes, None, None)
        sinfo = None
        try:
            sinfo = fn_info(callee)
        except Exception as ex:
            notes.append("fn_info(%s) failed: %s" % (callee, ex))
        if objcls and sinfo and not sinfo.get("cls"):
            sinfo = dict(sinfo, cls=objcls)
        if sinfo and sinfo.get("table"):
            VISIT.add(k2)
            srec = None
            try:
                sent = sinfo["table"].get(str(o)) or dict(kind="default", h="", cond=False, sub=False)
                srec = build(callee, sinfo, str(o), sent)
            except Exception as ex:
                notes.append("build(%s, %s) failed: %s" % (callee, o, ex))
            VISIT.discard(k2)
            if srec is not None:
                tseq, ann, xn, alts = _target_seq(srec)
                res = (tseq, "sub-dispatch sub_%s op %s: %s" % (callee, o, srec.get("how", "")),
                       srec.get("conf", "med"),
                       notes + list(srec.get("notes") or [])[:2] + xn, ann, alts)
                CALLEE[key] = res
                return res
    own = []
    try:
        ro = robust_extract(callee)
        if ro:
            own = list(ro["seq"])
            for n in ro.get("sentinel") or []:
                if n not in notes:
                    notes.append(n)
    except Exception as ex:
        notes.append("extract(%s) failed: %s" % (callee, ex))
    if FWDVT.get(callee):
        tg = _fwd_targets(callee, c, op)
        if len(tg) > 1:
            res = _fwd_one_of(tg, own, notes, callee)
            CALLEE[key] = res
            return res
        if len(tg) == 1:
            res = _fwd_one(callee, tg[0], own, notes)
            CALLEE[key] = res
            return res
    if callee in FWDRES:
        fr = FWDRES[callee]
        tseq, ann, xn, alts = _target_seq(dict(layout=fr["layout"]))
        conf = "med" if len(fr.get("ops") or []) == 1 else "low"
        merged, mn = merge_parts([("own", own, 0), ("target", tseq, 0)])
        res = (merged, "forward[%s iop %s] %s" % (fr.get("cls", "?"), fr.get("iop"), fr.get("how", "")), conf,
               notes + mn + xn + list(fr.get("notes") or []), ann, alts)
        CALLEE[key] = res
        return res
    if op_arg is not None:
        o = op if op_arg == "op" else op_arg
        try:
            r = c2hcase.extract_case_follow(callee, o)
        except Exception as ex:
            r = None
            notes.append("extract_case_follow failed: %s" % ex)
        if r is None:
            res = ([], "sub-dispatch sub_%s (op %s: no block)" % (callee, o), "low", notes)
        else:
            res = (r["seq"], "sub-dispatch sub_%s op %s%s" % (callee, o, (" -> " + r["via"]) if r.get("via") else ""),
                   "med", notes)
        CALLEE[key] = res
        return res
    try:
        r = robust_extract(callee)
    except Exception as ex:
        r = None
        notes.append("extract_follow failed: %s" % ex)
    if r is None:
        res = ([], "sub_%s (not found)" % callee, "low", notes, None)
    else:
        subs = None
        try:
            es = extract_subs(callee) or extract_arms(callee)
            if es and es[1] is None:
                own = es[0]
                notes.append("handler branches on %s, which is not a payload value (client state / call result): "
                             "the layout is a union (upper bound)" % es[2])
            elif es:
                own, subs = es[0], _subs_note(es)
                notes.append("handler dispatches on %s (read from the payload); per-case layouts are listed" % es[2])
        except Exception as ex:
            notes.append("extract_subs failed: %s" % ex)
        conf = "high"
        if multi_arm_reads(callee):
            conf = "med"
            notes.append("handler reads the payload in mutually exclusive branches: "
                         "the layout is a union (upper bound)")
        res = (own, "sub_%s%s" % (callee, (" -> " + r["via"]) if r.get("via") else ""), conf, notes, subs)
    CALLEE[key] = res
    return res


_CALL_RE = re.compile(r"\b(?:sub_[0-9A-Fa-f]+|unknown_libname_\d+|[A-Za-z_]\w*::\w+)\s*\(")
_VCALL_RE = re.compile(r"__(?:thiscall|stdcall|cdecl|fastcall|userpurge)")
_MACRO_RE = re.compile(r"\b(?:LOBYTE|HIBYTE|LOWORD|HIWORD|LODWORD|HIDWORD|SLODWORD|SHIDWORD|COERCE_FLOAT|"
                       r"BYTE\d|WORD\d|DWORD\d|QWORD\d|LOQWORD|HIQWORD)\s*\(")
_IDCALL_RE = re.compile(r"\b([A-Za-z_]\w*)\s*\(")


def payload_value_vars(body, pv):
    """payload-derived variables that hold a VALUE read from the payload: at least one
    assignment dereferences a payload-derived pointer (or copies such a value).  The payload
    pointer itself, cursors, call results and client state are not payload values."""
    pvv = c2hcase.payload_vars(body, pv)
    by_lhs = {}
    for l in body:
        st = l.strip()
        m = re.match(r"^([A-Za-z_]\w*)\s*=\s*(.+);\s*$", st)
        if m and m.group(1) in pvv and m.group(1) != pv:
            by_lhs.setdefault(m.group(1), []).append(m.group(2))
    state = {}                      # lhs -> "val" | "copy" | "bad"
    for lhs, rhss in by_lhs.items():
        if any(_CALL_RE.search(r) or (_VCALL_RE.search(r) and re.search(r"\)\s*\(", r))
               or re.search(r"\bthis\b", r) for r in rhss):
            state[lhs] = "bad"
            continue
        deref = False
        for rhs in rhss:
            r2 = c2hcase.CAST_RE.sub("", rhs)
            for v in pvv:
                V = re.escape(v)
                if re.search(r"\*\s*(?:\([^()]*\)\s*)*" + V + r"\b", r2) \
                        or re.search(r"\*\s*\([^()]*\b" + V + r"\b[^()]*\)", r2) \
                        or re.search(r"(?<![\w&])" + V + r"\s*\[", r2):
                    deref = True
                    break
            if deref:
                break
        if deref:
            state[lhs] = "val"
            continue
        called = False
        for rhs in rhss:
            r3 = _MACRO_RE.sub("(", c2hcase.CAST_RE.sub("", rhs))
            for mm in _IDCALL_RE.finditer(r3):
                nm = mm.group(1)
                if nm == "sizeof" or (nm.startswith("_") and nm.isupper()):
                    continue
                called = True
                break
            if called:
                break
        state[lhs] = "bad" if called else "copy"
    for _ in range(5):
        for lhs, st in list(state.items()):
            if st != "copy":
                continue
            toks = [t for rhs in by_lhs[lhs] for t in re.findall(r"[A-Za-z_]\w*", c2hcase.CAST_RE.sub("", rhs))]
            if toks and all(state.get(t) == "val" for t in toks):
                state[lhs] = "val"
    return {lhs for lhs, st in state.items() if st == "val"}


def cond_is_payload(cond, pvals, pvv=None):
    """does the condition only compare values read from the payload with constants?
    pvals: payload value variables, pvv: every payload-derived variable (pointers / cursors
    included).  A bare pointer or cursor in the condition is client state, not payload."""
    if not cond or cond.startswith("else"):
        return True
    c = c2hcase.CAST_RE.sub("", cond)
    c = re.sub(r"\b(?:nullptr|NULL)\b", "0", c)
    c = re.sub(r"'(?:[^'\\]|\\.)'", "0", c)
    c = re.sub(r"\b\d+(?:\.\d+)?(?:[uUlLfF]+)\b", "0", c)
    if pvv:
        for v in sorted(pvv, key=len, reverse=True):
            V = re.escape(v)
            c = re.sub(r"\*\s*(?:\([^()]*\)\s*)*" + V + r"\b", "0", c)
            c = re.sub(r"\*\s*\([^()]*\b" + V + r"\b[^()]*\)", "0", c)
            c = re.sub(r"(?<![\w&])" + V + r"\s*\[", "0[", c)
    for tok in re.findall(r"[A-Za-z_]\w*", c):
        if tok in pvals or tok == "sizeof":
            continue
        return False
    return True


def _union_tree(a, b):
    out = []
    i = j = 0
    while i < len(a) or j < len(b):
        x = a[i] if i < len(a) else None
        y = b[j] if j < len(b) else None
        if x is not None and y is not None and x == y:
            out.append(x)
            i += 1
            j += 1
            continue
        if x is not None and y is not None and x[0] == "g" and y[0] == "g" and x[1] == y[1]:
            out.append(["g", x[1], _union_tree(x[2], y[2])])
            i += 1
            j += 1
            continue
        if x is not None:
            out.append(x)
            i += 1
        if y is not None:
            out.append(y)
            j += 1
    return out


def union_arms(seqs):
    """upper bound for mutually exclusive alternatives of one handler: what they share is
    kept once, the rest is concatenated (inside its loop group when there is one)"""
    seqs = [s for s in seqs if s is not None]
    if not seqs:
        return []
    t = c2h.tree(seqs[0])
    for sq in seqs[1:]:
        t = _union_tree(t, c2h.tree(sq))
    return c2h.flatten(t)


def _has_read(l, pvv):
    """does the statement read through one of the payload variables?"""
    for v in pvv:
        V = re.escape(v)
        if (re.search(r"\*\s*\(?\s*[A-Za-z_0-9 ]+?\s*\*\s*\)?\s*" + V + r"\b", l)
                or re.search(r"(?<![\w&])\*" + V + r"\b", l)
                or re.search(r"(?<![\w&])" + V + r"\s*\[\s*\d+\s*\]", l)
                or re.search(r"(?:memcpy|strcpy|strncpy)\([^;]*,\s*(?:\(char \*\))?" + V + r"\b", l)):
            return True
    return False


MAR = {}


def multi_arm_reads(key):
    """does the function read the payload in >= 2 arms of one if / else chain?"""
    key = key.upper().lstrip("0").rjust(8, "0")
    if key in MAR:
        return MAR[key]
    res = False
    try:
        if key in c2h.fnmap:
            s, e, sig0 = c2h.fnmap[key]
            body = [l.rstrip("\n") for l in c2h.lines[s - 1:e]]
            r0 = robust_extract(key)
            pv = r0.get("pv") if r0 else None
            if pv:
                sigs, _c, _p = arm_sigs(body)
                pvv = c2hcase.payload_vars(body, pv)
                arms = {}
                for i, l in enumerate(body):
                    st = l.strip()
                    if not st or st.startswith("//") or c2hcase.DECL.match(l):
                        continue
                    if _has_read(l, pvv):
                        for ch, a in sigs.get(i, ()):
                            arms.setdefault(ch, set()).add(a)
                res = any(len(v) > 1 for v in arms.values())
    except Exception:
        res = False
    MAR[key] = res
    return res


def arm_sigs(lines_):
    """-> (line index -> frozenset of (chain, arm) of the enclosing if / else-if / else arms,
    {(chain, arm): condition text})"""
    sigs = {}
    conds = {}
    parent = {}
    stack = []
    chain = [0]
    last_if = [None]

    def cur():
        return frozenset((f["chain"], f["arm"]) for f in stack if f["kind"] in ("if", "else"))

    for i, raw in enumerate(lines_):
        l = c2hcase._clean(raw).strip()
        while l.startswith("}"):
            l = l[1:].strip()
            if stack:
                f = stack.pop()
                if f["kind"] in ("if", "else"):
                    last_if[0] = (f["chain"], f["arm"])
        sigs[i] = cur()
        if not l or l.startswith("//"):
            continue
        if l == "{":
            if stack and stack[-1].get("expect"):
                stack[-1]["expect"] = False
                stack[-1]["single"] = False
            continue
        m = re.match(r"^(else\s+)?if\s*\((.*)\)\s*(\{)?\s*$", l)
        if m:
            if m.group(1):
                if last_if[0] is None:
                    chain[0] += 1
                    ch, arm = chain[0], 0
                else:
                    ch, arm = last_if[0][0], last_if[0][1] + 1
                while stack and stack[-1]["kind"] in ("if", "else") and stack[-1].get("single"):
                    stack.pop()
            else:
                chain[0] += 1
                ch, arm = chain[0], 0
            br = bool(m.group(3))
            conds.setdefault((ch, arm), m.group(2).strip())
            encl = [f for f in stack if f["kind"] in ("if", "else")]
            if ch not in parent:
                parent[ch] = (encl[-1]["chain"], encl[-1]["arm"]) if encl else None
            stack.append(dict(kind="if", chain=ch, arm=arm, single=not br, expect=not br))
            continue
        m = re.match(r"^else\s*(\{)?\s*$", l)
        if m:
            if last_if[0] is None:
                chain[0] += 1
                ch, arm = chain[0], -1
            else:
                ch, arm = last_if[0][0], last_if[0][1]
            br = bool(m.group(1))
            prev = conds.get((ch, arm), "?")
            conds.setdefault((ch, arm + 1), "else (not %s)" % prev)
            stack.append(dict(kind="else", chain=ch, arm=arm + 1, single=not br, expect=not br))
            continue
        m = re.match(r"^(?:switch|while|for|do)\b.*?(\{)?\s*$", l)
        if m:
            br = bool(m.group(1))
            stack.append(dict(kind="block", chain=0, arm=0, single=not br, expect=not br))
            continue
        if stack and stack[-1].get("single"):
            f = stack.pop()
            if f["kind"] in ("if", "else"):
                last_if[0] = (f["chain"], f["arm"])
    return sigs, conds, parent


def _ann(lay, psubs, psubs_ann):
    if psubs:
        lay = (lay + " | " if lay else "") + \
              "; ".join("sub %s: %s" % (k, v) for k, v in sorted(psubs.items()) if v)
    seen = set()
    for ann in psubs_ann:
        if not ann or ann in seen:
            continue
        seen.add(ann)
        lay = (lay + " | " if lay else "") + ann
    return lay


def build(fn, info, op, ent):
    ov, pv = info["ov"], info["pv"]
    rec = dict(op=op, kind=ent["kind"], handler=ent.get("h") or "", cond=bool(ent.get("cond")),
               sub=bool(ent.get("sub")), parts=[], notes=[])
    if ent["kind"] == "sub":
        sfn = ent["via"]
        sinfo = fn_info(sfn)
        objcls = _via_obj_cls(info, sfn)
        if objcls and not sinfo.get("cls"):
            sinfo = dict(sinfo, cls=objcls)
        sent = sinfo["table"].get(str(op))
        if sent is None or sent.get("kind") == "sub":
            rec.update(layout="", total=0, how="sub-dispatch sub_%s op %s (no block)" % (sfn, op), conf="low")
            return rec
        srec = build(sfn, sinfo, str(op), sent)
        srec["kind"] = "sub"
        srec["via"] = sfn
        srec["how"] = "sub-dispatch via sub_%s: %s" % (sfn, srec["how"])
        srec["handler"] = srec["handler"] or (ent.get("h") or "")
        srec["notes"] = list(srec.get("notes") or [])
        return srec
    hint = ent.get("h") or ""
    hsub = hint[4:10] if hint.startswith("sub_") else None
    try:
        sels = c2hcase._select(fn, op, pv, ov, handler=hsub, all_=True) or []
    except Exception as ex:
        sels = []
        rec["notes"].append("_select failed: %s" % ex)
    if not sels:
        rec.update(layout="", total=0, how="unresolved (no block for this opcode)", conf="low", parts=[])
        return rec
    _st = c2hcase.LAST_IF_STATE.get(str(op))
    if _st:
        rec["notes"].append("the branch is only taken when %s (client state); when it is not, "
                            "the payload is not read" % _st)
    paths = []          # [name, parts, part_strs, subs, confs, isdef]
    seen_sigs = set()
    dupnames = []       # parts that repeat an earlier part (same sequence, same offset)
    for si, sel in enumerate(sels):
        sig, decls, pre, blk, isdef = sel
        nm = "case" if si == 0 else "case#%d" % (si + 1)
        tail = []
        for l in blk:
            m = re.match(r"^\s*goto\s+(LABEL_\d+)\s*;", l)
            if not m:
                continue
            lab = m.group(1)
            for i, x in enumerate(info["body"]):
                if x.strip() == lab + ":":
                    depth = 0
                    for j in range(i + 1, len(info["body"])):
                        st2 = info["body"][j].strip()
                        if re.match(r"^LABEL_\d+:$", st2):
                            break
                        if depth == 0 and (st2 == "}" or st2 == "break;"
                                           or re.match(r"^(?:case\s+.*|default)\s*:", st2)):
                            break
                        cl = c2hcase._clean(info["body"][j])
                        depth += cl.count("{") - cl.count("}")
                        tail.append(info["body"][j])
                    break
        if tail:
            blk = blk + tail
            rec["notes"].append("case ends in goto; the code after the label is included")
        try:
            r = c2hcase._run(fn, sig, decls, pre, blk, pv)
        except Exception as ex:
            r = None
            rec["notes"].append("_run failed: %s" % ex)
        cseq = list(r["seq"]) if r else []
        sn = [n for n in ((r or {}).get("sentinel") or []) if n not in rec["notes"]]
        rec["notes"].extend(sn)
        pparts = [(nm, cseq, 0)]
        palts = [None]
        pstrs = ["%s: %s" % (nm, c2h.render(cseq))]
        pconfs = []
        psigs = [frozenset()]
        psubs = r.get("subs") if r else None
        pnotes = []
        psubs_ann = []
        asigs, aconds, aparent = arm_sigs(pre + blk)
        for c in analyze_calls(pre + blk, pv, info["opvars"], info["decl_el"], fn, info.get("lobjs")):
            c["cls"] = info.get("cls")
            if c["k"] is not None:
                res2 = callee_seq(c, op)
                seq2, how2, conf2, notes2, subs2 = res2[:5]
                alts2 = res2[5] if len(res2) > 5 else None
                if seq2 or subs2:
                    nm2 = "sub_%s@%d" % (c["callee"], c["k"])
                    r2 = c2h.render(seq2)
                    if not any(c2h.render(p[1]) == r2 and p[2] == c["k"] for p in pparts):
                        pparts.append((nm2, seq2, c["k"]))
                        palts.append(alts2)
                        pconfs.append(conf2)
                        psigs.append(asigs.get(c.get("idx"), frozenset()))
                        pstrs.append("%s [%s]: %s%s" % (nm2, how2, r2, (" | " + subs2) if subs2 else ""))
                        if subs2 and subs2 not in psubs_ann:
                            psubs_ann.append(subs2)
                    else:
                        # e.g. the case calls sub_5EB290 (which calls vt[44]) and vt[44] itself:
                        # merging the same sequence twice would double every loop group
                        dupnames.append(nm2)
                pnotes.extend(notes2)
            elif c["val"]:
                pnotes.append("sub_%s receives a value read from the payload, not a pointer" % c["callee"])
        key = tuple(sorted(("case" if p[0].startswith("case") else p[0], c2h.render(p[1]), p[2]) for p in pparts))
        if key in seen_sigs:
            continue
        seen_sigs.add(key)
        paths.append([nm, pparts, pstrs, psubs, pconfs, isdef, pnotes, psubs_ann, psigs,
                      asigs, aconds, aparent, list(pre) + list(blk), sig, decls, palts])
    if not paths:
        rec.update(layout="", total=0, how="unresolved (no block for this opcode)", conf="low", parts=[])
        return rec
    layouts = []
    totals = []
    names = []
    for path in paths:
        nm, pparts, pstrs, psubs, pconfs, isdef, pnotes, psubs_ann = path[:8]
        merged, mnotes = merge_parts(pparts)
        rec["notes"].extend(mnotes)
        rec["notes"].extend(pnotes)
        rec["parts"].extend(pstrs)
        lay = _ann(c2h.render(merged), psubs, psubs_ann)
        layouts.append(lay)
        totals.append(total(merged))
        names.append(" + ".join(p[0] for p in pparts))
    anydef = any(p[5] for p in paths)
    confs = [c for p in paths for c in p[4]]
    if len(paths) > 1:
        # state dependent dispatch: the client picks one of the paths, the server cannot,
        # so the safe layout is the union of all of them
        allparts = []
        for path in paths:
            palts = path[15] if len(path) > 15 else [None] * len(path[1])
            for p, al in zip(path[1], palts):
                allparts.append((p[0], union_arms(al) if al else p[1], p[2]))
        merged, mnotes = merge_parts(allparts)
        rec["notes"].extend(mnotes)
        rec["layout"] = _ann(c2h.render(merged), paths[0][3],
                             [a for p in paths for a in p[7] if not a.startswith("alt: ")])
        rec["total"] = total(merged)
        rec["how"] = ("union (state dependent dispatch, one of): "
                      + " || ".join("[%s] %s" % (n, l or "(no payload read)") for n, l in zip(names, layouts)))
        rec["conf"] = "med"
        return rec
    pparts = paths[0][1]
    psigs = paths[0][8] if len(paths[0]) > 8 else [frozenset()] * len(pparts)
    chains = {}
    for sg in psigs:
        for ch, arm in sg:
            chains.setdefault(ch, set()).add(arm)
    if len(paths[0]) > 11:
        asigs, aconds, aparent, lines_, sig_, decls_ = paths[0][9:15]
    else:
        asigs = aconds = aparent = lines_ = sig_ = decls_ = None
    read_arms = {}
    if asigs is not None:
        pvv = c2hcase.payload_vars(lines_, pv)
        for i, l in enumerate(lines_):
            st = l.strip()
            if not st or st.startswith("//"):
                continue
            if _has_read(l, pvv):
                for ch, arm in asigs.get(i, ()):
                    read_arms.setdefault(ch, set()).add(arm)
    multi = sorted(set(ch for ch, arms in chains.items() if len(arms) > 1) |
                   set(ch for ch, arms in read_arms.items() if len(arms) > 1))
    if multi:
        # reads / handlers in different arms of the same if / else-if / else chain never run together
        struct = re.compile(r"^(?:\{|\}|else\b|if\b|switch\b|case\b.*:|default:|while\b|for\b|do\b|LABEL_\d+:$)")
        def _arms(ch):
            a = set(chains.get(ch) or read_arms[ch])
            mx = max(a)
            if not (aconds or {}).get((ch, mx), "").startswith("else (not"):
                a.add(mx + 1)          # an `else if` chain has an implicit final else
            return sorted(a)

        arms_of = {ch: _arms(ch) for ch in multi}

        alts = []
        arm_seqs = []
        seen_alt = set()
        for asg in _enum_assign(multi, arms_of, aparent):
            sel = [pi for pi, sg in enumerate(psigs) if _compat(sg, asg, multi)]
            if not sel:
                continue
            parts = [pparts[pi] for pi in sel]
            if asigs is not None:
                keep = [l for i, l in enumerate(lines_)
                        if struct.match(l.strip()) or _compat(asigs.get(i, frozenset()), asg, multi)]
                try:
                    r = c2hcase._run(fn, sig_, decls_, [], keep, pv)
                    parts = [("case", list(r["seq"]) if r else [], 0)] + parts[1:]
                    subs_a = r.get("subs") if r else None
                    arm_seqs.append(list(r["seq"]) if r else [])
                except Exception:
                    subs_a = paths[0][3]
            else:
                subs_a = paths[0][3]
            mg, _mn = merge_parts(parts)
            lay = _ann(c2h.render(mg), subs_a, paths[0][7])
            if lay in seen_alt:
                continue
            seen_alt.add(lay)
            nm = " + ".join(p[0] for p in parts)
            cs = _arm_label(asg, aconds, aparent, multi)
            if cs:
                nm += "; " + cs
            alts.append((lay, nm, cs))
        if len(alts) > 1:
            pvals = payload_value_vars(lines_, pv) if lines_ is not None else set()
            pall = c2hcase.payload_vars(lines_, pv) if lines_ is not None else None
            state = sorted(set(c for ch in multi for a in arms_of[ch]
                               for c in [(aconds or {}).get((ch, a), "")]
                               if not cond_is_payload(c, pvals, pall)))
            if state:
                uni = union_arms(arm_seqs) if arm_seqs else pparts[0][1]
                palts = paths[0][15] if len(paths[0]) > 15 else [None] * len(pparts)
                uparts = [("case", uni, 0)] + [(p[0], union_arms(al) if al else p[1], p[2])
                                               for p, al in zip(pparts[1:], palts[1:])]
                mg, mn = merge_parts(uparts)
                rec["notes"].extend(mn)
                rec["layout"] = _ann(c2h.render(mg), paths[0][3],
                                     [a for a in paths[0][7] if not a.startswith("alt: ")])
                rec["total"] = total(mg)
                rec["how"] = ("union (branches on client state: %s): " % "; ".join(state[:2])
                              + " || ".join("[%s] %s" % (n, l or "(no payload read)") for l, n, _ in alts))
                rec["conf"] = "med"
                return rec
            rec["layout"] = " || ".join(l or "(no payload read)" for l, _, _ in alts)
            rec["total"] = None
            rec["how"] = "alternatives (if/else arms): " + " || ".join("[%s]" % n for _, n, _ in alts)
            rec["alts"] = [dict(label=cs or "else", layout=l) for l, _, cs in alts]
            rec["conf"] = "med"
            return rec
    rec["layout"] = layouts[0]
    rec["total"] = totals[0]
    # a part that forwards to one of several targets: the layout only holds the part every
    # target shares (the variants are in the annotation), so the entry is never "high"
    one_of = any("ONE OF" in s for s in paths[0][2])
    if paths[0][3]:
        rec["how"] = "case with sub-opcode switch"
        rec["conf"] = "med"
    elif not any(c2h.render(s) for _, s, _ in pparts) and not one_of:
        rec["how"] = "no payload read"
        rec["conf"] = "med" if anydef else "high"
    elif len(pparts) == 1:
        rec["how"] = "case body"
        rec["conf"] = "med" if (anydef or one_of) else "high"
    else:
        rec["how"] = "union: " + " + ".join([p[0] for p in pparts] + dupnames)
        rec["conf"] = "med" if ("low" in confs or anydef or one_of) else "high"
    return rec


def main():
    out = []
    stat = collections.Counter()
    for e in D:
        for slot in ("s40", "s43"):
            fn = e.get(slot + "_fn")
            if not fn:
                continue
            info = fn_info(fn)
            ops = list(info["table"])
            try:
                # opcodes that only appear in `if (opcode == N)` / `if (opcode != N)` guards
                for k in c2hcase.if_blocks(info["body"], info["ov"]):
                    if k not in info["table"]:
                        ops.append(k)
            except Exception as ex:
                print("if_blocks failed for", fn, ex)
            for op in ops:
                if ".." in op:
                    lo, hi = [int(x) for x in op.split("..")]
                    ops = [str(x) for x in range(lo, hi + 1)]
                else:
                    ops = [op]
                for o in ops:
                    rec = entry_for(e["cls"], slot, o)
                    if rec is None:
                        continue
                    stat[rec["how"].split(" ")[0]] += 1
                    stat["conf:" + rec["conf"]] += 1
                    out.append(rec)
    json.dump(out, open(R + "c2h_opcodes.json", "w"), indent=1)
    with open(R + "c2h_opcodes.txt", "w") as f:
        for r in sorted(out, key=lambda x: (x["cls"], x["slot"], x["op"] == "default",
                                            int(x["op"]) if x["op"].isdigit() else 0)):
            f.write("%-42s %s op=%-6s %-14s %-5s %s\n      %s\n" % (
                r["cls"], r["slot"], r["op"], r["handler"] or "-", r["conf"], r["how"], r["layout"][:900]))
            for p in r["parts"][1:]:
                f.write("      + %s\n" % p[:300])
            for n in r["notes"][:3]:
                f.write("      ? %s\n" % n[:200])
    print("entries:", len(out))
    for k, v in sorted(stat.items()):
        print("  %-22s %d" % (k, v))
    print("with layout:", sum(1 for r in out if r["layout"]))


if __name__ == "__main__":
    main()
