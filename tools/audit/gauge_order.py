"""Game v3 order and the two different v62s. Branch checks stop at calls, not a transport simulation."""

from itertools import product
from typing import NamedTuple

from assist_probe import display
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_clock import goal, tick
from gauge_meter import Meter
from gauge_probe import document
from gauge_relay import Roster, View
from jumper_route import follow
from opening_probe import slot
from passing_probe import CHAR, hx, indexed, slots
from steal_probe import number

TABLES = {
    'gauge-send': 'mode2 flag687C I6744 F flag69B0 gate site calls',
    'gauge-order': 'flag69A8 mode2 L135 possibleReplay drain queue processInput elapsed char ball tail',
    'gauge-batch': 'before value order firstTier first68 firstTime goalTier ask after tier elapsed phase report',
}


def send(mode2, g, flag, f, h):
    if mode2 or (g and flag):
        return None
    return 0xA1A999 if f & 0x2F or h == 1 else 0xA1A9C6


def send_path(c, mode2, g, flag, f, h):
    take = set()
    if not mode2:
        take.add(0xA1A8E6)
        if not g:
            take.add(0xA1A8F4)
        elif not flag:
            take.add(0xA1A924)
        if not (g and flag):
            if f & 0x2F:
                take.add(0xA1A95C)
            elif h != 1:
                take.add(0xA1A965)
    path = follow(c.asm(0xA1A8D0), 0xA1A8DE, 0xA1A9CB, take)
    calls = [p for p, op, *_ in path if op == 'call']
    got = send(mode2, g, flag, f, h)
    require(set(calls) & {0xA1A999, 0xA1A9C6} == {got} - {None}, 'only one downstream call')
    return got, csv(map(hx, calls))


class Batch(NamedTuple):
    first: View
    at_goal: int
    ask: bool
    after: View
    report: int | None


def batch(state, value, goal_first):
    """Only the two given v63 calls. Same local key 2. The 6603 caller already supplied the points."""

    def apply(x):
        return x.apply(1045, 2, value, local=True)

    x = state if goal_first else apply(state)
    tier = x.meter.tier
    seconds, clear = goal(x.elapsed, tier, True)
    later = x._replace(elapsed=seconds)
    first = later if goal_first else x
    y = apply(later) if goal_first else later
    clock = tick(y.elapsed, y.meter.tier, 0.125, phase=5)
    meter, report = y.meter.flush()
    return Batch(first, tier, clear, View(meter, clock.after, y.roster), report)


def verify(c):
    for i, fn in (
        (3, 0xA15760),
        (14, 0xA179A0),
        (15, 0xA19E20),
        (16, 0xA1A3C0),
        (62, 0xA28000),
        (63, 0xA25300),
        (96, 0xA35800),
    ):
        slot(c, 'Game', i, fn)
    slots(c, CHAR, {62: 0x484EC0})
    instructions(
        c,
        {
            0xA38E6B: 'call 0xa1a8d0',
            0xA38F4B: 'call 0xa1a8d0',
            0xA3774D: 'call 0xa1a8d0',
            0xA1C115: 'call 0xa1a8d0',
            0xA1A8DE: 'call 0xa01000',
            0xA1A8E3: 'cmp eax, 2',
            0xA1A8E6: 'jne 0xa1a8ed',
            0xA1A8E8: 'jmp 0xa1a9cb',
            0xA1A8ED: 'cmp dword ptr [0x11b687c], 0',
            0xA1A8F4: 'je 0xa1a92b',
            0xA1A915: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA1A924: 'je 0xa1a92b',
            0xA1A926: 'jmp 0xa1a9cb',
            0xA1A94A: 'add ecx, 0x1278',
            0xA1A956: 'mov eax, dword ptr [edx + 0xc]',
            0xA1A959: 'and eax, 0x2f',
            0xA1A95C: 'jne 0xa1a967',
            0xA1A95E: 'cmp dword ptr [0x11b69b0], 1',
            0xA1A965: 'jne 0xa1a9a3',
            0xA1A999: 'call 0xa4bda0',
            0xA1A9C6: 'call 0xaeefe0',
            0xA4BE24: 'call 0xa4be60',
            0xA4C4E6: 'call 0xa547d0',
            0xA4C508: 'call 0xa54900',
            0xA1649F: 'cmp dword ptr [eax + 0x80], 1',
            0xA165AE: 'mov dword ptr [edx + 0x4c], eax',
            0xA16695: 'cmp dword ptr [0x11b69a8], 0',
            0xA1669C: 'je 0xa16842',
            0xA166A7: 'call 0xa01000',
            0xA166AC: 'cmp eax, 2',
            0xA166AF: 'jne 0xa1682a',
            0xA166BB: 'movzx edx, byte ptr [ecx + 0x87]',
            0xA166C2: 'cmp edx, 1',
            0xA166C5: 'jne 0xa166d9',
            0xA166CD: 'mov byte ptr [eax + 0x87], 0',
            0xA166D4: 'jmp 0xa1682a',
            0xA16718: 'call 0xa01d10',
            0xA16722: 'je 0xa16753',
            0xA16741: 'mov eax, dword ptr [edx + 0xfc]',
            0xA16747: 'call eax',
            0xA16751: 'jmp 0xa166f4',
            0xA16838: 'mov eax, dword ptr [edx + 0xf8]',
            0xA1683E: 'call eax',
            0xA16840: 'jmp 0xa16858',
            0xA16850: 'mov eax, dword ptr [edx + 0xf8]',
            0xA16856: 'call eax',
            0xA16866: 'mov eax, dword ptr [edx + 0x38]',
            0xA16869: 'call eax',
            0xA28065: 'call 0xaeace0',
            0xA2806F: 'je 0xa28202',
            0xA28075: 'cmp dword ptr [ebp - 0x5050], 6',
            0xA2807C: 'jne 0xa280f2',
            0xA280AD: 'call 0xc6eff0',
            0xA280D6: 'mov eax, dword ptr [edx + 0xfc]',
            0xA280DC: 'call eax',
            0xA281FD: 'jmp 0xa28047',
            0xA254D4: 'sub ecx, 0x3e9',
            0xA254E0: 'cmp dword ptr [ebp - 0x64b4], 0xf1',
            0xA254EA: 'ja 0xa27b5d',
            0xA254F6: 'movzx eax, byte ptr [edx + 0xa27c38]',
            0xA254FD: 'jmp dword ptr [eax*4 + 0xa27b78]',
            0xA25573: 'sub ecx, 0x1965',
            0xA2557F: 'cmp dword ptr [ebp - 0x64b4], 0xcf',
            0xA25589: 'ja 0xa27b5d',
            0xA25595: 'movzx eax, byte ptr [edx + 0xa27da4]',
            0xA2559C: 'jmp dword ptr [eax*4 + 0xa27d2c]',
            0xA256D0: 'mov eax, dword ptr [ebp + 0xc]',
            0xA256E2: 'mov eax, dword ptr [edx + 0x180]',
            0xA256E8: 'call eax',
            0xA2787C: 'call 0xa1de50',
            0xA27B47: 'call 0xa38f80',
            0xA168A5: 'cmp dword ptr [0x11b69a8], 0',
            0xA168AC: 'je 0xa168c1',
            0xA168B3: 'call 0xa01000',
            0xA168B8: 'cmp eax, 2',
            0xA168BB: 'jne 0xa168c1',
            0xA168BD: 'mov byte ptr [ebp - 0x15], 1',
            0xA168CD: 'mov edx, dword ptr [eax + 0x24]',
            0xA168D0: 'call edx',
            0xA168D7: 'je 0xa1691f',
            0xA168DF: 'jne 0xa1691d',
            0xA168F9: 'mov eax, dword ptr [edx + 0x3c]',
            0xA168FC: 'call eax',
            0xA16918: 'mov edx, dword ptr [eax + 0x40]',
            0xA1691B: 'call edx',
            0xA16960: 'call 0x549ca0',
            0xA169DD: 'fstp dword ptr [eax + 0x3f0]',
            0xA16A30: 'call 0x57b3c0',
            0xA16A5D: 'mov ecx, dword ptr [eax + 0x28]',
            0xA16A6A: 'mov eax, dword ptr [edx + 0xf8]',
            0xA16A70: 'call eax',
            0xA16EE7: 'mov eax, dword ptr [edx + 0x5c]',
            0xA16EEA: 'call eax',
            0xA1705D: 'call 0x4392f0',
            0xA170CE: 'call edx',
        },
    )
    witnesses(
        c,
        {
            818399: '549CA0',
            818444: '252',
            818460: '248',
            818464: '248',
            818466: '56',
            818471: '== 2',
            818498: '1008',
            818511: '248',
            818576: '92',
            818595: '4392F0',
            818603: '52',
            820200: '0x2F',
            825857: '== 6',
            825863: '[63]',
            825122: '102',
            825123: '384',
            825643: 'A1DE50',
            825726: 'A38F80',
        },
    )
    require(
        [indexed(c, 0xA27B78, n - 1001, 0xA27C38) for n in (1007, 1045, 1046)] == [0xA25F7A, 0xA27864, 0xA27B2F]
        and indexed(c, 0xA27D2C, 6603 - 6501, 0xA27DA4) == 0xA256D0,
        'different v63 remaps',
    )


def report(c, record, check):
    verify(c)
    for mode2, g, flag, f, h in product(
        range(2), range(2), range(2), (0, 1, 2, 4, 8, 16, 32, 64, 128), range(3)
    ):
        site, calls = send_path(c, mode2, g, flag, f, h)
        record(
            'gauge-send',
            mode2,
            g,
            flag,
            f,
            h,
            '略' if site is None else 'H' if site == 0xA1A999 else '另臂',
            hx(site),
            calls,
        )
    for use, mode2, pause in product(range(2), range(2), range(2)):
        choices = {0xA1669C} if not use else {0xA166AF} if not mode2 else set()
        replay = use and mode2 and not pause
        code = c.asm(0xA15760)
        start = 0xA16695
        if replay:
            # Supply one row then an empty read. The taken back edge is checked separately.
            once = {pc for pc, *_ in follow(code, start, 0xA16751, {0xA166C5})}
            require(0xA16747 in once, 'replay v63')
            start, choices = 0xA166F4, {0xA16722, 0xA1676A}
        seen = {pc for pc, *_ in follow(code, start, 0xA1686B, choices)}
        drain = 0xA1683E if use else 0xA16856
        require(seen & {0xA1683E, 0xA16856} == {drain} and 0xA16869 in seen, 'queue after drain')
        record(
            'gauge-order',
            use,
            mode2,
            pause,
            hx(0xA16747 if replay else None),
            hx(drain),
            'A16869',
            int(not (use and mode2)),
            'A169DD',
            'A16A70',
            'A16EEA',
            'A170CE',
        )
    rows = table('原', '套入', '先處理', '第一筆後秒', '6603 看見', '問 v58', '最後作用', '報格')
    for d, x, order in product(range(4), range(4), ((1045, 6603), (6603, 1045))):
        r = Roster().set_acting(2, d)
        b = batch(View(Meter(194, d), 50 if d == 3 else 0, r), x, order[0] == 6603)
        v = b.after
        record(
            'gauge-batch',
            d,
            x,
            csv(order),
            b.first.meter.tier,
            number(b.first.meter.total),
            number(b.first.elapsed),
            b.at_goal,
            0 if b.ask else None,
            number(v.meter.total),
            v.meter.tier,
            number(v.elapsed),
            5,
            b.report,
        )
        if (d, x) in ((0, 1), (1, 0), (2, 3), (3, 0)):
            rows.append(
                row(
                    d,
                    x,
                    order[0],
                    number(b.first.elapsed),
                    b.at_goal,
                    '有' if b.ask else '—',
                    v.meter.tier,
                    display(b.report),
                )
            )
    document(
        'order',
        '一個更新裡，先套還是先按？',
        [
            [
                '## 兩個 v62',
                '',
                '只標 `A15760` 已進 L818395–818605 內圈且抵各位置的先後，不代表每步都有這些呼叫。Game、非回放、69A8=0，穩定讀值。',
                '',
                '1. 先看階段寫 [A72、76](gauge-meter.md)，`A165AE` 已完成。',
                '2. `A16856` 是 **L.v62** `A28000`，若取到事件 6，`A280DC` 交 L.v63。`A25300` 查兩張不同跳表：1045/1046 在此處可直接改[兩張名單](gauge-relay.md)，6603 可到 L.v96；1007 另有 [L+28 佇列](court-queue.md)。',
                '3. `A16869` 是 L.v14 `A179A0`。再到按放迴圈，`A168FC / A1691B` 是 L.v15/16。此時才可能[按 43](gauge-space.md)。',
                '4. `A169DD` 是[作用 3 的時間](gauge-clock.md)寫點。之後 `A16A70` 是 **C.v62** `484EC0`，逐員推進，`A16EEA` 再輪到 B.v23。最後 K=1、開、格變時 `A170CE` 問報格。',
                '',
                '`gauge-order` 另給 69A8 開，此時改 `A1683E` 問 L.v62。若 A01000=2，L135=1 先清這格，否則還可能先在 `A16747` 逐筆直接問 v63。**這兩臂仍會合到 L.v62**；回放旗讓按放迴圈略過轉交。表的 VA 是位置，不是執行次數。',
            ],
            [
                '## 已問，也不能把回覆倒填本步開頭',
                '',
                '`A38E6B / A38F4B` 和 `A1C115 / A3774D` 都交 `A1A8D0`。`A01000=2` 或 `687C≠0 且 byte I6744≠0` 略過。其餘 `F & 2Fh` 非零或 `69B0=1` 經 `A1A999 → A4BDA0 → A4BE60`；否則另臂到 `A1A9C6`。',
                '',
                '`gauge-send` 用 PE 分支逐列比較。主例 F=0、兩個全域旗為零、非回放，不從這次按鍵決定何時有 1045，更不能回填 `A16856`。這不排除其他呼點或別種房型。',
            ],
            [
                '## 兩筆若同批讀到',
                '',
                '只給兩次 L.v63：本機鍵 2 的 1045 及 6603，沒有中途其他寫入或清作用確認。A68=194、原作用 3 時給 50 秒，其餘零。各例都先讀這兩次，往下看階段時仍為 5，最後問報格。',
                *rows,
                '',
                '同一對 0→1，若 1045 先到，得分讀者能問 v58；若 6603 先到，沒有這次提問。第一個確認已改 A60，但問清**還不會**，所以兩列都能留 1。另見[只差一個更新的例子](gauge-series.md)。',
            ],
        ],
        check,
    )
