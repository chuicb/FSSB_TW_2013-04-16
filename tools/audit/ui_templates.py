"""Separate filename-template witnesses from literal pack/file arguments."""

import re
from collections import Counter, defaultdict
from typing import NamedTuple

from client import require, row, table
from ui_calls import DIRECT, EVENT_LOADING, LOADING, RANDOM_LOADING


class Template(NamedTuple):
    site: int
    rule: str
    groups: str = ''
    ids: str = ''
    name: str = ''
    part: str = ''


def named_ids(rows):
    result = defaultdict(list)
    for key, name in rows:
        require(key.isdecimal() and name.isascii(), 'UI name table')
        result[name.lower()].append(key)
    return {k: ','.join(v) for k, v in result.items()}


def names(sc, kind):
    root = sc.ui_config[f'specialcharacter_info/{kind.lower()}string.bml']
    return named_ids((t.findtext(kind + 'ID'), t.findtext(kind + 'Name')) for t in root.findall(kind))


def create_panel(filename, groups, faces, teams):
    """Work backwards from one existing entry. Do not synthesize a GroupID × FaceID catalog."""
    if filename == 'group0.bml':
        return Template(0x6674AE, 'group0', groups)
    if filename == 'group1.bml':
        return Template(0x670D1C, 'group1', groups)
    if filename == 'changeavatar_info.bml' and '15' in groups.split(','):
        return Template(0x66E66F, '切換', '15')
    if m := re.fullmatch(r'slot(\d+)_disable\.bml', filename):
        return Template(0x66E66F, '位置', groups, part=m[1])
    m = re.fullmatch(r'(.+)_(largeicon|smallicon)\.bml', filename)
    if m and m[1] in teams:
        return Template(0x66E66F, '隊名', groups, teams[m[1]], m[1], m[2])
    m = re.fullmatch(r'(.+?)_(button_(?:en|dis)able|lv_\d+_(?:en|dis)able|description|info)\.bml', filename)
    if m and m[1] in faces:
        return Template(0x66E66F, '角色', groups, faces[m[1]], m[1], m[2])
    return None


def candidates(sc, loads):
    dynamic = {s.va: s.args for s in loads if not s.path}
    require(
        dynamic
        == {
            0x667370: (None, 'ui_createchar_disable.bml'),
            0x6674AE: (None, 'group0.bml'),
            0x66E66F: (None, None),
            0x670D1C: (None, 'group1.bml'),
            EVENT_LOADING: ('ui_loading', None),
            RANDOM_LOADING: ('ui_loading', None),
            0x72DD5D: (None, None),
            0x8A4382: ('ui_tournament', None),
        },
        'dynamic UI call sites',
    )
    groups, teams = names(sc, 'Group'), names(sc, 'Team')
    faces = named_ids(sc.actors['characterstring.bml'])
    skin = sc.ui_config['ui_login/skin.bml']
    require(
        skin.findtext('backgroundmode') == '0'
        and skin.findtext('backgroundnum') == '1'
        and len(skin.findall('background')) == 1
        and skin.findtext('background/rand') == '100',
        'login skin',
    )
    login = 'ui_login/' + skin.findtext('background/bgname').lower()
    require(login in sc.interfaces, 'login background')
    result = {login: Template(0x72DD5D, 'skin')}
    for path in sc.interfaces:
        pack, filename = path.split('/')
        group = pack.removeprefix('ui_createchar_')
        if pack.startswith('ui_createchar_') and group in groups:
            if match := create_panel(filename, groups[group], faces, teams):
                result[path] = match
        elif re.fullmatch(r'ui_loading/ui_loading_1[4-7]\.bml', path):
            result[path] = Template(RANDOM_LOADING, '隨機載入')
        elif re.fullmatch(r'ui_tournament/ui_tournament_tree_[248]\.bml', path):
            result[path] = Template(0x8A4382, '賽程')
    # The remaining two expressions have no matching names in this build.
    require(not sc.byname.get('ui_createchar_disable.bml'), 'group 15 disable')
    require(not any(re.fullmatch(r'ui_loading/ui_event_loading_-?\d+\.bml', p) for p in sc.entries), 'event')
    return result


def coverage(sc, loads, templates):
    literal = defaultdict(list)
    for site in loads:
        if site.path in sc.interfaces:
            literal[site.path].append(site)
    slots = {src for src, sites in literal.items() if any(s.target == DIRECT for s in sites)}
    require(not literal.keys() & templates.keys(), 'literal/template overlap')
    require(not any(s.target != DIRECT for src in slots for s in literal[src]), 'slot/wrapper overlap')
    kinds = {}
    for src in sc.interfaces:
        kinds[src] = (
            '另讀' if src in slots else '定名' if src in literal else '模板' if src in templates else '待查'
        )
    return literal, kinds


def report(sc, templates, gaps):
    lines = [
        '',
        '## 八個動態載入點：由現有定義反查檔名',
        '',
        '只看相符名稱。群組鍵、角色鍵、階段值在執行時能否一起出現仍未知；不把缺少的笛卡兒組合當缺件。',
    ] + table('載入 VA', 'C 行', '候選規則', '現有定義')
    tally = Counter(t.site for t in templates.values())
    for va, line, rule in [
        (0x667370, 394560, '`ui_createchar_` + GroupName，`ui_createchar_disable.bml`（值 15）'),
        (0x6674AE, 394579, '群組包 `group0.bml`'),
        (0x66E66F, 397493, '群組包的角色、隊名、位置或切換定義。見下表'),
        (0x670D1C, 398750, '群組包 `group1.bml`'),
        (EVENT_LOADING, LOADING[EVENT_LOADING][1], '`ui_loading/ui_EVENT_loading_%d.bml`，未推定編號集合'),
        (RANDOM_LOADING, LOADING[RANDOM_LOADING][1], '`ui_loading/ui_loading_%d.bml`，`rand()%4 + 14`'),
        (0x72DD5D, 479706, '`ui_login/skin.bml` 的唯一 `bgname`'),
        (0x8A4382, 643313, '`ui_tournament` 三個 `ui_tournament_tree_` 字面檔名，0 / 1 / 2 選 8 / 4 / 2'),
    ]:
        lines.append(row(f'{va:X}', line, rule, tally[va]))
    groups = names(sc, 'Group')
    lines += [
        '',
        '按 `GroupString.bml` 名稱組包，ASCII 小寫比對。`GroupID` 同名保留多值，不代表不同包。',
    ] + table('GroupID', '包候選', '包在', 'group0 / 1', '角色', '隊名', '位置', '切換', '其餘')
    for name, ids in groups.items():
        pack = 'ui_createchar_' + name
        paths = [src for src in sc.interfaces if src.startswith(pack + '/')]
        counts = Counter(templates[p].rule if p in templates else '其餘' for p in paths)
        lines.append(
            row(
                ids,
                pack,
                '✓' if pack in sc.packs else '–',
                f'{counts["group0"]} / {counts["group1"]}',
                *(counts[k] for k in ('角色', '隊名', '位置', '切換', '其餘')),
            )
        )
    char, teams = defaultdict(dict), defaultdict(list)
    for src, t in templates.items():
        if t.rule == '角色':
            char[src.split('/')[0], int(t.ids)][t.part] = src
        if t.rule == '隊名':
            teams[t.name].append(t.part)
    require(all(sorted(v) == ['largeicon', 'smallicon'] for v in teams.values()), 'team icon pairs')
    lines += [
        '',
        f'隊名有 {len(teams)} 對大小圖示。角色以 `CharacterName` 接後綴，共 {len(char)} 個（包、FaceID）。`LV` 數字取現有檔名，不預設全角色的等級集合。',
        '表列字串來自 [特殊角色表](catalog.md)；按原鍵對 `special_text.txt`。最後欄是這些定義在原引用表中的非命中**次數**。',
    ] + table(
        '包尾',
        'FaceID',
        '角色鍵',
        '文字鍵',
        'button 開 / 關',
        'description / info',
        'LV 開',
        'LV 關',
        '定義',
        '缺口',
    )
    faces = dict(sc.actors['characterstring.bml'])
    strings = {r[0] for r in sc.txt['special_text.txt']}
    for (pack, face), files in sorted(char.items(), key=lambda item: item[0][1]):
        name = faces[str(face)]
        flags = [
            ' / '.join('✓' if k in files else '–' for k in keys)
            for keys in (('button_enable', 'button_disable'), ('description', 'info'))
        ]
        levels = []
        for suffix in ('_enable', '_disable'):
            nums = sorted(int(k.split('_')[1]) for k in files if k.startswith('lv_') and k.endswith(suffix))
            levels.append(','.join(map(str, nums)) or '–')
        lines.append(
            row(
                pack.removeprefix('ui_createchar_'),
                face,
                name,
                '✓' if name in strings else '–',
                *flags,
                *levels,
                len(files),
                sum(gaps[p] for p in files.values()),
            )
        )
    pack = 'ui_createchar_specialcharacter/'
    other = pack + 'shasa_description.bml'
    require(other not in templates and sc.digests[other] == sc.digests[pack + 'sasha_description.bml'], 'Sasha')
    lines += [
        '',
        f'`shasa_description.bml` 與 `sasha_description.bml` SHA-256 均為 `{sc.digests[other]}`。前者無對應角色鍵，未合併。',
    ]
    return lines
