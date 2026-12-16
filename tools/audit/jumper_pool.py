"""11:3 uses 540830's ordinary arm. What gets sampled is distinct from what changes the list."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_probe import document
from passing_probe import hx
from passing_ranges import neighbor
from solutions import SET, lists, manifest, pool
from steal_probe import number
from step_probe import reals

TABLES = {
    'jumper-near': 'case first d1 skip1 second d2 skip2 selected reread returnKey',
    'jumper-preference': 'area near Ldistance raw callVA mod20 prefer',
    'jumper-pool': 'sector list prefer subset fallback drawVA size remainder index air time count15',
    'jumper-lookup': 'sector list size bound index found child',
}


def nearest(players, positions):
    """53AD80 a4=1, a5=−1. `skip` is 581500, not team equality. Distances already in XZ."""
    best, key = 100, 0
    for k, skip, r in players:
        if not skip and single(r) < best:
            key, best = k, single(r)
    after = positions.get(key)
    return key, after, key if after is not None and single(after) < single(2.8) else None


def prefer(area, near, radius, raw):
    """No consumption if the draw was skipped. Zone 6 can discard the *result* after a draw."""
    if near or single(radius) >= 8:
        return None, 0
    require(raw is not None and 0 <= raw < 32768, 'expected 15-bit preference input')
    return raw % 20, int(area != 6 and raw % 20 == 3)


def library(sc):
    _, paths = manifest(sc.game_config[SET])
    return {i: tuple(lists(sc.game_config[src])) for i, (_, src) in enumerate(paths)}


def lookup(book, sector, value, index):
    tag = 'success' if value > 0 else 'fail'
    return next((item for item in book.get(sector, ()) if item.tag == tag and item.index == index), None)


class Selection(NamedTuple):
    site: int
    fallback: bool
    indices: tuple[int, ...]


def select(items, value, mode):
    require(mode in (0, 1), '11:3 preference')
    indices = tuple(pool(items, value, mode))
    require(indices, 'empty list')
    fallback = value <= 0 and not any(q.tag == 'fail' and q.air == bool(mode) for q in items)
    if value > 0:
        site = 0x5540F7
    elif mode == 1:
        site = 0x55426B if fallback else 0x55420D
    else:
        site = 0x5541B1 if fallback else 0x554153
    return Selection(site, fallback, indices)


def choose(book, sector, value, mode, raw):
    require(0 <= raw < 32768, 'expected 15-bit choice')
    keys = select(book[sector], value, mode).indices
    return lookup(book, sector, value, keys[raw % len(keys)])


def verify(c):
    instructions(
        c,
        {
            0x5408C0: 'fld dword ptr [0x107e6f4]',
            0x5408C9: 'push 1',
            0x5408CC: 'fld dword ptr [0x107ea78]',
            0x5408E2: 'call 0x53ad80',
            0x54092F: 'call 0x53a560',
            0x540934: 'fstp dword ptr [ebp - 8]',
            0x540937: 'cmp dword ptr [ebp - 0xc], 0',
            0x54093B: 'jne 0x54096f',
            0x540940: 'fcomp qword ptr [0x107ab28]',
            0x54094B: 'jp 0x54096f',
            0x54094D: 'call 0xaeaa00',
            0x540953: 'mov ecx, 0x14',
            0x540958: 'idiv ecx',
            0x54095A: 'cmp edx, 3',
            0x54095D: 'jne 0x540968',
            0x540975: 'cmp dword ptr [ebp - 0x14], 6',
            0x540979: 'je 0x540980',
            0x54097B: 'jmp 0x540a43',
            0x540983: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x540996: 'cmp edx, 0xc',
            0x5409A9: 'cmp ecx, 0xd',
            0x5409BC: 'cmp eax, 0xe',
            0x5409CB: 'cmp edx, 0xf',
            0x5409D3: 'cmp dword ptr [eax + 0x5f4], 0xc',
            0x5409DA: 'jne 0x540a3d',
            0x540A3D: 'xor eax, eax',
            0x540A43: 'mov eax, dword ptr [ebp - 4]',
            0x53ADD2: 'mov eax, dword ptr [edx + 0x8c]',
            0x53AE0F: 'fld dword ptr [0x107cf10]',
            0x53AE18: 'mov dword ptr [ebp - 4], 0',
            0x53AE26: 'call 0x57b3c0',
            0x53AE37: 'call 0x57b3e0',
            0x53AE74: 'call 0x581500',
            0x53AE80: 'jmp 0x53ae30',
            0x53AE96: 'mov eax, dword ptr [edx + 0x8c]',
            0x53AECD: 'call 0x53a560',
            0x53AED2: 'fstp dword ptr [ebp - 0xc]',
            0x53AEDB: 'jne 0x53af4b',
            0x53AF4B: 'fld dword ptr [ebp - 0xc]',
            0x53AF4E: 'fld dword ptr [ebp - 8]',
            0x53AF51: 'fcompp',
            0x53AF53: 'fnstsw ax',
            0x53AF55: 'test ah, 0x41',
            0x53AF58: 'jne 0x53af68',
            0x53AF65: 'mov dword ptr [ebp - 4], eax',
            0x53AF74: 'call 0x57b2b0',
            0x53AF80: 'je 0x53b01b',
            0x53AF9A: 'mov eax, dword ptr [edx + 0x8c]',
            0x53AFD9: 'call 0x53a560',
            0x53AFDE: 'fstp dword ptr [ebp - 0x48]',
            0x53B007: 'fld dword ptr [ebp - 0x48]',
            0x53B00A: 'fld dword ptr [ebp + 0xc]',
            0x53B00D: 'fcompp',
            0x53B00F: 'fnstsw ax',
            0x53B011: 'test ah, 0x41',
            0x53B014: 'jne 0x53b01b',
            0x53B016: 'mov eax, dword ptr [ebp - 0x20]',
            0x58154A: 'and eax, 0x27',
            0x58154F: 'cmp dword ptr [ebp - 4], 0x80',
            0x581558: 'cmp dword ptr [ebp - 4], 0x10',
            0x581568: 'cmp eax, dword ptr [edx]',
            0x581579: 'mov ecx, dword ptr [edx + 0x68]',
            0x58157E: 'cmp ecx, dword ptr [eax]',
        },
    )
    instructions(
        c,
        {
            0xAEAA0B: 'mov eax, dword ptr [0x1189184]',
            0xAEAA21: 'sar ecx, 0x10',
            0xAEAA2A: 'and edx, 0x7fff',
            0x5540CB: 'cmp dword ptr [ebp + 0x1c], 0',
            0x5540CF: 'jle 0x55410e',
            0x5540F7: 'call 0xaeaa00',
            0x5540FE: 'div dword ptr [ebp - 0xdc]',
            0x554107: 'mov dword ptr [eax], edx',
            0x55410E: 'cmp dword ptr [ebp + 0x20], 0',
            0x554151: 'jle 0x55418b',
            0x554153: 'call 0xaeaa00',
            0x554159: 'idiv dword ptr [ebp - 0x48]',
            0x554184: 'mov edx, dword ptr [edx + ecx*4]',
            0x554187: 'mov dword ptr [eax], edx',
            0x5541B1: 'call 0xaeaa00',
            0x5541C8: 'cmp dword ptr [ebp + 0x20], 1',
            0x55420B: 'jle 0x554245',
            0x55420D: 'call 0xaeaa00',
            0x554213: 'idiv dword ptr [ebp - 0x48]',
            0x55423E: 'mov edx, dword ptr [edx + ecx*4]',
            0x55426B: 'call 0xaeaa00',
            0x5542CD: 'call 0x5542e0',
            0x55430B: 'cmp dword ptr [ebp + 8], 0',
            0x554314: 'cmp edx, dword ptr [ebp - 4]',
            0x554319: 'xor eax, eax',
            0x554320: 'cmp dword ptr [ebp + 0xc], 0',
            0x554339: 'cmp dword ptr [ebp + 0x10], 0',
            0x55434B: 'cmp ecx, dword ptr [ebp - 0x38]',
            0x55438F: 'cmp eax, dword ptr [ebp + 0x10]',
            0x5543AD: 'add eax, 8',
            0x5543CD: 'cmp dword ptr [ebp + 0x10], 0',
            0x5543DF: 'cmp edx, dword ptr [ebp - 0x48]',
            0x554420: 'cmp ecx, dword ptr [ebp + 0x10]',
            0x55443E: 'add eax, 8',
        },
    )
    witnesses(
        c,
        {
            244955: 'i != nullptr; i = (int *)sub_57B3E0(v23, (int)v15)',
            244959: 'if ( sub_581500((int)v23, *(_DWORD **)(this + 1256), i) )',
            244967: 'sub_53A560(*(float *)&v12, v13, v14, v16, v17, v18);',
            244972: 'if ( v25 > (double)v24 )',
            244990: 'i = (int *)sub_57B2B0(v23, v26);',
            245004: 'if ( a3 > (double)v11 )',
            281840: 'if ( (v5 & 0x27) != 0 || v5 == 128 || v5 == 16 )',
            281843: 'return *(_DWORD *)(this + 104) == *a3;',
            247639: 'v4 = sub_53AD80(this, *(_DWORD *)(this + 1256), 2.8f, 1, -1.0);',
            247648: 'v5 = sub_AEAA00() % 20 == 3;',
            247650: 'if ( a2 != 6 )',
            247653: '&& (*(_BYTE *)(this + 1528) == 12',
            257402: 'if ( a7 <= 0 )',
            257419: ' *)(*(_DWORD *)(*(_DWORD *)(this + 72) + 16 * *a2) + 4 * v36);',
            257436: '*a3 = sub_AEAA00() % v16;',
            257441: ' *)(*(_DWORD *)(*(_DWORD *)(this + 56) + 16 * *a2) + 4 * v37);',
            257448: '*a3 = sub_AEAA00() % v17;',
            257450: 'return sub_5542E0((_DWORD *)this, *a2, a7, *a3);',
            257462: 'if ( a2 < 0 || a2 >= *(this + 2) * (*(this + 5) + 1) + 6 )',
            257466: 'if ( a4 >= 0 && a4 < *(_DWORD *)(*(this + 7) + 24 * a2 + 16) )',
            257471: 'return v6 + 2;',
        },
    )
    reals(c, {0x5408C0: -1, 0x5408CC: 2.8, 0x540940: 8, 0x53AE0F: 100})


def report(c, sc, record, check):
    verify(c)
    for label, a, b, again in [
        ('隊友近', (1, 0, 0.5), (7, 0, 1), {1: 0.5, 7: 1}),
        ('略過本機', (2, 1, 0), (7, 0, 1), {7: 1}),
        ('等距', (1, 0, 1), (7, 0, 1), {1: 1, 7: 1}),
        ('重讀', (1, 0, 1), (7, 0, 2), {1: 3, 7: 2}),
        ('界內', (1, 0, 3), (7, 0, 2), {7: neighbor(2.8, -1)}),
        ('等號', (1, 0, 3), (7, 0, 2), {7: single(2.8)}),
        ('上限', (1, 0, 100), (7, 0, 101), {}),
        ('未取', (2, 1, 0), (7, 0, 2), {}),
    ]:
        key, d, r = nearest((a, b), again)
        record(
            'jumper-near',
            label,
            a[0],
            number(a[2]),
            a[1],
            b[0],
            number(b[2]),
            b[1],
            key,
            format(d, '.9g') if d is not None else '',
            r,
        )
    for a, n, r in product((6, 8), range(2), (1, 3.75, neighbor(8, -1), 8)):
        for raw in (None,) if n or r >= 8 else (2, 3, 23, 32767):
            mod, q = prefer(a, n, r, raw)
            record(
                'jumper-preference', a, n, format(r, '.9g'), raw, '54094D' if raw is not None else '', mod, q
            )
    book = library(sc)
    rows = []
    for i, items in book.items():
        for value, mode in product((1, 0), range(2)):
            tag = 'success' if value else 'fail'
            pc, fallback, indices = select(items, value, mode)
            n = len(indices)
            subset = '全部' if value or fallback else 'air' if mode else '非air'
            for rem, k in enumerate(indices):
                q = choose(book, i, value, mode, rem)
                require(q.index == k and q.tag == tag, 'pool order')
                record(
                    'jumper-pool',
                    i,
                    tag,
                    mode,
                    subset,
                    int(fallback),
                    hx(pc),
                    n,
                    rem,
                    k,
                    int(q.air),
                    q.duration,
                    32768 // n + int(rem < 32768 % n),
                )
            if i in (20, 28) and (not value or not mode):
                rows.append(row(i, tag, mode, subset, int(fallback), hx(pc), csv(indices)))
            if mode == 0:
                count = sum(q.tag == tag for q in items)
                # In a one-element list, first and last probe the same index. Keep the labels.
                for bound, j in (('前', -1), ('首', 0), ('末', count - 1), ('後', count)):
                    q = lookup(book, i, value, j)
                    require((q is not None) == (0 <= j < count), 'original list bounds')
                    record('jumper-lookup', i, tag, count, bound, j, int(q is not None), q.child if q else None)
    document(
        'pool',
        '7 還在身邊，會抽 airball 嗎？',
        [
            [
                '## 先找人，不等於找防守者',
                '',
                '`49CF71 → 540830`。11:3 不走 `%4`。給 `53AD80` 半徑 2.8f、1、−1。兩次 `53A560` 的回值以 PE 的 `fstp` 為準。',
                '',
                '1. 先用 2 的 v35 跟走訪到的人量 XZ；`581500` 真即略過。F=0、非回放，**比 M+104 和被看者的鍵**。本機 2 被略過，隊友 1 也可以參加。上限 100，嚴格較小才換，不問方位碼；平手保留先到者。',
                '2. 用暫存鍵再找人（未更新時鍵是 0）。再量其 v35 到自己 C+1212，嚴格小於 2.8f 才回人，否則回空，沒看到改選第二近。`jumper-near` 改重讀值為例。2、7 相距 1，若其他人都更遠，回 7。',
                '3. 僅回空且 2 到 L+356 水平距 <8 才抽 `AEAA00()%20==3`。C 顯示的 `2.8f < 8` 不是常真。區 **6** 對 11:3 最後回 0，即使已抽；區 **8** 保留。即使 B+1360 正也先問，**有抽不表示有用**。`jumper-preference` 含單測此函式的跨區假設。',
            ],
            [
                '## 還有一次按串列選序號',
                '',
                '`49CFF1 → 553D10` 依[ORIGIN](jumper-origin.md)找 sector。正值走 success 不分偏好；否則偏好 1 選 air、0 選非 air，所求子集空才回整串 fail。下表列每個餘數對應的**原串序號**，不是 XML 子節點號。`jumper-pool` 的 count15 是產出該餘數的 15 位整數個數，不把呼叫次數或遊戲頻率當均勻。',
                *table('區', '串', '偏好', '實選', '回整串', '抽點', '原序號'),
                *rows,
                '',
                '因此接續位置的 28，就算沒人又抽中 3，還是那三條 fail。`5542CD` 內查一次解，`49D5B1` 再用 B+1364/1360/1368 查一次才寫 B+1304，沒有再抽。`jumper-lookup` 試原串兩端和越界，**不是子集**的範圍。26、27 的 success 各只有一筆，故「首」和「末」是同一個 index。',
            ],
        ],
        check,
    )
    return book
