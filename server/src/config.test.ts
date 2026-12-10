import { describe, expect, test } from 'bun:test';
import { parsePort } from './config';

describe('configuration validation', () => {
  test('uses defaults and accepts valid integer ports', () => {
    expect(parsePort('PORT', undefined, 1234)).toBe(1234);
    expect(parsePort('PORT', '65535', 1)).toBe(65535);
    expect(parsePort('PORT', ' 80 ', 1)).toBe(80);
  });
  test('rejects malformed and out-of-range ports with actionable errors', () => {
    for (const value of ['abc', '1.5', '0', '-1', '65536']) {
      expect(() => parsePort('FSSB_TEST_PORT', value, 80)).toThrow(/FSSB_TEST_PORT/);
    }
    expect(parsePort('PORT', '', 1234)).toBe(1234);
  });
});
