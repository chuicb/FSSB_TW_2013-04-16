#!/usr/bin/env python3
"""掃出**客戶端真正送給伺服器的 C2S opcode** → `tools/c2s_map.json`。

## 判準（v2，修正了 v1 的錯誤）

v1 用 `sub_A1A8D0` 當「送出」的判準，**這是錯的**：`sub_A1A8D0` 只是
一個轉送器（dispatcher），依 `dword_11B69B0` 等旗標決定走**伺服器**
還是走 **P2P**：

```c
if ( sub_A01000(...) != 2 && (dword_11B687C == 0 || ... == 0) ) {
  if ( (*(...+4740) & 0x2F) != 0 || dword_11B69B0 == 1 ) {
      (*(...))(...);            // 模式旗標
      sub_A4BDA0(a2);           // ← 真正送給伺服器
  } else {
      sub_C6F4C0((int)a2);
      v5 = sub_C6F920(a2);
      ...
      sub_AEEFE0((int)v3, v4, v5, 1u);   // ← 走 P2P
  }
}
```

而 `sub_A4BDA0(pkt)` 做的事就是 `CPacketDecomposer` + `sub_A4BE60`
（伺服器端 C2S 派發表）。所以**唯一正確的判準是「呼叫端有
`sub_A4BDA0`」**。

v1 因此把 1036/1037/6623/6662/6708 這類**對戰層的 P2P 訊息**
誤判成 C2S，得到「伺服器有 7 個缺口」的假結論。修正後再重掃。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fnidx

HERE = os.path.dirname(os.path.abspath(__file__))
CTOR = re.compile(r'possible_ctor_or_dtor_0\(\s*\w+\s*,\s*(\d+)\s*\)')
# 送出的**唯一入口**是 sub_A1A8D0：它內部依模式旗標分流到
# sub_A4BDA0（伺服器）或 sub_AEEFE0（P2P）。所以判準是「呼叫了
# sub_A1A8D0」，而不是呼叫了其中某一支。
SEND = re.compile(r'\bsub_A1A8D0\(')
# 直接呼叫伺服器入口的（少數路徑不經轉送器）
DIRECT_SERVER = re.compile(r'\bsub_A4BDA0\(')
P2P_SEND = re.compile(r'\bsub_AEEFE0\(')
END = re.compile(r'^//----- \(')


def split_funcs(lines):
    out, cur, addr = [], None, None
    for ln in lines:
        if END.match(ln):
            if cur is not None:
                out.append((addr, cur))
            addr = re.search(r'\((\w+)\)', ln).group(1).upper()
            cur = []
            continue
        if cur is not None:
            cur.append(ln)
    if cur is not None:
        out.append((addr, cur))
    return out


def main():
    lines, _ = fnidx.load()
    funcs = split_funcs(lines)

    server_ops, p2p_ops = {}, {}
    for addr, body in funcs:
        t = '\n'.join(body)
        ops = sorted({int(x) for x in CTOR.findall(t)})
        if not ops:
            continue
        # P2P 專用（完全不經過轉送器）
        if P2P_SEND.search(t) and not SEND.search(t) and not DIRECT_SERVER.search(t):
            for op in ops:
                p2p_ops.setdefault(op, []).append(addr)
            continue
        # 走轉送器或直接走伺服器入口 → 視為會送到伺服器
        if SEND.search(t) or DIRECT_SERVER.search(t):
            for op in ops:
                server_ops.setdefault(op, []).append(addr)

    dispatch = json.load(open(os.path.join(HERE, 'dispatch_final.json')))
    server_cases = {h['op'] for h in dispatch['00A4BE60']}
    client_s2c = {h['op'] for h in dispatch['00A25300']}

    out = {}
    for op in sorted(set(server_ops) | set(p2p_ops)):
        fns = server_ops.get(op, [])
        out[str(op)] = {
            'to_server': bool(fns),
            'to_p2p': op in p2p_ops,
            'senders': fns,
            'p2p_senders': p2p_ops.get(op, []),
            'server_case': op in server_cases,
            'client_case': op in client_s2c,
        }

    json.dump(out, open(os.path.join(HERE, 'c2s_map.json'), 'w'),
              indent=1, ensure_ascii=False, sort_keys=True)

    srv = sorted(o for o in out if out[o]['to_server'])
    p2p = sorted(o for o in out if out[o]['to_p2p'] and not out[o]['to_server'])
    gap = [o for o in srv if not out[o]['server_case']]
    print(f'送給伺服器的 C2S opcode: {len(srv)} 個')
    print(f'  伺服器有 case      : {len(srv) - len(gap)}')
    print(f'  **伺服器無 case**  : {len(gap)} → {gap}')
    print()
    print(f'只走 P2P（不經伺服器）: {len(p2p)} 個 → {p2p}')
    print()
    only = sorted(server_cases - {int(x) for x in srv})
    print(f'伺服器有 case 但找不到送出端: {only}')


if __name__ == '__main__':
    main()
