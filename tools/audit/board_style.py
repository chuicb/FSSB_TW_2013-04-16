"""Direction 1 can replace the proposed bit and point after 50E260. Resolve the actual values sent."""

from itertools import product
from typing import NamedTuple

from board_predict import Actor, Read
from board_probe import NUMBERS, document
from board_reach import angle, reach
from client import instructions, require, row, single, table
from creation_ui import witnesses
from jumper_curve import show
from passing_probe import hx, indexed
from passing_ranges import neighbor
from steal_probe import distance, number
from step_probe import reals
from step_spatial import ZERO, fmt, vec

TABLES = {
    'board-style': 'direction caseVA P781 raw odd no',
    'board-retest': 'direction flag698C B1276 B1272 B1338 B1346 B1348 sendClear1340 receiveClear1340',
    'board-replace': 'case role B1346 B1348 flag self B1212 owner gap maxGap angle limit height selfDistance ownerDistance value saved C1612',
}
ARMS = (0x50EDB6, 0x50EDBF, 0x50F2B5, 0x50F2E4, 0x50F313)


def style(direction, p781=0, raw=0):
    require(direction in range(5) and 0 <= raw < 32768, 'direction and rand domain')
    if not direction:
        return 5
    return 8 + direction if p781 and raw % 2 else 2 * direction - 1


def retest(b, direction, enabled=1, *, reply=False):
    alt = enabled == 1 and b.backup == 1 and b.state == 2 or b.f1346
    if reply:
        return bool((alt or b.f1348) and not b.f1338)
    return bool(direction == 1 and (alt and not b.f1338 or b.f1348))


class Again(NamedTuple):
    gap: float
    cap: float
    angle: float
    upper: int
    height: float | None = None
    own: float | None = None
    other: float | None = None

    def passes(self, y):
        return (
            self.angle < self.upper
            and self.gap < self.cap
            and single(y) > 2
            and (self.height is None or (self.height > single(y) and self.own < self.other))
        )


def repeat(actor, b, goal, owner):
    p = vec(b.point)
    gap = distance(actor.point, p)
    a = angle(p, goal, actor.point)
    limit = 180 if b.f1348 else 45
    if not b.f1348 or actor.role != 3:
        return Again(gap, single(1.8), a, limit)
    require(owner is not None, '1348 role 3 needs player at B1284')
    s = actor.stats
    cap = single((s.jump + 1.5 * s.rebound) / 4 * single(0.014) + single(0.95))
    return Again(gap, cap, a, limit, reach(s).height, distance(goal, actor.point), distance(goal, owner))


class Proposal(NamedTuple):
    no: int
    value: int
    target: tuple | None  # None if never written and initial value unknown
    test: Again | None


def propose(actor, b, goal, direction, flag, *, first=None, prior=None, owner=None, enabled=1, p781=0, raw=0):
    """first is the write at 50E67C / 50EBCC; prior is whatever may have preceded it."""
    no = style(direction, p781, raw)
    target = prior if first is None else first
    test = None
    if retest(b, direction, enabled):
        test = repeat(actor, b, goal, owner)
        flag = int(test.passes(b.point[1]))
        if flag:
            target = vec(b.point)
    return Proposal(no, flag, target, test)


def verify(c):
    require(tuple(indexed(c, 0x50F45C, i) for i in range(5)) == ARMS, '16 directions')
    instructions(
        c,
        {
            0x50ED7F: 'call 0xaeaa00',
            0x50ED84: 'and eax, 0x80000001',
            0x50ED89: 'jns 0x50ed90',
            0x50ED8B: 'dec eax',
            0x50ED8C: 'or eax, 0xfffffffe',
            0x50ED8F: 'inc eax',
            0x50ED90: 'mov dword ptr [ebp - 4], eax',
            0x50ED9C: 'cmp dword ptr [ebp - 0xc8], 4',
            0x50EDA3: 'ja 0x50f340',
            0x50EDAF: 'jmp dword ptr [ecx*4 + 0x50f45c]',
            0x50EDB6: 'mov byte ptr [ebp - 5], 5',
            0x50EDCB: 'movzx ecx, byte ptr [eax + 0x30d]',
            0x50EDD4: 'je 0x50ede8',
            0x50EDD6: 'cmp dword ptr [ebp - 4], 0',
            0x50EDDA: 'jne 0x50ede2',
            0x50EDDC: 'mov byte ptr [ebp - 5], 1',
            0x50EDE0: 'jmp 0x50ede6',
            0x50EDE2: 'mov byte ptr [ebp - 5], 9',
            0x50EDE6: 'jmp 0x50edec',
            0x50EDE8: 'mov byte ptr [ebp - 5], 1',
            0x50EDEC: 'cmp dword ptr [0x11b698c], 1',
            0x50EDF3: 'jne 0x50ee36',
            0x50EE01: 'cmp dword ptr [eax + 0x4fc], 1',
            0x50EE08: 'jne 0x50ee36',
            0x50EE16: 'cmp dword ptr [edx + 0x4f8], 2',
            0x50EE1D: 'jne 0x50ee36',
            0x50EE2B: 'movzx edx, byte ptr [ecx + 0x53a]',
            0x50EE34: 'je 0x50ee7f',
            0x50EE42: 'movzx edx, byte ptr [ecx + 0x542]',
            0x50EE4B: 'je 0x50ee64',
            0x50EE59: 'movzx edx, byte ptr [ecx + 0x53a]',
            0x50EE62: 'je 0x50ee7f',
            0x50EE70: 'movzx edx, byte ptr [ecx + 0x544]',
            0x50EE79: 'je 0x50f2b0',
            0x50EE8B: 'mov byte ptr [ecx + 0x53c], 0',
            0x50EEB2: 'mov eax, dword ptr [edx + 0x8c]',
            0x50EEB8: 'call eax',
            0x50EECD: 'fstp dword ptr [ebp - 0x24]',
            0x50EEE8: 'call edx',
            0x50EF1B: 'call 0x53a560',
            0x50EF20: 'fstp dword ptr [ebp - 0xc]',
            0x50EF23: 'fld dword ptr [0x107e6f0]',
            0x50EF29: 'fstp dword ptr [ebp - 0x1c]',
            0x50EF2C: 'fld dword ptr [0x107e90c]',
            0x50EF32: 'fstp dword ptr [ebp - 0x10]',
            0x50EF35: 'mov dword ptr [ebp - 0x18], 1',
            0x50EF48: 'movzx edx, byte ptr [ecx + 0x544]',
            0x50EF51: 'je 0x50f159',
            0x50EF57: 'fld dword ptr [0x107e6c8]',
            0x50EF66: 'cmp dword ptr [eax + 0x5a4], 3',
            0x50EF6D: 'jne 0x50f159',
            0x50EFA1: 'mov eax, dword ptr [edx + 0x504]',
            0x50EFAB: 'call 0x57b2b0',
            0x50EFCB: 'call eax',
            0x50EFD9: 'add edx, 0x164',
            0x50F010: 'call 0x53a560',
            0x50F015: 'fstp dword ptr [ebp - 0x30]',
            0x50F024: 'add eax, 0x164',
            0x50F044: 'add ecx, 0x4bc',
            0x50F065: 'call 0x53a560',
            0x50F06A: 'fstp dword ptr [ebp - 0x40]',
            0x50F079: 'fild dword ptr [eax + 0x38]',
            0x50F088: 'fild dword ptr [edx + 0x48]',
            0x50F08B: 'fmul qword ptr [0x107e428]',
            0x50F091: 'faddp st(1)',
            0x50F093: 'fdiv qword ptr [0x107ab58]',
            0x50F099: 'fmul qword ptr [0x107f3f8]',
            0x50F09F: 'fadd qword ptr [0x107e730]',
            0x50F0A5: 'fstp dword ptr [ebp - 0x1c]',
            0x50F0B5: 'fld dword ptr [ecx + 0x1ec]',
            0x50F0CA: 'fild dword ptr [eax + 0x48]',
            0x50F0DD: 'fild dword ptr [edx + 0x38]',
            0x50F0E4: 'call 0x50ece0',
            0x50F0EC: 'fstp dword ptr [ebp - 0x48]',
            0x50F113: 'call eax',
            0x50F121: 'fld dword ptr [ecx + 4]',
            0x50F124: 'fstp dword ptr [ebp - 0x9c]',
            0x50F12A: 'fld dword ptr [ebp - 0x9c]',
            0x50F130: 'fld dword ptr [ebp - 0x48]',
            0x50F133: 'fcompp',
            0x50F135: 'fnstsw ax',
            0x50F137: 'test ah, 0x41',
            0x50F13A: 'jp 0x50f143',
            0x50F13C: 'mov dword ptr [ebp - 0x18], 0',
            0x50F143: 'fld dword ptr [ebp - 0x30]',
            0x50F146: 'fld dword ptr [ebp - 0x40]',
            0x50F149: 'fcompp',
            0x50F14B: 'fnstsw ax',
            0x50F14D: 'test ah, 1',
            0x50F150: 'jne 0x50f159',
            0x50F152: 'mov dword ptr [ebp - 0x18], 0',
            0x50F178: 'call eax',
            0x50F19B: 'add edx, 0x164',
            0x50F1D2: 'call 0x53df30',
            0x50F1E0: 'je 0x50f2a0',
            0x50F1E6: 'fld dword ptr [ebp - 0xc]',
            0x50F1E9: 'fld dword ptr [ebp - 0x1c]',
            0x50F1EC: 'fcompp',
            0x50F1EE: 'fnstsw ax',
            0x50F1F0: 'test ah, 0x41',
            0x50F1F3: 'jne 0x50f2a0',
            0x50F220: 'call eax',
            0x50F22E: 'fld dword ptr [ecx + 4]',
            0x50F231: 'fstp dword ptr [ebp - 0xa4]',
            0x50F237: 'fld dword ptr [ebp - 0xa4]',
            0x50F23D: 'fcomp qword ptr [0x111e350]',
            0x50F243: 'fnstsw ax',
            0x50F245: 'test ah, 0x41',
            0x50F248: 'jne 0x50f2a0',
            0x50F24A: 'cmp dword ptr [ebp - 0x18], 0',
            0x50F24E: 'je 0x50f2a0',
            0x50F250: 'mov dword ptr [ebp + 0xc], 1',
            0x50F280: 'call eax',
            0x50F288: 'add ecx, 0x64c',
            0x50F2A9: 'mov dword ptr [ebp + 0xc], 0',
        },
    )
    instructions(
        c,
        {
            0x50F2C1: 'movzx ecx, byte ptr [eax + 0x30d]',
            0x50F2C8: 'test ecx, ecx',
            0x50F2CA: 'je 0x50f2de',
            0x50F2CC: 'cmp dword ptr [ebp - 4], 0',
            0x50F2D0: 'jne 0x50f2d8',
            0x50F2D2: 'mov byte ptr [ebp - 5], 3',
            0x50F2D6: 'jmp 0x50f2dc',
            0x50F2D8: 'mov byte ptr [ebp - 5], 0xa',
            0x50F2DC: 'jmp 0x50f2e2',
            0x50F2DE: 'mov byte ptr [ebp - 5], 3',
            0x50F2F0: 'movzx ecx, byte ptr [eax + 0x30d]',
            0x50F2F7: 'test ecx, ecx',
            0x50F2F9: 'je 0x50f30d',
            0x50F2FB: 'cmp dword ptr [ebp - 4], 0',
            0x50F2FF: 'jne 0x50f307',
            0x50F301: 'mov byte ptr [ebp - 5], 5',
            0x50F305: 'jmp 0x50f30b',
            0x50F307: 'mov byte ptr [ebp - 5], 0xb',
            0x50F30B: 'jmp 0x50f311',
            0x50F30D: 'mov byte ptr [ebp - 5], 5',
            0x50F31F: 'movzx ecx, byte ptr [eax + 0x30d]',
            0x50F326: 'test ecx, ecx',
            0x50F328: 'je 0x50f33c',
            0x50F32A: 'cmp dword ptr [ebp - 4], 0',
            0x50F32E: 'jne 0x50f336',
            0x50F330: 'mov byte ptr [ebp - 5], 7',
            0x50F334: 'jmp 0x50f33a',
            0x50F336: 'mov byte ptr [ebp - 5], 0xc',
            0x50F33A: 'jmp 0x50f340',
            0x50F33C: 'mov byte ptr [ebp - 5], 7',
            0x50F340: 'cmp dword ptr [0x11b6aec], 0',
            0x50F35E: 'mov eax, dword ptr [edx + 0xe20]',
            0x50F396: 'movzx edx, byte ptr [ecx + 0x544]',
            0x50F3B6: 'mov byte ptr [edx + 0x247], cl',
            0x50F3BC: 'cmp dword ptr [ebp + 0xc], 0',
            0x50F3C0: 'jle 0x50f3d7',
            0x50F3D1: 'mov byte ptr [edx + 0x248], cl',
            0x50F3DD: 'add eax, 0x64c',
            0x50F3FD: 'add ecx, 0x4bc',
            0x50F418: 'mov edx, dword ptr [ebp + 0xc]',
            0x50F41B: 'push edx',
            0x50F41C: 'movzx eax, byte ptr [ebp - 5]',
            0x50F420: 'push eax',
            0x50F421: 'push 0x10',
            0x50F44C: 'mov eax, dword ptr [edx + 0x88]',
            0x50F452: 'call eax',
        },
    )
    reals(
        c,
        {
            0x50EF23: single(1.8),
            0x50EF2C: 45,
            0x50EF57: 180,
            0x50F08B: 1.5,
            0x50F093: 4,
            0x50F099: single(0.014),
            0x50F09F: single(0.95),
            0x50F23D: 2,
        },
    )
    witnesses(
        c,
        {
            225164: 'v35 = sub_AEAA00() % 2;',
            225167: 'case 0:',
            225171: 'if ( *(_BYTE *)(*((_DWORD *)this + 314) + 781) != 0 )',
            225182: 'if ( dword_11B698C == 1',
            225186: ' 1346) != 0 && *(_BYTE *)(*((_DWORD *)this + 372) + 1338) == 0',
            225187: '|| *(_BYTE *)(*((_DWORD *)this + 372) + 1348) != 0 )',
            225189: '*(_BYTE *)(*((_DWORD *)this + 372) + 1340) = 0;',
            225198: ' v28, *(float *)v4, *(_DWORD *)(v4 + 4), *(_DWORD *)(v4 + 8));',
            225203: 'if ( *(_BYTE *)(*((_DWORD *)this + 372) + 1348) != 0 )',
            225206: 'if ( *((_DWORD *)this + 361) == 3 )',
            225209: 'v25 = sub_57B2B0(v21, *(_DWORD *)(*((_DWORD *)this + 372) + 1284));',
            225211: 'sub_53A560(',
            225219: 'sub_53A560(',
            225227: ' + 56) + (double)*(int *)(*((_DWORD *)this + 314) + 72) * 1.5)',
            225233: 'v20 = sub_50ECE0(v8, v9, *(float *)(*((_DWORD *)this + 314) + 492));',
            225238: 'if ( v20 <= (double)v12 )',
            225240: 'if ( v22 >= (double)v24 )',
            225257: 'if ( v31',
            225258: '&& v29 > (double)v33',
            225262: '+ 4) > 2.0',
            225265: 'a3 = 1;',
            225269: '*((_DWORD *)this + 403) = *v6;',
            225275: 'a3 = 0;',
            225324: 'if ( *(_BYTE *)(*((_DWORD *)this + 372) + 1348) == 0 && v19 != 0 )',
            225326: '++*(_BYTE *)(v19 + 583);',
            225328: '++*(_BYTE *)(v19 + 584);',
            225334: '16,',
            225336: 'a3,',
            225340: '*((_DWORD *)this + 403),',
        },
    )


def report(c, record, check):
    verify(c)
    require({style(i, 1, k) for i, k in product(range(5), range(2))} == set(NUMBERS), 'ordinary numbers')
    rows = table('方向', '落點', '沒開／偶數', '開且奇數')
    for i, pc in enumerate(ARMS):
        for powered, raw in product(range(2), (0, 1, 32766, 32767)):
            record('board-style', i, hx(pc), powered, raw, raw % 2, style(i, powered, raw))
        rows.append(row(i, hx(pc), style(i), style(i, 1, 1)))
    for i, k, old, state, tipped, loose, up in product(
        range(5), (0, 1, 2), (1, 3), (1, 2, 3), range(2), range(2), range(2)
    ):
        b = Read(ZERO, 0, state, old, f1338=tipped, f1346=loose, f1348=up)
        record(
            'board-retest',
            i,
            k,
            old,
            state,
            tipped,
            loose,
            up,
            int(retest(b, i, k)),
            int(retest(b, i, k, reply=True)),
        )
    trials = table('例', '角色', '交旗', '距／限', '角／限', '現高', '送值', '送第二點')
    for label, role, up, x, point in (
        ('過', 2, 0, 2, (1.0, 3.0, 0)),
        ('過高仍過', 2, 0, 2, (1.0, 4.0, 0)),
        ('下界', 2, 0, 2, (1.0, 2.0, 0)),
        ('距等', 2, 0, single(2.8), (1, 3.0, 0)),
        ('背側', 2, 1, 1, (-0.25, 3.0, 0)),
        ('垂直', 2, 1, 1, (0.0, 3.0, 0.25)),
        ('同距', 3, 1, 2, (1.0, 3.0, 0)),
        ('近', 3, 1, 1.5, (1.0, 3.0, 0)),
        ('上界', 3, 1, 1.5, (1.0, single(3.55), 0)),
        ('下沿', 3, 1, 1.5, (1.0, neighbor(2, 1), 0)),
    ):
        b = Read(point, 0, f1346=1 - up, f1348=up)
        owner = (2, 0, 0)
        actor = Actor((x, 0, 0), role=role)
        for flag in (0, 1):
            first = (1, 3, 0.5) if flag else None
            p = propose(actor, b, ZERO, 1, flag, first=first, owner=owner)
            t = p.test
            record(
                'board-replace',
                label,
                role,
                b.f1346,
                b.f1348,
                flag,
                fmt(actor.point),
                fmt(point),
                fmt(owner),
                *map(number, t),
                p.value,
                show(first),
                show(p.target),
            )
            if flag != p.value:
                trials.append(
                    row(
                        label,
                        role,
                        flag,
                        f'{number(t.gap)}／{number(t.cap)}',
                        f'{number(t.angle)}／{t.upper}',
                        number(point[1]),
                        p.value,
                        show(p.target) or '未給',
                    )
                )
    document(
        'style',
        '強力籃板換號，方向 1 還能改旗',
        [
            [
                '## 先抽，再看方向與 P+781',
                '',
                '`50ED7F` 呼 `AEAA00`，以 %2 的餘數選。即使方向 0 也到這次抽值，不由偶奇推機率。+781 是[解旗 F45，商店第 107 列強力籃板](skill-flags.md)。`board-style` 給首末兩對整數，選號與提交的值分開。',
                *rows,
                '',
                '「方向 1」含 [50E505 的提早退出](board-predict.md)，未必量過角。方向 0 和普通方向 3 都能給 5，但方向 0 不會給 11。',
            ],
            [
                '## 再量 B.v35，不一定保留先前結果',
                '',
                '令 A = 698C 恰 1 且備份 1 且球 2，或 B+1346 非零。只有**方向 1** 且「A 且 +1338 零」或「+1348 非零」成立（兩項都需要方向 1），才清 B+1340 並再判。接收時清 +1340 的括號不同，見 `board-retest`。',
                '* B.v35 取現位，`50EF20` 存的是到自己的 XZ 距離。再以 L+356 為頂點，角度 <45、距離 <1.8f、現高 >2。+1348 開改 <180。',
                '* +1348 且角色 3，另找 B+1284 的人（假設找到），`50F015/06A` 存兩人各自到 L+356 的 XZ 距離，自己必須嚴格較近；**不是比較兩個 180**。改限距 f((J+1.5×R)/4×.014f+.95f)，再要現高 < [通常 Y](board-reach.md)。',
                '* 全過改 1，覆寫 C+1612 為當下球；否則改 0，**不還原先前寫入**。此表故意給相反的入口旗。L+356 原點，自己在 X 軸，B+1284 的人在 (2,0,0)，J=R=50。前四列給 +1346，其後給 +1348。`board-replace` 還有未翻旗例。',
                *trials,
                '',
                '`50F452` 交 L.v34：鍵、16、號、值、C+1212 和 +1612 兩份 XYZ。值 0 也讀第二份，不知道舊值時不代零。6AEC、+3616 開且記錄在、+1348 零，+583 的 byte 加一，正值再加 +584，發生在 [Host](board-host.md) 以前。',
            ],
        ],
        check,
    )
