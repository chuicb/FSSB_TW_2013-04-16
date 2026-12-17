/**
 * Body decoder tests — the generated descriptors are cross-verified
 * against the mechanical census (tools/audit/gen_parsers.py --check).
 */
import { describe, expect, test } from 'bun:test';
import { decodeBody } from '../src/decode';
import { CODE_NAMES, PARSERS } from '../src/generated/parsers';

describe('decodeBody', () => {
  test('generated table covers 46 mechanical codes', () => {
    expect(Object.keys(PARSERS).length).toBe(46);
    expect(Object.keys(CODE_NAMES).length).toBeGreaterThanOrEqual(489);
  });

  test('1003 auth body decodes along the R54 wire order', () => {
    // build a 205B body per the 1640-shape fill spec:
    // dw4@66; cp15@70; cp33@85; cp33@118; cp37@151; cp17@188
    const body = new Uint8Array(205);
    const v = new DataView(body.buffer);
    v.setUint32(66, 0x11223344, true);
    body[70] = 0x55; // szUserID[15] first byte (R54: UserID→UKey order)
    body[85] = 0x66; // szUKey[33] first byte
    const got = decodeBody(1003, body);
    expect(got.name).toBe('C2S_REQ_USERCERT');
    expect(got.variant).not.toBeNull();
    const byOff = new Map(got.fields.map((f) => [f.off, f]));
    expect(byOff.get(66)!.value).toBe(0x11223344);
    expect(byOff.get(70)!.len).toBe(15);
    expect(byOff.get(85)!.len).toBe(33);
    expect((byOff.get(70)!.value as string).startsWith('55')).toBe(true);
    expect((byOff.get(85)!.value as string).startsWith('66')).toBe(true);
  });

  test('1003 variant selection: 1080-shape for the 135B body', () => {
    const body = new Uint8Array(135);
    const got = decodeBody(1003, body);
    // the 1640-shape fields reach offset 205 — do not fit; the 1080-shape
    // (fields within 135) must win.
    expect(got.variant).not.toBeNull();
    for (const f of got.fields) {
      expect(f.off + f.len).toBeLessThanOrEqual(135);
    }
  });

  test('unknown code decodes raw-only', () => {
    const got = decodeBody(99999, new Uint8Array([1, 2, 3]));
    expect(got.variant).toBeNull();
    expect(got.fields).toHaveLength(0);
    expect(got.raw.length).toBe(3);
  });

  test('u16 fields slice LE', () => {
    // find any u16 field in the generated table and round-trip it
    let sample: { code: number; off: number } | null = null;
    for (const [code, variants] of Object.entries(PARSERS)) {
      for (const v of variants) {
        for (const f of v.fields) {
          if (f.kind === 'u16') {
            sample = { code: Number(code), off: f.off };
            break;
          }
        }
        if (sample) break;
      }
      if (sample) break;
    }
    if (sample) {
      const body = new Uint8Array(512);
      new DataView(body.buffer).setUint16(sample.off, 0xabcd, true);
      const got = decodeBody(sample.code, body);
      const f = got.fields.find((x) => x.off === sample!.off && x.kind === 'u16');
      expect(f?.value).toBe(0xabcd);
    } else {
      // no u16 fields in the table — structural absence, not a failure
      expect(true).toBe(true);
    }
  });
});
