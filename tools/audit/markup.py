"""Isolated, build-specific counterfactuals for the four markup failures.

Inputs are decoded copies from the normal PAK pass. Never add them to the
catalog, ordinary reference graph, animation counts or extracted files.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from hashlib import sha256

from client import publish, require, row, table
from formats import Cursor, animation_main, animation_tail

FACE = 'item120/c116.bml'
EMPTY_NAME = bytes.fromhex('6930bbe8c1a6b1ddc1f62e626d6c')
EMPTY = 'item32/' + EMPTY_NAME.decode('ascii', 'backslashreplace')
ITEM = 'item50/i2216173.bml'
WINDOW = 'sap8/window.bml'
SAP = 'sap8/c_common_3.sap'
SIBLINGS = ('item50/i2216171.bml', 'item50/i2216172.bml')
EXCEPTIONS = {FACE, EMPTY, ITEM, WINDOW}
WITNESSES = EXCEPTIONS | {SAP, *SIBLINGS}


def item_probe(data):
    """Test two specific editing hypotheses, never a general XML fallback."""
    face, item = data[FACE], data[ITEM]
    require(face[:15] == b'dalone="no"?>\r\n' and face[15:].startswith(b'<root>'), 'c116 prefix')
    require(item[1019:1026] == b'<objet>' and item.count(b'<objet>') == 1, '2216173 tag')
    trial = item[:1024] + b'c' + item[1024:]
    for src in SIBLINGS:
        texture = src.split('/')[1].replace('.bml', '.png').encode()
        require(
            data[src].count(texture) == 5 and data[src].replace(texture, b'i2216173.png') == trial,
            f'2216173 not corroborated by {src}',
        )
    return {FACE: face[15:], ITEM: trial}


def fragment(sap, window):
    """Compare at the observed skeleton offsets, without manufacturing a SAMF header."""
    original, probe = Cursor(sap), Cursor(window)
    require(original.take(8) == b'SAMF\2\0\0\0', 'comparison SAP header')
    original.skip(65 + 8)
    require(probe.take(40) == bytes(40), 'window prefix')
    bones, clips, blocks = animation_main(original)
    original.end()
    require((bones, clips, blocks) == animation_main(probe), 'window clip, event or key disagreement')
    start = probe.pos
    tail = animation_tail(probe, bones, clips, allow_differences=True)
    differences = [
        (i, *clip[2:], *counts)
        for i, (clip, counts) in enumerate(zip(clips, tail, strict=True))
        if clip[2:] != counts
    ]
    return bones, clips, start, tail, differences


def tree_key(node, shape_only=False):
    """Preserve child order, ignore attribute order. Not an XML canonicalizer."""
    values = () if shape_only else ((node.text or '').strip(), (node.tail or '').strip())
    attributes = tuple(sorted(node.keys() if shape_only else node.items()))
    return node.tag, attributes, values, tuple(tree_key(ch, shape_only) for ch in node)


def stage_controls(sc):
    """Test the observed 41-byte displacement against independent same-pack pairs."""
    bases = sorted(k[:-4] for k in sc.entries if k.endswith('.xml') and k[:-3] + 'bml' in sc.entries)
    stats = defaultdict(Counter)
    groups = ('只換行', '略 41 再換行', '另有樹相符', '值不同', '結構不同')
    for base in bases:
        require(
            base + '.xml' in sc.stage_markup and base + '.bml' in sc.stage_markup, f'unreviewed pair: {base}'
        )
        xml, a = sc.stage_markup[base + '.xml']
        bml, b = sc.stage_markup[base + '.bml']
        require(xml != bml and xml[41:] != bml, f'new exact pair: {base}')
        if xml.replace(b'\r\n', b'\n') == bml:
            kind = groups[0]
        elif xml[41:].replace(b'\r\n', b'\n') == bml:
            kind = groups[1]
        elif tree_key(a) == tree_key(b):
            kind = groups[2]
        elif tree_key(a, True) == tree_key(b, True):
            kind = groups[3]
        else:
            kind = groups[4]
        stats[base.split('/')[1]][kind] += 1
    out = [
        '',
        '## 對照：相同包、相同主檔名的 XML 與 BML',
        '',
        f'共 {len(bases)} 對，均在 {len({base.split("/")[0] for base in bases})} 個 stage 包中。按各自規則取反後，沒有任何一對完全相同，或僅略過 XML 的前 41 B 就相同。',
        '欄位從左到右依第一個命中者分類。前兩欄只將 XML 的 CRLF 轉成 LF；第二欄在轉換前先略過 41 B。這是對齊假設，不是一般解析規則。',
        '另有樹相符：ElementTree 中子節點順序、標籤、屬性及值、去頭尾空白的 text 與 tail 一致。值不同：標籤與屬性名結構相符但值有差。未判斷載入優先序。',
    ] + table('主檔名', '對數', *groups)
    for key, totals in sorted(stats.items()) + [('合計', sum(stats.values(), Counter()))]:
        out.append(row(key, sum(totals.values()), *(totals[g] for g in groups)))
    return out


def report(sc, check):
    require(sc.bad.keys() == EXCEPTIONS and sc.witnesses.keys() == WITNESSES, 'unexpected markup exceptions')
    data = {src: payload for src, (_, payload) in sc.witnesses.items()}
    require(not data[EMPTY] and sc.content[sha256(b'').hexdigest()] == 1, 'empty PAK entries')
    require(
        not (EXCEPTIONS & sc.items.keys()) and not any(src in EXCEPTIONS for src, _, _ in sc.refs),
        'trial data entered ordinary index',
    )
    out = [
        '# 四個標記例外：原樣診斷與隔離試讀',
        '',
        '[資源筆記](../assets.md) · [原始統計](references.md) · [PAK 指紋](packs.md)',
        '',
        '這四筆仍算**未解析**。PAK 位移從原包開頭算，其餘位置從項目內容的第 0 byte 算；逐 byte 取反不改變位置。',
        '下列試讀只用記憶體副本，不改原包、不寫入一般物品、參照或動畫索引，也不推認客戶端會這樣讀。',
    ] + table('來源', 'PAK offset', 'bytes', '原始診斷')
    for src in sorted(EXCEPTIONS):
        out.append(row(f'`{src}`', sc.witnesses[src][0], *sc.bad[src]))
    out += [
        '',
        '## 空項目與兩個 XML 試讀假設',
        '',
        f'`item32` 的原名 hex `{EMPTY_NAME.hex()}`（不含 NUL）。這是 {len(sc.entries):,} 個項目中唯一長度為 0 的項目；沒有可試讀的欄位，不是純數字物品 ID。',
        '',
        '1. `c116.bml`：只略過開頭 `dalone="no"?>` 和 CRLF（15 B），不猜宣告的原始編碼。',
        '2. `i2216173.bml`：開標籤 `<objet>` 從 +1019 開始，試在 +1024 插入 `c`。以同包 `i2216171`、`i2216172` 分別只替換各 5 次 PNG 檔名，兩份都與試讀版逐 byte 相同。',
    ] + table('來源', '試讀 bytes', 'channel', '角色 type', 'object', '引用次數', '不同目標', '命中次數')
    candidates = []
    for src, payload in item_probe(data).items():
        require(b'<!DOCTYPE' not in payload.upper(), 'unexpected probe DTD')
        root = ET.fromstring(payload.decode('ascii'))
        types = ','.join(t.attrib['type'] for t in root.findall('character'))
        paths = Counter(
            (t.tag, t.text.strip().replace('\\', '/').lower())
            for t in root.iter()
            if t.tag in ('mesh', 'texture')
        )
        hits = sum(n for (_, dest), n in paths.items() if dest in sc.entries)
        out.append(
            row(
                src,
                len(payload),
                root.findtext('channel'),
                types,
                len(root.findall('character/object')),
                sum(paths.values()),
                len(paths),
                hits,
            )
        )
        for (tag, dest), n in sorted(paths.items()):
            candidates.append(row(src, tag, f'`{dest}`', n, '✓' if dest in sc.entries else '–'))
    out += table('假設來源', '元素', '候選路徑', '次數', '原包有檔') + candidates

    bones, clips, start, tail, differences = fragment(data[SAP], data[WINDOW])
    require([d[0] for d in differences] == [50, 52], 'window tail exceptions')
    out += [
        '',
        '## sap8/window.bml：比對同包動畫，不以檔名猜內容',
        '',
        f'取反後前 40 B 是 00，沒有 SAMF 檔頭。從 +40 依骨架格式試讀，對照 `{SAP}` 的 +81（差 41 B）。',
        f'兩邊骨數同為 {bones}；逐段核對 {len(clips)} 個首名、{sum(c[1] for c in clips):,} 個事件（4 B 與 NUL 前名）、{sum(c[2] for c in clips):,} 軌的計數和全部 {sum(c[3] for c in clips):,} 個 32 B 鍵的原始 bytes，全部相符。',
        '未比較其他片段欄位、骨架內容或名稱填充，不是整檔相同，也不能證明檔頭曾被截去。',
        '',
        f'同包 SAP 此處已 EOF；本項 +{start:,} 後還有 {len(data[WINDOW]) - start:,} B。依額外尾段結構驗到第二骨架、等骨數的 A(6)、{len(tail)} 段、{sum(n for n, _ in tail):,} 軌、{sum(k for _, k in tail):,} 個 52 B 鍵、28 個 00 與 EOF。',
        '僅下列段落的（軌數、鍵總數）與前段不符。正式 `.sap` 讀取仍要求逐段一致；本項不加入 310 份 SAP 或其中 17 份有尾段者。',
    ] + table('段號（0 起）', '前段軌', '前段鍵', '尾段軌', '尾段鍵')
    out.extend(row(*d) for d in differences)
    out += stage_controls(sc)
    publish('markup.md', out, check)
