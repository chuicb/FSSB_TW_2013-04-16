#!/usr/bin/env python3
"""Extract the payload layout of ONE case of a slot-40/43 dispatcher function.

Handles:
  * single switch on the opcode parameter
  * several switches in if/else
  * if (opcode == N) / if (opcode != N) chains (with or without a switch)
  * the shared slot-40 helper sub_600990 (global internal opcodes)
  * two-level dispatch (sub-opcode read from the payload, inner switch)
  * functions without any switch
"""
import pickle, re, sys
import os
import c2h

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
funcs = pickle.load(open(ROOT + "/.rev/idx.pkl", "rb"))
fnmap = {a.lstrip("0").rjust(8, "0").upper(): (s, e, n) for a, s, e, n in funcs}
lines = open(ROOT + "/FreeStyleU_DEVM.exe.c", encoding="utf-8", errors="replace").readlines()

DECL = re.compile(r"^\s*(?:const\s+)?([A-Za-z_0-9 ]+?)\s*\*?\s*(\w+)\s*(\[[^\]]*\])?\s*;\s*//")
_TYPE = (r"(?:(?:unsigned|signed|const|struct|class)\s+)*"
         r"(?:(?:__)?int(?:8|16|32|64)?|char|short|long|bool|float|double|void|_BOOL\d?|_BYTE|_WORD|_DWORD|_QWORD|_OWORD"
         r"|size_t|intptr_t|[A-Za-z_]\w*::\w+)")
CAST_RE = re.compile(r"\(\s*" + _TYPE + r"\s*\*+\s*\)|\(\s*" + _TYPE + r"\s*\)")
HELPER = "600990"          # shared slot-40 helper: (this, opcode, buf, len)


def _num(s):
    return int(s.rstrip("uU"), 0)


def full_sig(addr):
    """signature line, rejoined when Hex-Rays wrapped it over several lines"""
    key = addr.upper().lstrip("0").rjust(8, "0")
    s, e, sig = fnmap[key]
    return c2h.full_sig(key, s, e, sig)


def _sig_end(body):
    """index of the last signature line (skips the //----- header and PyClassInformer comments)"""
    i = 1
    while i < len(body) and body[i].strip().startswith("//"):
        i += 1
    while i < len(body) and not body[i].rstrip().endswith(")"):
        i += 1
    return i


def _clean(l):
    """line without string literals / comments (for brace counting)"""
    l = re.sub(r"//.*$", "", l)
    return re.sub(r'"(?:[^"\\]|\\.)*"', '""', l)


_CTRL = re.compile(r"^(else\s+)?(if|for|while|switch|do)\b")
_EXIT = re.compile(r"^(?:return|goto|break)\b")
_LABEL = re.compile(r"^LABEL_\d+:$")


def _hdr_end(lines, i, end):
    """index of the line that ends a control header (balanced parentheses)"""
    p = 0
    j = i
    while j < end:
        c = _clean(lines[j]).strip()
        p += c.count("(") - c.count(")")
        if p <= 0 and (c.endswith(")") or c.endswith("{") or c.endswith(";")):
            return j
        j += 1
    return end - 1


def _stmt_end(lines, i, end):
    """index of the last line of the simple statement that starts at i"""
    p = 0
    j = i
    while j < end:
        c = _clean(lines[j]).strip()
        p += c.count("(") - c.count(")")
        if p <= 0 and c.endswith(";"):
            return j
        j += 1
    return end - 1


def _block_end(lines, i, end):
    """index of the line holding the '}' that closes the brace opened at line i"""
    d = 0
    j = i
    while j < end:
        c = _clean(lines[j])
        d += c.count("{") - c.count("}")
        if d <= 0 and "}" in c and j >= i:
            return j
        j += 1
    return end - 1


def _flow(lines, i=0, end=None):
    """-> (exits_at_end, cut) for the statement list lines[i:end].
    exits_at_end: control never falls out of the block at its end (the last construct is an
    unconditional return / goto / break, or an if / else chain whose final else leaves).
    cut: index just after the first TOP-LEVEL construct of this list that always leaves it
    (the lines after it are dead) or None.  Nested blocks are only asked for
    exits_at_end, so a `break` / `return` inside an if or a switch never cuts the
    enclosing list."""
    end = len(lines) if end is None else end
    last = False
    chain = False
    cut = None
    j = i
    while j < end:
        st = lines[j].strip()
        if not st or st.startswith("//"):
            j += 1
            continue
        if st.startswith("}"):
            break
        m = _CTRL.match(st)
        if m:
            kw = m.group(2)
            is_if = kw == "if"
            h = _hdr_end(lines, j, end)
            nxt = h + 1
            while nxt < end and not lines[nxt].strip():
                nxt += 1
            braced = lines[h].rstrip().endswith("{") or (nxt < end and lines[nxt].strip().startswith("{"))
            if braced:
                b0 = h if lines[h].rstrip().endswith("{") else nxt
                b1 = _block_end(lines, b0, end)
                if is_if:
                    last = _flow(lines, b0 + 1, b1)[0]
                    chain = True
                else:                       # for / while / switch / do: may not run at all
                    last = False
                    chain = False
                j = b1 + 1
                continue
            s1 = _stmt_end(lines, nxt, end) if nxt < end else end - 1
            last = False
            chain = is_if
            j = s1 + 1
            continue
        if st == "else" or st.startswith("else "):
            if st == "else":
                nxt = j + 1
                while nxt < end and not lines[nxt].strip():
                    nxt += 1
            else:
                nxt = j
            if nxt < end and lines[nxt].strip().startswith("{"):
                b1 = _block_end(lines, nxt, end)
                last = _flow(lines, nxt + 1, b1)[0]
                j = b1 + 1
            else:
                s1 = _stmt_end(lines, nxt, end)
                last = bool(_EXIT.match(lines[nxt].strip()))
                j = s1 + 1
            chain = False
            if last and cut is None:
                cut = j
            continue
        if st.startswith("{"):
            b1 = _block_end(lines, j, end)
            last = _flow(lines, j + 1, b1)[0]
            chain = False
            j = b1 + 1
            if last and cut is None:
                cut = j
            continue
        if _LABEL.match(st):
            j += 1
            continue
        s1 = _stmt_end(lines, j, end)
        ex = bool(_EXIT.match(st))
        if ex and cut is None:
            cut = s1 + 1
        last = ex
        chain = False
        j = s1 + 1
    return (last and not chain), cut


def _trim_block(blk):
    """-> (lines without the dead code that follows an unconditional exit, exits_at_end)"""
    ex, cut = _flow(blk)
    if cut is not None and cut < len(blk):
        if not any(_LABEL.match(l.strip()) for l in blk[cut:]):
            return blk[:cut], True
    return blk, ex


def _parse_switch(body, start):
    """-> ({case: [lines]}, end_index); consecutive case labels share their block.
    A block ends at `break`, at the closing brace, or where control cannot fall through
    into the next label (the old code only looked for a top-level `return`, so a block
    that ends with `if (..) {..} else {.. return;}` leaked the next case into it, and a
    braceless `if (..) return x;` cut the implicit else off)."""
    out = {}
    pending, blk = [], []

    def flush():
        if pending:
            lines, _ = _trim_block(blk)
            for c in pending:
                out.setdefault(c, []).extend(lines)
        pending.clear()
        blk.clear()

    i = start + 1
    if not body[start].rstrip().endswith("{"):
        while i < len(body) and body[i].strip() == "":
            i += 1
        if i < len(body) and body[i].strip() == "{":
            i += 1
    depth = 0
    while i < len(body):
        st = body[i].strip()
        if depth == 0:
            m = re.match(r"^case\s+(-?0x[0-9A-Fa-f]+u?|-?\d+)\s*\.\.\s*(-?0x[0-9A-Fa-f]+u?|-?\d+):", st)
            if m:
                if blk and pending and _flow(blk)[0]:
                    flush()
                for x in range(_num(m.group(1)), _num(m.group(2)) + 1):
                    pending.append(str(x))
                i += 1; continue
            m = re.match(r"^case\s+(-?0x[0-9A-Fa-f]+u?|-?\d+):", st)
            if m:
                if blk and pending and _flow(blk)[0]:
                    flush()
                pending.append(str(_num(m.group(1))))
                i += 1; continue
            if st.startswith("default:"):
                if blk and pending and _flow(blk)[0]:
                    flush()
                pending.append("default")
                i += 1; continue
            if st == "break;":
                flush()
                i += 1; continue
            if st == "}":
                flush()
                return out, i
        cl = _clean(body[i])
        depth += cl.count("{") - cl.count("}")
        if pending:
            blk.append(body[i])
        i += 1
    flush()
    return out, i


def _block_after(body, i):
    """inner lines of the statement that starts at/after line i
    -> (lines, start_index, end_index)"""
    j = i
    if "{" not in _clean(body[i]):
        j = i + 1
        while j < len(body) and body[j].strip() == "":
            j += 1
    if j < len(body) and "{" not in _clean(body[j]):
        # single statement without braces (possibly wrapped over several lines)
        k = j
        depth = 0
        while k < len(body):
            c = _clean(body[k])
            depth += c.count("(") - c.count(")")
            if c.rstrip().endswith(";") and depth <= 0:
                break
            k += 1
        return body[j:k + 1], j, k
    while j < len(body) and "{" not in _clean(body[j]):
        j += 1
        if j - i > 2:
            return [], i, i
    start = j
    depth = 0
    while j < len(body):
        c = _clean(body[j])
        depth += c.count("{") - c.count("}")
        if depth <= 0 and j >= start:
            break
        j += 1
    return body[start + 1:j], start, j


def _rest_of_block(body, start):
    """lines after index `start` up to the end of the enclosing block"""
    out = []
    depth = 0
    for i in range(start, len(body)):
        c = _clean(body[i]).strip()
        if not c:
            continue
        if depth == 0 and (c.startswith("}") or re.match(r"^(?:case\s+.*|default)\s*:", c)):
            break
        out.append(body[i])
        depth += c.count("{") - c.count("}")
        if depth < 0:
            break
    return out


def _has_op_dispatch(lines, opcode_var):
    """True when the lines branch on the opcode variable (switch / if on it)"""
    V = r"\b" + re.escape(opcode_var) + r"\b"
    for l in lines:
        st = l.strip()
        if re.match(r"^(?:else\s+)?if\s*\(", st) and re.search(V, st):
            return True
        if re.match(r"^switch\s*\(", st) and re.search(V, st):
            return True
    return False


LAST_IF_STATE = {}          # opcode -> the state part of `if (opcode == N && <state>)`


def if_blocks(body, opcode_var):
    """if (opcode == N) / if (opcode != N) chains
    -> {N: (lines, if_line_index[, state condition])}; a final plain else is stored as
    "default".  `opcode == N && <state>` is an N block that only runs in a client state."""
    out = {}
    V = re.escape(opcode_var)
    cast = CAST_RE
    for i, l in enumerate(body):
        st = l.strip()
        m0 = re.match(r"^(?:else\s+)?if\s*\((.*)\)\s*\{?\s*$", st)
        if not m0:
            continue
        cond = cast.sub("", m0.group(1)).strip()
        state = None
        m = re.match(r"^" + V + r"\s*(==|!=)\s*(-?0x[0-9A-Fa-f]+u?|-?\d+)$", cond)
        if not m:
            m = re.match(r"^" + V + r"\s*==\s*(-?0x[0-9A-Fa-f]+u?|-?\d+)\s*&&\s*(\S.*)$", cond)
            if m:
                op, val, state = "==", str(_num(m.group(1))), m.group(2).strip()
        if m and state is None:
            op, val = m.group(1), str(_num(m.group(2)))
        elif m and state is not None:
            pass
        else:
            m = re.match(r"^(-?0x[0-9A-Fa-f]+u?|-?\d+)\s*(==|!=)\s*" + V + r"$", cond)
            if not m:
                # `if (opcode != nullptr) {...} else {...}`: the else branch is opcode 0
                m = re.match(r"^" + V + r"\s*(==|!=)\s*(?:nullptr|NULL|0)\s*$", cond)
                if not m:
                    continue
                op, val = m.group(1), "0"
        then, s1, e1 = _block_after(body, i)
        els = None
        k = e1 + 1
        while k < len(body) and body[k].strip() == "":
            k += 1
        if k < len(body):
            st2 = body[k].strip()
            if st2 == "else" or st2 == "} else {":
                if st2 == "} else {":
                    els, _, _ = _block_after(body, k)
                elif k + 1 < len(body) and not body[k + 1].strip().startswith("if"):
                    els, _, _ = _block_after(body, k)
        if op == "==":
            out.setdefault(val, (then, i, state) if state else (then, i))
            if els is not None:
                out.setdefault("default", (els, i))
        else:
            if els is not None:
                out.setdefault(val, (els, i))
            else:
                # `if (opcode != N) ...;` without else: the rest of the block handles N,
                # unless it dispatches on the opcode again
                reg = _rest_of_block(body, e1 + 1)
                out.setdefault(val, (reg, i) if reg and not _has_op_dispatch(reg, opcode_var) else None)
    return out


def payload_vars(body, pv):
    """variables that are assigned from the payload pointer (transitively)"""
    out = {pv}
    for _ in range(4):
        new = set()
        for l in body:
            m = re.match(r"^\s*([A-Za-z_]\w*)\s*=\s*(.+);\s*$", l)
            if not m or m.group(1) in out:
                continue
            rhs = m.group(2)
            for v in out:
                V = re.escape(v)
                if (re.search(r"\*\s*\(?\s*[A-Za-z_0-9 ]+?\s*\*\s*\)?\s*" + V + r"\b", rhs)
                        or re.search(r"(?<![\w&])\*" + V + r"\b", rhs)
                        or re.search(r"(?<![\w&])" + V + r"\s*\[\s*\d+\s*\]", rhs)
                        or re.search(r"(?<![\w&])" + V + r"\s*\+\s*\d+", rhs)):
                    new.add(m.group(1))
                    break
        if not new:
            break
        out |= new
    return out


_COND_START = re.compile(r"^(?:else\s+)?(?:if|while|for|switch)\s*\(")


def join_conds(body):
    """Hex-Rays wraps long conditions over several lines.  Join them into the first line and
    blank the continuation lines, so every line based matcher sees the whole condition
    (line numbers do not change)."""
    out = list(body)
    i = 0
    while i < len(out):
        st = out[i].strip()
        if _COND_START.match(st) and not re.search(r"\)\s*\{?\s*$", st):
            depth = st.count("(") - st.count(")")
            j = i + 1
            parts = [st]
            while j < len(out) and depth > 0:
                s2 = out[j].strip()
                if s2:
                    parts.append(s2)
                    depth += s2.count("(") - s2.count(")")
                    out[j] = ""
                j += 1
            out[i] = " " * (len(out[i]) - len(out[i].lstrip())) + " ".join(parts)
            i = j
            continue
        i += 1
    return out


def case_blocks(addr, opcode_var="a2", pv="a3", payload_alias=False):
    """-> (body, sig, decls, {opcode: (lines, switch_start)} | None, switch_ranges)"""
    key = addr.upper().lstrip("0").rjust(8, "0")
    s, e, sig = fnmap[key]
    body = join_conds([l.rstrip("\n") for l in lines[s - 1:e]])
    decls = [l for l in body if DECL.match(l)]
    aliases = {opcode_var}
    for l in body:
        st = l.strip()
        m = re.match(r"^(\w+)\s*=\s*" + re.escape(opcode_var) + r"\s*;$", st)
        if m:
            aliases.add(m.group(1))
        m = re.match(r"^(\w+)\s*=\s*\*\s*(?:\(\s*(?:_DWORD|int|unsigned int)\s*\*\s*\))?\s*" + re.escape(pv) + r"\s*;$", st)
        if m and payload_alias:
            aliases.add(m.group(1))
    out = {}
    ranges = []
    for i, l in enumerate(body):
        m = re.match(r"^\s*switch\s*\(\s*(\w+)\s*\)", l)
        if not m:
            continue
        blocks, end = _parse_switch(body, i)
        ranges.append((i, end))
        if m.group(1) in aliases:
            for k, v in blocks.items():
                out.setdefault(k, (v, i))
    return body, sig, decls, (out if out else None), ranges


def detect_params(addr):
    """-> (opcode_var, payload_var) for a slot-40/43 dispatcher."""
    key = addr.upper().lstrip("0").rjust(8, "0")
    s, e, sig = fnmap[key]
    body = [l.rstrip("\n") for l in lines[s - 1:e]]
    sig = full_sig(addr)
    m = re.search(r"\((.*)\)\s*$", sig)
    params = []
    if m:
        for p in m.group(1).split(","):
            mm = re.match(r"(.+?)\s*(\w+)$", p.strip())
            if mm:
                params.append(mm.group(2))
    params = [p for p in params if p != "this"]
    if len(params) < 3:
        return "a2", "a3"
    score = {}
    for p in params[1:]:
        P = re.escape(p)
        rx = re.compile(r"\*\s*\(\s*\(?\s*[A-Za-z_0-9 ]+?\s*\*\s*\)?\s*" + P + r"\b|\b" + P + r"\s*\[\s*\d+\s*\]|(?<![&\w])\*" + P + r"\b"
                         r"|memcpy\(\s*[^,]+,\s*(?:\([^)]*\)\s*)?&?" + P + r"\b")
        score[p] = sum(len(rx.findall(l)) for l in body)
    cand = params[1:]
    pv = max(cand, key=lambda p: score.get(p, 0))
    if score.get(pv, 0) == 0:
        pv = cand[0]
    swvars = []
    for l in body:
        mm = re.match(r"^\s*switch\s*\(\s*(\w+)\s*\)", l)
        if mm:
            swvars.append(mm.group(1))
    ov = None
    for v in swvars:
        if v in params and v != pv:
            ov = v
            break
    if ov is None:
        ov = params[0] if params[0] != pv else "a2"
    return ov, pv


def _synth(decls, pre, blk):
    return ["{"] + decls + ["  " + l for l in pre] + ["  " + l for l in blk] + ["}"]


def _direct_read(lines_, var, pvv):
    for hl in lines_:
        mm = re.match(r"^\s*" + re.escape(var) + r"\s*=\s*(.+);\s*$", hl)
        if not mm:
            continue
        rhs = mm.group(1)
        for v in pvv:
            V = re.escape(v)
            if (re.search(r"\*\s*\(?\s*[A-Za-z_0-9 ]+?\s*\*\s*\)?\s*" + V + r"\b", rhs)
                    or re.search(r"(?<![\w&])\*" + V + r"\b", rhs)
                    or re.search(r"(?<![\w&])" + V + r"\s*\[\s*\d+\s*\]", rhs)):
                return True
    return False


def _split_subs(pre, blk, pv):
    """payload-derived switch inside blk -> (head_lines, {op: lines}, var) or None"""
    for i, l in enumerate(blk):
        m = re.match(r"^\s*switch\s*\(\s*(\w+)\s*\)", l)
        if not m:
            continue
        var = m.group(1)
        head = blk[:i]
        if not _direct_read(pre + head, var, payload_vars(pre + head, pv)):
            continue
        blocks, end = _parse_switch(blk, i)
        if len(blocks) > 1:
            return head, blocks, var
    return None


def _run(addr, sig, decls, pre, blk, pv):
    r = c2h.extract(addr, body=_synth(decls, pre, blk), pv=pv, sig=sig)
    if r is None:
        return None
    sp = _split_subs(pre, blk, pv)
    if sp:
        head, inner, var = sp
        rh = c2h.extract(addr, body=_synth(decls, pre, head), pv=pv, sig=sig)
        h = c2h.render(rh["seq"])
        subs = {}
        for op, ls in inner.items():
            rr = c2h.extract(addr, body=_synth(decls, pre, head + ls), pv=pv, sig=sig)
            if rr is None:
                continue
            s = c2h.render(rr["seq"])
            if h and s.startswith(h):
                s = s[len(h):].strip()
            subs[op] = s
        if any(subs.values()):
            r["subs"] = subs
            r["subvar"] = var
            r["head"] = h
    return r


def layout_str(r):
    if not r:
        return ""
    if r.get("subs"):
        head = r.get("head") or c2h.render(r["seq"])
        def key(k):
            return (k == "default", int(k) if k.lstrip("-").isdigit() else 0)
        parts = ["%s: %s" % (k, v) for k, v in sorted(r["subs"].items(), key=lambda kv: key(kv[0]))]
        return "%s subop { %s }" % (head, "; ".join(parts))
    return c2h.render(r["seq"])


_helper_cases = None


def _helper_layout(opcode):
    global _helper_cases
    if _helper_cases is None:
        _, _, _, blocks, _ = case_blocks(HELPER, "a2", "a3")
        _helper_cases = set(blocks or ())
    if str(opcode) not in _helper_cases:
        return None
    r = extract_case(HELPER, opcode, "a3", "a2")
    if r:
        r = dict(r)
        r["via"] = "sub_" + HELPER
    return r


SWITCH_RE = re.compile(r"^\s*switch\s*\(\s*(.+?)\s*\)\s*\{?\s*$")
_TOK = re.compile(r"\s*(?:(0x[0-9A-Fa-f]+[uU]?|\d+[uU]?)|([A-Za-z_]\w*)|(==|!=|<=|>=|&&|\|\||[<>!()]))")
_CMP = ("==", "!=", "<", ">", "<=", ">=")


def _op_aliases(body, opcode_var):
    """opcode variable aliases -> offset  (v = opcode - N  =>  N)"""
    out = {opcode_var: 0}
    for _ in range(3):
        for l in body:
            st = l.strip()
            m = re.match(r"^(\w+)\s*=\s*(\w+)\s*([+-])\s*(0x[0-9A-Fa-f]+u?|\d+)\s*;$", st)
            if m and m.group(2) in out and m.group(1) not in out:
                n = _num(m.group(4))
                out[m.group(1)] = out[m.group(2)] + (n if m.group(3) == "-" else -n)
            m = re.match(r"^(\w+)\s*=\s*(\w+)\s*;$", st)
            if m and m.group(2) in out and m.group(1) not in out:
                out[m.group(1)] = out[m.group(2)]
    return out


def _sw_offset(expr, env):
    """offset of a switch expression that is derived from the opcode, else None"""
    expr = (expr or "").strip()
    if expr in env:
        return env[expr]
    m = re.match(r"^(\w+)\s*-\s*(0x[0-9A-Fa-f]+u?|\d+)$", expr)
    if m and m.group(1) in env:
        return env[m.group(1)] + _num(m.group(2))
    return None


def guard_map(body):
    """G[i] = guards enclosing line i: ('if', cond) / ('else', cond) / ('case', expr, lo, hi)

    An else / else-if branch carries the negation of every condition before it in its chain:
    `if (A) {} else if (B) {} else {}` -> the last branch is guarded by ('else', A), ('else', B).
    A standalone `else` followed by `{` owns that brace (like an if), so its frame is closed by
    the matching `}` and never leaks into the code behind it."""
    G = [[] for _ in body]
    stack = []
    last_if = None
    last_chain = []            # the conditions negated to reach the frame that was closed last
    XFER = re.compile(r"^(?:return|goto|break|continue)\b")

    def drop_neg(cond):
        """an `else` follows a single-statement if: the attached negated guard is redundant"""
        if stack:
            negs = stack[-1].get("neg")
            if negs and cond in negs:
                negs.remove(cond)
                stack[-1]["guards"] = [g for g in stack[-1]["guards"] if g != ("else", cond)]

    def closed(f):
        """a frame was closed: remember its chain (an `else` may follow it)"""
        nonlocal last_if, last_chain
        if f["kind"] == "if":
            last_if = f["cond"]
            last_chain = list(f.get("chain") or []) + [f["cond"]]
        elif f["kind"] == "else":
            last_chain = list(f.get("chain") or [])

    for i, l in enumerate(body):
        st = l.strip()
        if not st or st.startswith("//"):
            continue
        c = _clean(l).strip()
        while c.startswith("}"):
            c = c[1:].strip()
            if stack:
                f = stack.pop()
                closed(f)
                if f["kind"] == "case" and stack and stack[-1]["kind"] == "switch":
                    stack.pop()
            if c.startswith("else"):
                rest = c[4:].strip()
                drop_neg(last_if)
                negs = [("else", x) for x in last_chain]
                m = re.match(r"^if\s*\((.*)\)\s*\{?\s*$", rest)
                if m:
                    stack.append(dict(kind="if", cond=m.group(1),
                                      guards=negs + [("if", m.group(1))],
                                      chain=list(last_chain),
                                      single=not rest.endswith("{"), expect=not rest.endswith("{")))
                else:
                    stack.append(dict(kind="else", cond=last_if, guards=negs,
                                      chain=list(last_chain), single=False, expect=False))
                c = ""
            elif c.startswith("while") or c.startswith("for"):
                c = ""
        G[i] = [g for f in stack for g in f["guards"]]
        if not c:
            continue
        if c == "{":
            if stack and stack[-1]["expect"]:
                stack[-1]["expect"] = False
                stack[-1]["single"] = False
            elif stack and stack[-1]["kind"] == "switch":
                pass          # the body brace of a switch: the switch frame stands for it
            else:
                stack.append(dict(kind="block", guards=[], single=False, expect=False))
            continue
        if c == "}":
            continue
        m = re.match(r"^if\s*\((.*)\)\s*(?:return|goto\s+\w+|break|continue)\s*;\s*$", c)
        if m:
            # one-line `if (cond) return;`: everything after it is the else branch
            if stack:
                stack[-1].setdefault("neg", []).append(m.group(1))
                stack[-1]["guards"].append(("else", m.group(1)))
            last_if = m.group(1)
            last_chain = [m.group(1)]
            continue
        m = re.match(r"^(else\s+)?if\s*\((.*)\)\s*\{?\s*$", c)
        if m:
            chain = []
            gs = [("if", m.group(2))]
            if m.group(1):
                drop_neg(last_if)
                chain = list(last_chain)
                gs = [("else", x) for x in chain] + gs
            stack.append(dict(kind="if", cond=m.group(2), guards=gs, chain=chain,
                              single=not c.endswith("{"), expect=not c.endswith("{")))
            continue
        if re.match(r"^else\s*$", c):
            while stack and stack[-1]["single"]:
                f = stack.pop()
                closed(f)
            drop_neg(last_if)
            stack.append(dict(kind="else", cond=last_if,
                              guards=[("else", x) for x in last_chain],
                              chain=list(last_chain), single=True, expect=True))
            continue
        m = re.match(r"^(for|while)\s*\((.*)\)\s*\{?\s*$", c)
        if m:
            gs = [("if", m.group(2))] if m.group(1) == "while" else []
            stack.append(dict(kind="loop", guards=gs, single=not c.endswith("{"), expect=not c.endswith("{")))
            continue
        if re.match(r"^do\b", c):
            stack.append(dict(kind="loop", guards=[], single=False, expect=False))
            continue
        m = SWITCH_RE.match(c)
        if m:
            stack.append(dict(kind="switch", expr=m.group(1), guards=[], single=False, expect=False))
            continue
        m1 = re.match(r"^case\s+(-?0x[0-9A-Fa-f]+u?|-?\d+)\s*\.\.\s*(-?0x[0-9A-Fa-f]+u?|-?\d+)\s*:", c)
        m2 = re.match(r"^case\s+(-?0x[0-9A-Fa-f]+u?|-?\d+)\s*:", c)
        if m1 or m2 or c.startswith("default:"):
            # a label of the innermost switch: anything still open above it is left over
            while stack and stack[-1]["kind"] != "switch":
                f = stack.pop()
                closed(f)
            expr = None
            for f in reversed(stack):
                if f["kind"] == "switch":
                    expr = f.get("expr")
                    break
            if m1:
                g = ("case", expr, _num(m1.group(1)), _num(m1.group(2)))
            elif m2:
                g = ("case", expr, _num(m2.group(1)), _num(m2.group(1)))
            else:
                g = ("case", expr, "default", "default")
            stack.append(dict(kind="case", guards=[g], single=False, expect=False))
            continue
        if c in ("break;", "continue;"):
            while stack and stack[-1]["single"]:
                f = stack.pop()
                closed(f)
            if c == "break;":
                # leaves the innermost case / loop
                while stack:
                    f = stack.pop()
                    closed(f)
                    if f["kind"] in ("case", "loop"):
                        break
            continue
        while stack and stack[-1]["single"]:
            f = stack.pop()
            closed(f)
            if f["kind"] == "if" and f["expect"] and XFER.match(c) and stack:
                # `if (cond) return;` without braces: the rest of the block is the else branch
                stack[-1].setdefault("neg", []).append(f["cond"])
                stack[-1]["guards"].append(("else", f["cond"]))
    return G


def _lex(s):
    out = []
    i, n = 0, len(s)
    while i < n:
        if s[i].isspace():
            i += 1
            continue
        m = _TOK.match(s, i)
        if m and m.group(1):
            out.append(("n", _num(m.group(1)))); i = m.end(); continue
        if m and m.group(2):
            j = m.end()
            k = j
            while k < n and s[k].isspace():
                k += 1
            if k < n and s[k] == "(":
                d = 0
                while k < n:
                    if s[k] == "(":
                        d += 1
                    elif s[k] == ")":
                        d -= 1
                        if d == 0:
                            k += 1
                            break
                    k += 1
                out.append(("unk",)); i = k; continue
            out.append(("id", m.group(2))); i = j; continue
        if m and m.group(3):
            out.append(("op", m.group(3))); i = m.end(); continue
        j, d = i, 0
        while j < n:
            if s[j] == "(":
                d += 1
            elif s[j] == ")":
                if d == 0:
                    break
                d -= 1
            elif d == 0 and (s.startswith("&&", j) or s.startswith("||", j) or s.startswith("==", j)
                             or s.startswith("!=", j) or s.startswith("<=", j) or s.startswith(">=", j)
                             or s[j] in "<>"):
                break
            j += 1
        if j == i:
            j += 1
        out.append(("unk",)); i = j
    return out


_UNLISTED = object()
_CTX = dict(unlisted=None, offs=None)


def _p_atom(t, i, env):
    if i >= len(t):
        return None, len(t)
    tk = t[i]
    if tk[0] == "n":
        return tk[1], i + 1
    if tk[0] == "id":
        v = env.get(tk[1])
        if v is None and _CTX["unlisted"] is not None and tk[1] in env:
            return _UNLISTED, i + 1
        return v, i + 1
    if tk == ("op", "("):
        v, j = _p_or(t, i + 1, env)
        if j < len(t) and t[j] == ("op", ")"):
            return v, j + 1
        return None, len(t)
    return None, i + 1


def _alias_at(t, i, env):
    if i < len(t) and t[i][0] == "id" and t[i][1] in env:
        return t[i][1]
    return None


def _p_cmp(t, i, env):
    i0 = i
    a, i = _p_atom(t, i, env)
    if i < len(t) and t[i][0] == "op" and t[i][1] in _CMP:
        op = t[i][1]
        j2 = i + 1
        b, i = _p_atom(t, j2, env)
        if a is _UNLISTED or b is _UNLISTED:
            unl = _CTX["unlisted"]
            if unl is not None:
                for x, y, ix in ((a, b, i0), (b, a, j2)):
                    if x is _UNLISTED and isinstance(y, int) and not isinstance(y, bool):
                        val = y + (_CTX["offs"] or {}).get(_alias_at(t, ix, env), 0)
                        if op == "==":
                            return (False if val in unl else None), i
                        if op == "!=":
                            return (True if val in unl else None), i
            return None, i
        if a is None or b is None:
            return None, i
        if op == "==":
            return a == b, i
        if op == "!=":
            return a != b, i
        if op == "<":
            return a < b, i
        if op == ">":
            return a > b, i
        if op == "<=":
            return a <= b, i
        return a >= b, i
    return (None if a is None else bool(a)), i


def _p_not(t, i, env):
    if i < len(t) and t[i] == ("op", "!"):
        v, i = _p_not(t, i + 1, env)
        return (None if v is None or v is _UNLISTED else not v), i
    return _p_cmp(t, i, env)


def _p_and(t, i, env):
    v, i = _p_not(t, i, env)
    while i < len(t) and t[i] == ("op", "&&"):
        w, i = _p_not(t, i + 1, env)
        if v is False or w is False:
            v = False
        elif v is True and w is True:
            v = True
        else:
            v = None
    return v, i


def _p_or(t, i, env):
    v, i = _p_and(t, i, env)
    while i < len(t) and t[i] == ("op", "||"):
        w, i = _p_and(t, i + 1, env)
        if v is True or w is True:
            v = True
        elif v is False and w is False:
            v = False
        else:
            v = None
    return v, i


def eval_cond(cond, env, unlisted=None, offs=None):
    """three-valued evaluation of a condition: True / False / None (unknown).
    unlisted: with env[alias] = None the alias stands for "an opcode that has no case
    of its own"; `alias == N` is then False / `alias != N` True for every N in unlisted."""
    if not cond:
        return None
    t = _lex(re.sub(r"\b(?:nullptr|NULL)\b", "0", CAST_RE.sub("", cond)))
    if not t:
        return None
    _CTX["unlisted"] = unlisted
    _CTX["offs"] = offs
    try:
        v, i = _p_or(t, 0, env)
    except Exception:
        return None
    finally:
        _CTX["unlisted"] = None
        _CTX["offs"] = None
    if i != len(t):
        return None
    return None if v is _UNLISTED else v


_EQ_RE = r"(-?0x[0-9A-Fa-f]+u?|-?\d+|nullptr|NULL)"


def _op_eq(cond, env):
    """`alias == N` / `alias != N` / `N == alias` / `N != alias` -> (op, value) or (None, None)"""
    c = CAST_RE.sub("", cond).strip()
    while c.startswith("(") and c.endswith(")"):
        c = c[1:-1].strip()
    for k in env:
        K = re.escape(k)
        m = re.match(r"^" + K + r"\s*(==|!=)\s*" + _EQ_RE + r"$", c)
        if m:
            v = m.group(2)
            return m.group(1), (0 if v in ("nullptr", "NULL") else _num(v))
        m = re.match(r"^" + _EQ_RE + r"\s*(==|!=)\s*" + K + r"$", c)
        if m:
            v = m.group(1)
            return m.group(2), (0 if v in ("nullptr", "NULL") else _num(v))
    return None, None


def _explicit_ops(body, env):
    """every opcode value the dispatcher gives a case / if branch of its own"""
    explicit = set()
    for i, l in enumerate(body):
        m = SWITCH_RE.match(l)
        if m:
            off = _sw_offset(m.group(1), env)
            if off is not None:
                bl, _end = _parse_switch(body, i)
                for k in bl:
                    if k != "default":
                        explicit.add(int(k) + off)
            continue
        m = re.match(r"^\s*(?:else\s+)?if\s*\((.*)\)\s*\{?\s*$", l)
        if not m:
            continue
        c = CAST_RE.sub("", m.group(1))
        for a in env:
            A = re.escape(a)
            for mm in re.finditer(A + r"\s*(?:==|!=)\s*" + _EQ_RE, c):
                v = mm.group(1)
                explicit.add(0 if v in ("nullptr", "NULL") else _num(v))
            for mm in re.finditer(_EQ_RE + r"\s*(?:==|!=)\s*" + A + r"\b", c):
                v = mm.group(1)
                explicit.add(0 if v in ("nullptr", "NULL") else _num(v))
    return explicit


def _switch_line_sets(body, start):
    """line indices of the case blocks of the switch that starts at `start`
    -> (lines of explicit cases, lines of `default:`, end index)"""
    expl, dflt = set(), set()
    pending, cur = [], []

    def flush():
        if pending:
            dflt.update(cur) if "default" in pending else expl.update(cur)
            if "default" in pending and len(pending) > 1:
                expl.update(cur)
        pending.clear()
        cur.clear()

    i = start + 1
    if not body[start].rstrip().endswith("{"):
        while i < len(body) and body[i].strip() == "":
            i += 1
        if i < len(body) and body[i].strip() == "{":
            i += 1
    depth = 0
    paren = 0
    while i < len(body):
        st = body[i].strip()
        if depth == 0:
            if re.match(r"^case\s+(-?0x[0-9A-Fa-f]+u?|-?\d+)\s*(?:\.\.\s*(-?0x[0-9A-Fa-f]+u?|-?\d+))?\s*:", st):
                pending.append("case")
                i += 1
                continue
            if st.startswith("default:"):
                pending.append("default")
                i += 1
                continue
            if st == "break;":
                flush()
                i += 1
                continue
            if st == "}":
                flush()
                return expl, dflt, i
        cl = _clean(body[i])
        depth += cl.count("{") - cl.count("}")
        paren += cl.count("(") - cl.count(")")
        if pending:
            cur.append(i)
            if depth == 0 and paren <= 0 and st.endswith(";") and re.match(r"^(return|goto)\b", st):
                flush()
        i += 1
    flush()
    return expl, dflt, i


def _stmt_range(body, i):
    """inclusive line range of the statement / block that starts at line i
    (line i itself is the `if (...)` / `else` line and not part of it)"""
    j = i
    if "{" not in _clean(body[i]):
        j = i + 1
        while j < len(body) and body[j].strip() == "":
            j += 1
    if j >= len(body):
        return i, i
    c0 = _clean(body[j])
    if "{" not in c0:
        k, depth = j, 0
        while k < len(body):
            c = _clean(body[k])
            depth += c.count("(") - c.count(")")
            if c.rstrip().endswith(";") and depth <= 0:
                break
            k += 1
        return j, min(k, len(body) - 1)
    depth = c0.count("{") - c0.count("}")
    start = j
    if depth <= 0:                      # `} else {`: the opening brace is on this line
        start = j + 1
        depth = 1
    j += 1
    while j < len(body):
        c = _clean(body[j])
        depth += c.count("{") - c.count("}")
        if depth <= 0:
            break
        j += 1
    return start, min(j - 1, len(body) - 1)


def _else_chain(body, i):
    """inclusive ranges of the else / else-if branches that follow the if at line i"""
    out = []
    lo, hi = _stmt_range(body, i)
    k = hi + 1
    while k < len(body):
        while k < len(body) and body[k].strip() == "":
            k += 1
        if k < len(body) and body[k].strip() == "}":
            k += 1                      # the closing brace of the if body
            while k < len(body) and body[k].strip() == "":
                k += 1
        if k >= len(body):
            break
        st2 = body[k].strip()
        if st2 == "else" or st2 == "} else {":
            out.append(_stmt_range(body, k))
            break
        if not re.match(r"^else\s+if\s*\(", st2):
            break
        lo, hi = _stmt_range(body, k)
        out.append((lo, hi))
        k = hi + 1
    return out


_EXIT_RE = re.compile(r"^(?:return\b.*;|break;|continue;|goto\b.*;)$")
_SIBLING_RE = re.compile(r"^(?:case\b.*:|default:|LABEL_\d+:)")

def _body_exits(body, lo, hi):
    """does the if body lo..hi never fall through (last top level statement leaves it)?"""
    base = None
    last = None
    for k in range(lo, hi + 1):
        st = body[k].strip()
        if not st or st.startswith("//"):
            continue
        if base is None and st == "{":          # the brace that opens the body
            continue
        ind = len(body[k]) - len(body[k].lstrip())
        if base is None:
            base = ind
        last = (st, ind)
    if last is None or base is None:
        return False
    st, ind = last
    return ind == base and bool(_EXIT_RE.match(st))


def _last_stmt(body, lo, hi):
    """(text, indent) of the last top level statement of the body lo..hi, and the indent of
    its first statement; (None, None) when there is none"""
    base = None
    last = None
    for k in range(lo, hi + 1):
        st = body[k].strip()
        if not st or st.startswith("//"):
            continue
        if base is None and st == "{":          # the brace that opens the body
            continue
        ind = len(body[k]) - len(body[k].lstrip())
        if base is None:
            base = ind
        last = (st, ind)
    if last is None or last[1] != base:
        return None, None
    return last


def _body_exits(body, lo, hi):
    """does the if body lo..hi never fall through (last top level statement leaves it)?"""
    st, _ = _last_stmt(body, lo, hi)
    return bool(st) and bool(_EXIT_RE.match(st))


def _body_returns(body, lo, hi):
    st, _ = _last_stmt(body, lo, hi)
    return bool(st) and st.startswith("return")


def _forward_goto(body, hi):
    """is there a goto before line hi that jumps to a label behind it?"""
    tg = set()
    for k in range(0, hi + 1):
        for m in re.finditer(r"\bgoto\s+(LABEL_\d+)\s*;", body[k]):
            tg.add(m.group(1))
    if not tg:
        return False
    for k in range(hi + 1, len(body)):
        st = body[k].strip()
        if st[:-1] in tg and st.endswith(":"):
            return True
    return False


def _implicit_else(body, i):
    """the code that only runs when the if at line i is NOT taken although there is no
    explicit else: the if body never falls through, so what follows it is its else.
    -> inclusive line range or None"""
    lo, hi = _stmt_range(body, i)
    if not _body_exits(body, lo, hi):
        return None
    ind = len(body[i]) - len(body[i].lstrip())
    k = hi + 1
    while k < len(body):
        st = body[k].strip()
        if st:
            ind2 = len(body[k]) - len(body[k].lstrip())
            if ind2 < ind or (ind2 == ind and _SIBLING_RE.match(st)):
                break
        k += 1
    return (hi + 1, k - 1) if k - 1 >= hi + 1 else None


def _default_block(body, env, explicit, sig_end, opval=None):
    """the lines that may run for an opcode without a case of its own (an upper bound);
    a line that belongs to an explicit case / if branch never runs for such an opcode.
    opval: the concrete opcode value, when it is known (then every guard is decided)"""
    excl = set()
    opsw = set()
    for i, l in enumerate(body):
        m = SWITCH_RE.match(l)
        if m and _sw_offset(m.group(1), env) is not None:
            e, _d, end = _switch_line_sets(body, i)
            excl |= e
            opsw.update(range(i, end + 1))
    G = guard_map(body)
    if opval is None:
        venv = {k: None for k in env}
        ckw = dict(unlisted=explicit, offs=env)
    else:
        venv = {k: opval - v for k, v in env.items()}
        ckw = {}
    skip = set()
    for i, l in enumerate(body):
        m = re.match(r"^\s*(?:else\s+)?if\s*\((.*)\)\s*\{?\s*$", l)
        if not m:
            continue
        if opval is not None and not _default_feasible(G[i], env, explicit, opval):
            continue            # this if cannot even be reached for this opcode
        v = eval_cond(m.group(1), venv, **ckw)
        if v is False:
            lo, hi = _stmt_range(body, i)
            excl.update(range(lo, hi + 1))
            skip.add(i)
        elif v is True:
            blo, bhi = _stmt_range(body, i)
            if _body_returns(body, blo, bhi) and not _forward_goto(body, bhi):
                # the branch is taken and it returns: nothing behind it can run
                excl.update(range(bhi + 1, len(body)))
                skip.add(i)
                continue
            ch = _else_chain(body, i)
            if ch:
                for lo, hi in ch:
                    excl.update(range(lo, hi + 1))
            else:
                r = _implicit_else(body, i)
                if r:
                    excl.update(range(r[0], r[1] + 1))
    G = guard_map(body)
    struct = re.compile(r"^(?:\{|\}|else\b|if\b|switch\b|case\b.*:|default:|while\b|for\b|do\b|LABEL_\d+:$)")
    blk = []
    for i, l in enumerate(body):
        if i <= sig_end or DECL.match(l) or i in excl or i in skip:
            continue
        st = l.strip()
        if not st or st.startswith("//"):
            continue
        if i in opsw and re.match(r"^(?:switch\b|case\b.*:|default:)\s*$", st):
            continue
        if struct.match(st) or _default_feasible(G[i], env, explicit, opval):
            blk.append(l)
    return blk


def _default_feasible(guards, env, explicit, opval=None):
    """may the line run for an opcode that has no case of its own?
    explicit: the opcode values that have their own case / if branch.  Anything that is
    not decidable from the opcode alone counts as possible (upper bound).
    opval: the concrete opcode value, when it is known (then every guard is decided)."""
    if opval is None:
        venv = {k: None for k in env}
        ckw = dict(unlisted=explicit, offs=env)
    else:
        venv = {k: opval - v for k, v in env.items()}
        ckw = {}
    for g in guards:
        if g[0] == "if":
            if eval_cond(g[1], venv, **ckw) is False:
                return False
        elif g[0] == "else":
            if eval_cond(g[1], venv, **ckw) is True:
                return False
        elif g[0] == "case":
            if _sw_offset(g[1], env) is None:
                continue
            if g[2] != "default":
                return False
    return True


def _feasible(guards, opval, env, op, keep_unknown_switch=False):
    """may the line execute for this opcode?  env maps opcode aliases to their offset"""
    if opval is None:
        # symbolic opcode (the `default` path): only code that runs whatever the opcode is
        for g in guards:
            if g[0] in ("if", "else") and any(re.search(r"\b" + re.escape(k) + r"\b", g[1]) for k in env):
                return False
    venv = {k: (opval - v if opval is not None else None) for k, v in env.items()}
    for g in guards:
        if g[0] == "if":
            if eval_cond(g[1], venv) is False:
                return False
        elif g[0] == "else":
            if eval_cond(g[1], venv) is True:
                return False
        elif g[0] == "case":
            off = _sw_offset(g[1], env)
            if off is None:
                if keep_unknown_switch:
                    continue
                return False           # switch on something else: which case runs is unknown
            if opval is None:
                if op == "default" and g[2] != "default":
                    return False
                continue
            if g[2] == "default":
                continue
            if not (g[2] <= opval - off <= g[3]):
                return False
    return True


def _label_fallthrough(body, i):
    """can control reach the label at line i by falling through from the statement above it?"""
    def prev(j):
        while j >= 0:
            st = body[j].strip()
            if st and not st.startswith("//") and not DECL.match(body[j]):
                return st
            j -= 1
        return None
    st = prev(i - 1)
    if st is None:
        return True
    if re.match(r"^(?:return|goto|break|continue)\b", st):
        return False
    if re.match(r"^(?:case\b.*|default)\s*:$", st) or st == "{":
        return False
    if st == "}":
        st2 = prev(i - 2)
        if st2 is None:
            return True
        if re.match(r"^(?:return|goto|break|continue)\b", st2):
            return False
        if re.match(r"^(?:case\b.*|default)\s*:$", st2):
            return False
    return True


_STRUCT = re.compile(r"^(?:\{|\}|else\b|if\b|switch\b|case\b.*:|default:|while\b|for\b|do\b|LABEL_\d+:$)")


def _tail_after(body, G, env, opval, op, hi):
    """the code behind the if / else chain that ends at line hi: it runs for this opcode as
    well when the branch falls through.  Stops at a return / goto that is certain for the
    opcode; lines of other opcodes' branches are left out.  -> extra lines"""
    out = []
    venv = {k: opval - v for k, v in env.items()}
    for k in range(hi + 1, len(body)):
        st = body[k].strip()
        if not st:
            continue
        if not (_STRUCT.match(st) or _feasible(G[k], opval, env, op, keep_unknown_switch=True)):
            continue
        out.append(body[k])
        if re.match(r"^(?:return\b.*|goto\b.*);$", st):
            definite = True
            for g in G[k]:
                if g[0] == "if" and eval_cond(g[1], venv) is not True:
                    definite = False
                elif g[0] == "else" and eval_cond(g[1], venv) is not False:
                    definite = False
            if definite:
                break
    return out


def _finish(body, sig, decls, env, opval, op, blk, start, isdef, pv):
    G = guard_map(body)
    sig_end = _sig_end(body)
    cand_lines = []
    for i in range(sig_end + 1, min(start, len(body))):
        l = body[i]
        st = l.strip()
        if not st or st.startswith("//") or DECL.match(l):
            continue
        if re.match(r"^LABEL_\d+:$", st):
            # code behind a label is reached by `goto` from other opcodes; for this
            # opcode it only runs when control falls into the label from above
            if not _label_fallthrough(body, i):
                break
            continue
        if not _feasible(G[i], opval, env, op):
            continue
        cand_lines.append(l)
    pvv = payload_vars(cand_lines, pv)
    if not pvv:
        return sig, decls, [], blk, isdef
    rx = re.compile(r"(?<![\w])(?:" + "|".join(re.escape(v) for v in sorted(pvv)) + r")(?!\w)")
    pre = [l for l in cand_lines if rx.search(l)]
    return sig, decls, pre, blk, isdef


def _select(addr, opcode, pv, opcode_var, handler=None, all_=False):
    """-> (sig, decls, pre, blk, is_default) or None
    `pre` only holds statements that may execute before the block for THIS opcode.
    With all_=True a list is returned: every explicit case block for the opcode
    (state dependent dispatchers can have more than one), else the single best block."""
    body, sig, decls, blocks, ranges = case_blocks(addr, opcode_var, pv)
    op = str(opcode)
    opval = _num(op) if re.match(r"^-?(?:0x[0-9A-Fa-f]+u?|\d+)$", op) else None
    env = _op_aliases(body, opcode_var)
    cands = []                      # (blk, start, isdef, prio)
    have_opswitch = False
    G = guard_map(body)
    if op == "default":
        # every opcode without a case of its own: the union of the paths that stay open,
        # never the body of an explicit case
        sig_end = _sig_end(body)
        explicit = _explicit_ops(body, env)
        blk = _default_block(body, env, explicit, sig_end)
        res = _finish(body, sig, decls, env, None, op, blk, sig_end + 1, True, pv)
        return [res] if all_ else res
    for i, l in enumerate(body):
        m = SWITCH_RE.match(l)
        if not m:
            continue
        off = _sw_offset(m.group(1), env)
        if off is None:
            continue
        have_opswitch = True
        bl, end = _parse_switch(body, i)
        if opval is not None and str(opval - off) in bl:
            cands.append((bl[str(opval - off)], i, False, 0))
        elif "default" in bl:
            cands.append((bl["default"], i, True, 3))
    ifb = if_blocks(body, opcode_var)
    global LAST_IF_STATE
    LAST_IF_STATE = {k: v[2] for k, v in ifb.items() if v is not None and len(v) > 2 and v[2]}
    state_lines = {v[1] for v in ifb.values() if v is not None and len(v) > 2 and v[2]}

    def fin(c):
        r = _finish(body, sig, decls, env, opval, op, c[0], c[1], c[2], pv)
        if c[1] in state_lines:
            # the condition itself may read the payload: it runs before the body
            r = (r[0], r[1], [body[c[1]]] + r[2], r[3], r[4])
        return r

    if op in ifb and ifb[op] is not None:
        cands.append((ifb[op][0], ifb[op][1], False, 1))
    elif "default" in ifb and not cands:
        cands.append((ifb["default"][0], ifb["default"][1], True, 3))
    if all_:
        outs = []
        seen = set()
        for c in sorted(cands, key=lambda c: (c[3], c[1])):
            if c[3] != 0:
                continue
            key = "\n".join(c[0])
            if key in seen:
                continue
            seen.add(key)
            outs.append(fin(c))
        if outs:
            return outs
    chosen = None
    if handler:
        hrx = re.compile(r"\bsub_" + handler.upper().lstrip("0").rjust(6, "0") + r"\s*\(")
        for grp in ([c for c in cands if c[3] < 3], cands):
            for c in grp:
                if any(hrx.search(x) for x in c[0]):
                    chosen = c
                    break
            if chosen:
                break
    if chosen is None and cands:
        chosen = min(cands, key=lambda c: (c[3], c[1]))
    if chosen is not None and chosen[3] == 1 and opval is not None:
        # an if / else-if branch on the opcode: the common code behind the whole chain runs
        # for this opcode too, unless the branch itself leaves the function
        blk = list(chosen[0])
        if not (blk and re.match(r"^(?:return\b.*|goto\b.*);$", blk[-1].strip())):
            lo, hi = _stmt_range(body, chosen[1])
            ch = _else_chain(body, chosen[1])
            if ch:
                hi = max([hi] + [h for _, h in ch])
            blk += _tail_after(body, G, env, opval, op, hi)
        res = _finish(body, sig, decls, env, opval, op, blk, chosen[1], chosen[2], pv)
        if chosen[1] in state_lines:
            # the condition itself may read the payload: it runs before the body
            res = (res[0], res[1], [body[chosen[1]]] + res[2], res[3], res[4])
        return [res] if all_ else res
    if chosen is not None and chosen[3] == 3 and opval is not None:
        # a concrete opcode without a case of its own: the default path of the whole
        # function for THIS opcode (the `default:` label of one switch is only a part of it)
        sig_end = _sig_end(body)
        explicit = _explicit_ops(body, env)
        blk = _default_block(body, env, explicit, sig_end, opval)
        res = _finish(body, sig, decls, env, opval, op, blk, sig_end + 1, True, pv)
        return [res] if all_ else res
    isdef = False
    if chosen is not None:
        blk, start, isdef, _ = chosen
    else:
        sig_end = _sig_end(body)
        subsw = any(_direct_read(body[:a], SWITCH_RE.match(body[a]).group(1).strip(),
                                 payload_vars(body[:a], pv))
                    for a, b in ranges)
        struct = re.compile(r"^(?:\{|\}|else\b|if\b|switch\b|case\b.*:|default:|while\b|for\b|do\b|LABEL_\d+:$)")
        blk = []
        for i, l in enumerate(body):
            if i <= sig_end or DECL.match(l):
                continue
            if struct.match(l.strip()) or _feasible(G[i], opval, env, op, keep_unknown_switch=True):
                blk.append(l)
        # the block already holds every feasible line: no separate `pre` (it would duplicate them)
        start = sig_end + 1
        isdef = True
    res = _finish(body, sig, decls, env, opval, op, blk, start, isdef, pv)
    if chosen is not None and chosen[1] in state_lines:
        res = (res[0], res[1], [body[chosen[1]]] + res[2], res[3], res[4])
    return [res] if all_ else res


def extract_case(addr, opcode, pv=None, opcode_var=None, allow_helper=True, handler=None):
    if pv is None or opcode_var is None:
        ov, pvx = detect_params(addr)
        pv = pv or pvx
        opcode_var = opcode_var or ov
    key = addr.upper().lstrip("0").rjust(8, "0")
    op = str(opcode)
    # the shared helper runs first and consumes some internal opcodes
    if allow_helper and key != HELPER.lstrip("0").rjust(8, "0"):
        body, sig, decls, blocks, ranges = case_blocks(addr, opcode_var, pv)
        if re.search(r"sub_" + HELPER + r"\s*\([^;]*\b" + re.escape(opcode_var) + r"\b", "\n".join(body)):
            hr = _helper_layout(op)
            if hr is not None:
                return hr
    sel = _select(addr, opcode, pv, opcode_var, handler)
    if sel is None:
        return None
    sig, decls, pre, blk, isdef = sel
    r = _run(addr, sig, decls, pre, blk, pv)
    if r is not None and isdef:
        r["default"] = True
    return r


def _callee_params(sig):
    if sig.rstrip().endswith("("):
        m = re.match(r"^[^(]*\((.*)\)", sig)
    else:
        m = re.search(r"\((.*)\)\s*$", sig)
    out = []
    if not m:
        return out
    for p in m.group(1).split(","):
        mm = re.match(r"(.+?)\s*(\w+)$", p.strip())
        if mm:
            out.append(mm.group(2))
    return out


def _argmap(args, csig, cparams_all):
    """call arguments -> callee parameter names (skipping the implicit this)"""
    skip = 0
    if cparams_all and cparams_all[0] == "this":
        skip = 1
    elif ("__fastcall" in csig or "__usercall" in csig) and args and re.search(r"\bthis\b", args[0]):
        skip = 1
    return cparams_all[skip:], skip


def extract_case_follow(addr, opcode, depth=0, handler=None):
    """extract_case(); when the case only forwards the payload to another
    function, extract from that function instead."""
    if depth > 3:
        return None
    ov, pv = detect_params(addr)
    r = extract_case(addr, opcode, pv, ov, handler=handler)
    if r is None:
        return None
    if layout_str(r) or r.get("via"):
        return r
    sel = _select(addr, opcode, pv, ov, handler)
    if sel is None:
        return r
    blk = sel[3]
    PVRX = re.compile(r"\b" + re.escape(pv) + r"\b")
    for l in blk:
        st = l.strip()
        if st.startswith("//") or not PVRX.search(st):
            continue
        for m in re.finditer(r"\b(sub_[0-9A-F]{6})\s*\(", st):
            argstr, _ = c2h.bal(st, m.end() - 1)
            args = c2h.split_args(argstr)
            idx = None
            for i, a in enumerate(args):
                if PVRX.search(a):
                    idx = i
                    break
            if idx is None or idx == 0:
                continue
            callee = m.group(1)[4:].rjust(8, "0")
            if callee not in fnmap or callee.upper() == addr.upper():
                continue
            csig = full_sig(callee)
            mapped, skip = _argmap(args, csig, _callee_params(csig))
            if idx - skip >= len(mapped) or idx - skip < 0:
                continue
            cpv = mapped[idx - skip]
            r2 = c2h.extract(callee, pv=cpv)
            if r2 and not c2h.render(r2["seq"]):
                r2 = extract_case_follow(callee, cpv, depth + 1) or r2
            if r2 and layout_str(r2):
                r2 = dict(r2)
                r2["via"] = "sub_" + callee + ((" via " + r2["via"]) if r2.get("via") else "")
                return r2
    return r


if __name__ == "__main__":
    addr = sys.argv[1]
    pv = None
    ops = sys.argv[2:]
    if ops and re.match(r"^a\d+$", ops[0]):
        pv = ops[0]; ops = ops[1:]
    for op in ops:
        r = extract_case_follow(addr, op)
        if not r:
            print("case", op, ": not found"); continue
        print("case %-6s pv=%s via=%s :: %s" % (op, r["pv"], r.get("via", ""), layout_str(r)[:600]))
        for n in r["notes"][:4]:
            print("     ?", n[:110])
