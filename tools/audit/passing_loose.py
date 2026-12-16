"""Recover 5188D0's ten triples from the local-initializer instructions and their nonsequential jump table."""

from math import cos, pi, sin

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, string
from passing_flight import local
from passing_probe import CHAR, document, hx, indexed, literal, slots
from room_probe import at

TABLES = {
    'passing-negative': 'n entry hVA yVA angleVA scale y degrees mark1346',
    'passing-rotation': 'n sender directionX directionZ x y z',
    'passing-loose': 'n origin passInNo callVA height hScale y set1346 enqueueVA',
}


def triples(c):
    data = {}
    code, i = at(c, 0x51891B)
    while code[i][0] < 0x518A09:
        pc, op, _ = code[i]
        _, store, slot = code[i + 1]
        require(op in ('fld1', 'fldz', 'fld') and store == 'fstp' and slot not in data, hx(pc))
        value = literal(c, pc)[3] if op == 'fld' else int(op == 'fld1')
        data[slot] = pc, value
        i += 2
    used = set()
    for n in range(-10, 0):
        entry = indexed(c, 0x518C94, n + 10)
        code, i = at(c, entry)
        values = []
        for j, offset in enumerate((0x84, 0x80, 0x7C)):
            _, op, arg = code[i + 2 * j]
            require(
                op == 'fld' and arg not in used and code[i + 2 * j + 1][1:] == ('fstp', local(offset)),
                hx(entry),
            )
            values.append(data[arg])
            used.add(arg)
        require(code[i + 6][0] == 0x518B46 or code[i + 6][1:] == ('jmp', '0x518b46'), hx(entry))
        yield n, entry, *zip(*values, strict=True)
    require(used == data.keys() - {local(n) for n in (0x84, 0x80, 0x7C)}, 'negative parameter slots')


def rotate(params, direction):
    """Given the x,z result of 487D60; None means that 57B2B0 failed, not zero distance."""
    h, y, deg = params
    if direction is None:
        return 0.0, 0.0, h
    a = single(deg * pi / 180)
    x, z = (single(h * d) for d in direction)
    return turn((x, y, z), a)


def turn(vector, radians):
    """518CC0 rotates the supplied X,Z; it does not itself normalize or convert degrees."""
    x, y, z = vector
    a = single(radians)
    u, v = single(sin(a)), single(cos(a))
    return single(u * z + v * x), y, single(v * z - u * x)


def loose(c, n):
    def value(pc):
        return literal(c, pc)[3]

    if n == 5:
        return '接者', None, None, value(0x518FE6), value(0x518EB9), 0, 0
    if n in (6, 7):
        return 'BALL', 34 + n, 0x5190B1 if n == 6 else 0x519149, None, value(0x519235), value(0x5192A1), 0
    if n == 9:
        return 'BALL', 38, 0x5193F7, None, value(0x5194E3), 0, 0
    require(n == 8, 'reviewed 5…9 only')
    return '接者', None, None, value(0x519748), 1, value(0x51971C), 1


def verify(c):
    instructions(
        c,
        {
            0x518909: 'mov edx, dword ptr [ecx + 0x590]',
            0x518913: 'call 0x57b2b0',
            0x518A0F: 'mov ecx, dword ptr [eax + 0x690]',
            0x518A21: 'add edx, 0xa',
            0x518A2A: 'cmp dword ptr [ebp - 0x138], 9',
            0x518A31: 'ja 0x518b46',
            0x518A3D: 'jmp dword ptr [eax*4 + 0x518c94]',
            0x518B46: 'fld dword ptr [ebp - 0x7c]',
            0x518B49: 'fmul qword ptr [0x111e368]',
            0x518B4F: 'fstp dword ptr [ebp - 0x28]',
            0x518B56: 'je 0x518c2f',
            0x518B79: 'fldz',
            0x518BA7: 'fldz',
            0x518BC3: 'call 0x477f30',
            0x518BCE: 'call 0x487d60',
            0x518BD4: 'fld dword ptr [ebp - 0x84]',
            0x518BEA: 'call 0x487c60',
            0x518C00: 'fld dword ptr [ebp - 0x80]',
            0x518C03: 'fstp dword ptr [ebp - 0x48]',
            0x518C07: 'fld dword ptr [ebp - 0x28]',
            0x518C17: 'call 0x518cc0',
            0x518C2D: 'jmp 0x518c74',
            0x518C2F: 'fldz',
            0x518C37: 'fldz',
            0x518C3F: 'fld1',
            0x518C48: 'fld dword ptr [ebp - 0x84]',
            0x518C5E: 'call 0x487c60',
            0x518CD2: 'call 0xfe0e98',
            0x518CEC: 'call 0xfe0e9e',
            0x518D03: 'fmul dword ptr [eax + 8]',
            0x518D0C: 'fmul dword ptr [ecx]',
            0x518D0E: 'faddp st(1)',
            0x518D10: 'fstp dword ptr [ebp - 0x14]',
            0x518D16: 'fld dword ptr [edx + 4]',
            0x518D22: 'fmul dword ptr [eax]',
            0x518D2A: 'fmul dword ptr [ecx + 8]',
            0x518D2D: 'fsubrp st(1)',
            0x518D2F: 'fstp dword ptr [ebp - 0xc]',
            0x518D94: 'cmp dword ptr [eax + 0x690], 5',
            0x518DE1: 'cmp dword ptr [eax + 0x690], 5',
            0x518EAF: 'call 0x487d60',
            0x518EB9: 'fld dword ptr [0x107a640]',
            0x518FE6: 'fld dword ptr [0x107f4ac]',
            0x518FFA: 'cmp dword ptr [eax + 0x690], 6',
            0x519009: 'cmp dword ptr [ecx + 0x690], 7',
            0x519024: 'mov edx, dword ptr [eax + 0x80]',
            0x519032: 'cmp dword ptr [eax + 0x690], 6',
            0x5190A0: 'push 0x28',
            0x5190B1: 'call 0x534dc0',
            0x519138: 'push 0x29',
            0x519149: 'call 0x534dc0',
            0x51922B: 'call 0x487d60',
            0x519235: 'fld dword ptr [0x107e6f0]',
            0x5192A1: 'fld dword ptr [0x107ddc0]',
            0x51934E: 'fld dword ptr [0x107ddc0]',
            0x519362: 'cmp dword ptr [edx + 0x690], 9',
            0x51937D: 'mov eax, dword ptr [edx + 0x80]',
            0x5193E6: 'push 0x26',
            0x5193F7: 'call 0x534dc0',
            0x5194D9: 'call 0x487d60',
            0x5194E3: 'fld dword ptr [0x107e41c]',
            0x519604: 'mov byte ptr [eax + 0x542], 1',
            0x519717: 'call 0x487d60',
            0x51971C: 'fld dword ptr [0x107f4a0]',
            0x519748: 'fld dword ptr [0x107f4a8]',
            0x519781: 'mov eax, dword ptr [edx + 0xe0]',
            0x5197BB: 'mov eax, dword ptr [edx + 0xdc]',
            0x5197D1: 'call 0x480650',
            0x519F88: 'call 0x5188d0',
            0x519FF4: 'movzx edx, byte ptr [ecx + 0x5e5]',
            0x519FFC: 'push 7',
            0x51A00B: 'call 0x534dc0',
            0x51A021: 'cmp dword ptr [ecx + 0x690], -0xa',
            0x51A028: 'jne 0x51a03d',
            0x51A036: 'mov byte ptr [eax + 0x542], 1',
            0x51A078: 'mov eax, dword ptr [edx + 0xe0]',
            0x51A0BB: 'mov eax, dword ptr [edx + 0xdc]',
            0x51A0D1: 'call 0x480650',
        },
    )
    slots(c, CHAR, {32: 0x47C750, 35: 0x47C800})
    require(literal(c, 0x518B49)[3] == pi / 180, 'radians')
    for ev, node in ((0x51903F, 0x519068), (0x5190D7, 0x519100), (0x519385, 0x5193AE), (0x519F8D, 0x519FB6)):
        require((string(c, ev), string(c, node)) == ('PassIn', 'BALL'), hx(ev))
    witnesses(
        c,
        {
            229718: '1680)',
            229720: '0xFFFFFFF6',
            229773: '0.01745',
            229782: '477F30',
            229788: 'v23',
            229789: '518CC0',
            229796: '487C60',
            229816: 'sin(',
            229817: 'cos(',
            229820: 'v4',
            230076: '534DC0',
            230079: '1346)',
            230090: '480650',
            230113: '1212)',
            230122: '487D60',
            230154: '2.512',
            230165: '0x28u',
            230173: '0x29u',
            230196: '487D60',
            230223: '0.8',
            230231: '0x26u',
            230253: '487D60',
            230283: 'default:',
            230284: '1346)',
            230315: '487D60',
            230321: '2.123',
            230334: '480650',
        },
    )


def report(c, record, check):
    verify(c)
    rows = []
    for n, entry, pcs, params in triples(c):
        record('passing-negative', n, hx(entry), *map(hx, pcs), *map(compact, params), int(n == -10))
        for direction in (None, (0.0, 1.0), (1.0, 0.0), (0.6, -0.8)):
            x, y, z = rotate(params, direction)
            record(
                'passing-rotation',
                n,
                int(direction is not None),
                *(direction or ('', '')),
                *map(compact, (x, y, z)),
            )
            if direction == (0.0, 1.0):
                rows.append(
                    row(
                        n,
                        hx(entry),
                        *map(compact, params[:2]),
                        int(params[2]),
                        f'{x + 0.0:z.4f}',
                        f'{z + 0.0:z.4f}',
                    )
                )
    more = []
    for n in range(5, 10):
        src, no, pc, height, scale, y, mark = loose(c, n)
        record(
            'passing-loose',
            n,
            src,
            no,
            hx(pc),
            compact(height) if height else '',
            compact(scale),
            compact(y),
            mark,
            '5197D1',
        )
        more.append(
            row(n, f'7:{no}' if no else src + ' y=' + compact(height), compact(scale), compact(y), mark)
        )
    document(
        'loose',
        '排入 2 之前：取樣位置與方向的兩套算法',
        [
            [
                '## 負值與十格跳表',
                '',
                '限[PassIn](passing-events.md) 走到 `519F88`，即接者 N<0 且 `11B6858` 非零。B.v56 用當前 `7:接者+1509` 的 `BALL / PassIn` 取樣；B.v55 用 `5188D0` 的結果，N=−10 另設 B+1346。都是**排 2 之前**的呼叫。',
                '',
                '`518A0F` 重新讀接者 +1680，**非照呼叫列的 a3 選**。由 N+10 查 `518C94`。逐筆回讀三個區域變數初值，得到 h、y、θ。用接者 +1424 找到傳者時，從接者指向傳者、y 置零再過 `487D60`，水平分量乘 h 得 X、Z。`518CC0` 回 `(cosθ X + sinθ Z, y, cosθ Z − sinθ X)`。下表以方向 (0,0,1) 代入。',
                *table('N', '入口', 'h', 'y', '角度', '結果 x', '結果 z'),
                *rows,
                '',
                '**找不到傳者**時走 `518C5E`，只有 `(0,0,h)`，不抄表中 y、不轉角。找得到但方向為零是另一回事。',
            ],
            [
                '## N≥5 不是沿用負值表',
                '',
                '以下只列 5…9 且找到傳者。改取接者減傳者的三維差，經 `487D60` 後才改 y。N=8 沒有專用 case，落在 `230283` 的 default（C 行）。最後一欄為是否另寫 1，不是其餘都寫 0。',
                *table('N', '位置來源', '水平係數', '速度 y', '設 B+1346'),
                *more,
                '',
                '例如 N=8，雖然[待播號](passing-receiver.md)可以是 39，這裡**沒有**以 7:39 呼 `534DC0`。計算位置離開 `519748` 時取接者座標並改 y。B.v56 寫 B+1072、v55 寫 B+1144，`5197D1` 才排 2。表中的數字只描述入口，不推出最終落點。',
            ],
        ],
        check,
    )
