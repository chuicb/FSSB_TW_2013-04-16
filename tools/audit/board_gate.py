"""4CCEE0 for roles 2 and 3. Preserve both membership tests and the order of the mask and input read."""

from itertools import product
from typing import NamedTuple

from board_probe import TRY, document
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import direct, slot
from passing_probe import CHAR, hx, slots

TABLES = {
    'board-entry-sites': 'target caller callVA',
    'board-members': 'gate site ordinal cmpVA no',
    'board-entry': 'state role group no mode flag6A6C B1347 B1338 B1349 callVA firstFn pollVA consumeVA tryVA',
    'board-poll': 'state role blocked1678 kind mask local held20 pollVA read20 consumeVA clearU clearC path',
}
EARLY = (31, 32, 36, 35, 41, 45, 46)
ATTACK = (31, 32, 36, 30, 25, 35, 41, 45, 46)
GUARD = (31, 33, 35, 36, 30, 25, 35, 41, 45, 46, 42, 38)
BLOCK = (31, 33, 35, 32, 36, 41, 45)
ALTERNATE = (36, 35, 31, 32, 41, 45)
MODES = {
    '普通': (1, 0, 0, 0),
    '關6A6C': (0, 0, 0, 0),
    '保護': (1, 1, 0, 0),
    '撥出': (1, 1, 1, 0),
    '改火鍋': (1, 0, 0, 1),
}


class Path(NamedTuple):
    site: int | None = None
    fn: int | None = None
    poll: int | None = None
    clear: int | None = None
    target: int | None = None


def accepts(pair, numbers, extra=False):
    g, n = pair
    return g in (1, 2, 54) or g == 4 and n in numbers or extra and pair == (34, 3)


def entrance(state, role, pair, enable=True, protected=False, tipped=False, other=False):
    """Phase 1, after 48541B. 'tipped' denotes B+1338; 'other' B+1349."""
    require(state in (1, 2, 3, 4) and role in (2, 3), 'outside two off-ball branches')
    if state == 4:
        # Pass in flight: the default arm tests role, not B+1349. See deny_entry.
        return Path(0x4CD407, 0x4C6CE0) if role == 3 else Path()
    if state == 1 and tipped:
        return Path()
    if role == 3:
        if state == 2 and not accepts(pair, GUARD, True):
            return Path()
        if state != 2 or other:
            return Path({1: 0x4CD025, 2: 0x4CD3A6, 3: 0x4CD11A}[state], 0x4C6CE0)
        return Path(0x4CD3B0, 0x4C71D0)
    if not accepts(pair, ATTACK if state == 2 else EARLY):
        return Path()
    if state == 2 and enable and protected and not tipped:
        return Path(0x4CD252, 0x4C8580)
    return Path({1: 0x4CD01B, 2: 0x4CD25C if enable else 0x4CD266, 3: 0x4CD110}[state], 0x4C71D0)


def poll(entry, pair, held=True, *, local=True, kind=1, mask=0, blocked=False):
    """Stable flags and action 11 false. For 4C6CE0 stop at the v71 lookup."""
    if entry.fn == 0x4C71D0:
        if blocked:
            return entry
        p = entry._replace(poll=0x4C71F5)
        if held and local and not (kind == 1 and mask & 2):
            return p._replace(clear=0x4C721F, target=TRY)
        return p
    if entry.fn == 0x4C6CE0 and accepts(pair, BLOCK, True) and not (kind == 1 and mask & 4):
        p = entry._replace(poll=0x4C6DD8)
        return p._replace(clear=0x4C6DEA, target=0x53A9F0) if held and local else p
    if entry.fn == 0x4C8580 and accepts(pair, ALTERNATE):
        p = entry._replace(poll=0x4C868C)
        return p._replace(clear=0x4C869A, target=0x50FF30) if held and local else p
    return entry


def verify(c, record):
    slots(c, CHAR, {62: 0x484EC0, 71: 0x53A9F0, 85: 0x4D4460})
    slot(c, 'Game', 29, 0xA1D400)
    direct(
        c,
        'board-entry-sites',
        {
            0x4CCEE0: (0x48541B, 0x4854AD, 0x9624CE, 0x962560, 0x96910A, 0x96919C),
            0x4C71D0: (0x4CD01B, 0x4CD110, 0x4CD25C, 0x4CD266, 0x4CD3B0),
            0x4C6CE0: (0x4CD025, 0x4CD11A, 0x4CD3A6, 0x4CD407),
            TRY: (0x4C6CC0, 0x4C6CCA, 0x4C7227),
            0x4C6B90: (),
        },
        record,
    )
    for label, fn, start, end, numbers in (
        ('1/2', 0x4CCEE0, 0x4CCF95, 0x4CCFEF, EARLY),
        ('3/2', 0x4CCEE0, 0x4CD08A, 0x4CD0E4, EARLY),
        ('2/2', 0x4CCEE0, 0x4CD175, 0x4CD1F5, ATTACK),
        ('2/3', 0x4CCEE0, 0x4CD28A, 0x4CD34B, GUARD),
        ('火鍋', 0x4C6CE0, 0x4C6D1E, 0x4C6D80, BLOCK),
        ('另路', 0x4C8580, 0x4C85C9, 0x4C8614, ALTERNATE),
    ):
        compares = [
            (pc, int(arg.split(', ')[1], 0)) for pc, op, arg in c.asm(fn) if start <= pc <= end and op == 'cmp'
        ]
        require(tuple(n for pc, n in compares) == numbers, f'{label} group 4')
        for j, (pc, n) in enumerate(compares):
            record('board-members', label, hx(fn), j, hx(pc), n)
    instructions(
        c,
        {
            0x485258: 'cmp dword ptr [ecx + 0x604], 0',
            0x485273: 'call 0xb40ec0',
            0x4852A0: 'call edx',
            0x4852D5: 'call 0x547fa0',
            0x485335: 'cmp dword ptr [eax + 0x80], 1',
            0x485354: 'mov cl, byte ptr [eax + 0x144]',
            0x48537B: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4853F0: 'cmp dword ptr [ebp - 0xc8], 2',
            0x485409: 'call 0x486f40',
            0x48541B: 'call 0x4ccee0',
            0x48542D: 'call 0x4cd420',
            0x48543F: 'call 0x4d18a0',
            0x48568D: 'call 0x50f930',
            0x4859C3: 'call 0x4e4270',
            0x4CCEF2: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4CCF11: 'cmp dword ptr [ebp - 8], 4',
            0x4CCF24: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4CCF45: 'cmp dword ptr [ebp - 0xc], 2',
            0x4CCF49: 'je 0x4ccf7f',
            0x4CCF4B: 'cmp dword ptr [ebp - 0xc], 3',
            0x4CCF4F: 'je 0x4cd022',
            0x4CCF82: 'cmp dword ptr [eax + 0x5dc], 4',
            0x4CCFF7: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4CD003: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4CD00F: 'cmp dword ptr [edx + 0x5dc], 0x36',
            0x4CD046: 'cmp dword ptr [eax + 0x4f8], 3',
            0x4CD05F: 'cmp dword ptr [ebp - 0x14], 2',
            0x4CD063: 'je 0x4cd074',
            0x4CD065: 'cmp dword ptr [ebp - 0x14], 3',
            0x4CD069: 'je 0x4cd117',
            0x4CD077: 'cmp dword ptr [eax + 0x5dc], 4',
            0x4CD0EC: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4CD0F8: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4CD104: 'cmp dword ptr [edx + 0x5dc], 0x36',
            0x4CD12D: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x4CD146: 'cmp dword ptr [ebp - 0x18], 2',
            0x4CD14A: 'je 0x4cd15b',
            0x4CD14C: 'cmp dword ptr [ebp - 0x18], 3',
            0x4CD150: 'je 0x4cd270',
            0x4CD15E: 'cmp dword ptr [ecx + 0x5dc], 4',
            0x4CD1FD: 'cmp dword ptr [edx + 0x5dc], 1',
            0x4CD209: 'cmp dword ptr [eax + 0x5dc], 2',
            0x4CD215: 'cmp dword ptr [ecx + 0x5dc], 0x36',
            0x4CD21E: 'cmp dword ptr [0x11b6a6c], 0',
            0x4CD225: 'je 0x4cd263',
            0x4CD230: 'movzx ecx, byte ptr [eax + 0x543]',
            0x4CD239: 'je 0x4cd259',
            0x4CD244: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4CD24D: 'jne 0x4cd259',
            0x4CD252: 'call 0x4c8580',
            0x4CD273: 'cmp dword ptr [edx + 0x5dc], 4',
            0x4CD353: 'cmp dword ptr [eax + 0x5dc], 0x22',
            0x4CD366: 'cmp edx, 3',
            0x4CD36E: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4CD37A: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4CD386: 'cmp dword ptr [edx + 0x5dc], 0x36',
            0x4CD398: 'movzx edx, byte ptr [ecx + 0x545]',
            0x4CD3A1: 'je 0x4cd3ad',
        },
    )
    instructions(
        c,
        {
            0x4C71DA: 'movzx ecx, byte ptr [eax + 0x68e]',
            0x4C71E1: 'test ecx, ecx',
            0x4C71E3: 'jne 0x4c722c',
            0x4C71E5: 'push 0x14',
            0x4C71EF: 'mov edx, dword ptr [eax + 0x154]',
            0x4C71F5: 'call edx',
            0x4C71F7: 'movzx eax, al',
            0x4C71FA: 'test eax, eax',
            0x4C71FC: 'je 0x4c722c',
            0x4C7201: 'cmp dword ptr [ecx + 0x568], 1',
            0x4C7208: 'jne 0x4c721a',
            0x4C720A: 'mov edx, dword ptr [ebp - 4]',
            0x4C720D: 'mov eax, dword ptr [edx + 0x578]',
            0x4C7213: 'and eax, 2',
            0x4C7216: 'je 0x4c721a',
            0x4C7218: 'jmp 0x4c722c',
            0x4C721A: 'push 0x14',
            0x4C721C: 'mov ecx, dword ptr [ebp - 4]',
            0x4C721F: 'call 0x541b60',
            0x4C6CEC: 'cmp dword ptr [eax + 0x568], 1',
            0x4C6CFE: 'and edx, 4',
            0x4C6D88: 'cmp dword ptr [eax + 0x5dc], 2',
            0x4C6D94: 'cmp dword ptr [ecx + 0x5dc], 1',
            0x4C6DA0: 'cmp dword ptr [edx + 0x5dc], 0x22',
            0x4C6DB3: 'cmp ecx, 3',
            0x4C6DBB: 'cmp dword ptr [edx + 0x5dc], 0x36',
            0x4C6DC8: 'push 0x14',
            0x4C6DD2: 'mov eax, dword ptr [edx + 0x154]',
            0x4C6DD8: 'call eax',
            0x4C6DDF: 'je 0x4c7149',
            0x4C6DE5: 'push 0x14',
            0x4C6DEA: 'call 0x541b60',
            0x4C6E3C: 'mov eax, dword ptr [edx + 0x11c]',
            0x4C6E42: 'call eax',
            0x4C6E52: 'je 0x4c7119',
            0x4C711C: 'call 0x4e89b0',
            0x53AA30: 'call 0x57b3c0',
            0x53AA41: 'call 0x57b3e0',
            0x53AAF9: 'call 0x4cc0a0',
            0x4E89D2: 'mov dword ptr [ecx + 0x5dc], 0x13',
            0x4E8B13: 'push 0x13',
            0x4E8B41: 'mov eax, dword ptr [edx + 0x74]',
            0x4E8B44: 'call eax',
            0x4C861D: 'push 0xb',
            0x4C862D: 'call eax',
            0x4C867C: 'push 0x14',
            0x4C868C: 'call edx',
            0x4C869A: 'call 0x541b60',
            0x4C86B6: 'call 0x50ff30',
            0x4D4494: 'call 0x581170',
            0x4D44CF: 'call edx',
            0x579B7B: 'mov byte ptr [ecx + 0x68e], 0',
        },
    )
    witnesses(
        c,
        {
            165758: 'sub_4CCEE0(this, a3);',
            165759: 'sub_4CD420(this, a3);',
            165760: 'sub_4D18A0((int *)this, *(float *)&a3);',
            197779: '28) != 4 && *(_BYTE *)(*(_DWORD *)(this + 1488) + 1338) == 0 )',
            197814: 'if ( v3 != 2 )',
            197839: 'if ( v2 != 3',
            197853: '&& (*(_DWORD *)(this + 1500) != 34 || *(_BYTE *)(this + 1509) != 3)',
            197860: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1488) + 1349) == 0 )',
            197862: 'sub_4C71D0(this);',
            197883: 'if ( dword_11B6A6C != 0 )',
            197885: '47) == 0 || *(_BYTE *)(*(_DWORD *)(this + 1488) + 1338) != 0 )',
            197888: 'sub_4C8580(this);',
            195220: 'if ( *(_BYTE *)(a1 + 1678) == 0 )',
            195222: '(int (__thiscall **)(int, int))(*(_DWORD *)a1 + 340))(a1, 20);',
            195223: ')(a1 + 1384) != 1 || (v1 = *(_DWORD *)(a1 + 1400) & 2) == 0) )',
            195225: 'sub_541B60(a1, 0x14u);',
            195226: 'LOBYTE(v1) = sub_50E260(a1);',
            195009: 'if ( *((_DWORD *)this + 346) != 1 || (*((_DWORD *)this + 350) & 4) == 0 )',
            195024: 'thiscall **)(_BYTE *, int))(*(_DWORD *)this + 340))(this, 20);',
            195032: 'v11 = (*(int (__thiscall **)(_BYTE *))(*(_DWORD *)this + 284))(this);',
            195195: 'result = sub_4E89B0((int)this);',
            244825: 'BYTE *)(i[10] + 1509) == 18 || *(_BYTE *)(i[10] + 1509) == 19)',
            244826: '|| *(_BYTE *)(i[10] + 1509) == 20 )',
            244832: 'if ( *(_DWORD *)(i[10] + 1500) == 11 || *(_DWORD *)(i[10] + 1500) == 12 )',
            244836: 'return nullptr;',
            209725: '*(_DWORD *)(this + 1500) = 19;',
            209765: '19,',
            195747: '__thiscall **)(int, int))(*(_DWORD *)a1 + 340))(a1, 11) != 0 )',
            195759: '(int (__thiscall **)(int, int))(*(_DWORD *)a1 + 340))(a1, 20);',
            201061: 'if ( !sub_581170(v5, *(_DWORD *)(this + 1256)) )',
            281767: 'return *(_DWORD *)(this + 104) == *(_DWORD *)a2;',
            281827: 'return *(_DWORD *)(this + 104) == **(_DWORD **)(a2 + 1256);',
        },
    )


def report(c, record, check):
    verify(c, record)
    pairs = (
        (1, 19),
        (2, 25),
        (11, 3),
        (16, 1),
        (21, 5),
        (30, 1),
        (34, 3),
        (54, 1),
        *((4, n) for n in sorted(set(GUARD + ATTACK))),
    )
    for state, role, pair, (label, flags) in product((1, 3, 2), (2, 3), pairs, MODES.items()):
        p = poll(entrance(state, role, pair, *flags), pair)
        record('board-entry', state, role, *pair, label, *flags, *map(hx, p))
    for state, role, blocked, kind, mask, local, held in product(
        (3, 2), (2, 3), (0, 1), (1, 0), (0, 2, 4, 6), (0, 1), (0, 1)
    ):
        pair = (1, 19)
        p = poll(entrance(state, role, pair), pair, held, local=local, kind=kind, mask=mask, blocked=blocked)
        read = int(bool(held and local)) if p.poll else None
        record(
            'board-poll',
            state,
            role,
            blocked,
            kind,
            mask,
            local,
            held,
            hx(p.poll),
            read,
            hx(p.clear),
            52 if kind and p.clear else None,
            2440 if not kind and p.clear else None,
            hx(p.target),
        )
    rows = table('球／角色', '4CCEE0 內組 4（依序）', '額外接受 34:3', '入口')
    for s, r, ns, via in (
        (1, 2, EARLY, '4CD01B'),
        (3, 2, EARLY, '4CD110'),
        (2, 2, ATTACK, '4CD25C／266 或 252'),
        (2, 3, GUARD, '4CD3B0 或 3A6'),
    ):
        rows.append(row(f'{s}／{r}', csv(ns), '是' if r == 3 else '否', via))
    document(
        'gate',
        '兩人同按 D，為什麼一個跳火鍋，另一個提 16？',
        [
            [
                '## 階段 1，先查球，再查角色',
                '',
                '`484EC0`，+1540 非零先推槽、收通知，C.v63 等更新後才處理輸入。給 UI+324、P+836 零，K=2 經 `485409`、`48541B`。這裡的 C 已是**通知之後**，不是步首。`48542D` 的另一入口和 `48543F` 的 S 路在後；`4859C3` 才到[出手到期](jumper-expiry.md)。',
                *rows,
                '',
                '* 表中各列還收組 1、2、54。球 1 先要 B+1338=0。球 2 角色 2 在 6A6C 開且 +1347 非零、+1338 零時走 `4C8580`；這裡先問 11，`board-entry` 給 11=0，才可能問 20 到 `50FF30`。球 2 角色 3 在 +1349 非零改走火鍋。組 4 的 **32 與 33** 不要互換；`board-members` 保留兩次比 35。',
                '* 球 1 或 3，角色 3 直接進 `4C6CE0`。火鍋內才檢查組號，收 1、2、54、34:3 及 4 的 '
                + csv(BLOCK)
                + '。表內取 1:19。`4C6E42` 查 C.v71；若無候選（也沒有單看號 20 的人），`4C711C → 4E89B0` 改 19，交 L.v29，**不是 1011**。舊段仍是 21:5 則連這次輪詢都沒有。',
            ],
            [
                '## 下一關在哪裡',
                '',
                '1. `4C71D0` 先擋 +1678，再 v85(20)；kind=1 時是讀到才因 +1400 & 2 擋。`4C6CE0` 的 & 4 在輪詢**之前**。場上兩個本機假設分開給，非回放 F=0 時 `581170(P)` 和 `5813C0(C)` 都要本機鍵符合，不會共用同一格 D。',
                '2. [按鍵](board-input.md)成立且過遮罩才 `4C721F` 消耗，接 `4C7227 → 50E260`。這是三處直接呼叫之一；另兩處在 `4C6B90`，未在限定 E8 集找到呼入它的點，不接成本輪入口。`board-entry-sites` 有反查。',
                '3. `board-entry` 按五種旗組、球 1/3/2、角色 2/3、列舉組號查到下一個目標，假定本機、20 真、兩遮罩與 +1678 清。`board-poll` 另換本機、阻擋和遮罩；read20 留空表示沒問 v85，0 也含本機不符。`tryVA` 為下一個函式，不保證送出。',
            ],
        ],
        check,
    )
