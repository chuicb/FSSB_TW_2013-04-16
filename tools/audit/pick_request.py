"""A proposal writes a group, not its number. Separate virtual calls from a delivery assumption."""

from itertools import product
from math import atan2, tau

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, sites, slot, string
from opening_toss import permitted
from passing_probe import CHAR, hx, slots
from pick_probe import document
from step_probe import reals
from step_relay import first
from step_spatial import diff, fmt, vec

TABLES = {
    'pick-request': 'F local phase P836 kind last no C1500 C1509 C1764 v26 effect94DDA0',
    'pick-who': 'layer op F M136 kind P944 local actor access firstIfCalled',
    'pick-delivery': 'F mode2 flag687C I6744 flag69B0 sendVA hostDirect returnIfHost logic',
    'pick-aim': 'player ball dx dz v40',
    'pick-origin': 'no flag68D8 found readOrigin callVA initial dt C1880',
}


def request(pair, flag, no, last, *, access=True, phase=1, blocked=False, kind=1, mode=0):
    accepted = bool(access and (phase == 1 or blocked))
    effect = bool(accepted and kind == 1 and mode == 262146 and no in (4, 5, 6) and last)
    return (23 if accepted else pair[0], pair[1], 0 if accepted else flag, accepted, effect)


def aim(player, ball):
    x, _, z = diff(vec(player), vec(ball))
    require(x != 0 or z != 0, 'coincident XZ excluded')
    a = single(atan2(x, z))
    return single(a + single(tau)) if a < 0 else a


def outward(f, mode2=False, flag=False, active=False, local=False):
    if mode2 or flag and active:
        return None
    return 0xA1A999 if f & 0x2F or local else 0xA1A9C6


def inward(f, local):
    if f & 0x2F:
        return 0xA57973, 2
    if not local:
        return 0xA57A55, None
    if f == 16:
        return 0xA57A1C, 3
    return None, None


def origin(no, flag, found):
    if not flag:
        return 0x4E2838
    return 0x4E27E6 if not found or no in (4, 5, 6, 9, 10) else None


def verify(c):
    slots(c, CHAR, {40: 0x47CCC0})
    for layer, vt, writer in (
        ('Game', 0xA25300, 0xA1B740),
        ('GamePractice', 0x989D30, 0x9912B0),
        ('GamePlayGround', 0x979E30, 0xA1B740),
    ):
        slot(c, layer, 26, writer)
        slot(c, layer, 27, 0xA1BA90)
        slot(c, layer, 63, vt)
    instructions(
        c,
        {
            0x4E193E: 'call 0x5813c0',
            0x4E1948: 'jne 0x4e194f',
            0x4E194A: 'jmp 0x4e1ae3',
            0x4E1958: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4E1961: 'jne 0x4e1984',
            0x4E196C: 'cmp dword ptr [ecx + 0x80], 1',
            0x4E1973: 'jne 0x4e1982',
            0x4E1978: 'mov dword ptr [edx + 0x5dc], 0x17',
            0x4E1987: 'mov dword ptr [eax + 0x5dc], 0x17',
            0x4E199A: 'cmp dword ptr [edx + 0x80], 1',
            0x4E19A1: 'je 0x4e19bc',
            0x4E19AC: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4E19B5: 'jne 0x4e19bc',
            0x4E19B7: 'jmp 0x4e1ae3',
            0x4E19BF: 'mov dword ptr [eax + 0x6e4], 0',
            0x4E19E1: 'mov eax, dword ptr [edx + 0x8c]',
            0x4E19E7: 'call eax',
            0x4E1A06: 'mov eax, dword ptr [edx + 0xa0]',
            0x4E1A0C: 'call eax',
            0x4E1A0E: 'fstp dword ptr [ebp - 0xc]',
            0x4E1A14: 'add ecx, 0x4bc',
            0x4E1A1A: 'sub esp, 0xc',
            0x4E1A21: 'mov dword ptr [edx], eax',
            0x4E1A26: 'mov dword ptr [edx + 4], eax',
            0x4E1A2C: 'mov dword ptr [edx + 8], ecx',
            0x4E1A2F: 'mov edx, dword ptr [ebp + 0x10]',
            0x4E1A32: 'push edx',
            0x4E1A33: 'movzx eax, byte ptr [ebp + 0xc]',
            0x4E1A37: 'push eax',
            0x4E1A38: 'mov ecx, dword ptr [ebp + 8]',
            0x4E1A3B: 'push ecx',
            0x4E1A3F: 'mov eax, dword ptr [edx + 0x4e8]',
            0x4E1A45: 'mov ecx, dword ptr [eax]',
            0x4E1A47: 'push ecx',
            0x4E1A4B: 'mov eax, dword ptr [edx + 0x5cc]',
            0x4E1A5C: 'mov eax, dword ptr [edx + 0x68]',
            0x4E1A5F: 'call eax',
            0x4E1A8C: 'cmp dword ptr [eax + 0x568], 1',
            0x4E1A95: 'cmp dword ptr [ebp - 4], 0x40002',
            0x4E1A9E: 'cmp dword ptr [ebp + 8], 0x17',
            0x4E1AA8: 'cmp ecx, 4',
            0x4E1AB1: 'cmp edx, 5',
            0x4E1ABA: 'cmp eax, 6',
            0x4E1ABF: 'cmp dword ptr [ebp + 0x10], 0',
            0x4E1AC3: 'je 0x4e1ae3',
            0x4E1ADE: 'call 0x94dda0',
        },
    )
    instructions(
        c,
        {
            0x47CCCF: 'fsubr dword ptr [eax + 0x4bc]',
            0x47CCD5: 'fstp dword ptr [ebp - 0xc]',
            0x47CCDE: 'fsubr dword ptr [ecx + 0x4c4]',
            0x47CCE4: 'fstp dword ptr [ebp - 8]',
            0x47CCF9: 'call 0xfe0ea4',
            0x47CD01: 'fstp dword ptr [ebp - 0x14]',
            0x47CD0D: 'fcomp qword ptr [0x111e340]',
            0x47CD18: 'jp 0x47cd26',
            0x47CD1D: 'fadd qword ptr [0x107dd58]',
            0x47CD23: 'fstp dword ptr [ebp - 4]',
            0xA1B7BD: 'call 0x57b2b0',
            0xA1B7CE: 'movzx eax, byte ptr [edx + 0x88]',
            0xA1B7D7: 'je 0xa1b7eb',
            0xA1B7E2: 'cmp dword ptr [edx + 0x568], 0',
            0xA1B7E9: 'je 0xa1b816',
            0xA1B80E: 'call 0x5807d0',
            0xA1B813: 'mov dword ptr [ebp + 8], eax',
            0x5807DA: 'mov eax, dword ptr [eax + 0x68]',
            0xA1BB0D: 'call 0x57b2b0',
            0xA1BB1E: 'movzx eax, byte ptr [edx + 0x88]',
            0xA1BB27: 'je 0xa1bb3b',
            0xA1BB32: 'cmp dword ptr [edx + 0x568], 0',
            0xA1BB39: 'je 0xa1bb66',
            0xA1BB5E: 'call 0x5807d0',
            0xA1BB63: 'mov dword ptr [ebp + 8], eax',
            0xA1A8DE: 'call 0xa01000',
            0xA1A8E3: 'cmp eax, 2',
            0xA1A8E8: 'jmp 0xa1a9cb',
            0xA1A8ED: 'cmp dword ptr [0x11b687c], 0',
            0xA1A915: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA1A924: 'je 0xa1a92b',
            0xA1A926: 'jmp 0xa1a9cb',
            0xA1A94A: 'add ecx, 0x1278',
            0xA1A956: 'mov eax, dword ptr [edx + 0xc]',
            0xA1A959: 'and eax, 0x2f',
            0xA1A95C: 'jne 0xa1a967',
            0xA1A95E: 'cmp dword ptr [0x11b69b0], 1',
            0xA1A965: 'jne 0xa1a9a3',
            0xA1A983: 'push 0',
            0xA1A999: 'call 0xa4bda0',
            0xA1A9C6: 'call 0xaeefe0',
            0xA4BDD9: 'call 0xc6ee00',
            0xA4BE24: 'call 0xa4be60',
            0xA4BE70: 'cmp dword ptr [0x11b607c], 0',
            0xA4BE79: 'jmp 0xa4c51e',
            0xA4BE9E: 'call 0xc6eff0',
            0xA578EA: 'add ecx, 0x1278',
            0xA578F6: 'mov eax, dword ptr [edx + 0xc]',
            0xA578F9: 'and eax, 0x2f',
            0xA578FC: 'je 0xa5798c',
            0xA57921: 'push 2',
            0xA57943: 'call 0xc6ee00',
            0xA5796D: 'mov eax, dword ptr [edx + 0xfc]',
            0xA57973: 'call eax',
            0xA5798C: 'cmp dword ptr [0x11b69b0], 1',
            0xA57993: 'jne 0xa57a32',
            0xA579B8: 'push 3',
            0xA579EC: 'cmp dword ptr [edx + 0xc], 0x10',
            0xA579F0: 'jne 0xa57a1e',
            0xA57A16: 'mov edx, dword ptr [eax + 0xfc]',
            0xA57A1C: 'call edx',
            0xA57A55: 'call 0xaeee60',
        },
    )
    instructions(
        c,
        {
            0x4E2738: 'cmp dword ptr [0x11b68d8], 0',
            0x4E273F: 'je 0x4e280e',
            0x4E2763: 'call 0x53ab50',
            0x4E276B: 'cmp dword ptr [ebp - 0x10], 0',
            0x4E276F: 'je 0x4e27bc',
            0x4E277B: 'cmp eax, 4',
            0x4E278A: 'cmp edx, 5',
            0x4E2799: 'cmp ecx, 6',
            0x4E27A8: 'cmp eax, 9',
            0x4E27B7: 'cmp edx, 0xa',
            0x4E27BA: 'jne 0x4e280c',
            0x4E27BC: 'push 0x107e5bc',
            0x4E27E6: 'call 0xb3ae20',
            0x4E27F5: 'add ecx, 0x4bc',
            0x4E280E: 'push 0x107e5bc',
            0x4E2838: 'call 0xb3ae20',
            0x4E2847: 'add ecx, 0x4bc',
            0x4E2861: 'fld dword ptr [eax + 0x758]',
            0x4E2867: 'fadd dword ptr [ebp + 8]',
            0x4E286D: 'fstp dword ptr [ecx + 0x758]',
        },
    )
    reals(c, {0x47CD0D: 0, 0x47CD1D: single(tau)})
    require(not sites(c, 0x9912B0, 0x5807D0), 'Practice 1013')
    require(string(c, 0x4E27BC) == string(c, 0x4E280E) == 'ORIGIN', '23 tick position')
    require(not any('0x5e5]' in z for _, _, z in c.asm(0x4E1910)), 'no number write in 4E1910')
    witnesses(
        c,
        {
            206823: '5813C0',
            206825: '836',
            206829: '[32]',
            206835: '441)',
            206837: '[40]',
            206838: '104)',
            206846: '305)',
            206848: '262146',
            206849: '94DDA0',
            161717: 'atan2',
            820606: '1384',
            820609: 'LOBYTE(a2)',
            820692: '1384',
            820695: 'LOBYTE(a2)',
            820196: 'A01000',
            820200: '0x2F',
            820205: 'A4BDA0',
            841079: 'A4BE60',
            841092: '11B607C',
            845389: '0x2F',
            845392: ', 2)',
            845396: '252)',
            845403: ', 3)',
            845406: '16',
            845409: '252)',
            207099: '53AB50',
            207105: '10',
            207109: 'B3AE20',
            207120: 'B3AE20',
            207126: '1880',
        },
    )


def report(c, record, check):
    verify(c)
    for f, local, phase, block, kind, last, no in product(
        (0, 262146), range(2), (1, 5, 9), range(2), range(2), range(2), (1, 4, 6)
    ):
        g, n, flag, ok, fx = request(
            (2, 25), 1, no, last, access=local, phase=phase, blocked=block, kind=kind, mode=f
        )
        record('pick-request', f, local, phase, block, kind, last, no, g, n, flag, int(ok), int(fx))
    for layer, op, f, m, k, extra, local in product(
        ('Game', 'GamePractice', 'GamePlayGround'),
        (1013, 1041),
        (0, 2, 16, 128),
        range(2),
        range(3),
        range(2),
        (2, 7),
    ):
        access = permitted(f, 0, 0, m, k, extra, local == 2)
        key = first(op == 1013 and layer == 'GamePractice', m, k, 2, local)
        record('pick-who', layer, op, f, m, k, extra, local, 2, int(access), key)
    rows = table('F', '69B0', '呼出', '若回到 A57890', 'Logic 鍵')
    for f, q, flag, active, local in product((0, 2, 16, 128, 262146), range(2), range(2), range(2), range(2)):
        out = outward(f, q, flag, active, local)
        back, logic = inward(f, local)
        record('pick-delivery', f, q, flag, active, local, hx(out), int(out == 0xA1A999), hx(back), logic or '')
        if not (q or flag or active) and f in (0, 2, 16):
            rows.append(row(f, local, hx(out), hx(back) or '未見交付', logic or '—'))
    for p in ((0, 0, 6.75), (0, 0, 4.05), (6, 0, 0), (-6, 0, 0)):
        b = vec((0, 0.7984375, 5.950625))
        p = vec(p)
        delta = diff(p, b)
        record('pick-aim', fmt(p), fmt(b), compact(delta[0]), compact(delta[2]), compact(aim(p, b)))
    for n, on, found, t in product((*range(1, 11), 19, 20, 25), range(2), range(2), (0.0, 0.125)):
        call = origin(n, on, found)
        record(
            'pick-origin',
            n,
            on,
            found,
            int(bool(call)),
            hx(call),
            compact(t),
            0.125,
            compact(single(t + 0.125)),
        )
    document(
        'request',
        '4E1910：先改成組 23，號碼卻可能還是 25',
        [
            [
                '## 進函式，和走到層 v26，差兩項檢查',
                '',
                '不論[普通](pick-normal.md)或[撲球](pick-dive.md)，都要 `4E193E → 5813C0(C)` 通過，且 L+128=1 **或** P+836 非零。兩項都過，就算末參數 0 也寫 C+1500=23、C+1764=0。這裡沒寫 +1509、沒排持球、沒改 B 的鍵。`pick-request` 給原 `2:25`、+1764=1，隔離驗證這一站，**不代表所有組合都過得了前一站**。',
                '',
                '1. `4E19E7` 取球，C.v40 `47CCC0` 以 C−B 的 X、Z 算 atan2，負值再加 2πf。`4E1A0E` 只存局部，不是把角度交給 L。',
                '2. `4E1A5F` 交的是 P 首鍵、組、號、末參數、C 的 XYZ。回來之後 C+1384=1、F=262146、組 23 號 4/5/6、末參數非零才另到 `94DDA0`。',
                '3. 若同輪[組分派](pick-gates.md)再讀為 23，`4E2710` 看的是**當時的號**。`11B68D8` 關就從 `ORIGIN` 更新 C+1212；開時要 `53AB50` 回零或號 4/5/6/9/10。最後 `4E286D` 存 `float(C+1880+dt)`。所以剛清零的[第二道窗](pick-quick.md)也可能已加一次。',
            ],
            [
                '## 哪個人的鍵，哪個層接',
                '',
                'L.v26 的 Game 和 GamePlayGround 走 `A1B740`。M+136 非零且查到的 C+1384=0 才保留原鍵，其餘所列分支 `A1B80E → 5807D0` 讀 M+104。GamePractice `9912B0` 用原鍵。v27 的 1041 三層都走 `A1BA90`，也有這道替換。`pick-who` 給原鍵 2、查得人、非回放，access 與若真走到建構用的鍵分列。',
                '',
                '`A1A8D0` 自己還查 `A01000` 不為 2 和 `11B687C`、I+6744 不能同開。都通過才有下表。後兩欄是若 Host 已建構且同模式下進 `A57890` 的分支，不由前欄保證。',
                *rows,
                '',
                '`A1A999 → A4BDA0 → A4BE60` 是本機路，需 `11B607C` 有物件才分派。`F & 0x2F` 非零時回 [Logic 2](room-layers.md) 的 v63；遮罩為零且 `11B69B0=1` 時只見 F=16 交 Logic 3。`A1A9C6 / A57A55` 交另一層介面，[不等於觀察到實際流量](../peer.md)。以下接[欄位比對](pick-relay.md)。',
            ],
        ],
        check,
    )
