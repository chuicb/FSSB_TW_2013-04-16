"""Historical PDB text, Lua constants and actual TW motion selectors are independent witnesses."""

import re
from collections import defaultdict
from typing import NamedTuple

import court_queue
from client import ROOT, checked, publish, require, row, table
from court_events import states
from legacy import artifact, declarations
from passing_probe import hx

TABLES = {
    'legacy-states': 'object value oldName oldLine repeatLine luaName luaLine equal pairs assignments maxNo atLimit overLimit',
    'legacy-actions': 'id oldName headerLine role stateLine startLine sendLine sendArgs processLine processArgs groups slot example game practice host read start shape',
}
CLASSES = {'C': 'CLogicCharacter', 'B': 'CLogicBall', 'L': 'CLogicLayer_Game'}
ACTIONS = {1007: 'Shoot', 1008: 'Block', 1011: 'Rebound', 1016: 'TipIn', 1017: 'TipOut'}


class Member(NamedTuple):
    line: int
    offset: int
    size: int
    kind: str


class Class(NamedTuple):
    lines: tuple
    size: int
    body: tuple

    def fields(self):
        fields = {}
        for n, s in self.body:
            m = re.fullmatch(r'(.+?) (m_\w+);// Offset=(0x[0-9a-f]+) Size=(0x[0-9a-f]+)', s)
            if m:
                require(m[2] not in fields, f'duplicate member {m[2]}')
                fields[m[2]] = Member(n, int(m[3], 16), int(m[4], 16), m[1])
        return fields

    def method(self, name):
        """For simple signatures only: count arguments, not their stack or serialized widths."""
        pat = re.compile(r'\b' + re.escape(name) + r'\(([^()<>]*)\);')
        result = [(n, m[1]) for n, s in self.body if (m := pat.search(s))]
        require(len(result) == 1, f'expected one simple declaration: {name}')
        n, args = result[0]
        return n, (args.count(',') + 1 if args.strip() else 0)


def blocks(lines, heading):
    """One-based FreeStyle.h. Handle inner unions instead of stopping at the first };."""
    hits = [i for i, s in enumerate(lines) if re.fullmatch(heading, s)]
    require(hits, f'no old declaration for {heading}')
    bodies = []
    for start in hits:
        require(lines[start + 1] == '{', f'old block H{start}')
        depth = 1
        for i in range(start + 2, len(lines)):
            token = lines[i].strip()
            depth += int(token == '{') - int(token == '};')
            if not depth:
                bodies.append(lines[start + 2 : i])
                break
        else:
            raise ValueError(f'unclosed block H{start}')
    require(all(x == bodies[0] for x in bodies), f'conflicting old copies {hits}')
    return tuple(hits), tuple((n, s.strip()) for n, s in enumerate(bodies[0], hits[0] + 2))


def get_class(lines, name):
    hits, body = blocks(lines, r'class ' + re.escape(name) + r' : .+// Size=0x[0-9a-f]+ \(Id=\d+\)')
    sizes = {int(lines[i].split('Size=')[1].split()[0], 16) for i in hits}
    require(len(hits) == 2 and len(sizes) == 1, f'old class size {name}')
    return Class(hits, sizes.pop(), body)


def enum(lines, name):
    hits, body = blocks(lines, 'enum ' + name)
    result = {}
    for i, s in body:
        m = re.fullmatch(r'(\w+)=(\d+),?', s)
        require(m and int(m[2]) not in result, f'old {name} H{i}')
        result[int(m[2])] = (m[1], *(i + j - hits[0] for j in hits))
    return result


def lua_states(text):
    # INPUT_SIGNAL is the only unprefixed member of this group. Ignore STATE_Start etc.
    result = {}
    for obj, prefix in [('C', b'STATE'), ('B', b'BALLSTATE')]:
        result[obj] = {k: (prefix.decode() + '_' + name, n) for k, (n, name) in states(text, prefix).items()}
    for n, s in enumerate(text.splitlines(), 1):
        if m := re.fullmatch(rb'\s*INPUT_SIGNAL\s*=\s*(\d+)\s*', s.partition(b'--')[0]):
            k = int(m[1])
            require(k not in result['C'], 'duplicate Lua state')
            result['C'][k] = ('INPUT_SIGNAL', n)
    return result


def motion_counts(motions, limit):
    values = defaultdict(list)
    for (group, no), choices in motions.items():
        values[group].extend([no] * len(choices))
    return {
        g: (len(set(v)), len(v), max(v), v.count(limit), sum(n > limit for n in v)) for g, v in values.items()
    }


def compare_states(lines, motions, record):
    enums = {'C': enum(lines, 'CHARACTER_STATE_'), 'B': enum(lines, 'BALL_STATE_')}
    types = enum(lines, 'STATE_TYPE_')
    lua = lua_states(
        checked(
            ROOT / 'work_dreamAI/Script/system_const.lua',
            '8e9c064aee3fc3870bbdd2df1f66951d896ecc33f0db8ec9187fdb5065319a8b',
        )
    )
    require(types[128] == ('TYPE_MAX', 696, 15272) and len(types) == 129, 'old type limit')
    counts = motion_counts(motions, max(types))
    rows = table('物件', '值', '舊名', 'H 行', 'Lua 名', 'Lua 行', '碼對', '選名列', '最大號', '=128', '>128')
    for obj, entries in enums.items():
        require(entries.keys() == lua[obj].keys(), f'{obj} state values')
        for k in sorted(entries.keys() | (counts.keys() if obj == 'C' else set())):
            old, i, *repeat = entries.get(k, ('', ''))
            require(len(repeat) <= 1, f'old enum copies {obj}{k}')
            j = repeat[0] if repeat else ''
            new, n = lua[obj].get(k, ('', ''))
            equal = int(old == new) if old else ''
            require((equal == 1) == bool(old and (obj == 'C' or k == 0)), f'{obj}{k} spelling')
            sizes = counts.get(k, (0, 0, '', 0, 0)) if obj == 'C' else ('',) * 5
            record('legacy-states', obj, k, old, i, j, new, n, equal, *sizes)
            rows.append(
                row(obj, k, old or '—', ' / '.join(str(v) for v in (i, j) if v) or '—', new or '—', n, *sizes)
            )
    above = sorted(counts.keys() - enums['C'].keys())
    return [
        '## 組與號要分開',
        '',
        'H 是舊 `FreeStyle.h`，Lua 是台版 `work_dreamAI/Script/system_const.lua`。C 為角色、B 為球。H 的 `CHARACTER_STATE_` 43 值（含 `INPUT_SIGNAL`、`STATE_MAX`）在 Lua 中同名同值；`BALL_STATE_` 五值只有 0 同名，其餘只按值並列。表中以角色和球分開編鍵。',
        '',
        f'舊 `STATE_TYPE_` 的 `TYPE_MAX` 在 H696、15272 都是 128。台版 `43E550` 有 {len(motions):,} 個組號對、{sum(v[1] for v in counts.values()):,} 筆選名；{sum(v[3] for v in counts.values())} 筆號等於 128、{sum(v[4] for v in counts.values())} 筆更大。組 {", ".join(map(str, above))} 也能選名。這不是說每個組都能進相同的比賽分派。',
        '',
        '`legacy-states` 右五欄只算角色，按 [motions](motions.md) 的**選名列**計數，含條件與先寫後蓋；只有碼對欄去重。空白表示不適用；沒有選名不等於沒有這個狀態。',
        *rows,
    ]


def compare_actions(c, classes, rx, tx, record):
    old = {d.op: d for d in declarations() if d.direction == 'C2H' and d.name.startswith('C2H_CHARACTER_')}
    require(ACTIONS.keys() == court_queue.ACTIONS.keys(), 'five court actions')
    rows = table(
        'C2H',
        '舊名',
        '舊狀態送／起',
        '舊層送／收（形參個數）',
        '台組',
        'v',
        'Game／Practice 寫',
        'Host／Game 讀',
        '套用',
    )
    for op, name in ACTIONS.items():
        d = old[op]
        require(d.name == 'C2H_CHARACTER_' + name.upper(), f'old {op} macro')
        state, _ = classes['C'].method('SendState_' + name)
        start, _ = classes['C'].method('StateFlow_' + name + 'Start')
        send, sn = classes['L'].method('SendPacket_' + name)
        read, rn = classes['L'].method('ProcessPacket_' + name)
        a = court_queue.ACTIONS[op]
        wr, alt, rd, host, shape, _ = court_queue.endpoints(c, op, a, rx, tx)
        groups = '/'.join(map(str, a.states))
        record(
            'legacy-actions',
            op,
            d.name,
            d.line,
            name,
            state,
            start,
            send,
            sn,
            read,
            rn,
            groups,
            a.slot,
            hx(a.example),
            hx(wr),
            hx(alt),
            hx(host),
            hx(rd),
            hx(a.start),
            shape,
        )
        rows.append(
            row(
                op,
                f'{name} P{d.line}',
                f'{state} / {start}',
                f'{send} ({sn}) / {read} ({rn})',
                groups,
                a.slot,
                f'{wr:X} / {alt:X}',
                f'{host:X} / {rd:X}',
                hx(a.start),
            )
        )
    return [
        '## 五種場上動作',
        '',
        'P 是舊 `PacketDef.h`。左兩組行號依次找 H 的 `CLogicCharacter::SendState_X`、`StateFlow_XStart` 及 `CLogicLayer_Game::SendPacket_X`、`ProcessPacket_X`。括號計 C++ 形參，含分解器、參考、向量各一；**不是**台版欄數，也不由宣告位置算 v 槽。',
        *rows,
        '',
        '右欄沿 [court-queue](court-queue.md) 獨立核對三張 v 表、兩種寫端和回送路徑，PlayGround 與 Game 同寫。`legacy-actions` 的 `shape` 才是台版 helper 序列。套用點按當時組號分派，不用舊名選處理器。',
    ]


def report(c, motions, rx, tx, record, check):
    lines = [''] + artifact('FreeStyle.h').split('\n')
    require('pdbripper v2.03' in lines[4], 'old PDB text')
    classes = {key: get_class(lines, name) for key, name in CLASSES.items()}
    publish(
        'legacy-court.md',
        [
            '# 舊名稱與台版場上動作',
            '',
            '[跨版判讀](../legacy.md) · [方向與號碼](legacy-ids.md) · [欄位](legacy-layout.md) · [工具](../../tools/audit/legacy_court.py)',
            '',
            '舊 `FreeStyle.h` 是 pdbripper 產物。以下三個類別各有兩份宣告；逐行核對大括號內的內容與類別 Size 後才取第一份。方法旁的 `Offset=0x0 Size=…` 不當資料欄或台版 VA。',
            *table('記號', '舊類別', 'H 起點', '舊 Size'),
            *(row(k, CLASSES[k], ' / '.join(map(str, v.lines)), hex(v.size)) for k, v in classes.items()),
            '',
            *compare_actions(c, classes, rx, tx, record),
            '',
            *compare_states(lines, motions, record),
        ],
        check,
    )
    return classes
