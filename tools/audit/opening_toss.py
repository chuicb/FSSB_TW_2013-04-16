"""Two calls in a character tick don't imply the same gate: jump ball versus the S9 skill read."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import direct, document

TABLES = {
    'opening-toss-calls': 'target caller callVA',
    'opening-toss-vt': 'vt v62 v79 v83 v85 firstK2 secondK2 firstOther secondOther',
    'opening-entrances': 'ball1272 C1444 C1500 C1509 armed6A6C B1347 B1338 S9 firstSite secondSite accepted',
    'opening-inputs': 'test11 test20 B1347 B1338 selected calledVA handler',
    'opening-access': 'mode4740 replay69A8 Q mgr136 C1384 P944 same104 permitted',
    'opening-directions': 'held test residue direction',
}
CALLS = {
    0x4CCEE0: (0x48541B, 0x4854AD, 0x9624CE, 0x962560, 0x96910A, 0x96919C),
    0x4CD420: (0x48542D, 0x4854BF, 0x9624E0, 0x962572, 0x96911C, 0x9691AE),
    0x4C8580: (0x4CD252, 0x4CD4C4, 0x4CD5AB, 0x4CD5F8),
    0x50FF30: (0x4C866B, 0x4C86B6),
    0x5106B0: (0x4C8675, 0x4C8E6F),
    0x510240: (0x5101AE,),
}
TABLE = (
    (0x1082624, 0x484EC0, 0x4D8360, 0x4D44F0, 0x4D4460),
    (0x108288C, 0x961FD0, 0x4D8360, 0x967550, 0x967F80),
    (0x10ACCD4, 0x968BD0, 0x4D8360, 0x96B0A0, 0x96AF50),
)
PRIORITY = (7, 8, 9, 10, 3, 4, 5, 6)


def ready(state, sub):
    return state in (1, 2, 54) or (state == 4 and sub in (36, 35, 31, 32, 41, 45))


def gates(ball, role, state, sub, toss, up, loose, skill):
    """Two independent snapshots with L+128=1. Do not propagate effects of the first call into the second."""
    accepted = ready(state, sub)
    first = (
        ball == 2
        and role == 2
        and (accepted or state == 4 and sub in (25, 30, 46))
        and toss
        and up
        and not loose
    )
    second = None
    if skill:
        if ball == 1 and loose and not (state == 23 and sub in (4, 5, 6)):
            second = '4CD4C4'
        if role in (2, 3):
            if ball == 2:
                second = '4CD5F8'
            if ball == 3:
                second = '4CD5AB'
    return '4CD252' if first else None, second, int(accepted)


def intent(key11, key20, up, loose):
    if key11:
        if not up or loose:
            return 11, '4C8675', '5106B0'
        return 11, '4C866B', '50FF30'
    if key20:
        return (20, '4C86B6', '50FF30') if up else (20, None, None)
    return None, None, None


def permitted(mode, replay, q, manager, kind, extra, same):
    """581170 and 5813C0 for reciprocal P/C pointers."""
    if replay and q == 2:
        return False
    if same:
        return True
    if mode in (128, 16):
        return bool(manager and (kind == 0 or (kind == 1 and extra)))
    return bool(mode & 0x27 and kind == 0)


def direction(held, residue):
    for pos, n in enumerate(PRIORITY):
        if n in held:
            return pos, n
    require(residue in range(8), 'direction residue')
    return None, 3 + residue


def verify(c, record):
    direct(c, 'opening-toss-calls', CALLS, record)
    for vt, *items in TABLE:
        require([c.u32(vt + n * 4) for n in (62, 79, 83, 85)] == items, 'character tick and input vtable')
    instructions(
        c,
        {
            0x485258: 'cmp dword ptr [ecx + 0x604], 0',
            0x485320: 'cmp dword ptr [0x11b6c74], 0',
            0x485327: 'jne 0x485342',
            0x48532F: 'mov eax, dword ptr [edx + 0x5cc]',
            0x485335: 'cmp dword ptr [eax + 0x80], 1',
            0x48533C: 'jne 0x48550c',
            0x485348: 'mov edx, dword ptr [ecx + 0x580]',
            0x485354: 'mov cl, byte ptr [eax + 0x144]',
            0x485369: 'jne 0x48550c',
            0x485375: 'mov ecx, dword ptr [eax + 0x4e8]',
            0x48537B: 'movzx edx, byte ptr [ecx + 0x344]',
            0x485384: 'jne 0x48550c',
            0x4853E4: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4853F0: 'cmp dword ptr [ebp - 0xc8], 2',
            0x4853F7: 'jne 0x4854a0',
            0x485409: 'call 0x486f40',
            0x4CD12D: 'cmp dword ptr [ecx + 0x4f8], 2',
            0x4CD13D: 'mov eax, dword ptr [edx + 0x5a4]',
            0x4CD146: 'cmp dword ptr [ebp - 0x18], 2',
            0x4CD14A: 'je 0x4cd15b',
            0x4CD15E: 'cmp dword ptr [ecx + 0x5dc], 4',
            0x4CD175: 'cmp eax, 0x1f',
            0x4CD188: 'cmp edx, 0x20',
            0x4CD19B: 'cmp ecx, 0x24',
            0x4CD1AA: 'cmp eax, 0x1e',
            0x4CD1B9: 'cmp edx, 0x19',
            0x4CD1C8: 'cmp ecx, 0x23',
            0x4CD1D7: 'cmp eax, 0x29',
            0x4CD1E6: 'cmp edx, 0x2d',
            0x4CD1F5: 'cmp ecx, 0x2e',
            0x4CD1FD: 'cmp dword ptr [edx + 0x5dc], 1',
            0x4CD209: 'cmp dword ptr [eax + 0x5dc], 2',
            0x4CD215: 'cmp dword ptr [ecx + 0x5dc], 0x36',
            0x4CD21E: 'cmp dword ptr [0x11b6a6c], 0',
            0x4CD225: 'je 0x4cd263',
            0x4CD230: 'movzx ecx, byte ptr [eax + 0x543]',
            0x4CD239: 'je 0x4cd259',
            0x4CD244: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4CD24D: 'jne 0x4cd259',
            0x4CD25C: 'call 0x4c71d0',
            0x4CD266: 'call 0x4c71d0',
            0x4CD432: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4CD451: 'cmp dword ptr [ebp - 8], 4',
            0x4CD45E: 'cmp dword ptr [edx + 0x5dc], 0x17',
            0x4CD471: 'cmp ecx, 4',
            0x4CD480: 'cmp eax, 5',
            0x4CD48F: 'cmp edx, 6',
            0x4CD4A2: 'movzx edx, byte ptr [ecx + 0x53a]',
            0x4CD4AB: 'je 0x4cd4ce',
            0x4CD4B6: 'movzx edx, byte ptr [ecx + 0x2a9]',
            0x4CD4BF: 'je 0x4cd4c9',
            0x4CD571: 'cmp dword ptr [ecx + 0x4f8], 3',
            0x4CD586: 'cmp dword ptr [ebp - 0x14], 2',
            0x4CD58A: 'jl 0x4cd5b0',
            0x4CD58C: 'cmp dword ptr [ebp - 0x14], 3',
            0x4CD590: 'jle 0x4cd594',
            0x4CD59D: 'movzx eax, byte ptr [edx + 0x2a9]',
            0x4CD5A6: 'je 0x4cd5b0',
            0x4CD5BE: 'cmp dword ptr [edx + 0x4f8], 2',
            0x4CD5D3: 'cmp dword ptr [ebp - 0x18], 2',
            0x4CD5D7: 'jl 0x4cd5fd',
            0x4CD5D9: 'cmp dword ptr [ebp - 0x18], 3',
            0x4CD5DD: 'jle 0x4cd5e1',
            0x4CD5EA: 'movzx ecx, byte ptr [eax + 0x2a9]',
            0x4CD5F3: 'je 0x4cd5fd',
            0x5B9B84: 'and edx, 0x200',
            0x5B9B8A: 'je 0x5b9b93',
            0x5B9B8F: 'mov byte ptr [eax + 9], 1',
        },
    )
    instructions(
        c,
        {
            0x4C858A: 'cmp dword ptr [eax + 0x5dc], 1',
            0x4C859A: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4C85A6: 'cmp dword ptr [edx + 0x5dc], 0x36',
            0x4C85B2: 'cmp dword ptr [eax + 0x5dc], 4',
            0x4C85C2: 'movzx edx, byte ptr [ecx + 0x5e5]',
            0x4C85C9: 'cmp edx, 0x24',
            0x4C85D8: 'cmp ecx, 0x23',
            0x4C85E7: 'cmp eax, 0x1f',
            0x4C85F6: 'cmp edx, 0x20',
            0x4C8605: 'cmp ecx, 0x29',
            0x4C8614: 'cmp eax, 0x2d',
            0x4C8617: 'jne 0x4c86bb',
            0x4C861D: 'push 0xb',
            0x4C8627: 'mov eax, dword ptr [edx + 0x154]',
            0x4C862D: 'call eax',
            0x4C8634: 'je 0x4c867c',
            0x4C8636: 'push 0xb',
            0x4C863B: 'call 0x541b60',
            0x4C8649: 'movzx ecx, byte ptr [eax + 0x543]',
            0x4C8652: 'je 0x4c8672',
            0x4C865D: 'movzx ecx, byte ptr [eax + 0x53a]',
            0x4C8666: 'jne 0x4c8672',
            0x4C867C: 'push 0x14',
            0x4C8686: 'mov edx, dword ptr [eax + 0x154]',
            0x4C868C: 'call edx',
            0x4C8693: 'je 0x4c86bb',
            0x4C8695: 'push 0x14',
            0x4C869A: 'call 0x541b60',
            0x4C86A8: 'movzx eax, byte ptr [edx + 0x543]',
            0x4C86B1: 'je 0x4c86bb',
            0x541B6C: 'cmp dword ptr [eax + 0x568], 1',
            0x541BE2: 'mov edx, dword ptr [eax + 0x10]',
            0x541BE9: 'cmp dword ptr [ebp + 8], 0x3c',
            0x541BFD: 'mov byte ptr [eax + 0x974], 0',
            0x4D448A: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x4D4494: 'call 0x581170',
            0x4D44CC: 'mov edx, dword ptr [eax + 0x18]',
            0x4D4524: 'call 0x581170',
            0x4D467C: 'mov dword ptr [ecx], 0',
            0x50FF45: 'mov eax, dword ptr [edx + 0x14c]',
            0x50FF4B: 'call eax',
            0x50FF52: 'je 0x50ff56',
            0x50FF56: 'call 0xaeaa00',
            0x50FF5B: 'and eax, 0x80000007',
            0x50FF67: 'add eax, 3',
            0x50FF90: 'call 0x5813c0',
            0x50FF9A: 'jne 0x50ffa3',
            0x50FFAD: 'mov dword ptr [eax + 0x5dc], 0x11',
        },
    )
    instructions(
        c,
        {
            0x581179: 'cmp dword ptr [0x11b69a8], 0',
            0x581187: 'call 0xa01000',
            0x5811B1: 'mov edx, dword ptr [ecx + 0x1284]',
            0x5811BA: 'cmp dword ptr [ebp - 4], 0x80',
            0x5811C3: 'cmp dword ptr [ebp - 4], 0x10',
            0x5811CC: 'movzx ecx, byte ptr [eax + 0x88]',
            0x5811DD: 'cmp dword ptr [eax + 0x568], 0',
            0x5811F5: 'cmp dword ptr [edx + 0x568], 1',
            0x581201: 'movzx ecx, byte ptr [eax + 0x3b0]',
            0x581218: 'mov ecx, dword ptr [edx + 0x68]',
            0x58122E: 'mov edx, dword ptr [eax + 0x68]',
            0x58123F: 'and eax, 0x27',
            0x58124A: 'cmp dword ptr [edx + 0x568], 0',
            0x58125F: 'mov edx, dword ptr [eax + 0x68]',
            0x581273: 'mov edx, dword ptr [eax + 0x68]',
            0x5813C9: 'cmp dword ptr [0x11b69a8], 0',
            0x5813D7: 'call 0xa01000',
            0x581401: 'mov edx, dword ptr [ecx + 0x1284]',
            0x58140A: 'cmp dword ptr [ebp - 4], 0x80',
            0x581413: 'cmp dword ptr [ebp - 4], 0x10',
            0x581420: 'movzx ecx, byte ptr [eax + 0x88]',
            0x58142E: 'cmp dword ptr [edx + 0x568], 0',
            0x581443: 'cmp dword ptr [eax + 0x568], 1',
            0x581455: 'movzx eax, byte ptr [edx + 0x3b0]',
            0x581475: 'mov ecx, dword ptr [eax + 0x68]',
            0x58148F: 'mov edx, dword ptr [ecx + 0x68]',
            0x5814A2: 'and edx, 0x27',
            0x5814AA: 'cmp dword ptr [eax + 0x568], 0',
            0x5814C5: 'mov ecx, dword ptr [eax + 0x68]',
            0x5814DF: 'mov edx, dword ptr [ecx + 0x68]',
        },
    )
    pushes = [(p, int(z, 0)) for p, op, z in c.asm(0x4D44F0) if op == 'push' and z[0].isnumeric()]
    require(tuple(n for _, n in pushes) == PRIORITY, 'v83 direction order')
    for (p, n), line in zip(pushes, range(201078, 201118, 5), strict=True):
        code = c.asm(0x4D44F0)
        arm = [(op, z) for v, op, z in code if p < v < p + 32]
        require(
            any(z.endswith(' + 0x18]') for _, z in arm)
            and any(
                op == 'mov' and z.startswith('dword ptr [') and int(z.split(', ')[-1], 0) == n
                for op, z in arm
                if z.split(', ')[-1][0].isnumeric()
            ),
            'v6 direction',
        )
        witnesses(c, {line: f'v4, {n})', line + 2: f'= {n};'})
    witnesses(
        c,
        {
            165737: '1540',
            165747: '128',
            165750: '836',
            165755: '4760',
            165758: '4CCEE0',
            165759: '4CD420',
            165769: '4CCEE0',
            165770: '4CD420',
            197835: '2:',
            197837: '!= 2',
            197874: '25',
            197878: '46',
            197883: '11B6A6C',
            197885: '1338',
            197888: '4C8580',
            197923: '128',
            197929: '681',
            197957: '681',
            197962: '681',
            311759: '0x200',
            311760: 'a1[9]',
            195747: 'a1, 11',
            195750: '1347',
            195759: '20',
            195764: '!= 0',
            248189: 'v3, a2',
            248194: '2420',
            201061: '581170',
            201075: '581170',
            281749: 'A01000',
            281756: '944',
            281761: '0x27',
            281809: 'A01000',
            281816: '944',
            281817: '104',
            281821: '0x27',
            225622: '% 8 + 3',
            225624: '5813C0',
            225627: '17',
        },
    )


def entrances(c, record):
    lines = [
        '## 同一輪有兩個入口',
        '',
        '`[P+40]` 指向 C。第一張表的 v62 `484EC0` 走到判斷處，要 C+1540 非零、`11B6C74` 非零或 L+128=1，還要 C+1408 所指 +324、P+836 都為零。最後兩個條件是「且」。`6602` 有[清 +836 的迴圈](opening-start.md)。',
        'A=`4CCEE0`、B 路=`4CD420`（不指球）。下表每列的 K=2 和其餘兩欄依序列 A、B 的呼叫，v79 是方向函式。以下解讀 v83、85 只用首列虛表。',
        *table('虛表', 'v62', 'v79', 'v83', 'v85', 'K=2', '其餘'),
    ]
    for j, items in enumerate(TABLE):
        rowdata = [f'{x:X}' for x in items]
        a, b = CALLS[0x4CCEE0], CALLS[0x4CD420]
        for i in (2 * j, 2 * j + 1):
            require(c.fn_at(a[i]) == c.fn_at(b[i]) == items[1] and a[i] < b[i], 'pair sites')
            rowdata.extend((f'{a[i]:X}', f'{b[i]:X}'))
        record('opening-toss-vt', *rowdata)
        lines.append(row(*rowdata[:5], csv(rowdata[5:7]), csv(rowdata[7:])))
    lines.extend(
        [
            '',
            'A、B 都可以呼 `4C8580`。只看 **L+128=1**，將同樣的欄位分別代入，沒有把前者的結果餵給後者。球欄 1272、1347、1338，角色欄 1444、1500、1509；S9=P+681。末欄是 `4C8580` 一進來的狀態測試（即使兩邊都沒呼也獨立算）。',
            *table('1272', '1444', '1500:1509', '6A6C', '1347', '1338', 'S9', 'A', 'B 路', '再測'),
        ]
    )
    pairs = (
        (1, 19),
        (2, 0),
        (54, 0),
        (23, 4),
        (4, 25),
        (4, 30),
        (4, 31),
        (4, 32),
        (4, 35),
        (4, 36),
        (4, 41),
        (4, 45),
        (4, 46),
    )
    cases = [(2, 2, s, d, 1, 1, 0, 1) for s, d in pairs] + [
        (b, r, 1, 19, t, u, l, z)
        for b, r, t, u, l, z in product((1, 2, 3), (2, 3), range(2), range(2), range(2), range(2))
    ]
    selected = (
        (2, 2, 1, 19, 1, 1, 0, 0),
        (2, 2, 1, 19, 1, 1, 0, 1),
        (2, 2, 1, 19, 0, 1, 0, 1),
        (2, 3, 1, 19, 1, 1, 0, 1),
        (2, 2, 4, 25, 1, 1, 0, 1),
        (2, 2, 4, 31, 1, 1, 0, 1),
        (2, 2, 1, 19, 1, 0, 0, 1),
        (1, 2, 1, 19, 1, 1, 1, 1),
        (3, 2, 1, 19, 1, 1, 0, 1),
    )
    for case in dict.fromkeys(cases):
        record('opening-entrances', *case, *gates(*case))
    for case in selected:
        lines.append(
            row(
                *case[:2],
                f'{case[2]}:{case[3]}',
                *case[4:],
                *[x if x is not None else '—' for x in gates(*case)],
            )
        )
    lines.extend(
        [
            '',
            '- A 的 `4CD252` 要球狀態 2、C+1444=2、`11B6A6C` 開、球 +1347 開且 +1338 關。這一支**沒有讀 S9**。`4CD25C / 266` 是 `4C71D0` 而非 `4C8580`。',
            '- B 路三處都查 S9（「撥籃板球」，[第 3 組 bit 9](skill-flags.md)）。球狀態 2/3 要 C+1444=2 或 3；1 另要 +1338 開，排除角色 23:4/5/6。本段沒再查 6A6C。',
            '- `4C8580` 只讓 1500=1、2、54 或 4 搭配 1509∈{31,32,35,36,41,45} 往下。A 的較外層對 4 還接受 25、30、46，**進去又停**。兩邊皆可達不表示按一次會完成兩次動作：先前的呼叫會改角色狀態及輸入。',
        ]
    )
    return lines


def requests(record):
    lines = [
        '## 先看 11，否則再看 20',
        '',
        '以下 11、20 是 C.v85 的參數，**不是鍵盤鍵碼或技能序號**。兩次測試各取 0/1。命中就先 `541B60`：C+1384=1 時對系統 v15 所得物件呼 v4；另臂索引小於 60 清 C+2420 起的一格。',
        *table('11', '20', '球 1347', '1338', '取', '呼叫', '去向'),
    ]
    for case in product(range(2), repeat=4):
        rec = (*case, *intent(*case))
        record('opening-inputs', *rec)
        if (case[0], case[1]) in ((0, 1), (1, 1)) and (case[2] or not case[3]):
            lines.append(row(*[x if x is not None else '—' for x in rec]))
    lines.extend(
        [
            '',
            '11 為真不再試 20；20 臂只問 +1347，不問 +1338。`5106B0` 另有 `4C8E6F` 直呼。後面只沿 **50FF30** 追，不把另一路併進跳球條件。',
            '',
            '## 兩次人選測試',
            '',
            '`4D4460`、`4D44F0` 先過 `581170(P)`，再問系統 v15 所得物件的 v6。`50FF30` 還要過 `5813C0(C)`。P+40、C+1256 互指且當中值不變時，兩個測試同式。M 是球員管理物件。',
            *table('F', '69A8', 'Q', 'M+136', 'C+1384', 'P+944', 'M+104=P 鍵', '通過'),
        ]
    )
    cases = [(0, 1, 2, 1, 1, 1, 1), (0, 0, 2, 1, 1, 1, 1)] + [
        (f, 0, 1, m, b, e, k)
        for f, m, b, e, k in product((0, 1, 16, 32, 128), range(2), range(3), range(2), range(2))
    ]
    for i, case in enumerate(cases):
        rec = (*case, int(permitted(*case)))
        record('opening-access', *rec)
        if (
            i < 2
            or case[0] in (0, 1, 16)
            and case[3:] in ((1, 0, 0, 0), (1, 1, 1, 0))
            or case[0] == 128
            and case[3:] == (0, 0, 1, 0)
        ):
            lines.append(row(*rec))
    lines.extend(
        [
            '',
            '69A8 開且 Q=2 先擋。否則同鍵可過。不同鍵時：F=16 或 128 需 M+136 開，且 C+1384=0 或（=1 且 P+944 開）；其他 F 要 `F & 0x27` 非零且 C+1384=0。',
            '`50FF30` 在重查之前取 v83 的方向結果。`4D44F0` 依 **7,8,9,10,3,4,5,6** 順序，先中者即回真。回假時以 `AEAA00` 餘 8 加 3。以下用 v6 回真項及手給餘數示意；序從 0 起。',
            *table('回真', '序', '餘', '方向碼'),
        ]
    )
    for held in ((3, 7), (10, 6), *((k,) for k in PRIORITY), ()):
        for r in [None] if held else range(8):
            pos, code = direction(held, r)
            record('opening-directions', csv(held), pos, r, code)
            if len(held) > 1 or r in (0, 7):
                lines.append(row(csv(held), pos if held else '—', r if not held else '—', code))
    lines.extend(
        [
            '',
            '通過 `5813C0` 才在 `50FFAD` 寫 C+1500=17；後面還有 [球狀態及距離](opening-reach.md) 與 [17 組選名](opening-tip.md)。',
            '表：`opening-toss-calls`、`opening-toss-vt`、`opening-entrances`、`opening-inputs`、`opening-access`、`opening-directions`。',
        ]
    )
    return lines


def report(c, record, check):
    verify(c, record)
    document('toss', '跳球要先有「撥籃板球」嗎？', [entrances(c, record), requests(record)], check)
