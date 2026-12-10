import { describe, expect, test } from 'bun:test';
import { handleHttp } from './http';
import { PROTOCOL } from '../config';

describe('HTTP health surface', () => {
  test('reports protocol/build from canonical config without type drift', async () => {
    const response = handleHttp(new Request('http://localhost/status'));
    const body = await response.json() as { status: string; protocol: string; build: number };
    expect(response.status).toBe(200);
    expect(body.status).toBe('ok');
    expect(body.protocol).toBe(PROTOCOL.SKIN_VERSION);
    expect(body.build).toBe(Number(PROTOCOL.PATCH_BUILD));
  });
  test('returns 404 for unknown paths', () => {
    expect(handleHttp(new Request('http://localhost/nope')).status).toBe(404);
  });
});
