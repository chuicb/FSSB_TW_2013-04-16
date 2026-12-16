"""4DCCC0 for the carrier outcomes: keep both C writes and the intervening O dispatch."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from passing_probe import hx, ins
from step_odds import HITS
from step_probe import document
from step_render import Visual, update

TABLES = {
    'step-collision-sites': 'owner no setVA submitVA mode angleVA copyVA',
    'step-result': 'arg B1342 side effective CotherNo set1524 set1528 role1444 enqueueBall Jorder ownJ L41 D4',
    'step-hit-log': 'arg B1342 side seq who prevGroup prevNo group no setVA submitVA mode pushVA selector name',
    'step-facing': 'arg value writesO1064 resetsO1212',
}
# Number actually submitted to 49B6F0, not necessarily a4. Value = VA of preceding 52CF00.
OWN = {
    1: 0x4DD4E1,
    2: 0x4DD7A4,
    3: 0x4DD842,
    13: 0x4DD862,
    4: 0x4DD982,
    14: 0x4DD9A2,
    7: 0x4DDE56,
    8: 0x4DE00B,
    15: 0x4DE02B,
    9: 0x4DE077,
    10: 0x4DE258,
    11: 0x4DD6FF,
    12: 0x4DD8E4,
    16: 0x4DD65C,
    17: 0x4DD5B9,
}
# Resolved case before checking side: other motion, other's O+1064 store, O+1212 address, 52CF00 call.
OTHER = {
    1: (37, 0x4DD494, 0x4DD4A0, 0x4DD4C0),
    2: (35, 0x4DD757, 0x4DD763, 0x4DD783),
    3: (37, 0x4DD7E8, 0x4DD7F4, 0x4DD815),
    4: (35, 0x4DD928, 0x4DD934, 0x4DD955),
    11: (38, 0x4DD6B4, 0x4DD6C0, 0x4DD6E1),
    12: (38, 0x4DD899, 0x4DD8A5, 0x4DD8C6),
    16: (42, 0x4DD611, 0x4DD61D, 0x4DD63E),
    17: (42, 0x4DD56F, 0x4DD57B, 0x4DD59B),
}
DROP = (7, 10)
PENDING = (1, 2, 9, 11, 16)
DIRECT = tuple(sorted({n for arm in HITS.values() for n in arm.values()}))
PRE = 0x4DD441


class Job(NamedTuple):
    who: str
    no: int
    site: int


class Result(NamedTuple):
    case: int
    pending: tuple | None
    other: int | None
    jobs: tuple

    @property
    def own(self):
        return tuple(j.no for j in self.jobs if j.who == 'C')

    @property
    def role(self):
        return 2 if self.case in DROP else 1


def resolve(arg, flag, side):
    """Start after the key lookups/gates with a3=4 and C role 1. No interleaving writes."""
    require(arg in DIRECT, 'outside 48F5C0 role 1')
    jobs = []
    if not flag and arg in (1, 2, 9):
        arg = 4
        jobs.append(Job('C', 4, PRE))
    other = None
    if arg in OTHER:
        other, _, _, site = OTHER[arg]
        jobs.append(Job('O', other, site))
    own = arg if side == 2 else {3: 13, 4: 14, 8: 15}.get(arg, arg)
    jobs.append(Job('C', own, OWN[own]))
    pending = (11, 2) if arg in PENDING else (0, 0) if arg in DROP else None
    return Result(arg, pending, other, tuple(jobs))


def verify(c):
    instructions(
        c,
        {
            0x4DCD18: 'cmp dword ptr [eax + 0x5dc], 0x19',
            0x4DCD62: 'mov dword ptr [eax + 0x590], ecx',
            0x4DCD6E: 'add edx, 0x4bc',
            0x4DCD74: 'mov eax, dword ptr [ebp + 0x14]',
            0x4DCD77: 'mov dword ptr [edx], eax',
            0x4DCD7C: 'mov dword ptr [edx + 4], ecx',
            0x4DCD82: 'mov dword ptr [edx + 8], eax',
            0x4DCD8B: 'add ecx, 0x598',
            0x4DCD94: 'mov dword ptr [ecx], edx',
            0x4DCD99: 'mov dword ptr [ecx + 4], eax',
            0x4DCD9F: 'mov dword ptr [ecx + 8], edx',
            0x4DCDAB: 'fstp dword ptr [eax + 0x5ac]',
            0x4DCDB8: 'call 0x57b2b0',
            0x4DCDC0: 'cmp dword ptr [ebp - 0x10], 0',
            0x4DCDC6: 'jmp 0x4de79f',
            0x4DD14D: 'call 0x57b2b0',
            0x4DD155: 'cmp dword ptr [ebp - 0xc], 0',
            0x4DD159: 'jne 0x4dd1a5',
            0x4DD1B1: 'movzx eax, byte ptr [edx + 0x344]',
            0x4DD1BB: 'jne 0x4dd1fe',
            0x4DD1F0: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4DD1F7: 'je 0x4dd1fe',
            0x4DD408: 'movzx eax, byte ptr [edx + 0x53e]',
            0x4DD411: 'jne 0x4dd453',
            0x4DD417: 'cmp ecx, 1',
            0x4DD41A: 'je 0x4dd42e',
            0x4DD420: 'cmp edx, 2',
            0x4DD423: 'je 0x4dd42e',
            0x4DD429: 'cmp eax, 9',
            0x4DD42C: 'jne 0x4dd453',
            0x4DD42E: 'mov byte ptr [ebp + 0x10], 4',
            0x4DD441: 'call 0x52cf00',
            0x4DD44E: 'call 0x49b6f0',
            0x4DD453: 'movzx eax, byte ptr [ebp + 0x10]',
        },
    )
    instructions(
        c,
        {
            0x4DD457: 'cmp eax, 1',
            0x4DD466: 'mov dword ptr [ecx + 0x5f4], 0xb',
            0x4DD476: 'mov byte ptr [edx + 0x5f8], 2',
            0x4DD480: 'fldz',
            0x4DD482: 'fucompp',
            0x4DD489: 'jnp 0x4dd49a',
            0x4DD494: 'fstp dword ptr [ecx + 0x428]',
            0x4DD4A5: 'mov ecx, dword ptr [ebp + 0x20]',
            0x4DD4A8: 'mov dword ptr [eax], ecx',
            0x4DD4B6: 'push 0x25',
            0x4DD4B8: 'push 4',
            0x4DD4D2: 'movzx ecx, byte ptr [ebp + 0x10]',
            0x4DD553: 'cmp edx, 0x11',
            0x4DD5D4: 'cmp edx, 0x10',
            0x4DD5E3: 'mov dword ptr [eax + 0x5f4], 0xb',
            0x4DD5F3: 'mov byte ptr [ecx + 0x5f8], 2',
            0x4DD677: 'cmp ecx, 0xb',
            0x4DD686: 'mov dword ptr [edx + 0x5f4], 0xb',
            0x4DD696: 'mov byte ptr [eax + 0x5f8], 2',
            0x4DD71A: 'cmp eax, 2',
            0x4DD729: 'mov dword ptr [ecx + 0x5f4], 0xb',
            0x4DD739: 'mov byte ptr [edx + 0x5f8], 2',
            0x4DD7BF: 'cmp eax, 3',
            0x4DD82D: 'cmp dword ptr [eax + 0x634], 2',
            0x4DD834: 'jne 0x4dd856',
            0x4DD836: 'push 3',
            0x4DD856: 'push 0xd',
            0x4DD87D: 'cmp eax, 0xc',
            0x4DD8FF: 'cmp eax, 4',
            0x4DD96D: 'cmp dword ptr [eax + 0x634], 2',
            0x4DD974: 'jne 0x4dd996',
            0x4DD976: 'push 4',
            0x4DD996: 'push 0xe',
            0x4DDC92: 'cmp edx, 7',
            0x4DDE15: 'mov dword ptr [ecx + 0x5a4], 2',
            0x4DDE25: 'mov dword ptr [edx + 0x5f4], 0',
            0x4DDE35: 'mov byte ptr [eax + 0x5f8], 0',
            0x4DDFE2: 'cmp eax, 8',
            0x4DDFF6: 'cmp dword ptr [edx + 0x634], 2',
            0x4DDFFD: 'jne 0x4de01f',
            0x4DDFFF: 'push 8',
            0x4DE01F: 'push 0xf',
            0x4DE046: 'cmp edx, 9',
            0x4DE051: 'mov dword ptr [eax + 0x5f4], 0xb',
            0x4DE061: 'mov byte ptr [ecx + 0x5f8], 2',
            0x4DE092: 'cmp ecx, 0xa',
            0x4DE217: 'mov dword ptr [ecx + 0x5a4], 2',
            0x4DE227: 'mov dword ptr [edx + 0x5f4], 0',
            0x4DE237: 'mov byte ptr [eax + 0x5f8], 0',
        },
    )
    instructions(
        c,
        {
            0x52CF4A: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x52CF50: 'mov dword ptr [eax + 0x5d8], edx',
            0x52CF5C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x52CF62: 'mov byte ptr [eax + 0x5e4], dl',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
            0x49B724: 'mov dword ptr [eax + 0x870], 0',
            0x49B753: 'call 0x49b630',
            0x49B765: 'mov edx, dword ptr [ecx + 0x5d8]',
            0x49B774: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x49B783: 'mov al, byte ptr [edx + 0x5e4]',
            0x49B792: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x49B7DB: 'mov eax, dword ptr [edx + 0x138]',
            0x49B7E1: 'call eax',
            0x49B7E3: 'cmp dword ptr [ebp + 8], 1',
            0x49B7E7: 'jne 0x49b80a',
            0x49B7F9: 'call 0x5493e0',
            0x49B805: 'jmp 0x49b8ea',
            0x49B814: 'call 0x5813c0',
            0x49B81E: 'je 0x49b8ce',
            0x49B82B: 'fld dword ptr [ecx + 0x5ac]',
            0x49B83A: 'add edx, 0x598',
            0x49B87B: 'movzx edx, byte ptr [ecx + 0x5e5]',
            0x49B889: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x49B896: 'mov eax, dword ptr [edx + 0x590]',
            0x49B8C6: 'mov eax, dword ptr [edx + 0xa4]',
            0x49B8CC: 'call eax',
            0x49B8DE: 'call 0x5493e0',
        },
    )
    witnesses(
        c,
        {
            204868: '1424',
            204869: '1212',
            204872: '1432',
            204875: '1452',
            204876: '57B2B0',
            205033: '1342',
            205036: '52CF00',
            205039: 'switch',
            205042: '1524',
            205076: '37',
            205078: '1588',
            205091: '35',
            205093: '1588',
            205209: '1588',
            205217: '1524',
            205271: '38',
            205282: '38',
            205295: '42',
            205306: '42',
            238274: '1496',
            238277: '1509',
            174511: '5813C0',
        },
    )
    require(set(DIRECT) == set(OTHER) | set(DROP) | {8, 9}, 'covered incoming a4')


def sources(c, record):
    def check(who, n, site, angle=None, copy=None):
        other = who == 'O'
        require(
            ins(c, site)[1:] == ('call', '0x52cf00') and ins(c, site, 1)[1:] == ('push', str(int(other))),
            hx(site),
        )
        require(ins(c, site + 13)[1:] == ('call', '0x49b6f0'), hx(site + 13))
        if other:
            require(ins(c, angle)[2].endswith('+ 0x428]') and ins(c, copy)[2].endswith(', 0x4bc'), hx(site))
            require(
                ins(c, site, -4)[1:] == ('push', hex(n)) and ins(c, site, -3)[1:] == ('push', '4'), hx(site)
            )
        elif n in (1, 2, 7, 9, 10) or site == PRE:
            require(ins(c, site, -5)[2].endswith('+ 0x10]'), hx(site))
        else:
            pc, op, z = ins(c, site, -4)
            require(op == 'push' and int(z, 0) == n, hx(pc))
        record('step-collision-sites', who, n, hx(site), hx(site + 13), int(other), hx(angle), hx(copy))

    check('C', 4, PRE)
    for n, site in OWN.items():
        check('C', n, site)
    for n, angle, copy, site in OTHER.values():
        check('O', n, site, angle, copy)


def report(c, motions, record, check):
    verify(c)
    sources(c, record)
    rows = []
    for n, flag, side in product(DIRECT, range(2), range(3)):
        r = resolve(n, flag, side)
        before = {'C': (2, 16), 'O': (1, 19)}
        for seq, (who, number, site) in enumerate(r.jobs, 1):
            mode = int(who == 'O')
            sel = motions[4, number][0]
            record(
                'step-hit-log',
                n,
                flag,
                side,
                seq,
                who,
                *before[who],
                4,
                number,
                hx(site),
                hx(site + 13),
                mode,
                '49B7F9' if mode else '49B8DE',
                hx(sel.va),
                sel.name,
            )
            before[who] = (4, number)
        order = csv(who + str(number) for who, number, _ in r.jobs)
        issued = update(Visual(), 0.125, [(4, v) for v in r.own])[1]
        a, b = r.pending or ('', '')
        record(
            'step-result',
            n,
            flag,
            side,
            r.case,
            r.other,
            a,
            b,
            r.role,
            2 if r.case in DROP else '',
            order,
            csv(r.own),
            csv(r.own),
            csv(v for g, v in issued),
        )
        if flag and side == 2:
            rows.append(
                row(
                    n,
                    csv(r.own),
                    csv(resolve(n, flag, 1).own),
                    r.other or '—',
                    f'{a}:{b}' if r.pending else '保留',
                    '排 2' if r.case in DROP else '—',
                )
            )
    for n, value in product(DIRECT, (0, 1.5)):
        record('step-facing', n, value, int(n in OTHER and value != 0), int(n in OTHER))
    document(
        'result',
        '同一次碰撞，C 為什麼排了兩筆組 4？',
        [
            [
                '## 不等查到人就寫座標',
                '',
                '只沿 [48F5C0 角色 1 的直接呼叫](step-odds.md)，C 本來是 2:16，O 是另一人。`4DCCC0` 的 a3=4、a4=下表引數。`4DCD62…4DCDAB` 先存 C+1424=對方鍵、+1212=退位、+1432=對方 XYZ、+1452=角欄，`4DCDB8` 才按鍵找人。找不到走 `4DCDC6` 返回，**不是復原位置**。',
                '',
                '以下假設同一對象每次查找皆成功，角色分支通過，無中途改欄。`52CF00` 先把原組號和型號備份到 +1496、+1508，再寫 +1500、+1509。接著 `49B6F0` 清 +2160、呼 v78、排 [J](step-rate.md)。O 用 mode 1，不問 L.v41；C 用 0，本機門過才問 [L.v41](step-relay.md)。',
            ],
            [
                '## B+1342 非零時',
                '',
                '兩邊都是組 4，表內只列號。O 有列就先抄回 O 座標，角欄**非零**才另寫 O+1064。先排 O 再排 C。',
                *table('引數', 'C 側 2', 'C 其餘', 'O', 'C+1524:1528', '球'),
                *rows,
                '',
                '`11:2` 是[配對欄](step-turn.md)，不是立刻把 C 改成動作 11:2。7、10 是這批引數中會[排球 2](step-drop.md)的兩種，並非整個函式只有這兩支。1、2、11、16 的 O 可能不同，C 的[選名](step-clips.md)卻同為 `B_STAND_HOLD_3`。',
            ],
            [
                '## B+1342 為零時',
                '',
                '只有引數 1、2、9 在 `4DD42E` 先改為 4。`4DD441 / 4DD44E` **已經**給 C 一筆 4:4，接著不是 return，`4DD453` 重新讀 a4，仍做 case 4。',
                *table('例：原引數 9', '第 1 筆', '第 2 筆', '第 3 筆', 'C 第二筆的舊碼'),
                row('側 2', 'C 4:4', 'O 4:35', 'C 4:4', '4:4'),
                row('側 0 或 1', 'C 4:4', 'O 4:35', 'C 4:14', '4:4'),
                '',
                '這條路不設 `11:2`，也沒寫球狀態。`step-hit-log` 用 C 原 2:16、O 原 1:19 單獨測試引數，非宣稱都能由這個站姿進入。`step-result` 的 L41 假定每次本機門都過，D4 是兩筆未被別支移除，且 D.v23 取到後的[嘗試序列](step-render.md)，**不是播完兩段**。',
            ],
        ],
        check,
    )
