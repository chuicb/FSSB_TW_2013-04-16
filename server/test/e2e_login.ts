/**
 * 端到端：握手 → 1101 登入 → 1103 角色清單，全部走真實 TCP。
 *   node --experimental-strip-types server/test/e2e_login.ts
 */
import { createServer, connect } from 'node:net';
import { createCoder, decodeC2S, decodeS2C, encodeC2S, encodeS2C, keysFromHandshake } from '../src/coder.ts';
import { peekFrameLength, peekFrameLengthRx } from '../src/framing.ts';
import { Writer } from '../src/codec.ts';
import { buildLoginS2C, buildUserListS2C, parseUserListS2C } from '../src/ops/login.ts';
import { getAccount } from '../src/gamedata.ts';

const PORT = 20003;
const SK = 0x0badf00d, CK = 0x1234abcd;

// ---- 伺服器（與 src/server.ts 相同的邏輯，但固定金鑰以便驗證）---------
const server = createServer((sock) => {
  const st = { coder: createCoder(0, 0), queue: new Uint8Array(0) };
  sock.on('data', (chunk) => {
    const cat = new Uint8Array(st.queue.length + chunk.length);
    cat.set(st.queue); cat.set(new Uint8Array(chunk), st.queue.length);
    st.queue = cat;
    for (;;) {
      const total = peekFrameLength(st.coder, st.queue, 0);
      if (!total || st.queue.length < total) break;
      const frame = st.queue.slice(0, total);
      st.queue = st.queue.slice(total);
      const { kind, payload } = decodeC2S(st.coder, frame, total - 8);
      if (kind === 10) {
        const body = new Uint8Array(16);
        const put = (o: number, v: number) => { body[o]=v&0xff; body[o+1]=(v>>>8)&0xff; body[o+2]=(v>>>16)&0xff; body[o+3]=(v>>>24)&0xff; };
        put(3, SK ^ 0x453ab2f9); put(7, CK ^ 0x177eea12);
        sock.write(encodeS2C(st.coder, 11, body));
        st.coder = createCoder(SK, CK);
      } else if (kind === 12) {
        // ack
      } else if (kind === 1101) {
        const acc = getAccount(1)!;
        sock.write(encodeS2C(st.coder, 1101, buildLoginS2C(acc.characters[0], acc.characters[0].id, acc.characters[0].id, false)));
      } else if (kind === 1103) {
        sock.write(encodeS2C(st.coder, 1103, buildUserListS2C(getAccount(1)!.characters, false)));
      }
    }
  });
  sock.on('error', () => {});
});

// ---- 客戶端 ----------------------------------------------------------
let coder = createCoder(0, 0);
let buf = new Uint8Array(0);
type Phase = 'key' | 'login' | 'roles' | 'done';
let phase: Phase = 'key';
let receivedRoles = 0;
const finish = new Promise<void>((res) => {
  server.listen(PORT, '127.0.0.1', () => {
    const sock = connect(PORT, '127.0.0.1');
    sock.on('connect', () => sock.write(encodeC2S(coder, 10, new Uint8Array(0))));
    sock.on('data', (chunk) => {
      const cat = new Uint8Array(buf.length + chunk.length);
      cat.set(buf); cat.set(new Uint8Array(chunk), buf.length);
      buf = cat;
      for (;;) {
        const total = peekFrameLengthRx(coder, buf, 0);
        if (!total || buf.length < total) break;
        const frame = buf.slice(0, total);
        buf = buf.slice(total);
        const { op, payload } = decodeS2C(coder, frame);

        if (op === 11) {
          const k = keysFromHandshake(payload);
          coder = createCoder(k.skey, k.ckey);
          sock.write(encodeC2S(coder, 12, new Uint8Array(0)));
          // 1101：照原版格式組包
          const name = new TextEncoder().encode('tester');
          const body = new Writer()
            .i32(1).i32(name.length).bytes(name).i32(0).i32(0).i32(0).i32(0).f32(1.0)
            .i32(0).i32(0).build();
          sock.write(encodeC2S(coder, 1101, body));
          phase = 'login';
        } else if (op === 1101) {
          // 解回角色資料，確認欄位順序
          const acc = getAccount(1)!;
          const ch = acc.characters[0];
          // 前 8 bytes 是兩個 handle，接著是 nameLen（含結尾 0）
          const nameLen = payload[8] | (payload[9] << 8) | (payload[10] << 16) | (payload[11] << 24);
          const name = new TextDecoder().decode(payload.slice(12, 12 + nameLen - 1));
          console.log(`  <- 1101 角色「${name}」nameLen=${nameLen}`);
          sock.write(encodeC2S(coder, 1103, new Writer().i32(0).build()));
          phase = 'roles';
        } else if (op === 1103) {
          const chars = parseUserListS2C(payload, false);
          receivedRoles = chars.length;
          console.log(`  <- 1103 ${chars.length} 個角色：${chars.map((c) => `${c.name}(Lv${c.level})`).join(', ')}`);
          sock.end();
          res();
        }
      }
    });
    sock.on('error', () => res());
  });
});

finish.then(() => {
  server.close();
  const want = getAccount(1)!.characters.length;
  console.log(receivedRoles === want ? `PASS: 登入鏈完成，取得 ${receivedRoles} 個角色` : `FAIL: 只收到 ${receivedRoles}/${want}`);
  if (receivedRoles !== want) process.exitCode = 1;
});
