"""CRenderCharacter.v23: subtract first, then consume all 64 B records; stand, run, pivot and contact."""

from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact, string
from passing_probe import hx, indexed, ins, slots
from step_probe import document, reals

TABLES = {
    'step-render': 'group entryVA callVA handler selectVA wrapper playVA multiplier transition loop marker',
    'step-visual': 'sample tick dt before remaining newRecords issued after left no',
    'step-ball-link': 'group no rangeEntry choice target D6872 writesV1812',
}
D = 0x10A99E4
# Main entries; 1:7 is the explicitly audited literal exception, not part of the timeline samples.
PATH = {
    1: (0x919A75, 0x919918, 0x91E670, 0x91E6F7, 0x926780, 0x92683F, 'J52', 'J56', 1, -2),
    2: (0x919A9C, 0x919AA2, 0x91E880, 0x91E8E7, 0x926780, 0x92683F, 'J52', 'J56', 1, 0),
    4: (0x919DFC, 0x919E02, 0x924DB0, 0x924DEB, 0x926870, 0x926936, '1', 'D6956', 0, -1),
    33: (0x919D9C, 0x919DA2, 0x923D00, 0x923D3B, 0x926960, 0x926A17, 'J52', '0', 0, -1),
}


class Visual(NamedTuple):
    marker: int = 0
    left: float = 0.0
    no: int = 0


def update(previous, dt, records):
    """Observable attempts, not a prediction of B40680 finding the name or advancing the slot."""
    marker, left, no = previous
    issued = []
    if marker == -2:
        left = single(left - single(dt))
        if left < 0:
            issued.append((1, no))
            marker = -1
    for group, no in records:
        require(group in PATH and 0 < no < 256, 'render sample')
        if group == 1:
            left = single(0.13)
        elif group != 2 or marker != no:
            issued.append((group, no))
        marker = PATH[group][-1]
    return Visual(marker, left, no), tuple(issued)


def ball_link(group, no):
    require(group in (1, 2), 'visual ball branch')
    if group == 1:
        if 1 <= no <= 9 or 11 <= no <= 18:
            return '掛'
        return '清' if 19 <= no <= 30 or 101 <= no <= 108 else '保留'
    return '清' if 25 <= no <= 40 or 101 <= no <= 118 or 121 <= no <= 128 else '掛'


def verify(c):
    slots(c, D, {10: 0xB3FEB0, 11: 0xB40680, 23: 0x919710, 25: 0x91B7D0, 26: 0xB40A80})
    instructions(
        c,
        {
            0x916F2A: 'mov dword ptr [eax], 0x10a99e4',
            0xA12E8C: 'mov eax, dword ptr [edx + 0x28]',
            0xA12E8F: 'push eax',
            0xA12E9A: 'mov ecx, dword ptr [edx + 0x2c]',
            0xA12E9D: 'call 0x917350',
            0xA12EB9: 'mov ecx, dword ptr [ecx + 0x2c]',
            0xA12EBC: 'call 0x904100',
            0x9173B6: 'mov ecx, dword ptr [ebp + 0xc]',
            0x9173B9: 'mov dword ptr [eax + 0x1ad4], ecx',
            0x917E03: 'mov dword ptr [ecx + 0x1b94], 0',
            0x917E15: 'fstp dword ptr [edx + 0x1b98]',
            0x90411F: 'mov eax, dword ptr [edx + 0x28]',
            0x904122: 'call eax',
            0x904127: 'mov dword ptr [ecx + 0x71c], eax',
            0x919746: 'movzx ecx, byte ptr [eax + 0x1b61]',
            0x91974F: 'je 0x91983b',
            0x919841: 'movzx edx, byte ptr [ecx + 0x1b60]',
            0x91984A: 'je 0x919851',
            0x91987C: 'cmp dword ptr [ecx + 0x1284], 0x40',
            0x91988B: 'cmp dword ptr [edx + 0x6bc], 0',
            0x9198AE: 'call 0xb8ff30',
            0x9198B9: 'mov eax, dword ptr [edx + 0x1ad4]',
            0x9198BF: 'add eax, 0x4d0',
            0x9198C4: 'mov dword ptr [ebp - 0x48], eax',
            0x9198CD: 'cmp dword ptr [ecx + 0x1b94], -2',
            0x9198D4: 'jne 0x919999',
            0x9198E6: 'fsub dword ptr [ebp + 8]',
            0x9198EF: 'fstp dword ptr [eax + 0x1b98]',
            0x919901: 'fcomp qword ptr [0x111e340]',
            0x919909: 'test ah, 5',
            0x91990C: 'jp 0x919999',
            0x919918: 'call 0x91e670',
            0x91999E: 'cmp dword ptr [eax + 0x10], 0',
            0x9199BA: 'call 0x927190',
            0x9199DE: 'call 0x927450',
            0x9199F5: 'add edi, 0x1adc',
            0x9199FB: 'mov ecx, 0x10',
            0x919A00: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x919A40: 'mov eax, dword ptr [edx + 0x1ae0]',
            0x919A52: 'sub ecx, 1',
            0x919A5B: 'cmp dword ptr [ebp - 0x440], 0x36',
            0x919A6E: 'jmp dword ptr [edx*4 + 0x91ac30]',
            0x919A7B: 'fld dword ptr [0x10a9bf8]',
            0x919A81: 'fstp dword ptr [eax + 0x1b98]',
            0x919A8D: 'mov dword ptr [ecx + 0x1b94], 0xfffffffe',
            0x919AA2: 'call 0x91e880',
            0x919AAD: 'mov dword ptr [edx + 0x1b94], 0',
            0x919DA2: 'call 0x923d00',
            0x919DAD: 'mov dword ptr [edx + 0x1b94], 0xffffffff',
            0x919E02: 'call 0x924db0',
            0x919E0D: 'mov dword ptr [edx + 0x1b94], 0xffffffff',
            0x919F8E: 'call 0x9271f0',
            0x919F93: 'jmp 0x919999',
            0x927214: 'mov ecx, dword ptr [eax + 0xc]',
            0x92724E: 'add eax, 1',
            0x92725A: 'mov dword ptr [ecx + 0xc], edx',
            0x927275: 'mov ecx, dword ptr [eax + 0x10]',
            0x927284: 'mov dword ptr [edx + 0x10], eax',
        },
    )
    instructions(
        c,
        {
            0x91E69B: 'movzx ecx, byte ptr [eax + 0x1ae9]',
            0x91E6A2: 'cmp ecx, 7',
            0x91E6A5: 'jne 0x91e6e4',
            0x91E6AF: 'call 0xb323e0',
            0x91E6D3: 'call 0x926960',
            0x91E6E9: 'movzx eax, byte ptr [edx + 0x1ae9]',
            0x91E6F1: 'push 1',
            0x91E6F7: 'call 0x43e550',
            0x91E713: 'call 0xb323e0',
            0x91E725: 'push 1',
            0x91E72B: 'fld dword ptr [edx + 0x1b14]',
            0x91E738: 'fld dword ptr [eax + 0x1b10]',
            0x91E74A: 'call 0x926780',
            0x91E7A8: 'sub ecx, 1',
            0x91E7AE: 'cmp dword ptr [ebp - 0x44], 0x6b',
            0x91E7B7: 'movzx eax, byte ptr [edx + 0x91e810]',
            0x91E7BE: 'jmp dword ptr [eax*4 + 0x91e804]',
            0x91E7C8: 'call 0x925250',
            0x91E7D2: 'call 0x9251f0',
            0x91E7E2: 'call 0x9163b0',
            0x91E7EA: 'mov dword ptr [edx + 0x1b94], 0xffffffff',
            0x91E8AB: 'movzx ecx, byte ptr [eax + 0x1ae9]',
            0x91E8B5: 'cmp dword ptr [edx + 0x1b94], ecx',
            0x91E8BB: 'je 0x91e963',
            0x91E8CE: 'mov dword ptr [edx + 0x1b94], ecx',
            0x91E8E1: 'push 2',
            0x91E8E7: 'call 0x43e550',
            0x91E903: 'call 0xb323e0',
            0x91E915: 'push 1',
            0x91E91B: 'fld dword ptr [eax + 0x1b14]',
            0x91E928: 'fld dword ptr [ecx + 0x1b10]',
            0x91E93A: 'call 0x926780',
            0x91E96D: 'cmp edx, 0x28',
            0x91E997: 'movzx ecx, byte ptr [eax + 0x1b18]',
            0x91E9F4: 'sub ecx, 0x19',
            0x91E9FA: 'cmp dword ptr [ebp - 0x38], 0x67',
            0x91EA03: 'movzx eax, byte ptr [edx + 0x91ea4c]',
            0x91EA0A: 'jmp dword ptr [eax*4 + 0x91ea44]',
            0x91EA14: 'call 0x925250',
            0x91EA1E: 'call 0x9251f0',
            0x91EA2E: 'call 0x9163b0',
            0x925214: 'call 0x57f3b0',
            0x92521C: 'mov dword ptr [ecx + 0x1ad8], eax',
            0x92523B: 'call 0x915bb0',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x915BBD: 'mov dword ptr [eax + 0x714], ecx',
            0x92525A: 'mov dword ptr [eax + 0x1ad8], 0',
            0x91651D: 'mov byte ptr [eax + 0x84d], cl',
        },
    )
    instructions(
        c,
        {
            0x924DE5: 'push 4',
            0x924DEB: 'call 0x43e550',
            0x924E07: 'call 0xb323e0',
            0x924E1A: 'fld1',
            0x924E28: 'call 0x926870',
            0x923D35: 'push 0x21',
            0x923D3B: 'call 0x43e550',
            0x923D57: 'call 0xb323e0',
            0x923D6D: 'fld dword ptr [eax + 0x1b10]',
            0x923D7F: 'call 0x926960',
            0x926808: 'call 0x927330',
            0x926819: 'movzx edx, byte ptr [ebp + 0x14]',
            0x92681F: 'fld dword ptr [ebp + 0x10]',
            0x926826: 'fld dword ptr [ebp + 0xc]',
            0x926833: 'mov edx, dword ptr [ecx + 0x71c]',
            0x92683A: 'push 0',
            0x92683F: 'call 0xb40680',
            0x9268FC: 'call 0x927330',
            0x926913: 'fld dword ptr [edx + 0x1b2c]',
            0x92692A: 'mov edx, dword ptr [ecx + 0x71c]',
            0x926936: 'call 0xb40680',
            0x9269E4: 'call 0x927330',
            0x9269F5: 'push 0',
            0x9269F8: 'fldz',
            0x9269FE: 'fld dword ptr [ebp + 0xc]',
            0x926A0B: 'mov eax, dword ptr [edx + 0x71c]',
            0x926A17: 'call 0xb40680',
        },
    )
    witnesses(
        c,
        {
            696941: '1717',
            687256: '455',
            698112: '7009',
            698124: '1232',
            698128: '< 0.0',
            698147: '64',
            698154: '0.13',
            698158: '91E880',
            698159: '7060',
            698322: '9271F0',
            700851: '926780',
            700982: '-1',
            700995: '7060',
            701002: '926780',
            703716: '926870',
            703301: '926960',
            704487: 'B40680',
            704510: '6956',
            704526: 'B40680',
        },
    )
    reals(c, {0x919901: 0, 0x919A7B: 0.13})
    require(string(c, 0x91E6A7) == 'N_RUN_DRIVEIN_BLOCK_1', 'stand7 exception')
    for g, (entry, call, fn, selector, _, play, *_) in PATH.items():
        require(
            indexed(c, 0x91AC30, g - 1) == entry
            and ins(c, call)[1:] == ('call', hex(fn))
            and ins(c, selector)[2] == '0x43e550'
            and ins(c, play)[2] == '0xb40680',
            hx(entry),
        )


def links(c, record):
    for g, lo, hi, remap, jump, default, targets in (
        (1, 1, 108, 0x91E810, 0x91E804, 0x91E7E7, {'掛': 0x91E7CF, '清': 0x91E7C5, '保留': 0x91E7E7}),
        (2, 25, 128, 0x91EA4C, 0x91EA44, 0x91EA1B, {'掛': 0x91EA1B, '清': 0x91EA11}),
    ):
        for n in range(1, 129):
            hit = lo <= n <= hi
            address = indexed(c, jump, n - lo, remap) if hit else default
            result = ball_link(g, n)
            require(address == targets[result], f'render ball {g}:{n}')
            record(
                'step-ball-link',
                g,
                n,
                hx(remap + n - lo) if hit else '',
                result,
                hx(address),
                'V' if result == '掛' else 0 if result == '清' else None,
                int(result == '掛'),
            )


def scenarios(record):
    s = (1, 14)
    move = (2, 16)
    groups = {
        '等號': [(0.125, (s,)), (0.13, ()), (0.01, ())],
        '重排': [(0.1, (s,)), (0.1, (s,)), (0.1, ()), (0.1, ())],
        '同輪': [(0.125, (s, move)), (0.25, ())],
        '先到期': [(0.125, (s,)), (0.25, (move,))],
        '先跑': [(0.125, (s,)), (0.125, (move,)), (0.125, ())],
        '重複': [(0.125, (move, move)), (0.125, ((4, 4), (4, 14)))],
    }
    rows = []

    def seq(pairs):
        return csv(f'{g}:{n}' for g, n in pairs)

    for example, ticks in groups.items():
        v = Visual()
        for i, (dt, pairs) in enumerate(ticks, 1):
            before = v
            v, selected = update(v, dt, pairs)
            left = compact(v.left) if v.marker == -2 else ''
            record(
                'step-visual',
                example,
                i,
                compact(dt),
                before.marker,
                compact(before.left) if before.marker == -2 else '',
                seq(pairs),
                seq(selected),
                v.marker,
                left,
                v.no,
            )
            rows.append(row(example, i, dt, seq(pairs) or '—', seq(selected) or '—', v.marker, left or '—'))
    return rows


def report(c, record, check):
    verify(c)
    links(c, record)
    paths = []
    for g, values in PATH.items():
        entry, _call, fn, selector, wrapper, play, rate, blend, loop, marker = values
        record('step-render', g, *map(hx, values[:6]), *values[6:])
        paths.append(row(g, hx(entry), hx(fn), hx(selector), hx(wrapper), hx(play), rate, blend, loop, marker))
    document(
        'render',
        '邏輯角色不選名，繪圖角色仍可讀到 2:16',
        [
            [
                '## 誰讀了 C+1232？',
                '',
                '[建角](opening-render.md)的 D=P+44 所指物件，`916F2A` 寫虛表 `10A99E4`。Game 的 `A12E8C…9D` 將 P+40 的 C 指標交 `917350`，存 D+6868。`A12EBC → 904100` 再將 D.v10 回傳的組鍵存 D+1820。它不是 C+1536 這一格。',
                '',
                '[外層走訪](step-frame.md)呼 D.v23 `919710` 後，取列這支要求 D+7009、+7008 為零，F=64 還要 D+1724 非零。`9198AE` 先更新動態角色，然後 `9198B9 / BF` 取 C+1232。處理上輪留下的等候後，按列數反覆取首列，`9199FB` 設 16 個 DWORD，`919A00` 複製到 D+6876；按 D+6880（**J+4**）分派，`919F8E` 前移。型號在 D+6889（**J+13**）。',
                *table(
                    '組',
                    '表出口',
                    '處理',
                    '選名',
                    '包裝',
                    '呼 B40680',
                    '倍率',
                    '過渡',
                    '循環參數',
                    '列後 +7060',
                ),
                *paths,
                '',
                '1 的表項只設等候；此列列出的是之後到期的普通處理，1:7 另用直接字串。2 還需型號不同於 +7060，處理內先存型號，但回來 `919AAD` 又寫 **0**。4 固定倍率 1；33 用 J+52，但過渡為 0。四支最後都用 D+1820。這些是呼叫嘗試，不等於 [B40680 已命中](step-clips.md)。',
            ],
            [
                '## 0.13 從下一輪才扣',
                '',
                '只有入輪時 +7060=−2 才扣 D+7064，扣後 **小於零** 才去 `91E670`。它在讀新列之前。新站姿列則重設 .13；後面有跑步列時，標記又被蓋掉。每組從標記 0 獨立起算。「嘗試」是以下限縮四組的模型輸出，不含前面的動態角色更新。',
                *table('例', '輪', 'dt', '新 J', '嘗試', '標記', '在等'),
                *scenarios(record),
                '',
                '同輪兩筆 2:16 可兩次過 `91E8B5`。這沒有證明底層播了兩遍。反過來，同輪 1:14 再 2:16，站姿甚至不一定會選名。',
            ],
            [
                '## 看得到球，不等於邏輯球鍵也改了',
                '',
                '`91E670`、`91E880` 還有兩張型號表。`step-ball-link` 列 1…128 的出口。例 1:14、2:16 走 `9251F0`，把管理物件 +176 的繪圖球 V 存到 D+6872，有 V 才呼 `915BB0` 把 D 寫到 V+1812；2:25 的 `925250` 卻只清 D+6872，**不是**清 V+1812。1:19 同樣清；1:10 的表項則沒有這兩種寫入。`916510` 另寫 V+2125。這些都不是換邏輯球員鍵的證據。',
            ],
        ],
        check,
    )
