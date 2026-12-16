"""The motion selector is not a playback oracle. Compare first/last-name searches under one projection."""

from typing import NamedTuple

from client import instructions, require, row, single, table
from creation_ui import witnesses
from opening_probe import compact
from passing_probe import CHAR, document, hx, indexed, literal, slots
from passing_timing import LISTS, read_time
from showroom import active
from timelines import Clip

TABLES = {
    'passing-actor': 'group no selectVA name entry branch call43E550 callB323E0 v11 multiplier transition',
    'passing-banks': 'group no list copies event queryClip queryRaw readTime activeClip activeRaw frames rate',
}
# The cases with a name but no v11 call are deliberate negative controls. Not a general v78 interpreter.
CASES = {1: (1, 19), 2: (16, 25), 7: (1, 10, 26), 9: (51, 122), 24: (7, 8), 25: (174, 175)}
ENTRIES = {1: 0x535660, 2: 0x535767, 7: 0x5389C6, 9: 0x5354AD, 24: 0x5360D7, 25: 0x536000}
# branch → selector, atom, v11, input transition (None denotes fldz)
CALLS = {
    0x538D03: (0x538D15, 0x538D3D, 0x538D9F, 0x538D67),
    0x535593: (0x5355A5, 0x5355CD, 0x53562F, 0x5355F7),
    0x5354CA: (0x5354DC, 0x535504, 0x535562, None),
    0x536111: (0x536123, 0x53614B, 0x5361AD, 0x536175),
    0x536000: (0x536012, 0x53603A, 0x5360A6, 0x536064),
}


class Projection(NamedTuple):
    playing: Clip
    event: str
    speed: float
    transition: float


def query(groups, key, name, event):
    """B3B450: a miss in the first exact clip skips the rest of that group. Preserve a true zero."""
    for current, clips in groups:
        if current == key:
            for clip in clips:
                if clip.name == name:
                    result = clip.event_time(event)
                    if result is not None:
                        return clip, result
                    break
    return None, None


def verify(c):
    slots(c, CHAR, {10: 0xB3FEB0, 11: 0xB40680, 20: 0x47D770, 26: 0xB40A80, 32: 0x47C750, 78: 0x534ED0})
    instructions(
        c,
        {
            0xA12991: 'mov ecx, dword ptr [eax + 0x18]',
            0xA12998: 'call 0x57b400',
            0xA1299D: 'mov dword ptr [ebp - 0x62f4], eax',
            0xA12E45: 'mov eax, dword ptr [ebp - 0x62f4]',
            0xA12E4B: 'mov ecx, dword ptr [eax + 4]',
            0xA12E55: 'mov ecx, dword ptr [edx + 0x28]',
            0xA12E58: 'call 0x53a0c0',
            0xA12EA2: 'mov eax, dword ptr [ebp - 0x62f4]',
            0xA12EA8: 'mov ecx, dword ptr [eax + 4]',
            0xA12EAF: 'mov eax, dword ptr [edx + 0x18]',
            0xA12EB9: 'mov ecx, dword ptr [ecx + 0x2c]',
            0xA12EBC: 'call 0x904100',
            0x53A0E8: 'mov eax, dword ptr [ebp + 8]',
            0x53A0F4: 'mov eax, dword ptr [edx + 0x28]',
            0x53A0F7: 'call eax',
            0x53A0FC: 'mov dword ptr [ecx + 0x600], eax',
            0x53A105: 'mov eax, dword ptr [ebp + 8]',
            0x53A108: 'mov dword ptr [edx + 0x604], eax',
            0xB3FEF1: 'cmp edx, dword ptr [eax + ecx + 4]',
            0xB400CE: 'mov dword ptr [ecx + 0x408], edx',
            0xB400DA: 'mov dword ptr [eax], ecx',
            0xB400E2: 'mov dword ptr [edx + 4], eax',
            0xB3B4B8: 'imul eax, eax, 0x14',
            0xB3B4C7: 'cmp ecx, dword ptr [eax + edx]',
            0xB3B4CA: 'jne 0xb3b619',
            0xB3B51B: 'imul eax, eax, 0x44',
            0xB3B532: 'cmp ecx, dword ptr [eax]',
            0xB3B53C: 'je 0xb3b614',
            0xB3B5BF: 'jge 0xb3b612',
            0xB3B612: 'jmp 0xb3b619',
            0xB3B614: 'jmp 0xb3b4f7',
            0xB3B619: 'jmp 0xb3b494',
            0xB40702: 'mov dword ptr [ebp - 0x10], eax',
            0xB40705: 'jmp 0xb406bf',
            0xB40784: 'mov dword ptr [ebp - 0x14], edx',
            0xB40787: 'jmp 0xb40732',
            0xB40797: 'jne 0xb40857',
            0xB40885: 'mov edx, dword ptr [eax + 0x68]',
            0xB40888: 'call edx',
            0xB40A89: 'cmp dword ptr [ebp + 0x10], 0',
            0xB40A8F: 'jmp 0xb40eac',
        },
    )
    instructions(
        c,
        {
            0x534F01: 'fld1',
            0x534F09: 'fld1',
            0x534F11: 'fld1',
            0x534F2E: 'mov eax, dword ptr [edx + 0x50]',
            0x534F31: 'call eax',
            0x534F41: 'mov eax, dword ptr [edx + 0x80]',
            0x534F47: 'call eax',
            0x534F58: 'sub edx, 1',
            0x534F61: 'cmp dword ptr [ebp - 0xad8], 0x36',
            0x534F68: 'ja 0x539e73',
            0x534F74: 'movzx ecx, byte ptr [eax + 0x539edc]',
            0x534F7B: 'jmp dword ptr [ecx*4 + 0x539e94]',
            0x535670: 'sub ecx, 2',
            0x535679: 'cmp dword ptr [ebp - 0xb1c], 0x1b',
            0x535680: 'ja 0x535762',
            0x53568C: 'movzx eax, byte ptr [edx + 0x539f1c]',
            0x535693: 'jmp dword ptr [eax*4 + 0x539f14]',
            0x535762: 'jmp 0x539e73',
            0x535770: 'cmp byte ptr [ebp - 0xb28], 2',
            0x535777: 'jb 0x535853',
            0x53577D: 'cmp byte ptr [ebp - 0xb28], 3',
            0x535784: 'jbe 0x53578b',
            0x535786: 'jmp 0x535853',
            0x535853: 'jmp 0x539e73',
            0x5389D0: 'mov edx, dword ptr [ebp - 0xe60]',
            0x5389D9: 'mov dword ptr [ebp - 0xe60], edx',
            0x5389E6: 'ja 0x538d03',
            0x5389F2: 'movzx ecx, byte ptr [eax + 0x53a060]',
            0x5389F9: 'jmp dword ptr [ecx*4 + 0x53a050]',
            0x5360E7: 'sub ecx, 1',
            0x5360F0: 'cmp dword ptr [ebp - 0xbc8], 7',
            0x5360F7: 'ja 0x5362d5',
            0x536103: 'movzx eax, byte ptr [edx + 0x539f58]',
            0x53610A: 'jmp dword ptr [eax*4 + 0x539f50]',
            0x5354B2: 'push 9',
            0x5354BA: 'call 0x5450c0',
            0x5354C4: 'je 0x535593',
            0x5450CF: 'cmp dword ptr [ebp - 8], 9',
            0x5450D3: 'je 0x5450e4',
            0x5452A3: 'mov al, 1',
            0x5452A9: 'xor al, al',
        },
    )
    instructions(
        c,
        {
            0x538D59: 'fldz',
            0x538D5F: 'fldz',
            0x538D64: 'push 0',
            0x538D71: 'fld1',
            0x538D85: 'mov eax, dword ptr [edx + 0x600]',
            0x538D8C: 'push 0',
            0x538D9C: 'mov eax, dword ptr [edx + 0x2c]',
            0x5355E9: 'fldz',
            0x5355EF: 'fldz',
            0x5355F4: 'push 0',
            0x535601: 'fld1',
            0x535615: 'mov ecx, dword ptr [eax + 0x600]',
            0x53561C: 'push 0',
            0x53562C: 'mov edx, dword ptr [eax + 0x2c]',
            0x535520: 'fldz',
            0x535526: 'fldz',
            0x53552B: 'push 0',
            0x53552E: 'fldz',
            0x535534: 'fld1',
            0x535548: 'mov edx, dword ptr [ecx + 0x600]',
            0x53554F: 'push 0',
            0x53555F: 'mov eax, dword ptr [edx + 0x2c]',
            0x536167: 'fldz',
            0x53616D: 'fldz',
            0x53617F: 'fld1',
            0x536193: 'mov ecx, dword ptr [eax + 0x600]',
            0x5361AA: 'mov edx, dword ptr [eax + 0x2c]',
            0x536056: 'fldz',
            0x53605C: 'fldz',
            0x536061: 'push 0',
            0x536074: 'fld dword ptr [eax + 0x608]',
            0x53608C: 'mov ecx, dword ptr [eax + 0x600]',
            0x536093: 'push 0',
            0x5360A3: 'mov edx, dword ptr [eax + 0x2c]',
        },
    )
    witnesses(
        c,
        {
            816805: '57B400',
            816904: '53A0C0',
            816908: '904100',
            244472: '384',
            244473: '385',
            954254: 'break;',
            243094: '43E550',
            243101: '384',
            243116: '5450C0',
            244141: '386',
            244293: '43E550',
        },
    )
    require({g: indexed(c, 0x539E94, g - 1, 0x539EDC) for g in CASES} == ENTRIES, 'six v78 groups')
    for selector, atom, play, constant in CALLS.values():
        instructions(
            c,
            {
                selector: 'call 0x43e550',
                atom: 'call 0xb323e0',
                play: 'call eax' if play in (0x538D9F, 0x535562) else 'call edx',
            },
        )
        if constant:
            require(literal(c, constant)[3] == single(0.1), 'transition constant')


def zero_set(c):
    code = [(op, arg) for pc, op, arg in c.asm(0x5450C0) if 0x5450E4 <= pc < 0x5452A3]
    require(len(code) == 32 * 3, '5450C0 group 9')
    nos = set()
    for i in range(0, len(code), 3):
        (load, src), (cmp, operands), jump = code[i : i + 3]
        reg, num = operands.split(', ')
        require(load == 'movzx' and src == reg + ', byte ptr [ebp + 0xc]' and cmp == 'cmp', '5450C0 byte')
        require(jump == (('jne', '0x5452a9') if i + 3 == len(code) else ('je', '0x5452a3')), '5450C0 compare')
        nos.add(int(num, 0))
    require(
        nos
        == {
            i
            for lo, hi in [(122, 125), (138, 145), (158, 161), (174, 181), (186, 193)]
            for i in range(lo, hi + 1)
        },
        '5450C0 values',
    )
    return nos


def branch(c, g, n, zeros):
    require(n in CASES[g], 'outside selected playback examples')
    if g == 1:
        return indexed(c, 0x539F14, n - 2, 0x539F1C) if 2 <= n <= 29 else 0x535762
    if g == 2:
        return 0x53578B if 2 <= n <= 3 else 0x535853
    if g == 7:
        return indexed(c, 0x53A050, n - 3, 0x53A060) if 3 <= n <= 20 else 0x538D03
    if g == 9:
        return 0x5354CA if n in zeros else 0x535593
    if g == 24:
        return indexed(c, 0x539F50, n - 1, 0x539F58)
    return ENTRIES[g]


def project(idx, assignment, g, n, tag, transition, record):
    # One matching object only, keyed with a sentinel. idx.get keeps BML order and exact names.
    clips = idx.get(tag, assignment.name)
    groups = [(tag, clips)]
    name = assignment.name
    event = {7: 'PassIn', 9: 'PassOut', 24: 'PassOut', 25: 'BTFakeEnd'}[g]
    found, raw = query(groups, tag, name, event)
    playing = active(groups, tag, name)
    require(
        playing and playing is clips[-1] and len(clips) == (2 if (g, n) == (7, 26) or g == 25 else 1),
        'ordered names',
    )
    require(
        (found is None if g == 25 else found is clips[0]) and playing.event_time(event) is not None,
        'first and last events',
    )
    record(
        'passing-banks',
        g,
        n,
        tag,
        len(clips),
        event,
        found.key if found else None,
        None if raw is None else f'{raw:.9f}',
        compact(read_time(raw)),
        playing.key,
        f'{playing.event_time(event):.9f}',
        playing.frames,
        compact(playing.rate),
    )
    return Projection(playing, event, single(1.2) if g == 25 else 1, transition)


def collect(c, idx, motions, record):
    zeros = zero_set(c)
    result = {}
    rows = []
    for g, nos in CASES.items():
        for n in nos:
            (s,) = motions[g, n]
            require(s.condition == 'direct', 'direct assignment')
            b = branch(c, g, n, zeros)
            base = [g, n, hx(s.va), s.name, hx(ENTRIES[g]), hx(b)]
            if g in (1, 2):
                require(b in (0x535762, 0x535853), 'no v11')
                extra = [''] * 5
            else:
                selector, atom, play, constant = CALLS[b]
                transition = literal(c, constant)[3] if constant else 0
                extra = [hx(selector), hx(atom), hx(play), 'C+1544' if g == 25 else '1', compact(transition)]
                for tag in LISTS:
                    result[g, n, tag] = project(idx, s, g, n, tag, transition, record)
            record('passing-actor', *base, *extra)
            rows.append(
                row(
                    f'{g}:{n}',
                    s.name,
                    hx(b),
                    extra[0] or '—',
                    extra[2] or '—',
                    extra[3] or '—',
                    extra[4] or '—',
                )
            )
    return result, rows


def report(c, idx, motions, record, check):
    verify(c)
    projections, rows = collect(c, idx, motions, record)
    document(
        'playback',
        '查時取第一段，交給播放的卻可能是最後一段',
        [
            [
                '## 先確定查的是哪個角色',
                '',
                '[從房員建角](opening-roster.md)的 `A12998` 拿 R+24 問 `57B400`。以查到的列 +4 呼 `53A0C0`（P+40）和 `904100`（P+44）。後者是繪圖角色；以下只看前者的虛表 `1082624`。',
                '',
                '`53A0F7` 先呼 v10 `B3FEB0`。20 B 組列 +4 的物件指標已存在就回該列首值，新掛則有另增計數及寫入。**+1536 存回來的組鍵，+1540 存傳入的指標**。不是把 +24 的型或選名用的組號直接寫入 +1536。對照[創角的掛組與載入順序](creation-preview.md)。',
                '',
                '## 有名字，這次 v78 也不一定呼 v11',
                '',
                '`534ED0` 先呼 v20、v32，再看組、號。選例列的是**若以此組號進入**的路徑，並列 [43E550](motions.md) 單獨查得的名字。`passing-actor.tsv` 另列 `B323E0` 的位置。',
                *table('組:號', '單查名字', '分支', '選名呼叫', 'v11', '倍率', '過渡參數'),
                *rows,
                '',
                '* [片尾切換](passing-finish.md)的四個 1、2 組例直接跳過這次選名。不是說別處不會用這些名字。',
                '* 所列 v11 走 `B40680(0, C+1536, 名鍵, 倍率, 過渡參數, 0, 0, 0)`。7 只列一般支，不外推到 3、4、18…20。9 經 `5450C0` 比 32 個號，122…125、138…145、158…161、174…181、186…193 的過渡參數是 0。25 的倍率採[快速運球例](passing-dribble.md)的 1.2。',
            ],
            [
                '## 兩個搜尋，缺鍵時走不同路',
                '',
                '1. [查時間](passing-timing.md)：`B3B450` 進每個同鍵的組，看第一個同名段。事件找不到時 `B3B612 → B3B619` 換**組**，不繼續同組下一段。同鍵事件取檔序第一筆；整次查詢落空才回 0。',
                '2. 交播放：`B40702 / 705`、`B40784 / 787` 都回迴圈，故取最後符合的組及該組最後同名段。末參數 0 進 v26，組未找到或段指標為空不在此另選。',
                '3. `passing-banks.tsv` 假定只有一個符合的組，按 M 或 F 的 **BML 檔次**成功合入並保留重名，逐字名代替名字鍵。只在這個假設下對同一事件各問一次；不是證明該事件有查詢呼叫或已收到通知。`queryClip` 只在回傳事件時間時填，未命中和真零分列。',
                '',
                '`7:26` 的 M 查到 `sap2` 第 114 段，送播放的是 `sap3` 第 4 段（序號從 0 起），兩者 `PassIn` 都約在第 14 幀。`25:174` 的 M 首段卻無 `BTFakeEnd`，末段才有：若查它，外層仍可回約 0.1，不能當作事件在 0.1 秒發生。另見[播放紀錄和通知窗口](passing-notices.md)。',
            ],
        ],
        check,
    )
    return projections
