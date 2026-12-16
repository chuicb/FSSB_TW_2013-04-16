"""The same group:number can enter two actor selectors. Project M and F separately, including misses."""

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import compact, string
from passing_probe import hx, indexed
from passing_timing import LISTS
from showroom import active
from step_probe import document, reals
from step_render import PATH

TABLES = {
    'step-actors': 'group no selector name Cbranch Cselect Cv11 Crate Cblend Dselect wrapper Drate Dblend loop',
    'step-clips': 'group no list name copies first last frames rate events bounce fraction rawSeconds',
}
CASES = {1: 29, 2: 40, 4: 44, 33: 23}
CALLS = {1: (0x5356AC, 0x535736), 2: (0x53579D, 0x535827), 4: (0x535072, 0x5350F9), 33: (0x539DB7, 0x539E47)}
ENTRIES = {1: 0x535660, 2: 0x535767, 4: 0x535063, 33: 0x539D81}
EXAMPLES = (
    (1, 1),
    (1, 7),
    (1, 14),
    (1, 19),
    (2, 2),
    (2, 16),
    (2, 21),
    (2, 25),
    (2, 29),
    (4, 3),
    (4, 20),
    (4, 21),
    (33, 3),
    (33, 17),
)


def logic(group, no):
    if group == 1:
        return 0x53569A if no in (2, 3, 7, 8, 9, 17, 18, 26, 28, 29) else 0x535762
    if group == 2:
        return 0x53578B if 2 <= no <= 3 else 0x535853
    if group == 33:
        return 0x539DA5 if 1 <= no <= 23 else 0x539E73
    require(group == 4, 'v78 subset')
    return ENTRIES[group]


def verify(c):
    instructions(
        c,
        {
            0x534F58: 'sub edx, 1',
            0x534F61: 'cmp dword ptr [ebp - 0xad8], 0x36',
            0x534F68: 'ja 0x539e73',
            0x534F74: 'movzx ecx, byte ptr [eax + 0x539edc]',
            0x534F7B: 'jmp dword ptr [ecx*4 + 0x539e94]',
            0x535670: 'sub ecx, 2',
            0x535679: 'cmp dword ptr [ebp - 0xb1c], 0x1b',
            0x535680: 'ja 0x535762',
            0x53568C: 'movzx eax, byte ptr [edx + 0x539f1c]',
            0x535693: 'jmp dword ptr [eax*4 + 0x539f14]',
            0x535762: 'jmp 0x539e73',
            0x535770: 'cmp byte ptr [ebp - 0xb28], 2',
            0x535777: 'jb 0x535853',
            0x53577D: 'cmp byte ptr [ebp - 0xb28], 3',
            0x535784: 'jbe 0x53578b',
            0x535786: 'jmp 0x535853',
            0x535853: 'jmp 0x539e73',
            0x539D8A: 'cmp byte ptr [ebp - 0xf88], 0',
            0x539D91: 'jbe 0x539e73',
            0x539D97: 'cmp byte ptr [ebp - 0xf88], 0x17',
            0x539D9E: 'jbe 0x539da5',
            0x539DA0: 'jmp 0x539e73',
            0x5356AC: 'call 0x43e550',
            0x5356D4: 'call 0xb323e0',
            0x5356FE: 'fld dword ptr [0x1079ee4]',
            0x535708: 'fld1',
            0x535736: 'call edx',
            0x53579D: 'call 0x43e550',
            0x5357C5: 'call 0xb323e0',
            0x5357EF: 'fld dword ptr [0x1079ee4]',
            0x5357F9: 'fld1',
            0x535827: 'call edx',
            0x535072: 'call 0x43e550',
            0x535097: 'call 0xb323e0',
            0x5350BE: 'push 0',
            0x5350C1: 'fld dword ptr [0x1079ee4]',
            0x5350CB: 'fld1',
            0x5350DF: 'mov ecx, dword ptr [eax + 0x600]',
            0x5350F6: 'mov edx, dword ptr [eax + 0x2c]',
            0x5350F9: 'call edx',
            0x539DB7: 'call 0x43e550',
            0x539DDF: 'call 0xb323e0',
            0x539E06: 'push 0',
            0x539E09: 'fldz',
            0x539E15: 'fld dword ptr [ecx + 0x608]',
            0x539E44: 'mov eax, dword ptr [edx + 0x2c]',
            0x539E47: 'call eax',
            0xB40784: 'mov dword ptr [ebp - 0x14], edx',
            0xB40787: 'jmp 0xb40732',
            0xB40885: 'mov edx, dword ptr [eax + 0x68]',
            0xB40888: 'call edx',
            0xB40A89: 'cmp dword ptr [ebp + 0x10], 0',
            0xB40A8F: 'jmp 0xb40eac',
        },
    )
    reals(c, {0x5356FE: 0.1, 0x5357EF: 0.1, 0x5350C1: 0.1})
    witnesses(
        c,
        {
            242937: '43E550',
            242961: '3u',
            242984: 'case 4:',
            243000: '43E550',
            244364: '0x17u',
            244375: '386',
            956675: '68 * j',
            956680: '104',
        },
    )
    for g, pc in ENTRIES.items():
        require(indexed(c, 0x539E94, g - 1, 0x539EDC) == pc, f'v78 {g}')
    for n in range(2, 30):
        require(indexed(c, 0x539F14, n - 2, 0x539F1C) == logic(1, n), 'v78 stand table')


def project(idx, record, g, n, tag, name):
    clips = idx.get(tag, name)
    clip = active([(tag, clips)], tag, name)
    require(clip is (clips[-1] if clips else None), 'last exact name')
    hits = [e for e in clip.events if e.name == 'SnBounce'] if clip else []
    raw = clip.event_time('SnBounce') if hits else None
    record(
        'step-clips',
        g,
        n,
        tag,
        name,
        len(clips),
        clips[0].key if clips else '',
        clip.key if clip else '',
        clip.frames if clip else None,
        compact(clip.rate) if clip else '',
        csv(e.name for e in clip.events) if clip else '',
        len(hits),
        compact(hits[0].fraction) if hits else '',
        compact(raw) if hits else '',
    )
    return clip, len(clips)


def report(c, idx, motions, record, check):
    verify(c)
    rows = []
    selected = {}
    for g, limit in CASES.items():
        for n in range(1, limit + 1):
            if (g, n) not in motions:
                continue
            (s,) = motions[g, n]
            require(s.condition == 'direct', 'motion selector')
            branch = logic(g, n)
            cc = branch not in (0x535762, 0x535853, 0x539E73)
            csel, play = map(hx, CALLS[g]) if cc else ('', '')
            _, _, _, selector, wrapper, _, rate, blend, loop, _ = PATH[g]
            if (g, n) == (1, 7):
                require(s.name == string(c, 0x91E6A7), 'literal name')
                selector, wrapper, rate, blend, loop = None, 0x926960, '1', '0', 0
            record(
                'step-actors',
                g,
                n,
                hx(s.va),
                s.name,
                hx(branch),
                csel,
                play,
                ('C1544' if g == 33 else '1') if cc else '',
                ('0' if g == 33 else '.1') if cc else '',
                hx(selector),
                hx(wrapper),
                rate,
                blend,
                loop,
            )
            cells = []
            for tag in LISTS:
                clip, count = project(idx, record, g, n, tag, s.name)
                selected[g, n, tag] = clip
                cells.append(
                    '—'
                    if not clip
                    else f'{count} / {clip.frames} / {sum(e.name == "SnBounce" for e in clip.events)}'
                )
            if (g, n) in EXAMPLES:
                rows.append(row(f'{g}:{n}', s.name, play or '—', hx(wrapper), *cells))
    misses = {k for k, clip in selected.items() if not clip}
    expected = {(g, n, t) for g, ns in ((2, [2, 3]), (33, [3, 7, 11, 15])) for n in ns for t in LISTS}
    require(misses == expected | {(4, n, 'F') for n in range(21, 25)}, 'list misses')
    document(
        'clips',
        '2:16 和 2:2，選了名不保證有段',
        [
            [
                '## 分開核對 C、D 兩個入口',
                '',
                '`step-actors` 只列 `43E550` 有直接指名的 1:1…29、2:1…40、4:1…44、33:1…23。C.v78 的 `539EDC/539E94`、`539F1C/539F14` 告訴我們**會不會交 C.v11**。D 那欄是 [J 已被取出，等候、去重等條件通過](step-render.md)才會進的包裝。1:7 直接取字串，恰和選名一樣。',
                '',
                '沿用[單一匹配組假設](passing-playback.md)，將 M、F 清單各自代為一組；同名取該組最後一段，沒有就留白。M、F 欄依序是 **同名段數 / 末段幀數 / 末段 SnBounce 筆數**。',
                *table('組:號', '名', '呼 C.v11', 'D 包裝', 'M', 'F'),
                *rows,
            ],
            [
                '* 1 組只有 2、3、7、8、9、17、18、26、28、29 呼 C.v11；2 組只有 2、3。`2:16` 走 `535853`，C 此次沒有選名，D 卻可以查到 21 幀，有 [SnBounce](step-bounce.md)。反例 2:2、2:3 都交 C.v11，兩清單都沒有同名段。',
                '* 4 組走 `535063`；4:20 的 M、F 各有兩段，4:21…24 只有 M 命中。33 組 1…23 交 C.v11，3、7、11、15 在兩清單未中。不能由清單缺口推斷所有包都沒有，也不是四個號都會由[這次轉身](step-turn.md)選到。',
                '* `rawSeconds` 是末段首個同名事件的 `比例 × 幀數 / rate`，未加過渡、除倍率或換成更新輪；**不是** `534CF0` 的首段查時。',
            ],
        ],
        check,
    )
    return selected
