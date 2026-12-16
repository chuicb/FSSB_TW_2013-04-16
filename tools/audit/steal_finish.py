"""Which motion is handed off on AnimEnd? A stale C+1752 and a repaired owner are separate questions."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import census, string
from passing_inputs import extras
from passing_probe import CHAR, hx, indexed, slots
from pick_events import end
from steal_apply import action
from steal_probe import document
from step_apply import apply, repair

TABLES = {
    'steal-finish': 'group value v83 fn newGroup newNo callVA v99 clear1752 clear1424 clear1868',
    'steal-resume': 'group value moving K phase role requestGroup requestNo path nextGroup nextNo ifOwnerRepair',
    'steal-end': 'type atom hold group count Q80 set1888 tryHold clear1904 finishVA queueVA take21 advanceVA',
}


class End(NamedTuple):
    group: int
    no: int
    call: int
    v99: int | None = None


def finish(group, value, moving, run_no=16):
    require(group in (21, 22), 'steal pair')
    if group == 22:
        return End(2, 25, 0x51FA3D) if moving else End(1, 19, 0x51FA53, 0x51FA68)
    if value == 1:
        return End(2, run_no, 0x51F67D) if moving else End(1, 1, 0x51F6EF, 0x51F704)
    return End(2, 25, 0x51F6D8) if moving else End(1, 19, 0x51F70F, 0x51F724)


def resume(request, group, no, role, k, phase):
    if request.group == 1:
        return '直寫', 1, request.no
    path, _, g, n = apply(group, no, role, k, phase, request.group, request.no)
    require(g is not None, 'immediate request')
    return path, g, n


def tail(kind, atom, hold, group, count, head):
    a, b, d, _, queue = end(kind, atom, hold, group)
    branch = {21: 0x52F604, 22: 0x52F614}.get(group) if queue else None
    pop = queue and count
    return (
        a,
        b,
        d,
        branch,
        0x52F76F if queue else None,
        0x52E775 if pop and head == 21 else None,
        0x52EE45 if pop else None,
    )


def verify(c):
    slots(c, CHAR, {11: 0xB40680, 25: 0x52EF50, 79: 0x4D8360, 83: 0x4D44F0, 99: 0x49B900, 108: 0x4DB330})
    census(c, {0x51F5E0: (0x52F604,), 0x51F9B0: (0x52F614,), 0x52D7C0: (0x52F76F,)})
    require(
        string(c, 0x52F391) == 'AnimEnd' and string(c, 0x52F3DD) == string(c, 0x52F491) == 'B_STAND_HOLD_1',
        'end names',
    )
    require([indexed(c, 0x5346F4, g - 1, 0x534774) for g in (21, 22)] == [0x52F5FE, 0x52F60E], 'end map')
    require(indexed(c, 0x52EE60, 20, 0x52EED4) == 0x52E6E2, 'next item')
    instructions(
        c,
        {
            0x52F391: 'push 0x107f5d4',
            0x52F3D1: 'cmp eax, dword ptr [edx]',
            0x52F3DB: 'je 0x52f425',
            0x52F3DD: 'push 0x1078e3c',
            0x52F40D: 'cmp edx, dword ptr [ecx]',
            0x52F40F: 'setne al',
            0x52F417: 'je 0x52f425',
            0x52F46F: 'je 0x52f779',
            0x52F47B: 'cmp dword ptr [eax + 0x5dc], 0x1d',
            0x52F48A: 'mov byte ptr [ecx + 0x760], 1',
            0x52F491: 'push 0x1078e3c',
            0x52F4CC: 'fld1',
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
            0x52F604: 'call 0x51f5e0',
            0x52F609: 'jmp 0x52f769',
            0x52F614: 'call 0x51f9b0',
            0x52F619: 'jmp 0x52f769',
            0x52F76F: 'call 0x52d7c0',
            0x51F5FC: 'mov eax, dword ptr [edx + 0x14c]',
            0x51F602: 'call eax',
            0x51F609: 'je 0x51f6dc',
            0x51F612: 'cmp dword ptr [edx + 0x6d8], 1',
            0x51F619: 'jne 0x51f681',
            0x51F62F: 'mov eax, dword ptr [edx + 0x13c]',
            0x51F635: 'call eax',
            0x51F637: 'push 3',
            0x51F63C: 'call 0x541dc0',
            0x51F641: 'movzx ecx, al',
            0x51F644: 'push ecx',
            0x51F645: 'push 2',
            0x51F677: 'mov eax, dword ptr [edx + 0x1b0]',
            0x51F67D: 'call eax',
            0x51F67F: 'jmp 0x51f6da',
            0x51F695: 'mov eax, dword ptr [edx + 0x13c]',
            0x51F69B: 'call eax',
            0x51F69D: 'push 0x19',
            0x51F69F: 'push 2',
            0x51F6D2: 'mov eax, dword ptr [edx + 0x1b0]',
            0x51F6D8: 'call eax',
            0x51F6DA: 'jmp 0x51f726',
            0x51F6DF: 'cmp dword ptr [ecx + 0x6d8], 1',
            0x51F6E6: 'jne 0x51f708',
            0x51F6E8: 'push 1',
            0x51F6EA: 'push 1',
            0x51F6EF: 'call 0x52cf00',
            0x51F6F4: 'push 1',
            0x51F6FE: 'mov edx, dword ptr [eax + 0x18c]',
            0x51F704: 'call edx',
            0x51F706: 'jmp 0x51f726',
            0x51F708: 'push 0x13',
            0x51F70A: 'push 1',
            0x51F70F: 'call 0x52cf00',
            0x51F714: 'push 1',
            0x51F71E: 'mov eax, dword ptr [edx + 0x18c]',
            0x51F724: 'call eax',
            0x51F729: 'mov dword ptr [ecx + 0x6d8], 0',
            0x51F736: 'mov dword ptr [edx + 0x590], 0',
            0x541DC7: 'cmp dword ptr [ebp + 8], 2',
            0x541DCB: 'jne 0x541dda',
            0x541DDD: 'mov al, byte ptr [ecx + 0x81f]',
            0x52CF4A: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x52CF50: 'mov dword ptr [eax + 0x5d8], edx',
            0x52CF5C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x52CF62: 'mov byte ptr [eax + 0x5e4], dl',
            0x52CF6B: 'mov ecx, dword ptr [ebp + 8]',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF77: 'mov al, byte ptr [ebp + 0xc]',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
            0x51F9CC: 'mov eax, dword ptr [edx + 0x14c]',
            0x51F9D2: 'call eax',
            0x51F9D9: 'je 0x51fa41',
            0x51F9DE: 'fldz',
            0x51F9E0: 'fstp dword ptr [edx + 0x74c]',
            0x51F9FA: 'mov eax, dword ptr [edx + 0x13c]',
            0x51FA00: 'call eax',
            0x51FA02: 'push 0x19',
            0x51FA04: 'push 2',
            0x51FA37: 'mov eax, dword ptr [edx + 0x1b0]',
            0x51FA3D: 'call eax',
            0x51FA3F: 'jmp 0x51fa6a',
            0x51FA44: 'fldz',
            0x51FA46: 'fstp dword ptr [ecx + 0x74c]',
            0x51FA4C: 'push 0x13',
            0x51FA4E: 'push 1',
            0x51FA53: 'call 0x52cf00',
            0x51FA58: 'push 1',
            0x51FA62: 'mov edx, dword ptr [eax + 0x18c]',
            0x51FA68: 'call edx',
        },
    )
    instructions(
        c,
        {
            0x52D7F6: 'cmp dword ptr [eax + 0x4fc], 0',
            0x52D7FD: 'sete cl',
            0x52D805: 'je 0x52d80c',
            0x52D807: 'jmp 0x52ee51',
            0x52D816: 'add ecx, 0x4ec',
            0x52D81C: 'call 0x5494f0',
            0x52D84D: 'call 0x54b890',
            0x52D852: 'mov ecx, dword ptr [eax + 0x50]',
            0x52D861: 'sub edx, 1',
            0x52D86A: 'cmp dword ptr [ebp - 0x41c], 0x32',
            0x52D871: 'ja 0x52ee39',
            0x52D87D: 'movzx ecx, byte ptr [eax + 0x52eed4]',
            0x52D884: 'jmp dword ptr [ecx*4 + 0x52ee60]',
            0x52E775: 'call 0x51e890',
            0x52E77A: 'jmp 0x52ee39',
            0x52EE3F: 'add ecx, 0x4ec',
            0x52EE45: 'call 0x549550',
            0x54955F: 'cmp dword ptr [eax + 0x10], 0',
            0x54956B: 'jne 0x5495fa',
            0x5495A3: 'call 0x54ba20',
            0x5495D8: 'mov ecx, dword ptr [eax + 0x10]',
            0x5495DB: 'sub ecx, 1',
            0x5495E7: 'mov dword ptr [edx + 0x10], eax',
        },
    )
    witnesses(
        c,
        {
            232427: 'all **)(int, int *))(*(_DWORD *)this + 332))(this, &v8) != 0 )',
            232429: 'if ( *(_DWORD *)(this + 1752) == 1 )',
            232432: 'v1 = sub_541DC0((_BYTE *)this, 3);',
            232441: 'v1);',
            232454: '25);',
            232459: 'if ( *(_DWORD *)(this + 1752) == 1 )',
            232460: 'sub_52CF00(this, 1, 1);',
            232462: 'sub_52CF00(this, 1, 19);',
            232465: '*(_DWORD *)(this + 1752) = 0;',
            232466: '*(_DWORD *)(this + 1424) = 0;',
            232543: '**)(float *, int *))(*(_DWORD *)this + 332))(this, &v5) != 0 )',
            232545: '*(this + 467) = 0.0;',
            232555: '25);',
            232559: '*(this + 467) = 0.0;',
            232560: 'sub_52CF00((int)this, 1, 19);',
            238275: '*(_BYTE *)(this + 1508) = *(_BYTE *)(this + 1509);',
            238277: '*(_BYTE *)(this + 1509) = a3;',
            238805: 'if ( *((_DWORD *)a1 + 319) != 0 )',
            238807: 'sub_5494F0((_DWORD *)a1 + 315, v159);',
            238810: 'switch ( *(_DWORD *)(sub_54B890(v159) + 80) )',
            239328: 'sub_549550((_DWORD *)a1 + 315);',
            239695: 'v151 = sub_B323E0(&v232, "AnimEnd");',
            239700: 'v150 = sub_B323E0(&v231, "B_STAND_HOLD_1");',
            239701: 'if ( v350 != *v150 )',
            239708: 'if ( *(_DWORD *)(a1 + 1500) != 29 )',
            239709: '*(_BYTE *)(a1 + 1888) = 1;',
            239776: 'sub_51F5E0(a1);',
            239779: 'sub_51F9B0((float *)a1);',
            239845: 'sub_52D7C0((unsigned __int8 *)a1, a2);',
            248277: 'return *(this + 2079);',
            252188: 'if ( *(this + 4) != 0 )',
            252195: 'result = (_DWORD *)(*(this + 4) - 1);',
            252196: '*(this + 4) = result;',
        },
    )


def report(c, record, check):
    verify(c)
    rows = table('片尾組', '+1752', 'v83', '交組號', '寫或呼', 'v99(1)', '清欄')
    fields = extras(1, True)
    for g, v, m in product((21, 22), range(8), range(2)):
        e = finish(g, v, m)
        record(
            'steal-finish',
            g,
            v,
            m,
            '51F5E0' if g == 21 else '51F9B0',
            e.group,
            e.no,
            hx(e.call),
            hx(e.v99),
            int(g == 21),
            int(g == 21),
            int(g == 22),
        )
        if g == 21 and v in (0, 1, 3) or g == 22 and not v:
            rows.append(
                row(
                    g,
                    v if g == 21 else '不限',
                    m,
                    f'{e.group}:{e.no}',
                    hx(e.call),
                    hx(e.v99) or '—',
                    '1752、1424' if g == 21 else '1868',
                )
            )
        for k, p, role in product((1, 2), (1, 2, 5), (1, 2, 3)):
            path, ng, nn = resume(e, g, 3 if g == 21 else 2, role, k, p)
            record(
                'steal-resume',
                g,
                v,
                m,
                k,
                p,
                role,
                e.group,
                e.no,
                path,
                ng,
                nn,
                repair(ng, nn, fields) if role == 1 else None,
            )
    for kind, atom, hold, g, cnt, head in product(
        range(2), ('AnimEnd', 'StealIn'), range(2), (21, 22), (0, 1, 2), (1, 21)
    ):
        a, b, d, *pcs = tail(kind, atom, hold, g, cnt, head)
        record('steal-end', kind, atom, hold, g, cnt, head, a, b, d, *map(hx, pcs))
    require(finish(21, 0, False).no == 19 and action(3, 0).no == 3, 'independent of delayed award')
    document(
        'finish',
        '片尾有球就一定選持球站姿嗎？',
        [
            [
                '## `52F604` 和 `52F614`',
                '',
                '沿 [C.v25](pick-events.md) 一般片尾：類別符、`AnimEnd` 且原名非 `B_STAND_HOLD_1`。組不是 29 才置 +1888，試播 `B_STAND_HOLD_1`、清 +1904，按**當下組**查表。21 進 `51F5E0`，22 進 `51F9B0`。v83 回有方向則另問 v79。表給 `541DC0(3)` 讀 C+2079=16。',
                *rows,
                '',
                '1. 有方向交 v108，套用仍看 [K、角色、階段](step-apply.md)；無方向兩組都 `52CF00` 直寫再 v99(1)。前者不先用 `52CF00`。21 到共同尾才清兩格；22 在方向分支內各先清 +1868。',
                '2. **21 看 +1752 是否等於 1**。例如 21:3 值 0 在 [StealIn](steal-event.md) 仍可能拿球；若片尾仍是 21 且 +1752 未變，無方向仍選 **1:19**。這是一次寫入，不排除下一站按角色改號。`steal-resume` 用 21:3、22:2 試 v108，末欄僅在後來以角色 1 走到站／跑校正時另算，樣式採 `extras(1,1)`。',
            ],
            [
                '## 寫完不一定停在這裡',
                '',
                '這兩個 call 都跳 `52F769`，`52F76F → 52D7C0` 查 C+1276。非空才從 **C+1260** 讀隊首 Q。若 Q+80 是 21，就能 `52E775` 又[套用](steal-pop.md)一筆，`52EE45 → 549550` 移首；不是把層佇列 L+28 再讀一次。`steal-end` 給隊首 1 或 21，數量 0 時忽略示意首組。',
            ],
        ],
        check,
    )
