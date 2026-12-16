"""Connect selected block proposals to the two local accounting paths. Keep actors' ledgers separate."""

from itertools import product
from typing import NamedTuple

from block_apply import receive
from block_clips import MARKS
from block_drive import decide, lane, rate, reach, window
from block_host import Host, accept
from block_notices import IN_NUMBERS, event, stats
from block_second import attempt
from client import instructions, publish, require, row, single, table
from creation_ui import csv, witnesses
from opening_toss import permitted
from passing_filter import test as local_key
from passing_probe import hx
from passing_timing import LISTS
from pick_notices import at, sweep
from play_modes import FS, LAYERS, practice_word, size, stage
from play_totals import SIZE, nonzero, pages
from playdata import EMPTY, WATCH, cell, lookup, select
from retry_notices import side
from steal_clips import candidates

TABLES = {
    'block-measure': 'no list clip t d locked K case main extra rescue time space count col testVA C1393 value site successVA row offset',
    'block-count': 'layer F me enabled no value event selfGate otherGate v89 bytes code L10322 j6VA offset after1744',
    'block-ledger': 'case list K shot k t flag E will main rescue H124 proposal site diagVA j0VA reply C1744 T0 Tj0 Tj1 code left totals',
    'block-book': 'case list n push event value v89 bytes code j6VA writeOffset after1744 changedIndex',
    'block-sides': 'case list me step oldOut shot row C1744 count Tbefore v89 code store offset Tafter Dafter collect entries',
    'block-move': 'shot t value enabled add draw proposed site before0 before1 moved after0 after1 code',
    'play-cross': 'case me row Tbefore Dbefore stores v89 code Tafter Dafter nextCode entries count bodyBytes',
    'play-priority': 'case call Tnonzero old code writeIndex after differentLeft',
}
DIAG = (0x5003CF, 0x500433, 0x50049A, 0x5004C1)
INCREMENTS = {2: 0x4F4651, 7: 0x4F48B0, 8: 0x4F4B69}
OUT = {1: 0x50DDA3, 3: 0x50E063}


class Ledger(NamedTuple):
    data: bytes = bytes(SIZE)
    seen: tuple = EMPTY
    practice: int = 0

    def change(self, p, delta=1):
        require(len(self.data) == SIZE and 0 <= p < SIZE and delta in (-1, 1), 'byte counter delta')
        buf = bytearray(self.data)
        buf[p] = (buf[p] + delta) & 255
        return self._replace(data=bytes(buf))

    def read(self):
        code, after = select(self.data, self.seen)
        return code, self._replace(seen=after)


def move(state, k, enabled, site):
    """Second D draw failure only. The two writes are skipped together at zero."""
    if enabled and site == 0x4E8F72 and state.data[cell(k)]:
        return state.change(cell(k), -1).change(cell(k, 1))
    return state


class Measure(NamedTuple):
    time: bool
    space: bool
    col: int | None
    call: tuple
    success: int | None


def measure(w, t, *, d=1, cosine=1, locked=False, k=1, enabled=True, main=0, extra=0, will=True, rescue=False):
    """4FFD50 for group 11. The diagnostic byte is written before checking +1768."""
    check = lane(w, t, d, cosine, k=k, locked=locked)
    a, b = reach()
    space = (k == 1 or single(cosine) >= 0) and 0 <= check.side <= a and single(d) < b
    time = w.allows(t)
    require((check.reason == '過') == (not locked and space and time), 'two tests vs eligibility')
    col = 1 + int(not space) + 2 * int(not time) if enabled else None
    call = decide(check, rate(k=k), main=main, extra=extra, will=will, rescue=rescue)
    success = None
    if enabled and call.value in (2, 7):
        success = 0x501ED1 if call.site == 0x5021C8 else 0x500B05
    return Measure(time, space, col, call, success)


def proposal(state, k, m):
    """Only 4FFD50 and the common 4C7147 exit; no interleaved calls. k is a table row here."""
    if m.col is None:
        return state
    state = state.change(cell(k, m.col))
    if m.success:
        state = state.change(cell(k))
    return state.change(0)


def write_site(pair, mark, value):
    """The local-key and counter tests are outside. Both partner resolutions succeed."""
    if mark == 'BlockOut':
        return OUT.get(value)
    if mark in ('BlockIn', 'CatchIn'):
        g, n = pair
        if g == 19 and (n in IN_NUMBERS and value in (2, 7) or n == 17 and value == 8):
            return INCREMENTS[value]
    return None


class Notice(NamedTuple):
    v89: int | None
    length: int | None
    code: int | None
    store: int | None
    offset: int | None
    after: int
    ledger: Ledger


def notice(state, pair, mark, value, other_row, *, own, other, enabled, kind=1, f=0, layer='Game'):
    """Stable opponent. own and other are the *results* of 5813C0 and 581290 respectively."""
    require(mark in MARKS, 'counter notice')
    pc, _ = stats(mark, value, own, kind, f)
    length = code = None
    if pc is not None:
        length = size(layer, 89, f)
        if layer == 'GamePractice':
            state = state._replace(practice=practice_word(89, state.practice))
        elif length == 2:
            code, state = state.read()
    store = write_site(pair, mark, value) if enabled and other else None
    p = None
    if store:
        p = cell(other_row, 6)
        state = state.change(p)
    # Only project the value change from the existing event model (not its 6AEC-off assumption).
    mine = event(pair, mark, value).mine
    return Notice(pc, length, code, store, p, value if mine is None else mine, state)


def verify(c, stores):
    require(
        {p for p, a in stores.items() if a.col == 6} == set(INCREMENTS.values()) | set(OUT.values()),
        'all column six sites',
    )
    require(
        tuple(stores[p].col for p in DIAG) == (1, 2, 3, 4)
        and stores[0x500B05].col == stores[0x501ED1].col == 0,
        '4FFD50 stores',
    )
    instructions(
        c,
        {
            0x5002BC: 'mov dword ptr [ebp - 0x8c], 0',
            0x5002C6: 'mov byte ptr [ebp - 0x5d], 0',
            0x5002CA: 'cmp dword ptr [0x11b6aec], 0',
            0x5002D1: 'je 0x50032f',
            0x5002E4: 'mov eax, dword ptr [edx + 0xe20]',
            0x5002F7: 'je 0x50032f',
            0x50030A: 'mov edx, dword ptr [ecx + 4]',
            0x50032C: 'mov byte ptr [ebp - 0x5d], al',
            0x50032F: 'cmp dword ptr [ebp - 0x8c], 0',
            0x500336: 'je 0x5004c5',
            0x500340: 'je 0x5003e5',
            0x500354: 'jne 0x5003e5',
            0x50036A: 'jne 0x5003e5',
            0x500379: 'jne 0x5003e5',
            0x500388: 'jne 0x5003e5',
            0x500398: 'jne 0x5003e5',
            0x5003AD: 'jne 0x5003e5',
            0x5003D9: 'mov byte ptr [eax + 0x571], 1',
            0x5003F2: 'jne 0x50043c',
            0x500401: 'jne 0x50043c',
            0x500411: 'jne 0x50043c',
            0x500440: 'je 0x5004a0',
            0x500450: 'jne 0x5004a0',
            0x500462: 'jne 0x5004a0',
            0x500477: 'jne 0x5004a0',
            0x5004CB: 'mov eax, dword ptr [edx + 0x6e8]',
            0x5004DE: 'je 0x500666',
            0x5004EA: 'mov dword ptr [ecx + 0x6d0], 0',
            0x500B82: 'call 0x4cbf20',
            0x500B98: 'mov dword ptr [eax + 0x6d0], 7',
            0x500F94: 'call 0xa1f1b0',
            0x501078: 'call eax',
            0x50D0D9: 'movzx ecx, byte ptr [eax + 0x571]',
            0x50D0EE: 'call 0x5813c0',
            0x50D0FC: 'call 0x549ca0',
            0x52FA38: 'call 0x4f4300',
            0x52FA7F: 'call 0x50dc30',
            0x530206: 'call 0x4f4300',
            0x4F439F: 'cmp dword ptr [ecx + 0x6d0], 2',
            0x4F43AE: 'cmp dword ptr [edx + 0x6d0], 7',
            0x4F43B5: 'jne 0x4f447d',
            0x4F43C5: 'call 0x5813c0',
            0x4F43CF: 'je 0x4f447d',
            0x4F440B: 'cmp dword ptr [ecx + 0xc], 0',
            0x4F442B: 'mov eax, dword ptr [edx + 0x164]',
            0x4F4431: 'call eax',
            0x4F443B: 'and edx, 0x24',
            0x4F4443: 'cmp dword ptr [eax + 0xc], 0x80',
            0x4F4452: 'cmp dword ptr [ecx + 0x568], 1',
            0x4F4475: 'mov eax, dword ptr [edx + 0x164]',
            0x4F447B: 'call eax',
            0x4F447D: 'mov dword ptr [ebp - 0x10], 0',
            0x4F4488: 'cmp dword ptr [0x11b6aec], 0',
            0x4F448F: 'je 0x4f45be',
            0x4F44A6: 'mov edx, dword ptr [ecx + 0xe20]',
            0x4F44B9: 'je 0x4f45be',
            0x4F44C5: 'mov ecx, dword ptr [eax + 0x590]',
            0x4F44CF: 'call 0x581290',
            0x4F44D9: 'je 0x4f45be',
            0x4F44E5: 'cmp dword ptr [eax + 0x6d0], 2',
            0x4F44F4: 'cmp dword ptr [ecx + 0x6d0], 7',
            0x4F4503: 'cmp dword ptr [edx + 0x6d0], 8',
            0x4F4516: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x4F4525: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x4F453F: 'mov ecx, dword ptr [eax + 4]',
            0x4F4587: 'cmp ecx, 0x12',
            0x4F4590: 'cmp edx, 0x13',
            0x4F4599: 'cmp eax, 0x14',
            0x4F459E: 'cmp dword ptr [ebp - 0x1c], 0x12',
            0x4F45BA: 'mov byte ptr [ebp - 1], 0',
            0x4F45C4: 'cmp dword ptr [edx + 0x5dc], 0x13',
            0x4F45DE: 'cmp ecx, 0xa',
            0x4F45F0: 'cmp eax, 0xd',
            0x4F4602: 'cmp edx, 0x12',
            0x4F4614: 'cmp ecx, 0x14',
            0x4F4623: 'cmp dword ptr [edx + 0x6d0], 2',
            0x4F4634: 'je 0x4f4655',
            0x4F4882: 'cmp dword ptr [ecx + 0x6d0], 7',
            0x4F4893: 'je 0x4f48b4',
            0x4F48DC: 'call 0x581290',
            0x4F49F7: 'call 0x52cf00',
            0x4F4ABC: 'mov dword ptr [ecx + 0x6d0], 6',
            0x4F4B0B: 'cmp eax, 0x11',
            0x4F4B24: 'call 0x57b2b0',
            0x4F4B29: 'mov dword ptr [ebp - 0x24], eax',
            0x4F4B32: 'cmp dword ptr [eax + 0x6d0], 8',
            0x4F4B43: 'je 0x4f4d17',
            0x4F4B4D: 'je 0x4f4b6d',
            0x4F4BEE: 'mov eax, dword ptr [ebp - 0x24]',
            0x4F4BF1: 'mov ecx, dword ptr [eax + 0x28]',
            0x4F4BF4: 'mov dword ptr [ecx + 0x6d0], 6',
            0x50DC4C: 'jne 0x50def6',
            0x50DC8C: 'cmp dword ptr [0x11b6aec], 0',
            0x50DCA4: 'mov ecx, dword ptr [eax + 0xe20]',
            0x50DCC7: 'call 0x581290',
            0x50DCD1: 'je 0x50dda7',
            0x50DCDD: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x50DCEC: 'mov cl, byte ptr [eax + 0x5e5]',
            0x50DD87: 'je 0x50dda7',
            0x50DEF1: 'jmp 0x50e067',
            0x50DF03: 'jne 0x50e067',
            0x50DF09: 'cmp dword ptr [0x11b6aec], 0',
            0x50DF21: 'mov edx, dword ptr [ecx + 0xe20]',
            0x50DF80: 'call 0x581290',
            0x50DF8A: 'je 0x50e067',
            0x50DF96: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x50DFA5: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x50E046: 'je 0x50e067',
            0x5300C3: 'cmp dword ptr [ecx + 0x6d0], 3',
            0x5300D2: 'cmp dword ptr [edx + 0x6d0], 8',
            0x530109: 'call 0x5813c0',
            0x53011B: 'cmp dword ptr [eax + 0x568], 1',
            0x530144: 'call eax',
            0x53014E: 'cmp dword ptr [ecx + 0x6d0], 1',
            0x530183: 'call 0x5813c0',
            0x530195: 'cmp dword ptr [eax + 0x568], 1',
            0x5301BE: 'call eax',
        },
    )
    witnesses(
        c,
        {
            219362: 'v212 = *(_DWORD *)(*(_DWORD *)(a2 + 40) + 1500);',
            219363: 'v228 = *(_BYTE *)(*(_DWORD *)(a2 + 40) + 1509);',
            219469: 'sub_549960() + 3616',
            219479: 'v200 != 0',
            219484: 'v219 > (double)v210',
            219487: 'v198 > (double)v199',
            219490: '+ 1393) = 1;',
            219492: 'v219 <= 0.20000000298023224',
            219504: '+ 1768) != 0',
            219669: 'sub_4CBF20(v192, 1)',
            224376: '1393) != 0 && sub_5813C0',
            224379: 'sub_438E30(v21, 29);',
            224482: '+ 1744) = a5;',
            214557: '1744) == 7',
            214568: '+ 356))',
            214574: 'dword_11B6AEC != 0',
            214579: 'sub_581290((int)v19, *(_DWORD *)(this + 1424))',
            214585: '+ 1500);',
            214586: '+ 1509);',
            214601: 'v14 == 18',
            214619: '+ 1509) == 20',
            214708: '11, 143);',
            214718: '+ 1744) = 6;',
            214729: 'v12 = sub_57B2B0(v19, *(_DWORD *)(this + 1424))',
            214749: '*(_DWORD *)(*(_DWORD *)(v12 + 40) + 1744) = 6;',
            224670: 'sub_581290((int)v21, *(_DWORD *)(this + 1424))',
            224684: 'v17 == 18',
            224724: '1744) == 3',
            224731: 'sub_581290((int)v15, *(_DWORD *)(this + 1424))',
            224746: 'v11 == 18',
            239919: 'sub_4F4300(a1);',
            239926: 'sub_50DC30(a1);',
            240055: '"BlockOk"',
            240061: 'sub_5813C0',
            240067: 'sub_5813C0',
            240076: 'sub_4F4300(a1);',
        },
    )


def count_examples(mapping, record):
    rows = table('現號', '值', '通知', '本機鍵', 'v89', 'B', '碼', 'j=6 寫點', 'T+', '新值')
    k = lookup(mapping, 11, 143)
    for layer, f, me, enabled, (n, value), mark in product(
        LAYERS, FS, (2, 7, 8), range(2), ((10, 2), (10, 7), (17, 7), (17, 8), (4, 3), (1, 1), (1, 3)), MARKS
    ):
        mine = permitted(f, False, 0, 0, 1, 0, me == 7)
        target = local_key(f, False, 0, True, 0, 1, 0, me == 2)
        a = notice(Ledger(), (19, n), mark, value, k, own=mine, other=target, enabled=enabled, f=f, layer=layer)
        if mark == 'BlockIn' and value == 7:
            prior = side(me, f=f)
            require((a.v89, target) == (prior.in89, prior.key), 'retry local')
        record(
            'block-count',
            layer,
            f,
            me,
            enabled,
            n,
            value,
            mark,
            int(mine),
            int(target),
            hx(a.v89),
            a.length,
            a.code,
            a.ledger.practice,
            hx(a.store),
            a.offset,
            a.after,
        )
        if (
            layer == 'Game'
            and not f
            and enabled
            and me != 8
            and (
                mark == 'BlockIn'
                and value in (2, 7)
                or mark == 'CatchIn'
                and value == 8
                or mark == 'BlockOut'
                and value in (1, 3)
                and n == 1
                or mark == 'BlockOk'
                and value in (3, 8)
                and n != 1
            )
        ):
            rows.append(
                row(
                    n,
                    value,
                    mark,
                    me,
                    hx(a.v89) or '—',
                    a.length if a.length is not None else '—',
                    a.code if a.code is not None else '—',
                    hx(a.store) or '—',
                    a.offset or '—',
                    a.after,
                )
            )
    return rows


def windows(idx, motions, mapping, record):
    result = {}
    for n, tag in product((6, 45, 147), LISTS):
        _, clip = candidates(idx, tag, motions[11, n][-1].name)
        w = window(clip.event_time('Block'))
        result[n, tag] = w, at(sweep(clip)[1], 'ShootOut')
        key = lookup(mapping, 11, n)
        for t, d, locked, k, (name, main, extra, rescue) in product(
            (0.125, 0.25, 0.625),
            (1, 2),
            range(2),
            (1, 2),
            (('七', 0, 0, 0), ('二', 0, 32767, 0), ('救', 32767, 0, 1), ('敗', 32767, 32767, 1)),
        ):
            enabled = stage(0, k, 0, 0, True, True).count
            m = measure(w, t, d=d, locked=locked, k=k, enabled=enabled, main=main, extra=extra, rescue=rescue)
            record(
                'block-measure',
                n,
                tag,
                clip.key,
                t,
                d,
                locked,
                k,
                name,
                main,
                extra,
                rescue,
                int(m.time),
                int(m.space),
                int(enabled),
                m.col,
                hx(DIAG[m.col - 1]) if m.col else '',
                int(m.col == 1),
                m.call.value,
                hx(m.call.site),
                hx(m.success),
                key,
                cell(key) if m.success else None,
            )
    return result


class Case(NamedTuple):
    name: str
    no: int
    k: int = 1
    flag: int = 1
    will: bool = True
    main: int = 0
    rescue: bool = False
    h124: int = 0
    seed352: bool = False


CASES = (
    Case('原局', 6, 2),
    Case('原灌', 6),
    Case('換號', 45),
    Case('關閉', 45, flag=0),
    Case('先差', 45, seed352=True),
    Case('先有一筆', 45, h124=1),
    Case('普通', 45, will=False),
    Case('補救', 45, main=32767, rescue=True),
    Case('主敗', 45, main=32767),
    Case('再換號', 147),
)


def different(state):
    return tuple(i for i, p in enumerate(WATCH) if state.data[p] != state.seen[i])


def views(state, value, k, enabled):
    """Same 19:10 BlockIn projected on three clients. Only 7 made the proposal."""
    for me in (7, 2, 8):
        before = state if me == 7 else Ledger()
        mine = permitted(0, False, 0, 0, 1, 0, me == 7)
        target = local_key(0, False, 0, True, 0, 1, 0, me == 2)
        a = notice(before, (19, 10), 'BlockIn', value, k, own=mine, other=target, enabled=enabled)
        yield me, before, a


def sides(case, tag, state, value, key, setup, tick, release, record, rows):
    require(tick < release, 'read the old number before the original ShootOut')
    by_client = tuple(views(state, value, key, setup.count))
    for me, before, a in by_client:
        # Nonzero projection at this instant, not a claim that A2B7F0 has run.
        entries = ';'.join(csv(e) for e in nonzero(a.ledger.data))
        record(
            'block-sides',
            case.name,
            tag,
            me,
            tick,
            release,
            case.no,
            key,
            value,
            int(setup.count),
            sparse(before.data),
            hx(a.v89),
            a.code,
            hx(a.store),
            a.offset,
            sparse(a.ledger.data),
            sparse(a.ledger.seen),
            int(setup.collect),
            entries,
        )
        if tag == 'M' and case.name in ('原局', '原灌', '換號', '再換號') and me != 8:
            rows.append(
                row(
                    case.name,
                    me,
                    tick,
                    release,
                    case.no,
                    key,
                    a.code if a.code is not None else '—',
                    a.offset or '—',
                    entries or '—',
                )
            )
    return next(a for me, _, a in by_client if me == 7)


def ledger_examples(windows, clips, mapping, record):
    contacts = table(
        '例', '本機', 'In 步', '原離手步', '對手 11 號', '候選列', 'v89 碼', '加 T+', '此時的非零格'
    )
    rows = table('例', 'K', '11 號', 'E', '列', '提／回', 'j=1', 'j=0', 'v89 取碼', '尚異序號')
    for case, tag in product(CASES, LISTS):
        label, n, k, flag, will, main, rescue, h124, seed = case
        setup = stage(0, k, 0, 0, flag, 0)
        t = 0.625 if n == 147 else 0.25
        key = lookup(mapping, 11, n)
        w, release = windows[n, tag]
        m = measure(w, t, k=k, will=will, main=main, rescue=rescue, enabled=setup.count)
        action = m.call
        state = Ledger()
        if seed:
            state = state.change(352)
        state = proposal(state, key, m)
        reply = accept(Host(h124=h124), 7, action.value, code=action.code, k=k).value
        value = initial = receive(action.code, reply).me
        require(action.code == 10 and m.time and m.space, 'exercise the same 19:10')
        order = 0
        codes = []
        for push, tick in enumerate(sweep(clips.logic[action.code, tag])[1], 1):
            for mark in tick.notices:
                if mark not in MARKS:
                    continue
                order += 1
                if order == 1:
                    require(mark == 'BlockIn', 'first accounting event of 19:10')
                    step = int(t / 0.125) + push
                    a = sides(case, tag, state, value, key, setup, step, release, record, contacts)
                else:
                    a = notice(
                        state, (19, action.code), mark, value, key, own=True, other=False, enabled=setup.count
                    )
                index = a.code - 1 if a.code else None
                record(
                    'block-book',
                    label,
                    tag,
                    order,
                    push,
                    mark,
                    value,
                    hx(a.v89),
                    a.length,
                    a.code,
                    hx(a.store),
                    a.offset,
                    a.after,
                    index,
                )
                if a.code is not None:
                    codes.append(a.code)
                value, state = a.after, a.ledger
        require(order == 3 and len(codes) == int(reply in (2, 7)), 'three markers, at most one hit')
        left = csv(i + 1 for i in different(state))
        code = codes[0] if codes else None
        j0, j1 = state.data[cell(key) : cell(key) + 2]
        record(
            'block-ledger',
            label,
            tag,
            k,
            n,
            key,
            t,
            flag,
            int(setup.after),
            int(will),
            main,
            int(rescue),
            h124,
            action.value,
            hx(action.site),
            hx(DIAG[m.col - 1]) if m.col else '',
            hx(m.success),
            reply,
            initial,
            state.data[0],
            j0,
            j1,
            code,
            left,
            len(nonzero(state.data)),
        )
        if tag == 'M':
            rows.append(
                row(
                    label,
                    k,
                    n,
                    int(setup.after),
                    key,
                    f'{action.value} / {reply}',
                    j1,
                    j0,
                    code if codes else '—',
                    left or '—',
                )
            )
    return rows, contacts


def move_examples(mapping, book, record):
    for n, t, value, enabled, add, raw, b0, b1 in product(
        (1, 6, 143), (0.125, 0.2), (1, 2), range(2), (-1, 0), (0, 32767), (0, 1, 2), (0, 255)
    ):
        k = lookup(mapping, 11, n)
        result = attempt(book, 21, 1, value, t, (11, n), draw=(raw, False), add=add)
        p = cell(k)
        state = seeded({p: b0, p + 1: b1}, {WATCH.index(p): b0} if p in WATCH else {})
        after = move(state, k, enabled, result.site)
        record(
            'block-move',
            n,
            t,
            value,
            enabled,
            add,
            raw,
            result.value,
            hx(result.site),
            b0,
            b1,
            int(after != state),
            after.data[cell(k)],
            after.data[cell(k, 1)],
            after.read()[0],
        )


def sparse(nums):
    return csv(f'{i}:{n}' for i, n in enumerate(nums) if n)


def seeded(values, saved):
    """Sparse T offsets and D indices. Omitted cells start at zero."""
    data = bytearray(SIZE)
    for p, v in values.items():
        require(0 <= p < SIZE, 'T offset')
        data[p] = v
    require(all(0 <= i < len(WATCH) for i in saved), 'D index')
    return Ledger(bytes(data), tuple(saved.get(i, 0) for i in range(len(WATCH))))


def cross_examples(mapping, book, stores, record):
    """Independent slices. A later read is always hypothetical and never reused by another row."""
    rows = table('例', '本機', 'T 非零（前）', 'D 非零（前）', '寫 T', 'v89 碼', '若再問', '彙總若到達')
    k = lookup(mapping, 11, 143)
    first = cell(k)
    require((k, first, cell(k, 6), WATCH[5]) == (76, 534, 540, first), 'motion 143')
    require(book.classes[143] == 2 and 143 not in book.mapping, 'unmapped class 2')
    require(stage(0, 1, 0, 0, True, False).collect, 'Game K1 collect gate')

    def example(label, me, before, after, writes=(), call=None):
        # Check against the actual PE stores, not the last-seen vector updates.
        replay = before
        for pc in writes:
            store = stores[pc]
            replay = replay.change(cell(k, store.col), store.change)
        require(replay.data == after.data, 'local byte writes')
        code = call.code if call else None
        if call:
            require(call.v89 == side(me, k=1).in89, 'same local gate')
        later = after.read()[0]
        entries = nonzero(after.data)
        spans = pages(len(entries))
        text = ';'.join(csv(e) for e in entries)
        record(
            'play-cross',
            label,
            me,
            k,
            sparse(before.data),
            sparse(before.seen),
            csv(map(hx, writes)),
            hx(call.v89) if call else '',
            code,
            sparse(after.data),
            sparse(after.seen),
            later,
            text,
            len(entries),
            csv(s.length for s in spans),
        )
        rows.append(
            row(
                label,
                me,
                sparse(before.data) or '—',
                sparse(before.seen) or '—',
                csv(map(hx, writes)) or '—',
                code if code is not None else '—',
                later,
                text or '—',
            )
        )

    # Only the named slice, not the prior diagnostic, exit or any other actor's table.
    for label, value, prev in (('列首', 1, 0), ('未中', 0, 0), ('列首繞回', 1, 255)):
        before = seeded({first: prev}, {5: prev})
        writes = (0x4F2D71,) if value else ()
        after = before.change(first) if value else before
        example(label, 7, before, after, writes)
    for label, me, initial, seen in (
        ('只讀', 7, {}, {}),
        ('已有差', 7, {534: 1}, {}),
        ('先有差', 7, {352: 2, 534: 1}, {}),
        ('只改尾欄', 2, {}, {}),
        ('列首已記', 2, {534: 1}, {5: 1}),
        ('列首未記', 2, {534: 1}, {}),
        ('旁觀', 8, {}, {}),
    ):
        before = seeded(initial, seen)
        tests = side(me, k=1)
        a = notice(before, (19, 10), 'BlockIn', 7, k, own=me == 7, other=tests.key, enabled=True)
        example(label, me, before, a.ledger, (a.store,) if a.store else (), a)
    before = seeded({first: 1, first + 1: 255}, {5: 1})
    result = attempt(book, 21, 1, 1, 0.125, (11, 143), draw=(32767, False), add=-1)
    after = move(before, k, True, result.site)
    example('兩格歸零', 7, before, after, (0x4E8EA8, 0x4E8EC7))
    return rows


def priority_examples(record):
    rows = table('例', '次', 'T 非零', 'D 非零（讀前）', '回', '改 i', 'D 非零（讀後）', '仍異序號')
    for label, values, saved in (
        ('兩異', {352: 2, 534: 7}, {}),
        ('只改尾欄', {540: 1}, {}),
        ('由非零歸零', {}, {5: 1}),
        ('比較四位元組', {534: 1}, {5: 257}),
        ('同值', {534: 1}, {5: 1}),
    ):
        state = seeded(values, saved)
        for n in range(1, 4):
            code, after = state.read()
            entry = (
                label,
                n,
                sparse(state.data),
                sparse(state.seen),
                code,
                code - 1 if code else None,
                sparse(after.seen),
                csv(i + 1 for i in different(after)),
            )
            record('play-priority', *entry)
            rows.append(row(*('—' if x is None or x == '' else x for x in entry)))
            state = after
            if not code:
                break
    return rows


def report(c, mapping, motions, book, stores, idx, clips, record, check):
    verify(c, stores)
    schedules = windows(idx, motions, mapping, record)
    ledger, contacts = ledger_examples(schedules, clips, mapping, record)
    counts = count_examples(mapping, record)
    move_examples(mapping, book, record)
    publish(
        'block-records.md',
        [
            '# 同樣值 7，為什麼 7034 能帶 0、4 或 5？',
            '',
            '[跨版判讀](../legacy.md) · [三層](play-modes.md) · [查表](playdata.md) · [寫入點](play-writes.md) · [灌籃](block-drive.md) · [通知](block-notices.md) · [工具](../../tools/audit/block_records.py)',
            '',
            '## 提案先加，通知才比',
            '',
            '`block-ledger`：分別取 M、F 選段表；下列 M。模式 F=0，Game 本機鍵 7 對投者 2，雙方 kind=1，非回放。這裡另給 6AEC 開（「關閉」除外），不沿用[到期試算](retry-due.md)的關閉條件；I+6744、Q、原 E 都零。E 指 `S+3616`。表和快照給零；「先差」另在判斷前給 T+352=1。',
            *ledger,
            '',
            '1. 假定已選中對手、可走 `4FFD50`。正面距 1、能力 40，時間 .25 秒（147 另給 .625 秒），各取清單實際 Block 查詢時間。`block-measure` 另掃 .125 秒、距 2、+1768 鎖定及各抽值，K=2 的例在 v1 清 E。',
            '2. 6AEC、E 和 T 都有才分欄。`5003CF/433/49A/4C1` 對應時間與空間兩者都過、只過時間、只過空間、都沒過，依次加 j=1/2/3/4。只在第一支另置 C+1393。此時還沒看 `5004CB` 的對手 +1768，也沒抽主判。`50CEC0` 回值非正，本機且另一物件有效時還可因這個旗問 `438E30(29)`。',
            '3. 主判過才有 `500B05` 加 j=0，**在** `500B09` 試 6A48、`500B82` 試改投**之前**。主敗另給補救才有 `501ED1`，兩者不相加。共同出口另加 T+0。預設給能改投、主抽及其他 raw=0、偶數支；普通關改投，主敗和補救主抽給 32767。',
            '4. `accept` 假定 H 收到，除「先有一筆」給 H+124=1 外用空位。`receive` 只取 +1744；假設 19:10 已起播、沒有插入。`block-book` 逐推取三次通知，**推數從套用算**。只記上面明列計次，不模擬其他角色更新。主例的第 5 推就是[改投篇](../retry.md)步 7。',
            '5. 取碼 0 是已問 v89 且沒有差異；— 是沒問。K=2 沒加也能問；先有一筆使這球回覆變零，先前加的 j=0 不會因本例沒問而撤回。`left` 是尚異的序號，不是已送出的值。',
            '',
            '## 在改成 143 之前查到哪一列',
            '',
            '`block-sides` 在第一個 `BlockIn` 分開看 7、2、8。只有 7 帶入提案所加的值；其餘兩端另從零起。給 2 先推，每步 .125，7 的提案後下一步套用。原離手步是 2 **若沒換段**的 `ShootOut`，不是改投的離手。非零格依[標記、列、欄、值](play-totals.md)列出，僅取此刻 T，不表示結束彙總已發生。',
            *contacts,
            '',
            '三個原灌籃段的離手都比 In 晚。`shot`、`row` 是給定號與候選列，不表示每端都執行了查表。`collect` 只看若到彙總入口能否通過，`entries` 則不論能否通過都列此時的非零格。假設先前沒別的改段，2 本機通過計次與人選檢查後，`4F4516/25` 讀到的是 2 的 6、45 或 147；值 7 走到 `4F49F7` 才變成 143。即使計次開，也不是把這次 j=6 加到 143 那列。8 在這組輸入兩邊都不過。',
            '',
            '## 看 7 自己，還是看 2 的鍵',
            '',
            '`block-count` 是**逐次獨立給值**，不表示每段都有每個通知。這裡另設對手當時為 11:143，雙方皆能找到；兩名角色分別在各自的本機試算，不共用 T。下表取 Game、F=0、6AEC 與 E 都開，T 和 D 全零。',
            *counts,
            '',
            '* `BlockIn`／`CatchIn` 先 `4F4300`。值 2、7 先查 **7 本人** `5813C0`；F=0 直接 `4F4431`，非零則限 kind=1 且（F&24h 非零或 F=128）才 `4F447B`。v89 內另有層別門。**還未按自己現號分流。**',
            '* `4F4488` 才試 6AEC、E、**對手鍵** `581290`；值 2/7/8 依對手當時組號查列。自己 19:10/13/18/20 且值 2 或 7，或 19:17 且值 8 並再找到人，T 有效才加 j=6。值 7 時，`4F49F7` 令對手變 11:143 比這次查號更晚。',
            '* `BlockOut` 走 `50DC30`，值 1 (`50DDA3`) 與值 3 (`50E063`) 都能加 j=6，兩支互斥，都要 6AEC、E、對手鍵及 T。**這裡沒有 v89。** 值 1 另有排球 2，值 3 不沿用它。',
            '* `BlockOk` 再看 7 本人與 kind=1，當下值 3/8 走 `530144`，1 走 `5301BE`，沒加 j=6。早先 7 若已寫成 6，這次就不問。',
            '* `19:17`、值 8 是反例。M 第 3 推先 `CatchIn` 後 `BlockOk`。`4F4B24` 依目標鍵查到球員記錄（C 的暫存名 `v12`），`4F4BF4` 寫的是 **該記錄 +40 指到的對手** +1744=6，自己仍是 8，所以後一鍵還能到 `530144`。可對查 `block-events`。',
            '',
            '## 11:143 的兩端與彙總',
            '',
            '`play-cross` 固定 Game、F=0、K=1、計次開。列 76，T 用位移、D 用索引，冒號後是值，未列為零。**逐列獨立**，只動指明的欄；v89 碼為本次，若再問則另假定同一端稍後又到 `A3E120`，不把假設的寫回算進 `Dafter`。最後一欄另將同一份 T 交[非零掃描](play-totals.md)，依序是標記、列、欄、值，分號隔筆。',
            *cross_examples(mapping, book, stores, record),
            '',
            '* 前三列只取另一次防守到 `4F2D48` 時的兩道檢查，表在，C+1744 依次給 1、0、1。只投影 `4F2D71`，不是完整提案例。',
            '* 中間七列只取 `19:10` 值 7 的 `BlockIn`，**另給**對手此時已在 `11:143`。7 本機取碼不加尾欄，2 本機加尾欄不取碼，8 本機兩者都沒有。不是把兩台 T 合成一張，也不是說[原改投](../retry.md)在 `4F49F7` 之前就讀到 143。',
            '* 末列為下節的第二下 D；減 1 和加 1 後兩格皆零，`7900` 不列，快照卻還有差。',
            '',
            '## 每問一次，寫回幾格',
            '',
            '`play-priority` 的「次」假設又走到 `A3E120`，不是同一個通知會連問。T 以位移:值、D 以索引:值表示；只顯示非零。`257` 只為區分比較寬度，並非零擴展 byte 寫得出來的值。',
            *priority_examples(record),
            '',
            '`block-move` 另試第二下 D 的 [4E8EA8](play-writes.md)。給 11:143、上次值 1、現號 1、.125 秒，另給加值 −1、偶數 raw=32767 抽敗，假定已到第二下判斷且計次開。j=0 原為 1 才能移成 0；j=1 原為 255 會加成 0。D 原先相等，若此後再問，回的反而是 6。這不是說回覆 5 會自行呼叫 v89。',
        ],
        check,
    )
