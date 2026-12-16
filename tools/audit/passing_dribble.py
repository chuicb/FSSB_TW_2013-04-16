"""After a reception: support timers, F priority, movement-dependent checks and the two lists for S62."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import census, compact, slot, string
from passing_probe import CHAR, document, hx, indexed, literal
from passing_ranges import neighbor
from passing_short import angle
from passing_support import radius

TABLES = {
    'passing-expiry': 'C1780 C1824 C2200 C2204 C1784 C2060 flag6A78 dt next1780 next1824 next2200 next2204 next1784 next2060',
    'passing-priority': 'S28 S14 S50 S38 flag6994 S62 fn',
    'passing-zone': 'base delta stored C1580 radius1 radius5',
    'passing-drive': 'degrees case sign C1384 F odd side C1588 group no byteVA selectVA name',
    'passing-dribble': 'group no list selectVA name source index frames rate events BTFakeEnd C1544',
    'passing-quick': 'scenario consumed19 stop',
}
STORES = {174: 0x545C0D, 175: 0x545BF4, 176: 0x545C46, 177: 0x545C2D}


class Timers(NamedTuple):
    bonus: int
    elapsed: float
    flag: int
    short: float
    kind: int
    extra: float


def tick(state, enabled, dt):
    """Stores in 484EC0, excluding any other writes in this or other routines."""
    b, t, f, s, k, e = state
    dt = single(dt)
    if b in (1, 2):
        t = single(single(t) + dt)
        if t > 1:
            b, t, f, s = 0, 0, 0, 0
    if enabled and k == 7:
        e = single(single(e) + dt)
        if e > 2:
            k, e = 0, 0
    if f:
        s = single(single(s) + dt)
        if s > single(0.3):
            f, s = 0, 0
    return Timers(b, t, f, s, k, e)


def priority(s28, s14, s50, s38, flag, s62):
    if s28:
        return 0x4BA640
    if s14 or s50:
        return 0x4B3310
    if s38 and not flag:
        return 0x4A1420
    return 0x5458D0 if s62 else None


def zone(d):
    distance = single(d)
    if distance < 2.425:
        return 6
    return 12 if distance < single(2.425) or distance > 6.25 else 8


def quick(
    *,
    state=7,
    bonus=1,
    marked=1,
    pending=0,
    local=True,
    character=1,
    mask=0,
    pressed=True,
    direction=True,
    area=8,
    position=4,
):
    """First failing test within 5458D0, for the base character and a stable direction result."""
    for ok, stop in (
        (state in (1, 2, 4, 7), '1500'),
        (bonus in (1, 2), '1780'),
        (marked, '2200'),
        (pending != 11, '1524'),
        (local, '5813C0'),
        (character != 1 or not mask & 0x200, '1400'),
        (pressed, 'v85'),
        (direction, 'v83'),
    ):
        if not ok:
            return False, stop
    if area != 8:
        return True, '1580'
    if position != 4:
        return True, '1428'
    return True, '5217E0'


def drive(degrees, y, character, mode, odd):
    """Same nonzero vectors, stable between 53B780 and 53BCA0. Positive y yields 4 from 53B780."""
    side = (4 if odd else 3) if character == 0 and mode == 1026 else (3 if y > 0 else 4)
    case = angle(degrees, y)
    no = 174 + 2 * (case == 2) + (side == 4)
    return case, side, side - 2, no


def verify(c, tx):
    census(c, {0x5458D0: (0x4CE40E,)})
    for v, fn in ((62, 0x484EC0), (63, 0x486410), (80, 0x4D9910), (83, 0x4D44F0), (85, 0x4D4460)):
        require(c.u32(CHAR + v * 4) == fn, 'dribble vtable')
    instructions(
        c,
        {
            0x485258: 'cmp dword ptr [ecx + 0x604], 0',
            0x48529A: 'mov edx, dword ptr [eax + 0xfc]',
            0x4852A0: 'call edx',
            0x485475: 'call 0x4ce300',
            0x485507: 'call 0x4ce300',
            0x485B76: 'cmp dword ptr [edx + 0x6f4], 1',
            0x485B85: 'cmp dword ptr [eax + 0x6f4], 2',
            0x485B94: 'fld dword ptr [ecx + 0x720]',
            0x485B9A: 'fadd dword ptr [ebp + 8]',
            0x485BA3: 'fstp dword ptr [edx + 0x720]',
            0x485BBD: 'test ah, 0x41',
            0x485BC0: 'jne 0x485bfb',
            0x485BCA: 'fstp dword ptr [ecx + 0x720]',
            0x485BD6: 'mov dword ptr [edx + 0x6f4], 0',
            0x485BE8: 'fstp dword ptr [eax + 0x89c]',
            0x485BF4: 'mov byte ptr [ecx + 0x898], 0',
            0x485BFB: 'cmp dword ptr [0x11b6a78], 0',
            0x485C0A: 'cmp dword ptr [edx + 0x6f8], 7',
            0x485C28: 'fstp dword ptr [ecx + 0x80c]',
            0x485C42: 'test ah, 0x41',
            0x485C45: 'jne 0x485c65',
            0x485C4F: 'fstp dword ptr [eax + 0x80c]',
            0x485C5B: 'mov dword ptr [ecx + 0x6f8], 0',
            0x485F8B: 'movzx ecx, byte ptr [eax + 0x898]',
            0x485FAB: 'fstp dword ptr [eax + 0x89c]',
            0x485FC5: 'test ah, 0x41',
            0x485FC8: 'jne 0x485fe5',
            0x485FD2: 'fstp dword ptr [edx + 0x89c]',
            0x485FDE: 'mov byte ptr [eax + 0x898], 0',
            0x4868C5: 'call 0x53a560',
            0x4868CA: 'fstp dword ptr [ebp - 0x10]',
            0x4868D8: 'test ah, 5',
            0x4868DB: 'jp 0x4868f2',
            0x4868E3: 'mov dword ptr [ecx + 0x62c], 6',
            0x4868FD: 'test ah, 1',
            0x486900: 'jne 0x486927',
            0x48690D: 'test ah, 0x41',
            0x486910: 'jp 0x486927',
            0x486918: 'mov dword ptr [edx + 0x62c], 8',
            0x486AF0: 'mov dword ptr [edx + 0x62c], 0xc',
            0xA12E26: 'mov eax, dword ptr [edx + 0x2b0]',
            0xA12E33: 'mov ecx, dword ptr [ecx + 0x28]',
            0xA12E36: 'call 0x53a4f0',
            0x53A4FD: 'mov dword ptr [eax + 0x594], ecx',
            0x4CE312: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x4CE322: 'cmp dword ptr [edx + 0x5dc], 9',
            0x4CE332: 'cmp dword ptr [eax + 0x5dc], 0xa',
            0x4CE342: 'mov edx, dword ptr [ecx + 0x5a4]',
            0x4CE363: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x4CE373: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x4CE397: 'call 0x4ba640',
            0x4CE3C9: 'call 0x4b3310',
            0x4CE3E4: 'cmp dword ptr [0x11b6994], 0',
            0x4CE3F0: 'call 0x4a1420',
            0x4CE400: 'movzx ecx, byte ptr [eax + 0x2de]',
            0x4CE409: 'je 0x4ce413',
            0x5458DC: 'cmp dword ptr [eax + 0x5dc], 1',
            0x5458E8: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x5458F4: 'cmp dword ptr [edx + 0x5dc], 4',
            0x545900: 'cmp dword ptr [eax + 0x5dc], 7',
            0x545910: 'cmp dword ptr [ecx + 0x6f4], 1',
            0x54591C: 'cmp dword ptr [edx + 0x6f4], 2',
            0x54592D: 'movzx ecx, byte ptr [eax + 0x898]',
            0x545940: 'cmp dword ptr [edx + 0x5f4], 0xb',
            0x545973: 'call 0x5813c0',
            0x545987: 'cmp dword ptr [eax + 0x568], 1',
            0x545993: 'mov edx, dword ptr [ecx + 0x578]',
            0x545999: 'and edx, 0x200',
            0x5459A6: 'mov dword ptr [ebp - 0xc], 0',
            0x5459B4: 'push 0x13',
            0x5459BE: 'mov eax, dword ptr [edx + 0x154]',
            0x5459C4: 'call eax',
            0x5459CB: 'je 0x545cdd',
            0x5459DD: 'mov eax, dword ptr [edx + 0x14c]',
            0x5459E3: 'call eax',
            0x5459EA: 'je 0x545cdd',
            0x5459F3: 'mov dword ptr [edx + 0x590], 0',
            0x545A03: 'mov dword ptr [eax + 0x63c], ecx',
            0x545A09: 'push 0x13',
            0x545A0E: 'call 0x541b60',
            0x541B97: 'push 0x13',
            0x541BA1: 'mov eax, dword ptr [edx + 0x10]',
            0x541BA4: 'call eax',
            0x541BFD: 'mov byte ptr [eax + 0x974], 0',
            0x545A23: 'mov eax, dword ptr [edx + 0x140]',
            0x545A29: 'call eax',
            0x545A2E: 'mov dword ptr [ecx + 0x69c], 1',
            0x545A3B: 'cmp dword ptr [edx + 0x62c], 8',
            0x545A42: 'jne 0x545cdd',
            0x545A4B: 'cmp dword ptr [eax + 0x594], 4',
            0x545A52: 'jne 0x545b93',
            0x4DB068: 'call 0xb3bac0',
            0x4DB073: 'add edx, 0x448',
            0x4DB07B: 'mov dword ptr [edx], ecx',
            0x4DB080: 'mov dword ptr [edx + 4], ecx',
            0x4DB086: 'mov dword ptr [edx + 8], eax',
            0x4DB08F: 'add ecx, 0x448',
            0x4DB09A: 'mov dword ptr [edx], eax',
            0x4DB09F: 'mov dword ptr [edx + 4], eax',
            0x4DB0A5: 'mov dword ptr [edx + 8], ecx',
            0x545AB2: 'call 0x53b780',
            0x545AB7: 'cmp eax, 3',
            0x545ABC: 'mov dword ptr [ebp - 0xc], 4',
            0x545B20: 'call 0x53b780',
            0x545B25: 'cmp eax, 4',
            0x545B2A: 'mov dword ptr [ebp - 0xc], 3',
            0x545B34: 'cmp dword ptr [edx + 0x568], 0',
            0x545B65: 'cmp dword ptr [ebp - 0x24], 0x402',
            0x545B6E: 'call 0xaeaa00',
            0x545B83: 'mov dword ptr [ebp - 0xc], 3',
            0x545B8C: 'mov dword ptr [ebp - 0xc], 4',
            0x53B7C0: 'call 0x53a510',
            0x53B7D0: 'call 0x4d3ee0',
            0x53B7D5: 'fld dword ptr [ebp - 0x18]',
            0x53B7D8: 'fcomp qword ptr [0x111e340]',
            0x53B7E3: 'jp 0x53b7ee',
            0x53B7E5: 'mov eax, 3',
            0x53B7EE: 'mov eax, 4',
            0x545B9C: 'add ecx, 0x164',
            0x545BBA: 'call 0x53bca0',
            0x545BCB: 'sub eax, 1',
            0x545BD1: 'cmp dword ptr [ebp - 0x4c], 3',
            0x545BDA: 'jmp dword ptr [ecx*4 + 0x545ce4]',
            0x545BE1: 'cmp dword ptr [ebp - 0xc], 4',
            0x545BEA: 'mov dword ptr [edx + 0x634], 2',
            0x545BFA: 'cmp dword ptr [ebp - 0xc], 3',
            0x545C03: 'mov dword ptr [eax + 0x634], 1',
            0x545C1A: 'cmp dword ptr [ebp - 0xc], 4',
            0x545C23: 'mov dword ptr [ecx + 0x634], 2',
            0x545C33: 'cmp dword ptr [ebp - 0xc], 3',
            0x545C3C: 'mov dword ptr [edx + 0x634], 1',
            0x545CA6: 'mov byte ptr [edx + 0x6fd], 1',
            0x545CAD: 'push 0',
            0x545CAF: 'push 0',
            0x545CCE: 'movzx ecx, byte ptr [ebp - 0x19]',
            0x545CD3: 'push 0x19',
            0x545CD8: 'call 0x5217e0',
        },
    )
    instructions(
        c,
        {
            0x521847: 'mov dword ptr [eax + 0x5dc], ecx',
            0x521856: 'mov byte ptr [edx + 0x5e5], al',
            0x521D88: 'mov dword ptr [ecx + 0x590], 0',
            0x521FFE: 'cmp eax, 0xaf',
            0x522012: 'cmp edx, 0xae',
            0x522027: 'cmp ecx, 0xb1',
            0x52203C: 'cmp eax, 0xb0',
            0x5220A2: 'fstp dword ptr [eax + 0x428]',
            0x5220C2: 'call 0xb3bac0',
            0x52214F: 'cmp ecx, 0xaf',
            0x522164: 'cmp eax, 0xae',
            0x522178: 'cmp edx, 0xb1',
            0x52218D: 'cmp ecx, 0xb0',
            0x522193: 'je 0x5221b2',
            0x52219B: 'mov dword ptr [edx + 0x5f4], 0xb',
            0x522238: 'call 0x49f700',
            0x49F96C: 'call 0x544a30',
            0x49FA63: 'cmp eax, 0xae',
            0x49FA77: 'cmp edx, 0xaf',
            0x49FA8B: 'fstp dword ptr [eax + 0x608]',
            0x49FAA0: 'cmp edx, 0xb0',
            0x49FAB5: 'cmp ecx, 0xb1',
            0x49FAC9: 'fstp dword ptr [edx + 0x608]',
            0x49FB35: 'fld dword ptr [eax + 0x608]',
            0x49FB79: 'mov edx, dword ptr [eax + 0x138]',
            0x49FB7F: 'call edx',
            0x49FB81: 'cmp dword ptr [ebp + 8], 1',
            0x49FBB2: 'call 0x5813c0',
            0x49FC43: 'mov eax, dword ptr [edx + 0x9c]',
            0x49FC49: 'call eax',
            0x49FC5B: 'call 0x5493e0',
            0x533614: 'cmp dword ptr [ecx + 0x69c], 1',
            0x533623: 'cmp dword ptr [edx + 0x69c], 2',
            0x53366F: 'cmp dword ptr [0x11b6aac], 0',
            0x533676: 'je 0x53370b',
            0x533682: 'mov dword ptr [eax + 0x834], 1',
            0x533692: 'mov byte ptr [ecx + 0x827], 1',
            0x53369F: 'movzx eax, byte ptr [edx + 0x823]',
            0x5336BD: 'call 0x541e20',
            0x5336CA: 'movzx eax, byte ptr [edx + 0x824]',
            0x5336E9: 'call 0x544960',
            0x5336EE: 'cmp eax, 2',
            0x533706: 'call 0x542020',
            0x544A12: 'mov eax, 2',
            0x544A19: 'xor eax, eax',
        },
    )
    require(
        [
            literal(c, pc)[3]
            for pc in (0x485BB5, 0x485C3A, 0x485FBD, 0x4868D0, 0x4868F5, 0x486905, 0x49FA85, 0x49FAC3)
        ]
        == [1, 2, single(0.3), 2.425, single(2.425), 6.25, single(1.2), single(1.1)],
        'dribble thresholds',
    )
    require(
        [indexed(c, 0x545CE4, i) for i in range(4)] == [0x545BE1, 0x545C1A, 0x545BE1, 0x545BE1], 'dribble cases'
    )
    instructions(c, {pc: f'mov byte ptr [ebp - 0x19], {no:#x}' for no, pc in STORES.items()})
    require(string(c, 0x5335D2) == 'BTFakeEnd', 'event name')
    for fn in (0x544960, 0x544A30):
        values = [int(arg.split(', ')[1], 0) for _, op, arg in c.asm(fn) if op == 'cmp']
        require(values and max(values) < 174, 'excluded bytes')
    for layer, fn in (('Game', 0xA20020), ('GamePlayGround', 0xA20020), ('GamePractice', 0x992870)):
        slot(c, layer, 39, fn)
        require(any(op == 1012 and f == fn for op, f, *_ in tx), 'dribble slot')
    witnesses(
        c,
        {
            165952: '> 1.0',
            165963: '> 2.0',
            166044: '0.3000',
            166240: '53A560',
            166285: '1580) = 12',
            166289: '1580) = 8',
            166294: '1580) = 6',
            816902: 'sub_53A4F0((_DWORD *)v158[10], *((_DWORD *)i + 172));',
            244616: '357',
            198383: '5458D0',
            250387: '445',
            250390: '2200',
            250397: '0x200',
            250401: '19)',
            250404: '332',
            250407: '356',
            250408: '399',
            250409: '541B60',
            250411: '423',
            250412: '395',
            250414: '357',
            203978: '1096',
            203981: '1096',
            250444: '1026',
            250446: 'AEAA00',
            250452: '53BCA0',
            250480: '-79',
            250487: '-80',
            250493: '5217E0',
            233531: '1509',
            233622: '1424',
            233682: '176',
            233695: '49F700',
            176023: '1.2',
            176027: '1.1',
            176049: '5813C0',
            241723: 'BTFakeEnd',
            241732: '2087',
            241736: '541E20',
            241742: '542020',
        },
    )


def clips(sc, idx, motions, selection, record):
    no, kind, title, key, text = sc.txt['skillshop.txt'][58]
    require((no, kind, key) == ('62', '2', '方向鍵 + F') and '妙傳' in text, 'S62 skill')
    for v in ('D', 'W'):
        (s,) = selection[v + '2', 62]
        require(not idx.get('M', s.name) and not idx.get('F', s.name), 'preview only')
        for x in idx.get('all', s.name):
            record(
                'passing-dribble',
                v + '2',
                62,
                'all',
                hx(s.va),
                s.name,
                x.source,
                x.index,
                x.frames,
                compact(x.rate),
                csv(e.name for e in x.events),
                None,
                None,
            )
    rows = []
    for m, store in STORES.items():
        (s,) = motions[25, m]
        multiplier = 1.2 if m < 176 else 1.1
        groups = []
        for tag in ('M', 'F'):
            seq = idx.get(tag, s.name)
            events = []
            for x in seq:
                time = x.event_time('BTFakeEnd')
                events.append(None if time is None else round(time * x.rate))
                record(
                    'passing-dribble',
                    25,
                    m,
                    tag,
                    hx(s.va),
                    s.name,
                    x.source,
                    x.index,
                    x.frames,
                    compact(x.rate),
                    csv(e.name for e in x.events),
                    '' if time is None else f'{time:.9f}',
                    multiplier,
                )
            require(events == ([None, 8] if m < 176 else [None]), 'BTFakeEnd in candidates')
            groups.append(csv(x.index for x in seq))
        rows.append(row(m, hx(store), s.name, *groups, multiplier))
    (prev,) = selection['D2', 62]
    return title, key, prev.name, rows


def report(c, sc, idx, motions, selection, tx, record, check):
    verify(c, tx)
    title, key, preview, rows = clips(sc, idx, motions, selection, record)
    for b, k, flag, dt in product(
        (0, 1, 2), (0, 7, 14), (0, 1), (0.3, neighbor(0.3, 1), 1, neighbor(1, 1), 2, neighbor(2, 1))
    ):
        t = Timers(b, 0, 1, 0, k, 0)
        record('passing-expiry', *t, flag, compact(dt), *map(compact, tick(t, flag, dt)))
    for args in product((0, 1), repeat=6):
        record('passing-priority', *args, hx(priority(*args)))
    for base, delta in product((2.425, 6.25), (-1, 0, 1)):
        d = neighbor(base, delta)
        record(
            'passing-zone',
            base,
            delta,
            f'{d:.10f}',
            zone(d),
            compact(radius(8, d, 1)),
            compact(radius(8, d, 5)),
        )
    for degrees, y, (kind, mode, odd) in product(
        (0, 45, 90, 135, 180), (-1, 1), ((1, 0, 0), (0, 1026, 0), (0, 1026, 1))
    ):
        if degrees in (0, 180) and y == 1:
            continue
        sign = 0 if degrees in (0, 180) else y
        case, side, v, m = drive(degrees, sign, kind, mode, odd)
        record(
            'passing-drive',
            degrees,
            case,
            sign,
            kind,
            mode,
            odd,
            side,
            v,
            25,
            m,
            hx(STORES[m]),
            hx(motions[25, m][0].va),
            motions[25, m][0].name,
        )
    for name, args in (
        ('基準', {}),
        ('狀態', {'state': 9}),
        ('旗', {'bonus': 0}),
        ('短窗', {'marked': 0}),
        ('待播', {'pending': 11}),
        ('非本機', {'local': False}),
        ('遮罩', {'mask': 512}),
        ('按鍵', {'pressed': False}),
        ('無方向', {'direction': False}),
        ('區域', {'area': 12}),
        ('位置', {'position': 5}),
    ):
        used, stop = quick(**args)
        record('passing-quick', name, int(used), stop)
    document(
        'dribble',
        '接完後按 F：三道時限和 S62 快速運球',
        [
            [
                '## 哪個 F，哪一秒',
                '',
                f'`SkillShop.txt` 第 60 行 Kind 2 No 62「{title}」寫「{key}」，說明提到「妙傳」。能核對的是[旗標 S62](passing-skills.md) 與下列寫點，不以文案替 +1780 正式命名。限角色表 `1082624`。',
                '',
                '1. 先看 [N=1](passing-support.md) 的 +1780 與 +2200。`484EC0` 內 `485475 / 485507` 在下面三個計時之前。表中 > 都在回存 float 後才測。',
                *table('條件', '累加', '嚴格大於', '清欄'),
                row('+1780=1 或 2', '+1824', 1, '+1780、+1824、+2200、+2204'),
                row('11B6A78 開且 +1784=7', '+2060', 2, '+1784、+2060'),
                row('+2200 非零', '+2204', 'float(0.3)', '+2200、+2204'),
                '',
                '2. `4CE300` 當下要 B+1272=1、+1444=1、+1500 非 9/10、+1524 非 42/43。先 S28，再 S14 或 S50（[空接提示](passing-signal.md)），再 S38 且 `11B6994` 關；都沒選才由 S62 進 `5458D0`。',
                '3. `5458D0` 限狀態 1、2、4、7，+1780=1 或 2、+2200 非零、+1524≠11、`5813C0` 過；+1384=1 時 +1400 不能有位 0x200。先 v85(19) 再 [v83 的方向](passing-finish.md)，都過才清 +1424、記方向 +1596、`541B60(19)` 消耗、v80 改方向並置 +1692=1。**之後才看區域和位置**。',
            ],
            [
                '## 6.25 恰在兩張表的不同側',
                '',
                '`486410` 末 `4868C5` 用 `53A560` 的平面距離 d 存 float。小於 double 2.425 給 +1580=6；否則落在 float(2.425)…6.25 給 8，更遠給 12。故 float(2.425) 本身約 2.42499995，仍給 6。若距離沒變，恰 6.25 既用前述較大的防守半徑，又給 8。',
                '',
                '本支要 +1580=8，且要 +1428=4 才給區域變數 v8 非零（Game `A12E26…36` 取 R+688 經 `53A4F0` 寫 +1428）。v80 `4D9910` 末用 `B3BAC0` 重寫 +1096 和回傳向量，不能拿接球前的朝向代替。',
                '',
                '以此向量和到 L+356 方向取[同一 Y 定義](passing-short.md)。`53B780` 回 3（Y≤0）時 v8=4、回 4 時 v8=3。+1384=0 且 F=1026 才另按亂數餘數奇數給 4，偶數給 3。`53BCA0` 的 case 2 用 176／177，其他三組用 174／175，前者各對應 v8=3，後者對應 4。`545CCE` 零擴展，C 看到的 −82…−79 在這裡是 **174…177**。',
            ],
            [
                '## 不是照預覽名播',
                '',
                f'`5217E0(25,號,…,0,0)` 寫狀態並再清 +1424，`49F700` 置 +1544、呼 v78；本機測試通過另有 L.v39（1012）。下列序號依 M、F 各自的清單列出。預覽 D 是 `{preview}`，不是下面任何一個名稱。',
                *table('號', '寫點', '選名', 'M 段', 'F 段', '+1544'),
                *rows,
                '',
                '174、175 每份清單各兩個同名 18 幀段。一般包沒有 `BTFakeEnd`，第 7 包的候選才有，約在第 8 幀。若真有該通知，`533614` 等還看 +1692 在 1/2、`11B6AAC` 開才置 +2100、+2087；+2083 非零可走 `541E20`。另一個 `542020` 要 `544960` 回 2，本組四碼都不回 2。若在同一個組中按清單順序合入，另見[查時取首段、播放取末段](passing-playback.md)的條件例。這不是證明哪一段在實機中優先。',
            ],
        ],
        check,
    )
