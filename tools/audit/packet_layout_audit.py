"""Header field-layout x mechanical fill-spec cross audit.

The five old headers' directional defines carry inline field-layout
comments (e.g. 1003 C2S_REQ_USERCERT: strUserID(char[MAX_LOGINID_LENGTH]),
strUkey(char[MAX_UKEY_LENGTH])). outbound-fills.tsv carries the raw
per-site buffer fill statements parsed from the decompiled composer.
This generator reconstructs each documented layout variant (resolving
MAX_* constants, recording redefinition ambiguities) and each site's
write events (offset, size), then scores per-field alignment per site
shape.

Verdicts per (code, shape):
* 全對位   - every resolvable documented field has an exact (offset,size)
             write event
* 部分對位 - some fields aligned
* 異位     - a documented offset is written with a different size
  (divergence flag: comment and wire disagree)
* 未對位   - no field aligned
* 不可驗   - no resolvable fields or no fill events

Findings surfaced by construction:
* variant contradictions (two headers documenting different field orders
  for the same code — the wire is the arbiter, both are recorded)
* ambiguous constants (e.g. MAX_LOGINID_LENGTH = 14 or 128 under _ID128)
* receive-side codes have no compose fills (decode-side analysis is a
  separate layer; not a failure of this audit)

Output: docs/generated/packet-layout-audit.md

Usage: python3 packet_layout_audit.py [--check]
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT / 'old_sourcefile'
GEN = ROOT / 'docs' / 'generated'
OUT = GEN / 'packet-layout-audit.md'

HEADERS = ['FSCommon.h', 'FSGameCommon.h', 'FSLoginCommon.h', 'NexusCommon.h',
           'PacketDef.h']
NAME_RE = re.compile(
    r'^#define\s+((?:C2S|S2C|C2H|H2C)_[A-Za-z0-9_]+)\s+(\d+)\s*(?://\s*(.*))?$')
PAIR_RE = re.compile(r'([A-Za-z_]\w*)\s*\(\s*([^)]+?)\s*\)')
CONST_RE = re.compile(r'#define\s+(MAX_[A-Z0-9_]+)\s+(\d+)')
SIMPLE = ((r'^(BYTE|char|bool|UINT8)$', 1),
          (r'^(WORD|short|__int16|unsigned __int16|UINT16)$', 2),
          (r'^(int|DWORD|float|__int32|unsigned int|long|UINT)$', 4),
          (r'^(__int64|double|LONGLONG)$', 8))
WRITE_RES = (
    re.compile(r'memcpy\(&?\w+(?:\[(\d+)\])?,[^,]+,\s*(0x[0-9A-Fa-f]+|\d+)u?\)'),
    re.compile(r'\*\(_DWORD \*\)&?\w+\[(\d+)\]'),
    re.compile(r'\*\(_WORD \*\)&?\w+\[(\d+)\]'),
)


def constants() -> tuple[dict[str, int], dict[str, set[int]]]:
    """(chosen map, ambiguity map) — headers may redefine a constant
    (e.g. MAX_LOGINID_LENGTH is 128 under _ID128 else 14)."""
    vals: dict[str, set[int]] = defaultdict(set)
    for f in HEADERS:
        for line in (OLD / f).read_text(
                encoding='utf-8', errors='replace').splitlines():
            m = CONST_RE.match(line.strip())
            if m:
                vals[m.group(1)].add(int(m.group(2)))
    chosen = {k: max(v) for k, v in vals.items()}
    amb = {k: v for k, v in vals.items() if len(v) > 1}
    return chosen, amb


def type_size(t: str, consts: dict[str, int]) -> int | None:
    t = t.strip()
    m = re.match(r'char\[(\w+)\]', t)
    if m:
        v = m.group(1)
        if v.isdecimal():
            return int(v)
        return consts.get(v)
    for pat, sz in SIMPLE:
        if re.match(pat, t):
            return sz
    return None


def layouts(consts: dict[str, int]) -> dict[int, list[
        tuple[str, list[tuple[str, int | None]]]]]:
    """code -> [(source, [(field, size|None)])] — every commented variant."""
    out: dict[int, list[tuple[str, list[tuple[str, int | None]]]]] = (
        defaultdict(list))
    for f in HEADERS:
        for i, line in enumerate((OLD / f).read_text(
                encoding='utf-8', errors='replace').splitlines(), 1):
            m = NAME_RE.match(line.strip())
            if not (m and m.group(3)):
                continue
            fields = PAIR_RE.findall(m.group(3))
            if fields:
                out[int(m.group(2))].append(
                    (f'{f}:{i}',
                     [(n, type_size(t, consts)) for n, t in fields]))
    return out


def site_writes() -> dict[int, list[tuple[int, set[tuple[int, int]], int]]]:
    """code -> [(site_line, {(offset, size)}, n_events)] from fills."""
    out: dict[int, list[tuple[int, set[tuple[int, int]], int]]] = defaultdict(
        list)
    rows = (GEN / 'outbound-fills.tsv').read_text(
        encoding='utf-8').splitlines()[1:]
    for row in rows:
        line, code, _buf, _shape, fills = row.split('\t', 4)
        if code == '-1':
            continue
        events: set[tuple[int, int]] = set()
        n_ev = 0
        for stmt in fills.split('⏐'):
            stmt = stmt.strip()
            hit = False
            m = WRITE_RES[0].search(stmt)
            if m:
                off = int(m.group(1) or 0)
                size = int(m.group(2), 0)
                events.add((off, size))
                hit = True
            else:
                m2 = WRITE_RES[1].search(stmt)
                m3 = WRITE_RES[2].search(stmt)
                if m2:
                    events.add((int(m2.group(1)), 4))
                    hit = True
                elif m3:
                    events.add((int(m3.group(1)), 2))
                    hit = True
            if hit:
                n_ev += 1
        if events:
            out[int(code)].append((int(line), events, n_ev))
    return out


TOP_DEF_RE = re.compile(r'^[_a-zA-Z].*\(')
READ_MEMCPY_RE = re.compile(
    r'(?<!q)memcpy\([^,]+,\s*[^,]*?\b(Src|a2)\b[^,]*,\s*(0x[0-9A-Fa-f]+|\d+)u?\)')
READ_DW_RE = re.compile(
    r'\*\(_DWORD \*\)\s*(?:\([^)]*\)\s*)?(Src|a2)\b')
READ_W_RE = re.compile(
    r'\*\(_WORD \*\)\s*(?:\([^)]*\)\s*)?(Src|a2)\b')
# R105: explicit `(_BYTE *)` cast derefs are the same evidence class as
# the _DWORD/_WORD rules (the R55 census simply lacked the byte width).
# Bare typed derefs (`v = *a2`) stay OUT: their width is only reliable
# from the parser-cursor advance (`Src = a2 + 1`) — see the gameid
# trio's hand-verified layouts in server/src/gameid.ts.
READ_B_RE = re.compile(
    r'\*\(_BYTE \*\)\s*(?:\([^)]*\)\s*)?(Src|a2)\b')


def handler_reads() -> dict[int, dict[str, list[int]]]:
    """code -> {handler_fn: [read sizes]} — decode-side read events
    (memcpy literal sizes, _DWORD/_WORD register reads) inside each
    dispatch handler's body. Branch-dependent; helper-mediated reads are
    invisible — the extraction is partial by construction."""
    handlers: dict[int, set[str]] = defaultdict(set)
    for row in (GEN / 'dispatch-layers.tsv').read_text(
            encoding='utf-8').splitlines()[1:]:
        _layer, _fn, _line, code, handler = row.split('\t')
        if code != '-1' and handler:
            handlers[int(code)].add(handler)
    want = {h for hs in handlers.values() for h in hs}
    src = (ROOT / 'FreeStyleU_DEVM.exe.c').read_text(
        encoding='utf-8', errors='replace')
    lines = src.splitlines()
    bodies: dict[str, tuple[int, int]] = {}
    for i, line in enumerate(lines):
        # R105: `line[:1].isalpha()` dropped every `_DWORD *`-returning
        # handler definition (leading underscore) — the read census was
        # blind to all of them (e.g. the whole IDCheck rename family).
        if (line[:1].isalpha() or line[:1] == '_') \
                and not line.rstrip().endswith(';') \
                and '(' in line and not line.startswith(' '):
            for h in want:
                if h + '(' in line and h not in bodies:
                    end = i + 1
                    while end < len(lines) and not (
                            TOP_DEF_RE.match(lines[end])
                            and not lines[end].startswith(' ')):
                        end += 1
                    bodies[h] = (i, end)
    out: dict[int, dict[str, list[int]]] = defaultdict(dict)
    for code, hs in handlers.items():
        for h in hs:
            if h not in bodies:
                continue
            s, e = bodies[h]
            sizes: list[int] = []
            for j in range(s, e):
                t = lines[j]
                # deref operand must be the wire pointer (Src/a2) on the
                # assignment RHS — excludes L348574-style writes and
                # L348361-style vtable-call cast matches (R62).
                rhs = t.partition('=')[2] if '=' in t else ''
                m = READ_MEMCPY_RE.search(t)
                if m:
                    sizes.append(int(m.group(2), 0))
                elif READ_DW_RE.search(rhs):
                    sizes.append(4)
                elif READ_W_RE.search(rhs):
                    sizes.append(2)
                elif READ_B_RE.search(rhs):
                    sizes.append(1)
            if sizes:
                out[code][h] = sizes
    return out


def expected_fields(fields: list[tuple[str, int | None]]
                    ) -> list[tuple[str, int, int]]:
    """Cumulative offsets; skip fields after an unresolved one."""
    exp: list[tuple[str, int, int]] = []
    off = 0
    ok = True
    for n, sz in fields:
        if sz is None:
            ok = False
            continue
        if ok:
            exp.append((n, off, sz))
        off += sz
    return exp


def build() -> str:
    consts, amb = constants()
    lays = layouts(consts)
    writes = site_writes()
    md = [
        '# 標頭欄位佈局 × 機械填寫規格 對質',
        '',
        ('[語意統合](packet-semantics.md) · [出站 body](outbound-bodies.tsv) · '
         '[出站 fills](outbound-fills.tsv) · [Asset 交叉](packet-asset.md) · '
         '[總樞紐](../packet.md)'),
        '',
        ('五標頭定義行內的欄位註解（name(type) 形）＝**文件側佈局**；'
         'outbound-fills.tsv 的逐站填寫陳述（memcpy/暫存器寫）＝**機械側規格**。'
         '本表逐欄對位：欄位累進偏移 vs 寫事件 (offset,size)。'
         '註解多為**部分佈局**（早期輪已實證 1003 線體 205B 鏈含註解未載欄）'
         '且屬**舊版佈局**（legacy.md 跨版判讀：台版線體已演進）——'
         '「部分對位」非錯，是文件覆蓋度實情；「異位」（同偏移不同尺寸）才是'
         '真分歧旗。'),
        '',
    ]
    # findings: variant contradictions + ambiguous constants
    findings = []
    arbitration = [
        ('1003', '真反序',
         ('NexusCommon.h:134=strUserID→strUkey；'
          'PacketDef.h:172=strUkey→strUserID'),
         ('線體仲裁：出站 fills 1640 站 cp15@70＋cp33@85＝szUserID[15]→'
          'szUKey[33] 連續（SUserIDInfo 序，FreeStyle.h:54903）——'
          '**NexusCommon 序勝、PacketDef 反序否證**；另註解引 '
          'MAX_UKEY_LENGTH=36 與線體 33B（MAX_USERKEY_LENGTH+1）不符。')),
        ('5001', '完整度分歧',
         ('NexusCommon.h:212=strlen→strChat；'
          'PacketDef.h:188=strChat'),
         ('線體仲裁：sub_5E8D70 實碼＝[選配塊]→strlen(size_t)→strChat(v7+1)'
          '——**NexusCommon 全序勝、PacketDef 漏 strlen**（sub_69C790 站為'
          '2B 變體形）。')),
        ('5002', '完整度分歧',
         ('NexusCommon.h:213=strSenderID→strlen→strChat；'
          'PacketDef.h:361=strSenderID→strChat'),
         ('twin 仲裁（R28 sub_70C350↔sub_819DD0）＝15B 名→dword 長→變長文本'
          '——**NexusCommon 全序勝、PacketDef 漏 strlen**。')),
        ('3008', '完整度分歧',
         ('NexusCommon.h:170=ErrorCode；'
          'PacketDef.h:352=ErrorCode→RoomInfo(char[sizeof(RoomInfo)])'
          '-에러가 있을땐 생략（有錯時省略）'),
         ('收方仲裁：sub_7083E0 讀 a2[0..3] 四 dword 且分支於 v48（＝ErrorCode'
          '形 0/1 分支）——ErrorCode 首欄兩說一致；後續 ≥3 dword 在線，'
          'PacketDef 條件式 RoomInfo 語義（錯時省略）與之相容、NexusCommon'
          '單欄為部分註；RoomInfo 全段有無屬錄包紅線不定論。')),
    ]
    for code in sorted(lays):
        variants = lays[code]
        orders = {tuple(n for n, _ in fields) for _, fields in variants}
        if len(orders) > 1:
            srcs = '; '.join(f'{src}={"→".join(n for n, _ in fl)}'
                             for src, fl in variants)
            findings.append(f'* **{code} 同碼異欄組**：{srcs}。')
    for name in sorted(amb):
        findings.append(f'* **常數 {name} 雙定義**：{"／".join(map(str, sorted(amb[name])))}'
                        '（條件編譯如 _ID128；本表取大值計算，小值變體下未對位'
                        '不作否證）。')
    md += [
        '## 對質發現',
        '',
        *findings,
        '',
        '## 線體仲裁（R54 定案）',
        '',
        '| 碼 | 性質 | 兩標頭 | 仲裁 |',
        '| --- | --- | --- | --- |',
    ]
    for code, kind, claims, verdict in arbitration:
        md.append(f'| {code} | {kind} | {claims} | {verdict} |')
    md += [
        '',
        '## 分佈（按碼×形狀）',
        '',
        '| 判 | 數 |',
        '| --- | --- |',
    ]
    stats = defaultdict(int)
    rows_md = []
    for code in sorted(lays):
        variants = lays[code]
        sites = writes.get(code, [])
        # group sites by event-set shape
        shapes: dict[frozenset, list[tuple[int, int]]] = defaultdict(list)
        for line, events, n_ev in sites:
            shapes[frozenset(events)].append((line, n_ev))
        if not any(sz is not None for _, fl in variants
                   for _, sz in fl):
            stats['不可驗-無解析欄'] += 1
            continue
        if not shapes:
            stats['不可驗-無寫事件'] += 1
            continue
        best = None
        for _src, fields in variants:
            exp = expected_fields(fields)
            if not exp:
                continue
            for sig, members in shapes.items():
                events = set(sig)
                aligned = sum(1 for _, o, s in exp if (o, s) in events)
                diverge = sum(1 for _, o, s in exp
                              if (o, s) not in events
                              and any(oe == o for oe, _ in events))
                score = (aligned, -diverge, len(events))
                if best is None or score > best[0]:
                    best = (score, exp, aligned, diverge,
                            len(events), members[0][0], len(members))
        if best is None:
            stats['不可驗-無解析欄'] += 1
            continue
        _score, exp, aligned, diverge, n_events, line, n_sites = best
        total = len(exp)
        if aligned == total:
            verdict = '全對位'
        elif aligned > 0 and diverge == 0:
            verdict = '部分對位'
        elif aligned > 0 and diverge > 0:
            verdict = '部分對位+異位'
        elif diverge > 0:
            verdict = '異位'
        else:
            verdict = '未對位'
        stats[verdict] += 1
        rows_md.append(
            f'| {code} | {",".join(n for n, _, _ in exp)} | '
            f'{aligned}/{total} | {diverge} | {n_events} | '
            f'{line}×{n_sites} | {verdict} |')
    for k in sorted(stats, key=lambda x: -stats[x]):
        md.append(f'| {k} | {stats[k]} |')
    md += [
        '',
        '## 逐碼對位（有寫事件的可解析欄組）',
        '',
        '| ID | 註解欄（可解析序） | 對位 | 異位 | 寫事件 | 最佳站×同形數 | 判 |',
        '| --- | --- | --- | --- | --- | --- | --- |',
    ]
    md += rows_md
    from collections import Counter as _Counter
    dec = handler_reads()
    dec_rows = []
    dec_stats: dict[str, int] = defaultdict(int)
    for code in sorted(lays):
        if code not in dec:
            continue
        sizes_doc = [sz for _, fl in lays[code] for _, sz in fl
                     if sz is not None]
        if not sizes_doc:
            continue
        all_reads: _Counter = _Counter()
        for szs in dec[code].values():
            all_reads.update(szs)
        hit = sum(1 for s in set(sizes_doc)
                  if all_reads.get(s) or all_reads.get(s + 1))
        total = len(set(sizes_doc))
        if hit == total:
            verdict = '尺素全對'
        elif hit > 0:
            verdict = '尺素部分'
        else:
            verdict = '尺素未對'
        dec_stats[verdict] += 1
        doc_s = ','.join(map(str, sorted(set(sizes_doc))))
        read_s = ','.join(f'{k}×{v}' for k, v in sorted(all_reads.items()))
        dec_rows.append(f'| {code} | {doc_s} | {read_s} | {verdict} |')
    md += [
        '',
        '## 解碼側讀序（收方對質）',
        '',
        ('組裝 fill 對質對出站碼；收方碼以**分派 handler 的讀取事件**對質'
         '（memcpy 字面尺寸、_DWORD/_WORD 暫存器讀）。抽取**部分性**與生俱來'
         '（分支相依、輔助函中介讀不可見）——「尺素部分」非否證。'
         '尺素對位＝註解欄位尺寸是否見於讀取多重集；**NUL 約定**：字符欄'
         '註解尺多不含尾 NUL、線讀含 +1（如註解 32↔線 33），+1 視為對位。'),
        '',
        '| ID | 註解欄位尺寸 | handler 讀取尺素集 | 尺素對位 |',
        '| --- | --- | --- | --- |',
    ]
    md += dec_rows
    md += [
        '',
        (f'解碼側抽取覆蓋：{len(dec)} 碼（全分派表）；其中註解可對 '
         f'{sum(dec_stats.values())} 碼——'
         + '、'.join(f'{k} {v}' for k, v in sorted(dec_stats.items()))
         + '。'),
        '',
        ('* 對位＝（欄位累進偏移, 尺寸）恰有同 (offset,size) 寫事件；'
         '異位＝同偏移有寫但尺寸不同（分歧旗）。寫事件為機械可解析形'
         '（memcpy 字面偏移/尺寸、_DWORD/_WORD 暫存器寫）；'
         '變量偏移寫不計。同碼多形狀＝消息變體（如 1003 的 1080/1640 兩型）。'),
        ('* 「不可驗-無寫事件」多為 S2C 收方碼——收方佈局屬解碼側分析'
         '（分派器讀序），與本表的組裝填寫側不同層；不作否證。'),
        ('* 不可解析欄組（strChat、sizeof(RoomInfo)、UINT 系已解析）留白'
         '——紅線：不臆造。'),
        '',
        '### 8.6 3002 列表框架全解（R60 逐讀分配 map）',
        '',
        ('sub_709E00 全解析（L464683）＝**分支前導＋表頭對象鏈＋計數循環'
         '＋項內鏈**（逐讀分配目標實證）：'),
        '',
        ('- **分支前導**（L464804/464831/464862）：v110/v111/v112＋this+572'
         '雙分支——條件性讀，寬 2–4 dword 浮動；'),
        ('- **表頭對象鏈**（L464873–464899）：dw4(v109[0])@0、cp33(name)@4、'
         'cp17@37、dw4@54、**dw4 計數(v109[15])@58**、dw4@62、dw4@66、'
         'dw4@70、**byte1(v109[39]LO)@74**、dw4@78、dw4@82、dw4@86、'
         'w2@90、w2@92＝**對象鏈 91B**（byte 欄為 READ_* regex 舊漏'
         '——無 byte 讀規則）；'),
        ('- **項內鏈**（L464901 for 迴圈內，逐讀實證）：dw4→v109[3i+20]、'
         'w2→v109[3i+21]、dw4→v109[3i+22]＝**每項線讀恰 10B**。'
         '172B「讀」係 **qmemcpy UI 內部轉移**（v109→v108 widget，'
         '`qmemcpy` 的 `memcpy(` 子串被舊 regex 誤中）——**非線讀**；'
         '172B 塊內容為 helper 介讀（紅線）。舊「每項 1,046B」說作廢。'),
        '',
        ('計數欄＝L464881 實證（`v109[15] = *(_DWORD *)Src` 進 for 條件）——'
         '伺服器組包 [前導][表頭含計數][N×10B 項] 依此'
         '（server/src/roomlist.ts）。'),
        '',
        '### 8.7 3006/3008 房流結果體逐讀 map（R61）',
        '',
        ('- **3008 S2C_JOIN_ROOM_RESULT**（sub_7083E0@L463898）：'
         'dw v48@0、dw v49@4、dw v51@8、**dw ErrorCode(v50)@12**'
         '——前 if(v51==1∧v50==−1) 專路＋switch(−2/−5/−6/−20/−21/−31)'
         '＝錯誤 UI 字串族（T_MSG_MATCH_027/037/053、T_MSG_TOURNAMENT_014、'
         'T_MSG_MATCH_072）；success 路僅用 v48（0/1 模式）、'
         'v49（−1 哨兵/座位元組）、v51（旗）——**RoomInfo 全段無顯式讀'
         '（helper 介讀不可見）＝錄包紅線再證**。文件側「ErrorCode 首欄」'
         '被機械否證（實為第 4 dword）；'),
        ('- **3006 S2C_CREATE_ROOM_RESULT**（sub_707E00@L463701）：'
         'dw v30@0（0/1 結果類）、dw v32@4、**dw ErrorCode(v31)@8**'
         '——switch(−20/−21/−31)＋v30==1&&v31==0 成功路。'),
        '',
        ('兩碼皆**無通用前導**（1004 反證：sub_707910 的 v26=*a2 即'
         ' ErrorCode 首 dword）——各族體形逐碼獨立實證，不作跨碼推定。'),
        '',
        '### 8.8 20xx 頻道族零消費＋3004 用戶列實態（R62）',
        '',
        ('- **20xx 頻道族（2002/2004 等）在本 binary 分派全表零列**'
         '（dispatch-layers 1,113 列無 20xx 碼）——文件側（五標頭）存、'
         '機械側不消費：**此客戶端不收頻道路由**，伺服器不發'
         '（doc-only＝舊版/伺服器內部族，非疑慮）；'),
        ('- **3004 S2C_L_USER_INFO**：sub_5FFB60 可見讀＝[dw 狀態碼]（switch '
         '0–14 多模）＋1 dw；**UserInfo 段實證定位收窄**（R66）：'
         'sub_644670 為純 thunk（vtable 160 轉發），真解析在 '
         '**CInterfaceLayer_ClubLobby::sub_644C40**（L379768）——'
         '分支相依名段讀：cp33@0＋cp17@33（雙路）＋cp15@0/+1 形＋散 dw。'
         '全段佈局＝紅線（helper 介讀殘段）。'),
        ('- **提取器三重嚴謹化上線**（R62）：①賦值方向檢（L348574 型 '
         '`*(_DWORD *)v = Src` 寫不再計讀）②運算元錨定（L348361 型 '
         'vtable 型轉 `(*(_DWORD *)v11 + N)` 不中）③`qmemcpy` 負後顧'
         '（UI 內部轉移不計）。讀序碼 110→83→**73** 嚴謹真子集；'
         '3004 [4,4,4]→None（其「讀」全為假陽性＋sizeof 非字面）、'
         '3002 26→20 事件（172B 六讀係 qmemcpy 誤歸——項實 10B）。'),
        '',
        '### 8.9 5001/5002 聊天雙體全形（R63 組裝＋收方實碼）',
        '',
        ('- **5001 C2S_CHAT**（組裝 sub_5E8D70@L336846）：'
         'dw src@0、**選配塊 15B@4**（a3≠null 時——memcpy(v9,a3,0xF)）'
         '＋dw strlen＋text(strlen+1 含 NUL)；無塊形跳過 15B。'
         'sub_C6E600(5001) 實送＝v8 起算全長。'),
        ('- **5002 S2C_CHAT**（收方 sub_70C350@L465653，讀序 '
         'L465731–465746）：dw@0、byte@4、dw@5、**15B 名@9**、'
         '**dw strlen@24**、text@28（strcpy＋strlen+1 消進）——'
         'twin 摘要（15B 名→dword 長→變長文本）的前三欄補全；'
         '前 dw/byte/dw 槽＝行為級（語意留白）。'),
        '',
        ('雙體佈局＝伺服器 chat.ts 直實裝'
         '（5001 解析雙形＋5002 組包全形）。'),
        '',
        '### 8.10 3012 用戶狀態雙形＋離房/離道實態（R64）',
        '',
        ('- **3012**（sub_70CD10@L466036）：首 dword v21 判形——'
         '**形1**（v21==1）＝cp33(name)@4＋dw4@37＋cp2@41＋'
         '5×(w2+cp2)@43（固定 5 迴圈，v24[i+28]/v22[1]+2i）＝**63B**；'
         '**形2**（v21==0/2）＝cp15@4＋cp4@19＝**23B**。'
         'v21 本體＝首 dw（memcpy(&v21,a2,4)@L466069）。'),
        ('- **離道 3014 S2C_EXIT_CHANNEL_RESULT**：分派全表零列'
         '＝doc-only（同 20xx 族）——伺服器收 3013 清狀態、不發 3014；'),
        ('- **離房 4002 S2C_EXIT_ROOM_RESULT**（sub_81AE40@L582256）：'
         '可見讀序零事件（helper 介讀）＝體佈局紅線；伺服器收 4001 清'
         '狀態、回 4002 空體（最小誠實形——佈局未證不臆造欄）。'),
        '',
        '### 8.11 4003/3012 邀請流全形（R65）',
        '',
        ('- **4003 C2S_INVITE_USER**（組裝 sub_825E40@L586902、站 '
         'L588377）：v406[19]→v407 緩衝間隔＝**體長 19B**——'
         '[dw kind@0（0/1/2，−1 哨兵不發）][15B 目標名@4]。'
         '語意側 strChat 欄未見於此形（部分佈局常態）。'),
        ('- **3012 S2C_INVITE_USER**＝§8.10 雙形；**形2（kind 0/2）'
         '=[dw][15B 發送者][dw 房號]=23B** 與語意側 '
         'strSenderID+uRoomID 對齊——伺服器 invite.ts 取形2 為中繼體'
         '（形1 63B 富形槽位 generic 保留）。'),
        '',
        '### 8.12 8xxx 建角/刪角流全形（R67）',
        '',
        ('- **8036 C2S_CREATE_AVATAR_REQ**：直送 **5 長度變體**'
         '（4/20/24/34/73B——opcodes.md 送點長度集）；fills 雙形＝'
         'L393603 清潔塊（dw@51/55/59/63/67＋w@71＝22B@51）＋'
         'L393664 2B 步進「dw」（6/8/10/12/14＋w@16＝decompiler 擴寬'
         '偽影，實 5×16-bit 欄）。'),
        ('- **8037 S2C_CREATE_AVATAR_RES**（收方 sub_665170@L393705）：'
         'dw subtype@0 分層——**case 2＝建角結果** [dw kind=2][dw result]'
         '（result 1＝成功 UI button_character_top_create、−N＝錯碼族 '
         '−1/−2/−3/−4/−5/−6/−7/−10/−11/−22/−110）；**case 1＝道具列** '
         '[dw×4][dw count][count×dw item-ID]（customize\\item\\i%4d.xml'
         '＝道具資源 ID——資產語意可設計）。'),
        ('- **8038/8039 刪角**：8038 直送 15B；8039 收軌跡＝**3×dw**'
         '（4×3 淨——primary-receive.md L1058）。'),
        '',
                '### 8.12.1 8036 五形表（R99：五送站 verbatim＋creation-normal.md 槽命名）',
        '',
        ('**8036＝建角五形族**（key=dw@0∈{0,1,2,3,5}；除 key3 外 dw@4='
         'state=this+252 byte）：'),
        '',
        '| key | 長 | 送函 | 體 | 語意 |',
        '|---|---|---|---|---|',
        '| 0 | 24B | sub_664590(a2..a5) | [dw 0][dw state][4×dw arg] | 頁面切換信號（66236F 順呼） |',
        '| 1 | 34B | sub_664DC0(a2..a7) | [dw 1][dw state][dw a2][dw **a4**][dw **a3**][dw a5][dw a6][dw a7][w2 +284] | 頁面切換信號（注意 a4/a3 交錯序） |',
        '| 2 | **73B** | sub_664730() | [dw 2][dw state][15B charid@8][dw **position**@23][dw **charactertype**@27][dw **skincolor**@31][dw **height**@35][dw@39][dw **style**@43][dw@47][dw@51][dw@55][dw **mode**@59][dw **item**@63][dw@67][w2 +284@71] | **建角主形**（守衛 +284≠6；mode=map(+248):5/6→1,4→2,else 0） |',
        '| 3 | 4B | sub_664CC0() | [dw 3] | 名查核（textinput_charid） |',
        '| 5 | 20B | sub_664FE0(a2..a4) | [dw 5][dw state][3×dw arg] | 守衛 +284==6 |',
        '',
        ('**槽命名**（creation-normal.md L7-15＋L46-53）：**+208=position**'
         '（center/forward/guard=0/1/2，65FE70 比對寫入）；**+212=charactertype**'
         '（1-5=男1-3/女1-2，T_INFO_DATA_062-064/139/140）；**+216=skincolor**；'
         ' **+220=身高 height**；+224 體重/+228 下限/+232 上限（**不入形**）；'
         '**+240=風格 style**；+248=頁值→mode；+252=1B 分流值；+284=16 位型鍵'
         '（=6 分流 key5 形）。+236/+244/+452（item-id 欄）/456/460 未解。'),
        '',
        ('**R99 連動**：server 解形存 avatarForms；**gender=派生'
         '（charactertype≥4→1）寫 users.gender**；6017 op-1 的 position/'
         'characterType/height＝**真值**（face 未釘仍 0 誠實）。'),
        '',
        '### 8.13 8037 子型分層（R68 case-2 建角結果定案）',
        '',
        ('case-2 體＝**8B** [dw kind=2@0][dw result@4]——伺服器 '
         'avatar.ts 直取（成功 result=1、錯 −N）；case-1 道具列體'
         '（4dw+count+ID 迴圈）服務他子流。8037 全語意＝資產/道具域'
         '（i%4d.xml 資源碼錨——行為級可設計）。'),
        '',
        '### 8.14 32118 可靠送達回報端點（R69）',
        '',
        ('tcp.md L44 實證：`sub_C6E650 → sub_C72940`（L1108488–1108529）'
         '建 **18B 框＝8B 線頭＋10B 體 `2,4,4`**（u16 被回報 ID＋'
         '2×u32 引數）。949 處 C 文字呼叫皆見 32118 前綴 push——但**條件'
         '受控**：回報非逐送 ACK、可靠層內部仍紅線。伺服器做**端點**：'
         '計數入帳（server/src/reliable.ts）、不做中繼。'),
        '',
        '### 8.15 8054 建角特化全框＋8044/8052 軌跡（R70）',
        '',
        ('- **8054**（sub_668D90@L395191）：dw@0、dw@4、'
         '固定 12 迴圈 dw@8..55＝**56B**——逐項存 8B 步進陣列'
         '（this+220..316、+4 恆寫 100＝值/百比對，語意行為級）。'),
        ('- **8044** 收軌跡雙 scope：Special1（sub_66A070）＝'
         '4×14+↻4；Special2（sub_6746A0）＝4×14,↻4,4×4,↻4,4×4——'
         '14dw 前綴固定、後段計數迴圈。'),
        ('- **8052** 收軌跡（sub_668E70）＝2,4,↻4,↻23,↻4×3,↻2×7,↻1'
         '——混合迴圈組（w/dw/23B 塊/7×w/b1）；全框待逐讀 map（續行）。'),
        '',
        '### 8.16 8044-Special1/8052 全框逐讀 map（R71）',
        '',
        ('- **8044-Special1**（sub_66A070@L395583，`*a2==0` 守衛）：'
         'dw guard@0＋**13dw@4..55**（a2[1..13]→this[79..90]）＋'
         '固定 12 迴圈 dw@56..103＝**104B**——尾 12 值/百比對（+100 恆）'
         '與 8054 同型（8B/2dw 步進差）。'),
        ('- **8052**（sub_668E70@L395213）：**[w2@0][dw count@2]**'
         '＋count×**54B 項**（dw＋cp23＋dw×3＋w2×7＋b1——↻ 集全吻合）。'),
        ('- **8044-Special2**（sub_6746A0@L400109）：軌跡 '
         '4×14,↻4,4×4,↻4,4×4——雙 4dw 組＋雙迴圈尾，續行逐讀。'),
        '',
        '### 8.17 8044-Special2＝變體分派族（R72 修正定案）',
        '',
        ('- **8044-Special2**（sub_6746A0@L400110，522 行）非單框——'
         '首 dw `v136=*a2`（@0）**分派**各變體（同 8037 case 型）：'
         'v136∈{0,4}＝空；**v136==1**＝[3dw][dw n][n×dw 迴圈]（L400262-273）；'
         'else＝[dw v131][v131==11 時 2dw]（L400281-288）＋深分支'
         '（L400588 段：[13dw]＋`*((_WORD*)v64+236)==15` 物件態守衛→'
         '12×dw 值/百比尾——同 Special1 型）。'),
        ('- **紅線**：8044-Special2 分派鍵＝**首 dw**；分支帧不可互換——'
         '引用必標變體（v136 值）。'),
        '',
        '### 8.18 房進階流 6017/6030 收方 map（R74）',
        '',
        ('- **6030**（sub_816B00@L580386，232 行）：**[dw count@0]**'
         '＋count×**項**：[15B 名][2b][4dw][dw][**14dw 迴圈**][5dw]'
         '＋[dw n][n×2dw 迴圈][dw]——14dw 裝備欄同 8036 型；n×2dw＝物品列。'),
        ('- **6017**（sub_813C60@L579034，**1278 行**大 handler）分段 map 定案（R75）：'
         'A 主記錄＝[15B 名][2dw][2w][2b][7dw][dw n][n×dw 迴圈][4dw][17B]'
         '[**6×dw 迴圈**][6dw]；B＝[**dw 變體鍵 1|2**]＋條件[2w][2dw]'
         '（守衛 v89+532==0）；C＝**[15B 名] 單讀**（R86 修正：10 迭圈'
         '（型==5 時 6 迭）為純 UI 迴圈**非線讀**——R75 誤列為線段）。'),
        ('- **12 碼族 dispatch**（L576630–576706）：6030→sub_816B00、'
         '6033→819BF0、6039→81B900、6041→81BAC0、6047→819600、6054→836CC0、'
         '6055→80EB90、6076→817690、6084→823BA0、6087→823C00、6090→80EF80、'
         '6122→83BDF0；6017→813C60（獨立分支）。'),
        '',
                ('- **【R95 請求對偶】**（出站送點 verbatim；回覆配對=N+1 慣例推斷）：'
         '①**6016**（sub_711D60@L468151）：body **[dw 0]**（4B），無守衛，'
         'sub_C6E600(6016, size, &v1)→sub_C6E650(32118, 6016, …)；'
         '推斷回 **6017**（使用者記錄 A+B+C 形——回形映射待辦）。'
         '②**6029**（sub_A2BCC0@L827409）：body **[dw Src]**（4B），'
         '守衛 **v3+4740∈{0,16}**（v3=vtable(this+221)method92(this)；'
         'v7=v3+4728、v7+12≡v3+4740 同槽雙讀）；推斷回 **6030**'
         '（room-user-state §8.18）。**server 已實裝 6029→6030**'
         '（findUserRoom+encode6030）；6016→6017 待回形字段映射。'),
        ('- **【R100 房控請求族】**（room.md 準備、開始與取消節＋送點 verbatim）：'
         '**15301**（sub_812190@L578536）＝**準備切換**，空本文——Ready/'
         'ReadyCancel 同送此碼（線上看不出按哪個→server 採**切換**語意）；'
         'R+704=status/準備槽（room_members.py）→6017 op-1 readyFlag '
         '**真值追蹤**。**6022**（sub_812240(1)，[dw 0]）＝遊戲開始請求、'
         '**6046**（sub_812240(0)，[dw 0]）＝暫停（同函 a1 分流 @L578544-'
         '578580）——比賽流紅線：計數不造假回覆。**R+710=wait 短鍵**'
         '（room_chief.py）、R+708 未解短鍵。'),
        ('- **【R96 6017 op 形全圖】**（docs/generated/room-roster.md 38 複製點'
         '＝權威；§8.18 A+B+C 為 R75 粗圖）：6017=[dw 操作@0][dw iTeamID@4]＋'
         '操作臂。**op 1**（成員記錄，150+4n）：[15B GameID@8][dw iChief@23]'
         '[dw R+704 ready@27][w2@31][w2@33][b Sex@35][b PCRoom@36][dw Level@37]'
         '[dw@41][dw@45][dw Position@49][dw CharType@53][dw Face@57][dw Height@61]'
         '[dw n@65][n×dw 目錄@69][dw ClubNum@69+4n][dw Emblem@73+4n]'
         '[dw ClubGrade@77+4n][dw Uniform@81+4n][17B ClubName@85+4n]'
         '[6dw Mission@102+4n][dw ClubLogo@126+4n][dw SlotNum@130+4n]'
         '[dw@134/138/142/146+4n]。**op 0**=8B 標記／**op 2**=查名改隊'
         '（27B 缺名/43B 命中）／**op 3**=23B／**op 4**=8B 刪除（room.md L111 語意）。'
         '**server 已實裝 encode6017Op1＋6016 回自身記錄**（game_id/sex/level/'
         'club_num=DB 真值、chief=host 真值、slotNum=房內位真值；avatar 四槽'
         '（position/type/face/height）＝8036 不透明體紅線、目錄/mission＝紅線 0。'),
        ('- **【R97 op 族＋6020 改隊】**：**6020**（sub_8120C0@L578507）＝'
         'body [dw newTeam]（4B；客戶端送 1−原隊，room.md L211）→server 更新'
         '隊槽後廣播 **6017 op-2**（hit 43B：[dw 2][dw 隊][15B 名][dw chief]'
         '[dw@27][w2@31][w2@33][dw ClubLogo@35][dw SlotNum@39]——room.md L107 '
         '「命中才再讀 16B，可改隊、槽和 chief」）。op 0/4＝8B 頭臂'
         '（標記/清標語意，room.md L111 範例）、op 3＝23B [15B 名] 查名臂。'
         '**server 已實裝** encode6017Op0or4/Op2/Op3＋6020 handler＋'
         'Room.teams 連動（6030 head4[2]＝隊真值、op1 teamId 真值）。'),
        '',
        '### 8.19 12 碼族逐個開圖（R79）',
        '',
        ('- **6033**（sub_819BF0@L581583，48 行）**全框定案**＝'
         '[dw@0][dw@4][跳 dw@8][dw@12][dw@16][dw@20]＝24B（a2[N] 索引讀'
         '——抽取器盲區補）；守衛 dw@0==1∧dw@4==0；dw@16＝UI 模鍵 0/1。'),
        ('- **6039**（sub_81B900@L582513）＝[b1 變體鍵@0]＋helper 介讀體'
         '（紅線）；**6041**（sub_81BAC0@L582579）＝[b1 鍵@0≠0]＋分支讀；'
         '**6047**（sub_819600@L581399，184 行）＝10 迭圈段現——續行。'),
        ('- **抽取器盲區三補**（永久）：bare `*a2`（BYTE* 形）＋`a2[N]` 索引'
         '＋`(this,a3,a4)` 簽名族實參形——6033 案驗證必用三形掃。'),
        '',
        '### 8.20 12 碼族全表定案（R80）',
        '',
        ('- **【R93 配對更正】** 6084→vtable method196（helper 介讀）；'
         '6087=823BA0(@1640)；6090=823C00(@1641)；6122=80EF80 零線'
         '；6132=83BDF0 名幀——舊 8.20 於 6084-6132 區 +1 位移。'),
        ('- **6084**（sub_823BA0@L586095，7 行）＝**[dw bool@0] 4B**'
         '（`*(this+1640)=*a2!=0`）；**6087**（sub_823C00@L586102）＝'
         '**[dw bool@0] 4B**（this+1641）——同型布爾信號幀對。'),
        ('- **6090**（sub_80EF80@L577249）＝**零線體 UI 刷新型**（同 3014 類）'
         '——v7=10/6（this+1228==5 時 6）物件槽迴圈，a2 不讀。'),
        ('- **6122**（sub_83BDF0@L596335）＝**[15B 名@0]**（cp15→this+1703）'
         '＋helper 介讀餘段；**6054**（sub_836CC0@L594225）＝**[17B 塊@0]**'
         '（Src=a2+17）＋helper 介讀餘段；**6055**（sub_80EB90@L577125）'
         '／**6076**（sub_817690@L580671）＝UI 型零直讀（紅線）。'),
        ('- **族形總結**：6030 全框（121+8n）｜6017 三分段｜6033 全框 24B｜'
         '6039/6041 鍵頭｜6087/6090 布爾 4B｜6122 零線｜6054/6132 塊頭｜'
         '6055/6076 紅線——**12/12 全開圖**。'),
        '',
        '### 8.21 3002 鏈真偏移修正（R82 交叉核實案）',
        '',
        ('- **重大修正**：sub_709E00@L464683 Src 推進 verbatim 逐字對位＝'
         'b@74 之後全段 **off-by-3**（R53 舊圖 78/82/86/90/92 誤）——'
         '真偏移＝**dw@75/dw@79/dw@83/w2@87/w2@89**（鏈 91B 全吻合）。'),
        ('- **「8B 用戶項」更正**：實為 **4B v109[18] 雙字對**（LOWORD@87＋'
         'HIWORD@89）——舊 [w2@88][w2@96] 說廢（@96 超鏈界即其病灶）。'),
        ('- **真鏈全圖（91B verbatim）**：dw@0｜cp33@4｜cp17@37｜dw@54｜'
         '**dw COUNT@58**｜dw@62｜dw@66｜dw@70｜**b@74**｜dw@75｜dw@79｜'
         'dw@83｜w2@87｜w2@89；10B 項＝dw+w2+dw（v109[3i+20/21/22]）。'),
        ('- **紅線連動**：R78 統計填充舊槽（22/26/30/38/53/68）實打 cp33'
         '名區內＝汙染——已改真槽（點@54/62/66、二名@37、雙字@87/89）。'),
        ('- **鏈槽消費對位**（R87 語意升格）：v109[14]（**dw@54）＝ID**'
         '（雙重恆等比較：`v109[14]==v108[16]`＋`sub_848070==v109[14]`）；'
         '鏈→**172B 清單節點**（sub_7266F0 list-insert→sub_7268F0 節點'
         '構造）→UI 渲染——qmemcpy(v108+2,v109,172) 即 R62 所見 UI 轉移。'),
        '',
                        '### 8.6.1 3002 真形（R101 修正案#9：單房列 99+10n；對質 lobby-lists.md）',
        '',
        ('**修正案#9**：sub_709E00 頭讀 verbatim（L464793-）＝v110=*a2、'
         'v111=a2[1]（case）、cursor=a2+2；**case 0=頁態臂**（[dw v112]＋'
         '條件 [dw page]；v110=0/1 兩族態 1-4/9-12）；**case 1/2=單房列臂**'
         '（99+10n）——**一幀＝一房列**，非「一幀多房」。舊解'
         '（16B preamble＋91B 鏈＋N×10B 房項）三誤：①preamble=**8B** 非 16B'
         '②鏈＝**房列**（房名@12、房號@62）非頻道頭③10B 項＝**成員槽**'
         '（側/未定/位置圖號）非房項。逐槽對質（lobby-lists.md 讀點 VA 表）：'
         'dw@8=狀態圖/單選、cp33@12=房名、cp17@45=第二字串、dw@62=列鍵/房號、'
         'dw@66=人數 n、dw@70=容量圖分支、dw@74=未定、dw@78=練習圖分支、'
         'b@82=觀戰圖、dw@83=練習圖號、dw@87/91=未定、w2@95/97=人數/觀戰統計'
         '（R91 名維持）、項@99+10i=[dw 側][w2][dw 位置圖號]（本機步長 12）。'),
        '',
        ('**server 已重構** encodeRoomRow3002（單列幀）＋3001 回 N 幀；'
         '真值＝房名/房號/人數/側（隊）；圖號類（狀態/容量/位置）＝資產映射'
         '未解誠實 0。**6022→6025 同輪定案**（R101）：6025=Process_StartGame '
         '[dw ErrorCode]（sub_AAB840；0=成功、−1→T_MSG_NET_012、'
         '−2→T_MSG_NET_025）——server 6022 回 6025(0)（形/配對釘；'
         '12 碼族比賽態機仍紅線）。'),
        '',
        '### 8.21.1 3004 形態分派表（R94：sub_644C40 全形掃描；形鍵=a2 子型，v19=a2@L379847）',
        '',
        ('**3004 S→C＝形態多工幀**：sub_644C40（L379768，CInterfaceLayer_ClubLobby）以'
         '**第二參 a2＝子型鍵**（可靠層 subcode 分離後傳入，v19=a2@L379847）分派；a3=體、'
         'a4=長。分支 999/1021（if 鏈）＋switch case 0–41/900。全形 verbatim'
         '（L379850–380097）：'),
        '',
        '| 子型 | 體布局（a3 起） | 消費 |',
        '|---|---|---|',
        '| 999 | [b@0] | ≠0→sub_5FD010(v20) |',
        '| 1021 | [b@0] | ≠0→sub_5FD010(v20) |',
        '| case 0 | [blob→byte_11B13F0 全域] | chat textinput 清（648BE0+textinput_chat） |',
        '| case 1 | [cp33@0][cp17@33][dw@50][dw@54]（58B） | sub_655180(v74,v75,dw50,dw54) |',
        '| case 2 | [dw@0][dw@4]（8B） | sub_648920(dw0, dw1==2?1:0, -1,-1) |',
        '| case 3 | [b@0][dw@1][dw@5]（9B） | b≠0&&dw2==1→sub_645C50(dw1,-1,0) |',
        '| case 4 | [cp33@0][cp17@33][b@50][w2@51=n][b@53][2n@54 鏈]（54+2n） | **UserInfo 鏈形**（5/5 列不變式同 3012 形1） |',
        '| case 5 | [dw@0]（4B） | sub_645C50(dw,-1,0) |',
        '| case 6 | [15B 名@Source]＋內嵌 switch 子態（1/5/8） | sub_645E70(Source,子態,…)（@L379955-380010） |',
        '| case 8 | [dw@0]（4B） | sub_646280(v20,1,dw) |',
        '| case 9 | [b@0][b@1]（2B） | v20[336]=b0；b1==1 分支 |',
        '| case 11 | [dw@0]（4B） | sub_646410(v20,dw) |',
        '| case 12–15 | (a3,a4 整體介讀) | sub_656840/657170/657450/657690（紅線細部） |',
        '| case 16 | （vtable 介讀） | UI command（CInterfaceLayerCommand） |',
        '| case 17 | [15B@0] | Str=name |',
        '| case 18/20 | （空 fallthrough） | →case 900 |',
        '| case 900 | — | sub_5E9130(v20) |',
        '| case 26 | [b@0] | ≠0→v27=2 |',
        '| case 41 | [b@0][15B@1] | v22＋15B 名 |',
        '',
        ('**要點**：①case 4＝UserInfo 段形（54+2n 鏈＝2n 長約定，R62 n 推段落實）②'
         '3004 C→S builder（R62：[dw0][szTime22×\'0\'][33][29][37][29][17]）與本表 S→C'
         '形**雙向不同形**，不可互換③case 12–16/6 子態細部＝紅線（helper/vtable 介讀）。'),
        '',
                '### 8.21.2 3003 六形表（R98：C→S 專屬控制族；全 dispatch 無收方 case）',
        '',
        ('3003 有**六送點**、**零收方**（case 3003 全檔不存在）＝純 C→S'
         '控制/信號族。體形＝[dw key]＋key 相依參數（key∈{0,2}）或空幀：'),
        '',
        '| 送點 | 函 | 體 | 形 |',
        '|---|---|---|---|',
        '| L353546 | （常值構建） | [dw 2] | 4B key=2 |',
        '| L353643 | sub_60AD60（守衛 this+63==2） | （空） | 0B |',
        '| L426346 | （vtable 檢查後 Src=2） | [dw 2][dw 0] | 8B key=2 |',
        '| L427379 | sub_6B42A0(a1,a2)（a1==2→2、else→0） | [dw key][dw a2] | 8B |',
        '| L591507 | sub_830260(a1) | [dw 0][dw a1] | 8B key=0 |',
        '| L633703 | sub_88DE00(a1)（switch→2/default） | [dw Src] | 4B |',
        '',
        ('**要點**：①六送點全經 sub_C6E600(3003,…)+sub_C6E650(32118,3003,…)'
         '（可靠層封裝）②key=0/2 為僅見鍵值；語意＝遊戲流信號（紅線：'
         '行為級未定）③空幀形（0B）守衛 this+63==2④**3003 段界問題就此了結**：'
         '無長段、無鏈——0/4/8B 三長封閉族（A② 收窄至 3004 子態細部）。'),
        '',
        '### 8.22 8043 七組裝站三形定案（R83）',
        '',
        ('- **8043 共享塊**：全變體含 **23B 塊（this+332）**（@4 或@19）'
         '——身分/狀態塊。組裝站**七處**（L394886/399914/399940/400016/'
         '400072/400102/400680——五長度類七站）＋32118 可靠註冊雙送。'),
        ('- **變體 A**（L399907，鍵=0）：[dw 0@0][23B@4][dw@27][dw@31]'
         '＝**35B**；dw@31＝−1 哨兵（`*(this+472)==15` 守衛失效時）。'),
        ('- **變體 B**（L399932，鍵=1）：[dw 1@0][23B@4][**5×dw@27..46**]'
         '＝**47B**（參數 a2..a6 直填）。'),
        ('- **變體 C**（L399969 區，鍵=Src 參數）：[dw key@0][**15B 名@4**]'
         '[23B@19][6dw@42..61][dw@62][**dw 模鍵@66＝2/4/1 分派**]'
         '[dw@70＝−1 哨兵或 this+488][dw@74][dw@78]＝**82B**。'),
        ('- **站 E**（L400065 區）：存序至 v4[47]（~51B 形）＋dw@43'
         '（this+484）——五站五長度即 outbound-census「五變體」實源。'),
        '',
        '### 8.23 6132 玩家鍵＋6054 房密碼（R88–89，R93 碼更正）',
        '',
        ('- **6132 名＝玩家比對鍵**（this+1703 消費面；R93 碼更正——舊標 6122 誤）：strcmp 對 **60B'
         '步進玩家記錄名列**（this+352+60n／this+652+60n 雙列）＋'
         'this+1688＝**本機名槽**（sprite_my_pog 高亮分支）——名幀＝'
         'UI 高亮/選中之玩家鍵，非任意名。'),
        ('- **6054 17B 塊＝房間密碼**（R89 定案）：`textinput_roompass`'
         'UI 錨實證——memcpy(Source,a2,17)→widget method136 填密語輸入框'
         '＋strcpy(this+1269) 存＋strlen≠0→有密態(sub_44F120)。Src=a2+17'
         ' 後 helper 介讀餘段。6054/6122 無客戶端送方（S→C 專屬）。'),
        '',
        '### 8.24 疑慮/硬編碼/缺失三類盤點（R91 全面審計）',
        '',
        ('- **【A 疑慮（紅線/行為級）】**：①8037 case-1 前導 dw 槽語意'
         '②3004 case 12-16/6 子態 helper 介讀（**形態骨架已全解 §8.21.1**；'
         'case 4 鏈=UserInfo 形；**3003 六形已解 §8.21.2**）③4002 體（helper 介讀）'
         '④8054/8044 值槽語意（值/百比對——行為級）⑤6017 A 段欄位語意'
         '⑥3002 餘槽（v109[16]/[17]/[42]/[39-41]/[19]/[18]——dw@54=ID'
         '已定其餘行為級）⑦6033 dw 槽／8043 模鍵 2/4/1 語意⑧5002 dw@5'
         '＝v26 id（形已定語意半定）。'),
        ('- **【B 硬編碼（已修/可控）】**：①chat/invite 合成名 `u{id}`'
         '→**已修**：DB 真名 accountName（R91）②3002 統計槽 dw@54=ID 汙染'
         '→**已修**：channelId 真值＋counts 真統計（R91）③6030 flags '
         '[1,2]/head4[1,0,0,0]＝文載代理（紅線內可接受）④5002 byte@4=1'
         '（錄包實證）⑤3012 szTime 22 個0（**錄包真值**＝忠實拷貝）'
         '⑥roomEntry c=0（開放槽文載）。'),
        ('- **【C 缺失未實作】**：①3003→3004 用戶列（紅線擋——段式待錄包）'
         '②3012 形1 組包——**已收**（R92：sub_70CD10@L466069 verbatim'
         '＝[dw 1@0][cp33 名@4][dw@37][w2@41][5×w2@43..52][5×w2@53..62]'
         '＝**63B**，encodeInvite3012Form1 落定）③6017/6030 S→C'
         '觸發時機（語意未定——6030 已接 join/leave）④8037 case-1 道具列'
         '觸發（建角後不自動回送——觸發點未定）⑤32118 發送端註冊流'
         '（伺服器端點計數已實；端到端可靠流待遊戲層）。'),
        ('- **修實統計（R56–91 累計）**：修正案 **7 件**（8037 幀/3002 90B'
         '/5002 變體/鏈 off-by-3/6017 C 段/dw@54 ID 汙染/合成名）——'
         '交叉核實機制全部由測試攔截或 verbatim 對位發現。'),
        '',
        '### 8.25 遊戲層拉式泵路由圖（R102–R103）',
        '',
        ('- **VSLogic `sub_A60CD0`**（0xA60CD0，遊戲層主泵）＝第二種泵架構：'
         '`sub_C6E6A0(&v8,&v5,Src)` 離隊（w16 碼/長/8KB body）後路由。'
         '**221 列**（214 switch case＋7 即動 == 單立臂）入 dispatch-layers.tsv：'
         '**131 碼→delegate#62.vf172**（LABEL_133 尾：vf44(this+12)→vf44(62)'
         '→vf172＝轉發內嵌房間子層）、**90 碼→專屬 sub_A6xxxx/A7xxxx**。'),
        ('- **房間族 21 碼全 delegate**：[6017, 6025, 6026, 6030, 6033, 6041,'
         ' 6047, 6054-6057, 6076, 6084, 6110, 6132, 6142, 6144, 6146, 6171,'
         ' 6186, 6222] 同臂落穿——6025 Process_StartGame ErrCode（§8.18）與'
         ' 6017/6030 同入房間子層；比賽流專屬臂 6039→sub_A6C560、'
         ' 6077→sub_A65CA0、6082→sub_A72F90、6122→sub_A71A60、'
         ' 6140→sub_A65D30。'),
        ('- **比較臂 21 碼**（合取/範圍/落穿——verbatim 表見 peer.md §17，不代數'
         '枚舉入 TSV）：1004/1032/1501-1503/3012/3506/3514-3515/4006/4010/'
         '5061/6751/6901/7201/8002/9445/9450/10022-10023/12002。'),
        ('- **GameLogic `sub_A28430`**（0xA28430，@L825938）＝拉式雙泵：do-while '
         '`sub_C6E6A0(&v30,&v28,Src)` 一輪 dequeue 餵兩棵路由樹（樹1 v20、樹2 v13'
         '同碼 v30；`*((_DWORD *)v21+88)!=1` 閘），LABEL_59@L826121＝樹2 入口。'
         '**79 列**＝樹1 16（5 rebase case＋11 即動 ==）＋樹2 63（48 case＋15 ==）。'
         '**rebase switch 表**（`vN -= K` 後緊隨 switch；臂內處理器參數明傳絕對碼'
         '自證）：v20−6199@L826031（case 0/23/182/184/191＝6199/6222/6381/6383/'
         '6390）、v13−8204@L826202／−7019@L826321／−6017@L826379 三段。'
         'LABEL_53@L826090＝vf44(v21+221)→#5/#52/#60 活者（sub_5FBBC0）→'
         'sub_5ECE70 轉發（15010/8805/3514→fwd:sub_5ECE70(#5/#52/#60)）；'
         '6222→sub_5FBBC0 模式分流。複合/範圍臂 doc-only（peer.md §17）：'
         '15005-15006+9303+9450（||）、6758/6760（||）、1501-1503（範圍）。'),
        ('- **Common `sub_5ECE70`**（0x5ECE70，@L339144）＝推式，`__int16 *Src`'
         '緩衝簽名（DEF_RE 不配，EXTRA 手動入）：**61 列**（50 switch case＋11'
         '即動 == 單立臂）——共享核餵入面（sub_5Exxxx/5Fxxxx/60xxxx 處理器族）。'
         '8805/6084＝`(*this)[36/49]` 虛表呼、8302＝unknown_libname_180：'
         '無可名呼叫留空（同推式慣例，全表 296 列同形）。'),
    ]
    return '\n'.join(md) + '\n'


def main() -> int:
    want = build()
    if '--check' in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding='utf-8') != want:
            print('packet_layout_audit: drift; rerun', file=sys.stderr)
            return 1
        print('packet_layout_audit: up to date')
        return 0
    OUT.write_text(want, encoding='utf-8')
    print(f'packet_layout_audit: wrote {OUT.name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
