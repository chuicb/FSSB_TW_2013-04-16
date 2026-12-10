/**
 * Launcher HTTP surface (port 8080): minimal endpoints the FSLauncher / patcher
 * probes. Full PGFN download & RC4 patch-body serving (Vol 09 §4/§10.1) is
 * documented in AUDIT-server-coverage.md U10 — the patch password is runtime
 * derived and only the *file* server needs it; this surface serves status only
 * unless a patch tree is configured.
 */
import { log } from '../log';
import { PROTOCOL } from '../config';

export function handleHttp(req: Request): Response {
  const url = new URL(req.url);
  switch (url.pathname) {
    case '/':
    case '/status':
      return json({ server: 'fssb-tw', status: 'ok', protocol: PROTOCOL.SKIN_VERSION, build: Number(PROTOCOL.PATCH_BUILD) });
    case '/ping':
      return new Response('pong', { status: 200 });
    default:
      return json({ error: 'not found' }, 404);
  }
}

function json(obj: unknown, status = 200): Response {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8' },
  });
}

export function logHttp(req: Request): void {
  log.debug('http', `${req.method} ${req.url}`);
}
