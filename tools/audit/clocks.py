"""Host clock evidence: room settings, direct global stores and two bounded tick slices."""

import re
import struct
from collections import Counter, defaultdict
from typing import NamedTuple

import wire
from client import BASE, instructions, publish, require, row, single, table
from dispatch import walk

TABLES = {
    'clock-stores': 'global label fn pc width value Clines',
    'clock-ticks': 'case branch mode ball owner hold pending dt gameAcc shotAcc game shot elapsed nextGameAcc nextShotAcc nextGame nextShot nextElapsed calls endCheck',
}
SHOT = 0x1188620
PHASE = 0x11B6084
NORMAL = 0xA4A9B0
OTHER = 0xA57C60
GLOBALS = {
    SHOT: ('進攻秒數', 'dword', 84),
    0x11B6080: ('Host 標記', 'byte', 3),
    0x11B6081: ('待判', 'byte', 4),
    0x11B6082: ('延長標記', 'byte', 6),
    0x11B6083: ('8 秒啟用', 'byte', 4),
    PHASE: ('Host 階段', 'dword', 44),
    0x11B6088: ('場景／收尾', 'flt', 13),
    0x11B6094: ('8 秒累加', 'flt', 5),
    0x11B6670: ('一般比賽鐘', 'flt', 2),
    0x11B6674: ('一般進攻鐘', 'flt', 2),
    0x11B667C: ('另臂比賽鐘', 'flt', 2),
    0x11B6680: ('另臂進攻鐘', 'flt', 2),
}


def number(c, va, fmt='d'):
    return struct.unpack_from('<' + fmt, c.pe, va - BASE)[0]


def primary_reads(c, op, pc, handler, widths):
    mask = 1 << op
    calls, _ = walk(c, c.fn_at(pc), mask)
    require(calls.get((pc, handler, 1)) == mask, f'selector {op}/{pc:X}')
    copies = wire.reads(c, handler, 1)
    require([w for _, w in copies] == list(map(str, widths)), f'{handler:X} reads')
    return [v for v, _ in copies]


def verify_setup(c):
    primary_reads(c, 8725, 0x5ED5EC, 0x5EE440, [1])
    primary_reads(c, 8727, 0x5ED602, 0x5EE6F0, [1, 4])
    vt = c.vt['CLogicLayer_Host']
    require([c.u32(vt + 4 * n) for n in (1, 2, 3)] == [0xA452F0, 0xA45B60, 0xA48EB0], 'Host slots')
    instructions(
        c,
        {
            0x5EE46C: 'add ecx, 0x1278',
            0x5EE496: 'movzx eax, byte ptr [ebp - 5]',
            0x5EE49D: 'mov dword ptr [ecx + 0x244], eax',
            0x5EE4AB: 'mov edx, dword ptr [eax + 0x7c]',
            0x5EE72A: 'add ecx, 0x1278',
            0x5EE772: 'cmp dword ptr [eax + 0x244], 0',
            0x5EE782: 'mov dword ptr [edx + 0x248], ecx',
            0x5EE78E: 'mov dword ptr [eax + 0x24c], ecx',
            0x5EE799: 'cmp dword ptr [edx + 0x244], 1',
            0x5EE7A9: 'mov dword ptr [ecx + 0x250], eax',
            0x5EE7B5: 'mov dword ptr [edx + 0x254], eax',
            0x5EE7BE: 'cdq',
            0x5EE7BF: 'sub eax, edx',
            0x5EE7C1: 'sar eax, 1',
            0x5EE7C6: 'mov dword ptr [ecx + 0x258], eax',
            0xA44FCF: 'add ecx, 0x118',
            0xA44FD5: 'call 0x47f9d0',
            0xA451A5: 'mov dword ptr [eax + 0x104], 0',
            0xA453CA: 'mov dword ptr [ecx + 0xc8], 1',
            0xA4542D: 'mov dword ptr [edx + 0x108], 0',
            0xA45479: 'add ecx, 0x1278',
            0xA45485: 'mov eax, dword ptr [edx + 0x1298]',
            0xA4553D: 'jne 0xa45a8b',
            0xA457A5: 'je 0xa45983',
            0xA457AE: 'cmp dword ptr [eax + 0xc], 0x80',
            0xA457B5: 'je 0xa45983',
            0xA45986: 'cmp dword ptr [ecx + 0x244], 0',
            0xA4598F: 'cmp dword ptr [ebp - 0xc], 2',
            0xA45998: 'mov eax, dword ptr [edx + 0x24c]',
            0xA4599E: 'cdq',
            0xA4599F: 'sub eax, edx',
            0xA459A1: 'sar eax, 1',
            0xA459A6: 'mov dword ptr [ecx + 0xc0], eax',
            0xA459BA: 'mov dword ptr [edx + 0xc0], ecx',
            0xA459CF: 'cmp dword ptr [edx + 0x244], 1',
            0xA459E4: 'mov edx, dword ptr [ecx + 0x258]',
            0xA459EA: 'mov dword ptr [eax + 0x110], edx',
            0xA459F6: 'mov edx, dword ptr [ecx + 0x254]',
            0xA459FC: 'mov dword ptr [eax + 0x10c], edx',
            0xA45A0E: 'mov dword ptr [eax + 0x108], edx',
            0xA45A21: 'mov dword ptr [eax + 0xc0], 0',
            0xA45A30: 'mov dword ptr [ecx + 0xc0], 0xb4',
        },
    )
    require(c.xrefs({0xA58700})[0xA58700] == [0x99EFE1], 'alternate setup')


def store_value(c, code, i, addr):
    """Decode only observed whole-scalar stores. Reject untraced register sources."""
    pc, op, arg = code[i]
    name = GLOBALS[addr][1]
    size = 'byte' if name == 'byte' else 'dword'
    dest = f'{size} ptr [{addr:#x}]'
    if name == 'flt':
        require((op, arg) == ('fstp', dest) and i, f'float store {pc:X}')
        prior, src = code[i - 1][1:]
        if prior == 'fldz':
            return '0.0'
        if prior == 'fld' and (m := re.fullmatch(r'dword ptr \[(0x\w+)\]', src)):
            return str(number(c, int(m[1], 0), 'f'))
        if (prior, src) == ('call', '0x5d8ae0'):
            return '5D8AE0'
        require(i >= 2 and code[i - 2][1:] == ('fld', dest), f'clock load {pc:X}')
        if prior == 'fsub' and src.startswith('qword ptr ['):
            require(number(c, int(src[11:-1], 0)) == 1, 'scene decrement')
            return '-1.0'
        require(prior in ('fadd', 'fsub') and src == 'dword ptr [ebp + 8]', f'float update {pc:X}')
        return '+dt' if prior == 'fadd' else '-dt'
    dst, _, src = arg.partition(', ')
    require(op == 'mov' and dst == dest, f'direct store {pc:X}')
    if src.startswith('e'):
        require(
            addr == SHOT
            and i >= 2
            and code[i - 2][1:] == ('mov', f'{src}, {dest}')
            and code[i - 1][1:] == ('sub', f'{src}, 1'),
            f'shot countdown {pc:X}',
        )
        return '--'
    return str(int(src, 0))


def assignments(c, fn, addr):
    """Candidates by value within a function; PE may duplicate a merged C exit or reverse arm order."""
    token = f'{GLOBALS[addr][1]}_{addr:X}'
    result = defaultdict(list)
    for i in range(c.line[fn] + 2, c.stops[fn]):
        line = c.lines[i]
        if '--' + token in line:
            result['--'].append(i)
        elif token + ' = ' in line:
            expr = line.split(token + ' = ')[1].rstrip(';')
            if addr == PHASE and '& 0x20) == 0' in expr:
                result['0'].append(i)
                result['1'].append(i)
                continue
            if expr.startswith('sub_5D8AE0('):
                expr = '5D8AE0'
            elif expr.startswith(token):
                _, sign, right = expr.split(' ', 2)
                require(right in ('1.0', '*(float *)&a2', 'a2'), f'clock RHS {i}')
                expr = sign + ('1.0' if right == '1.0' else 'dt')
            result[expr].append(i)
    return result


def stores(c, addr):
    # Literal search only narrows the disassemblies. No assumption about arbitrary bytes being opcodes.
    start, stop = c.text
    hits = re.finditer(re.escape(struct.pack('<I', addr)), c.pe[start:stop])
    fns = sorted({c.fn_at(BASE + start + m.start()) for m in hits})
    for fn in fns:
        code = c.asm(fn)
        candidates = assignments(c, fn, addr)
        seen = set()
        for i, (pc, op, arg) in enumerate(code):
            if op in ('mov', 'fstp') and arg.partition(', ')[0].endswith(f' ptr [{addr:#x}]'):
                value = store_value(c, code, i, addr)
                require(value in candidates, f'{addr:X} C value at {pc:X}')
                seen.add(value)
                yield fn, pc, value, candidates[value]
        require(seen == candidates.keys(), f'{fn:X} C/PE store values {addr:X}')


def index(c, record):
    lines = table('VA', '用途', 'PE 寫點', '所在函式數', '各寫值／操作 × 點數')
    for addr, (label, kind, total) in GLOBALS.items():
        sites = list(stores(c, addr))
        require(len(sites) == total, f'global {addr:X}')
        values = Counter(s[2] for s in sites)
        for fn, pc, val, matches in sites:
            record(
                'clock-stores',
                f'{addr:X}',
                label,
                f'{fn:X}',
                f'{pc:X}',
                1 if kind == 'byte' else 4,
                val,
                ','.join(map(str, matches)),
            )
        lines.append(
            row(
                f'{addr:X}',
                label,
                total,
                len({s[0] for s in sites}),
                '、'.join(f'{v} × {n}' for v, n in values.items()),
            )
        )
    return lines


def verify_tick(c):
    instructions(
        c,
        {
            0xA4A16A: 'cmp dword ptr [0x11b6084], 1',
            0xA4A180: 'call 0xa4a9b0',
            0xA4AA13: 'cmp dword ptr [0x11b6c74], 0',
            0xA4AA1A: 'jne 0xa4b1cf',
            0xA4AA23: 'cmp dword ptr [edx + 0xc], 0',
            0xA4AA27: 'jne 0xa4b1cf',
            0xA4B1D5: 'and ecx, 0x24',
            0xA4B1DD: 'cmp dword ptr [edx + 0xc], 0x80',
            0xA4B1F3: 'call 0xa57c60',
            0xA4ACD9: 'cmp dword ptr [ecx + 0x610], 1',
            0xA4ACE8: 'cmp dword ptr [edx + 0x610], 4',
            0xA4ACF7: 'cmp dword ptr [eax + 0x610], 2',
            0xA4AD0A: 'cmp dword ptr [ecx + 0x61c], 0',
            0xA4AD47: 'cmp dword ptr [edx + 0xb8], 0',
            0xA4AD4E: 'jne 0xa4ad6f',
            0xA4AD6A: 'call 0xa59050',
            0xA4AD6F: 'cmp dword ptr [0x1188620], 0',
            0xA4AD76: 'jg 0xa4aeb1',
            0xA4ADB9: 'movzx eax, byte ptr [0x11b6049]',
            0xA4ADC0: 'test eax, eax',
            0xA4ADC2: 'je 0xa4ae50',
            0xA4ADED: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA4ADF9: 'cmp dword ptr [ebp - 0x4068], 2',
            0xA4AE00: 'jne 0xa4ae29',
            0xA4AE02: 'mov dword ptr [0x1188620], 0x18',
            0xA4AE1C: 'call 0x580ba0',
            0xA4AE27: 'jmp 0xa4ae4e',
            0xA4AE29: 'mov dword ptr [0x1188620], 0x14',
            0xA4AE43: 'call 0x580c20',
            0xA4AE4E: 'jmp 0xa4ae75',
            0xA4AE60: 'call 0x580c20',
            0xA4AE6B: 'mov dword ptr [0x1188620], 0x14',
            0xA4AE7F: 'mov dword ptr [0x11b6084], 7',
            0xA4AE8F: 'call 0xa479d0',
            0xA4AE9B: 'je 0xa4aeb1',
            0xA4AEAB: 'mov dword ptr [eax + 0x61c], edx',
            0xA4B0FB: 'mov dword ptr [edx + 0x104], ecx',
            0xA4B107: 'cmp dword ptr [eax + 0x108], 0',
            0xA4B10E: 'jne 0xa4b166',
            0xA4B11C: 'sub edx, 1',
            0xA4B125: 'mov dword ptr [eax + 0xc0], edx',
            0xA4B131: 'cmp dword ptr [ecx + 0xc0], 5',
            0xA4B146: 'cmp eax, dword ptr [0x1188620]',
            0xA4B14C: 'jg 0xa4b166',
            0xA4B161: 'call 0xa477e0',
            0xA4B16C: 'call 0xa590b0',
            0xA4B184: 'call 0xa59110',
            0xA4B18F: 'cmp dword ptr [edx + 0x108], 0',
            0xA4B19E: 'cmp dword ptr [eax + 0xc0], 0',
            0xA4B1AD: 'mov dword ptr [ecx + 0xc0], 0',
            0xA4B1B7: 'movzx edx, byte ptr [0x11b6081]',
            0xA4B1C8: 'call 0xa59150',
            0xA57C6C: 'cmp dword ptr [eax + 0x610], 1',
            0xA57C78: 'cmp dword ptr [ecx + 0x610], 4',
            0xA57CBE: 'cmp dword ptr [0x1188620], 5',
            0xA57CD6: 'jge 0xa57ce7',
            0xA57CE2: 'call 0xa477e0',
            0xA57D2D: 'call 0xa479d0',
            0xA57DBD: 'mov dword ptr [edx + 0xc0], ecx',
            0xA57DD2: 'mov dword ptr [edx + 0x104], ecx',
            0xA57DED: 'call 0xa476a0',
            0xA57DFF: 'call 0xa59110',
            0xA57E07: 'cmp dword ptr [ecx + 0xc0], 5',
            0xA57E1E: 'jl 0xa57e32',
            0xA57E2D: 'call 0xa477e0',
            0xA57E45: 'mov dword ptr [ecx + 0xc0], 0',
            0xA57E4F: 'movzx edx, byte ptr [0x11b6081]',
            0xA59060: 'cmp dword ptr [ebp + 8], 5',
            0xA59064: 'jg 0xa59093',
            0xA59069: 'cmp dword ptr [eax + 0x108], 0',
            0xA59070: 'jne 0xa59080',
            0xA59078: 'cmp edx, dword ptr [ecx + 0xc0]',
            0xA5907E: 'jl 0xa5908c',
            0xA59083: 'cmp dword ptr [eax + 0x108], 1',
            0xA5908A: 'jne 0xa59093',
            0xA590A0: 'call 0xa477e0',
            0xA590CF: 'mov edx, dword ptr [ecx + 0xc0]',
            0xA590E9: 'mov edx, dword ptr [ecx + 0x104]',
            0xA590F9: 'call 0xa476a0',
            0xA59124: 'mov ecx, 5',
            0xA59129: 'idiv ecx',
            0xA5912D: 'jne 0xa5913b',
            0xA59136: 'call 0xa48ca0',
        },
    )
    require(number(c, 0x111E330) == 1.0, 'one second')
    # x87 test C3|C0; JNE skips the step for equal, less or unordered.
    for fn, va in ((NORMAL, 0xA4AD2C), (NORMAL, 0xA4B0CD), (OTHER, 0xA57C9A), (OTHER, 0xA57D9D)):
        code = c.asm(fn)
        i = next(i for i, ins in enumerate(code) if ins[0] == va)
        require(
            [item[1:] for item in code[i : i + 3]]
            == [('fcomp', 'qword ptr [0x111e330]'), ('fnstsw', 'ax'), ('test', 'ah, 0x41')]
            and code[i + 3][1] == 'jne'
            and int(code[i + 3][2], 0) > va,
            f'one-step gate {va:X}',
        )


def accumulate(acc, dt):
    total = single(single(acc) + single(dt))
    return (0.0, True) if total > 1 else (total, False)


class Tick(NamedTuple):
    branch: int = NORMAL
    mode: int = 0  # H+264
    ball: int = 1
    owner: int = 1
    hold: int = 0
    pending: int = 0
    dt: float = 0.25
    game_acc: float = 0.875
    shot_acc: float = 0.875
    game: int = 6
    shot: int = 6
    elapsed: int = 4


def clocks(t):
    """One slice before the end decision. No 3s/8s checks, outside writes or callbacks. Assume M=1."""
    require(t.branch in (NORMAL, OTHER) and t.mode in (0, 1), 'clock example')
    normal = t.branch == NORMAL
    down = not normal or t.mode == 0
    game, shot, elapsed, acc = t.game, t.shot, t.elapsed, t.shot_acc
    calls = []
    enabled = t.ball in (1, 2, 4) and t.owner != 0 if normal else t.ball in (1, 4)
    if enabled:
        acc, step = accumulate(acc, t.dt)
        if step and not (normal and t.hold):
            shot -= 1
            if shot <= 5 and (not down or shot < game):
                calls.append(f'6605({shot})')
        if shot <= 0:
            shot = 20
            calls.append('6606')
    game_acc, step = accumulate(t.game_acc, t.dt)
    if step:
        elapsed += 1
        game -= int(down)
        warn = down and game <= 5 and game <= shot
        if normal and warn:
            calls.append(f'6605({game})')
        calls.append(f'6604({game if down else elapsed})')
        if elapsed % 5 == 0:
            calls.append(f'7067({elapsed})')
        if not normal and warn:
            calls.append(f'6605({game})')
    end = down and game <= 0
    return game_acc, acc, 0 if end else game, shot, elapsed, tuple(calls), end and not t.pending


def examples(record):
    lines = table('條件變更', '比賽／進攻（前）', '比賽／進攻（後）', '依呼叫先後，括號為值', '到結束判斷？')
    for name, t in (
        ('一般', Tick()),
        ('另臂', Tick(OTHER)),
        ('剛好 1.0', Tick(dt=0.125)),
        ('大步', Tick(dt=2.25)),
        ('進攻較短', Tick(game=7)),
        ('比賽較短', Tick(shot=7)),
        ('進攻還沒跳', Tick(shot_acc=0.25)),
        ('無持有人碼', Tick(owner=0)),
        ('狀態 2', Tick(ball=2)),
        ('另臂狀態 2', Tick(OTHER, ball=2)),
        ('目標分', Tick(mode=1, game=0)),
        ('另臂且 K=1', Tick(OTHER, mode=1, game=0)),
        ('兩鐘 1', Tick(game=1, shot=1)),
        ('待判', Tick(game=1, shot=1, pending=1, hold=1)),
        ('已 0 仍待判', Tick(game=0, shot=1, pending=1, hold=1)),
        ('未跳但已 0', Tick(dt=0, game=0)),
    ):
        ga, sa, game, shot, elapsed, calls, end = clocks(t)
        order = ' → '.join(calls)
        record('clock-ticks', name, f'{t.branch:X}', *t[1:], ga, sa, game, shot, elapsed, order, int(end))
        lines.append(row(name, f'{t.game}/{t.shot}', f'{game}/{shot}', order or '—', '是' if end else '否'))
    return lines


def report(c, record, check):
    verify_setup(c)
    verify_tick(c)
    publish(
        'clocks.md',
        [
            '# 比賽鐘、進攻鐘和最後五秒',
            '',
            '[從比賽讀秒到 Result](../match.md) · [階段與延長](periods.md) · [發球與違例](restarts.md) · [畫面](clock-hud.md)',
            '',
            '## 設定到 Host',
            '',
            (
                '`H` 是 Host，`R` 是共用資料物件 `+4728` 起的區段，`F=R+12`、`M=R+32`（即物件 `+4760`）。'
                '下文以位移標值，`M=2` 有全場畫面和兩節路徑。`K=H+264` 是 Host 取用的制式；不是每幀重讀 `R+580`。'
            ),
            *table('來源', '條件／讀點', '寫入或使用'),
            row('Common 8725', '5ED5EC → 5EE440，5EE485 讀 1 B', '零延伸 → R+580；另有 8724 一個 byte 的送點'),
            row(
                'Common 8727',
                '5ED602 → 5EE6F0，5EE743/5EE75E 讀 1、4 B',
                'R+580=0 → +584、+588；=1 → +592、+596，+600=後值/2。另有 8726 送點',
            ),
            row(
                'A44F60 建構',
                'A44FCF → 47F9D0，L838332–838377',
                'H+280 內嵌球；H+192、+260 起值 0，+204=3.0，進攻鐘 20',
            ),
            row(
                'A452F0 v1',
                'L838468–838496',
                'H+200=1、K=0、H+184=0；M=2 先寫 H+192=180。11B6C74 非零跳過後段配置',
            ),
            row(
                '同上後段', 'F=0 或 128，R+580=0，L838553–838578', 'H+192 ← R+588；M=2 取其一半，帶符號向零截斷'
            ),
            row(
                '同上後段',
                'F=0 或 128，R+580=1',
                'K=1，H+192=0，+268 ← R+596；M=2 再取 +272 ← R+600。其他制式值只見 180 回退，K 仍為 0',
            ),
            row(
                '同上後段',
                'F 另一臂，L838581–838626',
                '例 0x104/0x120 → 180、0x204/0x220 → 240、0x404/0x420 → 300；不是所有 F 都改秒數',
            ),
            row('同上後段', 'L838627–838634', '主客分清零，進攻鐘 M=2 給 24，否則 20'),
            row(
                '另見 A58700',
                '99E700 → 99EFE1，L845792–845897',
                'F=0 時另按 R+24 的 2/3、4、6 給 180、240、300，進攻鐘寫 20。不要套用 v1 全表',
            ),
            '',
            '以上為各自可見的取值路徑，不要求 8725、8727 依序出現。房內欄位也可能從別處載入。',
            '',
            '## v3 的階段 1',
            '',
            (
                '`A48EB0` 在 `A4A180` 呼叫 `A4A9B0`。H+1552、+1564、+1622 分別對到**內嵌球**的 +1272（狀態）、+1284（人碼）、+1342。'
                '下表只比較一般與另一臂；不把它們等同於 Game／Practice 兩個分派器。'
            ),
            *table('檢查', '一般 A4A9B0（L840610–840750）', '另臂 A57C60（L845492–845544）'),
            row('入口', '11B6C74=0 且 F=0', '不走一般，且（F & 0x24 非零或 F=128）；其餘不進這兩段'),
            row(
                '進攻秒數 S=1188620',
                '狀態 1/4/2 且人碼非零；累加器過門後先歸零，H+184=0 才減 S',
                '只看狀態 1/4，沒有這兩道額外檢查',
            ),
            row(
                '進攻提示 6605(S)',
                '減後 S≤5 才查制式：K=0 還要 S<G，K=1 直接通過，見 A59050',
                '減後 S≤5 且 S<G',
            ),
            row(
                'S≤0',
                '進攻臂內另查，不需剛減過；重設 20 或 24、階段 7、6606、視人選改 H+1564',
                '重設 20、階段 7、6606；人碼 0 有用 1 查找的路徑',
            ),
            row(
                '比賽 G=H+192、經過 E=H+260',
                '過門 ++E；僅 K=0 時 --G、查 G≤5 且 G≤S 發 6605(G)',
                '過門 --G、++E，沒有 K 條件；G 提示在 6604、7067 之後',
            ),
            row(
                '更新 6604(i)',
                'A590B0：K=0 用 G，K=1 用 E，其他 0；6600/6601/6602 另見同選法 A58FF0',
                '直接使用 G',
            ),
            row('主線 7067(E)', 'A59110：E 除 5 餘數為 0 → A48CA0', '同；E 是計數，不是牆鐘秒數'),
            row(
                '尾端檢查',
                'K=0 且 G≤0 → G=0；11B6081 為零才進 A59150',
                'G≤0 → G=0；11B6081 為零才做本函式內的判斷',
            ),
            '',
            (
                '兩臂各有兩個獨立 float 累加器。寫回 binary32 後 `fcomp 1.0 / fnstsw ax / test ah,41h / jne`；'
                '嚴格大於才走一步，歸零而非減 1，沒有補跑迴圈。比賽鐘的歸零／結束檢查**在過門區塊外**；6604 甚至可能先取到負數。'
            ),
            '',
            '即使 M=2，**進攻到期後也未必重設為 24**。一般臂 L840670–840696 在 `A4ADB9` 先查 byte `11B6049`。非零且 M=2 才寫 24、以 `580BA0` 選人；其餘兩路都寫 20、以 `580C20` 選人。`A4AE8F` 先呼叫 6606 建構函式，有人選才在 `A4AEAB` 更新 H+1564。這個順序與[得分後](restarts.md#6702-的兩次人選)不同。',
            '',
            '## 單次呼叫的條件算例',
            '',
            (
                '每列獨立。固定 `M=1`，不觸發 3／8 秒、其他外部寫入或回呼；預設一般 `K=0`、球 1、人碼 1、H+184 和 11B6081 皆 0、'
                '兩累加器各 0.875、Δ=0.25、E=4。剛好列 Δ=0.125；大步 2.25；進攻還沒跳列其累加器為 0.25。只列到結束判斷前，不含其寫入。'
            ),
            *examples(record),
            '',
            (
                '「兩鐘 1」列兩次 6605 來自**不同**檢查。先比舊 G，再比已重設的 S；不是每輪只取一次 `min(G,S)`。'
                '即使中途已寫階段 7，後段仍可能改成 11 或 12。這些是直接呼叫順序，不是網路到達順序。'
            ),
            '',
            '## 全檔的定址寫點',
            '',
            (
                '分別用 12 個絕對位址的 little-endian bytes 縮小範圍；由索引函式起頭解碼，只收目的運算元精確相符的 `mov`／`fstp`，'
                '反查同函式同操作的 C 行候選集。含角色而非只算 Host；不含間接、別名、重疊或初始化資料。C 合併的共用出口可能有多個實體寫點。'
            ),
            *index(c, record),
            '',
            (
                '`clock-stores.tsv` 的 `--` 是讀、減 1、存回；`±dt` 是加／減呼叫參數。`clock-ticks.tsv` 含各例前後狀態。'
                '工具：[clocks.py](../../tools/audit/clocks.py)。'
            ),
        ],
        check,
    )
