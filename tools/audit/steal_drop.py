"""Launch constants and live direction at StealIn. Missing writes are not implicit zero vectors."""

from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from passing_flight import local
from passing_loose import turn
from passing_probe import hx, literal, slots
from pick_ground import samples
from pick_probe import BALL
from room_probe import at
from steal_probe import document, flat, number
from step_probe import reals
from step_spatial import ZERO, diff, fmt, unit, vec

TABLES = {
    'steal-launches': 'when ordinal field compareVA code copyVA home slot callVA source reached',
    'steal-drop': 'when value sample target V L356 turn previous1144 written1144 B1072 current1144',
    'steal-bounces': 'value sample step B1280 B1212 resultV hits new',
}

# caller, compare, immediate, start of 12 B stack copy, bp slot (negative), virtual call
NORMAL = (
    (0x51F1E7, 4, 0x51F20C, 0x20AC, 0x51F24B),
    (0x51F258, 3, 0x51F27D, 0x20B8, 0x51F2BC),
    (0x51F2C6, 4, 0x51F2EF, 0x20C4, 0x51F32E),
)
LATER = (
    (0x53401F, 5, 0x534079, 0x61AC, 0x5340BA),
    (0x5340C7, 6, 0x534121, 0x61AC, 0x534162),
    (0x53416C, 7, 0x53418C, 0x61AC, 0x5341CB),
)
POSITIONS = ((0x51F330, 0x207C, 0x51F371), (0x5341CD, 0x61D0, 0x53420E))
ANGLES = {5: single(1.3), 6: single(-1.3), 7: None}


class Launch(NamedTuple):
    start: tuple
    write: tuple | None

    def velocity(self, prior):
        return self.write if self.write is not None else vec(prior)


def ordinary(value, visual):
    require(value in (2, 3, 4), 'ordinary value')
    return Launch(vec(visual), {3: (1.0, -1.0, 0.0), 4: (1.0, -1.0, 1.0)}.get(value))


def delayed(value, target, visual, hoop):
    """Assume repeated position samples at this event agree, even when the target lookup returns None."""
    require(value in ANGLES, 'late value')
    source = vec(visual if target is None else target)
    r = diff(flat(hoop), source)
    u, _, w = unit(r if value == 7 else turn(r, ANGLES[value]))
    return Launch((source[0], 1.0, source[2]), (u, 6.5, w))


def stack(c, pc, home, call, slot):
    code, i = at(c, pc)
    require(code[i][1:] == ('sub', 'esp, 0xc') and code[i + 1][2].endswith(', esp'), hx(pc))
    reg = code[i + 1][2].split(',')[0]
    for d, suffix in enumerate(('', ' + 4', ' + 8')):
        load, store = code[i + 2 + 2 * d : i + 4 + 2 * d]
        r = load[2].split(',')[0]
        require(
            load[1:] == ('mov', f'{r}, {local(home - d * 4)}')
            and store[1:] == ('mov', f'dword ptr [{reg}{suffix}], {r}'),
            hx(load[0]),
        )
    j = code.index((call, 'call', 'eax'), i)
    require(
        j - i in (14, 15)
        and sum(z.endswith(' + 0x5d0]') for _, _, z in code[i + 8 : j]) == 2
        and code[j - 1][1:] == ('mov', f'eax, dword ptr [edx + {slot * 4:#x}]'),
        hx(call),
    )
    if slot == 55 and call < 0x520000:
        floats = []
        for j in range(i - 6, i, 2):
            va, op, _ = code[j]
            require(
                op in ('fld', 'fld1', 'fldz') and code[j + 1][1:] == ('fstp', local(home - 4 * len(floats))),
                hx(va),
            )
            floats.append(literal(c, va)[3] if op == 'fld' else float(op == 'fld1'))
        return tuple(floats)


def launch_sites(c, record):
    for when, cases, (copy, home, pc), label in zip(
        ('套用', 'StealIn'), (NORMAL, LATER), POSITIONS, ('V+12', 'R或V，Y=1'), strict=True
    ):
        seen = set()
        for i, (test, v, start, bp, call) in enumerate(cases, 1):
            code, t = at(c, test)
            require(code[t][1] == 'cmp' and code[t][2].endswith(f' + 0x6d8], {v}'), hx(test))
            data = stack(c, start, bp, call, 55)
            if data:
                require(data == ((1, -1, 1), (1, -1, 0), (2, -1, 0))[i - 1], 'constant launch vector')
                if v not in seen:
                    require(ordinary(v, ZERO).write == data, 'launch model')
            raw = fmt(data) if data else f'θ={number(ANGLES[v])}' if v != 7 else '不旋轉'
            record(
                'steal-launches',
                when,
                i,
                1144,
                hx(test),
                v,
                hx(start),
                -bp,
                55,
                hx(call),
                raw,
                int(v not in seen),
            )
            seen.add(v)
        stack(c, copy, home, pc, 56)
        record('steal-launches', when, 4, 1072, None, None, hx(copy), -home, 56, hx(pc), label, 1)


def verify(c):
    slots(c, BALL, {55: 0x47CC10, 56: 0x47CC40, 48: 0x47CA70, 53: 0x47CBB0})
    instructions(
        c,
        {
            0x51F05E: 'call 0x57f3b0',
            0x51F06F: 'add eax, 0xc',
            0x51F072: 'mov ecx, dword ptr [eax]',
            0x51F074: 'mov dword ptr [ebp - 0x207c], ecx',
            0x51F07A: 'mov edx, dword ptr [eax + 4]',
            0x51F07D: 'mov dword ptr [ebp - 0x2078], edx',
            0x51F083: 'mov eax, dword ptr [eax + 8]',
            0x51F086: 'mov dword ptr [ebp - 0x2074], eax',
            0x51F1CE: 'push 2',
            0x51F1DC: 'call 0x480650',
            0x51F1E7: 'cmp dword ptr [edx + 0x6d8], 4',
            0x51F1EE: 'jne 0x51f252',
            0x51F24D: 'jmp 0x51f330',
            0x51F258: 'cmp dword ptr [ecx + 0x6d8], 3',
            0x51F25F: 'jne 0x51f2c0',
            0x51F2BE: 'jmp 0x51f330',
            0x51F2C6: 'cmp dword ptr [ecx + 0x6d8], 4',
            0x51F2CD: 'jne 0x51f330',
            0x51F2CF: 'fld dword ptr [0x107a908]',
            0x51F32E: 'call eax',
            0x51F371: 'call eax',
            0x51F37B: 'call 0x49e670',
            0x51F428: 'mov dword ptr [ebp - 0x207c], ecx',
            0x51F431: 'mov dword ptr [ebp - 0x2078], edx',
            0x51F440: 'fld1',
            0x51F46D: 'call 0x487d60',
            0x480660: 'add ecx, 0x57c',
            0x480666: 'call 0x481c60',
            0x47CC1A: 'add eax, 0x478',
            0x47CC22: 'mov dword ptr [eax], ecx',
            0x47CC27: 'mov dword ptr [eax + 4], edx',
            0x47CC2D: 'mov dword ptr [eax + 8], ecx',
            0x47CC4A: 'add eax, 0x430',
            0x47CC52: 'mov dword ptr [eax], ecx',
            0x47CC57: 'mov dword ptr [eax + 4], edx',
            0x47CC5D: 'mov dword ptr [eax + 8], ecx',
            0x48080D: 'add eax, 0x430',
            0x480835: 'mov eax, dword ptr [edx + 0xc0]',
            0x48083B: 'call eax',
            0x480843: 'add ecx, 0x478',
            0x48086C: 'mov edx, dword ptr [eax + 0xd4]',
            0x480872: 'call edx',
            0x533D3A: 'mov edx, dword ptr [ecx + 0x590]',
            0x533D47: 'call 0x57b2b0',
            0x533D52: 'cmp dword ptr [ebp - 0x61c0], 0',
            0x533D59: 'je 0x533d9a',
            0x533D76: 'mov eax, dword ptr [edx + 0x8c]',
            0x533D7C: 'call eax',
            0x533D80: 'mov dword ptr [ebp - 0x61d0], ecx',
            0x533D89: 'mov dword ptr [ebp - 0x61cc], edx',
            0x533D92: 'mov dword ptr [ebp - 0x61c8], eax',
            0x533D98: 'jmp 0x533de9',
            0x533DBB: 'call 0x57f3b0',
            0x533DCC: 'add ecx, 0xc',
            0x533DD1: 'mov dword ptr [ebp - 0x61d0], edx',
            0x533DDA: 'mov dword ptr [ebp - 0x61cc], eax',
            0x533DE3: 'mov dword ptr [ebp - 0x61c8], ecx',
            0x533DE9: 'fld1',
            0x533DEB: 'fstp dword ptr [ebp - 0x61cc]',
            0x533DF1: 'push 2',
            0x533DFF: 'call 0x480650',
            0x533E10: 'add ecx, 0x164',
            0x533E18: 'mov dword ptr [ebp - 0x61dc], edx',
            0x533E21: 'mov dword ptr [ebp - 0x61d8], eax',
            0x533E2A: 'mov dword ptr [ebp - 0x61d4], ecx',
            0x533E30: 'fldz',
            0x533E32: 'fstp dword ptr [ebp - 0x61d8]',
            0x533E5B: 'cmp dword ptr [ebp - 0x61c0], 0',
            0x533E62: 'je 0x533f1c',
            0x533E83: 'mov eax, dword ptr [edx + 0x8c]',
            0x533E97: 'fld dword ptr [ecx]',
            0x533E99: 'fsubr dword ptr [ebp - 0x61dc]',
            0x533EAB: 'fld dword ptr [edx + 4]',
            0x533EAE: 'fsubr dword ptr [ebp - 0x61d8]',
            0x533EC0: 'fld dword ptr [eax + 8]',
            0x533EC3: 'fsubr dword ptr [ebp - 0x61d4]',
            0x533EF9: 'mov dword ptr [ebp - 0x61ac], ecx',
            0x533F05: 'mov dword ptr [ebp - 0x61a8], edx',
            0x533F11: 'mov dword ptr [ebp - 0x61a4], eax',
            0x533F3D: 'call 0x57f3b0',
            0x533F4E: 'add ecx, 0xc',
            0x533F5F: 'fsubr dword ptr [ebp - 0x61dc]',
            0x533F74: 'fsubr dword ptr [ebp - 0x61d8]',
            0x533F89: 'fsubr dword ptr [ebp - 0x61d4]',
            0x533FBF: 'mov dword ptr [ebp - 0x61ac], edx',
            0x533FCB: 'mov dword ptr [ebp - 0x61a8], eax',
            0x533FD7: 'mov dword ptr [ebp - 0x61a4], ecx',
            0x533FDD: 'fld dword ptr [0x107eb40]',
            0x533FE3: 'fstp dword ptr [ebp - 0x61a0]',
            0x533FE9: 'fld dword ptr [0x107f538]',
            0x533FEF: 'fstp dword ptr [ebp - 0x61bc]',
            0x533FF5: 'fld dword ptr [0x107ece4]',
            0x533FFB: 'fstp dword ptr [ebp - 0x61c4]',
            0x534001: 'fld dword ptr [0x107ece4]',
            0x534007: 'fstp dword ptr [ebp - 0x61b0]',
            0x53400D: 'fld dword ptr [0x107ece4]',
            0x534026: 'jne 0x5340c1',
            0x53402D: 'fld dword ptr [ebp - 0x61a0]',
            0x53403D: 'lea ecx, [ebp - 0x61ac]',
            0x534043: 'call 0x518cc0',
            0x53404A: 'mov dword ptr [ebp - 0x61ac], ecx',
            0x534053: 'mov dword ptr [ebp - 0x61a8], edx',
            0x53405C: 'mov dword ptr [ebp - 0x61a4], eax',
            0x534062: 'lea ecx, [ebp - 0x61ac]',
            0x534068: 'call 0x487d60',
            0x53406D: 'fld dword ptr [ebp - 0x61c4]',
            0x534073: 'fstp dword ptr [ebp - 0x61a8]',
            0x5340BC: 'jmp 0x5341cd',
            0x5340CE: 'jne 0x534166',
            0x5340D5: 'fld dword ptr [ebp - 0x61bc]',
            0x5340E5: 'lea ecx, [ebp - 0x61ac]',
            0x5340EB: 'call 0x518cc0',
            0x53410A: 'lea ecx, [ebp - 0x61ac]',
            0x534110: 'call 0x487d60',
            0x534115: 'fld dword ptr [ebp - 0x61b0]',
            0x53411B: 'fstp dword ptr [ebp - 0x61a8]',
            0x534164: 'jmp 0x5341cd',
            0x534173: 'jne 0x5341cd',
            0x534175: 'lea ecx, [ebp - 0x61ac]',
            0x53417B: 'call 0x487d60',
            0x534180: 'fld dword ptr [ebp - 0x61b4]',
            0x534186: 'fstp dword ptr [ebp - 0x61a8]',
            0x53420E: 'call eax',
            0x518CC9: 'fld dword ptr [ebp + 0xc]',
            0x518CD2: 'call 0xfe0e98',
            0x518CDA: 'fstp dword ptr [ebp - 0x1c]',
            0x518CE0: 'fstp dword ptr [ebp - 4]',
            0x518CE3: 'fld dword ptr [ebp + 0xc]',
            0x518CEC: 'call 0xfe0e9e',
            0x518CF4: 'fstp dword ptr [ebp - 0x20]',
            0x518CFA: 'fstp dword ptr [ebp - 8]',
            0x518D03: 'fmul dword ptr [eax + 8]',
            0x518D0C: 'fmul dword ptr [ecx]',
            0x518D0E: 'faddp st(1)',
            0x518D10: 'fstp dword ptr [ebp - 0x14]',
            0x518D16: 'fld dword ptr [edx + 4]',
            0x518D19: 'fstp dword ptr [ebp - 0x10]',
            0x518D22: 'fmul dword ptr [eax]',
            0x518D2A: 'fmul dword ptr [ecx + 8]',
            0x518D2D: 'fsubrp st(1)',
            0x518D2F: 'fstp dword ptr [ebp - 0xc]',
        },
    )
    reals(c, {0x533FDD: 1.3, 0x533FE9: -1.3, 0x533FF5: 6.5, 0x534001: 6.5, 0x53400D: 6.5})
    witnesses(
        c,
        {
            232275: ':details::SchedulerBase::GetAnonymousScheduleGroup(v13) + 12);',
            232311: 'sub_480650(*(int **)(this + 1488), 2);',
            232312: 'if ( *(_DWORD *)(this + 1752) == 4 )',
            232323: 'else if ( *(_DWORD *)(this + 1752) == 3 )',
            232334: 'else if ( *(_DWORD *)(this + 1752) == 4 )',
            232336: 'v23 = 2.0;',
            232345: '(_DWORD, int, float, int))(**(_DWORD **)(this + 1488) + 224))(',
            232351: 'sub_49E670((float *)this, 0);',
            232360: 'v38 = 1.0;',
            241852: 'v250 = sub_57B2B0(v252, *(_DWORD *)(a1 + 1424));',
            241859: 'v248 = *(_QWORD *)(v39 + 4);',
            241864: 'Concurrency::details::SchedulerBase::GetAnonymousScheduleGroup(v40);',
            241870: 'fld1',
            241873: 'sub_480650(*(int **)(a1 + 1488), 2);',
            241881: 'fstp    [ebp+var_61D8]',
            241900: 'fsubr   [ebp+var_61D8]',
            241933: 'fsubr   [ebp+var_61D8]',
            241954: 'fld     ds:flt_107EB40',
            241956: 'fld     ds:flt_107F538',
            241973: 'v47 = sub_518CC0(&v255, v170, v100);',
            241976: 'sub_487D60(&v255);',
            241979: 'fld     [ebp+var_61C4]',
            241994: 'v48 = sub_518CC0(&v255, v169, v101);',
            241997: 'sub_487D60(&v255);',
            242010: 'sub_487D60(&v255);',
            242013: 'fld     [ebp+var_61B4]',
            242025: '(*(void (__thiscall **)(_DWORD, int, _DWORD, _DWORD))(**(_DWORD **)(a1 + 1488) + 224))(',
            229816: 'v5 = sin(a3);',
            229817: 'v4 = cos(a3);',
            229818: 'v7 = (double)v5 * *(this + 2) + (double)v4 * *this;',
            229820: 'v9 = (double)v4 * *(this + 2) - (double)v5 * *this;',
            161672: '*(this + 286) = a2;',
            161682: '*(this + 268) = a2;',
            163660: 'return sub_481C60(this + 351, &a2);',
            163713: '*((_DWORD *)this + 268),',
            163718: '*((_DWORD *)this + 286),',
        },
    )


def report(c, record, check):
    verify(c)
    launch_sites(c, record)
    visual = (0, 1, 6.5)
    target = (0, 0, 6.75)
    hoop = (0, 0, 10)
    rows = table('結果', '起點', '寫初速', '首次步末位置', '首個新增碰地步')
    for v in range(2, 8):
        for label, opponent, old in (
            (('基準', target, (0, -1, 0)), ('另給舊速', target, (1, 0, 0)))
            if v <= 4
            else (('基準', target, ZERO), ('查空', None, ZERO), ('抬高', (0, 1, 6.75), ZERO))
        ):
            a = ordinary(v, visual) if v <= 4 else delayed(v, opponent, visual, hoop)
            velocity = a.velocity(old)
            record(
                'steal-drop',
                '套用' if v <= 4 else 'StealIn',
                v,
                label,
                fmt(opponent) if opponent else None,
                fmt(visual),
                fmt(hoop),
                number(ANGLES.get(v)),
                fmt(old),
                fmt(a.write) if a.write else None,
                fmt(a.start),
                fmt(velocity),
            )
            first = hit = None
            for j, t in enumerate(samples(a.start, velocity, [0.125] * 16), 1):
                r = t.result
                record(
                    'steal-bounces',
                    v,
                    label,
                    j,
                    number(t.total),
                    fmt(r.point),
                    fmt(r.velocity),
                    len(r.crossings),
                    len(t.new),
                )
                if j == 1:
                    first = fmt(r.point)
                if hit is None and t.new:
                    hit = j
            if label == '基準':
                rows.append(
                    row(v, fmt(a.start), fmt(a.write) if a.write else '未見，另給 0,−1,0', first, hit or '—')
                )
    document(
        'drop',
        '撥掉後往哪飛？結果 2 留下一個未知數',
        [
            [
                '## `480650(2)` 只排入一個整數',
                '',
                'B.v55 寫 +1144，B.v56 寫 +1072。`480730` 稍後讀它們，分別交 B.v53 和 v48。下面假定期間無其他寫入，不把排入當下當作已移動。`steal-launches` 核每次虛呼前的連續三格，單列到不了的那組。',
                '',
                '* [普通撥](steal-apply.md)：先讀 V+12 三格。排 2，按 +1752 寫初速，再交剛才 V 的位置。三個比較依次為 **4、3、4**。第一支結束直接跳 `51F330`；沒中才到 3 和另一個 4。若值不變，`51F32E` 即使備好 `(2,−1,0)` 也不會走。**結果 2 沒有這次 v55**，+1144 原值不能用這裡推出。`51F440` 另設 Y=1 在交位置後。',
                '* [21:9 的事件](steal-event.md)：依 +1424 查人，找到取 R.v35，否則 V+12。起點取其 XZ、Y=1。另讀一次該來源，從 Y 歸零的 L+356 **減去三軸來源**。5、6 先依 `518CC0` 繞 Y 轉 +1.3f、−1.3f 弧度，7 不轉。再 `487D60` 單位化，**最後**把 Y 改成 6.5。不是把水平速度乘 6.5。',
            ],
            [
                '## 沿用[掉球](pick-ground.md)的步序',
                '',
                '設 V+12=(0,1,6.5)、R=(0,0,6.75)、L+356=(0,0,10)，K=2。步長 .125，狀態 2 保持十六步。`steal-bounces` 每步從發射重算；算例不拿世界座標反推哪一幀的節點，也不預設有人再撿。',
                *rows,
                '',
                '`steal-drop` 另給舊速、查人失敗、對方抬高，分列「此次寫入」與「假設後來讀到」。兩次取點假定無位移；三角函式用數值示意，非外部函式逐位重現。',
            ],
        ],
        check,
    )
