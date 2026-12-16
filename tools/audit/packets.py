"""Regenerate build-specific packet evidence. No sockets or client code execution."""

from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict

import gaps
import legacy_ids
import peer
import peer_review
from assets import records, text_index
from client import ROOT, Client, counts, exports, publish, require, row, table
from dispatch import COMMON, EXTRA, direct, dispatchers, factory, forwards, routes
from wire import ERROR, SECOND, SEND, compress, integer, push_args, send_sites

WRAPPERS = {0x647D60, 0x836BF0}
SOCKETS = {0xC72AF0: 4, 0xC72940: 1, 0xC6E6A0: 4, 0xC6E920: 1}
WIDTHS = [0, 8, 40, 36, 8, 4, 6, 8, 24, 8, 12, 16]


def indirect_sends(c, refs):
    labels = defaultdict(list)
    for i, s in enumerate(c.lines):
        if s.startswith(' ') and (m := re.search(r'sub_(647D60|836BF0)\((\d+), 0\)', s)):
            labels[c.fn(i), int(m[1], 16), int(m[2])].append(i)
    results = []
    for target in WRAPPERS:
        for pc in refs[target]:
            fn = c.fn_at(pc)
            code = c.asm(fn)
            at = next(i for i, x in enumerate(code) if x == (pc, 'call', hex(target)))
            op, param = map(integer, push_args(code, at, 2))
            require(param == 0, 'wrapper second arg')
            results.append((op, target, pc, labels[fn, target, op].pop()))
    require(not any(labels.values()), 'C-only wrapper calls')
    return sorted(results)


def loc(c, fn):
    return f'{fn:X} L{c.line[fn]}' if fn else '–'


def primary_tx(c, tx, indirect, check):
    fixed = sum(s.length is not None for s in tx)
    lines = [
        '# 主 TCP · C→S 送出點',
        '',
        '[讀法、控制包與條件分支](../tcp.md) · [按 ID 對讀](opcodes.md) · [副線](secondary.md)',
        '',
        f'`C6E600` 的 {len(tx)} 個 E8，其中 {fixed} 個單一長度候選（{sum(s.checked for s in tx)} 個有 C 長度旁證），其餘 {len(tx) - fixed} 個不宣稱定長。',
        '一列一個 PE call。十進位 ID/bytes；虛擬位址為 hex。相同函式中同 ID 同長度的多個 C 行只代表配對候選。',
        '∅ = 這個送點無 body，× = 連續同寬，? = 可被跳過的區段，↻ = 落在回邊，n = 非立即數。',
        '最右欄為分路候選。6038、6330、6343、6345 已限制共用模式條件，7072 已展開固定迴圈；其餘條件當作獨立，不保證可同時滿足。',
        '',
        '## `arg` 的直接呼叫者',
        '',
        '兩個 wrapper 都發送參數二的 4 bytes；這 12 個 E8 均傳入 0。不可把它們再加到 C6E600 呼叫總數。',
    ]
    lines += table('ID', 'wrapper VA', '上游 call VA', '上游 C 行')
    lines.extend(row(op, f'{target:X}', f'{pc:X}', line) for op, target, pc, line in indirect)
    lines += ['', '## `C6E600` 逐點', '', 'C=可由 C 再算長度，PE=反編譯缺此呼叫，變=未定長。']
    lines += table('ID', '函式起點', 'call VA', 'C 行', 'body B', '核對', '寫游標（實體順序）', '分路候選')
    for s in sorted(tx, key=lambda s: (s.op if isinstance(s.op, int) else 65536, s.va)):
        lines.append(
            row(
                s.op,
                loc(c, s.fn),
                f'{s.va:X}',
                s.line or '–',
                s.length if s.length is not None else '…',
                'C' if s.checked else 'PE' if not s.line else '變',
                s.fields,
                s.alternatives,
            )
        )
    publish('primary-send.md', lines, check)


def secondary(c, tx, check):
    lines = [
        '# 副 TCP · 觀戰與轉送索引',
        '',
        '[傳輸層](../tcp.md) · [內層 packet](peer.md) · [9001 族名稱](packet-def.md)',
        '',
        '使用 11FAA68，送 C6E8E0、收 C6E920；連線入口 C6E870。10/11/12 是 CTCP 共用控制流程，不在下表重複計數。',
        '下表只指次連線；沒有從相鄰 ID 補出 9003。分派器屬 `CObserverSystem`（vftable `10B6E54`，全域實例 `unk_11B14B8`，',
        '建構 `B0B1F0` L929989 起；144 個 slot 各初始化 `[-1, -1, 10]`，L930004–930009）。',
    ] + table('ID', '方向', 'VA / C 行', 'body 觀察', '效果或限制')
    notes = {
        9000: 'B0AEE0 條件成立時空送',
        9002: 'B0B0A0 連線成功後，參數 Src、a5',
        9004: 'B0BD80 通過 B0E060 過濾後：a2、GetTickCount、整個 composer',
        9009: 'B0BE50 空送',
    }
    for t in tx:
        lines.append(row(t.op, 'C→S', f'{t.va:X} L{t.line}', t.fields, notes[t.op]))
    incoming = {
        9001: (930255, '3×4', '複製 12 B；後 8 B 交給主線 8061'),
        9005: (930177, '1,4,P2P', '首 byte、時間值，從 +5 交 C6EF10，入 B0EA00；非原始 UDP'),
        9006: (930249, '未讀', 'this+16 ← 1'),
        9007: (930252, '未讀', 'this+16 ← 0'),
        9008: (930267, '未讀', 'default 中另判，目標物件 +975 ← 1'),
    }
    for op, (line, width, desc) in incoming.items():
        require(hex(op)[2:].upper() in c.lines[line] or str(op) in c.lines[line], 'secondary switch')
        lines.append(row(op, 'S→C', f'B0B290 L{line}', width, desc))
    lines += [
        '',
        '未讀 ≠ 必為空。B0E060 L931325–931363 對內層 1021 讀 4 byte、5 float 並用狀態判斷是否轉送；A28230 L825902–825930 再取佇列，另有主線 8063。',
        '',
        '## 9005 的自適應延遲門檻',
        '',
        '9005 的 body 是 `[1 B 類型][4 B 時間值][內層訊息]`；除了解出內層，`B0B290` 還跑一段**遲到吸收**狀態機',
        '（byte 偏移以 `this` 起算；L930177–930247）：',
        '',
    ]
    lines += table('偏移', '初值', '角色')
    for a, b, c_ in (
        ('+76', '首包 = `GetTickCount()`', '起算 tick；對端較快時改寫為 `now −(本包時間−前包時間)`（重對時）'),
        ('+80', '首包 = 本包時間值', '前一包的時間值'),
        ('+84', '10', '遲到門檻（ms）；連線時重設（`B0B0A0` L930089 `*(this+21) = 10`）'),
        ('+88 / +92', '0 / 0', '遲到樣本的累計與計數（只收 >100 ms 者）'),
        ('+96', '首包 = `GetTickCount()`', '上次調整 tick'),
    ):
        lines.append(row(a, b, c_))
    lines += [
        '',
        '規則：`v16 = 本地流逝 − 對端間隔` 為遲到量。`v16 ≤ 門檻` 時若 `v16 > 100` 記一樣本；距上次調整 >1500 ms 且',
        '樣本 >20 時，門檻 ← max(平均遲到×2, 舊門檻×0.9)，上限 2000。`v16 > 門檻`（一次大遲到）時門檻 ← min(遲到×2, 2000)',
        '並衰減樣本統計；本地流逝 < 對端間隔（對端較快）呼叫 `B35720` 並重對時。門檻變化處亦呼叫 `B35720`（效果未讀）。',
        '**遲到門檻是吸收抖動的緩衝，不是裁決延遲**；不可當作網路品質量測或補償公式。',
        '',
        '## 與 PacketDef 名稱的對照',
        '',
        '`PacketDef.h` 的 [9001 族](packet-def.md#撞號同一個數字多個名稱)帶打洞語意：`C2U/H2U_PUB_ADDR_REQ 9001`、',
        '`U2C/U2H_PUB_ADDR_RES 9002`（雙向同號）與 `9010–9013` 的 CLIENT_OPEN/HOST_OPEN 四手。受審版副線的行為是',
        '上表（9001 收包轉主線 `8061`、9002 連線成功回報 body `[4,4]`＝config 物件 +20/+24 兩 dword、9004/9005 帶內層、',
        '9006/9007 切 +16、9008 立 +975 旗）；**9010–9013 在受審版零蹤跡**。名稱語意與 CObserverSystem 行為的落差',
        '屬版本或角色差異，**不裁決**；`9002` 的兩個 dword 語意未定（呼叫點 `6E9BA0` 區 L450544，+6744 旗門檻）。',
    ]
    publish('secondary.md', lines, check)


def layers(c, stats, check):
    mapping = factory(c)
    lines = [
        '# 收包分派器、工廠與虛表',
        '',
        '[主線收包](primary-receive.md) · [演算法與範圍](../tcp.md)',
        '',
        f'共 {len(stats)} 個靜態入口，{sum(s[2] for s in stats)} 個間接跳表點。C 欄只數 case、a2 == / != 的大於 500 字面值。',
        '動作 ID 為 PE 推得抵達呼叫的 selector，不是對 C case 的加總。孔洞是 C 字面值未對到動作的差；可另有重定基準後的 ID。',
        'Shared 欄只檢查該 C 函式字面呼叫（不把宣告算呼叫）。',
    ]
    lines += table('scope', '入口', '跳表', 'C 字面', '孔洞', '動作 ID', 'Shared')
    for name, fn, tables, labels, holes, n, shared in stats:
        lines.append(row(name, loc(c, fn), tables, labels, holes, n, '✓' if shared and fn != EXTRA else ''))
    lines += [
        '',
        '## 工廠 case → UI 類別 → 虛函式',
        '',
        'CGameFactoryImp::59B7B0 L295775–296646；工廠值不是封包 ID。+160（v40）常見本地命令，+172（v43）常見 TCP 分派。',
        '「索引」只指納入 v43 路由跨查；短函式、非 UI 簽名或未出現在工廠中，都不應推定為有效網路處理器。',
    ]
    lines += table('工廠', '類別', 'vtable', '+160', '+172', '索引')
    entries = {fn for fn, _, _ in dispatchers(c)}
    extra = sorted(k for k in c.vt if k.startswith('CInterfaceLayer_') and k not in mapping.values())
    for no, cls in list(mapping.items()) + [('–', k) for k in extra]:
        if cls not in c.vt:
            require(cls == 'CInterfacePopupSelect', cls)
            lines.append(row(no, cls, '10A398C', '–', '–', '非 Layer_'))
            continue
        vt = c.vt[cls]
        fn = c.u32(vt + 172)
        lines.append(
            row(no, cls[16:], f'{vt:X}', f'{c.u32(vt + 160):X}', f'{fn:X}', '✓' if fn in entries else '')
        )
    publish('dispatchers.md', lines, check)


def primary_rx(c, rx, check, export):
    lines = [
        '# 主 TCP · S→C 靜態路由',
        '',
        '[讀法](../tcp.md) · [入口與工廠](dispatchers.md) · [跨向 ID](opcodes.md) · [文案鍵](packet-text.md) · [未見複製的二次核對](receive-gaps.md)',
        '',
        '每列為一條候選，不是唯一 handler。第一個 VA 是分派處 call；第二個是目標函式及其 C 區塊起始行。arg 從 1 起算，不含 ECX。',
        '`vN` 是 vtable 第 N 格（位移 N×4）；base 表多個實作共用。inline 是分支內動作，call 只作定位。UI62/24 是轉交 v43，未將兩層相乘。',
        '複製欄為遞增 VA 的來源寬度，↻ 只是回邊提示；讀取條件、迴圈次數、欄位有無須回 C。`–` 是沒有辨識到，絕不是 0。',
        '轉交欄只在無直接軌跡時補查。例 `17.ItemPopup:10→6B52A0→6B5990` 是層 17、本地命令 10、v40 方法、下游函式。',
        '一般的 → 位址不代表外部 ID。「首值」指該命令 body 第一個 DWORD，列出索引範圍內的分支。整段複製 n 也不是完整解包。20000 另在 L336245 先處理。',
    ]
    lines += table('ID', 'scope', 'call VA', '目標', 'arg', '分支', '直接寬度', '轉交 / 內層寬度')
    tally, observed, direct_ids = Counter(), set(), set()
    for r in rx:
        ev = direct(c, r)
        others = forwards(c, r.fn, r.arg) if r.arg and not ev else []
        width = compress(t for _, t in ev)
        extras = []
        for label, events in others:
            via = compress(t for _, t in events)
            extras.append(label + (f' [{via}]' if via else ''))
        if ev:
            status = '直接'
            direct_ids.add(r.op)
        elif others:
            status = '轉交有軌跡' if any(events for _, events in others) else '轉交待查'
        elif r.arg:
            status = '未辨識'
        else:
            status = 'inline' if r.note == 'inline' else '轉 UI'
        tally[status] += 1
        if status in ('直接', '轉交有軌跡'):
            observed.add(r.op)
        lines.append(
            row(r.op, r.scope, f'{r.pc:X}', loc(c, r.fn), r.arg or '–', r.note, width or '–', '；'.join(extras))
        )
        for label, events in others or [('direct', ev)]:
            export(
                'receive',
                r.op,
                r.scope,
                f'{r.pc:X}',
                f'{r.fn:X}',
                r.arg,
                r.note,
                status,
                label,
                ' '.join(f'{pc:X}:{width}' for pc, width in events),
            )
    n = len({r.op for r in rx})
    lines[4:4] = [
        f'{len(rx):,} 列、{n} 個 selector；{len(observed)} 個至少有一列可見複製（含整段）。',
        f'非零目標 {len({r.fn for r in rx if r.fn}):,} 個；有 arg 的列 {sum(bool(r.arg) for r in rx):,}。直接複製涵蓋 {len(direct_ids)} 個 ID，轉交再補 {len(observed - direct_ids)} 個。',
        '、'.join(f'{key} {v}' for key, v in sorted(tally.items())) + '。',
        '',
    ]
    publish('primary-receive.md', lines, check)
    return observed


def connect_text(c, tx, rx, check):
    # Restrict joins to literal localization keys, not guessed strings or entire data dumps.
    path = ROOT / 'text_data.pak'
    with path.open('rb') as f:
        (strings,) = (
            text_index(data.decode('cp950'))
            for raw, _, data in records(f, path.stat().st_size)
            if raw.lower() == b'text.txt'
        )
    byfn, bindings = defaultdict(set), defaultdict(set)
    for r in rx:
        if r.arg and r.note != 'inline' and r.fn not in (COMMON, EXTRA, 0x5EB9C0):
            byfn[r.fn].add(('收', r.op))
    for s in tx:
        if isinstance(s.op, int):
            byfn[s.fn].add(('送', s.op))
    for fn, context in byfn.items():
        for i in range(c.line[fn], c.stops[fn]):
            for key in re.findall(r'"(T_\w+)"', c.lines[i]):
                for direction, op in context:
                    bindings[direction, op, fn].add((key, i))
    out = [
        '# Packet × text_data：同函式文案線索',
        '',
        '[按 ID 看收發](opcodes.md) · [文字表實測](catalog.md)',
        '',
        '只做「在同一函式出現」的交集，不是封包名稱、結果碼對照或執行路徑證明；大型 UI 函式可能涉及多個 ID。排除 Common 與兩個共享轉派器。',
        '反例：A2C910 的 T_MSG_NET_045 會列給五個 ID，但按 selector 走 PE，只有 8280 對到取鍵 call。見[二次核對](receive-gaps.md)。',
        '保留每個 key 在該函式首次出現的行；文字取同名第一筆前 55 字。表列以 CRLF、從 1 算，– 為此表無同名。',
    ]
    out += table('ID', '方向', 'VA', 'C 行', '鍵', '表列', '文字片段')
    seen, keys = set(), set()
    for (way, op, fn), pairs in sorted(bindings.items(), key=lambda v: (v[0][1], v[0][0], v[0][2])):
        for key, i in sorted(pairs, key=lambda v: v[1]):
            if (way, op, fn, key) in seen:
                continue
            seen.add((way, op, fn, key))
            keys.add(key)
            values = strings.get(key)
            text = values[0][1] if values else ''
            out.append(
                row(
                    op,
                    way,
                    f'{fn:X}',
                    i,
                    key,
                    ','.join(str(j) for j, _ in values) if values else '–',
                    text[:55] + ('…' if len(text) > 55 else ''),
                )
            )
    out[4:4] = [
        f'{len(seen):,} 組，{len(keys)} 種鍵，其中 {len(keys & strings.keys())} 種可在 text.txt 精確對上。',
        '',
    ]
    publish('packet-text.md', out, check)


def opcode_report(tx, rx, observed, wrappers, check):
    groups, destinations, widths = Counter(), defaultdict(set), defaultdict(set)
    for s in tx:
        if isinstance(s.op, int):
            groups[s.op] += 1
            widths[s.op].add(s.length if s.length is not None else -1)
    for r in rx:
        destinations[r.op].add(r.scope)
    wrapped = Counter(op for op, _, _, _ in wrappers)
    require(wrapped.keys() <= groups.keys(), 'new ID only present via wrapper')
    ids = set(groups) | set(destinations)
    require(observed <= destinations.keys(), 'copy without receive route')
    untraced = sorted(destinations.keys() - observed)
    out = [
        '# 主 TCP · 應用 ID 索引',
        '',
        '[讀法與已拆欄位](../tcp.md) · [送出](primary-send.md) · [接收](primary-receive.md) · [文案](packet-text.md) · [可能回送](edges.md)',
        '',
        '主線數字直送點與接收分派器 selector 的聯集，**不含**另處理的控制 10/11/12、回報 32118、未定 ID queue；心跳 20000 的接收不走一般分派。副 TCP 和場上 ID 不在此表。',
        f'可數直送 ID {len(groups)}、接收候選 ID {len(destinations)}、交集 {sorted(set(groups) & set(destinations))}，聯集 {len(ids)}。',
        f'另註經 647D60 / 836BF0 的 {len(wrappers)} 個上游 call，都是 4 B。直送點數及長度不含這些呼叫；例如 4001 同時有 8 B 直送與 4 B 間接送。',
        '收發兩欄為獨立證據，不將奇數 ID + 1 當作回應。… 表示至少一個送點未定長。收軌跡 ✓ 包含轉交與整段複製；未列 scope 僅指沒有列入此靜態索引。',
    ]
    out += table(
        'ID', 'Hex', '直送點數', '直送 body B', '經 wrapper 點數', '收軌跡', '收 scope（不含層內二次轉交）'
    )
    for op in sorted(ids):
        out.append(
            row(
                op,
                f'{op:04X}',
                groups[op] or '–',
                ','.join(str(v) if v >= 0 else '…' for v in sorted(widths[op])) or '–',
                wrapped[op] or '–',
                '✓' if op in observed else '–',
                ', '.join(sorted(destinations.get(op, ()))) or ('心跳特例' if op == 20000 else '–'),
            )
        )
    out += [
        '',
        f'## 無可辨識複製的接收 ID（{len(untraced)} 個）',
        '',
        '、'.join(map(str, untraced)) + '。',
        '',
        '此處只表示所有入列 scope 都沒命中該規則。包含通知、間接轉交、以指標本身作條件等，**不能**一律推為空 body。見[逐 ID 及堆疊槽交叉核對](receive-gaps.md)。',
    ]
    publish('opcodes.md', out, check)


def edge_report(c, rx, tx, wrappers, check, export):
    """Observed direct calls only; one optional hop, never assume adjacent IDs pair."""
    variants = {s.fn for s in tx if s.op == 1003}
    require(variants == {s.fn for s in tx if s.op == 1023}, '1003/1023 pairs')
    labels = defaultdict(list)
    for i, line in enumerate(c.lines):
        if (
            line.startswith(' ')
            and (m := re.search(r'sub_([A-F0-9]{6})\(\w+, ([01])\)', line))
            and (target := int(m[1], 16)) in variants
        ):
            labels[c.fn(i), target, int(m[2])].append(i)
    selected = {}
    controls = []
    refs = c.xrefs(variants)
    for target in sorted(variants):
        body = '\n'.join(c.body(target))
        require(
            body.index('if ( a2 != 0 )')
            < body.index('sub_C6E600(1003,')
            < body.index('\n  else')
            < body.index('sub_C6E600(1023,'),
            f'variant split {target:X}',
        )
        for pc in refs[target]:
            caller = c.fn_at(pc)
            code = c.asm(caller)
            at = next(i for i, ins in enumerate(code) if ins == (pc, 'call', hex(target)))
            mode = integer(push_args(code, at, 1)[0])
            require(mode in (0, 1), 'variant argument')
            line = labels[caller, target, mode].pop(0)
            op = 1003 if mode else 1023
            selected[pc] = op
            site = next(t for t in tx if t.fn == target and t.op == op)
            controls.append(row(loc(c, caller), f'{pc:X}', line, f'{target:X}', mode, op, site.length))
    require(not any(labels.values()), 'unmatched C variant call')
    by = defaultdict(list)
    for site in tx:
        if isinstance(site.op, int):
            by[site.fn].append((site.op, site.va, '直送'))
    for op, target, pc, i in wrappers:
        by[c.fn(i)].append((op, pc, f'經 {target:X}'))
    edges = []
    for r in rx:
        if not r.arg or r.note == 'inline' or r.fn in (COMMON, EXTRA, 0x5EB9C0):
            continue
        calls = [(pc, integer(arg)) for pc, ins, arg in c.asm(r.fn) if ins == 'call' and integer(arg) in by]
        for via, fn in [(None, r.fn)] + calls:
            for op, pc, kind in by.get(fn, ()):
                if via in selected and op != selected[via]:
                    continue
                export(
                    'edges',
                    r.op,
                    r.scope,
                    f'{r.pc:X}',
                    f'{r.fn:X}',
                    f'{via:X}' if via else '',
                    f'{fn:X}',
                    f'{pc:X}',
                    op,
                    kind,
                )
                edges.append((r.op, r.scope, r.fn, via, fn, pc, op, kind))
    out = [
        '# 主線 · 收到後可能送出的呼叫關係',
        '',
        '[逐點](primary-send.md) · [收包](primary-receive.md) · [對照實例](../flows.md)',
        '',
        '## 1003 / 1023 的共用寄件函式',
        '',
        f'{len(variants)} 個函式有這兩個分支，找到 {len(selected)} 個直接上游 E8（兩臂各自被選到的 call 數：{counts(Counter(selected.values()))}）。',
        '以 PE 最末 push 對照 C 第二參數及 if / else。看得到分支，不等於此版本一定走到；反過來沒有直接呼叫也不能排除間接呼叫。',
    ]
    out += table('上游', '呼叫 VA', '呼叫 C 行', '送件函式', '參數', '所選 ID', '候選 B') + controls
    out += [
        '',
        '## 以收包目標往下追',
        '',
        f'共 {len(edges)} 條，涵蓋 {len({e[0] for e in edges})} 個收 ID、{len({e[6] for e in edges})} 個送 ID。',
        '每條只問：該函式本身或它直接 call 的函式內有沒有這個送點？不推斷必送、先後、狀態或應答關係。',
        '剔除共用分派器及內聯 case；不追 virtual、queue、其他連線、間接回呼。經 wrapper 時最後一個 VA 為傳入該 ID 的呼叫，否則為 C6E600 的呼叫。',
        '只有前表的共用函式按實參排除另一臂。不同收包層、分支及 call 不合併。',
    ]
    out += table('收', 'scope', '目標', '往下一層的 call', '送件所在函式', '送點 VA', '送', '型態')
    for incoming, scope, target, via, fn, pc, op, kind in edges:
        out.append(
            row(
                incoming,
                scope,
                loc(c, target),
                f'{via:X}' if via else '同函式',
                loc(c, fn),
                f'{pc:X}',
                op,
                kind,
            )
        )
    publish('edges.md', out, check)


def peer_report(c, refs, check, export):
    p = peer.verify_primitives(c, refs)
    rx = peer.receivers(c)
    tx = peer.composers(c, refs, rx)
    grouped = defaultdict(lambda: [[], [], [], []])
    for op, fn, i, sink, fields in tx:
        export('peer-tx', op if op >= 0 else '動態', f'{fn:X}', i, sink, fields)
        if op > 0 and '僅建構' not in sink:
            grouped[op][0 if sink.startswith('→H') else 2].append(fields)
    for op, layer, fn, fields in sorted(rx):
        export('peer-rx', op, layer, f'{fn:X}', c.line[fn], fields)
        grouped[op][1 if layer == 'Host' else 3].append(fields)
    write_ids = {op for op, (a, _, b, _) in grouped.items() if a or b}
    read_ids = {r[0] for r in rx}
    summary = Counter()

    def compare(t, r):
        if not t and not r:
            return '–'
        if not t or not r:
            return '單邊'
        if set(t) != set(r):
            return '有差'
        if '—' in t or 'inline' in t:
            return '無直接讀寫'
        return '同形'

    pairs, differences = [], set()
    for op, (tohost, host, toclient, client) in sorted(grouped.items()):
        a, b = compare(tohost, host), compare(toclient, client)
        for direction, status in ((peer_review.TO_HOST, a), (peer_review.TO_GAME, b)):
            summary[status] += 1
            if status == '有差':
                differences.add((direction, op))
        pairs.append(row(op, len(tohost), len(host), a, len(toclient), len(client), b))
    out = [
        '# 場上封包 · 建構、轉送與消費',
        '',
        '[路徑、格式及例外](../peer.md) · [逐分支差異](peer-differences.md) · [副線](secondary.md)',
        '',
        f'具名 selector 聯集 {len(grouped)}。C6F3E0 呼叫 {len(refs[peer.CREATE])} 個，另列一次 C6F480 重設；收端 {len(rx)} 列、{len(read_ids)} 個 ID。',
        f'有路徑的正數寫端 ID {len(write_ids)} 個。只見寫端：{sorted(write_ids - read_ids)}；只見讀端：{sorted(read_ids - write_ids)}。',
        f'共 {p["c_functions"]} 個函式有 primitive；C {p["c_calls"]:,} 次、PE {p["pe_calls"]:,} 次。旗標 arm 分開後檢查 {p["profiles"]} 個非空讀或寫序列。',
        f'旗標分支覆蓋 11B696C：{p["flags"]["696C"]} 函式；11B6A68：{p["flags"]["6A68"]} 函式。各讀端列數：{counts(Counter(s[1] for s in rx))}。',
        f'寫端路徑（含重設）：{counts(Counter(s[3] for s in tx))}。',
        '實體呼叫數有差異的函式：' + ', '.join(f'{fn:X}' for fn in p['folded']) + '。見方法，特別是 A468A0。',
        '',
        '## 方向比對',
        '',
        'C=遊戲端，H=Host。H→C 欄另含觀戰與單送。數字是建構或接收候選列數，不是封包長度。',
        '同形=同方向兩邊非空的直接 primitive 字串集合相同（含分支旗標）；並不驗證次數、語意、raw 大小及可達性。未找到 sink 的建構點不納入比對。',
        '「有差」含某一層沒讀或僅讀前綴等情形；單邊可能屬於其他路徑。– 表該方向沒有列。',
        '',
        '方向×ID 分布：' + '、'.join(f'{k} {v}' for k, v in sorted(summary.items())) + '。',
    ]
    out += table('ID', 'C 寫', 'H 讀', 'C→H', 'H/副線寫', 'C 讀', 'H→C') + pairs
    out += [
        '',
        '## 寫端',
        '',
        'b=1、w=2、i/d/f=4 bytes（i 與 d 是不同 helper 組，符號性待定）；raw=變長，raw15=15。× 是連續同 helper 類。',
        '696C / 6A68〔關 / 開〕表示 11B696C 或 11B6A68 的兩臂。其餘條件與迴圈未展開；— 沒有該直接 primitive，不等於空 body。',
        '「同號」從輸入取 ID，能連到 Host 分派器時才填 ID；動態是其餘，0 為物件初始化。僅建構表示本區段沒見到已知 sink。6708 寫序列跟入 A39B30。',
    ]
    out += table('ID', '函式', '建構 C 行', '路徑', '寫序列')
    out.extend(row(op if op >= 0 else '動態', loc(c, fn), i, sink, fields) for op, fn, i, sink, fields in tx)
    out += [
        '',
        '## 讀端',
        '',
        '同一 ID 可能有多處；Host、Game、GamePractice 與 GamePlayGround 各自分派。並列 ≠ 每個模式都會觸發。',
    ]
    out += table('ID', '分派層', '消費函式 / 內聯入口', '讀序列')
    out.extend(row(op, layer, loc(c, fn), fields) for op, layer, fn, fields in sorted(rx))
    publish('peer.md', out, check)
    peer_review.report(c, tx, rx, differences, p['roster'], check, export)
    print('peer', summary)
    return grouped


PACKET_TABLES = {
    **legacy_ids.TABLES,
    'send': 'lane id function callVA Cline bodyBytes checked widths alternatives',
    'receive': 'id scope callVA function arg note status via copyVA:bytes',
    'receive-gaps': 'id scope callVA function arg note kind dataVA nextVA argClines',
    'edges': 'rxId scope rxCallVA target via txFunction txCallVA txId kind',
    'peer-tx': 'id function Cline route writes',
    'peer-rx': 'id scope function Cline reads',
    'peer-branches': 'id direction side layers function Cline startVA endVA condition fields helperBytes',
}


def run(check=False, export=False):
    c = Client()
    refs = c.xrefs(peer.HELPERS | WRAPPERS | SOCKETS.keys() | {SEND, SECOND, ERROR, peer.CREATE, peer.RESET})
    for target, n in SOCKETS.items():
        require(len(refs[target]) == n, f'new caller of {target:X}')
    require([c.u32(0x118D230 + 4 * i) for i in range(12)] == WIDTHS, 'ENet length table')
    sends = send_sites(c, refs)
    tx = [t for t in sends if t.dest == SEND]
    rx, stats = routes(c)
    wrappers = indirect_sends(c, refs)
    with exports(export, PACKET_TABLES) as record:
        for site in sends:
            record(
                'send',
                'primary' if site.dest == SEND else 'secondary',
                site.op,
                f'{site.fn:X}',
                f'{site.va:X}',
                site.line,
                site.length,
                site.checked,
                site.fields,
                site.alternatives,
            )
        primary_tx(c, tx, wrappers, check)
        edge_report(c, rx, tx, wrappers, check, record)
        secondary(c, [t for t in sends if t.dest == SECOND], check)
        layers(c, stats, check)
        observed = primary_rx(c, rx, check, record)
        opcode_report(tx, rx, observed, wrappers, check)
        gaps.report(c, rx, observed, check, record)
        connect_text(c, tx, rx, check)
        grouped = peer_report(c, refs, check, record)
        legacy_ids.report(tx, rx, grouped, record, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='Compare Markdown instead of replacing files')
    cli.add_argument(
        '--export', action='store_true', help='Write local per-site and per-copy TSVs to .cache/audit'
    )
    args = cli.parse_args()
    run(args.check, args.export)
