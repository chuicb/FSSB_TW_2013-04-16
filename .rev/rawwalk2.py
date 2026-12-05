#!/usr/bin/env python3
"""
rawwalk2 - field walker for stack buffers sent with sub_C6E600(num, len, buf).

Approach
  * every local whose [ebp-Xh] declaration lies inside the send buffer is an
    alias of the buffer (base[k], &base[k], sub-arrays, cursors)
  * pointer locals are tracked as cursors (v9 = v14; v9 += 16; v9 = v9 + 1)
  * path sensitivity: writes in sibling if/else/switch branches of the send do
    not overwrite on-path fields; they are kept as "alt" fields (rendered u32?)
  * multi-line statements are joined
  * gaps become pad[n]; overlapping writes keep the on-path one
"""
import re

ELEM = {"char": 1, "_BYTE": 1, "unsigned __int8": 1, "__int8": 1, "void": 1, "bool": 1,
        "short": 2, "_WORD": 2, "__int16": 2, "unsigned __int16": 2,
        "int": 4, "_DWORD": 4, "unsigned int": 4, "float": 4, "long": 4,
        "unsigned __int32": 4, "__int64": 8, "_QWORD": 8, "unsigned __int64": 8,
        "double": 8, "__int128": 16, "_OWORD": 16, "size_t": 4}
SZ = {1: "u8", 2: "u16", 4: "u32", 8: "u64", 16: "u128"}

DECL = re.compile(
    r"^\s*(?:const\s+)?([A-Za-z_0-9 ]+?)\s*(\*?)\s*(\w+)\s*(\[[^\]]*\])?\s*;\s*//\s*"
    r"(?:\[(esp[+-][0-9A-Fa-f]+h)\]\s*)?(?:\[(ebp[+-][0-9A-Fa-f]+h)\])?")
CAST = re.compile(r"^\(\s*(?:const\s+)?([A-Za-z_0-9 ]+?)\s*\*\s*\)\s*(.*)$")


def strip_cast(s):
    s = s.strip()
    m = CAST.match(s)
    if m:
        return m.group(2).strip(), m.group(1).strip()
    return s, None


def const_int(s):
    s = s.strip().rstrip("uU")
    try:
        if s.startswith("0x") or s.startswith("0X"):
            return int(s, 16)
        if s.isdigit():
            return int(s)
    except Exception:
        pass
    return None


def parse_blocks(body):
    blocks = []
    stack = []
    chains = [() for _ in body]
    pending = None
    for i, l in enumerate(body):
        st = l.strip()
        if pending is not None:
            if st.startswith("{"):
                blocks.append(dict(start=i, end=len(body) - 1, kind=pending))
                stack.append(len(blocks) - 1)
                pending = None
                chains[i] = tuple(stack)
                continue
            pending = None
        m = re.match(r"^(if|else|for|while|do|switch|try|catch)\b", st)
        if m:
            kind = m.group(1)
            if st.endswith("{"):
                blocks.append(dict(start=i, end=len(body) - 1, kind=kind))
                stack.append(len(blocks) - 1)
                chains[i] = tuple(stack)
                continue
            pending = kind
        elif st == "{":
            blocks.append(dict(start=i, end=len(body) - 1, kind="plain"))
            stack.append(len(blocks) - 1)
            chains[i] = tuple(stack)
            continue
        chains[i] = tuple(stack)
        if st.startswith("}") and stack:
            b = stack.pop()
            blocks[b]["end"] = i
    return chains, blocks


def block_returns(body, blocks):
    """block id -> True when a return/goto is executed inside it."""
    out = {}
    for k, b in enumerate(blocks):
        r = False
        for i in range(b["start"], b["end"] + 1):
            st = body[i].strip()
            if re.match(r"^(return|goto|exit|abort)\b", st):
                r = True
                break
        out[k] = r
    return out


def on_path(w_chain, s_chain, w_line, s_line, blocks, has_ret=None):
    i = 0
    while i < len(w_chain) and i < len(s_chain) and w_chain[i] == s_chain[i]:
        i += 1
    if i == len(w_chain):
        return True
    C = blocks[w_chain[i]]
    nxt = s_chain[i] if i < len(s_chain) else s_line
    if C["end"] >= nxt:
        # the block contains the next element of the path (or the send itself)
        return C["kind"] in ("for", "while", "do", "plain") and C["start"] < nxt <= C["end"]
    # C completes before the path continues
    if C["kind"] in ("for", "while", "do", "plain"):
        ok = True
    else:
        ok = not (has_ret or {}).get(w_chain[i], False)
    if not ok:
        return False
    for j in range(i + 1, len(w_chain)):
        C2 = blocks[w_chain[j]]
        if C2["kind"] in ("for", "while", "do", "plain"):
            continue
        return False            # nested conditional -> alternative field
    return True


def join_statements(body):
    """[(line_index, text)] - logical statements (continuation lines joined)."""
    out = []
    i = 0
    n = len(body)
    while i < n:
        st = body[i].strip()
        if not st or st.startswith("//") or st in ("{", "}") or st.endswith("{") or st.endswith("}") \
                or st.endswith(";") or st.endswith(":") \
                or re.match(r"^(if|else|for|while|do|switch|try|catch)\b", st):
            out.append((i, st))
            i += 1
            continue
        # declaration with a trailing comment counts as complete
        if re.match(r"^\s*(?:const\s+)?[A-Za-z_0-9 ]+\s*\*?\s*\w+\s*(\[[^\]]*\])?\s*;", st) and "//" in st:
            out.append((i, st))
            i += 1
            continue
        j = i + 1
        txt = st
        while j < n:
            nxt = body[j].strip()
            txt += " " + nxt
            if nxt.endswith(";") or nxt.endswith("{") or nxt.endswith("}"):
                break
            j += 1
        out.append((i, txt))
        i = j + 1
    return out


def walk(body, send_idx, buf, lenexpr, limit=0x4000, debug=False):
    flags = []
    base = buf.strip()
    if base.startswith("&"):
        base = base[1:]
    base = re.sub(r"^\(.*?\)\s*", "", base)
    types = {}
    pos = {}
    order = []
    for l in body[:send_idx + 1]:
        m = DECL.match(l)
        if not m:
            continue
        t, ptr, name, arr, esp, ebp = m.groups()
        types[name] = (t.strip(), bool(ptr), arr)
        order.append(name)
        if ebp:
            v = int(ebp[4:-1], 16)
            pos[name] = v if ebp[3] == "-" else -v
    if base not in pos:
        return dict(total=None, fields=[], flags=["no-base-decl"], base=base)
    bpos = pos[base]
    belem = ELEM.get(types[base][0], 1)

    def arr_size(v):
        t, ptr, arr = types[v]
        if arr and isinstance(arr, str):
            m = re.match(r"^\[\s*(\d+)\s*\]$", arr)
            return (int(m.group(1)) if m else 1) * ELEM.get(t, 1)
        return ELEM.get(t, 1)

    # ---- region: base plus contiguous following declarations
    rel = {}
    region_limit = arr_size(base)
    rel[base] = 0
    bi = order.index(base)
    acc = region_limit
    for v in order[bi + 1:]:
        t, ptr, arr = types[v]
        if ptr:
            continue
        er = bpos - pos[v] if v in pos else None
        if er is not None and -16 <= er <= acc + 16:
            r = er
        elif er is None:
            break
        else:
            break
        rel[v] = r
        acc = max(acc, r + arr_size(v))
        region_limit = acc

    if debug:
        print("  region", rel, "limit", region_limit, "order", order[bi:bi+5])
    total = const_int(lenexpr)
    le = lenexpr.strip()
    m = re.match(r"^(.+?)\s*-\s*(.+)$", le)
    cur = None
    if total is None and m:
        c, _ = strip_cast(m.group(1))
        b, _ = strip_cast(m.group(2))
        b = b.lstrip("&")
        b = re.sub(r"^\(.*?\)\s*", "", b)
        if b == base:
            cur = c
            cur_raw = m.group(1).strip()
    chains, blocks = parse_blocks(body)
    has_ret = block_returns(body, blocks)
    s_chain = chains[send_idx]
    stmts = join_statements(body[:send_idx + 1])
    blk_start = {b["start"]: k for k, b in enumerate(blocks)}
    blk_end = {b["end"]: k for k, b in enumerate(blocks)}

    fields = []      # (off, size, val, loop, line, alt)
    snap = {}
    loop_cur = set()

    def add(o, size, val, line, lblk, alt):
        if o is None or o < 0:
            return
        fields.append((o, size, val[:44], lblk, line, alt))

    def resolve(expr):
        """offset of expr relative to base, or None"""
        raw = expr.strip()
        # (T *)(X + k)
        m = re.match(r"^\(\s*([A-Za-z_0-9 ]+?)\s*\*\s*\)\s*\(\s*&?(\w+)\s*\+\s*(\d+)\s*\)$", raw)
        if m:
            v = m.group(2)
            if v not in rel or rel[v] is None:
                return None
            el = ELEM.get(types[v][0], 4) if types[v][1] else ELEM.get(m.group(1).strip(), 1)
            return rel[v] + int(m.group(3)) * el
        if raw.count("(") > raw.count(")"):
            raw = raw + ")" * (raw.count("(") - raw.count(")"))
        e, ct = raw, None
        for _ in range(4):
            e2, c = strip_cast(e)
            if c is None:
                break
            e, ct = e2.strip(), c
        while e.startswith("(") and e.endswith(")"):
            e = e[1:-1].strip()
            e2, c = strip_cast(e)
            if c is not None:
                e, ct = e2.strip(), c
        m = re.match(r"^&?(\w+)\s*\[\s*(\d+)\s*\]\s*(?:([+-])\s*(\d+))?$", e)
        if m and m.group(1) in rel and rel[m.group(1)] is not None:
            v = m.group(1)
            el = ELEM.get(types[v][0], 1)
            o = rel[v] + int(m.group(2)) * el
            if m.group(4):
                j = int(m.group(4)) * (ELEM.get(ct, 1) if ct else el)
                o = o + j if m.group(3) == "+" else o - j
            return o
        m = re.match(r"^&?(\w+)\s*(?:([+-])\s*(\d+))?$", e)
        if m and m.group(1) in rel:
            v = m.group(1)
            if rel[v] is None:
                return None
            if not m.group(3):
                return rel[v]
            if ct:
                el = ELEM.get(ct, 1)
            elif types[v][1]:
                el = ELEM.get(types[v][0], 4)
            else:
                el = ELEM.get(types[v][0], 1)
            k = int(m.group(3)) * el
            return rel[v] + k if m.group(2) == "+" else rel[v] - k
        return None

    for li, st in stmts:
        if li >= send_idx:
            break
        if not st or st.startswith("//"):
            continue
        chain = chains[li]
        ok = on_path(chain, s_chain, li, send_idx, blocks, has_ret)
        if li in blk_start:
            if not ok:
                snap[blk_start[li]] = dict(rel)
                if debug:
                    print("  snap blk", blk_start[li], "line", li)
            # entering a block: nothing to record
            if st in ("{", "}") or st.endswith("{"):
                continue
        if li in blk_end and blk_end[li] in snap:
            rel = snap.pop(blk_end[li])
            if debug:
                print("  restore blk", blk_end[li], "line", li)
            continue
        lblk = None
        for b in reversed(chain):
            if blocks[b]["kind"] in ("for", "while", "do"):
                lblk = b
                break
        if lblk is not None and blocks[lblk]["end"] >= send_idx:
            lblk = None
        alt = not ok
        # ---------------- assignment
        m = re.match(r"^(\w+)\s*=\s*(.+);$", st)
        if m:
            v, rhs = m.group(1), m.group(2).strip()
            if v in types:
                t, ptr, arr = types[v]
                if ptr:
                    new = resolve(rhs)
                    if debug:
                        print("  cur %s = %s -> %s" % (v, rhs, new))
                    if new is not None and 0 <= new < limit:
                        rel[v] = new
                        if lblk is not None:
                            loop_cur.add(v)
                        else:
                            loop_cur.discard(v)
                    elif v in rel:
                        rel[v] = None
                    continue
                if arr:
                    continue
                if v in rel and rel[v] is not None and not rhs.startswith("&"):
                    add(rel[v], ELEM.get(t, 4), rhs, li, lblk, alt)
                continue
        m = re.match(r"^(\w+)\s*\+=\s*(\d+)\s*;$", st)
        if m and m.group(1) in rel:
            if rel[m.group(1)] is not None:
                rel[m.group(1)] += int(m.group(2))
            continue
        # ---------------- writes
        handled = False
        # *((T *)EXPR) = v   /   *(T *)EXPR = v
        m = re.match(r"^\*\s*\(\s*\(?\s*([A-Za-z_0-9 ]+?)\s*\*\s*\)\s*(.+?)\)?\s*=\s*(.+);$", st)
        if m:
            o = resolve(m.group(2))
            if o is not None:
                add(o, ELEM.get(m.group(1).strip(), 4), m.group(3), li, lblk, alt)
                handled = True
        if not handled:
            m = re.match(r"^\*(\w+)\s*=\s*(.+);$", st)
            if m and m.group(1) in rel and rel[m.group(1)] is not None:
                v = m.group(1)
                add(rel[v], ELEM.get(types[v][0], 4), m.group(2), li, lblk, alt)
                handled = True
        if not handled:
            m = re.match(r"^(\w+)\s*\[\s*(\d+)\s*\]\s*=\s*(.+);$", st)
            if m and m.group(1) in rel and rel[m.group(1)] is not None:
                v = m.group(1)
                el = ELEM.get(types[v][0], belem)
                add(rel[v] + int(m.group(2)) * el, el, m.group(3), li, lblk, alt)
                handled = True
        if not handled:
            m = re.match(r"^(?:memcpy|qmemcpy|memmove|strncpy|memset)\(\s*(.+?),\s*(.+?),\s*(.+)\)\s*;$", st)
            if m:
                o = resolve(m.group(1))
                if o is not None:
                    n = const_int(m.group(3))
                    if n is None:
                        mm = re.match(r"^sizeof\s*\(\s*&?(\w+)\s*\)$", m.group(3).strip())
                        if mm and mm.group(1) in types:
                            n = arr_size(mm.group(1))
                    add(o, n if n is not None else m.group(3).strip(), m.group(2), li, lblk, alt)
                    handled = True
        if not handled:
            m = re.match(r"^strcpy\(\s*(.+?),\s*(.+)\)\s*;$", st)
            if m:
                o = resolve(m.group(1))
                if o is not None:
                    src = m.group(2).strip()
                    n = (len(src) - 2 + 1) if src.startswith('"') else "strlen"
                    add(o, n, src, li, lblk, alt)
    # ---- total from cursor
    if total is None and cur is not None:
        t = resolve(cur_raw)
        if t is not None and cur not in loop_cur:
            total = t
        else:
            flags.append("len-unknown")
    elif total is None:
        flags.append("len-unknown")
    # drop fields outside the region / beyond the total
    lim = total if total is not None else limit
    keep = []
    for f in fields:
        if f[0] >= lim:
            continue
        keep.append(f)
    fields = keep
    if total is not None and total > 0x4000:
        total = None
        flags.append("total-suspect")
    return dict(total=total, fields=fields, flags=flags, base=base, region_limit=region_limit)


def loop_count(body, blk, blocks):
    b = blocks[blk]
    hdr = body[b["start"]].strip()
    m = re.search(r"<\s*(\d+)u?\s*[;)]", hdr)
    if m:
        return m.group(1)
    m = re.search(r"<\s*(\w+)\s*[;)]", hdr)
    if m:
        return "v:" + m.group(1)
    return "?"


def layout(res, body=None, blocks=None):
    total = res["total"]
    prim = sorted([f for f in res["fields"] if not f[5]], key=lambda f: (f[0], f[4]))
    alt = sorted([f for f in res["fields"] if f[5]], key=lambda f: (f[0], f[4]))
    out = []
    cur = 0
    for o, size, val, lblk, line, _ in prim:
        if o < cur:
            continue
        if o > cur:
            out.append(("pad", cur, o - cur, None, False))
        out.append(("f", o, size, lblk, False))
        if isinstance(size, int):
            cur = o + size
        else:
            cur = o
    for o, size, val, lblk, line, _ in alt:
        if o < cur:
            continue
        if o > cur:
            out.append(("pad", cur, o - cur, None, False))
        out.append(("f", o, size, lblk, True))
        if isinstance(size, int):
            cur = o + size
    if total is not None and cur < total:
        out.append(("pad", cur, total - cur, None, False))
    parts = []
    i = 0
    while i < len(out):
        kind, o, size, lblk, isalt = out[i]
        if lblk is not None and blocks is not None:
            j = i
            grp = []
            while j < len(out) and out[j][3] == lblk:
                grp.append(out[j])
                j += 1
            inner = []
            for k, o2, s2, _, a2 in grp:
                inner.append((SZ.get(s2, "bytes[%s]" % s2) if k == "f" else "pad[%d]" % s2) + ("?" if a2 else ""))
            parts.append("{%s}x%s" % (" ".join(inner), loop_count(body, lblk, blocks)))
            i = j
            continue
        parts.append((SZ.get(size, "bytes[%s]" % size) if kind == "f" else "pad[%d]" % size) + ("?" if isalt else ""))
        i += 1
    return " ".join(parts)
