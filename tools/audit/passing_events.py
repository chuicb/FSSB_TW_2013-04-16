"""What a notice changes immediately vs. what the ball's integer queue still has to do."""

from itertools import product
from typing import NamedTuple

import ball
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_pairs import SIX
from opening_probe import string
from passing_probe import CHAR, document, hx, indexed, slots
from room_probe import at

TABLES = {
    'passing-ball-sites': 'event branch via queueVA state pushVA arm applyVA writer storeVA',
    'passing-award': 'n gate6858 L128 callVA state extra52D4A0 set1346 write1284',
    'passing-roles': 'newKey flag1347 L128 key team write1444 clear1524 prev1288 current1284',
    'passing-sequence': 'example frame action key1284 prev1288 state1272 old1276 pending',
}
APPLY = {1: (0x480BC5, 0x4806D2), 2: (0x480BDF, 0x4807FD), 4: (0x480BD2, 0x480AF2)}
SITES = (
    ('PassOut', '24', 0x52FEDB, 0x520122, 2),
    ('PassOut', '其他', None, 0x52FF12, 4),
    ('PassIn', 'N=1，過門', 0x5198BC, 0x4D6A2F, 1),
    ('PassIn', 'N<5 非 1，開旗且非負', 0x51A0EB, 0x4D6A2F, 1),
    ('PassIn', 'N<5 非 1，關旗', 0x51A11D, 0x4D6A2F, 1),
    ('PassIn', 'N<0，開旗', 0x519F88, 0x51A0D1, 2),
    ('PassIn', 'N≥5', None, 0x5197D1, 2),
)


class Award(NamedTuple):
    via: int | None
    state: int | None
    extra: bool = False
    mark: bool = False


def incoming(n, flag, layer):
    if n >= 5:
        return Award(0x5197D1, 2, False, n not in (5, 6, 7, 9))
    if n == 1:
        return Award(None, None) if layer in (7, 2, 4, 15) else Award(0x5198BC, 1)
    if flag and n < 0:
        return Award(0x51A0D1, 2, False, n == -10)
    return Award(0x51A0EB if flag else 0x51A11D, 1, True)


def assign(key, same, owner, flag1347):
    if key == owner:
        return 1, 0
    if flag1347:
        return None, 0
    return (2 if same else 3), 1


def swap(layer, current, old, key):
    return (current, old) if layer == 9 else (key, current)


def run(n, flag, layer, key, flush):
    """Two notices on the same B; isolate only the reviewed writes, initially no other queued entries."""
    state, previous, current, old = 1, 2, 1, 0
    q = []
    for event in ('PassOut', 'PassIn'):
        if event == 'PassOut':
            q.append(4)
        else:
            action = incoming(n, flag, layer)
            if action.state == 1:
                current, old = swap(layer, current, old, key)
            if action.state is not None:
                q.append(action.state)
        yield event, current, old, state, previous, csv(q)
        if flush or event == 'PassIn':
            while q:
                state, previous = q.pop(0), state
                yield hx(ball.HANDLERS[state - 1]), current, old, state, previous, csv(q)


def verify(c):
    ball.verify(c)
    slots(c, CHAR, {125: 0x518D60})
    instructions(
        c,
        {
            0x52FDDB: 'push 0x107e668',
            0x52FE10: 'je 0x52fe8b',
            0x52FE1E: 'mov byte ptr [ecx + 0x540], 1',
            0x52FE2D: 'fstp dword ptr [edx + 0x688]',
            0x52FE39: 'mov byte ptr [eax + 0x68d], 1',
            0x52FE70: 'mov eax, dword ptr [edx + 0x1f4]',
            0x52FE76: 'call eax',
            0x52FE80: 'fstp dword ptr [ecx + 0x7c8]',
            0x52FE8B: 'push 0x107e670',
            0x52FECC: 'cmp dword ptr [eax + 0x5dc], 0x18',
            0x52FED3: 'jne 0x52ff04',
            0x52FEDB: 'call 0x520110',
            0x52FF04: 'push 4',
            0x52FF12: 'call 0x480650',
            0x52FF1D: 'mov dword ptr [edx + 0x5a4], 2',
            0x52FF2D: 'mov byte ptr [eax + 0x7c0], 0',
            0x52FF3A: 'mov byte ptr [ecx + 0x7c1], 0',
            0x52FF47: 'mov byte ptr [edx + 0x7c3], 0',
            0x52FF54: 'mov byte ptr [eax + 0x7c2], 0',
            0x52FF60: 'push 0x107f59c',
            0x52FF95: 'je 0x52ff9c',
            0x52FF97: 'jmp 0x5346b7',
            0x52FF9C: 'push 0x107f594',
            0x518D94: 'cmp dword ptr [eax + 0x690], 5',
            0x518D9B: 'jl 0x519842',
            0x519604: 'mov byte ptr [eax + 0x542], 1',
            0x5197C3: 'push 2',
            0x5197D1: 'call 0x480650',
            0x519801: 'mov ecx, dword ptr [eax + 0x1298]',
            0x51980D: 'cmp dword ptr [ebp - 0x280], 2',
            0x519820: 'call 0x5813c0',
            0x519838: 'call 0xa37cd0',
            0x519848: 'cmp dword ptr [edx + 0x690], 1',
            0x51984F: 'jne 0x519f4e',
            0x519861: 'cmp dword ptr [ecx + 0x80], 7',
            0x519868: 'je 0x5198c1',
            0x519876: 'cmp dword ptr [eax + 0x80], 2',
            0x51987D: 'je 0x5198c1',
            0x51988B: 'cmp dword ptr [edx + 0x80], 4',
            0x519892: 'je 0x5198c1',
            0x5198A0: 'cmp dword ptr [ecx + 0x80], 0xf',
            0x5198A7: 'je 0x5198c1',
            0x5198BC: 'call 0x4d6650',
            0x519F4E: 'cmp dword ptr [0x11b6858], 0',
            0x519F55: 'je 0x51a10a',
            0x519F61: 'cmp dword ptr [eax + 0x690], 0',
            0x519F68: 'jge 0x51a0d8',
            0x519F88: 'call 0x5188d0',
            0x51A021: 'cmp dword ptr [ecx + 0x690], -0xa',
            0x51A036: 'mov byte ptr [eax + 0x542], 1',
            0x51A0C3: 'push 2',
            0x51A0D1: 'call 0x480650',
            0x51A0D6: 'jmp 0x51a108',
            0x51A0EB: 'call 0x4d6650',
            0x51A103: 'call 0x52d4a0',
            0x51A11D: 'call 0x4d6650',
            0x51A135: 'call 0x52d4a0',
            0x4D6728: 'push 0xa',
            0x4D6732: 'mov eax, dword ptr [edx + 0xa0]',
            0x4D6738: 'call eax',
            0x4D68F4: 'push 1',
            0x4D68FC: 'call 0x53a4a0',
            0x4D6934: 'movzx edx, byte ptr [ecx + 0x543]',
            0x4D693D: 'jne 0x4d6a06',
            0x4D696B: 'call 0x57b3c0',
            0x4D6985: 'call 0x57b3e0',
            0x4D69A4: 'cmp ecx, dword ptr [eax]',
            0x4D69B3: 'mov ecx, dword ptr [edx + 0x20]',
            0x4D69B6: 'cmp ecx, dword ptr [eax + 0x20]',
            0x4D69BB: 'push 2',
            0x4D69C6: 'call 0x53a4a0',
            0x4D69D8: 'call 0x52d1a0',
            0x4D69DF: 'push 3',
            0x4D69EA: 'call 0x53a4a0',
            0x4D69FC: 'call 0x52d1a0',
            0x4D6A21: 'push 1',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A47: 'je 0x4d6a84',
            0x4D6A61: 'mov eax, dword ptr [eax + 0x504]',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x4D6A90: 'mov byte ptr [eax + 0x53f], 0',
            0x53A4C3: 'mov dword ptr [ecx + 0x5a4], edx',
            0x480660: 'add ecx, 0x57c',
            0x480666: 'call 0x481c60',
            0x480B66: 'cmp dword ptr [eax + 0x58c], 0',
            0x480B87: 'call 0x481bd0',
            0x480BB8: 'jmp dword ptr [eax*4 + 0x480ff0]',
            0x480BFD: 'call 0x481d90',
            0x480C02: 'jmp 0x480b5e',
            0x4806C9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x48070D: 'mov byte ptr [ecx + 0x542], 0',
            0x480717: 'mov byte ptr [edx + 0x544], 0',
            0x48077D: 'mov byte ptr [eax + 0x540], 0',
            0x4807BA: 'mov byte ptr [ecx + 0x540], 1',
            0x4807C7: 'movzx eax, byte ptr [edx + 0x544]',
            0x4807D8: 'mov byte ptr [ecx + 0x540], 1',
            0x4807F1: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x480AE9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x480AF2: 'mov dword ptr [edx + 0x4f8], 4',
        },
    )
    require(
        [string(c, va) for va in (0x52FDDB, 0x52FE8B, 0x52FF60, 0x52FF9C)]
        == ['PassIn', 'PassOut', 'Pass', 'BallIn'],
        'notice order',
    )
    witnesses(
        c,
        {
            239990: '1344)',
            239997: '1672)',
            239998: '1677)',
            240000: '+ 500',
            240007: '1992)',
            240021: '1488), 4',
            240022: '1444) = 2',
            240030: '"Pass"',
            229946: '4D6650',
            230069: '11B6858',
            230090: '480650',
            230094: '4D6650',
            230095: '52D4A0',
            230284: '1346)',
            230334: '480650',
            201983: 'Src[8]',
            201984: '*Src',
            201986: '(*(_DWORD *)v10 + 160))(v10, 10, v8, v9 - (_BYTE *)v8);',
            202012: '53A4A0',
            202016: '1347)',
            202025: 'i[8]',
            202029: '52D1A0',
            202035: '1488), 1',
            202036: '128) != 9',
            202039: '1284) = *Src',
            163675: '1272) = 1',
            163710: '+ 318) = 2',
            163790: '1272) = 4',
        },
    )


def sites(c, record):
    for event, branch, via, pc, n in SITES:
        code, i = at(c, pc)
        arg, src, _, push = ball.queue_call(code, i)
        require((arg, src) == (n, 'C+1488'), 'event state argument')
        entry = indexed(c, 0x480FF0, n - 1)
        call, store = APPLY[n]
        target = ball.HANDLERS[n - 1]
        require(entry < call and c.fn_at(store) == target, 'ball switch')
        instructions(c, {call: f'call {target:#x}'})
        record(
            'passing-ball-sites',
            event,
            branch,
            hx(via),
            hx(pc),
            n,
            hx(push),
            hx(entry),
            hx(call),
            hx(target),
            hx(store),
        )


def report(c, record, check):
    verify(c)
    sites(c, record)
    for n, flag, layer in product(range(-10, 10), (0, 1), (1, 2, 4, 7, 9, 15)):
        a = incoming(n, flag, layer)
        record(
            'passing-award',
            n,
            flag,
            layer,
            hx(a.via),
            a.state,
            int(a.extra),
            int(a.mark),
            int(a.state == 1 and layer != 9),
        )
    for key, flag, layer, j in product((2, 7), (0, 1), (1, 9), SIX):
        team = int(j >= 6)
        role, clear = assign(j, team == int(key >= 6), key, flag)
        current, old = swap(layer, 1, 0, key)
        record('passing-roles', key, flag, layer, j, team, role, clear, old, current)
    rows = []
    for name, inputs in {
        '分開': (0, 1, 1, 7, True),
        '同批': (0, 1, 1, 7, False),
        '仍是1': (0, 1, 9, 7, True),
        '原目標': (1, 1, 1, 2, True),
        '略過': (1, 1, 2, 2, True),
        '負值': (-5, 1, 1, 7, True),
        '負值關旗': (-5, 0, 1, 7, True),
        '覆寫': (8, 1, 1, 2, True),
    }.items():
        for i, line in enumerate(run(*inputs), 1):
            record('passing-sequence', name, i, *line)
            if name in ('分開', '同批', '仍是1'):
                rows.append(row(name, i, *line))
    document(
        'events',
        '球在誰名下？傳球通知寫的是四種不同資料',
        [
            [
                '## `52EF50` 的兩個通知',
                '',
                '* `PassOut` 非 24：`52FF12` 排 **4**，隨後 C+1444=2，清 +1984…1987。未在此處寫 B+1284 或立即寫 B+1272。24 先去[另一條路](passing-special.md)。後面的 `Pass` 是另一個字串，命中跳過 `BallIn` 等支；不是 `PassOut` 的別名。',
                '* `PassIn`：`52FE1E…39` 先寫 B+1344=1，接者 +1672=0、+1677=1；`52FE76` 呼角色 v125，回來清 +1992。若是 `1082624` 的 `518D60`，再看**接者當時的** +1680（下稱 N），不是只看[傳者當初的判定](passing-outcomes.md)。',
                '',
                *table('N', '其他門', '呼叫或排入點', '球佇列', '另呼 52D4A0'),
                row(1, 'L+128 是 7、2、4、15', '略過 5198BC', '此段無', '否'),
                row(1, '其他', '5198BC → 4D6650', 1, '否'),
                row('<0', '11B6858 開', '51A0D1', 2, '否'),
                row('<5，非 1', '餘下', '51A0EB 或 51A11D → 4D6650', 1, '是'),
                row('≥5', '—', '5197D1', 2, '否'),
                '',
                '這是傳入值的分支表，不要求所有 N 都能從指定傳球到達。**N=0 和負值不等價，N=1 也不是無條件取得球。** 負值及 5…9 的球位置、速度見[落點參數](passing-loose.md)。N=1 略過上述呼叫後仍有 L229948 起的[查傳者、查前鍵與 1035](passing-support.md)。',
            ],
            [
                '## `4D6650` 不是單純換一個球員鍵',
                '',
                '1. 先用 P+32 與 P 首值送[畫面命令 10](passing-hud.md)。`53A4A0` 寫該角色 +1444=1。B+1347 **為零**才巡其他鍵，依 P+32 相同寫 2、不同寫 3，並清其他人的 +1524、+1528。',
                '2. `4D6A2F` 排 **1**。L+128≠9 才把 B+1284 備份至 +1288，再寫新鍵到 +1284。這兩欄不是角色的 +1424，也不是球狀態 +1272。最後還有 B+1343=0。',
                '3. 以上只說所列指令。`480650` 入球 +1404 的整數佇列；B.v23 `480B30` 才逐個取出。1、2、4 分別到 `4806A0`、`480730`、`480AC0`，各先備份 +1272 到 +1276。2 另有清或改 +1344 的分支，見[球狀態與更新](ball-states.md)。',
            ],
            [
                '## 同一個 N=0 接球分三種讀法',
                '',
                '沿[六人例](passing-example.md)，起始球員鍵 1、前鍵 0、狀態 1、前狀態 2。假定 `PassOut` 先於 `PassIn`，沒有其他寫入。前兩組 L+128=1，分別在兩通知之間清空佇列或留到最後；第三組改為 9。「步」只數寫點，不是影格。',
                *table('例', '步', '剛執行', '鍵', '前鍵', '球狀態', '前狀態', '待處理'),
                *rows,
                '',
                '「分開」的第三步已能讀到 **鍵 7、狀態仍為 4**。「同批」則可能直到兩個通知都處理完仍讀到狀態 1。不能據此推得一場中真正的通知順序、球位置或服務端判決。若下一個通知是 `AnimEnd`，另看[交回站姿或移動](passing-finish.md)。',
            ],
        ],
        check,
    )
