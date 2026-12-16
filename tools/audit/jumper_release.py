"""4E6960 and the two uses of C+1828. Model only writes on the ordinary 11:3 path."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from jumper_notices import timing
from jumper_pool import lookup
from jumper_probe import TICK, document
from opening_probe import census, slot, string
from passing_probe import indexed
from steal_probe import number
from step_probe import reals

TABLES = {
    'jumper-release': 'C1737 local F kind value found writes53A290 role B1272 B1342 C1724 C1738 C1828 v86 via7014 via6703',
    'jumper-confirm': 'local area B1372 match1304 B1341 distance secondLookup A31600',
    'jumper-clock': 'list previous step atom old1737 old1738 old1828 release C1720 C1732 C1828 C1724 probe expire C1737 C1738',
    'jumper-boundary': 'time before dt probe strict expire C1828 C1720 C1724',
}


class Clock(NamedTuple):
    armed: bool = True  # C1737
    active: bool = False  # C1738
    early: float = 0.0  # C1720
    extra: float = 0.0  # C1732
    elapsed: float = 0.0  # C1828
    limit: float = 0.0  # C1724


def notify(old, duration):
    """One 4E6960. Even unarmed clears the two counters. None denotes B+1304 null."""
    limit = single(duration) if old.armed and duration is not None else old.limit
    return Clock(False, old.armed or old.active, old.early, 0.0, 0.0, limit)


def tick(old, dt):
    """One 4859C3. Before the scoring decision. C1736 clear and 1737/1738 mutually exclusive."""
    t = single(dt)
    require(t > 0 and not (old.armed and old.active), 'one clock')
    if old.active:
        probe = single(old.elapsed + t)
        if probe > old.limit:
            return Clock(False, False, 0.0, old.extra), probe, True
        return old._replace(elapsed=probe), probe, False
    if old.armed:
        return (
            old._replace(
                early=single(old.early + t), extra=single(old.extra + t), elapsed=single(old.elapsed + t)
            ),
            None,
            False,
        )
    return old, None, False


def actions(armed, local, f, kind, value):
    """Activation, v86, the 7014 helper in Game, and 6703. Later code does not require armed."""
    v86 = local and (not f or kind == 1 and value != 0)
    return tuple(map(int, (armed, v86, v86 and f in (0, 16, 128), local)))


def confirm(local, area, points, match, flag, distance):
    if not local:
        return None
    if points == 2 + int(area == 12):
        return 1 if not match and not flag else None
    return 0 if single(distance) < 5 and points >= 3 else None


def simulate(times, duration, dt):
    """Press step 0 occurs after C.v23 but before the first 4859C3. One J, no replacements."""
    old = Clock()
    for i in range(256):
        atom = 'ShootOut' if i == times.shoot else 'AnimEnd' if i == times.end else ''
        now = notify(old, duration) if i == times.shoot else old
        new, probe, expired = tick(now, dt)
        yield i, atom, old, new, probe, expired
        if expired:
            return
        old = new
    raise ValueError('clock exceeds finite probe')


def verify(c):
    census(c, {0x53A290: (0x4E6A8C, 0x51357C), TICK: (0x4859C3, 0x962A85, 0x969690), 0xA37780: (0x4E6CBA,)})
    slot(c, 'Game', 86, 0xA2BED0)
    require(indexed(c, 0x486334, 10, 0x4863C4) == 0x485612 and string(c, 0x4E622B) == 'ORIGIN', 'dispatch')
    instructions(
        c,
        {
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x4CCF75: 'call 0x4bebc0',
            0x48543F: 'call 0x4d18a0',
            0x485512: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x485524: 'sub edx, 1',
            0x485540: 'movzx ecx, byte ptr [eax + 0x4863c4]',
            0x485547: 'jmp dword ptr [ecx*4 + 0x486334]',
            0x48561F: 'call 0x49b050',
            0x485624: 'jmp 0x48598c',
            0x4859B7: 'fld dword ptr [ebp + 8]',
            0x53A3F2: 'fstp dword ptr [edx + 0x6c4]',
            0x53A3FB: 'mov byte ptr [eax + 0x6c8], 0',
            0x53A43A: 'fstp dword ptr [eax + 0x6b8]',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x4E6979: 'mov byte ptr [ecx + 0x70e], 0',
            0x4E698B: 'fstp dword ptr [eax + 0x534]',
            0x4E699A: 'mov byte ptr [edx + 0x538], 0',
            0x4E6A69: 'cmp edx, 0x8f',
            0x4E6A7E: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E6A87: 'je 0x4e6aae',
            0x4E6A9A: 'mov byte ptr [ecx + 0x53e], 1',
            0x4E6AA4: 'mov dword ptr [edx + 0x5a4], 2',
            0x4E6AB1: 'mov byte ptr [eax + 0x6c9], 0',
            0x4E6ABD: 'fstp dword ptr [ecx + 0x724]',
            0x4E6AC8: 'fstp dword ptr [edx + 0x6c4]',
            0x53A29A: 'mov byte ptr [eax + 0x6ca], 1',
            0x53A2A4: 'mov byte ptr [ecx + 0x830], 1',
            0x53A2B4: 'mov byte ptr [eax + 0x541], 1',
            0x53A2C4: 'cmp dword ptr [edx + 0x518], 0',
            0x53A2CB: 'je 0x53a352',
            0x53A2E0: 'call 0x5de810',
            0x53A2E8: 'fstp dword ptr [edx + 0x6bc]',
            0x53A304: 'cmp edx, 0x8e',
            0x53A316: 'cmp ecx, 0x8f',
            0x53A32E: 'call 0x5450c0',
            0x53A338: 'je 0x53a352',
            0x53A343: 'fadd qword ptr [0x107dda8]',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x5DE81A: 'fld dword ptr [eax + 4]',
        },
    )
    instructions(
        c,
        {
            0x4E6AED: 'call 0x5813c0',
            0x4E6AF7: 'je 0x4e6cbf',
            0x4E6B1C: 'add eax, 0x1278',
            0x4E6B27: 'cmp dword ptr [ecx + 0xc], 0',
            0x4E6B2B: 'jne 0x4e6c27',
            0x4E6B3A: 'mov ecx, dword ptr [eax + 0x55c]',
            0x4E6B55: 'mov eax, dword ptr [edx + 0x158]',
            0x4E6B5B: 'call eax',
            0x4E6C2D: 'and eax, 4',
            0x4E6C30: 'or eax, 0x20',
            0x4E6C33: 'jne 0x4e6c41',
            0x4E6C44: 'cmp dword ptr [edx + 0x568], 1',
            0x4E6C56: 'cmp dword ptr [ecx + 0x550], 0',
            0x4E6C68: 'mov ecx, dword ptr [eax + 0x55c]',
            0x4E6C83: 'mov eax, dword ptr [edx + 0x158]',
            0x4E6C89: 'call eax',
            0x4E6C8B: 'call 0xaeaa00',
            0x4E6C90: 'mov dword ptr [0x11885b0], eax',
            0x4E6C9E: 'mov eax, dword ptr [edx + 0x55c]',
            0x4E6CA8: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x4E6CC8: 'cmp dword ptr [eax + 0x55c], 3',
            0x4E6D02: 'call 0x5813c0',
            0x4E6D0C: 'je 0x4e6ea0',
            0x4E6D33: 'cmp dword ptr [ecx + 0x62c], 0xc',
            0x4E6D3A: 'sete dl',
            0x4E6D3D: 'add edx, 2',
            0x4E6D90: 'call 0x5542e0',
            0x4E6DB2: 'cmp eax, dword ptr [ebp - 0x10]',
            0x4E6DB5: 'je 0x4e6e62',
            0x4E6E20: 'call 0x53a560',
            0x4E6E25: 'fstp dword ptr [ebp - 0x1c]',
            0x4E6E2B: 'fcomp qword ptr [0x107a3b8]',
            0x4E6E36: 'jp 0x4e6e60',
            0x4E6E41: 'cmp dword ptr [edx + 0x55c], 3',
            0x4E6E48: 'jl 0x4e6e60',
            0x4E6E5B: 'call 0xa31600',
            0x4E6E6B: 'mov edx, dword ptr [ecx + 0x518]',
            0x4E6E71: 'cmp edx, dword ptr [ebp - 0xc]',
            0x4E6E74: 'je 0x4e6ea0',
            0x4E6E7F: 'movzx edx, byte ptr [ecx + 0x53d]',
            0x4E6E88: 'jne 0x4e6ea0',
            0x4E6E9B: 'call 0xa31600',
            0xA377B5: 'push 0x1a2f',
            0xA377D7: 'call 0xc6f680',
            0xA377E7: 'call 0xc6f680',
            0xA377FB: 'call 0xa1a8d0',
            0xA2BF24: 'cmp dword ptr [edx + 0xc], 0',
            0xA2BF2D: 'cmp dword ptr [eax + 0xc], 0x10',
            0xA2BF36: 'cmp dword ptr [ecx + 0xc], 0x80',
            0xA2BFA6: 'push 0x1b66',
            0xA2BFAB: 'call 0xc6e600',
        },
    )
    instructions(
        c,
        {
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
            0x4E433D: 'fsub dword ptr [eax + 0x6bc]',
            0x4E4349: 'fstp dword ptr [ecx + 0x724]',
            0x4E4357: 'fstp dword ptr [edx + 0x6bc]',
            0x4E4369: 'mov byte ptr [ecx + 0x539], 1',
            0x4E4378: 'fstp dword ptr [edx + 0x6b8]',
            0x4E4386: 'fstp dword ptr [eax + 0x724]',
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5E9C: 'je 0x4e5eef',
            0x4E5EAA: 'fadd dword ptr [ebp + 8]',
            0x4E5EB3: 'fstp dword ptr [edx + 0x6b8]',
            0x4E5EC5: 'fadd dword ptr [ebp + 8]',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
            0x4E5EE0: 'fadd dword ptr [ebp + 8]',
            0x4E5EE9: 'fstp dword ptr [eax + 0x6c4]',
            0x4E5EF5: 'cmp dword ptr [ecx + 0x5dc], 0xb',
            0x4E6196: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E61B2: 'cmp ecx, 0xb',
            0x4E626A: 'call 0xb3ae20',
            0x4E627C: 'add eax, 0x4bc',
            0x4E6287: 'mov dword ptr [eax], ecx',
            0x4E628F: 'mov dword ptr [eax + 4], edx',
            0x4E6298: 'mov dword ptr [eax + 8], ecx',
            0x4E63CF: 'movzx ecx, byte ptr [eax + 0x6c8]',
            0x4E63D8: 'je 0x4e64b4',
        },
    )
    reals(c, {0x53A343: single(0.1), 0x4E6E2B: 5.0})
    witnesses(
        c,
        {
            208910: '*(_BYTE *)(this + 1806) = 0;',
            208927: 'if ( *(_BYTE *)(this + 1737) != 0 )',
            208929: 'sub_53A290(this);',
            208934: '*(float *)(this + 1828) = 0.0;',
            208935: '*(float *)(this + 1732) = 0.0;',
            208941: '4) == 1 && *(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) != 0 )',
            208975: 'dword_11885B0 = sub_AEAA00();',
            208976: ')(this + 1256), *(_DWORD *)(*(_DWORD *)(this + 1488) + 1372));',
            208984: 'v11 = (*(_DWORD *)(this + 1580) == 12) + 2;',
            208989: 'v12 = sub_5542E0(v3, v4, v5, v6);',
            208993: ') != v12 && *(_BYTE *)(*(_DWORD *)(this + 1488) + 1341) == 0 )',
            209006: 'sub_A31600(*(_DWORD ***)(this + 1484), 0, *v9);',
            244536: '5DE810((float *)*(_DWORD *)(*(_DWORD *)(this + 1488) + 1304)),',
            244545: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) = 3;',
            207991: 'v61[457] = v61[457] + a2;',
            207992: 'if ( v61[431] >= (double)v61[457] )',
            208043: '*(_BYTE *)(*((_DWORD *)v61 + 372) + 1337) = 1;',
            208611: 'v61[430] = v61[430] + a2;',
            208612: 'v61[457] = v61[457] + a2;',
            208613: 'v61[433] = v61[433] + a2;',
            208664: 'sub_B3AE20((int)v61, v136, *v46);',
            208693: 'if ( *((_BYTE *)v61 + 1736) != 0 )',
            827474: ', *(_DWORD *)(v7 + 12) == 16) || *(_DWORD *)(v7 + 12) == 128 )',
            827479: 'result = sub_C6E600(7014, (char *)&v5 - (char *)&v4, &v4);',
        },
    )


def report(c, play, pool, record, check):
    verify(c)
    t = single(lookup(pool, 28, 1, 0).duration)
    for a, l, f, k, v, found in product(range(2), range(2), (0, 4, 16, 128), (0, 1), (0, 10000), range(2)):
        on, via, helper, other = actions(a, l, f, k, v)
        q = notify(Clock(bool(a)), t if found else None)
        record(
            'jumper-release',
            a,
            l,
            f,
            k,
            v,
            found,
            on,
            2 if on else 1,
            3 if on else 1,
            1 if on else 0,
            number(q.limit),
            int(q.active),
            number(q.elapsed),
            via,
            helper,
            other,
        )
    for args in product(range(2), (8, 12), (2, 3), range(2), range(2), (3.75, 5)):
        record('jumper-confirm', *args, args[0], confirm(*args))
    rows = table('步', '通知', '原 1828', '1720', '1732', '1828', '1724', '1737/38', '到期')
    for tag, clip in play.items():
        for p in range(2):
            times = timing(clip, p, 0.125)
            for i, atom, old, u, probe, done in simulate(times, t, 0.125):
                record(
                    'jumper-clock',
                    tag,
                    p,
                    i,
                    atom,
                    int(old.armed),
                    int(old.active),
                    number(old.elapsed),
                    int(old.armed and atom == 'ShootOut'),
                    *map(number, u[2:]),
                    number(probe),
                    int(done),
                    int(u.armed),
                    int(u.active),
                )
                if (
                    tag == 'M'
                    and p
                    and (i < 2 or i == times.shoot - 1 or atom or done or probe and probe + 0.125 >= t)
                ):
                    rows.append(
                        row(
                            i,
                            atom or '—',
                            number(old.elapsed),
                            *map(number, u[2:]),
                            f'{int(u.armed)}/{int(u.active)}',
                            int(done),
                        )
                    )
    for limit, prior, dt in product((0, 0.5, t), (0, 0.375, 0.5, 1.5, 1.625), (0.0625, 0.125)):
        u, v, done = tick(Clock(False, True, 0.5, 0, prior, limit), dt)
        record(
            'jumper-boundary',
            number(limit),
            prior,
            dt,
            number(v),
            ('>' if v > limit else '=' if v == limit else '<'),
            int(done),
            number(u.elapsed),
            number(u.early),
            number(u.limit),
        )
    document(
        'release',
        '按下、離手、片尾和到期：C 的兩次起算',
        [
            [
                '## 先讀舊段，後改組，計時又在後面',
                '',
                '第 0 步是[第 13 步 2 先按](steal-example.md)。`485273` 已推過舊段，`48541B → 4CCEE0 → 4CCF75` 的 D 路徑才有 `4BEF80 → 4E2E80`；`48543F` 是之後的 S 路。`485512` 重讀組，11 到 `48561F → 49B050`（3 不在那六號），再到 `4859C3 → 4E4270`。所以第 0 步可先加 .125，**11:3 的槽卻要下一步才推**。',
                '* `53A3D0` 先清 C+1736/37/38 和若干秒欄，`4E3735` 置 +1737。`4E5E93` 後只要仍置，就把 dt 加到 +1720、+1828、+1732。組 11 末段 `4E626A` 還問當時的 ORIGIN 寫 C+1212 起，非[通知鍵的靜態取樣](jumper-origin.md)。',
                '* `ShootOut → 4E6960` 清 +1806、B+1332、+1336。**若 +1737**：`53A290` 置 +1738/+2096、B+1345；有 B+1304 才由 `5DE810` 讀解 +4 到 +1724（3 不加 .1）。有無解都寫 B+1272=3。回來置 B+1342=1、寫角色 2。其後不問 +1737，均清 +1737、+1828、+1732。',
                '* 同一次逐員已能從 +1738 加完整 dt，沒看到只加通知後的餘秒。只看這條路、+1736 不再置、不中斷、[片尾](jumper-notices.md)沒插隊。給 28 success 0、.125、有過渡。列 `4E4270` **之後**的欄位。',
                *rows,
                '',
                '到期前的最後一次比較值見 `jumper-clock.probe`。先存差額，卻又清零。`jumper-boundary` 是獨立比較例，不把起點都當可達；**相等還沒到期**。B+1280、V+2064 是別兩個量。',
            ],
            [
                '## 6703 在置球 3 的條件外',
                '',
                '`jumper-release` 給原角色、球狀態各 1，+1342、+1724、+1738 原零，kind 是 C+1384。假設 `5813C0` 兩次相同。單測無解但已掛旗時，+1724 仍零，下一次正 dt 就超過；**不據此繼續當有效解讀**。',
                '1. local 且 F=0 就把 B+1372 交 L.v86。F 非零的 `and 4; or 20h` 非零，還看 kind=1、B+1360 非零。Game `A2BED0` 自己再限 F=0/16/128 才進 7014 幫手。',
                '2. local 在 `4E6C8B` 再取一次 `AEAA00` 到 11885B0，`4E6CBA → A37780` 的兩欄是 P 首值與 B+1372。**未過抽值、甚至未啟動**也能走到，並非 [6702 或比分](jumper-score.md)。',
                '3. local 再查解。`jumper-confirm`：B+1372 符合 `2+(C+1580==12)` 時，不同指標且 +1341 零才交 1；不符時，11:3 按實際距 L+356 的單精度值 <5 且分值至少 3 才交 0。表空格表示未見這個呼叫，不是交 0。',
            ],
        ],
        check,
    )
