"""6600. Team (not a player key) crosses this boundary. Distinguish v40's discarded angle from v50."""

from itertools import product
from math import pi
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_formation import call
from opening_probe import compact, document, sites, slot
from opening_vectors import constants, value

TABLES = {
    'opening-full-side': 'code flag252 team1564 lookupVA argument headerTeam write188 before6612',
    'opening-full': 'code flag6A6C team P32 P937 source negate first v68 referenceOff v40 anglePiOver2 v50 jumpCall write928 write604C',
    'opening-full-example': 'code headerTeam key P32 P937 offset sourceXYZ applyXYZ first referenceOff v40Input anglePiOver2',
    'opening-full-end': 'code notice2Bytes v21 callSlot phase128 extraCommands clear908 turn commands',
}
FN = 0xA31CB0
CODES = tuple(range(14))


class Group(NamedTuple):
    codes: tuple
    base: int
    ref: int
    first_move: int
    other_move: int
    compare: int
    set_zero: int | None = None
    set_one: int | None = None


GROUPS = (
    Group((6,), 840, 840, 0xA31F2B, 0xA31F6C, 0xA31FA9),
    Group((9, 11), 864, 876, 0xA321FD, 0xA32295, 0xA322D2, 0xA3222C, 0xA32254),
    Group((7, 10, 12), 864, 864, 0xA3252F, 0xA325C7, 0xA32604, 0xA3255E, 0xA32586),
    Group((5, 8), 852, 852, 0xA3273F, 0xA327EB, 0xA32828, 0xA32782, 0xA327AA),
)


def group(code):
    return next((x for x in GROUPS if code in x.codes), None)


def side(code, pending, team1564):
    """Assumes the lookups and record accesses in the arm succeed."""
    if code in (0, 1, 5, 8):
        team = int(code >= 5)
        return (
            {0: 'A461B7', 1: 'A461B7', 5: 'A4629E', 8: 'A463BB'}[code],
            1 - team,
            team,
            int(not pending),
            team,
        )
    if code in (7, 9, 10, 11, 12):
        return ('A464D9' if code == 7 else 'A465D9' if code in (9, 11) else 'A466F1'), 'H+1564', team1564, 1, 0
    return None, None, 0, 0, 0


def spot(code, jump, team, own, marked):
    g = group(code)
    if not g or (jump and code in (5, 8)):
        return None
    first = int(bool(marked and own == team))
    return (
        g.base + 48 * int(own != team),
        int(g.base == 864 and team != 0),
        first,
        None if first else g.ref,
        (1 if team else 3) if first and g.set_zero else None,
    )


def ending(code):
    if code == 2:
        return None, 21, None, 2, None, 0, 0, None
    extra = {5: (9, 2, '7', 1), 8: (8, 4, '30,7', 0)}.get(code, (None, 2, None, int(code in (6, 7, 10))))
    return (4 if code == 6 else None), 21, *extra, 1, '3,2'


def verify(c):
    for v, target in ((92, FN), (21, 0xA14910), (9, 0xA0F5F0), (8, 0xA0F4D0)):
        slot(c, 'Game', v, target)
    require(sites(c, FN, 0xA0E5C0) == (0xA32664,) and sites(c, FN, 0xA17310) == (0xA32A59,), '6600 turn')
    require([c.u32(0x1082624 + 4 * k) for k in (40, 50, 68)] == [0x47CCC0, 0x47CAD0, 0x52C940], 'C slots')
    instructions(
        c,
        {
            0xA46154: 'mov dword ptr [ebp - 0x4020], 0',
            0xA46176: 'cmp dword ptr [ebp + 8], 0',
            0xA4617A: 'je 0xa46186',
            0xA4617C: 'cmp dword ptr [ebp + 8], 1',
            0xA46180: 'jne 0xa46263',
            0xA461A5: 'mov dword ptr [ebp - 0x4020], 0',
            0xA461AF: 'push 1',
            0xA461B7: 'call 0x580ba0',
            0xA46232: 'movzx edx, byte ptr [ecx + 0xfc]',
            0xA4623B: 'jne 0xa4625e',
            0xA46258: 'mov dword ptr [ecx + 0xbc], eax',
            0xA46263: 'cmp dword ptr [ebp + 8], 5',
            0xA46267: 'jne 0xa46380',
            0xA4628C: 'mov dword ptr [ebp - 0x4020], 1',
            0xA46296: 'push 0',
            0xA4629E: 'call 0x580ba0',
            0xA46319: 'movzx edx, byte ptr [ecx + 0xfc]',
            0xA46322: 'jne 0xa46345',
            0xA4633F: 'mov dword ptr [ecx + 0xbc], eax',
            0xA46364: 'call 0xa48700',
            0xA46380: 'cmp dword ptr [ebp + 8], 8',
            0xA46384: 'jne 0xa4649d',
            0xA463A9: 'mov dword ptr [ebp - 0x4020], 1',
            0xA463B3: 'push 0',
            0xA463BB: 'call 0x580ba0',
            0xA46436: 'movzx edx, byte ptr [ecx + 0xfc]',
            0xA4643F: 'jne 0xa46462',
            0xA4645C: 'mov dword ptr [ecx + 0xbc], eax',
            0xA46481: 'call 0xa48700',
            0xA4649D: 'cmp dword ptr [ebp + 8], 7',
            0xA464A1: 'jne 0xa46597',
            0xA464CC: 'mov edx, dword ptr [ecx + 0x61c]',
            0xA464D9: 'call 0x57b2b0',
            0xA464EA: 'mov ecx, dword ptr [eax + 0x20]',
            0xA464ED: 'mov dword ptr [ebp - 0x4020], ecx',
            0xA4658C: 'mov dword ptr [edx + 0xbc], eax',
            0xA46597: 'cmp dword ptr [ebp + 8], 0xb',
            0xA4659D: 'cmp dword ptr [ebp + 8], 9',
            0xA465CC: 'mov edx, dword ptr [ecx + 0x61c]',
            0xA465D9: 'call 0x57b2b0',
            0xA465E4: 'cmp dword ptr [ebp - 0xc0c0], 0',
            0xA465EB: 'je 0xa465fc',
            0xA465F3: 'mov ecx, dword ptr [eax + 0x20]',
            0xA465F6: 'mov dword ptr [ebp - 0x4020], ecx',
            0xA4669E: 'mov dword ptr [edx + 0xbc], eax',
            0xA466A9: 'cmp dword ptr [ebp + 8], 7',
            0xA466AF: 'cmp dword ptr [ebp + 8], 0xa',
            0xA466B5: 'cmp dword ptr [ebp + 8], 0xc',
            0xA466B9: 'jne 0xa467aa',
            0xA466E4: 'mov edx, dword ptr [ecx + 0x61c]',
            0xA466F1: 'call 0x57b2b0',
            0xA46702: 'mov ecx, dword ptr [eax + 0x20]',
            0xA46705: 'mov dword ptr [ebp - 0x4020], ecx',
            0xA467A4: 'mov dword ptr [edx + 0xbc], eax',
            0xA48735: 'mov byte ptr [0x11b6083], 0',
            0xA4873E: 'fstp dword ptr [0x11b6094]',
            0xA48744: 'push 0x19d4',
            0xA4874F: 'call 0xc6f3e0',
            0xA4876A: 'call 0xa57890',
            0x580BCE: 'call 0x585360',
            0x580BE4: 'call 0x5853a0',
            0x580BF8: 'cmp eax, dword ptr [edx + 0x20]',
            0x580BFB: 'jne 0x580bff',
            0x580C02: 'movzx edx, byte ptr [ecx + 0x3a9]',
            0x580C0B: 'je 0x580c12',
            0x580C14: 'xor eax, eax',
        },
    )
    instructions(
        c,
        {
            0xA31DBF: 'cmp dword ptr [ebp - 0x201c], 0',
            0xA31DC6: 'jne 0xa31ddd',
            0xA31DC8: 'push 1',
            0xA31DD0: 'call 0x580ba0',
            0xA31DDD: 'push 0',
            0xA31DE5: 'call 0x580ba0',
            0xA31E22: 'call 0x57b3c0',
            0xA31E3C: 'call 0x57b3e0',
            0xA31E4E: 'je 0xa3283b',
            0xA31E54: 'cmp dword ptr [ebp - 0x2034], 6',
            0xA31E5B: 'jne 0xa31fb2',
            0xA31E6A: 'cmp eax, dword ptr [ebp - 0x201c]',
            0xA31E70: 'jne 0xa31e9a',
            0xA31E78: 'add ecx, 0x348',
            0xA31EA0: 'add edx, 0x378',
            0xA31EC6: 'movzx ecx, byte ptr [eax + 0x3a9]',
            0xA31ECF: 'je 0xa31f2f',
            0xA31EDA: 'cmp eax, dword ptr [ebp - 0x201c]',
            0xA31EE0: 'jne 0xa31f2f',
            0xA31EEA: 'mov dword ptr [ebp - 0x2030], edx',
            0xA31F0F: 'push 1',
            0xA31F4E: 'push 0',
            0xA31F74: 'add ecx, 0x348',
            0xA31FB2: 'cmp dword ptr [ebp - 0x2034], 0xb',
            0xA31FBB: 'cmp dword ptr [ebp - 0x2034], 9',
            0xA31FEB: 'call 0xb7e8c0',
            0xA31FF9: 'cmp edx, dword ptr [ebp - 0x201c]',
            0xA31FFF: 'jne 0xa320c9',
            0xA32005: 'cmp dword ptr [ebp - 0x201c], 0',
            0xA3200C: 'jne 0xa32038',
            0xA32014: 'add eax, 0x360',
            0xA3203E: 'add ecx, 0x360',
            0xA32052: 'fchs',
            0xA32063: 'fchs',
            0xA32074: 'fchs',
            0xA320C9: 'cmp dword ptr [ebp - 0x201c], 0',
            0xA320D0: 'jne 0xa320fd',
            0xA320D8: 'add edx, 0x390',
            0xA32103: 'add eax, 0x390',
            0xA32116: 'fchs',
            0xA32127: 'fchs',
            0xA32138: 'fchs',
            0xA3218E: 'movzx edx, byte ptr [ecx + 0x3a9]',
            0xA321A6: 'cmp ecx, dword ptr [ebp - 0x201c]',
            0xA321BA: 'mov dword ptr [ebp - 0x2030], eax',
            0xA321DF: 'push 1',
            0xA321FF: 'cmp dword ptr [ebp - 0x201c], 0',
            0xA32206: 'jne 0xa32230',
            0xA32209: 'fld dword ptr [0x107ed00]',
            0xA32231: 'fld dword ptr [0x107ab10]',
            0xA32277: 'push 0',
            0xA3229D: 'add ecx, 0x36c',
            0xA322DB: 'cmp dword ptr [ebp - 0x2034], 7',
            0xA322E4: 'cmp dword ptr [ebp - 0x2034], 0xa',
            0xA322ED: 'cmp dword ptr [ebp - 0x2034], 0xc',
            0xA3231D: 'call 0xb7e8c0',
            0xA3232B: 'cmp edx, dword ptr [ebp - 0x201c]',
            0xA32331: 'jne 0xa323fb',
            0xA32337: 'cmp dword ptr [ebp - 0x201c], 0',
            0xA3233E: 'jne 0xa3236a',
            0xA32346: 'add eax, 0x360',
            0xA32370: 'add ecx, 0x360',
            0xA32384: 'fchs',
            0xA32395: 'fchs',
            0xA323A6: 'fchs',
            0xA323FB: 'cmp dword ptr [ebp - 0x201c], 0',
            0xA32402: 'jne 0xa3242f',
            0xA3240A: 'add edx, 0x390',
            0xA32435: 'add eax, 0x390',
            0xA32448: 'fchs',
            0xA32459: 'fchs',
            0xA3246A: 'fchs',
            0xA324C0: 'movzx edx, byte ptr [ecx + 0x3a9]',
            0xA324D8: 'cmp ecx, dword ptr [ebp - 0x201c]',
            0xA324EC: 'mov dword ptr [ebp - 0x2030], eax',
            0xA32511: 'push 1',
            0xA32531: 'cmp dword ptr [ebp - 0x201c], 0',
            0xA32538: 'jne 0xa32562',
            0xA3253B: 'fld dword ptr [0x107ed00]',
            0xA32563: 'fld dword ptr [0x107ab10]',
            0xA325A9: 'push 0',
            0xA325CF: 'add ecx, 0x360',
            0xA32608: 'mov dword ptr [0x11b604c], 3',
            0xA32617: 'cmp dword ptr [ebp - 0x2034], 8',
            0xA32620: 'cmp dword ptr [ebp - 0x2034], 5',
            0xA32627: 'jne 0xa32836',
            0xA32650: 'call 0xb7e8c0',
            0xA32655: 'cmp dword ptr [0x11b6a6c], 0',
            0xA3265C: 'je 0xa3266e',
            0xA32664: 'call 0xa0e5c0',
            0xA32669: 'jmp 0xa3282c',
            0xA32677: 'cmp edx, dword ptr [ebp - 0x201c]',
            0xA3267D: 'jne 0xa326a6',
            0xA32685: 'add eax, 0x354',
            0xA326AC: 'add ecx, 0x384',
            0xA326D2: 'movzx eax, byte ptr [edx + 0x3a9]',
            0xA326EA: 'cmp edx, dword ptr [ebp - 0x201c]',
            0xA326FE: 'mov dword ptr [ebp - 0x2030], ecx',
            0xA32723: 'push 1',
            0xA3274D: 'mov dword ptr [ecx + 0x3a0], edx',
            0xA32753: 'cmp dword ptr [ebp - 0x201c], 0',
            0xA3275D: 'fld dword ptr [0x107ed00]',
            0xA32787: 'fld dword ptr [0x107ab10]',
            0xA327CD: 'push 0',
            0xA327F3: 'add ecx, 0x354',
            0xA3282C: 'mov dword ptr [0x11b604c], 3',
            0xA32836: 'jmp 0xa31e2f',
            0x47CCCF: 'fsubr dword ptr [eax + 0x4bc]',
            0x47CCDE: 'fsubr dword ptr [ecx + 0x4c4]',
            0x47CCF9: 'call 0xfe0ea4',
        },
    )
    instructions(
        c,
        {
            0xA32841: 'call 0x580b80',
            0xA32892: 'mov dword ptr [ebp - 0x203c], ecx',
            0xA32898: 'push 4',
            0xA328A8: 'call 0xfe0cc4',
            0xA328B6: 'add ecx, 4',
            0xA328CD: 'mov edx, dword ptr [eax + 0x54]',
            0xA328D0: 'call edx',
            0xA328DE: 'mov dword ptr [eax + 0x390], ecx',
            0xA328E4: 'cmp dword ptr [ebp - 0x2034], 6',
            0xA328F9: 'sub edx, eax',
            0xA32903: 'push 2',
            0xA32916: 'call edx',
            0xA32920: 'fstp dword ptr [eax + 0x38c]',
            0xA3292B: 'cmp dword ptr [ebp - 0x2034], 7',
            0xA3293C: 'fstp dword ptr [ecx + 0x38c]',
            0xA32947: 'cmp dword ptr [ebp - 0x2034], 0xc',
            0xA32950: 'jmp 0xa329e8',
            0xA32955: 'cmp dword ptr [ebp - 0x2034], 0xa',
            0xA32966: 'fstp dword ptr [edx + 0x38c]',
            0xA3296E: 'cmp dword ptr [ebp - 0x2034], 2',
            0xA32977: 'call 0xa577f0',
            0xA32989: 'movzx edx, byte ptr [ecx + 0x36f]',
            0xA3299A: 'call 0xa37cd0',
            0xA3299F: 'jmp 0xa32a76',
            0xA329A6: 'cmp dword ptr [ebp - 0x2034], 5',
            0xA329B1: 'push 5',
            0xA329C1: 'mov eax, dword ptr [edx + 0x24]',
            0xA329C4: 'call eax',
            0xA329C8: 'cmp dword ptr [ebp - 0x2034], 8',
            0xA329D3: 'push 8',
            0xA329E3: 'mov eax, dword ptr [edx + 0x20]',
            0xA329E6: 'call eax',
            0xA32A17: 'push 5',
            0xA32A38: 'push 3',
            0xA32A42: 'mov edx, dword ptr [eax + 0xa0]',
            0xA32A48: 'call edx',
            0xA32A4C: 'mov eax, dword ptr [ebp - 0x2030]',
            0xA32A59: 'call 0xa17310',
            0xA32A64: 'push 2',
            0xA32A6E: 'mov edx, dword ptr [eax + 0xa0]',
            0xA32A74: 'call edx',
            0xA0F537: 'push 0x1e',
            0xA0F547: 'call eax',
            0xA0F593: 'push 7',
            0xA0F5A3: 'call edx',
            0xA0F5AB: 'mov dword ptr [eax + 0x80], 4',
            0xA0F5D8: 'call 0x59e9f0',
            0xA0F6C9: 'mov dword ptr [eax + 0x390], ecx',
            0xA0F6E6: 'fstp dword ptr [ecx + 0x38c]',
            0xA0F98F: 'call 0x5d7a60',
            0xA0F99A: 'mov dword ptr [ecx + 0x80], 2',
        },
    )
    code = c.asm(FN)
    index = {pc: i for i, (pc, _, _) in enumerate(code)}
    for g in GROUPS:
        for slot_no, pc in (
            (68, g.first_move),
            (68, g.other_move),
            (40, g.compare),
            (50, g.set_zero),
            (50, g.set_one),
        ):
            if pc is None:
                continue
            i = index[pc]
            require(
                code[i - 1][2].endswith(f'+ {slot_no * 4:#x}]') and call(code, i - 1) == pc, 'C virtual slot'
            )
            if slot_no == 40:
                require(code[i + 1][1:] == ('fstp', 'st(0)'), 'discard v40 result')
            if slot_no == 50:
                (fld,) = [ins for ins in code[i - 11 : i] if ins[1] == 'fld']
                require(value(c, fld)[0] == single((3 if pc == g.set_zero else 1) * pi / 2), 'angle by team')
    require(
        [p for p, _, s in code if 'ebp - 0x2030]' in s] == [0xA31EEA, 0xA321BA, 0xA324EC, 0xA326FE, 0xA32A4C],
        'v41 four direct stores and one use',
    )
    witnesses(
        c,
        {
            838915: '580BA0',
            838921: '252',
            838924: '188',
            838928: 'A48700',
            838935: '580BA0',
            838941: '252',
            838944: '188',
            838948: 'A48700',
            838954: '1564',
            838961: '188',
            838966: '1564',
            838967: 'v7 != 0',
            838968: '32',
            838976: '188',
            838981: '1564',
            838988: '188',
            838998: '580BA0',
            839004: '252',
            839007: '188',
            839772: '6083',
            839773: '6094',
            839774: '6612',
            281528: '937',
            829975: 'int v39; // [esp+E4h] [ebp-2030h]',
            829999: '580BA0',
            830001: '580BA0',
            830006: '57B3C0',
            830010: 'case 6',
            830023: '937',
            830043: 'v35[210],',
            830056: '864',
            830072: '912',
            830085: '937',
            830109: 'v35[219],',
            830123: '864',
            830139: '912',
            830152: '937',
            830176: 'v35[216],',
            830180: '604C',
            830188: 'A0E5C0',
            830194: '852',
            830200: '900',
            830204: '937',
            830213: '928',
            830229: 'v35[213],',
            830234: '604C',
            830245: '+ 84)',
            830246: '912',
            830250: '(*(_DWORD *)v40 + 4))(v40, 2, &v45, (_BYTE *)v36 - (_BYTE *)&v45);',
            830256: '(*(void (__thiscall **)(int, int, int *, int))(*(_DWORD *)v48 + 160))(v48, 3, &v41, 4);',
            830257: 'sub_A17310(this, v39, -1);',
            830258: '(*(_DWORD *)v48 + 160))(v48, 2, v47, 4);',
            830268: '!= 2',
            830272: '+ 36)',
            830276: '+ 32)',
            830282: 'A37CD0',
            815050: '30',
            815053: ', 7,',
            815054: '128',
            161717: 'atan2',
        },
    )


def host(record):
    lines = [
        '## 誰決定隊別',
        '',
        'Host `A46110` 的第 3 欄**不是鍵**。假定查人成功。前兩種取 `580BA0`，參數是**排除隊**，列舉第一位不同隊且 +937 非零者。其餘查 H+1564 所指的球員，或沿用初值 0。',
        *table('碼', 'H+252', 'H+1564 的隊', '查人', '參數', '第 3 欄', '寫 188', '先建 6612'),
    ]
    for code, pending, team in product(CODES, range(2), range(2)):
        rec = (code, pending, team, *side(code, pending, team))
        record('opening-full-side', *rec)
        if team and (not pending or code in (5, 7)) and code in (1, 2, 5, 6, 7, 8, 9, 10):
            lines.append(row(*rec))
    lines += [
        '',
        '5、8 在 `A46364 / A46481` 先到 `A48700`，清 11B6083、11B6094，建 6612；H+252 會影響寫 H+188，卻不改第 3 欄。9、11 的 `A465EB` 查人失敗時可保留預設隊。',
        'Game `A31CB0` 卻是**重新**呼 `580BA0`：第 3 欄零給 1，非零給 0。下文稱這位為 R，不是房員記錄。兩邊名單和順序都相同也不保證 R 等於 H+1564。',
    ]
    return lines


def placements(record):
    lines = [
        '## 第 3 欄假設是 1',
        '',
        'T=P+32。C.v68 首參數 **1** 的條件是 T 等於第 3 欄且 P+937 非零。下列取 T=1 者有旗與無旗、T=0 者有旗；座標來自 [P 的八組向量](opening-vectors.md)。欄「負」為 1 時 x,y,z 全取負。',
        *table(
            '碼',
            '6A6C',
            'T',
            '937',
            'P+',
            '負',
            '首',
            'v68',
            'R+',
            'v40',
            '角/(π/2)',
            'v50',
            '跳球',
            '寫 928',
            '寫 604C',
        ),
    ]
    for code, jump, team, own, marked in product(CODES, range(2), range(2), range(2), range(2)):
        p = spot(code, jump, team, own, marked)
        g = group(code)
        if p:
            off, neg, first, ref, angle = p
            move = g.first_move if first else g.other_move
            compare = g.compare if ref else None
            turn = (g.set_one if team else g.set_zero) if angle else None
        else:
            off = neg = first = ref = angle = move = compare = turn = None
        data = (
            code,
            jump,
            team,
            own,
            marked,
            off,
            neg,
            first,
            f'{move:X}' if move else None,
            ref,
            f'{compare:X}' if compare else None,
            angle,
            f'{turn:X}' if turn else None,
            'A32664' if g and not p else None,
            int(bool(first and code in (5, 8))),
            3 if code in (5, 7, 8, 10, 12) else None,
        )
        record('opening-full', *data)
        if (
            team
            and (own or marked)
            and ((not jump and code in (5, 6, 7, 9)) or (jump and code == 5 and own and marked))
        ):
            lines.append(row(*(x if x is not None else '—' for x in (*data[:2], *data[3:]))))
    lines += [
        '',
        '- 9/11 同組，7/10/12 同組，**移動向量都用 864 或 912**。首參數 0 的後續讀值卻是 R+876 或 R+864。5/8 同組不取負；只有這組首參數 1 的路寫 L+928。',
        '- 對 `1082624`，C.v40=`47CCC0` 算 `atan2`，四個呼叫後都 `fstp st(0)` 丟掉回值；不能宣稱已按 R 轉身。v50 才是已知角度寫點，第 3 欄零給 3π/2，非零給 π/2。6 這組沒見 v50。',
        '- 若 6A6C 開、碼為 5 或 8，呼 [A0E5C0](opening-pairs.md) 取代這組選擇。位置在 `A31E22…A32836` **迴圈內**。若列舉十人且每次都走完，這裡會呼十次，不是一次呼完再進迴圈。',
        '- 「寫 604C」是全域 11B604C。L829975 的 `v41` 直接寫點有四處，都是選中的首鍵，見 `A31EEA / A321BA / A324EC / A326FE`。不能為沒走這些寫點的分支補一個固定鍵。',
    ]
    return lines


def examples(c, record):
    _, players = constants(c)
    lines = [
        '## 同一個落點，後面讀的卻不同',
        '',
        '用 [57F470](opening-vectors.md) 的 1…10，前五隊 0、後五隊 1，只有 1、6 的 +937 為 1，6A6C 關，無 6707 改寫。第 3 欄等於 1 則 R 是 6。給鍵 2 的例子：',
        *table('碼', 'P+', '原值', '給 v68', '首', 'R+', '給 v40'),
    ]
    for code, team, key in product((5, 6, 7, 8, 9, 10, 11, 12), range(2), range(1, 11)):
        own, pair = divmod(key - 1, 5)
        pair += 1
        marked = int(pair == 1)
        off, neg, first, ref, angle = spot(code, 0, team, own, marked)
        src = players[pair, 0, off]
        xyz = csv(compact(-x if neg else x) for x in src.xyz)
        arg = players[1, 0, ref].coords if ref else None
        record(
            'opening-full-example', code, team, key, own, marked, off, src.coords, xyz, first, ref, arg, angle
        )
        if team and key == 2 and code in (5, 6, 7, 9):
            lines.append(row(code, off, src.coords, xyz, first, ref, arg))
    lines += ['', '`−0` 保留變號。第 3 欄是給定值，不都能從這份執行檔的 [Host 直呼點](opening-reset.md) 組出。']
    return lines


def after(record):
    lines = [
        '## 5 和 8 又走到不同畫面',
        '',
        '列舉結束，取 `580B80` 抄 4 B，再經 Game.v21 `A14910`，L+912 存首欄。以下只數這些分支直接可見的資料和額外呼叫，橫線表示未見。',
        *table('碼', '另交命令 2 的 B', '共同 v', '另呼 v', '128', '額外 UI5', '清 908', 'A17310', '尾端 UI5'),
    ]
    for code in CODES:
        data = (code, *ending(code))
        record('opening-full-end', *data)
        if code in (2, 5, 6, 7, 8, 9, 10, 12):
            lines.append(row(*(x if x is not None else '—' for x in data)))
    lines += [
        '',
        '- 6 在 `A32916` 交 [Render 1 命令 2](opening-render.md)，這裡只見人數的 4 B，不能照搬 [6601 另外拼的逐人資料](opening-return.md)。6、7、10 直接清 L+908；12 直接跳到共用尾。',
        '- 5 呼 v9(5,0) 走[場景系統](opening-player.md)，清 L+908，仍寫 L+128=2。8 呼 v8(8,0)，`A0F4D0` 先提 UI5 命令 30、7，寫 L+128=4。不是看見 8 就播放型 8 的鏡頭。',
        '- 除了 2，共用尾提 UI5 命令 3（−1），`A32A59` [A17310](opening-control.md) 用 v41 和 −1，再命令 2（第二欄）。2 另查 `A577F0`、L+879，可到 `A37CD0`。',
        '表：`opening-full-side`、`opening-full`、`opening-full-example`、`opening-full-end`。',
    ]
    return lines


def report(c, record, check):
    verify(c)
    document(
        'full',
        '6600：隊別、八組向量與兩種轉向呼叫',
        [host(record), placements(record), examples(c, record), after(record)],
        check,
    )
