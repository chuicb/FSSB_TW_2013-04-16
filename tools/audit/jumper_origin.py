"""What enters 553D10 here: the queried ORIGIN after scale, Y rotation and translation."""

from dataclasses import replace
from itertools import product
from math import atan2, cos, pi, sin, tau
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from jumper_probe import document
from origins import nearest
from passing_dribble import zone
from passing_probe import CHAR, slots
from solutions import SET, manifest
from steal_probe import distance, number
from step_probe import reals
from step_spatial import diff, fmt, plus, vec

TABLES = {
    'jumper-track': 'list clip eventOffset key part track keys keyOffset ratio x y z',
    'jumper-turn': 'pose center L356 area distance turn C28 scale origin staticBall',
    'jumper-sector': 'pose mirror goal source world canonical horizontal yaw sector',
}
CENTER = (0, 0, 6.75)
REFERENCE = (0, 0, 3)
GOAL = vec((10.5, 2.9, 0))
UNIT = (1, 1, 1)
POSES = {
    '接續': (CENTER, REFERENCE, UNIT),
    '改參考': (CENTER, GOAL, UNIT),
    '側面': ((6.75, 0, 0), GOAL, UNIT),
    '近框': ((9, 0, 0), GOAL, UNIT),
    '同軸': ((10.5, 0, 5), GOAL, UNIT),
    '另側': ((-10.5, 0, 5), (-10.5, 2.9, 0), UNIT),
    '改縮放': (CENTER, REFERENCE, (1, 0.9, 0.5)),
}


def turn(center, reference):
    x, _, z = diff(vec(center), vec(reference))
    t = single(atan2(x, z))
    if t < 0:
        t = single(t + single(tau))
    return t, int(t / pi / 2 * 65536)


def world(center, yaw, scale, point):
    """Nominal row-vector Y rotation. C.v32 has grounded the translation; not a D bone read."""
    x, y, z = vec(a * b for a, b in zip(vec(scale), vec(point), strict=True))
    a = single(yaw / 65536 * tau)
    u, v = single(cos(a)), single(sin(a))
    cx, _, cz = vec(center)
    return plus((cx, 0.0, cz), vec((x * u + z * v, y, z * u - x * v)))


def reflect(point, mirror):
    x, y, z = vec(point)
    return (-x if mirror else x), y, z


class Sector(NamedTuple):
    canonical: tuple
    radius: float
    yaw: int | None
    index: int


def sector(grid, point, mirror=False, goal=GOAL):
    p = reflect(point, mirror)
    g = vec(goal)
    if p == g:
        return Sector(p, 0, None, 0)
    x, _, z = diff(g, p)
    yaw = int(atan2(x, z) * 65535 / tau) & 65535
    d = distance(g, p)
    return Sector(p, d, yaw, grid.sector(d, yaw))


def checked(clip, sample):
    (e,) = clip.events
    require(
        e.name == 'ShootOut' and e.fraction == sample.fraction and sample.event_offset == clip.offset + 411,
        'ShootOut offset',
    )
    require((sample.position, sample.key) == nearest(clip.frames, e.fraction), 'marker key')
    require(
        sample.ball is not None and (sample.tracks, sample.origin.track, sample.ball.track) == (61, 59, 60),
        'track order',
    )
    require(
        all(
            t.keys == sample.frames == clip.frames and t.first == sample.fraction
            for t in (sample.origin, sample.ball)
        ),
        'selected keys',
    )
    return sample


def verify(c):
    slots(c, CHAR, {18: 0x47D710, 19: 0x47CD30, 32: 0x47C750, 40: 0x47CCC0})
    instructions(
        c,
        {
            0x47CCCF: 'fsubr dword ptr [eax + 0x4bc]',
            0x47CCDE: 'fsubr dword ptr [ecx + 0x4c4]',
            0x47CCF9: 'call 0xfe0ea4',
            0x47CD01: 'fstp dword ptr [ebp - 0x14]',
            0x47CD0D: 'fcomp qword ptr [0x111e340]',
            0x47CD18: 'jp 0x47cd26',
            0x47CD1D: 'fadd qword ptr [0x107dd58]',
            0x47CD23: 'fstp dword ptr [ebp - 4]',
            0x47C75E: 'fstp dword ptr [eax + 0x4c0]',
            0x47C767: 'add ecx, 0x4bc',
            0x47C776: 'mov edx, dword ptr [eax + 0x48]',
            0x47C779: 'call edx',
            0x47C77E: 'fld dword ptr [eax + 0x428]',
            0x47C784: 'fdiv qword ptr [0x111e380]',
            0x47C78A: 'fdiv qword ptr [0x111e350]',
            0x47C790: 'fmul qword ptr [0x107dd48]',
            0x47C796: 'call 0xfe0cf0',
            0x47C7BE: 'mov eax, dword ptr [edx + 0x4c]',
            0x47C7C1: 'call eax',
            0x47D71C: 'add eax, 0xc',
            0x47D74D: 'mov dword ptr [edx], eax',
            0x47D752: 'mov dword ptr [edx + 4], eax',
            0x47D758: 'mov dword ptr [edx + 8], ecx',
            0x47CD45: 'add eax, 0xc',
            0x47CD57: 'add edx, 0xc',
            0x47CD61: 'mov dword ptr [edx + 4], eax',
            0x534E0D: 'call 0x43e550',
            0x534E57: 'call 0xb3b080',
            0x534E8E: 'call 0xb3b810',
            0xB3B82F: 'add eax, 0x24',
            0xB3B87A: 'fmul dword ptr [ebp + 0xc]',
            0xB3B883: 'fmul dword ptr [ebp + 0x10]',
            0xB3B88C: 'fmul dword ptr [ebp + 0x14]',
            0xB3B897: 'fild dword ptr [ebp - 0x7c]',
            0xB3B89A: 'fdiv qword ptr [0x107dd48]',
            0xB3B8A0: 'fadd st(0), st(0)',
            0xB3B8A2: 'fmul qword ptr [0x111e380]',
            0xB3B8B6: 'call 0xb1a320',
            0xB3B8C7: 'call 0xb1a31a',
            0xB3B919: 'call 0x487cb0',
        },
    )
    instructions(
        c,
        {
            0x553D25: 'movzx ecx, byte ptr [eax + 0x28]',
            0x553D30: 'fchs',
            0x553D39: 'call 0x554890',
            0x553D40: 'call 0x447ef0',
            0x447EFA: 'add eax, 0xa0',
            0x553DAC: 'call 0x477f30',
            0x553DB3: 'fstp dword ptr [ebp - 0x24]',
            0x553DB9: 'call 0x487d10',
            0x553DBE: 'fstp dword ptr [ebp - 0x14]',
            0x553DC8: 'call 0xb33d20',
            0x553DD6: 'and eax, 0xffff',
            0xB33D40: 'call 0xb33bd0',
            0xB33D48: 'fmul qword ptr [0x10ba608]',
            0xB33D4E: 'fdiv qword ptr [0x107e408]',
            0xB33D54: 'call 0xfe0cf0',
            0x554093: 'cmp dword ptr [ebp - 0x1c], 0xc000',
            0x55409A: 'jle 0x5540a3',
        },
    )
    witnesses(
        c,
        {
            161715: 'v6 = *(this + 303) - a2;',
            161716: 'v7 = *(this + 305) - a4;',
            161717: 'v5 = atan2(v6, v7);',
            161458: '*(this + 304) = 0.0;',
            161460: 'v3 = (int)(*(this + 266) / 3.141592653589793 / 2.0 * 65536.0);',
            161986: '*(float *)(this + 12) = *a2;',
            161729: '*(_DWORD *)(this + 28) = a2[1];',
            954146: 'v14 = (double)v13[3] * v15;',
            954158: 'v7 = (_DWORD *)(*(_DWORD *)(v13[14] + 12 * m) + 32 * v21 + 4);',
            242435: 'v6 = (float *)sub_B3B080(this, v10, *(this + 384), a5, *v8, a6);',
            242440: 'sub_B3B810((int)this, a2, v12, v13, v14);',
            954337: 'v16 = v13 * a3;',
            954339: 'v18 = v15 * a5;',
            954341: 'v20 = ((double)v9 / 65536.0 + (double)v9 / 65536.0) * 3.141592653589793;',
            954343: 'D3DXVec4Transform(&v16, &v16, v12);',
            257325: 'if ( *(_BYTE *)(this + 40) == 0 )',
            257328: 'sub_447EF0(v8, v51);',
            257329: 'if ( v51[0] == a4 && v51[1] == a5 && v51[2] == a6 )',
            257336: 'v46[1] = 0.0;',
            257399: '*a2 = v48 * (*(_DWORD *)(this + 20) + 1) + v39 + 1;',
            950441: 'v5 = (int)(sub_B33BD0(*this, *(this + 2)) * 65535.0 / 6.283185307179586);',
        },
    )
    reals(
        c,
        {
            0x47CD0D: 0,
            0x47CD1D: single(tau),
            0x47C784: pi,
            0x47C78A: 2,
            0x47C790: 65536,
            0xB3B89A: 65536,
            0xB3B8A2: pi,
            0xB33D48: 65535,
            0xB33D4E: tau,
        },
    )


def report(c, sc, play, samples, record, check):
    verify(c)
    grid, _ = manifest(sc.game_config[SET])
    grid = replace(grid, distances=tuple(map(single, grid.distances)))
    markers = {}
    for tag, clip in play.items():
        s = checked(clip, samples[clip.source, clip.index])
        for part, track in [('ORIGIN', s.origin), ('BALL', s.ball)]:
            record(
                'jumper-track',
                tag,
                clip.key,
                s.event_offset,
                s.key,
                part,
                track.track,
                track.keys,
                track.offset,
                number(track.first),
                *map(number, track.xyz),
            )
        markers[tag] = s
    m, f = markers['M'], markers['F']
    require(m.key == 15 and (m.origin.xyz, m.ball.xyz) == (f.origin.xyz, f.ball.xyz), '11:3 M/F sample')
    rows = []
    for name, (p, l, s) in POSES.items():
        d = distance(p, l)
        t, y = turn(p, l)
        o = world(p, y, s, m.origin.xyz)
        b = world(p, y, s, m.ball.xyz)
        record('jumper-turn', name, fmt(p), fmt(l), zone(d), number(d), number(t), y, fmt(s), fmt(o), fmt(b))
        for mirror, (part, pos) in product(range(2), [('C', p), ('ORIGIN', o), ('BALL', b)]):
            result = sector(grid, pos, mirror)
            record(
                'jumper-sector',
                name,
                mirror,
                fmt(GOAL),
                part,
                fmt(pos),
                fmt(result.canonical),
                number(result.radius),
                result.yaw,
                result.index,
            )
            if mirror == (name == '另側') and (part == 'ORIGIN' or name == '接續'):
                rows.append(row(name, mirror, zone(d), y, part, fmt(pos), number(result.radius), result.index))
    document(
        'origin',
        'C+1580 是區 8，解也在第 8 區嗎？',
        [
            [
                '## 一支投籃，兩個參考點',
                '',
                '1. 沿[選解路徑](jumper-route.md)。區 6/8/12 看 C+1212 與 **L+356**。`47CCC0` v40 用 **自己減 L** 的 X/Z 做 atan2，負值加 2πf。`47C750` v32 清 +1216，v18 抄位置到 +12，v19 取 `int(+1064 / π / 2 × 65536)` 給 +28。',
                f'2. `534DC0 → B3B080` 依[同一段的比例](jumper-play.md)取最近鍵，`f(42×比例)=15`。兩份 SAP 第 59 軌 ORIGIN `{fmt(m.origin.xyz)}`，60 軌 BALL `{fmt(m.ball.xyz)}`。`jumper-track` 分列絕對偏移。`B3B810` 乘 +36/40/44、依 +28 轉 Y，加 +12；表依標準列向量算，非 D3DX 實測。',
                '3. **只有 ORIGIN** 交 `49CFF1 → 553D10`，不是 C 中心、BALL 或節點插值。管理器 +40 零才先反 X。對 **554890 → 447EF0** 取的目標量距，三軸全等才直接 0，否則水平距和 `int(atan2(dx,dz) × 65535 / 2π)` 的低 16 位查[門檻](solutions.md)。此處用未平移正側 `(10.5,2.9,0)`；不要因前一步改了 L 就跟改它。',
                '',
                '「接續」保留上一題另給的 L=(0,0,3)，**不是宣稱實際球場有這個籃框**。[回值 1 更新側別](jumper-side.md)後，原位其實在區 12。其餘換參考點、位置、縮放，僅比較分區輸入，區 12 在本題入口就退。另側表列反 X；`jumper-sector` 有兩種方向及兩個錯置對照。',
                *table('例', '反 X', '區', 'C+28', '取點', '世界 XYZ', '對目標 XZ', 'sector'),
                *rows,
            ]
        ],
        check,
    )
    return grid, m
