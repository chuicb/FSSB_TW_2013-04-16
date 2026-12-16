"""Trace +44 into the tag pair, not the actor at +40. Split matching, parent update and draw calls."""

from itertools import product
from typing import NamedTuple

from assist_probe import display
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_probe import document
from gauge_relay import Roster
from lobby_ui import screen
from opening_probe import census
from passing_probe import hx

TABLES = {
    'gauge-flags': 'fn case pc line member value',
    'gauge-tags': 'enabled mode grade G256 state9 render1764 render1765 active image parentIn v73 ABFD70 parentOut v75 ABFFB0 withGrade',
    'gauge-names': 'step layer id key value P20 name1 name2 A24 A36 grade1 grade2 text',
}

# Examples of byte writes in the render object or its base, not a closed set of writers.
WRITES = (
    (0xB8F3F0, '基底', 0xB8F4BF, 994104, 1764, 0),
    (0xB8F3F0, '基底', 0xB8F4C9, 994105, 1765, 1),
    (0x917350, '掛角', 0x91739A, 696939, 1764, 1),
    (0x57ADB0, '7', 0x57AE67, 278596, 1764, 0),
    (0x57ADB0, '8', 0x57AE7C, 278599, 1764, 1),
    (0xA6A040, '另臂', 0xA6B451, 855595, 1764, 0),
    (0xA6A040, '後段', 0xA6B553, 855614, 1765, 1),
    (0xA6B700, '尾', 0xA6BCDC, 855834, 1765, 1),
    (0xA6B700, '尾', 0xA6BCF5, 855835, 1764, 0),
    (0xA6D750, '找到', 0xA6D864, 856602, 1765, 0),
)


class Draw(NamedTuple):
    step: bool
    position: bool
    parent: bool
    render: bool
    call: bool
    grade: bool


def draw(enabled, mode, grade, blocked, state9, first, second, *, parent=True):
    """One valid pair. G.v50 reaches the v73 check; then separately supply v75. No intervening changes."""
    require(mode in range(4) and grade in range(4), 'tag sample')
    enter = enabled or mode != 0
    step = not blocked
    position = step and enter and first and second
    if step and enter:
        parent = position
    render = not blocked and not state9
    call = render and enter and parent
    return Draw(step, position, parent, render, call, call and grade != 0)


def match(grades, names, query, value):
    """Given the actual comparison strings. Null is a skipped comparison, not a request to clear."""
    return tuple(value if s is not None and s == query else old for s, old in zip(names, grades, strict=True))


def verify(c):
    screen(c, 5, 'Game', {41: 0x6894B0, 50: 0x68FC20, 73: 0x6917C0, 75: 0x68F210})
    census(
        c,
        {
            0xAC5E20: (0x68DD9A, 0x68DDC5, 0xAA13A4, 0xAAFDD9),
            0xABF220: (0xAC6013,),
            0xAC0300: (0xABFB60, 0xAC5E0B),
            0x57ADB0: (),
        },
    )
    require(tuple(c.u32(0x57AEA8 + 4 * i) for i in (7, 8)) == (0x57AE5B, 0x57AE70), 'flag jump table')
    instructions(
        c,
        {
            0x916F1B: 'call 0x903e20',
            0x903E4B: 'call 0xb8f3f0',
            0xA12E8C: 'mov eax, dword ptr [edx + 0x28]',
            0xA12E9A: 'mov ecx, dword ptr [edx + 0x2c]',
            0xA12E9D: 'call 0x917350',
            0x9173B9: 'mov dword ptr [eax + 0x1ad4], ecx',
            0x57AE0C: 'cmp dword ptr [ebp - 0x24], 8',
            0x57AE10: 'ja 0x57ae83',
            0x57AE15: 'jmp dword ptr [eax*4 + 0x57aea8]',
            0x57AE5E: 'mov edx, dword ptr [ecx + 0x2c]',
            0x57AE73: 'mov edx, dword ptr [ecx + 0x2c]',
            0xA6B442: 'mov edx, dword ptr [ecx + 0x2c]',
            0xA6B544: 'mov eax, dword ptr [edx + 0x2c]',
            0xA6BCCD: 'mov eax, dword ptr [edx + 0x2c]',
            0xA6BCE6: 'mov eax, dword ptr [edx + 0x2c]',
            0xA6D7F9: 'call 0x57b2b0',
            0xA6D85B: 'mov eax, dword ptr [edx + 0x2c]',
            0x68A302: 'call 0x582f20',
            0x68A309: 'call 0xac5d20',
            0xAC5D45: 'call 0xac6360',
            0x68A314: 'call 0x68dc70',
            0x68DCB0: 'call 0x57b3c0',
            0x68DCC1: 'call 0x57b3e0',
            0x68DCD6: 'mov ecx, dword ptr [eax + 0x14]',
            0x68DCFD: 'call 0x5a8980',
            0x68DD05: 'cmp dword ptr [ebp - 0x1c], 0',
            0x68DD09: 'je 0x68dd11',
            0x68DD11: 'jmp 0x68dcba',
            0x68DD6D: 'call 0x5815a0',
            0x68DD77: 'je 0x68dda1',
            0x68DD7C: 'mov ecx, dword ptr [eax + 0x14]',
            0x68DD87: 'mov eax, dword ptr [edx + 0x2c]',
            0x68DD9A: 'call 0xac5e20',
            0x68DDA4: 'mov ecx, dword ptr [eax + 0x14]',
            0x68DDAF: 'mov eax, dword ptr [edx + 0x2c]',
            0x68DDB6: 'add ecx, 7',
            0x68DDC5: 'call 0xac5e20',
            0x68DDEE: 'mov edx, dword ptr [ecx + 0x12a8]',
            0x68DDFC: 'call 0xac6480',
            0xAC5E4E: 'cmp dword ptr [ebp + 0x10], 0',
            0xAC5ED7: 'mov eax, dword ptr [edx + 4]',
            0xAC5EE0: 'cmp ecx, dword ptr [ebp + 0x10]',
            0xAC5F0A: 'call 0xabfbe0',
            0xAC5FDC: 'mov dword ptr [ecx], edx',
            0xAC5FE7: 'mov edx, dword ptr [ebp + 0x10]',
            0xAC5FEA: 'mov dword ptr [ecx + 4], edx',
            0xAC603C: 'call 0xac6890',
            0xAC648F: 'mov dword ptr [eax + 0x1c], ecx',
            0xAC6517: 'call 0xabfc40',
            0xABFC4D: 'push 1',
            0xABFC52: 'mov ecx, dword ptr [eax + 4]',
            0xABFC64: 'push 0',
            0xABFC79: 'push 0',
            0xABFC99: 'push 1',
            0xABFCAE: 'push 1',
            0xABFCC3: 'push 1',
            0xABFCE3: 'push 1',
            0xABFCF8: 'push 0',
            0xABFD0D: 'push 1',
            0xABFD2A: 'push 1',
            0xABFD3F: 'push 1',
            0xABFD54: 'push 0',
            0xA278DC: 'call 0x57b2b0',
            0xA278E7: 'cmp dword ptr [ebp - 0x6108], 0',
            0xA278EE: 'je 0xa27919',
            0xA278F6: 'mov ecx, dword ptr [eax + 0x14]',
            0xA27914: 'call 0xac5d50',
            0xAC5DD4: 'call 0xac02c0',
            0xAC02E2: 'push 0x20',
            0xAC02EF: 'call 0xc44270',
            0xAC5DEA: 'call 0xfe0dc6',
            0xAC5DF4: 'jne 0xac5e10',
            0xAC5E10: 'jmp 0xac5d77',
            0xAC0307: 'cmp dword ptr [ebp + 8], 0',
            0xAC030B: 'jne 0xac0326',
            0xAC030D: 'push 0',
            0xAC0312: 'mov ecx, dword ptr [eax + 0x10]',
            0xAC0322: 'call eax',
            0xAC0326: 'push 1',
            0xAC032B: 'mov edx, dword ptr [ecx + 0x10]',
            0xAC0339: 'call eax',
            0xAC033E: 'sub ecx, 1',
            0xAC0345: 'mov ecx, dword ptr [edx + 0x10]',
            0xAC0348: 'call 0xc407f0',
            0x690108: 'movzx ecx, byte ptr [eax + 0x100]',
            0x690111: 'jne 0x69014d',
            0x690128: 'mov edx, dword ptr [eax + 0x124]',
            0x69012E: 'call edx',
            0x6917E4: 'call 0xac6530',
            0xAC6539: 'call 0x549ca0',
            0xAC6544: 'mov ecx, dword ptr [eax + 4]',
            0xAC654E: 'jne 0xac657e',
            0xAC6563: 'cmp edx, dword ptr [ecx + 4]',
            0xAC6566: 'sete al',
            0xAC656E: 'jne 0xac6579',
            0xAC6573: 'cmp dword ptr [edx + 0x1c], 0',
            0xAC6577: 'jne 0xac657e',
            0xAC6579: 'jmp 0xac6701',
            0xAC65CB: 'mov edx, dword ptr [ecx + 4]',
            0xAC65E6: 'mov edx, dword ptr [ecx]',
            0xAC65EF: 'je 0xac66e7',
            0xAC65F9: 'je 0xac66e7',
            0xAC6602: 'mov cl, byte ptr [eax + 0x6e4]',
            0xAC6611: 'je 0xac66b7',
            0xAC661A: 'mov cl, byte ptr [eax + 0x6e5]',
            0xAC6629: 'je 0xac66b7',
            0xAC6635: 'mov edx, dword ptr [ecx + 0x44]',
            0xAC6649: 'push 1',
            0xAC6659: 'mov eax, dword ptr [edx + 0x24]',
            0xAC667B: 'add ecx, 0xc',
            0xAC6692: 'add edx, 0x14',
            0xAC66B0: 'call 0xabfd70',
            0xAC66BD: 'mov eax, dword ptr [edx + 0x44]',
            0xAC66D1: 'xor eax, eax',
            0xAC66D3: 'push eax',
            0xAC66E2: 'mov eax, dword ptr [edx + 0x24]',
            0xAC66E5: 'call eax',
            0xABFDD4: 'call 0xb58d70',
            0xABFEFC: 'call 0x578280',
            0xABFF24: 'mov eax, dword ptr [edx + 0x70]',
            0xABFF47: 'call 0x578280',
            0xABFF93: 'mov eax, dword ptr [edx + 0x70]',
            0x68F21C: 'movzx ecx, byte ptr [eax + 0x100]',
            0x68F225: 'jne 0x68f261',
            0x68F23B: 'mov edx, dword ptr [eax + 0x38]',
            0x68F246: 'mov ecx, dword ptr [eax + 0x25a8]',
            0x68F24F: 'cmp dword ptr [ebp - 8], 9',
            0x68F253: 'je 0x68f261',
            0x68F25C: 'call 0xac6710',
            0xAC6719: 'call 0x549ca0',
            0xAC6724: 'mov ecx, dword ptr [eax + 4]',
            0xAC672E: 'jne 0xac675e',
            0xAC6743: 'cmp edx, dword ptr [ecx + 4]',
            0xAC6746: 'sete al',
            0xAC674E: 'jne 0xac6759',
            0xAC6753: 'cmp dword ptr [edx + 0x1c], 0',
            0xAC6757: 'jne 0xac675e',
            0xAC6759: 'jmp 0xac6812',
            0xAC67F1: 'mov eax, dword ptr [edx + 0x44]',
            0xAC6803: 'je 0xac680d',
            0xAC6808: 'call 0xabffb0',
            0xABFFF6: 'mov eax, dword ptr [edx + 0x2c]',
        },
    )
    witnesses(
        c,
        {
            408452: 'AC5D20',
            408453: '68DC70',
            409397: '5A8980',
            409408: 'v6, v14, v8',
            409415: 'v7, v14 + 7, v9',
            409419: '4776',
            410019: '256',
            410022: '9640',
            410025: 'AC6710',
            410476: '256',
            410478: '292',
            410983: 'AC6530',
            696681: 'CRenderCharacter',
            696941: 'v53[1717]',
            894891: 'Str',
            894920: 'AC0300',
            894972: '1)',
            895001: 'B58D70',
            895071: '+ 44',
            895181: '32)',
            895191: 'a2 - 1',
            898094: 'strcmp',
            898095: 'AC0300',
            898123: 'a4',
            898148: 'a4',
            898283: 'a2',
            898308: '549CA0',
            898309: 'this + 7',
            898321: '1765',
            898328: 'ABFD70',
            898352: 'this + 7',
            898362: 'ABFFB0',
        },
    )


def writers(c, record):
    for fn, case, pc, line, offset, value in WRITES:
        require(c.fn_at(pc) == fn, hx(pc))
        require(
            any(
                p == pc
                and op == 'mov'
                and arg.startswith('byte ptr [')
                and arg.endswith(f'+ {offset:#x}], {value}')
                for p, op, arg in c.asm(fn)
            ),
            'render byte',
        )
        witnesses(c, {line: f'{offset}) = {value};'})
        record('gauge-flags', hx(fn), case, hx(pc), line, offset, value)
        yield row(hx(fn), case, hx(pc), line, offset, value)


def samples(record):
    for enabled, mode, grade, blocked, state9, first, second in product(
        range(2), range(4), range(4), *([range(2)] * 4)
    ):
        d = draw(enabled, mode, grade, blocked, state9, first, second)
        record(
            'gauge-tags',
            enabled,
            mode,
            grade,
            blocked,
            state9,
            first,
            second,
            int(bool(grade)),
            grade - 1 if grade else '',
            1,
            *map(int, d),
        )
        if mode == 0 and grade == 1 and (first, second) == (1, 1):
            yield row(enabled, blocked, state9, d.step * 1, d.position * 1, d.call * 1, d.grade * 1)


def names(record):
    players = {1: ('甲', 0), 2: ('乙', 0)}
    for layer, labels in product(('Game', 'GamePlayGround'), (('甲', '乙'), ('乙', '乙'), ('甲', '乙2'))):
        roster = Roster()
        grades = (0, 0)
        for i, (op, key, value) in enumerate(
            ((1046, 2, 2), (1045, 2, 1), (1046, 2, 0), (1045, 2, 2), (1045, 1, 3), (1045, 2, 0)), 1
        ):
            lookup = None
            if op == 1045:
                roster = roster.set_acting(key, value)
                if layer == 'Game':
                    lookup = players[key][0]
                    grades = match(grades, labels, lookup, value)
            else:
                roster = roster.set_stock(key, value)
            roster, text = roster.refresh(players, 0)

            def parts(pairs):
                return csv(f'{k}:{v}' for k, v in pairs)

            record(
                'gauge-names',
                i,
                layer,
                op,
                key,
                value,
                lookup or '',
                *labels,
                parts(roster.acting),
                parts(roster.stocked),
                *grades,
                csv(text),
            )
            if layer == 'Game' and labels[0] == '乙':
                yield row(i, op, key, value, parts(roster.acting) or '—', display(grades), display(text))


def report(c, record, check):
    verify(c)
    document(
        'tags',
        '名牌和名字旁的數字，先比誰？',
        [
            [
                '## 建立按繪圖角色，換圖按名字',
                '',
                'Game 畫面 G.v41 `68A309` 呼 `AC5D20` 清容器，`68A314 → 68DC70` 枚舉 P。用 P+20 的名字問 `5A8980`，有結果取 +688（另見 L409401–402 換算），非 `5815A0` 再加 7。**兩邊**都把 P+20 名、該數、P+44 所指繪圖角色和 −1 交 `AC5E20`。同繪圖角色已在，`ABFBE0` 後退；新建才是一對（名牌，繪圖角色）。不是用這個數指定量表作用。',
                '',
                '`ABF220` 初始化把 [grade 子圖](gauge-atlas.md)關掉。Game [1045](gauge-relay.md)改 A24 之後才找 P。有 P，`A27914 → AC5D50` 對名牌 +8 取字（`AC02EF` 給 32），用 `strcmp` 比 P+20，**不是按鍵或 P+44**。每個相等的都呼 `AC0300`，非零開啟並給索引「值−1」，零關閉。PlayGround 的同號臂到 A24 為止。',
                '',
                '刻意把兩份待比的字都給「乙」，P 仍是 1 甲、2 乙。A24 按鍵，兩個子圖按比字結果；末欄另給 [A36 的同隊文字](gauge-relay.md)。只測迴圈，不推可有重名。',
                *table('步', 'ID', '鍵', '值', 'A24', '兩個子圖值', '文字'),
                *names(record),
            ],
            [
                '## 兩個 byte 各在哪裡見過',
                '',
                '物件是 [P+44 指向的繪圖角色](step-render.md)，不是 P+40 的邏輯角色 C，更不是[撲球旗](pick-history.md)。`916EF0 → 903E20 → B8F3F0` 基底先寫 0、1，Game `A12E9D → 917350` 再寫第一個 1。下列後幾支只證明另有寫點，**不是這個開局依序要走**；57ADB0 在本版直呼索引為空。',
                *table('函式', '分支', 'VA', 'C 行', 'byte', '寫'),
                *writers(c, record),
            ],
            [
                '## 送入容器、更新位置和呼繪製分開',
                '',
                '初次 `68DDFC → AC6480` 把 I+4776 存容器 +28。`ABFC40` 對模式 0…3 開父件，對 +8/+12 分別給 00、11、01、10，**不改 +16**。`AC6530 / AC6710` 都是 A4 開，或「容器非空且 +28 非零」才進迴圈。',
                '',
                '* Game G.v50 已過中途返回點且 G+256=0，v73 `6917E4` 交 AC6530。一對都在，繪圖角色 +1764、+1765 要都非零，才開父件，把 +12 的三項抄至名牌 +20 後交 `ABFD70`；否則關父件。定位還見投影與 `578280`。',
                '* 另給 G.v75 `68F210`：G+256=0 且上層 v14 所回物件 +9640 ≠9，`68F25C` 才到 AC6710。這裡讀父件 +68，非零交 `ABFFB0`，有父件 v11 呼點。不是無條件重查兩旗。',
                '',
                '例固定一對、模式 0、兩旗 1，父件原開，子圖先前已指定 1。兩次給相同 G+256。末欄只指父件有呼點且子圖開，不保證像素，也不假設每步都呼 v75。',
                *table('A4', 'G256', '等9', '到 v73', '定位', '父件呼點', '帶子圖'),
                *samples(record),
            ],
        ],
        check,
    )
