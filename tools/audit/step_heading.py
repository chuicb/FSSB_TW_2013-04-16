"""Match each v80 angle write to the v79 output for the same character, input, view and branch."""

from itertools import product
from math import cos, pi, sin

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_angle import TABLES as OPENING
from opening_angle import branch, parse
from opening_probe import compact, slot
from opening_toss import TABLE
from passing_probe import slots
from step_probe import document

TABLES = {
    'step-angle-map': OPENING['opening-angle-map'],
    'step-angle': OPENING['opening-angle'],
    'step-heading': 'direction view792 type1384 layout4760 field756 branch write79 units79 write80 units80 different',
    'step-vector': 'units radians x z idealX idealZ',
    'step-view': 'flag687C replay69A8 replayMode K team lookup view792 flag',
}
BASE = (6, 2, 4, 0, 5, 7, 3, 1)


def initial(flag, replay, mode, k, team):
    """A14500: team=None represents a missing lookup, not a team number."""
    lookup = '580850' if flag or replay and mode == 2 else '5807F0'
    other = k in (1, 2) and team not in (None, 0)
    return lookup, 1 + int(other), int(not other)


def heading(direction, view, kind, k, side, slot=79):
    require(slot in (79, 80), 'heading reader')
    b = branch(view, kind, k, side)
    if b is None or not 3 <= direction <= 10:
        return None
    if slot == 79 and b == 6 and direction == 3:
        return 0
    offset = 4 if b in (1, 4, 10) else 2 if b == 7 else 0
    return (BASE[direction - 3] + offset) % 8


def vector(units):
    """Nominal D3DX Y rotation of (0,0,-1,0). Not a claim about the system DLL's rounding."""
    require(units in range(8), 'heading units')
    a = single(units * pi / 4)
    return (single(-sin(a)), 0.0, single(-cos(a)))


def verify(c):
    slot(c, 'Game', 18, 0xA14500)
    for vt, _, turn, _, _ in TABLE:
        slots(c, vt, {79: turn, 80: 0x4D9910})
    instructions(
        c,
        {
            0x4D9952: 'mov edx, dword ptr [ebp + 0xc]',
            0x4D9961: 'sub eax, 3',
            0x4D996A: 'cmp dword ptr [ebp - 0x16c], 7',
            0x4D9971: 'ja 0x4db027',
            0x4D997D: 'jmp dword ptr [ecx*4 + 0x4db0b4]',
            0x4D9990: 'mov ecx, dword ptr [eax + 0x318]',
            0x4D99BE: 'movzx ecx, byte ptr [eax + 0x4db0e8]',
            0x4D99C5: 'jmp dword ptr [ecx*4 + 0x4db0d4]',
            0x4D9A7C: 'cmp eax, 1',
            0x4D9ACA: 'cmp dword ptr [eax + 0x568], 0',
            0x4D9AD1: 'jne 0x4d9aea',
            0x4D9AD9: 'fld dword ptr [0x107ed00]',
            0x4D9ADF: 'fstp dword ptr [ecx + 0x428]',
            0x4DB02D: 'add edx, 0x448',
            0x4DB039: 'add eax, 0x460',
            0x4DB055: 'fld dword ptr [eax + 0x428]',
            0x4DB068: 'call 0xb3bac0',
            0x4DB073: 'add edx, 0x448',
            0x4DB08F: 'add ecx, 0x448',
            0x4D84F7: 'cmp dword ptr [eax + 0x568], 0',
            0x4D84FE: 'jne 0x4d850c',
            0x4D8503: 'fldz',
            0x4D8505: 'fstp dword ptr [ecx]',
            0x4D97AD: 'fld dword ptr [edx]',
            0x4D97BC: 'call 0xb3bac0',
            0xB3BADD: 'fld dword ptr [0x107e6f4]',
            0xB3BAF6: 'call 0xb1a320',
            0xB3BB07: 'call 0xb1a31a',
            0xA1452F: 'cmp dword ptr [0x11b687c], 0',
            0xA14555: 'call 0x580850',
            0xA14562: 'cmp dword ptr [0x11b69a8], 0',
            0xA14595: 'call 0x580850',
            0xA145BA: 'call 0x5807f0',
            0xA145DF: 'call 0x5807f0',
            0xA14626: 'mov dword ptr [eax + 0x318], 1',
            0xA1464F: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA1467D: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA14686: 'cmp dword ptr [ebp - 0x44], 2',
            0xA14695: 'cmp dword ptr [eax + 0x20], 0',
            0xA1469E: 'mov dword ptr [ecx + 0x318], 1',
            0xA146AD: 'mov dword ptr [edx + 0x318], 2',
            0xA146B7: 'mov dword ptr [ebp - 0x14], 0',
            0xA146C3: 'mov dword ptr [eax + 0x318], 1',
            0xA146FF: 'mov edx, dword ptr [ecx + 0x318]',
            0xA14712: 'call 0x5499f0',
        },
    )
    witnesses(
        c,
        {
            202848: '*a4 = 0.0',
            203441: '1064) = 4.712389f',
            203974: '1120',
            203977: 'B3BAC0',
            954415: '-1.0',
            954417: 'D3DXMatrixRotationY',
            954418: 'D3DXVec4Transform',
            817649: '== 2',
            817664: '792',
            817672: '= 2',
            817692: '5499F0',
        },
    )


def report(c, record, check):
    verify(c)
    for flag, replay, mode, k, team in product(range(2), range(2), (1, 2), range(3), (None, 0, 1)):
        record('step-view', flag, replay, mode, k, team, *initial(flag, replay, mode, k, team))
    mismatches = []
    assignments = []
    for d in range(3, 11):
        out = parse(c, d, lambda *_: None)
        saved = parse(c, d, record, slot=80)
        assignments.extend((d, i) for i in out if out[i].units != saved[i].units)
        for v, t, k, side in product(range(1, 13), range(2), (0, 1), range(3)):
            b = branch(v, t, k, side)
            result = []
            for sl, entries in ((79, out), (80, saved)):
                w = entries.get(b)
                u = heading(d, v, t, k, side, sl)
                require(u == (w.units if w else None), 'PE versus closed form')
                result.extend([f'{w.pc:X}' if w else None, u])
            diff = int(result[1] != result[3]) if b is not None else None
            record('step-heading', d, v, t, k, side, b, *result, diff)
            if diff:
                mismatches.append((d, v, t, k, side))
    require(assignments == [(3, 6)] and len(mismatches) == 12, 'only the up/2,4/zero branch differs')
    rows = []
    for u in range(8):
        a = single(u * pi / 4)
        x, _, z = vector(u)
        ideal = (round(-sin(u * pi / 4), 6), round(-cos(u * pi / 4), 6))
        record('step-vector', u, compact(a), compact(x), compact(z), *ideal)
        rows.append(row(u, compact(a), f'{x:.7g}', f'{z:.7g}'))
    document(
        'heading',
        '兩次問 ↑，只有一個角度寫點不同',
        [
            [
                '## v79 取方向，v80 還會改角色朝向',
                '',
                '用[開場的方向分支](opening-angle.md)重解另一個函式 `4D9910`。外層表 `4DB0B4` 要按方向 3…10 查，內層表仍按視角 L+792 查。讀完每個跳表才按控制流程連對應的 C 寫點。兩支各有 **96** 個角度寫點，排除寫區域暫存的 `fstp`。',
                *table('位置', '方向', '視角', 'C+1384', '寫到', 'VA', '弧度', '名義 XZ'),
                row('v79 `4D8360`', '↑ 3', '2 或 4', 0, '傳入指標', '4D8505', 0, '0,−1'),
                row('v80 `4D9910`', '↑ 3', '2 或 4', 0, 'C+1064', '4D9ADF', '4.712389', '1,0'),
                '',
                '只有這一對不同，兩處都走分支 6，無關 K 和 V。按 V=0、1、2 與 K=0、非零舉例，`step-heading` 有 12 列不同。**不是十二個不同的指令**。視角 7 兩支都不寫角度，`different` 空白，仍各自讀指標或角色原值。',
                '',
                '視角不固定。Game.v18 `A14500` 先寫 L+792=1。選 `5807F0` 或 `580850` 查人，K=1、2 且有列、隊欄非零才改 2，另將區域旗改 0；`A14712` 交命令 11。這不是所有[視角寫點](opening-player.md)。V 指系統 v14 所得物件的 +756 **byte**，不是 L+756 分數。',
            ],
            [
                '## 角度單位和實際交付的參數',
                '',
                '`B3BAC0` 以 `(0,0,−1,0)` 作 Y 軸旋轉。下表用給定單精度 φ，代入 `x=−sin φ`、`z=−cos φ` 再存單精度。這是可重算的近似，不假設圖形函式庫的逐位結果。',
                *table('π/4 倍數', 'φ', 'X', 'Z'),
                *rows,
                '',
                '`4D97AD` 讀輸出指標所指的角，v79 本身不在此替角色存新向量。v80 的 `4DB02D / 039` 先把舊 +1096 三值備份到 +1120，再以 +1064 轉換、回寫 +1096。接球片尾使用 v79；不能將 +1064 由 v80 改過的另一路徑套上去。',
            ],
        ],
        check,
    )
