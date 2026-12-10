/**
 * C2S dispatch table for the currently implemented subset of the 413 catalogued
 * opcodes. Handshake/auth/zone and basic lobby, NAT, observer, result, loading,
 * and chat paths are partial implementations; they are not a full game server.
 * Unmapped catalogued opcodes are accepted/logged for reverse-engineering only.
 * C2S 9000 is an empty-payload observer registration (not a no-op); only 7095
 * and 8302 are catalogued as genuinely empty no-op client opcodes.
 *
 * ⚠ U5 (AUDIT-server-coverage.md): payload semantics are client-derived; all
 * routing follows Vol 10 conventions and needs capture to confirm.
 */
import { log } from '../log';
import type { Session } from '../net/session';
import { Coder } from '../protocol/coder';
import { C2S_NAME } from '../protocol/opcodes';
import * as auth from '../services/auth';
import * as zone from '../services/zone';
import * as lobby from '../services/lobby';
import * as nat from '../services/nat';
import * as obs from '../services/observer';
import * as result from '../services/result';
import { createGameState, type GameState } from './state';

export const gameState: GameState = createGameState();

type Handler = (s: Session, p: Uint8Array) => void;

const table = new Map<number, Handler>();

function on(op: number, fn: Handler): void { table.set(op, fn); }

// ---- handshake ------------------------------------------------------------
on(10, (s) => {
  // C2S 10 → S2C 11 with fresh keys; then expect C2S 12
  const { coder, frame } = Coder.handshake();
  s.coder = coder;
  s.writeRaw(frame);
  s.state = 'await12';
  log.info('session', `${s.remote} handshake 10 → 11 sent`);
});
on(12, (s) => {
  // C2S 12: enable coded mode both ways (server already sends coded after 11)
  if (!s.coder) { s.close(); return; }
  s.coder.codedC2S = true;
  s.coder.codedS2C = true;
  s.state = 'ciphered';
  lobby.registerSession(s);
  log.info('session', `${s.remote} ciphered (12)`);
});

// ---- auth -----------------------------------------------------------------
on(15001, (s, p) => { auth.handle15001(s, p); lobby.registerSession(s); });
on(1001, (s) => auth.handle1001(s));
on(1005, (s) => auth.handle1005(s));
on(1002, (s) => zone.handle1002(s));
on(1003, (s, p) => zone.handle1003(s, p));
on(1004, (s, p) => zone.handle1004(s, p));
on(1023, (s, p) => zone.handle1023(s, p));

// ---- integrity gate & heartbeats -----------------------------------------
on(3407, (s, p) => zone.handle3407(s, p));
on(6382, (s, p) => zone.handle6382(s, p));
on(6387, (s) => zone.handle6387(s));
on(7072, (s, p) => zone.handle7072(s, p));

// ---- lobby / channel / room ----------------------------------------------
on(6006, (s) => lobby.handle6006(s, gameState));
on(6007, (s) => lobby.handle6006(s, gameState)); // re-request same reply
on(6008, (s, p) => lobby.handleChannelSelect(s, gameState, p));
on(6205, (s, p) => lobby.handle6205(s, gameState, p));
on(6206, (s) => lobby.handleRoomList(s, gameState));
on(7107, (s, p) => lobby.handle7107(s, gameState, p));
on(6044, (s, p) => lobby.handle6044(s, gameState, p));
on(6046, (s, p) => lobby.handle6046(s, gameState, p));
on(6053, (s, p) => lobby.handle6053(s, gameState, p));
on(6089, (s, p) => lobby.handle6089(s, gameState, p));
on(7101, (s) => lobby.handle7101(s, gameState));
on(6040, (s, p) => lobby.handle6040(s, gameState, p));
on(6014, (s, p) => lobby.handle6014(s, gameState, p));
on(6005, (s) => lobby.handle6005(s, gameState));
on(7303, (s, p) => lobby.handle7303(s, gameState, p));

// ---- NAT mesh -------------------------------------------------------------
on(32100, (s) => nat.startNat(s, gameState));
on(32101, (s, p) => nat.handle32101(s, gameState, p));
on(32103, (s, p) => nat.handle32103(s, gameState, p));
on(32107, (s, p) => nat.handle32107(s, gameState, p));
on(32109, (s, p) => nat.handle32109(s, gameState, p));
on(32113, (s, p) => nat.handle32113(s, gameState, p));
on(32115, (s, p) => nat.handle32115(s, gameState, p));

// Primary TCP observer-directory handoff (Vol 08 §2.1; exact 8B stream IDs).
on(8061, (s, p) => obs.registerPrimaryStream(s, p));

// ---- observer -------------------------------------------------------------
on(9000, (s) => obs.handle9000(s));
on(9002, (s, p) => obs.handle9002(s, p));
on(9003, (s) => obs.handle9003(s));
on(9004, (s, p) => obs.handle9004(s, p));
on(9005, (s, p) => obs.handle9005(s, p));
on(9009, (s, p) => obs.handle9009(s, p));

// ---- match result ---------------------------------------------------------
on(7051, (s, p) => result.handle7051(s, gameState, p));

// ---- default: accept, log once per opcode ---------------------------------
const logged = new Set<number>();

export function dispatch(s: Session, opcode: number, payload: Uint8Array): void {
  // Observer TCP is plaintext and has a disjoint opcode plane.
  const observerOpcode = opcode >= 9000 && opcode <= 9009;
  if (s.observerTransport !== observerOpcode) {
    log.warn('dispatch', `${s.remote} opcode ${opcode} on wrong transport`);
    s.close();
    return;
  }
  if (s.observerTransport && [9001, 9005, 9006, 9007, 9008].includes(opcode)) {
    log.warn('dispatch', `${s.remote} sent server-to-client observer opcode ${opcode}`);
    s.close();
    return;
  }
  // FSM guard: only 10 is legal pre-handshake; only 12 after S2C 11; then coded.
  if (s.state === 'await10' && opcode !== 10) {
    log.warn('dispatch', `${s.remote} C2S ${opcode} before handshake — closing`);
    s.close();
    return;
  }
  if (s.state === 'await12' && opcode !== 12) {
    log.warn('dispatch', `${s.remote} C2S ${opcode} before C2S 12 — closing`);
    s.close();
    return;
  }
  const fn = table.get(opcode);
  if (fn) {
    fn(s, payload);
    return;
  }
  if (!logged.has(opcode)) {
    logged.add(opcode);
    const name = C2S_NAME(opcode);
    log.info('dispatch', `C2S ${opcode} (0x${opcode.toString(16).padStart(4, '0')}) ${name} — accepted (UI/local opcode, no state change)`);
  }
}
