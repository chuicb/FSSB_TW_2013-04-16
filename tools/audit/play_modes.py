"""Three physical vtables, two different scorekeeping paths. No invocation or transport."""

from itertools import product
from typing import NamedTuple

from client import instructions, publish, require, row, table
from creation_ui import csv, witnesses
from legacy import declarations
from opening_probe import sites, slot
from passing_probe import hx
from wire import SEND, describe_write, ida_length

TABLES = {
    'play-sites': 'layer slot vtable function primaryVA Cline id length firstF practiceWord writeVA oldNames oldMethod oldLine oldArgs',
    'play-modes': 'F K I6744 modeA01000 flag6AEC prior3616 reset54CA20 after3616 count collect54CC20 game87 game89 practice87 practice89',
}
LAYERS = ('Game', 'GamePlayGround', 'GamePractice')
FS = (0, 4, 16, 32, 36, 128)
# Slot: (opcode, possible H method stem, Game function, body width, Practice replacement or None)
# Catch is a tempting old label near Block, not used to name 7036.
SITES = {
    86: (7014, 'Shoot', 0xA2BED0, 4, 0x9A77B0),
    87: (7028, 'Rebound', 0xA2C180, 0, 0x9A7910),
    88: (7030, 'Assist', 0xA2C380, 4, 0x9A7A10),
    89: (7034, 'Block', 0xA2C4B0, 2, 0x9A7B40),
    90: (7036, None, 0xA2C5F0, 0, 0x9A7D40),
    91: (7032, 'Steal', 0xA2C6F0, 0, 0x9A7C40),
    110: (7070, None, 0xA2C000, 12, None),
}
PRACTICE = {86: 10316, 87: 10318, 88: 10320, 89: 10322, 91: 10324}


def size(layer, index, f, *, saved=None):
    """Body bytes, conditional on having reached this virtual function. None means no site taken."""
    require(layer in LAYERS and index in SITES, 'record layer/slot')
    width = SITES[index][3]
    if layer == 'GamePractice' and index != 110:
        if index == 90:
            return None
        if index == 86:  # first test L+104, then a fresh read via v23
            if (f if saved is None else saved) != 128:
                return None
        else:
            return (0 if index == 89 else width) if f == 128 else None
    return width if f in (0, 16, 128) else None


def practice_word(index, before, add=1):
    require(index in PRACTICE and 0 <= before < 65536, 'practice WORD')
    return (before + (add if index == 86 else 1)) & 65535


class Stage(NamedTuple):
    reset: bool
    after: bool
    count: bool
    collect: bool


def stage(f, k, flag6744, q, master, prior):
    """Game v1. S already exists. Compare A2B7F0 on the same reads, not a guaranteed next call."""
    reset = bool(master and not flag6744 and q != 2)
    after = (reset and f == 0 and k in (0, 1)) if master else bool(prior)
    collect = bool(master and flag6744 != 1 and k != 2 and q != 2 and f == 0)
    return Stage(reset, after, bool(master and after), collect)


def verify(c):
    for layer in LAYERS:
        slot(c, layer, 1, 0x985E80 if layer == 'GamePractice' else 0xA0C6D0)
    require(not sites(c, 0x985E80, 0x54CA20) and not sites(c, 0x985E80, 0xA0C6D0), 'distinct Practice v1')
    instructions(
        c,
        {
            0xA0CB64: 'mov dword ptr [ecx + 0x68], edx',
            0xA0CB67: 'cmp dword ptr [0x11b6aec], 0',
            0xA0CB6E: 'je 0xa0cc9c',
            0xA0CB8E: 'mov eax, dword ptr [edx + 0x5c]',
            0xA0CB9F: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA0CBB4: 'jne 0xa0cbd3',
            0xA0CBBB: 'call 0xa01000',
            0xA0CBC0: 'cmp eax, 2',
            0xA0CBC3: 'je 0xa0cbd3',
            0xA0CBC5: 'call 0x549960',
            0xA0CBCC: 'call 0x54ca20',
            0xA0CBD1: 'jmp 0xa0cbee',
            0xA0CBE4: 'mov dword ptr [ecx + 0xe20], 0',
            0xA0CBF4: 'mov eax, dword ptr [edx + 0x68]',
            0xA0CBF7: 'cmp dword ptr [eax + 0xc], 0',
            0xA0CBFB: 'jne 0xa0cc81',
            0xA0CC2C: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA0CC38: 'cmp dword ptr [ebp - 0xe8], 0',
            0xA0CC3F: 'je 0xa0cc9c',
            0xA0CC6C: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA0CC78: 'cmp dword ptr [ebp - 0xf0], 1',
            0xA0CC7F: 'je 0xa0cc9c',
            0xA0CC92: 'mov dword ptr [eax + 0xe20], 0',
            0xA2B80D: 'cmp dword ptr [0x11b6aec], 0',
            0xA2B814: 'jne 0xa2b81b',
            0xA2B816: 'jmp 0xa2bb86',
            0xA2B846: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA2B859: 'cmp eax, 1',
            0xA2B85C: 'je 0xa2b89e',
            0xA2B889: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA2B895: 'cmp dword ptr [ebp - 0x205c], 2',
            0xA2B89C: 'jne 0xa2b8a3',
            0xA2B89E: 'jmp 0xa2bb86',
            0xA2B8A8: 'call 0xa01000',
            0xA2B8AD: 'cmp eax, 2',
            0xA2B8B0: 'jne 0xa2b8b7',
            0xA2B8B2: 'jmp 0xa2bb86',
            0xA2B8E2: 'add ecx, 0x1278',
            0xA2B8EE: 'cmp dword ptr [edx + 0xc], 0',
            0xA2B8F2: 'jne 0xa2bb86',
            0xA2B8FF: 'call 0x54cc20',
            0xA2C4E7: 'mov eax, dword ptr [edx + 0x5c]',
            0xA2C52A: 'call 0xa3e120',
            0xA2C52F: 'mov word ptr [ebp - 0x2018], ax',
            0xA2C55A: 'push 2',
            0xA2C55C: 'lea eax, [ebp - 0x2018]',
            0xA2C56A: 'call 0xfe0cc4',
            0xA2C578: 'add edx, 2',
            0xA2C59B: 'push 0x1b7a',
            0xA2C5A0: 'call 0xc6e600',
            0x9A77D3: 'movsx ecx, word ptr [eax + 0x284c]',
            0x9A77DA: 'add ecx, dword ptr [ebp + 8]',
            0x9A77E3: 'mov word ptr [edx + 0x284c], cx',
            0x9A77F0: 'mov ecx, dword ptr [eax + 0x68]',
            0x9A77F3: 'cmp dword ptr [ecx + 0xc], 0x80',
            0x9A77FA: 'jne 0x9a78f1',
            0x9A782B: 'add eax, 0x1278',
            0x9A7836: 'cmp dword ptr [ecx + 0xc], 0',
            0x9A783A: 'je 0x9a7856',
            0x9A783F: 'cmp dword ptr [edx + 0xc], 0x10',
            0x9A7843: 'je 0x9a7856',
            0x9A7848: 'cmp dword ptr [eax + 0xc], 0x80',
            0x9A784F: 'je 0x9a7856',
            0x9A7851: 'jmp 0x9a78f1',
        },
    )
    witnesses(
        c,
        {
            814042: '+ 4728;',
            814088: '*(_DWORD *)(this + 104) = v21;',
            814089: 'dword_11B6AEC != 0',
            814091: '+ 6744) != 0',
            814092: 'sub_A01000(dword_11B5ED8) == 2',
            814094: '3616) = 0;',
            814099: 'sub_54CA20(v14);',
            814101: '+ 104) + 12) != 0',
            814102: '+ 4760) != 0',
            814103: '+ 4760) != 1',
            814105: '3616) = 0;',
            827317: 'dword_11B6AEC != 0',
            827318: '+ 6744) != 1',
            827319: '+ 4760) != 2',
            827320: 'sub_A01000(dword_11B5ED8) != 2',
            827323: '+ 4740) == 0',
            827326: 'sub_54CC20(v1);',
            827618: 'Src = sub_A3E120((_DWORD *)this);',
            827621: 'v5 = Src;',
            761532: '+ 10316) += Src;',
            761534: '+ 104) + 12) == 128',
            761538: '+ 12) == 128',
            761562: '++*(_WORD *)(this + 10318);',
            761588: '++*(_WORD *)(this + 10320);',
            761614: '++*(_WORD *)(this + 10322);',
            761638: '++*(_WORD *)(this + 10324);',
        },
    )


def gate(c, fn, pc):
    """All seven Game methods use the same 3 compares, not a mask and not a numeric interval."""
    code = c.asm(fn)
    i = next(i for i, (_, op, arg) in enumerate(code) if (op, arg) == ('add', 'ecx, 0x1278'))
    enter = code[i + 12][0]
    temp = 'dword ptr [ebp - 0xc]' if fn == 0xA2C380 else 'dword ptr [ebp - 8]'
    require(code[i + 1][1:] == ('mov', f'{temp}, ecx'), hx(fn))
    for j, (reg, value) in enumerate(zip(('edx', 'eax', 'ecx'), ('0', '0x10', '0x80'), strict=True)):
        a = i + 2 + 3 * j
        require(
            [s[1:] for s in code[a : a + 3]]
            == [
                ('mov', f'{reg}, {temp}'),
                ('cmp', f'dword ptr [{reg} + 0xc], {value}'),
                ('je', hex(enter)),
            ],
            f'{fn:X} F{value}',
        )
    _, jump, target = code[i + 11]
    require(jump == 'jmp' and enter < pc < int(target, 16), 'skip entire site')
    return code[i + 3][0]


def override(c, index, fn, pc):
    if index == 86:
        return 0x9A77F3, 0x9A77E3
    off = PRACTICE[index]
    instructions(
        c,
        {
            fn + 0x23: f'mov cx, word ptr [eax + {off:#x}]',
            fn + 0x2A: 'add cx, 1',
            fn + 0x34: f'mov word ptr [edx + {off:#x}], cx',
            fn + 0x55: 'mov eax, dword ptr [edx + 0x5c]',
            fn + 0x66: 'add ecx, 0x1278',
            fn + 0x72: 'cmp dword ptr [edx + 0xc], 0x80',
        },
    )
    _, op, arg = next(s for s in c.asm(fn) if s[0] == fn + 0x79)
    require(op == 'jne' and int(arg, 16) > pc, 'Practice F skip')
    return fn + 0x72, fn + 0x34


def dispatch(c, game, record):
    rows = table('層', 'v', '函式', '舊 H 形參', '先加 L+', 'ID', 'B', '呼叫', 'C 行')
    old = declarations()
    for layer in LAYERS:
        for index, (op, stem, main, _, alt) in SITES.items():
            changed = layer == 'GamePractice' and alt is not None
            fn = alt if changed else main
            vt = slot(c, layer, index, fn)
            calls = sites(c, fn, SEND)
            args = decl = offset = store = pc = width = line = cmp = None
            names = csv(sorted({d.name for d in old if d.direction == 'C2S' and d.op == op}))
            if stem:
                decl, args = game.method('SendTCPPacket_' + stem)
            if changed and index == 90:
                require(
                    not calls
                    and [ins for _, ins, _ in c.asm(fn)[:7]]
                    == ['push', 'mov', 'push', 'mov', 'mov', 'pop', 'ret'],
                    'Practice 90 stub',
                )
            else:
                (pc,) = calls
                tx = describe_write(c, pc, SEND)
                (line,) = (i for i in range(c.line[fn], c.stops[fn]) if f'sub_C6E600({op}, ' in c.lines[i])
                width = size(layer, index, 128)
                require((tx.op, tx.length, ida_length(c, fn, line)) == (op, width, width), 'record width')
                if changed:
                    cmp, store = override(c, index, fn, pc)
                    offset = PRACTICE[index]
                else:
                    cmp = gate(c, fn, pc)
            record(
                'play-sites',
                layer,
                index,
                hx(vt),
                hx(fn),
                hx(pc),
                line,
                op if pc else None,
                width,
                hx(cmp),
                offset,
                hx(store),
                names,
                stem,
                decl,
                args,
            )
            if layer != 'GamePlayGround':
                rows.append(
                    row(
                        layer,
                        index,
                        hx(fn),
                        f'{stem}({args}) H{decl}' if stem else '—',
                        offset or '—',
                        op if pc else '—',
                        width if pc else '—',
                        hx(pc) or '—',
                        line or '—',
                    )
                )
    return rows


def report(c, classes, record, check):
    verify(c)
    rows = dispatch(c, classes['L'], record)
    modes = table(
        'F',
        'K',
        '+6744',
        'Q',
        '6AEC',
        '原 E',
        '重設 T',
        '後 E',
        '可計次',
        '可彙總',
        'Game v89 B',
        'Practice v89 B',
    )
    for params in product(FS, (0, 1, 2, 3), (0, 1, 2), (0, 2), range(2), range(2)):
        f, k, extra, q, master, prior = params
        s = stage(*params)
        widths = [size(g, i, f) for g in ('Game', 'GamePractice') for i in (87, 89)]
        record('play-modes', *params, *map(int, s), *widths)
        if prior == 1 and (
            (k == 1 and not (q or extra) and (master or not f))
            or (not f and master and k == 0 and not (extra and q))
            or (not f and master and k >= 2 and not (extra or q))
        ):
            modes.append(row(*params, *map(int, s), *(v if v is not None else '—' for v in widths[1::2])))
    publish(
        'play-modes.md',
        [
            '# 先分層，再讀 7028 與 7034',
            '',
            '[跨版判讀](../legacy.md) · [舊名](legacy-ids.md) · [十四格](playdata.md) · [計次與彙總](play-totals.md) · [封阻](block-records.md) · [搶板](board-records.md) · [工具](../../tools/audit/play_modes.py)',
            '',
            '## 呼叫者已經進了這一槽',
            '',
            '`play-sites` 查三張實體虛表。GamePlayGround 在這七格都和 Game 相同，表中只列 Game 及 GamePractice。位址十六進位。B 是主線 `C6E600` 實參的資料長度，另與 C 的指標差交叉核。**0 是有呼叫、沒有資料，— 是沒有這個呼叫。**',
            *rows,
            '',
            '* Game 的七格都取 I+4740（F），**等於** 0、16 或 128 才走主送點。v89 過了才 `A2C52A` 取 AX，`A2C52F` 存、`A2C55A` 指定複製 2 B；回零也走這裡。沒有先看計次啟用位。',
            '* Practice 的 v87/88/89/91 各把自己的 WORD 加 1，再看 F 是否等於 128。v89 沒問十四格。v86 加引數低 16 位，再要求 `[L+104]+12` 為 128，才重查 I+4740 的三值門。v90 空返；v110 仍指向 Game。',
            '* 舊 `FSGameCommon.h` 第 444、453–457 行和 `PacketDef.h` 第 294–299 行都有這六個類別的 C2S 巨集，7030 留有 `ASIST` 和 `ASSIST`。表中 H 為舊 `FreeStyle.h` 方法**名稱候選**和形參個數，不以舊順序推 v 槽。H81753 的 `Catch` 不直接當作 7036；舊 7070 只見反方向。`play-sites` 按槽列出舊名；Practice 的 v90 仍保留該槽的對照名，台版呼叫欄則為空。',
            '* 舊 `SendTCPPacket_Block()` 沒參數，不足以決定台版實際長度。反過來，舊 `Shoot` 有三個參數，也不表示一次 `7014` 有三欄。這裡沒有把同一 v 的不同層當成兩次呼叫。',
            '',
            '## 計次可關，v89 仍可讀',
            '',
            '`play-modes` 橫向比較幾處**各自到達時**的條件，不要求來自同一局。I 取管理物件 v23；K=I+4760、+6744 是 byte、Q=`A01000(11B5ED8)`，6AEC=`11B6AEC`。S=`549960()` 已存在，E=S+3616；T 是 S+4 指到的表。假定各次讀值穩定，以下只就明示分支。',
            *modes,
            '',
            '1. Game／PlayGround v1=`A0C6D0`。L814089–814107：6AEC 關時略過這一區，**不是清 E**。開時，+6744 非零或 Q=2 直接清 E；否則 `A0CBCC` 呼 `54CA20` 清表、設 E。最後 F 非零或 K 不在 0/1 再清 E。`985E80` 是不同的 Practice v1，不套此推論。',
            '2. 「可計次」只表示 6AEC 與 E 同開，不代替各分支的人選、結果及 T 指標檢查。「可彙總」只表示若到 `A2B7F0` 可進 `54CC20`。後者看 +6744 **不等於 1**、K **不等於 2**，不是 v1 的條件，也不查 E。+6744=2、K=3 只用來分辨比較式。',
            '3. 最後兩欄另假定已到各層 v89，F 用同一輸入。不能反推 `BlockIn` 就會呼 v89，更不是已送達或已計入個人統計。',
        ],
        check,
    )
