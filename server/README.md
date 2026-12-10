# FSSB TW server (development implementation)

This is a TypeScript 7.1 / Bun 1.4.5 / SQLite development server for the TW 2013-04-16 client. It is a protocol-reimplementation work in progress, **not a complete or production-ready game server**. See [`../docs/protocol/AUDIT-server-coverage.md`](../docs/protocol/AUDIT-server-coverage.md) for implemented areas, hardcoded policy, evidence gaps, and unimplemented services.

## Run

```sh
bun install
bun run start
```

Default listeners: Auth TCP `10001`, zone/game TCP `10002`, plaintext observer TCP `10003`, UDP `10004`, HTTP status `8080`. The SQLite file defaults to `server/data/fssb.db` and is runtime data (ignored by Git).

Environment overrides: `FSSB_AUTH_PORT`, `FSSB_ZONE_PORT`, `FSSB_OBS_PORT`, `FSSB_P2P_PORT`, `FSSB_HTTP_PORT`, and `FSSB_DB`.

## Checks

```sh
bun run typecheck
bun test
```

The tests cover local invariants and selected documented wire vectors. They do not prove retail-client interoperability or complete protocol coverage. Unknown catalogued C2S opcodes are currently accepted/logged; they are not thereby implemented. Authentication is local SQLite development behavior, the MD5 manifest is empty, and the game simulation, publisher SSO, full HackShield flow, patch/crash services, and several content systems are not implemented.

## Opcode catalog

`src/protocol/opcodes.ts` is the checked-in generated catalog. There is currently no checked-in generator. Its integrity test pins 413 C2S, 526 S2C, and 134 P2P/observer catalog rows, uniqueness, and hexadecimal spellings; changes must be reviewed against the protocol volumes and those counts.
