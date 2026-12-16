"""A logical touch: check the live pair and flag, then follow the role, key and state stores separately."""

from itertools import product
from typing import NamedTuple

from board_probe import document
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from opening_probe import census, string
from passing_probe import CHAR, hx, indexed, slots
from pick_award import Possession, drain
from pick_notices import at, sweep
from steal_event import State, apply

TABLES = {
    'board-touch': 'group atom kind C1748 B1348 site awardVA immediate queue state3 clear1338to1347',
    'board-extra': 'flag6A24 B1340 role local air F kind effectVA effect L91',
    'board-award': 'group value phase key stage roles B1284 B1288 B1272 B1276 pending',
    'board-end': 'list no previous C1748 stepTip stepEnd idleGroup idleNo v99',
}
# The new side miss: keys 1,2,3,6,7,8. The shooter's role has changed to 2 at release.
MISSED = State(Possession(2, 7, 2, 3), (2, 2, 2, 3, 3, 3), 0)
CLEARS = (1338, 1339, 1341, 1345, 1346, 1347)
END = {16: 0x52F5D4, 17: 0x52F629, 18: 0x52F647}


class Touch(NamedTuple):
    site: int | None = None
    award: int | None = None
    direct: bool = False
    queue: int | None = None
    shot: bool = False
    clears: tuple = ()


def event(group, atom, value, *, kind=True, up=False):
    """Normal C callback, no hold-name exception. Only the 16..18 actions shown in this report."""
    if not kind or group not in END:
        return Touch()
    if atom == 'AnimEnd':
        return Touch(END[group])
    if atom == 'TipIn' and value:
        if group == 16:
            return Touch(0x52FDD1, 0x52FDD1, False, 1, clears=CLEARS)
        if group == 17:
            return Touch(0x52FB52, 0x52FB52, True, 1)
    if atom == 'TipOut':
        return Touch(0x52FAC6, queue=2 if value else None)
    if atom == 'BallIn' and group == 18 and value and not up:
        return Touch(0x530078, 0x530078, False, 1)
    if atom == 'ShootOut' and group == 18:
        return Touch(0x52F979, shot=bool(value))
    return Touch()


def extra(enabled, flag, role, local, air, mode, kind):
    if not enabled:
        return 0x52FDB9, 16, None
    if flag:
        return 0x52FC2B, 16, None
    if role != 3:
        return None, None, None
    pc = None
    if local and not air:
        if not mode:
            pc = 0x52FD4B
        elif (mode & 0x24 or mode == 128) and kind == 1:
            pc = 0x52FD95
    return 0x52FD9F, 21, pc


def stages(s, key, t, *, phase=1, protected=False):
    """Through B.v23. Empty queue before this *single* callback in isolation."""
    require(not s.ball.pending and not t.shot and t.queue != 2, 'one possible award')
    yield '進入', s
    if t.direct:
        s = s._replace(ball=s.ball._replace(state=1))
    yield '呼前', s
    s = apply(s, key, t.queue, phase=phase, protected=protected and 1347 not in t.clears)
    yield '逐員內', s
    for _, b in drain(s.ball):
        s = s._replace(ball=b)
    yield '球後', s


def timing(clip, previous=True, dt=0.125):
    _, ts = sweep(clip, previous, dt)
    tip = at(ts, 'TipIn')
    require(tip is not None and at(ts, 'AnimEnd') == len(ts), 'group 16 notifications')
    return tip, len(ts)


def finish(value):
    return 1, 1 if value else 19, 1


def verify(c):
    slots(c, CHAR, {25: 0x52EF50, 83: 0x4D44F0, 99: 0x49B900, 108: 0x4DB330, 123: 0x513720})
    census(
        c,
        {
            0x50F930: (0x48568D, 0x962740, 0x96937C),
            0x50F9F0: (0x52F5D4,),
            0x5119D0: (0x52F629,),
            0x513560: (0x52F979,),
        },
    )
    require([indexed(c, 0x5346F4, g - 1, 0x534774) for g in END] == [0x52F5CE, 0x52F623, 0x52F633], 'end group')
    require(
        [indexed(c, 0x52D794, g - 7, 0x52D7AC) for g in (16, 21)] == [0x52D5DB, 0x52D6A7], 'extra selection'
    )
    require(indexed(c, 0x486334, 15, 0x4863C4) == 0x485680, 'group update')
    for pc, label in (
        (0x52F391, 'AnimEnd'),
        (0x52F3DD, 'B_STAND_HOLD_1'),
        (0x52F8DF, 'ShootOut'),
        (0x52FA89, 'TipOut'),
        (0x52FAD0, 'TipIn'),
        (0x52FF9C, 'BallIn'),
        (0x50F958, 'ORIGIN'),
    ):
        require(string(c, pc) == label, label)
    instructions(
        c,
        {
            0x52EF9B: 'cmp eax, dword ptr [0x11ed7b0]',
            0x52F40F: 'setne al',
            0x52F46F: 'je 0x52f779',
            0x52F513: 'mov eax, dword ptr [edx + 0x5dc]',
            0x52F525: 'sub ecx, 1',
            0x52F541: 'movzx eax, byte ptr [edx + 0x534774]',
            0x52F548: 'jmp dword ptr [eax*4 + 0x5346f4]',
            0x52F5D4: 'call 0x50f9f0',
            0x52F629: 'call 0x5119d0',
            0x52F641: 'mov eax, dword ptr [edx + 0x1ec]',
            0x52F647: 'call eax',
            0x52F95B: 'cmp dword ptr [ebp - 0x657c], 0x12',
            0x52F962: 'je 0x52f973',
            0x52F979: 'call 0x513560',
            0x52FAC6: 'call 0x5118d0',
            0x52FB05: 'je 0x52fddb',
            0x52FB11: 'cmp dword ptr [edx + 0x5dc], 0x11',
            0x52FB18: 'jne 0x52fb5c',
            0x52FB20: 'cmp dword ptr [eax + 0x6d4], 0',
            0x52FB27: 'je 0x52fb57',
            0x52FB35: 'mov dword ptr [edx + 0x4f8], 1',
            0x52FB52: 'call 0x4d6650',
            0x52FB62: 'cmp dword ptr [edx + 0x5dc], 0x10',
            0x52FB69: 'jne 0x52fdd6',
            0x52FB75: 'cmp dword ptr [eax + 0x6d4], 0',
            0x52FB7C: 'je 0x52fdd6',
            0x52FB8E: 'mov byte ptr [edx + 0x53a], 0',
            0x52FBA1: 'mov byte ptr [ecx + 0x53b], 0',
            0x52FBB4: 'mov byte ptr [eax + 0x53d], 0',
            0x52FBC7: 'mov byte ptr [edx + 0x541], 0',
            0x52FBDA: 'mov byte ptr [ecx + 0x542], 0',
            0x52FBED: 'mov byte ptr [eax + 0x543], 0',
            0x52FBF4: 'cmp dword ptr [0x11b6a24], 0',
            0x52FBFB: 'je 0x52fda6',
            0x52FC0D: 'movzx eax, byte ptr [edx + 0x53c]',
            0x52FC16: 'je 0x52fc35',
            0x52FC2B: 'call 0x52d4a0',
            0x52FC3B: 'cmp dword ptr [eax + 0x5a4], 3',
            0x52FC42: 'jne 0x52fda4',
            0x52FC74: 'call 0x5813c0',
            0x52FC90: 'movzx edx, byte ptr [ecx + 0x53b]',
            0x52FCAF: 'cmp dword ptr [ecx + 0x518], 0',
            0x52FCCA: 'call 0x5ded00',
            0x52FD23: 'cmp dword ptr [edx + 0xc], 0',
            0x52FD45: 'mov eax, dword ptr [edx + 0x16c]',
            0x52FD4B: 'call eax',
            0x52FD5D: 'cmp dword ptr [eax + 0xc], 0x80',
            0x52FD6C: 'cmp dword ptr [ecx + 0x568], 1',
            0x52FD8F: 'mov eax, dword ptr [edx + 0x16c]',
            0x52FD95: 'call eax',
            0x52FD97: 'push 0x15',
            0x52FD9F: 'call 0x52d4a0',
            0x52FDA4: 'jmp 0x52fdbe',
            0x52FDB9: 'call 0x52d4a0',
            0x52FDD1: 'call 0x4d6650',
            0x530036: 'cmp dword ptr [edx + 0x5dc], 0x12',
            0x53003D: 'jne 0x53007d',
            0x530045: 'cmp dword ptr [eax + 0x6d4], 0',
            0x53004C: 'je 0x53007d',
            0x53005A: 'movzx eax, byte ptr [edx + 0x544]',
            0x530063: 'jne 0x53007d',
            0x530078: 'call 0x4d6650',
        },
    )
    instructions(
        c,
        {
            0x52D4DB: 'sub eax, 7',
            0x52D4F7: 'movzx edx, byte ptr [ecx + 0x52d7ac]',
            0x52D4FE: 'jmp dword ptr [edx*4 + 0x52d794]',
            0x52D611: 'mov dword ptr [ebp - 0x200c], 0',
            0x52D6EE: 'mov dword ptr [ebp - 0x200c], 2',
            0x52D771: 'push 0xb',
            0x52D77B: 'mov eax, dword ptr [edx + 0xa0]',
            0x52D781: 'call eax',
            0x4D68FC: 'call 0x53a4a0',
            0x4D6934: 'movzx edx, byte ptr [ecx + 0x543]',
            0x4D69C6: 'call 0x53a4a0',
            0x4D69D8: 'call 0x52d1a0',
            0x4D69EA: 'call 0x53a4a0',
            0x4D69FC: 'call 0x52d1a0',
            0x4D6A21: 'push 1',
            0x4D6A2F: 'call 0x480650',
            0x4D6A40: 'cmp dword ptr [ecx + 0x80], 9',
            0x4D6A47: 'je 0x4d6a84',
            0x4D6A61: 'mov eax, dword ptr [eax + 0x504]',
            0x4D6A67: 'mov dword ptr [edx + 0x508], eax',
            0x4D6A7E: 'mov dword ptr [edx + 0x504], ecx',
            0x4D6A90: 'mov byte ptr [eax + 0x53f], 0',
            0x4806AC: 'fstp qword ptr [eax + 0x520]',
            0x4806C3: 'mov ecx, dword ptr [eax + 0x4f8]',
            0x4806C9: 'mov dword ptr [edx + 0x4fc], ecx',
            0x4806D2: 'mov dword ptr [edx + 0x4f8], 1',
            0x5118DA: 'cmp dword ptr [eax + 0x6d4], 0',
            0x5118EA: 'mov dword ptr [ecx + 0x5a4], 2',
            0x511937: 'call 0x481570',
            0x51193C: 'push 2',
            0x511947: 'call 0x480650',
            0x51197D: 'mov eax, dword ptr [edx + 0xe0]',
            0x511983: 'call eax',
            0x5119B7: 'mov eax, dword ptr [edx + 0xdc]',
            0x5119BD: 'call eax',
            0x51356C: 'cmp dword ptr [eax + 0x6d4], 0',
            0x51357C: 'call 0x53a290',
            0x513584: 'mov dword ptr [ecx + 0x5a4], 2',
            0x513591: 'mov byte ptr [edx + 0x6c9], 0',
        },
    )
    instructions(
        c,
        {
            0x485273: 'call 0xb40ec0',
            0x48541B: 'call 0x4ccee0',
            0x485512: 'mov ecx, dword ptr [eax + 0x5dc]',
            0x485540: 'movzx ecx, byte ptr [eax + 0x4863c4]',
            0x485547: 'jmp dword ptr [ecx*4 + 0x486334]',
            0x485681: 'fld dword ptr [ebp + 8]',
            0x48568D: 'call 0x50f930',
            0x4859C3: 'call 0x4e4270',
            0x50F982: 'call 0xb3ae20',
            0x50F991: 'add ecx, 0x4bc',
            0x50F99F: 'mov dword ptr [ecx + 4], eax',
            0x50F9A5: 'mov dword ptr [ecx + 8], edx',
            0x50F9AB: 'fld dword ptr [eax + 0x71c]',
            0x50F9B1: 'fadd dword ptr [ebp + 8]',
            0x50F9B7: 'fstp dword ptr [ecx + 0x71c]',
            0x50F9C0: 'fld dword ptr [edx + 0x738]',
            0x50F9C6: 'fadd dword ptr [ebp + 8]',
            0x50F9CC: 'fstp dword ptr [eax + 0x738]',
            0x50FA07: 'fstp dword ptr [eax + 0x71c]',
            0x50FA15: 'fstp dword ptr [ecx + 0x738]',
            0x50FDC6: 'mov edx, dword ptr [eax + 0x14c]',
            0x50FDCC: 'call edx',
            0x50FDD3: 'je 0x50feac',
            0x50FDDF: 'mov dword ptr [ecx + 0x5dc], 2',
            0x50FDEF: 'cmp dword ptr [edx + 0x6d4], 0',
            0x50FDF8: 'push 3',
            0x50FE00: 'call 0x541dc0',
            0x50FE10: 'mov dword ptr [ebp - 0x88], 0x19',
            0x50FEA2: 'mov eax, dword ptr [edx + 0x1b0]',
            0x50FEA8: 'call eax',
            0x50FEE2: 'mov dword ptr [ecx + 0x5dc], 1',
            0x50FEF2: 'mov eax, dword ptr [edx + 0x6d4]',
            0x50FEF8: 'neg eax',
            0x50FEFA: 'sbb eax, eax',
            0x50FEFC: 'and eax, 0xffffffee',
            0x50FEFF: 'add eax, 0x13',
            0x50FF02: 'mov ecx, dword ptr [ebp - 0x84]',
            0x50FF08: 'mov byte ptr [ecx + 0x5e5], al',
            0x50FF0E: 'push 1',
            0x50FF1E: 'mov edx, dword ptr [eax + 0x18c]',
            0x50FF24: 'call edx',
            0x511A5D: 'call 0x52cf00',
            0x51372E: 'fstp dword ptr [eax + 0x738]',
            0x5137B8: 'call 0x52cf00',
        },
    )
    witnesses(
        c,
        {
            239763: 'sub_50F9F0(a1);',
            239766: 'sub_5119D0((_DWORD *)a1);',
            239903: 'sub_513560(a1);',
            239933: 'sub_5118D0(a1);',
            239940: 'if ( *(_DWORD *)(a1 + 1500) == 17 )',
            239942: 'if ( *(_DWORD *)(a1 + 1748) != 0 )',
            239944: '*(_DWORD *)(*(_DWORD *)(a1 + 1488) + 1272) = 1;',
            239945: 'sub_4D6650(a1, *(_DWORD **)(a1 + 1256));',
            239948: 'else if ( *(_DWORD *)(a1 + 1500) == 16 && *(_DWORD *)(a1 + 1748) != 0 )',
            239955: '*(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1347) = 0;',
            239956: 'if ( dword_11B6A24 == 0 || *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1340) != 0 )',
            239967: '|| unknown_libname_164(*(_BYTE **)(*(_DWORD *)(a1 + 1488) + 1304)) == 0;',
            239980: 'sub_52D4A0(a1, 21);',
            239982: 'sub_4D6650(a1, *(_DWORD **)(a1 + 1256));',
            240046: 'else if ( *(_DWORD *)(a1 + 1500) == 18',
            240047: '&& *(_DWORD *)(a1 + 1748) != 0',
            240048: '&& *(_BYTE *)(*(_DWORD *)(a1 + 1488) + 1348) == 0 )',
            240050: 'sub_4D6650(a1, *(_DWORD **)(a1 + 1256));',
            238608: 'Src = 0;',
            238633: 'Src = 2;',
            238640: ')(*(_DWORD *)v9 + 160))(v9, 11, v7, (char *)&v8 - (char *)v7);',
            202012: 'sub_53A4A0((_DWORD *)Src[10], 1);',
            202016: 'if ( *(_BYTE *)(*(_DWORD *)(this + 1488) + 1347) == 0 )',
            202035: 'sub_480650(*(int **)(this + 1488), 1);',
            202036: 'if ( *(_DWORD *)(*(_DWORD *)(this + 1484) + 128) != 9 )',
            202038: ' 1488) + 1288) = *(_DWORD *)(*(_DWORD *)(this + 1488) + 1284);',
            202039: '*(_DWORD *)(*(_DWORD *)(this + 1488) + 1284) = *Src;',
            225470: 'sub_B3AE20((int)this, v6, *v3);',
            225475: '*(this + 455) = *(this + 455) + a2;',
            225476: '*(this + 462) = *(this + 462) + a2;',
            225494: '*(float *)(this + 1820) = 0.0;',
            225495: '*(float *)(this + 1848) = 0.0;',
            225567: '*(_DWORD *)(this + 1500) = 2;',
            225569: 'v4 = sub_541DC0((_BYTE *)this, 3);',
            225588: '*(_DWORD *)(this + 1500) = 1;',
            225589: '*(_BYTE *)(this + 1509) = *(_DWORD *)(this + 1748) != 0 ? 1 : 19;',
            248277: 'return *(this + 2079);',
            226391: 'if ( *(_DWORD *)(this + 1748) != 0 )',
            226397: 'sub_480650(*(int **)(this + 1488), 2);',
            227210: 'if ( *(_DWORD *)(this + 1748) != 0 )',
            227213: '*(_DWORD *)(this + 1444) = 2;',
            227262: '*(this + 462) = 0.0;',
        },
    )


def report(c, board_clips, record, check):
    verify(c)
    for g, atom, kind, value, up in product(
        END, ('TipIn', 'ReboundIn', 'TipOut', 'BallIn', 'ShootOut', 'AnimEnd'), range(2), (0, 1, 2), range(2)
    ):
        t = event(g, atom, value, kind=kind, up=up)
        record(
            'board-touch',
            g,
            atom,
            kind,
            value,
            up,
            hx(t.site),
            hx(t.award),
            int(t.direct),
            t.queue,
            int(t.shot),
            csv(t.clears),
        )
    for k in product(range(2), range(2), (2, 3), range(2), range(2), (0, 4, 16, 32, 128), (0, 1)):
        a, n, p = extra(*k)
        record('board-extra', *k, hx(a), n, hx(p))
    rows = table('組', '旗', '人', '讀到哪裡', '角色列', '現／前鍵', '狀態／備份', '待辦')
    for g, v, phase, key in product(END, range(2), (1, 9), (2, 7)):
        t = event(g, 'BallIn' if g == 18 else 'TipIn', v)
        for stage, s in stages(MISSED, key, t, phase=phase):
            b = s.ball
            record('board-award', g, v, phase, key, stage, csv(s.roles), *b[:4], csv(b.pending))
            if phase == 1 and (
                (g == 16 and key == 7 and v)
                or (stage == '球後' and (key == 2 and g == 16 or key == 7 and g != 16 and v))
            ):
                rows.append(
                    row(
                        g,
                        v,
                        key,
                        stage,
                        csv(s.roles),
                        f'{b.key}／{b.prev}',
                        f'{b.state}／{b.backup}',
                        csv(b.pending) or '—',
                    )
                )
    for (g, n, tag), cs in board_clips.items():
        if g == 16:
            for prev, v in product(range(2), range(2)):
                record('board-end', tag, n, prev, v, *timing(cs[-1], prev), *finish(v))
    document(
        'touch',
        'TipIn 看現組；16、17、18 三種授球',
        [
            [
                '## 先分通知名，再看現在的 C',
                '',
                '`52EF50` 匹配通知類型，下面按**當時**的組號與 C+1748 看；不從正在推的檔名推現在的組。`board-touch` 納入不同名的反例，不表示選段有那個鍵。',
                '* `TipIn`：16 非零清 B+1338/1339/1341/1345/1346/1347，走 `52FDD1 → 4D6650`；**未先寫球 1**。17 非零在 `52FB35` 直寫 1 後 `52FB52` 授球。18 不在這兩支。`ReboundIn` 有[繪圖入口](board-render.md)，不要替 C 把名字改成 TipIn。',
                '* `BallIn`：18 非零且 B+1348 零走 `530078`。+1348 非零的另一個點在[回 1016](board-follow.md)。[撿球 23 的同名](pick-events.md)不適用。`ShootOut` 的 18 走 `513560`，仍要非零才置球 3。',
                '* `TipOut` 名中就呼 `5118D0`，+1748 非零才改角色 2、排球 2、交 +1612/+1624 給 B.v56/55；另有[開場 17:6/7](opening-control.md)條件。普通 16 的段沒有這一鍵。',
            ],
            [
                '## 誰先拿到？哪時改 B+1272？',
                '',
                '固定從 [13 失](jumper-example.md) 的步 13 末起。角色列依 1,2,3,6,7,8。每組獨立只給一次通知，階段 1，旗值間**沒有**沿用上列的結果。17、18 列只為對照相同的起始欄，並非一路跳到這兩段。',
                *rows,
                '',
                '1. `4D6650` 先給自己角色 1。+1347 零時逐一給其他人同隊 2／異隊 3，清他人 +1524/+1528。組 16 在這之前已清 +1347。`53A4A0` 另看 68A4 是否清 +1916 為 −1。',
                '2. `4D6A2F` 排 1，**接著**階段非 9 才備份並改持球鍵。即使同一個人，2／7 也變 **2／2**。`4D6A90` 清 B+1343。沒有把查到的 +1612 寫成授球位置。',
                '3. `4806A0` 在 B 消化時才備份狀態、寫 1 並清 +1312。組 17 先直寫過，所以本例備份是 1。`board-award` 也列階段 9，只換這個比較。',
            ],
            [
                '## 還有提示和片尾',
                '',
                '* `board-extra` 只從 16 已通過開始。6A24 關或 B+1340 開，`52D4A0(16)`；其餘角色 3 用 21，另有本機、air、F、kind 對 L.v91 的檢查（無解同非 air）。兩個參數都送參數 11、隊和不同子值（0／2），不是改組 21。角色 2 此處都略過也不影響授球。',
                '* `board-end` 16 單槽 .125，給[末段](board-clips.md)，+1748 不變、非站持例外。每次 `485512` 仍在 16 時，`50F930` 以當下 ORIGIN 寫 +1212，+1820/+1848 加秒。`AnimEnd → 50F9F0` 先清兩秒欄；v83 假，非零先寫 1:1，零先寫 1:19，接 v99(1)。有方向則寫組 2，非零問 `541DC0(3)` 即 +2079、零給 25，再呼 v108。這裡列交出前，不保證下一步不再改。',
                '* 若 16 還沒通知就[改組 18](board-second.md)，舊 TipIn 看現組，**舊 AnimEnd 也可能改走** `52F647 → v123`。組 17 片尾走 `5119D0`。',
            ],
        ],
        check,
    )
