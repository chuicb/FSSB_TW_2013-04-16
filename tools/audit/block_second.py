"""Two distinct key notifications. The decision to switch clips does not consume the first reply again."""

from itertools import product
from typing import NamedTuple

from block_draw import interval, roll
from block_probe import CATCH, DUNK, document
from board_input import Keys, consume, cycle
from client import instructions, require, row, table
from client import single as f
from creation_ui import csv, witnesses
from opening_probe import census, string
from passing_keys import press_s
from passing_probe import hx, indexed, ins
from passing_ranges import neighbor
from steal_probe import number
from step_probe import reals

TABLES = {
    'block-skills': 'name slot mode bit P readVA testVA setVA shop title',
    'block-down': 'action phase role disabled next P679 P685 P723 startVA stop',
    'block-second': 'action no value delta t enemy match reason reset change newNo sendVA valueOut tail',
    'block-catch': 'action shot class listed prior reset change proposed site',
    'block-ratio': 'action type x y h odd accepted low high firstMiss',
    'block-repeat': 'edge steps dt actions U52 U53 U120 U128 replied C1509 C1744 C1844 tryVA reason no value',
}
ALLOWED = {21: (1, 2, 3, 8, 9, 10, 13, 18, 19), 25: (1, 2, 3, 6, 8, 9, 10, 13, 18)}


class Follow(NamedTuple):
    cause: str
    clear: bool = False
    code: int | None = None
    value: int | None = None
    site: int | None = None
    tail: int | None = None


def entrance(
    action,
    group=19,
    *,
    role=3,
    phase=1,
    disabled=False,
    next_group=0,
    skill=True,
    pass_first=False,
    alternate=True,
):
    """Given a delivered down at Game.v15, player present and UI+324 clear."""
    if action not in (21, 25):
        return None, '輸入'
    if disabled:
        return None, '836'
    if phase != 1 or next_group in (42, 43):
        return None, '階段或待播'
    if action == 25 and pass_first:
        return 0x4CCD80, '685'
    if group != 19 or role not in (2, 3):
        return None, '組或角色'
    if action == 21:
        return (CATCH, '過') if skill else (None, '679')
    return (DUNK, '過') if alternate else (None, '723')


def strength(own, other):
    require(other > 0, 'positive opponent P60 in ratio examples')
    return f(own / other * 37.5 - 12.5)


def unused(block, jump, other):
    return max(36.0, f(f(((3 * block + jump) / 4 + 100 - other) * f(0.6) + 20.5) * 0.5))


def attempt(
    route, action, code, value, t, enemy, *, draw=(0, False), extra=(0, False), add=0, own=40, other=40
):
    """Main gates already passed. Enemy is a (group,no) pair or None if not found."""
    if value == 6 or f(t) >= f(0.2):
        return Follow('六' if value == 6 else '超時')
    if code not in ALLOWED[action]:
        return Follow('本號', True)
    up = action == 21
    target = 4 if up else 17
    match = enemy is not None and enemy[0] == 11 and enemy[1] in (route.four if up else route.seventeen)
    if not match:
        if value:
            return Follow('對手', True)
        return Follow('補零', True, target, 0, 0x4E90D4 if up else 0x4E957C, -1)
    if value not in ((1,) if up else (2, 7)):
        return Follow('原值', True, target, 0, 0x4E9014 if up else 0x4E94BC, -1)
    if not roll(f(100 + f(add)) if up else 50, *draw).passed:
        return Follow('抽敗', True, target, 5, 0x4E8F72 if up else 0x4E940E, -1)
    if up:
        return Follow('過', True, 4, 3, 0x4E8E19, -1)
    return Follow('過', True, 17, 8, 0x4E9360, int(not roll(strength(own, other), *extra).passed))


def edge(label, steps, dt):
    """A consumed first D, no other held keys, F=0. One or more later ticks, or the same batch."""
    require(label in ('D', 'S') and steps >= 0, 'follow key')
    state = cycle(Keys(), dt, '+').keys
    if steps:
        state = consume(state)
        for _ in range(steps - 1):
            state = cycle(state, dt).keys
        b = cycle(state, dt, '-+' if label == 'D' else '')
        k, a = b.keys, b.deliver
    else:
        b = cycle(Keys(), dt, '+-+' if label == 'D' else '+')
        k, a = b.keys, b.deliver
    if label == 'S':
        choice = press_s(k.armed, 0, 0)[0]
        a = (*a, choice)
        if choice == 25:
            k = k._replace(timer=0.0, armed=False)
    return a, k


def verify(c):
    census(c, {CATCH: (0x4D1E1D,), DUNK: (0x4CCDD2,)})
    require(string(c, 0x50DA88) == 'ORIGIN' and indexed(c, 0x486334, 18, 0x4863C4) == 0x485629, '19 tick')
    for n, g, d in ((21, 0xA19F91, 0x4D7239), (25, 0xA1A070, 0x4D7246)):
        require(
            indexed(c, 0xA1A13C, n - 1, 0xA1A1A4) == g and indexed(c, 0x4D74E0, n - 11, 0x4D7568) == d,
            'command tables',
        )
        start = 0x4E8B8A if n == 21 else 0x4E912A
        require(
            tuple(int(ins(c, start + 15 * i)[2].split(', ')[1], 0) for i in range(9)) == ALLOWED[n],
            'current no',
        )
    instructions(
        c,
        {
            0xB2BD34: 'mov byte ptr [eax + 0x2c], dl',
            0xB2BD45: 'call 0xb2cd40',
            0xB2BD4F: 'call 0xb2cde0',
            0xB2CD4A: 'movzx ecx, byte ptr [eax + 0x80]',
            0xB2CD55: 'push 0x19',
            0xB2CD5F: 'mov edx, dword ptr [eax + 0x14]',
            0xB2CD62: 'call edx',
            0xB2CD69: 'fstp dword ptr [eax + 0x78]',
            0xB2CD6F: 'mov byte ptr [ecx + 0x80], 0',
            0xA19E4A: 'call 0x5807f0',
            0xA19E8E: 'mov dl, byte ptr [ecx + 0x144]',
            0xA19E9F: 'jmp 0xa1a134',
            0xA19ECE: 'movzx ecx, byte ptr [eax + 0xa1a1a4]',
            0xA19ED5: 'jmp dword ptr [ecx*4 + 0xa1a13c]',
            0xA19F91: 'push 0x15',
            0xA19FA1: 'mov eax, dword ptr [edx + 0x104]',
            0xA19FA7: 'call eax',
            0xA1A070: 'push 0x19',
            0xA1A080: 'mov eax, dword ptr [edx + 0x104]',
            0xA1A086: 'call eax',
            0x4D6F70: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4D6F79: 'je 0x4d6f80',
            0x4D70D1: 'cmp dword ptr [eax + 0x80], 1',
            0x4D7106: 'cmp dword ptr [ebp - 8], 2',
            0x4D7115: 'call 0x486f40',
            0x4D711D: 'cmp dword ptr [eax + 0x5f4], 0x2a',
            0x4D7129: 'cmp dword ptr [ecx + 0x5f4], 0x2b',
            0x4D7140: 'sub eax, 0xb',
            0x4D714F: 'movzx edx, byte ptr [ecx + 0x4d7568]',
            0x4D7156: 'jmp dword ptr [edx*4 + 0x4d74e0]',
            0x4D723C: 'call 0x4d1da0',
            0x4D724F: 'movzx edx, byte ptr [ecx + 0x2ad]',
            0x4D725D: 'call 0x4ccd80',
            0x4D726D: 'movzx edx, byte ptr [ecx + 0x2d3]',
            0x4D727B: 'call 0x4ccda0',
            0x4D1DBB: 'movzx edx, byte ptr [ecx + 0x344]',
            0x4D1DD1: 'cmp dword ptr [eax + 0x5dc], 0x13',
            0x4D1DE0: 'mov edx, dword ptr [ecx + 0x5a4]',
            0x4D1DEC: 'cmp dword ptr [ebp - 0xa4], 2',
            0x4D1DF5: 'cmp dword ptr [ebp - 0xa4], 3',
            0x4D1E0C: 'movzx edx, byte ptr [ecx + 0x2a7]',
            0x4D1E1D: 'call 0x4e8b50',
            0x4D1E22: 'jmp 0x4d1fa5',
            0x4CCDAC: 'cmp dword ptr [eax + 0x5dc], 0x13',
            0x4CCDC1: 'cmp dword ptr [ebp - 8], 2',
            0x4CCDC7: 'cmp dword ptr [ebp - 8], 3',
            0x4CCDD2: 'call 0x4e90f0',
            0x485636: 'call 0x50da60',
            0x485648: 'call 0x4870e0',
            0x50DAB2: 'call 0xb3ae20',
            0x50DAC1: 'fld dword ptr [ecx + 0x734]',
            0x50DAC7: 'fadd dword ptr [ebp + 8]',
            0x50DACD: 'fstp dword ptr [edx + 0x734]',
            0x50DAD6: 'add eax, 0x4bc',
            0x4F81B6: 'mov dword ptr [eax + 0x5dc], 0x13',
            0x4F81F3: 'mov dword ptr [edx + 0x590], ecx',
            0x4F92A8: 'mov dword ptr [ecx + 0x6d0], 1',
        },
    )
    instructions(
        c,
        {
            0x4E8B5C: 'cmp dword ptr [eax + 0x6d0], 6',
            0x4E8B68: 'fld dword ptr [ecx + 0x734]',
            0x4E8B6E: 'fcomp qword ptr [0x107ddb8]',
            0x4E8B76: 'test ah, 1',
            0x4E8B79: 'jne 0x4e8b80',
            0x4E8B7B: 'jmp 0x4e90e1',
            0x4E8C05: 'jne 0x4e90d6',
            0x4E8C34: 'call 0x57b2b0',
            0x4E8C6B: 'cmp dword ptr [ebp - 0xc], 0xb',
            0x4E8C7A: 'call 0x43dae0',
            0x4E8C87: 'je 0x4e901b',
            0x4E8C8D: 'push 4',
            0x4E8C94: 'call 0x52cf00',
            0x4E8C99: 'fld dword ptr [0x107cf10]',
            0x4E8C9F: 'fstp dword ptr [ebp - 0x14]',
            0x4E8CB1: 'fild dword ptr [eax + 0x4c]',
            0x4E8CB4: 'fmul qword ptr [0x111e348]',
            0x4E8CC3: 'fiadd dword ptr [edx + 0x38]',
            0x4E8CC6: 'fdiv qword ptr [0x107ab58]',
            0x4E8CCC: 'fadd qword ptr [0x107ddb0]',
            0x4E8CD5: 'fisub dword ptr [eax + 0x54]',
            0x4E8CD8: 'fmul qword ptr [0x107e940]',
            0x4E8CDE: 'fadd qword ptr [0x107eea8]',
            0x4E8CE4: 'fstp dword ptr [ebp - 0x18]',
            0x4E8CEA: 'fmul qword ptr [0x107ab40]',
            0x4E8CF0: 'fstp dword ptr [ebp - 0x18]',
            0x4E8CF6: 'fcomp qword ptr [0x107ed18]',
            0x4E8D09: 'fstp dword ptr [ebp - 0x18]',
            0x4E8D0F: 'cmp dword ptr [ecx + 0x6d0], 1',
            0x4E8D16: 'jne 0x4e8f79',
            0x4E8D28: 'call 0x545460',
            0x4E8D2D: 'fld dword ptr [eax + 0xc]',
            0x4E8D47: 'fld dword ptr [ebp - 0x14]',
            0x4E8D4A: 'fadd dword ptr [ebp - 0x1c]',
            0x4E8D4D: 'fstp dword ptr [ebp - 0x14]',
            0x4E8D62: 'push 1',
            0x4E8D65: 'fld dword ptr [ebp - 0x14]',
            0x4E8D6E: 'call 0x4cbf20',
            0x4E8D78: 'je 0x4e8e20',
            0x4E8D82: 'push -1',
            0x4E8D87: 'add ecx, 0x658',
            0x4E8DA5: 'add edx, 0x64c',
            0x4E8DC3: 'add eax, 0x4bc',
            0x4E8DDD: 'push 3',
            0x4E8E16: 'mov eax, dword ptr [edx + 0x74]',
            0x4E8E19: 'call eax',
            0x4E8ECE: 'mov byte ptr [ecx + 0x571], 1',
            0x4E8F34: 'push 5',
            0x4E8F72: 'call eax',
            0x4E8FD8: 'push 0',
            0x4E9014: 'call eax',
            0x4E901E: 'cmp dword ptr [ecx + 0x6d0], 0',
            0x4E9025: 'jne 0x4e90d6',
            0x4E902B: 'push 4',
            0x4E9032: 'call 0x52cf00',
            0x4E9096: 'push 0',
            0x4E90D4: 'call eax',
            0x4E90DB: 'fstp dword ptr [ecx + 0x734]',
        },
    )
    instructions(
        c,
        {
            0x4E90FC: 'cmp dword ptr [eax + 0x6d0], 6',
            0x4E9108: 'fld dword ptr [ecx + 0x734]',
            0x4E910E: 'fcomp qword ptr [0x107ddb8]',
            0x4E9116: 'test ah, 1',
            0x4E9119: 'jne 0x4e9120',
            0x4E911B: 'jmp 0x4e9589',
            0x4E91A5: 'jne 0x4e957e',
            0x4E91D4: 'call 0x57b2b0',
            0x4E920B: 'cmp dword ptr [ebp - 0xc], 0xb',
            0x4E921A: 'call 0x43de60',
            0x4E9227: 'je 0x4e94c3',
            0x4E922D: 'push 0x11',
            0x4E9234: 'call 0x52cf00',
            0x4E9239: 'fld dword ptr [0x107e550]',
            0x4E9245: 'cmp dword ptr [edx + 0x6d0], 2',
            0x4E9251: 'cmp dword ptr [eax + 0x6d0], 7',
            0x4E9258: 'jne 0x4e9415',
            0x4E925E: 'push 1',
            0x4E926A: 'call 0x4cbf20',
            0x4E9274: 'je 0x4e9367',
            0x4E9283: 'fild dword ptr [eax + 0x3c]',
            0x4E9289: 'fidiv dword ptr [ecx + 0x3c]',
            0x4E928C: 'fmul qword ptr [0x107e450]',
            0x4E9292: 'fsub qword ptr [0x107e448]',
            0x4E929B: 'push 1',
            0x4E92A7: 'call 0x4cbf20',
            0x4E92AF: 'test edx, edx',
            0x4E92B1: 'je 0x4e92bc',
            0x4E92B3: 'mov dword ptr [ebp - 0x1c], 0',
            0x4E92BC: 'mov dword ptr [ebp - 0x1c], 1',
            0x4E92CA: 'push eax',
            0x4E9324: 'push 8',
            0x4E935D: 'mov eax, dword ptr [edx + 0x74]',
            0x4E9360: 'call eax',
            0x4E936A: 'mov byte ptr [ecx + 0x70b], 0',
            0x4E93D0: 'push 5',
            0x4E940E: 'call eax',
            0x4E9418: 'mov byte ptr [ecx + 0x70b], 0',
            0x4E947E: 'push 0',
            0x4E94BC: 'call eax',
            0x4E94C6: 'cmp dword ptr [ecx + 0x6d0], 0',
            0x4E94CD: 'jne 0x4e957e',
            0x4E94D3: 'push 0x11',
            0x4E94DA: 'call 0x52cf00',
            0x4E953E: 'push 0',
            0x4E957C: 'call eax',
            0x4E9583: 'fstp dword ptr [ecx + 0x734]',
            0x500B09: 'cmp dword ptr [0x11b6a48], 0',
            0x500B10: 'je 0x50108e',
            0x500B28: 'cmp dword ptr [ebp - 0x364], 0x12',
            0x500B38: 'movzx ecx, byte ptr [eax + 0x32b]',
            0x500B82: 'call 0x4cbf20',
            0x500B8C: 'je 0x50108e',
            0x500B98: 'mov dword ptr [eax + 0x6d0], 7',
            0x500F94: 'call 0xa1f1b0',
            0x500FB5: 'call 0x546c20',
            0x50102E: 'mov eax, dword ptr [edx + 0x6d0]',
            0x501078: 'call eax',
            0x50107A: 'push 6',
            0x501084: 'call 0x52cf00',
            0x501094: 'mov dword ptr [ecx + 0x6d0], 2',
            0x5010B6: 'push 1',
            0x5010C9: 'call 0x546c20',
            0x5010DB: 'cmp edx, 0x12',
            0x501111: 'call 0x546dd0',
            0x501236: 'call eax',
        },
    )
    reals(
        c,
        {
            0x4E8B6E: f(0.2),
            0x4E910E: f(0.2),
            0x4E8C99: 100,
            0x4E8CB4: 3,
            0x4E8CC6: 4,
            0x4E8CCC: 100,
            0x4E8CD8: f(0.6),
            0x4E8CDE: 20.5,
            0x4E8CEA: 0.5,
            0x4E8CF6: 36,
            0x4E9239: 50,
            0x4E928C: 37.5,
            0x4E9292: 12.5,
        },
    )
    witnesses(
        c,
        {
            946719: '(*(void (__thiscall **)(float *, int))(*(_DWORD *)this + 20))(this, 25);',
            946720: '*(this + 30) = 0.0;',
            946721: '*((_BYTE *)this + 128) = 0;',
            819947: 'nt))(**(_DWORD **)(v4 + 40) + 260))(*(_DWORD *)(v4 + 40), 21);',
            819953: 'nt))(**(_DWORD **)(v4 + 40) + 260))(*(_DWORD *)(v4 + 40), 25);',
            202147: 'if ( *(_BYTE *)(a1[314] + 836) == 0 )',
            202206: 'if ( a1[381] != 42 && a1[381] != 43 )',
            202238: 'sub_4D1DA0((int)a1);',
            202241: 'if ( *(_BYTE *)(a1[314] + 685) != 0 )',
            202245: 'else if ( *(_BYTE *)(a1[314] + 723) != 0 )',
            202247: 'sub_4CCDA0(a1);',
            200019: ' v27 <= 3 && *(_BYTE *)(*(_DWORD *)(this + 1256) + 679) != 0 )',
            200020: 'sub_4E8B50(this);',
            197737: 'sub_4E90F0((int)this);',
            224595: '*(this + 461) = *(this + 461) + a2;',
            216494: '*(_DWORD *)(this + 1500) = 19;',
            209800: ' 1744) != 6 && *(float *)(this + 1844) < 0.20000000298023224 )',
            209810: '|| *(_BYTE *)(this + 1509) == 19 )',
            209821: 'if ( v11 == 11 && sub_43DAE0(v13) )',
            209824: 'v9 = 100.0;',
            209835: 'v8 = 36.0;',
            209842: 'v9 = v9 + *(float *)&v7;',
            209845: 'if ( sub_4CBF20(v9, 1) != 0 )',
            209853: '3,',
            209889: '5,',
            209927: 'else if ( *(_DWORD *)(this + 1744) == 0 )',
            209936: '0,',
            209951: '*(float *)(this + 1844) = 0.0;',
            209968: ' 1744) != 6 && *(float *)(this + 1844) < 0.20000000298023224 )',
            209989: 'if ( v5 == 11 && sub_43DE60(v7) )',
            209992: 'if ( *(_DWORD *)(this + 1744) == 2 || *(_DWORD *)(this + 1744) == 7 )',
            209996: '(this + 1256) + 60) / (double)*(int *)(v4 + 60) * 37.5 - 12.5;',
            209997: 'v2 = sub_4CBF20(v3, 1) == 0;',
            210014: 'v2,',
            210027: '5,',
            210066: 'else if ( *(_DWORD *)(this + 1744) == 0 )',
            210090: '*(float *)(this + 1844) = 0.0;',
            219790: '*(_DWORD *)(this + 1744) = 2;',
            220057: '*(_DWORD *)(this + 1744) = 7;',
            220132: 'v187 = sub_546C20(*(_DWORD *)(this + 1256), v202, 1);',
            220145: 'LOBYTE(v2) = sub_52CF00(this, 19, 6);',
        },
    )


def report(c, route, shop, decoded, record, check):
    verify(c)
    flags = table('欄', '名稱', 'mode:bit', '讀處')
    for k, n, site in (
        (2, 7, 0x4D1E0C),
        (2, 13, 0x4D724F),
        (2, 51, 0x4D726D),
        (3, 38, 0x546CCA),
        (3, 81, 0x546CEE),
        (3, 75, 0x500B38),
        (3, 82, 0x501E49),
    ):
        mode = (3 if k == 2 else 0) + n // 32
        offset = (672 if k == 2 else 736) + n
        letter = 'S' if k == 2 else 'F'
        entry = decoded[mode][n]
        index, title = shop.get((k, n), (None, ''))
        require(entry.bit == n % 32 and ins(c, site)[2].endswith(f'+ {offset:#x}]'), 'skill byte')
        record(
            'block-skills',
            letter,
            n,
            mode,
            entry.bit,
            offset,
            hx(site),
            hx(entry.test),
            hx(entry.op),
            index,
            title,
        )
        flags.append(
            row(f'P+{offset}', f'{letter}{n} {title or "未對到訓練列"}', f'{mode}:{entry.bit}', hx(site))
        )
    for a, phase, role, off, pending, s, p, d in product(
        (21, 25), (1, 4), range(1, 4), range(2), (0, 42, 43), *(range(2),) * 3
    ):
        pc, cause = entrance(
            a, phase=phase, role=role, disabled=off, next_group=pending, skill=s, pass_first=p, alternate=d
        )
        record('block-down', a, phase, role, off, pending, s, p, d, hx(pc), cause)
    for a in ALLOWED:
        for code, v, k, enemy in product(range(1, 21), (0, 1, 2, 6, 7), (-1, 0, 1), ('命中', '離組', '無人')):
            t = neighbor(0.2, k)
            match = (11, 1 if a == 21 else 6) if enemy == '命中' else (1, 19) if enemy == '離組' else None
            q = attempt(route, a, code, v, t, match)
            record(
                'block-second',
                a,
                code,
                v,
                k,
                number(t),
                enemy,
                int(enemy == '命中'),
                q.cause,
                int(q.clear),
                int(q.code is not None),
                q.code,
                hx(q.site),
                q.value,
                q.tail,
            )
        for shot, v in product(range(1, 195), (0, 1, 2, 7)):
            q = attempt(route, a, 8, v, 0.125, (11, shot))
            ok = shot in (route.four if a == 21 else route.seventeen)
            record(
                'block-catch',
                a,
                shot,
                route.classes[shot],
                int(ok),
                v,
                int(q.clear),
                q.code,
                q.value,
                hx(q.site),
            )
    require(unused(40, 40, 40) == 40.25, 'unused example')
    for (a, label, x, y, h), odd in product(
        [(21, '加項', z, None, f(100 + z)) for z in (-105, -100, -50, -1, 0, 1)]
        + [(25, '首次', 50, None, 50.0)]
        + [(25, '尾欄', x, y, strength(x, y)) for x, y in product((10, 40, 100), (10, 40, 100))],
        range(2),
    ):
        lo, hi, size = interval(h, odd)
        record(
            'block-ratio',
            a,
            label,
            x,
            y,
            number(h),
            odd,
            size,
            lo,
            hi,
            None if size == 32768 else 0 if not size else lo - 1 if odd else hi + 1,
        )
    rows = table('第二下', '相隔幾步', 'dt', '通知', '第一筆已套用', '當時號', 'C+1844', '結果', '送值')
    for key, steps, dt, received in product(
        ('D', 'S'), (0, 1, 2), (0.0625, 0.125, f(0.2), neighbor(0.2, 1)), range(2)
    ):
        if not steps and received:
            continue
        actions, u = edge(key, steps, dt)
        pc, cause = entrance(actions[-1], 19 if steps else 1)
        n = 8 if received else 19
        v = int(bool(steps))
        t = 0.0 if received else f(steps * dt)
        q = attempt(route, actions[-1], n, v, t, (11, 1)) if pc else Follow(cause)
        record(
            'block-repeat',
            key,
            steps,
            number(dt),
            csv(actions),
            u.first,
            u.second,
            number(u.timer),
            int(u.armed),
            received,
            n,
            v,
            number(t),
            hx(pc),
            q.cause,
            q.code,
            q.value,
        )
        if (
            key == 'D'
            and (dt == 0.125 or steps == 1 and dt == f(0.2))
            or key == 'S'
            and dt == 0.125
            and steps == 1
        ):
            rows.append(
                row(
                    key,
                    steps,
                    number(dt),
                    csv(actions),
                    received,
                    n,
                    number(t),
                    q.cause,
                    q.value if q.value is not None else '—',
                )
            )
    document(
        'second',
        '再按 D，還是改按 S？',
        [
            [
                'F=0，UI+324、P+836 零，階段 1，C+1524 非 42/43。`Game.v15` 對本機交 `C.v65`。K=2 先呼 `486F40(0)`，本例角色 3 不進持球臂。組 19、角色 2 或 3：**21** 看 S7；**25** 先看 S13，非零先到 `4CCD80`，否則 S51 才到 `4CCDA0`。',
                *flags,
            ],
            [
                '## 兩個 .2，等號相反',
                '',
                'D 第一下令 [U+128 置位](board-input.md)。放開再按：`0<U+120≤.2f` 走 21。改按 [S](passing-keys.md)：`B2CD55` 看 +128 走 25，不必先放 D。`4E8B50/4E90F0` 卻都要 **C+1744 非 6 且 C+1844<.2f**，過了就算不送也清 +1844。`485636 → 50DA60` 在逐員後段取 ORIGIN、加 dt，`485648` 才查碰人；在這之前收到 1008 能先歸零。',
                '',
                '7 原在 1:19，另給第一下已通過 `4F80F0`，抽到 8 且提 1。對手仍 11:1、能力整數 40、+2180=0，S7/S51 開，S13 關。假設沒插隊、沒有其他鍵，列第二次輸入那批（同批則尚未輪詢）。第一筆若回，在**第二次輸入當步**先套。',
                *rows,
            ],
            [
                '* `4F81B6` 已寫組 19，+1424、+1744 也可已寫，但沒寫 +1509。**回來前 19:19 也在 21 的名單**，這個例子也能送 3。回來後若是 15/16，就不在名單。',
                '* 21 允許 1/2/3/8/9/10/13/18/19；25 用 6 代 19。看當下次鍵角色仍在 11，且子碼在 `43DAE0` 的 82 個或 `43DE60` 的 44 個，兩表無交集。符合就先 `52CF00` 改 19:4 或 19:17；不符但原值 0，仍改號送 0。**改號不是開始播放**。',
                '* 21 只對原值 1 抽。雖用能力算出下限 36 的量（例 40.25，`[ebp−18h]`），`4E8D65` 推的是 `[ebp−14h]`：**100 加 +2180**。過送 3，敗送 5；其餘原值送 0。',
                '* 25 只對原值 2/7 抽 50。過送 8，再依 `我P60 / 對方P60 ×37.5 −12.5` 的抽值，過／敗送**尾欄** 0/1（同值時輸入 25）；第一抽敗送 5，其他原值送 0。後兩個同名單臂還清 +1803。各筆都帶當前位置和兩向量、第六七欄 0，非 8 尾欄 −1。',
                '* `11:6` 在 25 名單、類 5。[另一條首按](block-drive.md) `4FFD50` 由 `501094` 寫 2 或 `500B98` 寫 7。後者 `500F94` 先送 [1242](block-retry.md)，`501078` 送 1008，`501084` 才改 19:6。其他路徑有共同尾 `50272F`。本表只測第二下，各列的首值和當時動作是獨立輸入，不是說類 1 能抽到 2/7。P+811 是出手者，+818 是防守者；[取點和改判](block-contact.md)另算。`block-second` 對兩名單各取 1、6，`block-catch` 以當前號 8 跑全部 194；兩表皆取偶數、r=0。',
            ],
        ],
        check,
    )
