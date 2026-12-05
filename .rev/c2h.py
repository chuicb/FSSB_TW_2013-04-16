#!/usr/bin/env python3
"""Extract the read sequence (payload layout) of a C2H packet handler.

Idioms handled:
  A) raw pointer walk:   Src = a2; v = *(_DWORD *)Src; Src = (char *)Src + 4; ...
  B) CPacketDecomposer:  sub_C6F080(d, dst, n); sub_C6F1A0(d, &v); ...
Output: ordered list of (kind, size, loop) with padding detection.
"""
import pickle, re, sys, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IDX = ROOT + "/.rev/idx.pkl"
CFILE = ROOT + "/FreeStyleU_DEVM.exe.c"
funcs = pickle.load(open(IDX, "rb"))
lines = open(CFILE, encoding="utf-8", errors="replace").readlines()
fnmap = {a.lstrip("0").rjust(8, "0").upper(): (s, e, n) for a, s, e, n in funcs}

GETS = {
    "sub_C6F080": ("bytes", 1),
    "sub_C6F0E0": ("u8", None),
    "sub_C6F320": ("u8", None),
    "sub_C6F140": ("u16", None),
    "sub_C6F1A0": ("u32", None),
    "sub_C6F200": ("u32", None),
    "sub_C6F260": ("u32", None),
    "sub_C6F2C0": ("u32", None),
}
GET_RX = re.compile(r"\b(sub_C6F[0-9A-F]{3})\(")
ELEM = {
    "char": 1, "_BYTE": 1, "unsigned __int8": 1, "__int8": 1, "void": 1, "bool": 1,
    "short": 2, "_WORD": 2, "__int16": 2, "unsigned __int16": 2, "u_short": 2,
    "int": 4, "_DWORD": 4, "unsigned int": 4, "float": 4, "long": 4,
    "unsigned __int32": 4, "signed int": 4,
    "__int64": 8, "_QWORD": 8, "unsigned __int64": 8, "double": 8, "LONGLONG": 8,
    "__int128": 16, "_OWORD": 16,
}
T = r"([A-Za-z_0-9 ]+?)"
SZ = {1: "u8", 2: "u16", 4: "u32", 8: "u64", 16: "u128"}
# sizeof(<type name>): the single word types (the multi word ones are in ELEM)
_TYPE_SIZE = {k: v for k, v in ELEM.items() if " " not in k}
_TYPE_SIZE.update({"BYTE": 1, "WORD": 2, "DWORD": 4, "QWORD": 8, "OWORD": 16, "BOOL": 1,
                   "CHAR": 1, "SHORT": 2, "LONG": 4, "ULONG": 4, "UINT": 4, "WCHAR_T": 2,
                   "size_t": 4, "INT": 4, "FLOAT": 4, "DOUBLE": 8})
# sizeof(<global>) for the globals the handlers memcpy into; sizes read from the
# disassembly (`push 0xf` in front of the memcpy call)
_GLOBAL_SIZE = {"byte_11B13F0": 15}
CAST_RE = re.compile(r"^\(\s*(?:const\s+)?" + T + r"\s*\*\s*\)")
VAR_RE = re.compile(r"^([A-Za-z_]\w*)")


def split_args(s):
    out, depth, cur = [], 0, []
    for ch in s:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            if depth == 0:
                break
            depth -= 1
        if ch == "," and depth == 0:
            out.append("".join(cur).strip()); cur = []
        else:
            cur.append(ch)
    if cur:
        out.append("".join(cur).strip())
    return out


def bal(s, start):
    d = 0
    for i in range(start, len(s)):
        if s[i] == "(":
            d += 1
        elif s[i] == ")":
            d -= 1
            if d == 0:
                return s[start + 1:i], i
    return s[start + 1:], len(s) - 1


_COPY_CALL = re.compile(r"^(?:return\s+)?(?:[A-Za-z_]\w*\s*=\s*)?"
                         r"(?:\(\s*(?:const\s+)?[A-Za-z_][\w\s]*\*+\s*\)\s*)?"
                         r"(?:memcpy|strncpy|qmemcpy|memmove)\s*\(")


def _copy_call(st):
    """-> (dst, src, size) of a whole copy-call statement, or None.
    Covers `memcpy(dst, src, n);`, `v = memcpy(dst, src, n);`,
    `return memcpy(dst, src, n);` and `return (char *)memmove(dst, src, n) + k;`
    (a tail copy: the handler returns the end of the copied block)."""
    m = _COPY_CALL.match(st)
    if not m:
        return None
    inner, end = bal(st, m.end() - 1)
    rest = st[end + 1:].strip()
    if rest != ";" and not (st.startswith("return") and re.match(r"^[+-]\s*.+;$", rest)):
        return None
    args = [a.strip() for a in split_args(inner)]
    if len(args) != 3:
        return None
    return args[0], args[1], args[2]


def param_types(sig):
    m = re.search(r"\((.*)\)\s*$", sig)
    if not m:
        return {}
    res = {}
    for p in split_args(m.group(1)):
        p = p.strip()
        if p in ("", "void"):
            continue
        pm = re.match(r"(.+?)\s*(\w+)$", p)
        if not pm or pm.group(2) in ("__int8", "__int16", "__int32", "__int64"):
            continue
        t = pm.group(1).strip()
        isptr = t.endswith("*")
        base = t.rstrip("*").strip()
        res[pm.group(2)] = (base, isptr)
    return res


def ptr_expr(rhs):
    """non-deref pointer expression -> (var, idx, cast, indexed, sumf, rcast) or None
    cast  = type the arithmetic is done in (innermost cast)
    rcast = type of the resulting pointer (outermost cast)"""
    s = rhs.strip()
    cast = None
    rcast = None
    sumf = False
    m = CAST_RE.match(s)
    if m:
        cast = m.group(1).strip()
        rcast = cast
        s = s[m.end():].strip()
        sumf = s.startswith("(")
    while s.startswith("(") and s.endswith(")"):
        d = 0; ok = True
        for i, ch in enumerate(s):
            if ch == "(": d += 1
            elif ch == ")":
                d -= 1
                if d == 0 and i < len(s) - 1:
                    ok = False; break
        if not ok: break
        s = s[1:-1].strip()
        m = CAST_RE.match(s)
        if m:
            cast = m.group(1).strip()
            if rcast is None:
                rcast = cast
            s = s[m.end():].strip()
            sumf = s.startswith("(")
    addr = False
    if s.startswith("&"):
        addr = True
        s = s[1:].strip()
    if s.startswith("*"):
        return None
    m = VAR_RE.match(s)
    if not m:
        return None
    var = m.group(1)
    rest = s[m.end():].strip()
    idx = 0
    indexed = False
    if rest:
        m2 = re.match(r"^\+\s*(\d+)$", rest)
        m3 = re.match(r"^\[\s*(\d+)\s*\]$", rest)
        m4 = re.match(r"^\+\s*([A-Za-z_]\w*)$", rest)
        m5 = re.match(r"^\[\s*([A-Za-z_]\w*)\s*\]$", rest)
        if m2: idx = int(m2.group(1))
        elif m3: idx = int(m3.group(1)); indexed = True
        elif m4: idx = m4.group(1)
        elif m5: idx = m5.group(1); indexed = True
        else: return None
    return var, idx, cast, (indexed and not addr), sumf, rcast


def pe_el(pe, elems, ptrs):
    """element size used by the pointer arithmetic in a ptr_expr result"""
    var, idx, cast, ix, sumf, _rc = pe
    if cast is None:
        return elems.get(var, 1) if (ix or var in ptrs) else 1
    if sumf:      # (T *)(v + N): arithmetic happens on v's own type
        return elems.get(var, elem_of(cast)) if var in ptrs else 1
    return elem_of(cast)   # (T *)v + N: arithmetic on the cast pointer


def elem_of(t):
    return ELEM.get(t, 4)


def full_sig(key, s, e, sig0):
    """signature with a Hex-Rays wrapped parameter list rejoined (comment lines skipped)"""
    if not sig0.rstrip().endswith("("):
        return sig0
    parts = [sig0.rstrip()]
    i = s                      # 0-based index of the line after the //----- header
    while i < e and lines[i].strip().startswith("//"):
        i += 1
    i += 1                     # the first signature line itself (== sig0)
    while i < e:
        st = lines[i].strip()
        i += 1
        if st.startswith("//"):
            continue
        parts.append(st)
        if st.endswith(")"):
            break
    return " ".join(parts)


_MACRO = r"(?:SLODWORD|LOBYTE|HIBYTE|LOWORD|HIWORD|SBYTE|SWORD|SDWORD)"
_CTYPE = (r"(?:unsigned\s+|signed\s+)?(?:__int8|__int16|__int32|__int64|int|char|short|long"
          r"|_DWORD|_WORD|_BYTE|size_t|DWORD)")
_MEMB1 = re.compile(r"<\s*\*\s*\([^()]*\)\s*\((.*?)\)\s*;")     # i < *(T *)(expr);
_MEMB2 = re.compile(r"<\s*\*\s*\((.*?)\)\s*;")                    # i < *(expr);
_ASSIGN = re.compile(r"(?<![=!<>])=(?!=)")
_LOOPDBG = bool(os.environ.get("C2H_LOOPDBG"))
_CAST_RE = re.compile(r"\(\s*(?:unsigned\s+|signed\s+)?_?(?:DWORD|WORD|BYTE|QWORD|int|char|short|long|"
                      r"float|double|__int\d+)\s*\*\s*\)")


def _norm_memb(t):
    """member expression without casts / whitespace, so that it can be searched in a statement"""
    return re.sub(r"\s+", "", _CAST_RE.sub("", t))


def _loop_label(inner):
    """label of a for/while from the text between its parentheses (layout DSL):
         N            fixed count
         ?            while (1) / for (;;): see _break_bound (counted loop or "~")
         vN / aN      the scalar read right before the group
         vN.idx       the same, the bound was read into an array element
         @count       the scalar right before the group (bound kept in a member)
         X~N          min(X, N)
         ~  /  ~N     state dependent: the bound is not a payload scalar (parse by hand)
    """
    t = inner.strip()
    if t == "1" or re.match(r"^[^;]*;\s*;[^;]*$", t):
        return "?"
    # plain < vN / < aN / < N  (other identifiers are globals: not a payload scalar)
    m = re.search(r"<\s*(v\d+|a\d+|\d+)\s*;", t) or re.search(r"<\s*(v\d+|a\d+|\d+)\s*$", t)
    if m:
        return m.group(1)
    m = re.search(r"<\s*([A-Za-z_]\w*)\s*&&\s*\w+\s*<=\s*(\d+)\s*;", t)
    if m:
        return "%s~%d" % (m.group(1), int(m.group(2)) + 1)
    if re.search(r"<\s*\*\s*\(", t):
        return "@count"
    m = re.search(r"<\s*" + _MACRO + r"\s*\(\s*([A-Za-z_]\w*)\s*\)\s*;", t)
    if m:
        return m.group(1)
    m = re.search(r"<\s*\(\s*" + _CTYPE + r"\s*\)\s*([A-Za-z_]\w*)\s*;", t)
    if m:
        return m.group(1)
    m = re.search(r"<\s*([A-Za-z_]\w*)\s*\[\s*(\d+)\s*\]\s*;", t)
    if m:
        return "%s.%s" % (m.group(1), m.group(2))
    m = re.search(r"<\s*(\d+)\s*&&", t)
    if m:
        return "~%s" % m.group(1)
    return "~"


_INT = r"(?:unsigned\s+|signed\s+)?(?:int|__int\d+|long|short|char|_DWORD|_WORD|_BYTE|QWORD)"
_BREAK_RX = re.compile(
    r"^if\s*\(\s*(?:\(\s*" + _INT + r"\s*\)\s*)?"
    r"([A-Za-z_]\w*)\s*(>=|>)\s*"
    r"(?:\(\s*" + _INT + r"\s*\)\s*)?"
    r"(?:(?P<mac>" + _MACRO + r"\s*\(\s*(?P<mv>[A-Za-z_]\w*)\s*\))"
    r"|(?P<deref>\*\s*\(.+\))|(?P<var>[A-Za-z_]\w*)|(?P<num>\d+|0x[0-9A-Fa-f]+))"
    r"\s*\)\s*$")
_NUM = r"(?:\d+|0x[0-9A-Fa-f]+)"
_PCAST = r"(?:\(\s*(?:unsigned\s+|signed\s+)?[A-Za-z_0-9]+\s*\*+\s*\)\s*)?"


def _count_ok(body, li, cands, pv):
    """the bound is kept in a member: trust it only when the scalar right before the
    loop is the one that was stored into that member"""
    cands = [c for c in (_norm_memb(c) for c in cands) if c]
    if not cands:
        return False
    srcs = r"Src\w*" + (r"|\b" + re.escape(pv) + r"\b" if pv else "")
    for pl in reversed(body[:li]):
        pst = pl.strip()
        if not pst or pst.startswith("//") or \
                re.match(r"^(?:if|while|for|else|return|switch|do)\b", pst):
            continue
        am = _ASSIGN.search(pst)
        # a read is a dereference of the payload pointer on the right hand side
        if am and re.search(r"\*\s*(?:\([^()]*\)\s*)?\(?\s*(?:" + srcs + r")"
                            r"|(?:" + srcs + r")\s*\[", pst[am.end():]):
            return any(c in _norm_memb(pst[:am.start()]) for c in cands)
        if re.match(r"memcpy\s*\(", pst) and re.search(srcs, pst):
            return any(c in _norm_memb(pst) for c in cands)
    return False


def _pure_reads(pv):
    """right hand sides that are exactly one payload field (no arithmetic on it)"""
    srcs = r"\b(?:Src\w*" + (r"|" + re.escape(pv) + r"" if pv else "") + r")\b"
    return [re.compile(rx) for rx in (
        r"^\*\s*" + _PCAST + r"\(\s*(?:" + srcs + r")\s*(?:\+\s*" + _NUM + r")?\s*\)$",
        r"^\*\s*" + _PCAST + r"(?:" + srcs + r")$",
        r"^(?:" + srcs + r")\s*\[\s*" + _NUM + r"\s*\]$",
        r"^\*\s*" + _PCAST + r"[A-Za-z_]\w*$",
        r"^[A-Za-z_]\w*\s*\[\s*" + _NUM + r"\s*\]$")]


_IMAC = r"\b(?:LODWORD|SLODWORD|LOWORD|LOBYTE|SWORD|SDWORD)\s*\(\s*([A-Za-z_]\w*)\s*\)"
_RX_INTMAC = re.compile(_IMAC)
_RX_MCMP = re.compile(r"(?<![<>])(?:<=|>=|<|>)\s*" + _IMAC)      # compared as an integer
_RX_BRACK = re.compile(r"\[([^\]\n]*)\]")


def _int_view_vars(txt):
    """variables whose bit pattern is used as an integer: in a comparison (loop bound / test) or
    in an array index"""
    iv = set(_RX_MCMP.findall(txt))
    for m in _RX_BRACK.finditer(txt):
        iv.update(_RX_INTMAC.findall(m.group(1)))
    return iv
_RX_FREAD = re.compile(r"^(\s*)([A-Za-z_]\w*)\s*=\s*\*\s*\(\s*float\s*\*\s*\)\s*(.+?)\s*;(\s*//.*)?$")


def _retype_float_ints(body, full):
    """Hex-Rays types a field as float when its value flows into float arithmetic.  A field whose
    bits are used as a loop bound or an array index (SLODWORD(vN) / LODWORD(vN) ...) is an integer
    in the payload, so the read is typed _DWORD.  `full` is the whole function (the use may sit
    outside a selected block).  Returns a copy of the body."""
    iv = _int_view_vars("\n".join(full))
    if not iv:
        return body
    out = []
    for l in body:
        m = _RX_FREAD.match(l)
        if m and m.group(2) in iv:
            l = "%s%s = *(_DWORD *)%s;%s" % (m.group(1), m.group(2), m.group(3), m.group(4) or "")
        out.append(l)
    return out


def _bound_note(body, li, var, pv):
    """why a break-bounded loop cannot be labelled: is the bound a payload field at all?"""
    rx_var = re.compile(r"^" + re.escape(var) + r"\s*=\s*(.+);$")
    pure = _pure_reads(pv)
    for pl in reversed(body[:li]):
        pst = pl.strip()
        if not pst or pst.startswith("//"):
            continue
        m = rx_var.match(pst)
        if m:
            if any(rx.match(m.group(1).strip()) for rx in pure):
                return ("for(;;) loop: bound %s is a payload field read earlier, not right before "
                        "the group; parse by hand" % var)
            break
    return ("for(;;) loop: bound %s is not a payload field read right before the group "
            "(client state); parse by hand" % var)


def _loop_end(body, li):
    """index of the line that closes the loop opened at line li (len(body) - 1 when truncated)"""
    depth = 0
    for j in range(li, len(body)):
        depth += body[j].count("{") - body[j].count("}")
        if j > li and depth <= 0:
            return j
    return len(body) - 1


def _bound_unchanged(body, rline, li, var):
    """var is not modified between the statement that read it (line rline) and the loop (li)"""
    rx = re.compile(r"\b" + re.escape(var) + r"\s*(?:=(?!=)|\+=|-=|\*=|/=|\+\+|--)"
                    r"|(?:\+\+|--)\s*" + re.escape(var) + r"\b"
                    r"|&\s*" + re.escape(var) + r"\b")
    for pl in body[rline + 1:li]:
        pst = pl.strip()
        if pst.startswith("//"):
            continue
        if rx.search(pst):
            return False
    return True


def _break_bound(body, li, inner, pv, cand):
    """for (;;) / while (1) whose body starts with `if (i >= V) break;`
    -> (label, note), or None when the shape does not apply.
    V labels the group only when it is the payload field read right before the loop (cand =
    (variable, line of the read) recorded by extract()) and V is not modified between that read
    and the end of the loop; everything else is "~" plus a note (the loop is not "until the
    payload is exhausted")."""
    t = inner.strip()
    ctr = None
    if t != "1":
        m = re.match(r"^([A-Za-z_]\w*)\s*=\s*[^;]*;\s*;\s*(.*)$", t)
        if not m or not re.search(r"\b" + re.escape(m.group(1)) + r"\b", m.group(2)):
            return None
        ctr = m.group(1)
    srcs = r"Src\w*" + (r"|\b" + re.escape(pv) + r"\b" if pv else "")
    rx_read = re.compile(r"\*\s*(?:\([^()]*\)\s*)?\(?\s*(?:" + srcs + r")|(?:" + srcs + r")\s*\[")
    seen = 0
    j = li + 1
    while j < len(body) and seen < 4:
        st = body[j].strip()
        if st in ("{", "}", ""):
            j += 1
            continue
        seen += 1
        if st == "break;":
            return None
        m = _BREAK_RX.match(st)
        if m and j + 1 < len(body) and body[j + 1].strip() == "break;":
            lhs, op, rhs = m.group(1), m.group(2), m.group("mv") or m.group("deref") or \
                m.group("var") or m.group("num")
            if ctr and lhs != ctr:
                return None
            if m.group("num"):
                return str(int(rhs, 0) + (1 if op == ">" else 0)), None
            if rhs.startswith("*"):
                return "~", ("for(;;) loop: bound %s is a member / client state re-read every "
                             "iteration, not a payload field read right before the group; parse by hand"
                             % re.sub(r"\s+", " ", rhs))
            if op == ">":
                return "~", ("for(;;) loop: bound is %s + 1 (if (%s > %s) break); parse by hand"
                             % (rhs, lhs, rhs))
            if cand and cand[0] == rhs and _bound_unchanged(body, cand[1], li, rhs) \
                    and _bound_unchanged(body, li, _loop_end(body, li), rhs):
                return rhs, ("counted loop: for (%s) { ... if (%s >= %s) break; }"
                             % (re.sub(r"\s+", " ", t), lhs, rhs))
            return "~", _bound_note(body, li, rhs, pv)
        if re.match(r"^(?:if|while|for|switch|return|do)\b", st) or rx_read.search(st):
            return None
        j += 1
    return None


def _sentinel_label(body, li, var, pv):
    """while (vN != -1): a chain of records; vN is the link to the next record.
    -> (label, note).  "!=-1" when vN is the scalar read right in front of the loop, "~"
    otherwise.  Only the code in front of the loop decides the label, so a truncated body (one
    arm of an if / switch) gets the same label as the whole function; the note says whether the
    link is the last field of a record (checked on the visible part of the body)."""
    srcs = r"Src\w*" + (r"|\b" + re.escape(pv) + r"\b" if pv else "")
    rx_read = re.compile(r"\*\s*(?:\([^()]*\)\s*)?\(?\s*(?:" + srcs + r")|(?:" + srcs + r")\s*\[")
    rx_var = re.compile(r"^" + re.escape(var) + r"\s*=\s*(.+);$")
    head = False
    for j in range(li - 1, max(-1, li - 8), -1):
        st = body[j].strip()
        if not st or st.startswith("//"):
            continue
        if re.match(r"^(?:if|while|for|else|return|switch|do|\{|\}|case\b|default:)", st):
            break
        m = rx_var.match(st)
        if m:
            head = bool(rx_read.search(m.group(1)))
            break
        am = _ASSIGN.search(st)
        if am and rx_read.search(st[am.end():]):
            break                      # another value was read from the payload first
    if not head:
        return "~", None
    depth = 0
    end = len(body) - 1
    closed = False
    for j in range(li, len(body)):
        depth += body[j].count("{") - body[j].count("}")
        if j > li and depth <= 0:
            end = j
            closed = True
            break
    links = set()
    rx_link = re.compile(r"^" + re.escape(var) + r"\s*=\s*([A-Za-z_]\w*)\s*;")
    last_var = None
    for j in range(li + 1, end + 1):
        st = body[j].strip()
        if not st or st.startswith("//"):
            continue
        m = rx_link.match(st)
        if m:
            links.add(m.group(1))
        if re.match(r"^(?:if|while|for|else|return|switch|do)\b", st):
            continue
        am = _ASSIGN.search(st)
        if am and rx_read.search(st[am.end():]):
            mm = re.match(r"^([A-Za-z_]\w*)$", st[:am.start()].strip())
            last_var = mm.group(1) if mm else None
        elif re.match(r"memcpy\s*\(", st) and re.search(srcs, st):
            last_var = None
    if not closed:
        return "!=-1", None
    if last_var and last_var in links:
        return "!=-1", "sentinel chain (while %s != -1): the u32 in front of the group is the first link, " \
                        "the last field of every record is the next link, -1 ends the chain" % var
    return "!=-1", "sentinel chain (while %s != -1): the u32 in front of the group is the first link; the " \
                    "next link is read before the end of the record, the fields after it depend on " \
                    "the link value (the layout is an upper bound)" % var


# set to a list to record every payload read (used by sem.py; None = off):
#   dict(fn, st, a, cc, el, k, loop, src [, skip | late])   src = "read" | "read-back" | "copy" | "seq"
#   cc = collapsed offset of the element in the sequence (None for a skipped read), a = c2h's
#   payload offset
READ_LOG = None


def extract(addr, maxlines=4000, body=None, pv=None, sig=None):
    key = addr.upper().lstrip("0").rjust(8, "0")
    # (payload offset c2h tracked for the element being appended, where it comes from)
    _cur = [None, "seq"]

    class _Seq(list):
        """the field sequence.  Every element that is appended is logged for sem.py with the
        collapsed offset it ends up at (loops counted once, variable lengths as 0): src is
        "read" / "copy" for emit_read / emit_copy and "seq" for everything else (GET_* helpers,
        NUL strings, symbolic reads such as *Src++); `a` is c2h's own payload offset (None for
        the symbolic reads)"""

        def cc_at(self, idx):
            cc = 0
            for x in self[:idx]:
                cc += x[1] if isinstance(x[1], int) else 0
            return cc

        def append(self, item):
            if READ_LOG is not None and item[0] not in ("pad", "skip", "skipv"):
                READ_LOG.append(dict(fn=key, st=st, a=_cur[0], cc=self.cc_at(len(self)), el=item[1],
                                     k=item[0], loop=item[2], src=_cur[1]))
                _cur[0], _cur[1] = None, "seq"
            list.append(self, item)

    if key not in fnmap:
        return None
    s, e, sig0 = fnmap[key]
    if sig is None:
        sig = full_sig(key, s, e, sig0)
    if body is None:
        body = [l.rstrip("\n") for l in lines[s - 1:min(e, s + maxlines)]]
    body = _retype_float_ints(body, lines[s - 1:e])
    types = param_types(sig)
    if pv is not None:
        types.setdefault(pv, ("void", True))
    # payload pointer: first pointer param, else first non-this param that is not a
    # small integer type
    skip = {"this"}
    if "__fastcall" in sig:
        skip.add("a1")          # Hex-Rays shows unknown-class thiscall methods as __fastcall(a1=this, ...)
    if pv is None:
        for name, (base, isptr) in types.items():
            if name in skip:
                continue
            if isptr:
                pv = name
                break
    if pv is None:
        for name, (base, isptr) in types.items():
            if name in skip:
                continue
            if base not in ("unsigned __int16", "__int16", "_WORD", "char", "bool", "float", "unsigned __int8", "_BYTE"):
                pv = name
                break
    decls = {}
    arrsz = {}
    ptrs = set(n for n, (b, ip) in types.items() if ip)
    for l in body:
        m = re.match(r"^\s*(?:const\s+)?([A-Za-z_0-9 ]+?)\s*(\*?)\s*(\w+)\s*(\[[^\]]*\])?\s*;", l)
        if m and not l.lstrip().startswith("//"):
            decls[m.group(3)] = m.group(1).strip()
            if m.group(2):
                ptrs.add(m.group(3))
            m = m  # keep groups below in sync
            if m.group(4):
                mm = re.match(r"^\[\s*(\d+)\s*\]$", m.group(4))
                if mm:
                    arrsz[m.group(3)] = int(mm.group(1)) * elem_of(m.group(1).strip())
    def const_size(size):
        size = size.strip()
        if re.match(r"^0x[0-9A-Fa-f]+u?$", size):
            return int(size.rstrip("u"), 16)
        if re.match(r"^\d+u?$", size):
            return int(size.rstrip("u"))
        mm = re.match(r"^sizeof\s*\(\s*&?(\w+)\s*\)$", size)
        if mm:
            if mm.group(1) in arrsz:
                return arrsz[mm.group(1)]
            if mm.group(1) in decls:
                return elem_of(decls[mm.group(1)])
            if mm.group(1) in _GLOBAL_SIZE:
                return _GLOBAL_SIZE[mm.group(1)]
        mm = re.match(r"^sizeof\s*\(\s*(?:unsigned\s+|signed\s+)?([A-Za-z_]\w*)\s*(\*?)\s*\)$", size)
        if mm:
            # a type name: sizeof(_DWORD), sizeof(int *), ...
            if mm.group(2):
                return 4
            t = mm.group(1)
            if t in _TYPE_SIZE:
                return _TYPE_SIZE[t]
        return None
    offs = {}
    elems = {}
    if pv:
        offs[pv] = 0
        elems[pv] = elem_of(types[pv][0])
    pos = 0
    seq = _Seq()
    notes = []
    loops = []        # (line index in body, condition text, label) of every for/while
    sentinel = []     # notes about `while (v != -1)` chains and break-bounded loops
    last_read = None  # (last seq element, variable it was assigned to, line of the statement)
    prev_st = None
    prev_li = 0
    prev_last = seq[-1] if seq else None
    _PURE = _pure_reads(pv)
    _SCALARS = ("u8", "u16", "u32", "u64", "u128", "f32")
    loop_stack = []   # (brace depth, path label); the path is outer/inner
    loop_seen = {}    # (depth, leaf label) -> how many loops with it were pushed
    depth = 0

    pads = []      # (start, end, seq index) of emitted integer pads
    cov = []       # (start, end) of emitted integer-offset fields (direct reads)
    ccov = []      # (start, end) of emitted copies (memcpy / memmove / strncpy)

    def emit_pad(a, loop):
        nonlocal pos
        if isinstance(a, int) and a > pos:
            pads.append((pos, a, len(seq)))
            seq.append(("pad", a - pos, loop)); pos = a

    def emit_read(a, el, loop, kind=None):
        nonlocal pos
        k = kind or SZ.get(el, "u%d" % (el * 8))
        _cur[0], _cur[1] = a, "read"

        def _skip():
            # a second read of bytes an earlier field / copy already covers
            if READ_LOG is not None:
                READ_LOG.append(dict(fn=key, st=st, a=a, cc=None, el=el, k=k, loop=loop, src="read",
                                     skip=True))
            _cur[0], _cur[1] = None, "seq"

        if isinstance(a, int):
            if a > pos:
                emit_pad(a, loop)
            elif a + el <= pos:
                for cs, ce in cov:
                    if cs <= a and a + el <= ce:
                        return _skip()              # already covered by an earlier field
                if loop is None and (a, a + el) in ccov:
                    return _skip()                  # an earlier copy moved exactly these bytes
                for pi, (ps, pe, idx) in enumerate(pads):
                    if ps <= a and a + el <= pe:
                        # late read inside a gap: the gap becomes the field
                        lp = seq[idx][2]
                        new = []
                        if a > ps:
                            new.append(("pad", a - ps, lp))
                        new.append((k, el, loop))
                        if pe > a + el:
                            new.append(("pad", pe - (a + el), lp))
                        seq[idx:idx + 1] = new
                        if READ_LOG is not None:
                            READ_LOG.append(dict(fn=key, st=st, a=a, cc=seq.cc_at(idx + (1 if a > ps else 0)),
                                                 el=el, k=k, loop=loop, src="read", late=True))
                        _cur[0], _cur[1] = None, "seq"
                        d = len(new) - 1
                        pads.pop(pi)
                        for q in range(len(pads)):
                            if pads[q][2] > idx:
                                pads[q] = (pads[q][0], pads[q][1], pads[q][2] + d)
                        base = idx
                        if a > ps:
                            pads.insert(pi, (ps, a, base)); base += 1; pi += 1
                        base += 1                      # the field itself
                        if pe > a + el:
                            pads.insert(pi, (a + el, pe, base))
                        cov.append((a, a + el))
                        return
                _cur[1] = "read-back"               # overlaps an earlier field: appended at the end
        seq.append((k, el, loop))
        if isinstance(a, int):
            pos = a + el
            cov.append((a, a + el))

    def _same_bytes(a, n):
        """is [a, a+n) exactly the union of fields already emitted?  Only then is a copy
        redundant: an earlier field that sticks out of the range belongs to a different
        alternative (a switch case with another layout) and does not cover it."""
        b = a + n
        inside = []
        for cs, ce in cov + ccov:
            if ce <= a or cs >= b:
                continue
            if cs < a or ce > b:
                return False
            inside.append((cs, ce))
        if not inside:
            return False
        inside.sort()
        cur = a
        for cs, ce in inside:
            if cs > cur:
                return False
            cur = max(cur, ce)
        return cur >= b

    def emit_copy(a, n, loop):
        """a copy of n bytes at payload offset a.  It pads up to a, appends the bytes and
        advances the cursor (v16).  Two additions: outside a loop the copy is dropped when
        earlier fields already describe exactly the same bytes (the arms of an if / else
        copy the same range), and it never registers read coverage, so a later direct read
        of a field inside the copied bytes is still emitted."""
        nonlocal pos
        k = SZ[n] if n in (1, 2, 4, 8) else "bytes"
        _cur[0], _cur[1] = a, "copy"
        if not isinstance(a, int) or not isinstance(n, int):
            seq.append(("bytes", n, loop))
            return
        # inside a loop the body is kept as it is: a loop that re-reads the same bytes is
        # still a loop, and its later iterations may move on to other bytes
        if loop is not None or not _same_bytes(a, n):
            if a > pos:
                emit_pad(a, loop)
            seq.append((k, n, loop))
            ccov.append((a, a + n))
        elif READ_LOG is not None:
            # dropped: earlier fields already describe exactly these bytes
            READ_LOG.append(dict(fn=key, st=st, a=a, cc=None, el=n, k=k, loop=loop, src="copy", skip=True))
            _cur[0], _cur[1] = None, "seq"
        pos = max(pos, a + n)

    just_pushed = False
    for _li, l in enumerate(body):
        st = l.strip()
        if st and not st.startswith("//"):
            # which variable received the field that the previous statement read?
            cur_last = seq[-1] if seq else None
            if prev_st is not None and cur_last is not prev_last:
                mm = re.match(r"^([A-Za-z_]\w*)\s*=\s*(.+);$", prev_st)
                av = None
                if mm and cur_last[0] in _SCALARS and any(rx.match(mm.group(2).strip()) for rx in _PURE):
                    av = mm.group(1)
                last_read = (cur_last, av, prev_li)
            prev_st = st
            prev_li = _li
            prev_last = cur_last
        if not st or st.startswith("//") or re.match(r"^[^()]*\b__(thiscall|cdecl|stdcall|userpurge|fastcall)\b", st):
            depth += l.count("{") - l.count("}")
            while loop_stack and depth <= loop_stack[-1][0] and not just_pushed:
                loop_stack.pop()
            just_pushed = False
            continue
        just_pushed = False
        if re.match(r"^(?:const\s+)?[A-Za-z_0-9 ]+\s*[*&]?\s*[*&]?\s*\w+\s*(?:\[[^\]]*\])?\s*,$", st):
            continue      # continuation line of a wrapped signature / argument list, not a read
        if re.match(r"(?:for|while)\s*\(", st):
            inner, _ = bal(st, st.index("("))
            sm = re.match(r"^([A-Za-z_]\w*)\s*!=\s*-1$", inner.strip())
            if sm:
                lv, _snote = _sentinel_label(body, _li, sm.group(1), pv)
                if _snote:
                    sentinel.append(_snote)
            else:
                lv = _loop_label(inner)
                bb = None
                if lv == "?":
                    par = loop_stack[-1][1] if loop_stack else None
                    la = None
                    if seq and last_read and last_read[0] is seq[-1] and seq[-1][2] == par:
                        la = last_read[1:]
                    bb = _break_bound(body, _li, inner, pv, la)
                    if bb:
                        lv, bnote = bb
                        if bnote:
                            sentinel.append(bnote)
            if lv == "@count":
                # the bound is a member: only trust it when the scalar right before the
                # loop is the one that was stored into that member
                cands = [m.group(1) for m in (_MEMB1.search(inner), _MEMB2.search(inner)) if m]
                if not _count_ok(body, _li, cands, pv):
                    lv = "~"
            sib = loop_seen.get((depth, lv), 0)
            loop_seen[(depth, lv)] = sib + 1
            if sib:
                lv = "%s#%d" % (lv, sib + 1)      # a second loop with the same bound
            if _LOOPDBG:
                par = loop_stack[-1][1] if loop_stack else None
                la = last_read[1:] if (seq and last_read and last_read[0] is seq[-1]) else None
                print("LOOPDBG %s L%d lv=%-8s cand=%-14s last=%s" % (
                    key, s + _li, lv, la, (seq[-1][0], seq[-1][1], seq[-1][2]) if seq else None))
            loops.append((_li, inner.strip()[:160], lv))
            parent = loop_stack[-1][1] if loop_stack else ""
            loop_stack.append((depth, (parent + "/" + lv) if parent else lv))
            just_pushed = True
        cur_loop = loop_stack[-1][1] if loop_stack else None
        # decomposer gets
        gm = GET_RX.search(st)
        if gm and gm.group(1) in GETS:
            kind, szidx = GETS[gm.group(1)]
            args = split_args(st[gm.end():])
            if kind == "bytes":
                size = args[szidx] if len(args) > szidx else "?"
                n = const_size(size)
                if n in (1, 2, 4, 8):
                    seq.append((SZ[n], n, cur_loop))
                else:
                    seq.append(("bytes", n if n is not None else size, cur_loop))
                if n is not None:
                    pos += n
            else:
                sz = {"u8": 1, "u16": 2, "u32": 4}[kind]
                if kind == "u32" and len(args) > 1:
                    dv = args[1].strip().lstrip("&").strip()
                    if decls.get(dv) == "float":
                        kind = "f32"
                seq.append((kind, sz, cur_loop))
                pos += sz
            depth += l.count("{") - l.count("}")
            continue
        # a tracked pointer reassigned by a statement that Hex-Rays wrapped over several lines
        m0 = re.match(r"^([A-Za-z_]\w*)\s*=\s*(.+)$", st)
        if m0 and not st.endswith(";") and m0.group(1) in offs:
            del offs[m0.group(1)]
            elems.pop(m0.group(1), None)
        # pointer advance / rebase (only for plain identifier LHS)
        m = re.match(r"^([A-Za-z_]\w*)\s*=\s*(.+);$", st)
        if m:
            lhs, rhs = m.group(1), m.group(2)
            pe = ptr_expr(rhs)
            # every declaration matched by the old check contains a '*', so this was always True
            lhs_is_ptr = True
            if pe and pe[0] in offs and not pe[3] and lhs_is_ptr and offs[pe[0]] == "sym":
                offs[lhs] = "sym"
                elems[lhs] = 1
                depth += l.count("{") - l.count("}")
                continue
            if pe and pe[0] in offs and not pe[3] and lhs_is_ptr and isinstance(offs[pe[0]], int):
                var, idx, cast, _ix, _sf, rcast = pe
                el = pe_el(pe, elems, ptrs)
                if isinstance(idx, int):
                    a = offs[var] + idx * el
                    offs[lhs] = a
                    elems[lhs] = elem_of(rcast) if rcast else el   # element size of the result pointer
                    if a > pos:
                        emit_pad(a, cur_loop)
                else:
                    offs[lhs] = offs[var]
                    elems[lhs] = el
                    lk = seq[-1][0] if seq else None
                    if not (lk in ("bytes", "vbytes", "str") and str(seq[-1][1]) == str(idx)):
                        seq.append(("skipv", idx, cur_loop))
                depth += l.count("{") - l.count("}")
                continue
            ms = re.match(r"^([A-Za-z_]\w*)\s*=\s*\(?\s*(?:const\s+)?(?:char|_BYTE|void|unsigned __int8)\s*\*\s*\)?\s*&?(\w+)\s*\+\s*([A-Za-z_]\w*(?:\([^()]*\))?)\s*(?:\+\s*(\d+))?\s*;$", st)
            if ms and ms.group(2) in offs and ms.group(1) not in arrsz and (isinstance(offs[ms.group(2)], int) or offs[ms.group(2)] == "sym"):
                expr = ms.group(3) + ((" + " + ms.group(4)) if ms.group(4) else "")
                if offs[ms.group(2)] == "sym":
                    # already positioned behind a variable-length field
                    offs[ms.group(1)] = "sym"
                    elems[ms.group(1)] = 1
                    depth += l.count("{") - l.count("}")
                    continue
                a = offs[ms.group(2)] + (int(ms.group(4)) if ms.group(4) else 0)
                dup = False
                if seq:
                    lk, lsz = seq[-1][0], str(seq[-1][1])
                    if lk in ("bytes", "vbytes") and (lsz == expr or lsz == ms.group(3)):
                        dup = True
                    if lk == "str":
                        dup = True
                if not dup:
                    if a > pos:
                        emit_pad(a, cur_loop)
                    seq.append(("vbytes", expr, cur_loop))
                offs[ms.group(1)] = "sym"
                elems[ms.group(1)] = 1
                depth += l.count("{") - l.count("}")
                continue
            if lhs in offs and pe is None and not re.match(r"^\(?\s*(?:const\s+)?" + T + r"\s*\*+\s*\)?\s*\w+\s*[+\-]\s*\w+\s*\+", rhs):
                # reassigned from something that is not a tracked pointer expression
                del offs[lhs]
                elems.pop(lhs, None)
        m2 = re.match(r"^([A-Za-z_]\w*)\s*\+=\s*(\d+)\s*;$", st)
        if m2 and m2.group(1) in offs and isinstance(offs[m2.group(1)], int):
            v = m2.group(1)
            a = offs[v] + int(m2.group(2))
            offs[v] = a
            if a > pos:
                emit_pad(a, cur_loop)
            depth += l.count("{") - l.count("}")
            continue
        # reads through tracked pointers (any statement)
        did = False
        if offs:
            pats = [
                (r"\*\s*\(\s*" + T + r"\s*(?P<st>\*+)\s*\)\s*\(\s*\(\s*(?:char|_BYTE|void|unsigned __int8)\s*\*\s*\)\s*(?P<v>%s)\s*([+-])\s*(\d+)\s*\)", "cast_byte"),
                (r"\*\s*\(\s*\(\s*" + T + r"\s*(?P<st>\*+)\s*\)\s*(?P<v>%s)\s*\+\s*(\d+)\s*\)", "idx_el"),
                (r"\*\s*\(\s*" + T + r"\s*(?P<st>\*+)\s*\)\s*\(\s*(?P<v>%s)\s*\+\s*(\d+)\s*\)", "idx_byte"),
                (r"\*\s*\(\s*" + T + r"\s*(?P<st>\*+)\s*\)\s*&\s*(?P<v>%s)\s*\[\s*(\d+)\s*\]", "idx_el"),
                (r"\*\s*\(\s*" + T + r"\s*(?P<st>\*+)\s*\)\s*(?P<v>%s)\b", "plain"),
                (r"(?<![&\w])\b(?P<v>%s)\s*\[\s*(\d+)\s*\]", "arr"),
                (r"(?<![&\w\*])\*\s*(?P<v>%s)\b", "bare"),
            ]
            post_vars = set()
            for v in list(offs):
                if not isinstance(offs[v], int):
                    continue
                mp = re.search(r"(?<![\w&*])\*\s*(?:\(\s*" + T + r"\s*\*\s*\)\s*)?" + re.escape(v) + r"\s*\+\+", st)
                if mp:
                    post_vars.add(v)
                    el = elem_of(mp.group(1).strip()) if mp.group(1) else (elem_of(decls[v]) if v in decls else elems.get(v, 1))
                    a = offs[v]
                    if a > pos:
                        emit_pad(a, cur_loop)
                    seq.append((SZ.get(el, "u%d" % (el * 8)), el, cur_loop))
                    pos = max(pos, a + el)
                    offs[v] = a + el
                    did = True
            found = []
            for v in offs:
                if v in post_vars:
                    continue
                for pat, mode in pats:
                    rx = re.compile(pat % re.escape(v))
                    for mm in rx.finditer(st):
                        found.append((mm.start(), mm, mode))
            # symbolic cursors: any deref of a "sym" var counts as a sequential read
            for v in offs:
                if offs[v] != "sym":
                    continue
                for mm in re.finditer(r"\*\s*\(\s*\(?\s*" + T + r"\s*(?P<sst>\*+)\s*\)?\s*" + re.escape(v) + r"\b", st):
                    found.append((mm.start(), mm, "sym"))
                for mm in re.finditer(r"(?<![&\w*])\*\s*" + re.escape(v) + r"\b", st):
                    found.append((mm.start(), mm, "symbare"))
                for mm in re.finditer(r"(?<![&\w])\b" + re.escape(v) + r"\s*\[\s*\d+\s*\]", st):
                    found.append((mm.start(), mm, "symbare"))
            found.sort(key=lambda x: x[0])
            seen = set()
            for _, mm, mode in found:
                if mode == "sym":
                    t = mm.group(1).strip()
                    el = elem_of(t) if len(mm.groupdict().get("sst") or "*") == 1 else 4
                    seq.append((SZ.get(el, "u%d" % (el * 8)), el, cur_loop))
                    did = True
                    continue
                if mode == "symbare":
                    el = elems.get(mm.group(0).strip("* "), 1)
                    if el == 1 and mm.group(0).strip().startswith("["):
                        el = 1
                    seq.append((SZ.get(el, "u%d" % (el * 8)), el, cur_loop))
                    did = True
                    continue
                base = offs.get(mm.group(1)) if mode in ("arr", "bare") else offs.get(mm.group("v"))
                if not isinstance(base, int):
                    continue
                _star = mm.groupdict().get("st") or "*"
                if mode == "cast_byte":
                    t = mm.group(1).strip(); el = elem_of(t) if len(_star) == 1 else 4
                    a = base + (int(mm.group(5)) if mm.group(4) == "+" else -int(mm.group(5)))
                    key2 = (a, el, mm.start())
                elif mode == "plain":
                    t = mm.group(1).strip(); el = elem_of(t) if len(_star) == 1 else 4
                    a = base
                    key2 = (a, el, mm.start())
                elif mode == "bare":
                    el = elems.get(mm.group(1), 4)
                    a = base
                    key2 = (a, el, mm.start())
                elif mode == "arr":
                    el = elems.get(mm.group(1), 4)
                    a = base + int(mm.group(2)) * el
                    key2 = (a, el, mm.start())
                elif mode == "idx_el":
                    t = mm.group(1).strip(); el = elem_of(t) if len(_star) == 1 else 4
                    a = base + int(mm.group(4)) * el
                    key2 = (a, el, mm.start())
                else:  # idx_byte
                    t = mm.group(1).strip(); el = elem_of(t) if len(_star) == 1 else 4
                    bv = mm.group("v")
                    a = base + int(mm.group(4)) * (elems.get(bv, 1) if bv in ptrs else 1)
                    key2 = (a, el, mm.start())
                if (a, el) in seen:
                    continue
                seen.add((a, el))
                kind = "f32" if (mm.group(1).strip() == "float" and el == 4) else None
                emit_read(a, el, cur_loop, kind)
                did = True
            # strcpy from a tracked pointer -> NUL-terminated string
            mm = re.search(r"^(?:[A-Za-z_]\w*\s*=\s*)?strcpy\(\s*(.+?),\s*(.+)\)\s*;$", st)
            if mm:
                pe = ptr_expr(mm.group(2).strip())
                if pe and pe[0] in offs and isinstance(offs[pe[0]], int):
                    var, idx, cast, _ix, _sf, _rc = pe
                    el = pe_el(pe, elems, ptrs)
                    a = offs[var] + (idx * el if isinstance(idx, int) else 0)
                    if isinstance(a, int) and a > pos:
                        emit_pad(a, cur_loop)
                    seq.append(("str", "nul", cur_loop))
                    offs[var] = "sym"
                    elems[var] = 1
                    did = True
                elif pe and pe[0] in offs and offs[pe[0]] == "sym":
                    seq.append(("str", "nul", cur_loop))
                    did = True
            # memcpy / strncpy / memmove from a tracked pointer (also `return memcpy(...)`)
            cp = _copy_call(st)
            if cp:
                pe = ptr_expr(cp[1])
                if pe and pe[0] in offs and offs[pe[0]] == "sym":
                    size = cp[2]
                    n = const_size(size)
                    seq.append(("bytes", n if n is not None else size, cur_loop))
                    did = True
                elif pe and pe[0] in offs and isinstance(offs[pe[0]], int):
                    var, idx, cast, _ix, _sf, _rc = pe
                    el = pe_el(pe, elems, ptrs)
                    a = offs[var] + (idx * el if isinstance(idx, int) else 0)
                    size = cp[2]
                    n = const_size(size)
                    emit_copy(a, n if n is not None else size, cur_loop)
                    did = True
        if not did and offs:
            for v in offs:
                if re.search(r"\b" + re.escape(v) + r"\b", st):
                    notes.append(st[:90])
                    break
        depth += l.count("{") - l.count("}")
        while loop_stack and depth <= loop_stack[-1][0] and not just_pushed:
            loop_stack.pop()
    return dict(fn=key, sig=sig, pv=pv, seq=seq, notes=notes[:12], loops=loops, sentinel=sentinel)


def tree(seq):
    """flat seq -> nested nodes ('e', kind, size) | ('g', loop label, [children]).
    A loop label may be a path ('outer/inner'): nested loops keep their nesting."""
    root = []
    stack = []
    for kind, size, loop in seq:
        path = loop.split("/") if loop else []
        while len(stack) > len(path) or (stack and stack[-1][0] != path[len(stack) - 1]):
            stack.pop()
        while len(stack) < len(path):
            lbl = path[len(stack)]
            node = ["g", lbl, []]
            (stack[-1][1][2] if stack else root).append(node)
            stack.append((lbl, node))
        (stack[-1][1][2] if stack else root).append(["e", kind, size])
    return root


def flatten(nodes, prefix=""):
    """nested nodes -> flat seq with path labels"""
    out = []
    for n in nodes:
        if n[0] == "e":
            out.append((n[1], n[2], prefix or None))
        else:
            p = (prefix + "/" + n[1]) if prefix else n[1]
            out.extend(flatten(n[2], p))
    return out


def _fmt(kind, size):
    if kind in ("pad", "skip"):
        return "pad[%d]" % size if size else ""
    if kind in ("bytes", "vbytes"):
        return "bytes[%s]" % size
    if kind == "str":
        return "str"
    if kind in ("u8", "u16", "u32", "u64", "u128", "f32"):
        return kind
    if kind == "idx":
        return "rd[+%s]" % size
    if kind == "skipv":
        return "pad[%s]" % size
    return str(kind)


def render(seq):
    def fmt(nodes):
        out = []
        for n in nodes:
            if n[0] == "e":
                out.append(_fmt(n[1], n[2]))
                continue
            lbl = n[1]
            inner = fmt(n[2])
            if lbl.split("#")[0] == "@count":
                # the scalar right before the group is the loop bound
                for j in range(len(out) - 1, -1, -1):
                    mm = re.match(r"^(u8|u16|u32|u64)$", out[j])
                    if mm:
                        out[j] = mm.group(1) + " count"
                        break
                    if out[j] != "pad" and not out[j].startswith("bytes"):
                        break
                lbl = "count" + lbl[len("@count"):]
            out.append("{%s}x%s" % (inner, lbl))
        return " ".join(x for x in out if x)
    return fmt(tree(seq))


def extract_follow(addr, depth=0, seen=None):
    """extract(); if the handler only forwards the payload to another function, follow it."""
    r = extract(addr)
    if not r or depth >= 3:
        return r
    has_read = any(k not in ("pad", "skip", "skipv") for k, _, _ in r["seq"])
    if has_read or not r["pv"]:
        return r
    seen = seen or set()
    if addr.upper() in seen:
        return r
    seen.add(addr.upper())
    key = addr.upper().lstrip("0").rjust(8, "0")
    s, e, sig = fnmap[key]
    body = [l.rstrip("\n") for l in lines[s - 1:e]]
    callee = None
    for l in body:
        st = l.strip()
        # a base class call is written `CInterfaceLayer::sub_5F25D0((_DWORD **)this, a2, a3);`
        m = re.match(r"^(?:return\s+)?(?:[A-Za-z_]\w*::)?(?:\([^)]*\)\s*)?(sub_[0-9A-F]{6})\s*\((.*)\)\s*;$", st)
        if m and re.search(r"\b" + re.escape(r["pv"]) + r"\b", m.group(2)):
            callee = m.group(1)[4:]
            break
    if not callee:
        return r
    r2 = extract_follow(callee, depth + 1, seen)
    if not r2:
        return r
    r2 = dict(r2)
    r2["fn"] = r["fn"]
    r2["via"] = "sub_" + callee + ((" via " + r["via"]) if r.get("via") else "")
    return r2


if __name__ == "__main__":
    for a in sys.argv[1:]:
        r = extract_follow(a)
        if not r:
            print(a, "not found"); continue
        print(f"== {r['fn']} pv={r['pv']} via={r.get('via','')} :: {r['sig'][:110]}")
        print("   ", render(r["seq"])[:2500])
        if r["notes"]:
            for n in r["notes"]:
                print("    ? ", n)
        print()
