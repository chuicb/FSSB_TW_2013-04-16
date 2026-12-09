#!/usr/bin/env python3
"""Recount the two PGFN text inventories and compare selected Vol 09/10 claims.

Counts nonblank CRLF-delimited data rows after the header, not unique IDs.
Does not infer archive existence, runtime duplicate resolution, or wire semantics.
"""
from collections import Counter
from pathlib import Path
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / 'docs/protocol'


def require(condition, message):
    if not condition:
        raise ValueError(message)
    print('OK', message)


def unpack(name):
    b = (ROOT / name).read_bytes()
    require(b[:4] == b'PGFN', name + ' PGFN magic')
    count = struct.unpack_from('<I', b, 24)[0]
    require(0 < count < 1000, name + ' bounded entry count')
    pos, result = 28, {}
    for _ in range(count):
        require(pos + 16 <= len(b), name + ' entry header in bounds')
        n, offset, size, nxt = struct.unpack_from('<IIII', b, pos)
        require(0 < n <= 256 and pos + 16 + n <= len(b), name + ' name in bounds')
        key = b[pos + 16:pos + 16 + n].rstrip(b'\0').decode('ascii')
        require(key not in result and offset + size <= len(b), name + ' unique entry and payload bounds: ' + key)
        require(nxt > pos and nxt <= len(b), name + ' forward index chain')
        result[key] = b[offset:offset + size]
        pos = nxt
    return result


def table(payload, encoding):
    text = payload.decode(encoding)  # strict: do not silently replace invalid bytes
    lines = text.split('\r\n')
    require(len(lines) > 1 and lines[0], 'header and CRLF-delimited rows')
    return lines[0].split('\t'), [line.split('\t') for line in lines[1:] if line.strip()]


def row(doc, archive):
    rows = [line for line in doc.splitlines() if line.startswith('| **`' + archive + '`** |')]
    require(len(rows) == 1 and rows[0].endswith('|'), archive + ' has one intact Vol 09 Markdown row')
    return rows[0]


def main():
    vol9 = (DOC / '09-launcher-bootstrap-http-and-pak-formats.md').read_text(encoding='utf-8')
    vol10 = (DOC / '10-canonical-session-and-match-wire-schemas.md').read_text(encoding='utf-8')
    text, item = unpack('text_data.pak'), unpack('item_text.pak')
    r9, i9 = row(vol9, 'text_data.pak'), row(vol9, 'item_text.pak')
    expected = {'achievereward.txt', 'actionslot.txt', 'coachcardshop.txt', 'managername.txt',
                'managerscript.txt', 'npchelp.txt', 'skillshop.txt', 'text.txt', 'trainingshop.txt'}
    require(set(text) == expected and set(item) == {'itemshop.txt'}, '9 + 1 named table inventory')
    tables = {}
    for name, payload in {**text, **item}.items():
        enc = 'cp932' if name in ('managername.txt', 'managerscript.txt') else 'cp950'
        tables[name] = table(payload, enc)[1]
        target = i9 if name == 'itemshop.txt' else r9
        require(('`%s` (`%s` B' % (name, f'{len(payload):,}')) in target, name + ' printed byte size')
    require('seven decode strictly as `cp950`' in r9 and 'decode strictly as `cp932`' in r9, 'encoding caveat in Vol 09')
    keys = [x[0] for x in tables['text.txt']]
    dup = {k: v for k, v in Counter(keys).items() if v > 1}
    require(len(keys) == 4100 and len(set(keys)) == 4099 and all(k.startswith('T_') for k in keys), 'text row and distinct key counts')
    require(dup == {'T_EVENT_TYPE_UNION_02': 2} and '`T_EVENT_TYPE_UNION_02`' in r9, 'duplicate text key documented')
    prefixes = re.findall(r'`(T_[A-Z0-9_]+?)_\*` `(\d+)`', r9)
    require(len(prefixes) == 15 and len(set(p for p, _ in prefixes)) == 15, '15 distinct documented key prefixes')
    for prefix, count in prefixes:
        n = sum(k.startswith(prefix + '_') for k in keys)
        require(n == int(count), prefix + ' printed count matches archive (%d)' % n)
    require('`4,100` rows / **`4,099`** distinct `T_*` keys' in r9, 'text row/unique wording')
    for name, label, number, lo, hi in [
        ('skillshop.txt','SkillNo',141,0,83), ('trainingshop.txt','TrainingNo',96,0,95),
        ('actionslot.txt','Code',87,10000001,20200016), ('coachcardshop.txt','CardCode',90,100101,400105),
        ('achievereward.txt','AchievementRewardNo',18,45,62), ('managerscript.txt','ActionCode',199,0,420801)]:
        rows = tables[name]; vals = [int(x[0]) for x in rows]
        require(len(rows) == number and min(vals) == lo and max(vals) == hi, name + ' count and numeric range')
        require(('**`%s`** `%d`' % (name, number)) in r9 and label in r9, name + ' printed count')
    require(len(tables['npchelp.txt']) == 230 and '**`npchelp.txt`** `230`' in r9, 'help topics')
    require(tables['managername.txt'] == [['0', '遥']] and '**`managername.txt`** `1` row' in r9, 'manager name')
    skills = Counter(x[1] for x in tables['skillshop.txt'])
    require(skills == {'2': 60, '3': 81} and '**`Kind 2`** = `60`' in r9 and '**`Kind 3`** = `81`' in r9, 'skill kind counts')
    rows = tables['itemshop.txt']; require(all(len(x) == 4 for x in rows), 'item columns')
    codes = [x[0] for x in rows]; pak = Counter(x[1] for x in rows)
    require(len(rows) == 6414 and len(set(codes)) == 6413 and Counter(codes)['2115051'] == 2, 'item row/unique/duplicate counts')
    require([x[1:] for x in rows if x[0] == '2115051'] == [['72','俏麗頭髮','髮量看起來份量十足的馬尾'], ['73','','']], 'duplicate item row contents')
    require(len(pak) == 291 and pak[''] == 4 and len(pak) - 1 == 290, 'nonempty PakNum values and blank rows')
    require(Counter(map(len, codes)) == {6:617, 7:4274, 8:1523}, 'item ID width distribution')
    widths = Counter(map(len, codes))
    for width, count in widths.items():
        require('`%s × %d`-digit' % (f'{count:,}', width) in i9, 'printed %d-digit count' % width)
    tiers = Counter(code[:2] for code in codes if len(code) == 8)
    require(tiers == {'25': 4, '50': 1167, '51': 272, '52': 80}, '8-digit item tiers')
    for prefix, count in tiers.items():
        require(('**`%sxxxxxx`** (`%s` rows' % (prefix, f'{count:,}')) in i9, 'printed item tier ' + prefix)
    require(min(int(c) for c in codes) == 100001 and max(int(c) for c in codes) == 52110771 and '`100001..52110771`' in i9, 'item ID range')
    require(min(int(x) for x in pak if x) == 1 and max(int(x) for x in pak if x) == 1001, 'PakNum value bounds')
    for val, count in [('1',2146), ('504',104), ('999',82), ('506',77), ('60',66), ('23',58), ('40',52), ('502',50)]:
        require(pak[val] == count and ('`%s` (`%s`' % (val, f'{count:,}')) in i9, 'PakNum frequency ' + val)
    for text_claim in ('`6,414` rows', '`6,413` distinct `ItemCode`', '`2115051`', '`290` non-empty `PakNum`', '`4` rows carry an **empty** `PakNum`'):
        require(text_claim in i9, 'item row states ' + text_claim)
    for archive, claims in [('text_data.pak', ['`9/9`', '`4,099`', '`141`', '`96`', '`87`', '`90`', '`18`']),
                            ('item_text.pak', ['`1/1`', '`6,414` rows', '`6,413` distinct `ItemCode`', '`290` non-empty `PakNum`'])]:
        candidates = [x for x in vol10.splitlines() if x.startswith('| `%s` |' % archive)]
        require(len(candidates) == 1 and all(x in candidates[0] for x in claims), archive + ' Vol 10 ledger')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, struct.error, IndexError) as exc:
        print('FAIL:', exc, file=sys.stderr)
        sys.exit(1)
