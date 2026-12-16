"""Check RTTI, initialization order, game variants and the five nearby +84 loads vs. reset."""

from itertools import product

from client import BASE, instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_probe import LAYERS, document
from jumper_route import follow
from opening_probe import census, slot
from passing_probe import hx

TABLES = {
    'gauge-init': 'offset field initial ctor reset',
    'gauge-modes': 'layer K F I6744 v1 setup setSites writes enabled v2 v3 v28 v36 v58 v59 v60 v62 v63 v96 v102',
    'gauge-before': 'fn Cline getVA storeVA',
}
# Single stores to A; the lists are methods on A+24 and A+36, not pointer stores.
INITIAL = (
    (4, '使用', 0, 0x438723, 0x438CCE),
    (24, '按鍵查作用', '清列', 0x43874C, 0x438CF7),
    (36, '格數列', '清列', 0x438757, 0x438D02),
    (48, '餘', 0, 0x4386FB, 0x438CA6),
    (52, '商', 0, 0x438705, 0x438CB0),
    (56, '格長', 100, 0x43870F, 0x438CBA),
    (60, '作用', 0, 0x4386F1, 0x438C9C),
    (64, '待加', 0, 0x438719, 0x438CC4),
    (68, '累積', 0, 0x43872F, 0x438CDA),
    (72, '時間項', 1, 0x438735, 0x438CE0),
    (76, '分差項', 0, 0x43873F, 0x438CEA),
    (80, '格變', 0, 0x43875F, 0x438D0A),
    (84, '異或欄', 0, 0x438769, 0x438D14),
)
EARLY = (
    (383214, 0x64D1C2, 0x64D1D9),
    (467515, 0x710443, 0x71045A),
    (580570, 0x817281, 0x817298),
    (871152, 0xA8C6F8, 0xA8C70F),
    (931197, 0xB0DC1C, 0xB0DC33),
)
# v1 v2 v3 v28 v36 v58 v59 v60 v62 v63 v96 v102
SLOTS = (1, 2, 3, 28, 36, 58, 59, 60, 62, 63, 96, 102)


def setters(layer, k, f, flag):
    """After 438C60, in these v1 slices only; 16 is an equality check, not a bit test."""
    require(layer in LAYERS, 'logic variant')
    if layer == 'GamePractice':
        return ((0x98648B, 0),)
    if k != 1 or flag:
        return ((0xA0CA6C if k == 2 else 0xA0CA7C, 0),)
    on = ((0xA0C952, 1),)
    return (*on, (0xA0C969, 0)) if f == 16 else on


def branch(layer, k, f, flag):
    if layer == 'GamePractice':
        return 0x986476, 0x986490, set()
    if k != 1 or flag:
        take = {0xA0C909 if k != 1 else 0xA0C943}
        if k != 2:
            take.add(0xA0CA25)
    else:
        take = set() if f == 16 else {0xA0C95E}
    return 0xA0C8CB, 0xA0CA81, take


def verify(c):
    # A PE32 complete-object locator is the DWORD immediately before vftable[0].
    vt = 0x107267C
    locator = c.u32(vt - 4)
    descriptor = c.u32(locator + 12)
    start = descriptor + 8 - BASE
    require(
        (locator, descriptor, c.u32(vt), c.pe[start : start + 19])
        == (0x111E61C, 0x1181158, 0x438790, b'.?AVCGaugeSystem@@\0'),
        'CGaugeSystem type descriptor',
    )
    census(
        c,
        {
            0x438650: (0x549CEB,),
            0x438C60: (0x98647D, 0xA0C8D2),
            0x4388A0: (0x438C79,),
            0x438C90: (0x438C81, 0xA13C45),
            0x438D20: (0x98648B, 0xA0C952, 0xA0C969, 0xA0CA6C, 0xA0CA7C),
        },
    )
    instructions(
        c,
        {
            0x549CC5: 'cmp dword ptr [0x11a8f60], 0',
            0x549CCC: 'jne 0x549d12',
            0x549CCE: 'push 0x58',
            0x549CEB: 'call 0x438650',
            0x549D0C: 'mov dword ptr [0x11a8f60], ecx',
            0x549D12: 'mov eax, dword ptr [0x11a8f60]',
            0x43867B: 'mov dword ptr [eax], 0x1072684',
            0x438684: 'mov dword ptr [0x11a8f60], ecx',
            0x438694: 'mov dword ptr [edx], 0x107267c',
            0x4386D6: 'call 0x4394c0',
            0x4386E5: 'call 0x4396c0',
            0x4386F1: 'mov dword ptr [eax + 0x3c], 0',
            0x4386FB: 'mov dword ptr [ecx + 0x30], 0',
            0x438705: 'mov dword ptr [edx + 0x34], 0',
            0x43870F: 'mov dword ptr [eax + 0x38], 0x64',
            0x438719: 'mov dword ptr [ecx + 0x40], 0',
            0x438723: 'mov dword ptr [edx + 4], 0',
            0x43872F: 'fstp dword ptr [eax + 0x44]',
            0x438735: 'mov dword ptr [ecx + 0x48], 1',
            0x43873F: 'mov dword ptr [edx + 0x4c], 0',
            0x43874C: 'call 0x439630',
            0x438757: 'call 0x439790',
            0x43875F: 'mov dword ptr [eax + 0x50], 0',
            0x438769: 'mov dword ptr [ecx + 0x54], 0',
            0x438C69: 'push 0x2d',
            0x438C6E: 'add ecx, 8',
            0x438C71: 'call 0x439370',
            0x438C79: 'call 0x4388a0',
            0x438C81: 'call 0x438c90',
            0x438C9C: 'mov dword ptr [eax + 0x3c], 0',
            0x438CA6: 'mov dword ptr [ecx + 0x30], 0',
            0x438CB0: 'mov dword ptr [edx + 0x34], 0',
            0x438CBA: 'mov dword ptr [eax + 0x38], 0x64',
            0x438CC4: 'mov dword ptr [ecx + 0x40], 0',
            0x438CCE: 'mov dword ptr [edx + 4], 0',
            0x438CD8: 'fldz',
            0x438CDA: 'fstp dword ptr [eax + 0x44]',
            0x438CE0: 'mov dword ptr [ecx + 0x48], 1',
            0x438CEA: 'mov dword ptr [edx + 0x4c], 0',
            0x438CF4: 'add ecx, 0x18',
            0x438CF7: 'call 0x439630',
            0x438CFF: 'add ecx, 0x24',
            0x438D02: 'call 0x439790',
            0x438D0A: 'mov dword ptr [eax + 0x50], 0',
            0x438D14: 'mov dword ptr [ecx + 0x54], 0',
            0x438D2A: 'mov ecx, dword ptr [ebp + 8]',
            0x438D2D: 'mov dword ptr [eax + 4], ecx',
            0x64D1C2: 'call 0x549ca0',
            0x64D1D9: 'mov dword ptr [ecx + 0x54], edx',
            0x710443: 'call 0x549ca0',
            0x71045A: 'mov dword ptr [eax + 0x54], ecx',
            0x817267: 'call 0xfe0cc4',
            0x817281: 'call 0x549ca0',
            0x817298: 'mov dword ptr [ecx + 0x54], edx',
            0xA8C6F8: 'call 0x549ca0',
            0xA8C70F: 'mov dword ptr [edx + 0x54], eax',
            0xB0DC1C: 'call 0x549ca0',
            0xB0DC33: 'mov dword ptr [eax + 0x54], ecx',
            0x98647D: 'call 0x438c60',
            0x986482: 'push 0',
            0x986484: 'call 0x549ca0',
            0x98648B: 'call 0x438d20',
            0xA0C8C2: 'add ecx, 0x1278',
            0xA0C8D2: 'call 0x438c60',
            0xA0C8FC: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA0C905: 'cmp dword ptr [ebp - 0x74], 1',
            0xA0C909: 'jne 0xa0c9e7',
            0xA0C934: 'mov cl, byte ptr [eax + 0x1a58]',
            0xA0C943: 'jne 0xa0c9e7',
            0xA0C949: 'push 1',
            0xA0C952: 'call 0x438d20',
            0xA0C95A: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA0C95E: 'jne 0xa0c96e',
            0xA0C960: 'push 0',
            0xA0C969: 'call 0x438d20',
            0xA0CA1E: 'cmp dword ptr [ebp - 0xa4], 2',
            0xA0CA25: 'jne 0xa0ca73',
            0xA0CA63: 'push 0',
            0xA0CA6C: 'call 0x438d20',
            0xA0CA73: 'push 0',
            0xA0CA7C: 'call 0x438d20',
            0xA0CD2E: 'fstp dword ptr [ecx + 0x3f0]',
            0xA0CD3A: 'mov dword ptr [edx + 0x364], 0',
            0xA13BF5: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA13BFE: 'cmp dword ptr [ebp - 0x1c], 1',
            0xA13C02: 'jne 0xa13c4a',
            0xA13C45: 'call 0x438c90',
        },
    )
    witnesses(
        c,
        {
            129943: 'dword_11A8F60 = this',
            129945: 'CGaugeSystem::`vftable',
            129958: '+ 56) = 100',
            130058: '(this + 8), 0x2D',
            130072: '+ 68) = 0.0',
            130078: '+ 84) = 0',
            252358: '00549CA0',
            749307: 'SetOwningNode(v8, nullptr)',
            814046: '+ 6744)',
            814061: '(v21 + 12) == 16',
            817335: 'sub_438C90',
            **{n: '(sub_549CA0() + 84) =' for n, *_ in EARLY},
        },
    )
    for n, pc, put in EARLY:
        require(c.fn(n) == c.fn_at(pc) == c.fn_at(put), 'same +84 reader')


def report(c, record, check):
    verify(c)
    init = table('A+', '用途簡記', '初值', '438650', '438C90')
    for off, field, value, ctor, reset in INITIAL:
        r = (off, field, value, hx(ctor), hx(reset))
        record('gauge-init', *r)
        init.append(row(*r))
    early = table('函式', 'C 行', '取 A', '寫 +84')
    for n, get, put in EARLY:
        r = (hx(c.fn(n)), n, hx(get), hx(put))
        record('gauge-before', *r)
        early.append(row(*r))
    modes = table('層', 'v1', 'v2', 'v3', 'v63', 'v96', 'v102')
    for layer in LAYERS:
        vt = c.vt['CLogicLayer_' + layer]
        targets = {i: c.u32(vt + 4 * i) for i in SLOTS}
        practice = layer == 'GamePractice'
        slot(c, layer, 1, 0x985E80 if practice else 0xA0C6D0)
        modes.append(row(layer, *(hx(targets[i]) for i in (1, 2, 3, 63, 96, 102))))
        for k, f, flag in product((0, 1, 2), (0, 1, 16, 17, 32, 128), range(2)):
            start, stop, take = branch(layer, k, f, flag)
            path = tuple(follow(c.asm(targets[1]), start, stop, take))
            (setup,) = [p for p, op, arg, _ in path if (op, arg) == ('call', '0x438c60')]
            sites = tuple(
                (pc, int(path[j - 3][2], 0))
                for j, (pc, op, arg, _) in enumerate(path)
                if (op, arg) == ('call', '0x438d20')
            )
            require(
                sites == setters(layer, k, f, flag) and setup < sites[0][0],
                'reset first; then setter arguments',
            )
            record(
                'gauge-modes',
                layer,
                k,
                f,
                flag,
                hx(targets[1]),
                hx(setup),
                csv(hx(pc) for pc, _ in sites),
                csv(value for _, value in sites),
                sites[-1][1],
                *(hx(targets[i]) for i in SLOTS[1:]),
            )
    document(
        'start',
        '從 549CA0 到 CGaugeSystem：同一個入口，開關不同',
        [
            [
                '## 不只靠名稱',
                '',
                '`549CC5` 查 `11A8F60`，需要時配 **0x58 B**，`549CEB → 438650`。建構時 `438694` 寫表 `107267C`，表首指 `438790`。從表前一格 `1072678 → 111E61C`，再讀 +12 得 `1181158`，+8 的 PE 名為 `.?AVCGaugeSystem@@`。對上 C L129942–129970。以下用 A 記 `549CA0()` 的回值。',
                '',
                '`438C60` 先交 A+8、45 給 `439370`，再 `4388A0` 寫[整表](gauge-source.md)，最後 `438C90`。重置的是下列欄位，**沒有把 45 項清掉**。在這兩處 +24/+36 列的是清列呼點。',
                *init,
            ],
            [
                '## 哪個 v1 開',
                *modes,
                '',
                '* Game、PlayGround 的 `A0C8D2` 都重建。K=I+4760 恰 1 且 **byte** I+6744=0，才 `A0C952 → 438D20(1)`。F=I+4740 **恰 16** 再 `A0C969` 寫 0。其餘 K 或旗另走 `A0CA6C / 7C` 寫 0。Game.v2 `A13C45` 在 K=1 分支另清。',
                '* Practice `98647D` 建，`98648B` 關。不能從 v59 同址認定也有同樣的接收分支。v96 是比分讀者，不是板上顯示；v102 是另一種事件。`gauge-modes` 在各 v1 切片逐指令跟隨，記錄每次 setter 而非只留最後值。F=17 等只是比較測試，**不推可入的房型或實際選層**。',
            ],
            [
                '## 不是沿用房裡的值',
                *early,
                '',
                '這五個位置都取輸入的一個 DWORD 寫 A+84；包括 [Room 6030](room-roster.md) L580570。若其後走上述建構或 `438C90`，`438D14` 已重寫為 **0**。不能把較早讀到的數字套到每次 HUD，也不據此斷言其他時刻永遠為 0。往下的可算例限定自重置起沒有再改。',
                '',
                'A 並非 [S 與 T](play-modes.md)。例如 Game、F=0、K=0 時，能開計次並不會開 A。',
            ],
        ],
        check,
    )
