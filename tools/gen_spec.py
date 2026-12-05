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
WR = {'sub_C6F530': 'bytes', 'sub_C6F580': 'u16', 'sub_C6F5C0': 'u16',
      # 注意：這些寫入函式在組語裡只有「寫幾個 byte」，**不區分有號/無號**
      # （sub_C6F680 / sub_C6F8C0 都是 `mov byte ptr`）。先前標成 i8 是臆測，
      # 已改成 u8 —— 網路協定的 id / 狀態欄位幾乎都是無號。
      # 同理 sub_C6F5C0 / sub_C6F600 是 word，標成 i16 也只是「暫定」。
      'sub_C6F600': 'u16', 'sub_C6F640': 'u8', 'sub_C6F680': 'u8',
      'sub_C6F8C0': 'u8', 'sub_C6F6C0': 'u32', 'sub_C6F700': 'u32',
      'sub_C6F740': 'i32', 'sub_C6F780': 'i32', 'sub_C6F7C0': 'u32',
      'sub_C6F800': 'i32', 'sub_C6F840': 'f32', 'sub_C6F880': 'f32',
      'sub_C6F4C0': None}

# 委派寫入函式：某些 handler 不直接呼叫 sub_C6Fxxx，而是把整個封包的
# 欄位寫入交給另一個函式（例如 6708 的送出端 sub_A15760 → sub_A39B30）。
# 這些函式本身才是真正的欄位序列所在。
# 以 **opcode** 為 key（不是函式名）：同一個函式可能同時組多個封包，
# 例如 00A15760 除了 6708 還組了 20005 的 `sub_C6F800(TickCount)`。
# 只有在確定「這個 op 的欄位全在委派函式裡」時才登記。
DELEGATE_WR = {
    6708: 'sub_A39B30',   # sub_A15760 → sub_A39B30（41 欄位、158 bytes）
}

FLAG_A = 'dword_11B6A68'
FLAG_B = 'dword_11B696C'
FLAGS = (FLAG_A, FLAG_B)


def balance(s):
    """net brace delta of a C line, ignoring strings/chars"""
    s = re.sub(r'"(\\.|[^"\\])*"', '""', s)
    s = re.sub(r"'(\\.|[^'\\])*'", "''", s)
    return s.count('{') - s.count('}')


def parse_delegated(op, addr, prim_map):
    """若這個 op 的欄位是交給委派函式寫的，回傳那個函式名。"""
    want = DELEGATE_WR.get(op)
    if not want:
        return None
    a, b = fnidx.bounds(IDX, addr)
    if a is None:
        return None
    for k in range(a + 1, b):
        if LINES[k].strip().startswith(want + '('):
            return want
    return None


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
            # 若這個函式只是「觸發點」、把欄位寫入交給委派函式，就用委派者的序列
            deleg = parse_delegated(op, s_['func'], WR)
            # DELEGATE_WR 的 key 是 `sub_A39B30` 這種形式；fnidx 需要
            # 8 位、大寫、無 `sub_` 前綴的位址（A39B30 只有 7 位 → 會查不到）。
            target = (deleg[4:].upper().rjust(8, '0')) if deleg else s_['func']
            sig, recs = parse_body(target, WR, 'sub_C6F4C0')
            if recs is None:
                continue
            if deleg:
                sig = f'{s_["sig"]} → {deleg}'
                # 委派函式的欄位常常整齊地放在一個「前提條件」裡
                # （sub_A39B30 全部在 `if (*(this+136) != 0)` 內），
                # split_variants 會把它當成條件分支而得到空的 c2s。
                # 這種情況直接取全部 P 記錄當單一變體。
                prs = [p for p in recs if p[0] == 'P']
                if prs:
                    # 注意：這裡取的是「全部 P 記錄」，包含條件尾段。
                    # 對 6708 而言 `if (*(this+136) != 0)` 幾乎恆真，
                    # 所以實務上就是 158 bytes（與 S2C 讀取端完全對稱）。
                    # 組語 check_sizes 給的候選 [158, ...] 也支持這點。
                    vs = [(None, prs)]
                    notes = [shorten(r[1]) for r in recs if r[0] == 'C']
                    csites.append({'func': s_['func'], 'line': s_['line'], 'sig': sig,
                                   'variants': [{'cond': c, 'fields': [(p[1], p[2][:50]) for p in fs]}
                                                for c, fs in vs],
                                   'notes': notes})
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
