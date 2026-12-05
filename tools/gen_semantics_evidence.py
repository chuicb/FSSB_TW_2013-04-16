#!/usr/bin/env python3
"""從每個 C2S handler 內引用的**字串常數**反推語意 → `tools/semantics_evidence.json`

## 為什麼字串是最強的線索

原版的 debug log 與 UI 訊息都寫死在程式裡。一個 handler 裡出現
`"Goal Blocked..!!"`，幾乎就直接說明那個 opcode 在做什麼。
這比猜欄位型別可靠得多。

## 作法是連同「被呼叫的 helper」一起掃

很多 handler 自己不印字串，而是呼叫 `sub_B333C0(...)` 之類的記錄函式。
所以這裡掃兩層：handler 本體 + 它直接呼叫的函式。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fnidx

HERE = os.path.dirname(os.path.abspath(__file__))
END = re.compile(r'^//----- \(')
# C 字串常數（跳過格式字串裡的 %% 之類）
STR = re.compile(r'"((?:[^"\\]|\\.){2,80})"')
CALL = re.compile(r'\b(sub_[0-9A-F]{6,8})\(')

# 明顯是雜訊的字串
NOISE = re.compile(r'^(%|\.|\\|^\s*$)')


def split_funcs(lines):
    out, cur, addr = {}, None, None
    for ln in lines:
        if END.match(ln):
            if cur is not None:
                out[addr] = cur
            addr = re.search(r'\((\w+)\)', ln).group(1).upper()
            cur = []
            continue
        if cur is not None:
            cur.append(ln)
    if cur is not None:
        out[addr] = cur
    return out


def strings_in(body):
    got = []
    for ln in body:
        st = ln.strip()
        if st.startswith('//'):
            continue
        for m in STR.finditer(ln):
            s = m.group(1)
            if NOISE.match(s):
                continue
            # 排除 "sprite_xxx" / "textrect_xxx" 這類資源名（不是語意）
            if re.match(r'^[a-z_]+$', s) and '_' in s:
                continue
            got.append(s)
    return got


def main():
    lines, _ = fnidx.load()
    funcs = split_funcs(lines)
    dispatch = json.load(open(os.path.join(HERE, 'dispatch_final.json')))
    handlers = dispatch['00A4BE60']

    out = {}
    for h in handlers:
        op, fn = h['op'], h['handler']
        addr = fn[4:].upper().rjust(8, '0') if fn.startswith('sub_') else fn.upper()
        body = funcs.get(addr)
        if body is None:
            out[str(op)] = {'handler': fn, 'error': 'not found'}
            continue
        direct = strings_in(body)
        # 一層 helper
        helpers = {}
        for ln in body:
            for m in CALL.finditer(ln):
                h2 = m.group(1)[4:].upper().rjust(8, '0')
                if h2 == addr or h2 in helpers:
                    continue
                b2 = funcs.get(h2)
                if b2:
                    s2 = strings_in(b2)
                    if s2:
                        helpers[m.group(1)] = s2
        out[str(op)] = {
            'handler': fn,
            'strings': sorted(set(direct)),
            'helpers': helpers,
            'calls': sorted({k for k in helpers}),
        }

    json.dump(out, open(os.path.join(HERE, 'semantics_evidence.json'), 'w'),
              indent=1, ensure_ascii=False, sort_keys=True)

    withs = [o for o in out if out[o].get('strings') or out[o].get('helpers')]
    print(f'handler 總數 {len(out)}，其中有字串線索的 {len(withs)} 個')
    for op in sorted(withs, key=int):
        e = out[op]
        s = e['strings'][:3]
        hv = [v for vs in e['helpers'].values() for v in vs][:3]
        print(f'  {op:>6} {e["handler"]:<12} '
              f'{json.dumps(s + hv, ensure_ascii=False)[:110]}')


if __name__ == '__main__':
    main()
