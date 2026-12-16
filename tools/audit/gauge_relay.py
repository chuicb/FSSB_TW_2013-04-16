"""Field identity across two similar b,b routes. Compare local application, ordered lists and text filters."""

from itertools import product
from typing import NamedTuple

from assist_probe import display
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_meter import Meter
from gauge_probe import LAYERS, document
from jumper_route import follow
from opening_probe import census, slot, string
from passing_probe import hx
from room_probe import at
from steal_probe import number

TABLES = {
    'gauge-pair': 'id flag6A68 field meaning slot writer writeCall host readHost writeHost hostOff reader readCall localOff game playground',
    'gauge-apply': 'id local found value tier before elapsed after rem stock active timer dirty acting2 stocked2 nameCall grade audio',
    'gauge-list': 'step id key value found local acting stocked stockSelf tierSelf report text0 text1',
}


class Roster(NamedTuple):
    acting: tuple = ()  # A+24: (key, tier)
    stocked: tuple = ()  # A+36: (key, stock), zero retained

    def lookup(self, key):
        return next((v for k, v in self.acting if k == key), 0)

    def set_acting(self, key, tier):
        others = tuple(pair for pair in self.acting if pair[0] != key)
        return self._replace(acting=others + (((key, tier),) if tier > 0 else ()))

    def set_stock(self, key, value):
        rows = tuple((k, value if k == key else v) for k, v in self.stocked)
        if not any(k == key for k, _ in rows):
            rows += ((key, value),)
        return self._replace(stocked=rows)

    def refresh(self, players, team):
        """68F270. Only A36 is traversed here. players maps keys to (P+20 label, P+32 team)."""
        rows = tuple((k, v) for k, v in self.stocked if k in players)
        drawn = tuple(f'{players[k][0]} X {v}' for k, v in rows if v > 0 and players[k][1] == team)
        return self._replace(stocked=rows), drawn


class View(NamedTuple):
    meter: Meter
    elapsed: float = 0.0
    roster: Roster = Roster()

    def apply(self, op, key, value, *, local, found=True):
        """Only usual tiers/keys, and local is the result of 581290, not the label in the UI."""
        require(op in (1045, 1046) and value in range(4), 'gauge example')
        if op == 1046:
            return self._replace(roster=self.roster.set_stock(key, value)) if found else self
        require(not local or found, '581290 requires a player')
        roster = self.roster.set_acting(key, value)
        if local:
            return View(self.meter.apply(value), 0.0, roster)
        return self._replace(roster=roster)


# For the two alternative PE blocks with identical C spelling.
ROUTES = {
    1045: (0xA38DF0, 0xA547D0, 0xA1DE50, 0xA2787C, 0x97BECE, 0xA54831, 0xA548B1, 0xA1DE60, 0xA1DE94),
    1046: (0xA38ED0, 0xA54900, 0xA38F80, 0xA27B47, 0x97BF3E, 0xA54961, 0xA549ED, 0xA38F90, 0xA38FC4),
}


def trace(c, fn, gate, end, flag):
    """Read/write two byte temporaries. Validate the helper operands on each flag path."""
    code, i = at(c, gate)
    require(code[i - 1][1:] == ('cmp', 'dword ptr [0x11b6a68], 0') and code[i][1] == 'je', 'same flag')
    path = tuple(follow(c.asm(fn), gate, end, set() if flag else {gate}))
    sites = []
    for j, (pc, op, arg, _) in enumerate(path):
        if op != 'call':
            continue
        require(arg in ('0xc6f0e0', '0xc6f680'), 'byte reader/writer')
        reading = arg == '0xc6f0e0'
        (_, ins, src, _), (_, push, reg, _), (_, setup, _, _) = path[j - 3 : j]
        prefix = reg + ', ' + ('' if reading else 'byte ptr ') + '[ebp - '
        require(
            push == 'push'
            and ins == ('lea' if reading else 'movzx')
            and src.startswith(prefix)
            and setup in ('mov', 'lea'),
            'byte slot',
        )
        sites.append((pc, -int(src[len(prefix) : -1], 0)))
    return sites


def fields(c, rx, tx, record):
    rows = table('ID', '6A68', '欄', '義', '寫', 'H 讀', 'H 重寫', '讀', '本機暫存')
    for op, (writer, host, reader, game, pg, h1, h2, r1, r2) in ROUTES.items():
        require(
            sorted((f, d, k) for n, f, _, d, k in tx if n == op)
            == [(writer, '→H', 'b,b'), (host, '→C 同號', 'b,b')],
            'two writers',
        )
        require(
            sorted((layer, f, k) for n, layer, f, k in rx if n == op)
            == [('Game', reader, 'b,b'), ('GamePlayGround', reader, 'b,b'), ('Host', host, 'b,b')],
            'two consumption layers',
        )
        outs = [
            (p, code[j - 3][2].split(', ')[-1])
            for code in (c.asm(writer),)
            for j, (p, o, t) in enumerate(code)
            if (o, t) == ('call', '0xc6f680')
        ]
        require([arg for _, arg in outs] == ['byte ptr [ebp + 8]', 'byte ptr [ebp + 0xc]'], 'argument order')
        require(c.fn_at(game) == 0xA25300 and c.fn_at(pg) == 0x979E30, 'Game and PG dispatchers')
        for flag in (0, 1):
            relay = trace(c, host, h1, h2, flag)
            reads = trace(c, reader, r1, r2, flag)
            require(len(relay) == 4 and len(reads) == 2, 'two reads, two copies')
            for i, ((send, _), (a, slot1), (b, slot2), (take, slot3)) in enumerate(
                zip(outs, relay[:2], relay[2:], reads, strict=True)
            ):
                require(slot1 == slot2 and slot1 != relay[1 - i][1], 'Host order')
                meaning = '鍵' if i == 0 else '作用' if op == 1045 else '格數'
                record(
                    'gauge-pair',
                    op,
                    flag,
                    i + 1,
                    meaning,
                    59 if op == 1045 else 60,
                    hx(writer),
                    hx(send),
                    hx(host),
                    hx(a),
                    hx(b),
                    slot1,
                    hx(reader),
                    hx(take),
                    slot3,
                    hx(game),
                    hx(pg),
                )
                rows.append(row(op, flag, i + 1, meaning, hx(send), hx(a), hx(b), hx(take), slot3))
    return rows


def verify(c):
    for layer in LAYERS:
        for i, fn in ((58, 0xA38EA0), (59, 0xA38DF0), (60, 0xA38ED0)):
            slot(c, layer, i, fn)
    census(
        c,
        {
            0xA1DE50: (0x97BECE, 0xA2787C),
            0xA38F80: (0x97BF3E, 0xA27B47),
            0x439010: (0xA39018,),
            0x4390F0: (),
            0x439170: (0x4392E0, 0x97BF1F, 0xA278CD),
            0x4392D0: (),
            0xAC5D50: (0xA27914,),
        },
    )
    instructions(
        c,
        {
            0xA38EA7: 'push 0',
            0xA38EAC: 'push eax',
            0xA38EB5: 'mov eax, dword ptr [edx + 0xec]',
            0xA38EBB: 'call eax',
            0xA38E25: 'push 0x415',
            0xA38E3C: 'movzx eax, byte ptr [ebp + 8]',
            0xA38E47: 'call 0xc6f680',
            0xA38E4C: 'movzx ecx, byte ptr [ebp + 0xc]',
            0xA38E57: 'call 0xc6f680',
            0xA38E6B: 'call 0xa1a8d0',
            0xA38F05: 'push 0x416',
            0xA38F1C: 'movzx eax, byte ptr [ebp + 8]',
            0xA38F27: 'call 0xc6f680',
            0xA38F2C: 'movzx ecx, byte ptr [ebp + 0xc]',
            0xA38F37: 'call 0xc6f680',
            0xA38F4B: 'call 0xa1a8d0',
            0xA54808: 'call 0xc6eff0',
            0xA54813: 'movzx ecx, word ptr [ebp - 0x10]',
            0xA5481E: 'call 0xc6f3e0',
            0xA548C0: 'call 0xa57890',
            0xA54938: 'call 0xc6eff0',
            0xA54943: 'movzx ecx, word ptr [ebp - 0x10]',
            0xA5494E: 'call 0xc6f3e0',
            0xA549FC: 'call 0xa57890',
            0xA1DE94: 'movzx ecx, byte ptr [ebp - 2]',
            0xA1DE9B: 'mov dword ptr [edx], ecx',
            0xA1DE9D: 'movzx eax, byte ptr [ebp - 1]',
            0xA1DEA4: 'mov dword ptr [ecx], eax',
            0xA38FC4: 'movzx ecx, byte ptr [ebp - 6]',
            0xA38FCB: 'mov dword ptr [edx], ecx',
            0xA38FCD: 'movzx eax, byte ptr [ebp - 5]',
            0xA38FD4: 'mov dword ptr [ecx], eax',
            0xA28075: 'cmp dword ptr [ebp - 0x5050], 6',
            0xA280A2: 'call 0xc6ef10',
            0xA280AD: 'call 0xc6eff0',
            0xA280D6: 'mov eax, dword ptr [edx + 0xfc]',
            0xA280DC: 'call eax',
            0xA27864: 'lea edx, [ebp - 0x6104]',
            0xA2786B: 'lea eax, [ebp - 0x610c]',
            0xA2787C: 'call 0xa1de50',
            0xA27881: 'mov edx, dword ptr [ebp - 0x610c]',
            0xA2788B: 'call 0x581290',
            0xA27895: 'je 0xa278b8',
            0xA27897: 'mov ecx, dword ptr [ebp - 0x6104]',
            0xA278A5: 'call 0x438f20',
            0xA278B0: 'fldz',
            0xA278B2: 'fstp dword ptr [edx + 0x3f0]',
            0xA278B8: 'mov eax, dword ptr [ebp - 0x6104]',
            0xA278BF: 'mov ecx, dword ptr [ebp - 0x610c]',
            0xA278CD: 'call 0x439170',
            0xA278DC: 'call 0x57b2b0',
            0xA278F6: 'mov ecx, dword ptr [eax + 0x14]',
            0xA27914: 'call 0xac5d50',
            0xA279B4: 'call 0x560270',
            0xA279BB: 'push 0x3a',
            0xA279DE: 'call 0x55f230',
            0xA279E3: 'push 3',
            0xA279EC: 'call 0x5def40',
            0xA27A50: 'call 0x560270',
            0xA27A57: 'push 0x3a',
            0xA27A7C: 'call 0x55f230',
            0xA27A81: 'push 4',
            0xA27A8A: 'call 0x5def40',
            0xA27AEE: 'call 0x560270',
            0xA27AF5: 'push 0x3a',
            0xA27B1A: 'call 0x55f230',
            0xA27B1F: 'push 5',
            0xA27B28: 'call 0x5def40',
            0x97BEDD: 'call 0x581290',
            0x97BEE7: 'je 0x97bf0a',
            0x97BEF7: 'call 0x438f20',
            0x97BF04: 'fstp dword ptr [eax + 0x3f0]',
            0x97BF1F: 'call 0x439170',
            0x97BF3E: 'call 0xa38f80',
            0xA38FF7: 'call 0x57b2b0',
            0xA39003: 'je 0xa3901d',
            0xA39005: 'mov ecx, dword ptr [ebp + 0x10]',
            0xA39008: 'mov edx, dword ptr [ecx]',
            0xA3900E: 'mov ecx, dword ptr [eax]',
            0xA39018: 'call 0x439010',
            0x5807DA: 'mov eax, dword ptr [eax + 0x68]',
            0x438F93: 'mov ecx, dword ptr [eax + 0x18]',
            0x438FB8: 'mov edx, dword ptr [ecx]',
            0x438FEC: 'je 0x439003',
            0x438FF1: 'mov eax, dword ptr [edx + 8]',
            0x438FF4: 'cmp eax, dword ptr [ebp + 8]',
            0x438FF7: 'jne 0x439001',
            0x438FFC: 'mov eax, dword ptr [ecx + 0xc]',
            0x439001: 'jmp 0x438faf',
            0x439003: 'xor eax, eax',
            0x439183: 'mov ecx, dword ptr [eax + 0x18]',
            0x4391CE: 'cmp edx, dword ptr [ebp + 8]',
            0x4391D1: 'jne 0x439202',
            0x4391FB: 'call 0x439590',
            0x439216: 'jmp 0x43919d',
            0x439218: 'cmp dword ptr [ebp + 0xc], 0',
            0x43921C: 'jle 0x439257',
            0x43922D: 'add ecx, 0x18',
            0x439252: 'call 0x4399f0',
            0x439A11: 'call 0x439d70',
            0x439A65: 'mov dword ptr [edx + 4], eax',
            0x439A77: 'mov dword ptr [eax], ecx',
            0x439027: 'mov ecx, dword ptr [eax + 0x24]',
            0x439088: 'cmp eax, dword ptr [ebp + 8]',
            0x43908B: 'jne 0x43909a',
            0x439090: 'mov edx, dword ptr [ebp + 0xc]',
            0x439093: 'mov dword ptr [ecx + 0xc], edx',
            0x43909A: 'jmp 0x439043',
            0x4390A2: 'je 0x4390dd',
            0x4390D8: 'call 0x439ab0',
            0x439AD1: 'call 0x439e30',
            0x439B25: 'mov dword ptr [edx + 4], eax',
            0x439B37: 'mov dword ptr [eax], ecx',
            0x68F6C0: 'mov ecx, dword ptr [ecx + 0x340]',
            0x68F6C6: 'call 0xc41ed0',
            0x68F6CB: 'call 0x549ca0',
            0x68F6DC: 'add edx, 0x24',
            0x68F786: 'call 0x57b2b0',
            0x68F792: 'je 0x68f872',
            0x68F7A1: 'cmp dword ptr [ebp - 0x60], 0',
            0x68F7A5: 'jle 0x68f856',
            0x68F7AE: 'mov edx, dword ptr [ecx + 0x14]',
            0x68F7FF: 'call 0x5815a0',
            0x68F809: 'je 0x68f856',
            0x68F80E: 'or edx, 0x40',
            0x68F848: 'call 0xc41f80',
            0x68F8AC: 'call 0x6ac010',
            0x5815AD: 'mov edx, dword ptr [eax + 0x84]',
            0x5815B5: 'cmp edx, dword ptr [ecx + 0x20]',
            0x5815B8: 'sete al',
            0xAC5DD4: 'call 0xac02c0',
            0xAC5DEA: 'call 0xfe0dc6',
            0xAC5E02: 'mov ecx, dword ptr [ebp + 0xc]',
            0xAC5E0B: 'call 0xac0300',
            0xAC0307: 'cmp dword ptr [ebp + 8], 0',
            0xAC030B: 'jne 0xac0326',
            0xAC030D: 'push 0',
            0xAC0322: 'call eax',
            0xAC0326: 'push 1',
            0xAC0339: 'call eax',
            0xAC033E: 'sub ecx, 1',
            0xAC0348: 'call 0xc407f0',
        },
    )
    for i, pc in enumerate((0xA27969, 0xA27A05, 0xA27AA3), 1):
        require(string(c, pc) == f'st_cv_gauge_{i}_active', 'tier prompt')
    require(string(c, 0x68F7C2) == '%s X %d', 'stock label')
    witnesses(
        c,
        {
            130178: 'i[2] == a2',
            130198: 'i[3] = a3',
            130259: 'a3 > 0',
            130544: '(a2 + 4) = v5',
            130566: '(a2 + 4) = v5',
            744957: '0x415',
            744971: '0x416',
            825231: '-= 1001',
            825642: 'case 44:',
            825725: 'case 45:',
            825863: '[63]',
            832679: '+ 236',
            832724: 'sub_439010',
            844264: 'sub_A57890',
            844287: 'sub_A57890',
            895191: 'a2 - 1',
            898094: 'strcmp',
        },
    )


def applications(record):
    for op, (found, local), value, tier, start in product(
        (1045, 1046), ((0, 0), (1, 0), (1, 1)), range(4), range(4), (54.5, 100, 194, 300)
    ):
        # Independent local and nonlocal tests. Deliberately include examples not inferred from a valid press.
        before = View(Meter(start, tier), 12.5, Roster(((2, 1),), ((2, 2),)))
        view = before.apply(op, 2, value, local=local, found=found)
        m = view.meter
        name = op == 1045 and found
        record(
            'gauge-apply',
            op,
            local,
            found,
            value,
            tier,
            number(start),
            number(before.elapsed),
            number(m.total),
            m.rem,
            m.stock,
            m.tier,
            number(view.elapsed),
            int(m.dirty),
            view.roster.lookup(2),
            dict(view.roster.stocked)[2],
            int(name),
            value - 1 if name and value else None,
            f'st_cv_gauge_{value}_active' if op == 1045 and value else None,
        )


def roster(record):
    def fmt(pairs):
        return csv(f'{k}:{v}' for k, v in pairs)

    rows = table('步', '事件', '鍵', '值', 'A24', 'A36', '本格', '本作用', '隊 0 文', '隊 1 文')
    state = View(Meter(287))
    players = {1: ('甲', 0), 2: ('乙', 0), 7: ('庚', 1)}
    # Inputs below are independent observations, not an implicit echo of a local v60.
    for i, (op, key, v) in enumerate(
        (
            (1046, 2, 2),
            (1046, 1, 1),
            (1046, 7, 3),
            (1045, 2, 1),
            (1045, 7, 1),
            (1046, 2, 1),
            (1045, 2, 2),
            (1046, 2, 0),
            (1045, 2, 0),
            (1046, 7, 2),
            (1046, 3, 2),
            ('離', 7, None),
        ),
        1,
    ):
        local = key == 2
        if op == '離':
            del players[key]
        else:
            state = state.apply(op, key, v, local=local, found=key in players)
        m, signal = state.meter.flush()
        listing, home = state.roster.refresh(players, 0)
        _, away = state.roster.refresh(players, 1)
        state = View(m, state.elapsed, listing)
        a, b = fmt(listing.acting), fmt(listing.stocked)
        record(
            'gauge-list',
            i,
            op,
            key,
            v,
            int(key in players),
            int(local),
            a,
            b,
            m.stock,
            m.tier,
            signal,
            csv(home),
            csv(away),
        )
        rows.append(
            row(i, op, key, display(v), a or '—', b or '—', m.stock, m.tier, display(home), display(away))
        )
    return rows


def report(c, rx, tx, record, check):
    verify(c)
    applications(record)
    document(
        'relay',
        '1045 是作用，1046 才是整格數',
        [
            [
                '## 同樣兩個 byte，不共用欄義',
                '',
                '三個邏輯層 v58 都是 `A38EA0 → v59(鍵,0)`，v59 `A38DF0` 與 v60 `A38ED0` 分別問 1045、1046。後者 Game `A17087` 由 `5807D0` 取 M+104。`A547D0 / A54900` 在客戶端內的 H 以讀到的號碼重建，兩個讀值按原順序交寫入。',
                '',
                '重新對[場上索引](peer.md)。C 合併了 6A68 兩邊；PE 的兩個讀端、兩個 H 都重走兩支，對比暫存槽。表的 EBP 位移是**讀者棧上**位移；兩欄各寬 1。不是網路總長，亦沒量傳輸時間。',
                *fields(c, rx, tx, record),
                '',
                '例如 Game `A28000` 事件 6 經 `A280DC` 交 v63。`A25300` L825231 減 1001，case 44、45，**就在分派裡**呼下表的方法，沒有走 [1007 的 L+28 / v14](court-queue.md)。PlayGround `979E30` L744957–744973 用 0x415、416。Practice 雖共用三個寫槽，這版索引未列這兩個讀臂。',
            ],
            [
                '## 三份狀態',
                *table('收何種', '誰', '本機 A 與 L', '依鍵的列'),
                row(1045, '581290 真', '438F20；L1008 清零', '439170 改 A24'),
                row(1045, '581290 假', '不扣、不清鐘', '仍改 A24'),
                row(1046, '57B2B0 找到', '不扣、不改作用', '439010 改 A36'),
                row(1046, '找不到', '同上', '略過'),
                '',
                '* `A278A5 / 97BEF7` 本機正值扣一格，不足歸零，再寫作用。作用 0 只寫作用，不重分格。**兩種都重設時間**；不是 [v59 提出](gauge-space.md)那刻就改。`gauge-apply` 是逐列給值、未做下一次畫面清理或步末確認。',
                '* A24 刪所有同鍵，正值才另插末尾。`438F80` 線性取第一個同鍵值，無則 0。Game 還能經 P+20、`AC5D50` 按名比對，`AC0300` 對 [名牌](gauge-atlas.md)非零顯示索引作用−1，0 隱藏。作用 1…3 還有 `st_cv_gauge_N_active`、58 與 `5DEF40` 的 3…5。這些是呼點，不保證有聲音。PlayGround 這一臂寫完 A24 就退。',
                '* A36 依找到的 P 首鍵改同鍵各列，沒有才插末尾，**零也留**。顯示不是呼 `4390F0`；這個方法沒有找到直接 E8。`68F6C6` 清文字，`68F6DC` 直接走 A36；人若已不在就移除此列，否則僅正值且 P+32=M+132 時排 `%s X %d`。這裡用 `5815A0`，**不是 581290**。',
            ],
            [
                '## 只看名字會認錯數字',
                '',
                '每步給一個讀取結果，再給一次 Game 尾及一次畫面更新；本鍵 2、本機從 287 開始。分別給 M+132=0、1 對照最後兩欄。第 11 步名單沒有 3，最後一步另令 7 離開，只跑上述清列。',
                *roster(record),
                '',
                '第 4 步，乙可有名牌 1 而文字仍是 X 2。第 8 步乙作用 2、卻沒有文字。第 9 步清的是作用，不回補格數。最後 A24 留 7 只限此清列切片，不推整個離場流程。',
            ],
        ],
        check,
    )
