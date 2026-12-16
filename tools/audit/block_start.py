"""Why 11:1 and 11:3 are different even before a block. Start from an already selected 1007."""

from itertools import product
from typing import NamedTuple

from block_prior import Snapshot, test, text
from block_probe import SHORT, document
from block_range import band, gate, place
from board_context import Candidate
from board_live import STAND
from client import instructions, require, row, table
from client import single as f
from creation_ui import csv, witnesses
from jumper_ball import DT
from jumper_notices import ending, timing
from jumper_pool import lookup
from jumper_probe import APPLY, CHOOSE
from jumper_release import Clock, actions, confirm, notify, tick
from jumper_route import choices, follow, routes
from jumper_shared import alias
from opening_probe import string
from passing_probe import hx, indexed
from releases import query_time
from steal_probe import number
from step_probe import reals

TABLES = {
    'block-branches': 'local fn order pc op operand next',
    'block-jump': 'list name frames rate raw time Q V2068 prior Cshoot Cend Dshoot Dend',
    'block-press': 'list prior preAdd order step who C2pair C1737 C1738 t B1272 gateVA target status drawVA',
    'block-old': 'sequence n reply backup B1360 B1341 original fresh DfromJ sameLookup sameJ T confirm site6703 equal',
}
TOKEN = 10000
END = 0x4E6EB0


def reviewed(c, local):
    # As in jumper_route, except +1509=1 now skips BOTH the lookup and the 21:3 intervention.
    a, b = choices(local, True)
    a.add(0x4E368B)
    d = {0x4E708A, 0x4E7B12, 0x4E7D14, 0x4E850C, 0x4E81D3 if local else 0x4E811B, 0x4E8732, 0x4E87D9}
    first, second = routes(c, local)

    def calls(seq):
        return [p for p, op, _, _ in seq if op == 'call']

    for fn, stop, t, expected in (
        (APPLY, 0x4E373C, a, [p for p in calls(first) if p not in (0x4E36A1, 0x4E36C7, 0x4E36EC)]),
        (CHOOSE, 0x49D7D7, b, calls(second)),
        (END, 0x4E899E, d, ending(c, local, False)),
    ):
        steps = list(follow(c.asm(fn), fn, stop, t))
        require(calls(steps) == expected, f'11:1 {fn:X} calls')
        yield fn, steps


class Press(NamedTuple):
    current: Snapshot
    key: int | None
    via: int | None
    target: int | None
    reason: str
    draw: int | None


def chances(route, clip, *, before=False, prior=True, pre_add=False):
    """No key carried over. Five independent steps, 11:1 with a nonair 13:success:0 and no notices from C7."""
    start = timing(clip, prior, DT)
    old = tick(Clock(), DT)[0] if pre_add else Clock()
    for j in range(1, 6):
        elapsed = j - int(before)
        if elapsed == start.shoot:
            old = notify(old, 0.969211)
        if elapsed:
            old = tick(old, DT)[0]
        s = Snapshot(
            j,
            Candidate(2, 11, 1, old.armed),
            old.active,
            old.elapsed,
            None,
            3 if elapsed >= start.shoot else 1,
            STAND,
            (),
        )
        q = test(s, route.classes)
        g = gate(place(), band(1), s.t) if q.target == SHORT else None
        yield Press(s, q.key, q.site, q.target, g.reason if g else '已離手', g.draw if g else None)


def copies(pool, old, current, flag, *, local=True):
    """B+1304 and the J snapshot predate a change to +1360. No new assignment to +1304."""
    a = old, 13, 0
    b = current, 13, 0
    present, fresh, same = alias(pool, True, a, b)
    require(present and fresh, 'two lookups')
    ans = confirm(local, 8, 2, same, flag, 3.75)
    return lookup(pool, 13, old, 0), lookup(pool, 13, current, 0), same, ans


def verify(c, route, motions):
    require(route.classes[1] == 1 and 1 not in route.mapping and 1 in route.four, '11:1 key')
    name = 'B_STAND_JUMPSHOT_SHORT_1'
    (motion,) = motions[11, 1]
    require(motion.va == 0x4407FF and motion.name == name and motion.aux == 0, '11:1 name')
    require(
        indexed(c, 0x444E54, 0) == 0x4407F7
        and indexed(c, 0x539E94, 10, 0x539EDC) == 0x5362DA
        and indexed(c, 0x921C04, 0, 0x921C74) == 0x920A1E,
        'C and D code 1',
    )
    require(
        string(c, 0x4407F7) == string(c, 0x920A44) == name and string(c, 0x920A1E) == 'ShootOut', 'same names'
    )
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA187B0: 'call 0x4e2e80',
            0xA16A70: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x48561F: 'call 0x49b050',
            0x4859C3: 'call 0x4e4270',
            0xA16EEA: 'call eax',
            0x4E2F1D: 'call 0x5813c0',
            0x4E2F27: 'jne 0x4e2f7d',
            0x4E2F38: 'mov dword ptr [edx + 0x550], eax',
            0x4E2F4D: 'mov dword ptr [edx + 0x554], eax',
            0x4E2F62: 'mov dword ptr [edx + 0x558], eax',
            0x4E2F77: 'mov dword ptr [edx + 0x55c], eax',
            0x4E2FEE: 'mov byte ptr [eax + 0x53d], 0',
            0x4E3632: 'call edx',
            0x4E365D: 'call 0xb3bac0',
            0x4E367E: 'cmp dword ptr [ebp + 8], 0xb',
            0x4E3688: 'cmp ecx, 3',
            0x4E368B: 'jne 0x4e36f1',
            0x4E36A1: 'call edx',
            0x4E36F7: 'call 0x53a3d0',
            0x4E371D: 'call 0x52cf00',
            0x4E372A: 'call 0x49bdc0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x53EC6C: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x53EC84: 'call 0x43e160',
            0x53EC8C: 'cmp eax, -1',
            0x49C0CD: 'call 0x53ec60',
            0x49C329: 'call 0x5813c0',
            0x49C333: 'je 0x49cff6',
            0x49D5B1: 'call 0x5542e0',
            0x49D5C2: 'mov dword ptr [edx + 0x518], eax',
            0x49D633: 'mov ecx, dword ptr [eax + 0x550]',
            0x49D639: 'mov dword ptr [ebp - 0x7c], ecx',
            0x49D648: 'mov ecx, dword ptr [eax + 0x554]',
            0x49D64E: 'mov dword ptr [ebp - 0x78], ecx',
            0x49D65D: 'mov ecx, dword ptr [eax + 0x558]',
            0x49D663: 'mov dword ptr [ebp - 0x74], ecx',
            0x49D669: 'fld dword ptr [0x1079ee4]',
            0x49D673: 'fld1',
            0x49D6A1: 'mov eax, dword ptr [edx + 0x138]',
            0x49D6A7: 'call eax',
            0x49D6B3: 'call 0x5813c0',
            0x49D6BD: 'je 0x49d7aa',
            0x49D7A8: 'call eax',
            0x49D7BD: 'call 0x5493e0',
        },
    )
    instructions(
        c,
        {
            0x4407F0: 'jmp dword ptr [edx*4 + 0x444e54]',
            0x4407FF: 'call 0x4459c0',
            0x440804: 'mov dword ptr [ebp - 0x1c], 0',
            0x44080B: 'cmp dword ptr [ebp + 0x14], 0',
            0x440817: 'mov dword ptr [eax], ecx',
            0x5362EA: 'sub ecx, 2',
            0x5362F3: 'cmp dword ptr [ebp - 0xbdc], 0xc0',
            0x5362FD: 'ja 0x537b88',
            0x537B9F: 'call 0x43e550',
            0x537BBA: 'cmp dword ptr [ebp - 0x2e8], 0',
            0x537BC1: 'jne 0x537cec',
            0x537BD4: 'call 0x5450c0',
            0x537BDE: 'je 0x537c66',
            0x537CA6: 'push 0',
            0x537CA9: 'fld dword ptr [0x1079ee4]',
            0x537CB3: 'fld1',
            0x537CCE: 'push 0',
            0x537CE1: 'call eax',
            0x919B42: 'call 0x920080',
            0x9200BB: 'cmp ecx, 0x8f',
            0x9200FA: 'sub edx, 0x49',
            0x92010A: 'ja 0x92089d',
            0x9208B3: 'call 0x43e550',
            0x920905: 'call 0x926870',
            0x920934: 'cmp dword ptr [eax + 0x1ad8], 0',
            0x92093D: 'jmp 0x921aca',
            0x920942: 'push 0',
            0x920950: 'call 0x915b70',
            0x92096E: 'sub ecx, 6',
            0x920981: 'ja 0x9209d8',
            0x9209F1: 'sub eax, 1',
            0x920A10: 'movzx edx, byte ptr [ecx + 0x921c74]',
            0x920A17: 'jmp dword ptr [edx*4 + 0x921c04]',
            0x920A8F: 'call 0xb3b450',
            0x920A95: 'fstp dword ptr [esp]',
            0x920A9E: 'mov ecx, dword ptr [edx + 0x1ad8]',
            0x920AA4: 'call 0x916430',
            0x91643D: 'fstp dword ptr [eax + 0x814]',
            0x4E7B08: 'call 0x53ec60',
            0x4E7B12: 'je 0x4e7cdf',
            0x4E8509: 'cmp ecx, 1',
            0x4E850C: 'je 0x4e854c',
            0x4E854C: 'jmp 0x4e8713',
            0x4E872B: 'call edx',
            0x4E8732: 'je 0x4e87cc',
            0x4E8962: 'call 0x52d1a0',
            0x4E8967: 'push 0x13',
            0x4E8971: 'call 0x52cf00',
            0x4E898C: 'call eax',
            0x4E8994: 'mov dword ptr [ecx + 0x6d0], 0',
        },
    )
    instructions(
        c,
        {
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5E9C: 'je 0x4e5eef',
            0x4E5EB3: 'fstp dword ptr [edx + 0x6b8]',
            0x4E5EBF: 'fld dword ptr [eax + 0x724]',
            0x4E5EC5: 'fadd dword ptr [ebp + 8]',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
            0x4E5EF5: 'cmp dword ptr [ecx + 0x5dc], 0xb',
            0x4E626A: 'call 0xb3ae20',
            0x4E627C: 'add eax, 0x4bc',
            0x52F96C: 'call 0x4e6960',
            0x4E6A69: 'cmp edx, 0x8f',
            0x4E6A7E: 'movzx edx, byte ptr [ecx + 0x6c9]',
            0x4E6A87: 'je 0x4e6aae',
            0x4E6A8C: 'call 0x53a290',
            0x4E6A9A: 'mov byte ptr [ecx + 0x53e], 1',
            0x4E6AA4: 'mov dword ptr [edx + 0x5a4], 2',
            0x4E6AB1: 'mov byte ptr [eax + 0x6c9], 0',
            0x4E6ABD: 'fstp dword ptr [ecx + 0x724]',
            0x4E6AC8: 'fstp dword ptr [edx + 0x6c4]',
            0x4E6AED: 'call 0x5813c0',
            0x4E6AF7: 'je 0x4e6cbf',
            0x4E6B27: 'cmp dword ptr [ecx + 0xc], 0',
            0x4E6B55: 'mov eax, dword ptr [edx + 0x158]',
            0x4E6B5B: 'call eax',
            0x4E6CBA: 'call 0xa37780',
            0x4E6D02: 'call 0x5813c0',
            0x4E6D0C: 'je 0x4e6ea0',
            0x4E6D33: 'cmp dword ptr [ecx + 0x62c], 0xc',
            0x4E6D4C: 'mov edx, dword ptr [ecx + 0x558]',
            0x4E6D5C: 'mov edx, dword ptr [ecx + 0x550]',
            0x4E6D6C: 'mov edx, dword ptr [ecx + 0x554]',
            0x4E6D90: 'call 0x5542e0',
            0x4E6DB2: 'cmp eax, dword ptr [ebp - 0x10]',
            0x4E6DB5: 'je 0x4e6e62',
            0x4E6E6B: 'mov edx, dword ptr [ecx + 0x518]',
            0x4E6E71: 'cmp edx, dword ptr [ebp - 0xc]',
            0x4E6E74: 'je 0x4e6ea0',
            0x4E6E7F: 'movzx edx, byte ptr [ecx + 0x53d]',
            0x4E6E88: 'jne 0x4e6ea0',
            0x4E6E90: 'push 1',
            0x4E6E9B: 'call 0xa31600',
            0x53A29A: 'mov byte ptr [eax + 0x6ca], 1',
            0x53A2A4: 'mov byte ptr [ecx + 0x830], 1',
            0x53A2B4: 'mov byte ptr [eax + 0x541], 1',
            0x53A2C4: 'cmp dword ptr [edx + 0x518], 0',
            0x53A2E0: 'call 0x5de810',
            0x53A2E8: 'fstp dword ptr [edx + 0x6bc]',
            0x53A304: 'cmp edx, 0x8e',
            0x53A316: 'cmp ecx, 0x8f',
            0x53A32E: 'call 0x5450c0',
            0x53A343: 'fadd qword ptr [0x107dda8]',
            0x53A34C: 'fstp dword ptr [eax + 0x6bc]',
            0x53A35B: 'mov dword ptr [edx + 0x4f8], 3',
            0x5450D5: 'cmp dword ptr [ebp - 8], 0xb',
            0x5452B3: 'cmp eax, 0xab',
            0x5452BE: 'cmp ecx, 0xaf',
            0x5452CA: 'cmp edx, 0xb0',
            0x5452D6: 'cmp eax, 0xb4',
            0x5452E1: 'cmp ecx, 0xb8',
            0x5452ED: 'cmp edx, 0xb9',
        },
    )
    reals(c, {0x49D669: f(0.1), 0x537CA9: f(0.1), 0x53A343: f(0.1)})
    witnesses(
        c,
        {
            134515: 'sub_4459C0((int)v5, "B_STAND_JUMPSHOT_SHORT_1");',
            207376: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1360) = a9;',
            207388: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1341) = 0;',
            207505: 'if ( a2 == 11 && a3 == 3 )',
            207514: 'sub_53A3D0(this);',
            207517: '*(_BYTE *)(this + 1737) = 1;',
            208609: 'if ( *((_BYTE *)v61 + 1737) != 0 )',
            208612: 'v61[457] = v61[457] + a2;',
            208664: 'sub_B3AE20((int)v61, v136, *v46);',
            208927: 'if ( *(_BYTE *)(this + 1737) != 0 )',
            208929: 'sub_53A290(this);',
            208931: '*(_DWORD *)(this + 1444) = 2;',
            208934: '*(float *)(this + 1828) = 0.0;',
            208976: ')(this + 1256), *(_DWORD *)(*(_DWORD *)(this + 1488) + 1372));',
            208989: 'v12 = sub_5542E0(v3, v4, v5, v6);',
            208993: ') != v12 && *(_BYTE *)(*(_DWORD *)(this + 1488) + 1341) == 0 )',
            209465: '*(this + 436) = 0.0;',
            244536: '5DE810((float *)*(_DWORD *)(*(_DWORD *)(this + 1488) + 1304)),',
            244542: '*(float *)(this + 1724) = *(float *)(this + 1724) + 0.10000000149011612;',
            244545: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) = 3;',
            246756: '1 && sub_43E160(*(unsigned __int8 *)(this + 1528), &v2) != -1;',
            250101: 'a2 == 175 || a2 == 176 || a2 == 180 || a2 == 184 || a2 == 185;',
            702175: 'v83 = sub_B323E0(&v163, "ShootOut");',
            702177: 'v82 = sub_B323E0(&v162, "B_STAND_JUMPSHOT_SHORT_1");',
            702179: 'v3 = sub_B3B450((_DWORD *)this, *(_DWORD *)(this + 1820), *v82, *v83);',
            702180: 'result = sub_916430(*(float **)(this + 6872), v3);',
            696265: '*(this + 517) = a2;',
        },
    )


def report(c, route, motions, shooters, pool, record, check):
    from block_apply import receive

    verify(c, route, motions)
    for local in range(2):
        for fn, path in reviewed(c, local):
            for i, (pc, op, arg, nxt) in enumerate(path, 1):
                if op == 'call' or op.startswith('j'):
                    record('block-branches', local, hx(fn), i, hx(pc), op, arg, hx(nxt))
    grid = table('表', '格', '秒', 'Q', 'C 離手／尾', 'D 的 +2068 寫入 V')
    order = table('先更新', '出手前另加一步', '各步 t（含離手後）', '選 4F80F0', '到 4F9296')
    for tag, prior in product(('M', 'F'), range(2)):
        clip = shooters[1, tag]
        ((event, sec),) = ((e, clip.event_time(e.name)) for e in clip.events if e.name == 'ShootOut')
        raw = f(sec)
        q = query_time(sec)
        tm = timing(clip, prior, DT)
        record(
            'block-jump',
            tag,
            motions[11, 1][0].name,
            clip.frames,
            number(clip.rate),
            event.raw.hex(),
            number(raw),
            number(q),
            number(raw),
            prior,
            *tm,
            *tm,
        )
        if prior:
            grid.append(row(tag, clip.frames, number(raw), number(q), f'{tm.shoot}/{tm.end}', number(raw)))
        for early, first in product(range(2), range(2)):
            presses = list(chances(route, clip, before=first, prior=prior, pre_add=early))
            for hit in presses:
                s = hit.current
                record(
                    'block-press',
                    tag,
                    prior,
                    early,
                    7 if first else 2,
                    s.step,
                    hit.key,
                    text((s.other.group, s.other.no)),
                    int(s.other.armed),
                    int(s.active),
                    number(s.t),
                    s.state,
                    hx(hit.via),
                    hx(hit.target),
                    hit.reason,
                    hx(hit.draw),
                )
            if prior and tag == 'M':
                order.append(
                    row(
                        7 if first else 2,
                        early,
                        csv(number(t.current.t) for t in presses),
                        csv(t.current.step for t in presses if t.target == SHORT),
                        csv(t.current.step for t in presses if t.draw),
                    )
                )
    rows = table('套用到這裡', 'B+1360', 'B+1341', '+1304 原解', '再查', 'T', 'A31600(1)')
    for name, seq in {
        '無': (),
        '一': (1,),
        '一三': (1, 3),
        '一五': (1, 5),
        '二五': (2, 5),
        '七五': (7, 5),
        '一零': (1, 0),
        '三': (3,),
        '零': (0,),
        '另清': (None,),
    }.items():
        current, flag, backup = TOKEN, False, 0
        for i, v in enumerate((None, *seq)):
            if v is not None:
                reply = receive(8, v, b1360=current, backup=backup)
                current, flag, backup = reply.b1360, flag or reply.set1341, reply.backup
            elif i:
                current = 0
            old, new, same, ans = copies(pool, TOKEN, current, flag)
            check_j = alias(pool, True, (TOKEN, 13, 0), (TOKEN, 13, 0))[2]
            require(check_j, 'unchanged J')
            local = actions(True, True, 0, 1, current)
            record(
                'block-old',
                name,
                i,
                v,
                backup,
                current,
                int(flag),
                old.tag,
                new.tag,
                old.tag,
                int(same),
                int(check_j),
                str(old.duration),
                ans,
                hx(0x4E6CBA if local[3] else None),
                int(current == TOKEN),
            )
            if i == len(seq):
                rows.append(row(name, current, int(flag), old.tag, new.tag, old.duration, ans or '—'))
    document(
        'start',
        '另給 11:1，從第幾步起算？',
        [
            [
                '這一球**從已有 `1007` 起**，不把 [11:3](jumper-route.md) 的按鍵、抽值或打斷挪過來。看 7 的 Game，M+104=7，2 非本機、C+1384 給 1，F=0、K=2、階段 1、6049 開、C2+2244 不等於 2。先前 B=1，給 `1007` 交 11:1、`(−6.75,0,0)`，a8=0、a9…12=(10000,13,0,2)。+1376 同 10000。',
                '',
                '* `A187B0 → 4E2E80` 抄四欄，清 B+1341、+1347。朝向照一般臂；`4E368B` 跳過 v76，沒叫打斷 7 的 `51E890`。`53A3D0` 清鐘，`52CF00` 改組號，`49BDC0(0)` 非本機臂仍查 ORIGIN，沒呼 `553D10` 重選；`49D5B1` 直接以現有三欄取解存 B+1304，J+32/36/40 留這三欄；C.v78 之後排 J。返回 `4E3735` 才置 C2+1737。',
                '* 名 `B_STAND_JUMPSHOT_SHORT_1`。C.v78 的子號先減 **2**，1 下溢，`5362FD` 直接跳 `537B88`；第四參數取 0，`5450C0` 假，`537CE1` 有 .1f 過渡。D 組 11 走 `920905 → 926870`，給 +6956=.1f。若 D2 還連 V，清 V+2124，`920A8F → B3B450` 另把 ShootOut 秒經 `916430` 寫 V+2068，**沒加 .1f**。',
                '* `block-branches` 核對開頭至 `4E373C`、選解至 `49D7D7`、片尾至 `4E899E` 的呼叫與跳轉，含另給的本機分支。指令次序從 1 數，不展開呼叫。片尾假設沒有改段、方向或 73/74 等例外，`4E850C` 跳到 `4E854C`，回 1:19，清 +1744，**不清出手鐘**。',
                *grid,
            ],
            [
                '## 7 最早和最晚可以在哪一步比較',
                '',
                '第 1 步起每步 .125，**第 1 步即首推**，假定 C、D 有舊段，表上各自起算。下表 M，C7 站姿、只此一人選，逐步各自獨立按一次 D，且保持[近例](block-range.md)的讀值。`preAdd=0` 是 2 的 `1007` 在第一次推段前由 v14 套用。`preAdd=1` 另給在上一步推段後就改了組、已經跑過一次 `4859C3`。',
                *order,
                '',
                '`4E4270` 的 +1828 是逐員後段才加；`ShootOut` 先清，開 +1738，同步就能再加 .125。**離手後**相同的秒數卻已不能由 v71 走到 `4F80F0`。`4E626A`、`50DAB2` 又各有 ORIGIN 回寫，此處是指定讀點，未固定真人跑位。',
            ],
            [
                '## 收到 1，會重新挑一條 fail 軌跡嗎？',
                '',
                '初解 `13:success:0`，+2196、B+1341 初零。只依序取[套用](block-apply.md)的三欄效果，無額外寫入，另清只改 +1360 為 0。再讓 **2 本機**讀到同一局面、區 8、兩分、`5813C0` 過，兩個重查都假設[同一管理器](jumper-shared.md)。',
                *rows,
                '',
                '* `ShootOut` 的 `53A290` 先用 **B+1304 原指標**取 T。11:1 不是 142/143 或 `5450C0` 加秒的六號。`4E6D90` 再查用的卻是**當時** B+1364/60/68；分值與區相配時，指標不同**且** B+1341 零才到 `4E6E9B`。這裡不把重查結果寫回 +1304。',
                '* 7 本機看 2 離手，不走 `4E6CBA` 的 6703 和重查。另看 2 本機，即使已清 +1737 而 `ShootOut` 仍能到 `4E6960`，也不能僅因此排除 6703。D 取的是 J 快照，而 +1744、B+1360 和舊解都有不同用途。',
            ],
        ],
        check,
    )
