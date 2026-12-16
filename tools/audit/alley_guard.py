"""Target-side close-out. Evaluate the two angles separately, including the nearer, less frontal defender."""

from itertools import product
from typing import NamedTuple

from alley_entry import HOOK, NORMAL, THREE
from alley_probe import document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_origin import GOAL
from passing_probe import hx
from passing_ranges import neighbor
from steal_probe import distance, flat, number
from step_probe import reals
from step_spatial import degrees, diff, fmt, unit

TABLES = {
    'alley-guard': 'case rank key point same32 distance angle14 angle60 best reread returned',
    'alley-gaps': 'caller B1342 d R defense angle tentative afterRange kind N alternate',
    'alley-draws': 'kind F28 first second C1580 targetPC group no jump',
}


class Rival(NamedTuple):
    key: int
    point: tuple
    same: bool = False


class Check(NamedTuple):
    key: int
    gap: float
    half: float
    angle: float


def guard(base, players, goal=GOAL, reread=None):
    """53AD80(…,1.8,0,-1) when key zero is absent. Finite horizontal angles only."""
    forward = diff(goal, base)
    a = flat(unit(forward))
    best = None
    seen = []
    for p in players:
        if p.same:
            seen.append((p, None, best))
            continue
        delta = flat(diff(p.point, base))
        v = Check(p.key, distance(p.point, base), degrees(a, delta), degrees(flat(forward), delta))
        if 0 <= v.half <= 90 and v.gap < (best.gap if best else 100):
            best = v
        seen.append((p, v, best))
    if not best:
        return None, None, seen
    if reread is not None:
        q = reread.get(best.key)
        if q is None:
            return None, None, seen
        best = best._replace(gap=distance(q, base), angle=degrees(flat(forward), flat(diff(q, base))))
    return best if best.gap < single(1.8) else None, best.gap, seen


class Kind(NamedTuple):
    tentative: int | None
    after: int | None
    mode: int | None = None
    n: int | None = None
    alternate: int | None = None


def decide(path, d, r, b1342, angle=None):
    """After candidate gates. A supplied angle means the second gap test returned a player."""
    require(path in (NORMAL, HOOK, THREE), 'pass constructor')
    d, r = single(d), single(r)
    if path == THREE:
        if not b1342 or d > 12:
            return Kind(15, 15, alternate=0x4B51B4)
        return Kind(16, 16, 16, 5) if angle is not None else Kind(14, 14, 14, 1)
    alternate = 0x4B4A99 if path == NORMAL else 0x4B32FC
    if not b1342 or d > 7:
        return Kind(11, 11, alternate=alternate)
    threat = angle is not None and single(angle) < 60
    if path == HOOK and threat:
        return Kind(None, None, alternate=0x4B2B7F if d < 3.5 else 0x4B2D0C)
    first = 16 if threat else 12 if d < 3.5 else 13
    if r > 4:
        return Kind(first, 10 if d < 3.5 else 11, alternate=alternate)
    return Kind(first, first, 16, 5) if threat else Kind(first, first, 13, 1)


class Site(NamedTuple):
    pc: int
    out: int
    jump: int


def site(kind, first=None, second=None, *, wheel=False, area=0):
    """Return the required draws in the sense of rejecting any missing *or surplus* sample."""
    if kind not in (13, 14, 16):
        raise ValueError('no lob here')
    for v in (first, second):
        require(v is None or type(v) is int and 0 <= v <= 32767, 'rand domain')
    if kind == 14:
        require(first is None and second is None, 'no draws on 92')
        return Site(0x4B5071, 92, 42)
    if kind == 16 and first is None:
        require(second is None, 'no draws on 92')
        return Site(0x4B51A4, 92, 42)
    if kind == 13 and first is None:
        require(second is None, 'no draws on hookup')
        return Site(0x4B2F32, 62, 19) if area == 6 else Site(0x4B3097, 61, 19)
    require((second is not None) == bool(wheel and kind == 13), 'draw count')
    if second is not None:
        if first % 2 == 0:
            return Site(0x4B4259, 64, 20) if second % 2 else Site(0x4B4146, 63, 20)
        return Site(0x4B453D, 60, 19) if second % 2 else Site(0x4B43D8, 59, 19)
    if kind == 16:
        return Site(0x4B4A89, 60, 19) if first % 2 else Site(0x4B4973, 59, 19)
    return Site(0x4B4822, 60, 19) if first % 2 else Site(0x4B46BC, 59, 19)


def verify(c):
    reals(
        c,
        {
            0x53AE0F: 100,
            0x4D3E91: 90,
            0x4D3E75: single(3.141592653589793),
            0x53DF0F: 180,
            0x4B3CDC: 3.5,
            0x4B3E58: 7,
            0x4B3DB5: 60,
            0x4B3F39: 60,
            0x4B3E3C: 4,
            0x4B3FC0: 4,
            0x4B3CEE: -1,
            0x4B3CFA: 1.8,
            0x4B3E72: -1,
            0x4B3E7E: 1.8,
            0x4B4EF5: 12,
            0x4B4F03: -1,
            0x4B4F0F: 1.8,
            0x4B2A99: 3.5,
            0x4B2C18: 7,
            0x4B2B6C: 60,
            0x4B2CF9: 60,
            0x4B2BFC: 4,
            0x4B2D89: 4,
        },
    )
    instructions(
        c,
        {
            0x53ADEB: 'add ecx, 0x164',
            0x53ADF1: 'call 0x477f30',
            0x53AE0A: 'call 0x487d60',
            0x53AE18: 'mov dword ptr [ebp - 4], 0',
            0x53AE26: 'call 0x57b3c0',
            0x53AE37: 'call 0x57b3e0',
            0x53AE4F: 'jne 0x53ae63',
            0x53AE5A: 'cmp eax, dword ptr [edx + 0x20]',
            0x53AE5D: 'jne 0x53ae61',
            0x53AECD: 'call 0x53a560',
            0x53AED2: 'fstp dword ptr [ebp - 0xc]',
            0x53AEDB: 'jne 0x53af4b',
            0x53AF22: 'call 0x4d3e00',
            0x53AF27: 'cmp eax, 0xe',
            0x53AF2A: 'jne 0x53af49',
            0x53AF2C: 'fld dword ptr [ebp - 0xc]',
            0x53AF2F: 'fld dword ptr [ebp - 8]',
            0x53AF32: 'fcompp',
            0x53AF39: 'jne 0x53af49',
            0x53AF3E: 'fstp dword ptr [ebp - 8]',
            0x53AF46: 'mov dword ptr [ebp - 4], ecx',
            0x53AF74: 'call 0x57b2b0',
            0x53AF80: 'je 0x53b01b',
            0x53AFD9: 'call 0x53a560',
            0x53AFF1: 'jnp 0x53b007',
            0x53B007: 'fld dword ptr [ebp - 0x48]',
            0x53B00A: 'fld dword ptr [ebp + 0xc]',
            0x53B00D: 'fcompp',
            0x53B014: 'jne 0x53b01b',
            0x53B01B: 'xor eax, eax',
            0x4D3E14: 'call 0x477f30',
            0x4D3E21: 'call 0x487d60',
            0x4D3E2E: 'call 0x487d60',
            0x4D3E4A: 'call 0x4cc790',
            0x4D3E5B: 'call 0xfe0eb6',
            0x4D3E8C: 'jne 0x4d3ea7',
            0x4D3E9C: 'jp 0x4d3ea7',
            0x4D3E9E: 'mov eax, 0xe',
            0x53DEB4: 'call 0x477f30',
            0x53DEC4: 'call 0x477f30',
            0x53DED6: 'call 0x487d60',
            0x53DEDE: 'call 0x487d60',
            0x53DEEA: 'call 0x4cc790',
            0x53DEFB: 'call 0xfe0eb6',
            0x4B3CAE: 'call 0x53a560',
            0x4B3CB3: 'fstp dword ptr [ebp - 0x58]',
            0x4B3CC2: 'movzx eax, byte ptr [edx + 0x53e]',
            0x4B3CCB: 'jne 0x4b3cd9',
            0x4B3CCD: 'mov dword ptr [ebp - 0x5c], 0xb',
            0x4B3CE4: 'test ah, 5',
            0x4B3CE7: 'jp 0x4b3e55',
            0x4B3CF7: 'push 0',
            0x4B3D0A: 'mov ecx, dword ptr [edx + 0x28]',
            0x4B3D0D: 'call 0x53ad80',
            0x4B3D19: 'je 0x4b3dcb',
            0x4B3D5D: 'add edx, 0x164',
            0x4B3DB0: 'call 0x53dea0',
            0x4B3DBD: 'test ah, 5',
            0x4B3DC0: 'jp 0x4b3dcb',
            0x4B3DC2: 'mov dword ptr [ebp - 0x5c], 0x10',
            0x4B3DCB: 'mov dword ptr [ebp - 0x5c], 0xc',
            0x4B3E31: 'call 0x53a560',
            0x4B3E47: 'jne 0x4b3e50',
            0x4B3E49: 'mov dword ptr [ebp - 0x5c], 0xa',
            0x4B3E60: 'test ah, 0x41',
            0x4B3E63: 'jne 0x4b3e71',
            0x4B3E65: 'mov dword ptr [ebp - 0x5c], 0xb',
            0x4B3E7B: 'push 0',
            0x4B3E91: 'call 0x53ad80',
            0x4B3E9D: 'je 0x4b3f4f',
            0x4B3F34: 'call 0x53dea0',
            0x4B3F44: 'jp 0x4b3f4f',
            0x4B3F46: 'mov dword ptr [ebp - 0x5c], 0x10',
            0x4B3F4F: 'mov dword ptr [ebp - 0x5c], 0xd',
            0x4B3FB5: 'call 0x53a560',
            0x4B3FCB: 'jne 0x4b3fd4',
            0x4B3FCD: 'mov dword ptr [ebp - 0x5c], 0xb',
            0x4B3FE4: 'mov dword ptr [ebp - 0x5c], 0xd',
            0x4B4A99: 'call 0x53dbc0',
            0x4B4ABA: 'call 0x541b60',
            0x4B2A7F: 'movzx eax, byte ptr [edx + 0x53e]',
            0x4B2AA4: 'jp 0x4b2c15',
            0x4B2ACA: 'call 0x53ad80',
            0x4B2B67: 'call 0x53dea0',
            0x4B2B77: 'jp 0x4b2b8b',
            0x4B2B7F: 'call 0x4ccd80',
            0x4B2B84: 'jmp 0x4b3301',
            0x4B2C07: 'jne 0x4b2c10',
            0x4B2C23: 'jne 0x4b2c31',
            0x4B2C51: 'call 0x53ad80',
            0x4B2CF4: 'call 0x53dea0',
            0x4B2D04: 'jp 0x4b2d18',
            0x4B2D0C: 'call 0x4ccd80',
            0x4B2D11: 'jmp 0x4b3301',
            0x4B2D94: 'jne 0x4b2d9d',
            0x4B2DAD: 'mov dword ptr [ebp - 0x34], 0xd',
            0x4B2DC9: 'cmp dword ptr [ecx + 0x62c], 6',
            0x4B2DD0: 'jne 0x4b2f3c',
            0x4B32FC: 'call 0x4ccd80',
            0x4B4ECA: 'call 0x53a560',
            0x4B4EDE: 'movzx eax, byte ptr [edx + 0x53e]',
            0x4B4EE7: 'jne 0x4b4ef2',
            0x4B4EE9: 'mov dword ptr [ebp - 0x30], 0xf',
            0x4B4EFD: 'test ah, 0x41',
            0x4B4F00: 'jp 0x4b4f42',
            0x4B4F0C: 'push 0',
            0x4B4F22: 'call 0x53ad80',
            0x4B4F2E: 'je 0x4b4f39',
            0x4B4F30: 'mov dword ptr [ebp - 0x30], 0x10',
            0x4B4F39: 'mov dword ptr [ebp - 0x30], 0xe',
            0x4B4F42: 'mov dword ptr [ebp - 0x30], 0xf',
            0x4B4F4D: 'jne 0x4b507b',
            0x4B51B4: 'call 0x53dbc0',
            0x4B51CF: 'call 0x541b60',
            0x4B3FFD: 'movzx edx, byte ptr [ecx + 0x2fc]',
            0x4B4006: 'je 0x4b4547',
            0x4B400C: 'call 0xaeaa00',
            0x4B4011: 'and eax, 0x80000001',
            0x4B401F: 'jne 0x4b4263',
            0x4B4025: 'call 0xaeaa00',
            0x4B4038: 'jne 0x4b4150',
            0x4B4263: 'call 0xaeaa00',
            0x4B4276: 'jne 0x4b43e2',
            0x4B4547: 'call 0xaeaa00',
            0x4B455A: 'jne 0x4b46c6',
            0x4B484F: 'call 0xaeaa00',
            0x4B4862: 'jne 0x4b497d',
        },
    )
    witnesses(
        c,
        {
            244947: '477F30',
            244962: '== i[8]',
            244979: '== 14',
            245004: 'a3 >',
            200884: '<= 90',
            246394: '&a7',
            246395: '&a7',
            185396: '12 ||',
            185398: '= 13;',
            185408: '+ 764',
            184733: '= 13;',
            186259: '1.8f, 0, -1.0',
        },
    )


def draws():
    for area in (6, 8):
        yield HOOK, 13, False, None, None, area
    for kind in (14, 16):
        yield THREE, kind, False, None, None, None
    for kind, wheel, a in product((13, 16), (False, True), (0, 1, 32766, 32767)):
        for b in (0, 1, 32766, 32767) if wheel and kind == 13 else (None,):
            yield NORMAL, kind, wheel, a, b, None


def report(c, record, check):
    verify(c)
    base = (7.5, 0, 0)
    defender = Rival(7, (8.75, 0, 0))
    side = Rival(8, (7.5, 0, 1))
    cases = []
    for name, players, reread in [
        ('正面', (defender,), None),
        ('直角', (side,), None),
        ('近側', (defender, side), None),
        ('同距', (defender, side._replace(point=(7.5, 0, 1.25))), None),
        ('背後', (Rival(7, (7, 0, 0)),), None),
        ('同隊', (defender._replace(same=True),), None),
        ('重讀遠', (defender, side), {8: (7.5, 0, 1.8)}),
        ('重讀空', (defender, side), {}),
    ]:
        found, second, rows = guard(base, players, reread=reread)
        for i, (p, item, best) in enumerate(rows):
            record(
                'alley-guard',
                name,
                i,
                p.key,
                fmt(p.point),
                int(p.same),
                number(item and item.gap),
                number(item and item.half),
                number(item and item.angle),
                best and best.key,
                number(second),
                found and found.key,
            )
        angle = found and found.angle
        results = [decide(p, 4.5, 6.5 if p == THREE else 3, True, angle) for p in (NORMAL, HOOK, THREE)]
        cases.append(
            row(
                name,
                csv(p.key for p in players),
                rows[-1][2].key if rows[-1][2] else '—',
                number(second) or '—',
                number(angle) or '—',
                *(q.mode or hx(q.alternate) for q in results),
            )
        )
    for path in (NORMAL, HOOK, THREE):
        limits = (12,) if path == THREE else (3.5, 7)
        ds = [neighbor(x, i) for x in limits for i in (-1, 0, 1)]
        rs = (6.5,) if path == THREE else [neighbor(4, i) for i in (-1, 0, 1)]
        for b, d, r, angle in product(range(2), ds, rs, (None, 0, neighbor(60, -1), 60, neighbor(60, 1), 90)):
            result = decide(path, d, r, b, angle)
            record(
                'alley-gaps',
                hx(path),
                b,
                number(d),
                number(r),
                int(angle is not None),
                number(angle),
                *result[:4],
                hx(result.alternate),
            )
    for path, kind, wheel, a, b, area in draws():
        p = site(kind, a, b, wheel=wheel, area=area)
        require(c.fn_at(p.pc) == path, 'draw constructor')
        instructions(c, {p.pc: 'call 0x5137e0'})
        record('alley-draws', kind, int(wheel), a, b, area, hx(p.pc), 9, p.out, p.jump)
    document(
        'guard',
        '近側多一人，反而從 16 變回 13',
        [
            [
                '## 先找半圈最近，再與 60° 比',
                '',
                '限三個[入口](alley-entry.md)已選到可接的人。傳者到接者 XZ 距離 d，接者到參考點 R。傳者朝向、接者組號與各人當時的位置另給。',
                '1. `53AD80` 這次給 **接者**、1.8f、0、−1。排掉同 P+32，`4D3E00` 取接者朝參考點與朝對手的水平角，0…90° 含兩端回 14。先前 `53AE0A` 規一過一次三軸，`4D3E2E` 又規一水平。100 起只換嚴格較近者，沒人也查鍵 0（設無）。與[出手用的 a4=1](jumper-pool.md)不同。',
                '2. 重找同一鍵，再量 **<1.8f** 才回人；不補第二名。有回人，框旁與鉤射才 `53DEA0`，以**接者**為頂點，這次直接清高度再規一，看的卻是 **<60°**。表中 angle60 也為沒選上的人列比較值，不宣稱都呼過。',
                '',
                '合成 d=4.5。接者 XZ=(7.5,0)、框 XZ=(10.5,0)，7 在 (8.75,0)，8 在 (7.5,1)。同距改 8 的 Z 為 1.25；背後改 7 的 X 為 7；重讀遠只改 8 的重讀 Z 為 1.8f。三分欄只借用「有沒有回人」這個結果，R 改 6.5。B+1342 非零。',
                '',
                *table('例', '列舉', '首選', '重讀距', '再比角', '框旁型', '鉤射型或 VA', '三分型'),
                *cases,
            ],
            [
                '## 哪個值能交下去',
                '',
                '* 框旁 `4B3310`：B+1342 零或 d>7 給 11。其餘 d<3.5 先 12、否則 13，防守角過改 16；**之後**若 R>4 改 10／11。這兩個值到 `4B4A99` 重找，找到另清 12，走一般分流。留下的 12、13 卻都在 `4B3FE4` 寫 13。',
                '* 鉤射 `4B2910`：同樣切 d 和 R，角過直接到 `4CCD80`，**沒有寫 16**。10、11 也轉 `4CCD80`。12、13 一律寫 13。',
                '* 三分 `4B4D40`：B+1342 非零且 d≤12，查到人即 16，否則 14。不問 60°。失格為 15，到 `4B51B4` 重找。`alley-gaps` 的各軸是分開給比較處的相鄰 float，並非都能同時發生。',
                '* 型 13／14 交 N=1，16 交 N=5。鉤射看 C+1580 恰 6 取 62，其餘 61；三分只取 92。框旁 13 且接者 F28，第一抽偶數才走 63／64，奇數仍走 59／60，再抽偶前奇後。其餘框旁只抽一次，偶 59 奇 60。例取首尾兩對，無機率假設。實參逐點見[呼點與短跳](alley-launch.md)。',
            ],
        ],
        check,
    )
