"""A key notification, a later poll and an upper clamp. Not a second normal shot selection."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from jumper_probe import document
from opening_probe import direct, sites
from passing_probe import hx
from steal_counter import shot
from steal_probe import number
from step_probe import reals

TABLES = {
    'jumper-role-sites': 'target caller site',
    'jumper-press': 'flag68A4 state phase B1338 role initial after20',
    'jumper-attempt': 'flag68A4 area before20 sent20 after20 used1916 B1372 input drawVA setVA',
}


class Input(NamedTuple):
    counter: int
    points: int
    limit: float
    test: int
    setter: int


def notify(counter, enabled, *, state=1, phase=1, flagged=False, role=1):
    """4D1CB0 reached from v65(20), in the nonoverflow range."""
    return counter + int(state == 1 and phase != 4 and not flagged and role == 1 and bool(enabled))


def attempt(area, counter, enabled):
    """Stable area after the 22:2 gate, successful poll, B+1342 nonzero. 4BEE04–4BEF11."""
    require(area in (6, 8), 'not the steady 22:2 shot branch')
    if enabled and area == 8:
        n = min(counter, 6)
        return Input(n, 2, single((1 - n * single(0.1)) * 5), 0x4BEE92, 0x4BEEAF)
    return Input(counter, 2, 5, 0x4BEEC3, 0x4BEEE0) if enabled else Input(counter, 2, 5, 0x4BEEF4, 0x4BEF11)


def verify(c, record):
    direct(
        c,
        'jumper-role-sites',
        {
            0x53A4A0: (
                0x4D68FC,
                0x4D69C6,
                0x4D69EA,
                0x4F4835,
                0x50DE3B,
                0x51F1A6,
                0x51F1C9,
                0x5346B2,
                0x983967,
                0x990E17,
                0xA3A670,
            )
        },
        record,
    )
    instructions(
        c,
        {
            0x57A11F: 'mov dword ptr [eax + 0x77c], 0xffffffff',
            0x4D68F4: 'push 1',
            0x53A4A7: 'cmp dword ptr [0x11b68a4], 0',
            0x53A4AE: 'je 0x53a4bd',
            0x53A4B3: 'mov dword ptr [eax + 0x77c], 0xffffffff',
            0x53A4C3: 'mov dword ptr [ecx + 0x5a4], edx',
            0x4D7222: 'call 0x4d1cb0',
            0x4D1CCF: 'cmp dword ptr [edx + 0x4f8], 1',
            0x4D1CD6: 'jne 0x4d1d48',
            0x4D1CE1: 'mov edx, dword ptr [ecx + 0x80]',
            0x4D1CEA: 'cmp dword ptr [ebp - 8], 4',
            0x4D1CEE: 'je 0x4d1d3a',
            0x4D1CF9: 'movzx edx, byte ptr [ecx + 0x53a]',
            0x4D1D02: 'je 0x4d1d06',
            0x4D1D04: 'jmp 0x4d1d38',
            0x4D1D09: 'mov ecx, dword ptr [eax + 0x5a4]',
            0x4D1D12: 'cmp dword ptr [ebp - 0xc], 1',
            0x4D1D16: 'je 0x4d1d1a',
            0x4D1D18: 'jmp 0x4d1d38',
            0x4D1D1A: 'cmp dword ptr [0x11b68a4], 0',
            0x4D1D21: 'je 0x4d1d38',
            0x4D1D26: 'mov eax, dword ptr [edx + 0x77c]',
            0x4D1D2C: 'add eax, 1',
            0x4D1D32: 'mov dword ptr [ecx + 0x77c], eax',
            0x4BEDBC: 'call 0x541b60',
            0x4BEDCD: 'movzx eax, byte ptr [edx + 0x53e]',
            0x4BEDD6: 'jne 0x4bedee',
            0x4BEDF4: 'mov dword ptr [ecx + 0x6e8], 0',
            0x4BEE06: 'cmp dword ptr [edx + 0x62c], 0xc',
            0x4BEE0D: 'sete al',
            0x4BEE10: 'add eax, 2',
            0x4BEE1F: 'mov dword ptr [edx + 0x55c], eax',
            0x4BEE25: 'cmp dword ptr [0x11b68a4], 0',
            0x4BEE2C: 'je 0x4beee4',
            0x4BEE38: 'cmp dword ptr [eax + 0x62c], 8',
            0x4BEE3F: 'jne 0x4beeb3',
            0x4BEE47: 'cmp dword ptr [ecx + 0x77c], 6',
            0x4BEE4E: 'jle 0x4bee60',
            0x4BEE56: 'mov dword ptr [edx + 0x77c], 6',
            0x4BEE66: 'fild dword ptr [eax + 0x77c]',
            0x4BEE6C: 'fmul qword ptr [0x107dda8]',
            0x4BEE72: 'fld1',
            0x4BEE74: 'fsubrp st(1)',
            0x4BEE76: 'fmul qword ptr [0x107a3b8]',
            0x4BEE7C: 'fstp dword ptr [ebp - 0x360]',
            0x4BEE89: 'fstp dword ptr [esp]',
            0x4BEE92: 'call 0x4c8f20',
            0x4BEE97: 'movzx ecx, al',
            0x4BEE9A: 'push ecx',
            0x4BEEA9: 'mov edx, dword ptr [eax + 0x184]',
            0x4BEEAF: 'call edx',
            0x4BEEB1: 'jmp 0x4beee2',
            0x4BEEB4: 'fld dword ptr [0x107a640]',
            0x4BEEC3: 'call 0x4c8f20',
            0x4BEEDA: 'mov eax, dword ptr [edx + 0x184]',
            0x4BEEE0: 'call eax',
            0x4BEEE2: 'jmp 0x4bef13',
            0x4BEEE5: 'fld dword ptr [0x107a640]',
            0x4BEEF4: 'call 0x4c8f20',
            0x4BEF0B: 'mov edx, dword ptr [eax + 0x184]',
            0x4BEF11: 'call edx',
            0x4BEF4C: 'call 0x53b400',
            0x4BEF76: 'push 3',
            0x4BEF78: 'push 0xb',
            0x4BEF80: 'call 0x4e2e80',
        },
    )
    witnesses(
        c,
        {
            278019: '*(_DWORD *)(this + 1916) = -1;',
            244597: 'if ( dword_11B68A4 != 0 )',
            244600: '*(this + 479) = -1;',
            244602: '*(this + 361) = a2;',
            199921: 'if ( *(_DWORD *)(*(this + 372) + 1272) == 1 )',
            199923: 'if ( *(_DWORD *)(*(this + 371) + 128) == 4 )',
            199930: 'if ( *(_BYTE *)(*(this + 372) + 1338) == 0 )',
            199933: 'if ( *(this + 361) == 1 && dword_11B68A4 != 0 )',
            199936: '*(this + 479) = result;',
            194180: '*(_DWORD *)(this + 1768) = 0;',
            194181: ')(this + 1488) + 1372) = (*(_DWORD *)(this + 1580) == 12) + 2;',
            194182: 'if ( dword_11B68A4 != 0 && *(_DWORD *)(this + 1580) == 8 )',
            194184: 'if ( *(int *)(this + 1916) > 6 )',
            194185: '*(_DWORD *)(this + 1916) = 6;',
            194186: 'v150 = (1.0 - (double)*(int *)(this + 1916) * 0.10000000149011612) * 5.0;',
            194187: 'v2 = sub_4C8F20((_DWORD *)this, v150);',
            194192: 'v3 = sub_4C8F20((_DWORD *)this, 5.0);',
            194200: 'sub_4E2E80(',
            194202: '11,',
            194203: '3u,',
        },
    )
    reals(c, {0x4BEE6C: single(0.1), 0x4BEE76: 5, 0x4BEEB4: 5, 0x4BEEE5: 5})
    require(
        sites(c, 0x4BEBC0, 0x4C8F20) == (0x4BEE92, 0x4BEEC3, 0x4BEEF4, 0x4C3F59, 0x4C40F3, 0x4C49CF),
        'six draws in caller',
    )


def report(c, record, check):
    verify(c, record)
    for e, state, phase, f, role in product(range(2), (1, 2, 3), (1, 4), range(2), (1, 2, 3)):
        record(
            'jumper-press',
            e,
            state,
            phase,
            f,
            role,
            -1,
            notify(-1, e, state=state, phase=phase, flagged=f, role=role),
        )
    examples = []
    for e, a, n, sent in product(range(2), (6, 8), range(-1, 8), range(2)):
        require(shot(2, 0.125, a, False, True, True).via == 0x4BEF80, 'reachable arm')
        t = notify(n, e) if sent else n
        r = attempt(a, t, e)
        record(
            'jumper-attempt', e, a, n, sent, t, r.counter, r.points, number(r.limit), hx(r.test), hx(r.setter)
        )
        if n == -1 and sent or e and a == 8 and (n == -1 and not sent or sent and n in (0, 1, 5, 7)):
            examples.append(row(e, a, n, sent, t, r.counter, number(r.limit), hx(r.test), hx(r.setter)))
    document(
        'attempt',
        '新按 D 的第一個 5：先加、後夾，最後還不是門檻',
        [
            [
                '## 接 2 的第 13 步',
                '',
                '沿[特殊出手入口](steal-counter.md)，Game 的 `22:2`，+1868=.125、可問、讀到 20、已清 U+52、B+1342 非零。不是拿 `1:6` 的一般式套這一球。區 6 限兩個近框否決都不成立。',
                '',
                '* `579A00` 初置 C+1916=−1。2 被[授球](pick-award.md)時 `4D68F4` 壓 1，`4D68FC → 53A4A0` 寫角色；**11B68A4 開**才一併重置 −1。`jumper-role-sites` 列完直接呼叫，不表示只有它能寫這一格。',
                '* 先前的通知 `4D7222 → 4D1CB0` 在球 1、L+128≠4、B+1338=0、自己角色 1、開關開時加 1。**之後**逐員輪詢，不是每次讀到 20 都加。`jumper-press` 只算這次通知；下表「加」給是否曾到通知，其他門全通過。',
                '* `4BEE06` 實際比較區 12，加 2 得 B+1372。保持入口的區號不變，12 已退，所以這裡只有 **2**。`4BEBC0` 六次直呼 `4C8F20`，這個專支有三處且互斥；C 的同一個 else 在 PE 拆開。',
                '* 開且區 8 才把 **有號** +1916 上夾到 6 並寫回，再 `f((1−n×.1f)×5)`；**沒有下夾 0**。關或區 6 都給 5。接著看[4C8F20](jumper-draw.md)，不是把表中輸入當命中率。',
                *table('開關', '區', '原值', '加', '通知後', '實存', '輸入', '抽值', 'v97'),
                *examples,
            ]
        ],
        check,
    )
