#!/usr/bin/env python3
"""Branch-aware C2S/S2C schema extraction.

For every opcode we build a *variant* list:
  [{'cond': None | '<if/else label>', 'fields': [(type, src), ...]}]
Fields are split on the two compression flags (dword_11B6A68 = udpsize packing,
dword_11B696C = same for the gameplay-practice layer).  Everything else that is
a plain `if` with a *different* condition is only recorded as a note.
"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import fnidx

LINES, IDX = fnidx.load()

# ---- primitive sizes -------------------------------------------------------
SIZE = {'i8': 1, 'u8': 1, 'i16': 2, 'u16': 2, 'i32': 4, 'u32': 4, 'f32': 4,
        'guid16': 16, 'bytes': 0}

RD = {'sub_C6F0E0': 'u8', 'sub_C6F320': 'u8', 'sub_C6F140': 'u16',
      'sub_C6F1A0': 'u32', 'sub_C6F200': 'u32', 'sub_C6F260': 'u32',
      'sub_C6F2C0': 'f32', 'sub_C6F080': 'bytes', 'sub_C6F3B0': 'guid16'}
WR = {'sub_C6F530': 'bytes', 'sub_C6F580': 'u16', 'sub_C6F5C0': 'i16',
      'sub_C6F600': 'i16', 'sub_C6F640': 'i8', 'sub_C6F680': 'i8',
      'sub_C6F8C0': 'i8', 'sub_C6F6C0': 'u32', 'sub_C6F700': 'u32',
      'sub_C6F740': 'i32', 'sub_C6F780': 'i32', 'sub_C6F7C0': 'u32',
      'sub_C6F800': 'i32', 'sub_C6F840': 'f32', 'sub_C6F880': 'f32',
      'sub_C6F4C0': None}

FLAG_A = 'dword_11B6A68'
FLAG_B = 'dword_11B696C'
FLAGS = (FLAG_A, FLAG_B)


def balance(s):
    """net brace delta of a C line, ignoring strings/chars"""
    s = re.sub(r'"(\\.|[^"\\])*"', '""', s)
    s = re.sub(r"'(\\.|[^'\\])*'", "''", s)
    return s.count('{') - s.count('}')


def build_alias_map(lines_in_fn):
    """把「陣列變數 + 元素索引」對到真正的元素型別。

    Hex-Rays 常把連續呼叫的讀取結果塞進同一個陣列，例如 S2C 1042：

        unsigned __int16 v8[4];                 // 4 個 u16 = 8 bytes
        sub_C6F140(a1, &v9);                    // 元素 0 -> v9
        sub_C6F140(a1, v8);                     // 元素 1 -> v8[0]
        *a6   = sub_A424B0(v9);
        a6[2] = sub_A424B0(v8[0]);
        *a7   = sub_A424B0(v8[2]);              // <-- v8[2] 是第三次讀取

    只看呼叫行會算成 2 次讀取（少一個 u16），因為 `v8[2]` 的索引不在呼叫行裡。
    這裡掃描整個函式，把 `v8[...]` 出現過的索引找出來，推得真實元素數。
    """
    decl = {}      # name -> (元素大小 bytes, 宣告元素數)
    elems = {}     # name -> 該陣列被用到的最大元素索引
    rx_decl = re.compile(r'^\s*(?:unsigned |signed )?(?:__int8|__int16|char|short|int)\s+'
                         r'(\w+)\s*\[\s*(\d+)\s*\]\s*;')
    for ln in lines_in_fn:
        m = rx_decl.match(ln)
        if m:
            name, n = m.group(1), int(m.group(2))
            base = re.search(r'(char|__int8)\b', ln)
            decl[name] = (1 if base else 2, n)
    if not decl:
        return {}
    for ln in lines_in_fn:
        for name in decl:
            # v8[2] 這種帶索引的用法（排除宣告行本身）
            for m in re.finditer(re.escape(name) + r'\s*\[\s*(\d+)\s*\]', ln):
                if 'BYREF' in ln and '[' in ln and m.start() < ln.find('BYREF'):
                    continue
                elems[name] = max(elems.get(name, 0), int(m.group(1)))
    # 回傳「每個元素佔幾個 primitive」：u16 陣列的一個元素就是一次 u16 讀取
    return {n: (decl[n][0], decl[n][1], elems.get(n, 0)) for n in decl}


def parse_body(addr, prim_map, loop_call):
    """Return list of records:
         ('C', cond, depth)          control statement
         ('P', type, arg, depth, inloop)
    """
    a, b = fnidx.bounds(IDX, addr)
    if a is None:
        return None, None
    sig = LINES[a + 1].strip()
    if sig.startswith('//'):
        sig = LINES[a + 2].strip()
    depth = 0
    recs = []
    loop_stack = []
    fn_lines = LINES[a:b]
    alias = build_alias_map(fn_lines)
    # 統計每個陣列變數在函式裡被當成「讀取目標」幾次（呼叫行等級）
    alias_calls = {}
    _rx_any = re.compile(r'\b(' + '|'.join(list(prim_map) + [loop_call]) + r')\s*\((.*)$')
    for ln in fn_lines:
        mm = _rx_any.search(ln.strip())
        if not mm:
            continue
        tgt = mm.group(2).strip().rstrip('); ,').split(',')[-1].strip()
        am2 = re.match(r'&?(\w+)', tgt)
        if am2 and am2.group(1) in alias:
            alias_calls[am2.group(1)] = alias_calls.get(am2.group(1), 0) + 1
    alt = '|'.join(list(prim_map) + [loop_call])
    rx = re.compile(r'^(?:(?:.*?=\s*)|(?:return\s+))?(' + alt + r')\s*\((.*)$')
    for k in range(a + 1, b):
        raw = LINES[k]
        st = raw.strip()
        if not st or st.startswith('//'):
            continue
        # leading closing braces always dedent first
        while st.startswith('}'):
            depth -= 1
            st = st[1:].strip()
            while loop_stack and depth < loop_stack[-1]:
                loop_stack.pop()
        if not st:
            continue
        if st == '{':
            depth += 1
            continue
        m = rx.match(st)
        if m:
            ty = prim_map.get(m.group(1))
            if ty:
                recs.append(('P', ty, m.group(2).strip()[:70], depth, bool(loop_stack)))
                # 陣列別名修正：若這次讀取的目標是 vX，而 vX[k] 在函式稍後
                # 還有 k>0 的用法（代表還有後續讀取被 Hex-Rays 併進同一陣列），
                # 就補上缺的讀取次數。
                arg = m.group(2).strip().rstrip('); ,')
                target = arg.split(',')[-1].strip()
                am = re.match(r'&?(\w+)', target)
                if am and am.group(1) in alias:
                    _size, _n_decl, maxidx = alias[am.group(1)]
                    # 這個陣列被讀了幾次「呼叫行」？
                    seen = alias_calls.get(am.group(1), 0)
                    # 真正需要的元素數 = max(實際用到的索引+1, 呼叫次數)
                    need = max(maxidx + 1, seen)
                    for _ in range(max(0, need - seen)):
                        recs.append(('P', ty, m.group(2).strip()[:70], depth, bool(loop_stack)))
            depth += balance(st)
            continue
        if re.match(r'^(if|for|while|else|switch|case|do)\b', st):
            head = re.sub(r'\s+', ' ', st)[:120]
            if re.match(r'^(for|while|do)\b', head):
                loop_stack.append(depth)
            elif re.match(r'^else\b', head) and loop_stack and depth < loop_stack[-1]:
                loop_stack.pop()
            recs.append(('C', head, depth))
            depth += balance(st)
            continue
        depth += balance(st)
        if depth < 0:
            depth = 0
    return sig, recs


def is_flag_branch(c):
    return ('if' in c) and any(f in c for f in FLAGS)


def dep(r):
    return r[2] if r[0] == 'C' else r[3]


def split_variants(recs):
    """Split record list on flag branches into variants.

    returns (variants, notes)  variants = [(label, [prims])]"""
    notes = []
    idx = None
    for i, r in enumerate(recs):
        if r[0] == 'C' and is_flag_branch(r[1]):
            idx = i
            break
    if idx is None:
        # still collect loops/conditions as notes
        for r in recs:
            if r[0] == 'C':
                notes.append(shorten(r[1]))
        return [(None, [p for p in recs if p[0] == 'P'])], notes

    d = recs[idx][2]
    cond = recs[idx][1]
    pre = []
    for r in recs[:idx]:
        if r[0] == 'P':
            pre.append(r)
        elif re.match(r'^(if|for|while|switch)', r[1]):
            notes.append(shorten(r[1]))
    bodyA, bodyB = [], []
    cur = 'A'
    seq_after = []
    for r in recs[idx + 1:]:
        if r[0] == 'C':
            if dep(r) == d and re.match(r'^else\b', r[1]):
                cur = 'B'
                continue
            if dep(r) <= d:
                cur = 'after'
            if re.match(r'^(if|for|while|switch)', r[1]):
                notes.append(shorten(r[1]))
            continue
        if dep(r) <= d and cur in ('A', 'B'):
            cur = 'after'
        if cur == 'A':
            bodyA.append(r)
        elif cur == 'B':
            bodyB.append(r)
        else:
            seq_after.append(r)
    variants = []
    nm = '壓縮' if FLAG_A in cond else '壓縮(696C)'
    variants.append((f'{nm}開 ({cond.split("!=")[0].strip()} != 0)', pre + bodyA + seq_after))
    if bodyB:
        variants.append((f'{nm}關 (== 0)', pre + bodyB + seq_after))
    return variants, notes


def shorten(c):
    c = re.sub(r'\s+', ' ', c)
    return c[:100]


def build():
    comp = json.load(open(os.path.join(os.path.dirname(__file__), 'composer_seq.json')))
    recv = json.load(open(os.path.join(os.path.dirname(__file__), 'recv_da.json')))
    byid = {}
    for o in comp:
        try:
            op = int(o['op'])
        except ValueError:
            continue
        byid.setdefault(op, []).append(o)

    out = {}
    for op in sorted(set(byid) | {int(k) for k in recv}):
        ent = {'op': op}
        cs = byid.get(op, [])
        csites = []
        for s_ in cs:
            sig, recs = parse_body(s_['func'], WR, 'sub_C6F4C0')
            if recs is None:
                continue
            vs, notes = split_variants(recs)
            csites.append({'func': s_['func'], 'line': s_['line'], 'sig': sig,
                           'variants': [{'cond': c, 'fields': [(p[1], p[2][:50]) for p in fs]}
                                        for c, fs in vs],
                           'notes': notes})
        if csites:
            ent['c2s'] = csites
        r = recv.get(str(op))
        if r:
            sig, recs = parse_body(r['handler'][4:].upper().rjust(8, '0'), RD, 'sub_C6F080')
            if recs is not None:
                vs, notes = split_variants(recs)
                ent['s2c'] = {'handler': r['handler'], 'sig': sig,
                              'variants': [{'cond': c, 'fields': [(p[1], p[2][:40]) for p in fs]}
                                           for c, fs in vs],
                              'notes': notes}
        out[op] = ent
    return out


if __name__ == '__main__':
    d = build()
    json.dump(d, open(os.path.join(os.path.dirname(__file__), 'spec_fields.json'), 'w'),
              indent=0, ensure_ascii=False)
    print(len(d), 'ops')
    for op in (1000, 1001, 1003, 1007, 1008):
        e = d[op]
        print('---', op)
        for c in e.get('c2s', []):
            for v in c['variants']:
                print('  C2S', c['func'], v['cond'], [t for t, _ in v['fields']])
        s = e.get('s2c')
        if s:
            print('  S2C', s['handler'], s['sig'][:70])
            for v in s['variants']:
                print('    ', v['cond'], [t for t, _ in v['fields']])
