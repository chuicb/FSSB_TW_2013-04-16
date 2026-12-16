"""The byte at the D poll, matching a reply and a later partner lookup are three distinct reads."""

from itertools import product
from typing import NamedTuple

from assist_probe import display
from block_apply import receive
from block_clips import MARKS
from block_drive import DRIVE
from block_host import Host, accept
from block_probe import EMPTY, SHORT
from block_range import place
from block_records import Ledger, different, notice, sparse
from block_route import empty
from board_context import Candidate
from client import instructions, require, row, table
from creation_ui import csv
from deny_draw import Call, dunk, inside, shot
from deny_entry import first
from deny_gate import ask, fan, three
from deny_probe import RECEIVE, TIP, document
from opening_toss import permitted
from passing_filter import test as local_key
from passing_probe import hx
from play_modes import stage
from playdata import cell, lookup

TABLES = {
    'deny-address': 'group no armed select fn atD diagCell firstCell stillAtNotice lastCell',
    'deny-meter': 'group no armed case N K count t fn cause j diagVA set1393 addVA stores bytes asked proposal held124 returned call29 left',
    'deny-credit': 'case K priority wrap H124 asKey startGroup startNo nowGroup nowNo beforeRow currentRow reply value event v89 bytes code writeVA offset T left',
}
DIAG = {
    RECEIVE: (0x502E0A, 0x502E5F, 0x502EC2, 0x502EE9),
    DRIVE: (0x5003CF, 0x500433, 0x50049A, 0x5004C1),
    TIP: (0x506A45, 0x506A9C, 0x506B03, 0x506B2A),
    SHORT: (0x4F8E1F, 0x4F8E74, 0x4F8EBF, 0x4F8EDF),
}
SUCCESS = {RECEIVE: 0x5033B3, DRIVE: 0x500B05, TIP: 0x506F84, SHORT: 0x4F9960}


class Tally(NamedTuple):
    k: int | None
    j: int | None
    diagnostic: int | None
    success: int | None
    offsets: tuple
    ledger: Ledger

    @property
    def flag(self):
        return self.j == 1


def empty_call():
    return Call(empty(0), 0, -1, False, 0x4E8B44, ())


def initial(mapping, pick):
    """Rows looked up directly in 4C6CE0 or its four callees; not the row at a notification."""
    if pick.route.target == EMPTY and pick.route.path != 3:
        return None
    _, g, n, _ = pick.person
    if g == 18:
        return 0
    require(g in (7, 11) and (g != 7 or n in (18, 19, 20)), 'relay candidate')
    return lookup(mapping, g, n)


BLANK = Ledger()


def add(mapping, pick, test, d, enabled, before=BLANK):
    """One consumed poll. With 6AEC and E, the common +0 store happens even if v71 fails."""
    fn = pick.route.target
    if not enabled:
        return Tally(None, None, None, None, (), before)
    k = initial(mapping, pick)
    j = pc = ok = None
    offsets = []
    if fn != EMPTY:
        require(test is not None and fn in DIAG, 'tested handler')
        j = test.j
        pc = DIAG[fn][j - 1]
        offsets.append(cell(k, j))
        if d.value:
            require(j == 1, 'positive after initial gate')
            ok = 0x501ED1 if d.site == 0x5021C8 else SUCCESS[fn]
            offsets.append(cell(k))
    elif pick.person is None:
        pc = 0x4C7133
        offsets.append(1)
    elif pick.route.path == 3:
        j = 5
        pc = 0x4C7113
        offsets.append(cell(k, j))
    offsets.append(0)
    for offset in offsets:
        before = before.change(offset)
    return Tally(k, j, pc, ok, tuple(offsets), before)


def at_mark(ledger, pair, name, value, mapping, current, me, enabled):
    """Fresh lookup of C2 at the marker; ledger is the one on this client only."""
    require(name in MARKS, 'known notification')
    k = lookup(mapping, *current)
    self_ok = permitted(0, False, 0, 0, 1, 0, me == 7)
    other_ok = local_key(0, False, 0, True, 0, 1, 0, me == 2)
    return notice(ledger, pair, name, value, k, own=self_ok, other=other_ok, enabled=enabled)


def verify(c):
    instructions(
        c,
        {
            0x4C6DF2: 'mov byte ptr [edx + 0x571], 0',
            0x4C6E00: 'cmp dword ptr [0x11b6aec], 0',
            0x4C6E14: 'mov ecx, dword ptr [eax + 0xe20]',
            0x4C6E21: 'je 0x4c6e34',
            0x4C6E31: 'mov dword ptr [ebp - 0xc], eax',
            0x4C6F46: 'jmp 0x4c7117',
            0x4C7090: 'jmp 0x4c7117',
            0x4C7098: 'call 0x4e89b0',
            0x4C709D: 'cmp dword ptr [ebp - 4], 3',
            0x4C70A1: 'jne 0x4c7117',
            0x4C70A7: 'je 0x4c7117',
            0x4C70BF: 'call 0x54c920',
            0x4C70F1: 'call 0x54c950',
            0x4C710D: 'imul ecx, ecx, 7',
            0x4C7113: 'mov byte ptr [edx + ecx + 7], al',
            0x4C7117: 'jmp 0x4c7136',
            0x4C7125: 'je 0x4c7136',
            0x4C7133: 'mov byte ptr [edx + 1], cl',
            0x4C713A: 'je 0x4c7149',
            0x4C7147: 'mov byte ptr [edx], cl',
            0x54C95F: 'cmp byte ptr [ebp - 8], 0x14',
            0x54C965: 'cmp byte ptr [ebp - 8], 0x2a',
            0x54C96D: 'mov byte ptr [ebp + 8], 0x40',
            0x54C973: 'mov byte ptr [ebp + 8], 0x8e',
            0x54C979: 'mov al, 0xc',
            0x54C984: 'mov al, byte ptr [edx + ecx + 0xc88]',
            0x502D23: 'cmp dword ptr [0x11b6aec], 0',
            0x502D3D: 'mov ecx, dword ptr [eax + 0xe20]',
            0x502D50: 'je 0x502d80',
            0x502D6C: 'movzx ecx, byte ptr [ebp - 0xd]',
            0x502D78: 'call 0x54c950',
            0x502D7D: 'mov byte ptr [ebp - 0x59], al',
            0x502DB4: 'jne 0x502e20',
            0x502DC3: 'jne 0x502e20',
            0x502DD2: 'jne 0x502e20',
            0x502DE7: 'jne 0x502e20',
            0x502E0A: 'mov byte ptr [eax + edx + 3], cl',
            0x502E14: 'mov byte ptr [ecx + 0x571], 1',
            0x502E2D: 'jne 0x502e68',
            0x502E3C: 'jne 0x502e68',
            0x502E5F: 'mov byte ptr [eax + edx + 4], cl',
            0x502EC2: 'mov byte ptr [edx + ecx + 5], al',
            0x502EE9: 'mov byte ptr [ecx + eax + 6], dl',
            0x5033AA: 'imul edx, edx, 7',
            0x5033B3: 'mov byte ptr [eax + edx + 2], cl',
            0x5002C6: 'mov byte ptr [ebp - 0x5d], 0',
            0x5002CA: 'cmp dword ptr [0x11b6aec], 0',
            0x5002E4: 'mov eax, dword ptr [edx + 0xe20]',
            0x50030D: 'mov dword ptr [ebp - 0x8c], edx',
            0x500313: 'cmp dword ptr [ebp - 0x5c], 0x12',
            0x500319: 'jmp 0x50032f',
            0x500327: 'call 0x54c920',
            0x50032C: 'mov byte ptr [ebp - 0x5d], al',
            0x500398: 'jne 0x5003e5',
            0x5003CF: 'mov byte ptr [edx + ecx + 3], al',
            0x5003D9: 'mov byte ptr [eax + 0x571], 1',
            0x500411: 'jne 0x50043c',
            0x500433: 'mov byte ptr [edx + ecx + 4], al',
            0x50049A: 'mov byte ptr [ecx + eax + 5], dl',
            0x5004C1: 'mov byte ptr [eax + edx + 6], cl',
            0x5004CB: 'mov eax, dword ptr [edx + 0x6e8]',
            0x500B05: 'mov byte ptr [edx + ecx + 2], al',
            0x501ED1: 'mov byte ptr [eax + edx + 2], cl',
            0x50694D: 'mov byte ptr [ebp - 0x7d], 0',
            0x506951: 'cmp dword ptr [0x11b6aec], 0',
            0x50696B: 'mov eax, dword ptr [edx + 0xe20]',
            0x506994: 'mov dword ptr [ebp - 0x114], edx',
            0x50699A: 'cmp dword ptr [ebp - 0x48], 0x12',
            0x5069A0: 'jmp 0x5069b6',
            0x5069AE: 'call 0x54c920',
            0x5069B3: 'mov byte ptr [ebp - 0x7d], al',
            0x5069FF: 'jne 0x506a5b',
            0x506A0E: 'jne 0x506a5b',
            0x506A23: 'jne 0x506a5b',
            0x506A45: 'mov byte ptr [edx + ecx + 3], al',
            0x506A4F: 'mov byte ptr [eax + 0x571], 1',
            0x506A6B: 'jne 0x506aa5',
            0x506A7A: 'jne 0x506aa5',
            0x506A9C: 'mov byte ptr [edx + ecx + 4], al',
            0x506B03: 'mov byte ptr [ecx + eax + 5], dl',
            0x506B2A: 'mov byte ptr [eax + edx + 6], cl',
            0x506F45: 'jne 0x507579',
            0x506F51: 'cmp dword ptr [edx + 0x6d0], 0',
            0x506F84: 'mov byte ptr [ecx + eax + 2], dl',
            0x4F83B4: 'cmp dword ptr [0x11b6aec], 0',
            0x4F83CE: 'mov eax, dword ptr [edx + 0xe20]',
            0x4F83F7: 'mov dword ptr [ebp - 0x7c], edx',
            0x4F8406: 'call 0x54c920',
            0x4F842A: 'call 0x53ec20',
            0x4F8434: 'je 0x4f87ed',
            0x4F8DDE: 'jne 0x4f8e35',
            0x4F8DF0: 'jne 0x4f8e35',
            0x4F8E02: 'jne 0x4f8e35',
            0x4F8E1F: 'mov byte ptr [ecx + eax + 3], dl',
            0x4F8E29: 'mov byte ptr [edx + 0x571], 1',
            0x4F8E45: 'jne 0x4f8e7a',
            0x4F8E57: 'jne 0x4f8e7a',
            0x4F8E74: 'mov byte ptr [ecx + eax + 4], dl',
            0x4F8EBF: 'mov byte ptr [eax + edx + 5], cl',
            0x4F8EDF: 'mov byte ptr [edx + ecx + 6], al',
            0x4F992A: 'jne 0x4f9e81',
            0x4F9936: 'cmp dword ptr [edx + 0x6d0], 0',
            0x4F9960: 'mov byte ptr [ecx + eax + 2], dl',
            0x50CF75: 'call 0x549ca0',
            0x50CF86: 'mov edx, dword ptr [ecx + 4]',
            0x50CF96: 'je 0x50d108',
            0x50CF9C: 'cmp dword ptr [ebp + 0x14], 0',
            0x50CFA0: 'jle 0x50d0d3',
            0x50D0D9: 'movzx ecx, byte ptr [eax + 0x571]',
            0x50D0E2: 'je 0x50d108',
            0x50D0EE: 'call 0x5813c0',
            0x50D0F8: 'je 0x50d108',
            0x50D0FA: 'push 0x1d',
            0x50D103: 'call 0x438e30',
            0x4F43C5: 'call 0x5813c0',
            0x4F4431: 'call eax',
            0x4F4488: 'cmp dword ptr [0x11b6aec], 0',
            0x4F44A6: 'mov edx, dword ptr [ecx + 0xe20]',
            0x4F44CF: 'call 0x581290',
            0x4F4516: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x4F4525: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x4F4557: 'call 0x54c920',
            0x4F457D: 'cmp dword ptr [ebp - 0x1c], 7',
            0x4F4587: 'cmp ecx, 0x12',
            0x4F4590: 'cmp edx, 0x13',
            0x4F4599: 'cmp eax, 0x14',
            0x4F459E: 'cmp dword ptr [ebp - 0x1c], 0x12',
            0x4F45B0: 'call 0x54c950',
            0x4F45BA: 'mov byte ptr [ebp - 1], 0',
            0x4F4651: 'mov byte ptr [ecx + eax + 8], dl',
            0x4F465B: 'call 0x53a3d0',
            0x50DCC7: 'call 0x581290',
            0x50DD0B: 'call 0x54c920',
            0x50DD64: 'call 0x54c950',
            0x50DDA3: 'mov byte ptr [edx + ecx + 8], al',
            0x50DE2E: 'call 0x53a3d0',
        },
    )


def measure(clips, book, mapping, player, case, k):
    pick = first((player,), book)
    fn = pick.route.target
    en = stage(0, k, 0, 0, True, 0).count
    n = 5 if case == '掉' else 1
    if fn == EMPTY:
        t = test = None
        d = empty_call()
    else:
        w = ask(clips, fn, player.group, player.no, 'M')
        t = 0.0 if case in ('早', '皆否') else 0.75 if fn == RECEIVE else 0.0625 if fn == DRIVE else 0.125
        x = 3 if case in ('遠', '皆否') else 1
        main = 32767 if case in ('主敗', '補救') else 0
        if fn == SHORT:
            p = place((0, 0, 0), (x, 0, 0.5 if case == '偏角' else 0), (6.5, 0, 0), k=k, no=142)
            test = three(w, t, p)
        else:
            test = fan(fn, w, t, k=k, d=x, locked=case == '有鎖')
        if fn == RECEIVE:
            d = inside(test, n, main=main)
        elif fn == DRIVE:
            d = dunk(test, k=k, main=main, rescue=case == '補救')
        else:
            d = shot(fn, test, main=main)
    a = add(mapping, pick, test, d, en)
    return pick, n, t, test, d, a


def cases(clips, book, mapping, record):
    rows = []
    for (g, n), armed in product(
        [
            (7, 18),
            (7, 19),
            (7, 20),
            (7, 42),
            *((11, x) for x in (53, 54, 55, 56, 64, 142)),
            *((18, x) for x in range(22, 32)),
        ],
        (0, 1),
    ):
        p = Candidate(2, g, n, bool(armed))
        q = first((p,), book)
        fn = q.route.target
        u = initial(mapping, q)
        after = lookup(mapping, g, n)
        record(
            'deny-address',
            g,
            n,
            armed,
            q.why,
            hx(fn),
            u,
            cell(u, 1 if fn != EMPTY else 5) if u is not None else None,
            cell(u) if fn != EMPTY else None,
            after,
            cell(after, 6),
        )
        names = (
            ['空']
            if fn == EMPTY
            else [
                '過',
                '主敗',
                '早',
                '遠',
                '皆否',
                *{SHORT: ['偏角'], TIP: [], DRIVE: ['有鎖', '補救'], RECEIVE: ['掉']}[fn],
            ]
        )
        for case, k, held in product(names, (1, 2), (0, 1)):
            _, v, t, test, d, r = measure(clips, book, mapping, p, case, k)
            b = accept(Host(h124=held), 7, d.value, code=d.code, k=k)
            cause = test.reason if test else q.route.reason
            again = 0x50D103 if r.flag and b.value == 0 else None
            record(
                'deny-meter',
                g,
                n,
                armed,
                case,
                v,
                k,
                int(bool(r.offsets)),
                t,
                hx(fn),
                cause,
                r.j,
                hx(r.diagnostic),
                int(r.flag),
                hx(r.success),
                csv(r.offsets),
                sparse(r.ledger.data),
                csv(map(hx, d.draws)),
                d.value,
                held,
                b.value,
                hx(again),
                csv(i + 1 for i in different(r.ledger)),
            )
            if not held and (
                k == 1
                and (g, n, armed)
                in [(7, 19, 0), (7, 42, 0), (11, 55, 1), (11, 142, 0), (11, 142, 1), (18, 22, 1), (18, 28, 1)]
                and (case in ('空', '過', '偏角', '有鎖', '補救') or n == 19)
                or k == 2
                and (g, n, armed, case) == (7, 19, 0, '過')
            ):
                rows.append(
                    row(
                        f'{g}:{n}/{armed}',
                        k,
                        case,
                        display(r.j),
                        hx(r.diagnostic) or '—',
                        int(r.flag),
                        hx(r.success) or '—',
                        csv(r.offsets) or '—',
                        d.value,
                        hx(again) or '—',
                    )
                )
    return rows


def credits(clips, book, mapping, record):
    rows = []
    for name, g, n, now in [
        ('原接', 7, 19, (7, 19)),
        ('改55', 7, 19, (11, 55)),
        ('改56', 7, 19, (11, 56)),
        ('長接', 7, 20, (11, 64)),
        ('改142', 7, 19, (11, 142)),
        ('片尾', 7, 19, (1, 19)),
        ('三分', 11, 142, (11, 142)),
        ('補灌', 18, 22, (18, 22)),
        ('補投', 18, 28, (18, 28)),
    ]:
        for k, seed, held in product((1, 2), ('零', '先差', '繞回'), (0, 1)):
            p = Candidate(2, g, n, g != 7)
            q, _, _, test, d, _ = measure(clips, book, mapping, p, '過', k)
            on = stage(0, k, 0, 0, True, 0).count
            before = BLANK.change(352) if seed == '先差' else BLANK.change(86, -1) if seed == '繞回' else BLANK
            a = add(mapping, q, test, d, on, before)
            b = accept(Host(h124=held), 7, d.value, code=d.code, k=k)
            apply = receive(d.code, b.value, reaction=d.tail)
            mark = 'BlockIn' if d.value == 2 else 'BlockOut'
            for me in (7, 2, 8):
                r = at_mark(a.ledger if me == 7 else BLANK, (19, d.code), mark, apply.me, mapping, now, me, on)
                current = lookup(mapping, *now)
                record(
                    'deny-credit',
                    name,
                    k,
                    int(seed == '先差'),
                    int(seed == '繞回'),
                    held,
                    me,
                    g,
                    n,
                    *now,
                    a.k,
                    current,
                    b.value,
                    apply.me,
                    mark,
                    hx(r.v89),
                    r.length,
                    r.code,
                    hx(r.store),
                    r.offset,
                    sparse(r.ledger.data),
                    csv(i + 1 for i in different(r.ledger)),
                )
                if me != 8 and (
                    seed == '零'
                    and k == 1
                    and not held
                    and name not in ('改55', '改56')
                    or me == 7
                    and name == '原接'
                    and (seed != '零' and k == 1 and not held or seed == '零' and k == 1 + int(not held))
                ):
                    rows.append(
                        row(
                            name,
                            k,
                            seed,
                            held,
                            me,
                            display(a.k),
                            current,
                            mark,
                            display(r.code),
                            display(r.offset),
                            sparse(r.ledger.data) or '—',
                        )
                    )
    return rows


def report(c, clips, book, mapping, record, check):
    verify(c)
    require([mapping[11, i] for i in (53, 54, 55, 56, 64, 142)] == [12, 12, 12, 12, 47, 25], 'relay rows')
    document(
        'meter',
        '計了時間空間俱合，為什麼還有回 0？',
        [
            [
                '## 先加哪一格',
                '',
                '以[計次篇](block-records.md)的 T+2+7k+j 記。Game、F=0、6AEC 開、I+6744、A01000 回值和舊 E 零、表有效。由 [v1](play-modes.md) 得 K1 計、K2 不計。為隔離讀值，**另給** K1 也看見相同組號，不主張每條 K2 傳球都會發生在 K1。`deny-meter` 用 M，正面距 1 或遠 3，時間取 t=.75／.0625／.125（接／灌／其餘），早改 0。',
                *table('組:號/備', 'K', '例', 'j', '先寫', '1393', '再加首欄', 'T+依序', '提', '零回問29'),
                *cases(clips, book, mapping, record),
                '',
                '* 已清鍵且可計：沒有對象 `4C7133` 加 T+1；內分 3 才 `4C7113` 加 j=5，與類 0 不同。最後皆 `4C7147` 加 T+0。6AEC 關、或 S+3616 為零則沒有這些加值。',
                '* 時間、空間俱過／只過時間／只過空間／都不過，j=1/2/3/4。**有加 j=1** 才重置 +1393 為 1，比 N、+1768、142 的角、抽值和回覆都早。若 `549CA0` 所得物件 +4 非零，回 0 且 `5813C0` 認本機，+1393 可以引到 `50D103 → 438E30(29)`。不是得分。',
                '* `502D78 → 54C950`：18/19 取列 12；20 轉 11:64 → 47。雖有 42 轉 142 的程式碼，這裡不會因未備 7:42 問到它。11:142 走 `4F8406` 得 25。組 18 在 `500319/5069A0` 跳過查號，保留初值 **列 0**。',
            ],
            [
                '## 提案、讀碼、對手端分開',
                '',
                '以下只投影指定一次通知，成功候選取 10／8，是否保留由 [Host](block-host.md) 決定，其他寫入略。`改142` 等故意改通知當時讀到的組號，**不是同一球的接力選號表**。T 用 byte 位移:值；空白與零不同。',
                *table(
                    '例', 'K', '種子', '舊124', '本機', '提案列', '重讀列', '鍵', '7034碼', '加 T+', '非零 T'
                ),
                *credits(clips, book, mapping, record),
                '',
                '* 7 端才有本次提案的 j=0；保留 2 才能在本例的 BlockIn 到 v89，按[十四格](playdata.md)比。列 12 的 T+86 是**第 13** 格；不是列號 13。「先差」另給 T+352=1，「繞回」讓 T+86 由 255 加到 0，十四格快照均自零起。Host 擋下不倒扣。',
                '* 值 1 的 BlockIn 不在這裡讀碼；BlockOut 另排 2，讀碼看 BlockOk。2 端另從零表起，若 E 開才在 In 值 2／Out 值 1 看**當時**對手鍵指的 C2 組號，`4F45B0/50DD64` 遇組 18 這次走 `54C950` 得列 12，j=6 加 **T+92**。不能與 7 端併成一張表。',
            ],
        ],
        check,
    )
