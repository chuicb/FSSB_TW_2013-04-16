"""Catalog vs. possession, and one MyItemShop row from its node to a button and back."""

from itertools import product

import shop_fields
import wire
from client import instructions, publish, require, row, table
from dispatch import factory
from ui_calls import literal, panel_at

TABLES = {
    'stock-tests': 'id scope selector flag rows variants count bytes indices',
    'stock-slots': 'slot screenOffset templateVA lookupVA storeVA Cline child id rect equipTarget',
}
HELD = ('Item', 'MyItemShop')
CATALOG = ('Item', 'ItemShop', 'Lobby', 'ClubLobby')


def catalog(scope, tag, n, flag=False):
    """Physical site ordinals. tag selects a branch except on the separate Item route."""
    require(scope in CATALOG and n >= 0, '6068 example')
    if scope == 'Item':
        return (0, 1, 2, 3) + ((4,) + (5,) * 5 + tuple(range(6, 15))) * n
    if tag == 5:
        return (0,)
    if tag in (1, 4):
        return (0, 1)
    item = (3, 4, 5, 6) + (7,) * 5
    if scope == 'ClubLobby':
        item += (8,) + ((9, 10, 11) if flag else (12, 13, 14)) + tuple(range(15, 30))
    else:
        item += tuple(range(8, 28))
    return (0, 1, 2) + item * n


def option_size(tag):
    return 12 if tag in (1, -2) else 4 if tag == 2 else 0


def owned(scope, items, skip=False):
    require(scope in HELD, '6066 scope')
    if scope == 'Item' and skip:
        return ()
    path = [0, 1, 2]
    if scope == 'MyItemShop':
        path.append(3)
    for tag, count in items:
        require(count >= 0, '6066 nonnegative example count')
        if scope == 'MyItemShop':
            path.extend(range(4, 10))
            if tag in (1, -2):
                path.extend((10, 11, 12))
            elif tag == 2:
                path.append(13)
            path.extend((14, 15, 16, 17))
            path.extend((18, 19, 20) * count)
            path.append(21)
        else:
            path.extend(range(3, 8))
            if tag in (1, -2):
                path.extend((8, 9, 10))
            elif tag == 2:
                path.append(11)
            path.append(12)
            path.extend((15, 16) * count if count else (13, 14))
    if scope == 'MyItemShop':
        path.append(22)
    return tuple(path)


def variants(op, scope):
    if op == 6068:
        for tag, flag, n in product(
            (None,) if scope == 'Item' else (1, 2, 4, 5), (0, 1) if scope == 'ClubLobby' else (None,), (0, 1, 2)
        ):
            if n and tag in (1, 4, 5):
                continue
            path = catalog(scope, tag, n, flag)
            if scope == 'Item':
                size = 16 + 54 * n
            elif tag in (1, 4, 5):
                size = 4 if tag == 5 else 8
            else:
                size = 12 + (106 if scope == 'ClubLobby' else 110) * n
            yield tag, flag, n, '', path, size
        return
    if scope == 'Item':
        yield None, 1, 0, '', owned(scope, (), True), 0
    samples = [(), ((1, 0), (2, 1)), *((pair,) for pair in product((0, 1, -2, 2), (0, 1, 2)))]
    for items in samples:
        path = owned(scope, items)
        if scope == 'Item':
            size = 12 + sum(24 + option_size(d) + 8 * max(1, k) for d, k in items)
        else:
            size = 17 + sum(39 + option_size(d) + 12 * k for d, k in items)
        yield (
            None,
            0 if scope == 'Item' else None,
            len(items),
            ' '.join(f'{d}:{k}' for d, k in items),
            path,
            size,
        )


def verify_forms(c):
    instructions(
        c,
        {
            0x6D4A22: 'cmp dword ptr [ebp - 0x20], 5',
            0x6D4A48: 'cmp dword ptr [ebp - 0x20], 1',
            0x6D4A96: 'call 0x5575a0',
            0x6D4AA5: 'cmp dword ptr [ebp - 0x20], 4',
            0x6D4B39: 'call 0x5575a0',
            0x6D4BC1: 'call 0x557340',
            0x6D4BCE: 'call 0x6debd0',
            0x6D4C71: 'cmp edx, dword ptr [ebp - 0x18]',
            0x6D4D24: 'cmp dword ptr [ebp - 0xe0], 5',
            0x6D4D58: 'cmp dword ptr [ebp + eax*4 - 0xc0], 0x95511',
            0x6D4D78: 'mov edx, dword ptr [ebp - 0xc0]',
            0x6D4D85: 'call 0x5e9bf0',
            0x6D4FAC: 'add eax, 0x100',
            0x6D4FDD: 'lea edx, [ebp - 0xdc]',
            0x6D4FF1: 'call 0x46bcb0',
            0x6D4FF6: 'jmp 0x6d4c65',
            0x46BCD1: 'call 0x46c1b0',
            0x46C20D: 'add edx, 8',
            0x46C218: 'call 0x46d000',
            0x46D01D: 'mov ecx, 0x2c',
            0x46D025: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x718D62: 'cmp dword ptr [ebp - 0x1c], 5',
            0x718D91: 'cmp dword ptr [ebp - 0x1c], 1',
            0x718DEE: 'cmp dword ptr [ebp - 0x1c], 4',
            0x718FD2: 'cmp ecx, dword ptr [ebp - 0x18]',
            0x719085: 'cmp dword ptr [ebp - 0xe0], 5',
            0x7190C9: 'call 0x5e9bf0',
            0x719336: 'call 0x46bcb0',
            0x643DB2: 'cmp dword ptr [ebp - 0x20], 5',
            0x643DD8: 'cmp dword ptr [ebp - 0x20], 1',
            0x643E2C: 'cmp dword ptr [ebp - 0x20], 4',
            0x643FBA: 'cmp ecx, dword ptr [ebp - 0x18]',
            0x64406D: 'cmp dword ptr [ebp - 0xe0], 5',
            0x6440D1: 'movzx ecx, byte ptr [0x11b6ad4]',
            0x6440DA: 'je 0x64412f',
            0x64412D: 'jmp 0x644180',
            0xAF5C71: 'cmp ecx, dword ptr [ebp - 8]',
            0xAF5CB3: 'cmp dword ptr [ebp - 0x18c], 5',
            0xAF5CF4: 'call 0x5e9bf0',
            0xAF5D0D: 'call 0x5e9f10',
            0xAF63BF: 'cmp dword ptr [eax + 0xe8], 1',
            0xAF63C8: 'jmp 0xaf6779',
            0xAF64DE: 'cmp ecx, dword ptr [ebp - 8]',
            0xAF65AC: 'cmp dword ptr [ebp - 0x9c], 1',
            0xAF65B5: 'cmp dword ptr [ebp - 0x9c], -2',
            0xAF661A: 'cmp dword ptr [ebp - 0x9c], 2',
            0xAF665F: 'cmp dword ptr [ebp - 0x88], 0',
            0xAF66A1: 'cmp dword ptr [ebp - 0x88], 1',
            0xAF66CB: 'cmp eax, dword ptr [ebp - 0x88]',
            0xAF6764: 'call 0xafc630',
            0x7493F1: 'sub eax, 1',
            0x7493F5: 'mov ecx, 0xf',
            0x7493FA: 'idiv ecx',
            0x749405: 'mov dword ptr [edx + 0x494], eax',
            0x74944F: 'add ecx, 0xd0',
            0x749455: 'call 0x754c80',
            0x749475: 'cmp dword ptr [0x11b6a04], 0',
            0x74947C: 'je 0x74958d',
            0x749572: 'call 0x754dd0',
            0x749588: 'call 0x754c80',
            0x7495A2: 'cmp eax, dword ptr [ebp - 0xc]',
            0x749606: 'call 0x5e9bf0',
            0x749683: 'cmp dword ptr [ebp - 0xe8], 1',
            0x74968C: 'cmp dword ptr [ebp - 0xe8], -2',
            0x7496F1: 'cmp dword ptr [ebp - 0xe8], 2',
            0x7497AB: 'cmp ecx, dword ptr [ebp - 0x30]',
            0x7497AE: 'jge 0x7498a5',
            0x74982C: 'cmp dword ptr [ebp - 0xd4], 0',
            0x749835: 'cmp dword ptr [ebp - 0x138], 0x14',
            0x74984C: 'cmp dword ptr [ebp - 0x138], 0x15',
            0x749876: 'mov dword ptr [ebp + ecx*4 - 0xc4], edx',
            0x749889: 'mov dword ptr [ebp + eax*4 - 0x94], ecx',
            0x74989C: 'mov dword ptr [ebp + edx*4 - 0x64], eax',
            0x7498F8: 'lea eax, [ebp - 0x128]',
            0x74990C: 'call 0x754dd0',
            0x749922: 'add eax, 0xbc',
            0x74993F: 'call 0x74c330',
            0x754DF1: 'call 0x755010',
            0x75506D: 'add edx, 8',
            0x755078: 'call 0x7557e0',
            0x7557FD: 'mov ecx, 0x40',
            0x755805: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
        },
    )


def stock(c, routes, record):
    verify_forms(c)
    rows = []
    for op, scopes in ((6068, CATALOG), (6066, HELD)):
        require({r.scope for r in routes if r.op == op} == set(scopes), f'{op}: all direct layers')
        for scope in scopes:
            sites = shop_fields.sites(c, routes, record, op, scope)
            edges = shop_fields.copy_edges(c.asm(c.fn_at(sites[0].pc)), [s.pc for s in sites])
            seen = set()
            for tag, flag, n, variant, path, size in variants(op, scope):
                require(size == sum(sites[i].width for i in path), f'{op} {scope} widths')
                shop_fields.check_order(edges, path)
                seen.update(path)
                record(
                    'stock-tests', op, scope, tag, flag, n, variant, len(path), size, ' '.join(map(str, path))
                )
                if (op == 6068 and tag in (2, None) and n == 1 and not flag) or (
                    op == 6066 and variant in ('0:1', '1:0', '1:0 2:1')
                ):
                    rows.append(
                        row(
                            op,
                            scope,
                            f'{c.fn_at(sites[0].pc):X}',
                            len(sites),
                            variant or ('—' if tag is None else f't={tag}'),
                            n,
                            len(path),
                            size,
                        )
                    )
            require(seen == set(range(len(sites))), f'{scope} {op}: direct copy coverage')
            if op == 6066 and scope == 'MyItemShop':
                for i, off in {
                    4: 8,
                    5: 12,
                    7: 64,
                    8: 68,
                    9: 72,
                    14: 92,
                    15: 96,
                    16: 252,
                    17: 256,
                    21: 260,
                }.items():
                    require(sites[i].dest == shop_fields.frame(-296 + off - 8), f'MyItemShop node {off}')
            if scope == 'ClubLobby':
                require(
                    [(v.width, v.line, v.dest) for v in sites[9:12]]
                    == [(v.width, v.line, v.dest) for v in sites[12:15]],
                    'identical triplets',
                )
    return rows


# The control pointer, not a decimal parsed out of an id, selects the item row.
TEMPLATES = (
    (486833, 0x73E52C, 0x73E54D, 0x73E55E, 984),
    (486839, 0x73E5CC, 0x73E5ED, 0x73E5FE, 564),
    (486844, 0x73E66A, 0x73E68B, 0x73E69C, 744),
    (486849, 0x73E708, 0x73E729, 0x73E73A, 1104),
    (486878, 0x73EA06, 0x73EA27, 0x73EA38, 1044),
)


def grid(c, sc, record):
    cls = factory(c)[16]
    require(
        cls == 'CInterfaceLayer_MyItemShop'
        and c.u32(c.vt[cls] + 40) == 0x746100
        and c.u32(c.vt[cls] + 164) == 0x73DAB0,
        '16 v10/v41',
    )
    panel = panel_at(c, 0x73DAB0, 0x73DBC9)
    require(panel == 'ui_shop/ui_myitemshop.bml', 'inventory UI')
    root = sc.interfaces[panel]
    overlay = root[9]
    require(
        literal(c, shop_fields.at(c, 0x74C363, 'push')) == overlay.findtext('id') == 'vartexgroup_itemequip',
        'equipment overlay',
    )
    targets = overlay.findall('target/rect')
    require(
        len(targets) == 15
        and [r.text for r in overlay.findall('source/rect')] == ['20 42 0 0', '92 142 109 160'],
        'equipment atlas',
    )
    require(literal(c, shop_fields.at(c, 0x7462C2, 'push')) == 'button_myitem_', 'prefix')
    require(literal(c, shop_fields.at(c, 0x74C9E1, 'push')) == 'u%d.png', 'item icon')
    instructions(
        c,
        {
            0x73E4F2: 'cmp dword ptr [ebp - 0x1c8], 0xf',
            0x73E516: 'movzx ecx, byte ptr [0x11b6b18]',
            0x73E51F: 'je 0x73e5c5',
            0x7462C0: 'push 0xe',
            0x7462CB: 'call 0xfe0e86',
            0x7462E9: 'cmp dword ptr [ebp - 0x28], 0xf',
            0x7462F8: 'mov edx, dword ptr [ecx + eax*4 + 0x234]',
            0x7462FF: 'cmp edx, dword ptr [ebp + 0xc]',
            0x74630E: 'call 0x74edd0',
            0x74C388: 'cmp dword ptr [ebp - 0x1c], 0xf',
            0x74C392: 'push 0',
            0x74C39B: 'call 0xc415f0',
            0x74C3A7: 'call 0xc41690',
            0x74C3B2: 'push 0',
            0x74C3C2: 'mov eax, dword ptr [edx + 0x24]',
            0x74C931: 'mov edx, dword ptr [ecx + 0xd0]',
            0x74C9C0: 'cmp dword ptr [ebp - 0x18], 0xf',
            0x74C9C6: 'jmp 0x74ed39',
            0x74C9DD: 'mov ecx, dword ptr [eax + 0xc]',
            0x74CA17: 'call 0x9a9850',
            0x74CC34: 'cmp dword ptr [eax + 0x44], 0',
            0x74CC38: 'je 0x74cf7c',
            0x74CC41: 'cmp dword ptr [ecx + 0x44], 0xa',
            0x74CC45: 'jne 0x74cd48',
            0x74CD5A: 'push 1',
            0x74CD6A: 'mov edx, dword ptr [eax + 0x24]',
            0x74CD6F: 'push 1',
            0x74CD78: 'call 0xc415f0',
            0x74CD7D: 'movzx ecx, byte ptr [0x11b6b18]',
            0x74CDF7: 'call 0x557630',
            0x74CE8E: 'movzx edx, byte ptr [ecx + 0x104]',
            0x74CF13: 'movzx edx, byte ptr [ecx + 0xbc]',
            0x74CF31: 'call 0xc49380',
            0x74CF4A: 'call 0xc49380',
            0x74CF72: 'call 0xc49380',
        },
    )
    masks = {
        int(a.split(', ')[1], 16) for v, o, a in c.asm(0x74C330) if 0x74CE12 <= v <= 0x74CE80 and o == 'and'
    }
    require(masks == {1 << i for i in range(9, 18)}, 'accessory catalog bits')
    rows = []
    for line, push, find, store, base in TEMPLATES:
        pattern = literal(c, shop_fields.at(c, push, 'push'))
        require(
            pattern and f'"{pattern}"' in c.lines[line] and shop_fields.at(c, find, 'call') == '0xc3b7f0',
            f'L{line}: template',
        )
        require(shop_fields.at(c, store, 'mov').endswith(f'*4 + {base:#x}], eax'), f'{store:X}: slots')
        for slot, target in enumerate(targets):
            key = pattern % slot
            ((child, w),) = ((i, t) for i, t in enumerate(root) if t.findtext('id') == key)
            rect = w.findtext('target/normal/rect')
            require(w.tag == 'button' and rect, f'{key} normal')
            record(
                'stock-slots',
                slot,
                base + slot * 4,
                f'{push:X}',
                f'{find:X}',
                f'{store:X}',
                line,
                child,
                key,
                rect,
                target.text,
            )
            if slot in (0, 14):
                rows.append(row(slot, child, key, base + slot * 4, rect, target.text))
    return rows


def reaching_values(code, start, end, slot):
    """Over-approximate direct stores to one local. Ignore branch predicates and call effects.

    This is used only on the reviewed stack flag, whose address is passed as
    memcpy source. Unknown stores remain unknown, rather than defaulting to 0.
    """
    pos = {pc: i for i, (pc, _, _) in enumerate(code)}
    pending = [(pos[start], None)]
    seen = set()
    values = set()
    while pending:
        i, value = pending.pop()
        if (i, value) in seen:
            continue
        seen.add((i, value))
        pc, op, arg = code[i]
        if pc == end:
            values.add(value)
            continue
        if op in ('int3', 'ret'):
            continue
        dst, _, src = arg.partition(', ')
        if dst == slot and op not in ('cmp', 'test', 'push'):
            value = wire.integer(src) if op == 'mov' else None
        if op.startswith('j'):
            require(wire.integer(arg) in pos, f'unknown edge {pc:X}')
            pending.append((pos[wire.integer(arg)], value))
        if op != 'jmp':
            pending.append((i + 1, value))
    return values


def action(mark, other):
    if mark == 10:
        return 0x74EED2
    if mark != 0:
        return 0x74F2AA
    return 0x74EFC2 if other != 0 else 0x74F0DD


def actions(c, sc, record):
    hit = shop_fields.sent(c, 0x74F0DD, 6069, 494433, None)
    require(
        hit.alternatives == '4,4 / 4×4'
        and reaching_values(c.asm(hit.fn), 0x74EDED, 0x74F06D, 'dword ptr [ebp - 4]') == {0},
        '6069 condition',
    )
    for pc, op, line, length in (
        (0x74F2AA, 6069, 494391, 8),
        (0x74EFC2, 5060, 494417, 8),
        (0x74C12D, 6065, 493388, 12),
        (0x74BFF0, 7085, 493362, 0),
    ):
        shop_fields.sent(c, pc, op, line, length)
    instructions(
        c,
        {
            0x74EDED: 'mov dword ptr [ebp - 4], 0',
            0x74EE1D: 'mov ecx, dword ptr [eax + 0xd0]',
            0x74EEAF: 'cmp edx, dword ptr [ebp + 8]',
            0x74EEBB: 'cmp dword ptr [eax + 0x44], 0xa',
            0x74EF01: 'call 0x5e9920',
            0x74EF06: 'jmp 0x74f3d1',
            0x74EF0E: 'mov eax, dword ptr [edx + 8]',
            0x74EF11: 'mov dword ptr [ebp - 0x20], eax',
            0x74EF17: 'mov edx, dword ptr [ecx + 0xc]',
            0x74EF1A: 'mov dword ptr [ebp - 0x1c], edx',
            0x74EF20: 'cmp dword ptr [eax + 0x44], 0',
            0x74EF24: 'jne 0x74f20f',
            0x74EF2D: 'cmp dword ptr [ecx + 0x60], 0',
            0x74EF31: 'je 0x74effb',
            0x74EF81: 'lea eax, [ebp - 0x1c]',
            0x74F04B: 'lea ecx, [ebp - 0x20]',
            0x74F06D: 'cmp dword ptr [ebp - 4], 0',
            0x74F071: 'jne 0x74f0bb',
            0x74F080: 'call 0xfe0cc4',
            0x74F0A4: 'call 0xfe0cc4',
            0x74F20F: 'mov dword ptr [ebp - 4], 1',
            0x74F266: 'lea eax, [ebp - 0x20]',
            0x74B679: 'call 0x5e9bf0',
            0x74B67E: 'cmp dword ptr [ebp - 0x40], 0',
            0x74B684: 'cmp dword ptr [ebp - 0x40], 1',
            0x74B6B1: 'add edx, 0xbc',
            0x74B6B8: 'call 0xfe0cc4',
            0x74B71B: 'cmp dword ptr [ebp - 0x5c], 0',
            0x74B71F: 'je 0x74b826',
            0x74B833: 'mov edx, dword ptr [ecx + 0xd0]',
            0x74B8C1: 'mov ecx, dword ptr [eax + 8]',
            0x74B8C4: 'cmp ecx, dword ptr [ebp - 0x48]',
            0x74B8C7: 'jne 0x74b906',
            0x74B8CC: 'mov al, byte ptr [ebp - 0x5d]',
            0x74B8CF: 'mov byte ptr [edx + 0x104], al',
            0x74B8D5: 'cmp dword ptr [ebp - 0x40], 0',
            0x74B8DE: 'mov dword ptr [ecx + 0x44], 1',
            0x74B8EA: 'mov dword ptr [edx + 0x44], 0',
            0x74B8F4: 'cmp dword ptr [eax + 8], -0xa',
            0x74B911: 'call 0x74c330',
            0x74BDF4: 'call 0x74c040',
            0x74C064: 'cmp dword ptr [0x11b6a04], 0',
            0x74C06D: 'cmp dword ptr [ebp + 8], 8',
            0x74C079: 'call 0x74bf90',
        },
    )
    ((_, _, key, n, text),) = shop_fields.labels(c, sc, record, [('16 物品標記 10', 0x74EED2, 494373)])
    results = {
        0x74EED2: f'{key} L{n} {text}',
        0x74F2AA: '6069，8 B，取 K',
        0x74EFC2: '5060，8 B，取 C',
        0x74F0DD: '6069，這條路 16 B，取 K',
    }
    rows = []
    for mark, other in ((10, 0), (1, 0), (0, 1), (0, 0)):
        pc = action(mark, other)
        rows.append(row(mark, other, f'{pc:X}', results[pc]))
    return rows


def report(c, sc, routes, record, check):
    rows = stock(c, routes, record)
    buttons = grid(c, sc, record)
    picks = actions(c, sc, record)
    ((number, name),) = ((i, r[2]) for i, r in enumerate(sc.txt['itemshop.txt'], 2) if r[0] == '611601')
    publish(
        'inventory.md',
        [
            '# 目錄、持有列與裝備標記',
            '',
            '[判讀](../economy.md) · [單買與結果](purchases.md) · [大廳外觀](balances.md) · [選項與加成](../gameplay.md#三種裝備相關提示三套編號) · [資源目錄](catalog.md)',
            '',
            '## 6068 與 6066 不是兩份同型的物品陣列',
            '',
            '按 [receive](primary-receive.md) 的全部六條路徑分開。`shop-reads.tsv` 的 index 從 0 計；`stock-tests.tsv` 按代入順序列出這些 index，可重複或略過。各步另查 PE：從入口到返回，每對相鄰讀點都須能不經其他讀點走通。這項檢查保留條件跳轉兩側，不能證明實際可達。下表只選取幾個代入，非負 n 為這次的列數，並非帳戶總數。',
            *table('ID', '畫面', '函式', '實體點', 't 或 d:k', 'n', '代入複製次數', '至此 B'),
            *rows,
            '',
            '### 6068：先查層，再查 t',
            '',
            '- ItemShop、Lobby、ClubLobby 先讀 DWORD t。5 到 4 B；1、4 到 8 B。ItemShop L440710–440737，1 和 4 分別有 `5575A0(…,0)`、`5575A0(…,1)`，4 還見 `557340 → 6DEBD0`。不是三種都要讀列數。',
            '- 其餘 t 有第三個 DWORD n。ItemShop 和 Lobby 為 `12+110n` B，每列先 4 個 DWORD、5 個 DWORD，再 `4×3,1,4×14,1,4`。ClubLobby 為 `12+106n`，沒有最後那個 DWORD。`6440DA` 分別走兩組 `4,4,1` 中的一組，取決於 `11B6AD4`；兩臂在 C 共用 L379455、379457、379459，PE 目的也相同，不可多加 9 B。',
            f'- ItemShop `6D4D78` 取五碼中首碼查 `5E9BF0`（L337308–337383：十進位鍵、item、ItemName）。`6D4D58` 另比對 611601，目錄 L{number}「{name}」，僅見對區域變數的指派，不能據此解釋商品效果。`6D4FF1 → 46BCB0 → 46C1B0 → 46D000` 從 EBP−DCh 向節點 +8 複製 44 個 DWORD；110 B 不是記憶體步長。',
            '- Item `AF5B50` 另讀四個 DWORD 才開始，`16+54n`。L921328–921354 的每列是 `4,5×4,3×4,1,4×4,1`，首碼另查名稱、說明。',
            '',
            '### 6066：把 d 的附加量和 k 分開',
            '',
            '令 `X(1)=X(−2)=12`，`X(2)=4`，其餘 X=0。',
            '',
            '- MyItemShop L492218–492311：四個 DWORD；每列 `4,4,4,2,4,4(d)`、X(d)、`4,4,4,4(k)`、k 次三個 DWORD、1 B；所有列後還有 **1 B** 到畫面 +188。即 `17+Σ(39+X(d)+12k)`。d=1,k=0 與 d=0,k=1 都讀過 68 B，後者才有三欄選項。',
            '- Item L921467–921531：該層 +232 等於 1 時跳過；否則 `12+Σ(24+X(d)+8×max(1,k))`。每列先五個 DWORD（最後是 d），X(d) 後才讀 k。k=0 仍有兩個固定 DWORD，正數改按筆讀兩欄。公式只代入 k≥0。',
            '',
            '## 一件物品的三個不同數字',
            '',
            '16.MyItemShop：先清畫面 +208；`11B6A04` 非零時把 +220 的候選逐筆插入再清 +220。`74990C → 754DD0 → 755010 → 7557E0` 另把每筆 EBP−128h 起的 256 B 放到節點 N+8。畫面 +1168 是第三個 DWORD；第二個用來算 `(值−1)/15+1`（有號除法）存 +1172。迴圈看第四個 DWORD。',
            *table('量', '6066 讀序', '節點 N+', '後續'),
            row('列鍵 K', 4, 8, '6070 t=0/1 比對；不是圖檔編號'),
            row('物品碼 C', 5, 12, '5E9BF0 名稱、74C9E1 的 u%d.png、9A9850 選包'),
            row('標記 M', 8, 68, '裝備框與點按分流，並非 d'),
            row('d', 9, 72, '決定本列附加量 X'),
            row('選項／另一分流', '14 / 15', '92 / 96', '前者控制三欄儲存；後者決定 5060 分支'),
            row('k 和尾 byte', '17 / 21', '256 / 260', '三欄數目、飾品按鈕分支'),
            '',
            '### 畫面及按鈕',
            '',
            'v41 `73DAB0` 載 `ui_shop/ui_myitemshop.bml`。`stock-slots.tsv` 核對 5 組各 15 顆按鈕。L493604–493609 先將 #9 `vartexgroup_itemequip` 各目的格指向來源 0（20 42 0 0）、請求隱藏；L493675–493738 走到串列尾或第 15 筆為止。M 非零且不為 10 有設來源 1（92 142 109 160）及顯示的路徑。M=10 走另一支。',
            *table('索引', '子序', 'id', '畫面+', 'normal', '裝備框目標'),
            *buttons,
            '',
            '三種操作鈕的 normal 在同一格重疊；不能由座標推定哪顆可用。`button_accitem_check%d` 另受 `11B6B18` 限制，L493739–493770 查到的商品旗標位 9…17 至少一個及 N+260 非零才進一步設定；還有查畫面 +188 是否等於 2 的分流。',
            '',
            'v10 `746100` L491039、491499–491504：比對 `button_myitem_` 前 14 字元，再找畫面 +564+4i 的指標是否等於事件物件，**不是解析字尾**。`74630E → 74EDD0` 以 i 走到節點，以下為代入例；不含獨立出售按鈕。',
            *table('M', 'N+96', '定位', '操作或文字'),
            *picks,
            '',
            '- `74F0DD` 在[通用送表](primary-send.md)保守列為 8／16 B。沿此函式直接跳轉，連不判斷條件的兩側都走，`74F06D` 看到的 EBP−4 直接定義仍只有 0：`74EDED` 清零，寫 1 的 `74F20F` 在另一臂。故 `74F071` 不跳，`74F080 / 74F0A4` 兩筆都在。此判讀假設呼叫不間接改寫來源暫存。',
            '- 另一端只看 `6070 → 74B5C0` 的 t=0/1：讀到 K 時 `74B679` 也拿它查 `5E9BF0`（不保證命中），再讀兩個 byte，第二個立即到畫面 +188，**早於** r=0 判斷。r=0 才用 K 找首筆相等的 N+8，把第一個 byte 寫 N+260、M 改成 t=0 時 1，t=1 時 0，然後 `74B911 → 74C330`。未命中也能刷新，但不能推出已裝備。',
            '- L493274 的命中另以 K≤−10 更新旗，出迴圈仍非零才叫 `74C040`。該函式有 `6065` 的 12 B 送點；`11B6A04` 非零且第一參數為 8 時先經 `74BF90` 的 `7085`。沒有以此證明 `6069/6070` 或 `6065/6066` 必然成對。',
        ],
        check,
    )
