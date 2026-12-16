"""One local A50180 visit. The per-key +296 and the shared +120/+124 have different lifetimes."""

from itertools import product
from typing import NamedTuple

from block_probe import document
from client import instructions, require, row, table
from court_queue import reset_exceptions
from creation_ui import csv, witnesses

TABLES = {
    'block-node': 'case key H20 H40 slots visited index reply',
    'block-host': 'H120 H124 node296 phase value arm stop reply new120 new124 new296 node4 H100 H101 flag65C0 H116 H232 H188 H184 H128 zero88 zero92 clock pending',
    'block-flags': 'value no sixth flag682C K old65C0 H232 H100 new65C0 clock',
    'block-hold': 'H264 game pending value reply new6081 new184 H100 H101 flag65C0',
    'block-order': 'case n key input before120 before124 before296 reason reply H120 H124 mark7 mark8 H188 H116 H101 H232 flag65C0 clock',
}


class Node(NamedTuple):
    key: int
    credit: int = 0  # N+4
    mark: int = 0  # N+296


class Host(NamedTuple):
    # Finite examples just after a non-exception 1007. No time step between calls.
    nodes: tuple = (Node(2), Node(7), Node(8))
    h120: int = 0
    h124: int = 0
    h128: int = 0
    h100: int = 0
    h101: int = 0
    h116: int = 0
    h232: int = 0
    key: int = 2
    hold: int = 0
    pending: int = 0
    flag: int = 3
    phase: int = 1
    mode: int = 0
    game: int = 40

    def node(self, key):
        return next((n for n in self.nodes if n.key == key), None)


class Reply(NamedTuple):
    arm: str
    reason: str
    value: int | None
    after: Host
    zero: bool = False  # H+88 and +92
    clock: int | None = None


def find(slots, key, count):
    """Indices are one based. slots starts at index 1; None is a gap. Return visits even if absent."""
    seen = 0
    for i, q in enumerate(slots, 1):
        if not key or seen >= count:
            return i - 1, 0
        if q is not None:
            if key == q:
                return i, i
            seen += 1
    return len(slots), 0


def accept(h, key, value, *, code=8, sixth=0, flag=False, k=2):
    require(0 <= value < 256, 'host byte')
    n = h.node(key) if key else None
    if n is None:
        return Reply('無節點', '無回送', None, h)
    out = value
    why = '保留'
    clock = None
    zero = False
    if value in (3, 4, 8):
        arm = '接' if value != 4 else '四'
        if h.h120 or not n.mark:
            why = '120' if h.h120 else '296'
            out = 0
        else:
            h = h._replace(
                h120=1,
                hold=0,
                h232=int(h.h232 or not flag or code != 8),
                h100=int(h.h100 or h.flag == 3),
                flag=1,
                key=key,
            )
            n = n._replace(credit=1, mark=0)
            if value == 4:
                zero = True
            else:
                clock = 24 if k == 2 else 20
    elif value == 5:
        arm = '五'
        h = h._replace(h101=1)
    else:
        arm = '普通'
        if h.h124 or h.h120:
            out = 0
            why = '124' if h.h124 else '120'
            n = n._replace(mark=0)
        elif value:
            h = h._replace(h124=1, hold=0, h128=0, h101=0)
            zero = True
            n = n._replace(mark=1)
            if value == 7:
                arm = '七'
                h = h._replace(h232=1)
            else:
                h = h._replace(
                    h232=int(h.h232 or not sixth and code != 18 and (not flag or code != 8)),
                    h100=int(h.h100 or h.flag == 3),
                    flag=2,
                )
        else:
            why = '原零'
    h = h._replace(nodes=tuple(n if q.key == key else q for q in h.nodes))
    if h.phase == 5:
        h = h._replace(h120=0, h124=0, h128=0, flag=2)
        out = 0
        why = '階段'
    if out:
        h = h._replace(h116=1, pending=0 if not h.mode and h.game <= 0 else h.pending)
    return Reply(arm, why, out, h, zero, clock)


def visits(h, entries):
    for i, (key, value) in enumerate(entries, 1):
        code = {3: 4, 5: 4, 8: 17}.get(value, 8)
        q = accept(h, key, value, code=code)
        yield i, key, value, h, q
        h = q.after


def verify(c):
    require(not {1, 3}.intersection(reset_exceptions(c)), '1007 path')
    instructions(
        c,
        {
            0xA4C182: 'call 0xa50180',
            0xA50098: 'mov dword ptr [ecx + 4], 0',
            0xA500E0: 'mov dword ptr [eax + 0x80], 0',
            0xA500F0: 'mov dword ptr [ecx + 0x7c], 0',
            0xA500FD: 'mov dword ptr [edx + 0x78], 0',
            0xA5010A: 'mov byte ptr [eax + 0xe8], 0',
            0xA50117: 'mov byte ptr [ecx + 0x64], 0',
            0xA50121: 'mov byte ptr [edx + 0x65], 0',
            0xA50135: 'mov dword ptr [0x11b65c0], 3',
            0xA45342: 'mov dword ptr [eax + 0x7c], 0',
            0xA4534C: 'mov dword ptr [ecx + 0x78], 0',
            0xA45619: 'mov dword ptr [eax + 0x128], 0',
            0xA57C19: 'mov dword ptr [eax + 0x128], 0',
            0xA582F8: 'mov dword ptr [edx + 0x128], 0',
            0xA58749: 'mov dword ptr [ecx + 0x7c], 0',
            0xA58753: 'mov dword ptr [edx + 0x78], 0',
            0xA5896D: 'mov dword ptr [eax + 0x128], 0',
            0xA50221: 'lea eax, [ebp - 0x4036]',
            0xA5022B: 'call 0xc6f0e0',
            0xA50249: 'call 0xc6f0e0',
            0xA5024E: 'movzx eax, byte ptr [ebp - 0x4032]',
            0xA5025C: 'add ecx, 8',
            0xA5025F: 'call 0xa5b4a0',
            0xA50279: 'cmp dword ptr [ebp - 0x403c], 0',
            0xA5028E: 'cmp eax, dword ptr [edx + 0x20]',
            0xA50291: 'jb 0xa5029f',
            0xA502A5: 'mov edx, dword ptr [ecx + 0x10]',
            0xA502AE: 'mov ecx, dword ptr [edx + eax*4]',
            0xA502B7: 'cmp dword ptr [ebp - 0x4030], 0',
            0xA502BE: 'jne 0xa502d7',
            0xA502D2: 'jmp 0xa50c22',
            0xA5B4A9: 'cmp dword ptr [ebp + 8], 0',
            0xA5B4B3: 'mov dword ptr [ebp - 4], 1',
            0xA5B4D2: 'cmp edx, dword ptr [ecx + 0x20]',
            0xA5B4D5: 'jae 0xa5b512',
            0xA5B4DD: 'cmp ecx, dword ptr [eax + 0xc]',
            0xA5B4E0: 'jae 0xa5b512',
            0xA5B4E5: 'mov eax, dword ptr [edx + 0x10]',
            0xA5B4EB: 'cmp dword ptr [eax + ecx*4], 0',
            0xA5B4EF: 'je 0xa5b510',
            0xA5B4F4: 'mov eax, dword ptr [edx + 0x14]',
            0xA5B4FD: 'cmp edx, dword ptr [ebp + 8]',
            0xA5B502: 'mov eax, dword ptr [ebp - 4]',
            0xA5B50A: 'add eax, 1',
            0xA5B512: 'xor eax, eax',
        },
    )
    instructions(
        c,
        {
            0xA502DE: 'cmp edx, 3',
            0xA502EA: 'cmp eax, 8',
            0xA502F9: 'cmp dword ptr [ecx + 0x78], 0',
            0xA50305: 'cmp dword ptr [edx + 0x128], 0',
            0xA5030E: 'mov byte ptr [ebp - 0x4036], 0',
            0xA5032F: 'mov dword ptr [ecx + 0xb8], 0',
            0xA50339: 'cmp dword ptr [0x11b682c], 0',
            0xA50349: 'cmp edx, 8',
            0xA50354: 'mov byte ptr [eax + 0xe8], 1',
            0xA50363: 'mov byte ptr [ecx + 0xe8], 1',
            0xA5036A: 'cmp dword ptr [0x11b65c0], 3',
            0xA50379: 'mov byte ptr [edx + 0x64], 1',
            0xA5037D: 'mov dword ptr [0x11b65c0], 1',
            0xA5038D: 'mov dword ptr [eax + 0x78], 1',
            0xA5039A: 'mov dword ptr [ecx + 4], 1',
            0xA503AE: 'mov dword ptr [eax + 0xbc], edx',
            0xA503BA: 'mov dword ptr [ecx + 0x128], 0',
            0xA503E9: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA503F5: 'cmp dword ptr [ebp - 0x4088], 2',
            0xA503FE: 'mov dword ptr [0x1188620], 0x18',
            0xA5040A: 'mov dword ptr [0x1188620], 0x14',
            0xA50420: 'cmp edx, 4',
            0xA5042F: 'cmp dword ptr [eax + 0x78], 0',
            0xA5043B: 'cmp dword ptr [ecx + 0x128], 0',
            0xA50444: 'mov byte ptr [ebp - 0x4036], 0',
            0xA50465: 'mov dword ptr [eax + 0xb8], 0',
            0xA5046F: 'cmp dword ptr [0x11b682c], 0',
            0xA5047F: 'cmp ecx, 8',
            0xA5048A: 'mov byte ptr [edx + 0xe8], 1',
            0xA50499: 'mov byte ptr [eax + 0xe8], 1',
            0xA504A0: 'cmp dword ptr [0x11b65c0], 3',
            0xA504AF: 'mov byte ptr [ecx + 0x64], 1',
            0xA504B3: 'mov dword ptr [0x11b65c0], 1',
            0xA504C3: 'mov dword ptr [edx + 0x78], 1',
            0xA504D0: 'mov dword ptr [eax + 4], 1',
            0xA504E4: 'mov dword ptr [edx + 0xbc], ecx',
            0xA504F0: 'mov dword ptr [eax + 0x128], 0',
            0xA50502: 'fstp dword ptr [ecx + 0x5c]',
            0xA5050D: 'fstp dword ptr [edx + 0x58]',
            0xA5051C: 'cmp eax, 5',
            0xA50521: 'mov byte ptr [ebp - 0x4036], 5',
            0xA5052E: 'mov byte ptr [ecx + 0x65], 1',
            0xA5053D: 'cmp dword ptr [edx + 0x7c], 0',
            0xA50549: 'cmp dword ptr [eax + 0x78], 0',
            0xA5054F: 'mov byte ptr [ebp - 0x4036], 0',
            0xA5055C: 'mov dword ptr [ecx + 0x128], 0',
            0xA50572: 'cmp edx, 7',
            0xA5057D: 'mov dword ptr [eax + 0xb8], 0',
            0xA5058D: 'mov byte ptr [ecx + 0xe8], 1',
            0xA5059A: 'mov dword ptr [edx + 0x80], 0',
            0xA505AA: 'mov dword ptr [eax + 0x7c], 1',
            0xA505B9: 'fstp dword ptr [ecx + 0x5c]',
            0xA505C4: 'fstp dword ptr [edx + 0x58]',
            0xA505CD: 'mov dword ptr [eax + 0x128], 1',
            0xA505DD: 'mov byte ptr [ecx + 0x65], 0',
            0xA505EF: 'je 0xa506ce',
            0xA505FB: 'mov dword ptr [eax + 0xb8], 0',
            0xA50605: 'cmp dword ptr [0x11b682c], 0',
            0xA50615: 'cmp ecx, 8',
            0xA50621: 'cmp edx, 0x12',
            0xA50626: 'movzx eax, byte ptr [ebp - 0x4035]',
            0xA5062F: 'jne 0xa5063e',
            0xA50637: 'mov byte ptr [ecx + 0xe8], 1',
            0xA50647: 'cmp edx, 0x12',
            0xA50653: 'test eax, eax',
            0xA5065D: 'mov byte ptr [ecx + 0xe8], 1',
            0xA50664: 'cmp dword ptr [0x11b65c0], 3',
            0xA50673: 'mov byte ptr [edx + 0x64], 1',
            0xA50677: 'mov dword ptr [0x11b65c0], 2',
            0xA50687: 'mov dword ptr [eax + 0x80], 0',
            0xA50697: 'mov dword ptr [ecx + 0x7c], 1',
            0xA506A6: 'fstp dword ptr [edx + 0x5c]',
            0xA506B1: 'fstp dword ptr [eax + 0x58]',
            0xA506BA: 'mov dword ptr [ecx + 0x128], 1',
            0xA506CA: 'mov byte ptr [edx + 0x65], 0',
            0xA506CE: 'cmp dword ptr [0x11b6084], 5',
            0xA506DD: 'mov dword ptr [eax + 0x78], 0',
            0xA506EA: 'mov dword ptr [ecx + 0x7c], 0',
            0xA506F1: 'mov byte ptr [ebp - 0x4036], 0',
            0xA506F8: 'mov dword ptr [0x11b65c0], 2',
            0xA50708: 'mov dword ptr [edx + 0x80], 0',
            0xA5071B: 'je 0xa5074c',
            0xA50723: 'mov byte ptr [ecx + 0x74], 1',
            0xA5072D: 'cmp dword ptr [edx + 0x108], 0',
            0xA5073C: 'cmp dword ptr [eax + 0xc0], 0',
            0xA50743: 'jg 0xa5074c',
            0xA50745: 'mov byte ptr [0x11b6081], 0',
            0xA5074C: 'cmp dword ptr [0x11b6a68], 0',
            0xA50C0B: 'call 0xa57890',
        },
    )
    witnesses(
        c,
        {
            842613: 'v5 = sub_A5B4A0((_DWORD *)(this + 8), v21);',
            842625: '*(_DWORD *)(this + 124) = 0;',
            842626: '*(_DWORD *)(this + 120) = 0;',
            842687: 'v20 = sub_A5B4A0((_DWORD *)(this + 8), v25);',
            842689: 'v27 = *(_DWORD *)(*(_DWORD *)(this + 24) + 4 * v20);',
            842698: 'if ( *(_DWORD *)(this + 120) == 0 && *(_DWORD *)(v27 + 296) != 0 )',
            842710: '*(_BYTE *)(this + 232) = 1;',
            842716: '*(_DWORD *)(v27 + 4) = 1;',
            842718: '*(_DWORD *)(v27 + 296) = 0;',
            842721: 'dword_1188620 = 24;',
            842732: 'if ( *(_DWORD *)(this + 120) == 0 && *(_DWORD *)(v27 + 296) != 0 )',
            842753: '*(float *)(this + 92) = 0.0;',
            842764: '*(_BYTE *)(this + 101) = 1;',
            842767: 'if ( *(_DWORD *)(this + 124) != 0 || *(_DWORD *)(this + 120) != 0 )',
            842770: '*(_DWORD *)(v27 + 296) = 0;',
            842777: '*(_DWORD *)(this + 124) = 1;',
            842780: '*(_DWORD *)(v27 + 296) = 1;',
            842788: 'if ( v26 != 8 && v26 != 18 && v22 == 0 )',
            842797: 'dword_11B65C0 = 2;',
            842802: '*(_DWORD *)(v27 + 296) = 1;',
            842809: '*(_DWORD *)(this + 120) = 0;',
            842811: 'v21 = 0;',
            842817: '*(_BYTE *)(this + 116) = 1;',
            842819: 'byte_11B6081 = 0;',
            842893: 'sub_A57890((_DWORD **)this, v28, 1);',
            847145: 'if ( a2 == 0 )',
            847149: 'while ( v4 < *(this + 8) && v3 < *(this + 3) )',
            847153: 'if ( *(_DWORD *)(*(this + 5) + 4 * v4) == a2 )',
        },
    )


def report(c, record, check):
    verify(c)
    for label, slots, count in [
        ('有洞', (None, 2, None, 7, 8), 3),
        ('名額一', (None, 2, 7), 1),
        ('重鍵', (8, 7, None, 7), 3),
        ('全空', (None, None), 0),
    ]:
        for key in (0, 2, 7, 8, 9):
            v, i = find(slots, key, count)
            record(
                'block-node',
                label,
                key,
                count,
                len(slots) + 1,
                csv(q if q is not None else '-' for q in slots),
                v,
                i,
                1 if i else None,
            )
    for a, b, m, phase, val in product(range(2), range(2), range(2), (1, 5), range(9)):
        h = Host(nodes=(Node(7, 0, m),), h120=a, h124=b, h128=1, phase=phase, pending=1, hold=1)
        r = accept(h, 7, val)
        s = r.after
        n = s.node(7)
        record(
            'block-host',
            a,
            b,
            m,
            phase,
            val,
            r.arm,
            r.reason,
            r.value,
            s.h120,
            s.h124,
            n.mark,
            n.credit,
            s.h100,
            s.h101,
            s.flag,
            s.h116,
            s.h232,
            s.key,
            s.hold,
            s.h128,
            int(r.zero),
            int(r.zero),
            r.clock,
            s.pending,
        )
    for val, no, six, flag, k, state in product(
        (1, 2, 3, 4, 5, 7, 8), (4, 8, 9, 18), range(2), range(2), (1, 2), (2, 3)
    ):
        h = Host(nodes=(Node(7, 0, 1),), flag=state)
        r = accept(h, 7, val, code=no, sixth=six, flag=flag, k=k)
        s = r.after
        record('block-flags', val, no, six, flag, k, state, s.h232, s.h100, s.flag, r.clock)
    for mode, g, pending, val in product(range(2), (-1, 0, 1), range(2), (0, 1, 3, 5, 7)):
        h = Host(nodes=(Node(7, 0, 1),), hold=1, pending=pending, mode=mode, game=g)
        r = accept(h, 7, val)
        s = r.after
        record('block-hold', mode, g, pending, val, r.value, s.pending, s.hold, s.h100, s.h101, s.flag)
    rows = table('同一 Host 依序讀入', '鍵:值', '回值', '7/8 節點 +296', 'H120/124', 'H188', '65C0', '寫鐘')
    for label, entries in [
        ('先封', [(7, 1), (7, 3)]),
        ('反序', [(7, 3), (7, 1)]),
        ('插零', [(7, 1), (7, 0), (7, 3)]),
        ('換人', [(7, 1), (8, 3), (7, 3)]),
        ('同攻', [(7, 1), (8, 1), (7, 3)]),
        ('換人先', [(8, 1), (7, 1), (7, 3)]),
        ('五', [(7, 1), (7, 5), (7, 3)]),
        ('七', [(7, 7), (7, 8)]),
        ('階段五', [(7, 1), (7, 3)]),
        ('不回', [(9, 1), (7, 3)]),
    ]:
        calls = []
        answers = []
        for i, key, value, h, r in visits(Host(phase=5 if label == '階段五' else 1), entries):
            s = r.after
            n = h.node(key)
            marks = s.node(7).mark, s.node(8).mark
            record(
                'block-order',
                label,
                i,
                key,
                value,
                h.h120,
                h.h124,
                n.mark if n else None,
                r.reason,
                r.value,
                s.h120,
                s.h124,
                *marks,
                s.key,
                s.h116,
                s.h101,
                s.h232,
                s.flag,
                r.clock,
            )
            calls.append(f'{key}:{value}')
            answers.append('無' if r.value is None else r.value)
        rows.append(
            row(
                label,
                csv(calls),
                csv(answers),
                csv(marks),
                csv((s.h120, s.h124)),
                s.key,
                s.flag,
                r.clock or '—',
            )
        )
    document(
        'host',
        '1 之後要用同一個首鍵，3 卻不能再走一次 1 的門',
        [
            [
                '`A4C182 → A50180`。假設本機 Host 先走 `1007(2,11:1)`，和 `11:3` 一樣不在[42 個例外](court-queue.md)內。H+120/124/128、+100/101/232 清零、65C0=3，清的是 2 的節點 +4。**不在這裡清全員 +296**，下例另給 2/7/8 節點兩欄均 0、H+188=2、K=2、階段 1、682C 關，依次處理且中間沒其他改寫。',
                *rows,
            ],
            [
                '## 不是看次鍵，也不看球位',
                '',
                '`A50249` 讀到第七個 byte 就用**第一個**在 H+8 查。`A5B4A0` 鍵 0 回 0。索引從 1 到 <H+40，且已訪非空槽數 <H+20，H+24 指向節點陣列、H+28 指向平行鍵陣列；`A5B502` 回首個命中。未命中 `A502D2`，不讀後面八個數，也不呼 `A57890`。**無回送不是回 0**。',
                '',
                '* 普通（含 0、1、2、6、7）先看 H+124/120。有一個非零：改回 0，清這一人的 N+296，**即使原本就是 0**。兩欄皆零、值 0，反而不清。通過的非零置 H+124、N+296，清 H+184/128/92/88/101，不寫 H+188、N+4。7 另置 H+232；其餘寫 65C0=2，條件式置 +232。',
                '* 3/8 和 4 **不查 +124**，只要 +120=0 且同一 N+296 非零，否則改回 0。過則置 H+120、N+4，清 N+296 和 H+184，+188 寫首鍵，65C0=1。只有 3/8 依 K 寫 1188620（24/20），4 改清 +92/88。普通非 7 與這三值寫 65C0 前若為 3 先置 +100。',
                '* 5 只置 H+101，沒用上述兩個門。`block-flags` 比號、**第六**欄和 682C；+232 沒寫就保留舊值。`block-host` 以號 8、六欄零、682C 關、H+128/184/6081 初值 1 比九個第五值，含非本例生成的值。',
            ],
            [
                '## 先改節點，後讀階段',
                '',
                '`A506CE` 若 6084=5 才清 H+120/124/128，覆回值 0、65C0=2，**不撤回節點、H+188 或寫鐘**。例中第二筆 3 也先過再歸零。最後非零才置 H+116（不是檢查它），H+264=0 且 H+192≤0 才順帶清 6081。+116 的[獨立計時](board-host.md)不會順便清 +124。',
                '',
                '`block-node`、`block-order` 可查逐筆；`block-hold` 只列指定的比賽秒與暫留位。這是本機分支，不是外部伺服器的判定或抵達次序。',
            ],
        ],
        check,
    )
