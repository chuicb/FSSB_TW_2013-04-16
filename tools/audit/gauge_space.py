"""Three dispatch sites reach Space. Even the eligible v59 path does not spend a unit here."""

from itertools import product
from typing import NamedTuple

from assist_probe import display
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_meter import Meter
from gauge_probe import document
from jumper_route import follow
from opening_probe import census, slot
from passing_probe import CHAR, hx, slots
from step_dispatch import gates, route, space

TABLES = {
    'gauge-input': 'phase replay2 G324 P836 C1524 v65 downSite target v66 upHandler ask consume',
    'gauge-space': 'K local enabled B1272 C1500 stock tier stop reason ask consumed release clearC calls',
    'gauge-presses': 'case step event before stock active ask apply after left tier report',
}


class Press(NamedTuple):
    k: int = 1
    own: bool = True
    enabled: bool = True
    ball: int = 1
    group: int = 1
    stock: int = 1
    tier: int = 0

    @property
    def refusal(self):
        # Return first failed comparison, not an unordered explanation.
        for blocked, pc, gate in (
            (self.k != 1, 0x4CCBB5, '版型'),
            (not self.own, 0x4CCBE4, '非本人'),
            (not self.enabled, 0x4CCBFF, '未開'),
            (self.ball == 3, 0x4CCC16, '球3'),
            (self.group == 11, 0x4CCC26, '組11'),
            (self.group == 12, 0x4CCC36, '組12'),
            (not self.stock, 0x4CCC58, '無格'),
            (self.tier >= 3, 0x4CCC77, '三級'),
        ):
            if blocked:
                return pc, gate
        return None, '通過'

    @property
    def request(self):
        return self.tier + 1 if self.refusal[0] is None else None

    def consumption(self, kind):
        return space(self.k, self.own, kind)


def ask(m, *, ball=1, group=1):
    """Given a dispatched 43 in the normal K=1 slice. The meter is immutable here."""
    return Press(ball=ball, group=group, stock=m.stock, tier=m.tier).request


def audit(c, key):
    stop, why = key.refusal
    path = list(follow(c.asm(0x4CCB80), 0x4CCB80, 0x4CCCC9, {stop} if stop else set()))
    calls = tuple(p for p, op, *_ in path if op == 'call')
    require((0x4CCCBD in calls) == (key.request is not None), 'v59')
    require((0x4CCCC4 in calls) == key.consumption(1)[0], '43 cleared')
    require((0x4CCC0E in calls) == bool(key.enabled and key.own and key.k == 1), 'ball question')
    return hx(stop), why, csv(map(hx, calls))


def verify(c):
    census(c, {0x4CCB80: (0x4D700D, 0x4D70BE, 0x4D739C)})
    slots(c, CHAR, {65: 0x4D6F50})
    slot(c, 'Game', 15, 0xA19E20)
    slot(c, 'Game', 59, 0xA38DF0)
    instructions(
        c,
        {
            0xB2C2B5: 'call 0xb2cb60',
            0xB2C2CE: 'and edx, 0x80',
            0xB2C2D7: 'mov byte ptr [eax + 0x4b], dl',
            0xA19E8E: 'mov dl, byte ptr [ecx + 0x144]',
            0xA1A112: 'push 0x2b',
            0xA1A122: 'mov eax, dword ptr [edx + 0x104]',
            0xA1A128: 'call eax',
            0x4D6F70: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4D6F89: 'cmp dword ptr [ecx + 0x80], 4',
            0x4D70D1: 'cmp dword ptr [eax + 0x80], 1',
            0x4D711D: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x4D7129: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x4CCBA8: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4CCBB1: 'cmp dword ptr [ebp - 0xc], 1',
            0x4CCBB5: 'jne 0x4cccc9',
            0x4CCBDA: 'call 0x5813c0',
            0x4CCBE4: 'je 0x4cccc9',
            0x4CCBEA: 'call 0x549ca0',
            0x4CCBF5: 'mov eax, dword ptr [edx + 4]',
            0x4CCBFF: 'je 0x4cccbf',
            0x4CCC08: 'mov ecx, dword ptr [ecx + 0x5d0]',
            0x4CCC0E: 'call 0x4812b0',
            0x4812BA: 'mov eax, dword ptr [eax + 0x4f8]',
            0x4CCC13: 'cmp eax, 3',
            0x4CCC16: 'je 0x4cccbf',
            0x4CCC1F: 'cmp dword ptr [edx + 0x5dc], 0xb',
            0x4CCC26: 'je 0x4cccbf',
            0x4CCC2F: 'cmp dword ptr [eax + 0x5dc], 0xc',
            0x4CCC36: 'je 0x4cccbf',
            0x4CCC43: 'call 0x549ca0',
            0x4CCC4E: 'mov edx, dword ptr [ecx + 0x34]',
            0x4CCC54: 'cmp dword ptr [ebp - 4], 0',
            0x4CCC58: 'je 0x4cccbf',
            0x4CCC65: 'mov ecx, dword ptr [eax + 0x54]',
            0x4CCC6E: 'mov eax, dword ptr [edx + 0x3c]',
            0x4CCC71: 'xor eax, dword ptr [ebp - 0x34]',
            0x4CCC74: 'cmp eax, 3',
            0x4CCC77: 'jge 0x4cccbf',
            0x4CCC8D: 'mov ecx, dword ptr [eax + 0x3c]',
            0x4CCC90: 'xor ecx, dword ptr [ebp - 0x44]',
            0x4CCC93: 'add ecx, 1',
            0x4CCC96: 'push ecx',
            0x4CCC9A: 'mov eax, dword ptr [edx + 0x4e8]',
            0x4CCCA0: 'mov ecx, dword ptr [eax]',
            0x4CCCA2: 'push ecx',
            0x4CCCA6: 'mov eax, dword ptr [edx + 0x5cc]',
            0x4CCCB7: 'mov eax, dword ptr [edx + 0xec]',
            0x4CCCBD: 'call eax',
            0x4CCCBF: 'push 0x2b',
            0x4CCCC4: 'call 0x541b60',
            0x541B6C: 'cmp dword ptr [eax + 0x568], 1',
            0x541B73: 'jne 0x541be9',
            0x541BE2: 'mov edx, dword ptr [eax + 0x10]',
            0x541BE5: 'call edx',
            0x541BE9: 'cmp dword ptr [ebp + 8], 0x3c',
            0x541BFD: 'mov byte ptr [eax + 0x974], 0',
        },
    )
    witnesses(
        c,
        {
            197671: '+ 4760) == 1',
            197678: 'sub_4812B0',
            197681: '+ 52) != 0',
            197690: '+ 60)) + 1',
            197693: '0x2Bu',
            248194: '2420) = 0',
        },
    )


def examples(record):
    # A supplied 1045 application is a distinct event from reading 43. Assume a v3 tail after every row.
    rows = table('例', '步', '事件', '原格', '原作用', '問', '套', '新格', '新作用', '問 1046')
    for name, ops in (
        ('分步', '按 套 按 套 按 套 按 清'),
        ('未套再按', '按 按 套 套 按 套 按'),
        ('先清', '按 套 清 按 套'),
    ):
        m = Meter(300)
        pending = []
        for step, op in enumerate(ops.split(), 1):
            before = m
            req = applied = None
            if op == '按':
                req = ask(m)
                if req is not None:
                    pending.append(req)
            else:
                applied = pending.pop(0) if op == '套' else 0
                m = m.apply(applied)
            m, signal = m.flush()
            record(
                'gauge-presses',
                name,
                step,
                op,
                int(before.total),
                before.stock,
                before.tier,
                req,
                applied,
                int(m.total),
                m.stock,
                m.tier,
                signal,
            )
            rows.append(
                row(
                    name,
                    step,
                    op,
                    before.stock,
                    before.tier,
                    display(req),
                    display(applied),
                    m.stock,
                    m.tier,
                    display(signal),
                )
            )
    return rows


def report(c, record, check):
    verify(c)
    for phase, replay, ui, blocked, pending in product(range(1, 16), range(2), range(2), range(2), (0, 42, 43)):
        down, _, handler, v66, up = gates(phase, 43, replay, True, ui, blocked, pending)
        reached = handler == 0x4CCB80
        site = route(phase, 43, True, pending) if reached else None
        record(
            'gauge-input',
            phase,
            replay,
            ui,
            blocked,
            pending,
            down,
            hx(site),
            hx(handler),
            v66,
            hx(up),
            Press().request if reached else None,
            int(reached),
        )
    rows = table('K', '本人', '開', '球', '組', '格', '作用', '先停', '問 v59', '清 43')
    for args in product((1, 2), range(2), range(2), (1, 2, 3, 4), (1, 11, 12, 33), range(4), range(4)):
        key = Press(*args)
        pc, why, calls = audit(c, key)
        consumed, release, clear = key.consumption(1)
        record('gauge-space', *args, pc, why, key.request, int(consumed), int(release), int(clear), calls)
        if key in (
            Press(),
            Press(2),
            Press(own=False),
            Press(enabled=False),
            Press(ball=2),
            Press(ball=3),
            Press(ball=4),
            Press(group=11),
            Press(group=12),
            Press(group=33),
            Press(stock=0),
            Press(stock=3),
            Press(tier=1),
            Press(tier=2),
            Press(tier=3),
        ):
            rows.append(row(*args, why, display(key.request), int(consumed)))
    document(
        'space',
        '按下 43：清按鍵、提出作用、實際扣格是三件事',
        [
            [
                '## 何時到 4CCB80',
                '',
                '按[預設鍵](step-keys.md) Space bar：原值 57，動作 43，U+75。給名單有 P，先過[分派](step-dispatch.md)。Game `A1A128` 交 C.v65。G+324 和 P+836 都是入口前後不同的門，不能只看是否到了 v65。',
                '',
                '`gauge-input` 另給 v65 內條件都穩定。L+128=4 在 `4D700D`；5/7/11/12/15 在 `4D70BE`；1 且 C+1524 不是 42/43 在 `4D739C`。有到就給下節通過例。**待辦 43、按鍵 43 不同欄**。表裡 upHandler 是另給一筆放開的去向，不表示一定會有。',
            ],
            [
                '## 已到入口，逐列核呼點',
                *rows,
                '',
                'K=1、`5813C0` 真才看內圈。A4 非零，`4812B0` 取 B1272 只排除 3；看**當前** C1500 非 11/12。還要 A52 非零及 `A84 XOR A60` 有號小於 3。`4CCCBD` 交 L.v59(P首鍵,作用+1)，不是把格數當作用。A84 以[重置](gauge-start.md)後的 0 計。',
                '',
                '只要前兩關過，內圈失敗仍到 `4CCCC4 → 541B60(43)`。表給 C1384=1，清 U+75 並另排放開，非 1 則清角色 +2463。K=2 不走這裡的清鍵，另見[每步問加速](step-dash.md)。不從按住的秒數推得幾筆 43。',
            ],
            [
                '## 有三格，一按也只問一級',
                *examples(record),
                '',
                '每列一個獨立時點，取通過例的其他條件。按＝一筆分派；套＝假設依前次提出順序讀回本機 [1045](gauge-relay.md)；清＝另給確認 0。每步末都到 Game 的報格門。**不是**實測或預測送達順序。',
                '',
                '兩筆按都在第一次套用前，讀到的作用都是 0。若分別套用，就各扣一格，但仍是作用 1。反之先套再按，第二次會問 2。`gauge-presses` 空格為沒有呼叫，明寫 **0** 才有清作用或報零格。',
            ],
        ],
        check,
    )
