# -*- coding: utf-8 -*-
"""Cross-check: for ids that have BOTH a composer (outgoing writer) and a
handler (incoming reader), the field type sequences should agree.

Any mismatch is either a real asymmetry in the protocol (clients send and
receive different shapes) or a bug in one of the two extractors.
"""
import json
from collections import Counter

comp = json.load(open('analysis/composer_schemas.json'))
inc  = json.load(open('analysis/incoming_packets.json'))

c_by_id = {}
for s in comp:
    if s['is_reader']:
        continue
    c_by_id.setdefault(s['id'], []).append(s)

i_by_id = {}
for h in inc:
    for p in h['packets']:
        i_by_id.setdefault(p['id'], []).append(h)

both = sorted(set(c_by_id) & set(i_by_id))
print('ids with composer only     :', len(set(c_by_id) - set(i_by_id)))
print('ids with handler only      :', len(set(i_by_id) - set(c_by_id)))
print('ids with BOTH              :', len(both))

# coordinate-aware comparison: f32 <-> u16 is the compression rule
EQ = {('u8','u8'), ('u16','u16'), ('u32','u32'), ('f32','f32'),
      ('f32','u16'), ('u16','f32')}     # last two: coord compression

ok, bad = [], []
for pid in both:
    for c in c_by_id[pid]:
        ct = [f['t'] for f in c['fields']]
        for h in i_by_id[pid]:
            # a handler may serve several ids, so a full match is not guaranteed;
            # the id-specific shape is the longest *prefix* match
            for name, it in (('plain', [f['t'] for f in h['fields_plain']]),
                             ('comp',  [f['t'] for f in (h['fields_compressed'] or [])])):
                if not it:
                    continue
                if ct == it:
                    ok.append((pid, c['addr'], h['handler'], name, 'exact'))
                elif ct[:len(it)] == it:
                    ok.append((pid, c['addr'], h['handler'], name, 'prefix-of-composer'))
                elif it[:len(ct)] == ct:
                    ok.append((pid, c['addr'], h['handler'], name, 'composer-prefix'))
print('\nexact / prefix matches     :', len(ok))
from collections import Counter
print(Counter(k[4] for k in ok))

exact_ids = {k[0] for k in ok if k[4] == 'exact'}
print('distinct ids fully matching:', len(exact_ids))
print('\nExamples of exact matches:')
for pid in sorted(exact_ids)[:10]:
    c = c_by_id[pid][0]
    h = i_by_id[pid][0]
    print('  id=%-5d %-9s %-22s %s' % (pid, c['addr'], ','.join(f['t'] for f in c['fields'])[:30], h['handler']))
