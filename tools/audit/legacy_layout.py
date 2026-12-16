"""Compare by behavior, not by adding a constant to a member or borrowing its historical type."""

import re

from client import instructions, publish, require, row, table
from passing_probe import hx, ins

TABLES = {
    'legacy-layout': 'object member oldLine repeatLine oldOffset oldSize oldType twOffset twWidth delta use sameOffsetMember sameOffsetLine sites',
    'legacy-access': 'object twOffset member access width function pc line scale instruction',
}

# Curated analogies, NOT a relocation table. C line, VA and optional size of one subscript unit.
# The PE, not the old member or C cast, supplies each actual access width.
PAIRS = {
    'C': (
        ('m_pCharacter', 1256, 'P 指標，這裡再取 +56', (195243, 0x4C72B9)),
        ('m_pGSystem', 1404, '管理物件，再查 v12', (207988, 0x4E42AB)),
        ('m_dwDestUserID', 1424, '封阻的對象鍵', (214719, 0x4F4ACC)),
        ('m_pLogicLayer_Game', 1484, '層指標，另見 v89', (202036, 0x4D6A3A), (214568, 0x4F4417)),
        ('m_pLogicBall', 1488, '球指標，排球 1', (202035, 0x4D6A29)),
        ('m_pLogicAttribute', 1492, '再索引四個 float 的表，僅位置候選', (166397, 0x486D56)),
        ('m_ePreState', 1496, '前組', (225415, 0x50F6C7), (175311, 0x49DC18)),
        ('m_eCurState', 1500, '現組', (225417, 0x50F6EE), (175312, 0x49DC24)),
        ('m_ePreStateType', 1508, '前號', (225416, 0x50F6DF), (175313, 0x49DC30)),
        ('m_eCurStateType', 1509, '現號', (225418, 0x50F6FD), (175314, 0x49DC3C)),
        ('m_fShootFlyTime', 1724, '出手到期門檻', (207992, 0x4E430B, 4), (208042, 0x4E4357, 4)),
        ('m_bShootFlyStart', 1738, '出手鐘開關', (207989, 0x4E42CF), (208040, 0x4E4324)),
        (
            'm_nBlockSucess',
            1744,
            '封阻值，7 可改成 6',
            (224482, 0x50D4D8),
            (214557, 0x4F43AE),
            (214718, 0x4F4ABC),
        ),
        (
            'm_nReboundSuccess',
            1748,
            '搶板／補投值',
            (225414, 0x50F6AF),
            (225431, 0x50F7AE),
            (175316, 0x49DC4D),
            (239948, 0x52FB75),
            (226462, 0x511ABF),
            (226744, 0x5126A9),
        ),
        ('m_nStealSuccess', 1752, '抄截值', (232141, 0x51E901)),
        ('m_fElapsedTime', 1820, '組內共用秒', (225475, 0x50F9B7, 4), (225494, 0x50FA07)),
        (
            'm_fShootElapsedTime',
            1828,
            '出手累計秒',
            (208934, 0x4E6ABD),
            (207991, 0x4E42E4, 4),
            (207991, 0x4E42F3, 4),
        ),
        (
            'm_fBlockElapsedTime',
            1844,
            '封阻秒',
            (224595, 0x50DAC1, 4),
            (224595, 0x50DACD, 4),
            (209800, 0x4E8B68),
        ),
        (
            'm_fReboundElapsedTime',
            1848,
            '搶板秒',
            (225476, 0x50F9C0, 4),
            (225476, 0x50F9CC, 4),
            (195240, 0x4C7289),
            (195254, 0x4C7339),
        ),
    ),
    'B': (
        ('m_eCurState', 1272, '主狀態', (163709, 0x4807EB, 4), (163710, 0x4807FD, 4)),
        ('m_ePreState', 1276, '備狀態', (163709, 0x4807F1, 4)),
        ('m_fTimeElapsed', 1280, '球秒', (163703, 0x480771, 4), (163854, 0x480CBA), (163859, 0x480D29)),
        ('m_dwHaveCharID', 1284, '現鍵，不保證仍持球', (202038, 0x4D6A61), (202039, 0x4D6A7E)),
        ('m_dwPreHaveCharID', 1288, '前鍵', (202038, 0x4D6A67)),
        ('m_pShootSolution', 1304, '解指標', (175390, 0x49DEE5), (163856, 0x480CF1)),
        ('m_dbLoseBallElapsedTime', 1312, '球 2 累計秒', (163672, 0x4806AC), (163860, 0x480D44)),
        ('m_dbUseBallElapsedTime', 1320, '球 1 累計秒', (163702, 0x480763, 8), (163851, 0x480C8B)),
        ('m_nIsGoal', 1360, '三值之值，非布林承諾', (214709, 0x4F4A14), (175382, 0x49DE5F), (208052, 0x4E43DF)),
        ('m_nSectorNum', 1364, '三值之區', (214710, 0x4F4A32), (175383, 0x49DE71)),
        ('m_nCurveType', 1368, '三值之序', (214711, 0x4F4A50), (175384, 0x49DE83)),
        ('m_nGoalPoint', 1372, '分值', (214712, 0x4F4A62), (226742, 0x51266B), (226740, 0x512683)),
        ('m_nShootValue', 1376, '與 +1360 比較的另一值', (208052, 0x4E43E5)),
        ('m_BallStateDeque', 1404, '球狀態待辦，只列取址', (163660, 0x480660, 4), (163819, 0x480B81)),
    ),
}


def access(op, arg, offset):
    """Only the one-memory-operand forms in PAIRS. No guess for an address or other instruction."""
    if op == 'add' and re.fullmatch(r'e[abcd]x, ' + hex(offset), arg):
        return '取址', None
    m = re.search(r'(byte|dword|qword) ptr \[e[abcd]x \+ ' + hex(offset) + r'\]', arg)
    require(
        m and op in ('mov', 'movzx', 'cmp', 'fld', 'fstp'), f'unexpected field access: {op} {arg} (+{offset})'
    )
    write = op == 'fstp' or (op == 'mov' and m.start() == 0)
    return ('寫' if write else '讀'), {'byte': 1, 'dword': 4, 'qword': 8}[m[1]]


def observe(c, obj, name, offset, line, pc, scale=1):
    fn = c.fn(line)
    require(fn == c.fn_at(pc), f'field {name} C and PE scope')
    # E.g. float* + 462, not byte + 462. Do not let 148 match 1488.
    index, rem = divmod(offset, scale)
    require(not rem and re.search(rf'(\+ {index}\b|\[{index}\])', c.lines[line]), f'field {name} L{line}')
    _, op, arg = ins(c, pc)
    action, width = access(op, arg, offset)
    return (obj, offset, name, action, width, hx(fn), hx(pc), line, scale, f'{op} {arg}')


def report(c, classes, record, check):
    instructions(
        c,
        {
            0x50F5D0: 'cmp dword ptr [ebp + 0x10], 0',
            0x50F6AC: 'mov eax, dword ptr [ebp + 0x10]',
            0x50F9C6: 'fadd dword ptr [ebp + 8]',
            0x4C728F: 'fcomp qword ptr [0x107ddb8]',
            0x4C7337: 'fldz',
            0x50DAC7: 'fadd dword ptr [ebp + 8]',
            0x4E8B6E: 'fcomp qword ptr [0x107ddb8]',
        },
    )
    rows = table('台版', '寬 B', '用途（對讀候選）', '舊名', 'H 行', '舊 + / B', '差', '舊同址起始欄')
    details = table('台版', '讀寫', 'VA', '指令', 'C 行', '索引單位 B')
    for obj, pairs in PAIRS.items():
        fields = classes[obj].fields()
        at = {f.offset: k for k, f in fields.items()}
        require(len(at) == len(fields), f'duplicate old field offset: {obj}')
        first, second = classes[obj].lines
        for name, offset, label, *examples in pairs:
            old = fields[name]
            anchors = [observe(c, obj, name, offset, *x) for x in examples]
            widths = {site[4] for site in anchors}
            require(len(widths) == 1, f'mixed widths {name}')
            width = widths.pop()
            alias = at.get(offset, '')
            delta = offset - old.offset
            record(
                'legacy-layout',
                obj,
                name,
                old.line,
                old.line + second - first,
                old.offset,
                old.size,
                old.kind,
                offset,
                width,
                delta,
                label,
                alias,
                fields[alias].line if alias else '',
                len(anchors),
            )
            rows.append(
                row(
                    f'{obj}+{offset}',
                    width or '—',
                    label,
                    name,
                    old.line,
                    f'{old.offset} / {old.size}',
                    f'{delta:+}',
                    alias or '—',
                )
            )
            for site in anchors:
                record('legacy-access', *site)
                details.append(row(f'{obj}+{offset}', site[3], site[6], f'`{site[9]}`', site[7], site[8]))
    publish(
        'legacy-layout.md',
        [
            '# 同一個 +1748，舊名是秒，台版用作結果',
            '',
            '[跨版判讀](../legacy.md) · [類別與動作](legacy-court.md) · [搶板套用](board-apply.md) · [第二下](board-second.md) · [封阻](block-apply.md) · [球](ball-states.md) · [工具](../../tools/audit/legacy_layout.py)',
            '',
            '下面是按**用途**選的比對點，不是兩版共用的結構宣告。C 指邏輯角色，B 指邏輯球。每行先查台版操作，再列舊欄名、第一份宣告 H 行與註記的 Offset / Size；差值是台版位移減舊位移。',
            '',
            '最右欄另按**位移相等**查同一類別的舊欄，只列 `m_` 起點。— 不排除該位移在舊欄中間、陣列或填補內。`legacy-layout` 另存第二份 H 行和舊宣告文字型別。`m_nBlockSucess` 是舊拼法。',
            *rows,
            '',
            '* `50F6AC/AF` 把 `1011` 第四值（Q+88、第三個堆疊引數 `[ebp+10h]`）存入 C+1748，`50F7AE` 的另一臂明寫零。`49DC4D` 讀它到 J+20；`52FB75` 在組 16 的 `TipIn` 檢查它。`511ABF`、`5126A9` 還有補投路徑。',
            '* `50F9C0 → 50F9C6 → 50F9CC` 才是 +1848 加本輪秒。`4C7289/8F` 在另一處和 .2 比。另看 [通知與片尾](board-touch.md)。',
            '* 舊 `m_dbLoseBallElapsedTime`、`m_dbUseBallElapsedTime` 的文字型別雖是 `float`，註記 Size 卻是 8；右側台版球秒請以實際 `dword` / `qword` 為準。舊名不能把 +1360 限成 0/1。',
            '',
            '## 讀寫抽查',
            '',
            '`legacy-access` 每列一條實際指令，按 VA 從函式界線解碼；對相同函式的 C 行檢查位移或下標。索引單位只用於核 C 的下標，例如 `462 × 4 = 1848`，不是指令寬度。表列舉例而非全客戶端所有讀寫。',
            *details,
        ],
        check,
    )
