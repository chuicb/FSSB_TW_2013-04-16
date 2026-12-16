"""Bind the layout read at v6 to one branch, not to every control used in 51B390."""

from itertools import product

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import slot, string
from passing_probe import hx
from steal_probe import document
from step_probe import reals

TABLES = {
    'steal-init': 'layer v6 firstK nextK writeVA mode6049',
    'steal-second': 'K mode6049 AD8 angle path branchVA storeVA E810 E840 formula',
    'steal-mode-sites': 'field function readVA test path',
}
INIT = {'Game': (0xA11CB0, 0xA11FCC, 0xA11FD5), 'GamePlayGround': (0x97CEB0, 0x97CFE4, 0x97CFED)}


def initial(first, second=None):
    return int(first == 2 or (first if second is None else second) == 1)


def second(mode, ad8, inside):
    """Regular route. The initial zero is retained on both nonzero-6049 branches."""
    if mode:
        return (0x51D82F if inside else 0x51DA35), 0x51D7EC, None
    if inside:
        return (0x51D93E if not ad8 else 0x51D8F7), 0x51DA1B, 0x51E810
    return (0x51DB44 if not ad8 else 0x51DAFD), 0x51DC21, 0x51E840


def verify(c):
    for layer, (fn, _, _) in INIT.items():
        slot(c, layer, 6, fn)
    slot(c, 'GamePractice', 6, 0x9883B0)
    require(not any('0x11b6049' in arg for _, _, arg in c.asm(0x9883B0)), 'Practice.v6 direct operand')
    instructions(
        c,
        {
            0xA11F78: 'mov edx, dword ptr [eax + 0x5c]',
            0xA11F7B: 'call edx',
            0xA11F89: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA11F95: 'cmp dword ptr [ebp - 0x8468], 2',
            0xA11F9C: 'je 0xa11fcc',
            0xA11FA6: 'mov edx, dword ptr [eax + 0x5c]',
            0xA11FA9: 'call edx',
            0xA11FB7: 'mov ecx, dword ptr [eax + 0x1298]',
            0xA11FC3: 'cmp dword ptr [ebp - 0x8470], 1',
            0xA11FCA: 'jne 0xa11fd5',
            0xA11FCC: 'mov byte ptr [0x11b6049], 1',
            0xA11FD3: 'jmp 0xa11fdc',
            0xA11FD5: 'mov byte ptr [0x11b6049], 0',
            0x97CF90: 'mov edx, dword ptr [eax + 0x5c]',
            0x97CF93: 'call edx',
            0x97CFA1: 'mov ecx, dword ptr [eax + 0x1298]',
            0x97CFAD: 'cmp dword ptr [ebp - 0x4200], 2',
            0x97CFB4: 'je 0x97cfe4',
            0x97CFBE: 'mov edx, dword ptr [eax + 0x5c]',
            0x97CFC1: 'call edx',
            0x97CFCF: 'mov ecx, dword ptr [eax + 0x1298]',
            0x97CFDB: 'cmp dword ptr [ebp - 0x4208], 1',
            0x97CFE2: 'jne 0x97cfed',
            0x97CFE4: 'mov byte ptr [0x11b6049], 1',
            0x97CFEB: 'jmp 0x97cff4',
            0x97CFED: 'mov byte ptr [0x11b6049], 0',
            0x51D7E2: 'fldz',
            0x51D7E4: 'fstp dword ptr [ebp - 0x1b0]',
            0x51D7EA: 'fldz',
            0x51D7EC: 'fstp dword ptr [ebp - 0x1a4]',
            0x51D820: 'movzx eax, byte ptr [0x11b6049]',
            0x51D829: 'je 0x51d8ee',
            0x51D82F: 'mov ecx, dword ptr [ebp - 0x2a0]',
            0x51D8E9: 'jmp 0x51da21',
            0x51D8EE: 'cmp dword ptr [0x11b6ad8], 0',
            0x51D8F5: 'je 0x51d93e',
            0x51D8F7: 'mov ecx, dword ptr [ebp - 0x2a0]',
            0x51D939: 'jmp 0x51d9f6',
            0x51D93E: 'mov ecx, dword ptr [ebp - 0x2a0]',
            0x51DA13: 'call 0x51e810',
            0x51DA1B: 'fstp dword ptr [ebp - 0x1a4]',
            0x51DA21: 'jmp 0x51dc27',
            0x51DA26: 'movzx ecx, byte ptr [0x11b6049]',
            0x51DA2F: 'je 0x51daf4',
            0x51DA35: 'mov edx, dword ptr [ebp - 0x2a0]',
            0x51DAEF: 'jmp 0x51dc27',
            0x51DAF4: 'cmp dword ptr [0x11b6ad8], 0',
            0x51DAFB: 'je 0x51db44',
            0x51DAFD: 'mov edx, dword ptr [ebp - 0x2a0]',
            0x51DB3F: 'jmp 0x51dbfc',
            0x51DB44: 'mov edx, dword ptr [ebp - 0x2a0]',
            0x51DC19: 'call 0x51e840',
            0x51DC21: 'fstp dword ptr [ebp - 0x1a4]',
            0x51DC27: 'fldz',
            0x51DCD5: 'push 1',
            0x51DCD8: 'fld dword ptr [ebp - 0x1a4]',
            0x51DCE7: 'call 0x4cbf20',
            0x51E873: 'cmp dword ptr [0x11b698c], 1',
            0x51E87A: 'jne 0x51e886',
            0x51E87C: 'fld dword ptr [0x107e518]',
            0x51E886: 'fld dword ptr [0x107cf10]',
            0x5C8FB0: 'push ebp',
            0x5C8FB1: 'mov ebp, esp',
            0x5C8FB3: 'push ecx',
            0x5C8FB4: 'jmp 0x5c9e78',
            0x5C9BA4: 'mov ecx, dword ptr [0x11b698c]',
            0x5C9BB5: 'call dword ptr [0x106d16c]',
            0x5C9BBB: 'mov dword ptr [0x11b698c], eax',
            0x5C9E78: 'mov esp, ebp',
            0x5C9E7A: 'pop ebp',
            0x5C9E7B: 'ret',
        },
    )
    require(
        string(c, 0x5C9BAB) == 'm_LowJumpRebound' and string(c, 0x5C9BB0) == 'CLIENTOPTION', 'neighbor labels'
    )
    reals(c, {0x51E87C: 25, 0x51E886: 100})
    witnesses(
        c,
        {
            745633: 'v97 = *(_DWORD *)(v98 + 4760);',
            745634: 'byte_11B6049 = v97 == 2',
            745635: '_DWORD *)a2 + 92))(a2), (v95 = *(_DWORD *)(v96 + 4760)) == 1);',
            816560: 'v117 = *(_DWORD *)(v118 + 4760);',
            816561: 'byte_11B6049 = v117 == 2',
            816562: 'WORD *)a2 + 92))(a2), (v115 = *(_DWORD *)(v116 + 4760)) == 1);',
            231631: 'v59 = 0.0;',
            231634: 'if ( byte_11B6049 != 0 )',
            231654: 'if ( dword_11B6AD8 != 0 )',
            231680: 'v59 = sub_51E840(v11, v15);',
            231683: 'else if ( byte_11B6049 != 0 )',
            231703: 'if ( dword_11B6AD8 != 0 )',
            231729: 'v59 = sub_51E810(v10, v14);',
            231740: 'if ( sub_4CBF20(v59, 1) != 0 )',
            232079: 'if ( dword_11B698C == 1 )',
            232080: 'return 25.0;',
            232082: 'return 100.0;',
        },
    )
    writes = [pc for pc, op, arg in c.asm(0x51B390) if op == 'fstp' and arg == 'dword ptr [ebp - 0x1a4]']
    require(writes == [0x51D7EC, 0x51DA1B, 0x51DC21], 'second threshold homes')


def report(c, record, check):
    verify(c)
    for name, (fn, on, off) in INIT.items():
        for k in range(3):
            for again in (None,) if k == 2 else (0, 1, 2):
                state = initial(k, again)
                record('steal-init', name, hx(fn), k, again, hx(on if state else off), state)
    rows = table('K', '6049', 'AD8', 'θ', '式入口', '第二值最後寫點', '來源')
    for k, ad8, inside in product(range(3), range(2), range(2)):
        mode = initial(k)
        pc, store, fn = second(mode, ad8, inside)
        angle = 30 if inside else 0
        title = '保留0' if mode else hx(fn)
        record(
            'steal-second',
            k,
            mode,
            ad8,
            angle,
            '區間內' if inside else '區間外',
            hx(pc),
            hx(store),
            int(fn == 0x51E810),
            int(fn == 0x51E840),
            title,
        )
        if not mode or not ad8:
            rows.append(row(k, mode, ad8, angle, hx(pc), hx(store), title))
    for field, pcs in [
        ('11B6049', (0x51D820, 0x51DA26)),
        ('11B6AD8', (0x51D8EE, 0x51DAF4)),
        ('11B698C', (0x51E873,)),
    ]:
        for pc in pcs:
            record(
                'steal-mode-sites',
                field,
                hx(c.fn_at(pc)),
                hx(pc),
                '==1' if field == '11B698C' else '!=0',
                '過三' if field == '11B698C' else '一般',
            )
    document(
        'modes',
        '為什麼一般支即使第一關通過，也不一定有直接拿球這個選項？',
        [
            [
                '## 從 K 接到 11B6049',
                '',
                'Game.v6 `A11CB0` L816560–816562 和 PlayGround.v6 `97CEB0` L745633–745635 讀 I+4760。先比 2，是就寫 1；否則**重讀**比 1。兩讀相同時 K=1、2 寫 1，K=0 寫 0。`steal-init` 也列出兩讀不同的條件分支。Practice.v6 `9883B0` 沒找到同一直接運算元，不能因此替它指定 0。',
                '',
                '以下假定經過該寫點且之後未改。只談 [一般支](steal-targets.md)已近，θ 用[向量角](steal-space.md)。表取 0° 和包含等號的 30°。',
                *rows,
                '',
                '`51D7EA` 的 `fldz` 先寫第二格。**6049 非零**的兩支都跳過兩個重算點。另一旗 AD8 此時連比都沒比。第一關成功才 `51DCE7`，但它仍要用 0 問 `4CBF20`，抽值後一定不過。不是拿第一格重測，也不是第一格通過就回 1。第二關不過的提案值是 2…4。',
            ],
            [
                '## 另外兩個量',
                '',
                '* `11B6AD8` 只在這裡 6049 為零的[一般式](steal-odds.md)換係數與限幅。背框、假動作、滑停及過三不套這個結論。',
                '* 過三 `51E870` 看的是 `11B698C == 1`，是才 25，餘為 100。PE 在 `5C9BAB` 旁有 `m_LowJumpRebound` 字串和 `5C9BBB` 寫點，**但從 `5C8FB0` 入口 `5C8FB4` 直接跳到 `5C9E78` 收尾**，與 C 的空函式相符。不能據此宣稱該設定讀取過、預設開關為何，或用其名字解釋抄截。',
            ],
        ],
        check,
    )
