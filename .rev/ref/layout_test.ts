// layout_test.ts — round-trips for the layout DSL, including the nested-loop shapes that
// nestLevel() reconstructs.  Run: node --experimental-strip-types layout_test.ts
import { parseLayout, readLayout, writeLayout, renderNodes, Reader, Writer } from "./layout.ts";

const hex = (b: Uint8Array) => Buffer.from(b).toString("hex");
const enc = new TextEncoder();
let failed = 0;

function roundtrip(layout: string, build: (w: Writer) => void, expectRender?: string): void {
  const w = new Writer();
  build(w);
  const bytes = w.done();
  const p = parseLayout(layout);
  const { values, warnings } = readLayout(bytes, p);
  if (warnings.length) console.log(`  note  ${layout.slice(0, 60)}: ${warnings.join("; ")}`);
  const again = writeLayout(values, p);
  const ok = hex(again) === hex(bytes);
  const rendered = renderNodes(p.base);
  const renderOk = expectRender === undefined || rendered === expectRender;
  console.log(`${ok && renderOk ? "ok   " : "FAIL "} ${layout}`);
  if (expectRender !== undefined) console.log(`      parsed: ${rendered}`);
  if (!ok) {
    failed++;
    console.log(`      ${hex(bytes)}\n      ${hex(again)}`);
  } else if (!renderOk) {
    failed++;
    console.log(`      expected: ${expectRender}`);
  }
}

// --- scalars, strings, padding -------------------------------------------------
roundtrip("u8 bytes[15] u32 u128 u16 str pad[4]", (w) => {
  w.u8(7);
  w.bytes(enc.encode("E".repeat(15)));
  w.u32(0xdeadbeef);
  w.u128((1n << 100n) + 5n);
  w.u16(9);
  w.str("hello");
  w.pad(4);
});

// --- explicit counts ------------------------------------------------------------
roundtrip("u32 u32 u32 u32 u32 {u32 u32 u32 u32 u32 u32 bytes[33]}xv18", (w) => {
  w.u32(1);
  w.u32(2);
  w.u32(3);
  w.u32(4);
  w.u32(3); // xv18 = the 5th u32
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 6; j++) w.u32(i * 10 + j);
    w.bytes(enc.encode("C".repeat(33)));
  }
});
roundtrip("u8 count {bytes[15] u8 u8 u8 u8 u16}xcount", (w) => {
  w.u8(2); // the count is a u8 here (PopupClub s40 op 1)
  for (let i = 0; i < 2; i++) {
    w.bytes(enc.encode("N".repeat(15)));
    w.u8(i);
    w.u8(1);
    w.u8(2);
    w.u8(3);
    w.u16(400 + i);
  }
});
roundtrip("u32 {bytes[15] f32}xv15 {f32 f32 f32 f32}x?", (w) => {
  w.u32(15);
  for (let i = 0; i < 15; i++) {
    w.bytes(enc.encode("D".repeat(15)));
    w.f32(i + 0.5);
  }
  for (let i = 0; i < 4; i++) w.f32(i * 1.25);
});
// named counts (GamePractice s40 36): xn1 / xn2 use the scalars named n1 / n2
roundtrip("u16 n1 {bytes[15] u16x6}xn1 u16 n2 {bytes[15] u16x6}xn2", (w) => {
  w.u16(2);
  for (let i = 0; i < 2; i++) {
    w.bytes(enc.encode("n".repeat(15)));
    for (let j = 0; j < 6; j++) w.u16(i * 6 + j);
  }
  w.u16(1);
  w.bytes(enc.encode("m".repeat(15)));
  for (let j = 0; j < 6; j++) w.u16(100 + j);
});
// capped count (MyItemShop s43 6144): min(scalar, 2)
roundtrip("u32 {u32 u32}xv87~2", (w) => {
  w.u32(9); // more than the cap
  w.u32(1);
  w.u32(2);
  w.u32(3);
  w.u32(4);
});

// --- -1 terminated chain (Channel / CreateChar_2 / MyItemShop s43 6070) -----------
roundtrip("u32 {u32 u32 u32 u32}x!=-1", (w) => {
  w.u32(5); // first link
  w.u32(1);
  w.u32(2);
  w.u32(3);
  w.u32(9); // next link
  w.u32(4);
  w.u32(5);
  w.u32(6);
  w.u32(0xffffffff); // end of the chain
});
roundtrip("u16 {u16 bytes[33] u16}x!=-1", (w) => {
  w.u16(0x1234); // first link
  w.u16(7);
  w.bytes(enc.encode("L".repeat(33)));
  w.u16(0xffff); // next link = end of the chain
});

// --- R1: the next group's bound is the last scalar of the previous group --------
// 8602: u16 count; { u16 bytes[33] u16 count2 { u16 bytes[15] } } * count
roundtrip(
  "u16 {u16 bytes[33] u16}x? {u16 bytes[15]}xcount",
  (w) => {
    w.u16(8602);
    for (let i = 0; i < 2; i++) {
      w.u16(i);
      w.bytes(enc.encode("A".repeat(33)));
      w.u16(1);
      w.u16(i * 7);
      w.bytes(enc.encode("B".repeat(15)));
    }
  },
  "u16 {u16 bytes[33] u16 {u16 bytes[15]}xcount}x?",
);
// 8367: outer xv28, inner xv17, then the rest of the outer body (R2)
roundtrip(
  "u32 u32 u32 u32 u32 {u32 u32 u32 bytes[33] u32 u32 u32}xv28 {u32 bytes[15]}xv17 {u32}xv28",
  (w) => {
    w.u32(0);
    w.u32(1);
    w.u32(2);
    w.u32(3);
    w.u32(2); // xv28
    for (let i = 0; i < 2; i++) {
      w.u32(1);
      w.u32(2);
      w.u32(3);
      w.bytes(enc.encode("T".repeat(33)));
      w.u32(4);
      w.u32(5);
      w.u32(2); // inner count
      for (let j = 0; j < 2; j++) {
        w.u32(j);
        w.bytes(enc.encode("P".repeat(15)));
      }
      w.u32(99);
    }
  },
  "u32 u32 u32 u32 u32 {u32 u32 u32 bytes[33] u32 u32 u32 {u32 bytes[15]}xv17 u32}xv28",
);
// ItemPopup 10: three levels
roundtrip(
  "u32 u32 u32 u32 u32 pad[4] u32 {u32 u16}x? {u16 u32}xcount {u32 u16 u16 u16 u32}xv12",
  (w) => {
    for (let i = 0; i < 5; i++) w.u32(i);
    w.pad(4);
    w.u32(9);
    w.u32(100);
    w.u16(2);
    for (let j = 0; j < 2; j++) {
      w.u16(j);
      w.u32(1);
      w.u32(7);
      w.u16(1);
      w.u16(2);
      w.u16(3);
      w.u32(4);
    }
  },
  "u32 u32 u32 u32 u32 pad[4] u32 {u32 u16 {u16 u32 {u32 u16 u16 u16 u32}xv12}xcount}x?",
);
// 6030: outer xv29 split around a fixed inner loop (R1 + R2)
roundtrip(
  "u32 {bytes[15] u8 u8 u32 u32 u32 u32 u32}xv29 {u32}x14 {u32 u32 u32 u32 u32}xv29 u32",
  (w) => {
    w.u32(1);
    for (let i = 0; i < 1; i++) {
      w.bytes(enc.encode("Q".repeat(15)));
      w.u8(1);
      w.u8(2);
      for (let j = 0; j < 5; j++) w.u32(j);
      for (let j = 0; j < 14; j++) w.u32(100 + j);
      for (let j = 0; j < 5; j++) w.u32(200 + j);
    }
    w.u32(7);
  },
  "u32 {bytes[15] u8 u8 u32 u32 u32 u32 u32 {u32}x14 u32 u32 u32 u32 u32}xv29 u32",
);
// a continuation fragment that ends in a scalar bounds the next group of the outer body
roundtrip(
  "u32 {u32 u32}xv4 {u32}xv5 {u32 u32 u32}xv4 {u32 u16}xv6",
  (w) => {
    w.u32(1); // xv4
    w.u32(10);
    w.u32(1); // xv5
    w.u32(20);
    w.u32(21);
    w.u32(22);
    w.u32(2); // the last scalar of the fragment bounds xv6
    w.u32(30);
    w.u16(31);
    w.u32(32);
    w.u16(33);
  },
  "u32 {u32 u32 {u32}xv5 u32 u32 u32 {u32 u16}xv6}xv4",
);

// --- named sub-opcode field -----------------------------------------------------
roundtrip("u8 subop bytes[15]", (w) => {
  w.u8(3);
  w.bytes(enc.encode("S".repeat(15)));
});

// --- annotation / alternatives are reported, not parsed --------------------------
for (const s of [
  "u32 u8 | v37: {v37 == 5: u32 bytes[15] u32 str; else: bytes[15] u32 str}",
  "u32 u8 || u32 u16 u32 bytes[15] u32 || u32 u16 bytes[15] u32",
  "u32 bytes[41] u32 {u32 u32}x? bytes[41] bytes[41] u32 {u32 u32}x? bytes[41] u32 {u32 u32}x?",
]) {
  const p = parseLayout(s);
  console.log(`info  ${s.slice(0, 70)}\n      warnings: ${p.warnings.join("; ") || "(none)"}`);
}

// --- truncation is reported -----------------------------------------------------
{
  const p = parseLayout("u32 u32 u32");
  const { warnings } = readLayout(new Uint8Array(9), p);
  console.log(`${warnings.length ? "ok   " : "FAIL "} short payload -> ${warnings.join("; ")}`);
  if (!warnings.length) failed++;
}

console.log(failed ? `${failed} FAILED` : "ALL OK");
process.exit(failed ? 1 : 0);
