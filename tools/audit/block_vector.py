"""The BALL key may affect the outgoing velocity, but isn't the final first vector."""

from itertools import product
from math import cos, sin
from typing import NamedTuple

from block_draw import style
from block_predict import ask, position
from block_probe import document
from block_range import BEHIND, CENTER, FRONT
from board_relay import NEGATIVE
from client import instructions, require, row, table
from client import single as f
from creation_ui import witnesses
from jumper_curve import sample
from jumper_origin import UNIT, world
from jumper_pool import lookup
from opening_probe import string
from origins import checked_sample
from passing_probe import hx
from passing_timing import LISTS
from steal_probe import flat, number
from step_probe import reals
from step_spatial import diff, fmt, scale, unit, vec

TABLES = {
    'block-out': 'list no clip name eventOffset ratio frames key ballOffset BALL originOffset ORIGIN',
    'block-read': 'swap second no index syncVA outVA ballVA queryNo nVA callVA copyVA',
    'block-vector': 'list candidate swap passed second raw Qno QIn u sendNo value back C1212 yaw readVA outNo outWorld delta source speed y rotation C1612 C1624 write1339',
}
# instruction triples v32 / BlockOut / BALL, then 19:n and 534DC0.
READS = (
    (0x4FA1B3, 0x4FA1B5, 0x4FA1DE, 0x4FA222, 0x4FA233),
    (0x4FA4A7, 0x4FA4A9, 0x4FA4D2, 0x4FA516, 0x4FA527),
    (0x4FA7A4, 0x4FA7A6, 0x4FA7CF, 0x4FA813, 0x4FA824),
    (0x4FAA97, 0x4FAAB4, 0x4FAADD, 0x4FAB21, 0x4FAB32),
    (0x4FAECE, 0x4FAED0, 0x4FAEF9, 0x4FAF3D, 0x4FAF4E),
    (0x4FB1C2, 0x4FB1C4, 0x4FB1ED, 0x4FB231, 0x4FB242),
    (0x4FB4B6, 0x4FB4B8, 0x4FB4E1, 0x4FB525, 0x4FB536),
    (0x4FB7AA, 0x4FB7C7, 0x4FB7F0, 0x4FB834, 0x4FB845),
    (0x4FBC15, 0x4FBC17, 0x4FBC40, 0x4FBC84, 0x4FBC95),
    (0x5476F3, 0x547710, 0x547739, 0x547771, 0x547782),
)


class Path(NamedTuple):
    index: int
    query: int
    copy: int


class Power(NamedTuple):
    speed: float
    y: float
    rotate: float | None = None


class Knock(NamedTuple):
    marker: tuple
    source: str
    delta: tuple
    power: Power
    origin: tuple
    velocity: tuple
    set1339: bool


class Shot(NamedTuple):
    code: int
    value: int
    back: bool
    start: tuple
    position: tuple
    velocity: tuple


def path(code, swap, second):
    if code == 18:
        return Path(9, 18, 0x5478DA)
    if not second:
        require(code == 9, '4FBBFD forces 9')
        return Path(8, 9, 0x4FBEF6)
    require(code in (8, 9, 10, 13, 19) or swap and code in (15, 16), 'send code')
    i = {8: 0, 15: 1, 9: 2, 16: 2}.get(code, 3)
    return Path(i + (0 if swap else 4), 3, 0x4FBB80)


def power(code, raw):
    if code in (8, 9, 15, 16):
        return Power(*{8: (2.5, f(4.2)), 15: (1.0, -1.0)}.get(code, (3.0, -3.0)))
    require(0 <= raw < 32768, 'extra draw')
    if code == 18:
        return Power(*((2.5, 5.5), (5.5, 4.0), (3.5, 5.5))[raw % 9 // 3])
    require(code in (10, 13, 19), 'other')
    return Power(5.0, -3.0, (f(0.8), None, 6.0)[raw % 3])


def vector(code, swap, aim, ball, raw, *, back=False, center=CENTER, goal=NEGATIVE):
    """Known prior yaw required on the back path. C.v32 grounds translation, not C+1432."""
    require(aim.saved is not None and aim.yaw is not None, 'supply the last +1432 and yaw')
    w = world(aim.point, aim.yaw, UNIT, ball)
    if back:
        label, d = '鍵−自己', diff(w, aim.point)
    elif code == 8:
        label, d = '框−鍵', diff(vec(goal), w)
    elif code in (9, 15, 16):
        label, d = '鍵−框', diff(w, vec(goal))
    else:
        label, d = '對手−自己', diff(vec(center), aim.point)
    d = flat(d)
    v = unit(d)
    p = power(code, raw)
    if p.rotate is not None:
        x, _, z = v
        c, s = f(cos(p.rotate)), f(sin(p.rotate))
        v = vec((x * c + z * s, 0, z * c - x * s))
    x, _, z = scale(v, p.speed)
    return Knock(w, label, d, p, aim.saved, (x, p.y, z), bool(swap and code == 8))


def proposal(
    shooters,
    clips20,
    pool,
    targets,
    keys,
    n=8,
    *,
    tag='M',
    swap=False,
    passed=True,
    second=True,
    raw=1,
    t=0.25,
    success=1,
):
    """11:1 M, negative end, supplied draw outcomes. Precondition: main branch and QOut > t."""
    s = style(n, passed, False, second, swap)
    back = n == 19
    d = ask(shooters, clips20, 1, tag, s.query, t)
    require(not d.late, 'pre-release only')
    q = sample(lookup(pool, 13, success, 0), d.time, targets[1, 'M'].anchor, True, allow_negative=True)
    require(q.ok, 'sample')
    a = position(BEHIND if back else FRONT, q.point, back=back)
    if back:
        a = a._replace(yaw=16384)
    p = path(s.code, swap, second)
    k = vector(s.code, swap, a, keys[p.query, tag].ball.xyz, raw, back=back)
    return Shot(s.code, s.value, back, a.point, k.origin, k.velocity), s, d, a, p, k


def verify(c):
    for i, (sync, out, ball, arg, site) in enumerate(READS):
        require(string(c, out) == 'BlockOut' and string(c, ball) == 'BALL', 'vector marker')
        n = 3 if i < 8 else 9 if i == 8 else 18
        instructions(c, {arg: f'push {hex(n) if n > 9 else n}', arg + 2: 'push 0x13', site: 'call 0x534dc0'})
        require(
            any(
                pc == sync and op == 'call' and z in ('eax', 'ecx', 'edx') for pc, op, z in c.asm(c.fn_at(sync))
            ),
            'sync',
        )
    instructions(
        c,
        {
            0x4FA086: 'cmp ecx, 0x12',
            0x4FA089: 'jne 0x4fa119',
            0x4FA093: 'push 0',
            0x4FA0B8: 'call 0x546dd0',
            0x4FA0E3: 'call 0x52d300',
            0x4FA10F: 'call 0x52d330',
            0x4FA135: 'je 0x4fbbfd',
            0x4FA13B: 'cmp dword ptr [0x11b68a8], 0',
            0x4FA142: 'je 0x4fae6c',
            0x4FA14C: 'cmp edx, 8',
            0x4FA155: 'cmp eax, 0xf',
            0x4FA162: 'cmp ecx, 8',
            0x4FA16B: 'fld dword ptr [0x107f0a0]',
            0x4FA177: 'fld dword ptr [0x1079e98]',
            0x4FA198: 'mov byte ptr [eax + 0x53b], 1',
            0x4FA1AD: 'mov eax, dword ptr [edx + 0x80]',
            0x4FA331: 'add ecx, 0x164',
            0x4FA34B: 'fsubr dword ptr [eax]',
            0x4FA3D9: 'call 0x487d60',
            0x4FA613: 'add eax, 0x164',
            0x4FA63E: 'fsubr dword ptr [eax]',
            0x4FA6CC: 'call 0x487d60',
            0x4FA743: 'fld dword ptr [0x107e6f4]',
            0x4FA77E: 'cmp ecx, 9',
            0x4FA787: 'cmp edx, 0x10',
            0x4FA910: 'add eax, 0x164',
            0x4FA9C9: 'call 0x487d60',
            0x4FA9CE: 'fld dword ptr [0x107e41c]',
            0x4FAA4C: 'fld dword ptr [0x107eeb0]',
            0x4FAC2C: 'fsubr dword ptr [ebp - 0x214]',
            0x4FACB8: 'call 0x487d60',
            0x4FACBD: 'call 0xaeaa00',
            0x4FACC8: 'idiv ecx',
            0x4FACDA: 'fld dword ptr [0x107ddc0]',
            0x4FAD0F: 'call 0xb3bb90',
            0x4FAD63: 'fld dword ptr [0x107f08c]',
            0x4FAD98: 'call 0xb3bb90',
            0x4FADB7: 'fld dword ptr [0x107a640]',
            0x4FAE35: 'fld dword ptr [0x107eeb0]',
            0x4FAE70: 'cmp eax, 8',
            0x4FAE73: 'jne 0x4fb495',
            0x4FAE7D: 'cmp ecx, 8',
            0x4FAE80: 'jne 0x4fb1ae',
            0x4FAE86: 'fld dword ptr [0x107f0a0]',
            0x4FAE92: 'fld dword ptr [0x1079e98]',
            0x4FAE9E: 'cmp dword ptr [0x11b68a8], 0',
            0x4FAEB3: 'mov byte ptr [eax + 0x53b], 1',
            0x4FAEC8: 'mov eax, dword ptr [edx + 0x80]',
            0x4FB04C: 'add ecx, 0x164',
            0x4FB066: 'fsubr dword ptr [eax]',
            0x4FB0F4: 'call 0x487d60',
            0x4FB499: 'cmp ecx, 9',
            0x4FB623: 'add ecx, 0x164',
            0x4FB64F: 'fsubr dword ptr [ecx]',
            0x4FB6DD: 'call 0x487d60',
            0x4FB6E2: 'fld dword ptr [0x107e41c]',
            0x4FB760: 'fld dword ptr [0x107eeb0]',
            0x4FB93F: 'fsubr dword ptr [ebp - 0x238]',
            0x4FB9CB: 'call 0x487d60',
            0x4FB9D0: 'call 0xaeaa00',
            0x4FB9DB: 'idiv ecx',
            0x4FB9ED: 'fld dword ptr [0x107ddc0]',
            0x4FBA22: 'call 0xb3bb90',
            0x4FBA76: 'fld dword ptr [0x107f08c]',
            0x4FBAAB: 'call 0xb3bb90',
            0x4FBACA: 'fld dword ptr [0x107a640]',
            0x4FBB48: 'fld dword ptr [0x107eeb0]',
            0x4FBB80: 'add eax, 0x598',
            0x4FBB8B: 'add ecx, 0x64c',
            0x4FBB93: 'mov dword ptr [ecx], edx',
            0x4FBB98: 'mov dword ptr [ecx + 4], edx',
            0x4FBB9E: 'mov dword ptr [ecx + 8], eax',
            0x4FBBC8: 'call 0x52d300',
            0x4FBBF3: 'call 0x52d330',
            0x4FBBFD: 'mov byte ptr [ebp - 0x2d], 9',
            0x4FBC0F: 'mov edx, dword ptr [eax + 0x80]',
            0x4FBD82: 'add ecx, 0x164',
            0x4FBDAE: 'fsubr dword ptr [ecx]',
            0x4FBE3C: 'call 0x487d60',
            0x4FBE41: 'fld dword ptr [0x107e41c]',
            0x4FBEBF: 'fld dword ptr [0x107eeb0]',
            0x4FBEF6: 'add edx, 0x598',
            0x4FBF02: 'add eax, 0x64c',
            0x4FBF3D: 'call 0x52d300',
            0x4FBF69: 'call 0x52d330',
            0x4FC532: 'add eax, 0x658',
            0x4FC552: 'add ecx, 0x64c',
            0x4FC573: 'add edx, 0x4bc',
            0x4FC594: 'mov ecx, dword ptr [eax + 0x6d0]',
            0x4FC5A0: 'push 0x13',
            0x4FC5A8: 'mov ecx, dword ptr [eax + 0x590]',
            0x4FC5D8: 'mov eax, dword ptr [edx + 0x74]',
            0x4FC5DB: 'call eax',
        },
    )
    instructions(
        c,
        {
            0x546E2E: 'mov eax, dword ptr [edx + 0x8c]',
            0x546E34: 'call eax',
            0x546E63: 'call 0xaeaa00',
            0x546E69: 'mov ecx, 9',
            0x546E6E: 'idiv ecx',
            0x546E73: 'cmp dword ptr [ebp + 0x14], 1',
            0x546E77: 'jne 0x5472eb',
            0x54764D: 'cmp dword ptr [ebp - 0x24], 3',
            0x547653: 'fld dword ptr [0x107f0a0]',
            0x54765C: 'fld dword ptr [0x107f22c]',
            0x547667: 'cmp dword ptr [ebp - 0x24], 6',
            0x54766D: 'fld dword ptr [0x107f22c]',
            0x547676: 'fld dword ptr [0x107f79c]',
            0x547681: 'fld dword ptr [0x107e650]',
            0x54768A: 'fld dword ptr [0x107f22c]',
            0x547693: 'cmp dword ptr [ebp + 0x14], 3',
            0x5477B3: 'add ecx, 0x4bc',
            0x54783E: 'add edx, 0x4bc',
            0x5478CF: 'call 0x487d60',
            0x5478DA: 'add eax, 0x598',
            0x54790E: 'fmul dword ptr [ebp - 0x9c]',
            0x54792C: 'fmul dword ptr [ebp - 0x94]',
            0x547977: 'fld dword ptr [ebp - 0x60]',
            0x52D30A: 'add eax, 0x64c',
            0x52D33A: 'add eax, 0x658',
            0xB3BBC5: 'call 0xb1a320',
            0xB3BBD6: 'call 0xb1a31a',
        },
    )
    witnesses(
        c,
        {
            216495: ')(**(_DWORD **)(a2 + 40) + 140))(*(_DWORD *)(a2 + 40), &v316);',
            217162: ' a2, (float *)(this + 1612), (float *)(this + 1624), 0, v311);',
            217174: 'else if ( sub_4CBF20(v293, 1) != 0 )',
            217185: '*(_BYTE *)(*(_DWORD *)(this + 1488) + 1339) = 1;',
            217191: 'v9 = sub_534DC0((int *)this, v197, 19, 3u, *v51, *v52);',
            217198: 'v138 = *(float *)(this + 1612) - *(float *)(this + 1212);',
            217211: 'v135 = v10[89] - *(float *)(this + 1612);',
            217243: 'v11 = sub_534DC0((int *)this, v194, 19, 3u, *v49, *v50);',
            217262: ' *)(this + 1612) - *(float *)(*(_DWORD *)(this + 1484) + 356);',
            217282: 'v296 = -1.0;',
            217288: 'else if ( v324 == 9 || v324 == 16 )',
            217314: ' *)(this + 1612) - *(float *)(*(_DWORD *)(this + 1484) + 356);',
            217325: 'sub_487D60(&v295);',
            217334: 'v296 = -3.0;',
            217342: 'v253 = v316;',
            217367: '*(float *)&v108 = v253 - *(float *)(this + 1212);',
            217379: 'v258 = sub_AEAA00() % 3;',
            217390: 'v15 = sub_B3BB90(v186, v295, v296, v297, 6.0);',
            217398: 'v14 = sub_B3BB90((float *)v187, v295, v296, v297, 0.8f);',
            217411: 'v296 = -3.0;',
            217428: 'v16 = sub_534DC0((int *)this, v183, 19, 3u, *v43, *v44);',
            217448: '*(float *)&v99 = v17[89] - *(float *)(this + 1612);',
            217480: 'v18 = sub_534DC0((int *)this, v180, 19, 3u, *v41, *v42);',
            217499: ' *)(this + 1612) - *(float *)(*(_DWORD *)(this + 1484) + 356);',
            217527: 'v245 = v316;',
            217552: '*(float *)&v81 = v245 - *(float *)(this + 1212);',
            217601: '*(_DWORD *)(this + 1612) = *(_DWORD *)(this + 1432);',
            217604: 'sub_52D300(',
            217609: 'sub_52D330(',
            217623: 'v22 = sub_534DC0((int *)this, v172, 19, 9u, *v37, *v38);',
            217642: ' *)(this + 1612) - *(float *)(*(_DWORD *)(this + 1484) + 356);',
            217666: '*(_DWORD *)(this + 1612) = *(_DWORD *)(this + 1432);',
            217674: 'sub_52D330(',
            217807: 'v311 != 0);',
            251111: '))(**(_DWORD **)(a2 + 40) + 140))(*(_DWORD *)(a2 + 40), &v92);',
            251121: 'v99 = sub_AEAA00() % 9;',
            251339: 'v10 = sub_534DC0((int *)this, v52, 19, 0x12u, *v12, *v13);',
            251346: 'v34 = v100 - *(float *)(this + 1212);',
            251355: 'v31 = v72 - *(float *)(this + 1212);',
            251364: 'v100 = *(float *)(this + 1432);',
            251374: 'v97 = v88;',
            251379: '*a3 = v100;',
            251382: '*a4 = v89;',
            954453: 'D3DXMatrixRotationY(v12, LODWORD(a5));',
            954454: 'D3DXVec4Transform(&v8, &v8, v12);',
        },
    )
    reals(
        c,
        {
            0x4FA16B: 2.5,
            0x4FA177: f(4.2),
            0x4FA743: -1,
            0x4FA9CE: 3,
            0x4FAA4C: -3,
            0x4FACDA: f(0.8),
            0x4FAD63: 6,
            0x4FADB7: 5,
            0x4FAE35: -3,
            0x4FAE86: 2.5,
            0x4FAE92: f(4.2),
            0x4FB6E2: 3,
            0x4FB760: -3,
            0x4FB9ED: f(0.8),
            0x4FBA76: 6,
            0x4FBACA: 5,
            0x4FBB48: -3,
            0x4FBE41: 3,
            0x4FBEBF: -3,
            0x547653: 2.5,
            0x54765C: 5.5,
            0x54766D: 5.5,
            0x547676: 4,
            0x547681: 3.5,
            0x54768A: 5.5,
        },
    )


def report(c, clips20, shooters, out_tracks, targets, pool, record, check):
    verify(c)
    keys = {}
    paths = set()
    for (n, tag), clip in clips20.logic.items():
        pair = clip.source, clip.index
        if clip.event_time('BlockOut') is None:
            continue
        s = checked_sample(clip, out_tracks[pair], 'BlockOut')
        require(s.origin.first == s.ball.first == s.fraction, 'ratio')
        keys[n, tag] = s
        record(
            'block-out',
            tag,
            n,
            clip.key,
            clip.name,
            s.event_offset,
            number(s.fraction),
            s.frames,
            s.key,
            s.ball.offset,
            fmt(s.ball.xyz),
            s.origin.offset,
            fmt(s.origin.xyz),
        )
    for swap in range(2):
        for code in (8, 9, 10, 13, 15, 16, 18, 19):
            if code in (15, 16) and not swap:
                continue
            for second in [None] if code == 18 else [0, 1] if code == 9 else [1]:
                p = path(code, swap, second)
                paths.add(p.index)
                a, b, d, e, g = map(hx, READS[p.index])
                record('block-read', swap, second, code, p.index, a, b, d, p.query, e, g, hx(p.copy))
    require(paths == set(range(10)) - {5}, 'second cmp 8')
    rows = table('抽號', '第一次', '身高', 'Q 號', '送號/值', '查 Out', '該鍵的世界點', '向量一', '向量二')
    for tag, n, swap, passed, second in product(LISTS, (8, 9, 10, 13, 18, 19), range(2), range(2), range(2)):
        if n == 18 and not second:
            continue
        for raw in range(9 if n == 18 else 3 if n in (10, 13, 19) and second else 1):
            shot, s, d, a, p, k = proposal(
                shooters,
                clips20,
                pool,
                targets,
                keys,
                n,
                tag=tag,
                swap=swap,
                passed=passed,
                second=second,
                raw=raw,
            )
            record(
                'block-vector',
                tag,
                n,
                swap,
                passed,
                second if s.asked else None,
                raw if n == 18 or k.power.speed == 5 else None,
                s.query,
                number(d.inside),
                number(d.time),
                s.code,
                s.value,
                int(shot.back),
                fmt(a.point),
                a.yaw,
                hx(READS[p.index][-1]),
                p.query,
                fmt(k.marker),
                fmt(k.delta),
                k.source,
                *map(number, k.power),
                fmt(k.origin),
                fmt(k.velocity),
                int(k.set1339),
            )
            if tag == 'M' and swap and n in (8, 10, 18) and raw == 0 and (n == 8 or passed and second):
                rows.append(
                    row(
                        n,
                        passed,
                        second if s.asked else '略',
                        s.query,
                        f'{s.code}/{s.value}',
                        p.query,
                        fmt(k.marker),
                        fmt(k.origin),
                        fmt(k.velocity),
                    )
                )
    document(
        'vector',
        '查到的 BlockOut 不是送出的第一向量',
        [
            [
                '2 的 `11:1` M，另一端的 7 也用 M，另給站姿、前方、t=.25、[success 0](block-predict.md)、68A8 開、額外抽號取餘 0。前兩抽欄的 1 是過。**第一抽不過也會查、算、交給對方**；能不能在通知拿來用要再查回覆。',
                *rows,
            ],
            [
                '## 三種不同的查號',
                '',
                '* 防守者 [Q](block-predict.md) 用 `19:候選或改號` 的 BlockIn。接著 `C.v32` 同步位置和旋轉，`534DC0` 在防守者取 **BALL / BlockOut**。身高過的通常取 `19:3`，就算送 8/9 也是 3。`4FBBFD` 身高敗才強換並取 `19:9`。18 由 `546DD0` 直接取 `19:18`。',
                '* `block-read` 把查號、呼叫點、覆寫點分列。68A8 關時 `4FAE70/4FAE7D` 連比同一個 8，沒看到兩次讀之間寫變數。因此不把 `4FB242` 當另一個可選分支。',
                '* **覆寫**：一般 `4FBB80`、強換 `4FBEF6`、18 `5478DA` 都從 +1432 取第一向量。`52D300/52D330` 另外把兩向量複給投者。到 `4FC5DB` 送的是 +1212、+1612、+1624，不是最新 BALL。若 +1432 沒刷新，要查舊值。門外不經這幾次覆寫。',
            ],
            [
                '## 向量二',
                '',
                '先把下列差壓地、歸一。無背後旗：8 取框減鍵，長 2.5、Y=4.2f（68A8 開另置 B+1339）；15 反向長 1、Y=−1；9/16 也由框指向鍵，長 3、Y=−3。其餘取投者減自己。**有背後旗**時改取鍵減自己。',
                '',
                '10、13、19 的單位向量再依 `%3` 繞 Y 轉 .8f、原樣、6 弧度，長 5、Y=−3。18 在本支 a5=0，`%9` 取 0…2、3…5、6…8 分別 (2.5,5.5)、(5.5,4)、(3.5,5.5)，不套 `a5=1/2/3`。',
                '',
                '`block-out` 逐段核實鍵位。`block-vector` 兩表都用單位縮放，背後列改給 K=1、X=−5.75、原旋轉碼 16384。旋轉採名義矩陣，未假設 D3DX 與此算例逐 bit 相同。',
            ],
        ],
        check,
    )
    return keys
