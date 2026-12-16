"""FS*Common header audit: body vocabulary, constants, and the 42 receive-gap cross.

`old_sourcefile/FSCommon.h`, `FSGameCommon.h`, `FSLoginCommon.h`, `NexusCommon.h` (all
SHA-pinned via legacy.py) carry the payload struct vocabulary and the protocol constants
that the missing message-builder .cpp files once used. This tool inventories every struct
(field list, packed width), every constant family (including the hard-coded `GAMEKEY` that
the audited binary copies at 13 sites), and cross-checks the 42 receive-gap IDs against
[PacketDef](generated/packet-def.md) names. It never infers an ID-to-struct mapping: the
call sites are not in the archive. No client code execution.
"""

from __future__ import annotations

import argparse
import re
from collections import Counter

from client import exports, publish, require, row, table
from legacy import artifact

HEADERS = ('FSCommon.h', 'FSGameCommon.h', 'FSLoginCommon.h', 'NexusCommon.h')

WIDTHS = {
    'int': 4, 'UINT': 4, 'long': 4, 'DWORD': 4, 'BOOL': 4,
    'short': 2, 'WORD': 2,
    'BYTE': 1, 'char': 1, 'bool': 1,
    'float': 4, 'double': 8, '__int64': 8,
}

# (ID, 列, 分類) — exactly the rows docs/generated/receive-gaps.md publishes
GAPS = [
    1302, 1503, 3018, 3052, 3514, 6055, 6060, 6076, 6086, 6171, 6360, 6386,
    6453, 6877, 7013, 7071, 7095, 7101, 8017, 8064, 8107, 8280, 8281, 8302,
    8352, 8365, 8388, 8405, 8408, 8417, 8418, 8421, 8431, 8610, 8803, 9191,
    9201, 9256, 9322, 9450, 12002, 20001,
]

GAMEKEY = 'A187FC0631150D53'


def strip_comments(text: str) -> str:
    return re.sub(r'//[^\n]*|/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m[0]), text, flags=re.DOTALL)


def constants(text: str):
    out = {}
    for m in re.finditer(r'^#define\s+(\w+)\s+([^\n/]+)', text, re.MULTILINE):
        out[m.group(1)] = m.group(2).strip()
    return out


def eval_width(expr: str, consts: dict) -> int | None:
    expr = expr.strip()
    if re.fullmatch(r'\d+', expr):
        return int(expr)
    for name, val in consts.items():
        expr = re.sub(rf'\b{name}\b', f'({val})', expr)
    if re.fullmatch(r'[\d\s()+\-*/]+', expr):
        try:
            return int(eval(expr, {'__builtins__': {}}, {}))
        except (SyntaxError, NameError, TypeError, ValueError, ZeroDivisionError):
            return None
    return None


def structs(name: str, text: str, consts: dict):
    code = strip_comments(text)
    out = []
    for m in re.finditer(
        r'typedef struct\s+(\w+)\s*(?::\s*public\s+(\w+)\s*)?\{(.*?)\}\s*(\w+)\s*;',
        code, re.DOTALL,
    ):
        tag, base, body, alias = m.groups()
        fields = []
        for ln in body.split('\n'):
            ln = ln.strip()
            if not ln or '(' in ln or ln.startswith(('public:', 'private:', 'protected:', 'enum', 'struct', '}')):
                continue
            fm = re.fullmatch(r'([A-Za-z_]\w*)\s+(\**)\s*(\w+)\s*(\[[^\]]*\])?\s*(\[[^\]]*\])?\s*;', ln)
            if not fm:
                continue
            ftype, stars, fname, arr, arr2 = fm.groups()
            if stars:
                fields.append((ftype, fname + '*', '未知'))
                continue
            if arr or arr2:
                w = 1
                label = ''
                for a in (arr, arr2):
                    if a:
                        w = w * (eval_width(a[1:-1], consts) or 0) or None
                        label += a
                if w is None or w == 0:
                    fields.append((ftype, fname + label, '未知'))
                else:
                    fields.append((ftype, fname + label, w))
            else:
                w = WIDTHS.get(ftype)
                fields.append((ftype, fname, '未知' if w is None else w))
        width = sum(w for _, _, w in fields if isinstance(w, int))
        out.append({
            'tag': tag, 'alias': alias, 'base': base, 'line': text[:m.start()].count('\n') + 1,
            'fields': fields,
            'packed': width if fields and all(isinstance(w, int) for _, _, w in fields) else None,
            'file': name,
        })
    return out


def gap_rows():
    return GAPS


def run(check: bool, export: bool):
    import packet_def

    ptext = artifact('PacketDef.h')
    active, *_ = packet_def.parse(ptext)
    names = {}
    for _, n, v, _, f in active:
        names.setdefault(v, []).append((n, f))

    consts = {}
    struct_lists = {}
    for name in HEADERS:
        text = artifact(name)
        consts.update(constants(text))
        struct_lists[name] = structs(name, text, consts)

    all_structs = [s for lst in struct_lists.values() for s in lst]
    for s in all_structs:
        require(s['fields'], f"{s['file']}:{s['line']} {s['tag']} has no parsable fields")
    tags = Counter(s['tag'] for s in all_structs)
    for tag, c in tags.items():
        require(c == 1, f'struct {tag} defined {c} times')

    # GAMEKEY: same literal in the old header and the audited binary
    require(consts.get('GAMEKEY') == f'"{GAMEKEY}"', 'GAMEKEY literal')
    from client import source

    src = '\n'.join(source())
    sites = src.count(GAMEKEY)
    require(sites >= 13, f'GAMEKEY sites: {sites}')

    # the 42 gaps exactly match what receive-gaps.md publishes (first table only)
    from pathlib import Path

    rg = (Path(__file__).resolve().parents[2] / 'docs/generated/receive-gaps.md').read_text(encoding='utf-8')
    first_table = rg.split('| ID |')[1]
    rows = []
    for ln in first_table.split('\n'):
        m = re.match(r'^\| (\d+) \| (\d+) \| ([^|]+) \| ([^|]+) \|', ln)
        if m:
            rows.append(m)
        elif rows and not ln.startswith('|'):
            break
    listed = [int(m.group(1)) for m in rows]
    require(sorted(listed) == sorted(GAPS), f'receive-gaps rows drift: {listed}')
    gap_class = {int(m.group(1)): (m.group(3), m.group(4)) for m in rows}

    with exports(export, {
        'fs-constants': 'name value file comment',
        'fs-structs': 'file line tag base fields packed',
        'fs-gaps': 'id name family class body',
    }) as record:
        for name in HEADERS:
            text = artifact(name)
            for m in re.finditer(r'^#define\s+(\w+)\s+([^\n/]*?)\s*(?://(.*))?$', text, re.MULTILINE):
                record('fs-constants', m.group(1), m.group(2).strip(), name, (m.group(3) or '').strip())
        for s in all_structs:
            fields = '; '.join(f'{t} {n}' for t, n, _ in s['fields'])
            record('fs-structs', s['file'], s['line'], s['tag'], s['base'] or '', fields, s['packed'] if s['packed'] is not None else '未知')
        for gid in GAPS:
            ns = names.get(gid, [])
            n = ns[0] if ns else ''
            fam = ns[0][1] if ns else ''
            cls = gap_class.get(gid, ('', ''))[0].strip()
            record('fs-gaps', gid, n or '未見名稱', fam or '–', cls, '組包點佚失，欄位不可還原')

    lines = [
        '# FS*Common：body 詞彙、常數與 42 個缺口 ID',
        '',
        '[receive-gaps](receive-gaps.md) · [PacketDef 結構](packet-def.md) · [TCP 讀法](../tcp.md) · [工具](../../tools/audit/fs_common.py)',
        '',
        '`old_sourcefile` 的四份 Common 標頭（SHA 鎖定）是 body 的**型別層**：',
        f'{len(all_structs)} 個結構與常數族。組包/拆包的 .cpp 未隨附，**ID↔結構的對應不可還原**；',
        '本頁把能證的分三塊：常數、結構欄位、42 個缺口 ID 的名字對讀。',
        '',
        '## GAMEKEY：兩版同一把寫死的鍵',
        '',
        f'`FSCommon.h` 定義 `GAMEKEY "{GAMEKEY}"`（16 字元，`MAX_GAMEKEY_LENGTH = 16`）。受審版 `FreeStyleU_DEVM.exe.c`',
        f'有 **{sites} 處** `strcpy(..., "{GAMEKEY}")`，多數伴隨 `memcpy(..., 0x29)`（41 bytes）自物件 +1416 取材——',
        '登入/認證組包的常數段。**兩版常數相同是逐字證據**；但鍵在協議中的角色（比對欄位、加鹽種子或僅佔位）',
        '取決於佚失的呼叫端，本頁不推定。',
        '',
        '## 認證與長度常數',
        '',
    ]
    lines += table('名稱', '值', '出處', '含義')
    const_rows = [
        ('MAX_USERID_LENGTH', '14', 'FSCommon.h', 'GameID 字串上限'),
        ('MAX_PASSWORD_LENGTH', '8', 'FSCommon.h', '密碼上限'),
        ('MAX_USERKEY_LENGTH', '32', 'FSCommon.h', 'userkey 上限'),
        ('MAX_LOGINKEY_LENGTH', '36', 'FSCommon.h', 'loginkey 上限'),
        ('MAX_GAMEKEY_LENGTH', '16', 'FSCommon.h', 'gamekey 上限＝GAMEKEY 字面長'),
        ('MAX_SSN1_LENGTH / MAX_SSN2_LENGTH', '6 / 7', 'FSCommon.h', '身份欄位（舊制）'),
        ('MAX_ENCODED_VERSION_LENGTH', '36', 'FSCommon.h', '版本字串上限'),
        ('NET_CLIENT_TIME_OUT', '1000*60*10', 'FSCommon.h', '10 分鐘（表達式）'),
        ('MAX_LOGINID_LENGTH / MAX_GAMEID_LENGTH', '128 **與** 14', 'NexusCommon.h', '**同名重定義**（L35/36 vs L39/40），先到先得，後值不生效'),
        ('MAX_UKEY_LENGTH', '36', 'NexusCommon.h', 'ukey 上限'),
    ]
    for a, b, c, d in const_rows:
        lines.append(row(a, b, c, d))
    lines += [
        '',
        '另有頻道型（`CHANNEL_TYPE_ROOKIE/MAJOR/ALLSTAR/FREE` 0–3）、位置代碼（`CFGCODE_STAT_CENTER`…`SHOOT_GUARD` 1–7）、',
        '遊戲模式（`CFGCODE_GMODE_NORMAL/1ON1/PRACTICE/3MAN/CHALLENGE/COMMANDER` 0/1/8/9/10/11）與房間常數',
        '（`MAX_ROOM_MEMBER_NUM 10`、`MAX_ROOM_PER_PAGE 8`）。完整清單匯出 `fs-constants.tsv`。',
        '',
        '## 結構清單',
        '',
        '寬度＝欄位寬度總和（packed）；`未知` 表含指標或未識型別。方法與建構子已略。含 padding 的 `sizeof`',
        '取決於編譯對齊，**不等於** packed；`B_BUF_ADD_STRUCTURE` 用的是 `sizeof`，故 padding 是否上線由組包端決定。',
        '',
    ]
    lines += table('結構', '檔/行', '欄位（型別 名稱）', 'packed')
    for s in sorted(all_structs, key=lambda s: (s['file'], s['line'])):
        fields = ', '.join(f'{t} {n}' for t, n, _ in s['fields'][:6])
        if len(s['fields']) > 6:
            fields += f' …共 {len(s["fields"])} 欄'
        if s['base']:
            fields = f'（: public {s["base"]}）' + fields
        lines.append(row(s['tag'], f'{s["file"]}:{s["line"]}', fields, s['packed'] if s['packed'] is not None else '未知'))
    lines += [
        '',
        '兩處值得注意：`SFSGameIDInfo.szGameID[MAX_USERID_LENGTH]` 用 14 **不帶 +1**，與 `SRankInfo.szGameID[15]` 不一致；',
        '`SFSUDPCheckInfo`（szGameID＋雙通道回應計數/時間）是[打洞](../peer.md)延遲量測的負載結構。',
        '',
        '## 42 個缺口 ID 的名字對讀',
        '',
        '[receive-gaps](receive-gaps.md) 的 42 個 ID 在主 TCP 收端**沒有 body 取用軌跡**。查 [PacketDef](packet-def.md)：',
        f'**{sum(1 for g in GAPS if g in names)} 個有名**、{sum(1 for g in GAPS if g not in names)} 個連名稱都沒有定義。',
        '有名字只證方向×編號的稱呼，**不證 body 欄位**；組包點佚失，欄位不可還原。',
        '',
    ]
    lines += table('ID', 'PacketDef 名', '族', '收端分類', 'body 判定')
    for gid in GAPS:
        ns = names.get(gid, [])
        cls = gap_class.get(gid, ('', ''))[0].strip()
        lines.append(row(gid, ns[0][0] if ns else '未見名稱', ns[0][1] if ns else '–', cls or '–', '欄位不可還原'))
    lines += [
        '',
        '## 限制',
        '',
        '* 結構只證**型別層**；哪個 ID 攜帶哪個結構在佚失的組包 .cpp，本頁不做配對。',
        '* packed 寬度是欄位寬度和；實際 `sizeof` 含 padding，兩者都不代表線上長度。',
        '* `GAMEKEY` 相同只證常數沿用；協議角色、是否入運算都不推定。',
        '* 42 個 ID 的分類沿用 [receive-gaps](receive-gaps.md)；本頁不改判其路由證據。',
    ]

    publish('fs-common.md', lines, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='Compare Markdown instead of replacing files')
    cli.add_argument('--export', action='store_true', help='Write local evidence TSV to .cache/audit')
    args = cli.parse_args()
    run(args.check, args.export)
