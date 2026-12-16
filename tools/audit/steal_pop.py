"""Three layer side effects. Four table arms. Two non-queue calls both find the first 21:3."""

from itertools import product

import court_queue as cq
from client import BASE, instructions, require, row, table
from creation_ui import witnesses
from opening_probe import direct, sites
from passing_probe import CHAR, hx, indexed, slots
from pick_pop import presence
from pick_receive import READERS as LAYERS
from pick_receive import side, signal
from steal_probe import APPLY, document
from step_receive import READERS

TABLES = {
    'steal-receive': 'layer F value shiftVA arg appendVA',
    'steal-side': 'K arg enabled changed blocked flag604C prev6054 permit face write936 write604C write6054 call6625',
    'steal-pop': 'layer F phase found take callVA remove',
    'steal-apply-sites': 'target caller callVA',
    'steal-stack': 'fn entry callVA index Q width loadVA',
    'steal-interrupt': 'caller callVA first second selected no value',
}
APPLY_AT = {0xA179A0: 0xA18FCD, 0x98D560: 0x98EBD0, 0x52D7C0: 0x52E775, 0xA5EDE0: 0xA60148}
INTERRUPT = {0x4E2E80: 0x4E36EC, 0x5137E0: 0x515592}


def received(layer, f, value):
    require(layer in cq.LAYERS, 'layer')
    if layer == 'Game':
        return (0xA26490 if value == 1 else None, 1009 if value == 1 else None, 0xA264AB)
    if layer == 'GamePlayGround':
        return (0x97AC1E if value else None, -1 if value else None, 0x97AC38)
    if not value:
        return None, None, 0x98AD72
    return (0x98AD3C, 1009, 0x98AD72) if f == 128 else (0x98AD58, -1, 0x98AD72)


def pop(layer, f, phase, found):
    visit, remove = presence(layer, phase, f, found)
    fn = 0x98D560 if layer == 'GamePractice' else 0xA179A0
    return visit, APPLY_AT[fn] if visit and found else None, remove


def interrupt(players):
    return next((k for k, pair in players if pair == (21, 3)), None)


def stack(code, fn, entry):
    if fn == 0x52D7C0:
        i, ptrs = cq.pointer_slots(code, entry)
        i, items = cq.stack_loads(code, i, ptrs)
        require(
            code[i][1:] == ('mov', 'ecx, dword ptr [ebp - 0x418]') and code[i + 1][1:] == ('call', hex(APPLY)),
            'character queue',
        )
        pc = code[i + 1][0]
    else:
        pc, items = cq.payload(code, entry, APPLY)
    require(
        pc == APPLY_AT[fn]
        and [(x, y) for x, y, _ in items] == [(80, 4), (84, 1), (8, 4), (88, 4), (12, 4), (16, 4), (20, 4)],
        hx(pc),
    )
    return items


def verify(c, record):
    slots(c, CHAR, {76: 0x53D100})
    direct(c, 'steal-apply-sites', {APPLY: tuple(sorted((*APPLY_AT.values(), *INTERRUPT.values())))}, record)
    for layer, (fn, *_) in LAYERS.items():
        (start,) = sites(c, fn, 0xA24DB0)
        stop = received(layer, 0, 0)[2]
        require(not any(start < p < stop for p in sites(c, fn, 0x581290)), layer)
    instructions(
        c,
        {
            0xA26464: 'call 0xa24db0',
            0xA2646F: 'cmp dword ptr [ecx + 0x458], 1',
            0xA26476: 'jne 0xa26495',
            0xA26478: 'push 0x3f1',
            0xA26483: 'mov eax, dword ptr [edx + 0x400]',
            0xA26490: 'call 0xa17310',
            0xA264AB: 'call 0x549600',
            0x97ABF5: 'call 0xa24db0',
            0x97AC00: 'cmp dword ptr [eax + 0x458], 0',
            0x97AC07: 'je 0x97ac23',
            0x97AC09: 'push -1',
            0x97AC1E: 'call 0xa17310',
            0x97AC38: 'call 0x549600',
            0x98ACD9: 'call 0xa24db0',
            0x98ACE4: 'cmp dword ptr [edx + 0x458], 0',
            0x98ACEB: 'je 0x98ad5d',
            0x98AD18: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x98AD22: 'jne 0x98ad43',
            0x98AD24: 'push 0x3f1',
            0x98AD3C: 'call 0xa17310',
            0x98AD41: 'jmp 0x98ad5d',
            0x98AD43: 'push -1',
            0x98AD58: 'call 0xa17310',
            0x98AD72: 'call 0x549600',
            0xA175D9: 'cmp dword ptr [ebp + 0xc], 0x3f1',
            0xA175E0: 'je 0xa175f4',
            0xA176E4: 'cmp dword ptr [ebp + 0xc], 0x3f1',
            0xA176EB: 'je 0xa176fa',
            0xA17DEF: 'movzx edx, byte ptr [ecx + 0xa19d94]',
            0xA17DF6: 'jmp dword ptr [edx*4 + 0xa19d04]',
            0xA18FD2: 'jmp 0xa19cd1',
            0xA19CD7: 'add ecx, 0x1c',
            0xA19CDA: 'call 0x549550',
            0x98DA08: 'movzx ecx, byte ptr [eax + 0x98f768]',
            0x98DA0F: 'jmp dword ptr [ecx*4 + 0x98f6e0]',
            0x98EBD5: 'jmp 0x98f6aa',
            0x98F6B0: 'add ecx, 0x1c',
            0x98F6B3: 'call 0x549550',
            0x52D87D: 'movzx ecx, byte ptr [eax + 0x52eed4]',
            0x52D884: 'jmp dword ptr [ecx*4 + 0x52ee60]',
            0x52E77A: 'jmp 0x52ee39',
            0x52EE3F: 'add ecx, 0x4ec',
            0x52EE45: 'call 0x549550',
            0xA5F044: 'movzx eax, byte ptr [edx + 0xa60af0]',
            0xA5F04B: 'jmp dword ptr [eax*4 + 0xa60a70]',
            0xA6014D: 'jmp 0xa60a3a',
            0xA60A40: 'add ecx, 0x28',
            0xA60A43: 'call 0x549550',
            0x4E367E: 'cmp dword ptr [ebp + 8], 0xb',
            0x4E3682: 'jne 0x4e36f1',
            0x4E3684: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x4E3688: 'cmp ecx, 3',
            0x4E368B: 'jne 0x4e36f1',
            0x4E369B: 'mov edx, dword ptr [eax + 0x130]',
            0x4E36A1: 'call edx',
            0x4E36AA: 'je 0x4e36f1',
            0x4E36C1: 'mov eax, dword ptr [edx + 0x8c]',
            0x4E36C7: 'call eax',
            0x4E36DE: 'push 0',
            0x4E36E0: 'push 0',
            0x4E36E2: 'push 4',
            0x4E36E4: 'push 0x15',
            0x4E36E6: 'mov ecx, dword ptr [ebp - 0x28]',
            0x4E36E9: 'mov ecx, dword ptr [ecx + 0x28]',
            0x4E36EC: 'call 0x51e890',
            0x515529: 'movzx eax, byte ptr [ebp + 0xc]',
            0x51552D: 'cmp eax, 0x32',
            0x515530: 'jne 0x5156d6',
            0x515544: 'mov eax, dword ptr [edx + 0x130]',
            0x51554A: 'call eax',
            0x515553: 'je 0x515597',
            0x515567: 'mov eax, dword ptr [edx + 0x8c]',
            0x51556D: 'call eax',
            0x515584: 'push 0',
            0x515586: 'push 0',
            0x515588: 'push 4',
            0x51558A: 'push 0x15',
            0x51558C: 'mov ecx, dword ptr [ebp - 0x40]',
            0x51558F: 'mov ecx, dword ptr [ecx + 0x28]',
            0x515592: 'call 0x51e890',
            0x53D147: 'call 0x57b3c0',
            0x53D158: 'call 0x57b3e0',
            0x53D164: 'je 0x53d19a',
            0x53D16C: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x53D17B: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x53D184: 'cmp dword ptr [ebp - 0x20], 0x15',
            0x53D188: 'jne 0x53d198',
            0x53D18E: 'cmp eax, 3',
            0x53D191: 'jne 0x53d198',
            0x53D193: 'mov eax, dword ptr [ebp - 0xc]',
            0x53D196: 'jmp 0x53d19c',
            0x53D198: 'jmp 0x53d151',
            0x53D19A: 'xor eax, eax',
        },
    )
    witnesses(
        c,
        {
            825322: 'sub_A24DB0(a3, v33 + 256, v33 + 276, (char *)v33 + 1108',
            825323: 'if ( v33[278] == 1 )',
            825324: 'sub_A17310((int)v33, v33[256], 1009);',
            744542: 'sub_A24DB0(',
            744550: 'if ( *(_DWORD *)(this + 1112) != 0 )',
            744551: 'sub_A17310(this, *(_DWORD *)(this + 1024), -1);',
            750981: 'sub_A24DB0(',
            750989: 'if ( *(_DWORD *)(this + 1112) != 0 )',
            750992: 'sub_A17310(this, *(_DWORD *)(this + 1024), 1009);',
            750994: 'sub_A17310(this, *(_DWORD *)(this + 1024), -1);',
            818760: '1013 || a3 == 1011 || a3 == 1009 || a3 == 1003 || a3 == 1016 )',
            818781: '1008 || a3 == 1013 || a3 == 1011 || a3 == 1009 || a3 == 1003 )',
            819483: 'case 0x15:',
            819489: 'sub_51E890(',
            819491: '*(_DWORD *)(v92 + 80),',
            819492: '*(_BYTE *)(v93 + 84),',
            819493: '*(_DWORD *)(v94 + 8),',
            819494: '*(_DWORD *)(v95 + 88),',
            819497: 'v96[5]);',
            752567: 'case 0x15:',
            752573: 'sub_51E890(',
            239111: 'case 0x15:',
            239117: 'sub_51E890(',
            849708: 'case 0x15:',
            849714: 'sub_51E890(',
            207505: 'if ( a2 == 11 && a3 == 3 )',
            207507: 'v63 = (*(int (__thiscall **)(int))(*(_DWORD *)this + 304))(this);',
            207511: 'sub_51E890(*(_DWORD *)(v63 + 40), 21, 4, 0, 0, *v19, v19[1], v19[2]);',
            227970: 'switch ( a3 )',
            228006: 'case 50:',
            228007: 'v30 = (*(int (__thiscall **)(int))(*(_DWORD *)this + 304))(this);',
            228013: 'sub_51E890(*(_DWORD *)(v30 + 40), 21, 4, 0, 0, *v23, v23[1], v23[2]);',
            245999: 'for ( i = sub_57B3C0(v4, (int)v2); i != 0; i = sub_57B3E0(v4, (int)v2) )',
            246001: '+ 1500) == 21 && *(_BYTE *)(*(_DWORD *)(i + 40) + 1509) == 3 )',
            246002: 'return i;',
        },
    )
    require([z for _, m, z in c.asm(APPLY) if m == 'ret'] == ['0x1c'], 'arguments size')
    for start in (0x4E36C9, 0x51556F):
        code = c.asm(c.fn_at(start))
        i = next(i for i, x in enumerate(code) if x[0] == start)
        cq.vector_loads(code[i : i + 8], 'eax', 1212)


def report(c, record, check):
    verify(c, record)
    rows = table('層', 'F', '第五值 0', '1', '2…7', '排入')
    for layer, f in product(cq.LAYERS, (0, 128)):
        saved = []
        for value in range(8):
            pc, arg, append = received(layer, f, value)
            record('steal-receive', layer, f, value, hx(pc), arg, hx(append))
            saved.append(f'{hx(pc)}：{arg}' if pc else '—')
        rows.append(row(layer, f, *saved[:3], hx(append)))
        for phase, found in product((1, 2, 4, 6), (0, 1)):
            visit, call, remove = pop(layer, f, phase, found)
            record('steal-pop', layer, f, phase, found, int(visit), hx(call), int(remove))
    for k, arg, enabled, change, blocked, flag, prev, permit in product(
        (1, 2), (1009, -1), (0, 1), (0, 1), (0, 1), (0, 2), (1013, 1017), (0, 1)
    ):
        changed, new = side(1013, 0, 0, change)
        record(
            'steal-side',
            k,
            arg,
            enabled,
            int(changed),
            blocked,
            flag,
            prev,
            permit,
            *signal(k, arg, enabled, changed, blocked, flag, prev, permit),
        )
        require(changed == change and new == change, 'two teams')
    route = table('所在函式', '索引', '組 21', '呼叫', '佇列')
    for fn, base in zip(APPLY_AT, ('L+28', 'L+28', 'C+1260', '物件+40'), strict=True):
        indexes, tableva, *_ = READERS[fn]
        entry = indexed(c, tableva, c.pe[indexes - BASE + 20])
        pc = APPLY_AT[fn]
        for i, (off, width, load) in enumerate(stack(c.asm(fn), fn, entry), 1):
            record('steal-stack', hx(fn), hx(entry), hx(pc), i, off, width, hx(load))
        route.append(row(hx(fn), hx(indexes), hx(entry), hx(pc), base))
    for (fn, pc), x, y in product(INTERRUPT.items(), (1, 3, 9), (3, 5, 9)):
        key = interrupt(((7, (21, x)), (8, (21, y))))
        record('steal-interrupt', hx(fn), hx(pc), x, y, key, 4 if key else None, 0 if key else None)
    document(
        'pop',
        '交 1009 的三層，與進 51E890 的六處',
        [
            [
                '## 不是每次排入都呼 A17310',
                '',
                '分別列 v63 讀[第五值](steal-relay.md)後的呼址：尾參。沒有那次呼叫也會排。`steal-side` 接[側別更新](pick-receive.md)的主路，舊 L+948=1013、原隊 0，兩隊都查到；1009 和 1013 同在兩串比較內，−1 則否。',
                *rows,
            ],
            [
                '## 佇列四處，不是四次套用',
                '',
                '以組 21 減 1 取 byte，再跳至各自 PE 表項。四處都向 `51E890` 交 **80、84、8、88、12、16、20**，84 只取 byte，依次是組、號、目標、結果、位置。',
                *route,
                '',
                '此處只接前兩列的 v14；前者 Game 和 GamePlayGround 共用。沿[同一條隊首路徑](pick-pop.md)，階段 2、4 不取。其他階段若首鍵查到才套，後移除；查空 Practice 只在 F=128 見到這次移除。`steal-pop` 只取一筆。後兩列是其他物件的呼叫證據，不推同一筆也走。',
            ],
            [
                '## 不經組 21 佇列的兩處',
                '',
                '投籃 `4E2E80` 遇 11:3，以及傳球 `5137E0` 走號 50 的分支，若到達比較且通過，均問 v76。`53D100` 取走訪中第一個當前 **21:3**，不查 C+1424；找得到，就給那人 `21,4,0,0` 和他自己 v35 三分量。`steal-interrupt` 另設鍵 7、8 都在 21 組。',
                '',
                '這兩處解釋了[回應](steal-apply.md)為何認得 4，雖然前面的 `51B390` 不交 4 號。這裡是**第三欄**的 4，不是第五欄結果 4。',
            ],
        ],
        check,
    )
