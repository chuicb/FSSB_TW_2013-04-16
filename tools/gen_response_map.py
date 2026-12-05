#!/usr/bin/env python3
"""掃出每個 C2S handler 內部組了哪些 S2C opcode → `tools/response_map.json`。

## 作法是數 `CPacketComposer::possible_ctor_or_dtor_0(pkt, N)` 的第二個參數

伺服器要送封包時一定會先建 composer，opcode 就寫死在呼叫點上。
把 handler 函式體內所有這種呼叫的 N 收集起來，就得到
「收到 X 之後，伺服器可能會送出哪些 opcode」。

`sub_A57890(this, pkt, flag)` 的第三個參數是**廣播範圍**，
一併記錄下來（1 = 房間內除自己以外）。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fnidx

HERE = os.path.dirname(os.path.abspath(__file__))
CTOR = re.compile(r'possible_ctor_or_dtor_0\(\s*[^,]+,\s*(\d+)\s*\)')
BROADCAST = re.compile(r'sub_A57890\(\s*this\s*,\s*\w+\s*,\s*(\d+)\s*\)')
CONST_OP = re.compile(r'CPacketComposer::possible_ctor_or_dtor_0\(\s*\w+\s*,\s*(\w+)\s*\)')

# 本體可能不只出現在自己的 `//-----` 段
END = re.compile(r'^//----- \(')


def body_of(lines, idx, addr):
    """回傳 addr 對應函式的行範圍（到下一個 `//-----` 為止）。"""
    a = addr.rjust(8, '0').upper()
    start = None
    for line, ad in idx:
        if ad.rjust(8, '0').upper() == a:
            start = line
            break
    if start is None:
        return None
    out = []
    for ln in lines[start:]:
        if END.match(ln) and len(out) > 0:
            break
        out.append(ln)
    return out


def main():
    lines, idx = fnidx.load()
    dispatch = json.load(open(os.path.join(HERE, 'dispatch_final.json')))
    relay = json.load(open(os.path.join(HERE, 'relay_ops.json')))

    handlers = dispatch['00A4BE60']
    out = {}
    for h in handlers:
        op = h['op']
        fn = h['handler']
        b = body_of(lines, idx, fn[4:] if fn.startswith('sub_') else fn)
        if b is None:
            out[str(op)] = {'handler': fn, 'error': 'body not found'}
            continue
        text = '\n'.join(b)
        sends = sorted({int(x) for x in CTOR.findall(text)})
        sends = [s for s in sends if 1000 <= s <= 7000]
        flags = sorted({int(x) for x in BROADCAST.findall(text)})
        out[str(op)] = {
            'handler': fn,
            'sends': sends,
            'broadcast': flags,
            'relay': op in relay['relay'],
        }

    json.dump(out, open(os.path.join(HERE, 'response_map.json'), 'w'),
              indent=1, ensure_ascii=False, sort_keys=True)

    print(f'{"C2S":>6}  {"handler":<12} {"relay":<5} {"broadcast":<9} sends')
    for op in sorted(out, key=int):
        r = out[op]
        if 'error' in r:
            print(f'{op:>6}  {r["handler"]:<12} ??    {r["error"]}')
            continue
        print(f'{op:>6}  {r["handler"]:<12} {str(r["relay"]):<5} '
              f'{str(r["broadcast"]):<9} {r["sends"]}')


if __name__ == '__main__':
    main()
