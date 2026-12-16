"""Join the roster walk, four stored keys, local command 18, BML rectangles and PNG alpha."""

from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from lobby_ui import panel, screen
from opening_hud import BASE, FULL
from opening_pairs import SIX
from opening_probe import sites, string
from passing_keys import KEYS
from passing_probe import CHAR, document, hx, indexed, ins, slots
from room_probe import immediate

TABLES = {
    'passing-cursors': 'order keyName normal C setVA fetchVA G copyVA image positionVA drawVA',
    'passing-marks': 'source child id image label file rect target pixels nonzero sha256',
    'passing-lists': 'example kind1384 myTeam manager132 playerKey team test581170 accept first second third fourth',
    'passing-refresh': 'example step test5813C0 S24 S37 role1444 before1560 beforeKeys after1560 afterKeys words bytes',
}
ATLAS = 'ui_game/game_01.png'
WIDGET = 's_vartexture_passmark'
SHEETS = {
    BASE: (20, '154cb9186036b57dd941864c3d3e8b50dfddbf1989ca5071ef1de95a7b40d114'),
    FULL: (25, '5553ebecef1f8b9f9994d35154a90732a4c719e601172ec56f3d5b9c29c15188'),
}
# Position, visible icon, and which input consumes a slot are three separate observations.
SLOTS = ('Q', 'E', 'Z', 'C')
IMAGES = (1, 0, 3, 2)
EMPTY = (0, 0, 0, 0)


class Cache(NamedTuple):
    armed: int = 0
    keys: tuple = EMPTY


def eligible(kind, my_key, my_team, team132, key, team, local):
    if kind:
        return team == team132 and not local
    return team != my_team and key != my_key


def insert(keys, key):
    i = next((i for i in range(3) if not keys[i]), 3)
    return (*keys[:i], key, *keys[i + 1 :])


def update(cache, allowed, quick, jump, role, candidates):
    """486410, candidates already filtered. Empty command means no call; (0,) is a real call."""
    if allowed and (quick or jump):
        if role == 1 and not cache.armed:
            keys = EMPTY
            for k in candidates:
                keys = insert(keys, k)
            return Cache(1, keys), (1, *keys) if keys[0] else ()
        if role != 1 and cache.armed:
            if cache.keys[0]:
                return Cache(), (0,)
            return Cache(0, cache.keys), ()
    return cache, ()


def verify(c):
    slots(c, CHAR, {63: 0x486410, 152: 0x541740})
    slots(c, 0x108288C, {63: 0x9632E0})
    slots(c, 0x10ACCD4, {63: 0x969F90})
    screen(c, 5, 'Game', {40: 0x685F30, 41: 0x6894B0, 73: 0x6917C0, 76: 0x68EFE0})
    instructions(
        c,
        {
            0x48529A: 'mov edx, dword ptr [eax + 0xfc]',
            0x486473: 'call 0x5813c0',
            0x48648F: 'movzx edx, byte ptr [ecx + 0x2b8]',
            0x4864A6: 'movzx edx, byte ptr [ecx + 0x2c5]',
            0x4864BB: 'cmp dword ptr [eax + 0x5a4], 1',
            0x4864CE: 'movzx edx, byte ptr [ecx + 0x618]',
            0x4864F2: 'mov byte ptr [edx + 0x618], 1',
            0x486506: 'mov dword ptr [eax + 0x61c], 0',
            0x486536: 'mov dword ptr [eax + 0x628], 0',
            0x486559: 'call 0x57b3c0',
            0x48656A: 'call 0x57b3e0',
            0x486582: 'cmp dword ptr [eax + 0x568], 0',
            0x486589: 'jne 0x4865bb',
            0x48659D: 'cmp ecx, dword ptr [eax + 0x20]',
            0x4865A0: 'je 0x4865b7',
            0x4865B3: 'cmp edx, dword ptr [ecx]',
            0x4865B5: 'jne 0x4865b9',
            0x4865C2: 'call 0x5815a0',
            0x4865D5: 'call 0x581170',
            0x4865E9: 'cmp dword ptr [ecx + 0x61c], 0',
            0x48660B: 'cmp dword ptr [edx + 0x620], 0',
            0x48662D: 'cmp dword ptr [eax + 0x624], 0',
            0x486665: 'cmp dword ptr [ecx + 0x61c], 0',
            0x486765: 'sub eax, ecx',
            0x48676F: 'push 0x12',
            0x486779: 'mov eax, dword ptr [edx + 0xa0]',
            0x48677F: 'call eax',
            0x48678C: 'movzx edx, byte ptr [ecx + 0x618]',
            0x4867B3: 'mov byte ptr [edx + 0x618], 0',
            0x4867CA: 'cmp dword ptr [eax + 0x61c], 0',
            0x4867DD: 'mov dword ptr [ecx + 0x61c], 0',
            0x48680D: 'mov dword ptr [ecx + 0x628], 0',
            0x486856: 'sub eax, ecx',
            0x486860: 'push 0x12',
            0x486870: 'mov eax, dword ptr [edx + 0xa0]',
            0x486876: 'call eax',
            0x585370: 'mov dword ptr [ecx + 4], 1',
            0x58538C: 'call 0x5853a0',
            0x5853C1: 'cmp ecx, dword ptr [eax + 0xc]',
            0x5853EA: 'cmp edx, dword ptr [ecx + 0x20]',
            0x5853F8: 'mov eax, dword ptr [edx + 0x10]',
            0x58543C: 'mov ecx, dword ptr [eax + 0x10]',
            0x963359: 'cmp dword ptr [eax + 0x568], 1',
            0x963372: 'movzx eax, byte ptr [edx + 0x2b8]',
            0x96345A: 'cmp ecx, dword ptr [eax + 0x20]',
            0x96A009: 'cmp dword ptr [eax + 0x568], 1',
            0x96A022: 'movzx eax, byte ptr [edx + 0x2b8]',
            0x96A039: 'movzx eax, byte ptr [edx + 0x2c5]',
            0x96A146: 'and eax, 0x27',
            0x96A14B: 'cmp dword ptr [ebp - 0x2c], 0x80',
            0x96A166: 'cmp ecx, dword ptr [eax + 0x20]',
            0x685F3C: 'movzx ecx, byte ptr [eax + 0x101]',
            0x685F45: 'je 0x68619c',
            0x685F74: 'movzx ecx, byte ptr [eax + 0x68689c]',
            0x685F7B: 'jmp dword ptr [ecx*4 + 0x686840]',
            0x6861C5: 'jmp dword ptr [eax*4 + 0x6868f0]',
            0x686475: 'call 0x696cd0',
            0x696CFA: 'cmp dword ptr [ebp - 8], 0',
            0x696CFE: 'je 0x696d8a',
            0x696D8D: 'mov dword ptr [ecx + 0xf0], 0',
            0x696D9A: 'mov dword ptr [edx + 0xf4], 0',
            0x696DA7: 'mov dword ptr [eax + 0xfc], 0',
            0x696DB4: 'mov dword ptr [ecx + 0xf8], 0',
            0x68A66D: 'call 0xc3b7f0',
            0x68A678: 'mov dword ptr [ecx + 0x160], eax',
            0x68EFEC: 'movzx ecx, byte ptr [eax + 0x100]',
        },
    )
    witnesses(
        c,
        {
            165253: 'a3',
            165259: '608',
            248039: '5)',
            166178: '1564',
            166193: '!sub_581170',
            166201: '1576',
            166217: '!= i[8]',
            166236: '18,',
            278811: 'sub_585360',
            281856: 'a2 + 32',
            283802: 'this + 8',
            283815: '- 4',
            406538: 'sub_696CD0',
            408505: WIDGET,
            411020: '+ 352',
            413248: 'a2[1]',
            734436: '696',
            737382: '0x27',
        },
    )
    require(indexed(c, 0x686840, 18, 0x68689C) == 0x686197 and indexed(c, 0x6868F0, 18) == 0x686469, 'UI5 #18')
    require(string(c, 0x68A662) == WIDGET, 'UI5 pass marks')
    for fn, pcs in [
        (0x486410, (0x486692, 0x4866BE, 0x4866EA, 0x486716, 0x486742, 0x486833)),
        (0x696CD0, (0x696CE9, 0x696D14, 0x696D35, 0x696D56, 0x696D77)),
    ]:
        require(
            sites(c, fn, 0xFE0CC4) == pcs and all(immediate(c, p, 0xFE0CC4, 3) == 4 for p in pcs), 'mark copies'
        )


def cursors(c, record):
    positions = sites(c, 0x6917C0, 0xC41690)[:4]
    draws = sites(c, 0x68EFE0, 0xC41690)
    require(len(draws) == 12, 'four draw groups')
    for i, (key, image, put, pos) in enumerate(
        zip(SLOTS, IMAGES, (0x4865FD, 0x48661F, 0x486641, 0x486654), positions, strict=True)
    ):
        normal = KEYS[key][-2]
        field, screen_field = 1564 + 4 * i, 240 + 4 * i
        take = 0x4CD95B + i * 30
        copy = 0x696D14 + i * 33
        draw = draws[i * 3]
        require(ins(c, put)[1] == 'mov' and f'+ {field:#x}],' in ins(c, put)[2], hx(put))
        require(
            ins(c, take)[2].endswith(f'+ {field:#x}]') and immediate(c, take - 8, 0x541B60) == normal, hx(take)
        )
        require(ins(c, copy, -2)[2] == f'edx, {screen_field:#x}', hx(copy))
        require(all(immediate(c, p, 0xC41690) == image for p in (pos, *draws[i * 3 : i * 3 + 3])), key)
        pc = 0x68A6A1 + 21 * i
        require([immediate(c, pc, 0xC415F0, j) for j in (1, 2)] == [i, i], key)
        record(
            'passing-cursors',
            i + 1,
            key,
            normal,
            field,
            hx(put),
            hx(take),
            screen_field,
            hx(copy),
            image,
            hx(pos),
            hx(draw),
        )
        yield row(i + 1, key, normal, field, hx(put), hx(take), screen_field, image, hx(pos), hx(draw))


def count_alpha(plane, box):
    x, y, w, h = map(int, box.split())
    require(0 <= x < x + w <= len(plane[0]) and 0 <= y < y + h <= len(plane), 'crop out of bounds')
    return sum(a != 0 for line in plane[y : y + h] for a in line[x : x + w])


def crops(sc, record):
    digest = sc.digests[ATLAS]
    require(
        digest == 'aaddbd48becea09682414cd78ebaad1539417628f34a0a3d2095d759e0f59ce8'
        and sc.images[ATLAS] == (512, 512),
        'reviewed pass atlas',
    )
    for path, (index, sha) in SHEETS.items():
        group = panel(sc, path)[WIDGET]
        require(sc.digests[path] == sha and (group.index, group.tag) == (index, 'spritevartexgroup'), path)
        for i, (src, dst, label) in enumerate(
            zip(group.sources, group.targets, ('E', 'Q', '', ''), strict=True)
        ):
            part, file, rect = src
            require((part, file) == ('source', './' + ATLAS) and dst[1] == '0 0 16 22', path)
            x, y, w, h = map(int, rect.split())
            n = count_alpha(sc.alpha[ATLAS], rect)
            require((w, h, n) == (16, 22, 323 if label else 0), 'alpha and visual transcription')
            record('passing-marks', path, index, WIDGET, i, label, ATLAS, rect, dst[1], w * h, n, digest)
            if path == BASE:
                yield row(i, x, y, f'{n}/{w * h}', label or '全透明')


def examples(record):
    for case, kind, mgr, players in [
        ('六人', 1, 0, SIX),
        ('倒序', 1, 0, SIX[::-1]),
        ('M隊別不同', 1, 1, SIX),
        ('另臂', 0, 0, SIX),
        ('第五筆', 1, 0, (1, 4, 3, 5, 2, 11)),
    ]:
        keys = EMPTY
        for key in players:
            team = int(6 <= key <= 10)
            accept = eligible(kind, 1, 0, mgr, key, team, key == 1)
            if accept:
                keys = insert(keys, key)
            record('passing-lists', case, kind, 0, mgr, key, team, int(key == 1), int(accept), *keys)
        yield row(case, kind, mgr, csv(players), csv(keys))
    for case, first in [('雙人', (2, 3)), ('空列', ())]:
        state = Cache()
        for step, (a, q, j, r, ks) in enumerate(
            (
                (1, 1, 0, 1, first),
                (1, 1, 0, 1, (3, 2)),
                (0, 1, 0, 2, ()),
                (1, 0, 0, 2, ()),
                (1, 0, 1, 2, ()),
                (1, 0, 1, 1, (3, 2)),
            ),
            1,
        ):
            prior = state
            state, seq = update(prior, a, q, j, r, ks)
            record(
                'passing-refresh',
                case,
                step,
                a,
                q,
                j,
                r,
                prior.armed,
                csv(prior.keys),
                state.armed,
                csv(state.keys),
                csv(seq),
                len(seq) * 4,
            )


def report(c, sc, record, check):
    verify(c)
    sections = [
        [
            '## 枚舉順序不是離誰最近',
            '',
            '`484EC0` 先呼角色 v63。看 `486410` L166148–166238：需 `5813C0` 且 S24 或 S37。持球角色 C+1444=1、+1560=0 才立旗、清四格重列。`57B3C0/57B3E0 → 585360/5853A0` 從索引 1 掃非空項；沒有在這裡按方向、距離或鍵排序。未填格為 0，**第四格沒有空值測試**。',
            '',
            'C+1384 非零取 `5815A0`（P+32 等於 M+132）且非 `581170`；零則要與自己異隊、異鍵。下例沿用[六人鍵](opening-pairs.md)，假定 1 是自己，6…10 屬隊 1，只有 1 通過 `581170`。末列僅測插入，不是實戰人數或合法鍵。',
            *table('例', 'C+1384', 'M+132', '走訪鍵', 'C+1564…1576'),
            *examples(record),
            '',
            '`+1560` 已立時即使名單改變也不在此重列。離開角色 1、兩道外門仍通過時才落旗；首格非零時清四格。`passing-refresh.tsv` 對照「零人仍立旗」「外門先擋住清除」與只留 S37。**S37 能進建表，不保證進 S24 的按鍵分支。**',
            '',
            '對照另兩張角色表的 C+1384=1 臂：`9632E0` L734431–734489 要 S24、同隊異鍵；`969F90` L737357–737419 接受任一旗，同隊異鍵外還要求 `F & 0x27` 或 F=128。這不是把整個 v63 都視為相同。',
        ],
        [
            '## C 的四格和 G 的四個圖號',
            '',
            '`483E70` 存角色 +1408 的 v152 `541740` 取編號 5；+1408.v40 命令 18 兩次分別是 `48677F`（1 和四鍵，20 B）或 `486876`（0，4 B），均需清之前或填之後首格非零。UI5 `685F30` 在 G+257=0 才由 `686469` 進 `696CD0`：首字為 0 清四欄，否則再取四個 dword。另表 18→`686197`。',
            *table('格', '預設', '通常號', 'C+', '填入', '4CD8B0 取', 'G+', '圖號', 'v73 定位', 'v76 查圖'),
            *cursors(c, record),
            '',
            '`6917C0` 以球員鍵對 G+240…252，先比第一格，從 D+12 一帶取位置做投影。`68EFE0` 要 G+256=0 且相應鍵不為 0 才取圖。`6894B0` L408503–408520 找 `s_vartexture_passmark` 並以 0→0 至 3→3 指定。兩份 [Game BML](opening-hud.md) 的 child 20 / 25 用同圖、同源矩形。',
            *table('圖號', 'x', 'y', '非零 alpha / 像素', '字形'),
            *crops(sc, record),
            '',
            '讀 `ui_game/game_01.png` 的 RGBA8，解 IDAT 與逐行篩選，只計從左上起的 16×22 矩形。字形為核過摘要的人工判讀，不是 OCR。**Z、C 有鍵號與圖號，這兩個裁切卻沒有不透明像素**；不能由預設字形推回使用者的實際按鍵，也不推斷其他介面。',
        ],
    ]
    document('marks', '第一格查 Q，為何畫第 1 號圖？', sections, check)
