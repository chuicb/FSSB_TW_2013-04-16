"""Identify the physics object behind system.v17, its initial field values and live ball bounds."""

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact, sites, slot
from passing_probe import hx, slots
from pick_probe import BALL, SYSTEM, document
from step_bounds import index, rectangles
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'pick-physics': 'source vt slot target useVA result',
    'pick-limits': 'K component dataOffset loadVA writeVA readVA physOffset value L13 B1232',
    'pick-space': 'K ballXmin ballXmax ballZmin ballZmax C1900 actorXmin actorXmax actorZmin actorZmax',
}
FLOOR = single(0.12)
G = (0.0, single(-9.8), 0.0)
# CInGameLogicData +184…196, NOT the actor bounds, and not the ball's B+1232 copy.
INITIAL = (0x447B54, 0x447B63, 0x447B72, 0x447B81)
X = {1: (0x447C70, 0x447C7F), 2: (0x447DD4, 0x447DE3), 0: (0x447E7B, 0x447E86)}
READS = (0x447F5D, 0x447F6B, 0x447F7A, 0x447F89)
OFFSET = (8, 4, 16, 12)


def limits(k):
    lo, hi = {1: (-9, 9), 2: (-12, 12)}.get(k, (1, 12))
    return lo, hi, -8, 8


def verify(c, record):
    for n, f in ((1, 0xA0C6D0), (6, 0xA11CB0), (13, 0xA0B870)):
        slot(c, 'Game', n, f)
    for src, vt, n, fn, pc, offset in (
        ('工廠', 0x10BA114, 32, 0xB26C80, 0xB255F6, 'Sys+56'),
        ('Sys', SYSTEM, 17, 0xB25060, 0x480DC1, 'Sys+56'),
        ('Sys', SYSTEM, 17, 0xB25060, 0xA0C098, 'Sys+56'),
        ('Sys', SYSTEM, 17, 0xB25060, 0xA0C19D, 'Sys+56'),
        ('B', BALL, 23, 0x480B30, 0x480DC5, '5CE950'),
    ):
        slots(c, vt, {n: fn})
        record('pick-physics', src, hx(vt), n, hx(fn), hx(pc), offset)
    instructions(
        c,
        {
            0xB255E5: 'mov edx, dword ptr [ecx + 0xc]',
            0xB255F0: 'mov eax, dword ptr [edx + 0x80]',
            0xB255F6: 'call eax',
            0xB25601: 'mov dword ptr [ecx + 0x38], edx',
            0xB26CA8: 'push 0x50',
            0xB26CC5: 'call 0x5ce6a0',
            0xB26CF3: 'call 0x5ce800',
            0xB2506A: 'mov eax, dword ptr [eax + 0x38]',
            0x4804DC: 'mov ecx, dword ptr [ebp + 8]',
            0x4804DF: 'mov dword ptr [eax + 0x574], ecx',
            0xA0C827: 'mov edx, dword ptr [ecx + 0x374]',
            0xA0C834: 'mov ecx, dword ptr [eax + 0x88]',
            0xA0C83A: 'call 0x4804d0',
            0x480DA8: 'mov ecx, dword ptr [eax + 0x574]',
            0x480DBE: 'mov eax, dword ptr [edx + 0x44]',
            0x480DC1: 'call eax',
            0x480DC5: 'call 0x5ce950',
        },
    )
    instructions(
        c,
        {
            0x5CE6CB: 'mov dword ptr [eax], 0x10866a8',
            0x5CE6E0: 'call 0x481e40',
            0x5CE6ED: 'fld dword ptr [0x107e0d8]',
            0x5CE6F3: 'fstp dword ptr [esp]',
            0x5CE6F9: 'call 0x5ce880',
            0x5CE6FE: 'fldz',
            0x5CE700: 'fstp dword ptr [ebp - 0x18]',
            0x5CE703: 'fld dword ptr [0x1079e80]',
            0x5CE709: 'fstp dword ptr [ebp - 0x14]',
            0x5CE70C: 'fldz',
            0x5CE70E: 'fstp dword ptr [ebp - 0x10]',
            0x5CE714: 'add edx, 0x1c',
            0x5CE717: 'mov eax, dword ptr [ebp - 0x18]',
            0x5CE71A: 'mov dword ptr [edx], eax',
            0x5CE71C: 'mov ecx, dword ptr [ebp - 0x14]',
            0x5CE71F: 'mov dword ptr [edx + 4], ecx',
            0x5CE722: 'mov eax, dword ptr [ebp - 0x10]',
            0x5CE725: 'mov dword ptr [edx + 8], eax',
            0x5CE72B: 'fld dword ptr [0x107a8e8]',
            0x5CE731: 'fstp dword ptr [ecx + 0x14]',
            0x5CE813: 'fld dword ptr [0x107a8e8]',
            0x5CE819: 'fstp dword ptr [edx + 0x14]',
            0x5CE88A: 'fld dword ptr [ebp + 8]',
            0x5CE88D: 'fstp dword ptr [eax + 0x18]',
        },
    )
    reals(c, {0x5CE6ED: FLOOR, 0x5CE703: G[1], 0x5CE72B: 0.5, 0x5CE813: 0.5})
    instructions(
        c,
        {
            0x5548DE: 'call 0x4477f0',
            0x447889: 'call 0x447900',
            0x447B54: 'fld dword ptr [0x1079e88]',
            0x447B5A: 'fstp dword ptr [ecx + 0xb8]',
            0x447B63: 'fld dword ptr [0x1079e90]',
            0x447B69: 'fstp dword ptr [edx + 0xbc]',
            0x447B72: 'fld dword ptr [0x1079e58]',
            0x447B78: 'fstp dword ptr [eax + 0xc0]',
            0x447B81: 'fld dword ptr [0x1079e54]',
            0x447B87: 'fstp dword ptr [ecx + 0xc4]',
            0xA12832: 'call 0x447ba0',
            0x447BD4: 'mov ecx, dword ptr [eax + 0x1298]',
            0x447BDD: 'cmp dword ptr [ebp - 4], 1',
            0x447BE1: 'jne 0x447d4e',
            0x447BE7: 'mov edx, 1',
            0x447BEC: 'test edx, edx',
            0x447BEE: 'je 0x447c9f',
            0x447C70: 'fld dword ptr [0x1079ea4]',
            0x447C76: 'fstp dword ptr [ecx + 0xb8]',
            0x447C7F: 'fld dword ptr [0x1079ea0]',
            0x447C85: 'fstp dword ptr [edx + 0xbc]',
            0x447C9A: 'jmp 0x447d49',
            0x447D1F: 'fld dword ptr [0x1079e78]',
            0x447D25: 'fstp dword ptr [edx + 0xb8]',
            0x447D2E: 'fld dword ptr [0x1079e7c]',
            0x447D34: 'fstp dword ptr [eax + 0xbc]',
            0x447D4E: 'cmp dword ptr [ebp - 4], 2',
            0x447D52: 'jne 0x447dff',
            0x447DD4: 'fld dword ptr [0x1079e88]',
            0x447DDA: 'fstp dword ptr [eax + 0xb8]',
            0x447DE3: 'fld dword ptr [0x1079e90]',
            0x447DE9: 'fstp dword ptr [ecx + 0xbc]',
            0x447E7B: 'fld1',
            0x447E7D: 'fstp dword ptr [ecx + 0xb8]',
            0x447E86: 'fld dword ptr [0x1079e90]',
            0x447E8C: 'fstp dword ptr [edx + 0xbc]',
        },
    )
    reals(
        c,
        {
            **dict(zip(INITIAL, limits(2), strict=True)),
            0x447C70: -9,
            0x447C7F: 9,
            0x447D1F: -7.8,
            0x447D2E: 7.8,
            0x447DD4: -12,
            0x447DE3: 12,
            0x447E86: 12,
        },
    )
    instructions(
        c,
        {
            0x447F5D: 'fld dword ptr [ecx + 0xb8]',
            0x447F63: 'fstp dword ptr [eax]',
            0x447F6B: 'fld dword ptr [eax + 0xbc]',
            0x447F71: 'fstp dword ptr [edx + 4]',
            0x447F7A: 'fld dword ptr [edx + 0xc0]',
            0x447F80: 'fstp dword ptr [ecx + 8]',
            0x447F89: 'fld dword ptr [ecx + 0xc4]',
            0x447F8F: 'fstp dword ptr [eax + 0xc]',
            0xA0C85A: 'call 0x447f50',
            0xA0C887: 'call 0x481160',
            0x48116D: 'fstp dword ptr [eax + 0x4d0]',
            0x481179: 'fstp dword ptr [ecx + 0x4d4]',
            0x481185: 'fstp dword ptr [edx + 0x4d8]',
            0x481191: 'fstp dword ptr [eax + 0x4dc]',
            0xA0BED7: 'lea ecx, [ebp - 0x48]',
            0xA0BEDB: 'call 0x554890',
            0xA0BEE2: 'call 0x447f50',
            0xA0BF00: 'call 0x57b3c0',
            0xA0BF11: 'call 0x57b3e0',
            0xA0BFE8: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA0C028: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA0C034: 'cmp dword ptr [ebp - 0x10c], 2',
            0xA0C03B: 'jne 0xa0c148',
            0xA0C053: 'mov dword ptr [edx + 0x76c], 0',
            0xA0C05E: 'fld dword ptr [ebp - 0x3c]',
            0xA0C065: 'fld dword ptr [ebp - 0x40]',
            0xA0C06C: 'fld dword ptr [ebp - 0x44]',
            0xA0C073: 'fld dword ptr [ebp - 0x48]',
            0xA0C095: 'mov eax, dword ptr [edx + 0x44]',
            0xA0C098: 'call eax',
            0xA0C09C: 'call 0x5ce840',
            0xA0C15A: 'mov dword ptr [eax + 0x76c], 1',
            0xA0C165: 'fld dword ptr [ebp - 0x3c]',
            0xA0C16C: 'fld dword ptr [ebp - 0x40]',
            0xA0C173: 'fld dword ptr [ebp - 0x44]',
            0xA0C17A: 'fld dword ptr [ebp - 0x48]',
            0xA0C19A: 'mov eax, dword ptr [edx + 0x44]',
            0xA0C19D: 'call eax',
            0xA0C1A1: 'call 0x5ce840',
            0x5CE84A: 'fld dword ptr [ebp + 8]',
            0x5CE84D: 'fstp dword ptr [eax + 8]',
            0x5CE853: 'fld dword ptr [ebp + 0xc]',
            0x5CE856: 'fstp dword ptr [ecx + 4]',
            0x5CE85C: 'fld dword ptr [ebp + 0x10]',
            0x5CE85F: 'fstp dword ptr [edx + 0x10]',
            0x5CE865: 'fld dword ptr [ebp + 0x14]',
            0x5CE868: 'fstp dword ptr [eax + 0xc]',
        },
    )
    require(sites(c, 0xA0B870, 0x5CE840) == (0xA0C09C, 0xA0C1A1), 'both physics paths')
    witnesses(
        c,
        {
            138286: '447900',
            138366: '192',
            138379: '4760',
            138392: '-9.0',
            138412: '-12.0',
            138427: '1.0',
            138467: '46)',
            138470: '49)',
            163592: '349',
            163945: '308',
            257642: 'possible_ctor_or_dtor_71',
            322277: '0.12f',
            322279: '-9.8f',
            322330: '3)',
            813803: '447F50',
            813822: '4760',
            813831: '5CE840',
            813864: '5CE840',
            814040: '481160',
            816772: '447BA0',
            942331: '14)',
            942527: '+ 128)',
            942528: '14)',
            943383: 'CPhysicSys',
        },
    )


def report(c, sc, record, check):
    verify(c, record)
    rects = rectangles(sc)
    rows = table('K', '球 X', '球 Z', 'C+1900', '角色 X', '角色 Z')
    for k in (0, 1, 2):
        values = limits(k)
        rect = rects[index(k)]
        call = 0xA0C09C if k else 0xA0C1A1
        for i, (term, load, read, off, value) in enumerate(
            zip(('minX', 'maxX', 'minZ', 'maxZ'), (*X[k], *INITIAL[2:]), READS, OFFSET, values, strict=True)
        ):
            store = load + (2 if load == 0x447E7B else 6)
            record(
                'pick-limits',
                k,
                term,
                184 + i * 4,
                hx(load),
                hx(store),
                hx(read),
                off,
                value,
                hx(call),
                1232 + i * 4,
            )
        actor = (rect.low_x, rect.high_x, rect.low_z, rect.high_z)
        record('pick-space', k, *values, index(k), *map(compact, actor))
        rows.append(
            row(
                k if k else '其他（例 0）',
                fmt(values[:2]),
                fmt(values[2:]),
                index(k),
                fmt(actor[:2]),
                fmt(actor[2:]),
            )
        )
    document(
        'space',
        '球的地板是 0.12，邊界也不是角色那四個數',
        [
            [
                '## 同一支系統虛表，三個使用點',
                '',
                '以 Win32 表 `10B9FCC` 和工廠表 `10BA114` 為前提。系統 v1 的 `B255F6` 交工廠 v32；`B26C80` 取 80 B、呼 `5CE6A0` 和 `5CE800`。回傳存 Sys+56，系統 v17 `B25060` 正取這格。Game.v1 由 `A0C83A` 將 L+884 指向的系統交 `4804D0` 存 B+1396，球 [v23](pick-ground.md) 從這裡取系統 v17 的結果給 `5CE950`。',
                '',
                '* 記物理物件為 **W**。建構時 `5CE880` 寫 W+24=`float(.12)`，W+28 的三軸是 `(0,float(−9.8),0)`。W+20 也寫 .5，但 `5CEADB` 等用的是 **PE 字面 0.5**；別拿 W+20 當 [撞地的回彈倍率](pick-flight.md)。',
                '* W+40 起六個 float，接 W+64 的接觸列。`480DC1` 是取物件，`480DC5` 才是呼計算。這是初值與此處的欄位用途，不宣稱任意時刻沒有覆寫。',
            ],
            [
                '## 四個實參由哪裡來',
                '',
                '`554890 → 4477F0 → 447900` 給 `CInGameLogicData` 的 +184…196 初值 −12、12、−8、8。Game.v6 `A12832 → 447BA0` 依 K（I+4760）重設前兩個。K=1 另有實體 ±7.8，但 `447BE7` 設 edx=1，`test` 後不會跳到 `447C9F`。',
                '',
                'Game.v13 `A0BEE2 → 447F50` 取四值。若進逐員迴圈，K=1、2 走 `A0C09C`，否則 `A0C1A1`，都交 `5CE840`，按順序寫 **W+8、4、16、12**。另有 Game.v1 `A0C887 → 481160` 抄到 B+1232…1244；不能拿那份快照代替 W。`pick-limits.tsv` 逐格列出讀寫點。',
                *rows,
                '',
                '右半按[角色限場](step-bounds.md)從 `LogicEdit.bml` 再取。角色鉗位、球的終點折回、`L+356` 的參考點是三回事。這裡假設先完成前述 K 設定，再走 v13，未以球的位置反推場地單位。',
            ],
        ],
        check,
    )
