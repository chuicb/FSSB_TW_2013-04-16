"""Skill-bag layout, local selection checks, skill-point recount and the independent change detector."""

from itertools import product

import bag_flags
import shop_fields as sf
import skill_lists
from client import instructions, publish, require, row, table
from dispatch import factory
from ui_calls import literal, panel_at

TABLES = {
    **skill_lists.TABLES,
    **bag_flags.TABLES,
    'bag-slots': 'status slot group child hitRect sprite templateVA offset iconRect fame fameTemplateVA fameOffset fameRect openTens openOnes dx dy page1Tens page1Ones page1OnesRect',
    'bag-tests': 'a b c includeC pages active cost before need gate decision after used lastOn lastCover',
}


def digits(slot):
    require(0 <= slot < 20, 'bag slot index')
    y, x = divmod(slot, 5)
    tens, units = divmod(slot + 1, 10)
    return tens + 1, units + 1, x * 71, y * 90


def page_digits(slot, page):
    """Raw atlas requests made by 7C6D40, not the earlier requests made by v41."""
    require(0 <= slot < 20 and page > 0, 'page digits')
    index = slot + 20 * (page - 1)
    return (index + 1) // 10 + 1, index % 10 + 2


def frame(c, sc):
    name = factory(c)[70]
    require(name == 'CInterfaceLayer_PopupSkillBag', 'screen 70')
    for slot, fn in (
        (6, 0x7C8EF0),
        (10, 0x7C96B0),
        (13, 0x7C9EA0),
        (40, 0x7C6400),
        (41, 0x7C4F70),
        (42, 0x7C6270),
    ):
        require(c.u32(c.vt[name] + 4 * slot) == fn, f'{name} v{slot}')
    panel = panel_at(c, 0x7C4F70, 0x7C5083)
    require(panel == 'ui_pop_skillbag/ui_popup_skillbag.bml', 'skill bag panel')
    root = sc.interfaces[panel]
    for pc, idx in (
        (0x7C9B43, 4),
        (0x7C971D, 5),
        (0x7C9B18, 6),
        (0x7C9B6E, 7),
        (0x7C9BF7, 8),
        (0x7C9EB9, 9),
        (0x7C50A2, 10),
        (0x7C50BE, 11),
        (0x7C8F06, 10),
        (0x7C906E, 11),
        (0x7C5C27, 188),
        (0x7C5C43, 189),
        (0x7C9D0B, 190),
        (0x7C9DC1, 191),
        (0x7C5E4A, 192),
        (0x7C5E66, 193),
        (0x7C734A, 194),
        (0x7C6131, 196),
        (0x7C6141, 197),
        (0x7C6157, 198),
    ):
        require(literal(c, sf.at(c, pc, 'push')) == root[idx].findtext('id'), f'{pc:X}: widget {idx}')
    require([len(root[i].findall('target/child')) for i in (9, 10, 11)] == [2, 20, 5], 'bag radios')
    for i in (192, 193):
        targets = root[i].findall('target/rect')
        require(
            len(targets) == 20
            and len({r.text for r in targets}) == 1
            and len(root[i].findall('source/rect')) == 11,
            'slot digits',
        )
    require(
        [r.text for r in root[194].findall('source/rect')] == ['0 0 0 0', '355 310 67 86']
        and len(root[194].findall('target/rect')) == 20,
        'inactive slots',
    )
    require([len(root[i].findall('source/rect')) for i in (197, 198)] == [10, 10], 'point digits')
    return root


def paging(c):
    """Keep the branches for page number, decoration and button state distinct."""
    instructions(
        c,
        {
            0x7C50B8: 'mov dword ptr [ecx + 0x28c], eax',
            0x7C50D4: 'mov dword ptr [edx + 0x294], eax',
            0x7C5C3D: 'mov dword ptr [edx + 0xec], eax',
            0x7C5C59: 'mov dword ptr [ecx + 0xf0], eax',
            0x7C6A16: 'mov eax, dword ptr [ecx + 0x114]',
            0x7C6A1C: 'lea eax, [edx + eax - 1]',
            0x7C6A51: 'lea eax, [ecx + eax - 1]',
            0x7C6E80: 'cmp dword ptr [0x11b6820], 0',
            0x7C6E87: 'je 0x7c74c2',
            0x7C6E9F: 'cmp dword ptr [ebp - 0x10], 0x14',
            0x7C6EAC: 'mov eax, dword ptr [edx + 0xfc]',
            0x7C6EB5: 'imul eax, eax, 0x14',
            0x7C6EBB: 'lea eax, [ecx + eax + 1]',
            0x7C6EC0: 'mov ecx, 0xa',
            0x7C6EC5: 'idiv ecx',
            0x7C6EC7: 'add eax, 1',
            0x7C6EDF: 'call 0xc407f0',
            0x7C6EF0: 'imul eax, eax, 0x14',
            0x7C6EF3: 'add eax, dword ptr [ebp - 0x10]',
            0x7C6EF7: 'mov ecx, 0xa',
            0x7C6EFC: 'idiv ecx',
            0x7C6EFE: 'add edx, 2',
            0x7C6F16: 'call 0xc407f0',
            0xC40810: 'call 0xc409f0',
            0xC4081E: 'jge 0xc40826',
            0xC40826: 'xor eax, eax',
            0x7C7344: 'cmp dword ptr [ebp - 8], 0x14',
            0x7C735B: 'push 0',
            0x7C7377: 'call 0xc407f0',
            0x7C7384: 'mov ecx, dword ptr [edx + 0x100]',
            0x7C738A: 'cmp ecx, dword ptr [eax + 0xfc]',
            0x7C7390: 'jne 0x7c74bd',
            0x7C7399: 'mov eax, dword ptr [edx + 0x10c]',
            0x7C73A2: 'add eax, dword ptr [ecx + 0x110]',
            0x7C73AA: 'jle 0x7c74bd',
            0x7C73E1: 'add eax, dword ptr [edx + 0x114]',
            0x7C73E8: 'mov ecx, 0x14',
            0x7C73ED: 'idiv ecx',
            0x7C73F2: 'jge 0x7c742b',
            0x7C744E: 'test edx, edx',
            0x7C7450: 'jne 0x7c7486',
            0x7C7497: 'push 1',
            0x7C74B3: 'call 0xc407f0',
            0x7C7920: 'cmp dword ptr [0x11b6820], 0',
            0x7C7929: 'cmp dword ptr [0x11b69b8], 1',
            0x7C7947: 'add ecx, dword ptr [eax + 0x114]',
            0x7C7967: 'cmp dword ptr [ebp - 4], 0x14',
            0x7C796B: 'jle 0x7c7998',
            0x7C7979: 'cmp eax, dword ptr [edx + 0x100]',
            0x7C797F: 'jne 0x7c7991',
            0x7C798A: 'idiv ecx',
            0x7C798C: 'mov dword ptr [ebp - 4], edx',
            0x7C799B: 'sub edx, 1',
            0x7C7A13: 'cmp dword ptr [ebp - 0xc], 0x14',
            0x7C7A1C: 'cmp edx, dword ptr [ebp - 4]',
            0x7C7A1F: 'jg 0x7c7a4b',
            0x7C7A25: 'push 1',
            0x7C7A30: 'call 0xc48470',
            0x7C7A44: 'call 0xc48570',
            0x7C7A4F: 'push 0',
            0x7C7A5A: 'call 0xc48470',
            0x7C7A6E: 'call 0xc48570',
            0xC484B5: 'call 0xc63f20',
            0xC484CF: 'mov eax, dword ptr [edx + 0x20]',
            0xC485B5: 'call 0xc63f20',
            0xC485CF: 'mov eax, dword ptr [edx + 0x24]',
            0x7C817C: 'push 2',
            0x7C818C: 'call 0x7c7910',
            0x7C9BA4: 'cmp dword ptr [ecx + 0x104], 0',
            0x7C9BED: 'call 0x7c8500',
            0x7C9CAC: 'mov ecx, 5',
            0x7C9CB1: 'idiv ecx',
            0x7C9CB9: 'cmp eax, dword ptr [edx + 0x104]',
            0x7C9D01: 'call 0x7c8500',
            0x7C9D2A: 'cmp dword ptr [edx + 0xfc], 1',
            0x7C9D43: 'sub ecx, 1',
            0x7C9D67: 'call 0x7c7b70',
            0x7C9D99: 'call 0x7c6d40',
            0x7C9DEC: 'cmp edx, dword ptr [ecx + 0x100]',
            0x7C9E04: 'add ecx, 1',
            0x7C9E13: 'push 0',
            0x7C9E28: 'call 0x7c7b70',
            0x7C9E5A: 'call 0x7c6d40',
            0x7C9F3B: 'mov dword ptr [edx + 0xfc], 1',
            0x7C9FAE: 'mov dword ptr [edx + 0xfc], 1',
            0x7C9FFA: 'call 0x7c6d40',
        },
    )


def controls(c, sc, record):
    root = frame(c, sc)
    paging(c)
    units = root[193].findall('source/rect')
    instructions(
        c,
        {
            0x7C510B: 'cmp dword ptr [ebp - 0x118], 0x14',
            0x7C5174: 'call 0xc3b7f0',
            0x7C5185: 'mov dword ptr [edx + ecx*4 + 0x238], eax',
            0x7C5346: 'cmp dword ptr [ebp - 0x118], 5',
            0x7C53AF: 'call 0xc3b7f0',
            0x7C53C0: 'mov dword ptr [ecx + edx*4 + 0x298], eax',
            0x7C5568: 'cmp dword ptr [0x11b6a94], 0',
            0x7C5590: 'cmp dword ptr [ebp - 0x118], 0x14',
            0x7C55F9: 'call 0xc3b7f0',
            0x7C560A: 'mov dword ptr [ecx + edx*4 + 0x37c], eax',
            0x7C586B: 'cmp dword ptr [ebp - 0x118], 5',
            0x7C58D4: 'call 0xc3b7f0',
            0x7C58E5: 'mov dword ptr [ecx + edx*4 + 0x4bc], eax',
            0x7C5E3D: 'cmp dword ptr [0x11b6820], 0',
            0x7C5E44: 'je 0x7c6063',
            0x7C5E9D: 'cmp dword ptr [ebp - 0x124], 0x14',
            0x7C5EB0: 'add eax, 1',
            0x7C5EB4: 'mov ecx, 0xa',
            0x7C5EB9: 'idiv ecx',
            0x7C5EBB: 'add eax, 1',
            0x7C5ED9: 'call 0xc407f0',
            0x7C5EE4: 'add eax, 1',
            0x7C5EE8: 'mov ecx, 0xa',
            0x7C5EED: 'idiv ecx',
            0x7C5EEF: 'add edx, 1',
            0x7C5F0D: 'call 0xc407f0',
            0x7C5F37: 'mov ecx, 5',
            0x7C5F3E: 'imul eax, eax, 0x5a',
            0x7C5F58: 'mov ecx, 5',
            0x7C5F5F: 'imul edx, edx, 0x47',
            0x7C5FB1: 'imul eax, eax, 0x5a',
            0x7C5FD2: 'imul edx, edx, 0x47',
            0x7C82DB: 'cmp dword ptr [ebp + 0x10], 3',
            0x7C82EA: 'mov eax, dword ptr [edx + ecx*4 + 0x238]',
            0x7C831A: 'imul ecx, ecx, 0x68',
            0x7C8323: 'lea ecx, [eax + ecx + 0x120]',
            0x7C8332: 'cmp dword ptr [ebp + 0x10], 4',
            0x7C8341: 'mov eax, dword ptr [edx + ecx*4 + 0x298]',
            0x7C8371: 'imul ecx, ecx, 0x14',
            0x7C837A: 'lea ecx, [eax + ecx + 0x1f0]',
            0x7C8433: 'cmp dword ptr [0x11b6a94], 0',
            0x7C843F: 'cmp dword ptr [eax + 0x128], 0',
            0x7C8459: 'mov eax, dword ptr [edx + ecx*4 + 0x37c]',
            0x7C848A: 'mov edx, dword ptr [ecx + eax*4 + 0x4bc]',
        },
    )
    rows = []
    for status, idx, pc, base, fpc, fbase in (
        (1, 10, 0x7C5153, 568, 0x7C55D8, 892),
        (0, 11, 0x7C538E, 664, 0x7C58B3, 1212),
    ):
        pattern = literal(c, sf.at(c, pc, 'push'))
        fame = literal(c, sf.at(c, fpc, 'push'))
        targets = root[idx].findall('target/child')
        for slot, t in enumerate(targets):
            hit = t.findtext('normal/rect')
            (icon,) = [w for w in root if w.findtext('id') == pattern % slot]
            (extra,) = [w for w in root if w.findtext('id') == fame % slot]
            rect = icon.findtext('target/rect')
            frect = extra.findtext('target/rect')
            require(icon.tag == extra.tag == 'sprite' and hit and rect and frect, f'bag {status} {slot}')
            d = digits(slot) if status else (None,) * 4
            tens, ones = page_digits(slot, 1) if status else (None, None)
            record(
                'bag-slots',
                status,
                slot,
                root[idx].findtext('id'),
                idx,
                hit,
                pattern % slot,
                f'{pc:X}',
                base + slot * 4,
                rect,
                fame % slot,
                f'{fpc:X}',
                fbase + slot * 4,
                frect,
                *d,
                tens,
                ones,
                units[ones].text if ones is not None and ones < len(units) else '',
            )
            if slot in (0, 9, len(targets) - 1):
                rows.append(
                    row(
                        idx,
                        slot,
                        hit,
                        pattern % slot,
                        rect,
                        frect,
                        f'{d[0]} / {d[1]}' if status else '—',
                        f'{tens} / {ones}' if status else '—',
                    )
                )
    return rows


def nodes(c):
    instructions(
        c,
        {
            0x7C68FF: 'cmp ecx, 2',
            0x7C690B: 'imul edx, edx, 0x2710',
            0x7C6918: 'lea ecx, [edx + eax + 0x3e8]',
            0x7C6925: 'lea edx, [ebp - 0x1b4]',
            0x7C6939: 'add ecx, 0xcc',
            0x7C693F: 'call 0x7cb180',
            0x7C6946: 'call 0x7c6c80',
            0x7C6954: 'cmp ecx, 3',
            0x7C6960: 'imul edx, edx, 0x2710',
            0x7C696D: 'lea ecx, [edx + eax + 0x3e8]',
            0x7C697A: 'lea edx, [ebp - 0x1b4]',
            0x7C698E: 'add ecx, 0xdc',
            0x7C6994: 'call 0x7cb180',
            0x7C699B: 'call 0x7c6c80',
            0x7CB33C: 'add eax, 0x10',
            0x7C6C91: 'mov byte ptr [eax], dl',
            0x7C6C9C: 'mov byte ptr [eax + 1], dl',
            0x7C6CA8: 'mov byte ptr [eax + 2], dl',
            0x7C6CB4: 'mov byte ptr [eax + 3], dl',
            0x7C6CBD: 'mov dx, word ptr [ecx + 4]',
            0x7C6CC1: 'mov word ptr [eax + 4], dx',
            0x7C6D14: 'mov edx, dword ptr [ecx + 0x128]',
            0x7C6D1A: 'mov dword ptr [eax + 0x128], edx',
            0x7C6D26: 'mov edx, dword ptr [ecx + 0x12c]',
            0x7C6D2C: 'mov dword ptr [eax + 0x12c], edx',
            0x7C69E2: 'cmp dword ptr [0x11b6820], 0',
            0x7C69E9: 'je 0x7c6aa8',
            0x7C69EF: 'cmp dword ptr [0x11b69b8], 1',
            0x7C69F6: 'jne 0x7c6a39',
            0x7C6A21: 'mov ecx, 0x14',
            0x7C6A26: 'idiv ecx',
            0x7C6A28: 'add eax, 1',
            0x7C6A31: 'mov dword ptr [edx + 0x100], eax',
            0x7C6A56: 'mov ecx, 0x14',
            0x7C6A5B: 'idiv ecx',
            0x7C6A5D: 'add eax, 1',
            0x7C6A66: 'mov dword ptr [edx + 0x100], eax',
            0x7C6AAE: 'movzx ecx, byte ptr [eax + 0xc8]',
            0x7C6AB7: 'je 0x7c6b12',
            0x7C6AE6: 'call 0x7c6d40',
            0x7C6B0B: 'call 0x7c7b70',
            0x7C6B18: 'mov byte ptr [eax + 0xbc], 1',
            0x7C5D40: 'mov dword ptr [ecx + 0x104], 0',
            0x7C5D50: 'mov dword ptr [edx + 0x108], 0',
            0x7C5D60: 'mov dword ptr [eax + 0x10c], 0',
            0x7C5D70: 'mov dword ptr [ecx + 0x110], 0',
            0x7C5D80: 'mov dword ptr [edx + 0x114], 0',
            0x7C5DA0: 'mov dword ptr [ecx + 0x118], 0',
            0x7C5DB0: 'mov dword ptr [edx + 0x11c], 0',
            0x7C5DC0: 'mov dword ptr [eax + 0xfc], 1',
            0x7C5E30: 'push 1',
            0x7C5E38: 'call 0x7c63c0',
            0x7C63CD: 'mov byte ptr [eax + 0xc8], cl',
            0x7C61E3: 'movzx eax, byte ptr [edx + 0xbc]',
            0x7C6240: 'call 0x7c7b70',
            0x7C624B: 'mov byte ptr [edx + 0xbc], 0',
            0x7C62F4: 'call 0x7cb400',
            0x7C637F: 'call 0x7cb400',
            0x7C6395: 'push 0',
            0x7C639D: 'call 0x7c63c0',
        },
    )


def redraw(c):
    instructions(
        c,
        {
            0x7C6063: 'cmp dword ptr [0x11b6a94], 0',
            0x7C60AF: 'mov edx, dword ptr [ecx + 0x1158]',
            0x7C60E6: 'mov edx, dword ptr [ecx + 0x115c]',
            0x7C611D: 'add ecx, dword ptr [ebp - 0x134]',
            0x7C6129: 'mov dword ptr [edx + 0x1160], ecx',
            0x7C61A0: 'idiv ecx',
            0x7C61CF: 'idiv ecx',
            0x7C7B8D: 'cmp dword ptr [0x11b69b8], 1',
            0x7C7BDD: 'imul ecx, ecx, 5',
            0x7C7BEA: 'mov dword ptr [ebp - 0x14], 0',
            0x7C7BF1: 'mov dword ptr [ebp - 0x18], 0',
            0x7C7C01: 'mov dword ptr [edx + 0x104], eax',
            0x7C7C20: 'mov edx, dword ptr [ecx + 0xd4]',
            0x7C7C2F: 'jmp 0x7c8191',
            0x7C7C3A: 'mov ecx, dword ptr [eax + 0xd0]',
            0x7C7C80: 'mov edx, dword ptr [ecx + 0xe4]',
            0x7C7C8F: 'jmp 0x7c8191',
            0x7C7C9A: 'mov ecx, dword ptr [eax + 0xe0]',
            0x7C7D28: 'cmp dword ptr [ebp - 0x14], 5',
            0x7C7D2C: 'jne 0x7c7d33',
            0x7C7D36: 'movzx eax, byte ptr [edx + 0x11]',
            0x7C7D3A: 'cmp eax, 1',
            0x7C7D3D: 'jne 0x7c7dae',
            0x7C7D45: 'mov edx, dword ptr [ecx + 0xfc]',
            0x7C7D4E: 'imul edx, edx, 0x14',
            0x7C7D54: 'jg 0x7c7d96',
            0x7C7D62: 'imul ecx, ecx, 0x14',
            0x7C7D68: 'jge 0x7c7d96',
            0x7C7D6A: 'push 3',
            0x7C7D87: 'add edx, 0x10',
            0x7C7D91: 'call 0x7c81a0',
            0x7C7DA5: 'add edx, dword ptr [ecx + 0x138]',
            0x7C7DB3: 'cmp dword ptr [0x11b6a94], 0',
            0x7C7DF9: 'mov eax, dword ptr [edx + 0xe0]',
            0x7C7E70: 'mov eax, dword ptr [edx + 0xd0]',
            0x7C7F01: 'movzx edx, byte ptr [ecx + 0x11]',
            0x7C7F05: 'cmp edx, 1',
            0x7C7F10: 'add ecx, dword ptr [eax + 0x138]',
            0x7C7FC2: 'movzx eax, byte ptr [edx + 0x11]',
            0x7C7FC8: 'jne 0x7c8010',
            0x7C7FCA: 'cmp dword ptr [ebp - 0x14], 5',
            0x7C7FEF: 'push 4',
            0x7C8002: 'call 0x7c81a0',
            0x7C8015: 'cmp dword ptr [0x11b6a94], 0',
            0x7C801C: 'je 0x7c817c',
            0x7C804D: 'mov ecx, dword ptr [eax + 0x1160]',
            0x7C807E: 'sub eax, dword ptr [ebp - 0x18]',
            0x7C8087: 'mov dword ptr [ecx + 0x1158], eax',
            0x7C80BB: 'mov dword ptr [eax + 0x115c], ecx',
            0x7C812D: 'mov ecx, dword ptr [eax + 0x1158]',
            0x7C8149: 'mov ecx, 0xa',
            0x7C814E: 'idiv ecx',
            0x7C8150: 'push eax',
            0x7C8154: 'call 0xc407f0',
            0x7C816C: 'mov ecx, 0xa',
            0x7C8171: 'idiv ecx',
            0x7C8173: 'push edx',
            0x7C8177: 'call 0xc407f0',
        },
    )


def buttons(c, sc, record):
    instructions(
        c,
        {
            0x7C8F40: 'imul edx, edx, 0x68',
            0x7C8F49: 'lea ecx, [eax + edx + 0x120]',
            0x7C8FA7: 'call 0x7c86a0',
            0x7C9018: 'call 0x7c86a0',
            0x7C9064: 'call 0x7c7b70',
            0x7C8702: 'call 0x7c6c80',
            0x7C8707: 'mov byte ptr [ebp - 0xd], 1',
            0x7C8711: 'je 0x7c89b7',
            0x7C88BE: 'mov byte ptr [ebp - 0xd], 0',
            0x7C88D6: 'call 0x7cbfc0',
            0x7C890A: 'movzx edx, byte ptr [ebp - 0x14a]',
            0x7C8917: 'movsx ecx, word ptr [eax + 0x14]',
            0x7C891B: 'cmp edx, ecx',
            0x7C891D: 'jne 0x7c89ad',
            0x7C8929: 'movzx eax, byte ptr [edx + 0x11]',
            0x7C892D: 'cmp eax, 1',
            0x7C8930: 'jne 0x7c89ab',
            0x7C8938: 'mov byte ptr [ecx + 0x11], 0',
            0x7C8957: 'sub ecx, 1',
            0x7C8983: 'sub edx, 1',
            0x7C89A2: 'call 0x7c6c80',
            0x7C89A7: 'mov byte ptr [ebp - 0xd], 1',
            0x7C89AB: 'jmp 0x7c89b2',
            0x7C89AD: 'jmp 0x7c88c4',
            0x7C89B2: 'jmp 0x7c870b',
            0x7C89BE: 'mov byte ptr [edx + 1], 0',
            0x7C90AF: 'imul eax, eax, 0x14',
            0x7C90B8: 'lea edx, [ecx + eax + 0x1f0]',
            0x7C910F: 'mov edx, dword ptr [ecx + 0x10c]',
            0x7C911B: 'add edx, dword ptr [eax + 0x110]',
            0x7C9127: 'add edx, dword ptr [ecx + 0x114]',
            0x7C912D: 'cmp dword ptr [ebp - 0x1c], edx',
            0x7C9130: 'jl 0x7c9272',
            0x7C91E0: 'cmp dword ptr [edx + 0x10c], 0x14',
            0x7C91E7: 'jl 0x7c9228',
            0x7C9293: 'add ecx, 0xcc',
            0x7C92BF: 'call 0x7c8a20',
            0x7C92E5: 'mov dword ptr [edx + 0x118], ecx',
            0x7C9338: 'add ecx, 0xdc',
            0x7C9364: 'call 0x7c8a20',
            0x7C938A: 'mov dword ptr [ecx + 0x11c], eax',
            0x7C9410: 'call 0x7c7b70',
            0x7C8A4E: 'mov byte ptr [ebp - 0xd], 0',
            0x7C8A52: 'cmp dword ptr [0x11b6a94], 0',
            0x7C8A84: 'mov edx, dword ptr [ecx + 0x1158]',
            0x7C8A90: 'cmp dword ptr [eax + 0x128], 0',
            0x7C8A97: 'je 0x7c8be7',
            0x7C8AA3: 'sub edx, dword ptr [ecx + 0x128]',
            0x7C8AA9: 'jns 0x7c8be7',
            0x7C8BEA: 'movsx ecx, word ptr [eax + 4]',
            0x7C8BEE: 'cmp ecx, -1',
            0x7C8BF1: 'jne 0x7c8c0f',
            0x7C8C02: 'mov byte ptr [ecx + 1], 1',
            0x7C8C37: 'add ecx, 0x5208',
            0x7C8C4E: 'add ecx, 0xcc',
            0x7C8C54: 'call 0x7cb540',
            0x7C8C76: 'add ecx, 0x5208',
            0x7C8C8D: 'add ecx, 0xcc',
            0x7C8C93: 'call 0x7cb540',
            0x7C8CA3: 'mov eax, dword ptr [edx + 0xd0]',
            0x7C8CD2: 'je 0x7c8cf7',
            0x7C8CD7: 'movzx ecx, byte ptr [eax + 0x11]',
            0x7C8CDB: 'cmp ecx, 1',
            0x7C8CFA: 'jmp 0x7c8ed7',
            0x7C8D05: 'je 0x7c8d23',
            0x7C8D16: 'mov byte ptr [ecx + 1], 1',
            0x7CA00E: 'call 0x7c7b70',
        },
    )
    texts = sf.labels(
        c,
        sc,
        record,
        [
            ('70 加入／點數', 0x7C8B50, 546090),
            ('70 加入／前置', 0x7C8DBF, 546168),
            ('70 滿且 a≥20', 0x7C91F7, 546337),
            ('70 滿且 a<20', 0x7C9236, 546327),
        ],
    )
    require(
        [r[2] for r in texts] == [f'T_MSG_ITEM_{n}' for n in ('111', '012', '072', '055')],
        'popup and result keys',
    )


def page_counts(a, b, c, include):
    """11B6820 nonzero: page count, last-page requests of 1 for #10 and #194, separately."""
    require(0 <= min(a, b, c) and max(a, b, c) < 256 and include in (0, 1), 'capacity example')
    n = a + b + (c if include else 0)
    pages = 1 + (n - 1) // 20 if n else 1  # signed IDIV of -1 by 20 yields zero
    on = n % 20 if n > 20 else n
    rest = (a + b + c) % 20
    return pages, on, 20 - rest if a + b and rest else 0


def recount(total, groups):
    """Already selected a non-empty tab, followed the enabled branch and visited both maps."""
    require(len(groups) == 2, 'two skill indexes')
    used = sum(cost for group in groups for status, cost in group if status == 1)
    return total - used, used


def consider(capacity, active, points, cost, need, known, gate):
    """One currently unequipped, located item. Small nonnegative values; known maps Kind-2 keys to status."""
    a, b, c = capacity
    require(min(a, b, c, active, points, cost) >= 0, 'small nonnegative example')
    if active >= a + b + c:
        return '072' if a >= 20 else '055'
    if gate and cost and points - cost < 0:
        return '111'
    if need != -1:
        if need + 21000 not in known:
            return 'missing'
        if known[need + 21000] != 1:
            return '012'
    return 'select'


def examples(record):
    rows = []
    # The two active costs are illustrative; they do not come from SkillShop.txt.
    first = ((1, 4), (0, 9))
    second = ((1, 3),)
    total = 6 + 7
    before, used = recount(total, (first, second))
    require((before, used) == (6, 7), 'bag point projection')
    for cap, include, cost, need, gate in product(
        ((1, 0, 0), (1, 0, 1), (20, 0, 1)), (0, 1), (0, 6, 7), (-1, 24, 25, 26), (0, 1)
    ):
        active = 1
        n, on, cover = page_counts(*cap, include)
        decision = consider(cap, active, before, cost, need, {21024: 1, 21025: 0}, gate)
        after = now = None
        if decision == 'select' and gate:
            after, now = recount(total, (first, (*second, (1, cost))))
        record('bag-tests', *cap, include, n, active, cost, before, need, gate, decision, after, now, on, cover)
        if gate and (
            (cap[0] == 1 and not include and cost == 6 and need == -1)
            or (cap[0] == 20 and ((not include and cost == 7 and need == -1) or (include and cost == 6)))
        ):
            rows.append(
                row(
                    '+'.join(map(str, cap)),
                    include,
                    n,
                    f'{on} / {cover}',
                    cost,
                    need,
                    decision,
                    '—' if after is None else f'{after} / {now}',
                )
            )
    return rows


def report(c, sc, routes, shop, decoded, pivot, record, check):
    slots = controls(c, sc, record)
    nodes(c)
    redraw(c)
    buttons(c, sc, record)
    lists = skill_lists.summary(c, sc, routes, record)
    tests = examples(record)
    flags = bag_flags.summary(c, sc, shop, decoded, record)
    publish(
        'skill-bag.md',
        [
            '# 技能店、技能背包與場上旗標的分界',
            '',
            '[判讀](../economy.md) · [大廳與 6084](balances.md) · [技能展開／回寫](skill-flags.md) · [技能圖示](catalog.md#skillshop-與-trainingshop) · [技能預覽](previews.md)',
            '',
            *lists,
            '## 6146 經 70:0 讀入技能背包',
            '',
            '[收表](primary-receive.md)的 Room、兩個賽程層、VSLobby 四支轉交同一個工廠 70.PopupSkillBag 命令 0。例 `80DB1C → 83BC90` L596306–596308。`shop-reads.tsv` 合列一次 `PopupSkillBag:0`，callVA 是 v40 內 `7C6423 → 7C6430`，**不是**四個主線分派點。VSLogic 的 UI62 不另算一份。',
            '',
            'L545005–545115：三個 byte a、b、c → 畫面 +268、+272、+276。接著外圈固定兩次，各讀一個 Kind byte；每次內圈又固定兩次，各讀狀態及列數兩個 byte。不是由 a、b、c 決定迴圈。每列 No、另一 byte、一個 WORD、兩個 DWORD（最後是 m），再 m 對 DWORD。合計 `13 + Σ(12+8m)` B。兩層次數固定不代表已知 Kind 或狀態的到達順序。',
            '',
            '狀態為 1，依 Kind 2／3 把該組列數**寫入** +280／+284。`7C693F / 7C6994` 分別用畫面 +204／+220 的索引，鍵為 `Kind×10000+1000+No`。`7CB33C` 回傳節點 N+16，`7C6C80` 由 EBP−1B4h 起的暫存複製各欄。',
            *table('實體 index', '節點 N+', '寬', '用途'),
            row('3 / 4 / 6 / 7', '16 / 17 / 18 / 19', '各 1', 'Kind、狀態、No、未定'),
            row(8, 20, 2, '加入時視為有號，−1 有特別分支'),
            row(9, 312, 4, '與剩餘技能點比較，並計入已用'),
            row(10, 316, 4, 'm；加成文字經 7C688A → 5F69D0'),
            '',
            '### 兩排選擇區，不是共用一個筆數',
            '',
            'v41 `7C4F70` 載 `ui_pop_skillbag/ui_popup_skillbag.bml`，#9 有兩個子選項。`7C7B70` 依 +264 選 Kind 2／3 的索引。狀態 1 依畫面 +252 的頁碼（從 1 起）以 20 筆切片，交 `7C81A0(…,3)`；狀態 0 略過 `5×畫面[260]` 個同狀態節點，再取至多 5 個交 `7C81A0(…,4)`。兩列鍵分別寫在畫面 +288 與 +496 起的兩區，切換頁籤時跨 104／20 B。',
            *table(
                '子序', 'slot', '按鈕 normal', '圖示', '目的', 'Fame 目的', 'v41 十 / 個', '重設第 1 頁 十 / 個'
            ),
            *slots,
            '',
            '見 `bag-slots.tsv`。#10 `button_applyskill_radio` 是上方 20 格；#11 `button_haveskill_radio` 是下方 5 格。`11B6A94` 非零且節點 +312 非零時另見 Fame 圖層。`11B6820` 非零時，#192、193 各有 20 個同座標的 target；L544854–544873 另算 `71×(i%5),90×(i/5)`，v41 算 i+1 的十位和個位，各加一交 `C407F0` 後要求隱藏。',
            '',
            '**第 10 格的兩種來源索引。** `7C6D40` L545277–545288 會再設一遍並要求顯示。令 `z = i+20×(頁碼−1)`，十位是 `(z+1)/10+1` 取整，個位卻是 `z%10+2`（`7C6EFC / 7C6EFE`）。頁 1 的 i=9、19 初始化個位都用 1，重設時都請求 **11**；#193 只有 0…10。若執行時長度仍是 11，`C4081E` 會走返回 0 的分支，不據此斷言最後看到哪個數字。',
            '',
            '### 換頁、按鈕與遮片',
            '',
            '- v10 L546552–546609，#7、8 的 `skill_prev / next` 改下方頁碼 +260（從 0 算），前後界內才交 `7C8500`。#190、191 的 `item_prev / next` 反而看上方的 +252、+256。成功換頁時先 `7C7B70` 再 `7C6D40`；v13 換 #9 頁籤時，上方回第 1 頁，切到 0 或 1 的兩支先 `7C6D40` 再 `7C7B70`。',
            '- 限 `11B6820` 非零。令 `h=a+b`，只在 `11B69B8=1` 時加 c。`7C6A26 / 7C6A5B` 用 `1+(h−1)/20`（有號除法，向零取整）存頁數。`7C7B70` 走到末端才到 `7C7910`，逐格給 #10 的 `C48470 / C48570` 傳 1 或 0。**只算這次呼叫**，末頁傳 1 的格數為 h；若 h>20 則取 h%20，不把 0 改成 20。',
            '- `7C6D40` L545370–545417 的 #194 `vartexgroup_inactive_slot` 卻先對 20 格請求來源 0，末頁且 a+b>0 時再查 `r=(a+b+c)%20`。r 非零才對索引 ≥r 請求 1（355 310 67 86）。**一邊可以不計 c，一邊仍計 c。** `bag-tests.tsv` 末兩欄 lastOn / lastCover 分記上述兩次對各自控制項請求 1 的格數。是兩段呼叫的參數，不是互補集合，也不是最後能點的格數。',
            '',
            '### 點選、前置技能與重算',
            '',
            '- v6 `7C8EF0`：點 **#11**，L546275–546310 先比目前頁籤的計數是否小於 **a+b+c**。滿時 `7C91E0` 只看 a 是否小於 20；小於用 `055`，否則 `072`，就是上方聲稱 **15** 的文案。這裡沒有以 15 當比較常數。',
            '- `7C92BF / 7C9364 → 7C8A20`：`11B6A94` 非零，費用 N+312 非零，`info+4440` 減費用後符號位為 1，走 `111`。其餘查 N+20；−1 不另查，否則兩頁籤都取 **21000 + 這個有號 WORD**，在 Kind 2 索引找。未找到直接退出；找到但 N+17 非 1 才能走 `012`。成功可把原列 +17 改成 1，並更新計數再重畫。',
            '- 點 **#10**：`7C8FA7 / 7C9018 → 7C86A0` 走取消。L546001–546026 在**當前索引**找其 +20 等於暫存 No 的節點；`7C891D` 不符才往下一筆。首筆符合時，若已裝便清其 +17、減計數、複製這筆換新 No 再查；若未裝，`7C8930 → 7C89AB` 不再往後找。最後清原列狀態。不是跨 Kind 清掉全部相依技能。',
            '- `11B6A94` 非零時，v41 在 `7C6129` 把 info+4440、+4444 兩值的和存到 info+4448。`7C7B70` 若當前索引空，`7C7C2F / 7C7C8F` 提早返回。否則把兩邊 **+17 為 1** 的 +312 累加成 S，並非只算可見的那一頁。`7C8087 / 7C80BB` 分別把「原和減 S」寫回 info+4440、S 寫回 +4444。兩個圖元都找得到才把餘額除以 10 的商、餘數直接交 #197、198。沒有由 `6084` 讀第三個總額。',
            '',
            '`bag-tests.tsv`：a、b、c 和費用都是代入。例 info+4440、+4444 起始 6、7，兩個頁籤各有一筆已裝，費用分別為 4 和 3，在第二個頁籤再選一筆；21024 已裝、21025 未裝、21026 不在索引。下表開點數檢查。`11B6820` 非零時才算頁數；includeC 指 `11B69B8=1`，影響 h，不改 `7C9127` 加 c 的測試。「剩 / 用」為成功後重算的示例，破折號表示不做此投影。',
            *table('a+b+c', 'includeC', '頁數', '末頁 #10 / #194', '費用', '前置', '分支', '剩 / 用'),
            *tests,
            '',
            '**先後次序仍待驗證。** `7C6430` 末尾看 +200，非零就重畫，否則置 +188。v41 會經 `7C63C0` 置 +200，看到 +188 也會重畫再清。可是 L544836–544849 已先把 a、b、c、兩個計數及快照清零。v42 `7C6270` 另有清兩個索引、將 +200 設零的路徑。不能假設先收再開和先開再收狀態相同。',
            '',
            *flags,
            *pivot,
        ],
        check,
    )
