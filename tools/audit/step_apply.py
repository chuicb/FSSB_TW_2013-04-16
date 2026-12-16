"""v108 entry state, deferred movement, and the owner repair at the end of an update."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact
from passing_finish import finish
from passing_inputs import extras
from passing_probe import hx
from passing_ranges import neighbor
from step_probe import document, reals
from step_start import LOCKED, hand

TABLES = {
    'step-handoff': 'state no role moving requestState requestNo entryState entryNo path previous1496 previous1508 nextGroup nextNo v99 updated1588',
    'step-apply': 'K phase role oldGroup oldNo C2160 group no result callVA newGroup newNo',
    'step-defer': 'case index state remaining dt after result',
    'step-owner': 'position flag group no repair result computedSide',
    'step-penalty': 'oldGroup targetGroup targetNo K angle old2208 new2208',
}
HELD = (*LOCKED, 18, 19, 40)
STAND = (1, 4, 5, 6, 9, 17, 18)
RUN = (4, 5, 6, 7, 9, 8, 10, 11)


def apply(state, no, role, k, phase, group, target, busy=False):
    if k == 1:
        if role == 1 and phase == 5:
            return '覆寫', 0x4DB3D1, 1, 6
        if role != 1 and phase == 2:
            return '覆寫', 0x4DB414, 1, 19
    if state == 4 and no in HELD and group == 2 and not busy:
        return '略過', 0x4DB5DC, None, None
    if state in (9, 16, 7, 20, 11, 19) or state == 28 and no != 7 or state == 26 and no in (13, 14, 18, 19):
        return '排入', 0x4DB72E, None, None
    return '套用', 0x4DB9DC, group, target


def deferred(state, left, dt):
    """One element already present, after the K1 phase-5 clear branch."""
    after = single(single(left) - single(dt))
    return after, ('套用' if state in (1, 2) else '移除' if after < 0 else '保留')


def repair(group, no, fields):
    """Assume role=1 on arrival at the style check, not necessarily on entry to v107."""
    require(group in (1, 2), 'owner correction')
    if group == 1:
        return no if no in STAND or no in fields[:2] else fields[1]
    return no if no in RUN or no in fields[2:] else fields[3]


def penalty(old, group, no, k, angle, meter, fields):
    meter = single(meter)
    if k != 1 or old != 2 or meter <= 0 or group == 2 and no in (*fields[4:], 38, 39):
        return meter
    angle = single(angle)
    if angle == 0:
        return meter
    return single(meter - 0.5) if angle <= 50 and meter > 0.5 else 0.0


def verify(c):
    instructions(
        c,
        {
            0x51B2A0: 'push 2',
            0x51B2A5: 'call 0x52cf00',
            0x51B2AF: 'call 0x541dc0',
            0x51B2EB: 'mov eax, dword ptr [edx + 0x1b0]',
            0x51B2F1: 'call eax',
            0x51B353: 'call 0x52cf00',
            0x51B368: 'call edx',
            0x52CF4A: 'mov edx, dword ptr [ecx + 0x5dc]',
            0x52CF50: 'mov dword ptr [eax + 0x5d8], edx',
            0x52CF5C: 'mov dl, byte ptr [ecx + 0x5e5]',
            0x52CF62: 'mov byte ptr [eax + 0x5e4], dl',
            0x52CF6E: 'mov dword ptr [eax + 0x5dc], ecx',
            0x52CF7A: 'mov byte ptr [edx + 0x5e5], al',
            0x4DB38A: 'mov edx, dword ptr [ecx + 0x1298]',
            0x4DB396: 'cmp dword ptr [ebp - 0xf0], 1',
            0x4DB3A9: 'cmp dword ptr [eax + 0x5a4], 1',
            0x4DB3BE: 'cmp dword ptr [edx + 0x80], 5',
            0x4DB3D1: 'call 0x52cf00',
            0x4DB401: 'cmp dword ptr [edx + 0x80], 2',
            0x4DB414: 'call 0x52cf00',
            0x4DB493: 'cmp dword ptr [ecx + 0x5dc], 4',
            0x4DB59E: 'cmp dword ptr [ebp + 0x1c], 2',
            0x4DB5AA: 'cmp dword ptr [ecx + 0x870], 0',
            0x4DB5DC: 'call 0xb35720',
            0x4DB5EF: 'cmp dword ptr [edx + 0x5dc], 9',
            0x4DB602: 'cmp dword ptr [eax + 0x5dc], 0x10',
            0x4DB615: 'cmp dword ptr [ecx + 0x5dc], 7',
            0x4DB628: 'cmp dword ptr [edx + 0x5dc], 0x14',
            0x4DB63B: 'cmp dword ptr [eax + 0x5dc], 0xb',
            0x4DB64E: 'cmp dword ptr [ecx + 0x5dc], 0x1c',
            0x4DB664: 'cmp eax, 7',
            0x4DB66F: 'cmp dword ptr [ecx + 0x5dc], 0x13',
            0x4DB67E: 'cmp dword ptr [edx + 0x5dc], 0x1a',
            0x4DB698: 'cmp ecx, 0xd',
            0x4DB6AA: 'cmp eax, 0xe',
            0x4DB6BC: 'cmp edx, 0x12',
            0x4DB6CE: 'cmp ecx, 0x13',
        },
    )
    instructions(
        c,
        {
            0x4DB6D9: 'call 0x4dba30',
            0x4DB6E5: 'mov edx, dword ptr [ebp + 0x1c]',
            0x4DB6E8: 'mov dword ptr [ebp - 0x6c], edx',
            0x4DB6EB: 'mov al, byte ptr [ebp + 0x20]',
            0x4DB6EE: 'mov byte ptr [ebp - 0x68], al',
            0x4DB6F4: 'mov dword ptr [ebp - 0xb0], ecx',
            0x4DB6FD: 'mov dword ptr [ebp - 0xac], edx',
            0x4DB706: 'mov dword ptr [ebp - 0xa8], eax',
            0x4DB70C: 'fld dword ptr [ebp + 0x18]',
            0x4DB70F: 'fstp dword ptr [ebp - 0x74]',
            0x4DB712: 'fld dword ptr [0x107a8e8]',
            0x4DB718: 'fstp dword ptr [ebp - 0x3c]',
            0x4DB71B: 'lea ecx, [ebp - 0xbc]',
            0x4DB728: 'add ecx, 0x5b0',
            0x4DB72E: 'call 0x549600',
            0x4DB745: 'add edx, 0x43c',
            0x4DB762: 'add ecx, 0x4bc',
            0x4DB78B: 'fstp dword ptr [eax + 0x42c]',
            0x4DB797: 'fld dword ptr [ebp + 0x18]',
            0x4DB79A: 'fstp dword ptr [edx + 0x428]',
            0x4DB7BD: 'call 0xb3bac0',
            0x4DB7C8: 'add edx, 0x448',
            0x4DB822: 'cmp dword ptr [ebp + 0x1c], 2',
            0x4DB834: 'call 0x541df0',
            0x4DB850: 'call 0x541df0',
            0x4DB880: 'cmp dword ptr [ecx + 0x5dc], 2',
            0x4DB899: 'fcomp qword ptr [0x111e340]',
            0x4DB8C7: 'call 0xb3bac0',
            0x4DB8E9: 'call 0xb3bac0',
            0x4DB932: 'call 0x53b6d0',
            0x4DB937: 'fstp dword ptr [ebp - 0xc4]',
            0x4DB94B: 'fcomp qword ptr [0x107e7f8]',
            0x4DB953: 'test ah, 0x41',
            0x4DB956: 'jne 0x4db968',
            0x4DB960: 'fstp dword ptr [edx + 0x8a0]',
            0x4DB970: 'fucompp',
            0x4DB977: 'jnp 0x4db9c0',
            0x4DB985: 'fcomp qword ptr [0x107ab40]',
            0x4DB990: 'jne 0x4db9b2',
            0x4DB99E: 'fsub qword ptr [0x107ab40]',
            0x4DB9AA: 'fstp dword ptr [edx + 0x8a0]',
            0x4DB9BA: 'fstp dword ptr [eax + 0x8a0]',
            0x4DB9C6: 'mov byte ptr [ecx + 0x8a9], 0',
            0x4DB9DC: 'call 0x52cf00',
            0x4DB9F7: 'call eax',
            0x4DB9FF: 'call 0x4d6190',
            0x4DBA0A: 'mov dword ptr [ecx + 0x634], eax',
            0x4DBA16: 'mov byte ptr [edx + 0x6fd], 1',
            0x4DBA2C: 'ret 0x1c',
        },
    )
    instructions(
        c,
        {
            0x484F45: 'cmp dword ptr [edx + 0x5c0], 0',
            0x484F77: 'call 0x54a720',
            0x484F95: 'call 0x52cf00',
            0x484FBA: 'cmp dword ptr [eax + 0x5c0], 0',
            0x484FD9: 'add ecx, 0x5b0',
            0x484FDF: 'call 0x5494f0',
            0x484FEE: 'call 0x54b890',
            0x485006: 'fsub dword ptr [ebp + 8]',
            0x485017: 'cmp dword ptr [eax + 0x5dc], 2',
            0x485026: 'cmp dword ptr [ecx + 0x5dc], 1',
            0x48504A: 'add eax, 0x4bc',
            0x485071: 'fstp dword ptr [eax + 0x42c]',
            0x485088: 'fstp dword ptr [edx + 0x428]',
            0x4850A8: 'call 0xb3bac0',
            0x4850B3: 'add edx, 0x448',
            0x4850EB: 'movzx edx, byte ptr [ecx + 0x54]',
            0x4850F6: 'mov ecx, dword ptr [eax + 0x50]',
            0x485100: 'call 0x52cf00',
            0x485105: 'push 1',
            0x48511B: 'call edx',
            0x485129: 'call 0x549550',
            0x485151: 'fcomp qword ptr [0x111e340]',
            0x485159: 'test ah, 5',
            0x48515C: 'jp 0x48517f',
            0x48517A: 'call 0x549550',
            0x4DF6CE: 'call 0x541d90',
            0x4DF6EF: 'call 0x541d90',
            0x4DF703: 'call 0x541d90',
            0x4DF714: 'call 0x52cf00',
            0x4DF72F: 'call eax',
            0x4E0ABF: 'call 0x541dc0',
            0x4E0AE4: 'call 0x541dc0',
            0x4E0B05: 'call 0x541df0',
            0x4E0B26: 'call 0x541df0',
            0x4E0B3A: 'call 0x541dc0',
            0x4E0B4B: 'call 0x52cf00',
            0x4E0B60: 'mov eax, dword ptr [edx + 0x18c]',
        },
    )
    witnesses(
        c,
        {
            230791: '52CF00',
            230793: '432',
            204104: '4DBA30',
            204113: '1456',
            204118: '1084',
            204124: '1068',
            204138: '53B6D0',
            204157: '52CF00',
            204159: '4D6190',
            165689: '*v4 = *v4 - *(float *)&a3;',
            165690: '1500',
            165704: '52CF00',
            165711: '< 0.0',
            205865: '52CF00',
            206418: '52CF00',
        },
    )
    reals(c, {0x4DB712: 0.5, 0x4DB899: 0, 0x4DB94B: 50, 0x4DB985: 0.5, 0x4DB99E: 0.5, 0x485151: 0})
    require(not any('[ebp + 0x14]' in z for _, _, z in c.asm(0x4DB330)), 'v108 reads stack direction')
    for f, lo, hi, expected in (
        (0x4DB330, 0x4DB4AD, 0x4DB599, HELD),
        (0x4DF450, 0x4DF630, 0x4DF6B4, STAND),
        (0x4DFC60, 0x4E0A07, 0x4E0AA1, RUN),
    ):
        found = tuple(int(z.split(', ')[1], 0) for p, o, z in c.asm(f) if lo <= p <= hi and o == 'cmp')
        require(set(found) == set(expected) and len(found) == len(expected), hx(lo))


def report(c, record, check):
    verify(c)
    rows = []
    fields = extras(4, 1)
    for (state, no), role, moving in product(((7, 10), (7, 4), (9, 51), (24, 8)), (1, 2), range(2)):
        n = finish(state, no, role, moving, fields[3])
        old = (n.state, n.no) if n.before else (state, no)
        path, _, g, t = apply(*old, role, 2, 1, n.state, n.no) if moving else ('直接', None, n.state, n.no)
        previous = old if moving else (state, no)
        require(path in ('套用', '直接'), 'conditional handoff')
        side = hand(g, t, fields) if moving else None
        record(
            'step-handoff',
            state,
            no,
            role,
            moving,
            n.state,
            n.no,
            *old,
            path,
            *previous,
            g,
            t,
            int(not moving and state != 24),
            side,
        )
        if role == 1 and state == 7 or role == 2 and state != 7:
            rows.append(
                row(
                    f'{state}:{no}',
                    role,
                    moving,
                    f'{old[0]}:{old[1]}',
                    path,
                    f'{previous[0]}:{previous[1]}',
                    f'{g}:{t}',
                    side if side is not None else '—',
                )
            )
    for k, stage, role, (state, no), busy in product(
        (1, 2),
        (1, 2, 5),
        (1, 2),
        ((1, 1), (2, 16), (4, 5), (4, 18), (7, 10), (9, 51), (24, 8), (26, 14), (26, 15), (28, 7), (28, 8)),
        range(2),
    ):
        n = 16 if role == 1 else 25
        result, v, g, t = apply(state, no, role, k, stage, 2, n, busy)
        record('step-apply', k, stage, role, state, no, busy, 2, n, result, hx(v), g, t)
    waits = []
    for end in (1, 7):
        left = 0.5
        for i, state in enumerate((7, 7, end), 1):
            dt = 0.25
            new, status = deferred(state, left, dt)
            record('step-defer', end, i, state, compact(left), dt, compact(new), status)
            waits.append(row(end, i, state, compact(left), compact(new), status))
            left = new
    for p, f, g in product(range(7), range(2), (1, 2)):
        values = extras(p, f)
        for n in range(1, 30 if g == 1 else 41):
            new = repair(g, n, values)
            record('step-owner', p, f, g, n, int(new != n), new, hand(g, new, values))
    for k, old, target, angle, meter in product(
        (1, 2), (1, 2), (16, 21, 38), [0, 45, 50, neighbor(50, 1), 90], (0.25, 0.5, 1)
    ):
        result = penalty(old, 2, target, k, angle, meter, fields)
        record('step-penalty', old, 2, target, k, compact(angle), meter, compact(result))
    document(
        'apply',
        '從 7:10 接到 2:16，為何不進延後佇列？',
        [
            [
                '## 關鍵在 v108 入場時，不在片尾最初的狀態',
                '',
                '沿[片尾](passing-finish.md)往下看。K=2、階段 1、位置 4、旗開、不受其他事件改寫。「交時」是進 v108 或直接 v99 前的 +1500:+1509。「前值」是下次 v99 見到的 +1496:+1508。末欄只列 v108 在呼完 v99 後寫的 +1588。',
                *table('片尾', '角色', '有方向', '交時', '支', '前值', '現值', '側別'),
                *rows,
                '',
                '若 `51B2A5` 先 `52CF00(2,16)`，`51B2F1` 交 v108 時已不是組 7；`4DB9DC` 又設定一次。因此前、現兩對都可以是 2:16。若跳過預寫、直接帶組 7 進 v108，才會排入。兩種路不能互換。',
                '',
                '在 `4DB330`，K=1 的角色 1 階段 5 優先改 1:6，角色非 1 階段 2 改 1:19。之後組 4 的 5、6、7、10、18、19、20、33、34、37、38、39、40，且目標組 2、+2160 為零時不到普通寫入。組 7、9、11、16、19、20、28（非 7）、26（13、14、18、19）才走下一節。',
                '',
                '普通路同時寫 +1084 與 +1212 兩組 XYZ、備份舊角 +1068、寫新角 +1064，經 `B3BAC0` 回寫 +1096。七格堆疊引數裡未見讀 `[ebp+14h]` 那格方向碼，實際用的是下一格弧度。`52CF00 → v99(0) → 4D6190 → +1789=1`。',
            ],
            [
                '## 0.5 是逾時，不是必等半秒',
                '',
                '`4DB72E` 交 `549600` 到 C+1456，元素 +12/16/20 是位置，+72 角度，+80/84 組型，+128 初值 0.5。C.v62 入口若 K=1、階段 5 又有列，另有 `54A720`。以下跳過這支，每次 dt=0.25，只有一列。',
                *table('末輪組', '輪', '讀到組', '原剩時', '扣後', '處理'),
                *waits,
                '',
                '組 1、2 可直接抄位置、角度、向量，`485100` 設組型，v99(1)，移出。這支沒照普通路另寫起點與側別。其他組只在扣完 **小於零** 才捨棄，等於零還留著。別與[另兩份角色紀錄](passing-records.md)混用。',
            ],
            [
                '## 下一次更新還能校正',
                '',
                '角色欄 1 在 v104 認 1、4、5、6、9、17、18 和 +2076/77，其他改 +2077。v107 位移後的同類檢查認 4…11 及 +2078…81，其他改 +2079；兩處重選都到 v99(1)。`step-owner` 最後一欄只是拿結果重算側別，並未見這兩個校正點連帶改 +1588。',
                '',
                'K=1 普通路另查入場組 2、+2208 正值，排除目標為組 2 的 +2080/81、38、39。兩個轉換向量交 `53B6D0`，夾角 0 不扣、(0,50] 扣 0.5 並下限零、超過 50 歸零。`step-penalty` 代入已求出的角，非斷言同方向一定得到浮點零。',
            ],
        ],
        check,
    )
