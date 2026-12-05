// 合成資料驗證 API 契約及連續幀演算法；不代表網路輸入防護或實機互通。
import assert from "node:assert/strict";
import { Coder, keyRequest, parseKeyRequest, MAX_FRAME } from "./codec.ts";

let frames = 0;
for (const [skey, ckey] of [[0, 0], [0xFFFFFFFF, 0], [0, 0xFFFFFFFF], [0x11223344, 0x55667788]]) {
  const request = keyRequest(skey!, ckey!);
  assert.equal(request.length, 24); // already contains the 8-byte frame header
  const dv = new DataView(request.buffer, request.byteOffset, request.byteLength);
  assert.equal(dv.getUint32(0, true), 0);
  assert.equal(dv.getUint16(4, true), 11);
  assert.equal(dv.getUint16(6, true), 16);
  assert.deepEqual(parseKeyRequest(request.subarray(8)), { skey, ckey });
  const client = new Coder(skey!, ckey!);
  const server = new Coder(skey!, ckey!);
  // Includes key reply, empty payloads, every XOR tail length, and many key/sequence steps.
  for (let i = 0; i < 5000; i++) {
    const size = i === 0 ? 0 : i % 33;
    const payload = Uint8Array.from({ length: size }, (_, j) => (i * 7 + j * 13) & 255);
    const op = i === 0 ? 12 : (1000 + i) & 0xFFFF;
    const frame = client.encodeFromClient(op, payload);
    const state = JSON.stringify(server);
    for (let k = 0; k < 3; k++) assert.equal(server.peekFromClient(frame.subarray(0, 8)), frame.length);
    assert.equal(JSON.stringify(server), state, "peek must not advance keys or sequence");
    assert.deepEqual(server.decodeFromClient(frame), { num: op, payload });
    const response = server.encodeToClient(2000 + i, payload);
    const clientState = JSON.stringify(client);
    assert.equal(client.peekFromServer(response.subarray(0, 8)), response.length);
    assert.equal(JSON.stringify(client), clientState);
    assert.deepEqual(client.decodeFromServer(response), { num: 2000 + i, payload });
    frames += 2;
  }
  const large = Uint8Array.from({ length: MAX_FRAME - 8 }, (_, i) => i & 255);
  const frame = server.encodeToClient(65535, large);
  assert.equal(frame.length, MAX_FRAME);
  assert.deepEqual(client.decodeFromServer(frame), { num: 65535, payload: large });
  frames++;
}
console.log(`OK: ${frames} synthetic directional frames; keyRequest is a full frame; repeated peek is non-mutating`);
