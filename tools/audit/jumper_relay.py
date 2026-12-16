"""Provenance across the Game copies of 1007, not a network implementation."""

from itertools import product

import court_queue as cq
import peer
from client import instructions, require, row, table
from creation_ui import witnesses
from jumper_origin import CENTER
from jumper_probe import document
from opening_probe import census
from passing_filter import enqueue
from passing_precision import value, word
from passing_probe import hx
from passing_queue import gate
from passing_relay import calls, host_fields
from pick_pop import presence
from pick_relay import coordinates
from releases import query_time
from step_spatial import fmt

TABLES = {
    'jumper-hop': 'short field type source originVA txArg gameVA Hread local Hwrite readVA Q applyArg loadVA destination',
    'jumper-time': 'list short center a9 Q12 Q128 slot112',
    'jumper-receive': 'flag687C active local phase player bypass put visit call remove copyBall',
    'jumper-reset': 'no exceptions clear108 resetMore H100 H101 flag65C0 forward',
}
# Sender: Game.v28. Receiver: from A25300 through Game.v14 to the numbered 4E2E80 arguments.
FIELDS = (
    ('P0', 0x49D782, 2, 0, '找人'),
    ('C1524', 0x49D775, 3, 80, 'C1524'),
    ('C1528', 0x49D767, 4, 84, 'C1528'),
    ('C1212', 0x49D751, 5, 12, 'C1212'),
    ('C1220', 0x49D75B, 7, 20, 'C1220'),
    ('時間', 0x49D72A, 9, 128, '不交'),
    ('B1360', 0x49D722, 10, 96, 'B1360'),
    ('B1364', 0x49D70F, 11, 92, 'B1364'),
    ('B1368', 0x49D6FC, 12, 100, 'B1368'),
    ('B1372', 0x49D6E9, 13, 104, 'B1372'),
    ('C1780', 0x49D6D6, 14, 132, 'B1356'),
    ('C1784', 0x49D6C9, 15, 156, 'B1352'),
)


def delivery(enabled, active, local, phase, found):
    bypass, put = enqueue('Game', enabled, active, local)
    visit, remove = presence('Game', phase, 0, found) if put else (False, False)
    applied = visit and found
    return tuple(map(int, (bypass, put, visit, applied, remove, applied and not local)))


def fields(c, short):
    off, reader, append = cq.layout(c, 0xA25300, 0xA1C150)
    require(
        (reader, gate(c, 0xA25300, reader, append), append) == (0xA2601C, 0xA26039, 0xA26060), 'Game filter'
    )
    site, stack = cq.consume(c, 0xA179A0, cq.ACTIONS[1007])
    require(site == 0xA187B0 and off['a6'] == 112 and stack[112][0] == 6 and 128 not in stack, 'Q112 gap')
    tx = list(cq.writes(cq.mode_lines(c, 0xA1BDA0, short)))
    rx = list(cq.outputs(cq.mode_lines(c, 0xA1C150, short)))
    k, arg, delta, _, _ = rx.pop()
    require(k == 'zero' and off[arg] + 4 * delta == 16, 'Y')
    before, after = host_fields(cq.mode_lines(c, 0xA4F950, short))
    kinds = 'bbb' + ('www' if short else 'fff') + 'ibbbbb'
    sites = []
    for fn, ops in (
        (0xA1BDA0, peer.WRITE),
        (0xA4F950, peer.READ),
        (0xA4F950, peer.WRITE),
        (0xA1C150, peer.READ),
    ):
        pcs = calls(c, fn, short, ops)
        require(''.join(ops[t] for _, t in pcs) == kinds, 'PE accessor order')
        sites.append([hx(p) for p, _ in pcs])
    for i, (field, t, r, h, g, kind) in enumerate(zip(FIELDS, tx, rx, before, after, kinds, strict=True), 1):
        source, origin, n, offset, dst = field
        require(
            t[:2] == (kind, f'a{n}') and kind == h.kind == g.kind == r[0] and h.name == g.name, '1007 copies'
        )
        require(off[r[1]] + 4 * r[2] == offset, '1007 Q field')
        a, b, d, e = (pcs[i - 1] for pcs in sites)
        idx, _, va = stack.get(offset, (None, None, None))
        yield (
            i,
            kind,
            source,
            hx(origin),
            t[1],
            a,
            b,
            h.name,
            d,
            e,
            offset,
            'a' + str(idx + 1) if idx else '',
            hx(va),
            dst,
        )


def verify(c):
    action = cq.ACTIONS[1007]
    cq.layer_call(c, action)
    census(c, {0xA4F950: (0xA4C16E,), 0xA1C150: (0x97A7EB, 0x98A834, 0xA2601C)})
    instructions(
        c,
        {
            0x49D6C9: 'mov ecx, dword ptr [eax + 0x6f8]',
            0x49D6D6: 'mov eax, dword ptr [edx + 0x6f4]',
            0x49D6E9: 'mov eax, dword ptr [edx + 0x55c]',
            0x49D6FC: 'mov eax, dword ptr [edx + 0x558]',
            0x49D70F: 'mov eax, dword ptr [edx + 0x554]',
            0x49D722: 'mov eax, dword ptr [edx + 0x550]',
            0x49D72A: 'fld dword ptr [ebp - 0x5c]',
            0x49D737: 'fld dword ptr [ecx + 0x6c0]',
            0x49D746: 'add edx, 0x4bc',
            0x49D751: 'mov ecx, dword ptr [edx]',
            0x49D755: 'mov ecx, dword ptr [edx + 4]',
            0x49D75B: 'mov edx, dword ptr [edx + 8]',
            0x49D767: 'movzx ecx, byte ptr [eax + 0x5f8]',
            0x49D775: 'mov eax, dword ptr [edx + 0x5f4]',
            0x49D782: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x49D7A5: 'mov eax, dword ptr [edx + 0x70]',
            0x49D7A8: 'call eax',
            0xA1BE1D: 'call 0x57b2b0',
            0xA1BE2E: 'movzx eax, byte ptr [edx + 0x88]',
            0xA1BE42: 'cmp dword ptr [edx + 0x568], 0',
            0xA1BE6E: 'call 0x5807d0',
            0xA1BE7C: 'mov dword ptr [ecx + 0x364], 0',
            0xA1BEA9: 'mov ecx, dword ptr [ebp + 0x34]',
            0xA1BEB4: 'call 0x439260',
            0xA1BEC5: 'sub edx, dword ptr [ebp + 0x34]',
            0xA1BECE: 'mov dword ptr [eax + 0x364], edx',
            0xA1BF1C: 'cmp dword ptr [0x11b6a68], 0',
            0xA1BF36: 'call 0x9a7f70',
            0xA1BF4F: 'call 0x9a7f70',
            0xA1BF68: 'call 0x9a7f70',
            0xA4F9AA: 'cmp dword ptr [0x11b6a68], 0',
            0xA4FD7C: 'mov byte ptr [eax + 0x6c], 0',
            0xA4FD87: 'cmp ecx, 0xb',
            0xA5001B: 'jmp 0xa5013f',
            0xA50031: 'call 0xa5b4a0',
            0xA50098: 'mov dword ptr [ecx + 4], 0',
            0xA500B0: 'mov dword ptr [eax + 0x84], 0',
            0xA500C0: 'mov dword ptr [ecx + 0x88], 0',
            0xA500D0: 'mov dword ptr [edx + 0x8c], 0',
            0xA500E0: 'mov dword ptr [eax + 0x80], 0',
            0xA50117: 'mov byte ptr [ecx + 0x64], 0',
            0xA50121: 'mov byte ptr [edx + 0x65], 0',
            0xA50135: 'mov dword ptr [0x11b65c0], 3',
            0xA5014E: 'call 0xa57890',
            0xA48735: 'mov byte ptr [0x11b6083], 0',
            0xA4873E: 'fstp dword ptr [0x11b6094]',
            0xA48744: 'push 0x19d4',
        },
    )
    instructions(
        c,
        {
            0xA253A9: 'cmp dword ptr [0x11b687c], 0',
            0xA2546B: 'cmp dword ptr [0x11b687c], 0',
            0xA2549F: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA26027: 'jne 0xa2604a',
            0xA26039: 'call 0x581290',
            0xA26043: 'je 0xa2604a',
            0xA26045: 'jmp 0xa27b5d',
            0xA26060: 'call 0x549600',
            0xA1C20C: 'call 0xa424b0',
            0xA1C214: 'fstp dword ptr [eax]',
            0xA1C226: 'call 0xa424b0',
            0xA1C22E: 'fstp dword ptr [eax + 8]',
            0xA1C241: 'call 0xa424b0',
            0xA1C249: 'fstp dword ptr [eax]',
            0xA1C32F: 'fstp dword ptr [edx + 4]',
            0x4E2F35: 'mov eax, dword ptr [ebp + 0x24]',
            0x4E2F38: 'mov dword ptr [edx + 0x550], eax',
            0x4E2F4A: 'mov eax, dword ptr [ebp + 0x28]',
            0x4E2F4D: 'mov dword ptr [edx + 0x554], eax',
            0x4E2F5F: 'mov eax, dword ptr [ebp + 0x2c]',
            0x4E2F62: 'mov dword ptr [edx + 0x558], eax',
            0x4E2F74: 'mov eax, dword ptr [ebp + 0x30]',
            0x4E2F77: 'mov dword ptr [edx + 0x55c], eax',
            0x4E2FB3: 'mov eax, dword ptr [ebp + 0x20]',
            0x4E2FB6: 'mov dword ptr [edx + 0x54c], eax',
            0x4E3027: 'mov ecx, dword ptr [ebp + 0x34]',
            0x4E302A: 'mov dword ptr [eax + 0x548], ecx',
        },
    )
    witnesses(
        c,
        {
            820789: ' 136) == 0 || *(_DWORD *)(*(_DWORD *)(v22 + 40) + 1384) != 0 )',
            820793: ':details::UMSFreeVirtualProcessorRoot::GetExecutingProxy(v15);',
            820799: '*(_DWORD *)(this + 868) = sub_439260(v16, a13) - a13;',
            820807: 'v19 = sub_9A7F70(a9);',
            820822: 'sub_C6F880((int)v24, *(float *)&a9);',
            842526: 'sub_C6F5C0((int)v23, v7);',
            842538: 'v15 = sub_A424B0(v7);',
            842613: 'v5 = sub_A5B4A0((_DWORD *)(this + 8), v21);',
            842619: '*(_DWORD *)(v6 + 4) = 0;',
            842628: '*(_BYTE *)(this + 100) = 0;',
            842629: '*(_BYTE *)(this + 101) = 0;',
            842631: 'dword_11B65C0 = 3;',
            842633: 'sub_A57890((_DWORD **)this, (unsigned __int16 *)v23, 1);',
            825083: 'v94 = 0;',
            825087: 'v94 = *(_BYTE *)(v43 + 6744);',
            825301: 'if ( v94 != 0 || !sub_581290((int)v95, v33[256]) )',
            820909: 'a5[1] = 0.0;',
            819376: 'COERCE_INT(*(float *)(v152 + 112)),',
            819378: '*(_DWORD *)(v154 + 96),',
            819382: '*(_DWORD *)(v158 + 156));',
        },
    )


def report(c, play, record, check):
    verify(c)
    exceptions = cq.reset_exceptions(c)
    require(3 not in exceptions and 2 in exceptions, '11:3 resets, 11:2 skips')
    for no in (2, 3, 58, 73, 74):
        skip = no in exceptions
        record(
            'jumper-reset',
            no,
            int(skip),
            1,
            int(not skip),
            '不改' if skip else '0',
            '不改' if skip else '0',
            '不改' if skip else '3',
            'A5014E',
        )
    rows = []
    for short in range(2):
        for args in fields(c, short):
            record('jumper-hop', short, *args)
            if not short:
                j, _, label, _, a, _, _, local, _, _, q, b, _, out = args
                rows.append(row(j, label, a, local, q, b or '—', out))
        for tag, clip in play.items():
            t = query_time(clip.event_time('ShootOut'))
            record(
                'jumper-time',
                tag,
                short,
                fmt(CENTER),
                format(t, '.9g'),
                fmt(coordinates(CENTER, short)),
                format(value(word(t)) if short else t, '.9g'),
                '未寫',
            )
    for args in product(range(2), range(2), range(2), (1, 2, 4), range(2)):
        record('jumper-receive', *args, *delivery(*args))
    document(
        'relay',
        '1007：有傳時間，但不是交給 4E2E80 的那一格',
        [
            [
                '## 從組號選出的欄位',
                '',
                '`49D7A8` 在 [v78 後](jumper-route.md)。L.v28 → `A1BDA0`。Game、F=0、M+104=2、C+1384=1，第一欄取本機鍵 2。組號來自**預定**兩欄。B+1360 是整數，後五欄各一 byte。`jumper-hop` 逐一核對 PE 的四組讀寫順序、C 的局部值以及 Q 的位移。表末 B 四欄限 `5813C0` 假。',
                *table('欄', '來源', 'v28', 'Host', 'Q+', '4E2E80', '去處'),
                *rows,
                '',
                '* Y 沒送，Q+16 補零；C+1728 的 a8 也沒送。第三個實數是查詢秒 a9，**不是球的飛行秒**。11B6A68 的兩支在 Host 各自原欄回寫；短支後面的三個轉換在寫後。`jumper-time` 用[既有精度例](passing-precision.md)算 Q+128；Q+112 未見該讀端寫，v14 卻讀它給 a7。別把未知填成 0 或拿 +128 代入。',
                '* `A2601C → A26060` 之前看 v94（687C 開才讀 I+6744），否則看 `581290`，同鍵通常不入。`jumper-receive` 限已到此分支、非回放、F=0、鍵能在檢查時查到，local 表示與 M+104 相同，player 是**取列時**是否仍找到。v14 階段 2/4 先退。即使同鍵經捷徑入列，`4E2E80` 也未必抄四欄。',
            ],
            [
                '## 11:2 和 11:3 有一項關鍵差異',
                '',
                '先前的 6612 若到 `A48700` 清 6083、6094，並不是得分旗 6081。1007 走 `A4C16E → A4F950`，都清 H+108。`11:2` 在[42 個例外子碼](court-queue.md)中，`11:3` 不在：後者可清節點 +4，還清 H+132/136/140、+128、+100/101 等，**65C0 寫 3**。兩者都到 `A5014E` 回送。這個 3 對[稍後的計分讀取](jumper-score.md)有影響，和球狀態 3 是不同物件。',
            ],
        ],
        check,
    )
