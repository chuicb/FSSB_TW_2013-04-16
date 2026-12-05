/**
 * 1027–1034 欄位往返測試（含壓縮開／關的長度檢查）。
 *   node --experimental-strip-types server/test/motion.ts
 *
 * 長度期望值取自 PROTOCOL_SPEC.md §5 的「固定 N bytes」。
 */
import {
  build1027, parse1027, build1028, parse1028, build1029, parse1029,
  build1030, parse1030, build1031, parse1031, build1032, parse1032,
  build1033, parse1033, build1034, parse1034,
} from '../src/ops/motion.ts';
import { fixedLength, lengthSetsOf, lookup, pick } from '../src/schemas.ts';
import { readFileSync } from 'node:fs';

/** 直接讀 Python 的抽取結果，避免期望值手抄出錯。 */
function pyFixed1035(): boolean {
  const py = JSON.parse(
    readFileSync(new URL('../../tools/spec_fields.json', import.meta.url), 'utf8'));
  return py['1035']?.c2s?.[0]?.variants?.[0]?.fields?.length === 2;
}

let bad = 0;
const check = (ok: boolean, what: string) => { if (!ok) { console.log('FAIL:', what); bad++; } };
const near = (a: number, b: number, tol = 0.05) => Math.abs(a - b) <= tol;

// --- 1027：9 / 15 bytes ------------------------------------------------
{
  const on = build1027({ a: 1, b: 2, c: 3, x: 12.5, y: -300.25, z: 0 }, true);
  const off = build1027({ a: 1, b: 2, c: 3, x: 12.5, y: -300.25, z: 0 }, false);
  check(on.length === 9, `1027 壓縮開長度 ${on.length}（期望 9）`);
  check(off.length === 15, `1027 壓縮關長度 ${off.length}（期望 15）`);
  const back = parse1027(on, true);
  check(back.a === 1 && back.c === 3, '1027 狀態 bytes');
  check(near(back.x, 12.5) && near(back.y, -300.25) && back.z === 0, '1027 座標');
  const back2 = parse1027(off, false);
  check(back2.x === 12.5 && back2.y === -300.25, '1027 座標（未壓縮應精確）');
}

// 1027 的對戰版（4 座標）：11 / 19 bytes
{
  const on = build1027({ a: 1, b: 2, c: 3, x: 12.5, y: -300.25, z: 0, w: 4 }, true);
  const off = build1027({ a: 1, b: 2, c: 3, x: 12.5, y: -300.25, z: 0, w: 4 }, false);
  check(on.length === 11, `1027 4 座標壓縮開長度 ${on.length}（期望 11）`);
  check(off.length === 19, `1027 4 座標壓縮關長度 ${off.length}（期望 19）`);
  check(parse1027(on, true).w === 4, '1027 第 4 座標往返');
  check(parse1027(off, false).w === 4, '1027 第 4 座標往返（未壓縮）');
}

// --- 1028：7 / 11 bytes ------------------------------------------------
{
  const on = build1028({ a: 5, b: 6, c: 7, x: 1.5, y: 2.5 }, true);
  const off = build1028({ a: 5, b: 6, c: 7, x: 1.5, y: 2.5 }, false);
  check(on.length === 7, `1028 壓縮開長度 ${on.length}（期望 7）`);
  check(off.length === 11, `1028 壓縮關長度 ${off.length}（期望 11）`);
  const back = parse1028(on, true);
  check(back.a === 5 && near(back.x, 1.5) && near(back.y, 2.5), '1028 往返');
}

// --- 1029：固定 24 bytes（C2S）----------------------------------------
{
  const b = build1029({ a: 1, b: 2, c: 3, x: 4.5, y: 6.25, z: -8.75 });
  check(b.length === 24, `1029 長度 ${b.length}（期望 24）`);
  const back = parse1029(b);
  check(back.a === 1 && back.c === 3 && back.x === 4.5 && back.z === -8.75, '1029 往返');
}

// --- 1030：固定 32 bytes ----------------------------------------------
{
  const b = build1030({ a: 1, b: 2, f: [1, 2, 3, 4, 5, 6] });
  check(b.length === 32, `1030 長度 ${b.length}（期望 32）`);
  const back = parse1030(b);
  check(back.a === 1 && back.b === 2 && back.f[5] === 6, '1030 往返');
}

// --- 1031：C2S 13/17、S2C 17/21 bytes ---------------------------------
{
  // C2S：只有一個 i32
  check(fixedLength(pick(lookup(1031).c2s, true)) === 13, '1031 C2S 壓縮開應 13 bytes');
  // pick() 取最長的變體（對戰版 00A23920 多一個 n2），所以是 21 不是 17
  check(fixedLength(pick(lookup(1031).c2s, false)) === 21, '1031 C2S 壓縮關應 21 bytes（取最長）');
  check([...lengthSetsOf(lookup(1031), 'c2s')!].sort((a, b) => a - b).join() === '13,17,21',
    '1031 C2S 應有 13/17/21 三種');
  // S2C：多一個 i32
  check(fixedLength(pick(lookup(1031).s2c, true)) === 17, '1031 S2C 壓縮開應 17 bytes');
  check(fixedLength(pick(lookup(1031).s2c, false)) === 21, '1031 S2C 壓縮關應 21 bytes');

  const c2sOn = build1031({ a: 1, b: 2, c: 3, x: 9.5, y: -1.25, f1: 7, f2: 8, n1: 11 }, true);
  check(c2sOn.length === 13, `1031 C2S 壓縮開實測 ${c2sOn.length}`);
  const back = parse1031(c2sOn, true);
  check(back.f1 === 7 && back.n1 === 11 && back.n2 === 0, '1031 C2S 尾欄位');
  check(near(back.x, 9.5) && near(back.y, -1.25), '1031 座標');

  const s2cOff = build1031({ a: 1, b: 2, c: 3, x: 9.5, y: -1.25, f1: 7, f2: 8, n1: 11, n2: 12 }, false);
  check(s2cOff.length === 21, `1031 S2C 壓縮關實測 ${s2cOff.length}`);
  check(parse1031(s2cOff, false).n2 === 12, '1031 S2C 第二個 i32');
}

// --- 1032：2 bytes -----------------------------------------------------
{
  const b = build1032(3, -4);
  check(b.length === 2, `1032 長度 ${b.length}（期望 2）`);
  const back = parse1032(b);
  check(back.a === 3 && back.b === -4, '1032 往返');
}

// --- 1033：7 / 13 bytes -----------------------------------------------
{
  const on = build1033({ a: 9, x: 3.5, y: 4.25, z: 5 }, true);
  const off = build1033({ a: 9, x: 3.5, y: 4.25, z: 5 }, false);
  check(on.length === 7, `1033 壓縮開長度 ${on.length}（期望 7）`);
  check(off.length === 13, `1033 壓縮關長度 ${off.length}（期望 13）`);
  const back = parse1033(off, false);
  check(back.a === 9 && back.z === 5, '1033 往返');
}

// --- 1034：10 / 16 bytes ----------------------------------------------
{
  const on = build1034({ a: 1, b: 2, c: 3, x: 1, y: 2, z: 3, tail: 9 }, true);
  const off = build1034({ a: 1, b: 2, c: 3, x: 1, y: 2, z: 3, tail: 9 }, false);
  check(on.length === 10, `1034 壓縮開長度 ${on.length}（期望 10）`);
  check(off.length === 16, `1034 壓縮關長度 ${off.length}（期望 16）`);
  const back = parse1034(on, true);
  check(back.tail === 9 && back.a === 1, '1034 往返');
}

// --- 1035：2 bytes（與 1032 同型，容易被漏掉）-----------------------------
{
  const s = lookup(1035);
  check(!!s, '1035 應在欄位表裡');
  check(fixedLength(pick(s!.c2s, false)!) === 2, '1035 C2S 應 2 bytes');
  check(fixedLength(pick(s!.s2c, false)!) === 2, '1035 S2C 應 2 bytes');
  // 原版 00990E30 寫 i8,i8；00A1AE70 寫 i8,i8；讀取端 sub_A1AFB0 讀 u8,u8
  check(pyFixed1035(), '1035 與 Python 抽取結果一致');
}

console.log(bad === 0 ? 'PASS: 1027–1035 欄位往返與長度全部正確' : `${bad} 項失敗`);
