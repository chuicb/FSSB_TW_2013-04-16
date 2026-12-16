"""From 7's post-Block point and independent finite draws to the 1242 that names 2."""

from itertools import product
from typing import NamedTuple

from block_range import CENTER
from block_retry import Ready, chance
from block_start import TOKEN
from board_relay import NEGATIVE
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_draw import compare, limits
from jumper_pool import choose, nearest, prefer, select
from passing_probe import CHAR, hx, slots
from passing_ranges import neighbor
from passing_skills import draw
from pick_relay import coordinates
from retry_probe import document
from steal_probe import distance, number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'retry-odds': 'd enabled L997 odd h adjusted effective n first last raw x pass token',
    'retry-near': 'list area reread raw C7position d2 Ldistance nearest near mod20 prefer',
    'retry-pool': 'sector pass prefer list indices fallback drawVA remainder count index child T air segments',
    'retry-offer': 'list short result raw mod sector transmitted token index C1724',
}


def limit(duration):
    # 53A2E8 spills first. The qword constant is exactly the promoted binary32 .1.
    return single(single(duration) + single(0.1))


class Ask(NamedTuple):
    position: tuple
    d: float
    radius: float
    nearest: int
    near: int | None
    remainder: int | None
    prefer: int


def ask(piece, area=1, raw=None, *, reread=None):
    """F=0; 7 local, pending group 19 or 1. 2 and 7 are the only entries; C2 at CENTER."""
    d = distance(piece.position, CENTER)
    radius = distance(piece.position, NEGATIVE)
    k, _, near = nearest(((7, True, 0), (2, False, d)), {2: d if reread is None else reread})
    rem, mode = prefer(area, near, radius, raw)
    return Ask(piece.position, d, radius, k, near, rem, mode)


def offer(piece, book, raw=0, index_draw=0, *, short=False, mode=0, odd=False, token=TOKEN):
    # The stored 0,0,0 at In is a separate hypothesis, never a fallback from this chooser.
    d = distance(CENTER, NEGATIVE)
    value = token if compare(limits(chance(d)).effective, odd, raw) else 0
    item = choose(book, piece.sector, value, mode, index_draw)
    return Ready(coordinates(piece.position, short), value, piece.sector, item.index)


def odds(d, enabled, l997, odd):
    h = chance(d)
    w = limits(h, enabled, l997)
    yes = [x for x in range(32768) if compare(w.effective, odd, x)]
    require(yes and len(yes) == yes[-1] - yes[0] + 1, 'contiguous example')
    for x in sorted({yes[0], yes[-1], max(0, yes[0] - 1), min(32767, yes[-1] + 1)}):
        passed = compare(w.effective, odd, x)
        yield (
            *map(number, (h, *w)),
            len(yes),
            yes[0],
            yes[-1],
            x,
            number(draw(x)),
            int(passed),
            TOKEN if passed else 0,
        )


def verify(c):
    slots(c, CHAR, {35: 0x47C800})
    instructions(
        c,
        {
            0x500D80: 'call 0x53a560',
            0x500D85: 'fstp dword ptr [ebp - 0xcc]',
            0x500D99: 'fld dword ptr [ebp - 0xcc]',
            0x500DB6: 'call 0x4ba570',
            0x500DBE: 'fmul qword ptr [0x107e950]',
            0x500DC4: 'fstp dword ptr [ebp - 0xec]',
            0x500DD4: 'mov edx, dword ptr [ebp + 8]',
            0x500DD7: 'mov ecx, dword ptr [edx + 0x28]',
            0x500DDA: 'call 0x4c8f20',
            0x500DEE: 'je 0x500e0a',
            0x500DFC: 'mov eax, dword ptr [edx + 0x560]',
            0x500E0A: 'mov dword ptr [ebp - 0xd8], 0',
            0x500EA1: 'call 0x534dc0',
            0x500ED1: 'mov ecx, dword ptr [eax + 0x62c]',
            0x500EDE: 'call 0x540830',
            0x500EE4: 'mov edx, dword ptr [ebp - 0xd8]',
            0x500F35: 'call eax',
            0x500F37: 'mov ecx, eax',
            0x500F39: 'call 0x553d10',
            0x500F94: 'call 0xa1f1b0',
            0x540843: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x540856: 'cmp edx, 0x39',
            0x540865: 'cmp ecx, 0x14',
            0x540874: 'cmp eax, 0x2e',
            0x54087C: 'cmp dword ptr [ecx + 0x5f4], 0xc',
            0x540883: 'jne 0x5408bf',
            0x5408E2: 'call 0x53ad80',
            0x54092F: 'call 0x53a560',
            0x540934: 'fstp dword ptr [ebp - 8]',
            0x540937: 'cmp dword ptr [ebp - 0xc], 0',
            0x54093B: 'jne 0x54096f',
            0x54094D: 'call 0xaeaa00',
            0x540975: 'cmp dword ptr [ebp - 0x14], 6',
            0x58154A: 'and eax, 0x27',
            0x581579: 'mov ecx, dword ptr [edx + 0x68]',
            0x58157C: 'xor edx, edx',
            0x58157E: 'cmp ecx, dword ptr [eax]',
            0x53ADD2: 'mov eax, dword ptr [edx + 0x8c]',
            0x53AE74: 'call 0x581500',
            0x53AE96: 'mov eax, dword ptr [edx + 0x8c]',
            0x53AECD: 'call 0x53a560',
            0x53AF9A: 'mov eax, dword ptr [edx + 0x8c]',
            0x53AFA5: 'add ecx, 0x4bc',
            0x53AFD9: 'call 0x53a560',
            0x5540F7: 'call 0xaeaa00',
            0x5540FE: 'div dword ptr [ebp - 0xdc]',
            0x554153: 'call 0xaeaa00',
            0x554159: 'idiv dword ptr [ebp - 0x48]',
            0x55426B: 'call 0xaeaa00',
            0x554272: 'div dword ptr [ebp - 0xfc]',
            0x5542CD: 'call 0x5542e0',
        },
    )
    reals(c, {0x500DBE: single(0.8), 0x5408CC: 2.8, 0x540940: 8.0, 0x53A343: single(0.1)})
    witnesses(
        c,
        {
            161481: '*a2 = *(this + 303);',
            161482: 'a2[1] = *(this + 304);',
            161483: 'a2[2] = *(this + 305);',
            195992: '& *(this + 371) != 0 && *(_BYTE *)(*(this + 371) + 997) == 0 )',
            196000: 'if ( GetTickCount() % 2 != 0 )',
            196001: 'return v4 >= 100.0 - a2;',
            196002: 'if ( v4 < (double)a2 || 100.0 == a2 )',
            220095: 'v185 = *(_DWORD *)(*(_DWORD *)(this + 1488) + 1376);',
            220100: 'v181 = 0.0;',
            220106: 'v179 = *v12;',
            220117: 'COERCE_FLOAT(LODWORD(v181)),',
            244959: 'if ( sub_581500((int)v23, *(_DWORD **)(this + 1256), i) )',
            244967: 'sub_53A560(*(float *)&v12, v13, v14, v16, v17, v18);',
            244998: '*(float *)(this + 1212),',
            245004: 'if ( a3 > (double)v11 )',
            247639: 'v4 = sub_53AD80(this, *(_DWORD *)(this + 1256), 2.8f, 1, -1.0);',
            247648: 'v5 = sub_AEAA00() % 20 == 3;',
            247650: 'if ( a2 != 6 )',
            257402: 'if ( a7 <= 0 )',
            257414: '*a3 = sub_AEAA00() % v15;',
            257440: 'v37 = sub_AEAA00() % v38;',
            257448: '*a3 = sub_AEAA00() % v17;',
            257450: 'return sub_5542E0((_DWORD *)this, *a2, a7, *a3);',
            281843: 'return *(_DWORD *)(this + 104) == *a3;',
        },
    )


def report(c, pieces, book, record, check):
    verify(c)
    htable = table('6AF4', 'L997', '奇', '有效 h', '通過數', '首…末 raw')
    d = distance(CENTER, NEGATIVE)
    for (enabled, l997), odd in product(((0, 0), (1, 0), (1, 1)), range(2)):
        a = list(odds(d, enabled, l997, odd))
        for z in a:
            record('retry-odds', number(d), enabled, l997, odd, *z)
        h, _, eff, total, lo, hi, *_ = a[0]
        if not enabled:
            require(total == 18522, 'two cuts')
        htable.append(row(enabled, l997, odd, eff, total, f'{lo}…{hi}'))
    cut = single(2.8)
    near = table('重讀 2 的 d', '區碼', '近鍵', '抽 raw', '餘 20', '偏好')
    seen = set()
    picks = table('提案', '偏好', '走的抽點', '原序', 'T（秒）')
    for tag, piece in pieces.items():
        base = ask(piece)
        seen.add(base)
        require((base.nearest, base.near, base.prefer) == (2, 2, 0), 'normal reroll')
        for area, x, y in product((1, 6), (0, 3), (base.d, neighbor(cut, -1), cut, neighbor(cut, 1))):
            q = ask(piece, area, x, reread=y)
            record(
                'retry-near',
                tag,
                area,
                number(y),
                x,
                fmt(q.position),
                number(q.d),
                number(q.radius),
                q.nearest,
                q.near,
                q.remainder,
                q.prefer,
            )
            if tag == 'M' and x == 3 and (area == 1 or y == cut):
                near.append(
                    row(
                        number(y),
                        area,
                        q.near or '無',
                        x if q.remainder is not None else '未抽',
                        q.remainder if q.remainder is not None else '—',
                        q.prefer,
                    )
                )
        for x, short, i in product((0, 32767), range(2), range(5)):
            a = offer(piece, book, x, i, short=short, mode=base.prefer)
            result = 'success' if a.token else 'fail'
            item = choose(book, a.sector, a.token, base.prefer, i)
            require(a.index == i and item.tag == result, 'offer')
            record(
                'retry-offer',
                tag,
                short,
                result,
                x,
                i,
                a.sector,
                fmt(a.position),
                a.token,
                a.index,
                number(limit(item.duration)),
            )
    (base,) = seen
    for value, mode in product((TOKEN, 0), range(2)):
        result = 'success' if value else 'fail'
        a = select(book[3], value, mode)
        require(a.indices == tuple(range(5)) and a.fallback == bool(not value and mode), 'five each; no air')
        seconds = []
        for r, i in enumerate(a.indices):
            item = choose(book, 3, value, mode, r)
            count = len(range(r, 32768, len(a.indices)))
            seconds.append(item.duration)
            record(
                'retry-pool',
                3,
                int(bool(value)),
                mode,
                result,
                csv(a.indices),
                int(a.fallback),
                hx(a.site),
                r,
                count,
                i,
                item.child,
                item.duration,
                int(item.air),
                len(item.segments),
            )
        picks.append(row(result, mode, hx(a.site), csv(a.indices), csv(seconds)))
    document(
        'select',
        '7 查近人時，站的已是另一個點',
        [
            [
                '## 先取值',
                '',
                f'沿用[兩個 ORIGIN](block-retry.md)。`500D80` 是 **2** 到 L+356，水平 d={number(d)}。兩能力 40、加值 0，`4BA570` 後乘 .8f，h={h}。由 `500DD7 → 500DDA` 取 **2** 的 [4C8F20](jumper-draw.md)，不是 7 自己的五處 4CBF20。下面 32768 個整數逐一試，不當機率。奇偶給的是這一次的讀值。',
                *htable,
                '',
                '過取 B+1376，本例 10000；未過取 0。兩個路徑都還要問 `540830`。`retry-odds` 列首末及外側，有一端已是 raw 邊界。',
            ],
            [
                '## 這次是 7 看 2',
                '',
                f'在 `500EDE`，給 C7 預定 1:19（不走特殊餘 4），F=0、非回放、M+104=7。`53AD80` 問 a4=1，`581500` 排掉鍵 7，**不是**查隊別。兩人版只剩鍵 2。v35 讀 +1212 三值，7 已換 `{fmt(base.position)}`；若 2 仍在 `{fmt(CENTER)}`，兩次 XZ 距離 {number(base.d)}，重讀嚴格小於 2.8f，所以**不抽**餘 20。',
                f'另把重讀換到門邊，`54092F` 量 7 到參考點 {number(base.radius)}，小於 8。表的區碼是 C7+1580，不是解的區。區碼 6 在此預定組號會丟掉抽算結果。',
                *near,
            ],
            [
                '## 最後才抽序',
                '',
                '`500F39` 用區 3。兩條清單都沒 air。成功仍用 success；失敗且偏好 1 時找不到 air，改從整份 fail 抽。`retry-pool` 將餘數、原序、檔內子節點分開；`retry-offer` 取偶 raw 0／32767、選解 raw 0…4，分兩種座標精度。',
                *picks,
                '',
                '取餘 5 的 15 位輸入，前 3 個餘數各 6554 個，後 2 個各 6553 個。這裡不問之後哪一步存到 2。`0:fail:0` 不在這份 `1242` 的選項內；它要到[抄舊值](retry-clock.md)才出現。',
            ],
        ],
        check,
    )
