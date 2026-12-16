"""A second J, not a second 1007. Separate the pending pair from 52CF00 and the C/D selectors."""

from itertools import product
from typing import NamedTuple

from block_clips import times
from block_contact import contact, trial
from block_retry import aim
from board_origin import keyframe
from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from jumper_ball import DT
from opening_probe import string
from passing_probe import CHAR, hx, indexed, slots
from passing_records import stores
from passing_timing import LISTS
from pick_notices import at, sweep
from releases import query_time
from retry_probe import OLD, PAIR, document
from solutions import SET, manifest
from steal_clips import candidates
from steal_probe import number
from step_probe import reals
from step_render import D
from step_spatial import FILE, fmt
from timelines import Clip

TABLES = {
    'retry-j': 'base J D bytes field readVA writeVA',
    'retry-play': 'actor group no groupVA arm selectVA nameVA wrapper playVA speed blend loop',
    'retry-clips': 'list clip offset name frames rate sector oldClip oldShoot originOffset ORIGIN ballOffset BALL',
    'retry-events': 'list ordinal offset name raw ratio position nearest seconds Q',
    'retry-time': 'list actor previous dt blend start threshold ShootOut SnLanding AnimEnd',
    'retry-ticks': 'list actor previous dt step old afterTransition positiveDt probe end notices',
    'retry-in': 'list no clip value C2196 J20 install inside out ok end C1744 clearVA oldShoot',
}
NAME = 'B_BLOCKED_JUMPSHOT_SHORT_2'


class Block(NamedTuple):
    inside: int
    out: int
    ok: int
    end: int


class Piece(NamedTuple):
    clip: Clip
    position: tuple  # C7 query of the OLD Block for 1242; Y not sent
    sector: int  # C7 query of the NEW ShootOut on its own basis
    ball: tuple  # untransformed, not a live pose
    blocks: dict[int, Block]
    blend: float = 0.1


def history(code):
    base = 0x54
    fields = stores([q for q in code if 0x49BF65 <= q[0] < 0x49C03F], base)
    expected = {0: 1496, 4: 1500, 12: 1508, 13: 1509, 32: 1360, 36: 1364, 40: 1368, 48: None}
    require({k: v[0] for k, v in fields.items()} == expected, 'retry J writes')
    for j, (field, width, load, store) in sorted(fields.items()):
        require(width == (1 if j in (12, 13) else 4), 'retry J width')
        src = '零' if field is None else ('B' if 32 <= j <= 40 else 'C') + str(field)
        yield base, j, 6876 + j, width, src, hx(load), hx(store)


def trace(clip, actor, previous=True, dt=DT, blend=0.1):
    require(actor in ('C', 'D'), 'retry actor')
    return sweep(clip, previous, dt, 0 if actor == 'C' else blend)


def marks(ticks):
    result = tuple(at(ticks, name) for name in ('ShootOut', 'SnLanding', 'AnimEnd'))
    require(None not in result and result[-1] == len(ticks), 'three notices on an uninterrupted 143')
    return result


def verify(c, motions, route, record):
    slots(c, CHAR, {78: 0x534ED0, 11: 0xB40680})
    slots(c, D, {23: 0x919710, 25: 0x91B7D0})
    (s,) = motions[PAIR]
    require((s.name, s.aux, s.line, s.va, s.condition) == (NAME, 0, 135142, 0x441AEA, 'direct'), '143 name')
    require(not {OLD[1], PAIR[1]}.intersection(route.mapping), 'pending number has no 43E160 mapping')
    g = indexed(c, 0x4444A8, 10)
    n = indexed(c, 0x444E54, 142)
    require((g, n, string(c, n)) == (0x4407C2, 0x441AE2, s.name), '11:143 direct')
    a = indexed(c, 0x539E94, 10, 0x539EDC)
    b = indexed(c, 0x539F60, 141, 0x539F8C)
    d = indexed(c, 0x91AC30, 10)
    require((a, b, d) == (0x5362DA, 0x537672, 0x919B3C), '143 starts')
    require(
        indexed(c, 0x921B3C, 137, 0x921B44) == 0x9209D8 and indexed(c, 0x921C04, 142, 0x921C74) == 0x921ACA,
        'no D scale or 2068 write',
    )
    for actor, pcs, blend in (
        ('C', (a, b, 0x537684, s.va, None, 0x53770A), '0'),
        ('D', (d, 0x92089D, 0x9208B3, s.va, 0x926870, 0x926936), 'D6956'),
    ):
        record('retry-play', actor, *PAIR, *map(hx, pcs), 1, blend, 0)
    for z in history(c.asm(0x49BDC0)):
        record('retry-j', *z)
    instructions(
        c,
        {
            0x4F48C7: 'call 0x53a3d0',
            0x4F49EA: 'push 0x8f',
            0x4F49EF: 'push 0xb',
            0x4F49F7: 'call 0x52cf00',
            0x4F4A0E: 'mov ecx, dword ptr [edx + 0x800]',
            0x4F4A14: 'mov dword ptr [eax + 0x550], ecx',
            0x4F4A2C: 'mov edx, dword ptr [eax + 0x804]',
            0x4F4A32: 'mov dword ptr [ecx + 0x554], edx',
            0x4F4A4A: 'mov eax, dword ptr [ecx + 0x808]',
            0x4F4A50: 'mov dword ptr [edx + 0x558], eax',
            0x4F4A62: 'mov dword ptr [eax + 0x55c], 2',
            0x4F4A6C: 'push 1',
            0x4F4A74: 'call 0x49bdc0',
            0x4F4A7F: 'mov byte ptr [eax + 0x6c9], 1',
            0x4F4ABC: 'mov dword ptr [ecx + 0x6d0], 6',
            0x52CF4A: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x52CF50: 'mov dword ptr [eax + 0x5d8], edx',
            0x52CF5C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x52CF62: 'mov byte ptr [eax + 0x5e4], dl',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
            0x49BE94: 'je 0x49c050',
            0x49BE9A: 'cmp dword ptr [ebp - 0x238], 1',
            0x49BEA1: 'je 0x49bea8',
            0x49BEA3: 'jmp 0x49d7c9',
            0x49BEF8: 'mov ecx, dword ptr [eax + 0x558]',
            0x49BEFE: 'push ecx',
            0x49BF0B: 'mov ecx, dword ptr [eax + 0x550]',
            0x49BF11: 'push ecx',
            0x49BF1E: 'mov ecx, dword ptr [eax + 0x554]',
            0x49BF24: 'push ecx',
            0x49BF3F: 'mov eax, dword ptr [edx + 0x48]',
            0x49BF42: 'call eax',
            0x49BF44: 'mov ecx, eax',
            0x49BF46: 'call 0x5542e0',
            0x49BF57: 'mov dword ptr [edx + 0x518], eax',
            0x49BF5D: 'lea ecx, [ebp - 0x54]',
            0x49BF60: 'call 0x49b630',
            0x49B6BC: 'mov dword ptr [eax + 0x14], 0',
            0x49B6C6: 'fld1',
            0x49B6C8: 'fstp dword ptr [ecx + 0x34]',
            0x49B6CE: 'fld dword ptr [0x1079ee4]',
            0x49B6D4: 'fstp dword ptr [edx + 0x38]',
            0x49BFEC: 'push 0',
            0x49BFEF: 'fld dword ptr [0x1079ee4]',
            0x49BFF9: 'fld1',
            0x49C004: 'movzx eax, byte ptr [edx + 0x5e5]',
            0x49C012: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x49C027: 'mov eax, dword ptr [edx + 0x138]',
            0x49C02D: 'call eax',
            0x49C02F: 'lea ecx, [ebp - 0x54]',
            0x49C039: 'add ecx, 0x4d0',
            0x49C03F: 'call 0x5493e0',
            0x49C04B: 'jmp 0x49d7c9',
        },
    )
    instructions(
        c,
        {
            0x441AE2: 'push 0x1075b60',
            0x441AEA: 'call 0x4459c0',
            0x441AEF: 'mov dword ptr [ebp - 0x1c], 0',
            0x441AF6: 'cmp dword ptr [ebp + 0x14], 0',
            0x441AFA: 'je 0x441b04',
            0x441B02: 'mov dword ptr [ecx], edx',
            0x5362EA: 'sub ecx, 2',
            0x536309: 'movzx eax, byte ptr [edx + 0x539f8c]',
            0x536310: 'jmp dword ptr [eax*4 + 0x539f60]',
            0x537672: 'push 0',
            0x537684: 'call 0x43e550',
            0x5376C8: 'fldz',
            0x5376CE: 'fldz',
            0x5376D3: 'push 0',
            0x5376D6: 'fldz',
            0x5376DC: 'fld1',
            0x5376F0: 'mov ecx, dword ptr [eax + 0x600]',
            0x5376F7: 'push 0',
            0x537707: 'mov edx, dword ptr [eax + 0x2c]',
            0x53770A: 'call edx',
            0x537736: 'jmp 0x538498',
            0x9198AE: 'call 0xb8ff30',
            0x9199F5: 'add edi, 0x1adc',
            0x9199FB: 'mov ecx, 0x10',
            0x919A00: 'rep movsd dword ptr es:[edi], dword ptr [esi]',
            0x919A6E: 'jmp dword ptr [edx*4 + 0x91ac30]',
            0x919B42: 'call 0x920080',
            0x9200FA: 'sub edx, 0x49',
            0x920103: 'cmp dword ptr [ebp - 0x164], 0x17',
            0x92010A: 'ja 0x92089d',
            0x9208AD: 'push 0xb',
            0x9208B3: 'call 0x43e550',
            0x9208F1: 'fld1',
            0x920905: 'call 0x926870',
            0x92096E: 'sub ecx, 6',
            0x920977: 'cmp dword ptr [ebp - 0x230], 0xbc',
            0x920989: 'movzx eax, byte ptr [edx + 0x921b44]',
            0x920990: 'jmp dword ptr [eax*4 + 0x921b3c]',
            0x9209F1: 'sub eax, 1',
            0x9209FA: 'cmp dword ptr [ebp - 0x234], 0xa7',
            0x920A10: 'movzx edx, byte ptr [ecx + 0x921c74]',
            0x920A17: 'jmp dword ptr [edx*4 + 0x921c04]',
            0x926913: 'fld dword ptr [edx + 0x1b2c]',
            0x92692A: 'mov edx, dword ptr [ecx + 0x71c]',
            0x926936: 'call 0xb40680',
        },
    )
    reals(c, {0x49BFEF: 0.1, 0x49B6CE: 0.1})
    witnesses(
        c,
        {
            207372: '*(_DWORD *)(this + 1524) = a2;',
            207373: '*(_BYTE *)(this + 1528) = a3;',
            214708: 'sub_52CF00(*(_DWORD *)(v18 + 40), 11, 143);',
            214709: ') + 1488) + 1360) = *(_DWORD *)(*(_DWORD *)(v18 + 40) + 2048);',
            214712: '*(_DWORD *)(*(_DWORD *)(*(_DWORD *)(v18 + 40) + 1488) + 1372) = 2;',
            214713: 'sub_49BDC0(*(_DWORD **)(v18 + 40), 1);',
            214714: '*(_BYTE *)(*(_DWORD *)(v18 + 40) + 1737) = 1;',
            238274: '*(_DWORD *)(this + 1496) = *(_DWORD *)(this + 1500);',
            238275: '*(_BYTE *)(this + 1508) = *(_BYTE *)(this + 1509);',
            238276: '*(_DWORD *)(this + 1500) = a2;',
            238277: '*(_BYTE *)(this + 1509) = a3;',
            174792: 'this + 372) + 1304) = sub_5542E0(v3, v66, v67, SLODWORD(v68));',
            174795: 'v123[0] = *(this + 374);',
            174796: 'v123[1] = *(this + 375);',
            174797: 'v124 = *((_BYTE *)this + 1508);',
            174798: 'v125 = *((_BYTE *)this + 1509);',
            174800: 'v126 = *(_DWORD *)(*(this + 372) + 1360);',
            174801: 'v127 = *(_DWORD *)(*(this + 372) + 1364);',
            174802: 'v128 = *(_DWORD *)(*(this + 372) + 1368);',
            174807: 'result = sub_5493E0(this + 308, v123);',
            135142: 'sub_4459C0((int)v5, "B_BLOCKED_JUMPSHOT_SHORT_2");',
            135144: '*a4 = 0;',
            243499: 'case 0x8Fu:',
            243500: 'sub_43E550(v415, a2, a3, nullptr);',
            243507: '*(this + 384),',
            243509: '1.0,',
            243510: '0.0,',
            243519: 'case 0x90u:',
            702120: 'sub_43E550(v189, 11, *(unsigned __int8 *)(this + 6889), nullptr);',
            702124: 'sub_926870(this, *v84, 1.0);',
            704510: ')(this + 1820), a2, a3, *(float *)(this + 6956), 0, 0.0, 0.0);',
        },
    )


def blocks(route, drive, defense, tag, old, record):
    out = {}
    for no in (10, 13):
        d, _, h, c7, _, side, z = trial(route, drive, defense, tag, True, no == 13)
        clip = defense.logic[no, tag]
        inside, leave, catch, ok, tail = times(clip)
        require(
            (d.code, c7.me, c7.history, h.h232, side, catch, z.effect.mine) == (no, 7, 0, 1, False, None, 6),
            'one seven',
        )
        # The Game install precedes its first push on step 3.
        result = out[no] = Block(*(j + 2 for j in (inside, leave, ok, tail)))
        require(
            result.inside == z.at < old and z.effect.retry and not z.effect.queue, 'new shot before old release'
        )
        record(
            'retry-in',
            tag,
            no,
            clip.key,
            c7.me,
            c7.backup,
            c7.history,
            3,
            *result,
            z.effect.mine,
            hx(z.effect.clear),
            old,
        )
    return out


def report(c, sc, idx, motions, route, drive, defense, record, check):
    verify(c, motions, route, record)
    blend = single(sc.game_config[FILE].findtext('blendIn'))
    require(blend == single(0.1), 'character blend')
    grid, _ = manifest(sc.game_config[SET])
    pieces = {}
    rows = table('清單', '段', '事件位移', 'ORIGIN／BALL 位移', 'BALL（局部）')
    pushes = table('段', '有舊槽', '傳入過渡', '實用過渡', '起始', '離手', '落地聲名', '尾')
    for tag in LISTS:
        options, clip = candidates(idx, tag, NAME)
        require(len(options) == 1 and (clip.rate, clip.frames) == (30, 36), 'one 143')
        offset, _, nr, _, _, sample = keyframe(clip, sc.origins, sc.track_gaps)
        require(nr == 15 and tuple(e.name for e in clip.events) == ('ShootOut', 'SnLanding'), 'retry markers')
        spot = contact(drive, tag)[0]
        _, sector = aim(grid, sample.origin.xyz)
        old = at(sweep(drive[tag])[1], 'ShootOut')
        require(sector == 3 and old == 10, 'old and new queries')
        block = blocks(route, drive, defense, tag, old, record)
        pieces[tag] = Piece(clip, spot, sector, sample.ball.xyz, block, blend)
        record(
            'retry-clips',
            tag,
            clip.key,
            clip.offset,
            clip.name,
            clip.frames,
            number(clip.rate),
            sector,
            drive[tag].key,
            old,
            sample.origin.offset,
            fmt(sample.origin.xyz),
            sample.ball.offset,
            fmt(sample.ball.xyz),
        )
        rows.append(
            row(tag, clip.key, offset, f'{sample.origin.offset}／{sample.ball.offset}', fmt(sample.ball.xyz))
        )
        for j, e in enumerate(clip.events):
            t = clip.event_time(e.name)
            pos = single(clip.frames * e.fraction)
            record(
                'retry-events',
                tag,
                j,
                offset + 69 * j,
                e.name,
                e.raw.hex(),
                number(e.fraction),
                number(pos),
                int(pos + 0.5),
                repr(t),
                number(query_time(t)),
            )
        for actor, previous, dt in product(('C', 'D'), range(2), (DT, 0.0625, single(1 / 30))):
            w, ticks = trace(clip, actor, previous, dt, blend)
            k = marks(ticks)
            record(
                'retry-time', tag, actor, previous, *map(number, (dt, w.transition, w.start, w.threshold)), *k
            )
            if dt == DT:
                require(k == ((5, 6, 11) if actor == 'D' and previous else (4, 5, 10)), 'default notices')
                if tag == 'M':
                    pushes.append(
                        row(
                            actor,
                            previous,
                            number(blend if actor == 'D' else 0),
                            number(w.transition),
                            number(w.start),
                            *k,
                        )
                    )
            for i, q in enumerate(ticks, 1):
                record(
                    'retry-ticks',
                    tag,
                    actor,
                    previous,
                    number(dt),
                    i,
                    *map(number, q[:4]),
                    int(q.end),
                    csv(q.notices),
                )
    document(
        'play',
        '改投的兩份歷史與兩次 ShootOut',
        [
            [
                '## 一份來自 7，一份來自 2',
                '',
                '沿[前一球](block-contact.md)的正面算例，F=0、K=2、不按 S。步 3 套 `19:10` 或另給強化池的 `19:13`，回值 7。`retry-in` 由實段重推：步 7／6 的 `BlockIn` 早於原 `11:6` 第 10 推；它替 **2** 換段，沒有讓原灌籃再離手。7 的 [J+20](block-apply.md) 兩種都是 0。',
                '* 原出手若 `4E2E80` 已將預定 C2+1524/1528 寫成 `11:6`，`4F49F7 → 52CF00` 備當前到 +1496/1508，寫**當前** +1500/1509 為 `11:143`。它不是 `52D1A0`，也沒把 +2028/2032 抄到預定。',
                '* `49BDC0(1)` 的 `49BF46 → 5542E0` 查**區、值、序**，`49BF57` 存 B+1304。不是一般 `49D5B1`，也不經 `49CF59` 重抽。`retry-j` 由相鄰指令復原 EBP−54h 的 8 處明寫：J+0/12 備舊組號、+4/13 當前、+32/36/40 抄 B+1360/64/68、+48 零。`49B630` 初置 +20 零、+52/56 為 1/.1。沒有解指標或分值。',
                '* `49C02D` 先用 1、.1f 呼 C2.v78，`49C03F` 才把 J 放進 C2+1232。`4F4A7F` 更後面才掛離手旗。D2 先推舊段再抄 64 B 到 +6876；不是收到另一次 1007。',
            ],
            [
                '## 同名，過渡不同',
                '',
                f'`441AE2` 選 `{NAME}`。兩份都只有一段，36 格、30 fps。`retry-events` 記解出的檔內偏移和原 byte；`ShootOut` 的比例乘格數存 float 得 15，`SnLanding` 得 18，`AnimEnd` 是另外判的。',
                *rows,
                '',
                '* C：`5362DA → 537672`，`53770A` 用倍率 1、**過渡 0**，`537736` 跳走。後面讀 ORIGIN、BALL 調縮放的臂是 144／194。',
                '* D：`919B42 → 920080`。143 不在 73…96，`920905 → 926870` 用倍率 1、[D+6956](step-spatial.md) 的 blendIn，不是讀 J+56。另有兩次[重連](retry-view.md)。',
                '* 下表 MF 相同，dt=.125，第一推記 1。舊槽符合過渡條件，倍率與偏移固定。`retry-ticks` 另含 .0625 與 f(1/30)。這不是用 Q 秒整除步長。',
                *pushes,
                '',
                '若兩邊同在步 8 首推，C 第 4 推即步 11，D 有舊槽時到步 12。這只是未再換段的排程；實際 J 抵達步、站姿延遲、邏輯球與畫面球另算。',
            ],
        ],
        check,
    )
    return pieces
