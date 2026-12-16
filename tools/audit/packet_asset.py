"""Packet x asset-catalog cross reference.

Joins the asset-domain text keys (T_* keys carrying ITEM/SHOP/SKILL/CARD/
CLUB/COSTUME/TOUR words, correlated to message IDs by packet-text.md's
same-function method) with legacy header names and the headers'
asset-typed struct fields (iItemCode family). Output:
docs/generated/packet-asset.md

Method caveats (copied from packet-text.md): same-function co-occurrence
is a clue, not identity — a domain key on a code does not prove the code
IS about that domain. Double-confirmed rows (domain word also in the
legacy name) are the strong bindings.

Usage: python3 packet_asset.py [--check]
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

import packet_semantics as ps

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / 'docs' / 'generated'
OUT = GEN / 'packet-asset.md'

DOMAINS = ('ITEM', 'SKILL', 'SHOP', 'CARD', 'COSTUME', 'CLUB', 'TOUR')
FIELD_RE = re.compile(
    r'\b\w+\s+(i\w*(?:Item|Skill|Card|Contents|Club)\w*)\s*(\[[^\]]+\])?;')


def asset_keys() -> dict[str, set[int]]:
    keys: dict[str, set[int]] = defaultdict(set)
    for line in (GEN / 'packet-text.md').read_text(
            encoding='utf-8').splitlines():
        m = re.match(r'\| (\d+) \| (送|收) \| [^|]+\| [^|]+\| (T_[A-Z0-9_]+) \|',
                     line)
        if m:
            keys[m.group(3)].add(int(m.group(1)))
    return keys


def code_domains(keys: dict[str, set[int]]) -> dict[int, set[str]]:
    out: dict[int, set[str]] = defaultdict(set)
    for k, ids in keys.items():
        for w in DOMAINS:
            if w in k:
                for i in ids:
                    out[i].add(w)
    return out


def asset_fields() -> dict[str, list[tuple[str, int]]]:
    out: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for f in ps.HEADERS:
        text = (ROOT / 'old_sourcefile' / f).read_text(
            encoding='utf-8', errors='replace')
        for i, line in enumerate(text.splitlines(), 1):
            s = line.strip()
            if s.startswith('//'):
                continue
            m = FIELD_RE.search(s)
            if m:
                out[m.group(1)].append((f, i))
    return out


def build() -> str:
    keys = asset_keys()
    doms = code_domains(keys)
    fields = asset_fields()
    nm = ps.names()
    md = [
        '# Packet × Asset 目錄交叉',
        '',
        ('[語意統合](packet-semantics.md) · [文案交集](packet-text.md) · '
         '[用戶端目錄](catalog.md) · [技能庫](skill-bag.md) · [總樞紐](../packet.md)'),
        '',
        (f'資產域文字鍵（鍵名含 {"／".join(DOMAINS)}）共 '
         f'{sum(1 for k in keys if any(w in k for w in DOMAINS))} 種、'
         f'綁定 {len(doms)} 個消息碼；標頭資產型欄位 '
         f'{sum(len(v) for v in fields.values())} 處（{len(fields)} 種欄名）。'
         '**方法告誡**（同 packet-text.md）：同函共現＝線索非身份——域鍵掛碼不證'
         '該碼即此域；**雙源強綁**（域詞亦見於舊名）為強綁定。'),
        '',
        '## 雙源強綁（域鍵 × 舊名對號）',
        '',
        '| ID | 域 | 舊名 | 對號域詞 |',
        '| --- | --- | --- | --- |',
    ]
    strong = 0
    for i in sorted(doms):
        names = {n for n, _, _, _ in nm.get(i, [])}
        if not names:
            continue
        nm_join = ' '.join(names)
        hits = [w for w in doms[i]
                if w in nm_join
                or (w == 'TOUR' and re.search(r'TOUR|GAME|PLAY', nm_join))]
        if hits:
            strong += 1
            md.append(f'| {i} | {",".join(sorted(doms[i]))} | '
                      f'{",".join(sorted(names))} | {",".join(hits)} |')
    md += [
        '',
        (f'共 {strong} 碼雙源強綁；其餘為共現提示（見 [packet-text.md]'
         '(packet-text.md) 方法節與告誡）。'),
        '',
        '## 資產域 × 碼',
        '',
        '| 域 | 碼數 | 碼例 |',
        '| --- | --- | --- |',
    ]
    by_dom: dict[str, list[int]] = defaultdict(list)
    for i, ds in doms.items():
        for d in ds:
            by_dom[d].append(i)
    for d in DOMAINS:
        ids = sorted(by_dom.get(d, []))
        if ids:
            md.append(f'| {d} | {len(ids)} | '
                      f'{",".join(map(str, ids[:8]))}{"…" if len(ids) > 8 else ""} |')
    md += [
        '',
        '## 標頭資產型欄位（結構側）',
        '',
        '| 欄名 | 處數 | 例（檔:行） |',
        '| --- | --- | --- |',
    ]
    for name in sorted(fields):
        locs = fields[name]
        md.append(f'| {name} | {len(locs)} | {locs[0][0]}:{locs[0][1]} |')
    md += [
        '',
        ('* 欄位為**結構側**資產引用型（攜碼欄）；結構→消息的逐欄綁定僅 '
         '5106=S2C_MY_DETAIL_INFO//SUserInfo 明載（NexusCommon.h:235），'
         '其餘結構↔消息綁定屬紅線（ID↔結構不可還原勿臆造）。'),
        ('* 用戶端側目錄（itemshop.txt 碼、文字表、資源）見 [catalog.md]'
         '(catalog.md)；技能庫見 [skill-bag.md](skill-bag.md)。'),
    ]
    return '\n'.join(md) + '\n'


def main() -> int:
    want = build()
    if '--check' in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding='utf-8') != want:
            print('packet_asset: packet-asset.md drift; rerun', file=sys.stderr)
            return 1
        print('packet_asset: up to date')
        return 0
    OUT.write_text(want, encoding='utf-8')
    print(f'packet_asset: wrote {OUT.name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
