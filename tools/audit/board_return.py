"""1016: the active triple and the solution object are read at different points in 512230."""

from itertools import product
from typing import NamedTuple

from board_predict import forecast, query
from board_probe import document
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_curve import show
from jumper_origin import GOAL
from jumper_pool import lookup
from opening_probe import census, slot, string
from passing_probe import CHAR, slots
from passing_ranges import neighbor
from steal_probe import distance, number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'board-return': 'preSelected found tag B1312 fourth eighth B1348 oldTriple inputTriple J20 J32to40 C1737 write1338 write1372 write1432 earlyAward newT',
    'board-record': 'fourth local oldAir B1347 B1348 F kind enabled6A6C v87 try7028 ask40 write1347',
    'board-three': 'delta Q12 L356 distance fourth write1372',
}


def points(d):
    return 3 if single(d) > 6.25 else 2


class Record(NamedTuple):
    v87: bool
    try7028: bool
    ask40: bool
    clear: bool


def check_stats(value, local, air, flag, up, f, kind, enabled=True):
    """None: no original solution. 549CA0+4 assumed present for ask40."""
    gate = bool(value and local and air is not None and not (air or flag or up))
    call = gate and bool(not f or (f & 0x24 or f == 128) and kind == 1)
    return Record(call, call and f in (0, 16, 128), gate, bool(value and flag and enabled))


class Change(NamedTuple):
    value: int
    triple: tuple
    wrote: int | None  # B1372
    target: tuple | None
    award: bool


def apply(old, incoming, fourth, gap, prior, elapsed, q, *, mirror=False, up=False):
    """Use the old object, NOT the triple just copied. None = no write to the specified field."""
    if not fourth:
        return Change(0, old, None, None, False)
    p = forecast(prior, elapsed, q, mirror).result.point if prior is not None else None
    return Change(fourth, incoming, points(gap), p, bool(up))


def find(pool, triple):
    value, sector, index = triple
    return lookup(pool, sector, value, index)


def verify(c):
    slots(c, CHAR, {78: 0x534ED0})
    slot(c, 'Game', 87, 0xA2C180)
    census(c, {0x49DDC0: (0x512947,)})
    reals(c, {0x512652: 6.25, 0x49DEEE: 0.1})
    require(string(c, 0x512716) == 'TipIn', '1016 correction')
    instructions(
        c,
        {
            0x51228E: 'add edx, 0x164',
            0x5122AF: 'call 0x53b4c0',
            0x53B4CF: 'fld dword ptr [ecx + 0x428]',
            0x53B4D5: 'fstp dword ptr [eax + 0x42c]',
            0x53B4F9: 'mov eax, dword ptr [edx + 0xa0]',
            0x53B4FF: 'call eax',
            0x53B504: 'fstp dword ptr [ecx + 0x428]',
            0x53B51E: 'call 0xb3bac0',
            0x53B526: 'add ecx, 0x448',
            0x53B52E: 'mov dword ptr [ecx], edx',
            0x53B533: 'mov dword ptr [ecx + 4], edx',
            0x53B539: 'mov dword ptr [ecx + 8], eax',
            0x51233B: 'cmp dword ptr [ebp + 0x10], 0',
            0x51233F: 'je 0x5127f7',
            0x51234B: 'call 0x53a3d0',
            0x512356: 'mov byte ptr [eax + 0x6c9], 1',
            0x512365: 'fstp dword ptr [ecx + 0x858]',
            0x512371: 'mov byte ptr [edx + 0x85c], 1',
            0x512384: 'mov edx, dword ptr [ebp + 0x20]',
            0x512387: 'mov dword ptr [ecx + 0x550], edx',
            0x512399: 'mov edx, dword ptr [ebp + 0x24]',
            0x51239C: 'mov dword ptr [ecx + 0x554], edx',
            0x5123AE: 'mov edx, dword ptr [ebp + 0x28]',
            0x5123B1: 'mov dword ptr [ecx + 0x558], edx',
            0x5123C3: 'cmp dword ptr [ecx + 0x518], 0',
            0x5123CA: 'je 0x512567',
            0x5123DA: 'call 0x5813c0',
            0x5123E4: 'je 0x512567',
            0x5123FC: 'call 0x5ded00',
            0x512406: 'jne 0x512567',
            0x512418: 'movzx eax, byte ptr [edx + 0x543]',
            0x512421: 'jne 0x512567',
            0x512433: 'movzx eax, byte ptr [edx + 0x544]',
            0x51243C: 'jne 0x512567',
            0x512473: 'cmp dword ptr [edx + 0xc], 0',
            0x512477: 'jne 0x5124ec',
            0x5124E2: 'mov eax, dword ptr [edx + 0x15c]',
            0x5124E8: 'call eax',
            0x5124F2: 'and edx, 0x24',
            0x5124F5: 'jne 0x512503',
            0x5124FA: 'cmp dword ptr [eax + 0xc], 0x80',
            0x512501: 'jne 0x512534',
            0x512509: 'cmp dword ptr [ecx + 0x568], 1',
            0x512510: 'jne 0x512534',
            0x51252C: 'mov eax, dword ptr [edx + 0x15c]',
            0x512532: 'call eax',
            0x512545: 'cmp dword ptr [ebp - 0x68], 0',
            0x512549: 'je 0x512567',
            0x51254B: 'push 0x28',
            0x512554: 'call 0x438e30',
            0x512559: 'push 0x12',
            0x512562: 'call 0x5def40',
            0x512567: 'cmp dword ptr [0x11b6a6c], 0',
            0x51256E: 'je 0x512604',
            0x512580: 'movzx edx, byte ptr [ecx + 0x543]',
            0x512589: 'je 0x512604',
            0x5125BC: 'call 0xa2c280',
            0x5125EC: 'call 0xa15380',
            0x5125FD: 'mov byte ptr [eax + 0x543], 0',
            0xA2C1D4: 'cmp dword ptr [edx + 0xc], 0',
            0xA2C1DD: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA2C1E6: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA2C22F: 'push 0x1b74',
            0xA2C234: 'call 0xc6e600',
        },
    )
    instructions(
        c,
        {
            0x512609: 'mov edx, dword ptr [ebp + 0x14]',
            0x51260E: 'mov eax, dword ptr [ebp + 0x18]',
            0x512614: 'mov edx, dword ptr [ebp + 0x1c]',
            0x512626: 'add ecx, 0x164',
            0x512647: 'call 0x53a560',
            0x51264C: 'fstp dword ptr [ebp - 0x1c]',
            0x51264F: 'fld dword ptr [ebp - 0x1c]',
            0x512652: 'fcomp qword ptr [0x107e430]',
            0x512658: 'fnstsw ax',
            0x51265A: 'test ah, 0x41',
            0x51265D: 'jp 0x512677',
            0x51266B: 'mov dword ptr [eax + 0x55c], 2',
            0x512675: 'jmp 0x51268d',
            0x512683: 'mov dword ptr [edx + 0x55c], 3',
            0x512699: 'mov byte ptr [ecx + 0x53a], 0',
            0x5126A6: 'mov eax, dword ptr [ebp + 0x10]',
            0x5126A9: 'mov dword ptr [edx + 0x6d4], eax',
            0x5126BB: 'mov eax, dword ptr [edx + 0x5dc]',
            0x5126C1: 'mov dword ptr [ecx + 0x5d8], eax',
            0x5126D3: 'mov al, byte ptr [edx + 0x5e5]',
            0x5126D9: 'mov byte ptr [ecx + 0x5e4], al',
            0x5126E5: 'mov edx, dword ptr [ebp + 8]',
            0x5126E8: 'mov dword ptr [ecx + 0x5dc], edx',
            0x5126F4: 'mov cl, byte ptr [ebp + 0xc]',
            0x5126F7: 'mov byte ptr [eax + 0x5e5], cl',
            0x512709: 'cmp dword ptr [eax + 0x518], 0',
            0x512710: 'je 0x5127c3',
            0x512716: 'push 0x107f3a8',
            0x512745: 'push 1',
            0x512747: 'push 0x10',
            0x51274F: 'call 0x534cf0',
            0x512754: 'fstp dword ptr [ebp - 0x2c]',
            0x51276A: 'mov ecx, dword ptr [edx + 0x518]',
            0x512770: 'call 0x5de810',
            0x512775: 'fstp dword ptr [ebp - 0x28]',
            0x51277E: 'add eax, 0x598',
            0x512784: 'fld dword ptr [ebp - 0x28]',
            0x512793: 'fadd qword ptr [edx + 0x520]',
            0x512799: 'fadd dword ptr [ebp - 0x2c]',
            0x51279C: 'fstp dword ptr [ebp - 0xbc]',
            0x5127A2: 'fld dword ptr [ebp - 0xbc]',
            0x5127A9: 'fstp dword ptr [esp]',
            0x5127B8: 'mov ecx, dword ptr [ecx + 0x518]',
            0x5127BE: 'call 0x5de030',
            0x5127CF: 'movzx ecx, byte ptr [eax + 0x544]',
            0x5127D8: 'je 0x5127f2',
            0x5127ED: 'call 0x4d6650',
            0x5127F2: 'jmp 0x5128e7',
            0x51288F: 'mov dword ptr [ecx + 0x6d4], 0',
            0x5128A5: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x5128AB: 'mov dword ptr [edx + 0x5d8], ecx',
            0x5128BD: 'mov cl, byte ptr [eax + 0x5e5]',
            0x5128C3: 'mov byte ptr [edx + 0x5e4], cl',
            0x5128CF: 'mov eax, dword ptr [ebp + 8]',
            0x5128D2: 'mov dword ptr [edx + 0x5dc], eax',
            0x5128DE: 'mov dl, byte ptr [ebp + 0xc]',
            0x5128E1: 'mov byte ptr [ecx + 0x5e5], dl',
            0x512947: 'call 0x49ddc0',
        },
    )
    instructions(
        c,
        {
            0x49DE09: 'call 0x49b630',
            0x49DE18: 'mov edx, dword ptr [ecx + 0x5d8]',
            0x49DE1E: 'mov dword ptr [ebp - 0x4c], edx',
            0x49DE24: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x49DE2A: 'mov dword ptr [ebp - 0x48], ecx',
            0x49DE30: 'mov al, byte ptr [edx + 0x5e4]',
            0x49DE36: 'mov byte ptr [ebp - 0x40], al',
            0x49DE3C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x49DE42: 'mov byte ptr [ebp - 0x3f], dl',
            0x49DE45: 'fldz',
            0x49DE47: 'fstp dword ptr [ebp - 0x1c]',
            0x49DE4D: 'mov ecx, dword ptr [eax + 0x6d4]',
            0x49DE53: 'mov dword ptr [ebp - 0x38], ecx',
            0x49DE59: 'mov eax, dword ptr [edx + 0x5d0]',
            0x49DE5F: 'mov ecx, dword ptr [eax + 0x550]',
            0x49DE65: 'mov dword ptr [ebp - 0x2c], ecx',
            0x49DE68: 'mov edx, dword ptr [ebp - 0x74]',
            0x49DE6B: 'mov eax, dword ptr [edx + 0x5d0]',
            0x49DE71: 'mov ecx, dword ptr [eax + 0x554]',
            0x49DE77: 'mov dword ptr [ebp - 0x28], ecx',
            0x49DE7A: 'mov edx, dword ptr [ebp - 0x74]',
            0x49DE7D: 'mov eax, dword ptr [edx + 0x5d0]',
            0x49DE83: 'mov ecx, dword ptr [eax + 0x558]',
            0x49DE89: 'mov dword ptr [ebp - 0x24], ecx',
            0x49DE95: 'mov ecx, dword ptr [eax + 0x558]',
            0x49DE9B: 'push ecx',
            0x49DEA5: 'mov ecx, dword ptr [eax + 0x550]',
            0x49DEAB: 'push ecx',
            0x49DEB5: 'mov ecx, dword ptr [eax + 0x554]',
            0x49DEBB: 'push ecx',
            0x49DED0: 'mov eax, dword ptr [edx + 0x48]',
            0x49DED3: 'call eax',
            0x49DED7: 'call 0x5542e0',
            0x49DEE5: 'mov dword ptr [edx + 0x518], eax',
            0x49DEEB: 'push 0',
            0x49DEEE: 'fld dword ptr [0x1079ee4]',
            0x49DEF8: 'fld1',
            0x49DF00: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x49DF0B: 'mov eax, dword ptr [edx + 0x5dc]',
            0x49DF1A: 'mov eax, dword ptr [edx + 0x138]',
            0x49DF20: 'call eax',
            0x49DF22: 'lea ecx, [ebp - 0x4c]',
            0x49DF29: 'add ecx, 0x4d0',
            0x49DF2F: 'call 0x5493e0',
        },
    )
    witnesses(
        c,
        {
            226692: 'sub_53B4C0(',
            226694: '*(_DWORD *)(*(_DWORD *)(this + 1484) + 356),',
            226706: 'if ( a4 != 0 )',
            226708: 'sub_53A3D0(this);',
            226709: '*(_BYTE *)(this + 1737) = 1;',
            226712: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) = a8;',
            226713: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1364) = a9;',
            226714: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1368) = a10;',
            226717: '|| unknown_libname_164(*(_BYTE **)(*(_DWORD *)(this + 1488) + 1304)) != 0',
            226719: '|| *(_BYTE *)(*(_DWORD *)(this + 1488) + 1348) != 0 )',
            226722: 'A6C != 0 && *(_BYTE *)(*(_DWORD *)(this + 1488) + 1347) != 0 )',
            226729: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1347) = 0;',
            226739: 'if ( (float)0.0 > 6.25 )',
            226740: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1372) = 3;',
            226742: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1372) = 2;',
            226744: '*(_DWORD *)(this + 1748) = a4;',
            226753: 'v21 = sub_534CF0((int *)this, 16, 1u, *v16);',
            226756: 'v15 = v22 + *(double *)(*(_DWORD *)(this + 1488) + 1312) + v21;',
            226757: '(_DWORD *)(this + 1488) + 1304), v15, (float *)(this + 1432));',
            226760: 'sub_4D6650(this, *(_DWORD **)(this + 1256));',
            226773: 'sub_438E30(v10, 40);',
            226775: 'sub_5DEF40(v11, 18);',
            226795: '*(_DWORD *)(this + 1748) = 0;',
            226808: 'return sub_49DDC0((_DWORD **)this, 0);',
            175382: 'v14 = *(_DWORD *)(*(_DWORD *)(v7 + 1488) + 1360);',
            175383: 'v15 = *(_DWORD *)(*(_DWORD *)(v7 + 1488) + 1364);',
            175384: 'v16 = *(_DWORD *)(*(_DWORD *)(v7 + 1488) + 1368);',
            175391: ', _DWORD))(MEMORY[0] + 312))(0, MEMORY[0x5DC], MEMORY[0x5E5]);',
            827533: ', *(_DWORD *)(v5 + 12) == 16) || *(_DWORD *)(v5 + 12) == 128 )',
            827537: 'result = sub_C6E600(7028, 0, v3);',
        },
    )


def report(c, board_clips, pool, record, check):
    verify(c)
    for fields in product(
        range(2), range(2), (None, 0, 1), range(2), range(2), (0, 4, 16, 32, 128), range(2), range(2)
    ):
        record('board-record', *fields, *map(int, check_stats(*fields)))
    for delta, reply in product((-1, 0, 1), range(2)):
        point = (GOAL[0] - neighbor(6.25, delta), 0, 0)
        gap = distance(GOAL, point)
        record('board-three', delta, fmt(point), fmt(GOAL), number(gap), reply, points(gap) if reply else None)
    rows = table('先寫三欄', '第四值', '原三欄', 'J+20', 'J+32,36,40', '寫 +1432', '換入解 T')
    original = (0, 13, 0)
    for pre, found, tag, elapsed, v, sign, up in product(
        range(2), range(2), 'MF', (0.125, 0.25), range(2), range(2), range(2)
    ):
        new = (10000 * sign, 0, 0)
        a = new if pre else original
        old = find(pool, original) if found else None
        b = apply(a, new, v, 1.25, old, elapsed, query(board_clips, tag), up=up)
        fresh = find(pool, b.triple)
        require(fresh is not None, 'history lookup')
        t = number(single(fresh.duration))
        record(
            'board-return',
            pre,
            found,
            tag,
            elapsed,
            v,
            new[0],
            up,
            csv(a),
            csv(new),
            v,
            csv(b.triple),
            1 if v else None,
            0 if v else None,
            b.wrote,
            show(b.target),
            int(b.award),
            t,
        )
        if found and tag == 'M' and sign and not up and elapsed == 0.125:
            rows.append(row(pre, v, csv(a), v, csv(b.triple), show(b.target) or '—', t))
    document(
        'return',
        '回 0 也換解：三欄不一定來自這次回覆',
        [
            [
                '## `A18C42 → 512230`',
                '',
                '[先讀 1016](board-relay.md)，表內給 18:13、第八至十欄 `10000,0,0`，第 4 欄另試 0／1。另給正側、原指標仍指 13 fail 0、B+1312=.125，人物 M，給定沒有其他寫者。**先寫**指在此之前已把 B+1360、1364、1368 改成本次三欄，例如本機 [512960](board-finish.md)。另一個對照保留原值。',
                *rows,
                '',
                '1. 先 `5122AF → 53B4C0` 對 L+356 問 v40，存 +1064，改 +1096 起三值。`51233B` 分第四值。**非零**先重設[出手欄](jumper-release.md)，再置 C+1737，覆寫 B 的三欄。`51266B / 683` 寫 +1372，清 +1338。',
                '2. 非零且 **B+1304 有舊解**，`51274F` 用 **16:1 的 TipIn** 再算 `f(舊 T+B[+1312]+Q)`，`5127BE` 對舊解取樣到 C+1432。不是用剛寫的三欄、[第七欄](board-follow.md)或新的 ShootOut。B+1348 非零，在 `5127ED` 另可[立即授球](board-release.md)。',
                '3. **零**不做以上三欄與 +1432 的更新，但兩臂都寫 +1748、備份並改組號。`49DDC0` 的 J+20 取 +1748，+32/36/40 取**此時** B 的三欄。`49DED7 → 5542E0` 照 36、32、40 對應順序取解，存回 **B+1304**。`49DF20` 交 [v78](board-origin.md)，`49DF2F` 交 J；不是 C 行 175391 的 `MEMORY[0]`。兩個回 0 都有動作，卻可能換入不同解。',
                '4. `board-return` 另換舊指標有無、舊秒、名單、B+1348。J+20 和 B+1360 分開讀；本次置 1737、清 1338、寫 1372 與 1432 的欄位留空均表示**未寫**。',
            ],
            [
                '## 兩分、三分和另一個 7 字頭',
                '',
                '* `board-three`：`512647 → 53A560` 的兩點是 **L+356、Q+12**。量 XZ，不是量 +1432 或拿 Q+12 覆寫 C+1212。`51264C` 存距，`512652` 對 **6.25**，大於才寫 3，恰等寫 2。C 行 226739 的 `0.0 > 6.25` 不能用。',
                '* `board-record`：第四值非零，舊解在、本機、非 air、B+1347/48 都零才查。F=0 或 ((F&24h 非零或 F=128) 且 kind=1) 呼 L.v87。Game 的 `A2C180` 再限 F=0、16、128 才到 `A2C234` 的 7028；所以 F=4 即使進去也不同。另給物件在會查 40。6A6C 開清 +1347 是分開的判斷。這都不是[離手的 v86](board-release.md)。',
            ],
        ],
        check,
    )
