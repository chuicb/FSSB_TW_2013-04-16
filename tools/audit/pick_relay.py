"""Compare the two ways of reading group 23. Static field provenance; no I/O or packet construction."""

import court_queue as cq
import peer
from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import compact
from passing_precision import value, word
from passing_probe import hx
from passing_relay import calls, host_fields
from pick_probe import document
from step_spatial import fmt, vec

TABLES = {
    'pick-links': 'op layer slot callVA composer host reader readVA appendVA count0 count1',
    'pick-fields': 'op short index label kind arg gameLine gameVA practiceLine practiceVA inLine inVA local inOut outLine outVA rxArg delta readLine readVA store Q width',
    'pick-position': 'label short player host Q12 xf zf xzSame',
}
LINKS = {1013: cq.Action((23,), 26, 0x4E1A5F, 0x4E1AF0), 1041: cq.Action((23,), 27, 0x4A227E, 0x4E1AF0)}
DATA = {1013: (0xA1B740, 0x9912B0, 0xA1B970, 0xA56980), 1041: (0xA1BA90, 0xA1BA90, 0xA1BCA0, 0xA57020)}
LABELS = {0: '鍵', 80: '組', 84: '號', 88: '第四值', 12: 'X', 20: 'Z', 16: '補零 Y'}


def coordinates(position, short):
    x, _, z = vec(position)
    if not short:
        return x, 0.0, z
    return value(word(x)), 0.0, value(word(z))


def verify(c):
    instructions(
        c,
        {
            0xA1B775: 'push 0x3f5',
            0xA1B780: 'call 0xc6f3e0',
            0xA1B816: 'cmp dword ptr [0x11b6a68], 0',
            0xA1B830: 'call 0x9a7f70',
            0xA1B849: 'call 0x9a7f70',
            0xA1B930: 'call 0xa1a8d0',
            0x9912E5: 'push 0x3f5',
            0x9912F0: 'call 0xc6f3e0',
            0x9912FC: 'cmp dword ptr [0x11b6a68], 0',
            0x991316: 'call 0x9a7f70',
            0x99132F: 'call 0x9a7f70',
            0x991416: 'call 0xa1a8d0',
            0xA4C1AA: 'call 0xa56980',
            0xA569B8: 'call 0xc6eff0',
            0xA569CE: 'call 0xc6f3e0',
            0xA569E3: 'cmp dword ptr [0x11b6a68], 0',
            0xA56A60: 'call 0xa424b0',
            0xA56A87: 'call 0xa424b0',
            0xA56E7D: 'cmp dword ptr [0x11b6a68], 0',
            0xA56EEC: 'call 0x9a7f70',
            0xA56F35: 'call 0x9a7f70',
            0xA56FE3: 'call 0xa57890',
            0xA1B979: 'cmp dword ptr [0x11b6a68], 0',
            0xA1B9E4: 'call 0xa424b0',
            0xA1B9EC: 'fstp dword ptr [eax]',
            0xA1B9FE: 'call 0xa424b0',
            0xA1BA06: 'fstp dword ptr [eax + 8]',
            0xA1BA56: 'movzx ecx, byte ptr [ebp - 4]',
            0xA1BA5D: 'mov dword ptr [edx], ecx',
            0xA1BA5F: 'movzx eax, byte ptr [ebp - 1]',
            0xA1BA66: 'mov dword ptr [ecx], eax',
            0xA1BA68: 'movzx edx, byte ptr [ebp - 2]',
            0xA1BA6F: 'mov dword ptr [eax], edx',
            0xA1BA74: 'mov dl, byte ptr [ebp - 3]',
            0xA1BA77: 'mov byte ptr [ecx], dl',
            0xA1BA7C: 'fldz',
            0xA1BA7E: 'fstp dword ptr [eax + 4]',
            0xA1BA84: 'ret 0x18',
        },
    )
    instructions(
        c,
        {
            0xA1BAC5: 'push 0x411',
            0xA1BAD0: 'call 0xc6f3e0',
            0xA1BB66: 'cmp dword ptr [0x11b6a68], 0',
            0xA1BB80: 'call 0x9a7f70',
            0xA1BB99: 'call 0x9a7f70',
            0xA1BC60: 'call 0xa1a8d0',
            0xA4C1BE: 'call 0xa57020',
            0xA5706E: 'call 0xc6f3e0',
            0xA57083: 'cmp dword ptr [0x11b6a68], 0',
            0xA570F4: 'call 0xa424b0',
            0xA5711B: 'call 0xa424b0',
            0xA57178: 'cmp dword ptr [0x11b6a68], 0',
            0xA571D7: 'call 0x9a7f70',
            0xA57220: 'call 0x9a7f70',
            0xA572BE: 'call 0xa57890',
            0xA1BCA9: 'cmp dword ptr [0x11b6a68], 0',
            0xA1BD04: 'call 0xa424b0',
            0xA1BD0C: 'fstp dword ptr [edx]',
            0xA1BD1E: 'call 0xa424b0',
            0xA1BD26: 'fstp dword ptr [edx + 8]',
            0xA1BD6A: 'movzx edx, byte ptr [ebp - 4]',
            0xA1BD71: 'mov dword ptr [eax], edx',
            0xA1BD73: 'movzx ecx, byte ptr [ebp - 2]',
            0xA1BD7A: 'mov dword ptr [edx], ecx',
            0xA1BD7F: 'mov cl, byte ptr [ebp - 3]',
            0xA1BD82: 'mov byte ptr [eax], cl',
            0xA1BD87: 'fldz',
            0xA1BD89: 'fstp dword ptr [edx + 4]',
            0xA1BD8F: 'ret 0x14',
        },
    )
    witnesses(
        c,
        {
            820602: '1013',
            753513: '1013',
            820618: 'a5',
            820631: 'A1A8D0',
            753535: 'A1A8D0',
            820688: '1041',
            820715: 'A1A8D0',
            841126: '1013',
            841127: 'A56980',
            841195: '1041',
            841196: 'A57020',
            845024: 'v21',
            845045: 'v21 = 0',
            845124: 'v21',
            845189: '0.0',
            845203: 'v13[0]',
            845208: 'A57890',
            820667: 'v9',
            820668: 'v12',
            820671: '0.0',
            820749: 'v10[0]',
            820751: '0.0',
        },
    )


def fields(c, op, on, offsets, record):
    names = (0, 80, 84, 88, 12, 20, 16) if op == 1013 else (0, 80, 84, 12, 20, 16)
    return compare_fields(c, op, DATA[op], on, offsets, names, LABELS, 'pick-fields', record)


def compare_fields(c, op, functions, on, offsets, names, labels, output, record):
    """Actions with leading unsigned bytes followed by X,Z (Y explicitly restored to zero)."""
    game, practice, reader, host = functions
    main, other, back, local = (cq.mode_lines(c, f, on) for f in functions)
    tx, alt = list(cq.writes(main)), list(cq.writes(other))
    received = list(cq.outputs(back))
    before, after = host_fields(local)
    require(names[-3:] == (12, 20, 16), 'XZ and Y=0')
    kinds = 'b' * (len(names) - 3) + ('ww' if on else 'ff')
    require(
        len(received) == len(names) and len(kinds) == len(tx) == len(alt) == len(before) == len(after), str(op)
    )
    pcs = []
    for f, group in (
        (game, peer.WRITE),
        (practice, peer.WRITE),
        (host, peer.READ),
        (host, peer.WRITE),
        (reader, peer.READ),
    ):
        seen = calls(c, f, on, group)
        require(''.join(group[t] for _, t in seen) == kinds, hx(f))
        pcs.append([hx(pc) for pc, _ in seen])
    result = []
    for i, (off, (kind, arg, delta, read, store)) in enumerate(zip(names, received, strict=True)):
        require(offsets[arg] + 4 * delta == off, 'Q offset')
        label = labels[off]
        if off == 16:
            require(kind == 'zero' and delta == 1 and read is None, 'Y')
            source = ('',) * 11
            site = ''
        else:
            t, a, line = tx[i]
            r, p, second = alt[i]
            require(
                a == p == f'a{i + 2 + int(off == 20)}' and t == r == kinds[i] == kind == before[i].kind, label
            )
            start, end = before[i], after[i]
            g, pr, h1, h2, site = (v[i] for v in pcs)
            source = a, line, g, second, pr, start.line, h1, start.name, end.name, end.line, h2
        record(
            output,
            op,
            on,
            i + 1,
            label,
            kind,
            *source,
            arg,
            delta,
            read,
            site,
            store,
            off,
            1 if off == 84 else 4,
        )
        if not on:
            result.append(row(op, label, source[0] or '—', source[7] or '—', arg, delta, off, store))
    return result, sum(peer.WIDTHS[k] for k in kinds)


def report(c, rx, tx, record, check):
    verify(c)
    rows = table('編號', '欄', '建立', 'Host 局部', '讀回', '分量', 'Q+', '存放行')
    links = table('編號', '層', 'v槽', '建立', 'Host', '讀回', '排入')
    for op, action in LINKS.items():
        cq.layer_call(c, action)
        w, p, r, h, _, queued = cq.endpoints(c, op, action, rx, tx, shared=op == 1041)
        require((w, p, r, h) == DATA[op], str(op))
        sizes = []
        for on in (0, 1):
            sub, size = fields(c, op, on, queued[0][0], record)
            rows.extend(sub)
            sizes.append(size)
        for layer, writer, (_, pc, put) in zip(cq.LAYERS, (w, w, p), queued, strict=True):
            links.append(row(op, layer, action.slot, hx(writer), hx(h), hx(pc), hx(put)))
            record(
                'pick-links',
                op,
                layer,
                action.slot,
                hx(action.example),
                hx(writer),
                hx(h),
                hx(r),
                hx(pc),
                hx(put),
                *sizes,
            )
    positions = table('例', '短值', 'C 提供', 'Host 內', '再讀回')
    for name, point in (
        ('2', (0, 0, 6.75)),
        ('7 取近似', (0, 0, 5.950625)),
        ('極小', (1.66e-7, 2.0, -0.006)),
        ('偏移', (-1.1, 0.5, 6.370125)),
    ):
        for short in (0, 1):
            p = vec(point)
            once = coordinates(p, short)
            twice = coordinates(once, short)
            record(
                'pick-position',
                name,
                short,
                fmt(p),
                fmt(once),
                fmt(twice),
                compact(once[0]),
                compact(once[2]),
                int(once == twice),
            )
            positions.append(row(name, short, fmt(p), fmt(once), fmt(twice)))
    document(
        'relay',
        '1013 和 1041 都能交組 23，只有一個寫 Q+88',
        [
            [
                '## 從兩個虛呼查到同一佇列',
                '',
                '依[層分派](pick-request.md)、C 的實參和 PE 的輸出指標交叉查。1013 取球提案；1041 是[另一次 23:9](pick-quick.md)。列各層的 v63 內讀回點與 `549600` 追加點，不推交付時間。',
                *links,
            ],
            [
                '## 排入前的 Q 以 L+1024 為首',
                '',
                '第一值是[建立時可能已換過的鍵](pick-request.md)。下表列 `11B6A68` 關，`pick-fields` 另列開，交叉核對兩個方向的讀寫種類、局部來源和所有呼叫點。**同局部不表示同值**，`A56980` 可改 v21。Q+84 寫 1 B，其餘列出欄在 Q 各佔 4 B；不是傳輸寬度。',
                *rows,
                '',
                '兩條路都沒有傳角色 Y。`A1B970` 先存第四值再存組號，`A1BCA0` 沒寫 Q+88，**不是寫 0**。組 23 的消化仍會再看號，不是按原訊息編號切兩支。見[取列](pick-pop.md)。',
            ],
            [
                '## 高度被補零，平面兩欄則看精度',
                '',
                '開啟時兩次取 [A424B0 和 9A7F70](passing-precision.md) 的結果，不是一般半精度。例子只查數值、同一開關、範圍內，Host 不重選位置。',
                *positions,
                '',
                '這是**人的座標**，不是[球的位置](pick-ground.md)。改讀回精度不會回頭改掉已做完的那次測距；如果動作被套用，才影響後面的位置輸入。',
            ],
        ],
        check,
    )
