"""Scene camera actors: slot binding, actual motion labels, and the conditional face-specific substitutions."""

from collections import Counter

from client import instructions, require, row, table
from creation_preview import options
from creation_ui import csv, witnesses
from opening_probe import document, sites, string
from timelines import refs

TABLES = {
    'opening-actors': 'type index cut ordinal slot slotOffset name xyz rot ball M F numberedM numberedF testType jointType soundType',
    'opening-bindings': 'type index cut ordinal slot roster person ballIfUnchanged',
    'opening-substitutions': 'token pushVA compareVA flag889 type setVA queryVA line',
    'opening-motions': 'type face motionRow name M F any',
}


def bindings(people):
    """5D8640 opening/draw arm. Caller supplies the observed iteration order, not sorted IDs."""
    slots = [None] * 10
    cursor = [0, 5]
    for key, team in people:
        if team in (0, 1):
            j = cursor[team]
            cursor[team] += 1
            if j < 10:
                slots[j] = key
    return tuple(slots)


def has(name, token):
    """B33440 on the nonempty ASCII labels here. A mismatch resets, not a sliding window."""
    i = 0
    for ch in name:
        i = i + 1 if token[i] == ch else 0
        if i == len(token):
            return True
    return False


def types(name, marked):
    """5D6240 opening only; assume B14160 succeeds. Motion type vs later B14590 argument."""
    for side, base in (('HOME', 9), ('AWAY', 12)):
        stem = f'SCENE_OPENING_{side}'
        if has(name, stem):
            for i in range(3):
                suffix = '_RE' if side == 'HOME' and i == 1 else ''
                if has(name, f'{stem}_{i + 1}{suffix}') or has(name, f'{stem}_{i + 6}'):
                    return (19 if side == 'AWAY' and marked else base + i), base
            return None, base
    return None, None


def ball_arm(person, mark, same_key):
    return person is not None and mark and same_key


def verify(c):
    instructions(
        c,
        {
            0x5D1396: 'call 0x589950',
            0x5D13C7: 'mov dword ptr [edx], eax',
            0x5D14E7: 'add ecx, 0x1c',
            0x5D14EA: 'call 0x4459c0',
            0x5D5B5B: 'cmp dword ptr [ebp - 4], 0xa',
            0x5D5B67: 'lea eax, [edx + ecx*8 + 0x374]',
            0x5D5B74: 'mov dword ptr [ecx], 0',
            0x5D5B7D: 'mov byte ptr [edx + 4], 0',
            0x5D5B84: 'mov byte ptr [eax + 5], 0',
            0x5D864C: 'call 0x5d5b40',
            0x5D8654: 'call 0x5d7110',
            0x5D8671: 'cmp dword ptr [ebp + 8], 0',
            0x5D8677: 'cmp dword ptr [ebp + 8], 1',
            0x5D867D: 'cmp dword ptr [ebp + 8], 5',
            0x5D8687: 'mov dword ptr [ebp - 8], 0',
            0x5D868E: 'mov dword ptr [ebp - 0xc], 5',
            0x5D86D0: 'cmp dword ptr [eax + 0x20], 0',
            0x5D86D9: 'mov edx, dword ptr [ecx + 0x2c]',
            0x5D86E4: 'call 0x5d8820',
            0x5D86F7: 'cmp dword ptr [edx + 0x20], 1',
            0x5D8700: 'mov ecx, dword ptr [eax + 0x2c]',
            0x5D870B: 'call 0x5d8820',
            0x5D882D: 'cmp dword ptr [ebp + 8], 9',
            0x5D8831: 'ja 0x5d8843',
            0x5D883C: 'mov dword ptr [ecx + eax*8 + 0x374], edx',
            0x5D5EC6: 'imul eax, eax, 0x30',
            0x5D5EDD: 'mov edx, dword ptr [ecx + eax*8 + 0x374]',
            0x5D5EEB: 'je 0x5d60cb',
            0x5D5EFC: 'mov byte ptr [edx + ecx*8 + 0x378], 1',
            0x5D5F1B: 'mov eax, dword ptr [edx + 0x48]',
            0x5D5F43: 'mov edx, dword ptr [eax + 0x94]',
            0x5D5F84: 'call 0x926b30',
            0x5D5F94: 'mov dl, byte ptr [ecx + eax*8 + 0x379]',
            0x5D5FCD: 'call 0x5d6240',
            0x5D602C: 'call 0x926960',
            0x5D6034: 'movzx edx, byte ptr [ecx + 0x2c]',
            0x5D603A: 'je 0x5d60c7',
            0x5D6064: 'cmp eax, dword ptr [ebp - 0x68]',
            0x5D606F: 'je 0x5d60c3',
            0x5D6097: 'call 0x9168b0',
            0x5D60BE: 'call 0xb8fe80',
            0x5D62AE: 'call 0xb14160',
            0x5D6584: 'movzx eax, byte ptr [ebp + 0x1c]',
            0x5D66DF: 'movzx ecx, byte ptr [ebp + 0x1c]',
            0x5D683A: 'movzx edx, byte ptr [ebp + 0x1c]',
            0x5D6F61: 'call 0xb33440',
            0x5D6F6B: 'mov dword ptr [ebp - 0x24], 9',
            0x5D6F7A: 'call 0xb33440',
            0x5D6F84: 'mov dword ptr [ebp - 0x24], 0xc',
            0x5D6F9E: 'call 0xb14590',
            0x5D7035: 'call 0x560270',
            0x5D7081: 'call 0x4719a0',
            0x5D7119: 'cmp dword ptr [0x11b6a54], 0',
            0x5D729B: 'call 0x5d72b0',
            0x5D747D: 'mov byte ptr [eax + edx*8 + 0x379], 1',
            0x5D74A9: 'mov byte ptr [eax + edx*8 + 0x379], 1',
        },
    )
    witnesses(
        c,
        {
            323848: 'v133',
            326062: '48 * j',
            326063: '221',
            326082: 'BYTE1(',
            326102: 'v23 == v24',
            326107: 'sub_9168B0',
            326648: 'SCENE_OPENING_HOME',
            326650: 'SCENE_OPENING_AWAY',
            326655: 'sub_B14590',
            326673: 'v140 != 0',
            326674: 'sub_4719A0',
            326734: 'sub_5D72B0',
            326809: '+ 889',
            327463: 'sub_5D8820((_DWORD *)this, v13++, *(_DWORD *)(i + 44));',
            327467: 'sub_5D8820((_DWORD *)this, v14++, *(_DWORD *)(i + 44));',
            934317: 'v8 == 0',
            934319: 'rand() % v8',
            950113: 'v4 = 0',
        },
    )


def substitutions(c, record):
    code = c.asm(0x5D6240)
    tokens = [
        (string(c, code[j - 2][0]), code[j - 2][0], pc)
        for j, (pc, op, arg) in enumerate(code)
        if (op, arg) == ('call', '0xb33440')
    ]
    require(
        len(tokens) == 16 and [t for t, *_ in tokens[-2:]] == ['SCENE_OPENING_HOME', 'SCENE_OPENING_AWAY'],
        'special scene strings',
    )
    queries = sites(c, 0x5D6240, 0xB13960)
    # The decompiler prints the last side of the nested tests first.
    lines = (326635, 326617, 326599, 326565, 326580, 326529, 326544, 326493, 326508)
    locals_ = {f'dword ptr [ebp - {p:#x}]' for p in range(0x1D0, 0x1F1, 4)}
    setters = [
        (pc, int(a.split(', ')[1], 0)) for pc, op, a in code if op == 'mov' and a.split(', ')[0] in locals_
    ]
    require(len(setters) == len(queries) == len(lines) == 9, 'opening type sites')
    cases = []
    for j, (token, push, pc) in enumerate(tokens[:12]):
        i = j // 2
        for mark, offset in [('-', i)] if i < 3 else [(0, 2 * i - 2), (1, 2 * i - 3)]:
            set_pc, kind = setters[offset]
            (query, line) = queries[offset], lines[offset]
            require(
                kind == types(token, mark == 1)[0]
                and pc < set_pc < query
                and 'sub_B13960(' in c.lines[line]
                and f'= {kind};' in c.lines[line - 2],
                f'opening type {token}/{mark}',
            )
            record(
                'opening-substitutions',
                token,
                f'{push:X}',
                f'{pc:X}',
                mark,
                kind,
                f'{set_pc:X}',
                f'{query:X}',
                line,
            )
            cases.append((token, mark, kind, f'{set_pc:X}', f'{query:X}', line))
    return cases


def report(c, sc, idx, scenes, record, check):
    verify(c)
    cases = substitutions(c, record)
    keys = {item[2] for item in cases}
    counts = Counter()
    hits = Counter()
    faces = set()
    for (face, kind), choices in sorted(options(sc).items()):
        if kind in keys:
            faces.add((kind, face))
            for item in choices:
                groups = [refs(idx.get(g, item.name)) for g in ('M', 'F', 'all')]
                record('opening-motions', kind, face, item.number, item.name, *groups)
                counts[kind] += 1
                hits[kind] += bool(groups[-1])
    data = [
        '`5D8640` 先清 10 槽，再經 `5D7110`，型 0、1、5 按球員列舉序將隊 0 從 0、隊 1 從 5 填 P+44。`5D8820` 檢查槽 ≤9，不是每隊各限五的證據。',
        'CSceneSys 的槽是 +884+8i；+888 顯示、+889 另記。cut 每筆 48 B，索引用 +0，不是 DOM 序。槽非空才套位置、旋轉和動作。',
        '假設依序遇到 `2、6、3、8、1、7`（2、3、1 隊 0）。表中 — 代表未配人；「球」限名稱鍵不變且配到人。',
        *table('型:序', '角色索引（依檔序）', 'P 鍵', '球落在哪個索引', '原名有 M/F'),
    ]
    names = Counter()
    seen = Counter()
    marks = 0
    example = ((2, 0), (6, 1), (3, 0), (8, 1), (1, 0), (7, 1))
    for (kind, index), scene in scenes.items():
        for cut_no, cut in enumerate(scene.cuts):
            people = []
            balls = []
            matches = 0
            for j, actor in enumerate(cut.actors):
                key = actor.index
                name = actor.animation
                groups = [idx.get(g, name) for g in ('M', 'F', '#M', '#F')]
                matches += bool(groups[0] and groups[1])
                seen[len(groups[0]), len(groups[1])] += 1
                names[name] += 1
                marks += actor.ball
                base, voice = types(name, False) if kind in (0, 1) else (None, None)
                joint = types(name, True)[0] if kind in (0, 1) else None
                record(
                    'opening-actors',
                    kind,
                    index,
                    cut_no,
                    j,
                    key,
                    884 + 8 * key,
                    name,
                    actor.location,
                    actor.rotation,
                    int(actor.ball),
                    *map(refs, groups),
                    base,
                    joint,
                    voice,
                )
                if kind in (0, 1, 5):
                    for roster in (example, ((3, 0), (8, 1))):
                        person = bindings(roster)[key]
                        attached = ball_arm(person, actor.ball, True)
                        record(
                            'opening-bindings',
                            kind,
                            index,
                            cut_no,
                            j,
                            key,
                            csv(x for x, _ in roster),
                            person,
                            int(attached),
                        )
                        if roster == example:
                            people.append(person if person is not None else '—')
                            if attached:
                                balls.append(key)
            if kind in (0, 1, 5):
                data.append(
                    row(
                        f'{kind}:{index}',
                        csv(p.index for p in cut.actors),
                        csv(people),
                        csv(balls),
                        f'{matches}/{len(people)}',
                    )
                )
    require(
        (len(names), sum(names.values()), marks) == (110, 208, 15)
        and seen == {(1, 1): 202, (2, 2): 1, (0, 0): 5},
        'scene label matches',
    )
    special = [
        '## 要換動作，先查名字',
        '',
        '`5D6240` L326300–326688 的 `B14160` 成立才進特殊處理。下列是開場字串的 `B33440` 比對，不是依場景型別或球隊。`5D7110 → 5D72B0` 有條件設 +889。',
        *table('比對片段', '+889', 'B13960 Type', '寫值', '查名', 'C'),
    ]
    special.extend(row(*case) for case in cases)
    special.extend(
        [
            '',
            '`B13960` 查不到可返回 0，有多列則見 rand 取餘。這裡原名換不換看 `5D7081` 前的候選是否非空。其後另查 `B14590` 的參數：含 HOME 時回 9、含 AWAY 時回 12（均含 SCENE_OPENING_ 前綴）。不一定是動作 Type。',
            *table('Type', '有列的 Face', '候選列', '任何 SAP 逐字命中'),
        ]
    )
    special.extend(row(k, sum(t == k for t, _ in faces), counts[k], hits[k]) for k in sorted(keys))
    detail = [
        '## 名字與球分別檢查',
        '',
        '按 [48 筆場景候選](opening-scenes.md) 重算，含同名 XML 對照。208 次原名共 110 名，有 203 次在 M、F 兩份 BML 動作清單都命中；其中 `SCENE_OPENING_HOME_2_RE` 各兩段。唯一沒有逐字命中的是 13:0 內的 `ST_end_all_3_1_M` 五次，不截 `_M` 補名。',
        '15 次 ball=true 也不保證畫球。`5D602C` 用選後鍵；原名與選後鍵相等才見 `5D6097 → 9168B0` 再 `B8FE80`。此處是演出物件，不能倒推場上持球者。',
        '例 0:0 首人原名 `SCENE_OPENING_HOME_2_RE`，特殊路徑先問 Type 10，不是 9；1:4 明明來自 openingAway，卻寫 `SCENE_OPENING_HOME3_1`，只有後段 HOME 片段命中。',
        '逐筆見 `opening-actors`、`opening-bindings`、`opening-substitutions`、`opening-motions`。查名成功、檔內有同名段、實際被載入三者分開。',
    ]
    document('cast', '開場角色索引、特殊動作與球的條件', [data, special, detail], check)
