"""6199: separate in-place Room and stored GameLogic branches, including the re-entry consumer."""

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from room_probe import dispatch, document

TABLES = {
    'room-6199': 'scope dispatchVA function index readVA Cline start step bytes storage',
    'room-wait-ops': 'operation liveVA storedVA effect',
    'room-wait': 'names input cells waiting beforeRedraw1853',
    'room-wait-cache': 'step path n bytes count7308 flag7344 stored consumed waiting write1853',
}


def apply(names, pairs):
    """Illustration with matched, unique occupied cells and a bound wait group. Before 829260."""
    require(len(set(names)) == len(names) and len(names) <= 10, 'matched room cells')
    indices = []
    waiting = set()
    any_zero = 0
    for name, flag in pairs:
        require(name in names and 0 <= flag < 256, 'matched wait row')
        k = names.index(name)
        indices.append(k)
        if flag:
            waiting.discard(k)
        else:
            any_zero = 1
            waiting.add(k)
    return tuple(indices), tuple(sorted(waiting)), any_zero


def through_cache(groups):
    """5BCE60(n,1) bypasses the erase calls. New count, old prefix, until a clearing call."""
    data = []
    n = None
    for group in groups:
        n = len(group)
        data.extend(group)
    if n is None:
        return (), ()
    return tuple(data), tuple(data[:n])


def readers(c, routes, record):
    instructions(
        c,
        {
            0x8424F0: 'cmp dword ptr [edx + 0x4cc], 5',
            0x8424F9: 'jmp 0x8426c6',
            0x842559: 'cmp ecx, dword ptr [ebp - 0x24]',
            0x84255C: 'jge 0x8426b2',
            0x842569: 'push 0xf',
            0x84257E: 'add ecx, 0xf',
            0x842584: 'push 1',
            0x842599: 'add ecx, 1',
            0xA3E02A: 'push 1',
            0xA3E02C: 'mov edx, dword ptr [ebp - 0x28]',
            0xA3E04D: 'call 0x5bce60',
            0xA3E067: 'cmp edx, dword ptr [ebp - 0x28]',
            0xA3E06A: 'jge 0xa3e0f8',
            0xA3E070: 'push 0xf',
            0xA3E08B: 'push 1',
            0xA3E0A6: 'movzx eax, byte ptr [ebp - 0x29]',
            0xA3E0AA: 'push eax',
            0xA3E0B7: 'call 0x42ff80',
            0xA3E0EE: 'call 0x5bcf50',
        },
    )
    witnesses(
        c,
        {
            599500: 'memcpy',
            599502: '1228',
            599509: '< v11',
            599512: 'Str2',
            599514: 'Src',
            834901: '*a2',
            834906: '5BCE60',
            834907: '< v14',
            834909: 'v15',
            834911: 'Src',
            834920: '5BCF50',
        },
    )
    lines = table('範圍', '分派 → 函式', 'n', '名字', '旗', 'M=5 時')
    for scope, fn, source, fields in (
        ('Room', 0x842490, (599500, 599512, 599514), ('EBP-36', 'EBP-32', 'EBP-41')),
        ('GameLogic', 0xA3DFC0, (834901, 834909, 834911), ('EBP-40', 'EBP-36', 'EBP-41')),
    ):
        widths = (4, 15, 1)
        via, sites = dispatch(c, routes, 6199, fn, widths, (1, 2), scope)
        for i, pc in enumerate(sites):
            record(
                'room-6199',
                scope,
                f'{via:X}',
                f'{fn:X}',
                i,
                f'{pc:X}',
                source[i],
                (0, 4, 19)[i],
                16 if i else 0,
                widths[i],
                fields[i],
            )
        lines.append(
            row(
                scope,
                f'{via:X} → {fn:X}',
                *(f'{pc:X}' for pc in sites),
                '只取 n' if scope == 'Room' else '此處不比 M',
            )
        )
    return [
        '## 同一個 6199 有兩個接收範圍',
        '',
        '各自從 0 起，先取 n（4 B），圈內每次取 15 B 名字和 1 B 旗。n 非負且走完整圈才算 `4+16n`。',
        *lines,
        '',
        'Room 在 M=5 直接跳到尾端，即使 n=2，本段也只取 4 B，不清等待格、不寫 S+1853。GameLogic 走儲存路徑，不代表兩層會同時收到。',
    ]


def stored(c, record):
    refs = c.xrefs({0x5BCE60, 0x5BCF50, 0x8421C0})
    require(
        refs[0x5BCE60] == [0x80896C, 0xA3E04D]
        and refs[0x5BCF50] == [0xA3E0EE]
        and refs[0x8421C0] == [0x808940],
        'stored wait direct callers',
    )
    instructions(
        c,
        {
            0x5BCE6F: 'movzx eax, byte ptr [ebp + 0xc]',
            0x5BCE75: 'jne 0x5bcf1f',
            0x5BCE81: 'add ecx, 0x1ca0',
            0x5BCEC2: 'call 0x549e30',
            0x5BCECD: 'add ecx, 0x1c90',
            0x5BCF1A: 'call 0x5bf360',
            0x5BCF25: 'mov dl, byte ptr [ebp + 0xc]',
            0x5BCF28: 'mov byte ptr [ecx + 0x1cb0], dl',
            0x5BCF34: 'mov ecx, dword ptr [ebp + 8]',
            0x5BCF37: 'mov dword ptr [eax + 0x1c8c], ecx',
            0x5BCF86: 'add ecx, 0x1ca0',
            0x5BCF8C: 'call 0x5bd290',
            0x5BCF98: 'add ecx, 0x1c90',
            0x5BCF9E: 'call 0x59a800',
            0x5BD30E: 'add ecx, 1',
            0x5BD351: 'add edx, 1',
            0x59A889: 'add edx, 0x1c',
            0x59A8CC: 'add eax, 0x1c',
            0x5BCFDA: 'mov ecx, dword ptr [eax + 0x1ca0]',
            0x5BCFE3: 'mov al, byte ptr [ecx + edx]',
            0x5BD022: 'imul eax, eax, 0x1c',
            0x5BD028: 'add eax, dword ptr [ecx + 0x1c90]',
            0x808923: 'mov cl, byte ptr [eax + 0x1cb0]',
            0x808938: 'je 0x808971',
            0x808940: 'call 0x8421c0',
            0x808945: 'push 0',
            0x808947: 'push -1',
            0x80896C: 'call 0x5bce60',
            0x842217: 'cmp dword ptr [ecx + 0x4cc], 5',
            0x84228A: 'mov ecx, dword ptr [eax + 0x1c8c]',
            0x8422A8: 'cmp eax, dword ptr [ebp - 0x48]',
            0x8422AB: 'jge 0x842460',
            0x8422D7: 'call 0x5bcfd0',
            0x842304: 'call 0x5bcff0',
        },
    )
    witnesses(
        c,
        {
            313204: 'a3 == 0',
            313212: '549E30',
            313217: '5BF360',
            313219: '7344',
            313220: '7308',
            313227: '7328',
            313228: '7312',
            252425: 'memmove',
            314445: '= v9',
            574487: '7344',
            574490: '8421C0',
            574494: '5BCE60',
            599427: '7308',
        },
    )
    return [
        '## GameLogic 儲存、Room 取用',
        '',
        '1. `A3E04D` 先呼 `5BCE60(n,1)`。第二參為 1 跳過兩個清範圍呼叫，寫 I+7344=1、I+7308=n。不是先清兩列。',
        '2. `A3E0EE → 5BCF50` 以 `5BD290` 在 I+7328 的容器追加 byte，`59A800` 在 I+7312 的容器追加名字。後者每步 28 B，是本機字串物件，不是輸入寬度。',
        '3. Room v41 後段 `808923` 見 I+7344 非零，`808940` 呼 `8421C0`。M≠5 才依 I+7308，從 i=0 呼 `5BCFD0`、`5BCFF0` 取旗和名字。',
        '4. 回到 v41，**即使 M=5** 仍有 `80896C → 5BCE60(−1,0)`，走 `549E30 / 5BF360` 清兩範圍，I+7344=0、I+7308=−1。這是相同 I、其他欄位未介入時的路徑，不保證某局進房前已經存過。',
    ]


def writes(c, record):
    instructions(
        c,
        {
            0x8421EB: 'mov byte ptr [ebp - 0x31], 0',
            0x842237: 'cmp dword ptr [ebp - 0x54], 0xa',
            0x84224C: 'mov ecx, dword ptr [edx + ecx + 0x148]',
            0x842253: 'call 0xc415f0',
            0x842261: 'mov byte ptr [ecx + eax + 0x14c], 0',
            0x8422B1: 'mov dword ptr [ebp - 0x5c], 0',
            0x84236E: 'call 0x5a8980',
            0x842376: 'cmp dword ptr [ebp - 0x4c], 0',
            0x84238E: 'cmp dword ptr [ebp - 0x5c], 0xa',
            0x8423A1: 'lea edx, [ecx + eax + 0x108]',
            0x8423A9: 'call 0xfe0dc6',
            0x8423C1: 'mov edx, dword ptr [edx + 0x10]',
            0x8423C4: 'mov dword ptr [ecx + eax + 0x11c], edx',
            0x8423D3: 'test eax, eax',
            0x8423D5: 'jne 0x84241c',
            0x8423D7: 'mov byte ptr [ebp - 0x31], 1',
            0x8423E4: 'cmp dword ptr [edx + ecx + 0x148], 0',
            0x8423EE: 'push 1',
            0x842404: 'call 0xc415f0',
            0x842412: 'mov byte ptr [ecx + eax + 0x14c], 1',
            0x842425: 'cmp dword ptr [eax + edx + 0x148], 0',
            0x84242F: 'push 0',
            0x842445: 'call 0xc415f0',
            0x842453: 'mov byte ptr [edx + ecx + 0x14c], 0',
            0x842463: 'mov cl, byte ptr [ebp - 0x31]',
            0x842466: 'mov byte ptr [eax + 0x73d], cl',
            0x84246F: 'call 0x829260',
            0x842510: 'cmp dword ptr [ebp - 0x30], 0xa',
            0x842516: 'push 0',
            0x842525: 'mov ecx, dword ptr [eax + edx + 0x148]',
            0x84252C: 'call 0xc415f0',
            0x84253A: 'mov byte ptr [edx + ecx + 0x14c], 0',
            0x842562: 'mov dword ptr [ebp - 0x38], 0',
            0x8425C0: 'call 0x5a8980',
            0x8425C8: 'cmp dword ptr [ebp - 0x28], 0',
            0x8425CC: 'je 0x842621',
            0x8425E0: 'cmp dword ptr [ebp - 0x38], 0xa',
            0x8425F3: 'lea edx, [ecx + eax + 0x108]',
            0x8425FB: 'call 0xfe0dc6',
            0x842613: 'mov edx, dword ptr [edx + 0x10]',
            0x842616: 'mov dword ptr [ecx + eax + 0x11c], edx',
            0x842625: 'test eax, eax',
            0x842627: 'jne 0x84266e',
            0x842629: 'mov byte ptr [ebp - 9], 1',
            0x842636: 'cmp dword ptr [edx + ecx + 0x148], 0',
            0x842640: 'push 1',
            0x842656: 'call 0xc415f0',
            0x842664: 'mov byte ptr [ecx + eax + 0x14c], 1',
            0x842677: 'cmp dword ptr [eax + edx + 0x148], 0',
            0x842681: 'push 0',
            0x842697: 'call 0xc415f0',
            0x8426A5: 'mov byte ptr [edx + ecx + 0x14c], 0',
            0x8426B5: 'mov cl, byte ptr [ebp - 9]',
            0x8426B8: 'mov byte ptr [eax + 0x73d], cl',
            0x8426C1: 'call 0x829260',
            0x82B42F: 'cmp dword ptr [ebp - 0x24], 0',
            0x82B433: 'jne 0x82b47f',
            0x82B43B: 'cmp dword ptr [eax + 0x4cc], 5',
            0x82B453: 'mov byte ptr [edx + ecx + 0x14c], 0',
            0x82B45B: 'push 0',
            0x82B473: 'mov ecx, dword ptr [edx + ecx + 0x148]',
            0x82B47A: 'call 0xc415f0',
        },
    )
    witnesses(
        c,
        {
            599412: '= 0',
            599465: '= 1',
            599473: '1853',
            599495: '= 0',
            599539: '= 1',
            599547: '1853',
            589498: '83',
            589499: 'C415F0',
        },
    )
    lines = table('步驟', '即時', '取用暫存', '動作')
    for name, a, b, desc in (
        ('清圖', 0x84252C, 0x842253, '十格對 S+328+72k 的組呼 C415F0(格,0)'),
        ('清旗', 0x84253A, 0x842261, '十格清 S+332+72k'),
        ('查名', 0x8425C0, 0x84236E, '5A8980 命中後再掃十格比名'),
        ('比格', 0x8425FB, 0x8423A9, 'strcmp(S+264+72k, 名字)'),
        ('更新隊', 0x842616, 0x8423C4, '命中格先用 R+16 寫 S+284+72k'),
        ('旗為零', 0x842629, 0x8423D7, '累積值寫 1，後一筆不會把它寫回 0'),
        ('圖 1', 0x842656, 0x842404, '旗為零且有組，選 WAITING...'),
        ('格旗 1', 0x842664, 0x842412, '同上，寫格旗 1'),
        ('圖 0', 0x842697, 0x842445, '旗非零且有組，選 null'),
        ('格旗 0', 0x8426A5, 0x842453, '同上，寫格旗 0'),
        ('整房', 0x8426B8, 0x842466, '用累積值寫 S+1853'),
        ('重排', 0x8426C1, 0x84246F, '829260；這次重畫會重排名字和隊'),
    ):
        args = name, f'{a:X}', f'{b:X}', desc
        record('room-wait-ops', *args)
        lines.append(row(*args))
    return [
        '## 格旗、整房旗不一定一致',
        *lines,
        '',
        '累積值初始 0。進到重畫，空格在 `82B453 / 82B47A` 還有清旗、清圖。組名與圖見[面板](room-panel.md)，格旗也影響[右鍵](room-chief.md)。不把格旗當成 [Ready](room-ready.md)。',
    ]


def examples(record):
    names = ('A', 'B')

    def fmt(pairs):
        return csv(n + str(b) for n, b in pairs)

    a, b = (('A', 0), ('B', 1)), (('B', 0),)
    rows = table('輸入', '寫到的格', '仍有等待旗', 'S+1853')
    for pairs in ((), a, b, (('A', 1), ('B', 1)), (('A', 0), ('A', 1)), (('A', 1), ('A', 0))):
        indices, waiting, any_zero = apply(names, pairs)
        record('room-wait', csv(names), fmt(pairs), csv(indices), csv(waiting), any_zero)
        rows.append(row(fmt(pairs) or '空', csv(indices) or '–', csv(waiting) or '–', any_zero))
    cache = table('步', '走法', 'I+7308', '儲存列', '套用列', '等待格', '寫 S+1853')
    for step, groups in enumerate(((a,), (a, b), (a, b), (), (b,), (b,))):
        path = ('GameLogic', 'GameLogic', 'v41 M=0', '清範圍後', 'GameLogic', 'v41 M=5')[step]
        data, prefix = through_cache(groups)
        n = len(groups[-1]) if groups else -1
        read = path == 'GameLogic'
        used = prefix if path == 'v41 M=0' else ()
        wait = flag = None
        if used:
            _, waiting, flag = apply(names, used)
            wait = csv(waiting)
        record(
            'room-wait-cache',
            step,
            path,
            n if read else None,
            4 + 16 * n if read else None,
            n,
            int(bool(groups)),
            fmt(data),
            fmt(used),
            wait,
            flag,
        )
        cache.append(
            row(
                step,
                path,
                n,
                fmt(data) or '–',
                fmt(used) or '–',
                wait or '–',
                flag if flag is not None else '–',
            )
        )
    return [
        '## 兩種反例',
        '',
        '取有群組、A 在格 0、B 在格 1，A0 表示 A 的旗為 0。下表到重畫前。只用名字、角色及格子均對得上的例子，未推演查無對應時的畫面。',
        *rows,
        '',
        'A0,A1 和 A1,A0 對整房效果相同，對格 0 不同。再假設有兩次儲存，中間沒有清範圍；用相同兩名對照。v41 列取清範圍**前**。',
        *cache,
        '',
        '第二次寫 n=1，並未先清除舊的兩列。若接著從頭取一列，取到 A0 而不是新加的 B0。這只是條件推演，不能由程式判定實際會收到連續兩次，亦不能據此替服務設計決定增量或全量語意。',
    ]


def report(c, sc, routes, record, check):
    document(
        'wait',
        '等待圖｜6199 即時更新與回房暫存',
        (
            readers(c, routes, record),
            stored(c, record),
            writes(c, record),
            examples(record),
        ),
        check,
    )
