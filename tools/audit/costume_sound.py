"""Static projections from two event atoms, a group and a face to candidate album keys and loose files."""

from collections import Counter
from itertools import product
from typing import NamedTuple

import appearances
import audio
import costumes
import previews
import voice_sites as vs
import wardrobe
from channels import csv
from client import instructions, publish, require, row, table

TABLES = {
    'sound-sites': 'event arm begin call Cline buildLine literal nearbyKey nodes first last',
    'sound-faces': 'event face name group album nodes first last targetsOfLast INGAMESOUND',
    'sound-tests': 'event cfgByte group charType nameIfFound codeIf6A9630 arm call album nodes last',
    'sound-cases': 'key event charType face groupIfScan arm call album nodes last',
}


class Pick(NamedTuple):
    arm: str
    key: str


def special(group, who):
    """Decode the group; arm 7 is also the non-1..5 type exit from 6."""
    if group == 6:
        if who in (1, 2, 3):
            return '6a'
        if who in (4, 5):
            return '6b'
        return '7'
    return str(group) if group in (2, 4, 5, 7, 8, 9, 10) else None


def number(group, who):
    """6A9630's *write* for the same two integers. Not an intermediate result in 91B7D0."""
    return {'2': 102, '4': 201, '5': 202, '6a': 201, '6b': 202, '7': 301, '8': 301, '9': 501, '10': 401}.get(
        special(group, who)
    )


def choose(event, byte, group, who, name):
    """name=None means the face lookup failed. Neither a missing album nor a missing track retries here."""
    if byte == 1:
        arm = special(group, who)
        if arm:
            return Pick(arm, vs.literal(event, arm))
        if name is not None:
            require(name and name.isascii(), 'examples require a nonempty ASCII face name')
            stem = name.lower()
            target, extra = vs.DECOR.get(group, (None, ''))
            return Pick('face', stem + (extra if stem == target else '') + vs.suffix(event))
    arm = 'A' if who in (1, 2) else 'B' if who == 3 else 'C'
    return Pick(arm, vs.literal(event, arm))


def album_path(c):
    # Distinguish replace-on-registration from a fallback-on-playback hypothesis.
    wardrobe.pushes(c, {0x55C15E: 'sound.bml', 0x55C163: 'sound', 0x55C6C2: 'sound\\'})
    wardrobe.pushes(c, {0x55C1D8: './root/sound', 0x55C2F4: './@album', 0x55C542: './file'}, wide=True)
    instructions(
        c,
        {
            0x55C285: 'mov dword ptr [ebp - 0x23c], 0',
            0x55C297: 'add edx, 1',
            0x55C29A: 'mov dword ptr [ebp - 0x23c], edx',
            0x55C2A6: 'cmp eax, dword ptr [ebp - 0x54]',
            0x55C2A9: 'jge 0x55c885',
            0x55C2CE: 'mov edx, dword ptr [ebp - 0x23c]',
            0x55C2D4: 'push edx',
            0x55C2E2: 'call 0x47f630',
            0x55C5D1: 'lea ecx, [ebp - 0x24c]',
            0x55C5D7: 'call 0x561720',
            0x55C5E0: 'mov dword ptr [ebp - 0x268], 0',
            0x55C5F2: 'add edx, 1',
            0x55C5F5: 'mov dword ptr [ebp - 0x268], edx',
            0x55C601: 'cmp eax, dword ptr [ebp - 0x25c]',
            0x55C607: 'jge 0x55c7c1',
            0x55C62C: 'mov edx, dword ptr [ebp - 0x268]',
            0x55C632: 'push edx',
            0x55C640: 'call 0x47f630',
            0x55C729: 'call dword ptr [0x106d9a0]',
            0x55C72F: 'mov dword ptr [ebp - 0x284], eax',
            0x55C75E: 'add ecx, 0x1f4',
            0x55C764: 'call 0x5624f0',
            0x55C769: 'mov ecx, dword ptr [ebp - 0x284]',
            0x55C76F: 'mov dword ptr [eax], ecx',
            0x55C784: 'lea ecx, [ebp - 0x24c]',
            0x55C78A: 'call 0x5619e0',
            0x55C7BC: 'jmp 0x55c5ec',
            0x55C7FA: 'lea ecx, [ebp - 0x24c]',
            0x55C800: 'push ecx',
            0x55C801: 'lea edx, [ebp - 0x48]',
            0x55C804: 'push edx',
            0x55C80B: 'add ecx, 0x20',
            0x55C80E: 'call 0x561a20',
            0x55C813: 'mov ecx, eax',
            0x55C815: 'call 0x561930',
            0x55C880: 'jmp 0x55c291',
            0x561A5B: 'call 0x5638c0',
            0x563928: 'call 0x562c00',
            0x563931: 'setl cl',
            0x563939: 'je 0x563946',
            0x56393E: 'mov ecx, dword ptr [eax + 8]',
            0x563949: 'mov dword ptr [ebp - 4], edx',
            0x56394F: 'mov ecx, dword ptr [eax]',
            0x562C76: 'call 0xfe0ee0',
            0x562C92: 'cmp edx, dword ptr [ebp + 0x14]',
            0x561ABE: 'call 0x562c00',
            0x561AC7: 'setl cl',
            0x561ACF: 'je 0x561b8c',
            0x561B47: 'call 0x566980',
            0x561B8F: 'add eax, 0x28',
            0x56193F: 'je 0x5619d0',
            0x561984: 'call 0x563690',
            0x5619CB: 'call 0x569b10',
            0x5636B9: 'mov dword ptr [eax], edx',
            0x5636C5: 'mov dword ptr [ecx + 4], eax',
            0x5636CB: 'mov dword ptr [ecx + 4], 0',
            0x569B53: 'mov dword ptr [ebp + 0xc], edx',
            0x569B75: 'add ecx, 8',
            0x569B80: 'call 0x562de0',
            0x561A08: 'call 0x562de0',
            0x5602AE: 'movzx ecx, byte ptr [eax + 0x230]',
            0x5602B7: 'je 0x56058d',
            0x5602F0: 'add ecx, 0x20',
            0x5602F3: 'call 0x561e00',
            0x561E10: 'call 0x5638c0',
            0x561E8E: 'call 0x562c00',
            0x560308: 'call 0x5635b0',
            0x56031C: 'je 0x56058d',
            0x56032F: 'call 0x561bb0',
            0x561BEB: 'call 0x5638c0',
            0x561D3C: 'add eax, 0x28',
            0x560338: 'call 0x561780',
            0x561872: 'call 0x569b10',
            0x56034A: 'cmp dword ptr [ebp - 0xd8], 0',
            0x560351: 'jne 0x56038a',
            0x56038A: 'cmp dword ptr [ebp + 0x24], 0',
            0x56038E: 'jne 0x5603a9',
            0x560390: 'mov edx, dword ptr [ebp - 0x3c]',
            0x560393: 'mov dword ptr [ebp - 0xdc], edx',
            0x560399: 'call 0xaeaa00',
            0x5603A0: 'div dword ptr [ebp - 0xdc]',
            0x5603A6: 'mov dword ptr [ebp + 0x24], edx',
            0x560484: 'add ecx, 0x1f4',
            0x56048A: 'call 0x5627a0',
            0x560506: 'call dword ptr [0x106d97c]',
            0x56052A: 'call dword ptr [0x106d974]',
            0x560530: 'cmp dword ptr [ebp - 0x4c], 0',
        },
    )
    require(
        not any(op.startswith('j') for pc, op, _ in c.asm(0x5597A0) if 0x55C729 < pc < 0x55C78A),
        'conditional track append',
    )


class Evidence(NamedTuple):
    nodes: str = ''
    first: str = '無同鍵'
    last: str = '無同鍵'
    targets: str = ''

    def short(self):
        if not self.nodes:
            return self.last
        if ',' in self.nodes:
            return f'{self.nodes} {self.first}→{self.last}'
        return f'{self.nodes} {self.last}'


def evidence(refs, files):
    nodes, positions = audio.album_index(refs)
    status = {i: audio.coverage(row, files) for i, row in nodes.items()}
    return {
        key: Evidence(csv(index), status[index[0]], status[index[-1]], csv(t.target for t in nodes[index[-1]]))
        for key, index in positions.items()
    }


def event_rows(idx):
    events = Counter()
    names = set()
    trailing = []
    for clips in idx.clips.values():
        for clip in clips:
            for i, e in enumerate(clip.events):
                if e.name in vs.EVENTS:
                    events[clip.source, e.name] += 1
                    names.add((e.name, clip.name))
                elif e.name.strip() in vs.EVENTS:
                    trailing.append((clip.source, clip.index, i, e.name))
    require(
        trailing == [('sap_f8/c_female_1.sap', k, j, 'SnGroaning ') for k, j in ((11, 2), (11, 3), (12, 1))],
        'extra space in event',
    )
    counts = Counter(event for event, _ in names)
    numbers = [sum(n for (_, ev), n in events.items() if ev == event) for event in vs.EVENTS]
    require(numbers == [71, 12] and [counts[k] for k in vs.EVENTS] == [35, 7], 'SAP sound projection')
    return [row(source, *(events[source, k] for k in vs.EVENTS)) for source in sorted({s for s, _ in events})]


def site_rows(c, sc, albums, sites, record):
    near = {line: key for line, _, key in sc.album_calls if c.fn(line) == 0x91B7D0}
    require(len(near) == 25 and {x.line for x in sites.values()} == near.keys(), 'C and PE audio call coverage')
    for s in sites.values():
        k = near[s.line]
        require(
            k == s.key or s.key == 'mv1_groaning' and not k or s.key == 'mv2_groaning' and k == 'gv1_groaning',
            f'L{s.line}: literal comparison',
        )
        info = albums.get(s.key, Evidence())
        record(
            'sound-sites',
            s.event,
            s.arm,
            f'{s.start:X}',
            f'{s.call:X}',
            s.line,
            s.key_line,
            s.key,
            k,
            info.nodes,
            info.first if s.key else '',
            info.last if s.key else '',
        )

    def cells(event, arm):
        s = sites[event, arm]
        seen = albums.get(s.key, Evidence()).short() if s.key else '看 FaceID'
        return f'{s.call:X}', s.key or '動態', seen

    return [row(arm, *cells(vs.EVENTS[0], arm), *cells(vs.EVENTS[1], arm)) for arm in vs.BRANCHES]


def face_rows(names, options, albums, record):
    display = []
    for event in vs.EVENTS:
        outcomes = Counter()
        for face, name in sorted(names.items()):
            cases = [0] + [n for n, (k, _) in vs.DECOR.items() if k == name.lower()]
            for group in cases:
                # type unused after the face lookup succeeds; not a claim about feasible face/type pairs.
                arm, key = choose(event, 1, group, 0, name)
                info = albums.get(key, Evidence())
                require(arm == 'face', 'requested dynamic arm')
                option = options[face]['INGAMESOUND']
                if not group:
                    outcomes[option, info.last] += 1
                record('sound-faces', event, face, name, group, key, *info, option)
                if face in (9, 27, 28, 29, 35, 44, 121):
                    display.append(row(event, face, group, key, info.short()))
        require(
            outcomes == {(0, '全中'): 50, (0, '全缺'): 5, (0, '無同鍵'): 30, (1, '全缺'): 14, (1, '無同鍵'): 5},
            f'{event}: face projection vs option',
        )
    return display


def exercises(sc, shop, names, albums, sites, record):
    hit = set()
    for event, flag, k, t, name in product(vs.EVENTS, (0, 1, 2), range(18), range(7), (None, 'GARCIA')):
        arm, key = choose(event, flag, k, t, name)
        site = sites[event, arm]
        hit.add((event, arm))
        info = albums.get(key, Evidence())
        require(not site.key or site.key == key, 'literal arm')
        record(
            'sound-tests',
            event,
            flag,
            k,
            t,
            name,
            number(k, t),
            arm,
            f'{site.call:X}',
            key,
            info.nodes,
            info.last,
        )
    require(hit == sites.keys(), 'not all voice arms exercised')
    totals = Counter()
    for p in appearances.roster(sc.game_config):
        group = costumes.classify(p.codes).group
        for event in vs.EVENTS:
            arm, key = choose(event, 1, group, p.who, names.get(p.face))
            info = albums.get(key, Evidence())
            totals[p.key[0], event, arm] += 1
            require(info.last == '全中', f'{p.key}: candidate album')
            record(
                'sound-cases',
                p.key,
                event,
                p.who,
                p.face,
                group,
                arm,
                f'{sites[event, arm].call:X}',
                key,
                info.nodes,
                info.last,
            )
    require(totals.total() == 404, 'two events per appearance')
    samples = []
    for face, t, codes in [
        (27, 3, (2115301,)),
        (28, 5, (2115591,)),
        (29, 5, (2115651,)),
        (27, 3, (2111671, 2212281)),
        (27, 3, (2111671, 2212281, 2115301)),
    ]:
        group = costumes.classify(codes).group
        p = appearances.Profile('', '', None, '', t, face, codes)
        parts = tuple(x for _, _, x in appearances.choices(sc, shop, p, costumes.base(face, 0)))
        require(all(x.state == '單支' for x in parts), 'voice example choices')
        keys = [choose(event, 1, group, t, names[face]).key for event in vs.EVENTS]
        samples.append(row(f'{face}/{t}', csv(codes), csv(x.channel for x in parts[1:]), group, *keys))
    return [
        row(tag, event, *(totals[tag, event, arm] for arm in ('face', 'A', 'B', 'C')))
        for tag in 'ETM'
        for event in vs.EVENTS
    ], samples


def report(c, sc, idx, shop, record, check):
    cfg = vs.config(c)
    vs.player(c)
    vs.other_uses(c)
    vs.atoms(c)
    album_path(c)
    names, options = previews.face_settings(sc)
    sites = {(s.event, s.arm): s for s in vs.sites(c)}
    albums = evidence(audio.references(sc), sc.audio_files)
    require(
        len(names) == len(set(names.values())) == 104 and len(albums) == 903 and len(sc.audio_files) == 1651,
        'sound files and faces',
    )
    summary, samples = exercises(sc, shop, names, albums, sites, record)
    out = [
        '# 從套裝組號到音效鍵：SnYell 與 SnGroaning',
        '',
        '[判讀](../appearance.md) · [套裝計數](costumes.md) · [逐人試算](appearances.md) · [事件](timelines.md) · [聲音節點對照](audio.md)',
        '',
        '## 事件文字與兩個物件',
        '',
        '`91B7D0` L699247–699254、699771–700658。先要求接收者 G 的 +7008 為 0、第一個顯式引數等於 `11ED7B0` 所存值。以 `91B84D` 取得的事件值比 `B323E0` 登錄結果（`91CBA6 / 91D689`）；`B32410 → B32BC0` 用 `strcmp`。SAP 只查逐字名，不推論每一筆都會傳到這裡。',
        *table('檔案', 'SnYell', 'SnGroaning'),
        *event_rows(idx),
        '',
        '共 71、12 次，分別涉及 35、7 種片段名。另有 **3 次尾隨空格** `SnGroaning␠`，在 `sap_f8/c_female_1.sap` 的片段/事件序號 11/2、11/3、12/1，未算入。可用 `events.tsv` 檢視原字串。',
        '',
        '- 用 [Game 的名單 R 與場上紀錄 P](../gameplay.md) 對位：`A12B14/17` 複製 R+28 → P+4。`P+40` 指球員 F、F+1256 可指回 P。`A12E8C–9D → 917350` 用 P+44 的物件 G 作接收端，把 F 存到 **G+6868**。`90C5B0` 讀 G+1812 的 type，`540620` 卻讀 **F+2408** 的組號。',
        '- R+720 若有舊角色，可取其 +1828 存 F+2408（L745854、750490、816871，例 `A12D06/21`）。沒有時另建物件以清單算 `90D4D0`，見 `97DA41/4F`、`98909B/A9`、`A12D92/A0`。這不是 +1824 的 d 檔尾數，也未從這個組號推出任何能力加成。',
        f'- 經虛表 +92 取得物件的 byte +4793，**等於 1** 才試套裝與角色名。`598B32/52`、`7281A4/CA` 給 `5AA590` 的是 `game.cfg`；`5AA710` 先寫 1，`5ABD86` 查 `root/notspecialvoice`，若有節點經 `589A20` 轉布林，`5ABE7A` 再寫。這份 GB2312 XML 的文字為 `{cfg}`。存檔方 L307997、308876–308898、310417 也用這個鍵。以比較方向為準，不從 not 字首倒推；不保證當時設定值。',
        '',
        '## 一次只選一條路',
        '',
        '1. 設定為 1：`91CC41 / 91D730` 取組號，減 2 後無號比較 14，再跳 `91E280 / 91E2BC` 兩份各 15 格的表。組 2、4、5、7、8、9、10 直取同號臂；6 依 type 1…3 走 6a，4…5 走 6b，其他落入 7。**9 跳 wan、10 跳 nyan**，和區塊排列相反。',
        '2. 未選定才查臉。組 14、15、16 只各設一旗；其他無直選的值也走 `face` 查找。經 F+1256 找 P+4，`91D0B2 / 91DBDD → B13C70` 在管理器 +20 找鍵。`B10550 → B11540` L933094–933192 用 `specialcharacter_info/CharacterString.bml` 的 FaceID、CharacterName 填同一位置。對照已載入且未變動的情況。',
        '3. 名稱查到就按 `69C060` 將 ASCII A…Z 轉小寫。組號與名稱要**同時**相合才在名字後接字：14 garcia→mask、15 lisa→cabesa、16 coco→headphones，再接 `_yell` 或 `_groaning`。格式字面如 `91D1D9` 的 `%smask_yell` 和 `91DE37` 的 `%scabesa_groaning`。',
        '4. 設定不是 1，或前兩條路都沒有選鍵，才用預設：A 為 type 1/2，B 為 3，C 為其餘。**查到名字卻沒有同鍵，不是沒查到名字。** 直選或動態路徑呼叫 `560270` 後就設已處理 byte，不以播放成功為條件。',
        '',
        '### 對照 `560270` 的實體呼叫',
        '',
        '右側是逐字比對 sound.bml 的節點序號與該節點列出的散檔覆蓋。多節點列首→末；「全缺」不等於「無同鍵」。保留大寫 `G`。',
        *table('臂', 'Yell VA', 'album', '節點與路徑', 'Groan VA', 'album', '節點與路徑'),
        *site_rows(c, sc, albums, sites, record),
        '',
        '**26 點、25 個 C 呼叫起行。** L700619 的 `mv1_groaning` 用 `423B80` 而非 `42FF80`。L700643、700652 的 `mv2_groaning` 和 `gv1_groaning` 共用 L700658，PE 卻各有 `91E1B8` 和 `91E213`。`sound-sites.tsv` 並列本次逐臂和 [原六行法](../asset-loading.md) 的 nearbyKey，沒有改舊表。',
        '',
        '## 同一件物品，圖層與聲音不是同一個欄位',
        '',
        '自組輸入：驗這些 type 的 BML 分支、列檔內 channel（不含基底），假定 `90D4D0` 新算且值寫到 F+2408，+4793 為 1。末例試兩個組同時符合，並非搭配許可。',
        *table('臉/type', '物品碼', '檔內值', '組', 'SnYell', 'SnGroaning'),
        *samples,
        '',
        '動態拼名：104 個臉各以組 0 試兩個事件，**每個事件** 50 個末清單全中、19 個有鍵全缺、35 個無同鍵。另列三個加字條件，詳 `sound-faces.tsv`。只做名稱代換，不以模型、可選狀態或 CharacterOption 代替 +4793 的測試。',
        *table('事件', 'FaceID', '組', '候選鍵', '節點與路徑'),
        *face_rows(names, options, albums, record),
        '',
        '對照 [CharacterOption 的選值 2](previews.md#b13df0-選項查找)：原名 85 筆 `INGAMESOUND=0` 中每事件全中 50、全缺 5、無同鍵 30；19 筆值為 1 的對應數是 0、14、5。這兩個跳表至預設臂之間未見直接呼叫 `B13DF0`。不能把表裡的 0 當成「不取該角色名」，也沒有排除其他路徑使用該選項。',
        '',
        '### 回到單人名單',
        '',
        '沿 [出場鍵](appearances.md) 的 202 列，各給兩個事件。假定重新計組、+4793 為 1、名表完整。`sound-cases.tsv` 共 404 次選鍵，這組的末清單皆全中；只是假設觸發事件後可能問哪一鍵，沒有用 SAP 出現次數乘上人物數。',
        *table('來源', '事件', 'face', 'A', 'B', 'C'),
        *summary,
        '',
        '## 登錄和播放是兩件事',
        '',
        '- `55C285–880` 按 sound 節點走訪，內圈 `55C5E0–7BC` 依 file 順序，沒有按 track 排。`55C729` 的載入結果寫到路徑表 +500；至 `55C78A` 把路徑放進暫存清單之間沒有跳躍指令。`55C80E → 561A20` 在 +32 查 album：`5638C0 / 562C00` 逐 byte 比到較短長度，再比長度。相等由 `561ACF` 跨過插入，回傳節點 +40。`55C815 → 561930` 非自身賦值先 `563690` 清空再 `569B10` 逐項接尾。因此若按檔內順序完成登錄，同鍵是**末清單取代前清單**，不是合併或保留先載到的檔。',
        '- `5602AE` 還看另一個開關，再經 `561E00` 查鍵。這 26 點都先推兩個 0；有鍵且非空時 `56038A–3A6` 以取餘結果選步數，再問 +500。`560506/52A` 的播放、音量呼叫在 `560530` 的零值比較**之前**，不能用這個比較證明已成功。`usb_yell` 的 292 指 `usb_yell_01.wav`，611 指 `.mp3`；`usb_groaning` 的 288、607 也如此。兩對散檔都只見 `.wav`（PCM），沒有從未見的 `.mp3` 自動換回 `.wav` 的證據。',
        '- 另外五個讀組號的點不在這兩段：`6974D0` L414362–414437、`93DE10` L715631–715701 各有兩點，另分 14…16 旗，`69814A / 93E88A → 6A9630` 的第二值來自解參照記錄 +36 的指標。`941AC0` L717913–718111 另有 `94230C` 的表，後段有 `_passme`。只比較分流，不把其他事件的播放行為套來。',
        '- `sound-tests.tsv`：兩事件 × 設定 0/1/2 × 組 0…17 × type 0…6 × 查無／GARCIA，共 1,512 例。`codeIf6A9630` 是**若把同兩數另交該函式**的寫值（空為不寫）：2→102，4/5→201/202，6 依上面分法寫 201/202/301，7/8→301，9→501，10→401；不是 `91B7D0` 的中間值。',
    ]
    publish('costume-sound.md', out, check)
