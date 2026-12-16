"""Local playback progress and a deliberately conditional shift between C.v62 and D.v23."""

from itertools import product

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact
from passing_notices import trace, window
from passing_probe import CHAR, slots
from pick_probe import document
from step_render import D
from step_spatial import FILE

TABLES = {
    'pick-notices': 'no list previous dt source blend start slope20 slope24 threshold BallIn CatchIn SnDiving SnCatch AnimEnd',
    'pick-ticks': 'no list previous dt step old afterTransition positiveDt probe end notices',
    'pick-shift': 'list oldFlag Dprevious replaceAt step Cno Cstep Cnotices Dno Dstep Dnotices J Dafter',
}


def sweep(clip, previous=True, dt=0.125, blend=0.1):
    w = window(clip.frames, clip.rate, 1, blend, previous, True)
    return w, tuple(trace(w, dt, clip.events))


def at(ticks, event):
    return next((i for i, t in enumerate(ticks, 1) if event in t.notices), None)


def shift(old, new, change, flag, drawing=None):
    """J for 4 in round 1, for 9 or 10 in `change`. D updates BEFORE taking a J. No end callbacks."""
    if drawing is None:
        drawing = old
    require(1 < change <= min(len(old), len(drawing)) and new, 'replacement point')
    no = 9 if flag else 10

    def tick(j, first):
        if not j:
            return 4, 0, ''  # the earlier slot is outside this trace
        if j < change:
            return 4, j, csv(first[j - 1].notices)
        a = j - change + 1
        return no, a, csv(new[a - 1].notices)

    for i in range(1, change + len(new)):
        take = 4 if i == 1 else no if i == change else None
        yield (i, *tick(i, old), *tick(i - 1, drawing), take, no if i >= change else 4)


def verify(c):
    slots(c, CHAR, {25: 0x52EF50, 26: 0xB40A80, 62: 0x484EC0})
    slots(c, D, {23: 0x919710, 25: 0x91B7D0, 26: 0xB40A80})
    instructions(
        c,
        {
            0xA16869: 'call eax',
            0xA16A70: 'call eax',
            0x485273: 'call 0xb40ec0',
            0x9198AE: 'call 0xb8ff30',
            0x9198BF: 'add eax, 0x4d0',
            0xB8FF6C: 'call 0xb46ae0',
            0xB46D05: 'call 0xb4b730',
            0xB4B743: 'call 0xb40ec0',
            0xB40ACD: 'je 0xb40ad4',
            0xB40ACF: 'fldz',
            0xB40AD1: 'fstp dword ptr [ebp + 0x18]',
            0xB40ADD: 'movzx ecx, byte ptr [ebp + 0x1c]',
            0xB40AE3: 'je 0xb40b14',
            0xB40CF2: 'fstp dword ptr [eax + 0x38]',
            0xB40D0A: 'jp 0xb40e04',
            0xB411F0: 'fstp dword ptr [edx + 0x38]',
            0xB4127B: 'je 0xb4134b',
            0xB412CA: 'jne 0xb412ce',
            0xB41312: 'jne 0xb41316',
            0xB4132F: 'mov ecx, dword ptr [0x11ed7b0]',
            0xB41344: 'mov edx, dword ptr [eax + 0x64]',
            0xB41347: 'call edx',
            0xB4134E: 'fld dword ptr [eax + 0x38]',
            0xB41354: 'fld dword ptr [ecx + 0xc]',
            0xB4135E: 'jne 0xb4136a',
            0xB41373: 'je 0xb4140d',
            0xB41443: 'fstp dword ptr [ecx + 0x18]',
            0xB4144F: 'jne 0xb4147e',
            0xB41460: 'push 0x11ed788',
            0xB41479: 'mov eax, dword ptr [edx + 0x64]',
            0xB4147C: 'call eax',
        },
    )
    witnesses(c, {165739: 'B40EC0', 698123: 'B8FF30', 698124: '1232', 698147: '6876', 956806: '984'})


def report(c, sc, pick_clips, record, check):
    verify(c)
    blend = single(sc.game_config[FILE].findtext('blendIn'))
    require(blend == single(0.1), 'D transition')
    rows = table('號', '表', '原槽有段', 'SnDiving', 'BallIn', 'CatchIn', 'SnCatch', 'AnimEnd')
    for (n, tag), clip in pick_clips.items():
        for prev, dt in product(range(2), (0.0625, 0.125)):
            w, ticks = sweep(clip, prev, dt, blend)
            key = n, tag, prev, dt
            ordered = tuple(name for t in ticks for name in t.notices)
            require(ordered == tuple(e.name for e in clip.events) + ('AnimEnd',), clip.key)
            bi, ci, sn, catch = (at(ticks, e) for e in ('BallIn', 'CatchIn', 'SnDiving', 'SnCatch'))
            record('pick-notices', *key, clip.key, *map(compact, w), bi, ci, sn, catch, len(ticks))
            for i, t in enumerate(ticks, 1):
                record('pick-ticks', *key, i, *map(compact, t[:4]), int(t.end), csv(t.notices))
            if dt == 0.125 and (n == 4 or prev and (tag == 'M' or n in (5, 6, 8))):
                rows.append(row(n, tag, prev, *(i or '—' for i in (sn, bi, ci, catch, len(ticks)))))
    paired = table('輪', 'C 號／步', 'C 通知', 'D 號／步', 'D 通知', '取 J', 'D 末號')
    for tag, flag, prev, change in product(('M', 'F'), range(2), range(2), (2, 3, 4)):
        old, new = (sweep(pick_clips[n, tag])[1] for n in (4, 9 if flag else 10))
        drawing = sweep(pick_clips[4, tag], prev)[1]
        for values in shift(old, new, change, flag, drawing):
            record('pick-shift', tag, flag, prev, change, *values)
            if (tag, flag, prev, change) == ('M', 1, 1, 4):
                i, cn, cs, ce, dn, ds, de, j, last = values
                paired.append(row(i, f'{cn}／{cs}', ce or '—', f'{dn}／{ds}', de or '—', j or '—', last))
    document(
        'notices',
        '同一段撲球，C 已經換號，D 還能通知嗎？',
        [
            [
                '## 先按各自的第一次更新編號',
                '',
                '從[這二十段](pick-clips.md)分別算。沿用[單槽、過渡與通知範圍](passing-notices.md)，槽 0、倍率 1、非循環，有段且 +984=+128 才保留 .1f 過渡。`B41347` 交檔內鍵後，`B4147C` 才可能送片尾。到第一次片尾為止，不把回呼寫入帶回。',
                '',
                '下表 dt=.125；— 表這段無此通知。`pick-ticks` 另列 .0625、過零剩餘秒數、比較前的進度與檔序。不是全場幀號。',
                *rows,
                '',
                '例如 M 號 2 的第三次，順序是 `SnCatch,BallIn,AnimEnd`；F 號 8 即使沒有一個檔內鍵，仍有片尾。號 4 有過渡時，第三次同時跨過 In 和 `SnCatch`，沒有過渡時分居第 2、3 次。',
            ],
            [
                '## 如果在第 4 輪先換成 9',
                '',
                '現在另給[固定的更新次序](step-frame.md)。C、D 都選 M、每次皆有前段且過渡 .1f。設首筆 `23:4` 在 Game.v14 取，這一輪編成 1；C 這輪 v62 已能推它。D 每輪推完舊段才讀 [J](pick-history.md)，因此首輪還沒推 4。以下 D 第 0 步只表示無 4 的通知，不包含更早那段的通知。',
                '',
                '又設第 4 輪 Game.v14 取到 [1041 的 9](pick-quick.md)，當時 C+1764=1。沒有其他換段，列到新 C 片尾。',
                *paired,
                '',
                'C 的 `BallIn` 在第 3 輪。到了第 4 輪，C 已經推 9，D 卻仍能推 4 的第三步、走[視覺球支](pick-history.md)或 [SnCatch](pick-render.md)。若改成第 3 輪就換，兩邊都只推過兩次 4。`pick-shift` 另給首次 D 無過渡（此時第 2 步就跨 In）、原旗為零改 10 等情況。**沒有推算來回需要幾輪**。',
            ],
        ],
        check,
    )
