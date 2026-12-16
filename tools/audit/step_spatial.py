"""Keep the three-component stores, the horizontal test, and D's follow target distinct."""

from itertools import product
from math import acos, pi, sqrt, tau

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, string
from passing_probe import CHAR, hx, slots
from passing_ranges import neighbor
from step_probe import document, reals
from step_render import D

TABLES = {
    'step-geometry': 'x y z norm2 distance XZ nx ny nz degreesFromX',
    'step-follow': 'dt x y z gap cap limited dx dy dz rotation delta angle',
    'step-character': 'source key nameVA parseVA storeVA offset value',
}
FILE = 'script/character.bml'
ZERO = (0.0, 0.0, 0.0)


def fmt(v):
    return csv(map(compact, v))


def vec(v):
    x, y, z = v
    return single(x), single(y), single(z)


def scale(v, k):
    k = single(k)
    return vec(x * k for x in v)


def plus(u, v):
    return vec(a + b for a, b in zip(u, v, strict=True))


def diff(u, v):
    return vec(a - b for a, b in zip(u, v, strict=True))


def dot(u, v):
    return sum(a * b for a, b in zip(u, v, strict=True))


def length(v):
    return single(sqrt(dot(v, v)))


def unit(v):
    squared = single(dot(v, v))
    return ZERO if squared < 1e-8 else scale(v, 1 / sqrt(squared))


def degrees(u, v):
    d = single(dot(unit(u), unit(v)))
    # No clamp visible between the stored dot and acos. Do not invent a direction on domain error.
    require(-1 <= d <= 1, 'acos outside finite sample')
    return single(single(acos(d)) * 180 / single(pi))


def follow(old, target, speed, dt):
    gap = diff(target, old)
    cap = single(speed) * single(dt)
    if speed > 0 and cap < length(gap):
        return True, plus(old, scale(unit(gap), cap))
    return False, target


def rotation(code, target, speed, dt):
    """D+28 is still a code, return the radians BEFORE the 925270 conversion. No 11/25 exception."""
    old = single(code * tau / 65536)
    delta = single(single(target) - old)
    require(abs(delta) <= 2 * tau, 'follow angle sample')
    if speed <= 0:
        return delta, single(target)
    while delta <= -pi:
        delta = single(delta + single(tau))
    while delta >= pi:
        delta = single(delta - single(tau))
    limit = single(speed) * single(dt)
    return delta, single(old + max(-limit, min(delta, limit)))


def verify(c):
    slots(c, D, {18: 0xB47E40})
    slots(c, CHAR, {35: 0x47C800, 37: 0x47C860})
    instructions(
        c,
        {
            0x487D1C: 'fld dword ptr [eax]',
            0x487D21: 'fmul dword ptr [ecx]',
            0x487D2C: 'fmul dword ptr [eax + 4]',
            0x487D2F: 'faddp st(1)',
            0x487D3A: 'fmul dword ptr [edx + 8]',
            0x487D3D: 'faddp st(1)',
            0x487D42: 'fstp qword ptr [esp]',
            0x487D45: 'call 0xb33bf0',
            0x487D4D: 'fstp dword ptr [ebp - 8]',
            0x487D8F: 'fstp dword ptr [ebp - 4]',
            0x487D95: 'fcomp qword ptr [0x107e460]',
            0x487D9D: 'test ah, 1',
            0x487DA0: 'jne 0x487deb',
            0x487DAB: 'call 0xb33bf0',
            0x487DB5: 'fdivrp st(1)',
            0x487DB7: 'fstp dword ptr [ebp - 8]',
            0x487DBF: 'fmul dword ptr [ebp - 8]',
            0x487DCD: 'fmul dword ptr [ebp - 8]',
            0x487DDC: 'fmul dword ptr [ebp - 8]',
            0x487DF0: 'fstp dword ptr [eax + 8]',
            0x487DF8: 'fstp dword ptr [ecx + 4]',
            0x487E00: 'fstp dword ptr [edx]',
            0xB33BFC: 'call 0xfe0dc0',
            0x53A574: 'call 0x477f30',
            0x53A57B: 'fstp dword ptr [ebp - 8]',
            0x53A581: 'call 0x487d10',
            0x53B6DC: 'call 0x487d60',
            0x53B6E4: 'call 0x487d60',
            0x53B6F0: 'call 0x4cc790',
            0x4CC7A1: 'fmul dword ptr [ecx]',
            0x4CC7AC: 'fmul dword ptr [eax + 4]',
            0x4CC7AF: 'faddp st(1)',
            0x4CC7BA: 'fmul dword ptr [edx + 8]',
            0x4CC7BD: 'faddp st(1)',
            0x4CC7BF: 'fstp dword ptr [ebp - 8]',
            0x53B6F5: 'fstp dword ptr [ebp - 8]',
            0x53B701: 'call 0xfe0eb6',
            0x53B709: 'fstp dword ptr [ebp - 0x20]',
            0x53B715: 'fmul qword ptr [0x107ec60]',
            0x53B71B: 'fdiv qword ptr [0x107ec58]',
            0x53B721: 'fstp dword ptr [ebp - 4]',
        },
    )
    instructions(
        c,
        {
            0x477F41: 'fsubr dword ptr [ecx]',
            0x477F4F: 'fsubr dword ptr [eax + 4]',
            0x477F5E: 'fsubr dword ptr [edx + 8]',
            0x477F6A: 'fstp dword ptr [eax]',
            0x477F72: 'fstp dword ptr [ecx + 4]',
            0x477F7B: 'fstp dword ptr [edx + 8]',
            0x487CC1: 'fadd dword ptr [ecx]',
            0x487CCF: 'fadd dword ptr [eax + 4]',
            0x487CDE: 'fadd dword ptr [edx + 8]',
            0x487CEA: 'fstp dword ptr [eax]',
            0x487CF2: 'fstp dword ptr [ecx + 4]',
            0x487CFB: 'fstp dword ptr [edx + 8]',
            0x47825F: 'fadd dword ptr [ecx]',
            0x478264: 'fstp dword ptr [edx]',
            0x47826F: 'fadd dword ptr [ecx + 4]',
            0x478275: 'fstp dword ptr [edx + 4]',
            0x478281: 'fadd dword ptr [ecx + 8]',
            0x478287: 'fstp dword ptr [edx + 8]',
            0x4E0EBC: 'fmul dword ptr [eax]',
            0x4E0EC7: 'fmul dword ptr [ecx + 4]',
            0x4E0ED3: 'fmul dword ptr [edx + 8]',
            0x4E0EDF: 'fstp dword ptr [eax]',
            0x4E0EE7: 'fstp dword ptr [ecx + 4]',
            0x4E0EF0: 'fstp dword ptr [edx + 8]',
            0x487C6F: 'fmul dword ptr [eax]',
            0x487C7A: 'fmul dword ptr [ecx + 4]',
            0x487C86: 'fmul dword ptr [edx + 8]',
            0x487C92: 'fstp dword ptr [eax]',
            0x487C9A: 'fstp dword ptr [ecx + 4]',
            0x487CA3: 'fstp dword ptr [edx + 8]',
        },
    )
    instructions(
        c,
        {
            0x917A3F: 'call 0x58dfc0',
            0x917A59: 'fstp dword ptr [ecx + 0x1b2c]',
            0x917BA9: 'call 0x58dfc0',
            0x917BC3: 'fstp dword ptr [eax + 0x1b24]',
            0x917D13: 'call 0x58dfc0',
            0x917D2D: 'fstp dword ptr [edx + 0x1b28]',
            0x919FD3: 'mov eax, dword ptr [edx + 0x8c]',
            0x919FD9: 'call eax',
            0x47C80A: 'add eax, 0x4bc',
            0x919FE5: 'call 0x9252d0',
            0x91A002: 'fld dword ptr [edx + 0x1b24]',
            0x91A013: 'jne 0x91a127',
            0x91A024: 'call 0x477f30',
            0x91A02C: 'call 0x487d10',
            0x91A037: 'fld dword ptr [edx + 0x1b24]',
            0x91A03D: 'fmul dword ptr [ebp + 8]',
            0x91A040: 'fcompp',
            0x91A047: 'jp 0x91a127',
            0x91A050: 'call 0x487d60',
            0x91A05E: 'fmul dword ptr [eax + 0x1b24]',
            0x91A064: 'fstp dword ptr [ebp - 0x1ac]',
            0x91A070: 'fmul dword ptr [ebp - 0x70]',
            0x91A07F: 'fmul dword ptr [ebp - 0x6c]',
            0x91A08E: 'fmul dword ptr [ebp - 0x68]',
            0x91A0C1: 'fadd dword ptr [ebp - 0x60]',
            0x91A0D0: 'fadd dword ptr [ebp - 0x5c]',
            0x91A0DF: 'fadd dword ptr [ebp - 0x58]',
            0x91A153: 'mov eax, dword ptr [edx + 0x48]',
            0x91A156: 'call eax',
            0x91A162: 'call 0xb4e0a0',
            0x91A1D5: 'push 0',
            0x91A1F1: 'mov eax, dword ptr [edx + 0x94]',
            0x91A1F7: 'call eax',
            0x47C87B: 'fld dword ptr [ecx + 0x428]',
            0x91A202: 'call 0x925300',
            0x92530C: 'fild dword ptr [eax + 0x1c]',
            0x925311: 'fmul qword ptr [0x111e380]',
            0x925317: 'fdiv qword ptr [0x107dd48]',
            0x91A216: 'fld dword ptr [ecx + 0x1b28]',
            0x91A227: 'jne 0x91a3d4',
            0x91A230: 'fsub dword ptr [ebp - 0x34]',
            0x91A239: 'fcomp qword ptr [0x107dd50]',
            0x91A249: 'fadd qword ptr [0x107dd58]',
            0x91A257: 'fcomp qword ptr [0x111e380]',
            0x91A267: 'fsub qword ptr [0x107dd58]',
            0x91A29B: 'fld dword ptr [edx + 0x1b28]',
            0x91A2A1: 'fmul dword ptr [ebp + 8]',
            0x91A2B1: 'jp 0x91a2be',
            0x91A2DA: 'fmul dword ptr [ebp + 8]',
            0x91A2F4: 'fsubr dword ptr [ebp - 0x34]',
            0x91A300: 'cmp dword ptr [edx + 0x1ae0], 0xb',
            0x91A35C: 'cmp dword ptr [edx + 0x1ae0], 0x19',
            0x91A3E1: 'call 0x925270',
            0x925283: 'fdiv qword ptr [0x111e380]',
            0x925289: 'fdiv qword ptr [0x111e350]',
            0x92528F: 'fmul qword ptr [0x107dd48]',
            0x925295: 'call 0xfe0cf0',
            0x9252C2: 'mov edx, dword ptr [eax + 0x94]',
            0x9252C8: 'call edx',
        },
    )
    reals(
        c,
        {
            0x487D95: 1e-8,
            0x53B715: 180,
            0x53B71B: single(pi),
            0x91A239: -pi,
            0x91A249: single(tau),
            0x91A257: pi,
            0x91A267: single(tau),
            0x925311: pi,
            0x925317: 65536,
            0x925283: pi,
            0x925289: 2,
            0x92528F: 65536,
        },
    )
    witnesses(
        c,
        {
            950385: 'sqrt',
            166808: 'B33BF0',
            166818: '0.00000001',
            245239: 'acos',
            697115: '1739',
            697153: '1737',
            697192: '1738',
            698333: '487D10',
            698357: '72',
            698368: '148',
            698375: '3.14159',
            698408: '925270',
        },
    )


def script(c, sc, record):
    require(
        sc.digests[FILE] == '7715cea550b9a47c07ab0c9fe078fa28fc0e563bd53caf150df52ca0101c55cb',
        'drawing configuration',
    )
    require(string(c, 0x9173F1) + '/' + string(c, 0x917412) == FILE, 'character.bml')
    root = sc.game_config[FILE]
    rows = []
    for name, push, parse, store, offset, x in [
        ('blendIn', 0x917942, 0x917A3F, 0x917A59, 6956, 0.1),
        ('posVel', 0x917A78, 0x917BA9, 0x917BC3, 6948, 6),
        ('angVel', 0x917BE2, 0x917D13, 0x917D2D, 6952, 6),
    ]:
        require(
            root.tag == 'root'
            and string(c, push, True) == f'./root/{name}'
            and float(root.findtext(name)) == x,
            name,
        )
        record('step-character', FILE, name, hx(push), hx(parse), hx(store), offset, compact(single(x)))
        rows.append(row(name, hx(push), hx(parse), hx(store), offset, x))
    return rows


def report(c, sc, record, check):
    verify(c)
    samples = []
    for u in (
        ZERO,
        (3, 4, 0),
        (3, 0, 4),
        (0, 1, 0),
        (-1, 0, 0),
        *((neighbor(0.0001, i), 0, 0) for i in (-1, 0, 1)),
    ):
        v = vec(u)
        flat = length((v[0], 0, v[2]))
        a = degrees((1, 0, 0), v)
        record(
            'step-geometry',
            *map(compact, v),
            compact(single(dot(v, v))),
            compact(length(v)),
            compact(flat),
            *map(compact, unit(v)),
            compact(a),
        )
        samples.append(row(fmt(v), compact(length(v)), compact(flat), fmt(unit(v)), compact(a)))
    rows = []
    for dt, v, units in product(
        (0.0625, 0.125), ((0.25, 0, 0), (0.75, 0, 0), (1, 0, 0), (0, 0, 1), (3, 4, 0)), range(8)
    ):
        target = vec(v)
        limited, out = follow(ZERO, target, 6, dt)
        d, a = rotation(0, units * pi / 4, 6, dt)
        record(
            'step-follow',
            dt,
            *map(compact, target),
            compact(length(target)),
            6 * dt,
            int(limited),
            *map(compact, out),
            units,
            compact(d),
            compact(a),
        )
        if units == 2:
            rows.append(row(dt, fmt(v), 6 * dt, int(limited), fmt(out), compact(a)))
    document(
        'spatial',
        '場上 XYZ 和畫面 XYZ 不一定同步',
        [
            [
                '## 不是所有距離都只看 XZ',
                '',
                '`477F30` 減、`487CB0` 加、`4E0EB0` 與 `487C60` 乘純量，`478250` 把加法寫回原向量。三軸都落 float。`487D10` 在開根前存 double，開根後存 float；`53A560` 先把差向量 Y 清零。',
                '',
                '`487D60` 卻先把平方和存 **float**，嚴格小於 double 的 1e−8 就回零向量，否則先存倒長度再乘。`53B6D0` 各正規化一次，`4CC790` 點積存 float，acos 結果再存後乘 180 除 π32。只試點積在 [−1,1] 的有限例，沒有自加截斷。',
                *table('向量', 'XYZ 長', 'XZ 長', '單位向量', '和 +X 夾角 °'),
                *samples,
                '',
                '零向量得到 90° 是上述運算的結果，不是有實際朝向。這會影響[重疊與側撞](step-contact.md)。',
            ],
            [
                '## D.v23 排空 J 之後跟向 C',
                '',
                '在 `917350` 開 `script.pak` 的 `character.bml`。這三個值是 D 的欄位，不是 [C 的移速](step-speed.md)。',
                *table('鍵', '路徑 VA', '解析', '存入', 'D+', '檔值'),
                *script(c, sc, record),
                '',
                '`919FD9` 呼 C.v35 取 +1212，`9252D0` 取 D+12。若 posVel 正且 `posVel × dt < XYZ 距離`，沿差向量最多走這麼遠；否則直接用目標。將結果交 D.v18 和 `B4E0A0`。下表從 D 原點、D+28=0 開始，目標角 π/2。只列交付參數，不預測後續矩陣。',
                *table('dt', 'C 座標', '上限', '截短', '交付座標', '弧度'),
                *rows,
                '',
                '`91A1F7` 呼 C.v37(0) 取 +1064，D 由 `+28 × 2π/65536` 轉回弧度。angVel 正時先修 ≤−π，再修 ≥π，按 `angVel × dt` 限角差。這裡**不是**[轉向碼的次序](step-turn.md)。`step-follow` 的 rotation 是目標 π/4 倍數，angle 在 `925270` 換回整數交 D.v37 **前**，不套用 11、25 組特例。',
            ],
        ],
        check,
    )
