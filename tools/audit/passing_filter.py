"""Distinguish selection of a key, an A17310 call and insertion of a Q record."""

from itertools import product

from client import instructions, require, row, table
from court_queue import LAYERS
from creation_ui import witnesses
from opening_probe import string
from opening_toss import permitted
from passing_probe import document, hx

TABLES = {
    'passing-filter': 'F replay q found M136 C1384 P944 same test581290',
    'passing-enqueue': 'layer flag687C I6744 test581290 bypass insert',
    'passing-shift': 'layer F N callVA keyQoff argument',
}


def test(mode, replay, q, found, manager, kind, extra, same):
    return bool(found and permitted(mode, replay, q, manager, kind, extra, same))


def enqueue(layer, flag, active, is_local):
    require(layer in LAYERS, layer)
    bypass = bool(layer == 'Game' and flag and active)
    return bypass, bypass or not is_local


def turn(layer, mode, n):
    require(layer in LAYERS, layer)
    if layer == 'GamePractice':
        return (0x98ABA0, 0, 1003) if mode == 128 else (0x98ABBC, 0, -1)
    if n:
        return None, None, None
    return (0xA26335, 8, 1003) if layer == 'Game' else (0x97AAD6, 8, -1)


def verify(c):
    instructions(
        c,
        {
            0x581299: 'cmp dword ptr [0x11b69a8], 0',
            0x5812A7: 'call 0xa01000',
            0x5812AC: 'cmp eax, 2',
            0x5812AF: 'jne 0x5812b8',
            0x5812B1: 'xor al, al',
            0x5812D1: 'mov edx, dword ptr [ecx + 0x1284]',
            0x5812E1: 'call 0x57b2b0',
            0x5812E9: 'cmp dword ptr [ebp - 8], 0',
            0x5812EF: 'xor al, al',
            0x5812F6: 'cmp dword ptr [ebp - 4], 0x80',
            0x5812FF: 'cmp dword ptr [ebp - 4], 0x10',
            0x581308: 'movzx edx, byte ptr [ecx + 0x88]',
            0x581319: 'cmp dword ptr [ecx + 0x568], 0',
            0x581331: 'cmp dword ptr [eax + 0x568], 1',
            0x58133D: 'movzx edx, byte ptr [ecx + 0x3b0]',
            0x581354: 'mov edx, dword ptr [eax + 0x68]',
            0x581359: 'cmp edx, dword ptr [ecx]',
            0x58136D: 'cmp edx, dword ptr [ecx]',
            0x581379: 'and eax, 0x27',
            0x581384: 'cmp dword ptr [edx + 0x568], 0',
            0x58139E: 'cmp edx, dword ptr [ecx]',
            0x5813B2: 'cmp edx, dword ptr [ecx]',
            0xA25467: 'mov byte ptr [ebp - 0x11], 0',
            0xA2546B: 'cmp dword ptr [0x11b687c], 0',
            0xA25472: 'je 0xa254a8',
            0xA2549F: 'mov dl, byte ptr [ecx + 0x1a58]',
            0xA254A5: 'mov byte ptr [ebp - 0x11], dl',
            0xA26314: 'cmp dword ptr [eax + 0x458], 0',
            0xA2631B: 'jne 0xa2633a',
            0xA2631D: 'push 0x3eb',
            0xA26328: 'mov edx, dword ptr [ecx + 0x408]',
            0xA26335: 'call 0xa17310',
            0xA2633A: 'movzx eax, byte ptr [ebp - 0x11]',
            0xA26340: 'jne 0xa26363',
            0xA26352: 'call 0x581290',
            0x97AAB8: 'cmp dword ptr [ecx + 0x458], 0',
            0x97AABF: 'jne 0x97aadb',
            0x97AAC1: 'push -1',
            0x97AAC9: 'mov eax, dword ptr [edx + 0x408]',
            0x97AAD6: 'call 0xa17310',
            0x97AAEB: 'call 0x581290',
            0x98AB7C: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x98AB86: 'jne 0x98aba7',
            0x98AB88: 'push 0x3eb',
            0x98AB93: 'mov eax, dword ptr [edx + 0x400]',
            0x98ABA0: 'call 0xa17310',
            0x98ABA7: 'push -1',
            0x98ABAF: 'mov edx, dword ptr [ecx + 0x400]',
            0x98ABBC: 'call 0xa17310',
            0x98ABD1: 'call 0x581290',
            0xA17344: 'movzx eax, byte ptr [edx + 0x348]',
            0xA1734D: 'je 0xa17354',
            0xA1734F: 'jmp 0xa178b2',
            0xA17373: 'mov edx, dword ptr [ecx + 0x1298]',
            0xA1737C: 'cmp dword ptr [ebp - 0x38], 0',
            0xA173E9: 'call 0x57b2b0',
            0xA173FA: 'call 0x5807f0',
            0xA17402: 'push 0x10b0440',
            0xA17414: 'mov eax, dword ptr [edx + 0x28]',
            0xA1741D: 'add ecx, 0x710',
            0xA17437: 'mov eax, dword ptr [edx + 0x88]',
            0xA1743D: 'mov ecx, dword ptr [eax + 0x504]',
            0xA17447: 'call 0x57b2b0',
            0xA17494: 'add ecx, 0x164',
            0xA1749D: 'mov dword ptr [ecx], edx',
            0xA174A2: 'mov dword ptr [ecx + 4], eax',
            0xA174A8: 'mov dword ptr [ecx + 8], edx',
            0xA174B8: 'cmp dword ptr [eax + 0x3b4], 0x3f9',
            0xA1753B: 'mov dword ptr [edx + 0x3b4], eax',
        },
    )
    witnesses(
        c,
        {
            281778: '== 2',
            281781: '57B2B0',
            281782: '== 0',
            281784: '128',
            281786: '136)',
            281788: '944)',
            281793: '0x27',
            281795: '1384)',
            281799: '104)',
            825083: 'v94 = 0',
            825087: '6744)',
            825276: '[278]',
            825277: '[258], 1003',
            825278: 'v94 != 0',
            744496: '1112)',
            744497: '1032), -1',
            744498: '581290',
            750928: '== 128',
            750929: '1024), 1003',
            750931: '1024), -1',
            750932: '581290',
            818714: '840)',
            818716: '4760)',
            818724: 'OnHaveBallTurn',
            818736: '356)',
            818754: '948)',
        },
    )
    require(string(c, 0xA17402) == 'OnHaveBallTurn Character is Null', 'A17310 fallback')


def report(c, record, check):
    verify(c)
    rows = []
    for f, (replay, q), found, manager, kind, extra, same in product(
        (0, 1, 16, 128), ((0, 0), (1, 2)), (1, 0), (1, 0), (0, 1, 2), (1, 0), (1, 0)
    ):
        record(
            'passing-filter',
            f,
            replay,
            q,
            found,
            manager,
            kind,
            extra,
            same,
            int(test(f, replay, q, found, manager, kind, extra, same)),
        )
    for layer, flag, active, local in product(LAYERS, range(2), range(2), range(2)):
        bypass, insert = enqueue(layer, flag, active, local)
        record('passing-enqueue', layer, flag, active, local, int(bypass), int(insert))
    for layer, mode, n in product(LAYERS, (0, 128), (-1, 0, 1, 5)):
        pc, k, arg = turn(layer, mode, n)
        record('passing-shift', layer, mode, n, hx(pc), k, arg)
        if (layer == 'GamePractice' or mode == 0) and n in (0, 1):
            rows.append(row(layer, mode, n, hx(pc) or '—', f'Q+{k}' if pc else '—', arg if pc else '—'))
    document(
        'filter',
        '讀入並不等於入列：先處理 1003 的鍵，再做本機測試',
        [
            [
                '## `A17310` 早於 `581290`',
                '',
                '限[三個 v63](passing-queue.md) 解出 `1003` 後、準備入 L+28 之前。Q+0 是第一欄，Q+8 是第四欄，N=Q+88。傳者與最後目標可能不同。下表直接對 `A26314`、`97AAB8`、`98AB7C`。',
                *table('層', 'F', 'N', '呼叫', '鍵取自', '另一參數'),
                *rows,
                '',
                '* Game／PlayGround 的測試是 **N=0**，並非 Host 的 0…4。Practice 不以 N 分，用的是 Q+0，F=128 才帶 1003。`1004` 和 `1018` 對應的這段沒有此呼叫。',
                '* 以 L+840=0、K≠0 進 `A17310` 主支，查不到鍵仍有 `5807F0` 與 `OnHaveBallTurn Character is Null`。L818726–818754 將所取角色 +1808 起三值放入 L+356 起三值；也**讀** B+1284、寫 L+948。不要把這個呼叫當作[取得球及改鍵](passing-events.md)。另見[重新開球](restarts.md)。',
            ],
            [
                '## 何時入 L+28',
                '',
                '1. 三碼都按 **Q+0** 測 `581290`。Game 有捷徑：`11B687C` 非零且 I+6744 的 byte 非零，v94 非零，略過測試、進入列點。另兩層這裡沒有捷徑。`passing-enqueue.tsv` 中捷徑列的 test581290 僅為對照輸入。',
                '2. 無捷徑則 `581290` 假才入。`11B69A8` 非零且 `A01000` 回 2，或 `57B2B0` 查無球員，都回假。若找到，後半和[本機測試](opening-toss.md)同式：M+104 等於 P 首值就真；不同鍵且 F=16 或 128，需 M+136、再看 C+1384=0 或其為 1 且 P+944 非零。其餘 F 要有 `0x27` 任一位且 C+1384=0。',
                '3. 例：[鍵 1 傳向 7](passing-example.md)，同一端再走 Game 的這段，第一欄 1、M+104=1、F=0、無上述旗標、查得到人。N=0 時先用 **7** 呼 `A17310`，再按 **1** 得真，**不入列**。只改 M+104 為另一鍵而保留相同的 Q，則測假而入列。這是呼叫條件對照，沒有假定會收到自己的動作。',
            ],
        ],
        check,
    )
