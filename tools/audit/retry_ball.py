"""One B.v23 per pass. A direct 3 and a queued 2 do not reset the same clock; a return is neither."""

from itertools import product
from typing import NamedTuple

from board_predict import Read
from client import instructions, require, row, single, table
from creation_ui import witnesses
from jumper_ball import DT, Clocks, advance, launch
from jumper_curve import sample, show
from jumper_shared import visible
from passing_probe import slots
from pick_flight import Contact
from pick_ground import samples, sounds
from pick_probe import BALL
from pick_space import FLOOR
from retry_probe import document
from retry_view import point
from steal_probe import number
from step_probe import reals
from step_spatial import ZERO, fmt

TABLES = {
    'retry-ball': 'case step Cprobe expired early write3 pre1272 pre1280 queue B1272 B1276 B1280 B1312 B1320 source status fromD B1212 Y below contacts key3',
    'retry-start': 'case due branch queue oldTime oldPoint fin velocity after1272 after1280 after1312 point firstGround firstRead',
    'retry-anchor': 'case carry shared lag Dstep step B1272 B1280 fromD inputWorld source B1212 diff',
    'retry-ground': 'case step n moment point incoming outgoing key3 readStep',
    'retry-fork': 'case step due old1280 B1272 B1280 B1312 actualY ifQueue2 ifSkip',
}


class Turn(NamedTuple):
    step: int
    before: Clocks  # before the queue, after direct write
    queue: int | None
    after: Clocks
    ball: Read
    source: str
    status: bool | None
    from_d: bool
    anchor: tuple | None
    contacts: tuple[Contact, ...] = ()

    @property
    def thumps(self):
        return sum(thump(h) for h in self.contacts)


def thump(h):
    return int(sounds(True, 'Coll_Ground', h.incoming, True)[0])


def flight(x, piece, d, *, carry=0.0, same=True, initial=ZERO, backup=1, loose=0.0):
    """All frames from C ShootOut to the end of this probe. X reflected throughout. No other writes."""
    item = x.item
    require(not item.air and carry >= 0 and loose >= 0, 'non-air and nonnegative clocks')
    w = point(x, piece)
    b = Clocks(1, single(carry), loose, (x.time.release - x.time.guard.inside) * DT)
    for j in range(x.time.release, x.frames[-1].step + 1):
        if j == x.time.release:
            b = b._replace(state=3)
        frame = x.at(j)
        request = frame.decision.request if frame.decision else None
        old = b
        if request == 2:
            require(b.state == 3, 'one queued drop from 3')
            backup = b.state
            q = launch(item, mirror=True)
            loose_path = samples(q.position, q.velocity, [DT] * (x.frames[-1].step - j + 1), clock=b.loose)
        b = advance(b, DT, request)
        status = anchor = None
        ground = ()
        shared = False
        if b.state == 2:
            u = next(loose_path)
            require((u.total, u.clock) == (b.total, b.loose), 'flight and B clocks')
            site = '剛體'
            z = u.result.point
            ground = u.new
        else:
            require(b.state == 3, 'release or held 3')
            shared = bool(same and j > d.shoot)
            anchor = visible(same, j, d.shoot, w, initial)
            r = sample(item, b.total, anchor, True)
            require(r.ok is not None and r.point is not None, 'finite sample with output')
            site, status, z = r.kind, r.ok, r.point
        read = Read(z, b.loose, b.state, backup, x.copied.token)
        yield Turn(j, old, request, b, read, site, status, shared, anchor, ground)


def fork(x, t, due):
    """Substitute either decision for the same pre-queue B at expiry. Don't feed it back into the shot."""
    q = launch(x.item, mirror=True)
    for i, a in enumerate(samples(q.position, q.velocity, [DT] * t)):
        time = single(due.before.total + (i + 1) * DT)
        b = sample(x.item, time, mirror=True)
        require(b.kind == '外推', 'expiry passed duration')
        yield due.step + i, a.result.point, b.point


def verify(c):
    slots(c, BALL, {23: 0x480B30, 35: 0x47C800, 48: 0x47CA70, 55: 0x47CC10, 56: 0x47CC40})
    instructions(
        c,
        {
            0x49BF3F: 'mov eax, dword ptr [edx + 0x48]',
            0x49BF42: 'call eax',
            0x49BF46: 'call 0x5542e0',
            0x49BF57: 'mov dword ptr [edx + 0x518], eax',
            0x4E4369: 'mov byte ptr [ecx + 0x539], 1',
            0x4E43C2: 'jmp 0x4e64b4',
            0x4E59C6: 'call 0x480650',
            0x4E59FF: 'call 0x5de720',
            0x4E5A39: 'call eax',
            0x4E5A4D: 'call 0x5ded00',
            0x4E5A57: 'je 0x4e5c35',
            0x4E5C4E: 'call 0x5de6a0',
            0x4E5C82: 'mov eax, dword ptr [edx + 0xdc]',
            0x4E5C88: 'call eax',
            0x4E626A: 'call 0xb3ae20',
            0x4E627C: 'add eax, 0x4bc',
            0x4E6287: 'mov dword ptr [eax], ecx',
            0x4E628F: 'mov dword ptr [eax + 4], edx',
            0x4E6298: 'mov dword ptr [eax + 8], ecx',
            0x48052C: 'fstp dword ptr [eax + 0x500]',
            0x480535: 'mov byte ptr [ecx + 0x539], 0',
            0x480763: 'fstp qword ptr [ecx + 0x528]',
            0x480771: 'fstp dword ptr [edx + 0x500]',
            0x4807EB: 'mov ecx, dword ptr [eax + 0x4f8]',
            0x4807F1: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4807FD: 'mov dword ptr [edx + 0x4f8], 2',
            0x48083B: 'call eax',
            0x480872: 'call edx',
            0x480A78: 'call 0x916950',
            0x480BC5: 'call 0x4806a0',
            0x480BDF: 'call 0x480730',
            0x480BFD: 'call 0x481d90',
            0x480C6D: 'cmp dword ptr [edx + 0x4f8], 1',
            0x480C7F: 'fadd qword ptr [eax + 0x528]',
            0x480C8B: 'fstp qword ptr [ecx + 0x528]',
            0x480C9C: 'cmp dword ptr [edx + 0x4f8], 3',
            0x480CBA: 'fstp dword ptr [ecx + 0x500]',
            0x480CC6: 'cmp dword ptr [edx + 0x518], 0',
            0x480CD5: 'add eax, 0x4bc',
            0x480CE2: 'fld dword ptr [ecx + 0x500]',
            0x480CF7: 'call 0x5de030',
            0x480CFC: 'jmp 0x480fdc',
            0x480D07: 'cmp dword ptr [eax + 0x4f8], 2',
            0x480D29: 'fstp dword ptr [edx + 0x500]',
            0x480D38: 'fadd qword ptr [eax + 0x520]',
            0x480D44: 'fstp qword ptr [ecx + 0x520]',
            0x480DC5: 'call 0x5ce950',
            0x480DFD: 'call eax',
            0x480E05: 'movzx edx, byte ptr [ecx + 0x543]',
            0x480E0E: 'je 0x480e3c',
            0x480E3A: 'call edx',
            0x480F5A: 'fcomp qword ptr [0x107ab40]',
            0x480F69: 'push 3',
            0x480F8C: 'call 0x55f230',
        },
    )
    instructions(
        c,
        {
            0x5DDE83: 'fld dword ptr [ecx + 0x58]',
            0x5DDE86: 'fchs',
            0x5DDE8B: 'fstp dword ptr [edx + 0x58]',
            0x5DE03F: 'fld dword ptr [ebp + 8]',
            0x5DE048: 'fld dword ptr [eax + 4]',
            0x5DE04B: 'fcompp',
            0x5DE052: 'jp 0x5de127',
            0x5DE061: 'fsub dword ptr [ecx + 4]',
            0x5DE064: 'fstp dword ptr [ebp - 0x20]',
            0x5DE06C: 'fld dword ptr [0x1079e80]',
            0x5DE0F1: 'mov dword ptr [edx], ecx',
            0x5DE0F6: 'mov dword ptr [edx + 4], ecx',
            0x5DE0FC: 'mov dword ptr [edx + 8], eax',
            0x5DE108: 'call 0x5544c0',
            0x5DE119: 'fchs',
            0x5DE11E: 'fstp dword ptr [ecx]',
            0x5DE120: 'xor al, al',
        },
    )
    reals(c, {0x480F5A: 0.5, 0x5DE06C: -9.8})
    witnesses(
        c,
        {
            163702: '*(this + 165) = 0.0;',
            163703: '*((float *)this + 320) = 0.0;',
            163709: '*((_DWORD *)this + 319) = *((_DWORD *)this + 318);',
            163710: '*((_DWORD *)this + 318) = 2;',
            163817: 'while ( *(_DWORD *)(this + 1420) != 0 )',
            163826: 'sub_480730((double *)this);',
            163854: '*(float *)(this + 1280) = *(float *)(this + 1280) + a2;',
            163856: 'his + 1304), *(float *)(this + 1280), (float *)(this + 1212));',
            163859: '*(float *)(this + 1280) = *(float *)(this + 1280) + a2;',
            163860: '*(double *)(this + 1312) = a2 + *(double *)(this + 1312);',
            163872: 'int *))(*(_DWORD *)this + 192))(this, v12[0], v12[1], v12[2]);',
            163873: 'if ( *(_BYTE *)(this + 1347) != 0 )',
            163882: 'if ( v4 == 0 && *((float *)i + 6) > 0.5 )',
            163885: 'sub_55F230(v5, 3, 0);',
            208043: '*(_BYTE *)(*((_DWORD *)v61 + 372) + 1337) = 1;',
            208322: 'sub_480650(*((int **)v61 + 372), 2);',
            208325: 'v29 = sub_5DE720(*(_DWORD *)(*((_DWORD *)v61 + 372) + 1304), v128, 0);',
            208364: 'v31 = sub_5DE6A0(*(_DWORD *)(*((_DWORD *)v61 + 372) + 1304), v124);',
            244545: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1272) = 3;',
            330416: '*(float *)(this + 88) = -*(float *)(this + 88);',
            330561: 'if ( *(float *)(this + 4) >= (double)a2 )',
            330658: 'v56 = a2 - *(float *)(this + 4);',
            330660: '*(float *)&v57[1] = -9.8f;',
            330662: 'v13 = sub_487C60((float *)(this + 52), v37, v56);',
            330663: 'v17 = v56 * 0.5 * v56;',
            330666: 'v5 = sub_487CB0(v4, v35, (float *)(this + 40));',
            330667: '*a3 = *v5;',
            330668: 'a3[1] = v5[1];',
            330669: 'a3[2] = v5[2];',
            330671: '*a3 = -*a3;',
            330672: 'return 0;',
        },
    )


def report(c, data, pieces, drawings, record, check):
    verify(c)
    frames = {}
    short = table('例', '步', '比', '排', '主／備', '1280', '1312', '來自', '回', 'Y')
    bounce = table('例', '步', '累時', '新接地', '當步末 Y', '首次讀到')
    first = table('帶入', '共用', 'D 寫', 'B 步', 'B 秒', '可讀新值', '來源', 'B+1212')
    for name, x in data.items():
        p = pieces[x.tag]
        d = drawings[name]
        group = frames[name] = {w.step: w for w in flight(x, p, d)}
        due = x.expiry
        before, z = group[due.step - 1], group[due.step]
        queued = due.decision.request == 2
        require(queued == (z.after.state == 2), 'only 480730 consumes drop')
        moments = []
        for j, w in group.items():
            a = w.ball
            f = x.at(j)
            y = a.point[1]
            status = None if w.status is None else int(w.status)
            record(
                'retry-ball',
                name,
                j,
                number(f.probe),
                int(j == due.step),
                int(j == due.step and not queued),
                int(j == x.time.release),
                w.before.state,
                number(w.before.total),
                w.queue,
                a.state,
                a.backup,
                number(w.after.total),
                number(a.clock),
                number(w.after.held),
                w.source,
                status,
                int(w.from_d),
                fmt(a.point),
                number(y),
                int(y < FLOOR),
                len(w.contacts),
                w.thumps,
            )
            if name in ('先備失', '換段後', '離手後') and j in (
                x.time.release,
                due.step - 1,
                due.step,
                due.step + 1,
                19,
                20,
                21,
            ):
                short.append(
                    row(
                        name,
                        j,
                        number(f.probe) or '—',
                        w.queue or '—',
                        f'{a.state}/{a.backup}',
                        number(w.after.total),
                        number(a.clock),
                        w.source,
                        status if status is not None else '—',
                        number(y),
                    )
                )
            for n, h in enumerate(w.contacts):
                record(
                    'retry-ground',
                    name,
                    j,
                    n,
                    number(h.moment),
                    fmt(h.point),
                    number(h.incoming),
                    number(h.outgoing),
                    thump(h),
                    j + 1,
                )
                moments.append(j)
                if name in ('先備失', '換段後', '失序1', '失序2', '失序3', '失序4'):
                    bounce.append(row(name, j, number(a.clock), number(h.moment), number(y), j + 1))
        m = moments[0] if moments else None
        q = launch(x.item, mirror=True) if queued else None
        record(
            'retry-start',
            name,
            due.step,
            due.decision.reason,
            z.queue,
            number(before.after.total),
            fmt(before.ball.point),
            show(q.position if q else None),
            show(q.velocity if q else None),
            z.after.state,
            number(z.after.total),
            number(z.after.loose),
            fmt(z.ball.point),
            m,
            m + 1 if m is not None else None,
        )
        for j, u, v in fork(x, x.frames[-1].step - due.step + 1, z):
            y = group[j]
            require(y.ball.point == (u if queued else v), 'fork agrees')
            record(
                'retry-fork',
                name,
                j,
                due.step,
                number(z.before.total),
                y.ball.state,
                number(y.after.total),
                number(y.ball.clock),
                number(y.ball.point[1]),
                number(u[1]),
                number(v[1]),
            )
        if name not in ('先備中', '先備失', '女失', '短失', '換段後', '離手後', '殘中退', '十三七先'):
            continue
        for carry, lag in product((0, 0.5), range(2)):
            at = d.shoot + lag
            paths = [flight(x, p, d._replace(shoot=at), carry=carry, same=same) for same in range(2)]
            for two in zip(*paths, strict=True):
                for same, w in enumerate(two):
                    record(
                        'retry-anchor',
                        name,
                        number(carry),
                        same,
                        lag,
                        at,
                        w.step,
                        w.after.state,
                        number(w.after.total),
                        int(w.from_d),
                        show(w.anchor),
                        w.source,
                        fmt(w.ball.point),
                        int(w.ball.point != two[0].ball.point),
                    )
                    if name == '先備失' and not lag and w.step in (at, at + 1, at + 2):
                        first.append(
                            row(
                                number(carry),
                                same,
                                at,
                                w.step,
                                number(w.after.total),
                                int(w.from_d),
                                w.source,
                                fmt(w.ball.point),
                            )
                        )
    document(
        'ball',
        '先退後，球 3 也會往下走',
        [
            [
                '## 到期當步，先不要把球算在手上',
                '',
                '假設 [B 是同一物件](pick-view.md)，In 步更新前給主／備 1/1，+1280、兩個 double 先給 0，沒有其他請求。`53A290` 直寫 3，不改備份。每步 C 完才到 B。`retry-ball` 從離手列至 26，pre 欄在**直寫之後、消化之前**。即使加分例也另給這段期間沒有重置。',
                *short,
                '',
                '* **排 2**：`4E59C6` 先排，給 B+1072/1144 解末位置及末速（本篇非 air、X 反向）。還在組 11 時 `4E626A` 後另寫的是 C2+1212。`480BDF → 480730` 才把 3 備到 +1276、主置 2，清 float +1280 和 double +1320。當步 B 再加 +1280 與 double +1312，進[剛體](pick-flight.md)。',
                '* **先退**：`4E43C2` 沒排。給同一個 B 繼續更新，+1280 照加，不加 +1312。`480CF7` 的 **輸出地址就是 B+1212**，`480CFC` 不判返回值。過 T 仍以 u=f(+1280−T) 用 fin、末速和重力算三軸、寫點、反 X，最後才回 0。**沒有在這裡折地**。低於球心地板 .12f 或出現負 Y 都是切片的數值，不是聲稱實際能看見球穿地。',
                '* `retry-fork` 以同一步的 B 另給排與不排，逐筆核對吻合的那支。`retry-start` 的 fin、velocity 只在實際有排的列填。',
            ],
            [
                '## +88 何時能改位置',
                '',
                '給[共用物件](retry-view.md)、+88 初零，B 在 D2 前。`retry-anchor` 的 inputWorld 是傳給取樣式的世界點。fromD 表示物件已能讀到新值，**不是**說每一段都會取用。diff 對同 carry、lag 而不共用的一列。',
                *first,
                '',
                '帶入 .5 是[舊鐘](jumper-ball.md)對照，只換 float +1280。剛體一律重起，非 air 的後段與逾時外推也不用 +88。',
            ],
            [
                '## 若球一直未被取走',
                '',
                '以下只列截至 26 新跨到的接地；從發射重算，篩當窗，`retry-ground` 的 n 從各窗 0 起。`key3` 只檢查 `Coll_Ground` 與存下的入速絕對值 >.5，不是[人落地](retry-sounds.md)的鍵。',
                *bounce,
                '',
                '末欄按下一次正常輪詢推算，可能超過觀察末步。要看有沒有[搶板入口](retry-gate.md)，另查 `+1272`、角色和組號。',
            ],
        ],
        check,
    )
    return frames
