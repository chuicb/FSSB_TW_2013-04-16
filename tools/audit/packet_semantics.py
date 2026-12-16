"""Packet semantics compilation: join legacy message names (the five old
headers' directional defines) with wire evidence (outbound composer census,
dispatch routes, body specs) and asset text correlations (packet-text.md).

Every semantic claim is a join of verifiable sources:
* names     - ``#define <DIR>_<NAME> <id>`` in old_sourcefile/*.h (file:line)
* send      - outbound-lanes.tsv compose sites (per code, with lengths)
* body      - outbound-bodies.tsv mechanical specs (per site)
* recv      - dispatch-layers.tsv handler routes (per code)
* text      - packet-text.md T_* asset-key correlations (per id)

Output: docs/generated/packet-semantics.tsv and docs/generated/packet-semantics.md

Usage: python3 packet_semantics.py [--check]
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT / 'old_sourcefile'
GEN = ROOT / 'docs' / 'generated'
OUT_TSV = GEN / 'packet-semantics.tsv'
OUT_MD = GEN / 'packet-semantics.md'

HEADERS = ['FSCommon.h', 'FSGameCommon.h', 'FSLoginCommon.h', 'NexusCommon.h',
           'PacketDef.h']
NAME_RE = re.compile(
    r'^#define\s+((?:C2S|S2C|C2H|H2C|C2U|G2R|H2U|R2G|S2S|U2C|U2H)_'
    r'[A-Za-z0-9_]+)\s+(\d+)\s*(?://\s*(.*))?$')
CONST_RE = re.compile(
    r'^const int\s+((?:C2S|S2C|C2H|H2C|C2U|G2R|H2U|R2G|S2S|U2C|U2H)_'
    r'[A-Za-z0-9_]+)\s*=\s*(\d+)\s*;?\s*(?://\s*(.*))?$')
FIELD_HINT = re.compile(r'\w+\s*\(.*\)|char\[|BYTE\b|int\b|\d+\s*B')
DIR_OF = re.compile(r'^(C2S|S2C|C2H|H2C|C2U|G2R|H2U|R2G|S2S|U2C|U2H)_')

BATCH = {'C2S': 'C→S', 'S2C': 'S→C', 'C2H': 'C→Host', 'H2C': 'Host→C',
         'C2U': 'C→U', 'G2R': 'G→R', 'H2U': 'H→U', 'R2G': 'R→G',
         'S2S': 'S→S', 'U2C': 'U→C', 'U2H': 'U→H'}

# Established family notes: only bands whose behavioural family is already
# cross-verified in this repo's docs (name evidence or peer.md/flows.md
# findings). Each note carries its evidence anchor; no invented semantics.
FAMILY_NOTES = {
    1000: ('場上角色動作族', '1000=C2H_CHARACTER_INFO／1001=C2H_CHARACTER_MOVE 命名'),
    1100: ('登入/伺服器定位族', '1100=C2S_REQ_SERVER_IPPORT 命名'),
    2000: ('頻道選擇族', '2001=C2S_REQ_CHOOSE_CHANNEL 命名'),
    3000: ('房間列表/建房族', '3001=C2S_REQ_ROOMLIST／3002=S2C_ROOM_INFO 命名'),
    5000: ('聊天族', '5001=C2S_CHAT／5002=S2C_CHAT 命名'),
    6000: ('遊戲房/隊伍族',
           '6017=S2C_TEAM_MEMBER_RES／6030=S2C_INITIALGAME_REQ 命名'),
    6100: ('技能頁/道具行為族', '6101=C2S_ENTER_SKILLPAGE_REQ 命名'),
    6200: ('角色格/道具欄族', '6201=C2S_CHARACTER_SLOT_INFO_REQ 命名'),
    6300: ('好友/紙條族', '6300=S2C_FRIEND_LIST／6301=S2C_PAPER_LIST 命名'),
    6400: ('俱樂部族', '6411=C2S_ENTER_CLUB_REQ 命名'),
    6500: ('Host AI 場上族', '6500=H2C_AI_CHARACTER 命名'),
    6700: ('場上動作族', '6702=C2H_PG_GOALIN 命名'),
    6800: ('遊戲內狀態/UI 事件族',
           '6835 累加包、6895/6896 UserList、6863 BG（peer.md §20、flows.md）'),
    7000: ('節次流程族', '7001=S2C_QUARTER_START 命名'),
    8000: ('房間等待/隊伍族', '8001=C2S_WAIT_TEAM_LIST_REQ 命名'),
    8200: ('Room AI 族（收層證據）', '分派層 Room_AI'),
    8300: ('商店/帳戶族（收層證據）', '分派層 ItemShop/SkillShop/MyItemShop'),
    8400: ('商店/帳戶族（收層證據）', '分派層 ItemShop/SkillShop/MyItemShop'),
    8600: ('賽事錦標族（收層證據）',
           '分派層 TOTournamentWholeList／TournamentMatchList'),
    9300: ('93xx 消息族', '9301/9302/9303/7112（peer.md §20）'),
    32100: ('可靠 UDP 族',
            '32100=S2C_REQUIRE_UDP_PACKET／32101=C2S_UDP_DATA 命名'),
}


def names() -> dict[int, list[tuple[str, str, int, str]]]:
    out: dict[int, list[tuple[str, str, int, str]]] = defaultdict(list)
    for f in HEADERS:
        text = (OLD / f).read_text(encoding='utf-8', errors='replace')
        for i, line in enumerate(text.splitlines(), 1):
            s = line.strip()
            m = NAME_RE.match(s) or CONST_RE.match(s)
            if m:
                comment = (m.group(3) or '').strip()
                out[int(m.group(2))].append((m.group(1), f, i, comment))
    return out


def evidence() -> tuple[dict[int, list[str]], dict[int, list[str]],
                        dict[int, set[str]], dict[int, set[str]],
                        dict[int, list[str]], dict[int, set[str]]]:
    send: dict[int, list[str]] = defaultdict(list)
    body: dict[int, list[str]] = defaultdict(list)
    recv: dict[int, set[str]] = defaultdict(set)
    text: dict[int, set[str]] = defaultdict(set)
    op_send: dict[int, list[str]] = defaultdict(list)
    sources: dict[int, set[str]] = defaultdict(set)
    for row in (GEN / 'outbound-lanes.tsv').read_text(
            encoding='utf-8').splitlines()[1:]:
        n, fn, code, length, kind = row.split('\t')
        if kind == 'compose' and code != '-1':
            send[int(code)].append(f'{fn}@L{n}({length})')
            sources[int(code)].add('lanes')
    for row in (GEN / 'outbound-bodies.tsv').read_text(
            encoding='utf-8').splitlines()[1:]:
        n, code, _size, spec = row.split('\t', 3)
        if code != '-1':
            body[int(code)].append(spec.split(':')[0].split(' ')[0]
                                   if spec != 'empty' else 'empty')
            sources[int(code)].add('bodies')
    for row in (GEN / 'dispatch-layers.tsv').read_text(
            encoding='utf-8').splitlines()[1:]:
        layer, _fn, _line, code, _handler = row.split('\t')
        recv[int(code)].add(layer.replace('CInterfaceLayer_', '')
                            .replace('CLogicLayer_', ''))
        sources[int(code)].add('dispatch')
    # opcodes.md: | ID | Hex | 直送點數 | 直送 body B | 經 wrapper | 收軌跡 |
    #             收 scope |
    for line in (GEN / 'opcodes.md').read_text(
            encoding='utf-8').splitlines():
        m = re.match(r'\| (\d+) \| [0-9A-F]{4} \| ([^|]+)\| ([^|]+)\|'
                     r' ([^|]+)\| ([^|]+)\| ([^|]+)\|', line)
        if m:
            i = int(m.group(1))
            direct = m.group(2).strip()
            sizes = m.group(3).strip()
            trace = m.group(5).strip()
            scope = m.group(6).strip()
            if direct != '–':
                op_send[i].append(f'op:{direct}點({sizes})')
                sources[i].add('opcodes')
            if trace != '–':
                for layer in scope.split(','):
                    layer = layer.strip()
                    if layer:
                        recv[i].add(layer)
                sources[i].add('opcodes')
    for line in (GEN / 'packet-text.md').read_text(
            encoding='utf-8').splitlines():
        m = re.match(r'\| (\d+) \| (送|收) \| [^|]+\| [^|]+\| (T_[A-Z0-9_]+) \|',
                     line)
        if m:
            text[int(m.group(1))].add(m.group(3))
            sources[int(m.group(1))].add('text')
    return send, body, recv, text, op_send, sources


CLS_DEF_RE = re.compile(
    r'^[A-Za-z_][\w \*]*?(?:__\w+call\s+)?(C[A-Za-z0-9_]+)::(sub_[0-9A-Fa-f]+)\(')


def fn_classes() -> dict[str, set[str]]:
    """Class-attributed function definitions in the decompiled source."""
    out: dict[str, set[str]] = defaultdict(set)
    src = (ROOT / 'FreeStyleU_DEVM.exe.c').read_text(
        encoding='utf-8', errors='replace')
    for line in src.splitlines():
        if line[:1].isalpha():
            m = CLS_DEF_RE.match(line)
            if m:
                out[m.group(2)].add(m.group(1))
    return out


CALL_RE = re.compile(r'\b(sub_[0-9A-Fa-f]{5,8})\(')


def caller_classes() -> dict[str, set[str]]:
    """One-level caller attribution: fn -> enclosing classes of its call
    sites (only class-method bodies; same body boundary rule as
    dispatch_table.body_range)."""
    src = (ROOT / 'FreeStyleU_DEVM.exe.c').read_text(
        encoding='utf-8', errors='replace')
    lines = src.splitlines()
    fn_starts: list[tuple[int, str, str]] = []
    for i, line in enumerate(lines):
        if line[:1].isalpha():
            m = CLS_DEF_RE.match(line)
            if m:
                fn_starts.append((i, m.group(2), m.group(1)))
    bounds = [s[0] for s in fn_starts]
    out: dict[str, set[str]] = defaultdict(set)
    import bisect
    for i, line in enumerate(lines):
        if 'sub_' not in line:
            continue
        j = bisect.bisect_right(bounds, i) - 1
        if j < 0:
            continue
        start = bounds[j]
        k = bisect.bisect_right(bounds, start)
        end = bounds[k] if k < len(bounds) else len(lines)
        if i < end:
            cls = fn_starts[j][2]
            for c in CALL_RE.findall(line):
                out[c].add(cls)
    return out


def text_themes(keys: set[str]) -> list[str]:
    """Collapse T_* asset keys to their top-level theme prefixes."""
    return sorted({'_'.join(k.split('_')[:2]) for k in keys})


def purpose_of(i: int, ns, txt: set[str], send_fns: list[str],
               fcls: dict[str, set[str]], callers: dict[str, set[str]],
               rcv: set[str], band_exemplars: dict[int, list[str]]) -> str:
    """Evidence tokens describing purpose; no invented semantics."""
    toks = []
    if ns:
        toks.append('名:' + '/'.join(sorted({n for n, _, _, _ in ns})))
    themes = text_themes(txt)
    if themes:
        toks.append('文案:' + '/'.join(themes[:3]))
    doms = sorted({w for w in ('ITEM', 'SKILL', 'SHOP', 'CARD', 'COSTUME',
                              'CLUB', 'TOUR')
                   if any(w in k for k in txt)})
    if doms:
        toks.append('資產:' + '/'.join(doms))
    classes: set[str] = set()
    call_cls: set[str] = set()
    for fn in send_fns:
        name = fn.split('@')[0]
        if fcls.get(name):
            classes |= fcls[name]
        elif 0 < len(callers.get(name, ())) <= 3:
            call_cls |= callers[name]
    if classes:
        toks.append('送層:' + '/'.join(sorted(classes)[:3]))
    if call_cls:
        toks.append('呼層:' + '/'.join(sorted(call_cls)[:3]))
    fam = FAMILY_NOTES.get(i // 100 * 100)
    if fam and not (ns or classes or call_cls):
        toks.append(f'族:{fam[0]}')
    elif not ns and not (classes or call_cls) and not themes \
            and band_exemplars.get(i // 100 * 100):
        toks.append('帶例:' + ';'.join(band_exemplars[i // 100 * 100][:2]))
    if not toks and rcv:
        toks.append('收域:' + '/'.join(sorted(rcv)[:3]))
    return ' · '.join(toks) or '—'


def build() -> tuple[str, str]:
    nm = names()
    send, body, recv, text, op_send, sources = evidence()
    fcls = fn_classes()
    callers = caller_classes()
    ids = sorted(set(nm) | set(send) | set(recv) | set(op_send) | set(text))
    band_exemplars: dict[int, list[str]] = defaultdict(list)
    for i in sorted(nm):
        b = i // 100 * 100
        if len(band_exemplars[b]) < 3:
            band_exemplars[b].append(f'{i}={min({n for n, _, _, _ in nm[i]})}')
    rows = [('id\tdirection\tnames\tnames_src\theader_fields\tsend_sites\t'
             'body_kinds\trecv_layers\ttext_keys\tpurpose\tstatus\tsources')]
    stats = defaultdict(int)
    for i in ids:
        ns = nm.get(i, [])
        if ns:
            sources[i].add('headers')
        dirs = {DIR_OF.match(n).group(1) for n, _, _, _ in ns}
        dirs_s = '/'.join(sorted(BATCH[d] for d in dirs)) if dirs else '—'
        names_s = ','.join(sorted({n for n, _, _, _ in ns})) or '—'
        src_s = ';'.join(sorted({f'{f}:{ln}' for _, f, ln, _ in ns})) or '—'
        fields = ';'.join(sorted({c for _, _, _, c in ns if c})) or '—'
        snd = send.get(i, []) or op_send.get(i, [])
        bod = body.get(i, [])
        rcv = recv.get(i, set())
        txt = text.get(i, set())
        # status: direction vs evidence cross-check
        has_c2s = 'C2S' in dirs or 'C2H' in dirs
        has_s2c = 'S2C' in dirs or 'H2C' in dirs
        ev_send, ev_recv = bool(snd), bool(rcv)
        if ns and (has_c2s or has_s2c):
            if (has_c2s and ev_send and not ev_recv) or \
               (has_s2c and ev_recv and not ev_send):
                status = 'named+evidence'
            elif has_c2s and has_s2c:
                status = 'named+alias'
            elif ev_send and ev_recv:
                status = 'named+bidir-evidence'
            elif ev_send or ev_recv:
                status = 'named+one-side'
            else:
                status = 'named-only'
        elif ns:
            status = 'named+other-dir'
        else:
            status = 'evidence-only'
        if len({n for n, _, _, _ in ns}) > 1 and status.startswith('named'):
            status += '+multi-name'
        stats[status] += 1
        purpose = purpose_of(i, ns, txt, snd, fcls, callers, rcv,
                             band_exemplars)
        rows.append(f'{i}\t{dirs_s}\t{names_s}\t{src_s}\t{fields}\t'
                    f'{len(snd)}\t{",".join(sorted(set(bod))) or "—"}\t'
                    f'{",".join(sorted(rcv)) or "—"}\t'
                    f'{",".join(sorted(txt)[:4]) or "—"}\t{purpose}\t'
                    f'{status}\t{",".join(sorted(sources.get(i, ()))) or "—"}')

    tsv = '\n'.join(rows) + '\n'
    named = sum(1 for i in ids if nm.get(i))
    with_fields = sum(1 for i in ids
                      if any(c for _, _, _, c in nm.get(i, [])))
    with_text = sum(1 for i in ids if text.get(i))
    md = [
        '# Packet 語意統合表：舊名 × 線上證據 × Asset 文案',
        '',
        ('[主線索引](opcodes.md) · [舊名聯查](legacy-ids.md) · '
         '[文案交集](packet-text.md) · [出站 body](outbound-bodies.tsv via '
         '../tcp.md) · [總樞紐](../packet.md)'),
        '',
        (f'聯合 {len(ids)} 個 ID：舊標頭命名 **{named}**（五標頭 '
         f'{sum(len(v) for v in nm.values())} 行定義，其中 **{with_fields}** '
         f'帶欄位/沿革註解）、出站組裝 '
         f'{len(send)}、入站分派 {len(recv)}、Asset 文案相關 {with_text}。'
         '每一 ID 的名稱來源（檔:行）、標頭欄位註解、組裝站、body 形、收方層、'
         '文案鍵、交叉狀態皆在 [packet-semantics.tsv](packet-semantics.tsv)。'),
        '',
        '## 交叉狀態分佈',
        '',
        '| 狀態 | 數 | 義 |',
        '| --- | --- | --- |',
    ]
    desc = {
        'named+evidence': '舊名方向與線上證據吻合（名實對號）',
        'named+alias': '同 ID 多名（跨標頭別名組）',
        'named+bidir-evidence': '命名＋收送雙向證據',
        'named+one-side': '命名＋單向證據（另一向未見）',
        'named-only': '僅見舊名（台版無收送證據）',
        'named+other-dir': '非 C2S/S2C 方向命名（場上/中繼）',
        'named+multi-name': '（後綴）同 ID 異名 ≥2',
        'evidence-only': '僅線上證據（台版新碼或舊名缺列）',
    }
    for k in sorted(stats, key=lambda x: -stats[x]):
        base = k.split('+multi')[0]
        md.append(f'| {k} | {stats[k]} | {desc.get(k, desc.get(base, "—"))} |')
    md += [
        '',
        '## 號碼帶地圖（帶例 × 已證族）',
        '',
        ('帶例＝同帶命名首例（證據）；族＝本 repo 已交叉驗證的行為級族註（附錨）。'
         '用途語意逐 ID 在 TSV 的 purpose 列（名/文案主題/送層=組裝函所屬類/'
         '呼層=組裝函呼叫者類/族/帶例 證據令牌；類證優於族註防帶註誤導）。'),
        '',
        '| 帶 | 命名 | 未名 | 帶例 | 族註 |',
        '| --- | --- | --- | --- | --- |',
    ]
    band_counts: dict[int, list[int]] = defaultdict(lambda: [0, 0])
    for i in ids:
        band_counts[i // 100 * 100][0 if nm.get(i) else 1] += 1
    for b in sorted(band_counts):
        named_b, un_b = band_counts[b]
        if named_b + un_b < 3:
            continue
        ex = ';'.join(band_exemplars.get(b, [])[:2]) or '—'
        fam = FAMILY_NOTES.get(b)
        fam_s = f'{fam[0]}（{fam[1]}）' if fam else '—'
        md.append(f'| {b}–{b + 99} | {named_b} | {un_b} | {ex} | {fam_s} |')
    md += [
        '',
        '## 重點對號（認證/心跳/隊伍/初始）',
        '',
        '| ID | 舊名 | 線上證據 | 狀態 |',
        '| --- | --- | --- | --- |',
    ]
    for i in (1003, 1004, 1023, 1024, 1031, 20000, 6017, 6020, 6024, 6025,
              6030, 6083, 6084, 6895):
        ns = nm.get(i, [])
        names_s = ','.join(sorted({n for n, _, _, _ in ns})) or '—'
        snd = send.get(i, [])
        rcv = recv.get(i, set())
        ev = f'{len(snd)} 送點' if snd else ''
        ev += f'／{len(rcv)} 收層' if rcv else ''
        rows_i = [r for r in rows[1:] if r.startswith(f'{i}\t')]
        st = rows_i[0].split('\t')[-1] if rows_i else '—'
        md.append(f'| {i} | {names_s} | {ev or "—"} | {st} |')
    md += [
        '',
        '## 使用與紅線',
        '',
        ('* 名稱為**舊標頭行為級語意**（請求/回應/事件名），可作伺服器 API 命名；'
         '數值/規則語意不推測（紅線：遊戲語意不猜）。'),
        ('* 同 ID 多名（別名組）表示舊標頭跨用途複用——台版用途須以線上證據為準，'
         '不以單名代全。'),
        ('* 「僅線上證據」＝台版新碼或舊名缺列（legacy-ids.md「台表未列」不證實'
         '不存在）；「僅見舊名」＝此端無收送證據。'),
        (f'* 語意覆蓋：**{sum(1 for r in rows[1:] if r.split(chr(9))[9] != "—")}'
         f'/{len(ids)}**（含至少一項證據令牌）；餘 '
         f'{sum(1 for r in rows[1:] if r.split(chr(9))[9] == "—")} 碼無名/文案/'
         '族/帶例資證，依紅線**留白**（不臆造用途）。'),
        '* 文案鍵為**同函式共現**線索（packet-text.md 方法論），非執行路徑證明。',
    ]
    return tsv, '\n'.join(md) + '\n'


def main() -> int:
    tsv, md = build()
    if '--check' in sys.argv:
        for path, want in ((OUT_TSV, tsv), (OUT_MD, md)):
            if not path.exists() or path.read_text(encoding='utf-8') != want:
                print(f'packet_semantics: {path} drift; rerun', file=sys.stderr)
                return 1
        print('packet_semantics: up to date')
        return 0
    OUT_TSV.write_text(tsv, encoding='utf-8')
    OUT_MD.write_text(md, encoding='utf-8')
    print(f'packet_semantics: wrote {OUT_TSV.name} + {OUT_MD.name} '
          f'({len(tsv.splitlines()) - 1} IDs)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
