import { describe, expect, test } from 'bun:test';
import { parsePort, parseWireHost } from './config';

describe('configuration validation', () => {
  test('uses defaults and accepts valid integer ports', () => {
    expect(parsePort('PORT', undefined, 1234)).toBe(1234);
    expect(parsePort('PORT', '65535', 1)).toBe(65535);
    expect(parsePort('PORT', ' 80 ', 1)).toBe(80);
  });
  test('validates fixed-width STUN host configuration without silent truncation', () => {
    expect(parseWireHost('HOST', undefined, '203.73.22.71', 16)).toBe('203.73.22.71');
    expect(parseWireHost('HOST', 'stun.example', 'x', 16)).toBe('stun.example');
    expect(() => parseWireHost('FSSB_STUN_HOST', '1234567890123456', 'x', 16)).toThrow(/FSSB_STUN_HOST/);
    expect(() => parseWireHost('FSSB_STUN_HOST', 'bad\\0host', 'x', 16)).toThrow(/FSSB_STUN_HOST/);
  });
  test('rejects malformed and out-of-range ports with actionable errors', () => {
    for (const value of ['abc', '1.5', '0', '-1', '65536']) {
      expect(() => parsePort('FSSB_TEST_PORT', value, 80)).toThrow(/FSSB_TEST_PORT/);
    }
    expect(parsePort('PORT', '', 1234)).toBe(1234);
  });
});
