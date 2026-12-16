"""Two independent searches, not a latch on the first candidate or a direction cone."""

from typing import NamedTuple

from client import instructions, row, table
from creation_ui import witnesses
from opening_pairs import SIX
from opening_probe import compact, direct
from passing_example import positions
from passing_probe import CHAR, slots
from passing_selection import candidate, relation
from pick_normal import distances
from pick_probe import document
from step_probe import reals
from step_spatial import degrees, diff, fmt, vec

TABLES = {
    'pick-find-sites': 'target caller callVA',
    'pick-targets': 'label order key team group no D7068 C1985 XYZ teammate same nearEligible d3 best',
    'pick-fallback': 'label order key allowed degrees best',
    'pick-find': 'label C1985 search key found atXZ at3',
    'pick-twice': 'first second firstKey request secondKey access passKeyBeforeTest',
}


class Player(NamedTuple):
    key: int
    team: int
    point: tuple
    group: int = 1
    no: int = 19
    ready: bool = True


class Search(NamedTuple):
    method: str
    key: int
    target: Player | None


def find(
    people, owner, forward, *, flag=False, mode=0, replay=False, team=None, local=None, absent=(), trace=None
):
    """Static candidate list through both loops. `absent` lets the later 57B2B0 fail independently."""
    if team is None:
        team = owner.team
    if local is None:
        local = owner.key
    people = tuple(people)

    def identity(p):
        return relation(mode, replay, p.team == owner.team, p.team == team, p.key == owner.key, p.key == local)

    best = -1
    limit = 65535.0
    for i, p in enumerate(people, 1):
        ally, same = identity(p)
        ok = p.ready and ally and not same and candidate(p.group, p.no)
        d = None
        if ok:
            _, d = distances(p.point, owner.point)
            if d < limit:
                best, limit = p.key, d
        if trace:
            trace(
                'pick-targets',
                i,
                p.key,
                p.team,
                p.group,
                p.no,
                int(p.ready),
                int(flag),
                fmt(vec(p.point)),
                int(ally),
                int(same),
                int(ok),
                compact(d) if ok else '',
                best,
            )
    method = '三維'
    if best == -1:
        method = '朝向'
        best, limit = 0, 360.0
        for i, p in enumerate(people, 1):
            ally, same = identity(p)
            ok = p.ready and ally and not same and candidate(p.group, p.no, flag)
            angle = None
            if ok:
                angle = degrees(diff(vec(p.point), vec(owner.point)), vec(forward))
                if angle < limit:
                    best, limit = p.key, angle
            if trace:
                trace('pick-fallback', i, p.key, int(ok), compact(angle) if ok else '', best)
    player = next((p for p in people if p.key == best and p.key not in absent), None)
    return Search(method, best, player)


def verify(c, record):
    direct(c, 'pick-find-sites', {0x53D1A0: (0x4A222F, 0x4E2918)}, record)
    slots(c, CHAR, {35: 0x47C800})
    instructions(
        c,
        {
            0x579772: 'mov dword ptr [ecx + 0x2c], edx',
            0x916F2A: 'mov dword ptr [eax], 0x10a99e4',
            0x917065: 'mov byte ptr [edx + 0x1b9c], 1',
            0x53D1D1: 'mov dword ptr [ebp - 8], 0xffffffff',
            0x53D1D8: 'fld dword ptr [0x107f680]',
            0x53D1E1: 'mov byte ptr [ebp - 0x44], 0',
            0x53D1E5: 'mov dword ptr [ebp - 0x40], 1',
            0x53D1EC: 'mov dword ptr [ebp - 0x3c], 0',
            0x53D1FA: 'call 0x57b3c0',
            0x53D20B: 'call 0x57b3e0',
            0x53D213: 'cmp dword ptr [ebp - 0x20], 0',
            0x53D217: 'je 0x53d395',
            0x53D220: 'mov ecx, dword ptr [eax + 0x2c]',
            0x53D223: 'mov dl, byte ptr [ecx + 0x1b9c]',
            0x53D232: 'jne 0x53d236',
            0x53D234: 'jmp 0x53d204',
            0x53D247: 'call 0x581610',
            0x53D251: 'je 0x53d270',
            0x53D264: 'call 0x581500',
            0x53D26E: 'je 0x53d272',
            0x53D270: 'jmp 0x53d204',
            0x53D278: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x53D287: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x53D290: 'cmp dword ptr [ebp - 0x4c], 1',
            0x53D294: 'je 0x53d30c',
            0x53D296: 'cmp dword ptr [ebp - 0x4c], 2',
            0x53D29A: 'je 0x53d30c',
            0x53D29C: 'cmp dword ptr [ebp - 0x4c], 0x20',
            0x53D2A0: 'je 0x53d30c',
            0x53D2A2: 'cmp dword ptr [ebp - 0x4c], 4',
            0x53D2A6: 'jne 0x53d2e7',
            0x53D2AC: 'cmp eax, 0x1f',
            0x53D2AF: 'je 0x53d30c',
            0x53D2B5: 'cmp ecx, 0x20',
            0x53D2B8: 'je 0x53d30c',
            0x53D2BE: 'cmp edx, 0x24',
            0x53D2C1: 'je 0x53d30c',
            0x53D2C7: 'cmp eax, 0x23',
            0x53D2CA: 'je 0x53d30c',
            0x53D2D0: 'cmp ecx, 0x29',
            0x53D2D3: 'je 0x53d30c',
            0x53D2D9: 'cmp edx, 0x2d',
            0x53D2DC: 'je 0x53d30c',
            0x53D2E2: 'cmp eax, 0x2e',
            0x53D2E5: 'je 0x53d30c',
            0x53D2E7: 'cmp dword ptr [ebp - 0x4c], 0x1c',
            0x53D2EB: 'jne 0x53d2f6',
            0x53D2F1: 'cmp ecx, 7',
            0x53D2F4: 'je 0x53d30c',
            0x53D2F6: 'cmp dword ptr [ebp - 0x4c], 0x33',
            0x53D2FA: 'je 0x53d30c',
            0x53D2FC: 'cmp dword ptr [ebp - 0x4c], 0x36',
            0x53D300: 'je 0x53d30c',
            0x53D302: 'cmp dword ptr [ebp - 0x4c], 0x37',
            0x53D306: 'jne 0x53d390',
            0x53D320: 'mov eax, dword ptr [edx + 0x8c]',
            0x53D326: 'call eax',
            0x53D33C: 'add ecx, 0x4bc',
            0x53D34A: 'call 0x477f30',
            0x53D357: 'mov dword ptr [ebp - 0x14], edx',
            0x53D363: 'call 0x487d10',
            0x53D368: 'fstp dword ptr [ebp - 0xc]',
            0x53D36E: 'call 0x487d60',
            0x53D373: 'fld dword ptr [ebp - 0xc]',
            0x53D376: 'fld dword ptr [ebp - 4]',
            0x53D379: 'fcompp',
            0x53D37D: 'test ah, 0x41',
            0x53D380: 'jne 0x53d390',
            0x53D38B: 'mov edx, dword ptr [ecx]',
            0x53D38D: 'mov dword ptr [ebp - 8], edx',
            0x53D395: 'cmp dword ptr [ebp - 8], -1',
            0x53D399: 'jne 0x53d3a5',
            0x53D39E: 'call 0x53dbc0',
            0x53D3AC: 'call 0x57b2b0',
        },
    )
    instructions(
        c,
        {
            0x53DBE7: 'mov dword ptr [ebp - 4], 0',
            0x53DBEE: 'fld dword ptr [0x107f688]',
            0x53DC10: 'call 0x57b3c0',
            0x53DC21: 'call 0x57b3e0',
            0x53DC36: 'mov ecx, dword ptr [eax + 0x2c]',
            0x53DC39: 'mov dl, byte ptr [ecx + 0x1b9c]',
            0x53DC5D: 'call 0x581610',
            0x53DC7A: 'call 0x581500',
            0x53DCAD: 'movzx ecx, byte ptr [eax + 0x7c1]',
            0x53DCB6: 'je 0x53dcc2',
            0x53DCB8: 'cmp dword ptr [ebp - 0x4c], 9',
            0x53DCBE: 'mov byte ptr [ebp - 0x45], 1',
            0x53DD3A: 'movzx ecx, byte ptr [ebp - 0x45]',
            0x53DD40: 'je 0x53ddf6',
            0x53DD60: 'call eax',
            0x53DD84: 'call 0x477f30',
            0x53DD9D: 'add ecx, 0x448',
            0x53DDD1: 'call 0x53b6d0',
            0x53DDDC: 'fld dword ptr [ebp - 0x1c]',
            0x53DDE3: 'test ah, 0x41',
            0x53DDE6: 'jne 0x53ddf6',
            0x53DDF3: 'mov dword ptr [ebp - 4], eax',
            0x53DE02: 'call 0x57b2b0',
            0x53B6DC: 'call 0x487d60',
            0x53B6E4: 'call 0x487d60',
            0x53B6F0: 'call 0x4cc790',
            0x53B701: 'call 0xfe0eb6',
            0x53B715: 'fmul qword ptr [0x107ec60]',
            0x53B71B: 'fdiv qword ptr [0x107ec58]',
            0x58163E: 'and eax, 0x27',
            0x581641: 'jne 0x58164c',
            0x581643: 'cmp dword ptr [ebp - 4], 0x80',
            0x58164A: 'jne 0x581663',
            0x581652: 'mov eax, dword ptr [ecx + 0x20]',
            0x581657: 'cmp eax, dword ptr [edx + 0x20]',
            0x581669: 'mov ecx, dword ptr [edx + 0x84]',
            0x581671: 'cmp ecx, dword ptr [eax + 0x20]',
            0x581509: 'cmp dword ptr [0x11b69a8], 0',
            0x58151C: 'cmp eax, 2',
            0x58151F: 'jne 0x581525',
            0x58154A: 'and eax, 0x27',
            0x58154F: 'cmp dword ptr [ebp - 4], 0x80',
            0x581558: 'cmp dword ptr [ebp - 4], 0x10',
            0x581568: 'cmp eax, dword ptr [edx]',
            0x581579: 'mov ecx, dword ptr [edx + 0x68]',
            0x58157E: 'cmp ecx, dword ptr [eax]',
            0x4A222F: 'call 0x53d1a0',
            0x4E2918: 'call 0x53d1a0',
        },
    )
    reals(c, {0x53D1D8: 65535, 0x53DBEE: 360})
    witnesses(
        c,
        {
            696732: '7068',
            246027: '-1',
            246028: '65535',
            246032: '57B3C0',
            246034: '7068',
            246035: '581610',
            246036: '581500',
            246041: '46',
            246042: '== 7',
            246045: '55',
            246051: '477F30',
            246055: '487D10',
            246056: '487D60',
            246057: 'if ( v16 > (double)v14 )',
            246065: '-1',
            246066: '53DBC0',
            246068: '57B2B0',
            246321: '= 0',
            246335: '1985',
            246336: '== 9',
            246355: '53B6D0',
            246364: '57B2B0',
            278779: '5852E0',
            278783: 'return 0',
            177069: '53D1A0',
            207233: '53D1A0',
        },
    )


def six():
    coords = positions(0, 5.950625)
    return {k: Player(k, int(k >= 6), coords[k]) for k in SIX}


def report(c, record, check):
    verify(c, record)
    base = six()
    owner = base[2]._replace(group=23, no=4)
    base[2] = owner
    one, three = base[1], base[3]
    busy = three._replace(group=23)
    nine = one._replace(group=9)
    rows = table('例', '改哪裡', '依據', '查鍵', '找到', 'd3', 'dXZ')
    results = {}
    for label, change, update, flag, missing in (
        ('兩人', '兩位隊友都在組 1', {}, 0, ()),
        ('換人', '1 改組 23', {1: one._replace(group=23)}, 0, ()),
        ('關旗', '1 的 D+7068=0', {1: one._replace(ready=False)}, 0, ()),
        ('等距', '3 到 (0,0,0)', {3: three._replace(point=(0, 0, 0))}, 0, ()),
        ('升高', '1 到 (0,7,0)', {1: one._replace(point=(0, 7, 0))}, 0, ()),
        ('查空', '只有最後 57B2B0(1) 查空', {}, 0, (1,)),
        ('無人', '1 組 9，3 組 23', {1: nine, 3: busy}, 0, ()),
        ('回退', '上例另開傳者 +1985', {1: nine, 3: busy}, 1, ()),
        ('不回退', '1 組 9、3 組 1，仍開 +1985', {1: nine}, 1, ()),
    ):

        def note(table_name, *xs, label=label):
            record(table_name, label, *xs)

        s = find((base | update).values(), owner, (0, 0, 1), flag=flag, absent=missing, trace=note)
        results[label] = s.target.key if s.target else None
        x, d = map(compact, distances(owner.point, s.target.point)) if s.target else ('', '')
        record('pick-find', label, flag, s.method, s.key, int(s.target is not None), x, d)
        rows.append(row(label, change, s.method, s.key, int(s.target is not None), d or '—', x or '—'))
    for a, b, access in (
        ('兩人', '兩人', 1),
        ('兩人', '換人', 1),
        ('兩人', '無人', 1),
        ('兩人', '兩人', 0),
        ('無人', '兩人', 1),
    ):
        first = results[a]
        send = first is not None
        target = results[b] if send else None
        record(
            'pick-twice', a, b, first, int(send), target, access if target else None, target if access else None
        )
    document(
        'targets',
        '第一次問有沒有人，第二次才取傳球對象',
        [
            [
                '## 53D1A0 的兩處直呼',
                '',
                '`4A222F` 只測有無，隨後給[1041](pick-quick.md)的是自己。`4E2918` 在 **9 且 +1764 非零的片尾**，重查一次。兩次都依當時資料走以下步驟：',
                '',
                '1. `57B3C0 / 57B3E0` 列舉，要求候選 P+44 的 D+7068 非零（`917065` 初值 1），[581610 真、581500 假](passing-selection.md)。F=0 非回放時，是候選隊=M+132、鍵≠M+104，不讀自己 P 來當這兩個基準。',
                '2. 允許 C 組 1、2、32、51、54、55；4 配 31/32/35/36/41/45/46；28 配 7。以 `C.v35 − 自己位置` 量**三軸長**，存 float；`487D60` 正規化在存後。從 65535 往小找，嚴格比較、同距留先。**沒有**[按 S 傳球的 30° 篩選](passing-selection.md)。',
                '3. 只有結尾鍵仍為 −1 才 `53DBC0` 重掃，另許傳者 +1985 非零時的組 9，取相對 C+1096 最小角，由 360 起。該支沒人符合仍呼 `57B2B0(0)`。前一支已有鍵、最後查鍵才找不到，則不回退。',
            ],
            [
                '## 兩位隊友換一個欄位試算',
                '',
                '設 2 為本機，P、M 的鍵和隊別都相符。沿用[六人](pick-example.md)，另給 2 的 C 位置 `(0,0,6.75)`、朝 +Z。兩位隊友 1 在原點、3 在 `(6,0,0)`，無鍵 0。以下每列都是一次新的搜尋，等距、升高、查空只是比較測試。',
                *rows,
                '',
                '若第一次是「兩人」，有 1 就能通過非空測試。第二次若是「換人」，得到 3；[片尾量距](pick-finish.md)會把 3 當原目標。即使第一次和第二次都找到 1，進傳球函式還有[改鍵的檢查](pick-pass.md)。`pick-twice` 以首次能操作、9 已成功且兩次之間無其他中斷為限，沒有把回退當作必定能傳。',
            ],
        ],
        check,
    )
