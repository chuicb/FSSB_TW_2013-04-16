import { limits } from "./config.ts";
import { Session } from "./session.ts";
import type { SessionRepository } from "./storage/sessions.ts";

export interface ServerEvent {
  event: "opened" | "ready" | "closed" | "storage-error" | "session-close-error";
  id?: string;
  reason?: string;
}
export interface ServerOptions {
  hostname: string;
  port: number;
  sessions: SessionRepository;
  log?: (event: ServerEvent) => void;
}

/** The caller owns storage. Stop the listener before closing the underlying database. */
export function startServer(options: ServerOptions) {
  const sessions = new Map<string, Session>();
  let stopped = false;

  // Optional telemetry must not leak sockets, interrupt shutdown, or change protocol state.
  // Failed logging is deliberately not retried recursively; log durability belongs to the sink.
  function report(event: ServerEvent): void {
    try {
      options.log?.(event);
    } catch {
      /* Keep transport cleanup independent of telemetry. */
    }
  }

  const listener = Bun.listen<Session | undefined>({
    hostname: options.hostname,
    port: options.port,
    socket: {
      open(socket) {
        socket.data = undefined;
        if (stopped || sessions.size >= limits.connections) {
          socket.terminate();
          return;
        }
        const id = crypto.randomUUID();
        try {
          options.sessions.opened(id);
        } catch {
          report({ event: "storage-error", reason: "open" });
          socket.terminate();
          return;
        }
        const session = new Session({
          write: (bytes) => socket.write(bytes),
          close: () => socket.terminate(),
          event(event, reason) {
            if (event === "closed") sessions.delete(id);
            try {
              if (event === "ready") options.sessions.ready(id);
              else options.sessions.closed(id, reason ?? "closed");
            } catch {
              report({ event: "storage-error", id, reason: event });
              if (event === "ready") session.close("storage-error");
              return;
            }
            report(reason === undefined ? { event, id } : { event, id, reason });
          },
        });
        socket.data = session;
        sessions.set(id, session);
        report({ event: "opened", id });
      },
      data(socket, bytes) {
        socket.data?.receive(bytes);
      },
      drain(socket) {
        socket.data?.drain();
      },
      end(socket) {
        socket.data?.close("peer-ended");
      },
      close(socket) {
        socket.data?.close();
      },
      error(socket) {
        socket.data?.close("socket-error");
      },
    },
  });
  const timer = setInterval(() => {
    for (const session of sessions.values()) session.tick();
  }, 250);

  return {
    port: listener.port,
    get connections() {
      return sessions.size;
    },
    stop() {
      if (stopped) return;
      stopped = true;
      clearInterval(timer);
      try {
        for (const [id, session] of sessions) {
          try {
            session.close("server-shutdown");
          } catch {
            report({ event: "session-close-error", id });
          }
        }
      } finally {
        sessions.clear();
        listener.stop(true);
      }
    },
  };
}
