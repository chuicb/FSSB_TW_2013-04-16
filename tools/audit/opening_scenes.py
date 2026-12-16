"""SceneInfoList: associate DOM ordinals with the right PE maps, then inspect the referenced cuts."""

from collections import Counter
from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import witnesses
from opening_probe import census, document, sites, string

LIST = 'camera/sceneinfolist.bml'
GROUPS = {
    0: 'openingHome',
    1: 'openingAway',
    2: 'endingWin',
    3: 'endingLose',
    4: 'endingResult',
    5: 'draw',
    13: 'djburning',
}
TABLES = {
    'opening-groups': 'type tag queryVA selectVA loadVA line insertVA mapOffset armVA lookupVA count exactBML xmlOnly',
    'opening-fields': 'fn pushVA line query',
    'opening-scenes': 'type index dom tag declared match source inverted sha256 seconds cuts actors',
    'opening-camera': 'type index cut time file source path block rawName blocks frames rootSeconds actors balls',
}


class Actor(NamedTuple):
    index: int
    animation: str
    location: str
    rotation: str
    ball: bool


class Cut(NamedTuple):
    time: float
    file: str
    path: str
    actors: tuple[Actor, ...]


class Scene(NamedTuple):
    dom: int
    declared: str
    source: str
    seconds: float
    cuts: tuple[Cut, ...]

    @property
    def exact(self):
        return self.source == 'camera/' + self.declared.lower()


def candidate(entries, declared):
    """Name comparison only. XML alongside a missing BML is not a runtime fallback."""
    key = 'camera/' + declared.lower()
    require(key.endswith('.bml'), 'scene extension')
    if key in entries:
        return key
    xml = key[:-3] + 'xml'
    require(xml in entries, f'no scene to compare: {key}')
    return xml


def actor(node):
    index = int(node.findtext('index'))
    name = node.findtext('animation')
    xyz = node.findtext('location').split()
    rot = node.findtext('rotation').split()
    ball = node.findtext('ball')
    require(0 <= index < 10 and name and ball in ('false', 'true'), 'scene actor')
    require(len(tuple(map(float, xyz))) == len(tuple(map(int, rot))) == 3, 'actor triples')
    return Actor(index, name, ','.join(xyz), ','.join(rot), ball == 'true')


def collect(sc):
    result = {}
    root = sc.game_config[LIST]
    require(root.tag == 'root' and {e.tag for e in root} == set(GROUPS.values()), 'scene groups')
    ordinal = {node: i for i, node in enumerate(root)}
    for kind, tag in GROUPS.items():
        for index, entry in enumerate(root.findall(tag)):
            source = candidate(sc.entries, entry.text)
            doc = sc.game_config[source]
            cuts = []
            for node in doc.findall('cut'):
                people = tuple(actor(person) for person in node.findall('character'))
                cuts.append(
                    Cut(
                        float(node.findtext('time')),
                        node.findtext('camera/file'),
                        node.findtext('camera/path'),
                        people,
                    )
                )
            result[kind, index] = Scene(
                ordinal[entry], entry.text, source, float(doc.findtext('time')), tuple(cuts)
            )
    return result


def match(paths, path):
    """Quotes are CAM tokens, not part of the XML path. Return block ordinal, never CAM index."""
    (i,) = [i for i, label in enumerate(paths) if label in (path, f'"{path}"')]
    return i


def selectors(c):
    fn = 0x5D4350
    look = 0x5D74D0
    instructions(
        c,
        {
            0x5D4419: 'cmp dword ptr [0x11b67f0], 1',
            0x5D4420: 'sete cl',
            0x5D443C: 'call 0x58e1d0',
            0x5D4449: 'je 0x5d5a57',
            0x5D0BC9: 'cmp dword ptr [0x11b67f0], 1',
            0x5D0BE3: 'call 0x58e1d0',
            0x58E303: 'push 0x1083198',
            0x58E34A: 'call 0xb30090',
            0x58E444: 'push 0x1083184',
            0x58E568: 'call 0xb30090',
            0x58E591: 'call 0x58e600',
            0x5D0D07: 'call 0x58dfc0',
            0x5D0D21: 'fstp dword ptr [eax + 0x20]',
            0x5D1D5A: 'fld dword ptr [eax + 0x20]',
            0x5D0E69: 'call 0x58dfc0',
            0x5D0E8D: 'call 0x5d1930',
            0x5D0E9C: 'call 0x5d1cc0',
            0x5D1169: 'call 0xb30090',
            0x5D1178: 'call 0xb95a50',
            0x5D128E: 'call 0x5d2240',
            0x5D1822: 'call 0x589a20',
            0x5D182D: 'mov byte ptr [ecx + 0x2c], al',
            0x5D74EF: 'cmp dword ptr [ebp - 0x214], 0xd',
            0x5D74F6: 'ja 0x5d75b2',
            0x5D7502: 'movzx edx, byte ptr [ecx + 0x5d75dc]',
            0x5D7509: 'jmp dword ptr [edx*4 + 0x5d75bc]',
            0x5D912B: 'call 0x5d9880',
            0x5D9199: 'call 0x5cfb90',
            0x5D91FF: 'call 0x5dadf0',
            0x5D922B: 'add eax, 0x10',
        },
    )
    witnesses(
        c,
        {
            325369: 'dword_11B67F0 == 1',
            323645: 'dword_11B67F0 == 1',
            323659: 'off_1086858',
            323668: 'sub_58DFC0',
            323669: 'v74 + 8) = v68',
            323783: 'sub_B95A50',
            323813: '(48,',
            323956: '+ 44',
            323995: 'return 0',
            288794: 'B30090',
            288831: '%sxml',
            288857: 'FSResource',
            322948: 'sub_5D1DF0',
            327865: 'v8[3]',
            327868: 'CScenePlayer::',
            327881: 'v8 + 4',
            996932: 'frame_count',
            996945: '"name"',
            996974: 'Str, Size',
        },
    )
    require(
        [string(c, p) for p in (0x5D43AE, 0x5D43D2, 0x5D1108)] == ['camera', 'SceneInfoList.bml', 'camera'],
        'camera literal pairs',
    )
    loads = sites(c, fn, 0x5D0B70)
    census(c, {0x5D0B70: loads})
    code = c.asm(fn)
    queries = [code[i - 1][0] for i, (_, op, arg) in enumerate(code) if (op, arg) == ('call', '0x47ef40')]
    selects = sites(c, fn, 0x47F450)
    inserts = sites(c, fn, 0x5DAB80)
    lines = [n for n in range(c.line[fn], c.stops[fn]) if 'sub_5D0B70(' in c.lines[n]]
    lookup = sites(c, look, 0x5D90F0)
    for k, q, sel, load, line, insert, get in zip(
        GROUPS, queries, selects, loads, lines, inserts, lookup, strict=True
    ):
        require(string(c, q, True) == 'root/' + GROUPS[k], f'scene list tag {k}')
        arm = c.u32(0x5D75BC + 4 * (c.u32(0x5D75DC + k) & 255))
        adds = [
            int(a.split(', ')[1], 0)
            for p, o, a in code
            if load < p < insert and o == 'add' and not a.startswith('esp,')
        ]
        (offset,) = adds
        require(
            arm < get and get - arm < 18 and q < sel < load and offset == 24 + 16 * list(GROUPS).index(k),
            'scene map arm',
        )
        instructions(c, {get - 3: f'add ecx, {offset:#x}'})
        yield (
            k,
            GROUPS[k],
            f'{q:X}',
            f'{sel:X}',
            f'{load:X}',
            line,
            f'{insert:X}',
            offset,
            f'{arm:X}',
            f'{get:X}',
        )


def fields(c, record):
    fn = 0x5D0B70
    queries = [
        'root/time',
        'root/cut',
        'time',
        'camera/file',
        'camera/path',
        'character',
        'index',
        'animation',
        'location',
        'rotation',
        'ball',
    ]
    code = c.asm(fn)
    # ball alone passes an 8-bit literal to 55CC10.
    pushes = [
        code[i - 1][0]
        for i, (_, op, arg) in enumerate(code)
        if op == 'call' and arg in ('0x47ef40', '0x55cc10')
    ]
    lines = [
        n for n in range(c.line[fn], c.stops[fn]) if 'sub_47EF40(' in c.lines[n] or 'sub_55CC10(' in c.lines[n]
    ]
    for key, pc, line in zip(queries, pushes, lines, strict=True):
        require(string(c, pc, key != 'ball') == key, f'scene query {key}')
        record('opening-fields', f'{fn:X}', f'{pc:X}', line, key)


def report(c, sc, record, check):
    fields(c, record)
    scenes = collect(sc)
    sizes = {src: (n, m) for src, n, m in sc.cameras}
    groups = Counter(k for k, i in scenes)
    files = Counter(v.source for v in scenes.values())
    require(list(groups.values()) == [11, 7, 15, 11, 2, 1, 1] and len(files) == 45, 'indexed camera scenes')
    intro = [
        '`5D4350` L325363–325861 用 `camera`、`SceneInfoList.bml` 逐組查 DOM。每組 i 從 0 起，不能用所有節點的合併序。',
        '`5D74D0` 兩段跳表回查同一個物件偏移，鍵是傳入的第二數。有效型別不表示序號已載成功。',
        *table(
            '型', 'root 下的標籤', '推字串', '載入 / C', '插入', '物件+', '查表臂 → 呼叫', '列', 'BML', '僅 XML'
        ),
    ]
    for sel in selectors(c):
        k, tag, q, _, load, line, insert, offset, arm, get = sel
        hits = sum(v.exact for (kind, _), v in scenes.items() if k == kind)
        counts = (groups[k], hits, groups[k] - hits)
        record('opening-groups', *sel, *counts)
        intro.append(row(k, tag, q, f'{load} / L{line}', insert, offset, f'{arm} → {get}', *counts))
    media = [
        '## 檔案、根時間與鏡頭路徑',
        '',
        '`5D0B70` L323645–323956 解析 root/time → +32（`5D1D50` 讀回）、cut/time、camera/file、path 和 character。此表只對照實檔，時間不由取樣數反推。',
        '以下 48 列各有一個 cut，起點皆 0。CAM 以 B95A50 的 name 比 path，保留有無引號和 block 順序；不是拿 index 當路徑號。`*` 表示命名差異。',
        *table('型:序', 'DOM', '包內對照（camera/）', '根秒', 'CAM', 'path / 塊序', '取樣數', '人', 'ball 真'),
    ]
    cams = set()
    bare = Counter()
    xml = 0
    for (kind, index), scene in scenes.items():
        src = scene.source
        require(
            len(scene.cuts) == 1 and scene.cuts[0].time == 0 and sc.camera_inverted[src], f'scene shape {src}'
        )
        xml += not scene.exact
        record(
            'opening-scenes',
            kind,
            index,
            scene.dom,
            GROUPS[kind],
            scene.declared,
            'BML' if scene.exact else 'XML',
            src,
            1,
            sc.digests[src],
            scene.seconds,
            len(scene.cuts),
            sum(len(cut.actors) for cut in scene.cuts),
        )
        for j, cut in enumerate(scene.cuts):
            cam = 'camera/' + cut.file.lower()
            cams.add(cam)
            paths = sc.camera_paths[cam]
            block = match(paths, cut.path)
            n, m = sizes[cam]
            require(m == len(paths), 'CAM paths')
            bare[paths[block] == cut.path] += 1
            counts = (len(cut.actors), sum(p.ball for p in cut.actors))
            record(
                'opening-camera',
                kind,
                index,
                j,
                cut.time,
                cut.file,
                cam,
                cut.path,
                block,
                paths[block],
                m,
                n,
                scene.seconds,
                *counts,
            )
            media.append(
                row(
                    f'{kind}:{index}',
                    scene.dom,
                    src[7:] + ('' if scene.exact else ' *'),
                    f'{scene.seconds:g}',
                    cut.file,
                    f'{cut.path} / {block} of {m}',
                    n,
                    *counts,
                )
            )
    require((xml, len(cams), bare[True]) == (9, 36, 2), 'scene pack coverage')
    bounds = [
        '## 不能把同 stem 當自動換檔',
        '',
        f'{len(scenes)} 列對到 {len(files)} 個不同場景候選、{len(cams)} 個 CAM。有 {bare[True]} 列的 CAM 名沒有引號。回查清單要求的檔名，39 列逐名命中，另 9 列只有同 stem `.xml`，內容也要逐 byte 反相才是 XML。',
        '`58E1D0` 的兩臂由呼叫者 `11B67F0 == 1` 選擇。真：原名開包再 `58E600`；假：改尾 `xml` 並另組 `FSResource` 路徑（L288792–288880）。兩級讀取都看旗，不能在 BML 失敗時自動改走另一臂。',
        '載入返回值不直接守住後面的插入；`5D90F0` L327863–327881 缺鍵還能建物件。`5CFB90` L322943–322949 沒看到給 +32 的明確時間常數。因此缺檔不代成零秒，也不當成這個序號不存在。',
        '用 `opening-groups`、`opening-fields`、`opening-scenes`、`opening-camera` 重查。下一步：[角色](opening-cast.md) · [7018 與排程](opening-selection.md)。',
    ]
    document('scenes', 'SceneInfoList 的七個索引與鏡頭實檔', [intro, media, bounds], check)
    return scenes
