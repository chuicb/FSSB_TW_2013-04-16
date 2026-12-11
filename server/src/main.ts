/**
 * FSSB TW 2013 server entry — Type-safe, dependency-free Bun server.
 *
 * Listeners (config.ts endpoints):
 *  - TCP 10001 auth · TCP 10002 zone/lobby (all game C2S after handshake) ·
 *    TCP 10003 observer plane · UDP 10004 game/NAT/probe plane · HTTP 8080.
 * Auth/zone TCP uses a fresh CTCPPacketCoder handshake per connection. Observer
 * TCP is a separate plaintext Lurker transport (Vol 01 §1 / Vol 08 §2).
 */
import { CONFIG } from './config';
import { log } from './log';
import { getDb, closeDb } from './db';
import { Session } from './net/session';
import { heartbeatTick } from './services/zone';
import { handleUdp } from './services/udp';
import { closeObserverSession } from './services/observer';
import { disconnectSession } from './services/lobby';
import { gameState } from './game/handlers';
import { handleHttp, logHttp } from './services/http';

getDb(CONFIG.dbPath);

const sessions = new WeakMap<object, Session>();
const allSessions = new Set<Session>();

function serveTcp(name: string, port: number): void {
  const server = Bun.listen({
    hostname: '0.0.0.0',
    port,
    socket: {
      data(sock, data) {
        const s = sessions.get(sock);
        if (s) s.onData(data);
      },
      open(sock) {
        const s = new Session(sock, `${sock.remoteAddress}:${sock.remotePort}`, name === 'observer');
        sessions.set(sock, s);
        allSessions.add(s);
        log.info('net', `${name} connection from ${s.remote}`);
      },
      close(sock) {
        const s = sessions.get(sock);
        if (s?.observerTransport) closeObserverSession(s);
        if (s) {
          disconnectSession(s, gameState);
          s.close();
          allSessions.delete(s);
        }
        sessions.delete(sock);
        log.info('net', `${name} closed ${s?.remote ?? '?'}`);
      },
      error(sock, err) {
        log.warn('net', `${name} socket error: ${err}`);
        const s = sessions.get(sock);
        if (s?.observerTransport) closeObserverSession(s);
        if (s) {
          disconnectSession(s, gameState);
          s.close();
          allSessions.delete(s);
        }
        sessions.delete(sock);
      },
    },
  });
  log.info('net', `${name} listening on 0.0.0.0:${port}`);
  return server as unknown as void;
}

serveTcp('auth', CONFIG.auth.port);
serveTcp('zone', CONFIG.zone.port);
serveTcp('observer', CONFIG.observer.port);

// UDP game/NAT plane (Bun.udpSocket — async API)
void Bun.udpSocket({
  hostname: '0.0.0.0',
  port: CONFIG.p2pUdp.port,
  socket: {
    data(sock, data, port, address) {
      const rinfo = { address, port };
      const reply = handleUdp(data, rinfo);
      if (reply.payload) {
        if (reply.toMany) {
          for (const destination of reply.toMany) sock.send(reply.payload, destination.port, destination.address);
        } else if (reply.to) sock.send(reply.payload, reply.to.port, reply.to.address);
        else sock.send(reply.payload, port, address);
      }
    },
    error(_sock, err) { log.warn('udp', `socket error: ${err}`); },
  },
}).then(() => log.info('net', `game udp listening on 0.0.0.0:${CONFIG.p2pUdp.port}`))
  .catch((e) => log.error('udp', `bind failed: ${e}`));

// HTTP launcher surface
Bun.serve({
  hostname: '0.0.0.0',
  port: CONFIG.http.port,
  fetch(req) {
    logHttp(req);
    return handleHttp(req);
  },
});
log.info('net', `http listening on 0.0.0.0:${CONFIG.http.port}`);

// heartbeat tick every 10 s
setInterval(() => {
  const now = Date.now();
  for (const s of allSessions) {
    if (s.closed) { allSessions.delete(s); continue; }
    try { heartbeatTick(s, now); } catch (e) { log.warn('tick', `${e}`); }
  }
}, 10_000);

log.info('main', `FSSB TW server up — auth:${CONFIG.auth.port} zone:${CONFIG.zone.port} obs:${CONFIG.observer.port} udp:${CONFIG.p2pUdp.port} http:${CONFIG.http.port}`);

process.on('SIGINT', () => {
  log.info('main', 'shutting down');
  closeDb();
  process.exit(0);
});
