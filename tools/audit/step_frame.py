"""Bridge FrameTask, the Game layer, and the global actor list. Slots alone do not imply calls."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import census, compact, slot
from passing_probe import CHAR, hx, ins, slots
from step_probe import document, reals
from step_render import D

TABLES = {
    'step-frame': 'order object offset count slot callVA entryVA',
    'step-clock': 'ms scale paused dt gameArgs actors',
    'step-visit': 'present dt D7009 D7008 F D1724 v23 dynamic consumeJ',
}
# Representative normal branch with one Game and Game render layer, no removal during iteration.
ORDER = (
    ('Task', 144, 152, 3, 0x5958CA, 0xA15760),
    ('Game', None, None, 14, 0xA16869, 0xA179A0),
    ('P', 40, None, 62, 0xA16A70, 0x484EC0),
    ('Game', 136, None, 23, 0xA16EEA, 0x480B30),
    ('Task', 100, 104, 4, 0x595914, 0x5E1E40),
    ('Task', 192, 224, 50, 0x595994, None),
    ('Task', None, None, None, 0x595A53, 0xB39150),
    ('11ED6A8', None, '11ED6AC', 23, 0xB391D1, 0x919710),
)


def seconds(ms, scale=None, paused=False):
    """Unsigned timer difference, two actual single stores. No assumption of a fixed update frequency."""
    require(0 <= ms < 2**32, 'elapsed milliseconds')
    dt = single(ms * single(0.001))
    if scale is not None:
        dt = single(dt * single(scale))
    return 0.0 if paused else dt


def visit(present, dt, alt, skip, flag, ready):
    """Registered at this iteration, non-null, D vtable. 7009 takes priority over 7008."""
    called = bool(present and single(dt) > 0)
    dynamic = called and (alt or not skip) and (flag != 64 or ready)
    return called, bool(dynamic), bool(dynamic and not alt)


def verify(c):
    census(c, {0x919710: (), 0xB39150: (0x595A53,), 0x916EF0: (0x579745,)})
    slots(c, 0x1083450, {3: 0x5955F0})
    slot(c, 'Game', 3, 0xA15760)
    slot(c, 'Game', 14, 0xA179A0)
    slots(c, CHAR, {62: 0x484EC0})
    slots(c, 0x107E0E4, {23: 0x480B30})
    slots(c, 0x1086FF8, {4: 0x5E1E40})
    slots(c, D, {1: 0xB8F740, 23: 0x919710})
    instructions(
        c,
        {
            0x59561F: 'movzx eax, byte ptr [0x11b1218]',
            0x595628: 'je 0x59562f',
            0x59562A: 'jmp 0x595d13',
            0x59562F: 'cmp dword ptr [0x11b6a8c], 0',
            0x595636: 'jne 0x5956f2',
            0x595692: 'mov dword ptr [0x11b1228], eax',
            0x5956B1: 'call dword ptr [0x106d800]',
            0x5956BC: 'call dword ptr [0x106d800]',
            0x5956C8: 'cmp eax, dword ptr [0x11b1224]',
            0x5956CE: 'jae 0x5956e3',
            0x5956D2: 'call dword ptr [0x106d148]',
            0x5956E6: 'add ecx, dword ptr [0x11b1228]',
            0x5956EC: 'mov dword ptr [0x11b1224], ecx',
            0x595715: 'call dword ptr [0x106d800]',
            0x595721: 'sub ecx, dword ptr [0x11b1220]',
            0x59572D: 'mov dword ptr [ebp - 0x1b0], 0',
            0x595737: 'fild qword ptr [ebp - 0x1b4]',
            0x595743: 'fstp dword ptr [ebp - 0x10]',
            0x595749: 'mov dword ptr [0x11b1220], edx',
            0x5957AC: 'movzx edx, byte ptr [ecx + 0xf0]',
            0x5957B5: 'je 0x5957c9',
            0x5957B7: 'fld dword ptr [ebp - 0x10]',
            0x5957C0: 'fmul dword ptr [eax + 0xe4]',
            0x5957C6: 'fstp dword ptr [ebp - 0x10]',
            0x5957CF: 'movzx edx, byte ptr [ecx + 0xfc]',
            0x5957D8: 'je 0x5957df',
            0x5957DA: 'fldz',
            0x5957DC: 'fstp dword ptr [ebp - 0x10]',
            0x5957F2: 'call 0x596580',
            0x5957FD: 'call 0x596250',
            0x595808: 'call 0x5969a0',
            0x5965DE: 'cmp dword ptr [eax + 0x98], 2',
            0x596600: 'mov dword ptr [ecx + edx*4 + 0x90], eax',
            0x596655: 'mov dword ptr [eax + 0x98], edx',
            0x595896: 'cmp eax, dword ptr [edx + 0x98]',
            0x59589C: 'jge 0x5958ce',
            0x59589F: 'fld dword ptr [ebp - 0x10]',
            0x5958BE: 'mov ecx, dword ptr [edx + ecx*4 + 0x90]',
            0x5958C7: 'mov edx, dword ptr [eax + 0xc]',
            0x5958CA: 'call edx',
            0xA16866: 'mov eax, dword ptr [edx + 0x38]',
            0xA16869: 'call eax',
            0xA16A4D: 'je 0xa16d2e',
            0xA16A54: 'fld dword ptr [ebp + 8]',
            0xA16A5D: 'mov ecx, dword ptr [eax + 0x28]',
            0xA16A6A: 'mov eax, dword ptr [edx + 0xf8]',
            0xA16A70: 'call eax',
            0xA16D29: 'jmp 0xa16a3a',
            0xA16EC7: 'fld dword ptr [ebp + 8]',
            0xA16ED3: 'mov edx, dword ptr [ecx + 0x88]',
            0xA16EE7: 'mov eax, dword ptr [edx + 0x5c]',
            0xA16EEA: 'call eax',
            0x5958E9: 'cmp edx, dword ptr [ecx + 0x68]',
            0x5958EF: 'fld dword ptr [ebp - 0x10]',
            0x59590B: 'mov ecx, dword ptr [ecx + eax*4 + 0x64]',
            0x595911: 'mov eax, dword ptr [edx + 0x10]',
            0x595914: 'call eax',
            0x595933: 'cmp eax, dword ptr [edx + 0xe0]',
            0x595966: 'fld dword ptr [ebp - 0x10]',
            0x595985: 'mov ecx, dword ptr [edx + ecx*4 + 0xc0]',
            0x59598E: 'mov edx, dword ptr [eax + 0xc8]',
            0x595994: 'call edx',
            0x595A4D: 'fld dword ptr [ebp - 0x10]',
            0x595A50: 'fstp dword ptr [esp]',
            0x595A53: 'call 0xb39150',
        },
    )
    instructions(
        c,
        {
            0x59860C: 'call 0xb45ec0',
            0xB46074: 'call 0xb38fa0',
            0xB38FA6: 'push 0x800',
            0xB38FAB: 'mov ecx, 0x11ed6a8',
            0xB38FB0: 'call 0xb3bf70',
            0xB3BFA4: 'mov dword ptr [ecx + 4], 0',
            0xB38FB5: 'push 1',
            0xB38FB7: 'mov ecx, 0x11ed6a8',
            0xB38FBC: 'call 0xb3c150',
            0xB38FC7: 'mov ecx, dword ptr [0x11ed6a8]',
            0xB38FCD: 'lea edx, [ecx + eax*4]',
            0xB38FD3: 'mov eax, 1',
            0xB38FD8: 'shl eax, 2',
            0xB38FDC: 'push 0',
            0xB38FE2: 'call 0xfe0cb8',
            0xB3C15C: 'mov ecx, dword ptr [eax + 4]',
            0xB3C15F: 'mov dword ptr [ebp - 4], ecx',
            0xB3C1BB: 'mov eax, dword ptr [edx + 4]',
            0xB3C1BE: 'add eax, dword ptr [ebp + 8]',
            0xB3C1C4: 'mov dword ptr [ecx + 4], eax',
            0xB3C1C7: 'mov eax, dword ptr [ebp - 4]',
            0xA129B8: 'call 0x579380',
            0xA129BD: 'mov dword ptr [ebp - 0x62e0], eax',
            0x579725: 'push 0x2f08',
            0x579745: 'call 0x916ef0',
            0x57974A: 'mov dword ptr [ebp - 0xc8], eax',
            0x57975C: 'mov eax, dword ptr [ebp - 0xc8]',
            0x579762: 'mov dword ptr [ebp - 0x4c], eax',
            0x57976F: 'mov edx, dword ptr [ebp - 0x4c]',
            0x579772: 'mov dword ptr [ecx + 0x2c], edx',
            0x916F1B: 'call 0x903e20',
            0x903E4B: 'call 0xb8f3f0',
            0xB8F41B: 'call 0xb46100',
            0xB4610A: 'call 0xb47b30',
            0xB47B5B: 'call 0xb391f0',
            0xB392ED: 'mov dword ptr [ecx + 0xcc], 0',
            0x916F2A: 'mov dword ptr [eax], 0x10a99e4',
            0x917047: 'mov byte ptr [edx + 0x1b60], 0',
            0x917051: 'mov byte ptr [eax + 0x1b61], 0',
            0xA12E8C: 'mov eax, dword ptr [edx + 0x28]',
            0xA12E94: 'mov edx, dword ptr [ebp - 0x62e0]',
            0xA12E9A: 'mov ecx, dword ptr [edx + 0x2c]',
            0xA12E9D: 'call 0x917350',
            0x917384: 'call 0xb8f710',
            0x9173AA: 'mov dword ptr [ecx + 0x764], edx',
            0x9173B9: 'mov dword ptr [eax + 0x1ad4], ecx',
            0xB8F731: 'call 0xb461e0',
            0xB461F7: 'call 0xb47cf0',
            0xB47D07: 'call 0xb395b0',
            0xB395D6: 'cmp dword ptr [ecx + 0xcc], 0',
            0xB395DD: 'jne 0xb39611',
            0xB395E5: 'push 1',
            0xB395E7: 'mov ecx, 0x11ed6a8',
            0xB395EC: 'call 0xb3c150',
            0xB395F7: 'mov ecx, dword ptr [0x11ed6a8]',
            0xB39600: 'mov dword ptr [ecx + eax*4], edx',
            0xB39609: 'mov dword ptr [eax + 0xcc], ecx',
            0xB39614: 'mov eax, dword ptr [edx + 0xcc]',
            0xB3961A: 'mov ecx, dword ptr [0x11ed6a8]',
            0xB39623: 'mov dword ptr [ecx + eax*4], edx',
            0xB8F76C: 'call 0xb39650',
            0xB39794: 'cmp dword ptr [0x11ed6a8], 0',
            0xB3979D: 'mov ecx, dword ptr [0x11ed6ac]',
            0xB397A9: 'mov eax, dword ptr [edx + 0xcc]',
            0xB397B2: 'jae 0xb397c9',
            0xB397C2: 'mov dword ptr [eax + edx*4], 0',
        },
    )
    instructions(
        c,
        {
            0xB39156: 'fld dword ptr [ebp + 8]',
            0xB39161: 'test ah, 0x41',
            0xB39164: 'jp 0xb39168',
            0xB39166: 'jmp 0xb391e4',
            0xB3916B: 'fstp dword ptr [0x11ed6a4]',
            0xB39179: 'mov dword ptr [0x11ed69c], eax',
            0xB3917E: 'mov dword ptr [ebp - 4], 1',
            0xB3918A: 'add ecx, 1',
            0xB39190: 'mov edx, dword ptr [0x11ed6ac]',
            0xB3919C: 'cmp eax, dword ptr [ebp - 8]',
            0xB3919F: 'jge 0xb391d5',
            0xB391A4: 'mov edx, dword ptr [0x11ed6a8]',
            0xB391AA: 'cmp dword ptr [edx + ecx*4], 0',
            0xB391AE: 'je 0xb391d3',
            0xB391B3: 'mov ecx, dword ptr [0x11ed6a8]',
            0xB391B9: 'mov edx, dword ptr [ecx + eax*4]',
            0xB391C0: 'fld dword ptr [ebp + 8]',
            0xB391C3: 'fstp dword ptr [esp]',
            0xB391CE: 'mov eax, dword ptr [edx + 0x5c]',
            0xB391D1: 'call eax',
            0xB391D3: 'jmp 0xb39187',
            0xB391DE: 'mov dword ptr [0x11ed6a0], ecx',
            0x919746: 'movzx ecx, byte ptr [eax + 0x1b61]',
            0x91974F: 'je 0x91983b',
            0x919780: 'cmp dword ptr [eax + 0x1284], 0x40',
            0x91978F: 'cmp dword ptr [ecx + 0x6bc], 0',
            0x9197B2: 'call 0xb8ff30',
            0x919836: 'jmp 0x91ac1a',
            0x919841: 'movzx edx, byte ptr [ecx + 0x1b60]',
            0x91984A: 'je 0x919851',
            0x91984C: 'jmp 0x91ac0f',
            0x91987C: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0x91988B: 'cmp dword ptr [edx + 0x6bc], 0',
            0x9198AE: 'call 0xb8ff30',
            0x9198B9: 'mov eax, dword ptr [edx + 0x1ad4]',
        },
    )
    reals(c, {0x595656: 250, 0x59565C: 1000, 0x59573D: single(0.001), 0xB39159: 0})
    witnesses(
        c,
        {
            277806: 'v24[11]',
            292253: '11B1218',
            292268: 'Sleep',
            292277: 'Time - dword_11B1220',
            292287: '228',
            292297: '152',
            292301: '104',
            292305: '224',
            292327: 'B39150',
            696700: 'CRenderCharacter',
            696937: 'B8F710',
            696941: '1717',
            698112: '7009',
            698553: 'B8FF30',
            816806: '579380',
            816907: 'v158[11]',
            818511: '248',
            818576: '136',
            953036: 'memset',
            953115: '11ED6AC',
            953118: '92',
            953243: '11ED6A8',
            953249: 'v3',
            953301: '204',
            959842: 'B395B0',
            994168: 'B461E0',
        },
    )


def report(c, record, check):
    verify(c)
    rows = []
    for i, (name, off, count, v, pc, fn) in enumerate(ORDER, 1):
        op, arg = ins(c, pc)[1:]
        require(
            op == 'call' and (arg == hex(fn) if v is None else f'+ {4 * v:#x}]' in ins(c, pc, -1)[2]), hx(pc)
        )
        record('step-frame', i, name, off, count, v, hx(pc), hx(fn))
        rows.append(
            row(
                hx(pc),
                name,
                off if off is not None else '—',
                count or '—',
                f'v{v}' if v is not None else '直接',
                hx(fn) or '依畫面',
            )
        )
    for ms, scale, paused in product((0, 4, 16, 100, 125, 250), (None, 0, 0.5, 1.5), range(2)):
        dt = seconds(ms, scale, paused)
        record('step-clock', ms, scale, paused, compact(dt), compact(dt), int(dt > 0))
    gates = []
    for args in product(range(2), (0, 0.125), range(2), range(2), (0, 64), range(2)):
        calls = tuple(map(int, visit(*args)))
        record('step-visit', *args, *calls)
        if args[0] and args[1] and (args[4] or not args[5]):
            gates.append(row(*args[2:], *calls[1:]))
    document(
        'frame',
        '同一輪先跑誰？從 FrameTask 的毫秒差到 D.v23',
        [
            [
                '## 先處理層，才輪到 Actor 表',
                '',
                '限 [Task v3](room-layers.md) `5955F0` 入口 `11B1218=0`、Logic 表含 Game、走到[逐員更新](step-dispatch.md)的分支。下列抽出一條路，不是無條件直線呼叫；Task 還會更新其他層和處理訊息。',
                *table('呼叫 VA', '所在物件', '指標 +', '數量 +', '呼叫', '這個例子的目的'),
                *rows,
                '',
                '第一行展開後才有第 2 至 4 行。Game.v14 用 Game 自身；P+40 是角色，Game+136 是邏輯球。另兩輪從 Task+100 和 +192 取 Render 與 Interface，畫面 19、25 有另查。`595914` **不是**逐位繪圖球員。',
                'Logic 先更新逐員迴圈中的 C，`A16EEA` 再交 B.v23 [排空球狀態](step-drop.md)，之後 `595A53` 才到全域表。該表的第 23 槽看實際物件。並非以玩家鍵取 P，也不能套用 P 的列舉順序。',
            ],
            [
                '## 為什麼能從這張表找到 D',
                '',
                '1. `59860C → B45EC0 → B38FA0` 可初始化 `11ED6A8` 所指陣列。`B3BF70` 清數量，`B3C150(1)` 增加數量並回傳原來的數量給呼叫者作索引；最初的第 0 項清空。2048 是這次要求的初始容量，不是球員數。',
                '2. `A129B8 → 579380` 的建角成功支經 `579745 → 916EF0`，基底建構一路到 `B391F0` 清 +204。`916F2A` 裝 `10A99E4`，`579772` 存 P+44。',
                '3. `A12E9D → 917350` 先經 `B8F710 → B461E0 → B47CF0 → B395B0`。D+204 為 0 就追加、存回索引，非零重用。後面才寫 D+6868 指向 C。`B8F76C → B39650` 可清陣列該項，不是假設一直在。',
                '4. `B39150` 在正 dt 從 1 起，每次重讀 `11ED6AC`，略過空項；`B391D1` 呼 v23。若仍是上述 D 就解到 `919710`。沒有直接呼叫 `919710` 的 E8 並不等於找不到外層。',
            ],
            [
                '## dt 與取列是兩道門',
                '',
                '`11B6A8C=0` 時前段有 1000/250 毫秒的等候目標，不等於每輪固定 4 ms。`595721` 做毫秒差，零擴充後乘 `float(.001)`，存單精度。Task+240 開時再乘 Task+228，Task+252 開時最後歸零。`59589F`、`595A4D` 都讀同一格。dt=0 仍可交 Game，但 `B39150` 不走訪表。',
                '以下設 dt>0、D 已在表。更新指 `B8FF30`；讀列指能進 [C+1232 消費支](step-render.md)，不表示一定有列。',
                *table('D+7009', 'D+7008', 'F', 'D+1724 非零', '更新', '讀列'),
                *gates,
                '',
                '所以這輪已排的第一筆 2:16 能在同一輪交 D 選名，但正常支**先推舊段再讀列**。若掛上的是新段，從下一次有效更新才算它的[首拍](step-bounce.md)。不同於已掛同段的續播。',
            ],
        ],
        check,
    )
