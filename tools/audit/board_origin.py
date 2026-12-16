"""18: two reads of ShootOut, a sector input and a later scale. The three number sets differ."""

from itertools import product

from board_finish import DUNKS, NUMBERS
from board_probe import document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_origin import GOAL, UNIT, reflect, sector, turn, world
from jumper_pool import lookup
from opening_probe import string
from origins import nearest
from passing_probe import hx, indexed
from pick_normal import height
from pick_sample import ratio
from releases import query_time
from solutions import SET, manifest
from solutions import pool as indices
from steal_probe import distance, number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'board-out': 'no list copy clip query play eventOffset position key bones tracks originOffset ORIGIN ballOffset BALL seconds Q',
    'board-scale': 'no list height C1224 C1228 C1212 L356 v78 playVA distance zSum scale',
    'board-origin': 'no list mirror C1212 yaw priorScale origin source callVA point distance sector Q',
    'board-pool': 'sector sign drawVA indices airIndices raw index duration',
}
SCALED = (*DUNKS, 28, 29, 30, 31)


def keyframe(clip, shots, gaps):
    pair = clip.source, clip.index
    [(i, ev)] = [(i, ev) for i, ev in enumerate(clip.events) if ev.name == 'ShootOut']
    offset = clip.offset + 411 + i * 69
    position, key = nearest(clip.frames, ev.fraction)
    if pair in gaps:
        require(
            pair == ('sap8/c_common_3.sap', 52) and gaps[pair] == (61, 66) and pair not in shots, 'extra tracks'
        )
        return offset, position, key, *gaps[pair], None
    q = shots[pair]
    require(
        (q.event_offset, q.frames, q.position, q.key, q.fraction)
        == (offset, clip.frames, position, key, ev.fraction),
        '18 track',
    )
    require(
        q.ball
        and (q.tracks, q.origin.track, q.ball.track) == (61, 59, 60)
        and q.origin.keys == q.ball.keys == clip.frames,
        '18 layout',
    )
    return offset, position, key, 61, 61, q


def stretch(no, d, h, s):
    if no not in SCALED:
        return None, UNIT
    if s is None:
        return None, None
    width, z = ratio(d, s.origin.xyz[2], s.ball.xyz[2])
    require(z is not None and h > 0, '18 nonzero divisors')
    return width, (1.0, single(180 / single(h)), z)


def aim(grid, no, goal, origin):
    if no not in DUNKS:
        require(origin is not None, 'unknown release point')
    point = goal if no in DUNKS else origin
    return point, sector(grid, point, goal[0] < 0)


def pick(pool, index, value, raw):
    require(0 <= raw < 32768, 'choice domain')
    choices = indices(pool[index], value, 2)
    require(choices, 'mode 2 list')
    return lookup(pool, index, value, choices[raw % len(choices)])


def verify(c):
    for site in (0x512D60, 0x512DED, 0x512F09, 0x512F96, 0x4D4E3B, 0x4D4F0F):
        require(string(c, site) == 'ShootOut', '18 query')
    for site in (0x512D86, 0x512F2F, 0x4D4E92, 0x4D4F66):
        require(string(c, site) == ('BALL' if site == 0x4D4F66 else 'ORIGIN'), '18 atom')
    for n in range(10, 32):
        dest = 0x539866 if n < 13 else (0x539C85 if n in SCALED else 0x539799)
        require(indexed(c, 0x53A090, n - 10, 0x53A09C) == dest, '18 subtable')
        if n >= 13:
            require(
                indexed(c, 0x4D53AC, n - 13, 0x4D53B4) == (0x4D4E3B if n in SCALED else 0x4D50AB), 'scale cases'
            )
    instructions(
        c,
        {
            0x512D60: 'push 0x107e5c4',
            0x512D86: 'push 0x107e5bc',
            0x512DBB: 'movzx eax, byte ptr [ebp - 0xd]',
            0x512DC0: 'push 0x12',
            0x512DCC: 'call 0x534dc0',
            0x512DD3: 'mov dword ptr [ebp - 0x28], edx',
            0x512DD9: 'mov dword ptr [ebp - 0x24], ecx',
            0x512DDF: 'mov dword ptr [ebp - 0x20], edx',
            0x512DED: 'push 0x107e5c4',
            0x512E21: 'push 0x12',
            0x512E29: 'call 0x534cf0',
            0x512E2E: 'fstp dword ptr [ebp - 0x14]',
            0x512F09: 'push 0x107e5c4',
            0x512F2F: 'push 0x107e5bc',
            0x512F69: 'push 0x12',
            0x512F75: 'call 0x534dc0',
            0x512F7C: 'mov dword ptr [ebp - 0x28], ecx',
            0x512F82: 'mov dword ptr [ebp - 0x24], edx',
            0x512F88: 'mov dword ptr [ebp - 0x20], eax',
            0x512F96: 'push 0x107e5c4',
            0x512FCA: 'push 0x12',
            0x512FD2: 'call 0x534cf0',
            0x512FD7: 'fstp dword ptr [ebp - 0x14]',
            0x534E0D: 'call 0x43e550',
            0x534E49: 'mov edx, dword ptr [ecx + 0x600]',
            0x534E57: 'call 0xb3b080',
            0x534E8E: 'call 0xb3b810',
            0x51309F: 'cmp ecx, 0xd',
            0x5130A8: 'cmp edx, 0xe',
            0x5130B1: 'cmp eax, 0xf',
            0x5130BA: 'cmp ecx, 0x14',
            0x5130C3: 'cmp edx, 0x15',
            0x5130CC: 'cmp eax, 0x16',
            0x5130D5: 'cmp ecx, 0x17',
            0x5130DE: 'cmp edx, 0x18',
            0x5130E7: 'cmp eax, 0x19',
            0x5130F0: 'cmp ecx, 0x1a',
            0x5130F9: 'cmp edx, 0x1b',
            0x5130FC: 'jne 0x51318d',
            0x513102: 'push 2',
            0x513110: 'mov edx, dword ptr [ecx + 0x550]',
            0x513123: 'add ecx, 0x164',
            0x51314A: 'add eax, 0x558',
            0x51315C: 'add edx, 0x554',
            0x513186: 'call 0x553d10',
            0x51318D: 'push 2',
            0x51319B: 'mov eax, dword ptr [edx + 0x550]',
            0x5131A7: 'mov edx, dword ptr [ebp - 0x28]',
            0x5131AC: 'mov eax, dword ptr [ebp - 0x24]',
            0x5131B2: 'mov edx, dword ptr [ebp - 0x20]',
            0x5131C4: 'add ecx, 0x558',
            0x5131D7: 'add eax, 0x554',
            0x5131FE: 'call 0x553d10',
        },
    )
    instructions(
        c,
        {
            0x553D25: 'movzx ecx, byte ptr [eax + 0x28]',
            0x553D30: 'fchs',
            0x553D39: 'call 0x554890',
            0x553D4B: 'fucompp',
            0x553D5A: 'fucompp',
            0x553D69: 'fucompp',
            0x553D91: 'je 0x553da1',
            0x553D96: 'mov dword ptr [ecx], 0',
            0x5540CB: 'cmp dword ptr [ebp + 0x1c], 0',
            0x5540CF: 'jle 0x55410e',
            0x5540EE: 'mov edx, dword ptr [ecx + 4]',
            0x5540F7: 'call 0xaeaa00',
            0x5540FE: 'div dword ptr [ebp - 0xdc]',
            0x55410E: 'cmp dword ptr [ebp + 0x20], 0',
            0x554112: 'jne 0x5541c8',
            0x5541C8: 'cmp dword ptr [ebp + 0x20], 1',
            0x5541CC: 'jne 0x55427f',
            0x55429C: 'mov edx, dword ptr [ecx + 0x10]',
            0x5542A5: 'call 0xaeaa00',
            0x5542AC: 'div dword ptr [ebp - 0x104]',
            0x5542B5: 'mov dword ptr [eax], edx',
            0x5542CD: 'call 0x5542e0',
            0x539773: 'sub ecx, 0xa',
            0x53977C: 'cmp dword ptr [ebp - 0xf28], 0x15',
            0x539783: 'ja 0x539799',
            0x53978B: 'movzx eax, byte ptr [edx + 0x53a09c]',
            0x539792: 'jmp dword ptr [eax*4 + 0x53a090]',
            0x5397AB: 'call 0x43e550',
            0x539832: 'mov edx, dword ptr [eax + 0x2c]',
            0x539835: 'call edx',
            0x539C97: 'call 0x43e550',
            0x539CBC: 'call 0x4d4860',
            0x539CD0: 'mov eax, dword ptr [edx + 0x50]',
            0x539CD3: 'call eax',
            0x539D4D: 'mov edx, dword ptr [eax + 0x2c]',
            0x539D50: 'call edx',
        },
    )
    instructions(
        c,
        {
            0x4D48BE: 'cmp dword ptr [ebp - 0x1b4], 0x12',
            0x4D48C5: 'je 0x4d4e01',
            0x4D4E11: 'sub edx, 0xd',
            0x4D4E1A: 'cmp dword ptr [ebp - 0x230], 0x12',
            0x4D4E2D: 'movzx ecx, byte ptr [eax + 0x4d53b4]',
            0x4D4E34: 'jmp dword ptr [ecx*4 + 0x4d53ac]',
            0x4D4E3B: 'push 0x107e5c4',
            0x4D4E92: 'push 0x107e5bc',
            0x4D4EED: 'call 0xb3b080',
            0x4D4F00: 'mov dword ptr [ebp - 0x38], eax',
            0x4D4F0F: 'push 0x107e5c4',
            0x4D4F66: 'push 0x107ecd0',
            0x4D4FC1: 'call 0xb3b080',
            0x4D4FD4: 'mov dword ptr [ebp - 0x20], eax',
            0x4D4FE9: 'call 0x53b480',
            0x4D4FEE: 'fstp dword ptr [ebp - 0x1c]',
            0x4D4FF1: 'fld dword ptr [ebp - 0x38]',
            0x4D5006: 'call 0xfe0e92',
            0x4D501A: 'fstp dword ptr [ebp - 0x17c]',
            0x4D5020: 'fld dword ptr [ebp - 0x20]',
            0x4D5035: 'call 0xfe0e92',
            0x4D5049: 'fstp dword ptr [ebp - 0x184]',
            0x4D5055: 'fld dword ptr [ecx + 0x4c8]',
            0x4D505B: 'fdivr qword ptr [0x107ec60]',
            0x4D5061: 'fstp dword ptr [ebp - 0x188]',
            0x4D5067: 'fld1',
            0x4D507B: 'fld dword ptr [ebp - 0x184]',
            0x4D5081: 'fadd dword ptr [ebp - 0x17c]',
            0x4D5087: 'fdivr dword ptr [ebp - 0x1c]',
            0x4D508A: 'fstp dword ptr [ebp - 0xec]',
            0x53B492: 'add ecx, 0x164',
            0x53B4A0: 'add ecx, 0x4bc',
            0x53B4AB: 'fldz',
            0x53B4B3: 'call 0x487d10',
        },
    )
    reals(c, {0x4D505B: 180})
    witnesses(
        c,
        {
            227016: 'v8 = sub_534DC0((int *)a1, v44, 18, v60, *v35, *v36);',
            227023: 'v59 = sub_534CF0((int *)a1, 18, v60, *v34);',
            227044: 'v10 = sub_534DC0((int *)a1, v40, 18, v60, *v32, *v33);',
            227051: 'v59 = sub_534CF0((int *)a1, 18, v60, *v31);',
            227076: '|| v60 == 27 )',
            227079: 'v19 = *(float *)(*(_DWORD *)(a1 + 1484) + 356);',
            227085: 'sub_553D10(v12, v15, v17, v19, v21, v23, v29, 2);',
            227090: 'v20 = v54;',
            227096: 'sub_553D10(v13, v16, v18, v20, v22, v24, v30, 2);',
            242435: 'v6 = (float *)sub_B3B080(this, v10, *(this + 384), a5, *v8, a6);',
            242440: 'sub_B3B810((int)this, a2, v12, v13, v14);',
            257326: 'a4 = -a4;',
            257329: 'if ( v51[0] == a4 && v51[1] == a5 && v51[2] == a6 )',
            257331: '*a2 = 0;',
            257404: 'if ( a8 != 0 )',
            257406: 'if ( a8 == 1 )',
            257425: '*a3 = sub_AEAA00() % v14;',
            201342: 'else if ( a4 == 18 )',
            201360: 'case 0x1Fu:',
            201367: '((_DWORD *)a1, v65, *(_DWORD *)(a1 + 1536), *v27, *v28, *v29);',
            201378: '((_DWORD *)a1, v61, *(_DWORD *)(a1 + 1536), *v24, *v25, *v26);',
            201383: 'sub_53B480(a1);',
            201385: 'v23 = fabs(v89);',
            201386: 'v22 = fabs(v95);',
            201387: 'v49 = 180.0 / *(float *)(a1 + 1224);',
            201390: 'v60 = v96 / ((double)v22 + v23);',
        },
    )


def report(c, sc, board_clips, shots, gaps, pool, record, check):
    verify(c)
    grid, _ = manifest(sc.game_config[SET])
    rows = table('18 號／清單', '首段查 ShootOut 鍵', 'Q', '首查轉後 ORIGIN', '交點', 'sector', '回播縮放')
    failures = []
    for n, tag in product(NUMBERS, 'MF'):
        clips = board_clips[18, n, tag]
        for i, clip in enumerate(clips):
            off, x, key, b, t, a = keyframe(clip, shots, gaps)
            sec = clip.event_time('ShootOut')
            record(
                'board-out',
                n,
                tag,
                i,
                clip.key,
                int(i == 0),
                int(i == len(clips) - 1),
                off,
                number(x),
                key,
                b,
                t,
                a.origin.offset if a else None,
                fmt(a.origin.xyz) if a else '',
                a.ball.offset if a else None,
                fmt(a.ball.xyz) if a else '',
                number(sec),
                number(query_time(sec)),
            )
            if not a:
                failures.append((n, tag))
        head = clips[0]
        a = shots.get((head.source, head.index))
        q = query_time(head.event_time('ShootOut'))
        for mirror in (0, 1):
            goal = reflect(GOAL, mirror)
            center = reflect((9.25, 0, 0), mirror)
            yaw = turn(center, goal)[1]
            for scale in (UNIT, (1.5, 1.25, 1.75)):
                origin = world(center, yaw, scale, a.origin.xyz) if a else None
                point, cell = aim(grid, n, goal, origin)
                from_goal = n in DUNKS
                record(
                    'board-origin',
                    n,
                    tag,
                    mirror,
                    fmt(center),
                    yaw,
                    fmt(scale),
                    fmt(origin) if origin else '',
                    'L356' if from_goal else 'ORIGIN',
                    hx(0x513186 if from_goal else 0x5131FE),
                    fmt(point),
                    number(cell.radius),
                    cell.index,
                    number(q),
                )
                if (
                    not mirror
                    and scale == UNIT
                    and ((tag == 'M' and n in (9, 13, 14, 16, 17, 24, 28)) or (tag == 'F' and n == 14))
                ):
                    _, s = stretch(n, distance(goal, center), 180, a)
                    rows.append(
                        row(
                            f'{n}／{tag}',
                            a.key if a else '不取',
                            number(q),
                            fmt(origin) if a else '—',
                            fmt(point),
                            cell.index,
                            fmt(s) if s else '—',
                        )
                    )
        for raw in (180, 209):
            h, y = height(raw)
            p = (9.25, 0, 0)
            d = distance(p, GOAL)
            z, v = stretch(n, d, h, a)
            use = n in SCALED
            record(
                'board-scale',
                n,
                tag,
                raw,
                number(h),
                number(y),
                fmt(p),
                fmt(GOAL),
                hx(0x539C85 if use else 0x539799),
                hx(0x539D50 if use else 0x539835),
                number(d) if use else '',
                z,
                fmt(v) if v else '',
            )
    require(failures == [(24, 'M')], 'extra tracks exception')
    for index, sign in product(sorted(pool), (0, 1)):
        keys = indices(pool[index], sign, 2)
        air = [i for i in keys if lookup(pool, index, sign, i).air]
        for raw in dict.fromkeys((0, len(keys) - 1, len(keys), 32767)):
            item = pick(pool, index, sign, raw)
            record(
                'board-pool',
                index,
                sign,
                hx(0x5540F7 if sign else 0x5542A5),
                csv(keys),
                csv(air),
                raw,
                item.index,
                str(item.duration),
            )
    document(
        'origin',
        '18:28 也會拉長，選解卻沒用籃框點',
        [
            [
                '## 先看選解，再看回來播什麼',
                '',
                '以下**另給** L+356 正側，人物 (9.25,0,0)，依[同一轉法](jumper-origin.md)正對它，前縮放 (1,1,1)，C+1224=180。只對照時點；不是拿剛查的 ORIGIN 改寫發送位置。',
                *rows,
                '',
                '* `512DCC / 512F75` 都到 `534DC0`，查 18:本號的 **ShootOut**，`B3B080` 取 ORIGIN，再 `B3B810` 轉點。`512E29 / 512FD2` 用同號問 `534CF0` 得 Q，見[首末段](board-clips.md)。`board-out` 全列候選，query 才是本次。',
                '* `513186` 的 **13…15、20…27** 丟掉轉點，交 L+356。管理器同側時三軸精確相等，sector 0；不等於中。其餘 `5131FE` 交轉點，按查時已有的位置、角度和縮放；不是 +1432、BALL、上一球的預測點或後面算的新縮放。`board-origin` 另給負側與前縮放改變。',
                '* `553D10` 末參 **2**，第八值 >0 問 success，否則 `5541CC → 5542A5` 在**整張 fail** 取餘數；不是[跳投](jumper-pool.md)的 0／1 偏好。`board-pool` 全 sector，sign 1 指正，0 指非正。',
            ],
            [
                '## v78 收到本號以後',
                '',
                '組 18 子表減 10。9 是預設；16…19 也走 `539799`，保留 v78 前段設的單位縮放，`539835` 開播。10…12 另有 `539866`，但不屬[這次選號](board-finish.md)。',
                '* **13…15、20…31**（含 28…31）走 `539CBC → 4D4860`，`539CD3` 交 v20 才播。這一臂沒有 16 的 +1748 測試。仍取首段 ShootOut 兩鍵，三軸約 `(1,180/C[+1224],現距/(|Oz|+|Bz|))`。輸入 209 時是 205 的那欄，不是[選灌旗](board-second.md)用的 200。',
                '* `sap8/c_common_3.sap#52`（24 M）：有 ShootOut，骨表 61、軌數 **66**。可查時間；不把 59／60 軌強指為 ORIGIN／BALL，也不補單位縮放。它走框點，故仍能算上表的 sector。',
                '因此 [1016](board-follow.md) 可帶首段時間，播放收到的卻是末段鍵。這裡兩欄都不是通知步號。',
            ],
        ],
        check,
    )
