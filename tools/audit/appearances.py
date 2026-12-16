"""Join the offline rosters to real branches and count conditional texture reads, not rendered outfits."""

from collections import Counter, defaultdict
from typing import NamedTuple

import channels
import costumes
import growth
import layers
import npc
import wardrobe
from channels import csv
from client import instructions, publish, require, row, table

TABLES = {
    'appearance-cases': 'key base source castIndex name charType face codes groupIfScan variant rows iconHits paths normal fskin uskin lskin readsIfAll callsIfAll',
    'appearance-parts': 'key base row code stem supplied lookup shopRow source hasIcon index fileValue channel rank objects meshSlots textureSlots paths',
    'appearance-planes': 'key base role users meshes front order ranks slots images sizes readsIfAll callsIfAll',
}


def verify_sources(c):
    wardrobe.pushes(
        c,
        {
            0x92E495: './root/characterlist',
            0x92E917: './name',
            0x92EAB7: './name',
            0x92F098: './chartype',
            0x92F182: './facetype',
            0x9308B6: './itemlist',
            0x930935: './itemcode',
            0x930BDC: './itemlist',
            0x930C3E: './itemcode',
            0x6FECAC: './root/chartype',
            0x6FED6F: './root/face',
            0x6FEF14: './root/item/code',
            0x953FEA: './chartype',
            0x954109: './face',
            0x954363: './item/code',
        },
        wide=True,
    )
    wardrobe.pushes(
        c,
        {
            0x931182: 'CInterfaceLayer_Episode::StartStage',
            0x6FEAB1: 'tutorial_npc_setting.bml',
            0x953852: 'match_npc_setting.bml',
            0x953CD3: '/root/matchchar[@id="%d"]',
        },
    )
    instructions(
        c,
        {
            0x92EC53: 'call 0xfe0dc6',
            0x92ECE4: 'lea ecx, [ebp - 0x30]',
            0x92EDAC: 'lea eax, [ebp - 0x4cc]',
            0x92EDB9: 'call 0x47f630',
            0x92EF94: 'mov dword ptr [ebp - 0x43c], 0',
            0x92F0B8: 'cmp dword ptr [ebp - 0x30], 0',
            0x92F0E2: 'call 0x47f540',
            0x92F147: 'call 0x5a5a70',
            0x92F14C: 'mov dword ptr [ebp - 0x454], eax',
            0x92F1A2: 'cmp dword ptr [ebp - 0x30], 0',
            0x92F1CC: 'call 0x47f540',
            0x92F231: 'call 0x5a5a70',
            0x92F236: 'mov dword ptr [ebp - 0x450], eax',
            0x9308A2: 'lea ecx, [ebp - 0x448]',
            0x9308A8: 'call 0x45c1d0',
            0x9308E9: 'mov ecx, dword ptr [ebp - 0x4cc]',
            0x930906: 'call 0x47f540',
            0x930917: 'cmp dword ptr [ebp - 0x4d8], 0',
            0x930926: 'je 0x930bd3',
            0x930985: 'call 0x47f450',
            0x930C0C: 'mov edx, dword ptr [ebp - 0x30]',
            0x930C26: 'call 0x47f540',
            0x930C8E: 'call 0x47f450',
            0x93118C: 'lea edx, [ebp - 0x46c]',
            0x9311B6: 'call 0x5a7fd0',
            0x6FED4A: 'lea ecx, [ebp - 0x4d8]',
            0x6FED50: 'call 0x552170',
            0x6FEE16: 'lea ecx, [ebp - 0x44]',
            0x6FEE19: 'call 0x552170',
            0x6FEF5E: 'call 0x47f450',
            0x700C63: 'mov ecx, dword ptr [ebp - 0x4d8]',
            0x700C87: 'call 0xfe0e80',
            0x700C8F: 'mov dword ptr [ebp - 0x47c], eax',
            0x700C9B: 'mov ecx, dword ptr [ebp - 0x44]',
            0x700CBC: 'call 0xfe0e80',
            0x700CC4: 'mov dword ptr [ebp - 0x478], eax',
            0x700D05: 'call 0x45c1d0',
            0x700D65: 'mov dword ptr [ebp - 0x538], 0',
            0x700D6F: 'lea ecx, [ebp - 0x5ec]',
            0x700D75: 'call 0x4562d0',
            0x700D89: 'mov dword ptr [ebp - 0x53c], eax',
            0x700DE5: 'call 0x557630',
            0x700DEA: 'mov ecx, dword ptr [ebp - 0x5dc]',
            0x700DF0: 'mov dword ptr [ebp - 0x538], ecx',
            0x700E03: 'call 0x7261c0',
            0x700E10: 'lea ecx, [ebp - 0x53c]',
            0x700E1E: 'lea ecx, [ebp - 0x470]',
            0x700E24: 'call 0x45c800',
            0x701288: 'lea eax, [ebp - 0x494]',
            0x7012B0: 'call 0x5a7fd0',
            0x9540F5: 'lea ecx, [ebp - 0x608]',
            0x9540FB: 'call 0x47df50',
            0x954214: 'lea ecx, [ebp - 0xd4]',
            0x95421A: 'call 0x47df50',
            0x9543B3: 'call 0x47f450',
            0x95982A: 'mov dword ptr [eax], 0',
            0x959833: 'mov dword ptr [ecx + 4], 0',
            0x7261FC: 'mov ecx, dword ptr [eax]',
            0x726218: 'call 0x45c800',
            0x958DE2: 'lea eax, [ebp - 0x4fc]',
            0x958E0A: 'call 0x5a7fd0',
            0x958E84: 'movzx edx, byte ptr [ebp + 0x10]',
            0x958E8A: 'jne 0x959063',
            0x959063: 'cmp dword ptr [ebp - 0x22c], 0',
            0x95906A: 'je 0x959596',
            0x9590B5: 'push 1',
            0x9590B7: 'lea edx, [ebp - 0x4d8]',
            0x9590BE: 'mov eax, dword ptr [ebp - 0x4e0]',
            0x9590CC: 'mov edx, dword ptr [ebp - 0x4e4]',
            0x9590D9: 'call 0x90cc30',
        },
    )
    # Both Episode loops: clear the second DWORD and, conditionally, replace it with lookup+16.
    for pc, pair, info in [(0x930B4D, 0x564, 0x614), (0x930E3F, 0x628, 0x6DC)]:
        instructions(
            c,
            {
                pc - 0x147: f'mov dword ptr [ebp - {pair - 4:#x}], 0',
                pc - 0x13D: f'lea ecx, [ebp - {info:#x}]',
                pc - 0x137: 'call 0x4562d0',
                pc - 0x93: 'call 0x5a5a70',
                pc - 0x8E: f'mov dword ptr [ebp - {pair:#x}], eax',
                pc: 'call 0x557630',
                pc + 5: f'mov edx, dword ptr [ebp - {info - 16:#x}]',
                pc + 11: f'mov dword ptr [ebp - {pair - 4:#x}], edx',
                pc + 17: 'mov eax, dword ptr [ebp - 0x448]',
                pc + 0x31: 'call 0x45d420',
                pc + 0x42: f'lea ecx, [ebp - {pair:#x}]',
                pc + 0x50: 'lea ecx, [ebp - 0x448]',
                pc + 0x56: 'call 0x45c800',
            },
        )
    for dst, init, pair, temp, info, pc in [
        (0x9567ED, 0x956870, 0x720, 0x95687B, 0x7D4, 0x9568EC),
        (0x956FB3, 0x957036, 0x7F4, 0x957041, 0x8A4, 0x9570B2),
        (0x957765, 0x9577E8, 0x8C4, 0x9577F3, 0x974, 0x957862),
        (0x957F29, 0x957FAC, 0x994, 0x957FB7, 0xA44, 0x958028),
        (0x9586EF, 0x958772, 0xA64, 0x9587A2, 0xB14, 0x9587EE),
    ]:
        t, f = ('eax', 'edx') if dst == 0x957765 else ('ecx', 'eax')
        instructions(
            c,
            {
                dst - 13: 'lea ecx, [ebp - 0x608]',
                dst - 7: 'call 0x9605d0',
                dst: f'mov dword ptr [ebp - 0x4e4], {t}',
                dst + 13: 'lea ecx, [ebp - 0xd4]',
                dst + 19: 'call 0x9605d0',
                dst + 26: f'mov dword ptr [ebp - 0x4e0], {f}',
                dst + 58: 'lea ecx, [ebp - 0x4d8]',
                dst + 64: 'call 0x45c1d0',
                init - 6: f'lea ecx, [ebp - {pair:#x}]',
                init: 'call 0x959820',
                temp - 6: f'lea ecx, [ebp - {info:#x}]',
                temp: 'call 0x4562d0',
                pc: 'call 0x557630',
                pc + 5: f'mov ecx, dword ptr [ebp - {info - 16:#x}]',
                pc + 11: f'mov dword ptr [ebp - {pair - 4:#x}], ecx',
                pc + 17: f'lea edx, [ebp - {pair:#x}]',
                pc + 24: 'lea ecx, [ebp - 0x4d8]',
                pc + 30: 'call 0x7261f0',
            },
        )


def verify_game(c):
    instructions(
        c,
        {
            0x45D42D: 'mov dword ptr [eax], ecx',
            0x45C875: 'mov dword ptr [edx + 4], eax',
            0x45C887: 'mov dword ptr [eax], ecx',
            0x5A80B4: 'call 0x5a8180',
            0x5A8168: 'call 0x5be530',
            0x5A81F6: 'mov dword ptr [ecx + 0x18], eax',
            0x5A8205: 'mov dword ptr [ecx + 0x1c], eax',
            0x5A821A: 'add ecx, 0x24',
            0x5A8226: 'add edx, 0x24',
            0x5A8277: 'call 0x45c1d0',
            0x5A82BE: 'call 0x5c8120',
            0x5BE558: 'call 0x5bfd00',
            0x5BFD21: 'call 0x5c1190',
            0x5C11F8: 'call 0x5c4cc0',
            0x5C4D05: 'call 0x5c74a0',
            0x5C751D: 'mov dword ptr [ecx + 0x18], eax',
            0x5C7529: 'mov dword ptr [ecx + 0x1c], eax',
            0x5C7542: 'add ecx, 0x24',
            0x5C7545: 'call 0x5c7b10',
            0x5C7C02: 'call 0x5c8120',
            0x5C8185: 'add ecx, 8',
            0x5C8190: 'call 0x45c800',
            0x5C819E: 'mov ecx, dword ptr [eax]',
            0xA1296B: 'call 0x5a8b70',
            0xA1297C: 'call 0x5a8bc0',
            0xA12EAF: 'mov eax, dword ptr [edx + 0x18]',
            0xA12EBC: 'call 0x904100',
            0x90410D: 'mov dword ptr [eax + 0x714], ecx',
            0xA12FE0: 'add eax, 0x24',
            0xA12FEA: 'call 0x90d350',
            0xA1304F: 'cmp dword ptr [ebp - 0x62e4], 0',
            0xA13056: 'jle 0xa13085',
            0xA13058: 'cmp dword ptr [ebp - 0x62e4], 7',
            0xA1305F: 'jg 0xa13085',
            0xA1306B: 'mov eax, dword ptr [edx + 0x1c]',
            0xA13088: 'mov eax, dword ptr [edx + 0x1c]',
            0xA130A0: 'push 2',
            0xA130A9: 'push 0',
            0xA130B4: 'call 0x9041e0',
            0xA130C6: 'mov edx, dword ptr [ecx + 0x24]',
            0xA13161: 'mov ecx, dword ptr [eax + 8]',
            0xA13179: 'lea ecx, [ebp - 0x83bc]',
            0xA1317F: 'call 0x4562d0',
            0xA13191: 'je 0xa131f0',
            0xA131EB: 'call 0x557630',
            0xA131FC: 'mov eax, dword ptr [ebp - 0x83ac]',
            0xA13210: 'mov eax, dword ptr [edx + 8]',
            0xA1321D: 'call 0x9041e0',
        },
    )
    wardrobe.pushes(
        c,
        {
            0xA1306F: r'customize\item\d%d%d.xml',
            0xA1308C: r'customize\item\c%d.xml',
            0xA13165: r'customize\item\i%4d.xml',
        },
    )


class Profile(NamedTuple):
    key: str
    source: str
    index: int | None
    name: str
    who: int
    face: int
    codes: tuple[int, ...]


def episode_codes(node, cast):
    items = node.find('itemlist')
    if items is None:
        items = cast.find('itemlist')
    require(items is not None, 'Episode needs a list in the fallback example')
    return tuple(int(x.text) for x in items.findall('itemcode'))


def roster(config):
    cast = config[growth.CAST].find('characterlist')
    stages = config[growth.STAGES].find('stages')
    for ep, st, _, i, _, j, name, _, _ in growth.roster(cast, stages):
        entry = stages[ep][st].findall('character')[i - 1]
        require(sorted(ch.tag for ch in entry) == ['level', 'name'], 'Episode appearance overrides')
        x = cast[j]
        yield Profile(
            f'E/{ep}/{st}/{i}',
            growth.CAST,
            j,
            name,
            int(x.findtext('chartype')),
            int(x.findtext('facetype')),
            episode_codes(entry, x),
        )
    for src, match, pos, x in npc.profiles(config):
        key = f'T/{pos}' if match is None else f'M/{match}/{pos}'
        yield Profile(
            key,
            src,
            None,
            '',
            int(x.findtext('chartype')),
            int(x.findtext('face')),
            tuple(int(v.text) for v in x.findall('item/code')),
        )


def choices(sc, shop, person, stem):
    # A controlled experiment: use the file even for items with no icon, never synthesize an item lookup value.
    refs = costumes.requests(stem, ((code, 0) for code in person.codes))
    for ref in refs:
        loc = wardrobe.locate(shop, ref)
        yield ref, loc, wardrobe.select(sc, loc.source, person.who, ref.override)


def project(sc, shop, raw, person, scan, stem, record, counts, shapes, gaps, examples, images):
    key = person.key
    parts = list(choices(sc, shop, person, stem))
    selected = tuple(b for _, _, b in parts)
    require(
        len(parts) == len(person.codes) + 1 and all(x.state == '單支' for x in selected),
        f'{key}: branch ambiguity',
    )
    require(scan.group == 0 and not any(code == 0 for code in person.codes), f'{key}: group or zero code')
    show = key in (
        'E/0/0/1',
        'E/0/3/3',
        'E/3/1/3',
        'E/3/1/4',
        'E/6/0/2',
        'E/7/0/2',
        'E/8/1/1',
        'T/2',
        'M/6/5',
        'M/8/5',
    )
    total = Counter()
    for i, (ref, loc, p) in enumerate(parts):
        hits = list(wardrobe.paths(sc, raw, p))
        require(all(h.state == '命中' for h in hits), f'{key}: non-literal path')
        mesh, tex = ([j for j, o in enumerate(p.objects) if getattr(o, attr)] for attr in ('mesh', 'texture'))
        icon = int(loc.icon in sc.images) if i else None
        if i:
            total['icons'] += icon
            if not icon:
                gaps[ref.code, loc.line, loc.hint] += 1
            if p.channel == 0:
                require(ref.code == 2213931 and len(mesh) == 5, f'{key}: zero file channel')
                total['zero'] += 1
        total['hits'] += len(hits)
        record(
            'appearance-parts',
            key,
            stem,
            i,
            *ref,
            loc.hint,
            loc.line,
            p.source,
            icon,
            p.indices[0],
            p.file_value,
            p.channel,
            channels.priority(p.channel),
            len(p.objects),
            csv(mesh),
            csv(tex),
            len(hits),
        )
    for ref in layers.meshes(selected):
        o = ref.object(selected)
        total[o.role] += 1
        require(o.role != 'normal' or o.texture, 'no normal texture')
    for role in layers.SKINS:
        plane = layers.plane(selected, role)
        users = plane.users
        slots = plane.textures
        ranks = [channels.priority(selected[i].channel) for i in plane.order]
        require(len(set(ranks)) == len(ranks), f'{key}: tied ranks')
        models = [
            wardrobe.evidence(sc, raw, selected[r.i].source, 'mesh', r.object(selected).mesh).path
            for r in users
        ]
        paths = [
            wardrobe.evidence(sc, raw, selected[r.i].source, 'texture', r.object(selected).texture)
            for r in slots
        ]
        sizes = [layers.size(h.header) for h in paths]
        require(len(set(sizes)) == 1 and len(users) == total[role], f'{key}/{role}: headers or slot count')
        total['reads'] += plane.reads
        total['mixes'] += plane.mixes
        total['planes'] += bool(users)
        total['unused'] += (not users) * len(slots)
        total['multiple'] += len(users) > 1
        shapes[role, len(users), len(slots)] += 1
        record(
            'appearance-planes',
            key,
            stem,
            role,
            csv(users),
            csv(models),
            csv(plane.front),
            csv(plane.order),
            csv(ranks),
            csv(slots),
            csv(h.path for h in paths),
            csv(sizes),
            plane.reads,
            plane.mixes,
        )
        if (key, role) in {
            ('E/0/0/1', 'uskin'),
            ('E/0/3/3', 'lskin'),
            ('E/3/1/3', 'lskin'),
            ('E/3/1/4', 'fskin'),
            ('E/6/0/2', 'lskin'),
            ('E/7/0/2', 'lskin'),
            ('T/2', 'uskin'),
            ('M/6/5', 'lskin'),
            ('M/8/5', 'lskin'),
        }:
            for n, (r, h) in enumerate(zip(slots, paths, strict=True)):
                images.append(
                    row(
                        key,
                        stem,
                        role,
                        csv(users) or '—',
                        n,
                        r,
                        channels.priority(selected[r.i].channel),
                        h.path,
                    )
                )
    nums = tuple(total[role] for role in ('normal', *layers.SKINS))
    total['cases'] += 1
    total['items'] += len(person.codes)
    counts.update(total)
    record(
        'appearance-cases',
        key,
        stem,
        person.source,
        person.index,
        person.name,
        person.who,
        person.face,
        csv(person.codes),
        scan.group,
        scan.variant,
        len(parts),
        total['icons'],
        total['hits'],
        *nums,
        total['reads'],
        total['mixes'],
    )
    if show:
        examples.append(
            row(
                key,
                person.name or '—',
                f'{person.who}/{stem}',
                csv(person.codes),
                csv(p.channel for p in selected),
                csv(nums),
                total['reads'],
                total['mixes'],
            )
        )


def report(c, sc, shop, raw, record, check):
    verify_sources(c)
    verify_game(c)
    people = list(roster(sc.game_config))
    require(len(people) == len({p.key for p in people}) == 202, 'appearance case keys')
    summary = defaultdict(Counter)
    hist = defaultdict(Counter)
    missing = Counter()
    examples = []
    images = []
    for p in people:
        scan = costumes.classify(p.codes)
        a = costumes.base(p.face, scan.variant, False)
        b = costumes.base(p.face, scan.variant)
        for stem in dict.fromkeys((a, b)):
            group = p.key[0] if stem == a else 'd'
            project(
                sc, shop, raw, p, scan, stem, record, summary[group], hist[group], missing, examples, images
            )
    cols = (
        'cases',
        'items',
        'icons',
        'hits',
        'normal',
        'fskin',
        'uskin',
        'lskin',
        'planes',
        'multiple',
        'unused',
        'reads',
        'mixes',
    )
    keys = ('E', 'T', 'M', 'd')
    require(
        [summary[k]['cases'] for k in keys] == [166, 1, 35, 2] and len(examples) == 12, 'appearance case groups'
    )
    require(
        {(code, line): n for (code, line, _), n in missing.items()}
        == {(2212381 + i, 1203): n for i, n in enumerate((3, 3, 4, 3, 1))},
        'icon gap patterns',
    )
    sig = [len({(p.who, p.face, p.codes) for p in people if p.key.startswith(k)}) for k in keys[:3]]
    labels = {'E': 'Episode', 'T': '教學', 'M': '單人比賽', 'd': '另換 d'}
    out = [
        '# 代入 202 筆單人外觀：圖示缺口不等於模型缺口',
        '',
        '[判讀](../appearance.md) · [關卡與名單](growth.md) · [NPC](npc.md) · [外觀對](wear-lists.md) · [基底與物品](wardrobe.md) · [層序](layers.md)',
        '',
        '## 哪些值是從檔案來的？',
        '',
        '接續 `5A7FD0` 的名單列 R。**型、臉、清單**固定看 R+24、+28、+36。先看三種來源在 EBP 下的位移（十六進位）；同一來源的各差值以 byte 計。',
        *table('來源', '型 / 臉 PUSH', 'R', '型', '臉', '清單', '查物品 `557630`', '交名單'),
        row('Episode', '92F098 / 92F182', '−46C', '−454', '−450', '−448', '930B4D / 930E3F', '9311B6'),
        row('教學', '6FECAC / 6FED6F', '−494', '−47C', '−478', '−470', '700DE5', '7012B0'),
        row(
            '單人比賽',
            '953FEA / 954109',
            '−4FC',
            '−4E4',
            '−4E0',
            '−4D8',
            '9568EC,9570B2,957862,958028,9587EE',
            '958E0A',
        ),
        '',
        '- `92DED0` L708753–708873 按關卡人物的 `name` 找第一筆同名角色。`chartype`、`facetype` 都取角色表（L708952–708992），`9308B6` 的 `./itemlist` 卻先問關卡。`930906` 用單節點 `47F540`，`930926` 看指標，**不是**看 `itemcode` 有幾筆。無該節點才到 `930BDC` 讀角色表，見 L709546–709683。和 [statlist 的查法](growth.md) 不同。這份一般關卡的 166 筆子節點都只有 name 和 level，共引用 54 筆角色。',
        '- 教學 `./root/item/code`、比賽 `./item/code` 用清單 `47F450`。前者 L460188–460225，後者 L727662–727788 取向量、L728611–728634 等五段代入。`9590D9` 另有直接 `90CC30`，受 a4 與角色指標限制（L729611–729625）。35 個 position 節點是**設定列**，不代表每列都被選中。',
        '- 八個查點都是先清第二個 DWORD，有條件地把查表結果 +16 寫進來。Episode 用 `45D420` 取頭結點 H 作位置，教學 `7261C0`、比賽 `7261F0` 也傳 H；`45C800` 插在 H 之前，故依原序接尾。和 [合成時插在 H.next 前](layers.md) 正好不同。',
        '- 已有同名 `5A8180`，新列 `5BE530 → 5BFD00 → 5C1190 → 5C4CC0 → 5C74A0`。核對 +24/+28 的複製；+36 前者先清，後者經 `5C7B10`，皆交 `5C8120`，從來源首項按 next 前進，用節點 +8 交 `45C800`。',
        '- Game `A11CB0` L816803–816994 從名單讀取。`A12EAF → 904100` 以 R+24 寫角色 +1812；`A12FEA → 90D350` 取特例末位，1…7 用 R+28 和末位拼 d，否則 c；此處沒看到 `90CC30` 的開關檢查。每件還可能在 `A131EB` **重新查**，給 `A1321D` 的是暫存 +16，不是直接沿用節點 +12。這是對同一列布局的條件推演，未把每個模式綁到同一入口。',
        '',
        '## 對照試算',
        '',
        f'用檔內有序清單建立全新角色：基底第二值固定 2，物品第二值**一律設為 0**，只看 BML 的 channel。沒有把不可知的查表結果視為已知。先統一用 c；E、T、M 按（型、臉、有序碼列）去重為 {csv(sig)} 組，下表則按每次出場／每列重算。只有 EP4_ENEMY3、EP4_ENEMY4 有 `2211081`，各補試一次 d（Game 這段按末位走的分支），不計入 202。全部的碼若重新計組，組號均為 0，這不代表既有角色欄一定為 0。',
        '',
        '**每個基底與物品都只有一個符合型的分支**；下表「路徑」含基底，數原物件中非空 mesh、texture 的次數，全都按包名與檔名命中。圖示另核對，不作篩選。N/F/U/L 為四型非空 mesh 槽數。',
        *table(
            '組',
            '例',
            '件',
            '有圖示',
            '路徑',
            'N',
            'F',
            'U',
            'L',
            '用到的型',
            '多模型型',
            '無模型的圖',
            '讀圖*',
            '混合*',
        ),
        *(row(labels[k], *(summary[k][x] for x in cols)) for k in keys),
        '',
        '「用到的型」以每例每種 skin 為單位，至少有一個對應 mesh 才算，多模型是其中的子集。星號欄假設每個模型都可用、取圖和轉換均成功；只算 `907FE0` 內的非空圖引用和 `B70710`，不含 normal、背號或硬碟實體讀取。沒有模型的供圖槽並未加進這兩欄。每組候選圖 PNG 寬高一致，供圖**列**之間未見 rank 相同；平手見另造的 [同序值例](layers.md)。',
        '',
        f'**檔內值 0 不是空列。** Episode 另有 {summary["E"]["zero"]} 次 `2213931`，例如 `E/3/3/2` 的 YOSHINO。選到 `item11/i2213931.bml` 的 type 5，有五個非空 mesh。第 1、4 槽是 uskin、lskin，沒有自帶貼圖，各取 `c14` 的圖；不能把 channel 當槽數或成功旗標。',
        *table('型', 'mesh 槽數', '候選圖數', *(labels[k] for k in keys)),
        *(row(*shape, *(hist[k][shape] for k in keys)) for shape in sorted(set().union(*hist.values()))),
        '',
        '## 有 BML、該包卻沒有圖示的 14 次',
        '',
        '以下皆出自 E；原碼或尾 1 都指向同一商店列，仍用各自的 stem 找模型資料。',
        *table('碼', '商店列', '方式', '次數'),
        *(row(*k, v) for k, v in sorted(missing.items())),
        '',
        '## 回查一個實例',
        '',
        '`E/章/關/i` 的章關從 0、i 從 1 起，與 `episode-stats.tsv` 一致；`T/值` 是教學 position；`M/id/序` 是 matchchar id 及 0 起的 position 節點序。`appearance-cases.tsv` 每例一筆。配對時**也要指定 base**。',
        *table('鍵', '角色', '型/基底', '物品碼', 'channel 含基底', 'N,F,U,L', '讀圖*', '混合*'),
        *examples,
        '',
        '物件位置 `列.槽` 均從 0 起，基底是列 0，見 `appearance-parts.tsv`。以下從 `appearance-planes.tsv` 選列拆開；「用」是有 mesh 的位置，非空圖列不必自己也有 mesh。',
        *table('鍵', '基底', '型', '用', '次序', '供圖', 'rank', '文字路徑'),
        *images,
    ]
    publish('appearances.md', out, check)
