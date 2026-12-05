# -*- coding: utf-8 -*-
"""How much of the packet set is actually pinned, per id.

Not a verifier - an inventory.  For each of the 594 ids it answers:
  * is there a layout (fixed-size schema, incoming reader chain, or only prose)?
  * what evidence grade backs it (A run-verified, B static, C guess, none)?
  * is it reachable from a dispatcher we decoded?

The output is what analysis/17 lays out; this is the machine-checkable half.

    .venv/bin/python analysis/coverage_audit.py [--json]
"""
import json
import re
import sys

sys.path.insert(0, 'server')

from fssb import (base_common_ids, base_ids, ids, lobby_ids, room_ids,
                  schemas)

DB = 'analysis/packet_db.json'
LEDGER = 'analysis/14_packet_ledger.md'
OUT = 'analysis/packet_coverage.json'

# ids the ledger documents in a dedicated section, with their grade
LEDGER_SECTIONS = None


def ledger_grades(text):
    """Pull `id` -> grade out of the ledger's tables.

    The ledger is prose, so this is deliberately shallow: it looks for table
    rows that start with a packet id and contain an A/B/C marker.  Anything it
    cannot attribute is reported as 'unattributed' rather than guessed.
    """
    grades = {}
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith('|'):
            continue
        cells = [c.strip() for c in s.strip('|').split('|')]
        if len(cells) < 2:
            continue
        m = re.match(r'^\*{0,2}(\d{1,5})\*{0,2}$', cells[0])
        if not m:
            continue
        pid = int(m.group(1))
        joined = ' '.join(cells[1:])
        g = None
        if re.search(r'✅\s*A|等級\s*A|\bA\s*級', joined):
            g = 'A'
        elif re.search(r'\bB\b|等級\s*B', joined):
            g = 'B'
        elif re.search(r'\bC\b|等級\s*C|推測', joined):
            g = 'C'
        if g and pid not in grades:
            grades[pid] = g
    return grades


def layout_of(schema):
    """Field-count summary of a {script, composer} entry."""
    if schema is None:
        return None
    if isinstance(schema, dict):
        script = schema.get('script')
        comp = schema.get('composer')
        n = len(script) if isinstance(script, list) else 0
        return '%d field(s)%s' % (n, ' via ' + comp if comp else '')
    return str(schema)


def main():
    as_json = '--json' in sys.argv
    PAIRS = set(schemas.PAIRS)
    db = json.load(open(DB))
    ledger = ledger_grades(open(LEDGER, encoding='utf-8').read())

    reachable = set()
    reachable |= set(lobby_ids.ALL_SET)
    reachable |= set(room_ids.ALL)
    reachable |= set(base_ids.ALL)
    reachable |= set(base_common_ids.ALL)

    rows = []
    for rec in db:
        pid = rec['id']
        direction = rec['direction']
        incoming = schemas.INCOMING.get(pid)
        outgoing = schemas.OUTGOING.get(pid)
        pair = pid in PAIRS

        if incoming is not None:
            layout_kind = 'incoming-readers'
        elif outgoing is not None:
            layout_kind = 'outgoing-writers'
        elif rec.get('payload_model'):
            layout_kind = 'prose'
        elif rec.get('s2c_receivers'):
            layout_kind = 'handler-only'
        else:
            layout_kind = 'none'

        grade = ledger.get(pid)
        rows.append({
            'id': pid,
            'direction': direction,
            'layout': layout_kind,
            'incoming': layout_of(incoming),
            'outgoing': layout_of(outgoing),
            'paired': pair,
            'reachable': pid in reachable,
            'n_s2c_receivers': len(rec.get('s2c_receivers') or []),
            'n_c2s_composers': len(rec.get('c2s_composers') or []),
            'tx_size': rec.get('tx_size'),
            'ledger_grade': grade or 'unattributed',
        })

    # ---- summary -------------------------------------------------------
    def tally(key):
        out = {}
        for r in rows:
            out[r[key]] = out.get(r[key], 0) + 1
        return dict(sorted(out.items(), key=lambda kv: -kv[1]))

    summary = {
        'total_ids': len(rows),
        'by_direction': tally('direction'),
        'by_layout': tally('layout'),
        'by_ledger_grade': tally('ledger_grade'),
        'reachable_from_decoded_dispatcher': sum(1 for r in rows if r['reachable']),
        'with_incoming_layout': sum(1 for r in rows if r['incoming']),
        'with_outgoing_layout': sum(1 for r in rows if r['outgoing']),
        'with_any_binary_layout': sum(
            1 for r in rows if r['incoming'] or r['outgoing']),
        'paired_directions': sum(1 for r in rows if r['paired']),
    }

    doc = {'summary': summary, 'ids': rows}
    with open(OUT, 'w') as f:
        json.dump(doc, f, indent=1, sort_keys=True)
        f.write('\n')

    if as_json:
        print(json.dumps(summary, indent=2))
        return 0

    print('packet coverage (source: %s)' % DB)
    print('  total ids                        %d' % summary['total_ids'])
    print()
    print('  by direction')
    for k, v in summary['by_direction'].items():
        print('    %-16s %4d' % (k, v))
    print()
    print('  by layout evidence')
    for k, v in summary['by_layout'].items():
        print('    %-20s %4d  (%5.1f%%)'
              % (k, v, 100.0 * v / summary['total_ids']))
    print()
    print('  by ledger grade')
    for k, v in summary['by_ledger_grade'].items():
        print('    %-20s %4d' % (k, v))
    print()
    print('  reachable from a decoded dispatcher   %d' % summary['reachable_from_decoded_dispatcher'])
    print('  has an incoming layout                %d' % summary['with_incoming_layout'])
    print('  has an outgoing layout                %d' % summary['with_outgoing_layout'])
    print('  has either                            %d' % summary['with_any_binary_layout'])
    print('  both directions modelled              %d' % summary['paired_directions'])
    print()
    print('wrote %s' % OUT)

    # ---- the gap list, i.e. what to work on next ----------------------
    print()
    print('ids with NO layout and NO handler (nothing is known):')
    dead = [r['id'] for r in rows
            if r['layout'] == 'none' and r['n_s2c_receivers'] == 0
            and r['n_c2s_composers'] == 0]
    print('  %d ids: %s' % (len(dead), _ranges(dead)))

    print()
    print('incoming ids known by handler but with no field layout:')
    h = [r['id'] for r in rows
         if r['n_s2c_receivers'] > 0 and r['incoming'] is None]
    print('  %d ids: %s' % (len(h), _ranges(h)))
    return 0


def _ranges(nums):
    nums = sorted(set(nums))
    if not nums:
        return '-'
    out, start, prev = [], nums[0], nums[0]
    for n in nums[1:]:
        if n == prev + 1:
            prev = n
            continue
        out.append(str(start) if start == prev else '%d-%d' % (start, prev))
        start = prev = n
    out.append(str(start) if start == prev else '%d-%d' % (start, prev))
    return ', '.join(out)


if __name__ == '__main__':
    sys.exit(main())
