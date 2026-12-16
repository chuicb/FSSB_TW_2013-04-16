"""Follow both 4E4270 arms to the same ball request, independent of the selected list."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from jumper_probe import TICK, document
from jumper_route import follow
from opening_probe import census, slot
from passing_probe import hx
from step_probe import reals

TABLES = {
    'jumper-expiry': 'value k C2024 F local owner C1395 list comparison site6702 b2 v110 stats7070 UI3 seconds request',
    'jumper-verdict': 'equal local owner C1395 step pc op operand next',
    'jumper-labels': 'equal team air B1344 held local owner tag6 tag3 v88',
    'jumper-1395': 'fn site line assignment context',
}
HIT = 0x4E4E20
MISS = 0x4E57BC


class Decision(NamedTuple):
    reason: str
    site: int | None = None
    points: int | None = None
    stats: bool = False
    clock: int | None = None
    request: int | None = None


def decide(value, k, *, blocked=False, f=0, local=True, owner=True, enabled=True, points=2, in18=None):
    """At strict expiry only. K=2, group 1/2/11 or in18=B+1272 for group 18. Stable reads."""
    if blocked:
        return Decision('2024')
    if value != k:
        reason, site, clock = '不等', MISS if local else None, 24
    elif f & 0x27 and not enabled:
        reason, site, clock = '相等略尾', None, None
    else:
        reason, site, clock = '相等', HIT if local and owner and enabled else None, 24
    if in18 == 2:
        clock = None
    b2 = (points if site == HIT else 0) if site else None
    return Decision(reason, site, b2, site is not None and f in (0, 16, 128), clock, 2)


def labels(equal, team, air, flag, seconds, local, owner):
    """Only 49B2A0(a2=6/3) and v88. Normal 11:3 or handoff, kind 1, optional modifiers off."""
    if not equal:
        return (None, None, False) if air else (17, 2 if team else 6, False)
    assisted = bool(flag and seconds < 3)
    return 19 if assisted else 14, 2 if team else 0, bool(assisted and local and owner)


def walk(c, equal, local, owner, enabled, *, in18=None):
    # 1:19 (or group 18), P+32=0, F=0, K=2, solution found, not air, B+1344=0, 549CA0+4=0, 6AEC off.
    take = {0x4E439B}
    if equal:
        take.update((0x4E4411, 0x4E46B5, 0x4E47AA, 0x4E47E3, 0x4E4932, 0x4E493E, 0x4E5130, 0x4E53CF))
        if not local:
            take.add(0x4E4987)
        elif not owner:
            take.add(0x4E49AD)
        elif not enabled:
            take.update((0x4E4A00, 0x4E4B16, 0x4E4DD9))
        else:
            take.update((0x4E4A44, 0x4E4B16, 0x4E4E78, 0x4E4EF1, 0x4E4F5C, 0x4E5000))
        take.add(0x4E553D if enabled else 0x4E551A)
    else:
        take.update((0x4E43EB, 0x4E57E2 if local else 0x4E5786))
    if in18 is None:
        take.add(0x4E561A if equal else 0x4E594B)
    elif in18 == 2:
        take.add(0x4E562F if equal else 0x4E5960)
    code = tuple(follow(c.asm(TICK), 0x4E4392, 0x4E59CB, take))
    direct = {p for p, op, _, _ in code if op == 'call'}
    result = decide(int(equal), 1, local=local, owner=owner, enabled=enabled, in18=in18)
    require(any(p in (0x4E5671, 0x4E59A2) for p, *_ in code) == (result.clock == 24), '24 seconds')
    require([p for p in (HIT, MISS) if p in direct] == ([result.site] if result.site else []), 'report site')
    require((0x4E4FF7 in direct or 0x4E58BF in direct) == result.stats, 'stats site')
    require(code[-1][:3] == (0x4E59C6, 'call', '0x480650'), 'deferred ball')
    return code


def verify(c):
    census(
        c,
        {
            0x579A00: (0x57998A, 0x57AA6B),
            0x97C3D0: (0x979053,),
            0x983E70: (0x9790E4, 0x982773),
            0x99E2C0: (0x985CBA, 0x99C573, 0x9A2B6A, 0x9A2EC3),
        },
    )
    slot(c, 'Game', 88, 0xA2C380)
    slot(c, 'Game', 110, 0xA2C000)
    instructions(
        c,
        {
            0x57A1C2: 'mov byte ptr [edx + 0x573], 1',
            0x57ABAB: 'mov byte ptr [ecx + 0x573], 1',
            0x96891B: 'mov byte ptr [ecx + 0x573], 1',
            0x97C43F: 'mov byte ptr [ecx + 0x573], dl',
            0x98469F: 'mov byte ptr [ecx + 0x573], 0',
            0x99E32F: 'mov byte ptr [ecx + 0x573], dl',
            0xAB6D81: 'mov byte ptr [edx + 0x573], 0',
            0x4E4392: 'movzx edx, byte ptr [ecx + 0x7e8]',
            0x4E439B: 'je 0x4e43c7',
            0x4E43A3: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E43BB: 'mov byte ptr [ecx + 0xe19], 0',
            0x4E43C2: 'jmp 0x4e64b4',
            0x4E43DF: 'mov eax, dword ptr [eax + 0x550]',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E43EB: 'jne 0x4e568c',
            0x4E4408: 'movzx eax, byte ptr [edx + 0x540]',
            0x4E4411: 'je 0x4e464b',
            0x4E4423: 'fld qword ptr [0x111e348]',
            0x4E4429: 'fcomp qword ptr [edx + 0x528]',
            0x4E4431: 'test ah, 0x41',
            0x4E4434: 'jne 0x4e464b',
            0x4E443C: 'push 0x13',
            0x4E4446: 'call 0x49b2a0',
            0x4E4473: 'call 0x5813c0',
            0x4E4497: 'mov eax, dword ptr [eax + 0x504]',
            0x4E449F: 'jne 0x4e44f0',
            0x4E44A7: 'cmp dword ptr [ecx + 0x568], 1',
            0x4E44BC: 'mov ecx, dword ptr [eax + 0x508]',
            0x4E44DD: 'mov eax, dword ptr [edx + 0x160]',
            0x4E44E3: 'call eax',
            0x4E4651: 'call 0x53ee00',
            0x4E4663: 'call 0x53f1d0',
            0x4E4675: 'call 0x53f250',
            0x4E4687: 'call 0x53e930',
            0x4E4699: 'call 0x53e910',
            0x4E46AB: 'call 0x53e870',
            0x4E46B5: 'je 0x4e4788',
            0x4E478E: 'call 0x53ece0',
            0x4E47A0: 'call 0x53eca0',
            0x4E47AA: 'je 0x4e47c2',
            0x4E487B: 'push 0xe',
            0x4E4885: 'call 0x49b2a0',
            0x4E48C7: 'mov dword ptr [ebp - 0x1c], 2',
            0x4E48DA: 'cmp dword ptr [edx + 0x20], 0',
            0x4E48E0: 'mov dword ptr [ebp - 0x1c], 0',
            0x4E48ED: 'push 3',
            0x4E48F5: 'call 0x49b2a0',
            0x53EE0C: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x53F1DA: 'cmp dword ptr [eax + 0x5dc], 0xc',
            0x53F25A: 'cmp dword ptr [eax + 0x5dc], 0xc',
            0x53E93A: 'cmp dword ptr [eax + 0x5dc], 0xc',
            0x53E91A: 'cmp dword ptr [eax + 0x5dc], 0x18',
            0x53E87A: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x53ECEA: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x53ECAA: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x49B2EC: 'mov eax, dword ptr [ebp + 8]',
            0x49B2F2: 'mov ecx, dword ptr [ebp + 0xc]',
            0x49B2FF: 'mov ecx, dword ptr [eax + 0x5cc]',
            0x49B305: 'add ecx, 0x4c',
            0x49B308: 'call 0x549b00',
        },
    )
    instructions(
        c,
        {
            0x4E48FA: 'mov byte ptr [ebp - 0x12], 1',
            0x4E4929: 'mov edx, dword ptr [ecx + 0x1284]',
            0x4E492F: 'and edx, 0x27',
            0x4E4932: 'je 0x4e4938',
            0x4E493E: 'jne 0x4e4955',
            0x4E4946: 'movzx edx, byte ptr [ecx + 0x573]',
            0x4E494F: 'je 0x4e5687',
            0x4E497D: 'call 0x5813c0',
            0x4E4987: 'je 0x4e510f',
            0x4E499F: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x4E49A5: 'mov eax, dword ptr [eax + 0x504]',
            0x4E49AB: 'cmp eax, dword ptr [edx]',
            0x4E49AD: 'jne 0x4e510f',
            0x4E49F7: 'movzx eax, byte ptr [edx + 0x573]',
            0x4E4A00: 'je 0x4e4a98',
            0x4E4A3D: 'cmp dword ptr [ebp - 0x41d8], 1',
            0x4E4ACF: 'cmp dword ptr [ebp - 0x41e8], 0',
            0x4E4B0F: 'cmp dword ptr [ebp - 0x41f0], 1',
            0x4E4B16: 'jne 0x4e4dca',
            0x4E4BB1: 'call 0x5d8dd0',
            0x4E4DD0: 'movzx edx, byte ptr [ecx + 0x573]',
            0x4E4DD9: 'je 0x4e510f',
            0x4E4DEB: 'mov edx, dword ptr [ecx + 0x550]',
            0x4E4DFE: 'mov edx, dword ptr [ecx + 0x55c]',
            0x4E4E0B: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x4E4E20: 'call 0xa37650',
            0x4E4E2B: 'movzx edx, byte ptr [ecx + 0x573]',
            0x4E4E71: 'cmp dword ptr [ebp - 0x422c], 1',
            0x4E4F94: 'call 0x5813c0',
            0x4E4FAA: 'mov eax, dword ptr [edx + 0x5c8]',
            0x4E4FBD: 'mov eax, dword ptr [edx + 0x55c]',
            0x4E4FD0: 'mov eax, dword ptr [edx + 0x55c]',
            0x4E4FF1: 'mov eax, dword ptr [edx + 0x1b8]',
            0x4E4FF7: 'call eax',
            0x4E5000: 'je 0x4e510f',
            0x4E5511: 'movzx edx, byte ptr [ecx + 0x573]',
            0x4E554B: 'movzx ecx, byte ptr [eax + 0x546]',
            0x4E5592: 'mov byte ptr [ecx + 0x546], 0',
            0x4E55FB: 'push 3',
            0x4E560B: 'call edx',
            0x4E5613: 'cmp dword ptr [eax + 0x5dc], 0x12',
            0x4E5668: 'cmp dword ptr [ebp - 0x4348], 2',
            0x4E5671: 'mov dword ptr [0x1188620], 0x18',
            0x4E5687: 'jmp 0x4e59b8',
            0x4E5698: 'cmp dword ptr [ecx + 0x518], 0',
            0x4E56B7: 'call 0x5ded00',
            0x5DED0A: 'mov al, byte ptr [eax + 8]',
            0x4E56C1: 'jne 0x4e5754',
            0x4E56C9: 'push 0x11',
            0x4E56D3: 'call 0x49b2a0',
            0x4E5718: 'mov dword ptr [ebp - 0x4094], 2',
            0x4E572E: 'cmp dword ptr [edx + 0x20], 0',
            0x4E5734: 'mov dword ptr [ebp - 0x4094], 6',
            0x4E574F: 'call 0x49b2a0',
        },
    )
    instructions(
        c,
        {
            0x4E577C: 'call 0x5813c0',
            0x4E5786: 'je 0x4e58c1',
            0x4E5798: 'mov ecx, dword ptr [eax + 0x550]',
            0x4E579F: 'push 0',
            0x4E57A7: 'mov eax, dword ptr [edx + 0x4e8]',
            0x4E57BC: 'call 0xa37650',
            0x4E5883: 'mov ecx, dword ptr [eax + 0x5c8]',
            0x4E5896: 'mov ecx, dword ptr [eax + 0x55c]',
            0x4E589D: 'push 0',
            0x4E58B9: 'mov eax, dword ptr [edx + 0x1b8]',
            0x4E58BF: 'call eax',
            0x4E5926: 'push 3',
            0x4E593C: 'call eax',
            0x4E5944: 'cmp dword ptr [ecx + 0x5dc], 0x12',
            0x4E5999: 'cmp dword ptr [ebp - 0x4378], 2',
            0x4E59A2: 'mov dword ptr [0x1188620], 0x18',
            0x4E59B8: 'push 2',
            0x4E59C6: 'call 0x480650',
            0xA2C136: 'push 0x1b9e',
            0xA2C13B: 'call 0xc6e600',
        },
    )
    reals(c, {0x4E4423: 3.0})
    witnesses(
        c,
        {
            277873: 'sub_579A00((int)v6);',
            278030: '*(_BYTE *)(this + 1395) = 1;',
            278483: '*((_BYTE *)v5 + 1395) = 1;',
            736786: '*((_BYTE *)v5 + 1395) = 1;',
            745129: '*(_BYTE *)(*(_DWORD *)(i + 40) + 1395) = a2;',
            748441: '*(_BYTE *)(v27[10] + 1395) = 0;',
            758170: '*(_BYTE *)(*(_DWORD *)(i + 40) + 1395) = a2;',
            890285: '*(_BYTE *)(this + 1395) = 0;',
            208043: '*(_BYTE *)(*((_DWORD *)v61 + 372) + 1337) = 1;',
            208049: '*(_BYTE *)(sub_549960() + 3609) = 0;',
            208052: '+ 372) + 1360) != *(_DWORD *)(*((_DWORD *)v61 + 372) + 1376) )',
            208069: '**)v61 + 314), 0, *(_DWORD *)(*((_DWORD *)v61 + 372) + 1360));',
            208109: '44) != 0 && *(double *)(*((_DWORD *)v61 + 372) + 1320) < 3.0 )',
            208161: 'v180 = (*(_DWORD *)(v109 + 4740) & 0x27) == 0;',
            208162: 'if ( !v180 && *((_BYTE *)v61 + 1395) == 0 )',
            208166: ')(*((_DWORD *)v61 + 372) + 1284) != **((_DWORD **)v61 + 314) )',
            208311: '(_DWORD *)v173 + 160))(v173, 3, &v171, v172 - (_BYTE *)&v171);',
            208322: 'sub_480650(*((int **)v61 + 372), 2);',
            208465: 'if ( *((_BYTE *)v61 + 1395) != 0 )',
            208470: '*(_DWORD *)(*((_DWORD *)v61 + 372) + 1372),',
            208511: '*(_DWORD *)(*((_DWORD *)v61 + 372) + 1372),',
            208605: 'sub_49B2A0(v61, 6, 14, 0);',
            827504: '*(_DWORD *)(v11 + 12) == 16) || *(_DWORD *)(v11 + 12) == 128 )',
            827511: 'result = sub_C6E600(7070, (char *)&v9 - (char *)v8, v8);',
        },
    )


def report(c, record, check):
    verify(c)
    for site, line, v, note in [
        (0x57A1C2, 278030, 1, '角色共用'),
        (0x57ABAB, 278483, 1, 'PlayGround'),
        (0x96891B, 736786, 1, 'Practice'),
        (0x97C43F, 745129, 'a2', '97C3D0'),
        (0x98469F, 748441, 0, '983E70'),
        (0x99E32F, 758170, 'a2', '99E2C0'),
        (0xAB6D81, 890285, 0, 'VSLobby'),
    ]:
        record('jumper-1395', hx(c.fn_at(site)), hx(site), line, v, note)
    rows = table('相等', 'local', '鍵合', '1395', '6702', 'b2', 'v110', '排球')
    for eq, l, o, h in product(range(2), repeat=4):
        v = decide(eq, 1, local=l, owner=o, enabled=h)
        rows.append(row(eq, l, o, h, hx(v.site) or '—', v.points if v.site else '—', int(v.stats), v.request))
        for j, (p, op, arg, dst) in enumerate(walk(c, eq, l, o, h), 1):
            if op.startswith('j') or op == 'call':
                record('jumper-verdict', eq, l, o, h, j, hx(p), op, arg, hx(dst))
    for (v, k), x, f, l, o, h in product(
        ((10000, 10000), (0, 10000), (1, 10000), (-1, 10000), (0, 0)),
        range(2),
        (0, 4, 16, 128),
        range(2),
        range(2),
        range(2),
    ):
        q = decide(v, k, blocked=x, f=f, local=l, owner=o, enabled=h)
        record(
            'jumper-expiry',
            v,
            k,
            x,
            f,
            l,
            o,
            h,
            'success' if v > 0 else 'fail',
            q.reason,
            hx(q.site),
            q.points,
            int(q.site is not None),
            int(q.stats),
            int(q.clock is not None),
            q.clock,
            q.request,
        )
    for args in product(range(2), range(2), range(2), range(2), (2.875, 3, 4), range(2), range(2)):
        x, y, z = labels(*args)
        record('jumper-labels', *args, x, y, int(z))
    document(
        'expiry',
        '同樣排球 2，可以是進球、投失，或根本沒走 6702',
        [
            [
                '## 等不等和正不正',
                '',
                '這裡從[嚴格超時](jumper-release.md)後算。先置 B+1337。C+2024 非零先清它及 `549960()` 所指 +3609，直接返回，**連排球 2 都不走**。其餘在 `4E43E5` 比當時 B+1360 與 +1376，並非問正、球高或 `GoalIn`。',
                '* **不等**：`4E43EB → 4E568C`。`5813C0` 真就到 `4E57BC`，交 P 首值、**0**、B+1360，不問 B+1284 或 C+1395。',
                '* **相等**：`4E492F` 算 F & 27h，非零且 C+1395 零就跳 `4E5687`。否則 local 且 B+1284=P 首值才往下。K=2 在 `4E4B16` 跳過組 36；`4E4DD0` 仍要 C+1395 非零，`4E4E20` 交 P 首值、**B+1372**、B+1360。後面再問一次 local 才有 v110。',
                '* `579810 → 57998A → 579A00` 初置 +1395=1。`jumper-1395` 另列六處同偏移明寫，含 PlayGround、Practice、VSLobby，不能說永遠是 1。假設後續未改。',
                '下表給 F=0、K=2、2 已回 1:19、C+2024=0、B+1372=2、有非 air 解、+1344=0，`549CA0()` 所指 +4 和 6AEC 關。`jumper-verdict` 從 `4E4392` 沿指定分支走到排球（含），step 計一般指令；驗 16 路是否有兩個 6702 點、v110、排球。呼叫只記位置、假設返回且各次旗鍵一致。',
                *rows,
            ],
            [
                '## 合流前後',
                '',
                '1. `jumper-labels` 是 `49B2A0` 排到 **L+76** 的另一批值，非得分。相等且 B+1344 非零、double +1320 <3 可排 6:19，local、鍵合且 kind 1 還把前鍵 B+1288 交 v88。否則本例經八問皆假、加成關，排 6:14。然後隊 0/1 各排 3:0/2。不等而有解非 air 才見 6:17、3:6/2。',
                '2. `jumper-expiry` 另給不同 F 和欄位反例。沿用上述 K 與組。F & 27h 那一跳會略去 L208311 及重設 **1188620**。否則兩路都可送介面命令 3，K=2 寫 24（組 18 另有特例）。**不是 Host 的 H+192**。Game v110 在 F=0/16/128 才到 [7070 幫手](scoring.md)，和 [6702](jumper-score.md) 分開。',
                '3. `4E59C6` 都能排 2；`4E59FF` 後才按解填 [B 的兩個三軸](jumper-ball.md)。先排入不等於立刻寫狀態。',
            ],
        ],
        check,
    )
