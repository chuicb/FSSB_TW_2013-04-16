import { describe, expect, test } from 'bun:test';
import { hashPassword, verifyPassword } from './auth';

describe('local credential storage', () => {
  test('uses salted non-reversible scrypt hashes', () => {
    const a = hashPassword('demo-secret');
    const b = hashPassword('demo-secret');
    expect(a.startsWith('scrypt$')).toBe(true);
    expect(a).not.toBe('demo-secret');
    expect(a).not.toBe(b);
    expect(verifyPassword('demo-secret', a)).toBe(true);
    expect(verifyPassword('wrong', a)).toBe(false);
  });
  test('accepts legacy plaintext only for migration after successful login', () => {
    expect(verifyPassword('old-secret', 'old-secret')).toBe(true);
    expect(verifyPassword('wrong', 'old-secret')).toBe(false);
  });
});
