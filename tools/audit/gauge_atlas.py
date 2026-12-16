"""Game v65: join the literal lookups and programmatic nameplate to BML targets and PNG alpha."""

from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from gauge_probe import LAYERS, document
from lobby_ui import panel
from opening_probe import sites, string
from passing_marks import count_alpha
from passing_probe import hx, ins, slots
from step_probe import reals

TABLES = {
    'gauge-bind': 'source child id tag kind pushVA findVA object byte targets images sha256',
    'gauge-atlas': 'source child id image part file rect target pixels nonzero visual sha256',
    'gauge-layout': 'source child id part number target',
}
SYSTEM = 'ui_game/ui_gaugesystem.bml'
SIDES = tuple(f'ui_game/ui_gaugescore_{s}.bml' for s in ('home', 'away'))
ATLAS = 'ui_game/ingamenewmode.png'
NULL = 'ui_totalicon/null.png'
TAG = 'sprite_nametag_gaugegrade'
DIGESTS = {
    SYSTEM: '56521a402c88ab715bbe4f3b4ac706303ed68abe4660df150314849ba5dc7ebd',
    SIDES[0]: 'c771bb2382b946668336e640b203714c3cf5a07bccb98a44c042ff0e5005ce23',
    SIDES[1]: '907095574d3c9cb8f4ccadfae530d9e35813d49be79d48529481cfdbc3f07e26',
    ATLAS: 'd01074452ae377c866c7e9227a1abcb68f2ce7634c13b624c3c4d89066d33343',
    NULL: '7f9d691fc81269020c425bc91284236ee017f549b066152bf95ba9b9eff5cc9a',
}
# Visual readings of the reviewed crops, *not* game rules. Preserve spelling of BML guage/gauge.
DESC = ('+1pt', '×2pt', '+2pt 1min', 'Fever')
OPERATORS = ('+', '×')
SMALL = tuple(map(str, range(4)))
BIG = tuple(map(str, range(7)))
NOTIFY = ('null', 'SPACE BAR', 'SPACE BAR')


class Ref(NamedTuple):
    pushes: tuple = ()
    calls: tuple = ()
    offset: int | None = None


def verify(c):
    for layer in LAYERS:
        slots(c, c.vt['CInterfaceLayer_' + layer], {65: 0x688A30, 66: 0x68F270, 67: 0x6AB6A0})
    instructions(
        c,
        {
            0x688A61: 'call 0x549ca0',
            0x688A72: 'mov ecx, dword ptr [eax + 4]',
            0x688A7B: 'cmp dword ptr [ebp - 0x120], 0',
            0x688A82: 'jne 0x688a89',
            0x688A84: 'jmp 0x68948b',
            0x688B1C: 'call 0x5e73c0',
            0x688D7A: 'cmp dword ptr [ebp - 0x58], 6',
            0x688D7E: 'jge 0x688de2',
            0x688D83: 'add eax, 1',
            0x688D87: 'push 0x108f3dc',
            0x688D90: 'call 0xfe0cb2',
            0x688DA2: 'call 0xc3b7f0',
            0x688DB0: 'mov dword ptr [edx + ecx*4 + 0x348], eax',
            0x688E75: 'call 0x5e71c0',
            0x688E80: 'mov dword ptr [edx + 0x360], eax',
            0x688F20: 'call 0x5e71c0',
            0x688F2B: 'mov dword ptr [ecx + 0x364], eax',
            0x689356: 'mov dword ptr [ecx + 0x3b8], eax',
            0x689465: 'mov dword ptr [ecx + 0x3bc], eax',
            0x689471: 'mov dword ptr [edx + 0x3c0], 0x23',
            0x689481: 'mov dword ptr [eax + 0x3c4], 0x23',
            0xABF4F5: 'push 0x10b4614',
            0xABF531: 'call 0xc400a0',
            0xABF567: 'mov dword ptr [edx + 0x10], eax',
            0xABF56A: 'push 3',
            0xABF572: 'mov ecx, dword ptr [ecx + 0x10]',
            0xABF575: 'call 0xc40680',
            0xABF5AE: 'call 0xac0020',
            0xABF61E: 'fldz',
            0xABF662: 'call 0xc40770',
            0xABF685: 'call 0xac0020',
            0xABF73D: 'call 0xc40770',
            0xABF760: 'call 0xac0020',
            0xABF818: 'call 0xc40770',
            0xABF88B: 'fldz',
            0xABF893: 'fldz',
            0xABF8D3: 'mov ecx, dword ptr [edx + 0x10]',
            0xABF8D6: 'call 0xc401e0',
            0xABFABE: 'mov edx, dword ptr [ecx + 0x10]',
            0xABFAC8: 'mov ecx, dword ptr [eax + 4]',
            0xABFACB: 'call 0xc4a860',
            0xABFAF0: 'mov eax, dword ptr [edx + 0x78]',
            0xABFAF3: 'call eax',
            0xABFB37: 'push 0xe',
            0xABFB39: 'push 0xe',
            0xABFB3B: 'push -1',
            0xABFB3D: 'push -0xf',
            0xABFB45: 'mov edx, dword ptr [ecx + 0x10]',
            0xABFB53: 'mov eax, dword ptr [edx + 0x54]',
            0xABFB56: 'call eax',
            0xC407FD: 'cmp dword ptr [eax + 0xe0], 0',
            0xC40804: 'jne 0xc4080d',
            0xC40810: 'call 0xc409f0',
            0xC40818: 'mov ecx, dword ptr [ebp + 8]',
            0xC4081B: 'cmp ecx, dword ptr [ebp - 0x14]',
            0xC4081E: 'jge 0xc40826',
            0xC40820: 'cmp dword ptr [ebp + 8], 0',
            0xC40824: 'jge 0xc4082d',
            0xC40826: 'xor eax, eax',
            0xC40828: 'jmp 0xc40988',
            0xC409FA: 'mov eax, dword ptr [eax + 0xe8]',
        },
    )
    witnesses(
        c,
        {
            407781: 'v21 != 0',
            407788: 'ui_gaugesystem.bml',
            407813: 'i < 6',
            407817: '840',
            407827: 'ui_gaugescore_home.bml',
            407834: 'ui_gaugescore_away.bml',
            407850: '864',
            407851: '868',
            407892: 'v9 + v40 - v32',
            407905: 'v7 + v28 - v23',
            894635: TAG,
            894643: '16',
            894644: '3)',
            894654: '0.0;',
            894682: '15.0;',
            894710: '30.0;',
            894741: 'C401E0',
            894898: 'this + 16',
            894916: '-15',
            1077900: '+ 58',
        },
    )
    reals(
        c,
        {
            0xABF626: 180,
            0xABF632: 14,
            0xABF63E: 14,
            0xABF6F5: 15,
            0xABF701: 180,
            0xABF70D: 14,
            0xABF719: 14,
            0xABF7D0: 30,
            0xABF7DC: 180,
            0xABF7E8: 14,
            0xABF7F4: 14,
            0xABF89B: 14,
            0xABF8A7: 14,
        },
    )
    for path, pc in zip((SYSTEM, *SIDES), (0x688AB0, 0x688E09, 0x688EB4), strict=True):
        require(string(c, pc) + '/' + string(c, pc + 0x21) == path, path)
    require(string(c, 0xABF4F5) == TAG, TAG)
    for pc in (0xABF5A3, 0xABF67A, 0xABF755):
        require(string(c, pc) == './ui_game/ingameNewMode.png', TAG)


def lookups(c):
    # Exhaust the two v65 lookup callees. The last six C4A190 lookups compute extents, not stored handles.
    result = {}
    for target, offsets, distance, start in (
        (0xC3B7F0, (792, 796, 800, 804, 820, 824, 828, 808, 812, 816, 832, 836, 840), 2, 407792),
        (0xC4A190, (*(872 + 8 * i + 4 * j for j in range(2) for i in range(6)), *([None] * 6)), 3, 407838),
    ):
        for i, (pc, offset) in enumerate(zip(sites(c, 0x688A30, target), offsets, strict=True)):
            loop = pc == 0x688DA2
            push = 0x688D87 if loop else ins(c, pc, -distance)[0]
            name = string(c, push)
            if offset is not None:
                if target == 0xC4A190:
                    require(ins(c, pc, -1)[2].endswith(f'+ {864 + 4 * (i // 6):#x}]'), name)
                    line = start + i
                else:
                    line = (
                        *range(407792, 407795),
                        407798,
                        *range(407800, 407803),
                        *range(407806, 407811),
                        407815,
                    )[i]
                witnesses(c, {line: '"' + name + '"'})
                if not loop:
                    _, op, arg = ins(c, pc, 2)
                    require(
                        op == 'mov'
                        and arg.endswith(f'+ {offset:#x}], eax')
                        and f'this + {offset})' in c.lines[line],
                        name,
                    )
            for j in range(6 if loop else 1):
                key = name % (j + 1) if loop else name
                old = result.get(key, Ref())
                require(old.offset is None, key)
                result[key] = Ref((*old.pushes, push), (*old.calls, pc), offset + 4 * j if offset else None)
    return result


def labels(path, child):
    if path == SYSTEM:
        if 19 <= child <= 21:
            return DESC
        if child == 22:
            return NOTIFY
        if child in (3, 5, 7):
            return ('null', 'bar')
        return () if child == 8 else ('',)
    return {4: SMALL, 5: OPERATORS, 6: SMALL, 7: ('+', '+'), 8: BIG, 9: BIG}.get(child, ('',))


def texture(sc, record, path, child, name, index, src, dst, label):
    part, file, box = src
    require(file in ('./ui_totalicon/null.png', './ui_game/ingameNewMode.png'), name)
    file = file[2:].lower()
    _, _, w, h = map(int, box.split())
    if file == NULL:
        require(label == 'null' and box in ('0 0 0 0', '70 60 69 69'), name)
        n = ''
    else:
        n = count_alpha(sc.alpha[file], box)
        require(n > 0 and label != 'null', name)
    record('gauge-atlas', path, child, name, index, part, file, box, dst, w * h, n, label, sc.digests[file])
    return n


def crops(c, sc, record):
    for path, sha in DIGESTS.items():
        require(sc.digests[path] == sha, path)
    require(sc.images[ATLAS] == (256, 256) and sc.images[NULL] == (512, 512), 'two PNGs')
    refs = lookups(c)
    review = []
    for path in (SYSTEM, *SIDES):
        groups = panel(sc, path)
        require(len(groups) == (21 if path == SYSTEM else 8), path)
        for name, g in groups.items():
            child = g.index
            ref = refs.pop(name, Ref())
            back = path == SYSTEM and child in (2, 4, 6)
            require(bool(ref.calls) != back, name)
            if path == SYSTEM and child == 8:
                require(
                    [dst for _, dst in g.targets] == [f'760 {100 + j * 17} 200 12' for j in range(10)], name
                )
            if g.tag == 'progressbar':
                require(
                    g.kind == 'vertical'
                    and sc.interfaces[path][child].findtext('target/background/render') == 'false',
                    name,
                )
            record(
                'gauge-bind',
                path,
                child,
                name,
                g.tag,
                g.kind,
                csv(map(hx, ref.pushes)),
                csv(map(hx, ref.calls)),
                'G',
                ref.offset or '',
                len(g.targets),
                len(g.sources),
                sc.digests[path],
            )
            for i, (part, dst) in enumerate(g.targets):
                record('gauge-layout', path, child, name, part, i, dst)
            for i, (src, label) in enumerate(zip(g.sources, labels(path, child), strict=True)):
                dst = g.targets[i if g.tag == 'progressbar' else 0][1]
                n = texture(sc, record, path, child, name, i, src, dst, label)
                if (path, child) in ((SYSTEM, 19), (SYSTEM, 22), (SIDES[0], 5)):
                    review.append(row(name, i, src[2], dst, n if n != '' else '—', label))
    require(not refs, 'unmapped v65 IDs')
    record('gauge-bind', 'ABF220', '', TAG, 'CGUISpriteVarTexture', '', 'ABF4F5', 'ABF8D6', 'tag', 16, 1, 3, '')
    target = '-15 -1 14 14'
    record('gauge-layout', 'ABF220', '', TAG, 'code', 0, target)
    for i, pc in enumerate((0xABF662, 0xABF73D, 0xABF818)):
        src = (hx(pc), './ui_game/ingameNewMode.png', f'{i * 15} 180 14 14')
        n = texture(sc, record, 'ABF220', '', TAG, i, src, target, str(i + 1))
        require(n == 195, 'nametag')
        review.append(row(TAG, i, src[2], target, n, i + 1))
    return review


def report(c, sc, record, check):
    verify(c)
    review = crops(c, sc, record)
    document(
        'atlas',
        '三張 BML 和程式另外配的三片',
        [
            [
                '## 從 PE 回到包內',
                '',
                'Game / GamePlayGround / GamePractice 共用畫面 G.v65 `688A30`。**A4 非零**才載入。`688B1C` 是 `ui_gaugesystem.bml`，兩組 `ui_gaugescore_*.bml` 另在 `688E75/688F20`。核對全部 C3B7F0 / C4A190 查名、格式字串展開、欄位寫入與三張 [BML](ui-assets.md) 的 21+8+8 個 id。三個圓底在 BML，沒有硬配查名 VA。',
                '',
                '包 `ui_game`。矩形是左、上、寬、高；目標是檔中座標，不保證螢幕像素。`gauge-bind` 有物件、byte 位移及每次查名，`gauge-layout` 保留每個目標。',
                *table('G+', '組', '目標或來源'),
                row('792…800', '三條 vertical', '(405/477/549,695) 69²；bar，background render=false'),
                row(804, '提示', '(392,682) 65×47；0 是 null.png 零矩形'),
                row('808…816', '三個說明', '(420/492/564,718) 42×24'),
                row('820…828', '滿格', '(406/478/550,696) 67²'),
                row(832, 'active_user', 'x=760，y=100…253 每 17 一列，共十框'),
                row('836…860', '倒數底、六片', '688D87 的 %d 從 1 到 6'),
                row('864/868', 'home/away 容器', '各查兩底圖算寬；用檔中值是 414+48−330=132、616+79−562=133'),
                row('872…916', '每對 home 在前', 'score / blink / plus_mark / point / type / guage_value'),
            ],
            [
                '## 不從字串猜加或乘',
                '',
                '來源 `./ui_game/ingameNewMode.png` → `ingamenewmode.png`，256²。固定原包 SHA-256，**字形人工讀圖**，非零 alpha 數從 PNG 逐片計。`null.png` 不計，非零也不代表實際有畫。',
                *table('id', '索引', '來源', '目標', '非零', '讀圖'),
                *review,
                '',
                'type 在 BML **先右再左**：0 是加、1 才是乘。小字 point 和原拼 `guage_value` 都是 0…3。score 與 blink 兩排 0…6，另有一對加號；[加分圖](gauge-hud.md)沒有靠字形計分。',
                '',
                '`ABF220` 另配名牌，不在三張檔案。`ABF575` 配 3，`ABF662/ABF73D/ABF818` 加三片，物件 +16。建構先給 0 0 14 14，掛到 +4 後 `ABFB56` 另交 −15 −1 14 14，表列後者。見[名牌條件](gauge-tags.md)。`C407F0` 檢查有圖且索引 ≥0 並小於 `C409F0` 所取 +232，才走改圖。三片取 0…2，不是拿報格值當圖號。',
            ],
        ],
        check,
    )
