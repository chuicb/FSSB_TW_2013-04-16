#!/usr/bin/env python3
"""sem.py — what the fields of every C2H packet mean.

For every entry of c2h_opcodes.json that has a layout this collects, per payload field:

  * the statement that reads it (c2h.READ_LOG), its payload offset and its destination
    (a member of the layer object, a local, or a member of some other object);
  * how that destination is used afterwards — in the handler itself, in the rest of the
    layer class (a per-class index of `this + N` accesses) and in callees that receive the
    value — as evidence (string literals, text keys, UI element names, comparisons,
    string functions, array indexing, loop bounds, format strings);
  * a role (name / string / count / id / flag / sub-opcode / number / raw bytes ...) with a
    confidence that says where the evidence comes from.

and, per entry, purpose hints: text keys, UI element names and command ids used by the
handler and its callees.

Everything is static analysis of FreeStyleU_DEVM.exe.c; nothing here was checked against a
live capture.  Writes c2h_field_sem.json / c2h_field_sem.txt.
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c2h
import c2hcase

ROOT = os.path.dirname(HERE)
R = HERE + os.sep
OPS = json.load(open(R + "c2h_opcodes.json"))
DISP = {e["cls"]: e for e in json.load(open(R + "dispatch_all.json"))}

# ----------------------------------------------------------------------------- functions
FN = c2h.fnmap
LINES = c2h.lines
_BODY = {}


def body(key):
    """stripped source lines of a function (cached)"""
    b = _BODY.get(key)
    if b is None:
        if key not in FN:
            b = []
        else:
            s, e, _ = FN[key]
            b = [l.strip() for l in LINES[s - 1:e]]
        _BODY[key] = b
    return b


def norm(addr):
    return addr.upper().lstrip("0").rjust(8, "0")


ELEM = {"_BYTE": 1, "char": 1, "unsigned __int8": 1, "__int8": 1, "bool": 1, "void": 1,
        "_WORD": 2, "short": 2, "__int16": 2, "unsigned __int16": 2, "wchar_t": 2,
        "_DWORD": 4, "int": 4, "unsigned int": 4, "__int32": 4, "unsigned __int32": 4,
        "long": 4, "unsigned long": 4, "float": 4, "unsigned __int64": 8, "__int64": 8,
        "_QWORD": 8, "double": 8, "size_t": 4}


def elem_of_type(t):
    t = re.sub(r"\bconst\b", "", t or "").strip()
    t = re.sub(r"\[.*$", "", t).strip()
    stars = t.count("*")
    t = t.replace("*", "").strip()
    t = re.sub(r"\s+", " ", t)
    return ELEM.get(t, 4 if stars else 4)


def sig_params(key):
    """(parameter list text, [parameter names]) of a function"""
    if key not in FN:
        return "", []
    sig = c2h.full_sig(key, *FN[key][:2], FN[key][2])
    i = sig.find("(")
    if i < 0:
        return "", []
    inner, _ = c2h.bal(sig, i)
    out = []
    for a in c2h.split_args(inner):
        a = a.strip()
        if not a or a == "void":
            continue
        m = re.search(r"([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?$", a)
        out.append(m.group(1) if m else a)
    return inner, out


def this_elem(key):
    """element size of `this` in a function (Hex-Rays writes this + N in units of it)"""
    inner, names = sig_params(key)
    if not names or names[0] != "this":
        return 4
    m = re.match(r"^(.*?)\bthis\b", inner.strip())
    t = (m.group(1) if m else "").strip()
    if not t:
        return 4
    return elem_of_type(t)


_DECL = re.compile(r"^(?:const\s+)?([A-Za-z_][\w ]*?)\s*(\*+)\s*([A-Za-z_]\w*)\s*(?:\[([^\]]*)\])?\s*;$")
_DECL2 = re.compile(r"^(?:const\s+)?([A-Za-z_][\w ]*?)\s+([A-Za-z_]\w*)\s*(?:\[([^\]]*)\])?\s*;$")
_LOCALS = {}


def locals_of(key):
    """local variable -> element size (pointer / array element size)"""
    d = _LOCALS.get(key)
    if d is not None:
        return d
    d = {}
    for l in body(key):
        l = l.split("//")[0].strip()
        m = _DECL.match(l)
        if m:
            d[m.group(3)] = elem_of_type(m.group(1))
            continue
        m = _DECL2.match(l)
        if m and m.group(1).split()[-1] not in ("return", "case", "else", "goto", "break"):
            d[m.group(2)] = elem_of_type(m.group(1))
    _LOCALS[key] = d
    return d


def split_args(s):
    return c2h.split_args(s)


def call_args(line, open_idx):
    """arguments of the call whose '(' is at open_idx; None when they do not close on this line"""
    depth = 0
    for i in range(open_idx, len(line)):
        ch = line[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return split_args(line[open_idx + 1:i])
    return None


# ----------------------------------------------------------------------------- this-relative accesses
_THIS_ADD = re.compile(r"\bthis\s*\+\s*(\d+)")
_THIS_CAST = re.compile(r"\(\s*((?:const\s+)?(?:unsigned\s+)?(?:__int8|__int16|__int32|__int64|char|short|int|long|float|double|_BYTE|_WORD|_DWORD|_QWORD|void)\s*\*+)\s*\)\s*this\s*\+\s*(\d+)")
_THIS_IDX = re.compile(r"\bthis\s*\[\s*(\d+)\s*\]")


def this_accesses(line, es):
    """byte offsets of `this` members touched by a line"""
    out = []
    for m in _THIS_CAST.finditer(line):
        out.append(int(m.group(2)) * elem_of_type(m.group(1)))
    for m in _THIS_ADD.finditer(line):
        if _vtable_access(line, m.start()):
            continue
        out.append(int(m.group(1)) * es)
    for m in _THIS_IDX.finditer(line):
        if _vtable_access(line, m.start()):
            continue
        out.append(int(m.group(1)) * es)
    return out


def _vtable_access(line, pos):
    """True when `this` at pos is dereferenced (*this, *(_DWORD *)this): then `this + N` is a
    vtable slot, not a member"""
    pre = line[max(0, pos - 40):pos]
    if re.search(r"\*\s*$", pre):
        return True
    return re.search(r"\(\s*[A-Za-z_][\w\s]*\*+\s*\)\s*$", pre) is not None


# ----------------------------------------------------------------------------- class closures
CALL = re.compile(r"\b(sub_[0-9A-F]{6})\s*\(")
_FIRST_THIS = re.compile(r"^\s*(?:\(\s*[^()]*\)\s*)*this\b")
_MEMBER_CALL = re.compile(r"\b(?:[A-Za-z_]\w*::)?sub_[0-9A-F]{6}\s*\([^;]*\)\s*;\s*$")


def class_functions(cls, vts):
    """member functions of a layer class: its vtable targets plus everything they call with
    `this` as the first argument (member calls), a few levels deep"""
    seen = set()
    todo = collections.deque()
    for a in vts.get(cls, ()):
        if a:
            todo.append((norm("%08X" % a), 0))
    e = DISP.get(cls) or {}
    for k in ("s40_fn", "s43_fn"):
        if e.get(k):
            todo.append((norm(e[k]), 0))
    lim = 900
    while todo and len(seen) < lim:
        key, d = todo.popleft()
        if key in seen or key not in FN:
            continue
        seen.add(key)
        if d >= 4:
            continue
        sig = FN[key][2] or ""
        for l in body(key):
            for m in CALL.finditer(l):
                callee = norm(m.group(1)[4:])
                if callee in seen or callee not in FN:
                    continue
                args = call_args(l, m.end() - 1)
                if not args or not _FIRST_THIS.match(args[0]):
                    continue
                if "__thiscall" not in (FN[callee][2] or ""):
                    continue
                todo.append((callee, d + 1))
    return seen


def member_index(cls, fns):
    """(cls, byte offset) -> [(function, line)] for every `this + N` access in the class"""
    idx = collections.defaultdict(list)
    for key in fns:
        es = this_elem(key)
        for i, l in enumerate(body(key)):
            if "this" not in l:
                continue
            for b in set(this_accesses(l, es)):
                if len(idx[(cls, b)]) < 60:
                    idx[(cls, b)].append((key, i, l[:220]))
    return idx


# ----------------------------------------------------------------------------- destinations
_LHS_CAST = re.compile(r"^\*\s*\(\s*([^()]*?)\s*\*\s*\)\s*\(\s*([A-Za-z_]\w*)\s*\+\s*([^)]+?)\s*\)$")
_LHS_DEREF = re.compile(r"^\*\s*\(\s*([A-Za-z_]\w*)\s*\+\s*([^)]+?)\s*\)$")
_LHS_DEREF2 = re.compile(r"^\*\s*\(\s*([^()]*?)\s*\*\s*\)\s*([A-Za-z_]\w*)$")
_LHS_ARR = re.compile(r"^([A-Za-z_]\w*)\s*\[\s*([^\]]+?)\s*\]$")
_LHS_ADDR = re.compile(r"^&\s*([A-Za-z_]\w*)\s*\[\s*([^\]]+?)\s*\]$")
_LHS_ADDR2 = re.compile(r"^&\s*([A-Za-z_]\w*)$")
_LHS_CASTADD = re.compile(r"^\(\s*([^()]*?)\s*\*\s*\)\s*([A-Za-z_]\w*)\s*\+\s*(\d+)$")
_LHS_CASTPAR = re.compile(r"^\(\s*([^()]*?)\s*\*\s*\)\s*\(\s*([A-Za-z_]\w*)\s*\+\s*(\d+)\s*\)$")
_LHS_CAST2 = re.compile(r"^\*\s*\(\s*\(\s*([^()]*?)\s*\*\s*\)\s*([A-Za-z_]\w*)\s*\+\s*([^)]+?)\s*\)\s*$")
_LHS_ADD = re.compile(r"^([A-Za-z_]\w*)\s*\+\s*(\d+)$")
_LHS_VAR = re.compile(r"^([A-Za-z_]\w*)$")


def _int(expr):
    expr = expr.strip()
    m = re.match(r"^(0x[0-9A-Fa-f]+|\d+)u?$", expr)
    if m:
        return int(m.group(1), 0)
    m = re.match(r"^(\d+)\s*\*\s*(\d+)$", expr)
    if m:
        return int(m.group(1)) * int(m.group(2))
    return None


def split_assign(st):
    depth = 0
    for i, ch in enumerate(st):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        elif ch == "=" and depth == 0:
            if st[i + 1:i + 2] == "=" or st[i - 1:i] in "=!<>+-*/%&|^":
                continue
            return st[:i].strip(), st[i + 1:].strip()
    return None, st


def parse_lhs(lhs, key, loc):
    """-> (base variable, byte offset or None, index expression or None, element size)"""
    lhs = lhs.strip()
    m = _LHS_CAST.match(lhs)
    if m:
        return m.group(2), _int(m.group(3)), m.group(3), this_or_local(m.group(2), key, loc)
    m = _LHS_CAST2.match(lhs)
    if m:
        return m.group(2), _int(m.group(3)), m.group(3), this_or_local(m.group(2), key, loc)
    m = _LHS_DEREF.match(lhs)
    if m:
        return m.group(1), _int(m.group(2)), m.group(2), this_or_local(m.group(1), key, loc)
    m = _LHS_DEREF2.match(lhs)
    if m:
        return m.group(2), 0, None, this_or_local(m.group(2), key, loc)
    m = _LHS_ARR.match(lhs)
    if m:
        el = this_or_local(m.group(1), key, loc)
        v = _int(m.group(2))
        return m.group(1), (v * el if v is not None else None), m.group(2), el
    m = _LHS_ADDR.match(lhs)
    if m:
        el = this_or_local(m.group(1), key, loc)
        v = _int(m.group(2))
        return m.group(1), (v * el if v is not None else None), m.group(2), el
    m = _LHS_ADDR2.match(lhs)
    if m:
        return m.group(1), 0, None, this_or_local(m.group(1), key, loc)
    m = _LHS_CASTADD.match(lhs)
    if m:
        return m.group(2), int(m.group(3)), None, 1
    m = _LHS_CASTPAR.match(lhs)
    if m:
        return m.group(2), int(m.group(3)), None, 1
    m = _LHS_ADD.match(lhs)
    if m:
        el = this_or_local(m.group(1), key, loc)
        return m.group(1), int(m.group(2)) * el, None, el
    m = _LHS_VAR.match(lhs)
    if m:
        return m.group(1), None, None, this_or_local(m.group(1), key, loc)
    return None, None, None, 4


def this_or_local(var, key, loc):
    if var == "this":
        return this_elem(key)
    return loc.get(var, 4)


_LOCAL_ASSIGN = re.compile(r"^([A-Za-z_]\w*)\s*=\s*(.+);$")


def resolve_local(var, key, upto):
    """what is a local variable?  -> ("this", byte offset) | ("memberptr", byte offset) | ("other", text)"""
    if var == "this":
        return ("this", 0)
    es = this_elem(key)
    best = None
    for l in body(key)[:upto]:
        m = _LOCAL_ASSIGN.match(l)
        if not m or m.group(1) != var:
            continue
        rhs = m.group(2).strip()
        best = rhs
    if best is None:
        for l in body(key)[:60]:
            if re.match(r"^(?:const\s+)?[A-Za-z_][\w ]*?\s+\*?\s*" + re.escape(var) + r"\s*\[", l.split("//")[0].strip()):
                return ("array", var)
        return ("other", var)
    rhs = best
    if re.match(r"^this$", rhs):
        return ("this", 0)
    m = re.match(r"^this\s*\+\s*(\d+)$", rhs)
    if m:
        return ("this", int(m.group(1)) * es)
    m = re.match(r"^\(\s*char\s*\*\s*\)\s*this\s*\+\s*(\d+)$", rhs)
    if m:
        return ("this", int(m.group(1)))
    m = re.match(r"^\(\s*[^()]*?\*\s*\)\s*\(\s*this\s*\+\s*(\d+)\s*\)$", rhs)
    if m:
        return ("memberptr", int(m.group(1)) * es)
    m = re.match(r"^\*\s*\(\s*this\s*\+\s*(\d+)\s*\)$", rhs)
    if m:
        return ("memberptr", int(m.group(1)) * es)
    m = re.match(r"^\*\s*\(\s*[^()]*?\*\s*\)\s*\(\s*this\s*\+\s*(\d+)\s*\)$", rhs)
    if m:
        return ("memberptr", int(m.group(1)) * es)
    return ("other", rhs[:90])


# ----------------------------------------------------------------------------- evidence
STRFN = re.compile(r"\b(strcmp|strncmp|stricmp|strlen|strcpy|strncpy|strcat|strncat|strstr|strchr|strrchr|"
                   r"sprintf|wsprintfA|swprintf|atoi|atof|strtol|strtod|memcpy|memmove|memcmp|wcscpy|wcslen)\s*\(")
COPYFN = {"memcpy", "memmove", "memcmp", "strncpy"}
TEXTFN = {"strcmp", "strncmp", "stricmp", "strlen", "strcpy", "strncpy", "strcat", "strncat", "strstr", "strchr",
          "strrchr", "sprintf", "wsprintfA", "swprintf", "wcscpy", "wcslen"}
NUMTXT = {"atoi", "atof", "strtol", "strtod"}
KEY = re.compile(r"\bT_[A-Z]+_[A-Z0-9_]+\b")
UI = re.compile(r"^[a-z][a-z0-9]*(?:_[a-z0-9]+)+$")
CMD = re.compile(r"CInterfaceLayerCommand::(\w+)\s*\(([^;]*)\)")
POST = re.compile(r"PostMessageA\s*\(([^;]*)\)")
LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')
CMP = re.compile(r"(==|!=|<=|>=|<|>)")


def literals(line):
    return LIT.findall(line)


_CAST = (r"(?:\(\s*(?:(?:unsigned|signed|const)\s+)*(?:__int8|__int16|__int32|__int64|char|short|int|long|float|double|"
         r"_BYTE|_WORD|_DWORD|_QWORD|void)\s*\*?\s*\)\s*)?")


def evidence_from(line, subj, loopvar=None):
    """evidence items for the subject expression (a regex) in one statement (logical line)"""
    ev = []
    if not re.search(subj, line):
        return ev
    lidx = None
    if _CURKEY:
        lidx = _LOOPIDX.get(_CURKEY)
        if lidx is None:
            lidx = loop_index(_CURKEY)
    lits = literals(line)
    for s in lits:
        if KEY.fullmatch(s):
            ev.append("key " + s)
        elif UI.match(s) and len(s) > 5:
            ev.append("ui " + s)
        elif "%" in s:
            ev.append("fmt " + s[:60])
        elif len(s) > 2:
            ev.append("str " + s[:60])
    for m in re.finditer(subj + r"\s*(==|!=|<=|>=|<|>)\s*(0x[0-9A-Fa-f]+u?|-?\d+u?|\"[^\"]*\")", line):
        ev.append("cmp %s %s" % (m.group(1), m.group(2)))
    for m in re.finditer(r"(0x[0-9A-Fa-f]+u?|-?\d+u?)\s*(==|!=|<=|>=|<|>)\s*" + _CAST + subj, line):
        ev.append("cmp %s %s" % (m.group(2), m.group(1)))
    if not any(e.startswith("cmp ") for e in ev):
        for m in re.finditer(subj + r"(?:\s*\+\s*[A-Za-z_]\w*\s*\)?|\s*\)|[^;+]{0,6})?\s*(==|!=|<=|>=|<|>)\s*(0x[0-9A-Fa-f]+u?|-?\d+u?)\b", line):
            ev.append("cmp %s %s" % (m.group(1), m.group(2)))
    if re.search(r"\bif\s*\(\s*!\s*" + _CAST + subj + r"\s*\)", line):
        ev.append("cmp == 0")
    elif re.search(r"\bif\s*\(\s*" + _CAST + subj + r"\s*\)", line):
        ev.append("cmp != 0")
    if re.search(r"\bswitch\s*\(\s*" + _CAST + subj, line):
        ev.append("switch")
    m = re.search(r"\b(?:for|while)\s*\(", line)
    inner = _paren_text(line, m.end() - 1) if m else None
    if inner is not None and re.search(subj, inner):
        if re.search(r"\b[A-Za-z_]\w*\s*(?:<|<=|>|>=|!=)\s*" + _CAST + subj, inner):
            ev.append("loop bound")              # counter < field
        else:
            mb = re.search(subj + r"\s*(?:<|<=|>|>=|!=)\s*" + _CAST + r"(?P<v>[A-Za-z_]\w*)", inner)
            if mb is not None and mb.group("v") in ("nullptr", "NULL"):
                mb = None
            if mb is not None:
                ev.append("loop bound %s" % mb.group("v"))     # field < bound: the bound is the count
            else:
                ev.append("loop cond")
    elif lidx and re.search(r"\bif\s*\(", line):
        # if ( i >= n ) break;  /  if ( i < n ) ...  with i a loop counter of this function
        rx = r"\b(?:" + "|".join(re.escape(x) for x in sorted(lidx, key=len, reverse=True)) + r")\b"
        if re.search(r"\bif\s*\(\s*" + rx + r"\s*(?:<|<=|>=|>)\s*" + _CAST + subj, line) or \
                re.search(r"\bif\s*\(\s*" + _CAST + subj + r"\s*(?:<|<=|>=|>)\s*" + rx, line):
            ev.append("loop bound")
    if not any(x.startswith("loop bound") for x in ev):
        # compared with a value that is not a constant
        for m in re.finditer(subj + r"\s*(==|!=|<=|>=|<|>)\s*(?!-?\d|0x)" + _CAST +
                             r"(\*\s*[A-Za-z_]\w*|[A-Za-z_]\w*(?:\s*\[[^\]]*\])?)", line):
            ev.append("cmp var %s" % m.group(1))
        for m in re.finditer(r"(\*\s*[A-Za-z_]\w*|[A-Za-z_]\w*(?:\s*\[[^\]]*\])?)\s*(==|!=|<=|>=|<|>)\s*" +
                             _CAST + subj + r"\b", line):
            ev.append("cmp var %s" % m.group(2))
    for m in STRFN.finditer(line):
        args = call_args(line, m.end() - 1)
        if args and any(re.search(subj, a) for a in args):
            ev.append(("copy " if m.group(1) in COPYFN else "strfn ") + m.group(1))
    if re.search(r"\[\s*" + _CAST + subj + r"\s*\]", line) or re.search(r"\(\s*[^()]*?\+\s*(?:\d+\s*\*\s*)?" + subj + r"\s*\)", line):
        ev.append("array index")
    if re.search(r"\*\s*" + subj + r"\b", line) and re.search(r"\+\s*" + subj, line):
        ev.append("pointer arithmetic")
    # stored into something that is not a plain local: a member of `this` or of another
    # object, an array element, a partial word ...
    m = re.match(r"^(.+?)\s*=\s*" + _CAST + subj + r"\s*;$", line)
    if m and not re.match(r"^[A-Za-z_]\w*$", m.group(1).strip()):
        lhs2 = m.group(1).strip()
        mm = re.match(r"^(?:if|for|while)\s*\(", lhs2)
        if mm:
            inner = _paren_text(lhs2, mm.end() - 1)
            if inner is not None:
                lhs2 = lhs2[mm.end() + len(inner) + 1:].strip()
        if lhs2 and not re.match(r"^[A-Za-z_]\w*$", lhs2):
            ev.append("store " + lhs2[:60])
    if re.search(r"(?:<<|>>|[-+*/%])\s*" + _CAST + subj + r"\b", line) or re.search(subj + r"\s*(?:<<|>>|[-+*/%])", line):
        ev.append("arith")
    for m in re.finditer(r"\b((?:[A-Za-z_]\w*::)?sub_[0-9A-F]{6}|[A-Za-z_]\w*)\s*\(", line):
        name = m.group(1)
        if name in ("if", "for", "while", "switch", "return", "sizeof"):
            continue
        args = call_args(line, m.end() - 1)
        if not args:
            continue
        for i, a in enumerate(args):
            if re.search(subj, a):
                ev.append("call %s arg%d" % (name, i))
    # call through a function pointer:  (*(vt + N))(obj, arg, ...)
    for m in re.finditer(r"\)\s*\(\s*([^();]*(?:\([^()]*\)[^();]*)*)\s*\)\s*;", line):
        args = split_args(m.group(1))
        for i, a in enumerate(args):
            if re.search(subj, a):
                ev.append("call vtcall arg%d" % i)
    return ev


_PARAM_EV = {}


def param_evidence(callee, argidx, depth=0):
    """how does a callee use its parameter number argidx?  (cached, one level deep)"""
    k = (callee, argidx)
    if k in _PARAM_EV:
        return _PARAM_EV[k]
    out = []
    inner, names = sig_params(callee)
    if argidx < len(names) and callee in FN:
        p = names[argidx]
        subj = r"\b" + re.escape(p) + r"\b"
        L, _ = lbody(callee)
        n = 0
        for l in L:
            if not re.search(subj, l):
                continue
            for e in evidence_from(l, subj):
                if e.startswith("call ") and depth < 1:
                    c = e.split()[1]
                    if c.startswith("sub_") and norm(c[4:]) in FN:
                        try:
                            i = int(e.split()[2][3:])
                        except ValueError:
                            i = 0
                        for e2 in param_evidence(norm(c[4:]), i, depth + 1)[:3]:
                            out.append(e + " -> " + e2)
                        continue
                out.append(e)
                n += 1
            if n >= 14:
                break
    _PARAM_EV[k] = out
    return out


def score(ev):
    s = 0
    for e in ev:
        if e.startswith(("key ", "ui ", "fmt ")):
            s += 5
        elif e.startswith(("strfn ", "switch", "loop bound", "cmp ")):
            s += 4
        elif e.startswith(("str ", "array index", "loop cond", "store ")):
            s += 3
        elif e.startswith(("call ", "arith")):
            s += 2
        else:
            s += 1
    return s


# ----------------------------------------------------------------------------- roles
def _first(ev, prefixes):
    for e in ev:
        if e.startswith(prefixes):
            return e
    return None


def classify(ftype, size, ev, dest_kind, direct, dead=False, bulk=False):
    """-> (role, confidence).  `direct` = evidence from the reading statement / the rest of the
    reading function; `ev` = all evidence (also from the class closure and from callees)."""
    def pick(prefixes):
        e = _first(ev, prefixes)
        if e is None:
            return None, None
        return e, ("high" if _first(direct, prefixes) else "med")
    if dead:
        return "unused in handler", "med"
    if dest_kind == "charbuf" and ftype not in ("str", "vbytes") and not (ftype == "bytes" and isinstance(size, int)):
        if any(x.startswith(("strfn ", "fmt %s")) for x in ev):
            return "string (part of a char buffer)", ("high" if any(x.startswith(("strfn ", "fmt %s")) for x in direct) else "med")
    if ftype in ("str", "vbytes") or (ftype == "bytes" and isinstance(size, int) and size >= 3):
        if any("name" in e.lower() for e in ev if e.startswith(("ui ", "str ", "key "))):
            return "name", ("high" if any("name" in e.lower() for e in direct if e.startswith(("ui ", "str ", "key "))) else "med")
        e, c = pick(("strfn ", "fmt %s"))
        if e is not None or dest_kind == "char":
            return "string", (c or "med")
        e, c = pick(("copy ",))
        if e is not None:
            return "blob (copied)", "med"
        return "raw bytes", ("med" if ev else "low")
    e, c = pick(("switch",))
    if e is not None:
        return "sub-opcode", c
    e, c = pick(("loop bound",))
    if e is not None:
        return "count", c
    if _first(ev, ("callee loop bound",)):
        return "count (a callee loops over it)", "med"
    e, c = pick(("array index",))
    if e is not None:
        return "id / index", c
    numtxt = [x for x in ev if x.startswith("strfn ") and x.split()[1] in NUMTXT]
    if numtxt:
        return "number as text", ("high" if any(x in direct for x in numtxt) else "med")
    cmps = [x for x in ev if x.startswith("cmp ") and not x.startswith("cmp var")]
    cmps_direct = [x for x in direct if x.startswith("cmp ") and not x.startswith("cmp var")]

    def cmp_role(conf):
        """what the constants a field is compared with say about it"""
        src = cmps_direct if cmps_direct else cmps
        eq = [x for x in src if x.split()[1] in ("==", "!=")]
        ne = [x for x in src if x.split()[1] in ("<", "<=", ">", ">=")]
        def lit(x):
            v = x.split()[-1].strip('"')
            return v[:-1] if v.endswith("u") and v[:-1] else v
        vals = sorted(set(lit(x) for x in eq))
        rng = sorted(set(" ".join(x.split()[1:-1] + [lit(x)]) for x in ne))
        if vals and set(vals) <= {"0", "1"}:
            role = "flag"
        elif vals and all(x.split()[1] == "!=" for x in eq):
            role = "sentinel / optional (not %s)" % ", ".join(vals[:4])
        elif vals:
            role = "enum / level (%s)" % ", ".join(vals[:6])
        else:
            role = "range-checked (%s)" % "; ".join(rng[:4])
        if vals and rng:
            role += "; range %s" % ", ".join(rng[:3])
        return role, conf

    if cmps_direct or (cmps and _first(direct, ("fmt ", "strfn ")) is None):
        return cmp_role("high" if cmps_direct else "med")
    e, c = pick(("fmt ",))
    if e is not None:
        return "number (formatted)", c
    if cmps:
        return cmp_role("med")
    e, c = pick(("store ",))
    if e is not None:
        return "stored in object member", c
    e, c = pick(("arith",))
    if e is not None:
        return "number (arithmetic use)", "med"
    e, c = pick(("cmp var",))
    if e is not None:
        return "compared with runtime value", c
    if bulk:
        return "struct member (bulk copy)", "med"
    e, c = pick(("call ",))
    if e is not None:
        return "value passed on", c
    if cmps:
        return cmp_role("med")
    if _first(ev, ("ui ", "key ")):
        return "value (UI related)", ("med" if _first(direct, ("ui ", "key ")) else "low")
    if dest_kind == "this":
        return "member state (use not located)", "low"
    return "unknown", "low"


# ----------------------------------------------------------------------------- statement helpers
_LL = {}


def _strip_comment(l):
    i = l.find("//")
    if i >= 0 and l[:i].count('"') % 2 == 0:
        return l[:i].rstrip()
    return l.rstrip()


def _parens(ls):
    n, q = 0, False
    i = 0
    while i < len(ls):
        ch = ls[i]
        if q:
            if ch == "\\":
                i += 1
            elif ch == '"':
                q = False
        elif ch == '"':
            q = True
        elif ch == "(":
            n += 1
        elif ch == ")":
            n -= 1
        i += 1
    return n


def logical_lines(b):
    """join physical lines into statements -> (statements, physical index -> statement index)"""
    out, idx = [], {}
    cur, depth = "", 0
    for i, l in enumerate(b):
        ls = _strip_comment(l).strip()
        cur = (cur + " " + ls) if cur else ls
        depth += _parens(ls)
        idx[i] = len(out)
        if depth <= 0 and (ls.endswith((";", "{", "}", ":")) or ls == ""):
            out.append(cur)
            cur, depth = "", 0
    if cur:
        out.append(cur)
    return out, idx


def lbody(key):
    """(statements, physical line -> statement) of a function body.  The signature line is
    dropped: it reads like a call of the function itself and would add bogus evidence."""
    if key not in _LL:
        b = body(key)
        off = 0
        for i, l in enumerate(b):
            if l == "{":
                off = i + 1
                b = b[off:]
                break
        L, idx = logical_lines(b)
        _LL[key] = (L, {k + off: v for k, v in idx.items()})
    return _LL[key]


_CURKEY = None
_LOOPIDX = {}


def loop_index(key):
    """locals that are used as loop counters in a function: for ( i = 0; i < n; ++i )"""
    r = _LOOPIDX.get(key)
    if r is None:
        r = set()
        for l in lbody(key)[0]:
            m = re.match(r"^for\s*\(\s*([A-Za-z_]\w*)\s*=", l)
            if m:
                r.add(m.group(1))
        _LOOPIDX[key] = r
    return r


def _paren_text(line, open_idx):
    depth = 0
    for i in range(open_idx, len(line)):
        ch = line[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return line[open_idx + 1:i]
    return None


def ui_locals(L):
    """local -> UI widget name, for locals that receive a widget lookup result"""
    out = {}
    for ls in L:
        m = _LOCAL_ASSIGN.match(ls)
        if not m:
            continue
        for lit in literals(ls):
            if UI.match(lit) and len(lit) > 5:
                out.setdefault(m.group(1), lit)
                break
    return out


def alias_names(L, name, skip=None, depth=2):
    """local names that receive the value of `name` by a plain copy (v7 = v50;)"""
    names = [name]
    for _ in range(depth):
        add = []
        rx = re.compile(_CAST + r"(?:" + "|".join(re.escape(x) for x in names) + r")")
        for ls in L:
            if skip and skip in ls:
                continue
            m = _LOCAL_ASSIGN.match(ls)
            if m and m.group(1) not in names and rx.fullmatch(m.group(2).strip()):
                add.append(m.group(1))
        # string / number conversions that put the value into another buffer
        for ls in L:
            if skip and skip in ls:
                continue
            for m in re.finditer(r"\b(sprintf|strcpy|strncpy|itoa|_itoa)\s*\(", ls):
                args = call_args(ls, m.end() - 1)
                if len(args) < 2:
                    continue
                fn = m.group(1)
                src = args[1:] if fn in ("sprintf", "strcpy", "strncpy") else args[:1]
                dst = args[0] if fn in ("sprintf", "strcpy", "strncpy") else args[1]
                if any(rx.fullmatch(a.strip()) for a in src) and re.match(r"^[A-Za-z_]\w*$", dst.strip()) \
                        and dst.strip() not in names:
                    add.append(dst.strip())
        if not add:
            break
        names += add
    return names


def _is_decl(ls, name):
    return re.match(r"^(?:const\s+)?(?:(?:unsigned|signed)\s+)?[A-Za-z_]\w*(?:\s+[A-Za-z_]\w*)*\s*\*?\s*" +
                    re.escape(name) + r"\s*(?:\[[^\]]*\])?\s*;$", ls) is not None


def count_uses(L, names, skip=None):
    n = 0
    for ls in L:
        if skip and skip in ls:
            continue
        for a in names:
            if not re.search(r"\b" + re.escape(a) + r"\b", ls):
                continue
            m = _LOCAL_ASSIGN.match(ls)
            if m and m.group(1) == a:
                continue
            if _is_decl(ls, a):
                continue
            n += 1
            break
    return n


def payload_vars(fk, pv):
    """the payload pointer and every cursor derived from it"""
    out = {pv}
    if not pv:
        return out
    for _ in range(4):
        for l in body(fk):
            m = _LOCAL_ASSIGN.match(l)
            if m and m.group(1) not in out and re.search(r"\b(?:" + "|".join(re.escape(v) for v in out) + r")\b", m.group(2)):
                out.add(m.group(1))
    return out


READ_EXPR = re.compile(r"\*\s*(?:\(\s*[^()]*\)\s*)?[A-Za-z_]\w*\s*(?:\+\s*(?:\d+|[A-Za-z_]\w*))?|\b[A-Za-z_]\w*\s*\[\s*\d+\s*\]")


def read_expr(st, pvars):
    """the sub-expression of a statement that reads the payload (None when it is an assignment)"""
    for m in READ_EXPR.finditer(st):
        if any(re.search(r"\b" + re.escape(v) + r"\b", m.group(0)) for v in pvars):
            return m.group(0).strip()
    return None


BULK = re.compile(r"^(?:return\s+)?(?:[A-Za-z_]\w*\s*=\s*)?(memcpy|memmove)\s*\(")


def dest_of(st, fk, loc, li):
    """where does a reading statement put the value?
    -> ("this", byte offset) | ("local", name) | ("memberptr", byte offset) | ("other", text) | None"""
    m = re.match(r"^(?:return\s+)?(?:[A-Za-z_]\w*\s*=\s*)?(memcpy|memmove|strncpy|strcpy)\s*\(", st)
    if m:
        args = call_args(st, st.index("(", m.end() - 1))
        if not args:
            return None
        lhs = args[0]
    else:
        lhs, _rhs = split_assign(st)
        if lhs is None:
            return None
    base, boff, iexpr, el = parse_lhs(lhs, fk, loc)
    if base is None:
        return ("other", lhs[:60], lhs)
    if base == "this":
        return ("this", boff if boff is not None else 0, lhs)
    kind = resolve_local(base, fk, li)
    if kind[0] == "this":
        return ("this", kind[1] + (boff or 0), lhs)
    if kind[0] == "memberptr":
        return ("memberptr", kind[1], lhs)
    if kind[0] == "array":
        return ("array", base, lhs)
    if re.match(r"^[A-Za-z_]\w*$", lhs):
        return ("local", base, lhs)
    return ("other", base, lhs)


_CASTRX = re.compile(r"\(\s*(?:const\s+)?(?:unsigned\s+|signed\s+)?[A-Za-z_]\w*\s*\*+\s*\)")


def precise_subj(lhs, base, wild=None):
    """regex for exactly this destination (a constant array index / member offset); None when
    the destination depends on a variable (v9[n], *(_DWORD *)&v20[20 * k + 76]).  A loop
    counter of the function may stand for the counter of another loop over the same elements
    (v9[i + 3] ... v9[j + 3])"""
    t = lhs.strip()
    stripped = _CASTRX.sub("", t)
    stripped = re.sub(r"\b" + re.escape(base) + r"\b", "", stripped)
    stripped = re.sub(r"\b(?:LODWORD|HIWORD|LOWORD|HIBYTE|LOBYTE)\b", "", stripped)
    if wild:
        for w in wild:
            stripped = re.sub(r"\b" + re.escape(w) + r"\b", "", stripped)
    if re.search(r"[A-Za-z_]\w*", stripped):
        return None

    def esc(x):
        e = re.escape(x).replace(r"\ ", r"\s*")
        if wild:
            for w in wild:
                e = re.sub(r"\b" + re.escape(w) + r"\b", r"\\w+", e)
        return e
    parts = []
    pos = 0
    for m in _CASTRX.finditer(t):
        parts.append(esc(t[pos:m.start()]))
        parts.append(r"\s*\(\s*[^()]*?\s*\*\s*\)\s*")
        pos = m.end()
    parts.append(esc(t[pos:]))
    return "".join(parts)


# ----------------------------------------------------------------------------- read events
def _is_var(label):
    return bool(label) and not label.isdigit()


def _base_label(label):
    return re.sub(r"#\d+$", "", label or "")


class _Node(object):
    """one loop of a flat field sequence.  A label `outer/inner` is a group nested in `outer`
    (parse_layout writes nested groups as a path).  Sibling groups are nested the way layout.ts
    nestLevel() does it:
    R1  a group whose bound is the last field of the previous group is that group's tail
    R2  a group that repeats the label of an earlier group with only groups in between
        continues that group (the groups in between belong to its body as well)"""
    __slots__ = ("label", "own", "body", "open", "saw", "tail", "tail_parent", "parent", "index", "fragment")

    def __init__(self, label):
        self.label = label
        self.own = (label or "").split("/")[-1]
        self.body = []            # ("el", kind, size, loop label) | ("grp", node)
        self.open = {}
        self.saw = False          # a field was appended at this level since the last group
        self.tail = None          # the group appended last at this level
        self.tail_parent = None   # the group `tail` continues when it is a fragment
        self.parent = None
        self.index = 0            # index in the level's body of the top-level group it belongs to
        self.fragment = False


def _nest(level):
    """layout.ts nestLevel() for one brace level.  The layout writes some nested loops as
    sibling groups; they are rebuilt here:
    R1  a group whose bound is the last scalar of the previous group is that group's tail
    R2  a group that repeats the label of an earlier group of this level with only groups in
        between continues that group (the groups in between belong to its body as well)"""
    out = []
    open_ = {}
    top = {}
    tail = None
    tail_parent = None
    saw = False
    for it in level.body:
        if it[0] != "grp":
            out.append(it)
            saw = True
            continue
        g = it[1]
        _nest(g)
        base = _base_label(g.own)
        cont = open_.get(base) if (_is_var(base) and base != "?") else None
        if cont is not None and not saw:
            start = top.get(cont, -1)
            frm = len(out)
            while frm > start + 1 and out[frm - 1][0] == "grp":
                frm -= 1
            between = out[frm:]
            del out[frm:]
            for b in between:
                cont.body.append(b)
                if b[0] == "grp":
                    b[1].parent = cont
                    top[b[1]] = start
            cont.body.append(("grp", g))
            g.parent = cont
            g.fragment = True
            top[g] = start
            tail = g
            tail_parent = cont
            continue
        host = tail_parent if (tail is not None and tail.fragment and tail_parent is not None) else tail
        last = tail.body[-1] if (tail is not None and tail.body) else None
        if (host is not None and not saw and _is_var(_base_label(host.own)) and _is_var(base) and base != "?"
                and last is not None and last[0] == "el" and last[1] not in ("bytes", "pad")):
            host.body.append(("grp", g))
            g.parent = host
            open_[base] = g
            top[g] = top.get(host, len(out) - 1)
            tail = g
            tail_parent = None
            saw = False
            continue
        top[g] = len(out)
        out.append(it)
        open_[base] = g
        tail = g
        tail_parent = None
        saw = False
    level.body = out


class _X(object):
    """an offset / size expression: a constant plus monomials (coefficient * product of symbols)"""
    __slots__ = ("c", "m")

    def __init__(self, c=0, m=None):
        self.c = c
        self.m = m if m is not None else {}

    def const(self, n):
        return _X(self.c + n, dict(self.m))

    def sym(self, s):
        d = dict(self.m)
        d[(s,)] = d.get((s,), 0) + 1
        return _X(self.c, d)

    def add(self, o):
        d = dict(self.m)
        for k, v in o.m.items():
            d[k] = d.get(k, 0) + v
            if not d[k]:
                del d[k]
        return _X(self.c + o.c, d)

    def mul(self, o):
        d = {}
        for k1, v1 in self.m.items():
            for k2, v2 in o.m.items():
                k = tuple(sorted(k1 + k2))
                d[k] = d.get(k, 0) + v1 * v2
        for k, v in o.m.items():
            d[k] = d.get(k, 0) + self.c * v
        for k, v in self.m.items():
            d[k] = d.get(k, 0) + o.c * v
        return _X(self.c * o.c, {k: v for k, v in d.items() if v})

    def mono(self):
        return [[v] + list(k) for k, v in sorted(self.m.items())]


def _norm_kind(k, sz):
    if k == "count":              # a u32 that the layout names `count`
        k = "u32"
    if k == "str" and sz is None:
        sz = "nul"
    return k, sz


def _size(node, memo):
    """(collapsed size, real size expression) of the body of a loop node"""
    r = memo.get(id(node))
    if r is not None:
        return r
    cc = 0
    x = _X()
    for ent in node.body:
        if ent[0] == "el":
            sz = ent[2]
            if isinstance(sz, int):
                cc += sz
                x = x.const(sz)
            else:
                x = x.sym(str(sz))
        else:
            g = ent[1]
            gcc, gx = _size(g, memo)
            cc += gcc
            base = _base_label(g.own)
            if g.fragment:
                x = x.add(gx)
            elif base.isdigit():
                x = x.add(gx.mul(_X(int(base))))
            else:
                x = x.add(gx.mul(_X(0, {(g.own,): 1})))
    memo[id(node)] = (cc, x)
    return memo[id(node)]


def _walk_list(node, off, cc, path, out, strs, memo):
    """append (collapsed offset, wire offset, monomials, kind, size, loop path) for every field
    of the tree, in order; returns the collapsed offset after the last field"""
    for ent in node.body:
        if ent[0] == "el":
            k, sz = ent[1], ent[2]
            if k not in ("skip", "skipv"):
                out.append((cc, off.c, off.mono(), k, sz, "/".join(path) or None))
                if k == "str":
                    strs.append(cc)
            if isinstance(sz, int):
                cc += sz
                off = off.const(sz)
            else:
                off = off.sym(str(sz))
        else:
            g = ent[1]
            gcc, gx = _size(g, memo)
            base = _base_label(g.own)
            if g.fragment:
                if path:
                    _rewrite_prefix(g, g.label, path[-1])
                p2 = path
            elif "/" in g.label and path and g.label.startswith(path[-1] + "/"):
                p2 = path[:-1] + [g.label]
            else:
                p2 = path + [g.label]
            if base.isdigit():
                _walk_list(g, off, cc, p2, out, strs, memo)
                off = off.add(gx.mul(_X(int(base))))
            elif g.fragment:
                _walk_list(g, off, cc, p2, out, strs, memo)
                off = off.add(gx)
            else:
                idx = _X(0, {(g.own,): 1})
                _walk_list(g, off.add(idx.mul(gx)), cc, p2, out, strs, memo)
                off = off.add(gx.mul(idx))
            cc += gcc
    return cc


def _tree(seq):
    """flat field sequence -> loop tree.  parse_layout writes a nested group as a label path
    (`outer/inner`), so the brace structure is rebuilt from those paths: a field labelled
    `outer/inner` belongs to the group `outer/inner`, the fields of `outer` itself carry the
    label `outer`.  Two runs of one label belong to the same group when only that group's own
    or nested fields came in between."""
    root = _Node(None)
    nodes = {}
    last = None
    for (k, sz, loop) in seq:
        el = ("el",) + _norm_kind(k, sz) + (loop,)
        if loop is None:
            root.body.append(el)
            last = None
            continue
        host = root
        full = ""
        for p in loop.split("/"):
            full = (full + "/" + p) if full else p
            cand = nodes.get(full)
            node = None
            if cand is not None and last is not None and (last == full or last.startswith(full + "/")):
                node = cand[-1]
            if node is None:
                node = _Node(full)
                node.parent = host
                nodes.setdefault(full, []).append(node)
                host.body.append(("grp", node))
            host = node
        host.body.append(el)
        last = loop
    _nest(root)
    return root


def _rewrite_prefix(g, old, new):
    """a fragment continues an earlier loop: its nested groups are named after that loop"""
    for ent in g.body:
        if ent[0] != "grp":
            continue
        c = ent[1]
        if c.label == old or c.label.startswith(old + "/"):
            c.label = new + c.label[len(old):]
            _rewrite_prefix(c, old, new)


def _flat(seq):
    root = _tree(seq)
    memo = {}
    _size(root, memo)
    flat, strs = [], []
    end = _walk_list(root, _X(), 0, [], flat, strs, memo)
    return flat, strs, end


def offset_map(seq):
    """flat field sequence -> {collapsed offset: [(wire offset, monomials, kind, size, loop path)]}

    The collapsed offset counts every loop body once and every variable length as 0 (the
    coordinate c2h's read events use).  The wire offset is a formula: constant + monomials
    ([coefficient, symbol, ...] terms); the symbols are the loop labels of the enclosing
    variable loops (index * stride of that loop) and the lengths of variable-size fields."""
    flat, strs, _ = _flat(seq)
    out = {}
    for (cc, w, mono, k, sz, path) in flat:
        if k != "pad":
            out.setdefault(cc, []).append((w, mono, k, sz, path))
    return out, strs


_KNOWN_KINDS = {"u8", "u16", "u32", "u64", "u128", "f32", "str", "count", "bytes", "pad", "idx"}
_SCALAR_KINDS = ("u8", "u16", "u32", "u64", "u128", "f32", "str", "count")
_DROPPED_TOKENS = []
# one letter per mapping flag in ev_raw (the same letters the structural checker uses)
_EV_FLAG = {"part": "p", "align": "a", "cat": "c", "str_on_bytes": "s", "skip": "k", "on_pad": "o"}


def _clean_seq(seq):
    """parse_layout keeps every token of the layout string.  The way layout.ts tokenize() reads
    them: a word after a scalar is that scalar's name (`u8 subop`, `u16 n1`), `u16x6` repeats
    the scalar, `[u32 if flag==1]` is an opaque note and any other word is an unknown token:
    none of them is a field of its own."""
    out = []
    named = False
    i = 0
    while i < len(seq):
        k, sz, loop = seq[i]
        if k == "count" and named and out:
            named = False          # `u8 count` / `u16 count`: the word names the scalar in front of it
            i += 1
            continue
        if k in _KNOWN_KINDS and k != "idx":
            out.append((k, sz, loop))
            named = k in _SCALAR_KINDS
            i += 1
            continue
        if k.startswith("["):
            while i < len(seq) and not seq[i][0].endswith("]"):
                i += 1
            i += 1
            continue
        m = re.match(r"^x(\d+)$", k)
        if m and out and out[-1][0] in _SCALAR_KINDS:
            for _ in range(int(m.group(1)) - 1):
                out.append(out[-1])
            i += 1
            continue
        if named and out:
            named = False
            i += 1
            continue
        if k == "subop":
            out.append(("u8", 1, loop))
            i += 1
            continue
        _DROPPED_TOKENS.append(k)
        i += 1
    return out


def _split_top(text, sep):
    """split at sep where no { or [ is open"""
    out, depth, start = [], 0, 0
    i = 0
    while i < len(text):
        c = text[i]
        if c in "{[":
            depth += 1
        elif c in "}]":
            depth -= 1
        elif depth == 0 and text.startswith(sep, i):
            out.append(text[start:i])
            i += len(sep)
            start = i
            continue
        i += 1
    out.append(text[start:])
    return out


def _arm_defs(text, prefix=""):
    """layout text -> (head sequence, [(case label, arm sequence)]).  The arm sequences are
    what the `cond: {label: layout; ...}` annotation lists; whether they repeat the head's
    fields is decided per arm in _best_map()."""
    import c2h_merge2 as M
    parts = _split_top(text, " | ")
    head = parts[0]
    try:
        sq = _clean_seq(M.parse_layout(head))
    except Exception:
        return None
    arms = []
    for ai, ann in enumerate(parts[1:]):
        m = re.match(r"^([^:]+): \{(.*)\}$", ann.strip())
        if not m:
            continue
        nxt = []
        for part in m.group(2).split("; "):
            mm = re.match(r"^(.*?): (.*)$", part)
            if not mm:
                continue
            lab = (prefix + " && " if prefix else "") + mm.group(1)
            t2 = mm.group(2)
            sub = _arm_defs(t2, lab) if " | " in t2 else None
            if sub is None:
                try:
                    s2 = _clean_seq(M.parse_layout(t2))
                except Exception:
                    continue
                nxt.append((lab, list(s2)))
            else:
                for (c2, s2) in sub[1]:
                    nxt.append((c2, list(s2)))
        if not nxt:
            continue
        if ai == 0:
            arms = nxt
        else:                                   # a second annotation refines every arm
            arms = [(l1 + " && " + l2, a1 + a2) for (l1, a1) in arms for (l2, a2) in nxt]
    return list(sq), arms


def _best_map(head, arm, ev):
    """-> (offset map, str offsets, p): how much of the head does this arm's layout repeat?
    Tries every prefix of the head and keeps the one under which the most read events land on
    an element of the same kind and size."""
    if not ev or not arm:
        omap, strs = offset_map(head + arm)
        return omap, strs, len(head)
    best = None
    for p in range(len(head), -1, -1):
        omap, strs = offset_map(head[:p] + arm)
        n = 0
        els = set()
        for e in ev:
            a = e.get("cc")
            if not isinstance(a, int) or e.get("src") == "read-back":
                continue
            for c in omap.get(a, ()):
                if c[2] == e.get("k") and c[3] == e.get("el"):
                    n += 1
                    els.add((a, c[0], c[2], str(c[3])))
                    break
        sc = (n, len(els), -p)
        if best is None or sc > best[0]:
            best = (sc, p, omap, strs)
    return best[2], best[3], best[1]


def layout_maps(layout, ev=None):
    """layout string -> [variant]; variant = dict(alt, arms=[(case, offset map, str offsets)],
    cat=[(collapsed offset, wire offset, monomials, kind, size, loop path, case, arm offset)]).
    `cat` is the concatenation of the common head and of every arm in annotation order: the
    coordinate a handler's own read sequence has when it reads the arms one after the other."""
    variants = []

    def add(alt, text):
        r = _arm_defs(text)
        if r is None:
            return
        head, arm_defs = r
        arms, cat = [], []
        if not arm_defs:
            omap, strs = offset_map(head)
            flat, _, _ = _flat(head)
            for (cc, w, mono, k, sz, path) in flat:
                cat.append((cc, w, mono, k, sz, path, None, cc))
            arms.append((None, omap, strs))
        else:
            picked = []
            for (case, arm) in arm_defs:
                omap, strs, p = _best_map(head, arm, ev)
                picked.append((case, arm, omap, strs, p))
            hp_min = min(_flat(head[:p])[2] for (_, _, _, _, p) in picked)
            offset = hp_min
            for (case, arm, omap, strs, p) in picked:
                flat, _, end = _flat(head[:p] + arm)
                for (cc, w, mono, k, sz, path) in flat:
                    if cc < hp_min:
                        continue
                    cat.append((cc - hp_min + offset, w, mono, k, sz, path, case, cc))
                offset += end - hp_min
                arms.append((case, omap, strs))
        variants.append(dict(alt=alt, arms=arms, cat=cat))

    alts = _split_top(layout, " || ")
    if len(alts) > 1:
        for i, a in enumerate(alts):
            add("alt %d" % (i + 1), a)
    else:
        add(None, layout)
    return variants


_BOUND_SCALARS = ("u8", "u16", "u32", "u64", "u128", "f32", "count")


def _elem_key(c):
    """identity of a layout element: wire offset, kind, offset formula, loop path"""
    return (c[1], c[3], tuple(tuple(t) for t in (c[2] or [])), c[5] or "")


def _bound_info(variants):
    """the elements of the layout that are the bound of a repeating group
    -> ({(wire offset, kind)}, {loop labels}, {group path: {element keys}})

    A group `{...}xLABEL` repeats LABEL times.  LABEL names a scalar of the same level
    (`u16 v58 {...}xv58`, `u8 count {...}xcount`); without such a scalar the reader uses the
    last scalar read at that level before the group, so that scalar is the bound as well.
    A group is identified by its path (`outer/inner`); a later run of the same path continues
    the group and has no bound of its own."""
    keys, labels = set(), set()
    groups = {}
    for V in variants:
        cat = V["cat"]
        for c in cat:
            path = c[5] or ""
            for comp in (path.split("/") if path else []):
                labels.add(re.sub(r"(?:#\d+|~\d+)$", "", comp))
            if c[3] == "count":
                keys.add((c[1], c[3]))
        seen = set()
        for i, c in enumerate(cat):
            path = c[5] or ""
            comps = path.split("/") if path else []
            if not comps:
                continue
            lab = re.sub(r"(?:#\d+|~\d+)$", "", comps[-1])
            if not lab or lab.isdigit() or lab in ("?", "~", "!=-1"):
                continue          # a fixed count, a sentinel group or one that runs to the end
            gkey = "/".join(comps[:-1] + [lab])
            if gkey in seen:
                continue          # a later run / fragment of the same group
            seen.add(gkey)
            depth = len(comps) - 1
            parent = comps[:-1]
            for j in range(i - 1, -1, -1):
                pj = cat[j][5] or ""
                cj = pj.split("/") if pj else []
                if len(cj) > depth:
                    continue      # a group that ended in front of this one
                if cj != parent:
                    break         # left the level: the bound is not in front of the group
                if cat[j][3] in _BOUND_SCALARS:
                    keys.add((cat[j][1], cat[j][3]))
                    groups.setdefault(gkey, set()).add(_elem_key(cat[j]))
                    break
    return keys, labels, groups


def layout_wire(ev, variants):
    """map read events onto a layout.  An appended element belongs to the layout element at its
    collapsed offset `cc` when kind and size agree; a read c2h did not append at that place
    (second read of the same bytes, backwards overlap) is looked up by its payload offset `a`.
    Everything else keeps w = None (the caller reports it)."""
    out = []
    for idx, e in enumerate(ev):
        n0 = len(out)
        e = dict(e)
        k, el = e.get("k"), e.get("el")
        e["src_idx"], e["ok"], e["oel"] = e.get("gidx", idx), k, el      # the event this mapping came from
        cc = e.get("cc")
        bywire = cc is None or e.get("src") == "read-back"
        a = e.get("a") if bywire else cc
        best = None
        if bywire and isinstance(a, int):
            # the fields whose first-iteration wire range overlaps [a, a + n)
            n = el if isinstance(el, int) else 1
            hits = []
            for V in variants:
                for c in V["cat"]:
                    w, sz = c[1], c[4]
                    if isinstance(sz, int) and w < a + n and a < w + sz:
                        hits.append((V["alt"], c))
                if hits:
                    break
            for alt, c in hits:
                e2 = dict(e)
                exact = (c[1] == a and c[4] == n and c[3] == k)
                e2.update(w=c[1], dyn=list(c[2]), loop=c[5], alt=alt, case=c[6], skip=True, part=not exact)
                out.append(e2)
            if hits:
                continue
        if isinstance(a, int):
            for V in variants:                                   # 1. the arm's own coordinate
                for (case, omap, strs) in V["arms"]:
                    for c in omap.get(a, ()):
                        if c[2] == k and c[3] == el:
                            best = (V["alt"], case, c[0], c[1], c[4], ())
                            break
                    if best is None and k == "str":
                        # a NUL-terminated read of an element the layout gives a fixed size
                        for c in omap.get(a, ()):
                            if c[2] in ("str", "bytes"):
                                best = (V["alt"], case, c[0], c[1], c[4],
                                        ("str_on_bytes",) if c[2] == "bytes" else ())
                                break
                    if best is not None:
                        break
                if best is not None:
                    break
            if best is None:                                     # 2. arms read one after the other
                for V in variants:
                    for c in V["cat"]:
                        if c[0] == a and c[3] == k and c[4] == el:
                            best = (V["alt"], c[6], c[1], c[2], c[5], ("cat",))
                            break
                    if best is None and k == "str":
                        for c in V["cat"]:
                            if c[0] == a and c[3] in ("str", "bytes"):
                                best = (V["alt"], c[6], c[1], c[2], c[5],
                                        ("cat", "str_on_bytes") if c[3] == "bytes" else ("cat",))
                                break
                    if best is not None:
                        break
            if best is None:                                     # 3. the arm's layout lists a field
                # in front of this one that this read sequence does not have
                for V in variants:
                    cat = V["cat"]
                    i = None
                    for j, c in enumerate(cat):
                        if c[0] <= a:
                            i = j
                        else:
                            break
                    if i is None:
                        continue
                    case = cat[i][6]
                    for c in cat[i + 1:i + 4]:
                        if c[6] != case:
                            break
                        if (c[3] == k and c[4] == el) or (k == "str" and c[3] in ("str", "bytes")):
                            best = (V["alt"], case, c[1], c[2], c[5],
                                    ("align", "str_on_bytes") if (k == "str" and c[3] == "bytes") else ("align",))
                            break
                    if best is not None:
                        break
        if best is None and isinstance(a, int):
            # 4. the layout calls these bytes padding, the handler reads a value there
            for V in variants:
                for c in V["cat"]:
                    if c[0] != a or c[3] != "pad" or not isinstance(c[4], int):
                        continue
                    if (k == "str" and c[4] >= 1) or (k != "str" and isinstance(el, int) and c[4] == el):
                        best = (V["alt"], c[6], c[1], c[2], c[5], ("on_pad",))
                        break
                if best is not None:
                    break
        if best is None and e.get("src") in ("copy", "read-back") and isinstance(a, int) and isinstance(el, int):
            # a copy that spans several fields is evidence for each of them
            hits = []
            for V in variants:
                for (case, omap, strs) in V["arms"]:
                    for cc2 in sorted(omap):
                        if a <= cc2 < a + el:
                            for c in omap[cc2]:
                                hits.append((V["alt"], case, c, cc2))
                if hits:
                    break
            if not hits:
                for V in variants:
                    for c in V["cat"]:
                        if a <= c[0] < a + el:
                            hits.append((V["alt"], c[6], (c[1], c[2], c[3], c[4], c[5]), c[7]))
                    if hits:
                        break
            for (alt, case, c, cc2) in hits:
                e2 = dict(e)
                e2.update(w=c[0], dyn=list(c[1]), loop=c[4], k=c[2], el=c[3], alt=alt, case=case,
                          part=True, coff=cc2)
                out.append(e2)
            if hits:
                continue
        if best is not None:
            alt, case, w, mono, path, fl = best
            e["w"], e["dyn"], e["loop"], e["alt"], e["case"] = w, list(mono), path, alt, case
            for f in fl:
                e[f] = True
        else:
            e["w"], e["dyn"] = None, []
        out.append(e)
    return out


_PV_ELEM = {"char": 1, "_BYTE": 1, "__int8": 1, "unsigned __int8": 1, "bool": 1, "short": 2, "_WORD": 2,
            "__int16": 2, "unsigned __int16": 2, "int": 4, "_DWORD": 4, "__int32": 4, "unsigned int": 4,
            "long": 4, "unsigned long": 4, "float": 4, "__int64": 8, "_QWORD": 8, "double": 8,
            "int8_t": 1, "BYTE": 1, "int16_t": 2, "WORD": 2, "int32_t": 4, "DWORD": 4, "int64_t": 8, "QWORD": 8}


def _pv_elem(fk, pv):
    """size of one element of the payload pointer's type (from the signature)"""
    for l in body(fk)[:4]:
        m = re.search(r"([A-Za-z_0-9]+)\s*\*\s*" + re.escape(pv) + r"\b", l)
        if m and m.group(1) in _PV_ELEM:
            return _PV_ELEM[m.group(1)]
    return None


def literal_offset(st, pv, esz):
    """payload offset of a read that the statement addresses relative to the payload pointer
    itself, by C semantics: ((T *)pv + N) is N * sizeof(T), (T *)(pv + N) and pv[N] are
    N * sizeof(*pv), *pv is 0.  None for a read through a derived pointer."""
    if not pv or not esz:
        return None
    V = re.escape(pv)
    m = re.search(r"\(\s*(?:const\s+)?([A-Za-z_0-9]+)\s*\*\s*\)\s*" + V + r"\s*\+\s*(\d+)", st)
    if m:
        return int(m.group(2)) * _PV_ELEM[m.group(1)] if m.group(1) in _PV_ELEM else None
    m = re.search(r"\(\s*(?:const\s+)?[A-Za-z_0-9 ]+\s*\*\s*\)\s*\(\s*" + V + r"\s*\+\s*(\d+)\s*\)", st)
    if m:
        return int(m.group(1)) * esz
    m = re.search(r"(?<![\w*])" + V + r"\s*\[\s*(\d+)\s*\]", st)
    if m:
        return int(m.group(1)) * esz
    if re.search(r"=\s*\*\s*" + V + r"\s*;", st):
        return 0
    return None


_PVOF = {}
_CAST_RX2 = re.compile(r"\(\s*(?:const\s+)?(?:unsigned\s+|signed\s+)?[A-Za-z_]\w*\s*\*+\s*\)")


def _pv_of(fn):
    r = _PVOF.get(fn)
    if r is None:
        try:
            r = c2h.extract(fn).get("pv") or ""
        except Exception:
            r = ""
        _PVOF[fn] = r
    return r


def _reads_payload(st, pv):
    """does the statement dereference the payload pointer (read payload bytes)?"""
    t = _CAST_RX2.sub(" ", st)
    for m in re.finditer(r"\b" + re.escape(pv) + r"\b", t):
        j = m.start() - 1
        while j >= 0 and (t[j].isspace() or t[j] == "("):
            j -= 1
        if j >= 0 and t[j] == "*":
            k = j - 1
            while k >= 0 and t[k].isspace():
                k -= 1
            if k < 0 or not (t[k].isalnum() or t[k] in "_)]"):
                return True                      # unary *: a dereference
        if t[m.end():].lstrip().startswith("["):
            return True
    return False


def _drop_bogus(ev):
    """c2h notes a read whenever the payload variable occurs in a statement.  In a few handlers
    that variable is an integer index (this + 24 * a2 + 4): the statement reads no payload byte.
    Such a read is dropped when c2h did not append it to the sequence either."""
    out = []
    for e in ev:
        if e.get("src") == "read" and e.get("skip") and e.get("st"):
            pv = _pv_of(e.get("fn"))
            if pv and re.search(r"\b" + re.escape(pv) + r"\b", e["st"]) and not _reads_payload(e["st"], pv):
                continue
        out.append(e)
    return out


def pv_moves(fk, pv):
    """does the handler assign to the payload variable itself (a cursor it walks)?  Then a
    statement that reads `pv` gives an offset relative to the cursor, not to the payload."""
    if not fk or not pv:
        return False
    return bool(re.search(r"(?<![\w.])" + re.escape(pv) + r"\s*(?:=(?!=)|\+=|-=|\+\+|--)", "\n".join(body(fk))))


def literal_offsets(st, pv, esz):
    """every payload offset that the statement addresses relative to the payload pointer
    itself, by C semantics: ((T *)pv + N) is N * sizeof(T), (T *)(pv + N), pv[N] and pv + N
    are N * sizeof(*pv), a dereference of pv itself is 0.  [] when the statement only reads
    through a derived pointer (Src)."""
    out = []
    if not pv or not esz or not st:
        return out
    V = re.escape(pv)
    rest = st

    def mask(m):
        return " " * (m.end() - m.start())

    # ((T *)pv + N) -- mask it so the later patterns do not see pv again
    pat = r"\(\s*(?:const\s+)?([A-Za-z_0-9]+)\s*\*\s*\)\s*" + V + r"\s*\+\s*(\d+)"
    for m in re.finditer(pat, st):
        if m.group(1) in _PV_ELEM:
            out.append(int(m.group(2)) * _PV_ELEM[m.group(1)])
    rest = re.sub(pat, mask, rest)
    # ((T *)(pv + N)) -- the addition is pointer arithmetic on pv; a byte offset is written
    # ((T *)((char *)pv + N)) and is caught by the pattern above
    pat = r"\(\s*(?:const\s+)?[A-Za-z_0-9 ]+\s*\*\s*\)\s*\(\s*" + V + r"\s*\+\s*(\d+)\s*\)"
    for m in re.finditer(pat, st):
        out.append(int(m.group(1)) * esz)               # (T *)(pv + N): N * sizeof(*pv)
    rest = re.sub(pat, mask, rest)
    for m in re.finditer(r"(?<![\w*])" + V + r"\s*\[\s*(\d+)\s*\]", rest):
        out.append(int(m.group(1)) * esz)
    for m in re.finditer(r"(?<![\w*)\]])" + V + r"\s*\+\s*(\d+)", rest):
        out.append(int(m.group(1)) * esz)               # pv + N: pointer arithmetic on pv
    if re.search(r"(?<![\w)\]])\*\s*(?:\(\s*(?:const\s+)?[A-Za-z_0-9]+\s*\*+\s*\)\s*)?\(?\s*" + V + r"\b(?!\s*[\+\[])", rest):
        out.append(0)
    return sorted(set(out))


_FN_EVENTS = {}


def fn_events(addr):
    """read events of one handler (cached, not yet mapped onto a layout)"""
    key = norm(addr)
    if key in _FN_EVENTS:
        return _FN_EVENTS[key]
    c2h.READ_LOG = []
    try:
        r = c2h.extract_follow(key)
    except Exception:
        r = None
    ev = _drop_bogus(c2h.READ_LOG[:])
    c2h.READ_LOG = None
    _FN_EVENTS[key] = (ev, r)
    return _FN_EVENTS[key]


_CASE_EVENTS = {}


def case_events(fn, op):
    """read events of one case of a dispatch function (cached, not yet mapped)"""
    k = (norm(fn), str(op))
    if k in _CASE_EVENTS:
        return _CASE_EVENTS[k]
    c2h.READ_LOG = []
    try:
        r = c2hcase.extract_case_follow(norm(fn), op)
    except Exception:
        r = None
    ev = _drop_bogus(c2h.READ_LOG[:])
    c2h.READ_LOG = None
    _CASE_EVENTS[k] = (ev, r)
    return _CASE_EVENTS[k]


PART_RE = re.compile(r"^(case(?:#\d+)?|sub_[0-9A-Fa-f]{6,8}(?:@\d+)*|sub_vt\[\d+\](?:@\d+)*|pre-dispatch)"
                     r"\s*(?:\[(.*?)\])?: (.*)$", re.S)


def entry_parts(e):
    """the parts of an entry that carry a layout of their own
    -> [(name, base offset, layout text, key of the read events that belong to the part)].
    `how` is the text in the brackets: `sub-dispatch sub_X op N: ...`, `this->vt[69] = sub_X`, ..."""
    out = []
    for p in e.get("parts") or []:
        m = PART_RE.match(p)
        if not m:
            continue
        name, how, lay = m.group(1), m.group(2) or "", m.group(3)
        if name == "pre-dispatch" or not lay.strip():
            continue
        base = int(name.rsplit("@", 1)[1]) if re.search(r"@\d+$", name) else 0
        key = None
        if name.startswith("case"):
            key = "case"
        else:
            m2 = re.match(r"^sub-dispatch sub_([0-9A-Fa-f]{6,8}) op (-?\d+)", how)
            m3 = PART_FN.match(p) or PART_VT.match(p)
            if m2:
                key = "sd %s %s" % (norm(m2.group(1)), m2.group(2))
            elif m3:
                fn = m3.group(3) if m3.re is PART_VT else m3.group(1)
                key = "fn " + norm(fn[4:])
        if key is not None:
            out.append((name, base, lay, key))
    return out


def part_events(raw, key):
    """the read events of one part, by the origin analyse_entry gave them"""
    if key == "case":
        return [x for x in raw if (x.get("origin") or "").startswith("case ")]
    if key.startswith("fn "):
        return [x for x in raw if x.get("origin") == "handler " + key[3:]]
    sd, op = key[3:].split()
    return [x for x in raw if x.get("origin") == "sub-dispatch %s op %s" % (sd, op)]


PART_FN = re.compile(r"^(sub_[0-9A-F]{6,8})@(-?\d+)")
PART_SD = re.compile(r"^(sub_[0-9A-F]{6,8})@(-?\d+) \[sub-dispatch sub_[0-9A-F]{6,8} op (-?\d+):")
_SUBDISP_EVENTS = {}


def subdisp_events(addr, op):
    """read events of a `sub-dispatch sub_X op N` part (cached, not yet mapped): replay
    c2h_merge2's own resolution so that the reads come from the handler the opcode reaches"""
    k = (norm(addr), str(op))
    if k in _SUBDISP_EVENTS:
        return _SUBDISP_EVENTS[k]
    import c2h_merge2 as M
    # c2h_merge2 memoises extraction results (CALLEE / ARM / MAR / ENTRY); a cache hit would
    # return a layout without re-reading the payload, so the read events would be missing
    for cache in (M.CALLEE, M.ARM, M.MAR, M.ENTRY):
        cache.clear()
    M.VISIT.clear()
    c2h.READ_LOG = []
    try:
        sinfo = M.fn_info(norm(addr))
        sent = sinfo["table"].get(str(op)) or dict(kind="default", h="", cond=False, sub=False)
        M.build(norm(addr), sinfo, str(op), sent)
    except Exception:
        pass
    ev = _drop_bogus(c2h.READ_LOG[:])
    c2h.READ_LOG = None
    _SUBDISP_EVENTS[k] = ev
    return ev


PART_VT = re.compile(r"^sub_vt\[(\d+)\]@(-?\d+) \[this->vt\[\d+\] = (sub_[0-9A-F]{6,8})")


def part_functions(parts):
    """function addresses that read the payload for the parts of an entry"""
    out = []
    for p in parts or []:
        m = PART_FN.match(p)
        if m:
            out.append(norm(m.group(1)[4:]))
            continue
        m = PART_VT.match(p)
        if m:
            out.append(norm(m.group(3)[4:]))
    return out


# ----------------------------------------------------------------------------- hints
def hints_of(key, extra_lines=()):
    """text keys / UI names / command ids / format strings used by a function"""
    keys, uis, cmds, fmts = [], [], [], []
    for l in list(body(key)) + list(extra_lines):
        for s in literals(l):
            if KEY.fullmatch(s):
                keys.append(s)
            elif UI.match(s) and len(s) > 5:
                uis.append(s)
            elif "%" in s and len(s) > 2:
                fmts.append(s[:50])
        m = CMD.search(l)
        if m:
            nums = re.findall(r"(?<![A-Za-z_])(-?\d+|0x[0-9A-Fa-f]+)(?![A-Za-z_0-9])", m.group(2))
            cmds.append("%s(%s)" % (m.group(1)[:18], ",".join(nums[:3])))
        m = POST.search(l)
        if m:
            nums = re.findall(r"(?<![A-Za-z_])(-?\d+|0x[0-9A-Fa-f]+)(?![A-Za-z_0-9])", m.group(1))
            cmds.append("PostMessageA(%s)" % ",".join(nums[:3]))
    return keys, uis, cmds, fmts


def callee_hints(key, depth=0, seen=None):
    """hints of the member functions a handler calls (one level)"""
    seen = seen if seen is not None else set()
    keys, uis, cmds, fmts = [], [], [], []
    if depth >= 1 or key in seen:
        return keys, uis, cmds, fmts
    seen.add(key)
    for l in body(key):
        for m in CALL.finditer(l):
            callee = norm(m.group(1)[4:])
            if callee in seen or callee not in FN:
                continue
            args = call_args(l, m.end() - 1)
            if not args or not _FIRST_THIS.match(args[0]):
                continue
            seen.add(callee)
            k2, u2, c2, f2 = hints_of(callee)
            keys += k2; uis += u2; cmds += c2; fmts += f2
    return keys, uis, cmds, fmts


def top(c, n):
    return [x for x, _ in collections.Counter(c).most_common(n)]


# ----------------------------------------------------------------------------- main
def analyse_entry(e, idx_cache, vts):
    cls, slot, op = e["cls"], e["slot"], e["op"]
    de = DISP.get(cls) or {}
    dfn = de.get(slot + "_fn")
    fns = part_functions([p for p in (e.get("parts") or []) if not PART_SD.match(p)])
    if e.get("handler") and re.match(r"^sub_[0-9A-F]{6,8}$", e["handler"]):
        fns.append(norm(e["handler"][4:]))
    raw = []
    pv_of = {}
    for f in dict.fromkeys(fns):
        ev, r = fn_events(f)
        pv_of[f] = (r or {}).get("pv")
        for x in ev:
            x = dict(x)
            x["origin"] = "handler " + f
            raw.append(x)
    for p in e.get("parts") or []:
        m = PART_SD.match(p)
        if not m:
            continue
        sd, sdop = norm(m.group(1)[4:]), m.group(3)
        for x in subdisp_events(sd, sdop):
            x = dict(x)
            x["origin"] = "sub-dispatch %s op %s" % (sd, sdop)
            raw.append(x)
    m = re.match(r"^pre-dispatch sub_([0-9A-F]{6,8}) op (-?\d+)", e.get("how") or "")
    if m:
        pk = norm(m.group(1))
        ev, r = case_events(pk, m.group(2))
        pv_of[pk] = (r or {}).get("pv")
        for x in ev:
            x = dict(x)
            x["origin"] = "pre-dispatch " + pk
            raw.append(x)
    if dfn:
        ev, r = case_events(dfn, op)
        pv_of[norm(dfn)] = (r or {}).get("pv")
        for x in ev:
            x = dict(x)
            x["origin"] = "case " + norm(dfn)
            raw.append(x)
    for i, x in enumerate(raw):
        x["gidx"] = i
    eparts = [p for p in entry_parts(e) if p[1] == 0]         # a part with a base offset is left alone
    parts = eparts
    events = []
    all_vars = []
    if len(parts) >= 2:
        # the entry layout merges the parts by byte offset; where two parts disagree about the
        # bytes at an offset its sequence positions are no one's offsets.  Every part is mapped
        # against its own layout and its rows are tagged with the part name.
        done = set()
        for (name, _base, lay, key) in parts:
            mine = part_events(raw, key)
            if not mine:
                continue
            done.update(x["gidx"] for x in mine)
            for x in mine:
                x["pname"] = name
            vs = layout_maps(lay, mine)
            all_vars += vs
            events += layout_wire(mine, vs)
        rest = [x for x in raw if x["gidx"] not in done]
        if rest:
            vs = layout_maps(e["layout"], rest)
            all_vars += vs
            events += layout_wire(rest, vs)
    else:
        all_vars = layout_maps(e["layout"], raw)
        events = layout_wire(raw, all_vars)
    bound_keys, bound_labels, bound_groups = _bound_info(all_vars)
    esz_of = {f: _pv_elem(f, pv_of[f]) for f in pv_of if pv_of.get(f)}
    for x in events:
        x["lit"] = literal_offset(x.get("st") or "", pv_of.get(x.get("fn")), esz_of.get(x.get("fn")))
        x["lits"] = [] if pv_moves(x.get("fn"), pv_of.get(x.get("fn"))) else \
            literal_offsets(x.get("st") or "", pv_of.get(x.get("fn")), esz_of.get(x.get("fn")))
    groups = collections.OrderedDict()
    unmapped = []
    n_unmapped = 0
    lit_bad = []
    c2h_bad = []
    n_lit = 0
    for x in events:
        if x.get("lits") and not x.get("part"):
            n_lit += 1
            if isinstance(x.get("w"), int):
                if x["w"] not in x["lits"] and len(lit_bad) < 30:
                    lit_bad.append(dict(lit=x["lits"], off=x["w"], k=x.get("k"), el=x.get("el"),
                                        src=x.get("src"), fn=x.get("fn"), st=(x.get("st") or "")[:100]))
            elif len(lit_bad) < 30:
                lit_bad.append(dict(lit=x["lits"], off=None, k=x.get("k"), el=x.get("el"), src=x.get("src"),
                                    fn=x.get("fn"), st=(x.get("st") or "")[:100]))
            # c2h's own payload offset for the read against the statement's C semantics
            if isinstance(x.get("a"), int) and x["a"] not in x["lits"] and len(c2h_bad) < 30:
                c2h_bad.append(dict(lit=x["lits"], a=x["a"], k=x.get("k"), el=x.get("el"), src=x.get("src"),
                                    fn=x.get("fn"), st=(x.get("st") or "")[:100]))
        if not isinstance(x.get("w"), int):
            n_unmapped += 1
            if len(unmapped) < 40:
                unmapped.append(dict(a=x.get("cc", x.get("a")), k=x.get("k"), el=x.get("el"), src=x.get("src"),
                                     loop=x.get("loop"), fn=x.get("fn"), origin=x.get("origin"),
                                     st=(x.get("st") or "")[:120]))
            continue
        if x.get("skip") and (x.get("part") or x.get("align") or x.get("cat")):
            continue          # a second read of the same bytes through another type / pointer
        g = groups.setdefault((x["w"], x["el"] if isinstance(x["el"], int) else -1,
                               x.get("alt") or "", x.get("case") or "", x.get("pname") or "",
                               x.get("loop") or "",
                               tuple(tuple(t) for t in (x.get("dyn") or []))),
                              dict(off=x["w"], coff=x.get("coff", x.get("cc", x.get("a"))), dyn=x.get("dyn") or [], size=x["el"],
                                   type=x["k"], loop=x["loop"], stfns=[], stfns_part=[], origins=[], cases=[],
                                   alts=[], flags=[], parts=[]))
        lst = g["stfns_part"] if x.get("part") else g["stfns"]
        if (x["st"], x["fn"]) not in lst:
            lst.append((x["st"], x["fn"]))
        if x["origin"] not in g["origins"]:
            g["origins"].append(x["origin"])
        if x.get("case") and x["case"] not in g["cases"]:
            g["cases"].append(x["case"])
        if x.get("alt") and x["alt"] not in g["alts"]:
            g["alts"].append(x["alt"])
        if x.get("pname") and x["pname"] not in g["parts"]:
            g["parts"].append(x["pname"])
        for fl in ("str_on_bytes", "part", "align", "cat", "skip", "on_pad"):
            if x.get(fl) and fl not in g["flags"]:
                g["flags"].append(fl)
    for g in groups.values():
        if g["stfns"]:
            g["stfns"] = g["stfns"][:4]
            if "part" in g["flags"]:
                g["flags"].remove("part")
        else:
            g["stfns"] = g["stfns_part"][:4]
    if cls not in idx_cache:
        fns_c = class_functions(cls, vts)
        idx_cache[cls] = (member_index(cls, fns_c), fns_c)
    idx, cls_fns = idx_cache[cls]
    fields = []
    global _CURKEY
    for (off, _sz, _alt, _case, _part, _loop, _dyn), g in groups.items():
        ev_direct, ev_use, ev_callee, ev_ind = [], [], [], []
        dests = []
        infos = []
        store_this = []
        bufs = []
        dead_all = True
        bulk_all = True
        indirect = False
        for (st, fk) in g["stfns"][:4]:
            _CURKEY = fk
            if not BULK.match(st):
                bulk_all = False
            b = body(fk)
            try:
                li = b.index(st)
            except ValueError:
                li = 0
            loc = locals_of(fk)
            L, lidx = lbody(fk)
            lj = lidx.get(li, 0)
            dest = dest_of(st, fk, loc, li)
            if dest:
                dests.append(dest)
                if re.match(r"^(?:return\s+)?(?:[A-Za-z_]\w*\s*=\s*)?(?:memcpy|memmove|qmemcpy|strcpy|strncpy)\s*\(", st):
                    dead_all = False          # the copy into the destination is the use
            if dest is None:
                dead_all = False
                # the value is used right here: if / switch / loop bound / call argument
                pvars = payload_vars(fk, pv_of.get(fk) or pv_of.get(norm(dfn)) if dfn else None)
                ex = read_expr(st, pvars)
                if ex:
                    subj = re.escape(ex).replace(r"\ ", r"\s*")
                    for x in evidence_from(L[lj], subj):
                        if x not in ev_direct:
                            ev_direct.append(x)
                continue
            if dest[0] == "this":
                subj = this_subj(dest[1], this_elem(fk))
                for l in L[lj + 1:]:
                    for x in evidence_from(l, subj):
                        if x not in ev_direct:
                            ev_direct.append(x)
                infos.append((dest, None, L, st, subj, fk, None))
                dead_all = False
                continue
            if dest[0] in ("local", "array", "other"):
                base = dest[1]
                names = None
                ps = None
                subj_b = None
                buf = None
                mb = re.search(r"&\s*([A-Za-z_]\w*)\s*\[", dest[2]) or \
                    re.search(r"\b([A-Za-z_]\w*)\s*\[", dest[2])
                if mb and mb.group(1) in loc:
                    buf = mb.group(1)        # ... that is an element of a local buffer
                    bufs.append(buf)
                if not re.match(r"^[A-Za-z_]\w*$", base):
                    # the destination is a whole expression: watch exactly that expression
                    ps = re.escape(dest[2]).replace(r"\ ", r"\s*")
                elif dest[0] == "local":
                    names = alias_names(L, base, skip=st)
                else:
                    ps = precise_subj(dest[2], base, loop_index(fk))
                    nb = alias_names(L, base, skip=st)
                    if ps is None:
                        # a variable index / offset: the evidence of the base can belong to
                        # a sibling field
                        indirect = True
                        names = nb
                    else:
                        # exactly this element is watched; what the base name matches in
                        # other lines can be a sibling element's or the whole buffer's evidence
                        subj_b = r"\b(?:" + "|".join(re.escape(x) for x in sorted(nb, key=len, reverse=True)) + r")\b"
                subj = ps if ps else r"\b(?:" + "|".join(re.escape(x) for x in sorted(names, key=len, reverse=True)) + r")\b"
                for l in L[lj + 1:]:
                    for x in evidence_from(l, subj):
                        if x not in ev_direct:
                            ev_direct.append(x)
                    if subj_b:
                        for x in evidence_from(l, subj_b):
                            if x not in ev_ind:
                                ev_ind.append(x)
                    if dest[0] == "local":
                        mm = re.match(r"^(.+?)\s*=\s*" + _CAST + subj + r"\s*;$", l)
                        if mm and "this" in mm.group(1):
                            for bb in set(this_accesses(mm.group(1), this_elem(fk))):
                                if bb not in store_this:
                                    store_this.append(bb)
                if names is None:
                    used = sum(1 for l in L if not (st and st in l) and re.search(subj, l)
                               and not _is_decl(l, base))
                else:
                    used = count_uses(L, names, st)
                if subj_b:
                    used += sum(1 for l in L if not (st and st in l) and re.search(subj_b, l)
                                and not _is_decl(l, base))
                if buf:
                    # string functions, format strings and copies that take the whole buffer
                    for l in L:
                        if (st and st in l) or not re.search(r"\b" + re.escape(buf) + r"\b", l):
                            continue
                        if re.search(r'"[^"]*"|\b(?:sprintf|strcpy|strncpy|strlen|strcmp|strcat|memcpy|memmove|'
                                     r'qmemcpy|_snprintf|printf)\s*\(', l):
                            used += 1
                            for x in evidence_from(l, r"\b" + re.escape(buf) + r"\b"):
                                if x not in ev_direct:
                                    ev_direct.append(x)
                if used:
                    dead_all = False
                if ps is None:
                    uimap = ui_locals(L)
                    if uimap:
                        for l in L[lj + 1:]:
                            if not re.search(subj, l) or "(" not in l:
                                continue
                            for v, nm in uimap.items():
                                if re.search(r"\b" + re.escape(v) + r"\b", l) and ("ui " + nm) not in ev_direct:
                                    ev_direct.append("ui " + nm)
                infos.append((dest, names, L, st, subj, fk, subj_b))
                continue
            dead_all = False
        if not infos and not dests:
            dead_all = False
        for bb in store_this:
            # the local is stored into a member of the layer object: what does the class do with it?
            s2 = this_subj(bb, this_elem(fk))
            for (fk2, i2, l) in idx.get((cls, bb), [])[:60]:
                _CURKEY = fk2
                for y in evidence_from(l, s2):
                    if y not in ev_use:
                        ev_use.append(y)
        for (dest, names, L, st, subj, fk, subj_b) in infos[:2]:
            _CURKEY = fk
            if dest[0] == "this":
                for (fk2, i2, l) in idx.get((cls, dest[1]), [])[:60]:
                    _CURKEY = fk2
                    for x in evidence_from(l, subj):
                        if x not in ev_use:
                            ev_use.append(x)
            else:
                for l in L:
                    for x in evidence_from(l, subj):
                        if x not in ev_use:
                            ev_use.append(x)
                    if subj_b:
                        for x in evidence_from(l, subj_b):
                            if x not in ev_ind:
                                ev_ind.append(x)
        if any(sb for (_, _, _, _, _, _, sb) in infos) and not ev_direct and not ev_use:
            # nothing in the function names this element itself
            indirect = True
        for x in list(ev_direct) + list(ev_use):
            if x.startswith("call sub_"):
                parts = x.split()
                callee = norm(parts[1][4:])
                try:
                    ai = int(parts[2][3:])
                except ValueError:
                    continue
                for y in param_evidence(callee, ai)[:4]:
                    if y.startswith("loop bound"):
                        y = "callee " + y
                    if y not in ev_callee:
                        ev_callee.append(y)
        ev_all = ev_direct + [x for x in ev_ind if x not in ev_direct] + \
            [x for x in ev_use if x not in ev_direct and x not in ev_ind] + \
            [x for x in ev_callee if x not in ev_direct and x not in ev_use and x not in ev_ind]
        ev_all.sort(key=lambda x: -score([x]))
        # is the destination a character array / used as a string?
        dest_kind = "num"
        if dests:
            d0 = dests[0]
            if d0[0] in ("local", "array") and locals_of(fk).get(d0[1]) == 1:
                dest_kind = "char"
            if bufs and locals_of(fk).get(bufs[0]) == 1:
                dest_kind = "charbuf"
            if any(x.startswith("strfn ") for x in ev_all):
                dest_kind = "char"
        if dests and dests[0][0] == "this":
            dest_kind = "this"
        role, conf = classify(g["type"], g["size"], ev_all, dest_kind, ev_direct, dead_all, bulk_all)
        if indirect and conf == "high":
            conf = "med"
        dd = dests[0] if dests else None
        if role == "count":
            vname = dd[1] if dd and dd[0] == "local" else None
            if not ((vname and vname in bound_labels) or (off, g["type"]) in bound_keys):
                role = "count (loop bound, not a group bound)"
        fields.append(dict(off=off, coff=g["coff"], dyn=g["dyn"], size=g["size"], type=g["type"], loop=g["loop"],
                           dest=("this+%d" % dd[1]) if dd and dd[0] == "this" else
                                (("%s %s" % dd[:2]) if dd else None),
                           role=role, conf=conf, ev=ev_all[:6], st=g["stfns"][0][0][:150], n=len(g["stfns"]),
                           fn=g["stfns"][0][1], case=g["cases"][0] if g["cases"] else None,
                           alt=g["alts"][0] if g["alts"] else None, flags=g["flags"], indirect=indirect,
                           part=(g["parts"][0] if g.get("parts") else None)))
    # for every repeating group of the layout: the element the layout reader takes as its bound
    # (the last scalar in front of the group) and the field the handler really loops over
    bmap = []
    for gkey in sorted(bound_groups):
        rk = bound_groups[gkey]
        lab = gkey.rsplit("/", 1)[-1]
        parent = gkey.rsplit("/", 1)[0] if "/" in gkey else ""
        if any(f["role"].startswith("count") and
               (f["off"], f["type"], tuple(tuple(t) for t in (f.get("dyn") or [])), f.get("loop") or "") in rk
               for f in fields):
            continue                      # the reader's element is itself a count field
        own, own_len = None, -1
        for f in fields:
            if not f["role"].startswith("count") or (f.get("dest") or "") != "local " + lab:
                continue
            fl = re.sub(r"(?:#\d+|~\d+)$", "", f.get("loop") or "")
            if parent.startswith(fl) and len(fl) > own_len:   # the row sits at the group's level
                own, own_len = f, len(fl)
        bmap.append(dict(label=lab, path=gkey,
                         reader=[dict(off=w, type=k) for (w, k, _m, _p) in sorted(rk)],
                         handler=(dict(off=own["off"], type=own["type"], dest=own.get("dest"),
                                       loop=own.get("loop")) if own else None)))
    keys, uis, cmds, fmts = [], [], [], []
    for f in dict.fromkeys(fns + ([norm(dfn)] if dfn else [])):
        k1, u1, c1, f1 = hints_of(f)
        k2, u2, c2, f2 = callee_hints(f)
        keys += k1 + k2; uis += u1 + u2; cmds += c1 + c2; fmts += f1 + f2
    ev_raw = [[x.get("cc"), x.get("a"), x.get("k"), x.get("el"), x.get("src"), x.get("loop"), x.get("fn"),
               (x.get("origin") or "")[:24], x.get("w"), x.get("case") or "", x.get("lit"),
               "".join(_EV_FLAG[f] for f in ("part", "align", "cat", "str_on_bytes", "skip", "on_pad") if x.get(f)),
               (x.get("st") or "")[:100], x.get("src_idx"), x.get("ok"), x.get("oel"), x.get("lits") or [],
               x.get("pname")]
              for x in events]
    return dict(cls=cls, slot=slot, op=op, layout=e["layout"], how=e.get("how", ""), conf=e.get("conf"),
                fns=list(dict.fromkeys(fns + ([norm(dfn)] if dfn else []))), fields=fields, unmapped=unmapped,
                n_unmapped=n_unmapped, ev_raw=ev_raw, lit_bad=lit_bad, n_lit=n_lit, c2h_bad=c2h_bad,
                keys=top(keys, 10), ui=top(uis, 10), cmds=top(cmds, 6), fmts=top(fmts, 6),
                parts=([dict(name=name, layout=lay) for (name, _b, lay, _k) in eparts] if len(eparts) >= 2 else []),
                bounds=bmap)


def this_subj(b, es):
    """regex matching the ways `this` member byte offset b is written in code"""
    alts = []
    if b % es == 0:
        n = b // es
        alts.append(r"(?<![*)])\bthis\s*\+\s*%d\b" % n)
        alts.append(r"(?<![*)])\bthis\s*\[\s*%d\s*\]" % n)
    for t, sz in (("_DWORD", 4), ("int", 4), ("_BYTE", 1), ("char", 1), ("_WORD", 2), ("float", 4), ("__int16", 2)):
        if b % sz == 0:
            # a single `*` in front is the read of the member; `**` is not.  Hex-Rays writes a
            # member read as `*(T *)(this + N)` or as `*((T *)this + N)`.
            alts.append(r"(?<!\*)\*?\s*\(\s*(?:unsigned\s+)?%s\s*\*\s*\)\s*this\s*\+\s*%d\b" % (t, b // sz))
            alts.append(r"(?<!\*)\*?\s*\(\s*\(\s*(?:unsigned\s+)?%s\s*\*\s*\)\s*this\s*\+\s*%d\s*\)" % (t, b // sz))
            alts.append(r"(?<!\*)\*?\s*\(\s*(?:unsigned\s+)?%s\s*\*\s*\)\s*\(\s*this\s*\+\s*%d\s*\)" % (t, b))
    alts.append(r"(?<![*)])\bthis\s*\+\s*%d\b" % b)
    return r"(?:%s)" % "|".join(dict.fromkeys(alts))


FWD = re.compile(r"\[forward -> (\S+) (s4\d) op (-?\d+)\b")


def follow_forwards(out):
    """a handler that only forwards the payload to another (class, slot, opcode) has that
    target's fields; a field is kept when this entry's layout has the same element"""
    by_key = {(r["cls"], r["slot"], r["op"]): r for r in out}
    ops = {(e["cls"], e["slot"], e["op"]): e for e in OPS}
    added = 0
    for _ in range(4):
        changed = False
        for r in out:
            if r.get("fwd"):
                continue
            e = ops[(r["cls"], r["slot"], r["op"])]
            for p in e.get("parts") or []:
                m = FWD.search(p)
                if not m:
                    continue
                t = by_key.get((m.group(1), m.group(2), m.group(3)))
                if not t or not t["fields"]:
                    continue
                evs = [dict(cc=x[0], a=x[1], k=x[2], el=x[3], src=x[4]) for x in (r.get("ev_raw") or [])]
                # forwarded rows are matched against every part layout of the entry
                maps = [V for p in (r.get("parts") or []) for V in layout_maps(p["layout"], evs)] \
                    or layout_maps(r["layout"], evs)
                have = {(f["off"], f["type"], str(f["size"])) for f in r["fields"]}
                n0 = len(r["fields"])
                for f in t["fields"]:
                    key = (f["off"], f["type"], str(f["size"]))
                    if key in have:
                        continue
                    hit = None
                    for V in maps:
                        for (case, omap, strs) in V["arms"]:
                            for cc, cands in omap.items():
                                for c in cands:
                                    if c[0] == f["off"] and c[2] == f["type"] and str(c[3]) == str(f["size"]):
                                        hit = (V["alt"], case, c, cc)
                                        break
                                if hit:
                                    break
                            if hit:
                                break
                        if hit:
                            break
                    if hit is None:
                        continue
                    alt, case, c, cc = hit
                    g = dict(f)
                    g.update(coff=cc, dyn=list(c[1]), loop=c[4], alt=alt, case=case,
                             via="%s %s %s" % (m.group(1)[17:], m.group(2), m.group(3)))
                    r["fields"].append(g)
                    have.add(key)
                r["fwd"] = "%s %s %s" % (m.group(1), m.group(2), m.group(3))
                r["fns"] = list(dict.fromkeys(r["fns"] + t["fns"]))
                for k, lim in (("keys", 10), ("ui", 10), ("cmds", 6), ("fmts", 6)):
                    r[k] = top(r[k] + t[k], lim)
                added += len(r["fields"]) - n0
                changed = True
        if not changed:
            break
    for r in out:
        r["fields"].sort(key=lambda f: (f["off"], f.get("alt") or "", f.get("case") or "", f["type"]))
    return added


def _off_txt(fl):
    s = str(fl["off"])
    for mono in fl.get("dyn") or []:
        s += "+" + "*".join(str(x) for x in mono)
    if fl.get("alt"):
        s += "@" + fl["alt"].replace(" ", "")
    if fl.get("case"):
        s += " " + fl["case"]
    return s


def main():
    import c2h_merge2 as M
    vts = M._load_vtables()
    idx_cache = {}
    out = []
    only = sys.argv[1:]
    for e in OPS:
        if not e["layout"].strip():
            continue
        if only and not any(o in e["cls"] or o == e["op"] for o in only):
            continue
        try:
            out.append(analyse_entry(e, idx_cache, vts))
        except Exception as ex:
            out.append(dict(cls=e["cls"], slot=e["slot"], op=e["op"], layout=e["layout"], how=e.get("how", ""),
                            fns=[], fields=[], unmapped=[], keys=[], ui=[], cmds=[], fmts=[],
                            error=repr(ex)[:160]))
    if not only:
        follow_forwards(out)
    json.dump(out, open(R + "c2h_field_sem.json", "w"), indent=1, ensure_ascii=False)
    with open(R + "c2h_field_sem.txt", "w", encoding="utf-8") as f:
        for r in out:
            f.write("%-40s %s op=%-7s %s%s\n" % (r["cls"], r["slot"], r["op"], r["layout"][:200],
                                                 ("   [forward -> %s]" % r["fwd"]) if r.get("fwd") else ""))
            if r.get("keys") or r.get("ui") or r.get("cmds"):
                f.write("      hints: keys=%s ui=%s cmds=%s\n" % (",".join(r.get("keys", [])[:6]), ",".join(r.get("ui", [])[:6]), ",".join(r.get("cmds", [])[:4])))
            for fl in r["fields"]:
                f.write(("      +%-5s %-10s %-26s %-12s %-6s %s%s%s%s%s%s" % (
                    _off_txt(fl), (("%s[%s]" % (fl["type"], fl["size"])) if fl["type"] in ("bytes", "vbytes", "str") else fl["type"]),
                    fl["role"][:26], fl["dest"] or "-", fl["conf"], ("[%s] " % fl["loop"]) if fl["loop"] else "",
                    "~" if fl.get("indirect") else "",
                    ((" " + ",".join(fl["flags"])) if fl.get("flags") else ""),
                    (" via " + fl["via"]) if fl.get("via") else "",
                    (" [part %s]" % fl["part"]) if fl.get("part") else "",
                    ("; ".join(fl["ev"][:4]))[:150])).rstrip() + "\n")
            for b in r.get("bounds") or []:
                f.write("      bound x%s: reader %s | handler %s\n" % (
                    b["label"], ", ".join("+%d %s" % (x["off"], x["type"]) for x in b["reader"]),
                    ("+%d %s (%s)" % (b["handler"]["off"], b["handler"]["type"], b["handler"]["dest"]))
                    if b["handler"] else "not identified"))
            for u in r.get("unmapped") or []:
                f.write("      ?     a=%-5s %-10s %-6s %-22s %s\n" % (
                    u["a"], ("%s[%s]" % (u["k"], u["el"])) if u["k"] in ("bytes", "str") else u["k"], u["src"],
                    (u["origin"] or "")[:22], (u["st"] or "")[:90]))
    print("entries", len(out), "fields", sum(len(r["fields"]) for r in out),
          "errors", sum(1 for r in out if r.get("error")))
    rc = collections.Counter(fl["role"].split(" (")[0] for r in out for fl in r["fields"])
    print("roles:", dict(rc.most_common(30)))
    print("conf:", dict(collections.Counter(fl["conf"] for r in out for fl in r["fields"])))
    print("unmapped events", sum(r.get("n_unmapped", 0) for r in out),
          "| indirect fields", sum(1 for r in out for fl in r["fields"] if fl.get("indirect")),
          "| forward fields", sum(1 for r in out for fl in r["fields"] if fl.get("via")),
          "| entries without fields", sum(1 for r in out if not r["fields"]),
          "| bound mismatches", sum(len(r.get("bounds") or []) for r in out),
          "in", sum(1 for r in out if r.get("bounds")), "entries")


if __name__ == "__main__":
    main()
