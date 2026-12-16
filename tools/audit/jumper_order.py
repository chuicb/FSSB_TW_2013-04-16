"""When the successful F=0 load is sufficient to order D before V. Not inferred from the P keys."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_ball import DT
from jumper_notices import timing
from jumper_probe import document
from opening_pairs import SIX
from opening_probe import census, slot
from passing_probe import hx, slots
from pick_view import RENDER_BALL
from steal_notices import sweep
from step_frame import seconds, visit
from step_render import D

TABLES = {
    'jumper-register': 'object ordinal fromVA toVA role',
    'jumper-order': 'Dorder oldEvent prev2 lag gap slot2 slot7 slotV Dshoot Vfirst D7completed target firstV',
    'jumper-matrix': 'track count first bytes matrix yaw match cell offset',
}
# Common constructor suffix and the common registration routine were traced for D in step_frame.
ARMS = {
    'D': (
        (0x6E9FE1, 0xA11CB0, 'Game.v6'),
        (0xA129B8, 0x579380, '建 P'),
        (0x579745, 0x916EF0, '建 D'),
        (0x916F1B, 0x903E20, '基底'),
        (0x903E4B, 0xB8F3F0, '建動態物件'),
        (0xA12E9D, 0x917350, '掛入 D'),
        (0x917384, 0xB8F710, '註冊'),
    ),
    'V': (
        (0x6EA20D, 0x5E3020, 'Render 1'),
        (0x5E327A, 0x5816C0, '場地物件'),
        (0x581D61, 0x913B50, '建 V'),
        (0x913B7B, 0xB8F3F0, '建動態物件'),
        (0x581DCC, 0x913E60, '掛入 V'),
        (0x913EA6, 0xB8F710, '註冊'),
    ),
    '共用': (
        (0xB8F731, 0xB461E0, '初始化'),
        (0xB461F7, 0xB47CF0, '初始化'),
        (0xB47D07, 0xB395B0, '檢查舊格'),
        (0xB395EC, 0xB3C150, '取新格'),
    ),
}


def append(order, gaps):
    """All six and V fresh. gaps are other slots before each of the seven registrations."""
    require(len(order) == len(SIX) and set(order) == set(SIX), 'six D actors')
    next_slot = 1
    slots = {}
    for who, gap in zip((*order, 'V'), gaps, strict=True):
        require(gap >= 0, 'other slots')
        next_slot += gap
        slots[who] = next_slot
        next_slot += 1
    return slots


class Order(NamedTuple):
    first: int
    completed: int
    target: int
    start: int


def first_window(actors, old_event, shoot):
    """At D2's callback. D7 started advancing its replacement on step 1. No missing v23 calls."""
    a, b, v = actors[2], actors[7], actors['V']
    require(len({a, b, v}) == 3 and min(a, b, v, shoot) > 0, 'distinct live actors')
    first = int(v < a)
    return Order(first, shoot - int(a < b), 7 if old_event else 2, shoot + first)


def match(names, name):
    """B3AE20: first exact name key, relative offset within the block pointed to by +252."""
    i = next((i for i, key in enumerate(names) if key == name), None)
    return (None, 'D', 12) if i is None else (i, '[D+252]', 64 * i + 48)


def verify(c):
    slot(c, 'Game', 6, 0xA11CB0)
    slots(c, D, {23: 0x919710, 25: 0x91B7D0})
    slots(c, RENDER_BALL, {23: 0x914780})
    census(c, {0x913B50: (0x581D61,), 0x913E60: (0x581DCC,), 0xB39150: (0x595A53,)})
    for arm in ARMS.values():
        instructions(c, {pc: f'call {fn:#x}' for pc, fn, _ in arm if pc != 0x6E9FE1})
    instructions(
        c,
        {
            0x6E9F73: 'cmp dword ptr [ecx + 0x1284], 0',
            0x6E9F7A: 'jne 0x6e9fe8',
            0x6E9FA1: 'push 1',
            0x6E9FB1: 'mov eax, dword ptr [edx + 0x28]',
            0x6E9FB4: 'call eax',
            0x6E9FDE: 'mov eax, dword ptr [edx + 0x18]',
            0x6E9FE1: 'call eax',
            0x6E9FE3: 'jmp 0x6ea17e',
            0x6EA1A3: 'movzx ecx, byte ptr [eax + 0xf9]',
            0x6EA1AC: 'je 0x6ea1b3',
            0x6EA1AE: 'jmp 0x6eabba',
            0x6EA1D8: 'push 1',
            0x6EA1E8: 'mov eax, dword ptr [edx + 0x1c]',
            0x6EA1EB: 'call eax',
            0x6EA200: 'mov eax, dword ptr [edx + 0x90]',
            0x6EA207: 'mov ecx, dword ptr [ebp - 0x205c]',
            0xA12E9A: 'mov ecx, dword ptr [edx + 0x2c]',
            0x581D52: 'cmp dword ptr [ebp - 0x9c], 0',
            0x581D59: 'je 0x581d6e',
            0x581D66: 'mov dword ptr [ebp - 0x208], eax',
            0x581D78: 'mov edx, dword ptr [ebp - 0x208]',
            0x581D7E: 'mov dword ptr [ebp - 0x98], edx',
            0x581D8E: 'mov ecx, dword ptr [ebp - 0x98]',
            0x581D94: 'mov dword ptr [eax + 0xb0], ecx',
            0x581DC6: 'mov ecx, dword ptr [eax + 0xb0]',
            0x913B8A: 'mov dword ptr [eax], 0x10a975c',
            0x916F2A: 'mov dword ptr [eax], 0x10a99e4',
            0xB8F41B: 'call 0xb46100',
            0xB4610A: 'call 0xb47b30',
            0xB47B5B: 'call 0xb391f0',
            0xB392ED: 'mov dword ptr [ecx + 0xcc], 0',
            0xB395D6: 'cmp dword ptr [ecx + 0xcc], 0',
            0xB395DD: 'jne 0xb39611',
            0xB395E5: 'push 1',
            0xB395E7: 'mov ecx, 0x11ed6a8',
            0xB395F1: 'mov dword ptr [ebp - 8], eax',
            0xB39600: 'mov dword ptr [ecx + eax*4], edx',
            0xB39609: 'mov dword ptr [eax + 0xcc], ecx',
            0xB39614: 'mov eax, dword ptr [edx + 0xcc]',
            0xB39623: 'mov dword ptr [ecx + eax*4], edx',
            0xB3C15C: 'mov ecx, dword ptr [eax + 4]',
            0xB3C15F: 'mov dword ptr [ebp - 4], ecx',
            0xB3C1BB: 'mov eax, dword ptr [edx + 4]',
            0xB3C1BE: 'add eax, dword ptr [ebp + 8]',
            0xB3C1C4: 'mov dword ptr [ecx + 4], eax',
            0xB3C1C7: 'mov eax, dword ptr [ebp - 4]',
        },
    )
    instructions(
        c,
        {
            0x595A53: 'call 0xb39150',
            0xB3917E: 'mov dword ptr [ebp - 4], 1',
            0xB3918A: 'add ecx, 1',
            0xB39190: 'mov edx, dword ptr [0x11ed6ac]',
            0xB3919C: 'cmp eax, dword ptr [ebp - 8]',
            0xB3919F: 'jge 0xb391d5',
            0xB391A4: 'mov edx, dword ptr [0x11ed6a8]',
            0xB391AA: 'cmp dword ptr [edx + ecx*4], 0',
            0xB391AE: 'je 0xb391d3',
            0xB391CE: 'mov eax, dword ptr [edx + 0x5c]',
            0xB391D1: 'call eax',
            0xB391D3: 'jmp 0xb39187',
            0x9198AE: 'call 0xb8ff30',
            0xB8FF6C: 'call 0xb46ae0',
            0xB46D05: 'call 0xb4b730',
            0xB4B743: 'call 0xb40ec0',
            0xB41344: 'mov edx, dword ptr [eax + 0x64]',
            0xB41347: 'call edx',
            0x9198B9: 'mov eax, dword ptr [edx + 0x1ad4]',
            0x91B9B7: 'call 0x925330',
            0x915D4C: 'call 0xb3ae20',
            0xB3AE39: 'mov dword ptr [ebp - 4], 0',
            0xB3AE45: 'add eax, 1',
            0xB3AE51: 'mov edx, dword ptr [ecx + 0x80]',
            0xB3AE66: 'jge 0xb3b04d',
            0xB3AE6F: 'imul ecx, ecx, 0x34',
            0xB3AE78: 'add ecx, dword ptr [edx + 0x7c]',
            0xB3AE8C: 'cmp ecx, dword ptr [eax]',
            0xB3AE96: 'je 0xb3b048',
            0xB3AE9F: 'shl ecx, 6',
            0xB3AEA8: 'add ecx, dword ptr [edx + 0xfc]',
            0xB3AEB4: 'push 0x40',
            0xB3AEC1: 'call 0xfe0cc4',
            0xB3AECF: 'add edx, 0x24',
            0xB3AEE9: 'add eax, 0xc',
            0xB3AF0C: 'add ecx, 0x18',
            0xB3AF17: 'mov eax, dword ptr [ecx + 4]',
            0xB3AF2C: 'fmul dword ptr [ebp - 0x38]',
            0xB3AF38: 'fmul dword ptr [ebp - 0x34]',
            0xB3AF44: 'fmul dword ptr [ebp - 0x30]',
            0xB3AF92: 'call 0xb1a320',
            0xB3AFA6: 'call 0xb1a31a',
            0xB3B046: 'jmp 0xb3b06c',
            0xB3B048: 'jmp 0xb3ae42',
            0xB3B053: 'add eax, 0xc',
            0xB3B05B: 'mov dword ptr [ecx], edx',
            0xB3B060: 'mov dword ptr [ecx + 4], edx',
            0xB3B066: 'mov dword ptr [ecx + 8], eax',
        },
    )
    witnesses(
        c,
        {
            450396: 'if ( *(_DWORD *)(v51 + 4740) != 0 )',
            450425: 'v89 = (*(int (__thiscall **)(int, int))(*(_DWORD *)v26 + 40))(v26, 1);',
            450426: 'DWORD *, _DWORD **))(*(_DWORD *)v89 + 24))(v89, v34[36], v34);',
            450431: 'if ( *((_BYTE *)v34 + 249) == 0 )',
            450435: 'sub_5E3020((int)v34[36], (int)v34);',
            694964: 'DGrpActor::possible_ctor_or_dtor_10(this);',
            694965: "*(_DWORD *)this = &CRenderBall::`vftable';",
            695138: 'GDynamicActor::sub_B8F710((int)v49);',
            953115: 'for ( i = 1; i < dword_11ED6AC; ++i )',
            953117: 'if ( *(_DWORD *)(dword_11ED6A8 + 4 * i) != 0 )',
            953118: '(_DWORD, _DWORD))(**(_DWORD **)(dword_11ED6A8 + 4 * i) + 92))(',
            953241: 'if ( *(this + 51) != 0 )',
            953247: 'v3 = sub_B3C150((int)&dword_11ED6A8, 1);',
            953248: '*(_DWORD *)(dword_11ED6A8 + 4 * v3) = this;',
            953249: '*(this + 51) = v3;',
            954667: 'v4 = *(_DWORD *)(this + 4);',
            954673: '*(_DWORD *)(this + 4) += a2;',
            954060: 'for ( i = 0; i < *(_DWORD *)(this + 128); ++i )',
            954062: 'if ( a3 == *(_DWORD *)(*(_DWORD *)(this + 124) + 52 * i) )',
            954064: 'nst void *)(*(_DWORD *)(this + 252) + (i << 6)), sizeof(v16));',
            954072: 'v8 = v17 * v16[12];',
            954073: 'v9 = v18 * v16[13];',
            954074: 'v10 = v19 * v16[14];',
            954080: 'D3DXMatrixRotationY(v15, LODWORD(v24));',
            954081: 'D3DXVec4Transform(&v20, &v20, v15);',
            954091: '*a2 = *(float *)(this + 12);',
            954092: 'a2[1] = *(float *)(this + 16);',
            954093: 'a2[2] = *(float *)(this + 20);',
        },
    )


def report(c, play, steal_clips, record, check):
    verify(c)
    for obj, arm in ARMS.items():
        for i, (pc, fn, role) in enumerate(arm, 1):
            record('jumper-register', obj, i, hx(pc), hx(fn), role)
    rows = table('掛入順序', '舊通知', 'D2 過渡', 'D2 出手步', 'D7 已跑幾步', '取誰的點', 'V 首次')
    ticks = sweep(steal_clips[21, 5, 'M'])[1]
    require(seconds(125) == DT and all(visit(True, DT, False, False, 0, False)), 'one active step')
    for order, old, p, lag, gap in product((SIX, SIX[::-1]), range(2), range(2), range(2), (0, 3)):
        gaps = (gap,) * 7
        actor = append(order, gaps)
        d = timing(play['M'], p, DT).shoot + lag
        q = first_window(actor, old, d)
        require(not q.first and q.completed < len(ticks), 'both D registered earlier, 21:5 in progress')
        record('jumper-order', csv(order), old, p, lag, gap, actor[2], actor[7], actor['V'], d, *q)
        if not lag and not gap:
            rows.append(row(csv(order), old, p, d, q.completed, q.target, q.start))
    # Deliberately use small synthetic name arrays: SAP track number is not necessarily a D matrix index.
    for labels in ((), ('ORIGIN',), ('BALL',), ('ORIGIN', 'BALL'), ('BALL', 'BALL')):
        i, base, off = match(labels, 'BALL')
        record('jumper-matrix', csv(labels) or '空', len(labels), i, 64, 252, 28, int(i is not None), base, off)
    document(
        'order',
        '先輪到 2、7 還是畫面球？',
        [
            [
                '## 限一條成功載入路徑',
                '',
                '不能拿 [Game 逐員次序](step-frame.md) 當全域 Actor 表的次序。但有更強的條件。假設 F=0、[Loading 第一次工作](room-complete.md) 中途 +249 為零、六個 D 與 V 都是這次新建、成功加入同一張已初始化的表，之後都沒被撤下、替換或重新排表。`jumper-register` 的序只在各臂內排列。',
                '',
                '1. `6E9FE1` 呼 Game.v6，此時逐列 [建 P](opening-roster.md)，成功支 `A12E9D → 917350 → B8F710` 掛入 D。**Game.v6 回來之後**才 `6EA20D → 5E3020` 到 `5816C0` 的 [V](opening-render.md)。`913B7B` 到同一基底，`913B8A` 裝 V 虛表。`913EA6` 也呼 `B8F710`。',
                '2. 各自從建構時 +204=0 到 `B395B0`。`B395EC → B3C150(1)` 取計數舊值作格號，計數加 1；`B39600 / 09` 存指標和格號。別的物件穿插也不改這些新格的前後。+204 原非零是**重用舊格**，不套此證。',
                '3. 正 dt，`595A53 → B39150` 從第 1 格向上呼 v23。若都走普通路，**每一個 D 都先於 V**，所以 [Vfirst](jumper-view.md) 在這裡取 0。不是所有 F、所有場次都必然如此。',
            ],
            [
                '## 2 在哪個時點取 7 的點？',
                '',
                '同一輪先跑 C 和 B，D2、D7 於第 0 步各讀自己的新 J，下一步才開始推。沿用[舊 StealIn](steal-example.md)的兩種情形。表只換 **D 的掛入順序**和過渡，不改 C2 先按的前提。`jumper-order` 還給 D2 晚讀一輪、以及每個物件前各夾三格的例子。',
                *rows,
                '',
                '* `9198AE → B8FF30 → B46AE0 → B4B730 → B40EC0` 的 `B41347` 仍在 D2.v23 內。若 D7 在後，D2 第 5 步進 `915D4C`，D7 的 `21:5` 只跑完第 4 步。D7 在前則已跑完第 5 步。**已推進幾次不等於取到第幾鍵**。',
                '* `B3AE20` 按 D+128 筆數，取 [D+124] 後每 52 B 的首值，首個同名鍵 i 就讀 [D+252]+64i 的矩陣。用 +48/52/56 乘縮放、轉 Y、加當下 D+12 三值。找不到時直接回後者，不是空向量。`jumper-matrix` 用合成名稱次序，只列 X 起點。不能從 [SAP 的 BALL 軌](jumper-origin.md)反推 i，或用靜態第 15 鍵替代這次讀數。',
            ],
        ],
        check,
    )
