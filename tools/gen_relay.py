#!/usr/bin/env python3
"""從反編譯碼算出「哪些 opcode 會被伺服器轉發給房間」。

判斷依據：`00A4BE60`（收包派發表）裡每個 case 的處理函式是否呼叫
`sub_A57890`（送給房間其他玩家）。這比「handler 存在」精確得多——
例如 1029/1030 在這張表裡**完全沒有 case**（原版直接丟棄），
而 1036/1037 也一樣。

輸出 tools/relay_ops.json：{'relay': [...], 'drop': [...]}
"""
import json, os, re
import fnidx

LINES, IDXLIST = fnidx.load()
# fnidx.load() 回傳的是 [(line, addr), ...]；轉成 dict 方便查
IDX = {a: i for i, a in IDXLIST}
DISPATCH = '00A4BE60'
SEND = 'sub_A57890'


def body(addr, limit=600):
    a = IDX.get(addr.rjust(8, '0'))
    if a is None:
        return None
    depth, started, out = 0, False, []
    for k in range(a, min(a + limit, len(LINES))):
        out.append(LINES[k])
        depth += LINES[k].count('{') - LINES[k].count('}')
        if '{' in LINES[k]:
            started = True
        if started and depth <= 0:
            break
    return out


def cases():
    b = body(DISPATCH, 4000)
    out, depth, started = {}, 0, False
    st = IDX[DISPATCH]
    end = st
    for k in range(st, len(LINES)):
        depth += LINES[k].count('{') - LINES[k].count('}')
        if '{' in LINES[k]:
            started = True
        if started and depth <= 0:
            end = k
            break
    for k in range(st, end):
        m = re.match(r'\s*case (\d+):', LINES[k])
        if not m:
            continue
        for j in range(k + 1, min(k + 4, end)):
            t = LINES[j].strip()
            if t and not t.startswith('case') and t != 'break;':
                out[int(m.group(1))] = t
                break
    return out


def out_opcode(handler):
    """handler 組包時用的 opcode。

    回 `None` 代表沿用收到的 opcode（原版是
    `v2 = sub_C6EFF0(a2); CPacketComposer::ctor(v8, v2)`），
    回數字代表**轉發時會換號**（原版寫死 `ctor(v8, 1231)`）。

    request/responder 配對：1230→1231、1240→1241、1304→1305、6628→6629。
    """
    for ln in handler:
        m = re.search(r'possible_ctor_or_dtor_0\(\s*\w+\s*,\s*(\w+)\s*\)', ln)
        if not m:
            continue
        arg = m.group(1)
        return int(arg) if arg.isdigit() else None
    return None


def main():
    relay, drop, unknown, remap = [], [], [], {}
    for op, call in sorted(cases().items()):
        m = re.search(r'sub_([0-9A-F]+)', call)
        handler = body(m.group(1)) if m else None
        if handler is None:
            unknown.append(op)
        elif any(SEND in x for x in handler):
            relay.append(op)
            o = out_opcode(handler)
            if o is not None and o != op:
                remap[op] = o
        else:
            drop.append(op)
    out = {'relay': relay, 'drop': drop, 'unknown': unknown,
           'remap': remap, 'source': DISPATCH, 'marker': SEND}
    path = os.path.join(os.path.dirname(__file__), 'relay_ops.json')
    json.dump(out, open(path, 'w'), indent=0)
    print(f'relay {len(relay)} / drop {len(drop)} / unknown {len(unknown)} / remap {len(remap)} -> {path}')
    for k, v in remap.items():
        print(f'  {k} -> {v}')


if __name__ == '__main__':
    main()
