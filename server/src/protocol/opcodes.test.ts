import { describe, expect, test } from 'bun:test';
import { C2S_CATALOG, S2C_CATALOG, P2P_CATALOG } from './opcodes';

describe('generated opcode catalog integrity', () => {
  test('preserves documented counts, unique IDs, and hex values', () => {
    expect(C2S_CATALOG.length).toBe(413);
    expect(S2C_CATALOG.length).toBe(526);
    expect(P2P_CATALOG.length).toBe(134); // P2P plus observer opcodes in generated catalog
    for (const catalog of [C2S_CATALOG, S2C_CATALOG, P2P_CATALOG]) {
      const ops = catalog.map((entry) => entry.op);
      expect(new Set(ops).size).toBe(ops.length);
      for (const entry of catalog) expect(entry.hex).toBe(`0x${entry.op.toString(16).toUpperCase().padStart(4, '0')}`);
    }
  });
});
