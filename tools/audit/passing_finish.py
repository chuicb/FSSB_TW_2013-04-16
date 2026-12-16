"""Read the common AnimEnd arm separately from the event times and the following C+1260 dispatch."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import census, string
from opening_toss import PRIORITY, TABLE
from passing_inputs import extras
from passing_probe import document, hx, indexed, ins, slots

TABLES = {
    'passing-end': 'state slotVA entry callVA fn returnTo dispatchVA',
    'passing-finish': 'state sub C1444 C1428 flag6AA8 v83 clearPending preCopy nextState nextNo name vslot argument99',
    'passing-move': 'state C1444 K L128 fromState startNo nextState nextNo setVA v99',
}
END = {7: (0x52F5F4, 0x51AFC0), 9: (0x52F5E4, 0x5164C0), 24: (0x52F654, 0x5201E0)}


class Next(NamedTuple):
    reset: bool
    before: bool
    state: int
    no: int
    slot: int
    mode: int | None


def select(allowed, held):
    """4D44F0: no random fallback, not 510240's caller."""
    return next((i for i in PRIORITY if i in held), None) if allowed else None


def finish(state, sub, role, moving, run_no):
    """Arguments prepared by the three state handlers, before entering v108/v99."""
    require(state in END, 'AnimEnd state')
    owner = state == 7 and sub != 4 and role == 1
    clear = state == 9 and 186 <= sub <= 193
    if moving:
        return Next(clear, state != 24, 2, run_no if owner else 25, 108, None)
    return Next(clear, True, 1, 1 if owner else 19, 99, int(state != 24))


def move(state, role, k, stage, no):
    """Outer overrides and the next 52CF00 in 4DB330 for the selected inputs only."""
    require(state in END, 'moving branch')
    if k == 1:
        if role == 1 and stage == 5:
            return 1, 6, 0x4DB3D1, 1
        if role != 1 and stage == 2:
            return 1, 19, 0x4DB414, 1
    return 2, no, 0x4DB9DC, 0


def verify(c):
    census(c, {**{fn: (pc,) for pc, fn in END.values()}, 0x52D7C0: (0x52F76F,)})
    for vt, _, turn, direction, _ in TABLE:
        slots(c, vt, {11: 0xB40680, 25: 0x52EF50, 79: turn, 83: direction, 99: 0x49B900, 108: 0x4DB330})
    instructions(
        c,
        {
            0x52EF9B: 'cmp eax, dword ptr [0x11ed7b0]',
            0x52EFA9: 'je 0x5346bf',
            0x52EFAF: 'mov eax, dword ptr [ebp + 0x10]',
            0x52EFB4: 'mov dword ptr [ebp - 0x10], ecx',
            0x52EFBB: 'mov edx, dword ptr [ebp + 0xc]',
            0x52EFC0: 'mov dword ptr [ebp - 0x14], eax',
            0x52F3CC: 'mov eax, dword ptr [ebp - 0x14]',
            0x52F3D1: 'cmp eax, dword ptr [edx]',
            0x52F3D3: 'sete cl',
            0x52F3DB: 'je 0x52f425',
            0x52F408: 'mov edx, dword ptr [ebp - 0x10]',
            0x52F40D: 'cmp edx, dword ptr [ecx]',
            0x52F40F: 'setne al',
            0x52F417: 'je 0x52f425',
            0x52F46F: 'je 0x52f779',
            0x52F47B: 'cmp dword ptr [eax + 0x5dc], 0x1d',
            0x52F48A: 'mov byte ptr [ecx + 0x760], 1',
            0x52F4E0: 'mov eax, dword ptr [edx + 0x600]',
            0x52F4F7: 'mov eax, dword ptr [edx + 0x2c]',
            0x52F4FA: 'call eax',
            0x52F506: 'mov byte ptr [ecx + 0x770], 0',
            0x52F513: 'mov eax, dword ptr [edx + 0x5dc]',
            0x52F525: 'sub ecx, 1',
            0x52F52E: 'cmp dword ptr [ebp - 0x6578], 0x36',
            0x52F535: 'ja 0x52f769',
            0x52F541: 'movzx eax, byte ptr [edx + 0x534774]',
            0x52F548: 'jmp dword ptr [eax*4 + 0x5346f4]',
            0x52F5E9: 'jmp 0x52f769',
            0x52F5F9: 'jmp 0x52f769',
            0x52F659: 'jmp 0x52f769',
            0x52F76F: 'call 0x52d7c0',
            0x52CF4A: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x52CF50: 'mov dword ptr [eax + 0x5d8], edx',
            0x52CF5C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x52CF62: 'mov byte ptr [eax + 0x5e4], dl',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
            0x5164CC: 'mov byte ptr [eax + 0x778], 1',
            0x5164D6: 'mov byte ptr [ecx + 0x6cc], 0',
            0x5164E7: 'cmp eax, 0xba',
            0x5164F8: 'cmp edx, 0xbb',
            0x51650A: 'cmp ecx, 0xbc',
            0x51651C: 'cmp eax, 0xbd',
            0x51652D: 'cmp edx, 0xbe',
            0x51653F: 'cmp ecx, 0xbf',
            0x516551: 'cmp eax, 0xc0',
            0x516562: 'cmp edx, 0xc1',
            0x516568: 'jne 0x516581',
            0x51656D: 'mov dword ptr [eax + 0x5ec], 0',
            0x51657A: 'mov byte ptr [ecx + 0x5f0], 0',
            0x516594: 'mov eax, dword ptr [edx + 0x14c]',
            0x5165B7: 'mov edx, dword ptr [eax + 0x13c]',
            0x5165BF: 'push 0x19',
            0x5165C6: 'call 0x52cf00',
            0x516600: 'mov edx, dword ptr [eax + 0x1b0]',
            0x51660A: 'push 0x13',
            0x516611: 'call 0x52cf00',
            0x516616: 'push 1',
            0x516620: 'mov eax, dword ptr [edx + 0x18c]',
            0x51AFCC: 'mov byte ptr [eax + 0x6cc], 0',
            0x51AFD6: 'mov byte ptr [ecx + 0x68d], 0',
            0x51AFE2: 'fstp dword ptr [edx + 0x750]',
            0x51AFEB: 'mov dword ptr [eax + 0x644], 0',
            0x51AFF5: 'cmp dword ptr [0x11b6a78], 0',
            0x51B001: 'cmp dword ptr [ecx + 0x6f8], 0xe',
            0x51B00D: 'mov dword ptr [edx + 0x6f8], 0',
            0x51B017: 'push 0',
            0x51B022: 'call 0x4814e0',
            0x51B031: 'cmp edx, 3',
            0x51B04D: 'mov eax, dword ptr [edx + 0x14c]',
            0x51B07F: 'cmp dword ptr [eax + 0x5a4], 1',
            0x51B08D: 'call 0x541dc0',
            0x51B09B: 'call 0x52cf00',
            0x51B0E1: 'mov edx, dword ptr [eax + 0x1b0]',
            0x51B0F2: 'call 0x52cf00',
            0x51B12C: 'mov edx, dword ptr [eax + 0x1b0]',
            0x51B139: 'cmp dword ptr [eax + 0x5a4], 1',
            0x51B149: 'call 0x52cf00',
            0x51B158: 'mov eax, dword ptr [edx + 0x18c]',
            0x51B169: 'call 0x52cf00',
            0x51B178: 'mov eax, dword ptr [edx + 0x18c]',
            0x51B18F: 'cmp edx, 4',
            0x51B1AB: 'mov eax, dword ptr [edx + 0x14c]',
            0x51B1DD: 'call 0x52cf00',
            0x51B217: 'mov edx, dword ptr [eax + 0x1b0]',
            0x51B228: 'call 0x52cf00',
            0x51B237: 'mov eax, dword ptr [edx + 0x18c]',
            0x51B257: 'mov edx, dword ptr [eax + 0x14c]',
            0x51B289: 'cmp dword ptr [ecx + 0x5a4], 1',
            0x51B297: 'call 0x541dc0',
            0x51B2A5: 'call 0x52cf00',
            0x51B2AF: 'call 0x541dc0',
            0x51B2EB: 'mov eax, dword ptr [edx + 0x1b0]',
            0x51B2FC: 'call 0x52cf00',
            0x51B336: 'mov eax, dword ptr [edx + 0x1b0]',
            0x51B343: 'cmp dword ptr [ecx + 0x5a4], 1',
            0x51B353: 'call 0x52cf00',
            0x51B362: 'mov edx, dword ptr [eax + 0x18c]',
            0x51B373: 'call 0x52cf00',
            0x51B382: 'mov eax, dword ptr [edx + 0x18c]',
            0x541DDD: 'mov al, byte ptr [ecx + 0x81f]',
            0x5201EC: 'mov byte ptr [eax + 0x778], 1',
            0x520206: 'mov edx, dword ptr [eax + 0x14c]',
            0x520229: 'mov eax, dword ptr [edx + 0x13c]',
            0x520231: 'push 0x19',
            0x520266: 'mov eax, dword ptr [edx + 0x1b0]',
            0x520270: 'push 0x13',
            0x520277: 'call 0x52cf00',
            0x52027C: 'push 0',
            0x520286: 'mov eax, dword ptr [edx + 0x18c]',
            0x4D4524: 'call 0x581170',
            0x4D452E: 'jne 0x4d4537',
            0x4D4530: 'xor al, al',
            0x4D455D: 'mov eax, dword ptr [edx + 0x18]',
            0x4D4560: 'call eax',
            0x4D4569: 'mov dword ptr [ecx], 7',
            0x4D466F: 'mov dword ptr [eax], 6',
            0x4D467C: 'mov dword ptr [ecx], 0',
            0x4D4682: 'xor al, al',
            0x4DB396: 'cmp dword ptr [ebp - 0xf0], 1',
            0x4DB3A9: 'cmp dword ptr [eax + 0x5a4], 1',
            0x4DB3BE: 'cmp dword ptr [edx + 0x80], 5',
            0x4DB3C7: 'push 6',
            0x4DB3D1: 'call 0x52cf00',
            0x4DB3D6: 'push 1',
            0x4DB401: 'cmp dword ptr [edx + 0x80], 2',
            0x4DB40A: 'push 0x13',
            0x4DB414: 'call 0x52cf00',
            0x4DB419: 'push 1',
            0x4DB5EF: 'cmp dword ptr [edx + 0x5dc], 9',
            0x4DB615: 'cmp dword ptr [ecx + 0x5dc], 7',
            0x4DB728: 'add ecx, 0x5b0',
            0x4DB72E: 'call 0x549600',
            0x4DB9DC: 'call 0x52cf00',
            0x4DB9F1: 'mov eax, dword ptr [edx + 0x18c]',
        },
    )
    require(
        [string(c, v) for v in (0x52F391, 0x52F3DD, 0x52F491)]
        == ['AnimEnd', 'B_STAND_HOLD_1', 'B_STAND_HOLD_1'],
        'AnimEnd conditions',
    )
    require(
        tuple(int(s, 0) for _, op, s in c.asm(0x4D44F0) if op == 'push' and s[0].isdigit()) == PRIORITY,
        'v83 order',
    )
    witnesses(
        c,
        {
            239695: 'AnimEnd',
            239701: 'if ( v350 != *v150 )',
            239709: '1888',
            239732: '+ 44',
            239753: '51AFC0',
            239756: '5164C0',
            239785: '5201E0',
            239845: '52D7C0',
            228573: '379',
            228574: '1520',
            228580: '2, 25',
            228594: 'this, 1',
            230708: '1740',
            230714: '4814E0',
            230723: '541DC0',
            230765: '2, 25',
            230788: '1444',
            230791: '2, v4',
            230819: '1444',
            232773: '+ 432',
            232786: 'this, 0',
            201075: '581170',
            201115: '= 6',
            248277: '2079',
            204052: '== 5',
            204059: '== 2',
            204113: '1456',
            204157: 'a7, a8',
            204158: 'this, 0',
        },
    )


def report(c, motions, record, check):
    verify(c)
    for state, (pc, target) in END.items():
        entry = indexed(c, 0x5346F4, state - 1, 0x534774)
        require(ins(c, pc, -1)[0] == entry and ins(c, pc, 1)[1:] == ('jmp', '0x52f769'), 'end arm')
        record(
            'passing-end', state, hx(0x534774 + state - 1), hx(entry), hx(pc), hx(target), '52F769', '52F76F'
        )
    rows = []
    for state, subs in ((9, (51, 186, 193, 194)), (7, (1, 3, 4, 10, 26)), (24, (7, 8))):
        for sub, role, position, flag, moving in product(subs, (1, 2), (0, 2, 4, 5), (0, 1), (0, 1)):
            n = finish(state, sub, role, moving, extras(position, flag)[3])
            (motion,) = motions[n.state, n.no]
            record(
                'passing-finish',
                state,
                sub,
                role,
                position,
                flag,
                moving,
                int(n.reset),
                int(n.before),
                n.state,
                n.no,
                motion.name,
                n.slot,
                n.mode,
            )
            if (
                (state, sub, role) in ((9, 51, 2), (7, 1, 1), (7, 4, 1), (7, 10, 1), (7, 10, 2), (24, 8, 2))
                and flag
                and position == 4
            ):
                rows.append(
                    row(
                        f'{state}:{sub}',
                        role,
                        moving,
                        '有' if n.before else '無',
                        f'{n.state}:{n.no}',
                        motion.name,
                        'v108' if moving else f'v99({n.mode})',
                    )
                )
    for state, role, k, stage in product(END, (1, 2), (0, 1, 2), (1, 2, 5)):
        n = finish(state, {7: 10, 9: 51, 24: 8}[state], role, True, 16)
        group, number, store, mode = move(state, role, k, stage, n.no)
        record(
            'passing-move',
            state,
            role,
            k,
            stage,
            2 if n.before else state,
            n.no,
            group,
            number,
            hx(store),
            mode,
        )
    document(
        'finish',
        'AnimEnd：傳者、接者與第 24 組各自怎麼接回移動',
        [
            [
                '## 先交一個站姿，再按當前狀態查表',
                '',
                '限 [v25](court-events.md) `52EF50` 已收到相符通知。L239695–239706 的一般支是通知鍵等於 `AnimEnd` **並且**另一個鍵不是 `B_STAND_HOLD_1`。這個條件與 [SAP 查時間](timelines.md)對同名鍵的特判是兩件事。',
                '',
                '在下列狀態，這裡置 C+1888，`52F4FA` 先把上述站姿名與 C+1536 交 v11，再清 +1904。`52F513` 讀 **C+1500**：9 到 `5164C0`、7 到 `51AFC0`、24 到 `5201E0`。三處返回後皆到 `52F76F → 52D7C0`，另查 [C+1260](passing-records.md)。',
            ],
            [
                '## 有沒有方向，下一步用哪一組',
                '',
                '在 `1082624`，v83 是 `4D44F0`。必須 `581170` 過，才按 7、8、9、10、3、4、5、6 依序測輸入物件 v6，取第一個命中；全無時寫 0 並回假，這裡沒有跳球的餘數備選。另兩張表的 v83 不同。表中 v83 為結果，C+1428=4、`11B6AA8` 開，且先前已按 [541C10](passing-inputs.md) 填 +2079=16。',
                *table('當前', '+1444', 'v83', '先 52CF00', '交付組:號', '以此組號選名', '呼叫'),
                *rows,
                '',
                '* `52CF00` 備份 +1500、+1509 至 +1496、+1508，再寫新組、號。v83 真還要 v79 取向。9 和 24 都置 +1912；9 另清 +1740，186…193 還清 +1516/+1520。',
                '* 7 清 +1740、+1677、+1872、+1604，`11B6A78` 開且 +1784=14 才清 +1784。號 3 和一般支分開寫但本表規則相同；號 **4** 即使 +1444=1 也不用持球支。移動的持球支兩次呼 `541DC0(3)` 讀 +2079。',
                '* v108 `4DB330` 不保證保留表中組號。K=1：+1444=1 且 L+128=5 改 1:6，+1444≠1 且 L+128=2 改 1:19，均轉 v99(1)。否則在本表例中，9 和 7 已先寫組 2，24 沒先寫也不在 `4DB5EF` 起的排隊清單，都能到 `4DB9DC` 再設一次並呼 v99(0)。未把接下來的通知或播完與否算在內。',
            ],
            [
                '沿[六人例](passing-example.md)，若 7:10 的 [PassIn](passing-events.md) 已令角色 +1444=1 且保持到此處，無方向可交 1:1。有方向、上述位置條件成立則交 2:16。若只見待播 7:10，不能提前斷定上述任一結果。即使組號確定，還要看 [v78 是否在這次選名](passing-playback.md)。',
            ],
        ],
        check,
    )
