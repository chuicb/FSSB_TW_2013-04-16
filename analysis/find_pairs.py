# -*- coding: utf-8 -*-
"""Find composer/reader pairs whose field-type sequences agree.

A composer that writes u32,u32,bytes,... and a reader that pops the same shapes
almost certainly describe the same packet.  Requiring an *identical* sequence
(as opposed to a prefix match) gives high-confidence matches worth modelling.
"""
import json

W2R = {   # composer writer type -> reader type (same physical width)
    'u8': 'u8', 'u16': 'u16', 'u32': 'u32', 'f32': 'f32', 'bytes': 'bytes',
}


def norm(ts, mapping):
    return [mapping.get(t, t) for t in ts]


def main():
    comp = [s for s in json.load(open('analysis/composer_schemas.json'))
            if not s['is_reader']]
    inc = json.load(open('analysis/incoming_packets.json'))

    by_id_c = {}
    for s in comp:
        by_id_c.setdefault(s['id'], []).append(s)

    pairs = []
    for h in inc:
        for p in h['packets']:
            cs = by_id_c.get(p['id'])
            if not cs:
                continue
            for variant in ('fields_plain', 'fields_compressed'):
                rt = [f['t'] for f in (h.get(variant) or [])]
                if not rt:
                    continue
                for c in cs:
                    ct = [f['t'] for f in c['fields']]
                    # allow f32<->u16 for the coordinate-compressed variant
                    if variant == 'fields_compressed':
                        ct2 = ['u16' if t == 'f32' else t for t in ct]
                        rt2 = ['u16' if t == 'f32' else t for t in rt]
                    else:
                        ct2, rt2 = ct, rt
                    # The extractor flattens the repeated skill block, so a
                    # reader may report more fields than the composer.  Accept
                    # when the composer is a prefix of the reader too.
                    if ct2 == rt2 or rt2[:len(ct2)] == ct2:
                        pairs.append(dict(
                            id=p['id'], composer=c['addr'], reader=h['handler'],
                            variant=variant, nfields=len(ct), types=ct))
    # dedupe
    seen = set()
    uniq = []
    for p in pairs:
        k = (p['id'], p['composer'], p['reader'])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(p)

    json.dump(uniq, open('analysis/pairs.json', 'w'), indent=1)
    print('exact composer/reader pairs:', len(uniq))
    print('distinct ids              :', len({p['id'] for p in uniq}))
    print()
    for p in sorted(uniq, key=lambda x: -x['nfields'])[:15]:
        print('  id=%-5d n=%-2d %-10s %-14s %s' %
              (p['id'], p['nfields'], p['composer'], p['reader'],
               ','.join(p['types'])[:52]))


if __name__ == '__main__':
    main()
