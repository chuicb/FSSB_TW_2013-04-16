"""A 64-byte row carries C+1764 into the other actor. Keep stale links distinct from clear calls."""

from itertools import product
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import census, string
from passing_probe import CHAR, hx, indexed, slots
from passing_records import stores
from pick_probe import document
from step_probe import reals
from step_render import D

TABLES = {
    'pick-history': 'J offsetInD fromC bytes loadVA writeVA',
    'pick-links-v': 'moment D6896 initialD6872 V1812before call9251F0 D6872 V1812 set2125 set1904 set1916 set2124 effect',
    'pick-visual': 'case order no D6896 D6872 V1812 set2125 set1904',
    'pick-effect': 'literal node via target found',
}


class View(NamedTuple):
    link: bool
    owner: int
    previous: int | None = None
    reset: int | None = None
    follow: int | None = None
    show: int | None = None


def visual(when, flag, link, owner, actor=2):
    """Group 23 and a present V. Optional values denote writes, not post-state inferred from silence."""
    require(when in ('J', 'BallIn', 'CatchIn'), 'pickup drawing site')
    previous = 1 if link and when == 'J' else None
    if not flag:
        return View(link, owner, previous)
    return View(True, actor, previous, 0, None if when == 'J' else 0, 1 if when == 'CatchIn' else None)


def verify(c):
    slots(c, CHAR, {78: 0x534ED0})
    slots(c, D, {23: 0x919710, 25: 0x91B7D0})
    census(c, {0x9258A0: (0x91BBA8,), 0x9258E0: (0x91BB61,)})
    require(indexed(c, 0x91AC30, 22) == 0x919BDC, 'D group 23')
    require(
        [string(c, pc) for pc in (0x91BB24, 0x91BB6B, 0x92594D)] == ['CatchIn', 'BallIn', 'FSB_eff_02'],
        'link atoms',
    )
    instructions(
        c,
        {
            0x49B6BC: 'mov dword ptr [eax + 0x14], 0',
            0x49B6C6: 'fld1',
            0x49B6C8: 'fstp dword ptr [ecx + 0x34]',
            0x49B6CE: 'fld dword ptr [0x1079ee4]',
            0x49B6D4: 'fstp dword ptr [edx + 0x38]',
            0x49BD06: 'lea ecx, [ebp - 0x4c]',
            0x49BD09: 'call 0x49b630',
            0x49BD18: 'mov edx, dword ptr [ecx + 0x5d8]',
            0x49BD1E: 'mov dword ptr [ebp - 0x4c], edx',
            0x49BD24: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x49BD2A: 'mov dword ptr [ebp - 0x48], ecx',
            0x49BD30: 'mov al, byte ptr [edx + 0x5e4]',
            0x49BD36: 'mov byte ptr [ebp - 0x40], al',
            0x49BD3C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x49BD42: 'mov byte ptr [ebp - 0x3f], dl',
            0x49BD48: 'mov ecx, dword ptr [eax + 0x6e4]',
            0x49BD4E: 'mov dword ptr [ebp - 0x38], ecx',
            0x49BD51: 'fldz',
            0x49BD53: 'fstp dword ptr [ebp - 0x1c]',
            0x49BD56: 'push 0',
            0x49BD59: 'fld dword ptr [0x1079ee4]',
            0x49BD5F: 'fstp dword ptr [esp]',
            0x49BD63: 'fld1',
            0x49BD65: 'fstp dword ptr [esp]',
            0x49BD6B: 'movzx eax, byte ptr [edx + 0x5e5]',
            0x49BD72: 'push eax',
            0x49BD76: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x49BD7C: 'push edx',
            0x49BD85: 'mov eax, dword ptr [edx + 0x138]',
            0x49BD8B: 'call eax',
            0x49BD8D: 'lea ecx, [ebp - 0x4c]',
            0x49BD90: 'push ecx',
            0x49BD94: 'add ecx, 0x4d0',
            0x49BD9A: 'call 0x5493e0',
            0x5494CB: 'call 0x54b9d0',
            0x5494E5: 'mov dword ptr [ecx + 0x10], eax',
            0x54B9ED: 'mov ecx, 0x10',
            0x54B9F5: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
        },
    )
    instructions(
        c,
        {
            0x9198AE: 'call 0xb8ff30',
            0x9198B9: 'mov eax, dword ptr [edx + 0x1ad4]',
            0x9198BF: 'add eax, 0x4d0',
            0x91999E: 'cmp dword ptr [eax + 0x10], 0',
            0x9199DE: 'call 0x927450',
            0x9199F5: 'add edi, 0x1adc',
            0x9199FB: 'mov ecx, 0x10',
            0x919A00: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x919A0F: 'cmp dword ptr [edx + 0x1ae0], 1',
            0x919A1E: 'cmp dword ptr [eax + 0x1ad8], 0',
            0x919A27: 'push 1',
            0x919A35: 'call 0x916510',
            0x919A40: 'mov eax, dword ptr [edx + 0x1ae0]',
            0x919A52: 'sub ecx, 1',
            0x919A5B: 'cmp dword ptr [ebp - 0x440], 0x36',
            0x919A6E: 'jmp dword ptr [edx*4 + 0x91ac30]',
            0x919BE2: 'call 0x922650',
            0x919BED: 'mov dword ptr [eax + 0x1b94], 0xffffffff',
            0x919BF7: 'jmp 0x919f8b',
            0x919F8E: 'call 0x9271f0',
            0x919F93: 'jmp 0x919999',
            0x91651D: 'mov byte ptr [eax + 0x84d], cl',
            0x922678: 'push 0',
            0x92267D: 'movzx ecx, byte ptr [eax + 0x1ae9]',
            0x922685: 'push 0x17',
            0x92268B: 'call 0x43e550',
            0x9226A7: 'call 0xb323e0',
            0x9226BA: 'fld1',
            0x9226C8: 'call 0x926870',
            0x9226D4: 'cmp dword ptr [edx + 0x1af0], 0',
            0x9226DB: 'je 0x9226f5',
            0x9226E0: 'call 0x9251f0',
            0x9226E5: 'push 0',
            0x9226EA: 'mov ecx, dword ptr [eax + 0x1ad8]',
            0x9226F0: 'call 0x9163b0',
            0x9268FC: 'call 0x927330',
            0x926902: 'fldz',
            0x926908: 'fldz',
            0x92690D: 'push 0',
            0x926913: 'fld dword ptr [edx + 0x1b2c]',
            0x92691D: 'fld dword ptr [ebp + 0xc]',
            0x92692A: 'mov edx, dword ptr [ecx + 0x71c]',
            0x926931: 'push 0',
            0x926936: 'call 0xb40680',
            0x92520D: 'mov eax, dword ptr [edx + 0x30]',
            0x925214: 'call 0x57f3b0',
            0x57F3BA: 'mov eax, dword ptr [eax + 0xb0]',
            0x92521C: 'mov dword ptr [ecx + 0x1ad8], eax',
            0x925225: 'cmp dword ptr [edx + 0x1ad8], 0',
            0x92522C: 'je 0x925240',
            0x92523B: 'call 0x915bb0',
            0x915BBD: 'mov dword ptr [eax + 0x714], ecx',
            0x9163B7: 'cmp dword ptr [ebp + 8], 1',
            0x9163BB: 'jne 0x9163de',
            0x9163E1: 'mov dword ptr [eax + 0x770], 0',
        },
    )
    instructions(
        c,
        {
            0x91B818: 'movzx ecx, byte ptr [eax + 0x1b60]',
            0x91B82D: 'cmp edx, dword ptr [0x11ed7b0]',
            0x91B83B: 'je 0x91e230',
            0x91B89A: 'cmp dword ptr [ecx + 0x1ae0], 0x31',
            0x91B8DF: 'cmp dword ptr [ecx + 0x1ae0], 0x2d',
            0x91B912: 'cmp dword ptr [ecx + 0x1ae0], 0x32',
            0x91BB24: 'push 0x107f584',
            0x91BB45: 'cmp ecx, dword ptr [eax]',
            0x91BB59: 'je 0x91bb6b',
            0x91BB61: 'call 0x9258e0',
            0x91BB6B: 'push 0x107f594',
            0x91BB8C: 'cmp edx, dword ptr [ecx]',
            0x91BBA0: 'je 0x91bbb2',
            0x91BBA8: 'call 0x9258a0',
            0x9258AA: 'cmp dword ptr [eax + 0x1af0], 0',
            0x9258B1: 'je 0x9258db',
            0x9258B6: 'call 0x9251f0',
            0x9258BB: 'push 0',
            0x9258C6: 'call 0x9163b0',
            0x9258CB: 'push 0',
            0x9258D6: 'call 0x9168d0',
            0x9258EC: 'cmp dword ptr [eax + 0x1af0], 0',
            0x9258F3: 'je 0x92599e',
            0x9258FC: 'call 0x9251f0',
            0x925904: 'cmp dword ptr [ecx + 0x1ad8], 0',
            0x92590B: 'je 0x92599e',
            0x925925: 'mov eax, dword ptr [edx + 0x1c]',
            0x925928: 'call eax',
            0x92593E: 'mov eax, dword ptr [edx + 0x1ad8]',
            0x92594D: 'push 0x10a9e30',
            0x925952: 'call 0x445920',
            0x925966: 'mov edx, dword ptr [eax + 0x5c]',
            0x925969: 'call edx',
            0x92596E: 'push 1',
            0x925979: 'call 0x915b70',
            0x92597E: 'push 0',
            0x925989: 'call 0x9163b0',
            0x92598E: 'push 0',
            0x925999: 'call 0x9168d0',
            0x915B7D: 'mov byte ptr [eax + 0x84c], cl',
            0x9168DD: 'mov dword ptr [eax + 0x77c], ecx',
        },
    )
    reals(c, {0x49B6CE: 0.1, 0x49BD59: 0.1})
    witnesses(
        c,
        {
            174621: '1496',
            174622: '1500',
            174623: '1508',
            174624: '1509',
            174625: '1764',
            174626: '0.0',
            174627: '312',
            174631: '1232',
            698147: '64',
            698150: '916510',
            698218: '922650',
            698219: '7060',
            702678: '6889',
            702682: '926870',
            702684: '6896',
            702687: '9163B0',
            704510: '6956',
            703826: '6872',
            699326: '9258E0',
            699333: '9258A0',
            704076: '9251F0',
            704102: '1724',
            704113: 'FSB_eff_02',
            704126: '9168D0',
            696248: '476',
            696458: '479',
        },
    )


def report(c, sc, record, check):
    verify(c)
    fields = stores(c.asm(0x49BCC0), 0x4C)
    require(
        {o: p[0] for o, p in fields.items()} == {0: 1496, 4: 1500, 12: 1508, 13: 1509, 20: 1764, 48: None},
        'history 23',
    )
    rows = table('直接來源', '寬', '讀', '寫', 'J+', 'D+')
    for off, (source, width, load, put) in sorted(fields.items()):
        record('pick-history', off, 6876 + off, source, width, hx(load), hx(put))
        rows.append(row(f'C+{source}' if source else '常數 0', width, hx(load), hx(put), off, 6876 + off))
    links = table('時點', '+6896', '取 V', 'V+1812', 'V+1904', 'V+1916', 'V+2124')
    for when, flag, link, owner in product(('J', 'BallIn', 'CatchIn'), range(2), range(2), (2, 7)):
        hit = visual(when, flag, link, owner)
        record(
            'pick-links-v',
            when,
            flag,
            link,
            owner,
            flag,
            int(hit.link),
            hit.owner,
            hit.previous,
            hit.reset,
            hit.follow,
            hit.show,
            'FSB_eff_02' if hit.show else '',
        )
        if not link and owner == 7:
            links.append(row(when, flag, flag, hit.owner, *('—' if x is None else x for x in hit[3:])))
    for label, seq in (
        ('過後未過', ((4, 1), (9, 0))),
        ('未過後過', ((4, 0), (9, 1))),
        ('全過', ((4, 1), (9, 1))),
    ):
        hit = View(False, 7)
        for i, (n, flag) in enumerate(seq, 1):
            hit = visual('J', flag, hit.link, hit.owner)
            record('pick-visual', label, i, n, flag, int(hit.link), hit.owner, hit.previous, hit.reset)
    key = string(c, 0x92594D)
    base = 'effect/' + key.lower()
    for src, kind, suffix in (
        (base + '.pps', 'PPS.key_info', '02a.ppi'),
        (base + '.pps', 'PPS.key_info', '02b.ppi'),
        (base + 'a.ppi', 'PPI.dress_image', '02a.png'),
        (base + 'b.ppi', 'PPI.dress_image', '01b.png'),
    ):
        target = 'effect/fsb_eff_' + suffix
        require(sc.refs[src, kind, target] == 1 and (target in sc.entries) == (suffix != '01b.png'), target)
        record('pick-effect', key, src, kind, target, int(target in sc.entries))
    document(
        'history',
        '有 J 才能把旗帶給 D；旗零不是命令 D 解除連結',
        [
            [
                '## 49BCC0：v78 先於排 J',
                '',
                '從[三個呼叫點](pick-apply.md)都到 `49BD09 → 49B630` 初始化，以下是之後成對的直接寫入。J 首址 EBP−4Ch。',
                *rows,
                '',
                'L174627–174631 的 `COERCE_INT(1.0)` 不可當指標。PE 在 `49BD8B` 呼 [C.v78](pick-clips.md)，由 C 取組號，另傳 1、.1f、0。然後 `49BD9A` 才把 J 交 [5493E0](passing-records.md) 排到 C+1232。這批資料沒有直接傳到 D 的隊別與鍵。',
                '',
                '[D.v23](step-render.md) 先推原先的動畫，再整批處理 J：每次拷 64 B，按 +6880 查 `91AC30`。組 23 走 `919BE2 → 922650`，用 +6889 選名，倍率 1、過渡取 **D+6956**（[blendIn](step-spatial.md) 有 .1），`926936` 以 **D+1820** 試播，D+7060 最後寫 −1。J+52/+56 雖初始化 1/.1，在這條不是取該兩欄。',
            ],
            [
                '## 三個時點都可能重新連到繪圖球 V',
                '',
                '以 2 的 D 為當前物件，V 存在、+1812 原指向 7 的 D，當前 D 起初沒有連到 V。各列獨立；數字 2／7 **代指物件**，不是寫玩家鍵；— 表示沒寫。',
                *links,
                '',
                '* J：進分派前若 D+6872 已有舊 V，還會 `916510(1)` 寫舊 V+2125。`922650` 不必等通知；+6896 非零就 `9251F0` 取管理物件 +176 給 D+6872，有 V 才 `915BB0` 寫 V+1812。`9163B0(0)` 清 V+1904。零則這裡不重連，**也不清舊指標**。`pick-visual` 人工給兩張 J 看覆蓋，並非假定每個 `23:9` 都可由零旗產生。',
                '* 通知：D+7008=0、類別相符；`BallIn → 9258A0` 和 `CatchIn → 9258E0` 再看當下 D+6896。後者另查 V 非空，`925969` 嘗試 `FSB_eff_02`，`915B70(1)` 寫 V+2124。`9168D0(0)` 清 V+1916。與[邏輯角色收到事件](pick-events.md)分開；D 的 AnimEnd 在 L699256–699270 這張分派沒有組 23。',
                '* `pick-effect` 比對同名 `effect/fsb_eff_02.pps` 和引用；02a 路到 256×256 PNG，**02b.ppi 指 01b.png**，此目錄未查到。只列同名資源與缺口，不保證 v23 的實際解析或效果出現。',
            ],
        ],
        check,
    )
