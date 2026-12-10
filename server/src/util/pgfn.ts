/**
 * PGFN v2 `.pak` virtual-filesystem reader (Vol 09 §6.1/§6.2).
 * Header 28 B: magic "PGFN", u32 version=2, 16 B reserved, u32 entryCount.
 * Entries interleaved at pos: [u32 nameLen][u32 dataStart][u32 dataSize][u32 next][name][data].
 * Trailer 16 B at EOF-16: "ICUS", u32 1, u64 0.
 * Inner XOR: per-entry — `*.bml`/obfuscated `.xml` => ^0xFF, licensed `*.mp3` => ^0x98,
 * TSV `.txt` plaintext. We sniff with text-structure markers (cp950 defeats byte heuristics).
 */

import { decodeStr } from './binary';

export interface PakEntry {
  name: string;
  data: Uint8Array;
}

const MARKERS = ['<?xml', '<root', '</', '\t', '=', '[', ';', '\r', '\n'];

function looksTexty(b: Uint8Array): number {
  const n = Math.min(b.length, 64);
  if (n === 0) return 0;
  let hits = 0;
  const head = decodeStr(b.subarray(0, n)); // big5-tolerant: non-ascii still decodes
  for (const m of MARKERS) if (head.includes(m)) hits++;
  return hits;
}

export function readPak(buf: Uint8Array): PakEntry[] {
  if (buf.length < 28 + 16) throw new Error('pak too small');
  const dv = new DataView(buf.buffer, buf.byteOffset, buf.length);
  if (decodeStr(buf.subarray(0, 4)) !== 'PGFN') throw new Error('bad magic');
  const version = dv.getUint32(4, true);
  if (version !== 2) throw new Error(`unsupported PGFN v${version}`);
  const entryCount = dv.getUint32(0x18, true);
  const entries: PakEntry[] = [];
  let pos = 0x1c;
  for (let i = 0; i < entryCount; i++) {
    if (pos + 0x10 > buf.length) throw new Error(`entry ${i} header OOB`);
    const nameLen = dv.getUint32(pos, true);
    const dataStart = dv.getUint32(pos + 4, true);
    const dataSize = dv.getUint32(pos + 8, true);
    const next = dv.getUint32(pos + 0xc, true);
    if (pos + 0x10 + nameLen > buf.length || dataStart + dataSize > buf.length) throw new Error(`entry ${i} OOB`);
    const name = decodeStr(buf.subarray(pos + 0x10, pos + 0x10 + nameLen));
    const raw = buf.subarray(dataStart, dataStart + dataSize);
    entries.push({ name, data: raw });
    if (next <= pos) break;
    pos = next;
  }
  return entries;
}

/** De-obfuscate an entry payload according to Vol 09 §6.2 rules (sniff first). */
export function decodePakEntry(name: string, raw: Uint8Array): Uint8Array {
  const lower = name.toLowerCase();
  if (lower.endsWith('.txt') || lower.endsWith('.csv')) return raw; // plaintext TSV (cp950)
  if (lower.endsWith('.mp3')) {
    // licensed BGM: ^0x98 when obfuscated — sniff via ID3/frame sync
    if (raw.length > 2 && (raw[0] === 0x49 || raw[0] === 0xff)) return raw;
    return xorRaw(raw, 0x98);
  }
  if (lower.endsWith('.bml') || lower.endsWith('.xml') || lower.endsWith('.bml_old')) {
    // sniff: ^0xFF should reveal structural markers
    const plainAsIs = looksTexty(raw);
    const plainXored = looksTexty(xorRaw(raw, 0xff, Math.min(raw.length, 64)));
    return plainXored > plainAsIs ? xorRaw(raw, 0xff) : raw;
  }
  return raw;
}

function xorRaw(raw: Uint8Array, key: number, limit = raw.length): Uint8Array {
  const out = raw.slice();
  for (let i = 0; i < limit && i < out.length; i++) out[i] ^= key;
  return out;
}

export function findEntry(entries: PakEntry[], name: string): PakEntry | undefined {
  const lower = name.toLowerCase();
  return entries.find((e) => e.name.toLowerCase() === lower);
}
