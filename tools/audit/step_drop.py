"""Cases 7 and 10: B's arguments, the integer queue and C's role have distinct write sites."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import compact
from passing_dribble import zone
from passing_events import run
from passing_probe import hx, indexed, slots
from passing_ranges import neighbor
from step_probe import document, reals
from step_result import DIRECT, DROP
from step_spatial import diff, fmt, scale, unit, vec

TABLES = {
    'step-release-sites': 'no pushVA queueVA v56 v55 setRole clear1524 clear1528 resetVA extra',
    'step-loose': 'case no K own other pos1072 vel1144',
    'step-drop': 'no seq event role1444 B1284 B1288 B1272 B1276 queued',
    'step-flag': 'K oldRole oldArea local initialFlag atReceive distanceXZ nextArea at486410',
}
WRITES = {
    7: (0x4DDD8A, 0x4DDD98, 0x4DDDD3, 0x4DDE0D, 0x4DDE15, 0x4DDE25, 0x4DDE35, 0x4DDE42, 0x4DDE74),
    10: (0x4DE18A, 0x4DE198, 0x4DE1D5, 0x4DE20F, 0x4DE217, 0x4DE227, 0x4DE237, 0x4DE244, None),
}


class Snapshot(NamedTuple):
    event: str
    role: int
    owner: int
    previous: int
    state: int
    backup: int
    queued: str = ''


def flag(k, role, area, local, before, distance):
    """Two reviews of +1342 only; assume +1396 set, phase 1. C subsequently gets the ball."""
    current = 0 if before and role == 3 and area != 12 and k == 0 and local else before
    return current, int(current or zone(distance) == 12)


def loose(k, own, other):
    """Inputs a5:a7 and a8:a10. Subtract *before* changing the two output Y components."""
    a, b = vec(own), vec(other)
    x, _, z = scale(unit(diff(a, b)), 2) if k == 1 else (0.0, 0.0, 0.0)
    return (a[0], 1.0, a[2]), (x, -1.0, z)


def received():
    _, key, old, state, backup, pending = list(run(0, False, 1, 7, False))[-1]
    require(not pending, 'drained PassIn example')
    return Snapshot('起點', 1, key, old, state, backup)


def snapshots(case):
    require(case in DIRECT, 'direct 4DCCC0 case')
    first = received()
    yield first
    _, _, key, old, state, backup, _ = first
    if case in DROP:
        yield Snapshot('480650', 1, key, old, state, backup, '2')
        yield Snapshot('C+1444', 2, key, old, state, backup, '2')
        yield Snapshot('480730 後移出', 2, key, old, 2, state)
    else:
        yield Snapshot('本支末', 1, key, old, state, backup)


def verify(c):
    slots(c, 0x107E0E4, {23: 0x480B30, 48: 0x47CA70, 53: 0x47CBB0, 55: 0x47CC10, 56: 0x47CC40})
    instructions(
        c,
        {
            0x48031D: 'mov byte ptr [edx + 0x53e], 1',
            0x48055D: 'mov byte ptr [edx + 0x53e], 1',
            0x4D6740: 'movzx edx, byte ptr [ecx + 0x574]',
            0x4D6749: 'je 0x4d68f4',
            0x4D675B: 'cmp dword ptr [ecx + 0x80], 1',
            0x4D676E: 'cmp dword ptr [edx + 0x5a4], 3',
            0x4D6775: 'jne 0x4d68f4',
            0x4D6781: 'cmp dword ptr [eax + 0x62c], 0xc',
            0x4D6788: 'je 0x4d68f4',
            0x4D67F0: 'mov ecx, dword ptr [eax + 0x1298]',
            0x4D67FC: 'cmp dword ptr [ebp - 0x2050], 0',
            0x4D6803: 'jne 0x4d68f4',
            0x4D6815: 'movzx ecx, byte ptr [eax + 0x53e]',
            0x4D6831: 'call 0x5813c0',
            0x4D683B: 'je 0x4d68f4',
            0x4D684D: 'mov byte ptr [edx + 0x53e], 0',
            0x4D6A2F: 'call 0x480650',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x486905: 'fcomp qword ptr [0x107e430]',
            0x486910: 'jp 0x486927',
            0x486933: 'cmp dword ptr [ecx + 0x4f8], 1',
            0x486946: 'cmp dword ptr [edx + 0x5a4], 1',
            0x48695F: 'movzx edx, byte ptr [ecx + 0x53e]',
            0x486968: 'jne 0x486aea',
            0x4869A2: 'call 0x5813c0',
            0x4869AC: 'je 0x486a6a',
            0x4869BE: 'mov byte ptr [ecx + 0x53e], 1',
            0x486A76: 'mov byte ptr [edx + 0x53e], 1',
        },
    )
    instructions(
        c,
        {
            0x4DDCC6: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4DDCD2: 'cmp dword ptr [ebp - 0x1cc], 1',
            0x4DDCD9: 'jne 0x4ddd3c',
            0x4DDCDB: 'lea eax, [ebp + 0x20]',
            0x4DDCE9: 'call 0x477f30',
            0x4DDD02: 'call 0x487d60',
            0x4DDD1B: 'call 0x487c60',
            0x4DDD37: 'fstp dword ptr [ebp - 0x3c]',
            0x4DDD3C: 'fldz',
            0x4DDD50: 'fldz',
            0x4DDD73: 'mov ecx, dword ptr [ebp + 0x14]',
            0x4DDD7F: 'mov eax, dword ptr [ebp + 0x1c]',
            0x4DDD85: 'fld1',
            0x4DDD87: 'fstp dword ptr [ebp - 0x48]',
            0x4DDD8A: 'push 2',
            0x4DDD92: 'mov ecx, dword ptr [ecx + 0x5d0]',
            0x4DDD98: 'call 0x480650',
            0x4DDDCD: 'mov eax, dword ptr [edx + 0xe0]',
            0x4DDDD3: 'call eax',
            0x4DDE07: 'mov eax, dword ptr [edx + 0xdc]',
            0x4DDE0D: 'call eax',
            0x4DDE15: 'mov dword ptr [ecx + 0x5a4], 2',
            0x4DDE25: 'mov dword ptr [edx + 0x5f4], 0',
            0x4DDE35: 'mov byte ptr [eax + 0x5f8], 0',
            0x4DDE42: 'call 0x53a3d0',
            0x4DDE68: 'push 0',
            0x4DDE6A: 'push 0x17',
            0x4DDE6C: 'push 6',
            0x4DDE74: 'call 0x49b2a0',
            0x49B2FF: 'mov ecx, dword ptr [eax + 0x5cc]',
            0x49B305: 'add ecx, 0x4c',
            0x49B308: 'call 0x549b00',
            0x4DE0C6: 'mov ecx, dword ptr [eax + 0x1298]',
            0x4DE0D2: 'cmp dword ptr [ebp - 0x21c], 1',
            0x4DE0D9: 'jne 0x4de13c',
            0x4DE0DB: 'lea edx, [ebp + 0x20]',
            0x4DE0E9: 'call 0x477f30',
            0x4DE102: 'call 0x487d60',
            0x4DE11B: 'call 0x487c60',
            0x4DE137: 'fstp dword ptr [ebp - 0x6c]',
            0x4DE13C: 'fldz',
            0x4DE150: 'fldz',
            0x4DE173: 'mov eax, dword ptr [ebp + 0x14]',
            0x4DE17F: 'mov edx, dword ptr [ebp + 0x1c]',
            0x4DE185: 'fld1',
            0x4DE187: 'fstp dword ptr [ebp - 0x78]',
            0x4DE18A: 'push 2',
            0x4DE192: 'mov ecx, dword ptr [eax + 0x5d0]',
            0x4DE198: 'call 0x480650',
            0x4DE1CF: 'mov eax, dword ptr [edx + 0xe0]',
            0x4DE1D5: 'call eax',
            0x4DE209: 'mov eax, dword ptr [edx + 0xdc]',
            0x4DE20F: 'call eax',
            0x4DE217: 'mov dword ptr [ecx + 0x5a4], 2',
            0x4DE227: 'mov dword ptr [edx + 0x5f4], 0',
            0x4DE237: 'mov byte ptr [eax + 0x5f8], 0',
            0x4DE244: 'call 0x53a3d0',
        },
    )
    instructions(
        c,
        {
            0x47CC1A: 'add eax, 0x478',
            0x47CC22: 'mov dword ptr [eax], ecx',
            0x47CC27: 'mov dword ptr [eax + 4], edx',
            0x47CC2D: 'mov dword ptr [eax + 8], ecx',
            0x47CC4A: 'add eax, 0x430',
            0x47CC52: 'mov dword ptr [eax], ecx',
            0x47CC57: 'mov dword ptr [eax + 4], edx',
            0x47CC5D: 'mov dword ptr [eax + 8], ecx',
            0x480660: 'add ecx, 0x57c',
            0x480666: 'call 0x481c60',
            0x480B66: 'cmp dword ptr [eax + 0x58c], 0',
            0x480B87: 'call 0x481bd0',
            0x480BA0: 'sub edx, 1',
            0x480BA9: 'cmp dword ptr [ebp - 0xb0], 3',
            0x480BB8: 'jmp dword ptr [eax*4 + 0x480ff0]',
            0x480BDF: 'call 0x480730',
            0x480BFD: 'call 0x481d90',
            0x480C02: 'jmp 0x480b5e',
            0x4807EB: 'mov ecx, dword ptr [eax + 0x4f8]',
            0x4807F1: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x48080D: 'add eax, 0x430',
            0x480835: 'mov eax, dword ptr [edx + 0xc0]',
            0x48083B: 'call eax',
            0x47CA7A: 'add eax, 0x4bc',
            0x480843: 'add ecx, 0x478',
            0x48086C: 'mov edx, dword ptr [eax + 0xd4]',
            0x480872: 'call edx',
            0x47CBBA: 'add eax, 0x46c',
            0x480D07: 'cmp dword ptr [eax + 0x4f8], 2',
        },
    )
    reals(c, {0x486905: 6.25, 0x4DDD08: 2, 0x4DE108: 2, 0x4DDD31: -1, 0x4DDD44: -1, 0x4DE131: -1, 0x4DE144: -1})
    require(indexed(c, 0x480FF0, 1) == 0x480BD9, 'ball case 2')
    witnesses(
        c,
        {
            163538: '1342',
            163607: '1342',
            163709: '319',
            163710: '318',
            166259: '1342',
            166274: '1342',
            201997: '1342',
            205164: '477F30',
            205173: '-1.0',
            205187: '480650',
            205198: '1444',
            205204: '49B2A0',
            205225: '477F30',
            205245: '480650',
            205256: '1444',
        },
    )
    for fn in (0x4DCCC0, 0x480650, 0x480730, 0x53A3D0):
        require(
            not any(' + 0x504]' in a or ' + 0x508]' in a for _, _, a in c.asm(fn)),
            hx(fn) + ' direct key offsets',
        )


def report(c, record, check):
    verify(c)
    sites = []
    for no, v in WRITES.items():
        record('step-release-sites', no, *map(hx, v))
        sites.append(row(no, *(hx(pc) for pc in v[1:5]), hx(v[-1]) or '—'))
    for k, role, area, local, before, d in product(
        (0, 1, 2), (2, 3), (8, 12), range(2), range(2), (2, 6.25, neighbor(6.25, 1))
    ):
        start, end = flag(k, role, area, local, before, d)
        record('step-flag', k, role, area, local, before, start, compact(d), zone(d), end)
    rows = []
    for i, (p, q) in enumerate(
        (
            ((0, 0, 4.3), (0, 0, 5)),
            ((0.3, 0, 0.4), (0, 0, 0)),
            ((0.3, 0.5, 0.4), (0, 0, 0)),
            ((0, 0, 0), (0, 0, 0)),
        ),
        1,
    ):
        for n, k in product(DROP, (1, 2)):
            pos, vel = loose(k, p, q)
            record('step-loose', i, n, k, fmt(vec(p)), fmt(vec(q)), fmt(pos), fmt(vel))
            if n == 10:
                rows.append(row(k, fmt(vec(p)), fmt(vec(q)), fmt(pos), fmt(vel)))
    timeline = []
    for n in DIRECT:
        for i, item in enumerate(snapshots(n)):
            record('step-drop', n, i, *item)
            if n == 10:
                timeline.append(row(*item[:-1], item.queued or '—'))
    document(
        'drop',
        '退步、失去角色 1、球變為 2 是三件事',
        [
            [
                '## 先排整數，不是先換鍵',
                '',
                '限[碰撞結果](step-result.md)的 12 種直接引數。退位先存進 C，再走分支。只有 7 和 10 執行這組寫點：',
                *table('號', '排球 2', 'B.v56', 'B.v55', 'C+1444=2', '另 49B2A0'),
                *sites,
                '',
                '其後清 C+1524、+1528，呼 `53A3D0`、寫動作、呼 `49B6F0`。7 又以 6、23、0 交 `49B2A0`，見 `49B305` 的 L+76，不是再排一個球狀態。',
                '下表以 10 為例，承接[六人傳接球](passing-events.md) N=0、L+128=1、已排空，無其他寫入。只列該次排入、角色改值和另一次球更新。',
                *table('時點', 'C+1444', '鍵 +1284', '前鍵 +1288', '狀態 +1272', '前狀態 +1276', '佇列'),
                *timeline,
                '',
                '`480650` 交 B+1404；`480B30` 取出才按 2 到 `480730`，`4807F1` 備份、`4807FD` 寫 2，返回後移出。[球狀態](ball-states.md)另有後續更新。此處沒有[取球時的換鍵寫點](passing-events.md)；鍵仍是 7 **不能推出 7 仍持球**，也沒把對方變成新持球者。',
            ],
            [
                '## 兩組三軸',
                '',
                'B.v56 把退位改 Y=1 存 +1072。K1 取**未改 Y 前**的退位減對方，單位化、乘 2、再改 Y=−1；其餘取 (0,−1,0)。B.v55 存 +1144。`480730` 才抄到 +1212、+1132（v48、v53）。以下是輸入，不是下一輪落點。',
                *table('K', '退位', '對方', '+1072', '+1144'),
                *rows,
            ],
            [
                '## B+1342 何時會不同',
                '',
                '`48031D`、`48055D` 有設 1 的寫點。另列兩個經過角色的例子，不宣稱是全部來源。',
                '* 接球 `4D6650`：C+1396 非零、階段 1、**舊角色 3**、舊 +1580≠12、K=0、該旗已開且本機門過，`4D684D` 清旗。這在寫角色 1 之前。',
                '* 另一次 v63 `486410`：[區域](passing-dribble.md)取 12（至 L+356 的平面距離 >6.25）、狀態 1、角色 1、原旗零，`4869BE` 或 `486A76` 都設 1。是該次讀到的座標，不是直接拿退位後的值。',
                '`step-flag` 固定 +1396 開、階段 1，隔開上面兩步。沒有用 K=1 的接球例去證明旗會被清。',
            ],
        ],
        check,
    )
