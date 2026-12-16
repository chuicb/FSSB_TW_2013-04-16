"""Second pass over primary RX selectors without a recognized copy, in this build only."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass

from client import BASE, counts, publish, require, row, table
from dispatch import COMMON, DRAINS, EXTRA, GAME, factory, walk
from wire import integer

TOURNAMENT = 0x5EB9C0
RELAYS = {COMMON: '轉 Common', TOURNAMENT: '轉 UI76 / TournamentAlt'}
# Hand-reviewed examples, not packet names. Each line must belong to one of
# the selector's actual dispatchers or targets. The classification is computed separately.
SAMPLES = {
    1302: (343149, 'Common 直接回傳 a1'),
    1503: (350062, 'a2 非零才呼叫 602FC0 並處理 UI'),
    3018: (640847, 'UI24：89EE10 重設欄位，再以成員值呼叫 89F320'),
    3052: (577502, 'Room 取 T_MSG_MATCH_018'),
    3514: (339480, 'Common 重設狀態後可能再傳兩引數給 8B3350'),
    6055: (577147, 'Room 取 T_MSG_MATCH_067'),
    6060: (829204, '條件式建構場上 1037，交 A1A8D0'),
    6076: (580688, 'Room：條件式寫回狀態 +4812'),
    6086: (826420, 'GameLogic 以 call_straight_victory 呼叫 445920，後接 58BC10'),
    6171: (870323, 'VSLobby 取 T_MSG_LEAGUE_001；ClubList 為空實作'),
    6360: (142872, 'RandomCardShop 清 +161、+148'),
    6386: (424783, 'IDCheck：C 僅分號，PE 僅建立及清理堆疊框'),
    6453: (374571, 'ClubList 取 T_MSG_CLUB_043'),
    6877: (152910, 'Common 回傳參數；SpecialClothesShop 另呼叫 46AD10'),
    7013: (827845, 'A2C910 內層 switch 的 default 候選，不是 8280 的文案臂'),
    7071: (827012, '由本機資料組主線 7072，候選長度 80 B'),
    7095: (850480, 'VSLogic → UI62；Shared / Common 也未見專屬呼叫'),
    7101: (600171, 'Room 取 T_MSG_MATCH_080；另有同號主線送點'),
    8017: (834860, 'GameLogic 設 +7304；Room / VSLobby 另呼叫 5EC450'),
    8064: (827812, 'A2C910：設 +996'),
    8107: (827819, 'A2C910：清除欄位，呼叫 805F10'),
    8280: (827830, 'A2C910：取 T_MSG_NET_045，另有 L827889'),
    8281: (455419, 'Lobby 依狀態設定 +644；Shared 另列 v56 候選'),
    8302: (340070, 'Common：C 僅分號，PE 僅建立及清理堆疊框'),
    8352: (340063, 'Common 以 T_MSG_HS_029 呼叫 5F7DB0'),
    8365: (338569, 'Shared → 5EB9C0；UI76 與 TournamentAlt 未見對應消費者'),
    8388: (646411, '兩個競賽入口都到 8AAB50，取 T_MSG_TOURNAMENT_001'),
    8405: (827807, 'A2C910：S2C_TOURNAMENT_GAME_END 字面值'),
    8408: (593307, 'Room 設 +6604'),
    8417: (645654, '取 T_MSG_TOURNAMENT_023'),
    8418: (645739, '取 T_MSG_TOURNAMENT_032'),
    8421: (650423, '取 T_MSG_TOURNAMENT_037'),
    8431: (349025, '601100 條件式送 UI2 的本地命令 10032'),
    8610: (886458, 'VSLobby 設 +1068 為 5，再呼叫 A9BC00'),
    8803: (725617, 'Room_AI 設 +1375；Game / PlayGround 為空實作，Practice 另有動作'),
    9191: (858912, 'VSLogic 組介面層命令 3'),
    9201: (868958, 'VSLobby 呼叫 AAD550，條件式清 +2308'),
    9256: (853062, 'VSLogic 設 +100'),
    9322: (856652, 'VSLogic 條件式設目標物件 +12、+13'),
    9450: (349899, 'Common 取 T_MSG_NOTICE_014'),
    12002: (868934, 'VSLobby 把靜態位址 10B30E4 傳給 5E9920'),
    20001: (478962, 'Login 有條件送出主線 20002'),
}


@dataclass(frozen=True)
class Frame:
    kind: str
    cleanup: int
    data: tuple[int, ...]
    size: tuple[int, ...]
    lines: tuple[int, ...]


def inspect_frame(c, fn, arg):
    """Check the two final stack slots against formal parameters, not local memcpy sites."""
    code = c.asm(fn)
    tag = f'{fn:X} arg{arg}'
    require([t[1:] for t in code[:2]] == [('push', 'ebp'), ('mov', 'ebp, esp')], tag + ' prologue')
    (end,) = [i for i, (_, ins, _) in enumerate(code) if ins == 'ret']
    cleanup = integer(code[end][2])
    data_offset = 4 * (arg + 1)  # saved EBP and return PC precede argument 1
    require(cleanup == data_offset and all(ins == 'int3' for _, ins, _ in code[end + 1 :]), tag + ' frame')
    sig = c.sigs[fn]
    params = sig.partition('(')[2].rpartition(')')[0].split(', ')
    require('__thiscall' in sig or '__stdcall' in sig, tag + ' convention')
    require(len(params) == arg + 1 + int('__thiscall' in sig), tag + ' arity')
    body = [
        (i, s.partition('//')[0].strip()) for i, s in enumerate(c.body(fn), c.line[fn]) if s.startswith(' ')
    ]
    slots = defaultdict(list)
    for pc, _, op in code[:end]:
        offsets = re.findall(r'\[ebp \+ (0x[0-9a-f]+|\d+)\]', op)
        require(len(offsets) == op.count('[ebp +') and '[esp +' not in op, tag + ' unknown slot')
        for offset in offsets:
            offset = int(offset, 0)
            require(offset in range(8, cleanup + 5, 4), tag + ' unexpected positive EBP offset')
            slots[offset].append(pc)
    lines = set()
    for offset, param in zip((data_offset, data_offset + 4), params[-2:], strict=True):
        formal = re.search(r'\ba\d+$', param)
        require(formal, tag + ' parameter name')
        hits = [i for i, s in body if re.search(rf'\b{formal[0]}\b', s)]
        require(bool(hits) == bool(slots[offset]), tag + ' C/PE disagreement')
        lines.update(hits)
    data, size = tuple(slots[data_offset]), tuple(slots[data_offset + 4])
    ops = [t[1:] for t in code[2:end]]
    if not data and not size:
        stub = ops == [
            ('push', 'ecx'),
            ('mov', 'dword ptr [ebp - 4], ecx'),
            ('mov', 'esp, ebp'),
            ('pop', 'ebp'),
        ]
        require(stub == ([s for _, s in body if s] == [';']), tag + ' empty body')
        kind = '空實作' if stub else '未見取用'
    elif fn in (0x5F5080, 0x5EDC30):
        require(
            ops[2:]
            == [
                ('mov', 'eax, dword ptr [ebp + 8]'),
                ('mov', 'dword ptr [ebp - 4], eax'),
                ('mov', 'esp, ebp'),
                ('pop', 'ebp'),
            ]
            and [c.lines[i].strip() for i in lines] == ['return a1;'],
            tag,
        )
        kind = '回傳指標'
    elif fn == 0x602ED0:
        require(
            data == (0x602ED9,)
            and not size
            and lines == {350062}
            and (data[0], 'cmp', 'dword ptr [ebp + 8], 0') in code
            and 'if ( a2 != 0 )' in c.lines[350062],
            tag,
        )
        kind = '只測非零'
    else:
        require(fn == 0x5EDA10 and data == (0x5EDAA0,) and size == (0x5EDA9B,) and lines == {339480}, tag)
        require(
            [s for pc, ins, s in code if 0x5EDA9B <= pc <= 0x5EDAA7 and ins in ('push', 'call')]
            == ['ecx', 'edx', '0x8b3350']
            and inspect_frame(c, 0x8B3350, 1).kind == '未見取用',
            tag + ' relay',
        )
        kind = '再傳兩槽'
    return Frame(kind, cleanup, data, size, tuple(sorted(lines)))


def check_dispatch(c, by_id):
    """Check specific selector paths independently of the broad route table's threshold."""
    ui = {n: c.u32(c.vt[factory(c)[n]] + 172) for n in (24, 62, 76)}
    require(ui == {24: 0x89EA60, 62: 0xA879E0, 76: 0x8A9510}, 'UI v43')

    def calls(fn, op):
        return set(walk(c, fn, 1 << op)[0])

    shared = {(0xA879FA, EXTRA, 2), (0xA87A10, COMMON, 2)}
    for op, routes in by_id.items():
        if any(r.note == 'UI62' for r in routes):
            require(shared <= calls(ui[62], op), f'UI62 shared {op}')
    for op in (7095, 8365):
        require(calls(ui[62], op) == shared and not calls(COMMON, op), f'UI62 {op}')
    require(not calls(EXTRA, 7095) and calls(EXTRA, 8365) == {(0x5EB871, TOURNAMENT, 2)}, 'Shared relay')
    require(
        {t for t in calls(TOURNAMENT, 8365) if t[2]} == {(0x5EBA31, 'indirect', 2), (0x5EBADD, 0x8A9360, 2)}
        and not calls(ui[76], 8365)
        and calls(0x8A9360, 8365) == {(0x8A9369, 0x603770, 0)},
        '8365 terminals',
    )

    require((0x5ED6CF, 'indirect', 2) in calls(COMMON, 3018), '3018 UI24 forwarding')
    for op in (9201, 12002):
        require(not calls(EXTRA, op) and not calls(COMMON, op), f'UI62 inline {op}')

    # Inline sites are not ordinary two-argument targets. Ignore stack checks and the next dequeue.
    expected = {
        3018: (ui[24], {0x89EE10, 0x89F320}),
        6086: (GAME, {0x445920, 'indirect', 0x58BC10}),
        9201: (ui[62], {0xAAD550}),
        12002: (ui[62], {0x5E9920}),
    }
    require(
        {r.op for routes in by_id.values() for r in routes if r.note == 'inline'} == expected.keys(),
        'inline IDs',
    )
    for op, (fn, targets) in expected.items():
        active = calls(fn, op) - shared
        require(
            {(t, arg) for _, t, arg in active if t not in (0xFE0C9C, 0xC6E6A0)} == {(t, 0) for t in targets},
            f'inline {op}',
        )
    require(
        not any(
            slot in s for pc, _, s in c.asm(GAME) if 0xA2918A <= pc < 0xA29224 for slot in DRAINS[GAME][1:]
        ),
        '6086 locals',
    )
    require(
        c.pe.startswith(b'call_straight_victory\0', 0x10B0590 - BASE)
        and (0xA291D4, 'push', '0x10b0590') in c.asm(GAME),
        '6086 effect',
    )
    # A same-function localization hit need not be on a path for this selector.
    multi = {op for op, routes in by_id.items() if any(r.fn == 0xA2C910 for r in routes)}
    require(multi == {7013, 8064, 8107, 8280, 8405}, 'A2C910 selectors')
    require(
        c.pe.startswith(b'T_MSG_NET_045\0', 0x1087C34 - BASE)
        and {pc for pc, ins, s in c.asm(0xA2C910) if (ins, s) == ('push', '0x1087c34')} == {0xA2CE37, 0xA2D174},
        'A2C910 text pointer',
    )
    for op in multi:
        pcs = {pc for pc, t, _ in calls(0xA2C910, op) if t == 0x42FF80}
        require(pcs == ({0xA2CE3C, 0xA2D179} if op == 8280 else set()), f'A2C910 localization {op}')


def category(kinds):
    """Summarize an ID, retaining all per-route results in the export."""
    for kind in ('再傳兩槽', '只測非零', '回傳指標', '未見取用', '空實作', '內聯'):
        if kind in kinds:
            return kind
    return '只見轉派'


def pcs(values):
    return ','.join(f'{pc:X}' for pc in values)


def report(c, rx, observed, check, export):
    by_id, owners = defaultdict(list), defaultdict(set)
    for r in rx:
        if r.op not in observed:
            by_id[r.op].append(r)
            if r.arg and r.fn not in RELAYS:
                owners[r.fn, r.arg].add(r.op)
    require(by_id.keys() == SAMPLES.keys(), 'review new RX gaps')
    check_dispatch(c, by_id)
    frames = {k: inspect_frame(c, *k) for k in owners}
    summary, routes, rows = Counter(), Counter(), []
    for op, group in sorted(by_id.items()):
        line, example = SAMPLES[op]
        require(c.fn(line) in {fn for r in group for fn in (r.entry, r.fn)}, f'RX example {op}')
        for key in re.findall(r'T_MSG_\w+', example):
            require(key in c.lines[line], f'RX text {op} L{line}')
        kinds = set()
        for r in group:
            frame = frames.get((r.fn, r.arg))
            if frame:
                kind = frame.kind
            elif r.fn in RELAYS:
                kind = RELAYS[r.fn]
            else:
                require(r.note in ('inline', 'UI62', 'UI24'), f'unreviewed relay {r.pc:X}')
                kind = '內聯' if r.note == 'inline' else '轉 ' + r.note
            kinds.add(kind)
            routes[kind] += 1
            export(
                'receive-gaps',
                op,
                r.scope,
                f'{r.pc:X}',
                f'{r.fn:X}' if r.fn else '',
                r.arg or '',
                r.note,
                kind,
                pcs(frame.data) if frame else '',
                pcs(frame.size) if frame else '',
                ','.join(map(str, frame.lines)) if frame else '',
            )
        kind = category(kinds)
        summary[kind] += 1
        rows.append(
            row(
                op,
                len(group),
                kind,
                ', '.join(sorted({r.scope for r in group})),
                f'{c.fn(line):X} L{line}',
                example,
            )
        )
    out = (
        [
            '# 主 TCP · 沒有複製軌跡的接收 ID',
            '',
            '[判讀方法與例外](../tcp.md) · [完整路由](primary-receive.md) · [可能回送](edges.md) · [文案共現](packet-text.md) · [body 詞彙](fs-common.md)',
            '',
            f'集合為接收 selector 減去任一路由已有直接或轉交複製者。共 {len(by_id)} 個 ID、{sum(routes.values())} 條路由。**不推定 body 長度**。',
            f'按 ID：{counts(summary)}。按路由：{counts(routes)}。',
            '',
            '同一 ID 的多條路由，先列有明確引數操作的類別，再看非空目標、空實作、內聯，最後才是只有轉派。',
            '舉例欄只指出其中一條可能路徑，並非必然效果或正式名稱。完整逐路由判讀可匯出 `receive-gaps.tsv`。',
        ]
        + table('ID', '列', '分類', '入口', '例證 VA / 行', '觀察')
        + rows
    )
    out += [
        '',
        '## 普通目標：PE 與 C 交叉核對',
        '',
        f'排除轉派器和內聯後，依（函式、資料引數位置）去重為 {len(frames)} 組。{counts(Counter(f.kind for f in frames.values()))}。',
        '位置從 1 起、不含 ECX；最後兩個堆疊槽是資料指標候選與其後一槽。`ret` 的清理量以十進位 bytes 列出，不是訊息長度。',
        '兩個 VA 欄列出顯式 `[ebp + 常數]` 引用，C 欄只列函式體內的參數名。– 表這種檢查沒有命中，不能排除別名、其他層或隱含狀態。',
    ] + table('ID', '目標 VA / 行', '位置', 'ret', '指標槽 VA', '後槽 VA', 'C 引數引用行', '判讀')
    for (fn, arg), f in sorted(frames.items()):
        out.append(
            row(
                ','.join(map(str, sorted(owners[fn, arg]))),
                f'{fn:X} L{c.line[fn]}',
                arg,
                f.cleanup,
                pcs(f.data) or '–',
                pcs(f.size) or '–',
                ','.join(map(str, f.lines)) or '–',
                f.kind,
            )
        )
    publish('receive-gaps.md', out, check)
