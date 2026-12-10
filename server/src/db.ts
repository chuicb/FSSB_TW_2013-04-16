/**
 * SQLite persistence layer (bun:sqlite).
 * Schema covers accounts, characters, inventory, social graph, mail, rooms'持久化
 * counterparts (match history), and shop catalog seeded from item_text.pak.
 */
import { Database } from 'bun:sqlite';
import { mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
import { log } from './log';

export interface AccountRow {
  id: number;
  username: string;
  password: string; // salted scrypt hash; legacy plaintext is migrated after successful login
  session_key: string | null;
  auth_ticket: string | null;
  ticket_expires: number | null;
  age: number;
  gender: number;
  flags: number;
  billing_type: number;
  banned: number;
  created_at: number;
  last_login: number | null;
}

export interface CharacterRow {
  id: number;
  account_id: number;
  nickname: string;
  level: number;
  exp: number;
  points: number;
  cash: number;
  char_type: number;
  face_id: number;
  position: number; // 1=G C2S 7202 position promotion etc.
  height_scalar: number;
  wins: number;
  losses: number;
  mvp: number;
  stats_json: string; // 14 int32 base stats slots (Vol 01 rule 7: 14 slots incl. 12..13 = 0)
  created_at: number;
}

export interface ItemRow {
  id: number;
  character_id: number;
  item_code: number;
  slot_category: number;
  count: number;
  equipped: number;
  expires_at: number | null;
}

const SCHEMA = `
CREATE TABLE IF NOT EXISTS accounts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE,
  password TEXT NOT NULL,
  session_key TEXT,
  auth_ticket TEXT,
  ticket_expires INTEGER,
  age INTEGER NOT NULL DEFAULT 15,
  gender INTEGER NOT NULL DEFAULT 1,
  flags INTEGER NOT NULL DEFAULT 0,
  billing_type INTEGER NOT NULL DEFAULT 0,
  banned INTEGER NOT NULL DEFAULT 0,
  created_at INTEGER NOT NULL,
  last_login INTEGER
);
CREATE TABLE IF NOT EXISTS characters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  account_id INTEGER NOT NULL REFERENCES accounts(id),
  nickname TEXT NOT NULL UNIQUE,
  level INTEGER NOT NULL DEFAULT 1,
  exp INTEGER NOT NULL DEFAULT 0,
  points INTEGER NOT NULL DEFAULT 0,
  cash INTEGER NOT NULL DEFAULT 0,
  char_type INTEGER NOT NULL DEFAULT 1,
  face_id INTEGER NOT NULL DEFAULT 1,
  position INTEGER NOT NULL DEFAULT 0,
  height_scalar REAL NOT NULL DEFAULT 1.0,
  wins INTEGER NOT NULL DEFAULT 0,
  losses INTEGER NOT NULL DEFAULT 0,
  mvp INTEGER NOT NULL DEFAULT 0,
  stats_json TEXT NOT NULL DEFAULT '[]',
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  character_id INTEGER NOT NULL REFERENCES characters(id),
  item_code INTEGER NOT NULL,
  slot_category INTEGER NOT NULL DEFAULT 0,
  count INTEGER NOT NULL DEFAULT 1,
  equipped INTEGER NOT NULL DEFAULT 0,
  expires_at INTEGER
);
CREATE TABLE IF NOT EXISTS friends (
  account_id INTEGER NOT NULL,
  friend_account_id INTEGER NOT NULL,
  status INTEGER NOT NULL DEFAULT 0, -- 0=pending,1=accepted,2=blocked
  created_at INTEGER NOT NULL,
  PRIMARY KEY (account_id, friend_account_id)
);
CREATE TABLE IF NOT EXISTS mail (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  from_char TEXT NOT NULL,
  to_account INTEGER NOT NULL REFERENCES accounts(id),
  subject TEXT NOT NULL DEFAULT '',
  body TEXT NOT NULL DEFAULT '',
  item_code INTEGER,
  item_count INTEGER,
  read INTEGER NOT NULL DEFAULT 0,
  claimed INTEGER NOT NULL DEFAULT 0,
  created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS matches (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  channel_id INTEGER,
  room_id INTEGER,
  mode INTEGER,
  stage_index INTEGER,
  score_a INTEGER NOT NULL DEFAULT 0,
  score_b INTEGER NOT NULL DEFAULT 0,
  winner_team INTEGER,
  started_at INTEGER,
  ended_at INTEGER
);
CREATE TABLE IF NOT EXISTS match_players (
  match_id INTEGER NOT NULL REFERENCES matches(id),
  character_id INTEGER NOT NULL,
  team INTEGER NOT NULL,
  points INTEGER NOT NULL DEFAULT 0,
  rebounds INTEGER NOT NULL DEFAULT 0,
  assists INTEGER NOT NULL DEFAULT 0,
  steals INTEGER NOT NULL DEFAULT 0,
  blocks INTEGER NOT NULL DEFAULT 0,
  mvp INTEGER NOT NULL DEFAULT 0,
  exp_gain INTEGER NOT NULL DEFAULT 0,
  point_gain INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS shop_catalog (
  item_code INTEGER PRIMARY KEY,
  name TEXT,
  price INTEGER,
  category INTEGER,
  raw TEXT
);
CREATE TABLE IF NOT EXISTS chat_bans (
  account_id INTEGER PRIMARY KEY,
  until INTEGER NOT NULL
);
`;

let db: Database | null = null;

export function getDb(path?: string): Database {
  if (db) return db;
  if (!path) throw new Error('getDb() called before main opened the database');
  mkdirSync(dirname(path), { recursive: true });
  db = new Database(path, { create: true });
  db.exec('PRAGMA journal_mode = WAL;');
  db.exec(SCHEMA);
  log.info('db', `opened ${path}`);
  return db;
}

export function closeDb(): void {
  db?.close();
  db = null;
}

export function nowSec(): number {
  return Math.floor(Date.now() / 1000);
}
