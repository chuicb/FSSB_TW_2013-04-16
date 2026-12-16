"""C2+1828 can be cleared in PassIn. The role/key grant and this distance test have different guards."""

from itertools import product
from typing import NamedTuple

from alley_window import cases
from client import instructions, require, row, single, table
from creation_ui import csv
from deny_probe import DT, document
from jumper_route import follow
from passing_events import incoming
from passing_probe import CHAR, hx, slots
from passing_ranges import neighbor
from steal_probe import number
from step_probe import reals
from step_spatial import fmt, length, vec

TABLES = {
    'deny-pass': 'N phase case delta d3 grantVA queued resetVA compares takes calls',
    'deny-reset': 'case m N found near order step PassIn before1828 clearVA after1828 atD before1872 local1772 localUse local1872',
}


class Touch(NamedTuple):
    queue: int | None
    site: int | None
    reset: int | None


def touch(n, delta, phase=1):
    """Only 1 or 5. delta=None means no corresponding passer, NOT zero separation."""
    require(n in (1, 5), 'alley N')
    a = incoming(n, False, phase)
    ok = n == 1 and delta is not None and length(vec(delta)) <= 8
    return Touch(a.state, a.via, 0x519B9A if ok else None)


def path(code, n, phase, delta):
    """7:19, C2232=-1, R<6.25, second 4CC2F0 nonzero, +1780=0, 6A78/6AEC off. K2, nonlocal."""
    jumps = set()
    if n == 5:
        if delta is None:
            jumps.add(0x518DF2)
        jumps.add(0x51982A)
    else:
        jumps.add(0x518D9B)
        if phase != 1:
            jumps.add({7: 0x519868, 2: 0x51987D, 4: 0x519892, 15: 0x5198A7}[phase])
        if delta is not None:
            jumps.update((0x5198FF, 0x51991F))
            if length(vec(delta)) <= 8:
                jumps.update((0x519996, 0x519AC8, 0x519BA3, 0x519DD3, 0x519E35, 0x519E4B))
    route = tuple(follow(code, 0x518D60, 0x51A13A, jumps))
    pcs = [p for p, o, _, _ in route if o == 'call']
    a = touch(n, delta, phase)
    require(
        [p for p in pcs if p in (0x5197D1, 0x5198BC, 0x519B9A)] == [p for p in (a.site, a.reset) if p],
        'award and clear calls',
    )
    require(not any(x in pcs for x in (0x51A0EB, 0x51A11D, 0x51A135)), 'not other PassIn arms')
    return csv(map(hx, sorted(jumps))), csv(map(hx, pcs))


def advance(t, dt, reset=False):
    return single((0 if reset else single(t)) + single(dt))


def read(j, plan, dt, reset):
    """On entry to C2 for step j, assuming group 7 since plan.rx and no replacement. Iterated f stores."""
    t = 0.0
    for i in range(plan.rx, j):
        t = advance(t, dt, reset and i == plan.first)
    return t


def verify(c):
    slots(c, CHAR, {85: 0x4D4460, 125: 0x518D60})
    instructions(
        c,
        {
            0x516807: 'mov dword ptr [ecx + 0x590], edx',
            0x516847: 'mov dword ptr [ecx + 0x6ec], 0',
            0x51685A: 'mov dword ptr [edx + 0x690], eax',
            0x516884: 'call 0x53a3d0',
            0x518D94: 'cmp dword ptr [eax + 0x690], 5',
            0x518D9B: 'jl 0x519842',
            0x518DD3: 'call 0x57b2b0',
            0x518DE1: 'cmp dword ptr [eax + 0x690], 5',
            0x518DF2: 'je 0x518f2a',
            0x51980D: 'cmp dword ptr [ebp - 0x280], 2',
            0x519814: 'jne 0x51983d',
            0x519820: 'call 0x5813c0',
            0x51982A: 'je 0x51983d',
            0x519861: 'cmp dword ptr [ecx + 0x80], 7',
            0x519876: 'cmp dword ptr [eax + 0x80], 2',
            0x51988B: 'cmp dword ptr [edx + 0x80], 4',
            0x5198A0: 'cmp dword ptr [ecx + 0x80], 0xf',
            0x51990C: 'fld dword ptr [eax + 0x8b8]',
            0x519912: 'fld qword ptr [0x111e378]',
            0x519918: 'fucompp',
            0x51991C: 'test ah, 0x44',
            0x51991F: 'jnp 0x519948',
            0x519A07: 'fcomp qword ptr [0x107e430]',
            0x519A0F: 'test ah, 5',
            0x519A12: 'jp 0x519a28',
            0x519AC8: 'jne 0x519b30',
            0x519B91: 'mov dword ptr [ebp - 0x74], eax',
            0x519B9F: 'cmp dword ptr [ebp - 0x74], 0',
            0x519DD3: 'je 0x519e19',
            0x519E35: 'jne 0x519e44',
            0x519E4B: 'je 0x519f49',
            0x518FEF: 'jmp 0x519751',
            0x5197C3: 'push 2',
            0x5197D1: 'call 0x480650',
            0x51983D: 'jmp 0x51a13a',
            0x519848: 'cmp dword ptr [edx + 0x690], 1',
            0x51984F: 'jne 0x519f4e',
            0x519868: 'je 0x5198c1',
            0x51987D: 'je 0x5198c1',
            0x519892: 'je 0x5198c1',
            0x5198A7: 'je 0x5198c1',
            0x5198BC: 'call 0x4d6650',
            0x5198E9: 'mov edx, dword ptr [ecx + 0x590]',
            0x5198F3: 'call 0x57b2b0',
            0x5198FF: 'jne 0x519906',
            0x519901: 'jmp 0x51a13a',
            0x519962: 'call eax',
            0x519978: 'call 0x477f30',
            0x519980: 'call 0x487d10',
            0x51998B: 'fcomp qword ptr [0x107ab28]',
            0x519993: 'test ah, 0x41',
            0x519996: 'jne 0x51999d',
            0x519998: 'jmp 0x51a13a',
            0x5199EA: 'call 0x53a560',
            0x519B5A: 'call 0x4cc2f0',
            0x519B8C: 'call 0x4cc2f0',
            0x519B9A: 'call 0x53a3d0',
            0x519BA3: 'jne 0x519dcc',
            0x487D26: 'fld dword ptr [edx + 4]',
            0x487D3A: 'fmul dword ptr [edx + 8]',
            0x487D45: 'call 0xb33bf0',
            0x53A405: 'mov byte ptr [ecx + 0x6c9], 0',
            0x53A40F: 'mov byte ptr [edx + 0x6ca], 0',
            0x53A42F: 'fstp dword ptr [edx + 0x724]',
            0x53A43A: 'fstp dword ptr [eax + 0x6b8]',
            0x52D1AD: 'mov dword ptr [eax + 0x5f4], ecx',
            0x52D1B9: 'mov byte ptr [edx + 0x5f8], al',
            0x53A4C3: 'mov dword ptr [ecx + 0x5a4], edx',
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x4859C3: 'call 0x4e4270',
            0x4859E7: 'call 0x51a3e0',
            0x51A5E7: 'call 0x52cf00',
            0x51A5F4: 'call 0x49e4b0',
            0x51A5F9: 'jmp 0x51ab9e',
            0x51ABA4: 'movzx eax, byte ptr [edx + 0x68d]',
            0x51ABB5: 'fld dword ptr [ecx + 0x750]',
            0x51ABBB: 'fadd dword ptr [ebp + 8]',
            0x51ABC4: 'fstp dword ptr [edx + 0x750]',
            0x51ADC5: 'cmp dword ptr [eax + 0x5dc], 7',
            0x51ADDF: 'cmp edx, 0x12',
            0x51ADF5: 'cmp ecx, 0x13',
            0x51AE07: 'cmp eax, 0x14',
            0x51AE61: 'cmp ecx, 0x2a',
            0x51AEB1: 'call 0xb3ae20',
            0x51AEE0: 'fld dword ptr [ecx + 0x724]',
            0x51AEE6: 'fadd dword ptr [ebp + 8]',
            0x51AEEF: 'fstp dword ptr [edx + 0x724]',
            0x51AF15: 'cmp edx, 3',
            0x51AF27: 'cmp ecx, 4',
            0x51AF2A: 'jne 0x51afa8',
            0x4CC18A: 'fld dword ptr [eax + 0x724]',
            0x4CC1AA: 'mov eax, dword ptr [eax + 0x690]',
            0x4E36F7: 'call 0x53a3d0',
            0x4E371D: 'call 0x52cf00',
            0x4E372A: 'call 0x49bdc0',
            0x4E3735: 'mov byte ptr [eax + 0x6c9], 1',
            0x4E5E93: 'movzx eax, byte ptr [edx + 0x6c9]',
            0x4E5EBF: 'fld dword ptr [eax + 0x724]',
            0x4E5EC5: 'fadd dword ptr [ebp + 8]',
            0x4E5ECE: 'fstp dword ptr [ecx + 0x724]',
            0x4B7399: 'mov dword ptr [eax + 0x6ec], 1',
            0x4B73A6: 'mov byte ptr [ecx + 0x68d], 0',
            0x4B73B2: 'fstp dword ptr [edx + 0x750]',
            0x4D4494: 'call 0x581170',
            0x4D449E: 'jne 0x4d44a4',
            0x4D44A0: 'xor al, al',
            0x58123F: 'and eax, 0x27',
            0x581273: 'mov edx, dword ptr [eax + 0x68]',
            0x581278: 'cmp edx, dword ptr [ecx]',
            0x58127A: 'sete al',
        },
    )
    reals(c, {0x51998B: 8, 0x519912: -1, 0x519A07: 6.25})


def report(c, samples, record, check):
    verify(c)
    code = c.asm(0x518D60)
    rows = []
    for n, phase, (tag, x) in product(
        (1, 5),
        (1, 2, 4, 7, 15),
        [
            ('缺', None),
            ('近', (4.5, 0, 0)),
            ('界前', (neighbor(8, -1), 0, 0)),
            ('界', (8, 0, 0)),
            ('界後', (neighbor(8, 1), 0, 0)),
            ('高', (7, 4, 0)),
        ],
    ):
        a = touch(n, x, phase)
        p = path(code, n, phase, x)
        d = length(vec(x)) if x is not None else None
        record(
            'deny-pass',
            n,
            phase,
            tag,
            fmt(x) if x else '',
            number(d),
            hx(a.site),
            a.queue,
            hx(a.reset),
            int(d is not None and n == 1),
            *p,
        )
        if n == 1 and (phase == 1 or phase == 4 and tag == '界') or n == 5 and phase == 1 and tag == '近':
            rows.append(
                row(n, phase, tag, number(d) or '—', hx(a.site) or '—', a.queue or '—', hx(a.reset) or '—')
            )
    view = []
    for name in ('末一步', '長二', '正面', '鉤射', '三分', '無過渡', '有過渡', '大步'):
        m, n, dt, *_ = cases()[name]
        p, ticks = samples[name]
        for delta, order in product((None, (8, 0, 0), (7, 4, 0)), (2, 7)):
            a = touch(n, delta)
            t = read(p.out, p, dt, False)
            for x in ticks:
                clear = a.reset if x.pass_in else None
                u = advance(t, dt, clear)
                require(
                    t == read(x.i, p, dt, a.reset) and u == read(x.i + 1, p, dt, a.reset), 'C1828 restart step'
                )
                v = u if order == 2 else t
                record(
                    'deny-reset',
                    name,
                    m,
                    n,
                    int(delta is not None),
                    int(delta is not None and length(delta) <= 8),
                    order,
                    x.i,
                    int(x.pass_in),
                    t,
                    hx(clear),
                    u,
                    v,
                    x.clock,
                    int(x.ready),
                    int(x.used),
                    x.latch.clock,
                )
                if name == '末一步' and delta == (8, 0, 0) and order == 2 and x.i >= 11:
                    view.append(
                        row(
                            x.i,
                            '接' if x.pass_in else '接力' if x.alley else '',
                            t,
                            hx(clear) or '—',
                            u,
                            x.clock,
                            int(x.used),
                            int(x.ready),
                        )
                    )
                t = u
    require(cases()['末一步'][2] == DT, 'illustration')
    document(
        'clock',
        '傳者離得多遠，為何會影響防守讀秒？',
        [
            [
                '## 先授鍵，再量距；不是同一個判斷',
                '',
                'C2 收 `PassIn` 的 v125=`518D60`，7 本機。固定 7:19，+2232=−1，R<6.25，第二次 `4CC2F0` 非零，+1780 初零，6A78、6AEC 關。`deny-pass` 逐條走到 `51A13A`，calls 只列本層、被呼函式按正常返回。階段只用來隔離此函式內的分支，不保證能在那些階段排到此通知。',
                *table('N', '階段', '傳者', '三維距', '給鍵或排 2', '排球', '清鐘'),
                *rows,
                '',
                '* N=1：階段 7/2/4/15 跳過 `5198BC → 4D6650`，但仍用 C2+1424 查傳者。用 C2+1212 與傳者 v35 **三軸**差，`51998B` 距離 ≤8 才續。`5199EA` 另量到框的 XZ 距，改兩次查人的半徑。**在讀第二次回值之前**就呼 `519B9A → 53A3D0`，清 +1737/1738、+1828 等，不清 +1872、+1772 或 +1500。',
                '* N=5 則 `518FEF → 519751`，走排 2，不經這次重設。額外的接球判斷與[投籃前的重測](alley-rate.md)分開看。',
            ],
            [
                '## 兩個讀者，兩個鐘',
                '',
                '9:59，N=1，找到 1 且距 8，dt=1/16。左側是 7 本機，2 當步仍為組 7；7 先更新讀前，2 先讀後。右側借[末一步](alley-window.md) **2 本機**輪詢前的資料，不能同時把兩人當本機。',
                *table('步', '通知', '前 1828', '清點', '後 1828', '2 讀 1872', '用 20', '通知前 1772'),
                *view,
                '',
                '* `516884` 清鐘。`4859E7 → 51A3E0` 套 7 的當步就到 `51AEEF` 加 dt，**推段從下一步起**。PassIn 排 1，授角色／改待播不等於換現段，這一步清完也能加。`51AFA2` 只再考慮 7:3/4，不重加。',
                '* F=0，69A8 關，`4D4494 → 581273` 比本機鍵；7 本機不從自己的按鍵替 2 置 +1772。2 本機若按到則 `4B73B2` 清另一鐘 +1872。接力換 11 用 `4E36F7` 清 +1828、`4E3735` 置 +1737，接下來由 `4859C3` 在投籃支加。`deny-reset` 的 +1828 **只投影沒有換段的一側**，止於接力通知。',
            ],
        ],
        check,
    )
