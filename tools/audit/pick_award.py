"""Hold the tick boundary fixed. Observe role distribution, key backup and state backup separately."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_pairs import SIX
from opening_probe import compact, direct
from passing_events import assign, swap
from passing_probe import hx, indexed
from pick_apply import action
from pick_probe import document
from step_drop import snapshots
from step_probe import reals

TABLES = {
    'pick-award-sites': 'target caller callVA',
    'pick-roles': 'key B1347 flag6A6C at4D6650 player team in1444 write1444 after1444 clearOther clearSelf',
    'pick-award': 'no flag phase key order action B1284 B1288 B1272 B1276 pending',
    'pick-shot-time': 'armed C1828 dt C1724 C2024 elapsed expired queueAt59C6',
    'pick-post': 'elapsed1328 dt flag1343 next1328 next1343 B1320 state result1320',
}


class Possession(NamedTuple):
    key: int
    prev: int
    state: int
    backup: int
    pending: tuple = ()


def dropped():
    end = list(snapshots(10))[-1]
    require(not end.queued, 'single drop')
    return Possession(end.owner, end.previous, end.state, end.backup)


def roles(owner, flag, clear, players=SIX):
    """One nonzero, non-9 application. Only the new owner's own two fields clear after the award."""
    for p in players:
        update, other = assign(p, (p >= 6) == (owner >= 6), owner, flag and not clear)
        initial = 2 if p >= 6 else 3
        yield p, initial, update, initial if update is None else update, other, int(p == owner)


def apply(b, a, key, phase):
    if a.award:
        b = b._replace(pending=(*b.pending, 1))
        yield '4D6A2F', b
        if phase != 9:
            owner, prev = swap(phase, b.key, b.prev, key)
            b = b._replace(key=owner, prev=prev)
            yield '4D6A7E', b
    if a.immediate:
        b = b._replace(state=1)
        yield '4E2484', b
    yield hx(a.history), b


def drain(b):
    """Only the 1 and 2 handlers write both state fields this way."""
    while b.pending:
        current, *rest = b.pending
        require(current in (1, 2), 'limited pickup queue')
        b = b._replace(state=current, backup=b.state, pending=tuple(rest))
        yield '4806A0' if current == 1 else '480730', b


def expire(armed, elapsed, dt, limit, stop):
    """4E4270 entry; the post-expiry example uses unequal +1360/+1376 and B+1304=0."""
    amount = single(single(elapsed) + single(dt)) if armed else single(elapsed)
    passed = bool(armed and amount > single(limit))
    return amount, passed, 2 if passed and not stop else None


def post(elapsed, dt, flag, clock, state):
    dt = single(dt)
    elapsed = single(elapsed)
    if not flag:
        elapsed = single(elapsed + dt)
        if elapsed > 2:
            flag, elapsed = 1, 0.0
    return elapsed, flag, clock + dt if state == 1 else clock


def verify(c, record):
    direct(
        c,
        'pick-award-sites',
        {
            0x4D6650: (
                0x4E246A,
                0x4F4C31,
                0x5127ED,
                0x5198BC,
                0x51A0EB,
                0x51A11D,
                0x51EE1A,
                0x52CAE4,
                0x52CB46,
                0x52FB52,
                0x52FDD1,
                0x530078,
                0x530282,
                0x5339D5,
                0x533C86,
                0x966B8A,
                0x9672D3,
                0x967305,
                0x9795F3,
                0x986FF4,
            ),
            0x4E4270: (0x4859C3, 0x962A85, 0x969690),
        },
        record,
    )
    require(indexed(c, 0x480FF0, 0) == 0x480BBF, 'queue state 1')
    instructions(
        c,
        {
            0x4D6728: 'push 0xa',
            0x4D6732: 'mov eax, dword ptr [edx + 0xa0]',
            0x4D6738: 'call eax',
            0x4D6740: 'movzx edx, byte ptr [ecx + 0x574]',
            0x4D6749: 'je 0x4d68f4',
            0x4D675B: 'cmp dword ptr [ecx + 0x80], 1',
            0x4D676E: 'cmp dword ptr [edx + 0x5a4], 3',
            0x4D6781: 'cmp dword ptr [eax + 0x62c], 0xc',
            0x4D67FC: 'cmp dword ptr [ebp - 0x2050], 0',
            0x4D6815: 'movzx ecx, byte ptr [eax + 0x53e]',
            0x4D6831: 'call 0x5813c0',
            0x4D684D: 'mov byte ptr [edx + 0x53e], 0',
            0x4D68B5: 'call 0x5499f0',
            0x4D68E5: 'mov eax, dword ptr [edx + 0xd0]',
            0x4D68EB: 'call eax',
            0x4D68F4: 'push 1',
            0x4D68F9: 'mov ecx, dword ptr [ecx + 0x28]',
            0x4D68FC: 'call 0x53a4a0',
            0x4D6907: 'mov byte ptr [eax + 0x6ff], 0',
            0x4D6914: 'mov byte ptr [ecx + 0x701], 0',
            0x4D6921: 'mov byte ptr [edx + 0x700], 0',
            0x4D6934: 'movzx edx, byte ptr [ecx + 0x543]',
            0x4D693D: 'jne 0x4d6a06',
            0x4D696B: 'call 0x57b3c0',
            0x4D6985: 'call 0x57b3e0',
            0x4D6997: 'je 0x4d6a06',
            0x4D69A2: 'mov ecx, dword ptr [edx]',
            0x4D69A4: 'cmp ecx, dword ptr [eax]',
            0x4D69A6: 'jne 0x4d69aa',
            0x4D69A8: 'jmp 0x4d6978',
            0x4D69B3: 'mov ecx, dword ptr [edx + 0x20]',
            0x4D69B6: 'cmp ecx, dword ptr [eax + 0x20]',
            0x4D69B9: 'jne 0x4d69df',
            0x4D69BB: 'push 2',
            0x4D69C3: 'mov ecx, dword ptr [edx + 0x28]',
            0x4D69C6: 'call 0x53a4a0',
            0x4D69CB: 'push 0',
            0x4D69CD: 'push 0',
            0x4D69D8: 'call 0x52d1a0',
            0x4D69DF: 'push 3',
            0x4D69E7: 'mov ecx, dword ptr [ecx + 0x28]',
            0x4D69EA: 'call 0x53a4a0',
            0x4D69EF: 'push 0',
            0x4D69F1: 'push 0',
            0x4D69FC: 'call 0x52d1a0',
            0x4D6A0C: 'mov byte ptr [eax + 0x6fd], 0',
            0x4D6A1B: 'fstp dword ptr [ecx + 0x72c]',
            0x4D6A21: 'push 1',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A47: 'je 0x4d6a84',
            0x4D6A61: 'mov eax, dword ptr [eax + 0x504]',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A79: 'mov eax, dword ptr [ebp + 8]',
            0x4D6A7C: 'mov ecx, dword ptr [eax]',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x4D6A90: 'mov byte ptr [eax + 0x53f], 0',
            0x53A4C3: 'mov dword ptr [ecx + 0x5a4], edx',
            0x52D1AD: 'mov dword ptr [eax + 0x5f4], ecx',
            0x52D1B9: 'mov byte ptr [edx + 0x5f8], al',
            0x480660: 'add ecx, 0x57c',
            0x480666: 'call 0x481c60',
            0x4E23BB: 'mov byte ptr [eax + 0x543], 0',
            0x4E246A: 'call 0x4d6650',
            0x4E2473: 'cmp eax, 4',
            0x4E2476: 'je 0x4e248e',
            0x4E2484: 'mov dword ptr [edx + 0x4f8], 1',
            0x4E24A5: 'call 0x52d1a0',
        },
    )
    instructions(
        c,
        {
            0x480763: 'fstp qword ptr [ecx + 0x528]',
            0x4806AA: 'fldz',
            0x4806AC: 'fstp qword ptr [eax + 0x520]',
            0x4806B7: 'fstp dword ptr [ecx + 0x534]',
            0x4806C3: 'mov ecx, dword ptr [eax + 0x4f8]',
            0x4806C9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x4806DF: 'mov dword ptr [eax + 0x54c], 0',
            0x4806EC: 'mov dword ptr [ecx + 0x548], 0',
            0x4806F9: 'mov byte ptr [edx + 0x538], 0',
            0x480703: 'mov byte ptr [eax + 0x541], 0',
            0x48070D: 'mov byte ptr [ecx + 0x542], 0',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
            0x480721: 'mov byte ptr [eax + 0x545], 0',
            0x480B66: 'cmp dword ptr [eax + 0x58c], 0',
            0x480BB8: 'jmp dword ptr [eax*4 + 0x480ff0]',
            0x480BC5: 'call 0x4806a0',
            0x480BFD: 'call 0x481d90',
            0x480C02: 'jmp 0x480b5e',
            0x480C0D: 'movzx edx, byte ptr [ecx + 0x53f]',
            0x480C16: 'jne 0x480c67',
            0x480C24: 'fadd dword ptr [ebp + 8]',
            0x480C2D: 'fstp dword ptr [ecx + 0x530]',
            0x480C39: 'fld dword ptr [edx + 0x530]',
            0x480C3F: 'fcomp qword ptr [0x111e350]',
            0x480C47: 'test ah, 0x41',
            0x480C4A: 'jne 0x480c67',
            0x480C52: 'mov byte ptr [eax + 0x53f], 1',
            0x480C61: 'fstp dword ptr [ecx + 0x530]',
            0x480C6D: 'cmp dword ptr [edx + 0x4f8], 1',
            0x480C74: 'jne 0x480c96',
            0x480C7F: 'fadd qword ptr [eax + 0x528]',
            0x480C8B: 'fstp qword ptr [ecx + 0x528]',
            0x480C91: 'jmp 0x480fdc',
        },
    )
    instructions(
        c,
        {
            0x4859C3: 'call 0x4e4270',
            0x4E42CF: 'movzx edx, byte ptr [ecx + 0x6ca]',
            0x4E42D8: 'je 0x4e5e8d',
            0x4E42E4: 'fld dword ptr [eax + 0x724]',
            0x4E42EA: 'fadd dword ptr [ebp + 8]',
            0x4E42F3: 'fstp dword ptr [ecx + 0x724]',
            0x4E42FF: 'fld dword ptr [edx + 0x724]',
            0x4E430B: 'fld dword ptr [eax + 0x6bc]',
            0x4E4311: 'fcompp',
            0x4E4315: 'test ah, 5',
            0x4E4318: 'jp 0x4e5c8a',
            0x4E4324: 'mov byte ptr [ecx + 0x6ca], 0',
            0x4E4357: 'fstp dword ptr [edx + 0x6bc]',
            0x4E4369: 'mov byte ptr [ecx + 0x539], 1',
            0x4E4386: 'fstp dword ptr [eax + 0x724]',
            0x4E4392: 'movzx edx, byte ptr [ecx + 0x7e8]',
            0x4E439B: 'je 0x4e43c7',
            0x4E43A3: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E43C2: 'jmp 0x4e64b4',
            0x4E43DF: 'mov eax, dword ptr [eax + 0x550]',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E43EB: 'jne 0x4e568c',
            0x4E5698: 'cmp dword ptr [ecx + 0x518], 0',
            0x4E569F: 'je 0x4e5754',
            0x4E56B7: 'call 0x5ded00',
            0x4E5959: 'cmp dword ptr [eax + 0x4f8], 2',
            0x4E5960: 'je 0x4e59b8',
            0x4E59A2: 'mov dword ptr [0x1188620], 0x18',
            0x4E59AE: 'mov dword ptr [0x1188620], 0x14',
            0x4E59B8: 'push 2',
            0x4E59C6: 'call 0x480650',
            0x4E59D7: 'cmp dword ptr [edx + 0x518], 0',
            0x4E59DE: 'je 0x4e5c8a',
        },
    )
    reals(c, {0x480C3F: 2})
    witnesses(
        c,
        {
            201983: 'Src[8]',
            201986: '(*(_DWORD *)v10 + 160))(v10, 10, v8, v9 - (_BYTE *)v8);',
            202012: '53A4A0',
            202016: '1347',
            202021: '57B3C0',
            202023: '*Src',
            202026: '53A4A0',
            202028: '53A4A0',
            202029: '52D1A0',
            202035: '480650',
            202036: '!= 9',
            202038: '1288',
            202039: '1284',
            202042: '1343',
            244602: '361',
            163674: '1276',
            163675: '1272',
            163823: '4806A0',
            163841: '1328',
            163851: '1320',
            165905: '4E4270',
            207989: '1738',
            208043: '1337',
            208046: '2024',
            208052: '1376',
            208322: '480650',
        },
    )


def report(c, record, check):
    verify(c, record)
    ro = table('新鍵', '原 +1347', '6A6C', '鍵 1 2 3 6 7 8 的角色欄', '清他人兩欄', '清自己兩欄')
    for key, b, g in product((2, 7), range(2), range(2)):
        result = list(roles(key, b, g))
        for p, old, v, new, other, own in result:
            record('pick-roles', key, b, g, int(b and not g), p, int(p >= 6), old, v, new, other, own)
        if key == 2 or (b and not g):
            ro.append(
                row(key, b, g, csv(r[3] for r in result), sum(r[4] for r in result), sum(r[5] for r in result))
            )
    rows = table('號', '旗', '階段', '指令或呼叫', '鍵', '前鍵', '狀態', '備份', '列')
    for n, flag, phase, key in product((1, 2, 4, 5, 6, 9), range(2), (1, 5, 9), (2, 7)):
        start = dropped()
        updates = list(apply(start, action(n, flag, 0), key, phase))
        frames = [('起點', start), *updates, *drain(updates[-1][1])]
        for seq, (what, b) in enumerate(frames):
            record('pick-award', n, flag, phase, key, seq, what, *b[:4], csv(b.pending))
            if flag and key == 2 and (n == 4 and phase in (1, 9) or n == 5 and phase == 1):
                rows.append(row(n, flag, phase, what, *b[:4], csv(b.pending) or '—'))
    for armed, t, stop in product(range(2), (0, 0.125, 0.25), range(2)):
        elapsed, passed, put = expire(armed, t, 0.125, 0.25, stop)
        record('pick-shot-time', armed, t, 0.125, 0.25, stop, compact(elapsed), int(passed), put)
    for t, flag, state in product((0, 1.875, 2), range(2), (1, 2)):
        value, out, clock = post(t, 0.125, flag, 0.25, state)
        record('pick-post', t, 0.125, flag, compact(value), out, 0.25, state, clock)
    document(
        'award',
        '排 1、換鍵、寫 1、再備份，四步可以分開',
        [
            [
                '## 先拿到的是哪一層的 1',
                '',
                '在[非零非 9 的本體](pick-apply.md)，`4D6650` 已送 [UI 命令 10](passing-hud.md)（隊、鍵），**先** `4D68FC → 53A4A0` 改新人的 C+1444=1，才看 B+1347。零才巡其他鍵，按隊別同／不同寫 2／3，兩者都 `52D1A0(0,0)` 清 +1524、+1528。',
                *ro,
                '',
                '上表沿[掉球後](step-drop.md)給兩隊原角色欄 3、2。6A6C 是 `11B6A6C`，開時[前一站](pick-apply.md)已能清 +1347。新人的兩欄是回來排 J 後另清，不靠走訪。`4D6650` 也清 C+1791/1793/1792、+1789/+1836、B+1343。K=0 還有另一組[+1342 條件](step-drop.md)。',
            ],
            [
                '## 球鍵的前值不是球狀態的前值',
                '',
                '新鍵 2，除該筆無其它改寫或待處理項。列中 `4D6A2F` 是向 B+1404 排 1；`4D6A7E` 是換鍵 **之後**。最後一列是下次排空時 `4806A0` 並移出，未假定兩者隔幾輪。',
                *rows,
                '',
                '* `4D6A40` 階段 9 略過 B+1284→+1288 和新鍵→+1284，**沒有略過排 1**。即便欄位是同一鍵，其他階段仍先備份，所以可能兩鍵相同。',
                '* `4E2484` 只寫 +1272，不備份。`4806A0` 先讀 +1272 存 +1276 才寫 1。因此號 4 以 2→1、號 5 以 1→1 收尾，後者不是沒經歷過掉球。號 6、普通號 1…3 同 5。',
                '* `4806A0` 還清 +1312、1332、1356、1352、1336、1345/46、1348/49。**不清 +1320**。B.v23 排完後，+1343 零時 +1328 加秒，>2 才設 1 清秒；狀態 1 另累加雙精度 +1320。見 `pick-post`，與[掉球的 +1280](pick-ground.md) 分開。',
            ],
            [
                '## 這是不是下一次必然的狀態？',
                '',
                '`pick-award-sites` 核 20 處 `4D6650` 直呼，不只這一種。另有 [出手後計時](../court.md) 的 `4859C3 → 4E4270`：**C+1738 非零**、更新後 +1828 嚴格大於 +1724，清到期旗並置 B+1337；C+2024 仍可提前返回。`pick-shot-time` 固定 B+1360≠+1376、+1304=0 且無其他中斷，這條可到 `4E59C6` 另排球 **2**。C+1738=0 直接略過這段。',
                '',
                '所以表格與[六人例](pick-example.md)隔離該旗，不把 `4E4270` 當成每次撿球或撲球的固定後續。即使同一輪內，若又有人於排空前排 2，仍須按列重新讀。',
            ],
        ],
        check,
    )
