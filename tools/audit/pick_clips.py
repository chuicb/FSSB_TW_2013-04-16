"""Decode the logic actor's two switches, then join the selected names to the ordered SAP lists."""

from client import instructions, require, row, single, table
from creation_ui import csv, witnesses
from opening_probe import compact
from passing_probe import CHAR, hx, indexed, slots
from passing_timing import LISTS
from pick_probe import document
from showroom import active
from step_probe import reals

TABLES = {
    'pick-motion': 'no groupVA entryVA selectorVA nameVA line name v11VA rate blend loop DselectorVA DplayVA',
    'pick-clips': 'no list name copies source index frames rate eventCount eventNames',
    'pick-atoms': 'no list clip index offset name fraction raw position seconds',
}


def path(n):
    if n in (1, 2, 3, 7, 8, 10):
        return 0x535897, 0x5358A9, 0x535933
    if n in (4, 5, 6):
        return 0x535964, 0x535976, 0x535C81
    if n == 9:
        return 0x535CB2, 0x535CC4, 0x535FCF
    return None


def collect(idx, motions):
    clips = {}
    for n in range(1, 11):
        (s,) = motions[23, n]
        require(s.condition == 'direct', 'motion 23')
        for tag in LISTS:
            options = idx.get(tag, s.name)
            clip = active([(tag, options)], tag, s.name)
            require(len(options) == 1 and clip is options[0] and clip.rate == 30, f'23:{n} {tag}')
            clips[n, tag] = clip
    return clips


def verify(c):
    slots(c, CHAR, {20: 0x47D770, 32: 0x47C750, 78: 0x534ED0, 11: 0xB40680})
    require(indexed(c, 0x539E94, 22, 0x539EDC) == 0x53585D, 'v78 group 23')
    for n in range(1, 11):
        require(indexed(c, 0x539F38, n - 1, 0x539F44) == path(n)[0], f'v78 23:{n}')
    instructions(
        c,
        {
            0x534F01: 'fld1',
            0x534F09: 'fld1',
            0x534F11: 'fld1',
            0x534F19: 'lea eax, [ebp - 0x4c0]',
            0x534F2E: 'mov eax, dword ptr [edx + 0x50]',
            0x534F31: 'call eax',
            0x534F41: 'mov eax, dword ptr [edx + 0x80]',
            0x534F47: 'call eax',
            0x534F49: 'mov ecx, dword ptr [ebp + 8]',
            0x534F58: 'sub edx, 1',
            0x534F61: 'cmp dword ptr [ebp - 0xad8], 0x36',
            0x534F68: 'ja 0x539e73',
            0x534F74: 'movzx ecx, byte ptr [eax + 0x539edc]',
            0x534F7B: 'jmp dword ptr [ecx*4 + 0x539e94]',
            0x53585D: 'movzx eax, byte ptr [ebp + 0xc]',
            0x53586D: 'sub ecx, 1',
            0x535876: 'cmp dword ptr [ebp - 0xb34], 9',
            0x53587D: 'ja 0x535ffb',
            0x535889: 'movzx eax, byte ptr [edx + 0x539f44]',
            0x535890: 'jmp dword ptr [eax*4 + 0x539f38]',
            0x535897: 'push 0',
            0x535899: 'movzx ecx, byte ptr [ebp + 0xc]',
            0x53589E: 'mov edx, dword ptr [ebp + 8]',
            0x5358A2: 'lea eax, [ebp - 0xd0]',
            0x5358A9: 'call 0x43e550',
            0x5358D1: 'call 0xb323e0',
            0x5358ED: 'fldz',
            0x5358F3: 'fldz',
            0x5358F8: 'push 0',
            0x5358FB: 'fld dword ptr [0x1079ee4]',
            0x535905: 'fld1',
            0x535919: 'mov ecx, dword ptr [eax + 0x600]',
            0x535920: 'push 0',
            0x535930: 'mov edx, dword ptr [eax + 0x2c]',
            0x535933: 'call edx',
            0x53595F: 'jmp 0x535ffb',
            0x535964: 'push 0',
            0x535966: 'movzx eax, byte ptr [ebp + 0xc]',
            0x53596B: 'mov ecx, dword ptr [ebp + 8]',
            0x53596F: 'lea edx, [ebp - 0xdc]',
            0x535976: 'call 0x43e550',
            0x53598B: 'cmp dword ptr [eax + 0x6d4], 0',
            0x535992: 'je 0x535c06',
            0x535C06: 'mov ecx, dword ptr [ebp - 0xdc]',
            0x535C1F: 'call 0xb323e0',
            0x535C3B: 'fldz',
            0x535C41: 'fldz',
            0x535C46: 'push 0',
            0x535C49: 'fld dword ptr [0x1079ee4]',
            0x535C53: 'fld1',
            0x535C67: 'mov ecx, dword ptr [eax + 0x600]',
            0x535C6E: 'push 0',
            0x535C7E: 'mov edx, dword ptr [eax + 0x2c]',
            0x535C81: 'call edx',
            0x535CAD: 'jmp 0x535ffb',
            0x535CB2: 'push 0',
            0x535CB4: 'movzx eax, byte ptr [ebp + 0xc]',
            0x535CB9: 'mov ecx, dword ptr [ebp + 8]',
            0x535CBD: 'lea edx, [ebp - 0x110]',
            0x535CC4: 'call 0x43e550',
            0x535CD9: 'cmp dword ptr [eax + 0x6d4], 0',
            0x535CE0: 'je 0x535f54',
            0x535F54: 'mov ecx, dword ptr [ebp - 0x110]',
            0x535F6D: 'call 0xb323e0',
            0x535F89: 'fldz',
            0x535F8F: 'fldz',
            0x535F94: 'push 0',
            0x535F97: 'fld dword ptr [0x1079ee4]',
            0x535FA1: 'fld1',
            0x535FB5: 'mov ecx, dword ptr [eax + 0x600]',
            0x535FBC: 'push 0',
            0x535FCC: 'mov edx, dword ptr [eax + 0x2c]',
            0x535FCF: 'call edx',
            0x535FFB: 'jmp 0x539e73',
            0x539E73: 'mov eax, 1',
            0x92267D: 'movzx ecx, byte ptr [eax + 0x1ae9]',
            0x922685: 'push 0x17',
            0x92268B: 'call 0x43e550',
            0x9226BA: 'fld1',
            0x9226C8: 'call 0x926870',
            0x926936: 'call 0xb40680',
        },
    )
    reals(c, {0x5358FB: 0.1, 0x535C49: 0.1, 0x535F97: 0.1})
    witnesses(
        c,
        {
            244151: 'case 23:',
            244159: 'case 0xA',
            244160: '43E550',
            244164: '44',
            244169: '1.0',
            244170: '0.1f',
            244182: '43E550',
            244221: '1.0',
            244222: '0.1f',
            244232: '43E550',
            244271: '1.0',
            244272: '0.1f',
            702678: '6889',
            704510: '6956',
        },
    )


def report(c, idx, motions, record, check):
    verify(c)
    selected = collect(idx, motions)
    names = table('號', '選名', '43E550 呼叫', 'C.v11', '段名')
    rows = table('號', '表', 'SAP#段', '幀數', '按原順序：事件／約幀位')
    for n in range(1, 11):
        (s,) = motions[23, n]
        entry, choose, play = path(n)
        names.append(row(n, hx(s.va), hx(choose), hx(play), s.name))
        record(
            'pick-motion',
            n,
            '53585D',
            hx(entry),
            hx(choose),
            hx(s.va),
            s.line,
            s.name,
            hx(play),
            1,
            0.1,
            0,
            '92268B',
            '926936',
        )
        for tag in LISTS:
            clip = selected[n, tag]
            record(
                'pick-clips',
                n,
                tag,
                s.name,
                len(idx.get(tag, s.name)),
                clip.source,
                clip.index,
                clip.frames,
                compact(clip.rate),
                len(clip.events),
                csv(e.name for e in clip.events),
            )
            parts = []
            for j, e in enumerate(clip.events):
                pos = single(clip.frames * e.fraction)
                seconds = clip.frames * e.fraction / clip.rate
                record(
                    'pick-atoms',
                    n,
                    tag,
                    clip.key,
                    j,
                    clip.offset + 65 + 342 + 4 + j * 69,
                    e.name,
                    compact(e.fraction),
                    e.raw.hex(),
                    compact(pos),
                    repr(seconds),
                )
                parts.append(f'{e.name}／{pos:.6g}')
            rows.append(row(n, tag, clip.key, clip.frames, '、'.join(parts) or '無'))
    document(
        'clips',
        '23 的十個號：相同比例不表示通知鍵相同',
        [
            [
                '## 一個組表，三個 v11 呼叫點',
                '',
                '[49BCC0](pick-history.md) 先到 `534ED0`。`534F58` 組減一，查 `539EDC → 539E94`；組 23 在 `53585D` 從號 byte 減一，0…9 查 `539F44 → 539F38`。超出這個範圍走 `535FFB`，不能讀成也呼叫了播放。',
                *names,
                '',
                '三支都以當前組、號、0 選名，以 `(0, C+1536, 名鍵, 1, .1f, 0, 0, 0)` 交 `C.v11 = B40680`。`922650` 用 D 的欄位也查同一選名表。**5、6 不是 4 的播放別名**；[另查 4 的 CatchIn](pick-sample.md) 是另一件事。這裡只從選名表列全域；[普通](pick-normal.md)和[撲球](pick-dive.md)所列的呼叫裡沒有號 8。',
            ],
            [
                '## 將 M 和 F 分開代入',
                '',
                '依 [SAP 名單](timelines.md) 比完整段名，這 20 組各得一段，rate 都是 30。M、F 是兩份名單，**不是**欄位 I+4740 的 F；不假定實際載入。索引從 0 起，位置是幀數乘事件比例，近似顯示，不為了本表更改比例或排序。',
                *rows,
                '',
                '* 4 的 M 是 `BallIn`，F 是 `CatchIn`；`SnDiving` 的位置也不同。5、6、9 的 M、F 都只有前一種 In。8 的 F 沒有列出的事件；10 只有 `SnDiving`。**都不能用有無 In 反推旗**。',
                '* 3 的兩件事位置約相同，兩表順序相反。`pick-atoms` 保留比例原四位元組與段內順序，offset 是 SAP 內比例開頭。`AnimEnd` 不靠這些列，另看[進度門檻](pick-notices.md)。',
            ],
        ],
        check,
    )
    return selected
