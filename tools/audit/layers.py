"""Two five-slot passes, front insertion, stable merges and the order of candidate texture reads."""

from typing import NamedTuple

import channels
import costumes
import outfits
import pigments
import wardrobe
from client import instructions, publish, require, row, table

SKINS = ('fskin', 'uskin', 'lskin')
TABLES = {
    **pigments.TABLES,
    'layer-tests': 'example charType role stems supplied fileValues channels ranks users front order slots paths sizes callsIfAll',
}


class Ref(NamedTuple):
    i: int
    j: int

    def __str__(self):
        return f'{self.i}.{self.j}'

    def object(self, choices):
        return choices[self.i].objects[self.j]


def meshes(choices):
    """Nonempty mesh names, BEFORE BA9C00. A slot lacking a mesh can still contribute to a plane."""
    return tuple(Ref(i, j) for i, r in enumerate(choices) for j, o in enumerate(r.objects) if o.mesh)


class Plane(NamedTuple):
    users: tuple[Ref, ...]
    front: tuple[int, ...]
    order: tuple[int, ...]
    textures: tuple[Ref, ...]

    @property
    def reads(self):
        return len(self.users) * len(self.textures)

    @property
    def mixes(self):
        return len(self.users) * max(0, len(self.textures) - 1)


def merge(left, right, rank):
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        if rank[right[j]] < rank[left[i]]:
            out.append(right[j])
            j += 1
        else:
            out.append(left[i])
            i += 1
    return tuple(out) + left[i:] + right[j:]


def merge_order(front, rank):
    """90F240 for short lists. An occupied bucket is the receiver of 911060, not the source."""
    bins = []
    for value in front:
        carry = (value,)
        i = 0
        while i < len(bins) and bins[i]:
            carry = merge(bins[i], carry, rank)
            bins[i] = ()
            i += 1
        require(i < 25, 'outside short merge examples')
        if i == len(bins):
            bins.append(())
        bins[i] = carry
    result = ()
    for bucket in bins:
        result = merge(bucket, result, rank)
    return result


def plane(choices, role):
    """Only non-normal roles. Collect once per row, then re-read every matching slot in DOM order."""
    require(role in SKINS, '907FE0 role')
    users = tuple(r for r in meshes(choices) if r.object(choices).role == role)
    per_row = {
        i: tuple(Ref(i, j) for j, o in enumerate(r.objects) if o.role == role and o.texture)
        for i, r in enumerate(choices)
    }
    front = tuple(i for i in reversed(per_row) if per_row[i])
    rank = {i: channels.priority(choices[i].channel) for i in front}
    order = merge_order(front, rank)
    require(order == tuple(sorted(front, key=rank.get)), 'stable merge of prepended rows')
    return Plane(users, front, order, tuple(r for i in order for r in per_row[i]))


def verify_meshes(c):
    require(c.xrefs({0x907FE0})[0x907FE0] == [0x9060F1, 0x907DC0], 'CreateComposeTexture direct calls')
    instructions(
        c,
        {
            0x90575C: 'cmp dword ptr [ebp - 0x64], 5',
            0x905769: 'imul edx, edx, 0xa0',
            0x905775: 'mov ecx, dword ptr [eax + 0x744]',
            0x905780: 'imul edx, edx, 0x1c',
            0x905783: 'lea eax, [ecx + edx + 0x14]',
            0x90578D: 'cmp dword ptr [ecx], -1',
            0x905792: 'jmp 0x905753',
            0x905797: 'add edx, 4',
            0x9057AF: 'cmp dword ptr [ebp - 0x19c], 0',
            0x9057C9: 'movsx ecx, byte ptr [eax]',
            0x9057EB: 'jmp 0x905753',
            0x905886: 'call 0x57c350',
            0x9058AB: 'call 0x57bea0',
            0x90596C: 'push 2',
            0x90597F: 'call 0xba9c00',
            0x9059CB: 'cmp dword ptr [ebp - 0x80], 0',
            0x9059D1: 'cmp dword ptr [ebp - 0x7c], 0',
            0x905A10: 'jmp 0x905753',
            0x905A18: 'cmp dword ptr [eax], 0',
            0x905A1B: 'jne 0x9060e5',
            0x905A24: 'add ecx, 0x10',
            0x905B50: 'call 0xb895f0',
            0x905D44: 'call 0xb6fad0',
            0x905F33: 'add ecx, 0x5e0',
            0x905F45: 'mov eax, dword ptr [edx + 0x18]',
            0x905F48: 'call eax',
            0x9060E8: 'mov ecx, dword ptr [eax]',
            0x9060EA: 'push ecx',
            0x9060F1: 'call 0x907fe0',
            0x906103: 'jne 0x90624f',
            0x90625E: 'call 0xb6fad0',
            0x9063D0: 'call 0x90dd40',
            0x906401: 'add ecx, 0x5e0',
            0x906413: 'mov edx, dword ptr [eax + 0x18]',
            0x906416: 'call edx',
            0x906BDC: 'cmp dword ptr [ebp - 0x64], 5',
            0x906BE9: 'imul edx, edx, 0xa0',
            0x906BF5: 'mov ecx, dword ptr [eax + 0x744]',
            0x906C00: 'imul edx, edx, 0x1c',
            0x906C03: 'lea eax, [ecx + edx + 0x14]',
            0x906C0D: 'cmp dword ptr [ecx], -1',
            0x906C12: 'jmp 0x906bd3',
            0x906C17: 'add edx, 4',
            0x906C6B: 'jmp 0x906bd3',
            0x906D73: 'push 2',
            0x906D86: 'call 0xba9c00',
            0x906DD2: 'cmp dword ptr [ebp - 0x80], 0',
            0x906DD8: 'cmp dword ptr [ebp - 0x7c], 0',
            0x906E17: 'jmp 0x906bd3',
            0x906E1F: 'cmp dword ptr [edx], 0',
            0x906E22: 'jne 0x907db4',
            0x906E2B: 'add eax, 0x10',
            0x906F56: 'call 0xb895f0',
            0x907C15: 'mov edx, dword ptr [eax + 0x18]',
            0x907C18: 'call edx',
            0x907DB7: 'mov eax, dword ptr [edx]',
            0x907DB9: 'push eax',
            0x907DC0: 'call 0x907fe0',
            0x907E3F: 'call 0xb6fad0',
            0x907F07: 'mov edx, dword ptr [eax + 0x18]',
            0x907F0A: 'call edx',
        },
    )


def verify_order(c):
    instructions(
        c,
        {
            0x90802C: 'cmp dword ptr [ebp + 8], 2',
            0x908032: 'cmp dword ptr [ebp + 8], 3',
            0x908038: 'cmp dword ptr [ebp + 8], 4',
            0x90803E: 'xor eax, eax',
            0x908040: 'jmp 0x90851d',
            0x90806C: 'call 0x90e490',
            0x90E4CA: 'mov dword ptr [edx], ecx',
            0x90E4D6: 'mov dword ptr [eax + 4], edx',
            0x908096: 'mov ecx, dword ptr [eax + 0x748]',
            0x9080C3: 'cmp dword ptr [ebp - 0x34], 5',
            0x9080D0: 'imul ecx, ecx, 0xa0',
            0x9080E7: 'imul ecx, ecx, 0x1c',
            0x9080F6: 'cmp ecx, dword ptr [ebp + 8]',
            0x9080F9: 'jne 0x90819e',
            0x908102: 'add edx, 0x10',
            0x90811A: 'cmp dword ptr [ebp - 0x90], 0',
            0x908134: 'movsx ecx, byte ptr [eax]',
            0x908154: 'jne 0x90819e',
            0x908159: 'imul eax, eax, 0xa0',
            0x908165: 'add eax, dword ptr [ecx + 0x744]',
            0x90816B: 'mov dword ptr [ebp - 0x48], eax',
            0x90816E: 'mov edx, dword ptr [ebp - 0x2c]',
            0x908171: 'mov eax, dword ptr [edx]',
            0x908188: 'lea eax, [ebp - 0x48]',
            0x90818C: 'mov ecx, dword ptr [ebp - 0x4c]',
            0x90818F: 'push ecx',
            0x908197: 'call 0x911020',
            0x90819C: 'jmp 0x9081a3',
            0x90819E: 'jmp 0x9080ba',
            0x9081A3: 'jmp 0x908087',
            0x91102D: 'mov ecx, dword ptr [ebp + 0xc]',
            0x911034: 'call 0x9113b0',
            0x9113C6: 'mov eax, dword ptr [edx + 4]',
            0x9113D1: 'call 0x911490',
            0x9114DB: 'mov dword ptr [eax], ecx',
            0x9114E3: 'mov dword ptr [edx + 4], eax',
            0x9114ED: 'add edx, 8',
            0x911425: 'mov dword ptr [edx + 4], eax',
            0x91142B: 'mov edx, dword ptr [ecx + 4]',
            0x911437: 'mov dword ptr [eax], ecx',
            0x9081B0: 'call 0x908530',
            0x9081BE: 'call 0x90f240',
            0x90F27E: 'cmp dword ptr [eax + 4], 2',
            0x90F2BA: 'push 0x1a',
            0x90F38B: 'push 1',
            0x90F3AC: 'call 0x910420',
            0x90F427: 'lea eax, [ebp - 0x1c]',
            0x90F434: 'lea ecx, [ebp + ecx - 0x15c]',
            0x90F43B: 'call 0x911060',
            0x90F454: 'call 0x910280',
            0x90F45E: 'cmp dword ptr [ebp - 0x164], 0x19',
            0x90F498: 'call 0x911060',
            0x90F4B3: 'call 0x910280',
            0x90F523: 'sub eax, 1',
            0x90F529: 'lea ecx, [ebp + eax - 0x15c]',
            0x90F53A: 'lea ecx, [ebp + edx - 0x15c]',
            0x90F541: 'call 0x911060',
            0x90F583: 'call 0x910390',
            0x9110BA: 'mov dword ptr [ebp - 0x1c], edx',
            0x9110CE: 'mov eax, dword ptr [ebp + 8]',
            0x9110E1: 'mov dword ptr [ebp - 0x10], ecx',
            0x91112E: 'mov ecx, dword ptr [ebp - 0x1c]',
            0x911131: 'add ecx, 8',
            0x911137: 'mov edx, dword ptr [ebp - 0x10]',
            0x91113A: 'add edx, 8',
            0x911145: 'push ecx',
            0x91114B: 'push eax',
            0x91114F: 'call 0x90dba0',
            0x911159: 'je 0x9111a0',
            0x911175: 'mov ecx, dword ptr [ebp - 0x1c]',
            0x911193: 'call 0x910a60',
            0x9111A3: 'mov edx, dword ptr [ecx]',
            0x9111A5: 'mov dword ptr [ebp - 0x1c], edx',
            0x9111F8: 'call 0x910a60',
            0x910A8C: 'call 0x910420',
            0x9104DB: 'mov dword ptr [edx], eax',
            0x9081C6: 'mov ecx, dword ptr [eax]',
            0x908227: 'call 0x90e9a0',
            0x90E9B7: 'mov ecx, dword ptr [eax]',
            0x908259: 'mov edx, dword ptr [ecx + 8]',
            0x90827B: 'cmp dword ptr [ebp - 0x40], 5',
            0x908288: 'imul ecx, ecx, 0x1c',
            0x90829A: 'cmp edx, dword ptr [ebp + 8]',
            0x9082A6: 'add eax, 0x10',
            0x9082BE: 'cmp dword ptr [ebp - 0x238], 0',
            0x9082D8: 'movsx edx, byte ptr [ecx]',
            0x9082F8: 'jne 0x9084b3',
            0x908308: 'call 0x57c350',
            0x90832D: 'call 0x57bea0',
            0x908401: 'call 0xb895f0',
            0x908406: 'mov dword ptr [ebp - 0x1c], eax',
            0x908441: 'cmp dword ptr [ebp - 0x20], 0',
            0x908445: 'je 0x9084ad',
            0x908447: 'mov ecx, dword ptr [ebp - 0x1c]',
            0x90844B: 'mov edx, dword ptr [ebp - 0x20]',
            0x90844F: 'mov ecx, dword ptr [ebp - 0x14]',
            0x908452: 'call 0xb70710',
            0x908461: 'call 0xb89110',
            0x908470: 'call 0xb89110',
            0x908486: 'mov dword ptr [ebp - 0x20], edx',
            0x9084A3: 'call 0xb890c0',
            0x9084B0: 'mov dword ptr [ebp - 0x20], ecx',
            0x9084B3: 'jmp 0x908272',
            0x9084B8: 'jmp 0x90821b',
            0x9084D9: 'mov eax, dword ptr [ebp - 0x20]',
            0x90851A: 'mov eax, dword ptr [ebp - 0x80]',
        },
    )
    for line, fragment in [
        (689165, 'sub_911020(v52, v44, v32, &v45)'),
        (689166, 'break;'),
        (693733, '(a2 + 4) = v5;'),
        (692928, 'sub_911060((int ***)&v30[12 * i], (int ***)v31'),
        (692948, 'sub_911060((int ***)&v30[12 * j], (int ***)&v30[12 * j - 12]'),
        (693651, 'sub_90DBA0((int **)&a3, v11[2], v8[2])'),
        (693659, 'v8 = (_DWORD *)*v8;'),
        (689224, 'sub_B70710(v56, (int)v53, v54)'),
    ]:
        require(fragment in c.lines[line], f'L{line}: merge/compose evidence')


def size(header):
    return '×'.join(map(str, header)) if header else '—'


def examples(sc, shop, raw, record):
    out = []
    detail = []
    a = (2315531, 0)
    b = (2315532, 0)
    t = (2001601, 0)
    cases = [
        ('基底', 4, 'fskin', ()),
        ('只供圖', 4, 'uskin', (t,)),
        ('雙槽', 4, 'uskin', (a,)),
        ('三列', 4, 'uskin', (a, t)),
        ('同序值', 4, 'uskin', (a, b)),
        ('交換', 4, 'uskin', (b, a)),
        ('只改第二值', 4, 'uskin', (a, (2315532, 512))),
        ('同圖兩次', 2, 'lskin', ((2211711, 0),)),
        ('一對多', 2, 'lskin', ((2211711, 0), (2211341, 0))),
        ('兩型', 2, 'uskin', ((2211711, 0), (2211341, 0))),
        ('同 stem', 4, 'uskin', (a, b, a)),
        ('同值含基底', 4, 'uskin', ((2315531, 2),)),
    ]
    for name, t, role, pairs in cases:
        requests = costumes.requests('c1', pairs)
        choices = [wardrobe.select(sc, wardrobe.locate(shop, r).source, t, r.override) for r in requests]
        require(all(p.state == '單支' for p in choices), f'{name} layer example choices')
        p = plane(choices, role)
        images = [
            wardrobe.evidence(sc, raw, choices[r.i].source, 'texture', r.object(choices).texture)
            for r in p.textures
        ]
        stems = channels.csv(r.stem for r in requests)
        ranks = channels.csv(channels.priority(x.channel) for x in choices)
        record(
            'layer-tests',
            name,
            t,
            role,
            stems,
            channels.csv(r.override for r in requests),
            channels.csv(x.file_value for x in choices),
            channels.csv(x.channel for x in choices),
            ranks,
            *(channels.csv(part) for part in p),
            channels.csv(v.path for v in images),
            channels.csv(size(v.header) for v in images),
            p.mixes,
        )
        out.append(
            row(
                name,
                t,
                role,
                stems,
                ranks,
                channels.csv(p.users) or '—',
                channels.csv(p.front),
                channels.csv(p.textures),
                p.mixes,
            )
        )
        if name in ('三列', '同圖兩次'):
            for k, (r, v) in enumerate(zip(p.textures, images, strict=True)):
                detail.append(row(name, k, r, requests[r.i].stem, v.path, size(v.header)))
    return out, detail


def report(c, sc, shop, raw, record, check):
    verify_meshes(c)
    verify_order(c)
    require(tuple(outfits.ROLES[r] for r in SKINS) == (2, 3, 4), 'skin roles')
    out, detail = examples(sc, shop, raw, record)
    lines = [
        '# 一個模型槽要讀幾張圖？同優先序誰在上？',
        '',
        '[判讀](../appearance.md) · [列和物件](wardrobe.md) · [rank 與 UI](channels.md) · [逐人核對](appearances.md) · [背號](uniforms.md)',
        '',
        '## 模型先過一關，貼圖另掃整張表',
        '',
        '1. `905660` L688102–688151 和 `906AE0` L688649–688691 依列及槽號走訪。`90575C/906BDC` 均比 5，槽在 `+1860 所指 +160i+20+28j`。−1 或沒 mesh 跳過。有模型名先以 `57C350/57BEA0` 拆檔、包，交 `BA9C00`（末值 2）。兩個結果欄任一為零，這裡就到下一槽，**不是這個函式一律回 0**。',
        '2. **normal**（0）用本槽 texture，見 `905B50/906F56` 對 `B895F0` 的呼叫。另一入口 `906AE0` 可再走 [圖案和背號](uniforms.md)。**其他型**把類型值傳 `907FE0`，兩處直接呼叫是 `9060F1` 和 `907DC0`。這一步不傳「本槽貼圖」。成功之後兩型都有角色 +1504 的虛表 +24。找不到圖、轉換和後續呼叫都有自己的失敗分支。',
        '3. `907FE0` L689138–689166 只收 2、3、4。在全部列的五槽中找同型且 texture 非空者。此時**不要求 mesh**，也不是先判圖檔存在。有一個符合就插入該列指標，`90819C` 跳走，不會因同列另有第二個符合而重插。',
        '',
        '## 同 rank 時，「穩定」是對哪個順序而言？',
        '',
        '- `90E490` 使頭結點 H 的兩個鏈都指自己。`90816E/171` 取 H 再取 `H[0]`（目前第一個），不是把 H 本身當插入位置。`908197 → 911020 → 9113B0 → 911490`：新節點的 next 是位置 P，prev 是 P 的舊 prev，+8 放列指標。`911425/437` 令 P.prev 和舊 prev.next 指向新節點。因此 **i 從小到大掃，入列後卻由大到小**。',
        '- `9081BE → 90F240` L692892–692951：少於兩列不排序。短列每次從頭移一筆到暫存，低桶起合併，有舊值就以舊桶作接收端 `90F43B`，`910280` 互換後帶往下一桶。收尾 `90F541` 是高桶接收低桶。例子未達 `i == 25` 的另外分支。',
        '- `911060` L693643–693663／`91112E–159`：**來源、接收端**依此順序交 `90DBA0`，前者 rank 嚴格較小才移到後者之前（`911193 → 910A60 → 910420`）。相等會前進接收端，餘項接尾。結果按 rank 升序，等值保留**反向插入後**的順序。程式重算短列分桶，另與穩定排序逐例比對。',
        '- L689180–689242 從頭的 next 走到 H，取每節點 +8，**重掃**該列 0…4 號槽，保留所有同型非空 texture。跨列的平手反序，列內槽號不反序。重複路徑也不去重。第一張先存，往後 `908452` 把累計圖當底、當前圖當上層，再以結果作底。此處未以 `B70710` 的回值判定成功。',
        '',
        '## 代入包中物件',
        '',
        '自組請求，不是假定可同時裝備。`i.j` 是重建後列序和原物件槽號，均從 0 起。front 是排序前的列。最後欄限定模型、取圖、轉換和合成皆成功，按 `有 mesh 的同型槽數 × max(0, 圖數−1)` 計呼叫；沒有使用者時仍列出可供圖的槽。',
        *table('例', 'type', '型', '列', 'rank', '使用者', 'front', '候選圖順序', '合成次'),
        *out,
        '',
        '「只改第二值」是**新建**時末件給 512，與「同序值」的第二值 0 對照。不是在舊物件僅修改欄位就能觸發重建。「同值含基底」給物品 2；「同 stem」送 2315531、2315532、2315531，先刪後加只留兩件。',
        *table('例', '層序', '槽', 'stem', '非空 texture', 'PNG'),
        *detail,
        '',
        '「同圖兩次」有兩個 lskin mesh，兩個槽還都指向同一張圖。對每個 mesh 候選都要從基底再算，不能先把路徑當集合，或把 `907FE0` 當每個角色只呼叫一次。',
        '',
        *pigments.examples(c, record),
    ]
    publish('layers.md', lines, check)
