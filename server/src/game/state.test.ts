import { describe, expect, test } from 'bun:test';
import { CONFIG } from '../config';
import { createGameState } from './state';

describe('game state configuration', () => {
  test('channels are derived from the single server configuration source', () => {
    const gs = createGameState();
    expect(gs.channels.size).toBe(CONFIG.channels.length);
    for (const def of CONFIG.channels) {
      const actual = gs.channels.get(def.id)!;
      expect(actual.name).toBe(def.name);
      expect(actual.type).toBe(def.type);
      expect(actual.minLevel).toBe(def.minLv);
      expect(actual.maxLevel).toBe(def.maxLv);
      expect(actual.maxUsers).toBe(def.maxUsers);
      expect(actual.port).toBe(def.port);
    }
  });
});
