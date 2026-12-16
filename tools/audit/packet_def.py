"""PacketDef.h structural audit: inventory, duplicates, collisions, and macro families.

`old_sourcefile/PacketDef.h` (SHA-pinned via legacy.py) layers 2003–2006 field opcodes over
lobby opcodes and host/PG messages. This tool parses every #define, classifies it by name
family, and reports redefinitions, same-number collisions, empty values, and the assembly
macro families. Direction-by-number matching against the audited build is already covered
by [legacy-ids](generated/legacy-ids.md); this is the header's own structure. No sockets or
client code execution.
"""

from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict

from client import exports, publish, require, row, table
from legacy import artifact

FAMILY = [
    ('C2S', '大廳/房間 C→S'),
    ('S2C', '大廳/房間 S→C'),
    ('S2S', '同向殘名'),
    ('C2H', '場上/Host C→H'),
    ('H2C', '場上/Host H→C'),
    ('C2U', 'UDP 打洞 C→U'),
    ('H2U', 'UDP 打洞 H→U'),
    ('U2C', 'UDP 打洞 U→C'),
    ('U2H', 'UDP 打洞 U→H'),
    ('G2R', '他系殘名'),
    ('R2G', '他系殘名'),
    ('ERROR_', '錯誤碼'),
    ('MAX_', '長度上限'),
    ('B_', '組裝巨集'),
    ('PACKET_', '舊名'),
    ('HOST_', '舊名'),
]

DUP_OK = {
    # redefinition with the same value is benign; different values are not
}


def family_of(name: str) -> str:
    for prefix, label in FAMILY:
        if name.startswith(prefix):
            return prefix
    return '其他'


def parse(text: str):
    active = []  # (line, name, value:int, comment, family)
    empty = []
    expr = []
    commented = []
    macros = []  # (line, name, body, family)
    for i, ln in enumerate(text.split('\n'), 1):
        m = re.match(r'^#define\s+([A-Za-z_]\w*)(\(.*?\))?\s*(.*)$', ln)
        if m:
            name, args, rest = m.group(1), m.group(2) or '', m.group(3)
            body, _, comment = rest.partition('//')
            body = body.strip().rstrip('\\').strip()
            comment = comment.strip()
            if args:
                macros.append((i, name + args, body, comment, family_of(name)))
            elif body == '':
                empty.append((i, name, comment, family_of(name)))
            elif re.fullmatch(r'\d+', body):
                active.append((i, name, int(body), comment, family_of(name)))
            else:
                expr.append((i, name, body, comment, family_of(name)))
            continue
        m = re.match(r'^//#define\s+(\S+)\s+(\S+)', ln)
        if m:
            commented.append((i, m.group(1), m.group(2), family_of(m.group(1))))
    return active, empty, expr, commented, macros


def run(check: bool, export: bool):
    text = artifact('PacketDef.h')
    active, empty, expr, commented, macros = parse(text)

    # evidence: the handshake masks live in the audited build
    from client import source

    src = '\n'.join(source())
    require('*a1 = 1161474809;' in src, 'handshake mask skey missing')
    require('*a2 = 394193426;' in src, 'handshake mask ckey missing')

    by_name = defaultdict(list)
    for row_ in active:
        by_name[row_[1]].append(row_)
    dupes = {n: rs for n, rs in by_name.items() if len(rs) > 1}
    for name, rs in sorted(dupes.items()):
        require(len({r[2] for r in rs}) == 1, f'duplicate {name} with different values: {rs}')

    by_value = defaultdict(set)
    value_lines = defaultdict(list)
    for i, name, value, comment, fam in active:
        by_value[value].add((name, fam))
        value_lines[value].append((i, name))
    collisions = {
        v: sorted(names) for v, names in by_value.items() if len(names) > 1
    }

    fam_counts = Counter(fam for *_, fam in active)

    with exports(export, {
        'packet-def': 'line name value family status comment',
    }) as record:
        for i, name, value, comment, fam in sorted(active):
            status = '重名' if name in dupes else ('撞號' if name in {n for v in collisions.values() for n, _ in v} else '活躍')
            record('packet-def', i, name, value, fam, status, comment)
        for i, name, comment, fam in sorted(empty):
            record('packet-def', i, name, '', fam, '空值', comment)
        for i, name, body, comment, fam in sorted(expr):
            record('packet-def', i, name, body, fam, '運算式', comment)
        for i, name, val, fam in sorted(commented):
            record('packet-def', i, name, val, fam, '註解掉', '')
        for i, name, body, comment, fam in sorted(macros):
            record('packet-def', i, name, body, fam, '巨集', comment)

    lines = [
        '# PacketDef.h 結構稽核',
        '',
        '[Packet 三層](../packet.md) · [跨版對照](legacy-ids.md) · [按 ID 查收發](opcodes.md) · [工具](../../tools/audit/packet_def.py)',
        '',
        f'`old_sourcefile/PacketDef.h` 共 {len(active)} 條數字定義、{len(macros)} 條巨集、{len(expr)} 條運算式、{len(empty)} 條空值、{len(commented)} 條註解掉。',
        '方向×編號與台版證據的對照在 [legacy-ids](legacy-ids.md)（含五份標頭）；本頁只看**這一份標頭自己的結構**：重名、撞號、空值與組裝巨集。',
        '',
        '## 各族計數',
        '',
    ]
    lines += table('前綴', '含義', '活躍定義')
    for prefix, label in FAMILY:
        if fam_counts.get(prefix):
            lines.append(row(prefix, label, fam_counts[prefix]))
    other = fam_counts.get('其他', 0)
    if other:
        lines.append(row('其他', '無前綴', other))
    lines += ['', '## 重名：同一個名稱定義兩次', '']
    lines += table('名稱', '行', '值', '註')
    for name in sorted(dupes):
        rs = dupes[name]
        lines.append(row(name, ','.join(str(r[0]) for r in rs), rs[0][2], '同值重定義' + (f'；{rs[0][3]}' if rs[0][3] else '')))
    lines += ['', '## 撞號：同一個數字多個名稱', '']
    lines += table('值', '名稱', '族', '判讀')
    for value in sorted(collisions):
        names = collisions[value]
        fams = {fam for _, fam in names}
        if all(n.startswith('MAX_') for n, _ in names):
            verdict = '同值上限常數，各自命名'
        elif value in (9001, 9002):
            verdict = '打洞雙向同訊息，刻意同號'
        elif fams & {'C2H', 'H2C'} and fams & {'C2S', 'S2C'}:
            verdict = '場上與大廳**跨族同號**；按連線分辨，不按數字'
        elif fams <= {'C2H', 'H2C'}:
            verdict = '場上兩向同號；名稱與方向相反，疑似筆誤'
        else:
            verdict = '同族或近族同號，名稱與方向需人工判讀'
        lines.append(row(value, ', '.join(n for n, _ in names), ', '.join(sorted(fams)), verdict))
    lines += [
        '',
        '## 空值與運算式',
        '',
        '`HOST_PROGRESS_GAME`（L246）只有名稱沒有值；`_PACKETDEF_H__` 是標頭守衛。`ERROR_ANTICPSVR_*` 以',
        '`ERROR_ANTICPSVR_BASECODE + n` 表示，不在十進位 ID 空間。B_BUF/B_PACKET/B_COM/B_P2P 四族巨集是',
        'body 組裝慣例：值為 little-endian memcpy、字串以 `\\0` 結尾、`B_*_DONE` 斷言已讀長度。',
        '',
        '## 註解掉的舊名（歷史地層）',
        '',
    ]
    lines += table('行', '名稱', '值', '含義')
    meanings = {
        'C2H_CHARACTER_CHARSTATE': '字元狀態（舊）',
        'C2H_CHARACTER_STATE': '被 CHARACTER_INFO 取代',
        'C2H_CHARACTER_STARTPOS': '被 CHARACTER_MOVE 取代',
        'C2H_CHARACTER_STOPPOS': '被 CHARACTER_STOP 取代',
        'PACKET_CHARACTER_MOVE': 'H2C 2001 的舊名',
        'C2H_CHARACTER_GONEXTSTATE': '與 PASSOUT 同號 1003 的舊名',
        'C2H_PG_SCENEEND': 'PG 場景結束',
    }
    for i, name, val, fam in sorted(commented):
        lines.append(row(i, name, val, meanings.get(name, '–')))
    lines += [
        '',
        '## 限制',
        '',
        '* 只讀一份標頭，不展開 include、巨集或編譯條件；不把兩份標頭視為同一編譯單元。',
        '* 「撞號」只表示名稱衝突；同號不同名可能各自正確（9001/9002）或為筆誤（6059 的 REQ/RES 同號），需按[跨版對照](legacy-ids.md)與用點判讀。',
        '* 空值、重名與註解掉的定義不代表呼叫端行為；本頁不是相容性結論。',
    ]

    publish('packet-def.md', lines, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='Compare Markdown instead of replacing files')
    cli.add_argument('--export', action='store_true', help='Write local evidence TSV to .cache/audit')
    args = cli.parse_args()
    run(args.check, args.export)
