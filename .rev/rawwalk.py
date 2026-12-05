#!/usr/bin/env python3
"""Best-effort field walker for stack buffers sent with sub_C6E600(num, len, buf).

Given the function body and the send line, find the cursor variable (from the
length expression '<cursor> - <base>') and list every write through it in
wire order.
"""
import re

ELEM = {"char": 1, "_BYTE": 1, "unsigned __int8": 1, "__int8": 1, "void": 1, "bool": 1,
        "short": 2, "_WORD": 2, "__int16": 2, "unsigned __int16": 2,
        "int": 4, "_DWORD": 4, "unsigned int": 4, "float": 4, "long": 4, "unsigned __int32": 4,
        "__int64": 8, "_QWORD": 8, "unsigned __int64": 8, "double": 8,
        "__int128": 16, "_OWORD": 16}
CAST = r"\(\s*(?:const\s+)?([A-Za-z_0-9 ]+?)\s*\*\s*\)"
SZ = {1: "u8", 2: "u16", 4: "u32", 8: "u64", 16: "u128"}
DECL = re.compile(r"^\s*(?:const\s+)?([A-Za-z_0-9 ]+?)\s*\*?\s*(\w+)\s*(\[[^\]]*\])?\s*;")


def strip_cast(s):
    s = s.strip()
    m = re.match(r"^" + CAST + r"\s*(.*)$", s)
    if m:
        return m.group(2).strip(), m.group(1).strip()
    return s, None


def walk(body, send_idx, buf, lenexpr):
    """body: list of lines (function). send_idx: index of the send line.
    returns list of (kind, size, value)"""
    # cursor from len expr
    cur = None
    m = re.match(r"^(.+?)\s*-\s*(.+)$", lenexpr)
    if m:
        c, _ = strip_cast(m.group(1))
        b, _ = strip_cast(m.group(2))
        if b == buf or b == "&" + buf:
            cur = c
    base = buf
    if base.startswith("&"):
        base = base[1:]
    # declared types
    types = {}
    for l in body[:send_idx + 1]:
        st = l.strip()
        m = DECL.match(st)
        if m and "//" not in st:
            types[m.group(2)] = (m.group(1).strip(), bool(m.group(3)))
    # find the last 'cursor = base' before the send to bound the region
    start = 0
    if cur:
        for i in range(send_idx - 1, -1, -1):
            st = body[i].strip()
            if re.match(r"^" + re.escape(cur) + r"\s*=\s*(?:\(char \*\)\s*)?&?" + re.escape(base) + r"\s*;", st):
                start = i
                break
            if re.match(r"^" + re.escape(cur) + r"\s*=\s*(?:\(char \*\)\s*)?" + re.escape(base) + r"\s*\+\s*\d+\s*;", st):
                start = i
                break
    offs = {base: 0, cur: 0}
    if cur is None:
        cur = base
    elems = {}
    for v in (base, cur):
        t = types.get(v)
        elems[v] = ELEM.get(t[0], 1) if t else 1
    seq = []
    depth = 0
    loops = []
    pos = 0
    for i in range(start, send_idx):
        l = body[i]
        st = l.strip()
        if not st or st.startswith("//"):
            depth += l.count("{") - l.count("}")
            continue
        if re.match(r"^(?:for|while)\s*\(", st):
            mm = re.search(r"<\s*([A-Za-z_0-9]+)\s*[;)]", st)
            loops.append((depth, mm.group(1) if mm else "?"))
        loop = loops[-1][1] if loops else None
        handled = False
        # advances / rebases
        for v in (cur, base):
            m = re.match(r"^" + re.escape(v) + r"\s*\+=\s*(\d+)\s*;$", st)
            if m:
                offs[v] = offs.get(v, 0) + int(m.group(1))
                handled = True
                break
            m = re.match(r"^" + re.escape(v) + r"\s*=\s*(?:\(\s*char\s*\*\s*\)\s*)?&?" + re.escape(v) + r"\s*\+\s*(\d+)\s*;$", st)
            if m:
                offs[v] = offs.get(v, 0) + int(m.group(1))
                handled = True
                break
            m = re.match(r"^" + re.escape(v) + r"\s*=\s*&" + re.escape(v) + r"\[(\d+)\]\s*;$", st)
            if m:
                offs[v] = offs.get(v, 0) + int(m.group(1)) * elems.get(v, 1)
                handled = True
                break
            m = re.match(r"^" + re.escape(v) + r"\s*=\s*(?:\(\s*char\s*\*\s*\)\s*)?&?" + re.escape(base) + r"\s*;$", st)
            if m:
                offs[v] = 0
                handled = True
                break
            m = re.match(r"^" + re.escape(v) + r"\s*=\s*(?:\(\s*char\s*\*\s*\)\s*)?&?" + re.escape(base) + r"\s*\+\s*(\d+)\s*;$", st)
            if m:
                offs[v] = int(m.group(1))
                handled = True
                break
            m = re.match(r"^" + re.escape(v) + r"\s*=\s*&" + re.escape(base) + r"\[(\d+)\]\s*;$", st)
            if m:
                offs[v] = int(m.group(1)) * elems.get(base, 1)
                handled = True
                break
        if handled:
            depth += l.count("{") - l.count("}")
            continue
        # writes: *((T *)C + k) = v ;  *(T *)C = v ;  *(T *)(C + k) = v ;  C[k] = v
        m = re.match(r"^\*\s*\(\s*\(\s*([A-Za-z_0-9 ]+?)\s*\*\s*\)\s*(\w+)\s*\+\s*(\d+)\s*\)\s*=\s*(.+);$", st)
        if m and m.group(2) in offs:
            t = m.group(1).strip(); el = ELEM.get(t, 4)
            o = offs[m.group(2)] + int(m.group(3)) * el
            seq.append(("w", o, el, m.group(4)[:28], loop)); handled = True
        if not handled:
            m = re.match(r"^\*\s*\(\s*([A-Za-z_0-9 ]+?)\s*\*\s*\)\s*\(\s*(\w+)\s*\+\s*(\d+)\s*\)\s*=\s*(.+);$", st)
            if m and m.group(2) in offs:
                t = m.group(1).strip(); el = ELEM.get(t, 4)
                o = offs[m.group(2)] + int(m.group(3))
                seq.append(("w", o, el, m.group(4)[:28], loop)); handled = True
        if not handled:
            m = re.match(r"^\*\s*\(\s*([A-Za-z_0-9 ]+?)\s*\*\s*\)\s*(\w+)\s*=\s*(.+);$", st)
            if m and m.group(2) in offs:
                t = m.group(1).strip(); el = ELEM.get(t, 4)
                seq.append(("w", offs[m.group(2)], el, m.group(3)[:28], loop)); handled = True
        if not handled:
            m = re.match(r"^(\w+)\[(\d+)\]\s*=\s*(.+);$", st)
            if m and m.group(1) in offs:
                el = elems.get(m.group(1), 1)
                o = offs[m.group(1)] + int(m.group(2)) * el
                seq.append(("w", o, el, m.group(3)[:28], loop)); handled = True
        if not handled:
            m = re.match(r"^(?:memcpy|qmemcpy|memmove|strncpy|memset)\(\s*(.+?),\s*(.+?),\s*(.+)\)\s*;$", st)
            if m:
                dst, _ = strip_cast(m.group(1))
                if dst in offs:
                    size = m.group(3).strip()
                    n = None
                    if re.match(r"^0x[0-9A-Fa-f]+u?$", size):
                        n = int(size.rstrip("u"), 16)
                    elif re.match(r"^\d+u?$", size):
                        n = int(size.rstrip("u"))
                    seq.append(("b", offs[dst], n if n is not None else size, m.group(2)[:24], loop)); handled = True
        depth += l.count("{") - l.count("}")
        while loops and depth <= loops[-1][0]:
            loops.pop()
    return seq


def render(seq):
    out = []
    for kind, o, sz, val, loop in seq:
        s = "%s@%d" % (SZ.get(sz, "bytes[%s]" % sz) if kind == "w" else "bytes[%s]" % sz, o)
        if loop:
            s = "{%s}x%s" % (s, loop)
        out.append(s)
    return " ".join(out)
