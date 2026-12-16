"""Physical read sites and conditional examples for the two skill shops and the skill-bag adapter."""

from itertools import product

import dispatch
import shop_fields as sf
from client import instructions, require, row, table
from ui_calls import literal, panel_at

TABLES = {
    'skill-tests': 'id scope flag status p groups pairs copies bytes indices',
}
BAG = 'PopupSkillBag:0'


def response(op, status):
    require(op in (6108, 6118), 'skill status reader')
    head = (0, 1, 2)
    if status == -3:
        return head + ((5,) if op == 6108 else (3,))
    if op == 6108 and status == 11:
        return head + (3, 4)
    return head


def listing(op, flag, p, pairs):
    """p counts the DWORDs preceding three words. One entry per row in pairs, even on the short arm."""
    require(op in (6114, 6116) and p >= 0 and all(k >= 0 for k in pairs), 'skill list example')
    if op == 6114:
        require(flag is None and p == 0, '6114 prefix')
        path = [0]
        first = 1
    else:
        require(flag in (0, 1), '6116 flag')
        start = 0 if flag else 11
        path = [start, start + 1] + [start + 2] * p + [start + 3] * 3 + [start + 4]
        first = 5
        if not flag:
            require(not any(pairs), 'short arm has no pair counts')
            return tuple(path) + (16, 17) * len(pairs)
    for n in pairs:
        path.extend(range(first, first + 4))
        path.extend((first + 4, first + 5) * n)
    return tuple(path)


def bag(groups):
    """Four sublists in physical (outer, inner) order. Each entry is the number of stat pairs."""
    require(len(groups) == 4, 'two by two')
    path = [0, 1, 2]
    for i, group in enumerate(groups):
        require(len(group) < 256, 'bag byte count')
        if i % 2 == 0:
            path.append(3)
        path.extend((4, 5))
        for m in group:
            require(m >= 0, 'bag example pair count')
            path.extend(range(6, 11))
            path.extend((11, 12) * m)
    return tuple(path)


def bag_reader(c, routes, record):
    # Four distinct adapters to one local command. Don't count a VSLogic indirection as a fifth copy.
    selected = [r for r in routes if r.op == 6146 and r.arg]
    require(
        [r.scope for r in selected] == ['Room', 'TOTournamentWholeList', 'TournamentMatchList', 'VSLobby'],
        '6146 scopes',
    )
    ((name, reads),) = dispatch.subcommand(c, 0x7C6400, 0)
    require(name == '→7C6430', 'bag reader')
    for r in selected:
        require(
            dispatch.forwards(c, r.fn, r.arg) == [('70.PopupSkillBag:0→7C6400' + name, reads)],
            '6146 forwarding',
        )
    instructions(
        c,
        {
            0x7C640F: 'cmp dword ptr [ebp - 8], 0',
            0x7C6413: 'je 0x7c6417',
            0x7C6415: 'jmp 0x7c6428',
            0x7C6423: 'call 0x7c6430',
            0x7C6542: 'cmp dword ptr [ebp - 0x50], 2',
            0x7C6546: 'jge 0x7c69af',
            0x7C657C: 'cmp dword ptr [ebp - 0x80], 2',
            0x7C6580: 'jge 0x7c69aa',
            0x7C65C6: 'cmp edx, 1',
            0x7C65C9: 'jne 0x7c6605',
            0x7C65D2: 'cmp eax, 2',
            0x7C65E1: 'mov dword ptr [edx + 0x118], ecx',
            0x7C65F0: 'cmp eax, 3',
            0x7C65FF: 'mov dword ptr [edx + 0x11c], ecx',
            0x7C6617: 'movzx edx, byte ptr [ebp - 0x49]',
            0x7C661B: 'cmp ecx, edx',
            0x7C661D: 'jge 0x7c69a5',
            0x7C683E: 'cmp edx, dword ptr [ebp - 0x88]',
            0x7C6844: 'jge 0x7c68a1',
            0x7C688A: 'call 0x5f69d0',
            0x7C689F: 'jmp 0x7c6829',
            0x7C68B5: 'movzx edx, byte ptr [ebp - 0x1b4]',
            0x7C68BD: 'movzx eax, byte ptr [ebp - 0x1b2]',
            0x7C68CB: 'call 0x5ea1a0',
            0x7C69A0: 'jmp 0x7c660b',
            0x7C69A5: 'jmp 0x7c6573',
            0x7C69AA: 'jmp 0x7c6539',
            0x7C69B9: 'mov dword ptr [edx + 0x10c], ecx',
            0x7C69C9: 'mov dword ptr [ecx + 0x110], eax',
            0x7C69DC: 'mov dword ptr [eax + 0x114], edx',
        },
    )
    result = sf.copy_sites(c, record, 6146, BAG, 0x7C6423, 0x7C6430, reads)
    require(
        [s.dest for s in result]
        == [sf.frame(x) for x in (-121, -81, -129, -436, -435, -73, -434, -433, -432, -140, -136, -24, -88)],
        'bag locals',
    )
    return result


def shop(c, sc):
    name = dispatch.factory(c)[27]
    require(name == 'CInterfaceLayer_MySkillShop' and c.u32(c.vt[name] + 164) == 0x756340, '27.MySkillShop')
    panel = panel_at(c, 0x756340, 0x756441)
    require(panel == 'ui_shop/ui_myskillshop.bml', 'skill shop panel')
    root = sc.interfaces[panel]
    for pc, line, idx in ((0x75FAEC, 501498, 11), (0x7626DA, 502450, 14), (0x76283E, 502477, 99)):
        key = literal(c, sf.at(c, pc, 'push'))
        require(key == root[idx].findtext('id') and f'"{key}"' in c.lines[line], f'L{line} slot')
    require(len(root[99].findall('target/child')) == 25, 'shop radio')
    instructions(
        c,
        {
            0x756A06: 'mov dword ptr [ecx + 0x73c0], 0x14',
            0x75F897: 'add ecx, 0x6f60',
            0x75F89D: 'call 0x76a490',
            0x75F8D8: 'cmp edx, dword ptr [ebp - 0x20]',
            0x75F8DB: 'jge 0x75faec',
            0x75F9B0: 'cmp eax, dword ptr [ebp - 0x4c]',
            0x75F9B3: 'jge 0x75fa10',
            0x75F9F9: 'call 0x5f69d0',
            0x75FA0E: 'jmp 0x75f99b',
            0x75FA2B: 'call 0x5ea1a0',
            0x75FA4B: 'call 0x5ea480',
            0x75FA9C: 'call 0x76ab90',
            0x75FAE7: 'jmp 0x75f8cc',
            0x75FB05: 'mov ecx, dword ptr [eax + 0x6f64]',
            0x75FB20: 'mov dword ptr [edx + 0x6f94], 0',
            0x75FB44: 'sub eax, 1',
            0x75FB4F: 'div dword ptr [ecx + 0x73c0]',
            0x75FBB5: 'call 0x760060',
            0x762291: 'cmp dword ptr [0x11b6820], 0',
            0x762298: 'je 0x76283e',
            0x762342: 'cmp edx, dword ptr [ecx + 0x6fa0]',
            0x762348: 'jge 0x7623ae',
            0x7623A3: 'mov dword ptr [ecx + 0x73d4], eax',
            0x7623C9: 'cmp dword ptr [ebp - 0x2a4], 3',
            0x7623D0: 'jge 0x762408',
            0x76243B: 'mov dword ptr [edx + 0x73b8], eax',
            0x76244D: 'mov dword ptr [ecx + 0x73bc], edx',
            0x762453: 'mov eax, dword ptr [ebp - 0x298]',
            0x76245D: 'mov ecx, 0x14',
            0x762462: 'idiv ecx',
            0x762464: 'add eax, 1',
            0x76246D: 'mov dword ptr [edx + 0x6f48], eax',
            0x7624AA: 'add ecx, 0x6f6c',
            0x7624B0: 'call 0x76a490',
            0x7624D6: 'cmp eax, dword ptr [ebp - 0x29c]',
            0x7624DC: 'jge 0x7626da',
            0x7625C3: 'cmp ecx, dword ptr [ebp - 0x34]',
            0x7625C6: 'jge 0x762644',
            0x76262A: 'call 0x5f69d0',
            0x76263F: 'jmp 0x7625ae',
            0x76265F: 'call 0x5ea1a0',
            0x76267F: 'call 0x5ea480',
            0x7626D0: 'call 0x76ab90',
            0x7626D5: 'jmp 0x7624c1',
            0x7626F0: 'cmp dword ptr [ebp - 0x298], 0',
            0x76270B: 'mov eax, dword ptr [ebp - 0x298]',
            0x762715: 'mov ecx, 0x19',
            0x76271A: 'idiv ecx',
            0x762722: 'mov dword ptr [edx + 0x6f98], eax',
            0x76274E: 'add ecx, 1',
            0x762758: 'call 0xc3ef00',
            0x7627EE: 'call 0x760de0',
            0x76286F: 'cmp dword ptr [ebp - 0x2d4], 0x14',
            0x762A20: 'cmp edx, dword ptr [ebp - 0x328]',
            0x762A73: 'cmp dword ptr [ebp - 0x2d4], 3',
            0x762ADF: 'mov dword ptr [eax + 0x73b8], ecx',
            0x762AF1: 'mov dword ptr [edx + 0x73bc], eax',
            0x762B0E: 'cmp dword ptr [ebp - 0x32c], 0x14',
            0x763081: 'cmp eax, dword ptr [ebp - 0x334]',
            0x763087: 'jge 0x763565',
            0x76309C: 'imul edx, edx, 0x26c',
            0x7630D6: 'imul ecx, ecx, 0x26c',
            0x763155: 'call 0x5ea1a0',
            0x7631AE: 'call 0x5ea480',
            0x763273: 'call 0x5f6da0',
            0x763560: 'jmp 0x76306c',
        },
    )


def statuses(c):
    instructions(
        c,
        {
            0x8585D7: 'cmp dword ptr [ebp - 0x1c], 0',
            0x8585DB: 'je 0x8585e7',
            0x8585DD: 'cmp dword ptr [ebp - 0x1c], 0xb',
            0x8585E1: 'jne 0x858961',
            0x8585F9: 'call 0x5ea1a0',
            0x8586AE: 'call 0x85d760',
            0x858713: 'call 0x85a640',
            0x85873D: 'cmp dword ptr [ebp - 0x1c], 0',
            0x858741: 'jne 0x85878a',
            0x858785: 'jmp 0x858887',
            0x8587CC: 'cmp dword ptr [ebp - 0x6c], 0',
            0x8587D0: 'jle 0x858814',
            0x858814: 'cmp dword ptr [ebp - 0x68], 0',
            0x858818: 'jle 0x85886d',
            0x85885C: 'cmp dword ptr [ebp - 0x68], 1',
            0x858868: 'call 0x5f5210',
            0x85895C: 'jmp 0x858c4b',
            0x858961: 'cmp dword ptr [ebp - 0x1c], -1',
            0x8589A6: 'cmp dword ptr [ebp - 0x1c], -2',
            0x8589EB: 'cmp dword ptr [ebp - 0x1c], -3',
            0x8589EF: 'jne 0x858aad',
            0x858A3C: 'call 0x5ea1a0',
            0x858A48: 'push 2',
            0x858A57: 'call 0x5ea1a0',
            0x858AAD: 'cmp dword ptr [ebp - 0x1c], -4',
            0x858C4B: 'cmp dword ptr [ebp - 0x1c], 0',
            0x858C51: 'cmp dword ptr [ebp - 0x18], 1',
            0x858C74: 'push 0x4e20',
            0x858C85: 'call 0x5e9920',
            0x763608: 'cmp dword ptr [ebp - 0x24], -2',
            0x763742: 'cmp dword ptr [ebp - 0x24], -3',
            0x763767: 'cmp dword ptr [ebp - 0x18], 3',
            0x76376D: 'mov dword ptr [ebp - 0x20], 2',
            0x76378E: 'call 0x5ea1a0',
            0x7637A8: 'call 0x5ea1a0',
            0x7638E8: 'cmp dword ptr [ebp - 0x24], -4',
            0x7639A0: 'cmp dword ptr [edx + 0x73b8], 0x14',
            0x7639AF: 'cmp dword ptr [eax + 0x73bc], 0x14',
        },
    )


QUOTES = (
    ('6108 r=0', 0x858752, 609407),
    ('6108 r=11 第一值正', 0x8587E1, 609384),
    ('6108 r=11 第二值正', 0x858829, 609392),
    ('6108 r=−1', 0x858972, 609287),
    ('6108 r=−2', 0x8589B7, 609293),
    ('6108 r=−3', 0x858A75, 609307),
    ('6108 r=−4', 0x858ABE, 609313),
    ('6118 r=−2', 0x7636B4, 502749),
    ('6118 r=−3', 0x7637D2, 502774),
    ('6118 r=−4 兩值均 20', 0x7639C3, 502801),
    ('6118 r=−4 其餘', 0x763A06, 502808),
)


def samples(op):
    if op in (6108, 6118):
        for rc in (0, 11, -1, -2, -3, -4):
            size = 16 if rc == -3 else 20 if op == 6108 and rc == 11 else 12
            yield None, rc, None, (), response(op, rc), size
    elif op == 6146:
        for groups in product(((), (0,), (1,)), repeat=4):
            size = 13 + sum(12 + 8 * m for group in groups for m in group)
            yield None, None, None, groups, bag(groups), size
        groups = ((2, 0), (), (1,), (1, 0))
        yield None, None, None, groups, bag(groups), 105
    else:
        for flag in (None,) if op == 6114 else (1, 0):
            for p, ms in product((0,) if op == 6114 else (0, 1, 3), ((), (0,), (0, 0), (1,), (0, 2))):
                if flag == 0 and any(ms):
                    continue
                size = 4 if op == 6114 else 18 + 4 * p
                size += 8 * len(ms) if flag == 0 else sum(16 + 8 * m for m in ms)
                yield flag, None, p if op == 6116 else None, (ms,), listing(op, flag, p, ms), size


def examples(c, routes, record):
    rows = []
    for op in (6108, 6114, 6116, 6118, 6146):
        if op == 6146:
            scope = BAG
            sites = bag_reader(c, routes, record)
        else:
            scope = 'SkillShop' if op == 6108 else 'MySkillShop'
            sites = sf.sites(c, routes, record, op, scope)
            if op == 6108:
                require(
                    [(s.line, s.dest) for s in sites[3:]]
                    == [(609374, '[ebp - 0x6c]'), (609376, '[ebp - 0x68]'), (609300, '[ebp - 0xdc]')],
                    '6108 arm order',
                )
        edges = sf.copy_edges(c.asm(c.fn_at(sites[0].pc)), [s.pc for s in sites])
        seen = set()
        for f, r, p, groups, path, size in samples(op):
            sf.check_order(edges, path)
            seen.update(path)
            require(sum(sites[i].width for i in path) == size, f'{op} conditional cursor')
            counts = ' '.join(str(len(g)) for g in groups)
            pairs = ' '.join(str(m) for g in groups for m in g) if f != 0 else ''
            record('skill-tests', op, scope, f, r, p, counts, pairs, len(path), size, ' '.join(map(str, path)))
            if (
                (op in (6108, 6118) and r in (11, -3))
                or (op == 6114 and pairs == '0 2')
                or (op == 6116 and p == 1 and size == 38)
                or (op == 6146 and (size == 105 or groups == ((1,), (), (), ())))
            ):
                rows.append(
                    row(
                        op,
                        scope,
                        '—' if f is None else f,
                        '—' if r is None else r,
                        p or '—',
                        counts or '—',
                        pairs or '—',
                        len(path),
                        size,
                    )
                )
        require(seen == set(range(len(sites))), f'{op} physical copies')
    return rows


def summary(c, sc, routes, record):
    shop(c, sc)
    statuses(c)
    rows = examples(c, routes, record)
    texts = sf.labels(c, sc, record, QUOTES)
    return [
        '## 技能店與持有技能',
        '',
        '20.SkillShop `6108` 和 27.MySkillShop `6118` 都先讀 r、Kind、No 三個 DWORD。兩邊都有以後兩值查名稱的路徑，**同為 −2 卻不是同一種點數**。下表是選列；文案是 Text.txt 的原字，不是執行時代入結果。',
        *table('條件', '推鍵 VA', '鍵', '行', '台版文字'),
        *[row(*t) for t in texts],
        '',
        '- `6108 → 858540`：0、11 共經 `85D760 / 85A640`。只有 11 再讀兩個 DWORD，分別大於 0 才各自格式化，同用 v67，第二值 > 1 另叫 `5F5210`。不能把文案中的遊戲貨幣當成已到帳。r=0 且 Kind≠1 時，`858C74` 給 `5E9920` 的一個參數為 20000，並非商品價格。',
        '- 兩邊 −3 都再讀一個 DWORD 當另一個 No；`858A48` 固定查 Kind 2，`763767` 則在原 Kind=3 時改查 2，否則沿用。注意 PE 的 6108 複製順序是 L609273、609275、609277、**L609374、609376、609300**，後三個實體點分屬兩臂。`6118 → 763580` 在 −4 看的是畫面 +29624、+29628 是否**同時**等於 20，對照下方背包的不同判斷。',
        '',
        '### 從兩條捲軸看 6114 與 6116',
        '',
        '`756441` 載入 `ui_shop/ui_myskillshop.bml`。稱含加成的較長一列為 L：四個 DWORD（Kind、No、值、m），再 m 對 DWORD。每對經 `5F69D0` 形成[加成文字](../gameplay.md#訓練與裝備加成)。',
        '',
        '- `6114 → 75F860`：先清畫面 +28512，讀列數 n，再 n 筆 L，`4+Σ(16+8m)` B；`75FA9C` 插入。#11 `scroll_myskill_unequip_list` 在串列非空時看 `(筆數−1)/畫面[29632]`，該除數在 `756A06` 設為 20。',
        '- `6116 → 762260`：兩臂皆讀 a、p、p 個 DWORD、**三個 WORD**、n，至此 `18+4p` B。a、n 到畫面 +29624、+29628。`11B6820` 非零才是 n 筆 L、`7626D0` 插入 +28524；零時 L502607–502630 只讀 n 對 Kind、No，落到畫面 +12752、+12756，跨列 620 B。',
        '- `11B6820` 非零時，以 a 做兩種計算：`762462` 有號除以 **20**，`(a−1)/20+1` 存 +28488；#14 `scroll_myskill_equip_list` 在 a 非零時以 **25** 為除數，`76271A` 結果另存 +28568，後加一交 `C3EF00`。例 a=21 得 2 與 1。#99 `button_gameskill_radio` 有 25 個 target/child，零旗標臂 `76286F` 卻先清 20 格。',
        '',
        '## 讀序驗算',
        '',
        '`shop-reads.tsv` 的 index 是每個 ID、scope 內的實體順序。`skill-tests.tsv` 的 indices 按代入條件重排，每對相鄰讀點也按[物品列的方式](inventory.md)查直接跳轉；flag 是 `11B6820` 是否非零。groups 列各組筆數，pairs 依列串接 m，短臂沒有 m。p=1 時，6116 長臂一筆 m=0 和短臂兩筆同為 **38 B**。均為非負計數的讀取進度，不宣稱是完整訊息。',
        *table('ID', '層', 'flag', 'r', 'p', 'groups', 'pairs', '複製', '至此 B'),
        *rows,
        '',
    ]
