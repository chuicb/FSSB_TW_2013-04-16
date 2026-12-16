"""Cross-check the three pass-related action records and local Host branches, without executing any code."""

import re
from collections import Counter
from typing import NamedTuple

import court_queue as cq
import peer
from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import sites
from passing_probe import document, hx

TABLES = {
    'passing-relay': 'id state slot characterVA composer practice host reader flag enabled fields valueBytes shape',
    'passing-host': 'id enabled field kind host readLine readVA readLocal writeLocal writeLine writeVA conversion',
    'passing-signed': 'byte N set65C0 entry keyIndex node4 set108 set116 set120 set124 set140 set148 set188',
}
ACTIONS = {
    1003: cq.Action((9,), 30, 0x49E38F, 0x5137E0),
    1004: cq.Action((7,), 31, 0x49E63C, 0x516630),
    1018: cq.Action((24,), 37, 0x49EBBF, 0x51FF70),
}
FLAGS = {1003: '6A68', 1004: '6A68', 1018: '696C'}
KINDS = {1003: 'bbbbbffffffffb', 1004: 'bbbff', 1018: 'bbbbfffffffff'}


def signed(value):
    require(0 <= value <= 255, 'one byte')
    return value - 256 if value >= 128 else value


def host(n):
    """11B65C0, branch, node lookup field & store, H+108/116/120/124/140/148/188. None = no indicated store."""
    if 0 <= n <= 4:
        return 1, 'A4F23A', 4, 1, None, None, 0, 0, None, 0, '第4欄'
    if n in (8, -10):
        return 2, 'A4F11C', 1, 0, 0, 0, None, None, 0, 1, None
    return 2, 'A4F11C', 1, 0, 1, 1, None, None, None, 0, None


class Hop(NamedTuple):
    kind: str
    line: int
    name: str
    origin: str


def host_fields(lines):
    """Resolve v21 reuse in A51AC0 at the write, not at the end of the function."""
    decoded = {}
    encoded = {}
    reads = []
    writes = []
    for line, text in lines:
        if m := re.fullmatch(r'sub_(C6F\w{3})\(a2, &?(v\d+)\);', text):
            reads.append(Hop(peer.READ[int(m[1], 16)], line, m[2], m[2]))
        elif m := re.fullmatch(r'\*\(float \*\)&?(v\d+) = sub_A424B0\((v\d+)(?:\[0\])?\);', text):
            decoded[m[1]] = m[2]
        elif m := re.fullmatch(r'(v\d+) = sub_9A7F70\((v\d+)(?:\[0\])?\);', text):
            encoded[m[1]] = decoded[m[2]]
        elif m := re.fullmatch(r'sub_(C6F\w{3})\(\(int\)v\d+, (?:\*\(float \*\)&?)?(v\d+)(?:\[0\])?\);', text):
            kind = peer.WRITE[int(m[1], 16)]
            writes.append(Hop(kind, line, m[2], encoded.get(m[2], m[2]) if kind == 'w' else m[2]))
    require([(r.kind, r.name) for r in reads] == [(w.kind, w.origin) for w in writes], 'Host value order')
    return reads, writes


def calls(c, fn, enabled, group):
    pe, _, _ = peer.branches(c, fn)
    return [
        (pc, int(dest, 16))
        for pc, op, dest in c.asm(fn)
        if op == 'call' and dest.startswith('0x') and int(dest, 16) in group and pe.get(pc, enabled) == enabled
    ]


def check_host(c, op, fn, enabled, record):
    kinds = KINDS[op].replace('f', 'w') if enabled else KINDS[op]
    reads, writes = host_fields(cq.mode_lines(c, fn, enabled, FLAGS[op]))
    pcs = calls(c, fn, enabled, peer.READ)
    out = calls(c, fn, enabled, peer.WRITE)
    require(pcs[-1][0] < out[0][0], 'read then write')
    for j, (kind, r, w, (rp, rf), (wp, wf)) in enumerate(zip(kinds, reads, writes, pcs, out, strict=True), 1):
        require(kind == r.kind == peer.READ[rf] == peer.WRITE[wf], f'Host {op}/{j}')
        require((rf == 0xC6F320) == (wf == 0xC6F8C0) == (op == 1003 and j == 5), 'signed byte helpers')
        changed = r.name != w.name
        require(changed == (op == 1018 and kind == 'w'), '1018 compact path')
        record(
            'passing-host',
            op,
            enabled,
            j,
            kind,
            hx(fn),
            r.line,
            hx(rp),
            r.name,
            w.name,
            w.line,
            hx(wp),
            'A424B0→9A7F70' if changed else '同欄',
        )
    return len(kinds), sum(peer.WIDTHS[k] for k in kinds)


def verify(c):
    instructions(
        c,
        {
            0xC6F34A: 'push 1',
            0xC6F354: 'call 0xfe0cc4',
            0xC6F365: 'add ecx, 1',
            0xC6F36B: 'mov dword ptr [edx + 0x4004], ecx',
            0xC6F8D9: 'mov cl, byte ptr [ebp + 8]',
            0xC6F8DC: 'mov byte ptr [eax + edx], cl',
            0xC6F8E9: 'add ax, 1',
            0xC6F8F0: 'mov word ptr [ecx + 0x4004], ax',
            0xA243C6: 'call 0xc6f8c0',
            0xA244C3: 'call 0xc6f8c0',
            0x99420C: 'call 0xc6f8c0',
            0x994309: 'call 0xc6f8c0',
            0xA24603: 'call 0xc6f320',
            0xA24789: 'call 0xc6f320',
            0xA24815: 'movsx eax, byte ptr [ebp - 2]',
            0xA24819: 'mov ecx, dword ptr [ebp + 0x1c]',
            0xA2481C: 'mov dword ptr [ecx], eax',
            0xA4F107: 'movsx ecx, byte ptr [ebp - 0x29]',
            0xA4F10B: 'cmp ecx, 5',
            0xA4F10E: 'jge 0xa4f11c',
            0xA4F110: 'movsx edx, byte ptr [ebp - 0x29]',
            0xA4F114: 'test edx, edx',
            0xA4F116: 'jge 0xa4f23a',
            0xA4F11C: 'mov dword ptr [0x11b65c0], 2',
            0xA4F12C: 'mov dword ptr [eax + 0x80], 0',
            0xA4F13E: 'fstp dword ptr [ecx + 0x5c]',
            0xA4F149: 'fstp dword ptr [edx + 0x58]',
            0xA4F15D: 'call 0xa5b4a0',
            0xA4F1BC: 'je 0xa4f1cb',
            0xA4F1C4: 'mov dword ptr [edx + 4], 0',
            0xA4F1D1: 'mov byte ptr [eax + 0x6c], 1',
            0xA4F1DB: 'mov byte ptr [ecx + 0x74], 1',
            0xA4F1E5: 'mov dword ptr [edx + 0x94], 0',
            0xA4F1EF: 'movsx eax, byte ptr [ebp - 0x29]',
            0xA4F1F3: 'cmp eax, 8',
            0xA4F1F6: 'je 0xa4f201',
            0xA4F1F8: 'movsx ecx, byte ptr [ebp - 0x29]',
            0xA4F1FC: 'cmp ecx, -0xa',
            0xA4F1FF: 'jne 0xa4f235',
            0xA4F207: 'mov byte ptr [edx + 0x6c], 0',
            0xA4F211: 'mov byte ptr [eax + 0x74], 0',
            0xA4F21B: 'mov dword ptr [ecx + 0x8c], 0',
            0xA4F22B: 'mov dword ptr [edx + 0x94], 1',
            0xA4F23A: 'mov dword ptr [0x11b65c0], 1',
            0xA4F24A: 'mov dword ptr [eax + 0x80], 0',
            0xA4F25C: 'fstp dword ptr [ecx + 0x5c]',
            0xA4F267: 'fstp dword ptr [edx + 0x58]',
            0xA4F270: 'mov dword ptr [eax + 0x7c], 0',
            0xA4F27D: 'mov dword ptr [ecx + 0x78], 0',
            0xA4F28A: 'mov dword ptr [edx + 0x94], 0',
            0xA4F2A5: 'call 0xa5b4a0',
            0xA4F30E: 'call 0xa5b4a0',
            0xA4F375: 'mov dword ptr [ecx + 4], 1',
            0xA4F389: 'mov dword ptr [eax + 0xbc], edx',
            0xA4F395: 'mov dword ptr [ecx + 0x90], 1',
            0xA4F3AE: 'call 0xa57890',
            0xA4F667: 'mov dword ptr [eax + 4], 1',
            0xA4F67D: 'call 0xa57890',
            0xA51B5C: 'cmp dword ptr [0x11b696c], 0',
            0xA51DD9: 'call 0xa5b4a0',
            0xA51E37: 'mov dword ptr [eax + 4], 0',
            0xA51E44: 'mov dword ptr [ecx + 0x84], 0',
            0xA51E54: 'mov dword ptr [edx + 0x88], 0',
            0xA51E64: 'mov dword ptr [eax + 0x8c], 0',
            0xA51E74: 'mov dword ptr [ecx + 0x80], 0',
            0xA51E84: 'mov dword ptr [edx + 0x7c], 0',
            0xA51E91: 'mov dword ptr [eax + 0x78], 0',
            0xA51E9E: 'mov byte ptr [ecx + 0xe8], 0',
            0xA51EAB: 'mov dword ptr [edx + 0x94], 1',
            0xA51EFE: 'cmp dword ptr [0x11b696c], 0',
            0xA52255: 'call 0xa57890',
            0x5807DA: 'mov eax, dword ptr [eax + 0x68]',
            0xA2424D: 'call 0x57b2b0',
            0xA2425E: 'movzx eax, byte ptr [edx + 0x88]',
            0xA24267: 'je 0xa2427b',
            0xA24272: 'cmp dword ptr [edx + 0x568], 0',
            0xA24279: 'je 0xa242a6',
            0xA2429E: 'call 0x5807d0',
            0xA242A3: 'mov dword ptr [ebp + 8], eax',
            0xA248CD: 'call 0x57b2b0',
            0xA248DE: 'movzx eax, byte ptr [edx + 0x88]',
            0xA248F2: 'cmp dword ptr [edx + 0x568], 0',
            0xA2491E: 'call 0x5807d0',
            0xA24923: 'mov dword ptr [ebp + 8], eax',
            0xA1F61D: 'call 0x57b2b0',
            0xA1F62E: 'movzx eax, byte ptr [edx + 0x88]',
            0xA1F642: 'cmp dword ptr [edx + 0x568], 0',
            0xA1F66E: 'call 0x5807d0',
            0xA1F673: 'mov dword ptr [ebp + 8], eax',
        },
    )
    witnesses(
        c,
        {
            824525: '1384',
            824528: 'LOBYTE(a2)',
            824660: '*a6 = v26',
            842236: 'C6F320',
            842250: 'C6F8C0',
            842297: '(unsigned int)v26 <= 4',
            842308: '40)',
            842314: '188) = v19',
            842332: '-10',
            842403: 'v12 + 4',
            843316: 'v24 + 4',
            843323: '232)',
            843324: '148)',
            843331: '9A7F70',
            843362: 'A57890',
        },
    )
    for fn in (0x9940A0, 0x9943F0):
        require(not sites(c, fn, 0x5807D0), 'Practice key')
    for fn in (0xA4ECB0, 0xA4F3E0, 0xA51AC0):
        require(
            len(sites(c, fn, 0xA424B0)) == (9 if fn == 0xA51AC0 else 2)
            and len(sites(c, fn, 0x9A7F70)) == (9 if fn == 0xA51AC0 else 0),
            'Host conversion sites',
        )


def report(c, rx, tx, record, check):
    verify(c)
    rows = []
    summary = Counter()
    cases = []
    for op, a in ACTIONS.items():
        cq.layer_call(c, a)
        w, alt, r, h, shape, _ = cq.endpoints(c, op, a, rx, tx, shared=op == 1018)
        sizes = []
        for enabled in (0, 1):
            fields, size = check_host(c, op, h, enabled, record)
            sizes.append(size)
            record(
                'passing-relay',
                op,
                a.states[0],
                a.slot,
                hx(a.example),
                hx(w),
                hx(alt),
                hx(h),
                hx(r),
                '11B' + FLAGS[op],
                enabled,
                fields,
                size,
                shape,
            )
        rows.append(row(op, a.states[0], a.slot, hx(w), hx(alt), hx(h), hx(r), '11B' + FLAGS[op], *sizes))
    for value in range(256):
        n = signed(value)
        out = host(n)
        summary[out] += 1
        record('passing-signed', f'{value:02X}', n, *out)
    require(sorted(summary.values()) == [2, 5, 249], 'Host byte classes')
    for n in (-10, -1, 0, 4, 5, 8):
        flag, entry, key, value, u, v, _, _, _, reset, _ = host(n)
        cases.append(row(f'{n & 255:02X}', n, entry, flag, key, value, '—' if u is None else f'{u}/{v}', reset))
    document(
        'relay',
        '三個場上編號：傳球、接者另播和第 24 組',
        [
            [
                '## 動作號以外，還有狀態與場上編號',
                '',
                '依序是 [49DF50](passing-sender.md)、[49E4B0](passing-receiver.md)、[49E9D0](passing-special.md) 過各自的門後呼叫 L 的槽。只數讀寫動作值的 B 數，不含外層；關用 `f`，開用 `w`。GamePlayGround 和 Game 三個槽相同。',
                *table('場上', '本例狀態', 'v', 'Game', 'Practice', 'Host', '三層共用讀者', '旗標', '關', '開'),
                *rows,
                '',
                '* `1003` 的狀態 9、`1004` 的 7 和 `1018` 的 24 是本次呼叫例，並不是讀者強制填入的常數。`1004` 不屬於主線 Login，也不是 `1003` 必有的回覆。',
                '* Game 的第一欄不一定是傳進來的鍵。看 `A2424D…A3`：管理物件 +136 為零，或查得角色 +1384 非零，改用 `5807D0` 取管理物件 +104。`A24850`、`A1F5A0` 也有同樣寫點；Practice 的 `9940A0`、`9943F0` 沒有這次呼叫。',
                '* `passing-host.tsv` 逐欄對 C 的讀寫變數與 PE 的原語呼叫。`1003`、`1004` 的短值按原欄交回，另外兩處轉回浮點。`1018` 的 `A51AC0` 在 L843268、843329 **兩次**檢查 `11B696C`，若都非零則 9 欄先 `A424B0` 再 `9A7F70`，不能只憑寬度說是原樣拷貝。見[實數精度](passing-precision.md)。',
            ],
            [
                '## 1003 第五欄的負數會去哪裡',
                '',
                '這是 **N**，不是末欄的型。`C6F320` 的複製長度和 `C6F8C0` 的增量都是 1；`A24815` 用 movsx。Host 的 `A4F107…116` 先分 ≥5 再分負值；L842297 的 unsigned 比較不可略去轉型。以下 H 指這個 Host 物件，「節點」限 `A5B4A0` 找到有效項。',
                *table('第 5 欄 hex', 'N', '入口', '11B65C0', '查第幾欄', '節點+4', 'H+108/116', 'H+148'),
                *cases,
                '',
                '0…4 共 5 值，把第四欄鍵存 H+188，清 +124、+120；其餘 251 值改看第一欄，只有 8、−10 特別清 +108、+116、+140 並置 +148。兩臂都清 +128、+92、+88，置 +144 再交 `A57890`。表中破折號表示未見該寫入，不是補零。遍列全 byte 是測邊界，並非 256 種可達玩法。',
                '',
                '`1004` 另有 `A4F667` 對第一欄有效節點 +4 寫 1；`1018` 的 `A51E37` 寫 0、H+148 寫 1。這些寫點不是 `4D6650` 在角色與球上的寫點。接著看[讀入、篩選與動作佇列](passing-queue.md)。',
            ],
        ],
        check,
    )
