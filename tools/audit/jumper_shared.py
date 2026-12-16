"""A sufficient same-object case: Task +60, factory back-pointer, stable shoot manager and list node."""

from itertools import product

from client import instructions, row, table
from creation_ui import witnesses
from jumper_curve import marker, sample
from jumper_pool import lookup
from jumper_probe import document
from opening_probe import census, slot
from passing_probe import CHAR, hx, slots
from pick_probe import SYSTEM
from step_spatial import ZERO, fmt, vec

TABLES = {
    'jumper-pointers': 'arm storeVA object offset source viaVA',
    'jumper-alias': 'sameManager Bvalue Bsector Bindex Vvalue Vsector Vindex Bfound Vfound sameNode',
    'jumper-sharing': 'sameNode visible DwriteStep Bstep B1280 actor input88 B1212',
}
FACTORY = 0x10BA114
POINTERS = (
    ('工廠', 0xB25332, 'Sys', 12, 'Factory', 0xB2530E),
    ('工廠', 0xB25E8D, 'Factory', 4, 'Sys', 0xB25386),
    ('工廠', 0xB2551A, 'Sys', 20, 'M', 0xB2550F),
    ('工廠', 0x5792BD, 'M', 4, '[Factory+4]', 0xB26F36),
    ('工廠', 0xB25676, 'Sys', 88, 'ShootManager', 0xB2566B),
    ('共用', 0x595118, 'Task', 60, 'Sys', None),
    ('邏輯', 0xA0C799, 'L', 884, '[Task+60]', 0x596644),
    ('邏輯', 0x483E7F, 'C', 1404, '[L+884]', 0xA0BF90),
    ('邏輯', 0x49D5C2, 'B', 1304, '[C+1404].v18 → 解', 0x49D5B1),
    ('繪圖', 0x5E6EBD, 'Loading', 144, '[Task+60]', 0x596B55),
    ('繪圖', 0x581D94, 'M', 176, 'V', 0x5E327A),
    ('繪圖', 0x913ECC, 'V', 1824, '[M+4]', 0x581DCC),
    ('繪圖', 0x915CCE, 'V', 1916, '[V+1824].v18 → 解', 0x915CC6),
)


def alias(pool, same, b, v):
    """b, v are (value, sector, index). `same` means one unchanged manager and no list rebuild."""

    def node(key):
        value, sector, index = key
        item = lookup(pool, sector, value, index)
        return None if item is None else (sector, item.tag, item.index)

    x, y = map(node, (b, v))
    return x is not None, y is not None, bool(same and x is not None and x == y)


def visible(same, step, write, observed, old=ZERO):
    """B is updated before the D which may write +88 in a given step. No other writer."""
    return observed if same and write is not None and write < step else old


def verify(c):
    slots(c, SYSTEM, {1: 0xB252C0, 12: 0xB24FA0, 18: 0xB250C0, 23: 0xB25080})
    slots(c, FACTORY, {1: 0xB25E80, 26: 0xB26EC0, 36: 0xB27320})
    slots(c, CHAR, {59: 0x483E70})
    slot(c, 'Game', 1, 0xA0C6D0)
    slot(c, 'Game', 13, 0xA0B870)
    slots(c, 0x1093074, {41: 0x6E76A0})
    census(
        c,
        {
            0x5792B0: (0xB26F36,),
            0x551260: (0xB27365,),
            0x5514C0: (0xB27393,),
            0x5E3020: (0x598AA4, 0x6EA20D),
            0x5816C0: (0x5E327A,),
            0x913E60: (0x581DCC,),
        },
    )
    instructions(
        c,
        {
            0xB252E5: 'mov dword ptr [ebp - 0x18], ecx',
            0xB2530E: 'call 0xb25de0',
            0xB25DF3: 'mov dword ptr [ecx], 0x10ba114',
            0xB25332: 'mov dword ptr [eax + 0xc], ecx',
            0xB25371: 'mov ecx, dword ptr [ebp - 0x18]',
            0xB25374: 'push ecx',
            0xB25383: 'mov eax, dword ptr [edx + 4]',
            0xB25386: 'call eax',
            0xB25E8A: 'mov ecx, dword ptr [ebp + 8]',
            0xB25E8D: 'mov dword ptr [eax + 4], ecx',
            0xB2550C: 'mov eax, dword ptr [edx + 0x68]',
            0xB2550F: 'call eax',
            0xB2551A: 'mov dword ptr [ecx + 0x14], edx',
            0xB26F08: 'call 0x578fc0',
            0xB26F2F: 'mov eax, dword ptr [edx + 4]',
            0xB26F32: 'push eax',
            0xB26F36: 'call 0x5792b0',
            0xB26F40: 'jne 0xb26f75',
            0xB26F75: 'mov eax, dword ptr [ebp - 0x10]',
            0x5792BA: 'mov ecx, dword ptr [ebp + 8]',
            0x5792BD: 'mov dword ptr [eax + 4], ecx',
            0x5792C3: 'mov dword ptr [edx + 0xb0], 0',
            0xB25665: 'mov eax, dword ptr [edx + 0x90]',
            0xB2566B: 'call eax',
            0xB25676: 'mov dword ptr [ecx + 0x58], edx',
            0xB27348: 'push 0x58',
            0xB27365: 'call 0x551260',
            0xB2738C: 'mov eax, dword ptr [edx + 4]',
            0xB2738F: 'push eax',
            0xB27393: 'call 0x5514c0',
            0xB2739D: 'jne 0xb273d2',
            0xB273D2: 'mov eax, dword ptr [ebp - 0x10]',
            0xB24FAA: 'mov eax, dword ptr [eax + 0x14]',
            0xB250CA: 'mov eax, dword ptr [eax + 0x58]',
            0xB25080: 'push ebp',
            0xB2508A: 'mov eax, dword ptr [eax + 0x3c]',
        },
    )
    instructions(
        c,
        {
            0x594F4D: 'mov dword ptr [edx + 0x3c], 0',
            0x595115: 'mov ecx, dword ptr [ebp + 8]',
            0x595118: 'mov dword ptr [eax + 0x3c], ecx',
            0x5954CA: 'mov dword ptr [eax + 0x3c], 0',
            0x595619: 'mov dword ptr [ebp - 0x19c], ecx',
            0x5957EC: 'mov ecx, dword ptr [ebp - 0x19c]',
            0x5957F2: 'call 0x596580',
            0x595802: 'mov ecx, dword ptr [ebp - 0x19c]',
            0x595808: 'call 0x5969a0',
            0x59660A: 'cmp dword ptr [ecx + 0x3c], 0',
            0x596613: 'mov eax, dword ptr [edx + 0x3c]',
            0x596616: 'push eax',
            0x596641: 'mov eax, dword ptr [edx + 4]',
            0x596644: 'call eax',
            0xA0A88E: 'mov dword ptr [edx + 0x374], 0',
            0xA0C787: 'cmp dword ptr [eax + 0x374], 0',
            0xA0C78E: 'jne 0xa0c79f',
            0xA0C796: 'mov edx, dword ptr [ebp + 8]',
            0xA0C799: 'mov dword ptr [ecx + 0x374], edx',
            0xA0CD52: 'mov eax, dword ptr [edx + 0x34]',
            0xA0CD55: 'call eax',
            0xA0B89B: 'mov dword ptr [ebp - 0x160], ecx',
            0xA0BF75: 'mov eax, dword ptr [edx + 0x374]',
            0xA0BF7B: 'push eax',
            0xA0BF8A: 'mov eax, dword ptr [edx + 0xec]',
            0xA0BF90: 'call eax',
            0x483E7C: 'mov ecx, dword ptr [ebp + 8]',
            0x483E7F: 'mov dword ptr [eax + 0x57c], ecx',
            0x49CFEA: 'mov eax, dword ptr [edx + 0x48]',
            0x49CFED: 'call eax',
            0x49CFF1: 'call 0x553d10',
            0x49D563: 'mov eax, dword ptr [edx + 0x558]',
            0x49D576: 'mov eax, dword ptr [edx + 0x550]',
            0x49D589: 'mov eax, dword ptr [edx + 0x554]',
            0x49D5A2: 'mov ecx, dword ptr [eax + 0x57c]',
            0x49D5AA: 'mov eax, dword ptr [edx + 0x48]',
            0x49D5AD: 'call eax',
            0x49D5B1: 'call 0x5542e0',
            0x49D5C2: 'mov dword ptr [edx + 0x518], eax',
        },
    )
    instructions(
        c,
        {
            0x596B20: 'cmp dword ptr [eax + 0x3c], 0',
            0x596B29: 'mov edx, dword ptr [ecx + 0x3c]',
            0x596B2C: 'push edx',
            0x596B4F: 'mov eax, dword ptr [edx + 0xa4]',
            0x596B55: 'call eax',
            0x6E76D1: 'mov eax, dword ptr [ebp + 8]',
            0x6E76D4: 'push eax',
            0x6E76DB: 'call 0x5e6eb0',
            0x5E6EBA: 'mov ecx, dword ptr [ebp + 8]',
            0x5E6EBD: 'mov dword ptr [eax + 0x90], ecx',
            0x6E9BCF: 'mov dword ptr [ebp - 0x6270], ecx',
            0x6EA1FA: 'mov edx, dword ptr [ebp - 0x6270]',
            0x6EA200: 'mov eax, dword ptr [edx + 0x90]',
            0x6EA206: 'push eax',
            0x6EA20D: 'call 0x5e3020',
            0x5E326B: 'mov eax, dword ptr [ebp + 8]',
            0x5E3273: 'mov eax, dword ptr [edx + 0x30]',
            0x5E3276: 'call eax',
            0x5E327A: 'call 0x5816c0',
            0x581D94: 'mov dword ptr [eax + 0xb0], ecx',
            0x581DBC: 'mov edx, dword ptr [ecx + 4]',
            0x581DBF: 'push edx',
            0x581DC6: 'mov ecx, dword ptr [eax + 0xb0]',
            0x581DCC: 'call 0x913e60',
            0x913EC9: 'mov edx, dword ptr [ebp + 8]',
            0x913ECC: 'mov dword ptr [ecx + 0x720], edx',
            0x915CAC: 'mov ecx, dword ptr [eax + 0x720]',
            0x915CBF: 'mov eax, dword ptr [edx + 0x48]',
            0x915CC2: 'call eax',
            0x915CC6: 'call 0x5542e0',
            0x915CCE: 'mov dword ptr [ecx + 0x77c], eax',
            0x554320: 'cmp dword ptr [ebp + 0xc], 0',
            0x554324: 'jle 0x5543ba',
            0x554333: 'add eax, dword ptr [ecx + 0x1c]',
            0x55438F: 'cmp eax, dword ptr [ebp + 0x10]',
            0x554392: 'jge 0x5543aa',
            0x5543AD: 'add eax, 8',
            0x554420: 'cmp ecx, dword ptr [ebp + 0x10]',
            0x554423: 'jge 0x55443b',
            0x55443E: 'add eax, 8',
        },
    )
    witnesses(
        c,
        {
            942481: '*(this + 3) = v24;',
            942485: 'ORD *))(*(_DWORD *)*(this + 3) + 4))(*(this + 3), this) != 0 )',
            942511: 'call **)(_DWORD))(*(_DWORD *)*(this + 3) + 104))(*(this + 3));',
            942512: '*(this + 5) = v16;',
            942535: 'call **)(_DWORD))(*(_DWORD *)*(this + 3) + 144))(*(this + 3));',
            942536: '*(this + 22) = v10;',
            942892: '*(this + 1) = a2;',
            943459: 'if ( sub_5792B0(v2, *(this + 1)) == 0 )',
            943591: 'v2 = CShootManagerSys::possible_ctor_or_dtor(v4);',
            943595: 'if ( sub_5514C0((int)v2, *(this + 1)) == 0 )',
            277659: '*(this + 1) = a2;',
            292099: '*(this + 15) = a2;',
            292177: '*(this + 15) = 0;',
            165252: '*((_DWORD *)this + 351) = a2;',
            450435: 'sub_5E3020((int)v34[36], (int)v34);',
            695141: 'v49[456] = a2;',
            257464: 'if ( a3 <= 0 )',
            257471: 'return v6 + 2;',
            257486: 'return v8 + 2;',
            696007: '*(_DWORD *)(this + 1916) = sub_5542E0(v5, a3, a2, a4);',
        },
    )


def report(c, pool, origin, record, check):
    verify(c)
    rows = table('支', '寫', '物件', '+', '來源', '經過')
    for arm, pc, obj, n, source, via in POINTERS:
        record('jumper-pointers', arm, hx(pc), obj, n, source, hx(via))
        rows.append(row(arm, hx(pc), obj, n, source, hx(via) or '—'))
    keys = tuple(product((10000, 1, 0, -1), (20, 28), (0, 1, 10)))
    for same, b, v in product(range(2), keys, keys):
        record('jumper-alias', same, *b, *v, *map(int, alias(pool, same, b, v)))
    intro = table('同解', '哪個 BALL', '寫入步', 'B 步', '採樣秒', 'B+1212')
    q = lookup(pool, 28, 10000, 0)
    for same, write, (who, actual), step in product(
        range(2), (None, 4, 5, 6), ((2, marker(origin)), (7, vec((0, 1, 5.75)))), (5, 6, 7, 13, 14)
    ):
        v = visible(same, step, write, actual)
        moment = 0.5 + (step - 4) * 0.125
        ball = sample(q, moment, v)
        record('jumper-sharing', same, int(v != ZERO), write, step, moment, who, fmt(v), fmt(ball.point))
        if write == 5 and step in (5, 6) and (same or who == 2):
            intro.append(row(same, who, write, step, moment, fmt(ball.point)))
    document(
        'shared',
        '不傳指標，兩次取解仍能指向同一筆',
        [
            [
                '## 能把 D 的寫入接到 B 嗎？',
                '',
                '**有一條充分條件**，不只因兩邊都呼叫 `5542E0`。沿 [Task 的兩條命令 1](room-layers.md)，Logic 選 Game，Interface 曾選 Loading；同一 Task 的 +60 持續是同一 Sys，初始化成功，L+884 初空，後面不換表、不重建節點。以下只列相關寫點，非全域時序。',
                *rows,
                '',
                '1. `Sys.v1 → B252C0` 建 `10BA114` 工廠，v1 接回 Sys。v26 `B26EC0` 把工廠 +4 交 `5792B0`，所以 Sys.v12 取的 M 有 **M+4=Sys**。v36 `B27320` 經 `551260 → 5514C0` 建[軌跡庫](solutions.md)。`B250C0` 即 Sys.v18，只取 Sys+88。',
                '2. Game.v1 在 L+884 **原為零**才收參數，v13 `A0B870` 再把它交 C.v59。`Loading.v41 → 5E6EB0` 留 Sys 於 +144，[6EA20D](room-complete.md) 交 `5E3020`，`5E3276` 用 Sys.v12 取 M。故兩組條件都過才可把 C+1404 和 V+1824 連起來。V+1820 則指向 [H 內的 B](pick-view.md)，不是 Sys。',
                '3. 兩次查詢在 `49D5B1`、`915CC6`。同 manager、同 sector、**同正值與否**、同有效 index，`5543AD / 55443E` 都回該節點加 8，沒有複製另造一份。`jumper-alias` 對照 **1 和 10000**、**0 和 −1**。兩個空結果不算同解；另給各自獨立的表也不算。',
            ],
            [
                '## 下一輪 B 才看得到剛才的改寫',
                '',
                '以 [28 success 0](jumper-ball.md)，B+1280 帶 .5、解 +88 初零。若第 5 步輪到 D 才經 [915C30](jumper-view.md) 寫 +88，在 [Game 先於繪圖](step-frame.md) 的例中，**第 5 步 B 已查完**。只差從哪一個 D 取節點，沒有換解。',
                *intro,
                '',
                '`jumper-sharing` 以 2 的靜態第 15 鍵及 7 的另給 `(0,1,5.75)` 當作兩個不同輸入，不宣稱為繪圖讀值。另換寫入步或不寫。首段後以及外推時，不再靠 +88 調整這條非 air 的三軸。',
            ],
        ],
        check,
    )
