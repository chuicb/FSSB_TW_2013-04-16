"""What survives the first 11:2 choice? Static values on the two 49BDC0(0) paths; no traffic."""

from itertools import product
from typing import NamedTuple

from assist_clock import FAKE, SHOT
from assist_pass import X7
from assist_probe import display, document
from assist_shot import adjust, middle
from client import instructions, require, row, table
from court_queue import reset_exceptions
from creation_ui import csv, witnesses
from jumper_draw import compare, limits
from jumper_origin import GOAL, UNIT, Sector, sector, turn, world
from jumper_pool import Selection, choose, lookup, prefer, select
from jumper_relay import delivery, fields
from jumper_route import follow
from origins import nearest
from passing_precision import value, word
from passing_probe import hx
from passing_timing import LISTS
from releases import query_time
from solutions import SET, Solution, manifest
from steal_probe import number
from step_probe import reals
from step_spatial import fmt

TABLES = {
    'assist-origin': 'list no clip marker frame track offset local yaw at553D10 distance angle sector query shortQuery',
    'assist-aim': 'x7 value no raw20 mod20 prefer drawVA fallback count raw index child air duration',
    'assist-resolve': 'x7 C1780 raw first2412 first2413 second2412 second2413 threshold mark first1360 firstAction at2 secondAction at1',
    'assist-copy': 'no local short C1780 Q132 a8 B1356 C1784 Q156 a13 B1352 skipMore new65C0 visit apply',
}
CENTER = (6.75, 0, 0)
ORDERS = (FAKE, SHOT)
TOKEN = 10000


class Focus(NamedTuple):
    data: Sector
    time: float


def focus(grid, no, clip, sample):
    """The paired arm skips both queries. Do NOT transform the zero vector as a bone."""
    require(no in (1, 2), 'ordinary 11 pair')
    if no == 2:
        require(clip.event_time('ShootOut') is None, 'no key on paired branch')
        return Focus(sector(grid, (0, 0, 0)), 0.0)
    (index,) = (i for i, e in enumerate(clip.events) if e.name == 'ShootOut')
    e = clip.events[index]
    require(
        sample.event_offset == clip.offset + 411 + 69 * index and sample.fraction == e.fraction, 'shoot offset'
    )
    require((sample.position, sample.key) == nearest(clip.frames, e.fraction), 'ORIGIN time')
    o = sample.origin
    require(o.track == 59 and o.keys == sample.frames == clip.frames and o.first == e.fraction, 'ORIGIN key')
    _, yaw = turn(CENTER, GOAL)
    xyz = world(CENTER, yaw, UNIT, o.xyz)
    return Focus(sector(grid, xyz), query_time(clip.event_time('ShootOut')))


class Pick(NamedTuple):
    residue: int | None
    mode: int
    pool: Selection
    item: Solution


def pick(book, index, lane, token, raw, raw20=None):
    r, mode = prefer(8, lane.prefer, lane.basket, raw20)
    items = select(book[index], token, mode)
    result = choose(book, index, token, mode, raw)
    require(result is not None and result is lookup(book, index, token, result.index), 'both solution reads')
    return Pick(r, mode, items, result)


def again(before, redo, clear, raw):
    """One 53F300, even comparison, 6AF4 off. Only read the supplied sample on +2412."""
    if redo:
        require(raw is not None, 'new sample for this call')
        return '再抽', TOKEN if compare(80, False, raw) else 0
    return ('清零', 0) if clear else ('保留', before)


def verdict(lane, bonus, raw):
    a = adjust(middle(lane.basket), 0, lane.near, bonus)
    h = limits(a.added).effective
    return h, a.mark, TOKEN if compare(h, False, raw) else 0


def repeated(lane, bonus, raw, flags, probes):
    """One initial draw; then two visits, NOT two independent initial draws."""
    h, mark, start = verdict(lane, bonus, raw)
    a, fake = again(start, *flags[:2], probes[0])
    b, shot = again(fake, *flags[2:], probes[1])
    return h, mark, start, a, fake, b, shot


def verify(c):
    instructions(
        c,
        {
            0x49C064: 'call edx',
            0x49C066: 'fldz',
            0x49C068: 'fstp dword ptr [ebp - 0xac]',
            0x49C06E: 'fldz',
            0x49C070: 'fstp dword ptr [ebp - 0xa8]',
            0x49C076: 'fldz',
            0x49C078: 'fstp dword ptr [ebp - 0xa4]',
            0x49C07E: 'fldz',
            0x49C080: 'fstp dword ptr [ebp - 0x5c]',
            0x49C0BA: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x49C0CD: 'call 0x53ec60',
            0x49C0D7: 'jne 0x49c1f7',
            0x49C166: 'call 0x534dc0',
            0x49C16D: 'mov dword ptr [ebp - 0xac], ecx',
            0x49C176: 'mov dword ptr [ebp - 0xa8], edx',
            0x49C17F: 'mov dword ptr [ebp - 0xa4], eax',
            0x49C1E3: 'call 0x534cf0',
            0x49C1E8: 'fstp dword ptr [ebp - 0x5c]',
            0x49C1FD: 'cmp dword ptr [edx + 0x5f4], 0xc',
            0x49C204: 'jne 0x49c31f',
            0x49C329: 'call 0x5813c0',
            0x49C333: 'je 0x49cff6',
            0x49CE98: 'call 0x53ee00',
            0x49CEAA: 'call 0x53ece0',
            0x49CEB4: 'je 0x49cf53',
            0x49CF59: 'call 0x53f300',
            0x49CF64: 'mov edx, dword ptr [ecx + 0x62c]',
            0x49CF71: 'call 0x540830',
            0x49CF83: 'mov edx, dword ptr [ecx + 0x550]',
            0x49CF8F: 'mov ecx, dword ptr [ebp - 0xac]',
            0x49CF97: 'mov edx, dword ptr [ebp - 0xa8]',
            0x49CFA0: 'mov ecx, dword ptr [ebp - 0xa4]',
            0x49CFB5: 'add eax, 0x558',
            0x49CFC7: 'add edx, 0x554',
            0x49CFED: 'call eax',
            0x49CFF1: 'call 0x553d10',
            0x49CFFC: 'cmp dword ptr [ecx + 0x568], 0',
            0x49D003: 'jne 0x49d557',
            0x49D563: 'mov eax, dword ptr [edx + 0x558]',
            0x49D576: 'mov eax, dword ptr [edx + 0x550]',
            0x49D589: 'mov eax, dword ptr [edx + 0x554]',
            0x49D5AD: 'call eax',
            0x49D5B1: 'call 0x5542e0',
            0x49D5C2: 'mov dword ptr [edx + 0x518], eax',
            0x49D633: 'mov ecx, dword ptr [eax + 0x550]',
            0x49D639: 'mov dword ptr [ebp - 0x7c], ecx',
            0x49D648: 'mov ecx, dword ptr [eax + 0x554]',
            0x49D64E: 'mov dword ptr [ebp - 0x78], ecx',
            0x49D65D: 'mov ecx, dword ptr [eax + 0x558]',
            0x49D663: 'mov dword ptr [ebp - 0x74], ecx',
            0x540839: 'mov dword ptr [ebp - 4], 0',
            0x540843: 'cmp dword ptr [eax + 0x5f4], 0xb',
            0x540856: 'cmp edx, 0x39',
            0x540865: 'cmp ecx, 0x14',
            0x540874: 'cmp eax, 0x2e',
            0x54087C: 'cmp dword ptr [ecx + 0x5f4], 0xc',
            0x540883: 'jne 0x5408bf',
            0x5408C9: 'push 1',
            0x5408CC: 'fld dword ptr [0x107ea78]',
            0x5408E2: 'call 0x53ad80',
            0x54092F: 'call 0x53a560',
            0x540934: 'fstp dword ptr [ebp - 8]',
            0x54093B: 'jne 0x54096f',
            0x540940: 'fcomp qword ptr [0x107ab28]',
            0x54094B: 'jp 0x54096f',
            0x54094D: 'call 0xaeaa00',
            0x540953: 'mov ecx, 0x14',
            0x54095A: 'cmp edx, 3',
            0x54095D: 'jne 0x540968',
            0x54095F: 'mov dword ptr [ebp - 4], 1',
            0x540968: 'mov dword ptr [ebp - 4], 0',
            0x540975: 'cmp dword ptr [ebp - 0x14], 6',
            0x540979: 'je 0x540980',
            0x540A43: 'mov eax, dword ptr [ebp - 4]',
            0x49D6A7: 'call eax',
            0x49D6B3: 'call 0x5813c0',
            0x49D6BD: 'je 0x49d7aa',
            0x49D6C9: 'mov ecx, dword ptr [eax + 0x6f8]',
            0x49D6D6: 'mov eax, dword ptr [edx + 0x6f4]',
            0x49D6E9: 'mov eax, dword ptr [edx + 0x55c]',
            0x49D6FC: 'mov eax, dword ptr [edx + 0x558]',
            0x49D70F: 'mov eax, dword ptr [edx + 0x554]',
            0x49D722: 'mov eax, dword ptr [edx + 0x550]',
            0x49D72A: 'fld dword ptr [ebp - 0x5c]',
            0x49D767: 'movzx ecx, byte ptr [eax + 0x5f8]',
            0x49D775: 'mov eax, dword ptr [edx + 0x5f4]',
            0x49D7A8: 'call eax',
            0x49D7BD: 'call 0x5493e0',
            0xA4FD7C: 'mov byte ptr [eax + 0x6c], 0',
            0xA50121: 'mov byte ptr [edx + 0x65], 0',
            0xA50135: 'mov dword ptr [0x11b65c0], 3',
            0xA187B0: 'call 0x4e2e80',
            0xA187B5: 'jmp 0xa19cd1',
            0xA19CDA: 'call 0x549550',
            0xA19CE6: 'jmp 0xa17cde',
            0x4E2F1D: 'call 0x5813c0',
            0x4E2F27: 'jne 0x4e2f7d',
            0x4E2F38: 'mov dword ptr [edx + 0x550], eax',
            0x4E2F4D: 'mov dword ptr [edx + 0x554], eax',
            0x4E2F62: 'mov dword ptr [edx + 0x558], eax',
            0x4E2F77: 'mov dword ptr [edx + 0x55c], eax',
            0x4E2FB3: 'mov eax, dword ptr [ebp + 0x20]',
            0x4E2FB6: 'mov dword ptr [edx + 0x54c], eax',
            0x4E3027: 'mov ecx, dword ptr [ebp + 0x34]',
            0x4E302A: 'mov dword ptr [eax + 0x548], ecx',
            0x52C5A7: 'push 0',
            0x52C5A9: 'push 0',
            0x52C5AB: 'push 0',
            0x52C5AD: 'push 0',
            0x52C5AF: 'push 0',
            0x52C5B1: 'push 0',
            0x4E6551: 'push 0',
            0x4E6553: 'push 0',
            0x4E6555: 'push 0',
            0x4E6557: 'push 0',
            0x4E6559: 'push 0',
            0x4E655B: 'push 0',
        },
    )
    reals(c, {0x5408CC: 2.8, 0x540940: 8})
    witnesses(
        c,
        {
            174813: 'v110 = 0.0',
            174814: 'v111 = 0.0',
            174815: 'v112 = 0.0',
            174816: 'v121 = 0.0',
            174821: '53EC60',
            174846: '534DC0',
            174853: '534CF0',
            174970: '540830',
            174972: 'v110',
            174973: 'v111',
            174974: 'v112',
            174978: '553D10',
            175147: '5542E0',
            175172: 'v121',
            175177: '445',
            175178: '446',
            207385: '1356) = a8',
            207391: '1352) = a13',
            246811: 'v2 == 4 || v2 == 5',
            246971: '80.0',
            246976: '1360) = 0',
            257448: 'AEAA00',
            257450: '5542E0',
        },
    )
    for near, raw in ((True, None), (False, 3), (False, 4)):
        take = {0x540883}
        if near:
            take.add(0x54093B)
        elif raw != 3:
            take.add(0x54095D)
        calls = [p for p, op, *_ in follow(c.asm(0x540830), 0x540830, 0x540A46, take) if op == 'call']
        require(calls == [0x5408E2, 0x54092F] + ([] if near else [0x54094D]), 'ordinary preference')


def copies(c, record):
    skip = reset_exceptions(c)
    require(2 in skip and 1 not in skip, 'only 11:2 skips')
    for short in range(2):
        data = {n: (label, q, arg, dst) for n, _, label, *_, q, arg, _, dst in fields(c, short)}
        require(
            data[11] == ('C1780', 132, 'a8', 'B1356') and data[12] == ('C1784', 156, 'a13', 'B1352'),
            '1007 extras',
        )
        for no, local, bonus in product((2, 1), range(2), range(3)):
            _, put, visit, apply, remove, copy = delivery(False, False, local, 1, True)
            require(put == visit == apply == remove == copy == int(not local), 'no loopback here')
            vals = []
            for n in (bonus, 7):
                vals.extend((n, n, n if apply else None, n if apply else 0))
            record(
                'assist-copy', no, local, short, *vals, int(no in skip), None if no in skip else 3, visit, apply
            )


def report(c, sc, clips, layouts, book, record, check):
    verify(c)
    copies(c, record)
    grid = manifest(sc.game_config[SET])[0]
    rows = table('表', '號', '取鍵', '送入座標', '水平距', '角值', 'sector', '查詢秒', '短值還原')
    foci = {}
    for tag, pair in product(LISTS, ORDERS):
        no = pair[1]
        clip = clips[tag][pair]
        sample = sc.origins[clip.source, clip.index] if pair == SHOT else None
        a = focus(grid, no, clip, sample)
        d, t = a
        require(d.index == (27 if no == 2 else 13), 'fixture sector')
        if sample:
            o = sample.origin
            track = sample.event_offset, sample.key, o.track, o.offset, fmt(o.xyz), turn(CENTER, GOAL)[1]
        else:
            track = (None,) * 6
        vals = fmt(d.canonical), number(d.radius), d.yaw, d.index, number(t), number(value(word(t)))
        record('assist-origin', tag, no, clip.key, *track, *vals)
        rows.append(row(tag, no, display(track[1]), *vals))
        foci[tag, no] = a
    poolrows = table('7 的 X', '值', '號', '餘 20', '偏好', '退全串', '可選', '序號 0 秒')
    for x, token, pair in product(X7, (TOKEN, 0), ORDERS):
        no = pair[1]
        lane = layouts[1, x]
        require(
            lane == layouts[2, x]._replace(width=lane.width, weight=lane.weight, limit=lane.limit),
            'same shot geometry',
        )
        index = foci['M', no].data.index
        for raw20 in (None,) if lane.prefer else (3, 4):
            a = pick(book, index, lane, token, 0, raw20)
            (r, mode, choices, item) = a
            require(
                len(choices.indices) == ((1 if token else 3) if no == 2 else (4 if token else 6)), 'subset size'
            )
            for raw in range(len(choices.indices)):
                sol = pick(book, index, lane, token, raw, raw20).item
                record(
                    'assist-aim',
                    x,
                    token,
                    no,
                    raw20,
                    r,
                    mode,
                    hx(choices.site),
                    int(choices.fallback),
                    len(choices.indices),
                    raw,
                    sol.index,
                    sol.child,
                    int(sol.air),
                    sol.duration,
                )
            poolrows.append(
                row(x, token, no, display(r), mode, int(choices.fallback), csv(choices.indices), item.duration)
            )
    for x, b, raw, *flags in product(X7, (0, 2), (5000, 30000), *([range(2)] * 4)):
        h, *values = repeated(layouts[1, x], b, raw, flags, (30000, 5000))
        record('assist-resolve', x, b, raw, *flags, number(h), *values)
    document(
        'aim',
        '一個 D，兩次取解：先對原點，再對出手鍵',
        [
            [
                '## 11:2 沒查 ORIGIN，為何還能選解？',
                '',
                '沿[兩次套組](assist-turn.md)，`49C064` v32 回來後，`49C066…80` 將三個座標及查詢秒各置 0。`11:2` 有配對，`49C0D7 → 49C1F7 → 49C31F`，**不是查不到事件補 .1f，也不是拿角色所在點**。送 `553D10` 的是三個原始 0。',
                '',
                '`11:1` 沒配對。用[接到的點](assist-pass.md)和 L+356 轉向，+28=49152，單位縮放，依[既有座標算法](jumper-origin.md)。只用 `ShootOut` 的 ORIGIN，不是 BALL。第一份從世界原點量，第二份重新取樣；C+1580 在兩次都是 8。',
                *rows,
                '',
                '時間是 v28 的 a9。`assist-origin` 的 marker 和 offset 分別是事件與軌跡鍵的 SAP 偏移。F 的 ShootOut 是第二個檔內事件，不能假設第一個就是。',
            ],
            [
                '## 一次出手測試不等於只抽一次',
                '',
                '兩個號都不是類別 4/5，也不是 53/55/64。`49CF59` 問 `53F300`，主例 +2412/2413 都關，兩次保留[按鍵時](assist-shot.md)測得的值。`assist-resolve` 另給每次兩旗：重測優先，用 80、偶、第一回備 30000，第二回備 5000。若只第一回清零，第二回保留的就是零。沒有推定誰開旗。',
                '',
                '`49CF71` 仍各問一次 `540830`。區 8，2.8f 內有人不用抽偏好，否則距 L 小於 8 才抽。再用 `49CFF1` 選序號。正值不分偏好；這兩區非正串都沒有 air，選 air 必退回整串。表列各餘數對應的原序號，末欄僅列 **0 號**。',
                *poolrows,
                '',
                '`49D003` 直接跳 `49D557`，`49D5B1` 重查，`49D5C2` 寫 B+1304，沒有抽第三個序號。兩次 J 各留自己的三欄。即使第一個成功解是 1.545998，若轉出手且兩次都取成功序號 0，離手用的是第二個 **0.969211**；13 無則不把第一個解當成出手。',
            ],
            [
                '## 1007 第十一欄去哪裡',
                '',
                '本機 `52C60A` 和 `4E65B4` 的 a8、a13 都給 0，故 `4E2FB6 / 302A` 把 B+1356、+1352 寫 0。兩次本機 v28 卻從 **C+1780、+1784** 讀，若其他端照[1007 對照表](jumper-relay.md)套用，Q+132、+156 交 a8、a13，寫對方的 **B**，不是對方的 C+1780 或 S+3609。查詢秒在 Q+128，不填 Q+112。',
                '',
                '`assist-copy` 令 +1784=7 作區別，local=1 代表發起端自己，讀回同鍵被略過，空白 a8/a13 表示沒有這次套用；末值列原本機寫入。local=0 另給階段 1、找到人、687C 關、兩次都能套。`11:2` 略過 H 的深一層清理，`11:1` 才寫 65C0=3。`A187B5 → A19CD1 → A19CE6` 可再取一列，**不保證**兩次之間有角色推進。見[逐步表](assist-series.md)。',
            ],
        ],
        check,
    )
    return foci
