"""Conditional call and increment sites only. A virtual call, a main helper, and a T write are separate."""

from itertools import product
from typing import NamedTuple

import board_release
from assist_kind import kind
from assist_probe import display, document
from client import instructions, require, row, table
from creation_ui import csv, witnesses
from jumper_expiry import HIT, MISS, decide
from jumper_release import actions
from passing_probe import hx
from play_modes import FS, LAYERS, practice_word, size, stage

TABLES = {
    'assist-out': 'layer group F local kind C1392 B1360 armed S3609 count launch v86 payload7014 L10316 peer6703 stores next3609',
    'assist-due': 'case local former C1384 C1395 mark C2024 F count compare tag19 byte11 v88 arg bytes7030 other4 first605 site6702 b2 v110 body7070 stores after3609 queue',
    'assist-pairs': 'releaseMark dueMark equal outWrites dueWrites v88 arg third',
}
START = {1: 598, 2: 596, 3: 600}
END = {1: 599, 2: 597, 3: 601}
V88 = 0x4E44E3
HIT_STATS = 0x4E4FF7
MISS_STATS = 0x4E58BF


class Mode(NamedTuple):
    """Readings on this machine. No assumption that Practice runs the Game initializer."""

    layer: str = 'Game'
    f: int = 0
    master: bool = True  # 11B6AEC
    active: bool = True  # S+3616
    present: bool = True  # T = S[+4]
    saved: int | None = None  # Practice v86 only

    @property
    def count(self):
        return bool(self.master and self.active and self.present)

    def width(self, slot):
        return size(self.layer, slot, self.f, saved=self.saved)


def game(k, *, f=0, master=True, q=0, flag6744=0, present=True):
    s = stage(f, k, flag6744, q, master, False)
    return Mode('Game', f, master, s.after, present)


class Shot(NamedTuple):
    value: int = 10000
    reference: int = 10000
    points: int = 2
    saved: int = 22  # C+1480


class Out(NamedTuple):
    launch: bool  # 53A290
    v86: int | None
    main: int | None  # single value, not length
    word: int | None  # resulting Practice word if incremented
    peer: int | None  # 6703 points
    stores: tuple
    mark: int


def release(mode, shot, local, mark, *, group=11, armed=True, fourth=1, person=1, flag1392=False, word=0):
    """At the two different ShootOut handlers. Token and points read at release."""
    require(group in (11, 12, 18) and 0 <= mark <= 255, 'release readings')
    f = mode.f
    stores = ()
    if group == 18:
        launch, call, _ = board_release.release(fourth, local, f, flag1392, shot.value)
        pc = (0x513703 if f else 0x51363D) if call else None
        peer = None
        if pc == 0x51363D and mode.master and mode.active:
            mark = 0  # before T pointer test
            if mode.present:
                stores = (594,)
    else:
        launch, call, _, peer_call = actions(armed, local, f, person, shot.value)
        pc = (0x4E6C89 if f else 0x4E6B5B) if call else None
        peer = shot.points if peer_call else None
        if pc == 0x4E6B5B and mode.count:
            stores = (594, START[mark]) if mark in START else (594,)
    practice = mode.layer == 'GamePractice' and bool(pc)
    return Out(
        bool(launch),
        pc,
        shot.points if pc and mode.width(86) else None,
        practice_word(86, word, shot.points) if practice else None,
        peer,
        stores,
        mark,
    )


class Due(NamedTuple):
    branch: str
    tag: bool  # 49B2A0(6,19,0) was reached
    byte11: bool  # EBP-11h, after owner test
    v88: bool  # also sets EBP-20h
    arg: int | None
    main: int | None  # length of 7030 if reached
    word: int | None
    other: bool  # 438E30(4) only
    peer: int | None  # call VA of 6702
    points: int | None
    v110: int | None
    body: tuple | None  # logical values only
    stores: tuple
    mark: int
    queue: int | None


def due(
    mode,
    shot,
    local,
    owner,
    prev,
    former,
    held,
    flag,
    mark,
    *,
    person=1,
    enabled=True,
    blocked=False,
    word=0,
    aux=False,
):
    """Strict C expiry reached; fixed readings inside this portion of 4E4270.

    `local` is 5813C0(C); `owner` is (B+1284 == P.key); `former` is 581290(B+1288).
    `aux` means the object at 549CA0()+4 is there, **not** that T exists.
    """
    require(0 <= mark <= 255 and 0 <= prev <= 0xFFFFFFFF, 'expiry readings')
    result = decide(
        shot.value,
        shot.reference,
        blocked=blocked,
        local=local,
        owner=owner,
        enabled=enabled,
        f=mode.f,
        points=shot.points,
    )
    equal = not blocked and shot.value == shot.reference
    tag = bool(equal and flag and held < 3)
    byte11 = bool(tag and local and owner)
    v88 = byte11 and person == 1
    stores = []
    if tag and owner and former and mode.count:
        stores.append(605)
    pc = {HIT: HIT_STATS, MISS: MISS_STATS, None: None}[result.site]
    if pc == HIT_STATS and mode.count:
        if mark in END:
            stores.append(END[mark])
        if v88:
            stores.append(609)
    body = (result.points, shot.points, kind(shot.saved)) if pc and mode.width(110) else None
    require((body is not None) == result.stats, 'v110 gate agrees with jumper verdict')
    practice = v88 and mode.layer == 'GamePractice'
    return Due(
        result.reason,
        tag,
        byte11,
        v88,
        prev if v88 else None,
        mode.width(88) if v88 else None,
        practice_word(88, word) if practice else None,
        bool(aux and byte11 and former),
        result.site,
        result.points,
        pc,
        body,
        tuple(stores),
        0 if blocked else mark,
        result.request,
    )


def verify(c):
    instructions(
        c,
        {
            0x4E6A87: 'je 0x4e6aae',
            0x4E6A8C: 'call 0x53a290',
            0x4E6AED: 'call 0x5813c0',
            0x4E6AF7: 'je 0x4e6cbf',
            0x4E6B27: 'cmp dword ptr [ecx + 0xc], 0',
            0x4E6B2B: 'jne 0x4e6c27',
            0x4E6B3A: 'mov ecx, dword ptr [eax + 0x55c]',
            0x4E6B55: 'mov eax, dword ptr [edx + 0x158]',
            0x4E6B5B: 'call eax',
            0x4E6B5D: 'cmp dword ptr [0x11b6aec], 0',
            0x4E6B64: 'je 0x4e6c25',
            0x4E6B75: 'mov edx, dword ptr [ecx + 0xe20]',
            0x4E6B82: 'je 0x4e6c25',
            0x4E6B9D: 'je 0x4e6c25',
            0x4E6BB1: 'mov byte ptr [ecx + 0x252], al',
            0x4E6BC2: 'mov al, byte ptr [edx + 0xe19]',
            0x4E6C2D: 'and eax, 4',
            0x4E6C30: 'or eax, 0x20',
            0x4E6C33: 'jne 0x4e6c41',
            0x4E6C44: 'cmp dword ptr [edx + 0x568], 1',
            0x4E6C4B: 'jne 0x4e6c8b',
            0x4E6C56: 'cmp dword ptr [ecx + 0x550], 0',
            0x4E6C5D: 'je 0x4e6c8b',
            0x4E6C68: 'mov ecx, dword ptr [eax + 0x55c]',
            0x4E6C83: 'mov eax, dword ptr [edx + 0x158]',
            0x4E6C89: 'call eax',
            0x4E6C9E: 'mov eax, dword ptr [edx + 0x55c]',
            0x4E6CBA: 'call 0xa37780',
            0x51356C: 'cmp dword ptr [eax + 0x6d4], 0',
            0x513573: 'je 0x51370f',
            0x51357C: 'call 0x53a290',
            0x5135D8: 'cmp dword ptr [ecx + 0xc], 0',
            0x5135DC: 'jne 0x5136a2',
            0x513603: 'call 0x5813c0',
            0x51360D: 'je 0x5136a0',
            0x51361C: 'mov ecx, dword ptr [eax + 0x55c]',
            0x513637: 'mov eax, dword ptr [edx + 0x158]',
            0x51363D: 'call eax',
            0x51363F: 'cmp dword ptr [0x11b6aec], 0',
            0x513646: 'je 0x5136a0',
            0x513653: 'mov edx, dword ptr [ecx + 0xe20]',
            0x513660: 'je 0x5136a0',
            0x51366D: 'mov byte ptr [eax + 0xe19], 0',
            0x513674: 'call 0x549960',
            0x513689: 'je 0x5136a0',
            0x51369A: 'mov byte ptr [edx + 0x252], cl',
            0x5136A8: 'and ecx, 0x24',
            0x5136AB: 'jne 0x5136b9',
            0x5136B0: 'cmp dword ptr [edx + 0xc], 0x80',
            0x5136B7: 'jne 0x513705',
            0x5136BC: 'movzx ecx, byte ptr [eax + 0x570]',
            0x5136C5: 'jne 0x513705',
            0x5136D0: 'cmp dword ptr [eax + 0x550], 0',
            0x5136D7: 'je 0x513705',
            0x5136E2: 'mov eax, dword ptr [edx + 0x55c]',
            0x5136FD: 'mov eax, dword ptr [edx + 0x158]',
            0x513703: 'call eax',
            0x4E42C1: 'mov eax, dword ptr [edx + 0x30]',
            0x4E42C6: 'mov dword ptr [ebp - 0x10], eax',
            0x4E439B: 'je 0x4e43c7',
            0x4E43BB: 'mov byte ptr [ecx + 0xe19], 0',
            0x4E43C2: 'jmp 0x4e64b4',
            0x4E43E5: 'cmp eax, dword ptr [edx + 0x560]',
            0x4E43EB: 'jne 0x4e568c',
            0x4E43F1: 'mov dword ptr [ebp - 0x20], 0',
            0x4E43F8: 'mov byte ptr [ebp - 0x11], 0',
            0x4E443C: 'push 0x13',
            0x4E4446: 'call 0x49b2a0',
            0x4E4473: 'call 0x5813c0',
            0x4E447D: 'je 0x4e44f0',
            0x4E4497: 'mov eax, dword ptr [eax + 0x504]',
            0x4E449D: 'cmp eax, dword ptr [edx]',
            0x4E449F: 'jne 0x4e44f0',
            0x4E44A7: 'cmp dword ptr [ecx + 0x568], 1',
            0x4E44AE: 'jne 0x4e44ec',
            0x4E44BC: 'mov ecx, dword ptr [eax + 0x508]',
            0x4E44C2: 'push ecx',
            0x4E44DD: 'mov eax, dword ptr [edx + 0x160]',
            0x4E44E3: 'call eax',
            0x4E44E5: 'mov dword ptr [ebp - 0x20], 1',
            0x4E44EC: 'mov byte ptr [ebp - 0x11], 1',
            0x4E44F0: 'call 0x549ca0',
            0x4E4501: 'mov edx, dword ptr [ecx + 4]',
            0x4E4511: 'je 0x4e459d',
            0x4E453F: 'call 0x5813c0',
            0x4E4549: 'je 0x4e459d',
            0x4E4563: 'mov eax, dword ptr [eax + 0x504]',
            0x4E456B: 'jne 0x4e459d',
            0x4E4579: 'mov eax, dword ptr [edx + 0x508]',
            0x4E4583: 'call 0x581290',
            0x4E458D: 'je 0x4e459d',
            0x4E458F: 'push 4',
            0x4E4598: 'call 0x438e30',
            0x4E459D: 'cmp dword ptr [0x11b6aec], 0',
            0x4E45A4: 'je 0x4e4646',
            0x4E45BB: 'mov eax, dword ptr [edx + 0xe20]',
            0x4E45CE: 'je 0x4e4646',
            0x4E45E8: 'mov edx, dword ptr [edx + 0x504]',
            0x4E45EE: 'cmp edx, dword ptr [ecx]',
            0x4E45F0: 'jne 0x4e4646',
            0x4E45FE: 'mov edx, dword ptr [ecx + 0x508]',
            0x4E4605: 'mov ecx, dword ptr [ebp - 0x10]',
            0x4E4608: 'call 0x581290',
            0x4E4612: 'je 0x4e4646',
            0x4E4625: 'mov edx, dword ptr [ecx + 4]',
            0x4E462F: 'je 0x4e4646',
            0x4E4640: 'mov byte ptr [edx + 0x25d], cl',
            0x4E4646: 'jmp 0x4e488a',
            0x4E492F: 'and edx, 0x27',
            0x4E494F: 'je 0x4e5687',
            0x4E497D: 'call 0x5813c0',
            0x4E4987: 'je 0x4e510f',
            0x4E49AD: 'jne 0x4e510f',
            0x4E4B84: 'movzx eax, byte ptr [ebp - 0x11]',
            0x4E4BB1: 'call 0x5d8dd0',
            0x4E4DD0: 'movzx edx, byte ptr [ecx + 0x573]',
            0x4E4DD9: 'je 0x4e510f',
            0x4E4E20: 'call 0xa37650',
            0x4E4F94: 'call 0x5813c0',
            0x4E4F9E: 'je 0x4e510f',
            0x4E4FF7: 'call eax',
            0x4E4FF9: 'cmp dword ptr [0x11b6aec], 0',
            0x4E5000: 'je 0x4e510f',
            0x4E5017: 'mov edx, dword ptr [ecx + 0xe20]',
            0x4E502A: 'je 0x4e510f',
            0x4E5041: 'mov ecx, dword ptr [eax + 4]',
            0x4E5051: 'je 0x4e510f',
            0x4E5068: 'mov al, byte ptr [edx + 0xe19]',
            0x4E50EF: 'cmp dword ptr [ebp - 0x20], 0',
            0x4E50F3: 'je 0x4e510f',
            0x4E5109: 'mov byte ptr [ecx + 0x261], al',
            0x4E577C: 'call 0x5813c0',
            0x4E5786: 'je 0x4e58c1',
            0x4E57BC: 'call 0xa37650',
            0x4E58BF: 'call eax',
            # The lengths and mode gates are checked in play_modes. Also trace the source DWORD.
            0xA2BF68: 'push 4',
            0xA2BF6A: 'lea eax, [ebp + 8]',
            0xA2BF6D: 'push eax',
            0xA2BF75: 'call 0xfe0cc4',
            0xA2BF83: 'add edx, 4',
            0xA2BFA6: 'push 0x1b66',
            0xA2BFAB: 'call 0xc6e600',
            0x9A787A: 'push 4',
            0x9A787C: 'lea edx, [ebp + 8]',
            0x9A787F: 'push edx',
            0x9A7887: 'call 0xfe0cc4',
            0x9A7895: 'add ecx, 4',
            0x9A78B8: 'push 0x1b66',
            0x9A78BD: 'call 0xc6e600',
            0xA2C3F4: 'mov edx, dword ptr [ebp + 8]',
            0xA2C3F7: 'mov dword ptr [ebp - 4], edx',
            0xA2C41E: 'push 4',
            0xA2C420: 'lea ecx, [ebp - 4]',
            0xA2C423: 'push ecx',
            0xA2C42B: 'call 0xfe0cc4',
            0xA2C439: 'add eax, 4',
            0xA2C45C: 'push 0x1b76',
            0xA2C461: 'call 0xc6e600',
            0x9A7A8F: 'mov eax, dword ptr [ebp + 8]',
            0x9A7A92: 'mov dword ptr [ebp - 8], eax',
            0x9A7AB9: 'push 4',
            0x9A7ABB: 'lea edx, [ebp - 8]',
            0x9A7ABE: 'push edx',
            0x9A7AC6: 'call 0xfe0cc4',
            0x9A7AD4: 'add ecx, 4',
            0x9A7AF7: 'push 0x1b76',
            0x9A7AFC: 'call 0xc6e600',
        },
    )
    witnesses(
        c,
        {
            208109: '+ 1320) < 3.0',
            208111: '6, 19, 0',
            208114: '1284)',
            208116: '+ 346) == 1',
            208120: '+ 1288)',
            208121: 'v177 = 1;',
            208123: 'v181 = 1;',
            208133: 'sub_581290',
            208136: 'sub_438E30(v4, 4)',
            208145: 'sub_581290',
            208150: 'v176 + 605',
            208166: 'sub_5813C0',
            208402: 'v40 = v181',
            208405: '5D8DD0',
            208539: 'v177 != 0',
            208540: '++v159[609]',
            208941: '1384) == 1',
            208956: '++v13[594]',
            208976: 'sub_A37780',
            227221: '+ 1392) == 0',
            227239: '3609) = 0',
            227242: 'v5 + 594',
            827478: 'v4 = Src;',
            761542: 'v4 = Src;',
            827588: 'Src = a2;',
            827591: 'v4 = a2;',
            761592: 'Src = a2;',
            761595: 'v3 = a2;',
        },
    )


def report(c, record, check):
    verify(c)
    for layer, g, f, here, person, flag, value in product(
        LAYERS, (11, 12, 18), FS, range(2), range(2), range(2), (0, 10000)
    ):
        mode = Mode(layer, f, active=layer != 'GamePractice' and not f)
        shot = Shot(value)
        for ready in range(2):
            r = release(mode, shot, here, 3, group=g, armed=ready, fourth=ready, person=person, flag1392=flag)
            record(
                'assist-out',
                layer,
                g,
                f,
                here,
                person,
                flag,
                value,
                ready,
                3,
                int(mode.count),
                int(r.launch),
                hx(r.v86),
                r.main,
                r.word,
                r.peer,
                csv(r.stores),
                r.mark,
            )
    rows = table(
        '讀值', '投者門', '前鍵門', '6:19', 'v88(前鍵)', '7030 B', '438E30(4)', '6702 第二值', '7070', '加 T'
    )
    base = game(1)
    # Scattered predicates held apart, including supplied readings not derived from the normal initializer.
    cases = {
        '相等': {},
        '不是持球人': {'owner': False},
        '種類零': {'person': 0},
        '關1395': {'enabled': False},
        '超窗': {'held': 3},
        '清旗': {'flag': False},
        '先退': {'blocked': True},
        '不等': {'shot': Shot(0)},
        '關計次': {'mode': game(2)},
        '無表': {'mode': base._replace(present=False)},
        '另給F4': {'mode': game(1, f=4)},
        '另關兩門': {'mode': game(1, f=4), 'enabled': False},
    }
    for name, override in cases.items():
        for here, former in product(range(2), repeat=2):
            kw = {
                'mode': base,
                'shot': Shot(),
                'local': here,
                'owner': True,
                'prev': 1,
                'former': former,
                'held': 2.875,
                'flag': True,
                'mark': 3,
                'aux': True,
            }
            kw.update(override)
            d = due(**kw)
            m = kw['mode']
            record(
                'assist-due',
                name,
                here,
                former,
                kw.get('person', 1),
                int(kw.get('enabled', True)),
                kw['mark'],
                int(kw.get('blocked', False)),
                m.f,
                int(m.count),
                d.branch,
                int(d.tag),
                int(d.byte11),
                hx(V88 if d.v88 else None),
                d.arg,
                d.main,
                int(d.other),
                int(605 in d.stores),
                hx(d.peer),
                d.points,
                hx(d.v110),
                csv(d.body or ()),
                csv(d.stores),
                d.mark,
                d.queue,
            )
            if (here, former) == (1, 0) or name == '相等':
                rows.append(
                    row(
                        name,
                        here,
                        former,
                        int(d.tag),
                        display(d.arg),
                        display(d.main),
                        int(d.other),
                        display(d.points),
                        display(d.body),
                        display(d.stores),
                    )
                )
    marks = table('離手讀', '到期讀', '離手加 T', '相等加 T', '7070 第三欄')
    for first, last, eq in product((0, 1, 2, 3, 255), (0, 1, 2, 3, 255), range(2)):
        s = Shot(10000 * eq)
        r = release(base, s, True, first)
        z = due(base, s, True, True, 1, False, 2, True, last)
        record('assist-pairs', first, last, eq, csv(r.stores), csv(z.stores), int(z.v88), z.arg, z.body[2])
        if eq and (first == last or (first, last) == (3, 1)):
            marks.append(row(first, last, csv(r.stores), csv(z.stores), z.body[2]))
    document(
        'records',
        '離手、到期、前鍵：一個提示，三個本機問題',
        [
            [
                '## 離手已經可以問 7014',
                '',
                '`assist-out` 給 S+3609=3、B+1372=2。armed 一欄在 11/12 讀作 +1737、在 18 讀作 +1748；分別設 0、1。F=0 的 Game／PlayGround 另給計次三項皆有，Practice 此表另給關、兩處模式讀值相同。',
                '',
                '1. `4E6960`：本機門過，F=0 在 `4E6B5B` 問 L.v86；6AEC、S+3616、T 皆有才加 T+594 和可能的分類格。F 非零的 `and 4; or 20h` **恆非零**，仍要 C+1384=1、B+1360 非零才問。兩支本機都還有 6703，不必已啟動出手鐘。',
                '2. `513560`：+1748 非零才走。F=0 本機 `51363D` 問，6AEC、S+3616 有則**先清** S+3609、有 T 才加 594。F 非零另看 `(F & 24h) 或 F=128`、+1392 零、B+1360 非零，不照搬 5813C0。無此處的 6703。',
                '3. v86 是槽呼叫；[主線的門](play-modes.md)另外判。`A2BF6A / 9A787C` 直接取第一個堆疊參數的地址，複製 4 B。Practice 先加的 L+10316 從 0 起。`payload7014` 空與值 0 不同。',
            ],
            [
                '## 先問前鍵，後看 1395',
                '',
                '`assist-due` 是**獨立**的條件表，取 Game、2 分、C+1480=22、mark=3、`549CA0()+4` 有、球上前鍵 1。預設 F=0、K=1、計次開，+1395 非零、種類 1、持球人對、+1344 開且秒 2.875。兩個本機測試獨立給，不表示每一格都可由兩個不同鍵產生。',
                *rows,
                '',
                '* 「相等」是 B+1360 等於 +1376。C+2024 非零在比較前清自己、清 S+3609 並退。`6:19` 表示 `49B2A0(6,19,0)`，在查投者、球主和前鍵之前。超窗例恰 3。',
                '* 這個提示內，投者門過、球主對就置 EBP−11h 這個 **byte**；種類還須為 1 才問 v88、再置 EBP−20h 這個 **DWORD**。前一格在部分 K=0/1、當前組 1/2/35 路徑交 `5D8DD0`，後一格到 `4E50EF` 才決定是否另加 609。兩者都不看 v88 內是否發出主線。',
                '* `4E44BC` 取前鍵，`4E44E3` 問 v88，沒有先查前鍵對不對應某位球員。槽內過門才把引數複製 4 B，Game／PlayGround 經 EBP−4、`A2C42B`，Practice 經 EBP−8、`9A7AC6`。`assist-due` 的 arg 是傳給槽的值，bytes7030 才看有沒有到主線。',
                '* `438E30(4)` 另要物件有、投者門和前鍵門都過、球主對。**T+605** 改查計次開關、球主、前鍵門和 T，這一段沒有再要求投者門。若前鍵與投者同是 2，兩門同過便是可能的讀值。',
                '* `6702` 第二值與 `7070` 見[到期兩臂](jumper-expiry.md)。`另關兩門` 給 F=4 且 +1395=0，先前仍問 v88，層內不交 7030；後面因 F & 27h 非零且 +1395 關略尾。',
            ],
            [
                '## 分類格不配平',
                '',
                '限定前鍵非本機、投者門和球主都過。`assist-pairs` 故意分別給離手與到期讀值；不宣稱中途真的有改寫。',
                *marks,
                '',
                '投失也可加離手格，投中走到 `4E4FF7` 後才可能加右邊的格，**不是每次有 594 就加 595**。兩處各讀一次 [S+3609](assist-kind.md)，都不是 7070 第三欄。',
            ],
        ],
        check,
    )
