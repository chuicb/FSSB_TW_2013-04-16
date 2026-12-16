"""CDashDribble(T) on the K=2 path. T64 is copied separately from the C1428 drain-rate query."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact
from passing_probe import hx, ins
from passing_ranges import neighbor
from step_probe import document, reals

TABLES = {
    'step-reserve': 'position atRead1428 P100 P104 T36 T40 T44 T48 T64',
    'step-boost': 'role T56 T64 cmpVA loadVA bonus',
    'step-rest': 'case dt tick held before capBefore T56 lockBefore seconds idle result T36 T40 T72 unlocked T68 T80',
    'step-energy-edges': 'var delta value start reason result after locked',
}
VALUES = (
    (0.5, 0.7, 0.9, 0.7, 0.6, 0.7, 0.7),
    (0.8, 0.6, 0.45, 0.6, 0.55, 0.45, 0.45),
    (0.6, 0.9, 0.6, 0.7, 0.9, 0.6, 0.6),
)
BREAKS = (0x47DD8E, 0x47DE27, 0x47DEB6)


class Energy(NamedTuple):
    value: float
    cap: float
    active: bool = False
    locked: bool = False
    seconds: float = 0.0
    idle: float = 0.0


def rates(kind, recovery):
    return 2.0 if kind else 1.5, single(single(recovery) * single(0.1))


def bonus(role, position, active):
    if not active:
        return 0.0
    return single(VALUES[role - 1 if role in (1, 2) else 2][position]) if position in range(7) else 0.5


def reason(e):
    return '已開' if e.active else '等候' if e.locked else '不足' if single(e.value) <= 1 else '可開'


def recover(e, dt, held, drain, step):
    """47DC00 alone, not the v90 call which precedes it. Preserve unused partial timers."""
    dt = single(dt)
    value, cap = single(e.value), single(e.cap)
    locked, seconds, idle = e.locked, single(e.seconds), single(e.idle)
    if locked:
        seconds = single(seconds + dt)
        if seconds > 1 and value > 1:
            locked, seconds = False, 0.0
    value = max(0.0, value)
    result = 3
    if e.active:
        result = 1
        value = single(value - single(drain) * dt)
        cap = single(cap - single(0.2) * dt)
    elif not held:
        idle = single(idle + dt)
        if idle > 1:
            result = 2
            value = min(cap, single(value + single(step)))
            idle = 0.0
    return result, Energy(value, cap, e.active, locked, seconds, idle)


def verify(c):
    instructions(
        c,
        {
            0xA129B8: 'call 0x579380',
            0x57944E: 'call 0x579810',
            0x5798CD: 'add ecx, 0x508',
            0x5798D3: 'call 0x47d7c0',
            0x57998A: 'call 0x579a00',
            0x579F39: 'mov dword ptr [ecx + 0x594], 0',
            0x47D85D: 'mov byte ptr [edx + 0x38], 0',
            0x47D866: 'fstp dword ptr [eax + 0x50]',
            0x47D87C: 'mov dword ptr [eax + 0x40], 0',
            0x47D886: 'mov byte ptr [ecx + 0x48], 0',
            0x47D88F: 'fstp dword ptr [edx + 0x44]',
            0xA12B66: 'mov eax, dword ptr [edx + 0x2b0]',
            0xA12B6C: 'mov dword ptr [ecx + 0x29c], eax',
            0xA12C39: 'mov ecx, dword ptr [eax + 0x29c]',
            0xA12C46: 'fild dword ptr [edx + 0x64]',
            0xA12C4A: 'fstp dword ptr [esp]',
            0xA12C60: 'add ecx, 0x508',
            0xA12C66: 'call 0x47d960',
            0xA12C71: 'fild dword ptr [eax + 0x68]',
            0xA12C87: 'call 0x47daa0',
            0xA12C8D: 'fld dword ptr [0x107a908]',
            0xA12CA5: 'call 0x47da60',
            0xA12E26: 'mov eax, dword ptr [edx + 0x2b0]',
            0xA12E33: 'mov ecx, dword ptr [ecx + 0x28]',
            0xA12E36: 'call 0x53a4f0',
            0x53A4FD: 'mov dword ptr [eax + 0x594], ecx',
            0x47D978: 'fstp dword ptr [eax + 0x24]',
            0x47D98A: 'fstp dword ptr [ecx + 0x28]',
            0x47D996: 'mov dword ptr [eax + 0x40], ecx',
            0x47D9A2: 'fstp dword ptr [edx + 0x34]',
            0x47D9AB: 'mov byte ptr [eax + 0x48], 0',
            0x47D9F3: 'call 0x439850',
            0x47DA48: 'call 0x439850',
            0x47DA56: 'mov dword ptr [ecx + 0x4c], edx',
            0x47DA6D: 'call 0x53f3e0',
            0x53F3EA: 'mov eax, dword ptr [eax + 0x594]',
            0x47DA74: 'jne 0x47da84',
            0x47DA79: 'fld dword ptr [0x107a90c]',
            0x47DA7F: 'fstp dword ptr [ecx + 0x2c]',
            0x47DA87: 'fld dword ptr [0x107a908]',
            0x47DA8D: 'fstp dword ptr [edx + 0x2c]',
            0x47DAAA: 'fmul qword ptr [0x107dda8]',
            0x47DAB3: 'fstp dword ptr [eax + 0x30]',
            0x47DB7A: 'mov al, byte ptr [eax + 0x38]',
            0x47DB9C: 'fld dword ptr [eax + 0x28]',
            0x47DB9F: 'fdiv qword ptr [0x111e370]',
            0x47DBA5: 'fmul qword ptr [0x107ddb0]',
            0x47DBCC: 'fld dword ptr [eax + 0x24]',
            0x47DBE3: 'fdiv qword ptr [0x111e370]',
            0x47DBE9: 'fmul qword ptr [0x107ddb0]',
        },
    )
    instructions(
        c,
        {
            0x47DB0C: 'movzx ecx, byte ptr [eax + 0x38]',
            0x47DB1B: 'movzx eax, byte ptr [edx + 0x48]',
            0x47DB2A: 'fld dword ptr [ecx + 0x24]',
            0x47DB2D: 'fcomp qword ptr [0x111e330]',
            0x47DB35: 'test ah, 0x41',
            0x47DB38: 'jne 0x47db5d',
            0x47DB3D: 'mov byte ptr [edx + 0x38], 1',
            0x47DB52: 'call 0x47df50',
            0x47DB60: 'mov byte ptr [ecx + 0x38], 0',
            0x47DC0C: 'movzx ecx, byte ptr [eax + 0x48]',
            0x47DC17: 'fld dword ptr [edx + 0x44]',
            0x47DC20: 'fstp dword ptr [eax + 0x44]',
            0x47DC29: 'fcomp qword ptr [0x111e330]',
            0x47DC34: 'jne 0x47dc6e',
            0x47DC39: 'fld dword ptr [edx + 0x24]',
            0x47DC3C: 'fcomp qword ptr [0x111e330]',
            0x47DC47: 'jne 0x47dc6e',
            0x47DC4C: 'mov byte ptr [eax + 0x48], 0',
            0x47DC55: 'fstp dword ptr [ecx + 0x44]',
            0x47DC58: 'mov dword ptr [ebp - 4], 0',
            0x47DC66: 'add ecx, 0x14',
            0x47DC69: 'call 0x47df50',
            0x47DC74: 'fcomp qword ptr [0x111e340]',
            0x47DC7F: 'jp 0x47dc89',
            0x47DC86: 'fstp dword ptr [ecx + 0x24]',
            0x47DC8C: 'movzx eax, byte ptr [edx + 0x38]',
            0x47DC97: 'fld dword ptr [ecx + 0x2c]',
            0x47DC9A: 'fmul dword ptr [ebp + 8]',
            0x47DCA0: 'fsubr dword ptr [edx + 0x24]',
            0x47DCA6: 'fstp dword ptr [eax + 0x24]',
            0x47DCAC: 'fmul qword ptr [0x107ddb8]',
            0x47DCB5: 'fsubr dword ptr [ecx + 0x28]',
            0x47DCBB: 'fstp dword ptr [edx + 0x28]',
            0x47DCBE: 'mov eax, 1',
            0x47DCCD: 'push 0x2b',
            0x47DCDF: 'mov eax, dword ptr [edx + 0x154]',
            0x47DCE5: 'call eax',
            0x47DCEC: 'jne 0x47dd52',
            0x47DCF1: 'fld dword ptr [edx + 0x50]',
            0x47DCFA: 'fstp dword ptr [eax + 0x50]',
            0x47DD03: 'fcomp qword ptr [0x111e330]',
            0x47DD0B: 'test ah, 0x41',
            0x47DD0E: 'jne 0x47dd52',
            0x47DD13: 'fld dword ptr [edx + 0x24]',
            0x47DD19: 'fadd dword ptr [eax + 0x30]',
            0x47DD1F: 'fstp dword ptr [ecx + 0x24]',
            0x47DD2B: 'fld dword ptr [eax + 0x28]',
            0x47DD35: 'jp 0x47dd43',
            0x47DD40: 'fstp dword ptr [ecx + 0x24]',
            0x47DD48: 'fstp dword ptr [eax + 0x50]',
            0x47DD4B: 'mov eax, 2',
            0x47DD52: 'mov eax, 3',
            0x47DD69: 'fld dword ptr [0x107a8e8]',
            0x47DD75: 'movzx ecx, byte ptr [eax + 0x38]',
            0x47DD7B: 'je 0x47df42',
            0x47DD81: 'cmp dword ptr [ebp + 8], 1',
            0x47DE1A: 'cmp dword ptr [ebp + 8], 2',
            0x47DF3D: 'fld dword ptr [ebp - 4]',
            0x47DF42: 'fldz',
        },
    )
    reals(
        c,
        {
            0x47DA79: 1.5,
            0x47DA87: 2,
            0x47DAAA: single(0.1),
            0x47DB9F: 10,
            0x47DBA5: 100,
            0x47DBE3: 10,
            0x47DBE9: 100,
            0x47DB2D: 1,
            0x47DC29: 1,
            0x47DC3C: 1,
            0x47DC74: 0,
            0x47DCAC: single(0.2),
            0x47DD03: 1,
            0x47DD69: 0.5,
        },
    )
    witnesses(
        c,
        {
            277986: '1428',
            816862: '47D960',
            816864: '47DAA0',
            816865: '47DA60',
            162064: '64',
            162088: '53F3E0',
            162146: '56',
            162169: '1.0',
            162182: '0.2',
            162190: '1.0',
            162211: '56',
            162282: 'v3',
        },
    )


def boosters(c, record):
    rows = []
    for role, start in enumerate(BREAKS, 1):
        for i, pos in enumerate((0, 6, 5, 2, 1, 3, 4)):
            pc = start + i * 20
            _, op, arg = ins(c, pc)
            addr, load, _ = ins(c, pc, 2)
            value = bonus(role, pos, True)
            require(op == 'cmp' and arg.endswith(f'+ 0x40], {pos}') and load == 'fld', '47DD60 compare')
            reals(c, {addr: value})
            for active in (0, 1):
                record(
                    'step-boost',
                    role,
                    active,
                    pos,
                    hx(pc) if active else '',
                    hx(addr if active else 0x47DF42),
                    compact(bonus(role, pos, active)),
                )
        rows.append(row(role if role < 3 else '其餘', *VALUES[role - 1]))
    return rows


def tests(record):
    for p, k, st, rec in product(range(7), (0, 4), (2, 10), (1, 4)):
        drain, inc = rates(k, rec)
        record('step-reserve', p, k, st, rec, st, st, drain, compact(inc), p)
    for name, delta in product(('體力', '等候', '恢復'), (-1, 0, 1)):
        x = neighbor(1, delta)
        e = Energy(
            x if name == '體力' else 2,
            4,
            locked=name == '等候',
            seconds=x if name == '等候' else 0,
            idle=x if name == '恢復' else 0,
        )
        code, out = recover(e, 0, False, 1.5, 0.25)
        record(
            'step-energy-edges',
            name,
            delta,
            compact(x),
            int(reason(e) == '可開'),
            reason(e),
            code,
            compact(out.value),
            int(out.locked),
        )
    rows = []
    for name, start, held in (
        ('放開', Energy(1, 2, locked=True), False),
        ('按住', Energy(1, 2, locked=True), True),
        ('耗盡', Energy(1.1, 2, active=True), True),
        ('部分', Energy(1.8, 2, idle=0.75), False),
    ):
        prev = start
        for i in range(1, 7):
            e = prev
            code, prev = recover(e, 0.25, held, 1.5, single(0.4))
            unlocked = e.locked and not prev.locked
            record(
                'step-rest',
                name,
                0.25,
                i,
                int(held),
                compact(e.value),
                compact(e.cap),
                int(e.active),
                int(e.locked),
                compact(e.seconds),
                compact(e.idle),
                code,
                compact(prev.value),
                compact(prev.cap),
                int(prev.locked),
                int(unlocked),
                compact(prev.seconds),
                compact(prev.idle),
            )
            if name == '放開' or name == '按住' and i == 6:
                rows.append(
                    row(
                        name,
                        i,
                        code,
                        compact(prev.value),
                        compact(prev.seconds),
                        compact(prev.idle),
                        int(prev.locked),
                    )
                )
    return rows


def report(c, record, check):
    verify(c)
    rows = boosters(c, record)
    rest = tests(record)
    document(
        'energy',
        '體力、恢復與加速加數：兩處「位置」讀到的值可以不同',
        [
            [
                '## T=C+1288，先存位置，後問角色',
                '',
                '沿[新建角色](opening-roster.md)：`57944E → 579810 → 47D7C0` 建 T，`57998A → 579A00` 在 `579F39` 清 C+1428。以 **R+688=4** 為例，以下假設中間無其他改寫。',
                '',
                '1. `A12B6C` 把 4 寫進 P+668。`A12C66 → 47D960` 以 P+100 體力設 T+36、40、52，P+668 設 T+64=4，T+76 指回 C。`A12C87` 以 P+104 恢復力 × .1 設 T+48。',
                '2. `A12CA5 → 47DA60` 雖傳了 2，實際由 `53F3E0` 讀 **C+1428** 決定 T+44。零給 1.5、非零給 2。這條新建例此時可以仍是 0，故扣速 1.5。',
                '3. `A12E36 → 53A4F0` 才把 R+688 寫到 C+1428。不能把 T+64 已是 4 當作必扣 2。`step-reserve` 交叉代入，不宣稱每種均由此流程產生。',
                '',
                '`47DD60` 只有 T+56 開才回下表加數。列按 C+1444，欄按 T+64。其他位置預置 .5，未開回 0。它加到[位移係數](step-speed.md)，不是 [J+52](step-rate.md)。',
                *table('角色', *range(7)),
                *rows,
            ],
            [
                '## 恢復到 1 以上也不一定當下解鎖',
                '',
                '`47DC00` 先看 T+72。開時累 +68，須 **超過** 1 且 +36 **大於** 1 才清旗、清秒、往 T+20 排 0。負體力在這之後先歸零。再按 +56 分支：',
                '',
                '* 開：+36 扣 `dt × T44`，+40 上限也扣 `dt × .2`，回 1。扣後可為負。',
                '* 關：v85(43) 仍按就回 3，不增加也不清 +80。沒按才累 +80，**大於** 1 才補一次 T+48、限於 T+40、清 +80，回 2；否則回 3。',
                '',
                '以下只跑此函式：+36=1、上限 2、鎖開、+56 關、補 .4、dt=.25。第 5 輪先問鎖才補，下輪才解；持續按住反而不補。',
                *table('43', '輪', '回值', '體力', '+68', '+80', '仍鎖'),
                *rest,
                '',
                '`47DBC0/47DB90` 對體力和上限分別除 10 乘 100，**不是**體力除上限的百分比。`step-rest` 的「耗盡」故意略過上層停用；正常次序見 [Space 與兩列](step-dash.md)。',
            ],
        ],
        check,
    )
