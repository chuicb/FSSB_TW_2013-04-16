"""C.v25: the callback reads the current pair and +1744. It does not receive the five action bytes."""

from itertools import product
from typing import NamedTuple

from block_apply import receive
from block_clips import MARKS
from block_prior import text
from block_probe import END, INSIDE, OUT, document
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census, slot, string
from passing_probe import CHAR, hx, indexed, slots
from pick_award import Possession, drain
from pick_notices import at, sweep
from pick_probe import BALL
from steal_event import State, apply

TABLES = {
    'block-notices': 'group no atom C1744 site set1904 clear2024 clearClockVA backup request siteVA useVectors mine1744 other1744 resetTarget retry grant clockK2',
    'block-record': 'atom value local kind F v89 try7034',
    'block-reaction': 'no value tail back mine new1744 otherPlays otherEnd other1744 reaction replace',
    'block-end': 'no C1744 moving C2079 group next via slot clear',
    'block-award': 'no value before phase B1347 point roles B1284 B1288 B1272 B1276 pending',
    'block-events': 'no list fifth step event current1744 site set1904 clearClockVA request roles B1284 B1288 B1272 B1276 pending after1744 try7034',
}
IN_NUMBERS = (10, 13, 18, 20)
REACTIONS = (10, 9, 13, 18, 19)
NAMES = {
    0x52F983: 'BlockStart',
    0x52F9BF: 'Block',
    0x52F9FB: 'BlockIn',
    0x52FA42: 'BlockOut',
    0x530082: 'BlockOk',
    0x5301C5: 'CatchIn',
}


class Effect(NamedTuple):
    site: int | None = None
    inside: bool = False
    erase: bool = False
    clear: int | None = None  # clear the opponent's clock here
    backup: bool = False
    queue: int | None = None
    issue: int | None = None  # 480650 for 2, 4D6650 for 1
    mine: int | None = None  # new C+1744, not the proposal
    other: int | None = None
    reset: bool = False
    retry: bool = False
    clock: int | None = None
    change: tuple | None = None  # own action
    plays: tuple = ()  # opponent changes, in order


def reactions(tail, back):
    """Value 2. Even 0 and 1 rejoin the last test against 2."""
    if tail == 2:
        return (34, 8), ((20, 32),)
    suffix = (20, 33 if back else 30)
    first = ((20, 33 if back else 30 + tail),) if tail in (0, 1) else ()
    return None, (*first, suffix)


def event(pair, name, value, *, found=True, tail=-1, back=False, k=2, matching=True):
    """6AEC off, stable partner search, +2024 initially set. None if an unchecked partner is needed."""
    if not matching:
        return Effect()
    g, n = pair
    if name == 'BlockOut':
        e = Effect(0x52FA7F)
        if value != 1:
            return e
        if not found:
            return None
        return e._replace(clear=0x50DE2E, queue=2, issue=0x50DE4E, plays=((35, 1),) if n in REACTIONS else ())
    if name not in ('BlockIn', 'CatchIn'):
        return Effect()
    catch = name == 'CatchIn'
    e = Effect(0x530206 if catch else 0x52FA38, True, value != 7 and found)
    if g == 19 and n in IN_NUMBERS and value in (2, 7):
        if not found:
            return None
        if value == 7:
            return e._replace(clear=0x4F48C7, mine=6, reset=True, retry=True, plays=((11, 143),))
        change, plays = reactions(tail, back)
        return e._replace(
            clear=0x4F465B, backup=True, queue=2, issue=0x4F4692, mine=6, reset=True, change=change, plays=plays
        )
    seconds = 24 if k == 2 else 20
    if pair == (19, 17) and value == 8 and found:
        return e._replace(
            clear=0x4F4BE9,
            queue=1,
            issue=0x4F4C31,
            other=6,
            reset=True,
            clock=seconds,
            plays=((20, 31 if tail == 1 else 30),),
        )
    if catch and value == 3 and found:
        return e._replace(clear=0x53026A, queue=1, issue=0x530282, clock=seconds)
    return e


def stats(name, value, local, kind, mode):
    """Only Game.v89; local denotes the result from 5813C0, not another F check."""
    pc = None
    if local and name in ('CatchIn', 'BlockIn') and value in (2, 7):
        if not mode:
            pc = 0x4F4431
        elif kind == 1 and (mode & 0x24 or mode == 128):
            pc = 0x4F447B
    if local and name == 'BlockOk' and kind == 1:
        if value in (3, 8):
            pc = 0x530144
        elif value == 1:
            pc = 0x5301BE
    return pc, pc is not None and mode in (0, 16, 128)


def finish(n, value, moving=False, run=1):
    """50E070 only. Group:number at the call, not a claim about the subsequent movement processor."""
    if n == 6:
        return 1, 19, 0x50E0A4, 99, False
    won = value in (3, 8)
    if moving:
        return 2, run if won else 25, 0x50E164 if won else 0x50E1CB, 108, True
    return 1, 1 if won else 19, 0x50E203 if won else 0x50E223, 99, True


def initial(state):
    require(state in (1, 3), 'C2 before or after release')
    return State(Possession(2, 7, state, 1), (2, 1 if state == 1 else 2, 2, 3, 3, 3), 0)


def effect(s, e, *, phase=1, protected=False):
    if e.backup:
        s = s._replace(ball=s.ball._replace(backup=s.ball.state))
    if e.queue == 2:
        s = s._replace(roles=(s.roles[0], 2, *s.roles[2:]))
    return apply(s, 7, e.queue, phase=phase, protected=protected)


def fields(s):
    b = s.ball
    return csv(s.roles), b.key, b.prev, b.state, b.backup, csv(b.pending)


def events(clip, n, value):
    """One clean +1744 write, no intervening character job or other player. Show before B drain."""
    value = receive(n, value).me
    s = initial(3)
    for i, tick in enumerate(sweep(clip)[1], 1):
        for name in tick.notices:
            if name not in MARKS:
                continue
            e = event((19, n), name, value)
            require(e.change is None, 'no 34:8 in this sweep')
            s = effect(s, e)
            out = value if e.mine is None else e.mine
            pc, sent = stats(name, value, True, 1, 0)
            yield (
                i,
                name,
                value,
                hx(e.site or pc),
                int(e.inside),
                hx(e.clear),
                e.queue,
                *fields(s),
                out,
                int(sent),
            )
            value = out
        for _, b in drain(s.ball):
            s = s._replace(ball=b)


def verify(c):
    slots(c, CHAR, {25: 0x52EF50, 79: 0x4D8360, 83: 0x4D44F0, 99: 0x49B900, 108: 0x4DB330})
    slots(c, BALL, {55: 0x47CC10, 56: 0x47CC40})
    slot(c, 'Game', 89, 0xA2C4B0)
    census(
        c,
        {INSIDE: (0x52FA38, 0x530206), OUT: (0x52FA7F,), END: (0x52F5C4,), 0x50DB00: (), 0xA1F4E0: (0x4F4908,)},
    )
    require(all(string(c, p) == name for p, name in NAMES.items()), 'C names')
    require(
        [indexed(c, 0x5346F4, n - 1, 0x534774) for n in (19, 20, 35)] == [0x52F5BE, 0x52F5BE, 0x52F6F8]
        and indexed(c, 0x52D794, 12, 0x52D7AC) == 0x52D505,
        'end and label tables',
    )
    instructions(
        c,
        {
            0x52EF9B: 'cmp eax, dword ptr [0x11ed7b0]',
            0x52F391: 'push 0x107f5d4',
            0x52F46F: 'je 0x52f779',
            0x52F506: 'mov byte ptr [ecx + 0x770], 0',
            0x52F525: 'sub ecx, 1',
            0x52F541: 'movzx eax, byte ptr [edx + 0x534774]',
            0x52F548: 'jmp dword ptr [eax*4 + 0x5346f4]',
            0x52F5C4: 'call 0x50e070',
            0x52F6FE: 'call 0x4dc080',
            0x52F9B8: 'je 0x52f9bf',
            0x52F9BA: 'jmp 0x5346b7',
            0x52F9F4: 'je 0x52f9fb',
            0x52F9F6: 'jmp 0x5346b7',
            0x52FA30: 'je 0x52fa42',
            0x52FA38: 'call 0x4f4300',
            0x52FA77: 'je 0x52fa89',
            0x52FA7F: 'call 0x50dc30',
            0x5300C3: 'cmp dword ptr [ecx + 0x6d0], 3',
            0x5300D2: 'cmp dword ptr [edx + 0x6d0], 8',
            0x530109: 'call 0x5813c0',
            0x530113: 'je 0x530146',
            0x53011B: 'cmp dword ptr [eax + 0x568], 1',
            0x530122: 'jne 0x530146',
            0x53013E: 'mov eax, dword ptr [edx + 0x164]',
            0x530144: 'call eax',
            0x53014E: 'cmp dword ptr [ecx + 0x6d0], 1',
            0x530155: 'jne 0x5301c0',
            0x530183: 'call 0x5813c0',
            0x53018D: 'je 0x5301c0',
            0x530195: 'cmp dword ptr [eax + 0x568], 1',
            0x53019C: 'jne 0x5301c0',
            0x5301B8: 'mov eax, dword ptr [edx + 0x164]',
            0x5301BE: 'call eax',
            0x530206: 'call 0x4f4300',
            0x530211: 'cmp dword ptr [edx + 0x6d0], 3',
            0x530218: 'jne 0x530373',
            0x530248: 'mov edx, dword ptr [ecx + 0x590]',
            0x530252: 'call 0x57b2b0',
            0x53025A: 'cmp dword ptr [ebp - 0x64], 0',
            0x53025E: 'je 0x530373',
            0x53026A: 'call 0x53a3d0',
            0x530275: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x530282: 'call 0x4d6650',
            0x53029A: 'call 0x52d4a0',
            0x53029F: 'mov dword ptr [0x11b604c], 0',
            0x53030B: 'push 3',
            0x53031B: 'call edx',
            0x530354: 'cmp dword ptr [ebp - 0x63f0], 2',
            0x53035D: 'mov dword ptr [0x1188620], 0x18',
            0x530369: 'mov dword ptr [0x1188620], 0x14',
        },
    )
    instructions(
        c,
        {
            0x4F4347: 'mov byte ptr [ecx + 0x770], 1',
            0x4F4354: 'mov eax, dword ptr [edx + 0x590]',
            0x4F435E: 'call 0x57b2b0',
            0x4F436C: 'cmp dword ptr [ecx + 0x6d0], 7',
            0x4F4373: 'je 0x4f4399',
            0x4F4375: 'cmp dword ptr [ebp - 0xc], 0',
            0x4F4379: 'je 0x4f4399',
            0x4F4381: 'movzx ecx, byte ptr [eax + 0x7e8]',
            0x4F438A: 'je 0x4f4399',
            0x4F4392: 'mov byte ptr [eax + 0x7e8], 0',
            0x4F439F: 'cmp dword ptr [ecx + 0x6d0], 2',
            0x4F43AE: 'cmp dword ptr [edx + 0x6d0], 7',
            0x4F43C5: 'call 0x5813c0',
            0x4F43CF: 'je 0x4f447d',
            0x4F4400: 'add eax, 0x1278',
            0x4F440B: 'cmp dword ptr [ecx + 0xc], 0',
            0x4F442B: 'mov eax, dword ptr [edx + 0x164]',
            0x4F4431: 'call eax',
            0x4F443B: 'and edx, 0x24',
            0x4F4443: 'cmp dword ptr [eax + 0xc], 0x80',
            0x4F4452: 'cmp dword ptr [ecx + 0x568], 1',
            0x4F4475: 'mov eax, dword ptr [edx + 0x164]',
            0x4F447B: 'call eax',
            0x4F45C4: 'cmp dword ptr [edx + 0x5dc], 0x13',
            0x4F45DE: 'cmp ecx, 0xa',
            0x4F45F0: 'cmp eax, 0xd',
            0x4F4602: 'cmp edx, 0x12',
            0x4F4614: 'cmp ecx, 0x14',
            0x4F4617: 'jne 0x4f4aeb',
            0x4F4623: 'cmp dword ptr [edx + 0x6d0], 2',
            0x4F462A: 'jne 0x4f487c',
            0x4F465B: 'call 0x53a3d0',
            0x4F4678: 'mov ecx, dword ptr [ecx + 0x4f8]',
            0x4F467E: 'mov dword ptr [eax + 0x4fc], ecx',
            0x4F4684: 'push 2',
            0x4F4692: 'call 0x480650',
            0x4F469D: 'add eax, 0x64c',
            0x4F46D1: 'mov eax, dword ptr [edx + 0xe0]',
            0x4F46D7: 'call eax',
            0x4F46DF: 'add ecx, 0x658',
            0x4F4714: 'mov eax, dword ptr [edx + 0xdc]',
            0x4F471A: 'call eax',
            0x4F4722: 'cmp dword ptr [ecx + 0x774], 0',
            0x4F4729: 'jne 0x4f4765',
            0x4F4731: 'cmp dword ptr [edx + 0x8b4], 0',
            0x4F473A: 'mov byte ptr [ebp - 0x1d], 0x21',
            0x4F4740: 'mov byte ptr [ebp - 0x1d], 0x1e',
            0x4F4749: 'push 0x14',
            0x4F4751: 'call 0x52cf00',
            0x4F475E: 'call 0x49da90',
            0x4F4763: 'jmp 0x4f47ac',
            0x4F476B: 'cmp dword ptr [eax + 0x774], 1',
            0x4F4772: 'jne 0x4f47ac',
            0x4F477A: 'cmp dword ptr [ecx + 0x8b4], 0',
            0x4F4783: 'mov byte ptr [ebp - 0x1d], 0x21',
            0x4F4789: 'mov byte ptr [ebp - 0x1d], 0x1f',
            0x4F479A: 'call 0x52cf00',
            0x4F47A7: 'call 0x49da90',
            0x4F47B2: 'cmp dword ptr [edx + 0x774], 2',
            0x4F47B9: 'jne 0x4f47f5',
            0x4F47BB: 'push 8',
            0x4F47BD: 'push 0x22',
            0x4F47C5: 'call 0x52cf00',
            0x4F47D2: 'call 0x49b460',
            0x4F47D7: 'push 0x20',
            0x4F47E1: 'call 0x52cf00',
            0x4F47EE: 'call 0x49da90',
            0x4F47F3: 'jmp 0x4f482d',
            0x4F47FB: 'cmp dword ptr [edx + 0x8b4], 0',
            0x4F4804: 'mov byte ptr [ebp - 0x1d], 0x21',
            0x4F480A: 'mov byte ptr [ebp - 0x1d], 0x1e',
            0x4F481B: 'call 0x52cf00',
            0x4F4828: 'call 0x49da90',
            0x4F482D: 'push 2',
            0x4F4835: 'call 0x53a4a0',
            0x4F4842: 'call 0x52d4a0',
            0x4F484D: 'mov dword ptr [ecx + 0x6d0], 6',
            0x4F485D: 'mov dword ptr [edx + 0x590], 0',
            0x4F486D: 'mov dword ptr [eax + 0x774], 0xffffffff',
            0x4F4882: 'cmp dword ptr [ecx + 0x6d0], 7',
            0x4F4889: 'jne 0x4f4ae6',
            0x4F48BC: 'call 0x52d4a0',
            0x4F48C7: 'call 0x53a3d0',
            0x4F48DC: 'call 0x581290',
            0x4F48E8: 'push 0x8f',
            0x4F48ED: 'push 0xb',
            0x4F4908: 'call 0xa1f4e0',
            0x4F4913: 'mov byte ptr [eax + 0x70e], 1',
            0x4F4920: 'add edx, 0x7f4',
            0x4F492C: 'add ecx, 0x4bc',
            0x4F494E: 'mov byte ptr [edx + 0x538], 1',
            0x4F4961: 'mov byte ptr [edx + 0x53b], 0',
            0x4F4974: 'mov byte ptr [edx + 0x53d], 0',
            0x4F4987: 'mov byte ptr [edx + 0x53c], 1',
            0x4F499A: 'mov byte ptr [edx + 0x543], 0',
            0x4F49E5: 'call 0x4814e0',
            0x4F49EA: 'push 0x8f',
            0x4F49EF: 'push 0xb',
            0x4F49F7: 'call 0x52cf00',
            0x4F4A0E: 'mov ecx, dword ptr [edx + 0x800]',
            0x4F4A14: 'mov dword ptr [eax + 0x550], ecx',
            0x4F4A2C: 'mov edx, dword ptr [eax + 0x804]',
            0x4F4A32: 'mov dword ptr [ecx + 0x554], edx',
            0x4F4A4A: 'mov eax, dword ptr [ecx + 0x808]',
            0x4F4A50: 'mov dword ptr [edx + 0x558], eax',
            0x4F4A62: 'mov dword ptr [eax + 0x55c], 2',
            0x4F4A74: 'call 0x49bdc0',
            0x4F4A7F: 'mov byte ptr [eax + 0x6c9], 1',
            0x4F4A8C: 'mov dword ptr [edx + 0x800], 0',
            0x4F4A9C: 'mov dword ptr [ecx + 0x804], 0',
            0x4F4AAC: 'mov dword ptr [eax + 0x808], 0',
            0x4F4ABC: 'mov dword ptr [ecx + 0x6d0], 6',
            0x4F4ACC: 'mov dword ptr [edx + 0x590], 0',
            0x4F4ADC: 'mov dword ptr [eax + 0x774], 0xffffffff',
        },
    )
    instructions(
        c,
        {
            0x4F4AF1: 'cmp dword ptr [ecx + 0x5dc], 0x13',
            0x4F4B0B: 'cmp eax, 0x11',
            0x4F4B1A: 'mov edx, dword ptr [ecx + 0x590]',
            0x4F4B24: 'call 0x57b2b0',
            0x4F4B32: 'cmp dword ptr [eax + 0x6d0], 8',
            0x4F4B39: 'jne 0x4f4d17',
            0x4F4B3F: 'cmp dword ptr [ebp - 0x24], 0',
            0x4F4B43: 'je 0x4f4d17',
            0x4F4B73: 'cmp dword ptr [eax + 0x774], 0',
            0x4F4B7C: 'push 0x1e',
            0x4F4B86: 'call 0x52cf00',
            0x4F4B93: 'call 0x49da90',
            0x4F4B98: 'jmp 0x4f4be3',
            0x4F4BA0: 'cmp dword ptr [eax + 0x774], 1',
            0x4F4BA9: 'push 0x1f',
            0x4F4BB3: 'call 0x52cf00',
            0x4F4BC0: 'call 0x49da90',
            0x4F4BC5: 'jmp 0x4f4be3',
            0x4F4BC7: 'push 0x1e',
            0x4F4BD1: 'call 0x52cf00',
            0x4F4BDE: 'call 0x49da90',
            0x4F4BE6: 'mov ecx, dword ptr [edx + 0x28]',
            0x4F4BE9: 'call 0x53a3d0',
            0x4F4BF1: 'mov ecx, dword ptr [eax + 0x28]',
            0x4F4BF4: 'mov dword ptr [ecx + 0x6d0], 6',
            0x4F4BFE: 'mov edx, dword ptr [ebp - 0x207c]',
            0x4F4C04: 'mov dword ptr [edx + 0x590], 0',
            0x4F4C14: 'mov dword ptr [eax + 0x774], 0xffffffff',
            0x4F4C31: 'call 0x4d6650',
            0x4F4C3E: 'call 0x52d4a0',
            0x4F4C43: 'mov dword ptr [0x11b604c], 0',
            0x4F4CAF: 'push 3',
            0x4F4CBF: 'call eax',
            0x4F4CEC: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4F4CF8: 'cmp dword ptr [ebp - 0x2078], 2',
            0x4F4D01: 'mov dword ptr [0x1188620], 0x18',
            0x4F4D0D: 'mov dword ptr [0x1188620], 0x14',
            0x50DC45: 'cmp dword ptr [eax + 0x6d0], 1',
            0x50DC4C: 'jne 0x50def6',
            0x50DC84: 'call 0x57b2b0',
            0x50DDB4: 'cmp ecx, 0xa',
            0x50DDC6: 'cmp eax, 9',
            0x50DDD8: 'cmp edx, 0xd',
            0x50DDEA: 'cmp ecx, 0x12',
            0x50DDFC: 'cmp eax, 0x13',
            0x50DDFF: 'jne 0x50de28',
            0x50DE01: 'push 1',
            0x50DE03: 'push 0x23',
            0x50DE0B: 'call 0x52cf00',
            0x50DE10: 'push 1',
            0x50DE20: 'mov eax, dword ptr [edx + 0x18c]',
            0x50DE26: 'call eax',
            0x50DE2E: 'call 0x53a3d0',
            0x50DE33: 'push 2',
            0x50DE3B: 'call 0x53a4a0',
            0x50DE40: 'push 2',
            0x50DE4E: 'call 0x480650',
            0x50DE59: 'add ecx, 0x64c',
            0x50DE8E: 'mov eax, dword ptr [edx + 0xe0]',
            0x50DE94: 'call eax',
            0x50DE9C: 'add ecx, 0x658',
            0x50DED1: 'mov eax, dword ptr [edx + 0xdc]',
            0x50DED7: 'call eax',
            0x50DEEC: 'call 0x52d4a0',
            0x50DEFC: 'cmp dword ptr [eax + 0x6d0], 3',
            0x50DF09: 'cmp dword ptr [0x11b6aec], 0',
            0x47CC4A: 'add eax, 0x430',
            0x47CC1A: 'add eax, 0x478',
        },
    )
    instructions(
        c,
        {
            0x4D68FC: 'call 0x53a4a0',
            0x4D6934: 'movzx edx, byte ptr [ecx + 0x543]',
            0x4D693D: 'jne 0x4d6a06',
            0x4D696B: 'call 0x57b3c0',
            0x4D6985: 'call 0x57b3e0',
            0x4D69C6: 'call 0x53a4a0',
            0x4D69D8: 'call 0x52d1a0',
            0x4D69EA: 'call 0x53a4a0',
            0x4D69FC: 'call 0x52d1a0',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A61: 'mov eax, dword ptr [eax + 0x504]',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x4D6A90: 'mov byte ptr [eax + 0x53f], 0',
            0x52D4DB: 'sub eax, 7',
            0x52D4F7: 'movzx edx, byte ptr [ecx + 0x52d7ac]',
            0x52D4FE: 'jmp dword ptr [edx*4 + 0x52d794]',
            0x52D505: 'mov dword ptr [ebp - 0x200c], 1',
            0x52D56D: 'call 0x49b2a0',
            0x52D5C0: 'call 0x49b2a0',
            0x52D5C7: 'push 4',
            0x52D5C9: 'push 6',
            0x52D5D1: 'call 0x49b2a0',
            0x52D771: 'push 0xb',
            0x52D781: 'call eax',
            0x53A3DC: 'fstp dword ptr [eax + 0x6bc]',
            0x53A3E7: 'fstp dword ptr [ecx + 0x6c0]',
            0x53A3F2: 'fstp dword ptr [edx + 0x6c4]',
            0x53A3FB: 'mov byte ptr [eax + 0x6c8], 0',
            0x53A405: 'mov byte ptr [ecx + 0x6c9], 0',
            0x53A40F: 'mov byte ptr [edx + 0x6ca], 0',
            0x53A419: 'mov byte ptr [eax + 0x830], 0',
            0x53A423: 'mov byte ptr [ecx + 0x831], 0',
            0x53A42F: 'fstp dword ptr [edx + 0x724]',
            0x53A43A: 'fstp dword ptr [eax + 0x6b8]',
            0xA1F515: 'push 0x4db',
            0xA1F537: 'call 0xc6f680',
            0xA1F547: 'call 0xc6f680',
            0xA1F557: 'call 0xc6f680',
            0xA1F56B: 'call 0xa1a8d0',
            0xA2C4F8: 'add ecx, 0x1278',
            0xA2C504: 'cmp dword ptr [edx + 0xc], 0',
            0xA2C50D: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA2C516: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA2C51F: 'jmp 0xa2c5d4',
            0xA2C52A: 'call 0xa3e120',
            0xA2C52F: 'mov word ptr [ebp - 0x2018], ax',
            0xA2C55A: 'push 2',
            0xA2C59B: 'push 0x1b7a',
            0xA2C5A0: 'call 0xc6e600',
            0xA2C5AB: 'cmp dword ptr [ebp - 0xc], 0',
            0xA2C5AF: 'jne 0xa2c5ba',
            0xA2C5B1: 'cmp dword ptr [ebp - 0x2014], 0',
            0xA2C5B8: 'je 0xa2c5d4',
            0xA2C5C2: 'push 0x1b7a',
            0xA2C5C7: 'push 0x7d76',
            0xA2C5CC: 'call 0xc6e650',
        },
    )
    instructions(
        c,
        {
            0x50E07C: 'movzx ecx, byte ptr [eax + 0x5e5]',
            0x50E083: 'cmp ecx, 6',
            0x50E086: 'jne 0x50e0ab',
            0x50E088: 'push 0x13',
            0x50E08A: 'push 1',
            0x50E08F: 'call 0x52cf00',
            0x50E0A4: 'call edx',
            0x50E0A6: 'jmp 0x50e257',
            0x50E0BE: 'mov eax, dword ptr [edx + 0x14c]',
            0x50E0C4: 'call eax',
            0x50E0CB: 'je 0x50e1cf',
            0x50E0D4: 'cmp dword ptr [edx + 0x6d0], 3',
            0x50E0E0: 'cmp dword ptr [eax + 0x6d0], 8',
            0x50E103: 'call eax',
            0x50E105: 'push 3',
            0x50E10A: 'call 0x541dc0',
            0x50E118: 'call 0x52cf00',
            0x50E122: 'call 0x541dc0',
            0x50E164: 'call edx',
            0x50E184: 'push 0x19',
            0x50E18B: 'call 0x52cf00',
            0x50E1CB: 'call eax',
            0x50E1D2: 'cmp dword ptr [ecx + 0x6d0], 3',
            0x50E1DE: 'cmp dword ptr [edx + 0x6d0], 8',
            0x50E1E7: 'push 1',
            0x50E1EE: 'call 0x52cf00',
            0x50E203: 'call eax',
            0x50E207: 'push 0x13',
            0x50E20E: 'call 0x52cf00',
            0x50E223: 'call eax',
            0x50E22A: 'fstp dword ptr [ecx + 0x734]',
            0x50E233: 'mov dword ptr [edx + 0x6d0], 0',
            0x50E240: 'mov dword ptr [eax + 0x894], 0',
            0x50E24D: 'mov dword ptr [ecx + 0x8b4], 0',
            0x541DC7: 'cmp dword ptr [ebp + 8], 2',
            0x541DDD: 'mov al, byte ptr [ecx + 0x81f]',
        },
    )
    witnesses(
        c,
        {
            239743: '*(_BYTE *)(a1 + 1904) = 0;',
            239916: 'v142 = sub_B323E0(&v214, "BlockIn");',
            239919: 'sub_4F4300(a1);',
            239926: 'sub_50DC30(a1);',
            240055: 'v133 = sub_B323E0(&v197, "BlockOk");',
            240062: 'RD))(**(_DWORD **)(a1 + 1484) + 356))(*(_DWORD *)(a1 + 1484));',
            240068: 'RD))(**(_DWORD **)(a1 + 1484) + 356))(*(_DWORD *)(a1 + 1484));',
            240076: 'sub_4F4300(a1);',
            240077: 'if ( *(_DWORD *)(a1 + 1744) == 3 )',
            240083: 'sub_53A3D0(*(_DWORD *)(v333 + 40));',
            240084: 'sub_4D6650(a1, *(_DWORD **)(a1 + 1256));',
            240086: 'dword_11B604C = 0;',
            240099: 'dword_1188620 = 24;',
            214545: '*(_BYTE *)(this + 1904) = 1;',
            214548: 'if ( *(_DWORD *)(this + 1744) != 7 && v18 != 0 )',
            214554: '*(_BYTE *)(v1 + 2024) = 0;',
            214568: '(**(_DWORD **)(this + 1484) + 356))(*(_DWORD *)(this + 1484));',
            214615: 'if ( *(_DWORD *)(this + 1500) == 19',
            214625: 'sub_53A3D0(*(_DWORD *)(v18 + 40));',
            214626: ' 1488) + 1276) = *(_DWORD *)(*(_DWORD *)(this + 1488) + 1272);',
            214627: 'sub_480650(*(int **)(this + 1488), 2);',
            214645: 'sub_52CF00(this, 34, 8);',
            214656: 'sub_52CF00(*(_DWORD *)(v18 + 40), 20, v13);',
            214661: '*(_DWORD *)(this + 1744) = 6;',
            214680: 'sub_52CF00(*(_DWORD *)(v18 + 40), 20, v13);',
            214682: 'goto LABEL_47;',
            214689: 'sub_53A3D0(*(_DWORD *)(v18 + 40));',
            214691: 'sub_A1F4E0(*(_DWORD ***)(this + 1484), *(_DWORD *)(this + 1424), 11, 143);',
            214698: '*(_BYTE *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1336) = 1;',
            214700: '*(_BYTE *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1341) = 0;',
            214708: 'sub_52CF00(*(_DWORD *)(v18 + 40), 11, 143);',
            214709: ') + 1488) + 1360) = *(_DWORD *)(*(_DWORD *)(v18 + 40) + 2048);',
            214714: '*(_BYTE *)(*(_DWORD *)(v18 + 40) + 1737) = 1;',
            214718: '*(_DWORD *)(this + 1744) = 6;',
            214731: 'if ( *(_DWORD *)(this + 1744) == 8 && v12 != 0 )',
            214748: 'sub_53A3D0(*(_DWORD *)(v12 + 40));',
            214749: '*(_DWORD *)(*(_DWORD *)(v12 + 40) + 1744) = 6;',
            214752: 'sub_4D6650(this, *(_DWORD **)(this + 1256));',
            214760: 'dword_1188620 = 24;',
            224666: 'if ( *(_DWORD *)(this + 1744) == 1 )',
            224703: 'sub_52CF00(*(_DWORD *)(v20 + 40), 35, 1);',
            224706: 'sub_53A3D0(*(_DWORD *)(v20 + 40));',
            224708: 'sub_480650(*(int **)(this + 1488), 2);',
            224719: 'LOBYTE(v4) = sub_52D4A0(this, *(_DWORD *)(this + 1500));',
            224781: 'if ( *(_BYTE *)(this + 1509) == 6 )',
            224795: 'sub_52CF00(this, 2, v2);',
            224824: 'sub_52CF00(this, 1, 1);',
            224833: '*(_DWORD *)(this + 1744) = 0;',
            244570: '*(float *)(this + 1724) = 0.0;',
            244574: '*(_BYTE *)(this + 1737) = 0;',
            244578: '*(float *)(this + 1828) = 0.0;',
            202016: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1488) + 1347) == 0 )',
            202035: 'sub_480650(*(int **)(this + 1488), 1);',
            202039: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1284) = *Src;',
            238612: 'Src = 1;',
            238625: 'sub_49B2A0((_DWORD *)this, 6, 4, 0);',
            822333: 'CPacketComposer::possible_ctor_or_dtor_0(v6, 1243);',
            827616: ', *(_DWORD *)(v8 + 12) == 16) || *(_DWORD *)(v8 + 12) == 128 )',
            827622: 'result = sub_C6E600(7034, (char *)&v6 - (char *)&v5, &v5);',
        },
    )


def report(c, motions, clips20, record, check):
    verify(c)
    for g, n in [(19, n) for n in range(1, 21)] + [(1, 19), (20, 17)]:
        for atom, v in product(NAMES.values(), range(9)):
            e = event((g, n), atom, v)
            pc, _ = stats(atom, v, True, 1, 0)
            record(
                'block-notices',
                g,
                n,
                atom,
                v,
                hx(e.site or pc),
                int(e.inside),
                int(e.erase),
                hx(e.clear),
                int(e.backup),
                e.queue,
                hx(e.issue),
                int(e.queue == 2),
                e.mine,
                e.other,
                int(e.reset),
                int(e.retry),
                int(e.queue == 1),
                e.clock,
            )
    for atom, v, local, kind, f in product(MARKS, range(9), range(2), range(2), (0, 4, 16, 32, 128)):
        pc, sent = stats(atom, v, local, kind, f)
        record('block-record', atom, v, local, kind, f, hx(pc), int(sent))
    for n, v, tail, back in product(range(1, 21), (1, 2, 7, 8), (-1, 0, 1, 2), range(2)):
        atom = {1: 'BlockOut', 8: 'CatchIn'}.get(v, 'BlockIn')
        q = event((19, n), atom, v, tail=tail, back=back)
        last = q.plays[-1] if q.plays else None
        record(
            'block-reaction',
            n,
            v,
            tail,
            back,
            text(q.change) if q.change else '',
            q.mine,
            csv(map(text, q.plays)),
            text(last) if last else '',
            q.other,
            motions[last][0].name if last else '',
            int(q.reset),
        )
    for n, v, move in product(range(1, 21), range(9), range(2)):
        g, y, pc, i, clear = finish(n, v, move, 7)
        record('block-end', n, v, move, 7, g, y, hx(pc), i, int(clear))
    grid = table('號', '當時值', '在何處清投者鐘', '改投者', '球待辦', '授球點', '本／對 +1744 新寫')
    for n, v in ((8, 1), (9, 1), (10, 2), (10, 7), (4, 3), (17, 8)):
        atom = {1: 'BlockOut', 3: 'CatchIn', 8: 'CatchIn'}.get(v, 'BlockIn')
        q = event((19, n), atom, v, tail=1)
        require(q.clear is not None, 'one clear each')
        grid.append(
            row(
                n,
                v,
                atom + ' ' + hx(q.clear),
                csv(map(text, q.plays)) or '—',
                q.queue or '—',
                hx(q.issue) if q.queue == 1 else '—',
                f'{q.mine or "—"}／{q.other or "—"}',
            )
        )
        for b, phase, flag in product((1, 3), (1, 9), range(2)):
            old = initial(b)
            s = effect(old, q, phase=phase, protected=flag)
            later = list(drain(s.ball))
            after = s._replace(ball=later[0][1]) if later else s
            for label, t in (('前', old), ('通知', s), ('球', after)):
                record('block-award', n, v, b, phase, flag, label, *fields(t))
    for (n, tag), clip in clips20.logic.items():
        require((at(sweep(clip)[1], 'CatchIn') is not None) == (n in (4, 17)), 'catch cues')
        for v in (0, 1, 2, 3, 5, 7, 8):
            for args in events(clip, n, v):
                record('block-events', n, tag, v, *args)
    document(
        'notices',
        'BlockIn、BlockOut、CatchIn、BlockOk，哪個改球權？',
        [
            [
                '`C.v25 → 52EF50`。先對通知類型；下表只給真的送達名字。組 19，兩人都在，6AEC 關，K=2，尾欄 1、+2228 零。**看當下** +1744、組號和 +1424 指的人，不是再拿 `1008` 或 J 來看。— 是沒寫。',
                *grid,
            ],
            [
                '## 兩個不同的 6',
                '',
                '* `BlockIn` 的 `52FA38`、`CatchIn` 的 `530206` 都先進 `4F4300`，置本人的 +1904。不是 7 且找到對手、對手 +2024 非零就清，**連值 0 都有這個測試**。這還不是清出手鐘。`BlockStart` 和 `Block` 兩個名字直接跳到末尾。',
                '* **1** 等到 `BlockOut → 50DC30`。號 9/10/13/18/19 先令對手 `35:1`、v99(1)。都清對手鐘、寫對手角色 2、排 2、抄兩向量、`52D4A0`。這一路沒有順手把本人 +1744 清成 0。`50DB00` 有相近指令，但沒有查到直接呼入，**不是** `52FA7F` 的目標。',
                '* 組 19 的 **10/13/18/20**、值 **2**，`4F4300` 內清對手鐘，先抄 B+1272 到 +1276 才排 2、抄兩向量。尾 0/1 在 +2228 零時先改對手 `20:30/31`；**兩者還會再改 `20:30`**（`4F4763/4F47AC` 合流後重比 2）。+2228 非零兩次都用 `20:33`。尾 2 本人 `34:8`、對手 `20:32`；其餘只走最後一次。改對手角色 2，最後**本人** +1744=6，+1424=0，+1908=−1。',
                '* 同四號、值 **7**：清鐘後改對手 `11:143`；`581290` 通過可另交 1243。對手 +2036 抄往 +1212，+2048/52/56 抄往 B+1360/64/68 後清掉，B+1372=2，+1336/39/41/40/47 寫 1/0/0/1/0；對手 +1737 再開。本人三欄同上。**不是排 2，也沒直接授 7**。這裡不預判這次改投結果。',
                '* **17 且值 8**：有對手則改 `20:31`（尾非 1 用 `20:30`），清其鐘、改**對方** +1744=6，本人 +1424=0、+1908=−1，但 +1744 仍是 8。`4F4C31 → 4D6650`。**值 3** 在 `CatchIn` 返回後 `530211` 重看，按 +1424 找到才清鐘、`530282 → 4D6650`，不要求現號 4。兩路都 `52D4A0`、清 604C、交 UI 3、1188620 寫 24（K 非 2 為 20）。',
            ],
            [
                '## 通知後還要等 B',
                '',
                '`53A3D0` 清投者 C+1724/28/32、+1736/37/38、+2096/97、+1828、+1720。排 2 兩路用 **B.v56** 寫 B+1072（本人的 C+1612）、**B.v55** 寫 B+1144（+1624）。[排 1](pick-award.md)由 `4D6650` 置本人角色 1；B+1347 零才逐員改其他角色與清待播。先排 1，階段非 9 才抄前鍵換新鍵。**這些通知沒有直接寫 B+1272。**',
                '',
                '`block-award` 同[球員序](board-touch.md) 1,2,3,6,7,8，初鍵 2/7，備份 1；「球」只消化本次待辦。`block-events` 用實際 C 段推 .125（有舊段），另給球 3，角色 2,2,2,3,3,3，逐鍵列 **B 更新前**，各步末消化待辦。尾 −1，當步其他人與提案不插手。針對套用值的對照，不要求每種組合都有提案來源。',
            ],
            [
                '## 紀錄與片尾',
                '',
                '* `BlockOk` 不排球。1/3/8，`5813C0` 過且 +1384=1 才呼 L.v89。2/7 反而在 `4F4300` 先問本機，F=0 或 ((F&24h 非零或 F=128) 且 +1384=1) 呼 v89。Game `A2C4B0` 內又限 F=0/16/128 才準備 [7034](primary-send.md) 的 2 byte 臂。`block-record` 把本機結果當參數；到 `C6E600` 不等於送達。`52D4A0(19)` 另給 6:4 和 UI 11、類 1。',
                '* 片尾名字分流通過，先清 +1904，現組 19、20 都到 `52F5C4 → 50E070`。6 號直接 `1:19`、v99(1)，**跳過清欄**。其餘依 +1744 是否 3/8，無方向改 `1:1` 或 `1:19`；有方向則組 2 搭 `541DC0(3)` 的 +2079（例 7）或 25 進 v108。末尾清 +1844、+1744、+2196、+2228。組 35 走 `52F6FE → 4DC080`，不是這條尾巴。',
            ],
        ],
        check,
    )
