"""Game.v3 drains input before the player loop. Press and release do not have symmetric gates."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import slot
from passing_probe import CHAR, hx, indexed, slots
from step_probe import document, reals

TABLES = {
    'step-dispatch': 'edge action layerSlot entryVA callVA charSlot set946 route1 route4 route5',
    'step-phases': 'phase action downCall handlerDown upCall handlerUp',
    'step-gates': 'phase action replay2 present G324 P836 C1524 press65 set946 downHandler release66 upHandler',
    'step-space': 'K local type1384 calls541B60 addedRelease clearsCharacter',
}
ACTIONS = (*range(3, 11), 43)
GROUP = (5, 7, 11, 12, 15)


def route(stage, action, down, pending=0):
    """Given Game.v15/16 has reached the character, only for directions or 43."""
    require(action in ACTIONS, 'movement input')
    space = action == 43
    if down:
        if stage == 4 and (space or action <= 6):
            return 0x4D700D if space else 0x4D6FCE
        if stage in GROUP:
            return 0x4D70BE if space else 0x4D70A9
        if stage == 1 and pending not in (42, 43):
            return 0x4D739C if space else 0x4D719F
    else:
        if stage in (*GROUP, 8, 9, 10):
            return 0x4D76B6 if space else 0x4D777C
        if stage in (1, 6):
            return 0x4D77FC if space else 0x4D77DB
    return None


def handler(pc):
    if pc in (0x4D700D, 0x4D70BE, 0x4D739C):
        return 0x4CCB80
    if pc in (0x4D6FCE, 0x4D70A9, 0x4D719F):
        return 0x4C9010
    if pc in (0x4D76B6, 0x4D77FC):
        return 0x4841A0
    return 0x4CA840 if pc is not None else None


def gates(stage, key, replay2, present, ui, blocked, pending):
    active = present and not replay2
    down = active and not ui
    up = active and not blocked
    return (
        int(down),
        int(down and key <= 6),
        handler(route(stage, key, True, pending)) if down and not blocked else None,
        int(up),
        handler(route(stage, key, False)) if up else None,
    )


def space(k, local, kind):
    clear = k == 1 and bool(local)
    return (clear, clear and kind == 1, clear and kind != 1)


def verify(c):
    slot(c, 'Game', 3, 0xA15760)
    slot(c, 'Game', 15, 0xA19E20)
    slot(c, 'Game', 16, 0xA1A3C0)
    slots(c, 0x10B9FCC, {15: 0xB25020})
    slots(c, 0x10BA3D8, {3: 0xB2B0C0, 4: 0xB2B2E0, 9: 0xB2B430})
    slots(c, CHAR, {65: 0x4D6F50, 66: 0x4D75A0, 90: 0x4841A0, 91: 0x4C9010})
    instructions(
        c,
        {
            0xA16179: 'call 0xa1a1e0',
            0xA16347: 'movzx ecx, byte ptr [eax + 0x3bd]',
            0xA1635C: 'movzx eax, byte ptr [edx + 0x3bc]',
            0xA16380: 'fstp dword ptr [edx + 0x3c0]',
            0xA16392: 'fcomp qword ptr [0x107ab58]',
            0xA1639A: 'test ah, 0x41',
            0xA1639D: 'jne 0xa16499',
            0xA16475: 'mov byte ptr [edx + 0x3bc], 1',
            0xA16866: 'mov eax, dword ptr [edx + 0x38]',
            0xA16869: 'call eax',
            0xA16885: 'mov eax, dword ptr [edx + 0x3c]',
            0xA16888: 'call eax',
            0xA1688A: 'mov dword ptr [ebp - 0x20], eax',
            0xA1689C: 'mov eax, dword ptr [edx + 0xc]',
            0xA1689F: 'call eax',
            0xA168A5: 'cmp dword ptr [0x11b69a8], 0',
            0xA168B3: 'call 0xa01000',
            0xA168B8: 'cmp eax, 2',
            0xA168BD: 'mov byte ptr [ebp - 0x15], 1',
            0xA168C1: 'lea ecx, [ebp - 0x30]',
            0xA168CD: 'mov edx, dword ptr [eax + 0x24]',
            0xA168D0: 'call edx',
            0xA168D7: 'je 0xa1691f',
            0xA168DF: 'jne 0xa1691d',
            0xA168E1: 'cmp dword ptr [ebp - 0x30], 1',
            0xA168E7: 'mov edx, dword ptr [ebp - 0x2c]',
            0xA168F9: 'mov eax, dword ptr [edx + 0x3c]',
            0xA168FC: 'call eax',
            0xA16900: 'cmp dword ptr [ebp - 0x30], 2',
            0xA16906: 'mov ecx, dword ptr [ebp - 0x2c]',
            0xA16918: 'mov edx, dword ptr [eax + 0x40]',
            0xA1691B: 'call edx',
            0xA1691D: 'jmp 0xa168c1',
            0xA16A30: 'call 0x57b3c0',
            0xA16A41: 'call 0x57b3e0',
            0xA16A5D: 'mov ecx, dword ptr [eax + 0x28]',
            0xA16A6A: 'mov eax, dword ptr [edx + 0xf8]',
            0xA16A70: 'call eax',
            0xB2B192: 'call 0xb2b1a0',
            0xB2B5A3: 'jae 0xb2caf8',
            0xB2CAFF: 'call 0xb2cb10',
        },
    )
    instructions(
        c,
        {
            0xA19E4A: 'call 0x5807f0',
            0xA19E52: 'cmp dword ptr [ebp - 0xc], 0',
            0xA19E79: 'push 5',
            0xA19E8E: 'mov dl, byte ptr [ecx + 0x144]',
            0xA19E9D: 'je 0xa19ea4',
            0xA19EBF: 'sub edx, 1',
            0xA19EC5: 'cmp dword ptr [ebp - 0x1c], 0x2e',
            0xA19ECE: 'movzx ecx, byte ptr [eax + 0xa1a1a4]',
            0xA19ED5: 'jmp dword ptr [ecx*4 + 0xa1a13c]',
            0xA19EE3: 'mov ecx, dword ptr [eax + 0x28]',
            0xA19EF0: 'mov eax, dword ptr [edx + 0x104]',
            0xA19EF6: 'call eax',
            0xA19F00: 'mov byte ptr [ecx + 0x3b2], 1',
            0xA19F0E: 'mov ecx, dword ptr [eax + 0x28]',
            0xA19F1B: 'mov eax, dword ptr [edx + 0x104]',
            0xA19F21: 'call eax',
            0xA1A112: 'push 0x2b',
            0xA1A11D: 'mov ecx, dword ptr [eax + 0x28]',
            0xA1A122: 'mov eax, dword ptr [edx + 0x104]',
            0xA1A128: 'call eax',
            0xA1A3EA: 'call 0x5807f0',
            0xA1A3F2: 'cmp dword ptr [ebp - 8], 0',
            0xA1A400: 'movzx edx, byte ptr [ecx + 0x344]',
            0xA1A419: 'sub ecx, 1',
            0xA1A41F: 'cmp dword ptr [ebp - 0x10], 0x2b',
            0xA1A428: 'movzx eax, byte ptr [edx + 0xa1a4ec]',
            0xA1A42F: 'jmp dword ptr [eax*4 + 0xa1a4cc]',
            0xA1A43D: 'mov eax, dword ptr [edx + 0x28]',
            0xA1A448: 'mov eax, dword ptr [edx + 0x108]',
            0xA1A44E: 'call eax',
            0x5807FC: 'mov ecx, dword ptr [eax + 0x68]',
            0x580806: 'call 0x5852e0',
            0x580817: 'cmp dword ptr [ebp - 4], 0',
            0x580823: 'cmp ecx, dword ptr [eax + 0x20]',
            0x580834: 'mov eax, dword ptr [edx + 0x10]',
            0xA1A264: 'fld dword ptr [ecx + 0x3c4]',
            0xA1A285: 'fcomp qword ptr [0x111e370]',
            0xA1A29E: 'fstp dword ptr [ecx + 0x3c4]',
            0xA1A361: 'movzx edx, byte ptr [ecx + 0x3b2]',
            0xA1A36F: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA1A378: 'cmp dword ptr [ecx + 0xc], 0',
            0xA1A384: 'cmp dword ptr [eax + 0x568], 0',
            0xA1A393: 'call 0xa2bde0',
            0xA1A39E: 'mov byte ptr [ecx + 0x3b2], 0',
        },
    )
    instructions(
        c,
        {
            0x4D6F70: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4D6F89: 'cmp dword ptr [ecx + 0x80], 4',
            0x4D6F9F: 'sub eax, 3',
            0x4D6FA5: 'cmp dword ptr [ebp - 0x20], 0x28',
            0x4D6FAE: 'movzx edx, byte ptr [ecx + 0x4d7468]',
            0x4D6FB5: 'jmp dword ptr [edx*4 + 0x4d744c]',
            0x4D6FC8: 'mov eax, dword ptr [edx + 0x16c]',
            0x4D6FCE: 'call eax',
            0x4D700D: 'call 0x4ccb80',
            0x4D7020: 'cmp dword ptr [edx + 0x80], 5',
            0x4D7032: 'cmp dword ptr [ecx + 0x80], 0xf',
            0x4D7044: 'cmp dword ptr [eax + 0x80], 7',
            0x4D7056: 'cmp dword ptr [edx + 0x80], 0xc',
            0x4D7068: 'cmp dword ptr [ecx + 0x80], 0xb',
            0x4D707A: 'sub eax, 3',
            0x4D7080: 'cmp dword ptr [ebp - 0x24], 0x38',
            0x4D7089: 'movzx edx, byte ptr [ecx + 0x4d74a4]',
            0x4D7090: 'jmp dword ptr [edx*4 + 0x4d7494]',
            0x4D70A3: 'mov eax, dword ptr [edx + 0x16c]',
            0x4D70A9: 'call eax',
            0x4D70BE: 'call 0x4ccb80',
            0x4D70D1: 'cmp dword ptr [eax + 0x80], 1',
            0x4D70FD: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4D7106: 'cmp dword ptr [ebp - 8], 2',
            0x4D7115: 'call 0x486f40',
            0x4D711D: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x4D7129: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x4D7140: 'sub eax, 0xb',
            0x4D7146: 'cmp dword ptr [ebp - 0x28], 0x30',
            0x4D714A: 'ja 0x4d715d',
            0x4D714F: 'movzx edx, byte ptr [ecx + 0x4d7568]',
            0x4D7156: 'jmp dword ptr [edx*4 + 0x4d74e0]',
            0x4D715D: 'cmp dword ptr [ebp + 8], 3',
            0x4D7187: 'cmp dword ptr [ebp + 8], 0xa',
            0x4D7199: 'mov eax, dword ptr [edx + 0x16c]',
            0x4D719F: 'call eax',
            0x4D739C: 'call 0x4ccb80',
            0x4D7448: 'ret 4',
        },
    )
    instructions(
        c,
        {
            0x4D75FA: 'movzx ecx, byte ptr [eax + 0x344]',
            0x4D7613: 'cmp dword ptr [eax + 0x80], 7',
            0x4D7629: 'cmp dword ptr [edx + 0x80], 5',
            0x4D763B: 'cmp dword ptr [ecx + 0x80], 0xc',
            0x4D764D: 'cmp dword ptr [eax + 0x80], 0xb',
            0x4D765F: 'cmp dword ptr [edx + 0x80], 9',
            0x4D7671: 'cmp dword ptr [ecx + 0x80], 0xa',
            0x4D7683: 'cmp dword ptr [eax + 0x80], 0xf',
            0x4D7695: 'cmp dword ptr [edx + 0x80], 8',
            0x4D76A2: 'cmp dword ptr [ebp + 8], 0x2b',
            0x4D76B0: 'mov eax, dword ptr [edx + 0x168]',
            0x4D76B6: 'call eax',
            0x4D777C: 'call 0x4ca840',
            0x4D778F: 'cmp dword ptr [edx + 0x80], 1',
            0x4D77A1: 'cmp dword ptr [ecx + 0x80], 6',
            0x4D77B7: 'sub eax, 0xb',
            0x4D77BD: 'cmp dword ptr [ebp - 8], 0x20',
            0x4D77C1: 'ja 0x4d77d4',
            0x4D77C6: 'movzx edx, byte ptr [ecx + 0x4d78f4]',
            0x4D77CD: 'jmp dword ptr [edx*4 + 0x4d78c8]',
            0x4D77DB: 'call 0x4ca840',
            0x4D77F6: 'mov edx, dword ptr [eax + 0x168]',
            0x4D77FC: 'call edx',
            0x4CCBA8: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4CCBB1: 'cmp dword ptr [ebp - 0xc], 1',
            0x4CCBDA: 'call 0x5813c0',
            0x4CCCB7: 'mov eax, dword ptr [edx + 0xec]',
            0x4CCCBD: 'call eax',
            0x4CCCBF: 'push 0x2b',
            0x4CCCC4: 'call 0x541b60',
            0x541B6C: 'cmp dword ptr [eax + 0x568], 1',
            0x541BE2: 'mov edx, dword ptr [eax + 0x10]',
            0x541BE5: 'call edx',
            0x541BFD: 'mov byte ptr [eax + 0x974], 0',
        },
    )
    reals(c, {0xA16392: 4, 0xA1A285: 10})
    witnesses(
        c,
        {
            818467: '+ 60',
            818472: '(*(_DWORD *)v82 + 36))(v82, &v78) != 0',
            818478: '(*(void (__thiscall **)(int, int))(*(_DWORD *)a1 + 60))(a1, v79);',
            818482: '(*(void (__thiscall **)(int, int))(*(_DWORD *)a1 + 64))(a1, v79);',
            818511: '+ 248',
            819897: '324',
            819907: '946',
            819971: '43',
            820015: '16',
            820020: '946',
            820048: '836',
            820071: '264',
            202143: '@<st0>',
            202206: '!= 43',
            202397: '128',
            202437: '360',
            197693: '0x2Bu',
            248189: '16',
            248194: '2420',
        },
    )
    for key in ACTIONS:
        require(
            indexed(c, 0x4D744C, key - 3, 0x4D7468)
            == (0x4D700A if key == 43 else 0x4D6FBC if key <= 6 else 0x4D7012),
            'phase4',
        )
        require(indexed(c, 0x4D7494, key - 3, 0x4D74A4) == (0x4D70BB if key == 43 else 0x4D7097), 'phase5')
    require(
        indexed(c, 0x4D74E0, 32, 0x4D7568) == 0x4D7399 and indexed(c, 0x4D78C8, 32, 0x4D78F4) == 0x4D77E5,
        'phase1 Space',
    )


def report(c, record, check):
    verify(c)
    rows = []
    for edge, key in product((1, 2), ACTIONS):
        press = edge == 1
        base, remap = (0xA1A13C, 0xA1A1A4) if press else (0xA1A4CC, 0xA1A4EC)
        entry = indexed(c, base, key - 1, remap)
        expect, call = (0xA1A436, 0xA1A44E)
        if press:
            expect, call = (
                (0xA1A112, 0xA1A128)
                if key == 43
                else (0xA19EFD, 0xA19F21)
                if key <= 6
                else (0xA19EDC, 0xA19EF6)
            )
        require(entry == expect, hx(entry))
        handlers = [hx(handler(route(p, key, press))) for p in (1, 4, 5)]
        record(
            'step-dispatch',
            edge,
            key,
            14 + edge,
            hx(entry),
            hx(call),
            64 + edge,
            int(press and key <= 6),
            *handlers,
        )
        if key in (3, 7, 43):
            rows.append(row('按' if press else '放', key, hx(call), 64 + edge, *[h or '—' for h in handlers]))
    for stage, key in product(range(16), ACTIONS):
        calls = []
        for down in (True, False):
            v = route(stage, key, down)
            calls.extend((hx(v), hx(handler(v))))
        record('step-phases', stage, key, *calls)
    for args in product((1, 4, 5), (3, 7, 43), *([range(2)] * 4), (0, 42, 43)):
        a, b, d, u, e = gates(*args)
        record('step-gates', *args, a, b, hx(d), u, hx(e))
    for args in product(range(3), range(2), range(3)):
        record('step-space', *args, *map(int, space(*args)))
    document(
        'dispatch',
        '一輪先取按放通知，才逐員更新',
        [
            [
                '## Game.v3 → L.v15／16 → 角色 v65／66',
                '',
                '`A15760` L818466–818511，限走到這段的 Game。若 +957 非零、+956 零且 +960 加 dt 後 **大於 4**，走另一支。這裡先 L.v14，再問系統 v15 得 U；`A1689F` 呼 U.v3(dt)，`A168D0` 反覆呼 [U.v9](step-keys.md) 取兩個 DWORD，直到回零。若 `11B69A8` 非零且 `A01000` 回 2，仍讀、**不分派**。否則第一欄 1 交 `A168FC`，2 交 `A1691B`，傳第二欄。直到這輪讀完才到 `A16A30 / 41` 枚舉玩家，`A16A70` 交 P+40 的 v62。',
                '',
                'L.v15 `A19E20` 與 v16 `A1A3C0` 都先用 `5807F0` 找管理物件 +104 對應的 P。按下看 Game 介面 G+324；放開反而查 P+836。下表給 P 存在、這兩旗皆零、C+1524 非 42／43，方向 3 代表 3…6，7 代表 7…10。末三欄是角色方法調去的**下一函式**，不是保證動作。',
                *table('緣', '號', '交角色 VA', '槽', '階段 1', '階段 4', '階段 5'),
                *rows,
                '',
                '例如 G+324=1、P+836=0，仍能交放開。反過來能進 v65，卻會在 `4D6F70` 受阻。階段 1 的 K=2 先 `486F40(0)`，再看 C+1524；放開沒有這一關。`4D6F50` 的 `@<st0>` 不是第二個堆疊整數，結尾 `ret 4`。',
                '',
                '按下 3…6 還在 `A19F00` 寫 L+946，7…10 直接走預設支。早於這輪輸入的 `A16179 → A1A1E0` 另依模式累 +964，**大於 10** 歸零；找到人時讀這個 byte，F=16 或 F=0 且 C+1384=0 也可到 `A2BDE0`，之後清 +946。它不是即時朝向。',
            ],
            [
                '## 43 的兩條路',
                '',
                '直接分派只到 `4CCB80`。K=1 且 `5813C0` 通過時，即使裡面另問 L.v59 的條件不成立，仍可到 `541B60(43)`。C+1384=1 時呼 U.v4，清 U+75 又排一筆放開；其他值則清 C+2420+43。放開 43 交 C.v90。',
                '',
                '另一條是每員更新較後面由 `4842E0` 問 43 是否仍按著及目前有沒有方向。不能把按鍵事件直接當加速成功。`step-gates` 只列已取到某一筆時的分派，不模擬新排入的通知。其他邏輯層的讀取迴圈不套用這張表。',
            ],
        ],
        check,
    )
