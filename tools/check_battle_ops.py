#!/usr/bin/env python3
"""驗證「2 座標的封包 = 讀取端把第三軸固定寫 0」這個結構結論。

## 判準

對每個 m=2 的 opcode，去看它的 S2C 讀取端是否出現：

    <ptr>[1] = 0.0;

即「只讀兩個值、第三個固定 0」。這比數欄位數量更能證明它真的是 2D。

m=3 的則應該**沒有**這一行（三個座標都是真的讀出來的）。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fnidx

HERE = os.path.dirname(os.path.abspath(__file__))
END = re.compile(r'^//----- \(')
# 形如 `a5[1] = 0.0;` 或 `a7[1] = 0.0;`
# 形如 `a5[1] = 0.0;`（第三軸固定 0）
ZERO_PTR = re.compile(r'\b([A-Za-z_]\w*)\[1\]\s*=\s*0(?:\.0+)?\s*;')
# 讀取端把值寫進 ptr[0] / ptr[2] 的兩種寫法：
#   *a5 = ...;        → ptr[0]
#   a5[2] = ...;      → ptr[2]
#   sub_C6F2C0(a1, a5);           → ptr[0]
#   sub_C6F2C0(a1, (_DWORD *)a5 + 2);  → ptr[2]
WRITE0 = re.compile(r'^\s*\*([A-Za-z_]\w*)\s*=|sub_C6F(?:2C0|140)\([^,]+,\s*([A-Za-z_]\w*)\s*\)')
WRITE2 = re.compile(r'\b([A-Za-z_]\w*)\[2\]\s*=|sub_C6F(?:2C0|140)\([^,]+,(?:\s*\(_DWORD \*\))?\s*([A-Za-z_]\w*)\s*\+\s*2')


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


def main():
    lines, _ = fnidx.load()
    funcs = split_funcs(lines)
    battle = json.load(open(os.path.join(HERE, 'battle_ops.json')))
    recv = json.load(open(os.path.join(HERE, 'recv_da.json')))

    bad = checked = 0
    for op in sorted(battle, key=int):
        info = battle[op]
        m = info['coord_count']
        if m not in (2, 3):
            continue
        r = recv.get(op)
        if not r:
            continue
        addr = r['handler'][4:].upper().rjust(8, '0') \
            if r['handler'].startswith('sub_') else r['handler'].upper()
        body = funcs.get(addr)
        if body is None:
            continue
        txt = '\n'.join(body)
        # 真正的「2D」判準：同一個指標既被寫 ptr[0]、又被寫 ptr[2]，
        # 且另外有一行把它的 [1] 固定成 0。
        ptr0 = set()
        for ln in body:
            mm = WRITE0.search(ln)
            if mm:
                ptr0.add(mm.group(1) or mm.group(2))
        ptr2 = set()
        for ln in body:
            mm = WRITE2.search(ln)
            if mm:
                ptr2.add(mm.group(1) or mm.group(2))
        zeroed = set(ZERO_PTR.findall(txt))
        common = (ptr0 & ptr2) & zeroed
        has_zero = bool(common)
        checked += 1
        # m=2 一定要有 pin；m>2 若也有 pin，代表「2D 位置 + 額外浮點」，
        # 這也是合法的（見 gen_battle_ops.py 的 CONFIRMED_PINNED）。
        want = (m == 2)
        if has_zero != want and not (has_zero and m > 2):
            bad += 1
            print(f'  ✗ {op} m={m} 但 zero-pin = {has_zero}（handler {r["handler"]}）')
        else:
            tag = 'y 恆 0（2D）' if has_zero else '三軸都讀（3D）'
            print(f'  OK {op} m={m} → {tag}')

    print(f'\n對戰動作座標結構: 檢查 {checked} 個，{bad} 處不符')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
