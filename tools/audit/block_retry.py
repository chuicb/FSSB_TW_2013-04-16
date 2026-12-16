"""A 7 is not a deflection. Follow 1242 into C2, then 11:143 and the distinct Host-only 1243 reset."""

import re
from itertools import product
from typing import NamedTuple

import court_queue as cq
import peer
from block_contact import contact, trial
from block_host import Host, accept
from block_probe import document
from block_range import FRONT
from block_start import TOKEN
from board_origin import keyframe
from client import instructions, require, row, table
from client import single as f
from creation_ui import csv, witnesses
from jumper_draw import compare, limits
from jumper_origin import UNIT, sector, world
from jumper_pool import choose, lookup
from jumper_release import Clock, notify, tick
from opening_probe import census, string
from passing_filter import test as local_test
from passing_probe import hx, indexed
from passing_relay import calls, host_fields
from passing_timing import LISTS
from pick_notices import at, sweep
from pick_relay import coordinates
from solutions import SET, manifest
from steal_clips import candidates
from steal_probe import number
from step_probe import reals
from step_spatial import ZERO, fmt

TABLES = {
    'block-1242': 'short n type source txVA hostRead name hostWrite rxVA storeLine C',
    'block-reshoot': 'list d p84 p88 add short odd raw position origin143 aim sector h token index listName chosenT',
    'block-divert': 'list result no S install mark at value clear2024 copy new2024 new2048 new2052 new2056 B1360 B1364 B1368 branch',
    'block-ready': 'list result order atIn arrival before2024 before2048 C1212 B1360 B1364 B1368 B1372 T C1724 release due late2024 late2048 stop',
    'block-retry': 'list result order step action C2024 C2048 C2052 C2056 B1360 B1364 B1368 C1737 C1738 C1828 C1724 probe expired',
    'block-1243': 'M104 found L128 stored1242 emit1243 key group no skips H120 H124 H128 H100 H101 H116 H232 N2credit N7mark flag65C0',
}
TX = 0xA1F1B0
HOST = 0xA4D190
RX = 0xA1F390
RESET = 0xA4D450
# Order is the order of calls in each 1242 branch, not the order of C stores.
FIELDS = (
    (2, '鍵', 2, 0, None),
    (3, '組', 3, 0, 2028),
    (4, '號', 4, 0, 2032),
    (5, 'X', 5, 0, 2036),
    (7, 'Z', 5, 2, 2044),
    (8, '值', 6, 0, 2048),
    (9, '區', 7, 0, 2052),
    (10, '序', 8, 0, 2056),
)


def fields(c, short):
    kinds = 'bbbwwibb' if short else 'bbbffibb'
    sites = []
    for fn, tags in ((TX, peer.WRITE), (HOST, peer.READ), (HOST, peer.WRITE), (RX, peer.READ)):
        a = calls(c, fn, short, tags)
        require(''.join(tags[t] for _, t in a) == kinds, '1242 types')
        sites.append([hx(pc) for pc, _ in a])
    before, after = host_fields(cq.mode_lines(c, HOST, short))
    tx = cq.writes(cq.mode_lines(c, TX, short))
    rx = list(cq.outputs(cq.mode_lines(c, RX, short)))
    for i, (layout, k, t, b, a, r) in enumerate(zip(FIELDS, kinds, tx, before, after, rx[:-1], strict=True)):
        arg, name, out, part, offset = layout
        require(
            t[:2] == (k, f'a{arg}') and b.kind == k and a.name == b.name and r[:3] == (k, f'a{out}', part),
            '1242 field',
        )
        yield i + 1, k, name, sites[0][i], sites[1][i], b.name, sites[2][i], sites[3][i], r[-1], offset
    require(rx[-1][:3] == ('zero', 'a5', 1), 'restore Y')
    yield None, 'zero', '補零Y', '', '', '', '', '', rx[-1][-1], 2040


def exceptions(c):
    numbers = [int(x) for x in re.findall(r'v7 != (\d+)', ' '.join(c.lines[841649:841692]))]
    seq = [(op, s) for p, op, s in c.asm(RESET) if 0xA4D491 <= p < 0xA4D692]
    require(numbers == cq.reset_exceptions(c) and len(seq) == 3 * len(numbers) == 126, 'same 42 exceptions')
    for i, n in enumerate(numbers):
        load, check, jump = seq[i * 3 : i * 3 + 3]
        reg = load[1].split(',')[0]
        require(
            load == ('movzx', f'{reg}, byte ptr [ebp - 2]')
            and check[0] == 'cmp'
            and check[1].startswith(reg + ', ')
            and int(check[1].split(', ')[1], 0) == n
            and jump == (('je', '0xa4d692') if i < 41 else ('jne', '0xa4d697')),
            '1243 exception arm',
        )
    return frozenset(numbers)


def reset(h, key, pair, skip):
    """Projection only. H+108 is always cleared; H+116, H+188 and all +296 are not reset here."""
    if pair[0] == 11 and pair[1] in skip:
        return h
    nodes = tuple(n._replace(credit=0) if key and n.key == key else n for n in h.nodes)
    return h._replace(nodes=nodes, h120=0, h124=0, h128=0, h232=0, h100=0, h101=0, flag=3)


def chance(d, p84=40, p88=40, add=0):
    """4BA570 then 500DBE. Its third argument is the stored XZ radius, not C's literal 100."""
    d = f(d)
    a = f(p84) * f(0.19) + f(83.1)
    b = f(p88) * f(0.067) + f(77.33)
    return f(f(((2 - d) * a + d * b) / 2 + f(add)) * f(0.8))


class Ready(NamedTuple):
    position: tuple = ZERO
    token: int = 0
    sector: int = 0
    index: int = 0
    marked: bool = False

    @property
    def key(self):
        return self.token, self.sector, self.index


def store(old, incoming, phase=1, found=True):
    """Game read followed by 50CE50. This is not the Game.v14 queue."""
    return incoming._replace(marked=True) if phase == 1 and found else old


def intercept(old, effect):
    """Stop at the deciding In. The erase path only changes +2024, not the three stored integers."""
    require(effect.inside, 'one deciding In')
    if effect.retry:
        return take(old)
    return None, old._replace(marked=False) if effect.erase else old


def take(old):
    # The 7 case skips the +2024 test at 4F4373. Even the unmarked test fixture supplies three integers.
    return old.key, old._replace(token=0, sector=0, index=0)


class Frame(NamedTuple):
    step: int
    action: str
    saved: Ready
    key: tuple
    clock: Clock
    probe: float | None
    expired: bool
    stop: bool


def again(book, old, new, j, shoot, arrival):
    """2 first. A possible 1242 read is placed before the two C updates. Stop at the first clock decision."""
    saved = old
    clock = Clock()
    for step in range(j, j + 32):
        actions = []
        if arrival == step or step == j and arrival is not None and arrival < j:
            saved = store(saved, new)
            actions.append('已備' if arrival < j else '寫入')
        if step == j:
            key, saved = take(saved)
            value, n, i = key
            solution = lookup(book, n, value, i)
            require(solution is not None, 'given valid three fields')
            limit = f(f(solution.duration) + f(0.1))
            actions.append('改投')
            yield Frame(step, csv(actions), saved, key, clock, None, False, False)
            continue
        if step == j + shoot:
            clock = notify(clock, limit)
            saved = saved._replace(marked=False)
            actions.append('離手')
        clock, probe, due = tick(clock, 0.125)
        stop = due and saved.marked
        if due:
            actions.append('先退' if stop else '往下')
            saved = saved._replace(marked=False)
        yield Frame(step, csv(actions), saved, key, clock, probe, due, stop)
        if due:
            return
    raise ValueError('example did not expire')


def aim(grid, origin):
    # C7.v32 precedes the C+1212 change. It has not run again before 500EA1.
    marker = world(FRONT, 49152, UNIT, origin)
    return marker, sector(grid, marker, True).index


def verify(c, route):
    census(
        c,
        {
            TX: (0x500F94,),
            HOST: (0xA4C47A,),
            RX: (0x97BBF5, 0x98BD2E, 0xA2761B),
            0x50CE50: (0x97BC7D, 0x98BDB6, 0xA276A3),
            0xA1F4E0: (0x4F4908,),
            RESET: (0xA4C48E,),
        },
    )
    require(not {6, 143}.intersection(route.mapping), 'no 43E160 entry')
    require(
        indexed(c, 0x444E54, 142) == 0x441AE2 and indexed(c, 0x539F60, 141, 0x539F8C) == 0x537672,
        '11:143',
    )
    require(string(c, 0x441AE2) == 'B_BLOCKED_JUMPSHOT_SHORT_2', '143 literal')
    require(string(c, 0x500E2C) == 'ShootOut' and string(c, 0x500E55) == 'ORIGIN', '143 origin')
    instructions(
        c,
        {
            0x500D8B: 'mov edx, dword ptr [ebp - 0x80]',
            0x4BA5B0: 'fadd dword ptr [ebp + 0x14]',
            0x4BA5B3: 'fstp dword ptr [ebp - 4]',
            0x4BA5B6: 'fld dword ptr [ebp - 4]',
            0x4F4354: 'mov eax, dword ptr [edx + 0x590]',
            0x4F435E: 'call 0x57b2b0',
            0x4F48D2: 'mov eax, dword ptr [edx + 0x590]',
            0x4F48F5: 'mov eax, dword ptr [edx + 0x590]',
            0x4F4902: 'mov ecx, dword ptr [ecx + 0x5cc]',
            0x4F490D: 'mov edx, dword ptr [ebp - 0xc]',
            0x53A405: 'mov byte ptr [ecx + 0x6c9], 0',
            0x53A40F: 'mov byte ptr [edx + 0x6ca], 0',
            0x53A42F: 'fstp dword ptr [edx + 0x724]',
        },
    )
    witnesses(
        c,
        {
            219356: 'v203 = v2;',
            214701: '*(_BYTE *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1340) = 1;',
            214702: '*(_BYTE *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1347) = 0;',
            214707: 'sub_4814E0(*(_DWORD ***)(this + 1488), 0);',
            214708: 'sub_52CF00(*(_DWORD *)(v18 + 40), 11, 143);',
            214718: '*(_DWORD *)(this + 1744) = 6;',
            214719: '*(_DWORD *)(this + 1424) = 0;',
            281778: 'if ( dword_11B69A8 != 0 && sub_A01000(dword_11B5ED8) == 2 )',
            281781: 'v4 = sub_57B2B0((_DWORD *)this, a2);',
            281784: 'if ( v5 == 128 || v5 == 16 )',
            281786: 'if ( *(_BYTE *)(this + 136) != 0 )',
            281787: 'return *(_DWORD *)(*(_DWORD *)(v4 + 40) + 1384) == 0',
            281788: '*(_DWORD *)(v4 + 40) + 1384) == 1 && *(_BYTE *)(v4 + 944) != 0',
            281793: 'else if ( (v5 & 0x27) != 0 )',
            281795: ' 40) + 1384) == 0 || *(_DWORD *)(this + 104) == *(_DWORD *)v4;',
        },
    )
    instructions(
        c,
        {
            0x500BB0: 'mov eax, dword ptr [edx + 0x80]',
            0x500BB6: 'call eax',
            0x500C0D: 'add esi, 0x4bc',
            0x500C35: 'mov ecx, dword ptr [ebp + 8]',
            0x500C38: 'mov ecx, dword ptr [ecx + 0x28]',
            0x500C3B: 'call 0x534dc0',
            0x500C42: 'mov dword ptr [esi], edx',
            0x500C62: 'je 0x500d0b',
            0x500CEB: 'call 0x534dc0',
            0x500D0B: 'fld dword ptr [0x107cf10]',
            0x500D2C: 'mov eax, dword ptr [edx + 0x8c]',
            0x500D32: 'call eax',
            0x500D5F: 'add ecx, 0x164',
            0x500D80: 'call 0x53a560',
            0x500D85: 'fstp dword ptr [ebp - 0xcc]',
            0x500D8F: 'fld dword ptr [edx + 0xe0]',
            0x500D99: 'fld dword ptr [ebp - 0xcc]',
            0x500DA5: 'fild dword ptr [eax + 0x58]',
            0x500DAF: 'fild dword ptr [ecx + 0x54]',
            0x500DB6: 'call 0x4ba570',
            0x500DD7: 'mov ecx, dword ptr [edx + 0x28]',
            0x500DDA: 'call 0x4c8f20',
            0x500DEE: 'je 0x500e0a',
            0x500DFC: 'mov eax, dword ptr [edx + 0x560]',
            0x500E0A: 'mov dword ptr [ebp - 0xd8], 0',
            0x500E8D: 'push 0x8f',
            0x500E92: 'push 0xb',
            0x500E9B: 'mov ecx, dword ptr [ebp - 0x3f4]',
            0x500EA1: 'call 0x534dc0',
            0x500ED1: 'mov ecx, dword ptr [eax + 0x62c]',
            0x500EDE: 'call 0x540830',
            0x500F0A: 'lea edx, [ebp - 0xd4]',
            0x500F11: 'lea eax, [ebp - 0xfc]',
            0x500F35: 'call eax',
            0x500F39: 'call 0x553d10',
            0x500F3E: 'mov ecx, dword ptr [ebp - 0xd4]',
            0x500F45: 'mov edx, dword ptr [ebp - 0xfc]',
            0x500F4C: 'mov eax, dword ptr [ebp - 0xd8]',
            0x500F59: 'add ecx, 0x4bc',
            0x500F74: 'push 0x8f',
            0x500F79: 'push 0xb',
            0x500F81: 'mov eax, dword ptr [edx + 0x590]',
            0x500F94: 'call 0xa1f1b0',
            0x501075: 'mov eax, dword ptr [edx + 0x74]',
            0x501078: 'call eax',
            0xA1F1E5: 'push 0x4da',
            0xA1F291: 'mov edx, dword ptr [ebp + 0x20]',
            0xA1F2A0: 'movzx eax, byte ptr [ebp + 0x24]',
            0xA1F2B0: 'movzx ecx, byte ptr [ebp + 0x28]',
            0xA1F319: 'mov edx, dword ptr [ebp + 0x20]',
            0xA1F328: 'movzx eax, byte ptr [ebp + 0x24]',
            0xA1F338: 'movzx ecx, byte ptr [ebp + 0x28]',
            0xA1F357: 'call 0xa1a8d0',
            0xA4D415: 'call 0xa57890',
            0xA1F4AB: 'fstp dword ptr [edx + 4]',
            0xA1F4BB: 'mov eax, dword ptr [ebp + 0x20]',
            0xA1F4C4: 'mov edx, dword ptr [ebp + 0x24]',
            0xA275E0: 'lea ecx, [ebp - 0x60e0]',
            0xA275E7: 'lea edx, [ebp - 0x60fc]',
            0xA275EE: 'lea eax, [ebp - 0x60e4]',
            0xA275F5: 'lea ecx, [ebp - 0x60f8]',
            0xA275FC: 'lea edx, [ebp - 0x60e5]',
            0xA27603: 'lea eax, [ebp - 0x60ec]',
            0xA2760A: 'lea ecx, [ebp - 0x6100]',
            0xA2761B: 'call 0xa1f390',
            0xA27626: 'cmp dword ptr [eax + 0x80], 1',
            0xA2762D: 'je 0xa27634',
            0xA2763E: 'call 0x57b2b0',
            0xA27649: 'cmp dword ptr [ebp - 0x60dc], 0',
            0xA27650: 'jne 0xa27657',
            0xA27657: 'mov edx, dword ptr [ebp - 0x60e0]',
            0xA2765E: 'mov eax, dword ptr [ebp - 0x60fc]',
            0xA27665: 'mov ecx, dword ptr [ebp - 0x60e4]',
            0xA27671: 'mov eax, dword ptr [ebp - 0x60f8]',
            0xA27679: 'mov ecx, dword ptr [ebp - 0x60f4]',
            0xA27682: 'mov eax, dword ptr [ebp - 0x60f0]',
            0xA2768B: 'movzx ecx, byte ptr [ebp - 0x60e5]',
            0xA27693: 'mov edx, dword ptr [ebp - 0x60ec]',
            0xA276A0: 'mov ecx, dword ptr [eax + 0x28]',
            0xA276A3: 'call 0x50ce50',
            0xA276A8: 'jmp 0xa27b5d',
            0x50CE5A: 'mov byte ptr [eax + 0x7e8], 1',
            0x50CE67: 'mov dword ptr [ecx + 0x7ec], edx',
            0x50CE73: 'mov byte ptr [eax + 0x7f0], cl',
            0x50CE7C: 'add edx, 0x7f4',
            0x50CE85: 'mov dword ptr [edx], eax',
            0x50CE8A: 'mov dword ptr [edx + 4], ecx',
            0x50CE90: 'mov dword ptr [edx + 8], eax',
            0x50CE99: 'mov dword ptr [ecx + 0x800], edx',
            0x50CEA2: 'mov ecx, dword ptr [ebp + 0x20]',
            0x50CEAE: 'mov eax, dword ptr [ebp + 0x24]',
            0x4F436C: 'cmp dword ptr [ecx + 0x6d0], 7',
            0x4F4373: 'je 0x4f4399',
            0x4F4381: 'movzx ecx, byte ptr [eax + 0x7e8]',
            0x4F4392: 'mov byte ptr [eax + 0x7e8], 0',
            0x4F48C7: 'call 0x53a3d0',
            0x4F48DC: 'call 0x581290',
            0x4F48E6: 'je 0x4f490d',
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
            0x4F49EA: 'push 0x8f',
            0x4F49F7: 'call 0x52cf00',
            0x4F4A0E: 'mov ecx, dword ptr [edx + 0x800]',
            0x4F4A14: 'mov dword ptr [eax + 0x550], ecx',
            0x4F4A2C: 'mov edx, dword ptr [eax + 0x804]',
            0x4F4A32: 'mov dword ptr [ecx + 0x554], edx',
            0x4F4A4A: 'mov eax, dword ptr [ecx + 0x808]',
            0x4F4A50: 'mov dword ptr [edx + 0x558], eax',
            0x4F4A62: 'mov dword ptr [eax + 0x55c], 2',
            0x4F4A6C: 'push 1',
            0x4F4A74: 'call 0x49bdc0',
            0x4F4A7F: 'mov byte ptr [eax + 0x6c9], 1',
            0x4F4A8C: 'mov dword ptr [edx + 0x800], 0',
            0x4F4A9C: 'mov dword ptr [ecx + 0x804], 0',
            0x4F4AAC: 'mov dword ptr [eax + 0x808], 0',
            0x4F4ABC: 'mov dword ptr [ecx + 0x6d0], 6',
            0x4F4ACC: 'mov dword ptr [edx + 0x590], 0',
            0x4F4ADC: 'mov dword ptr [eax + 0x774], 0xffffffff',
            0x49BE94: 'je 0x49c050',
            0x49BE9A: 'cmp dword ptr [ebp - 0x238], 1',
            0x49BEA1: 'je 0x49bea8',
            0x49BEF8: 'mov ecx, dword ptr [eax + 0x558]',
            0x49BF0B: 'mov ecx, dword ptr [eax + 0x550]',
            0x49BF1E: 'mov ecx, dword ptr [eax + 0x554]',
            0x49BF46: 'call 0x5542e0',
            0x49BF57: 'mov dword ptr [edx + 0x518], eax',
            0x49C027: 'mov eax, dword ptr [edx + 0x138]',
            0x49C02D: 'call eax',
            0x49C03F: 'call 0x5493e0',
            0x49C04B: 'jmp 0x49d7c9',
            0x537684: 'call 0x43e550',
            0x5376D6: 'fldz',
            0x5376DC: 'fld1',
            0x537707: 'mov edx, dword ptr [eax + 0x2c]',
            0x53770A: 'call edx',
            0x537736: 'jmp 0x538498',
            0x4E6969: 'mov eax, 1',
            0x4E6979: 'mov byte ptr [ecx + 0x70e], 0',
            0x4E699A: 'mov byte ptr [edx + 0x538], 0',
            0x4E6A69: 'cmp edx, 0x8f',
            0x4E6A74: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E6A7E: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E6A8C: 'call 0x53a290',
            0x53A2E0: 'call 0x5de810',
            0x53A2E8: 'fstp dword ptr [edx + 0x6bc]',
            0x53A316: 'cmp ecx, 0x8f',
            0x53A31C: 'je 0x53a33a',
            0x53A34C: 'fstp dword ptr [eax + 0x6bc]',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x4E4392: 'movzx edx, byte ptr [ecx + 0x7e8]',
            0x4E439B: 'je 0x4e43c7',
            0x4E43A3: 'mov byte ptr [eax + 0x7e8], 0',
            0x4E43BB: 'mov byte ptr [ecx + 0xe19], 0',
            0x4E43C2: 'jmp 0x4e64b4',
            0x581299: 'cmp dword ptr [0x11b69a8], 0',
            0x5812E1: 'call 0x57b2b0',
            0x581379: 'and eax, 0x27',
            0x58137C: 'je 0x5813a7',
            0x5813AD: 'mov edx, dword ptr [eax + 0x68]',
            0x5813B2: 'cmp edx, dword ptr [ecx]',
            0x5813B4: 'sete al',
            0xA1F515: 'push 0x4db',
            0xA1F537: 'call 0xc6f680',
            0xA1F547: 'call 0xc6f680',
            0xA1F557: 'call 0xc6f680',
            0xA1F56B: 'call 0xa1a8d0',
            0xA4D460: 'call 0xc6f0e0',
            0xA4D46C: 'call 0xc6f0e0',
            0xA4D478: 'call 0xc6f0e0',
            0xA4D480: 'mov byte ptr [eax + 0x6c], 0',
            0xA4D488: 'cmp ecx, 0xb',
            0xA4D48B: 'jne 0xa4d697',
            0xA4D692: 'jmp 0xa4d75e',
            0xA4D697: 'movzx edx, byte ptr [ebp - 1]',
            0xA4D6A2: 'call 0xa5b4a0',
            0xA4D6DC: 'cmp dword ptr [ebp - 8], 0',
            0xA4D6E0: 'je 0xa4d6ec',
            0xA4D6E5: 'mov dword ptr [ecx + 4], 0',
            0xA4D6F1: 'fstp dword ptr [edx + 0x5c]',
            0xA4D6F7: 'mov dword ptr [eax + 0x84], 0',
            0xA4D704: 'mov dword ptr [ecx + 0x88], 0',
            0xA4D711: 'mov dword ptr [edx + 0x8c], 0',
            0xA4D71E: 'mov dword ptr [eax + 0x80], 0',
            0xA4D72B: 'mov dword ptr [ecx + 0x7c], 0',
            0xA4D735: 'mov dword ptr [edx + 0x78], 0',
            0xA4D73F: 'mov byte ptr [eax + 0xe8], 0',
            0xA4D749: 'mov byte ptr [ecx + 0x64], 0',
            0xA4D750: 'mov byte ptr [edx + 0x65], 0',
            0xA4D754: 'mov dword ptr [0x11b65c0], 3',
        },
    )
    reals(
        c,
        {
            0x4BA577: 2,
            0x4BA580: f(0.19),
            0x4BA586: f(83.1),
            0x4BA591: 0,
            0x4BA59A: f(0.067),
            0x4BA5A0: f(77.33),
            0x4BA5AA: 2,
            0x500DBE: f(0.8),
            0x53A343: f(0.1),
        },
    )
    witnesses(
        c,
        {
            161458: '*(this + 304) = 0.0;',
            161459: ')(float *, float *))(*(_DWORD *)this + 72))(this, this + 303);',
            161460: 'v3 = (int)(*(this + 266) / 3.141592653589793 / 2.0 * 65536.0);',
            189616: 'return (float)(((2.0 - a3) * (a1 * 0.1899999976158142 + 83.0999984741211)',
            189617: '+ (a3 - 0.0) * (a2 * 0.06700000166893005 + 77.33000183105469))',
            220063: 'v10 = sub_534DC0(*(int **)(a2 + 40), v143, v212, v228, *v74, *v75);',
            220064: '*(float *)(this + 1212) = *v10;',
            220082: 'sub_53A560(',
            220092: '0(v27, Xa, 100.0, *(float *)(v203 + 224)) * 0.800000011920929;',
            220093: 'v184 = sub_4C8F20(*(_DWORD **)(a2 + 40), v182);',
            220095: 'v185 = *(_DWORD *)(*(_DWORD *)(this + 1488) + 1376);',
            220105: 'v12 = sub_534DC0((int *)this, v137, 11, 0x8Fu, *v70, *v71);',
            220110: 'v13 = sub_540830(this, *(_DWORD *)(this + 1580));',
            220121: 'sub_A1F1B0(',
            220125: '143,',
            220129: 'v185,',
            220130: 'v178[0],',
            220131: 'v186[0]);',
            822251: 'CPacketComposer::possible_ctor_or_dtor_0(v14, 1242);',
            822274: 'sub_A1A8D0(this, v14, 1);',
            841626: 'sub_A57890(this, v13, 1);',
            822316: 'a5[1] = 0.0;',
            224289: '*(_BYTE *)(this + 2024) = 1;',
            224291: '*(_BYTE *)(this + 2032) = a3;',
            224292: '*(_DWORD *)(this + 2036) = a4;',
            224295: '*(_DWORD *)(this + 2048) = a7;',
            224296: '*(_DWORD *)(this + 2052) = a8;',
            224297: '*(_DWORD *)(this + 2056) = a9;',
            214548: 'if ( *(_DWORD *)(this + 1744) != 7 && v18 != 0 )',
            214689: 'sub_53A3D0(*(_DWORD *)(v18 + 40));',
            214690: 'if ( sub_581290((int)v19, *(_DWORD *)(this + 1424)) )',
            214691: 'sub_A1F4E0(*(_DWORD ***)(this + 1484), *(_DWORD *)(this + 1424), 11, 143);',
            214698: '*(_BYTE *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1336) = 1;',
            214699: '*(_BYTE *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1339) = 0;',
            214700: '*(_BYTE *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1341) = 0;',
            214709: ') + 1488) + 1360) = *(_DWORD *)(*(_DWORD *)(v18 + 40) + 2048);',
            214710: ') + 1488) + 1364) = *(_DWORD *)(*(_DWORD *)(v18 + 40) + 2052);',
            214711: ') + 1488) + 1368) = *(_DWORD *)(*(_DWORD *)(v18 + 40) + 2056);',
            214712: '*(_DWORD *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1372) = 2;',
            214713: 'sub_49BDC0(*(_DWORD **)(v18 + 40), 1);',
            214714: '*(_BYTE *)(*(_DWORD *)(v18 + 40) + 1737) = 1;',
            214715: '*(_DWORD *)(*(_DWORD *)(v18 + 40) + 2048) = 0;',
            214716: '*(_DWORD *)(*(_DWORD *)(v18 + 40) + 2052) = 0;',
            214717: '*(_DWORD *)(*(_DWORD *)(v18 + 40) + 2056) = 0;',
            174782: 'if ( a2 == 1 )',
            174792: 'this + 372) + 1304) = sub_5542E0(v3, v66, v67, SLODWORD(v68));',
            174800: 'v126 = *(_DWORD *)(*(this + 372) + 1360);',
            174801: 'v127 = *(_DWORD *)(*(this + 372) + 1364);',
            174802: 'v128 = *(_DWORD *)(*(this + 372) + 1368);',
            174807: 'result = sub_5493E0(this + 308, v123);',
            243499: 'case 0x8Fu:',
            243509: '1.0,',
            243510: '0.0,',
            208925: 'is + 1500) == 11 && *(unsigned __int8 *)(this + 1509) == 143 )',
            208926: '*(_BYTE *)(this + 2024) = 0;',
            208929: 'sub_53A290(this);',
            244538: 'is + 1509) == 142 || *(unsigned __int8 *)(this + 1509) == 143)',
            244542: '*(float *)(this + 1724) = *(float *)(this + 1724) + 0.10000000149011612;',
            208046: 'if ( *((_BYTE *)v61 + 2024) != 0 )',
            208048: '*((_BYTE *)v61 + 2024) = 0;',
            208050: 'return;',
            281799: 'return *(_DWORD *)(this + 104) == *(_DWORD *)v4;',
            822333: 'CPacketComposer::possible_ctor_or_dtor_0(v6, 1243);',
            822338: 'sub_A1A8D0(this, v6, 1);',
            841646: '*(_BYTE *)(this + 108) = 0;',
            841647: 'if ( v6 != 11 )',
            841700: '*(_DWORD *)(v5 + 4) = 0;',
            841701: '*(float *)(this + 92) = 0.0;',
            841708: '*(_BYTE *)(this + 232) = 0;',
            841709: '*(_BYTE *)(this + 100) = 0;',
            841710: '*(_BYTE *)(this + 101) = 0;',
            841711: 'dword_11B65C0 = 3;',
        },
    )


def divert(route, drive, clips20, tag, name, ready, record):
    old = store(Ready(), ready)
    for boost in (False, True):
        for s, j in ((0, None), (8, 4), (8, 7), (5, 4), (5, 7)):
            d, _, _, first, second, _, touch = trial(route, drive, clips20, tag, True, boost, s, j)
            result = second or first
            copied, left = intercept(old, touch.effect)
            # B+1364/+1368 outside the copy are not projected; B+1360 comes from 50CEC0.
            record(
                'block-divert',
                tag,
                name,
                d.code,
                s,
                j,
                touch.marker,
                touch.at,
                result.me,
                int(touch.effect.erase),
                int(copied is not None),
                int(left.marked),
                *left.key,
                *(copied or (result.b1360, None, None)),
                touch.cause,
            )
            if tag == 'M' and name == 'success' and not boost and j != 7:
                yield row(
                    s or '不按',
                    j or '—',
                    touch.marker,
                    touch.at,
                    touch.cause,
                    int(left.marked),
                    csv(left.key),
                    csv(copied) if copied else '—',
                )


def report(c, route, sc, idx, motions, drive, clips20, pool, record, check):
    verify(c, route)
    skip = exceptions(c)
    require(not {6, 143}.intersection(skip), 'two resets')
    for short in range(2):
        for z in fields(c, short):
            record('block-1242', short, *z)
    grid, _ = manifest(sc.game_config[SET])
    rows = []
    turns = []
    targets = set()
    for tag in LISTS:
        _, clip = candidates(idx, tag, motions[11, 143][-1].name)
        frame = keyframe(clip, sc.origins, sc.track_gaps)[-1]
        q = sweep(clip, True, 0.125, 0)[1]
        shoot = at(q, 'ShootOut')
        require((clip.frames, frame.key, shoot, at(q, 'AnimEnd')) == (36, 15, 4, 10), '143 schedule')
        prepared = contact(drive, tag)[0]
        marker, region = aim(grid, frame.origin.xyz)
        targets.add((marker, region))
        require(region == 3, '11:143 sector')
        result = {}
        for d, short, odd, x in product((1, 2, 3.75, 6), range(2), range(2), (0, 32767)):
            h = chance(d)
            token = TOKEN if compare(limits(h).effective, odd, x) else 0
            item = choose(pool, region, token, 0, 0)
            ready = Ready(coordinates(prepared, short), token, region, item.index)
            record(
                'block-reshoot',
                tag,
                number(d),
                40,
                40,
                0,
                short,
                odd,
                x,
                fmt(ready.position),
                fmt(frame.origin.xyz),
                fmt(marker),
                region,
                number(h),
                token,
                item.index,
                item.tag,
                item.duration,
            )
            if d == 3.75 and not odd and not short:
                result[item.tag] = ready
        _, _, _, _, _, _, touch = trial(route, drive, clips20, tag, True, False)
        j = touch.at
        require(touch.effect.retry and j == 7, '10 to 143')
        require(set(result) == {'success', 'fail'}, 'two retry outcomes')
        for name, new in result.items():
            turns.extend(divert(route, drive, clips20, tag, name, new, record))
            for order, arrival in (
                ('先備', 3),
                ('同步先備', j),
                ('換段後', j + 1),
                ('離手前', j + shoot),
                ('離手後', j + shoot + 1),
                ('未給', None),
            ):
                old = Ready()
                source = store(old, new) if arrival is not None and arrival <= j else old
                a = list(again(pool, old, new, j, shoot, arrival))
                first, last = a[0], a[-1]
                t, i, k = first.key
                item = lookup(pool, i, t, k)
                release = a[shoot]
                require(first.key == source.key and release.clock.active and last.expired, 'retry clocks')
                record(
                    'block-ready',
                    tag,
                    name,
                    order,
                    j,
                    arrival,
                    int(source.marked),
                    source.token,
                    fmt(source.position),
                    *first.key,
                    2,
                    item.duration,
                    number(release.clock.limit),
                    release.step,
                    last.step,
                    int(a[-2].saved.marked or arrival == last.step),
                    last.saved.token,
                    int(last.stop),
                )
                for z in a:
                    record(
                        'block-retry',
                        tag,
                        name,
                        order,
                        z.step,
                        z.action,
                        int(z.saved.marked),
                        *z.saved.key,
                        *z.key,
                        int(z.clock.armed),
                        int(z.clock.active),
                        number(z.clock.elapsed),
                        number(z.clock.limit),
                        number(z.probe),
                        int(z.expired),
                    )
                if tag == 'M' and (
                    name == 'success'
                    and order not in ('未給', '同步先備')
                    or name == 'fail'
                    and order == '先備'
                ):
                    rows.append(
                        row(
                            name,
                            order,
                            arrival,
                            f'{i}:{item.tag}:{k}',
                            number(release.clock.limit),
                            release.step,
                            last.step,
                            '先退' if last.stop else '往下',
                            csv(last.saved.key),
                        )
                    )
    start = accept(Host(), 7, 7, code=10).after
    for local, found, phase, n in product((2, 7), range(2), (1, 5), range(1, 195)):
        # Unrelated input phase is not part of a 1243. Only 1242 needs this earlier Game test.
        sent = local_test(0, False, 0, True, 0, 1, 0, local == 2)
        h = reset(start, 2, (11, n), skip) if sent else start
        record(
            'block-1243',
            local,
            found,
            phase,
            int(store(Ready(), Ready(), phase, found).marked),
            int(sent),
            2,
            11,
            n,
            int(n in skip),
            h.h120,
            h.h124,
            h.h128,
            h.h100,
            h.h101,
            h.h116,
            h.h232,
            h.node(2).credit,
            h.node(7).mark,
            h.flag,
        )
    ((point, region_id),) = targets  # Both lists must agree on the worked example.
    document(
        'retry',
        '回 7：一個位置給重投，一個位置選解',
        [
            [
                '[11:6 的例子](block-contact.md)，另開 6A48 與投者 F75，主抽與 13.2 過，**不按 S**。`500B98` 寫 7。看到 `1008` 前還有另一份資料。',
                '',
                '## 兩個 ORIGIN',
                '',
                '* `500BB6` 先呼 C7.v32 同步 +12 與 +28。`500C3B` 用 C2 的 `11:6/Block` 取 ORIGIN 寫 C7+1212，例為 `−9.443749,.8575539,−.00008344`。背後另取 `BlockStart`。這是 `500F94` 呼 `A1F1B0` 時要給 **2** 的位置，Y 不傳。',
                f'* `500EA1` 卻在 C7 問 `11:143/ShootOut` 的 ORIGIN，用的是同步過的 **+12**，不是剛寫的 +1212。另給同步時 X=−7.75、+28=49152、縮放 1。兩份段第 15 鍵，世界點 `{fmt(point)}`；反 X、對正側目標取[分區](jumper-origin.md)，sector={region_id}。',
                f'* `500D80` 用 L+356 和 C2.v35 量水平 d，`500D85` 存、`500D99` 重讀。C 的 L220092 寫成 100，**PE 不是**。`4BA570` 將 `P84×.19f+83.1f` 與 `P88×.067f+77.33f` 以 `1−d/2`、`d/2` 加權，不限在兩端之間；兩項用對方能力，再加防守者 P+224。`[ebp−80h]` 來自 `4FFDBA`（C+1384=1 時以 M+104 查）或 `4FFDCB`（自己的 +1256），例中都給 7。`500DBE` 乘 .8f，d=3.75 時 h={number(chance(3.75))}。',
                '* 這次由 C2 的 [4C8F20](jumper-draw.md) 決定取 B+1376 還是 0。給 6AF4 關、B+1376=10000、`540830` 已回 0、`553D10` 的選解抽數 0。`block-reshoot` 另換 d 單看 h，不挪動上述兩個座標。先算區與序、送 `1242`，**再**於 `501078` 呼 v29 送 1008，次序不代表套用時間。',
            ],
            [
                '## 兩次讀取並不合成一次套用',
                '',
                '* `block-1242` 逐欄核[兩種精度](peer.md)。Host `A4D190` 同號轉，Game `A2761B` 讀，L+128=1 且找到首鍵才 `A276A3 → 50CE50` **直接**寫 C2+2024=1、2028/2032=11/143、2036 起位置、2048/2052/2056 為值、區、序。不是交 `549600` 的場上動作。',
                '* 第 3 步套 10/7 只先備 B+1360 到 C7+2196、清 B+1360。第 7 步 `BlockIn`，`4F4373` 跳過 +2024 檢查，`4F48C7` 清對手鐘。對手 C2+1806=1，+2036 起抄到 +1212；B+1336/1340 置 1，+1339/1341/1347 清零。**直接改 11:143**，B+1360/1364/1368 抄那三個整數，+1372=2。',
                '* `4F4A74` 呼 `49BDC0(1)` 走 `49BF46` 重取解寫 B+1304，將當時三值寫 J、開 C2 的段。不是再抽一次。`4F4A7F` 才置 C2+1737，接著清 +2048…2056，不在這裡清 +2024。C7+1744=6。',
                '* `537672` 特例：`53770A` 倍率 1、轉場 **0**。2 先，改段當步已推過，步 8 才是首推。第 4 推 `ShootOut`，`4E6979` 清 C2+1806，`4E6A74` 清 C2+2024，`53A31C → 53A343` 加 .1f 到 T，直寫球 3。下表從 `BlockIn` 起只推這個鐘，假設無其他清鐘、換解、改段或延後計時；含離手步，每步 .125。',
                *table('提案解', '1242 位置', '寫入步', '實取', 'T+.1f', '離手', '到期', '4E4392', '餘三值'),
                *rows,
            ],
            [
                '* 「先備」與「同步先備」分別給步 3、7 的角色更新前。其餘是**拆開欄位的時序對照**，刻意另給舊位置和三值都為 0，不認定遊戲一定有這些次序或初值。換段後才寫不會在 `50CE50` 回頭重查解；零三值也能取 `0:fail:0`。離手後若又置 +2024，到期會清它，`4E43C2` 先退。「往下」只到 `4E43C7`，並非保證得分。',
                '',
                '## 若換成第 3 步按 S',
                '',
                '`block-divert` 先給 `1242` 已備，首筆值 7。沿[第 3 步改號](block-contact.md)，下表 M、號 10、備 `10000,3,0`。S 欄記第二筆回值；5 不等於當時的 +1744。',
                *table('S', '套用步', '通知', '步', '去向', '餘 +2024', '餘三值', '抄到球'),
                *turns,
                '',
                '`530206` 也過 `4F4300`。8、或回 5 後的 0，不是 7；找到對方且 +2024 非零便在 `4F4392` 清它，**沒有** `4F4A8C…4F4AAC` 的清三值。前者授球，後者讓原投繼續；兩者都沒有進改投的 1243 呼叫點。只觀察到此步，不推斷這些欄位可留多久。',
            ],
            [
                '## 1243 誰發，哪幾個位會清',
                '',
                '* `4F48DC` 用**對手鍵**問 [`581290`](passing-filter.md)。先排 69A8 開且 `A01000` 回 2，以及查不到人；F=128/16 有 M+136 等另門，其他 F 也有 `&0x27` 另門。本例 F=0、非回放、人仍在：M+104=2 的視角才呼 `4F4908`，不是 7 這邊。`A1F4E0` 用 2、11、143 三值。即使不呼，`4F490D` 以下仍會改投。',
                '* `[Host] A4D450` 先清 +108。組 11 的 42 個例外逐個對過 [1007](court-queue.md)，都略過後續清理；**143 不在其中**。找到 2 清 N2+4，其餘不靠找到節點：清 H+92、132/136/140、128/124/120、232、100/101，65C0=3。沒有像 1242 再呼 `A57890`。**H+116、N7+296 不在這份清單**。',
                '* `block-1243` 固定 `1008` 先回 7、兩人都在場；另列 194 號作讀端比較，只有 143 為這一呼叫的實參。found、L128 只變動較早那次 1242 寫入條件，和 `581290` 問到 2 是兩次不同的查找。',
            ],
        ],
        check,
    )
