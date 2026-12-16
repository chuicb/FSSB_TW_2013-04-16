"""Check all seven physical calls of 4E1AF0, not merely the apparent assignments in the v14 listing."""

from itertools import product

import court_queue as cq
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import direct
from passing_probe import hx, indexed
from pick_probe import document
from step_receive import READERS

TABLES = {
    'pick-calls': 'target caller callVA',
    'pick-stack': 'caller groupVA entryVA arm callVA index loadVA width offset constant',
    'pick-pop': 'layer phase F found no Q88 C1764 choice stageOK take callVA third remove',
}
# group switch, special entry and call (if any), default entry and call
ARMS = {
    0xA179A0: (0xA18541, 0xA1856C, 0xA185DD, 0xA185E7, 0xA18671),
    0x98D560: (0x98E144, 0x98E16F, 0x98E1E0, 0x98E1EA, 0x98E274),
    0x52D7C0: (0x52DE3D, 0x52DE65, 0x52DECA, 0x52DED4, 0x52DF4F),
    0xA5EDE0: (0xA5F77E, None, None, 0xA5F77E, 0xA5F808),
}


def presence(layer, phase, f, found):
    """Common v14 prefix, for one item. True/False for visiting/removing, not for applying."""
    require(layer in cq.LAYERS, 'game layer')
    if phase in (2, 4):
        return False, False
    return True, found or layer != 'GamePractice' or f == 128


def route(layer, phase, f, found, no, q88, old):
    """One item, no update between the presence check and the call. Does not simulate a queue loop."""
    take, remove = presence(layer, phase, f, found)
    if not take or not found:
        return take, take, None, None, None, remove
    practice = layer == 'GamePractice'
    pc = ARMS[0x98D560 if practice else 0xA179A0][2 if no == 9 else 4]
    return True, True, pc, -1 if no == 9 else q88, old if no == 9 else q88, True


def stack(code, entry, pc, nine):
    i, pointers = cq.pointer_slots(code, entry)
    if nine:
        i, vector = cq.stack_loads(code, i, pointers[:1])
        v, op, z = code[i]
        require(op == 'push' and z == '-1', hx(v))
        i, args = cq.stack_loads(code, i + 1, pointers[1:])
        args += [(None, 4, v), *vector]
    else:
        i, args = cq.stack_loads(code, i, pointers)
    if pc in (0x52DECA, 0x52DF4F):
        require(code[i][1:] == ('mov', 'ecx, dword ptr [ebp - 0x418]'), hx(pc))
        i += 1
    else:
        reg = code[i][2].split(',')[0]
        require(code[i + 1][1:] == ('mov', f'ecx, dword ptr [{reg} + 0x28]'), hx(pc))
        i += 2
    require(code[i] == (pc, 'call', '0x4e1af0'), hx(pc))
    require(
        [(off, width) for off, width, _ in args]
        == [(80, 4), (84, 1), (None if nine else 88, 4), (12, 4), (16, 4), (20, 4)],
        'pickup arguments',
    )
    return args


def verify(c, record):
    direct(
        c,
        'pick-calls',
        {0x4E1AF0: (0x52DECA, 0x52DF4F, 0x98E1E0, 0x98E274, 0xA185DD, 0xA18671, 0xA5F808)},
        record,
    )
    instructions(
        c,
        {
            0x5496EE: 'call 0x54ba40',
            0x54BA5D: 'mov ecx, 0x2a',
            0x54BA65: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x549708: 'mov dword ptr [ecx + 0x10], eax',
            0xA17A3E: 'cmp dword ptr [ecx + 0x5c], 0',
            0xA17A5D: 'call 0x9a7d90',
            0xA17AEE: 'call 0x9a7df0',
            0xA17AFA: 'jmp 0xa17a36',
            0xA17B05: 'cmp dword ptr [ecx + 0x80], 2',
            0xA17B0C: 'je 0xa17b1d',
            0xA17B14: 'cmp dword ptr [edx + 0x80], 4',
            0xA17B1B: 'jne 0xa17b22',
            0xA17B1D: 'jmp 0xa19ceb',
            0xA17B2A: 'cmp dword ptr [eax + 0x44], 0',
            0xA17B49: 'add ecx, 0x34',
            0xA17B4C: 'call 0x5494f0',
            0xA17CCD: 'call 0x549550',
            0xA17CD9: 'jmp 0xa17b22',
            0xA17CE6: 'cmp dword ptr [eax + 0x2c], 0',
            0xA17CF2: 'jne 0xa19ceb',
            0xA17D05: 'add ecx, 0x1c',
            0xA17D08: 'call 0x5494f0',
            0xA17D31: 'call 0x57b2b0',
            0xA17D3C: 'cmp dword ptr [ebp - 0x2050], 0',
            0xA17D43: 'jne 0xa17da6',
            0xA17D95: 'call 0x549550',
            0xA17DA1: 'jmp 0xa17cde',
            0xA17DC4: 'mov edx, dword ptr [eax + 0x50]',
            0xA17DD3: 'sub eax, 1',
            0xA17DEF: 'movzx edx, byte ptr [ecx + 0xa19d94]',
            0xA17DF6: 'jmp dword ptr [edx*4 + 0xa19d04]',
            0xA18558: 'mov dl, byte ptr [ecx + 0x54]',
            0xA18561: 'cmp byte ptr [ebp - 0x2598], 9',
            0xA18568: 'je 0xa1856c',
            0xA1856A: 'jmp 0xa185e7',
            0xA185BD: 'push -1',
            0xA185DD: 'call 0x4e1af0',
            0xA1864F: 'mov edx, dword ptr [ecx + 0x58]',
            0xA18671: 'call 0x4e1af0',
            0xA18676: 'jmp 0xa19cd1',
            0xA19CDA: 'call 0x549550',
            0xA19CE6: 'jmp 0xa17cde',
        },
    )
    instructions(
        c,
        {
            0x98D63B: 'cmp dword ptr [ecx + 0x5c], 0',
            0x98D65A: 'call 0x9a7d90',
            0x98D6EB: 'call 0x9a7df0',
            0x98D702: 'cmp dword ptr [ecx + 0x80], 2',
            0x98D709: 'je 0x98d71a',
            0x98D711: 'cmp dword ptr [edx + 0x80], 4',
            0x98D718: 'jne 0x98d71f',
            0x98D71A: 'jmp 0x98f6c4',
            0x98D727: 'cmp dword ptr [eax + 0x44], 0',
            0x98D746: 'add ecx, 0x34',
            0x98D749: 'call 0x5494f0',
            0x98D8CA: 'call 0x549550',
            0x98D8D6: 'jmp 0x98d71f',
            0x98D8E3: 'cmp dword ptr [eax + 0x2c], 0',
            0x98D8EF: 'jne 0x98f6c4',
            0x98D902: 'add ecx, 0x1c',
            0x98D905: 'call 0x5494f0',
            0x98D938: 'call 0x57b2b0',
            0x98D943: 'cmp dword ptr [ebp - 0x2058], 0',
            0x98D94A: 'jne 0x98d9bf',
            0x98D999: 'mov edx, dword ptr [ecx + 0x68]',
            0x98D99C: 'cmp dword ptr [edx + 0xc], 0x80',
            0x98D9A3: 'jne 0x98d9b3',
            0x98D9AE: 'call 0x549550',
            0x98D9BA: 'jmp 0x98d8db',
            0x98D9DD: 'mov ecx, dword ptr [eax + 0x50]',
            0x98D9EC: 'sub edx, 1',
            0x98DA08: 'movzx ecx, byte ptr [eax + 0x98f768]',
            0x98DA0F: 'jmp dword ptr [ecx*4 + 0x98f6e0]',
            0x98E15B: 'mov dl, byte ptr [ecx + 0x54]',
            0x98E164: 'cmp byte ptr [ebp - 0x25a0], 9',
            0x98E16B: 'je 0x98e16f',
            0x98E16D: 'jmp 0x98e1ea',
            0x98E1C0: 'push -1',
            0x98E1E0: 'call 0x4e1af0',
            0x98E252: 'mov edx, dword ptr [ecx + 0x58]',
            0x98E274: 'call 0x4e1af0',
            0x98E279: 'jmp 0x98f6aa',
            0x98F6B3: 'call 0x549550',
            0x98F6BF: 'jmp 0x98d8db',
        },
    )
    instructions(
        c,
        {
            0x52D816: 'add ecx, 0x4ec',
            0x52D81C: 'call 0x5494f0',
            0x52D852: 'mov ecx, dword ptr [eax + 0x50]',
            0x52D861: 'sub edx, 1',
            0x52D884: 'jmp dword ptr [ecx*4 + 0x52ee60]',
            0x52DE51: 'mov cl, byte ptr [eax + 0x54]',
            0x52DE5A: 'cmp byte ptr [ebp - 0x424], 9',
            0x52DE61: 'je 0x52de65',
            0x52DE63: 'jmp 0x52ded4',
            0x52DEAD: 'push -1',
            0x52DECA: 'call 0x4e1af0',
            0x52DF30: 'mov eax, dword ptr [edx + 0x58]',
            0x52DF4F: 'call 0x4e1af0',
            0x52EE45: 'call 0x549550',
            0xA5F019: 'mov eax, dword ptr [eax + 0x50]',
            0xA5F028: 'sub ecx, 1',
            0xA5F04B: 'jmp dword ptr [eax*4 + 0xa60a70]',
            0xA5F7E6: 'mov eax, dword ptr [edx + 0x58]',
            0xA5F808: 'call 0x4e1af0',
        },
    )
    witnesses(
        c,
        {
            819102: '9A7D90',
            819118: '128',
            819122: '5494F0',
            819154: '549550',
            819160: '44)',
            819162: '28)',
            819165: '57B2B0',
            819500: '== 9',
            819509: '-1',
            819524: '88)',
            819860: '549550',
            819868: '549550',
            752247: '28)',
            752250: '57B2B0',
            752584: '== 9',
            752593: '-1',
            752608: '88)',
            752898: '549550',
            752906: '128',
            752907: '549550',
            239133: '-1',
            239145: '88)',
            849733: '88)',
        },
    )


def report(c, record, check):
    verify(c, record)
    rows = table('函式', '組 23', '條件', '4E1AF0', '實參來源位移')
    for fn, (start, entry9, pc9, entry, pc) in ARMS.items():
        idx, base, *_ = READERS[fn]
        require(indexed(c, base, 22, idx) == start, hx(fn))
        for special, arm, site in ((True, entry9, pc9), (False, entry, pc)):
            if arm is None:
                continue
            args = stack(c.asm(fn), arm, site, special)
            name = '9' if special else '其餘' if pc9 else '全部'
            for j, (offset, width, load) in enumerate(args, 1):
                record(
                    'pick-stack',
                    hx(fn),
                    hx(start),
                    hx(arm),
                    name,
                    hx(site),
                    j,
                    hx(load),
                    width,
                    offset,
                    -1 if offset is None else '',
                )
            rows.append(
                row(
                    hx(fn),
                    hx(start),
                    name,
                    hx(site),
                    csv('−1 常數' if off is None else off for off, _, _ in args),
                )
            )
    for layer, phase, f, found, no, q, old in product(
        cq.LAYERS, (1, 2, 4, 5, 9), (0, 128), range(2), (4, 9), range(2), range(2)
    ):
        allowed, take, pc, x, effective, pop = route(layer, phase, f, found, no, q, old)
        record(
            'pick-pop',
            layer,
            phase,
            f,
            found,
            no,
            q,
            old,
            effective,
            int(allowed),
            int(take),
            hx(pc),
            x,
            int(pop),
        )
    document(
        'pop',
        '23:9 交 −1，不是沿用同一筆的第四欄',
        [
            [
                '## 三個佇列，不是一次直呼',
                '',
                '三層 v63 都可把 [1013／1041 的 Q](pick-relay.md) 放 L+28。`549600` 的 `54BA40` 複製 42 個 DWORD、168 B。限 Game 與 GamePlayGround 的 `A179A0`，以及 GamePractice 的 `98D560`，進 v14 的時序是：',
                '',
                '1. 先有 [L+76](pick-render.md)；這裡尚未看階段。L+128=2 或 4 就略過下面兩列。不是在此移除它們。',
                '2. L+68 非零先處理 L+52，例如 [6500](restarts.md)。才看 L+44 非零的 L+28。',
                '3. 取 L+28 一項，依首鍵查 P。命中才按元素 +80 減一查組表。走到尾部移除，回頭看 +44。未命中：Game 仍移除；Practice 限 `[L+104]+12` 等於 128 才見移除，否則跳回再查。`pick-pop` 只切一輪，不推長時間結果。',
            ],
            [
                '## 逐一核對七個呼叫',
                '',
                '下表依 `4E1AF0` 參數次序（角色指標以外）。元素 +84 取 byte，其餘取 DWORD，`−1` 是立即數。',
                *rows,
                '',
                '* 前兩個函式：組 23 且號 9 的第三實參**不讀 +88**。若第一筆 `23:4` 寫 C+1764=1，第二筆 `23:9` 用這個 1；若之間已清，讀到的是 0。即使 Q+88 恰好留下別的值也不受影響。見[套用](pick-apply.md)。',
                '* `52D7C0` 的 C+1260 也有特例；`A5EDE0` 的物件 +40 列沒有同樣特例。只比較[另外兩批紀錄](passing-records.md)，不把它們接在前兩個函式後面。',
                '* 上段「第三實參」指 `(組,號,旗,XYZ)`，與 [1013](pick-relay.md) 的 `(鍵,組,號,第四值,X,Z)` 編號不同。下一次 v14 前才排到 L+28 的紀錄不會倒回已完成的取列。',
            ],
        ],
        check,
    )
