import { Coder, keyRequest, plainFrame, parseKeyRequest } from "./codec.ts";
const hex = (b: Uint8Array) => Buffer.from(b).toString("hex");
const skey = 0x11223344, ckey = 0x55667788;
const cli = new Coder(skey, ckey);
const srvTx = new Coder(skey, ckey); // server side of C→S
const srvRx = new Coder(skey, ckey); // server side of S→C
console.log("keyreq", hex(keyRequest(skey, ckey)));
const kr = keyRequest(skey, ckey);
const pk = parseKeyRequest(kr.subarray(8));
if (pk.skey !== skey || pk.ckey !== ckey) throw new Error("keyreq roundtrip");
console.log("hello", hex(plainFrame(10)));
for (let i = 0; i < 12; i++) {
  const num = 1000 + i;
  const n = (i * 3) % 17;
  const pay = new Uint8Array(n);
  for (let j = 0; j < n; j++) pay[j] = (i * 7 + j) & 0xff;
  const fr = cli.encodeFromClient(num, pay);
  console.log("h2c", hex(fr));
  if (srvTx.peekFromClient(fr) !== fr.length) throw new Error("server peek");
  const d = srvTx.decodeFromClient(fr);
  if (d.num !== num || hex(d.payload) !== hex(pay)) throw new Error("h2c roundtrip");
  const num2 = 2000 + i;
  const n2 = (i * 5) % 23;
  const pay2 = new Uint8Array(n2);
  for (let j = 0; j < n2; j++) pay2[j] = (i * 11 + j * 3) & 0xff;
  const fr2 = srvRx.encodeToClient(num2, pay2);
  console.log("c2h", hex(fr2));
  if (cli.peekFromServer(fr2) !== fr2.length) throw new Error("client peek");
  const d2 = cli.decodeFromServer(fr2);
  if (d2.num !== num2 || hex(d2.payload) !== hex(pay2)) throw new Error("c2h roundtrip");
}
console.log("OK");
