"""Join the seven throw numbers to the delayed receiver arm and both playback clocks."""

from itertools import product
from typing import NamedTuple

from alley_launch import timing
from alley_probe import JUMPS, PASSES, document
from client import instructions, require, row, single, table
from creation_ui import witnesses
from jumper_route import follow
from passing_notices import trace, window
from passing_playback import zero_set
from passing_probe import CHAR, hx, indexed, slots
from passing_receiver import elapsed, lookup
from passing_sender import compares, delay
from passing_timing import LISTS
from steal_probe import number
from step_probe import reals

TABLES = {
    'alley-link': 'kind m local ordinal N C1511 set1511 v124 Nsource idle v99 send2 nextVA',
    'alley-wait': 'm receiver lookup7 name event C1672 pending7 store entry11 extra20 speed trans',
    'alley-schedule': 'm sender receiver previous dt d W readback U apply9 apply7 out firstIn nextAlley end9 end7',
}
KINDS = {13: PASSES[:-1], 14: (92,), 16: (59, 60, 92)}
EXTRA = {
    0x514EF1,
    0x515147,
    0x5152F2,
    0x51542F,
    0x515530,
    0x51576C,
    0x515B85,
    0x515D41,
    0x515F2F,
    0x515F74,
    0x515F9F,
    0x516224,
}


def jump(m):
    require(m in PASSES, 'outside 7 launches')
    return 42 if m == 92 else 20 if m in (63, 64) else 19


def choices(kind, m, local):
    require(m in KINDS[kind], 'unexpected 5137E0 tuple')
    if kind == 14:
        return {0x514817, 0x5149FC} | ({0x514C15} if local else set())
    if kind == 13:
        ret = {0x514817}
        if m == 63:
            ret.add(0x514A19)
        elif m != 64:
            ret.add(0x514A22)
        if m == 61:
            ret.add(0x514A47)
        elif m != 62:
            ret.add(0x514A50)
            if local:
                ret.add(0x514AC9)
        return ret
    return (
        EXTRA
        | {0x51482D, 0x514873}
        | ({0x514845} if m != 92 else set())
        | ({0x5148EC, 0x51609C} if local else {0x516154})
    )


def dispatch(c, kind, m, local):
    code = c.asm(0x5137E0)
    rows = list(follow(code, 0x514813, 0x5162A9, choices(kind, m, local)))
    sets = [(p, int(a.split(', ')[1], 0)) for p, o, a, _ in rows if o == 'mov' and '0x5e7],' in a]
    calls = [rows[i + 1][0] for i, (_, o, a, _) in enumerate(rows) if o == 'mov' and a.endswith('+ 0x1f0]')]
    idle = [rows[i + 1][0] for i, (_, o, a, _) in enumerate(rows) if o == 'mov' and a.endswith('+ 0x18c]')]
    pending = [p for p, o, a, _ in rows if o == 'mov' and '0x680], 1' in a]
    sends = [(p, nxt) for p, o, a, nxt in rows if (o, a) == ('call', '0x49df50')]
    expected = {13: [0x514B5F], 14: [0x514CAD], 16: [0x514984, 0x516086]}[kind]
    require(calls == expected and [v for _, v in sets] == [jump(m)] + [1] * (kind == 16), '5137E0 delayed arms')
    for i, ((store, v), target, wait, stand, (send, nxt)) in enumerate(
        zip(sets, calls, pending, idle, sends, strict=True)
    ):
        require(store < target < wait < stand < send, 'call order')
        yield (
            (5 if kind == 16 else 1),
            v,
            hx(store),
            hx(target),
            'a5' if i else 'C1680',
            i,
            hx(stand),
            hx(send),
            hx(nxt),
        )


def receiver(c, m):
    yes = {0x51699B, 0x516A0E}
    if m < 62:
        yes.add((0x516A81, 0x516A8A, 0x516A93)[m - 59])
    if m > 62:
        yes.add(0x516A9C)
    if m == 63:
        yes.add(0x516B0F)
    if m == 92:
        yes.add(0x516B18)
    rows = list(follow(c.asm(0x516750), 0x516994, 0x51860A, yes))
    ((pc, j),) = [(p, int(a.split(', ')[1], 0)) for p, o, a, _ in rows if o == 'mov' and '0x5f0],' in a]
    require(j == jump(m) and rows[-4][2].endswith('0x5ec], 7'), 'receiver pending number')
    return pc, j


def scheduled(fn, dt, limit, old=0):
    require(single(dt) > 0, 'positive clock increment')
    for i in range(1, 129):
        done, _, old, _ = fn(1, old, dt, limit)
        if done:
            return i
    raise ValueError('exceeded sample horizon')


def notices(clip, dt, previous=True, speed=1, transition=0.1):
    w = window(clip.frames, clip.rate, speed, transition, previous, True)
    return tuple(trace(w, dt, clip.events))


def step(ticks, key):
    (i,) = [i for i, t in enumerate(ticks, 1) if key in t.notices]
    return i


class Plan(NamedTuple):
    tx: int
    rx: int
    out: int
    first: int
    alley: int
    end_tx: int
    end_rx: int


def plan(clips, m, dt=1 / 16, *, sender='M', receiver='M', previous=True, d=4.5, w=0, read=False):
    a, b = clips[9, m, sender], clips[7, jump(m), sender]
    t = timing(d, a.event_time('PassOut'), b.event_time('PassIn'), w=w)
    if read:
        t = t.read()
    tx = scheduled(delay, dt, t.w)
    rx = scheduled(elapsed, dt, t.u)
    s, r = notices(a, dt, previous), notices(clips[7, jump(m), receiver], dt, previous)
    return t, Plan(
        tx,
        rx,
        tx + step(s, 'PassOut'),
        rx + step(r, 'PassIn'),
        rx + step(r, 'Alleyoop'),
        tx + len(s),
        rx + len(r),
    )


def verify(c):
    slots(c, CHAR, {20: 0x47D770, 78: 0x534ED0, 99: 0x49B900, 124: 0x516750})
    require(not set(PASSES) & zero_set(c), '9 transition branch')
    require(not set(PASSES) & set(compares(c, 0x498410, 0, 0x498900)), '498410 on throws')
    require([indexed(c, 0x53A050, n - 3, 0x53A060) for n in JUMPS[:3]] == [0x538BF8] * 3, '7 jump playback')
    for low, high in [
        (0x514D23, 0x514EEE),
        (0x515113, 0x515144),
        (0x5152EF, 0x5152EF),
        (0x51542C, 0x51542C),
        (0x51552D, 0x51552D),
        (0x5156DA, 0x515769),
        (0x515F44, 0x515F71),
        (0x5160A6, 0x51613D),
    ]:
        require(not set(KINDS[16]) & set(compares(c, 0x5137E0, low, high)), hx(low))
    instructions(
        c,
        {
            0x514813: 'cmp dword ptr [ebp + 0x3c], 0x10',
            0x514821: 'cmp eax, 0x3f',
            0x51482A: 'cmp ecx, 0x40',
            0x514842: 'cmp eax, 0x5c',
            0x514867: 'cmp eax, 0x3d',
            0x514870: 'cmp ecx, 0x3e',
            0x5148E2: 'call 0x5813c0',
            0x51493E: 'mov ecx, dword ptr [ebp + 0x3c]',
            0x514943: 'fld dword ptr [ebp + 0x28]',
            0x51494F: 'mov eax, dword ptr [edx + 0x690]',
            0x51495C: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x514965: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x51496A: 'mov edx, dword ptr [ebp + 8]',
            0x51497E: 'mov eax, dword ptr [edx + 0x1f0]',
            0x514984: 'call eax',
            0x51498C: 'mov byte ptr [ecx + 0x680], 1',
            0x514999: 'mov dword ptr [edx + 0x5dc], 1',
            0x5149A9: 'mov byte ptr [eax + 0x5e5], 1',
            0x5149B9: 'mov dword ptr [ecx + 0x5ec], edx',
            0x5149C8: 'mov byte ptr [eax + 0x5f0], cl',
            0x5149CE: 'push 0',
            0x5149E4: 'call edx',
            0x5149E6: 'push 2',
            0x5149EE: 'call 0x49df50',
            0x5149F3: 'jmp 0x514d23',
            0x5149F8: 'cmp dword ptr [ebp + 0x3c], 0xd',
            0x514A08: 'mov dword ptr [eax + 0x690], 1',
            0x514A16: 'cmp ecx, 0x3f',
            0x514A1F: 'cmp edx, 0x40',
            0x514A44: 'cmp edx, 0x3d',
            0x514A4D: 'cmp eax, 0x3e',
            0x514ABF: 'call 0x5813c0',
            0x514B1B: 'mov edx, dword ptr [ebp + 0x3c]',
            0x514B20: 'fld dword ptr [ebp + 0x28]',
            0x514B2C: 'mov ecx, dword ptr [eax + 0x690]',
            0x514B39: 'mov eax, dword ptr [edx + 0x4e8]',
            0x514B42: 'movzx edx, byte ptr [ebp + 0xc]',
            0x514B47: 'mov eax, dword ptr [ebp + 8]',
            0x514B59: 'mov eax, dword ptr [edx + 0x1f0]',
            0x514B5F: 'call eax',
            0x514B94: 'mov dword ptr [ecx + 0x5ec], edx',
            0x514BA3: 'mov byte ptr [eax + 0x5f0], cl',
            0x514BA9: 'push 0',
            0x514BBF: 'call edx',
            0x514BC1: 'push 2',
            0x514BC9: 'call 0x49df50',
            0x514BD0: 'jmp 0x5162a9',
            0x514BDA: 'cmp dword ptr [ebp + 0x3c], 0xe',
            0x514BEA: 'mov dword ptr [eax + 0x690], 1',
            0x514C0B: 'call 0x5813c0',
            0x514C67: 'mov ecx, dword ptr [ebp + 0x3c]',
            0x514C6C: 'fld dword ptr [ebp + 0x28]',
            0x514C78: 'mov eax, dword ptr [edx + 0x690]',
            0x514C85: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x514C8E: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x514C93: 'mov edx, dword ptr [ebp + 8]',
            0x514CA7: 'mov eax, dword ptr [edx + 0x1f0]',
            0x514CAD: 'call eax',
            0x514CE2: 'mov dword ptr [ecx + 0x5ec], edx',
            0x514CF1: 'mov byte ptr [eax + 0x5f0], cl',
            0x514CF7: 'push 0',
            0x514D0D: 'call edx',
            0x514D0F: 'push 2',
            0x514D17: 'call 0x49df50',
            0x514D1E: 'jmp 0x5162a9',
            0x515B80: 'cmp eax, 0xba',
            0x515D3C: 'cmp eax, 0xbe',
            0x515F18: 'cmp dword ptr [ecx + 0x690], 0',
            0x515F25: 'cmp dword ptr [ebp + 0x3c], 1',
            0x515F2B: 'cmp dword ptr [ebp + 0x3c], 5',
            0x515F98: 'cmp dword ptr [edx + 0x690], 5',
            0x516049: 'mov edx, dword ptr [ebp + 0x3c]',
            0x51604E: 'fld dword ptr [ebp + 0x28]',
            0x516054: 'mov eax, dword ptr [ebp + 0x14]',
            0x51605E: 'mov edx, dword ptr [ecx + 0x4e8]',
            0x516067: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x51606C: 'mov edx, dword ptr [ebp + 8]',
            0x516080: 'mov eax, dword ptr [edx + 0x1f0]',
            0x516086: 'call eax',
            0x516092: 'call 0x5813c0',
            0x51614D: 'call 0x498410',
            0x51621C: 'call 0x498410',
            0x516221: 'cmp eax, 2',
            0x516282: 'push 1',
            0x516298: 'call eax',
            0x51629A: 'push 2',
            0x5162A2: 'call 0x49df50',
            0x516807: 'mov dword ptr [ecx + 0x590], edx',
            0x516813: 'mov byte ptr [eax + 0x68e], 1',
            0x516823: 'fstp dword ptr [ecx + 0x670]',
            0x516847: 'mov dword ptr [ecx + 0x6ec], 0',
            0x51685A: 'mov dword ptr [edx + 0x690], eax',
            0x516869: 'mov dword ptr [ecx + 0x644], edx',
            0x516884: 'call 0x53a3d0',
            0x5168C8: 'call 0x534cf0',
            0x516998: 'cmp ecx, 9',
            0x516A0B: 'cmp ecx, 0xa',
            0x516A7E: 'cmp ecx, 0x3b',
            0x516A87: 'cmp edx, 0x3c',
            0x516A90: 'cmp eax, 0x3d',
            0x516A99: 'cmp ecx, 0x3e',
            0x516B0C: 'cmp ecx, 0x3f',
            0x516B15: 'cmp edx, 0x40',
            0x516B89: 'cmp eax, 0x5c',
            0x51A429: 'fld dword ptr [edx + 0x728]',
            0x51A438: 'fstp dword ptr [eax + 0x728]',
            0x51A444: 'fld dword ptr [ecx + 0x728]',
            0x51A4CA: 'fstp dword ptr [eax + 0x728]',
            0x51A4EB: 'cmp eax, 0x12',
            0x51A4FD: 'cmp edx, 0x13',
            0x51A50F: 'cmp ecx, 0x14',
            0x51A521: 'cmp eax, 0x2a',
            0x51A57D: 'call edx',
            0x51A5A5: 'call 0xb3bac0',
            0x51A5E7: 'call 0x52cf00',
            0x51A5EC: 'push 1',
            0x51A5F4: 'call 0x49e4b0',
            0x51A5F9: 'jmp 0x51ab9e',
            0x51AEE0: 'fld dword ptr [ecx + 0x724]',
            0x51AEEF: 'fstp dword ptr [edx + 0x724]',
            0x5389D6: 'sub edx, 3',
            0x5389DF: 'cmp dword ptr [ebp - 0xe60], 0x11',
            0x5389E6: 'ja 0x538d03',
            0x5389F2: 'movzx ecx, byte ptr [eax + 0x53a060]',
            0x5389F9: 'jmp dword ptr [ecx*4 + 0x53a050]',
            0x538C0A: 'call 0x43e550',
            0x538C1F: 'cmp dword ptr [eax + 0x690], 6',
            0x538C26: 'je 0x538c57',
            0x538C3E: 'call 0x4d4860',
            0x538C52: 'mov eax, dword ptr [edx + 0x50]',
            0x538C55: 'call eax',
            0x538C9A: 'fld dword ptr [0x1079ee4]',
            0x538CA4: 'fld1',
            0x538CCF: 'mov edx, dword ptr [eax + 0x2c]',
            0x538CD2: 'call edx',
            0x538D15: 'call 0x43e550',
            0x538D67: 'fld dword ptr [0x1079ee4]',
            0x538D71: 'fld1',
            0x538D9C: 'mov eax, dword ptr [edx + 0x2c]',
            0x538D9F: 'call eax',
        },
    )
    reals(c, {0x538C9A: 0.1, 0x538D67: 0.1})
    witnesses(
        c,
        {
            227717: 'a15',
            227795: '16);',
            227803: 'LABEL_209',
            228206: '1511',
            228271: '498410',
            228410: 'a3',
            228717: '1772',
            228724: '534CF0',
            228774: '19;',
            228784: '20;',
            228793: '42;',
            230479: '1648',
            230504: '1100',
            230561: '1828',
        },
    )


def report(c, idx, motions, clips, actual, record, check):
    verify(c)
    lines = []
    for k, ms in KINDS.items():
        for m, local in product(ms, (0, 1)):
            for i, fields in enumerate(dispatch(c, k, m, local), 1):
                record('alley-link', k, m, local, i, *fields)
                if local and m not in (60, 62, 64):
                    n, b, _, v, src, arg, _, tail, _ = fields
                    lines.append(row(k, m, i, b, v, f'{src}={n}', arg, tail))
    for m, g in product(PASSES, LISTS):
        pc, j = receiver(c, m)
        ((_, name, reason, _, _, _, q),) = lookup(idx, motions, m, g)
        require(reason == '預設名' and name == 'NULL' and q == single(0.1) and j == actual[m], '7:m miss')
        record(
            'alley-wait',
            m,
            g,
            m,
            name,
            reason,
            number(q),
            j,
            hx(pc),
            hx(0x538D9F if j == 42 else 0x538CD2),
            hx(0x538C55 if j != 42 else None),
            1,
            0.1,
        )
    times = []
    for m, s, r, previous, dt, read in product(PASSES, LISTS, LISTS, (0, 1), (1 / 16, 1 / 8), (0, 1)):
        for d, w in product((4.5, 6.75), (0,) if m in (61, 62) else (0, 0.125)):
            t, p = plan(clips, m, dt, sender=s, receiver=r, previous=previous, d=d, w=w, read=read)
            record('alley-schedule', m, s, r, previous, dt, d, w, read, number(t.u), *p)
            if (
                previous
                and dt == 1 / 16
                and d == 4.5
                and not read
                and r == 'M'
                and (s == 'M' or m == 62)
                and m not in (60, 64)
            ):
                times.append(row(f'{s} 9:{m}', w, number(t.u), p.tx, p.rx, p.out, p.first, p.alley))
    document(
        'link',
        '型 16：傳者改寫成 1，接者仍排 19 或 42',
        [
            [
                '## v124 六個參數沒有 C+1511',
                '',
                '接[12 個呼點](alley-launch.md)。限找到接者且重找傳者成功，`5813C0` 一致，函式都返回、不改寫未列的欄。`alley-link` 逐型、實號 m、本機測試 0/1，從 `514813` 依 PE 分支走到 `5162A9`。表只列本機，60、62、64 同前號。',
                *table('型', 'm', '次', '傳者 +1511', '接者 v124', 'N 來源', 'v99 參數', '49DF50(2)'),
                *lines,
                '',
                '* 前三個特支給接者 `(9,m,傳者鍵,C+1680,U,型)`。13、14 先改 N=1，16 保留 5。都立傳者 +1664、暫為 1:1、另存 9:m，呼 v99(0)。',
                '* `5149EE` 回來 `5149F3` 跳 **514D23**。59、60、92 都落[一般支](passing-sender.md)，`515F8B` 再寫 +1511=1，`516086` 用原 a5=5 **再呼**一次。`498410` 回 0，故 v99(1) 再 `49DF50(2)`。這兩次不保證有兩筆[紀錄](passing-records.md)或兩次[播放](passing-relay.md)。',
                '* `516750` 每次都清接者 +1772，存對方鍵、+1678=1、U、N、型。**先**用 m 查 `7:m PassIn`，全超出 1…43，M/F 無 `NULL` 段時 +1672 只有約 .1。**後**按 m=59…62、63/64、92 寫待播 `7:19 / 20 / 42`，不是按 +1511，也不是按 N。',
            ],
            [
                '## 同步開始檢查，不等於同步播放',
                '',
                '另給兩邊初鐘為 0，第 1 步同時開始檢查。`516390` 加後 ≥W 套 9，`51A3E0` 加後 **>U** 才清 +1678、+1832、+1648，重算朝向並套 7，`49E4B0(1)`。當前 7:19/20/42 還會按 ORIGIN 改 +1212…1220、累加 **+1828**；不是重置接者鐘 +1832。',
                '',
                '兩邊套用都在本步推進之後。`9:m` 與 `7:42` 各走一般支；`7:18…20` 經 `538BF8`，N≠6 多 `4D4860` 和 v20。三者 v11 倍率皆 1、過渡 .1f。只算[不循環的首次交點](passing-notices.md)。給 p=50、D=4.5、接者 M、dt=1/16、有過渡，直接用原值。',
                *table('傳者', 'W', 'U', '套 9', '套 7', '出', '入', 'Alleyoop'),
                *times,
                '',
                '`alley-schedule` 另列無過渡、1/8、讀回、換清單等例。以同一組值投影兩人，不含連線延遲；片尾欄是假定不換段的上界示例。下一步看[授球和按鍵](alley-window.md)。',
            ],
        ],
        check,
    )
