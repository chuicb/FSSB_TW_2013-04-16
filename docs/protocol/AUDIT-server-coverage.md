# Server coverage audit — verified against checked-in implementation

Audit date: 2026-12-10. Scope: `server/src/` as it actually exists, cross-checked against `PROTOCOL_SPECIFICATION.md`, Vols 01–11, `AUDIT-gap-register.md`, and `AUDIT-master-catalogue.md`. This document distinguishes implemented behavior from inferred behavior and open evidence gaps; passing local tests is not proof of compatibility with the retail client.

Legend: **Implemented** = code exists and has local executable coverage; **Partial** = path exists but behavior is deliberately incomplete or only a stub; **Unverified** = implementation follows inferred/client-derived rules and needs capture; **Not implemented** = no server feature exists.

## 1. Coverage and open doubts

| Area | Current state | Remaining doubt / evidence required |
|---|---|---|
| CTCP handshake 10→11→12 and coded TCP | Implemented in `protocol/coder.ts`, `net/session.ts`, `game/handlers.ts`; synthetic vectors and TCP local handshake smoke tested | No retail-client interoperability capture; real login through coded transport still needs end-to-end capture |
| Auth C2S 15001 / S2C 1004 | Payload parser/builder in `services/auth.ts`; SQLite account/ticket path | Credentials / publisher SSO / billing behavior is not validated against a live service; code token check is not equivalent to production auth |
| Zone enter 1002/1003/1023, zone S2C 1004 | Basic handlers in `services/zone.ts`; 20-byte zone reply tested | 1003 variant and ticket interpretation inferred from spec; no live client capture |
| Integrity gate 3407/3408 | Handler exists; manifest is intentionally empty (`MD5_MANIFEST=[]`) and returns N=0 | This bypasses file integrity checks; should not be represented as HackShield or full MD5 validation |
| Heartbeats 20000, 6382/6387, 7072 | Basic handlers exist; periodic S2C 20000 is now explicitly limited to primary CTCP sessions and never sent on plaintext observer sockets | Client timing and exact ack semantics require capture |
| Lobby, channel, room, chat | Partial handlers exist in `services/lobby.ts`; C2S 6006 now requires its documented zero int32; C2S 6008 validates its 4-byte shape but does not mutate channel membership or fabricate S2C 6007, since S2C 6009 join schema is incomplete; C2S 6205 accepts only documented 2/4-byte popup selections without mutating room state; C2S 7107 validates its documented 8-byte shape and treats the second int32 as opaque | S2C 6206 full fixed/variable schema and room-creation flow are unimplemented; protected-room password exchange is intentionally refused; join selector meaning and join/result semantics need client captures; no tested retail flow |
| NAT / UDP / observer | Relay/probe handlers exist in `services/nat.ts`, `services/udp.ts`; 32101 has an exact-length guard; 32103 parses token/result/IP/port fields at the documented offsets, validates the active token, and has a pinned schema test; C2S 32113 now validates exact length/status before host announcement, and S2C 32114 is built per recipient using that recipient's 32100 token; UDP 0x30/0x31/0x35 enforce documented lengths, 0x35 ACK advertises the configured server listener port, and in-memory relay/token registrations are capped and expire after 60s; STUN target is configurable; TCP close/error paths now clean up account/channel/room and observer session references | STUN endpoint/default are not live-verified; D1/D2 need packet captures; UDP 0x31's token registry still has no production caller; 0x35 now scopes registrations and D2 forwarding by documented relaySessionID, but tickets are unauthenticated at UDP ingress, playerCount is enforced as a cohort cap, but tickets remain unauthenticated at UDP ingress and D2 destination/header semantics plus cohort fan-out require capture validation; UDP 0x31 token registry still has no production caller; registrations have 60s TTL/capacity bounds; primary TCP C2S 8061 now associates the exact 8-byte stream IDs with the account, but spectator discovery replies (8060/8062/8065 routing) are not implemented; observer buffering/jitter and 9006/9007 payload behavior require capture; 9003 is absent/reserved; NAT endpoint/peer slot semantics and hardcoded engine/rate policy require captures |
| Match results / persistence | `services/result.ts` transactionally persists match and player rewards | S2C 7052 is deliberately suppressed rather than emitting a malformed guess: full documented 73-byte prefix, variable records/reward sections, real stat inputs, and reward formulas remain unimplemented/unverified |
| SQLite | Schema and runtime open in `db.ts`; account and minimal match persistence | No migration/version strategy or production seed data; no verified full shop/stage/mail/club schema |
| PGFN | Utility parser in `util/pgfn.ts` | No test against real archives; this is not a game-content serving endpoint |
| P2P composer and float16 | Implemented and unit tested against pinned vectors/bounds | Remaining opcode payloads/game simulation are not implemented by those codecs |
| HackShield game-side exchange | Not implemented; only documented 3407/3408 and heartbeat-related handlers exist | Real challenge/response/license path and deployment dependencies remain outside this server |
| Replay `.rep` | Not implemented; server does not read or write replay files | Writer-derived layout remains unresolved until a real sample is captured |
| Crash upload, patch manifest/file serving, IGA, club/shop/mail/stage content | Not implemented beyond minimal HTTP `/`, `/status`, `/ping` and generic opcode fallback | Need explicit scope/data and client captures/content sources |

## 2. Hardcodes / fixed policy values in the implementation

| Value / policy | Location | Status and risk |
|---|---|---|
| Build token `A187FC0631150D53`, skin `4.12`, patch build `23514`, HackShield gamekey `1017` | `config.ts` (`PROTOCOL`) | Fixed protocol/client constants; patch and gamekey are not currently used to emulate full launcher/HackShield services |
| SKEY/CKEY XOR masks `0x453AB2F9`, `0x177EEA12`; cipher schedule constants | `config.ts` `PROTOCOL`, consumed by `protocol/coder.ts` | Single canonical definition; protocol constants cross-checked against Vol 01; vector tested |
| Float16 1-4-11 behavior including exponent spill | `util/float16.ts` | Specimen tested; do not treat as IEEE binary16 |
| Channel names/IDs/levels/population, server entry weights | `config.ts` | Demo configuration, not recovered live-service values; configurable only by code/environment currently |
| Empty MD5 manifest | `services/zone.ts` | Intentional development bypass; must be populated before claiming integrity enforcement |
| Default STUN host/port `203.73.22.71:3478` | `config.ts` (`FSSB_STUN_HOST`, `FSSB_STUN_PORT`), consumed by `services/nat.ts` | Now deployment-overridable and host width is validated to prevent silent truncation; historical default is not live-verified and correct STUN service/reachability remains unknown |
| Default results/room behavior and fallback opcode acceptance | `services/result.ts`, `services/lobby.ts`, `game/handlers.ts` | Inferred approximations; potential client-visible incompatibility |

Catalogue-listed values such as grid sentinel `720895`, telemetry `0x7D76`, lag ceiling `0x2710`, and the dead constants are **not claimed to be implemented** unless an actual source reference exists; the present server has no documented use for several of them.

## 3. Known gaps and unimplemented opcode surfaces

- The dispatch table only implements a subset of the catalogued C2S opcodes. Unknown/catalogued-but-unmapped opcodes are accepted and logged once without protocol-specific handling; this is not equivalent to implementing all 413 C2S operations.
- No full game simulation, match state replication, shop inventory/purchase, mail, clubs, rankings, stage content, patcher download protocol, crash-report upload, or IGA service is present.
- Observer flows are partial; the existence of an opcode in a list does not establish successful stream registration or full broadcaster/viewer semantics.
- UDP relay support is partial and does not establish correct NAT traversal for all client network modes. D2 is forwarded verbatim to avoid making an unsupported header-layout assumption.
- Authentication is local SQLite-based development behavior, not Wasabii/publisher authentication. Passwords are now stored as salted scrypt hashes (legacy plaintext rows migrate on successful login), but auto-registration, lack of rate limiting, and ticket policy still require security review before public deployment.
- Several payload schemas and numeric defaults are inferred from client decompilation/spec docs rather than observed server captures.

## 4. Verification performed

- `bunx tsc --noEmit`: passed with TypeScript 7.1.1-rc.
- `bun test`: 24 tests passed / 0 failed (1,216 assertions): binary primitives including cp950 DBCS boundaries, composer bounds/checksum, CTCP handshake vector/cipher schedule and sequence rejection, float16 specimens, zone 1004 layout, password hashing/login integration, transactional match persistence, channel configuration/state consistency, HTTP status schema, and opcode catalog integrity.
- Local TCP smoke: C2S 10 → verified 24-byte S2C 11 header/body offsets → C2S 12 accepted. Observer smoke: plaintext C2S 9000 → 12-byte S2C 9001 with zero status and assigned stream IDs.
- Local HTTP smoke: `/status` returned `status: ok`.
- `git diff --check`: passed.

These checks validate only local implementation invariants and startup. **Completeness and real-client correctness are not established.** The outstanding evidence gaps above cannot honestly be closed without a client/server packet capture, known-good credentials/content, or additional implementation scope.
