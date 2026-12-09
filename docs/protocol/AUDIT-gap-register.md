# Gap Register — defects, doubts, hardcodes and unimplemented surfaces

**Purpose.** The volumes state what the client does. `AUDIT-inventory.md` records how each
claim was derived. Neither answers the question a re-implementer actually asks:

> *What in this specification is known to be wrong, what is merely unverified, what is
> hardcoded, and what the client does not implement at all?*

This file is that answer. Every row was cross-checked three ways — the volumes, the
binary/listing, and a tool output — in Pass 81. Nothing here is copied from memory.

---

## 1. Defects — claims that were wrong and are now fixed

| # | Defect | Class | Status |
| :--: | :--- | :--- | :--- |
| 1–9 | Numeric/structural errors in the original volumes: wrong offsets, wrong counts, wrong gate scope, misaddressed coder entries, five of nine Observer opcodes with absent literals | **numeric** | fixed |
| 10 | `9006`/`9007` given invented semantics | **narrative** | fixed |
| 11 | Playback-rate bands (`0.85×`/`1.00×`/`1.10×`) did not exist; the controller is integer-millisecond | **narrative** | fixed |
| 12 | NAT millisecond literals declared "fabricated" — they were real | **withdrawn** | retracted |
| 13 | `sub_A1A8D0` outer guard dropped, changing observable send behaviour | structural | fixed |
| 14 | `6621` counted as `8` B; it is a `6 × 8` loop = `48` B | numeric | fixed |
| 15 | *(unassigned — numbering skips)* | — | — |
| 16 | `P2P 1027` TX table stopped at `15` B; the wire truth is `19` B (four `float32`) | numeric | fixed |
| 17 | `rep-roundtrip-verify.py` declared `B_SLOT` and never asserted it | **tool** | fixed |
| 18 | `payload-length-derive.py` had no zero-agreement guard — a broken parse would print `agree 0` and exit `0` | **tool** | fixed |
| 19 | `opcode-spelling-census.py` ended with an unconditional `return 0` — a census that could not fail, so it could not detect a broken parse | **tool** | fixed |
| 20 | **seven `sub_XXXXXX` names cited an address INSIDE another function**, presented as if they were routines of their own | **structural** | fixed |
| 21 | **bare hex addresses cited as code that were mid-instruction, range ends with no clean endpoint, values masquerading as addresses, or pure invention** — e.g. `0x00C6E520` (`+0xD0` of `sub_C6E450`) as "`TCPClientConnect`", `0x00C39900` (`+0x110` of `sub_C397F0`) as a "base stub" for slot `43`, `0x00CCCF10` as `_AhnHS_HSUpdateEx` (no such symbol in this static image), `0x00B0FA10`–`0x00B0FED0` as a "Loaded Module & Hook Scanner" that does not exist, `0x010B3C24` (ASCII bytes) as the VSLobby vtable with `0x00A5E6E0` (`+0x200` of `sub_A5E4E0`) as its "TCP dispatcher", `0x00A2D910` as the `S2C 7052` handler, `0x00B0F700` as the `CSecureManager` dtor, plus unterminated range ends (`0x00C84000`, `0x00CCCF00`, `0x00CCFF50`), cited values (`0x000AFFFF`, `0x00800000`) treated as sites, and `0x00C70710` cited as the storage of the five-zero hole-punch datagram (they are stack-built inside `sub_C70710` and sent via `sendto`) | **structural** | fixed |
| 22 | **Pass 84's own rewrite of the C2S `40001` `$tourn` row misattributed the machine code it cited** — it called `0x00AE8D18` (case 11's `je`-to-epilogue guard) "case-10 arm end" and `0x00AE8D1E` "the case-11 arm"; the case-11 member read begins at `0x00AE8CF3`, the arm ends in a redundant second `cmpl $0x0,…; je` at `0x00AE8C74` guarding a dead arm that would print `"Tournament Setting failed!"` (`0x010B6124`) | **narrative** | fixed |
| 23 | **vol `09` hid behind a blanket exclusion from both citation checkers.** Re-checking it line by line found the `Tricod` region end `0x00CCCF00` (`+0x214` of `0x00CCCCEC`, mid-instruction — the exact unterminated end Pass 84 removed from vols 01/10) still cited as a bound, and `0x00402ECB` cited as the address holding `http://patch2k8.fsonline.com.tw/TWN/` when it is the `push` site of the `%s%s/` format string at `0x0041F2C8` — the URL is runtime-formatted from `Option.ini` `[PATCH]` and exists nowhere in `FSLauncher.exe`; and `0x0040B862` (the `push $0x2` of `TH32CS_SNAPPROCESS`) cited as the `CreateToolhelp32Snapshot` call site — the `call` is `0x0040B86F` → thunk `0x00415F5E` → IAT `0x00419058` | **structural** | fixed |
| 24 | **the Pass-87 updater chain was treated as one image when vol `09` cites two launcher-family PEs.** Its first `09` revision conflated the MD5 of the shipped `FSLauncher.exe` **file bytes** with the MD5 of the literal ASCII bytes `FSLauncher.exe`; described the launcher spawn range as process exit even though the range calls `0x00404AD0`, a shim to `MFC42.DLL` ordinal `4376`; treated the timer comparison as the post-increment value; treated worker result `1` as permission to proceed with the file swap instead of the `jne` path; and misfiled `_splitpath`/`sprintf` as part of the swap block. The `FSLauncherUpdator.exe` PE was also absent from the volume-09 classifier's image split until this pass, and absent from the mutation replica. The volume was rewritten from disassembly, `vol 01` line `29` now states that `FSLauncherVck_TWN.vck` Line 2 is the file-byte MD5, and the mutation harness copies both `FSLauncher.exe` and `FSLauncherUpdator.exe` | **structural / tool** | fixed |
| 25 | **two surfaces that authority depends on drifted apart without any check noticing.** `PROTOCOL_SPECIFICATION.md` §3A still advertised `14` fixed defects / Pass-80 accounting after the register had advanced to `20`, while `docs/protocol/tools/gap-register-verify.py` claimed to re-verify the register but did not read it, the SPEC’s tally line, or the mutation-test case list; §5.3 also still advertised the old `21`-of-`21` suite total. The tool now cross-checks the SPEC tally against the register tally and the register’s mutation count against `mutation-test.py`’s `CASES`, rejects the stale slash-form suite totals for `21`, `25` and `26`, and the SPEC no longer claims a fixed `11`+3 tooling breakdown | **tool / documentation sync** | fixed |
| 26 | **the mutation ledger itself named a tool that was not in it.** `AUDIT-inventory.md` Pass 76/77/78/79/80 recorded `rep-roundtrip-verify` as mutation-tested, but `mutation-test.py`’s `CASES` never contained a case for it; the gate premise check `p2p-gate-verify.py`—the one that proves the P2P arms are fixed at construction and never written through the CClientOption singleton—had no mutation coverage either. `rep-roundtrip-verify.py` now has an A-wire-size self-consistency case, and `p2p-gate-verify.py` has both a constructor-store case and a singleton-write case; the stale suite list now also rejects the `28`-of-`28` total | **tool / documentation synchronization** | fixed |
| 27 | **the “untestable” pass/fail verifier was excused on a false premise.** Pass 89 wrote that no source mutation could manufacture a masked wire byte without changing semantics, but `byte-semantics.py` does not require a realistic binary—it requires one function-scoped destination that a decomposer fills and that is then combined with a mask. One synthetic dead function appended to the listing makes its `[1]` bucket non-empty and must make it exit `1`. `byte-semantics.py` now has that case; the verifier also rejects the `31`-of-`31` stale suite total | **tool / documentation synchronization** | fixed |
| 28 | **the “manual census” was a broken writer finder, not merely an unclassified tool.** Its regexes accepted `==` as an assignment, captured across new-line boundaries, resolved the listing relative to the caller’s working directory, read it with the wrong encoding, and returned the number of writes as the process exit status. It now resolves the listing from its own path, reads cp936, requires an assignment operator (`=` not part of a comparison), limits right-hand sides to one line, suppresses zero/`nullptr` stores, exits `0` for a completed census, and accepts `--expect N` to make the result falsifiable. A dead slot-158 writer appended in a mutation must make it exit `1`; the verifier also rejects the `32`-of-`32` stale suite total | **tool** | fixed |
| 29 | **the harness’s “repo byte-identical” witness was narrower than its claim.** `mutation-test.py` hashed a named handful of files (the game PE/listing, the SPEC, the register, two volumes and the Lua constants) but not the launcher-family PEs, the tool sources, or the rest of the documentation/evidence tree; a modification anywhere else would still print `repo byte-identical: True`. It now hashes every evidence file in `docs/`, `work_dreamAI/`, the launcher-family PEs, the game PE/listing and top-level Markdown. The asset/pak archives remain outside the replica and outside this witness by construction; the check prints `evidence files byte-identical`, not an unqualified repository claim | **tool / documentation synchronization** | fixed |
| 30 | **the front page was never re-accounted for Volume 11.** The SPEC lists Vol `11` under “Volume”, yet the intro still claimed “**`10`** modular volumes” (there are **`11`**, both as table rows and as `docs/protocol/` files), and every harness number Vol `01`, Vol `10`, Vol `11`, the SPEC and the inventory’s confidence ledger carried was inflated by the same slip: the `38` header-only `S2C` handlers were counted twice — `334` were treated as non-zero and added to `38` again, yielding `372` sized bodies, a `372 × 15 + 3,950 = `9,530` B` synthetic `.rep`, `767/767` round-trips (`334+38+395`, counting the `38` twice) and a SPEC Vol-11 row advertising `730` opcode round-trips (matching nothing). The census both files quote as their authority was self-consistent — `296` exact fixed (`293` pure `N B` + `3` `N B + NUL-terminated string` whose `READ` rows are fixed) + `38` header-only = `334` in all, fixed non-zero payload sum `3,950` B, `296 + 38 + 395 = `729` round-trips, `334 × 15 + 3,950 = `8,960` B` — and the master tables re-derive it mechanically. All occurrences corrected; `harness-accounting-verify.py` now re-derives the census from the three `S2C` master tables and pins the corrected figures in all five files | **numeric / documentation synchronization** | fixed |
| 31 | **the dispatcher census drifted in two directions at once.** (a) **Three surfaces still claimed the `Game` P2P receiver dispatches `82` opcodes** — Vol `01` §5 (a dispatch summary that also credited Game with `5014..5015`, Host-only opcodes by the documented top-end disjointness), the SPEC Vol-08 row (`[`82`]`) and the SPEC §14 item (`82` P2P RX cases) — against the reconciled `83` that Vol `08`, `dispatch-coverage.py` and `AUDIT-inventory.md` §23.2 all state (`47` `1001`-based + `29` `6501`-based + `4` direct-switch `1305`/`5011`/`5013`/`6500`, plus `1300`, `20005`, `20006`). All corrected; Vol `01` now enumerates the split. (b) **the `dispatch-coverage.py` documented-opcode witness accepted any numeric first-column cell as documentation** — its regex matched the `$lv..$OMT` cheat-command ids and the Vol `08` wire-layout field ordinals — so the printed `1,079` denominator the inventory cited as “numeric opcode rows” was not opcodes, and a dispatched opcode could have been certified by an unrelated table row. The witness now admits only `### C2S`/`### S2C`/`### P2P` headings, bold master-table opcode rows and local disconnect event `5` — `1,043` documented opcode numbers (`1,033` distinct heading numbers + nine Observer opcode-table rows + event `5`) against `168` dispatched — and the inventory §23.3 sentence was corrected to match | **numeric / documentation synchronization + tool witness** | fixed |
| 32 | **the harness witness was still a curated list, one level down.** Pass 92 expanded the watch to `docs/`, `work_dreamAI/`, top-level Markdown and the game PE/listing — but the volumes and SPEC cite more evidence than that: the shipped DreamAI bytecode (`dreamAI/script/*.lub`, the files whose `a2` values and `.lub`-to-minigame table Vol `08` prints), the whole `HackShield/` update stack (Vol `09` §10 prints the size and MD5 of every file in it), and the root-level configuration the volumes quote (`Option.ini`, `game.cfg`, `project.xml`, `Launcher.mst`, `Fullfileinfo.patch`, `HackShield.hsb`, `JCPatchLib.dll`, `libdfp.dll`, `errorreport.dll`, `BugTrap.dll`, `DSETUP.dll`, `cwebpage.dll`). None was hashed, so a tool or harness bug could have modified any of them with `evidence files byte-identical` still printing `True`. `watched()` no longer curates: it enumerates `git ls-files -z` and hashes every tracked file except the `.pak`/`.zip` archives and the `res.zip.NNN` bundle (never in the replica, never read), hashing up to `16 MB` per file; the game listing is watched regardless of size. A failed enumeration or a vanished tracked file is a hard error, not a fallback. The run now prints `evidence files watched: N` — currently `1,980` files (~`458` MB, digest ~`1.5 s`) | **tool / documentation synchronization** | fixed |
| 33 | **the option-table verifier could neither finish nor fail.** (a) The runtime-mutator scan issued **`208` full-file regex passes** over the `55` MB listing plus an O(file) newline count per match — a full tool run never completed inside a `120 s` timeout, and this tool’s two suite baselines dominated the entire mutation suite. It now does one pass over the listing with a newline index (`bisect`); the whole tool runs in ~`1.3 s`. (b) Its two load-bearing premises were advisory: a non-branch-free constructor only printed `WARNING` and certified last-write-wins anyway, and a runtime-mutable slot set other than `{96,112}` only printed `NOTE` and still exited `0`. Both are hard failures now — `{96,112}` is the documented premise of Vol `02` §2, and a third mutable slot is a spec bug to surface, not a remark. The new mutation case appends a dead `dword_11B6A68 = 1;` store (slot `158`, byte offset `632`); the tool must report `{96,112,158}` and exit `1` | **tool** | fixed |
| 34 | **the payload-length deriver read one composer window once, for every opcode in its function.** Every `possible_ctor_or_dtor_0` match was paired with the span from the **first** ctor in the function to the first dtor, so a two-ctor function reported the first opcode’s span for both: `sub_A15760` (the `20005` Ping `sub_C6F800` → `4` B, then the `6708` snapshot built via `sub_A39B30`) reported `6708` as a `4`-byte builder and a “differ” against Vol `08`’s documented `0` B (Req). Three companion defects in the same tool: (a) **zero-write builders were silently dropped** (`if n:`), so the `24` opcodes whose only builders are empty (`1037`, `1245`, `5011`–`5015`, `6606`–`6662`, `6708`) never entered the census — the derived census printed `83` against the `106` distinct literal opcodes §41.1 documents; (b) **constant-bound `for` bodies were counted once** (`6621` is `6 × 8 = 48` B, not `8`); (c) **variable-width `sub_C6F530(…, Size)` memcpy width was uncountable** (the size is a call-site argument), which is why `6704` derived `7` B instead of `22`. And a non-gate conditional arm (`6704`’s `this+878`, `6601`/`6633`) was silently counted instead of reported `arm-dependent`. After the fix: **`106` derived / `95` agree / `0` differ / `3` no doc length (`1101`, `1103`, `1300` — Vol `08` documents them as formulas, not numerals) / `5` builders disagree (`1027` `[15,19]`, `1031` `[17,21]`, `1244` `[0,2]`, `6619` `[0,4]`, `20005` `[4,8]` — all five in Vol `08`’s per-builder tables) / `3` arm-dependent (`6601`, `6633`, `6704` — all three documented as variable length)**. A new mutation case deletes the `20005` window terminators (`sub_A1A8D0` + `possible_ctor_or_dtor_2(v79)`) so the window runs into the `6708` ctor; a structural invariant (no composer ctor inside a window) bails out with exit `1` rather than deriving it | **tool** | fixed |
| 35 | **the SPEC still advertised the duplicate as distinct opcodes.** `Vol 05` and `Vol 06` both document `S2C 6030` (`0x178E`) — `139 + 153 + 235 = 527` section headings over the three S2C volumes, one opcode documented twice (Vol `05` is the authoritative entry, cross-linked from Vol `06` by design; `totals-reconcile.py` whitelists the dup). Vol `10` §9.2 classifies `526` handlers; the SPEC headline sentence correctly says `526` distinct — but the SPEC’s own **§2 plane table** said the `Primary Game TCP` `S2C` plane carries **`527`** distinct opcodes and **§14 item `33`** opened “All `527` Are Now Classified”, against its own formula (`296 + 186 + 38 + 4 + 2 = 526`), the inventory §30.2/§40.2 subtraction (Vol `06` `153` headings − `6030` = `152`), and the measured headings. Both surfaces now say `526` distinct with `527` explicitly scoped to **section headings**. The drift survived because `totals-reconcile.py` measured the per-plane parts and asserted only the grand total — nothing read the §2 cell. The tool now parses that cell and fails when it disagrees with the measured `526`; a new mutation case reverts it to `527` and verifies the guard | **documentation / synchronization** | fixed |
| 36 | **the SPEC’s own §2 “Total Across Client Suite” row could not reproduce its own headline.** It read **`1,069` Wire / HTTP Opcodes** (+ `4` UDP probes) — but `1,069` is the sum of the table’s own component cells (`413` + `526` + `4` + `5` + `6` + `4` + `111`), which excludes BOTH the `4` UDP probes AND the S2C local disconnect event `5` the S2C cell excludes in writing (**`526`** (+ local **`5`**)). Adding only the probes yields `1,073`, never the `1,074` the §1 headline states. The row was read by no tool, so nothing had a chance to notice. The row now names both exclusions (`+ 1 local disconnect event 5 + 4 UDP probes = 1,074`), and `totals-reconcile.py` now parses every component cell, asserts the cells sum to the stated total, re-checks the `+1 +4` delta against the headline, pins the S2C row’s `+ local 5` exclusion, and requires both exclusions to be named in the Total row; a new mutation case reverts the stated total to `1,070` and verifies the guard | **numeric / documentation synchronization** | fixed |
| 37 | **the advertised fixed-defect tally was itself stale and unchecked — it said `31` while its own table held `33`.** Defects `32`–`35` were added in later passes and the tally line / SPEC §3A were never advanced past `31`; the tool whose contract is “the register, this SPEC section and the mutation-test case list are kept in agreement” compared only the register and SPEC copies of `31` with each other and never re-derived the count from the defect table it summarizes. The verifier now expands range rows (`1–9` ⇒ `9`), counts the table’s `fixed` rows, and requires the result to equal the advertised tally (`33` before this pass, `35` after it) — and the stale-suite lint now also rejects the obsolete suite references from the two previous passes; a new mutation case flips one table row’s status to `open` and verifies the guard | **numeric / documentation synchronization + tool** | fixed |
| 38 | **every front-end surface carried a `6708` closed form its own volume contradicted.** Vol `08`’s master table, its §4.0.2 closed-form table and two summary bullets, Vol `01`’s framing note and SPEC §14 items `16`/`35` all stated `98 + 44·N` for `FullMatchStateSnapshot` (floor `>= 118` B), while the authoritative §4.0.2 “Resolved Exact Wire Offsets” note and the RX rows it summarizes re-derive **`102`-B fixed prefix** (`+0x62 int32 actorCount`, bound `for (i = 0; i < v50; ++i)`) **+ `48`-B actor records** (`+0x66+48*i`, twelve `4`-B fields) **+ `8`-B TW footer** (`dword_11B6A6C != 0`, the TW `opt_idx_159 == 1` case) ⇒ **`102 + 48·N`** bare, **`110 + 48·N`** in TW. The listing confirms all three in `sub_A3A220` (`2*i32 + 2*u8 + 2*u32 + 17*f32 + 4*i32`, `i < v50`, `if (dword_11B6A6C != 0)`). The smallest *legal* TW snapshot is `110` B; a 6-player court is `390` B (`398` with the tail). All live surfaces corrected (`AUDIT-pass27.md` retained as historical); `p2p-6708-verify.py` re-derives the closed form from the RX rows — prefix cumulativeness ending at `0x66`, actorCount at `+0x62`, `17` `float32`, twelve loop rows tiling `+0x00..+0x2C`, the `dword_11B6A6C` gate, the `2 × u32` tail — and bans the stale formula/bounds outside the explicitly-marked historical note; two new mutation cases revert the master cell and one loop stride. | **numeric / documentation synchronization** | fixed |
| 39 | **the Vol `03` master table's `1003` cell promised sizes no sender emits.** It read `246` B (`0xF6`) Zone Handoff / `250` B (`0xFA`) Auth Login (`262` B w/ PCBang); the detail section and the listing back exactly `246` B (Variant 1: `v13[205]` header + `16` B `inet_ntoa` + `4` B `uClientNetFlag` + `21` B `szServerAuthTicket`), `226` B (Variant 2: `205` B header + `char localIP[16]` + `uint32 uClientNetFlag` + `uint8 bIsReconnect`) and `176` B (Variant 3: `135` B compact header + `localIP[16]` + `uClientNetFlag` + `szServerAuthTicket[21]`); Vol `10` agrees, and the initial auth login is `15001` (`197` B). No `250`/`262` path exists anywhere in the repo (the only `250` occurrences are crypto/transport offset tables, not packet bodies). Cell corrected to the three variant sizes | **numeric / documentation synchronization** | fixed |
| 40 | **the Vol `03` master table's `6053` cell under-called both senders by `2` B.** It read `15` B (`0x0F`) or `19` B (`0x13`); both senders stage into a `_BYTE v177[17]` / `v253[17]` buffer filled by `memcpy(..., sizeof(staging))`, so the Room variant (`0x0081BD40`) sends `17` B, or `21` B when it appends `int32 roomOptionParam` (`4` B, `roomMode in {0, 5}`), and the VSLobby variant (`0x00A95C90`) always sends `17` B. The section's write rows already showed `17` B staging; only the cell disagreed. Cell corrected to `17` B (`0x11`) or `21` B (`0x15`) | **numeric / documentation synchronization** | fixed |
| 41 | **the Vol `03` master table's `6440` cell was off by one.** It read `7 + strLen` B while the row's own short description, the detail section and the listing all give `8 + strLen` B: `+0x00 int32 clubID` + `+0x04 uint8 action` + `+0x05 uint8 lenPlus1` (`v12 = strlen(Str) + 1`) + `+0x06 char str[v12 + 1]` (`strLen + 2` B via `memcpy(v10, Str, v12 + 1)`) = `6 + (strLen + 2) = 8 + strLen` B. Cell corrected to `8 + strLen` B | **numeric / documentation synchronization** | fixed |
| 42 | **the Vol `03` master table's `6892` cell invented two sizes.** It read `12` B (`0x0C`) or `16` B (`0x10`); the only documented sender (`0x00769B10`, `sub_769B10`) stages `_BYTE v9[2]` (`slotCategory`, `isEquip`) + `int v10` (`itemOrCardCode`) and, when `a3 == 1`, an extra `char v11` (`v11 = ++v14`) written before the send, so the body is `6` B (`a3 != 1`) or `7` B (`a3 == 1`) — exactly what the row's own short description already said. Cell corrected to `6` B (`0x06`) or `7` B (`0x07`) | **numeric / documentation synchronization** | fixed |
| 43 | **the Vol `04` master table's `8005` cell promised a `9` B packet that no sender emits.** It read `8` B (`0x08`) or `9` B (`0x09`); all eight send sites enumerated in the listing emit `8` B (`0x00645C50` / `0x0069F880` / `0x00712AE0`'s `a2 != -1` arm — `v4[2]` int32 pairs), `12` B (`0x00645C50` / `0x00AAD920` — `[mode, a2, a3]` int32 triples), `14` B (`0x00712AE0`, `a2 == -1` with TW `dword_11B6A84 != 0`: `int32 quickMatchMode` + `1` B filter + `4` B + `4` B + `1` B flag), or `13` / `21` B (`0x00AAD920`, TW `dword_11B6A84 == 1` / `dword_11B6B20 == 0`: `int32` + `(int32 7, int32 7, uint8)` = `13` B, or `int32` + `(uint64[2], uint8)` = `21` B). Cell corrected to `8` B (`0x08`) / `12` B (`0x0C`) / `13` B (`0x0D`) / `14` B (`0x0E`) / `21` B (`0x15`) | **numeric / documentation synchronization** | fixed |
| 44 | **the Vol `04` master table's `8007` cell carried a phantom `` `0 + 4*1` B (Dynamic) `` clause.** All four send paths (`0x005E10A0`, `0x008124F0`, `0x00AAE220` direct, and the generic `4`-B wrapper `sub_836BF0` at `0x0082EA75`) emit a fixed `4` B `int32` `0`; no variable-width code path exists anywhere. Cell corrected to `4` B (`0x4`) — the phantom clause also contradicted the row's own short description (`(4` B)`). | **numeric / documentation synchronization** | fixed |
| 45 | **the Vol `04` master table's `9156` cell read byte offsets as sizes.** It read `15` B (`0x0F`) or `19` B (`0x13`); those are the `+0x0F` (`msgLen`) and `+0x13` (string) field offsets of the documented layout, not sizes. The only sender (`0x00A690C0`, `sub_A690C0`) emits `15` B `targetGameID` + `4` B `int32 msgLen` (`1 <= msgLen <= 1023`) + `msgLen + 1` B NUL-terminated `szMessage` = `20 + msgLen` B — matching the section, Vol `10` and the row's own short description. Cell corrected to `20 + msgLen` B (`1 <= msgLen <= 1023`), and the row reclassified `formula/variant` (census plain `395 → 394`, variant `18 → 19`); Vol `11`'s executed `395 / 395` is retained as the historical record and `9156` documented as joining the excluded-sender set (Vol `11` §3.2, census docstring) | **numeric / documentation synchronization** | fixed |
| 46 | **the Vol `03` master table's `6069` cell implied a discrete `21` B variant and under-described an opcode with seven documented sub-forms.** It read `20` B (`0x14`) or `21` B (`0x15`); no discrete `21` B send exists — `21` B arises only as the `i = 1` member of the documented `17 + 4*i` B family (`0 <= i <= 12`); the documented surface is `8` / `12` / `16` / `17 + 4*i` / `20` / `24` B and `55 + 4*slotCount + msgLen` B (Item Gift / Present Request). Cell rewritten as the full enumeration | **numeric / documentation synchronization** | fixed |
| 47 | **the Vol `04` master table's `32107` subsystem cell and the `### C2S `32107`` heading both advertised `12 + 23*N` B.** The per-peer record is `41` B (`char peerGameID[15]` + `char connectedIP[16]` + `uint16 connectedPort` + `int32 rttMs` + `int32 probeCount`), so Variant 2's body is `12 + 41*peerCount` B (`0x00AEF630`; `Variant 1`, `0x0083D520` / `0x00AA5B70`, sends `4` B on `sessionToken` mismatch). Vol `10` and the master cell itself already said `41*N` — only the two summary surfaces said `23*N`. Both corrected to `12 + 41*N` B | **numeric / documentation synchronization** | fixed |
| 48 | **the inventory's confidence ledger still advertised the defect tally `35` while the register had advanced to `36`** (Pass 103, defect `38`). The row claiming "the advertised `35` equals the derived `35`" was the same synchronization-class failure as defects `25`/`37`, one document further out — a number no tool read. Updated to the current `46` (this pass) and re-stated in the same cell | **numeric / documentation synchronization** | fixed |
| 49 | **the Vol `08` §4.0.2 closed-form table decomposed its own `6707` closed form wrong.** The row read `u32 playerId + u32 flag + 23 × u32 stats = 104 B per player` — an arithmetic contradiction (`4 + 4 + 23 × 4 = 100`) and a schema contradiction (the RX rows tile `+0x04+104*i+0x00..+0x64`: `uint32` + `int32` + `24 × float32` = `4 + 4 + 96` = `104` B). Both the closed form and the `>= 108` residual defect note were right; the parenthetical example was not. All other §4.0.2 decompositions re-check clean (`1101`: `4+4+4+5×4+4+4 = 40`; `1300`: `1+1` + `2·slotCount`; `6601`: `3×u32` + `2..3×u32`; `6704`: `3×u8` (+`u32`+`char[15]`) ⇒ `3`/`22`). Row corrected; `tools/p2p-closedforms-verify.py` added — pins the five closed forms (`1101`, `1300`, `6601`, `6704`, `6707`) across Vol `08` (master, §4.0.2, detail section), Vol `01` and SPEC item `35`, re-derives the `6707` record from its RX rows, and bans `23 × u32 stats` repo-wide | **numeric / documentation synchronization** | fixed |
| 50 | **Vol `10` §6.1 cited `C2S 7005`/`7025` as the loading-progress report and left the broadcaster mirror unannotated `C2S 9004`.** `7005` does not exist as an opcode and `7025` is the `3D VSLobby Plaza` advisory `T_MSG_MATCH_001`. The real report is `C2S 7303` (`4` B `int32`, every `10%`) with `S2C 7304` (`19` B `[char gameID[15], int32 percent]`) broadcast to the loading layer, matching §5 of the same volume; `C2S 9004` annotated as Broadcaster Upload Frame (`sub_B0BD80`, `OBS`/Observer plane) | **citation / documentation synchronization** | fixed |
| 51 | **Vol `09` named `C2S 6025`/`S2C 6026` (equip), `C2S 5003`/`S2C 5004` (inventory), `C2S 6106`–`6130` (shop purchase) and `S2C 7052` (match result drops) as the `itemshop.txt` ItemCode carriers.** Wrong direction and nonexistent opcodes throughout: `6025` is `S2C`-only, `5003`/`5004` do not exist, the `C2S 6106`–`6130` shop band does not exist (`6106` is `S2C`-only), and `7052` is `Extended Match Box-Score & Reward Result`. The documented carriers are `itemCount × uint32 itemCode` in `S2C 6017`, `+0x04 int32 itemCode` in the `S2C 7084`/`S2C 7090` treasure-outcome parser (Vol `10` §3A), `itemOrCardCode` in `C2S 6892`, and the purchase family `C2S 6065`/`S2C 6066`, `C2S 6351`/`S2C 6352`, `C2S 6361`/`S2C 6362` | **citation / documentation synchronization** | fixed |
| 52 | **Vol `09` cited `S2C 8008`, `C2S 8011`, `S2C 7002` (inventory row) and `S2C 6041`, `S2C 7002`, `S2C 8008`, `P2P 1101` (§6.5C catalog intro) as the `stage.txt`/`StageIndex` wire carriers.** `8008` is a `3D VSLobby Plaza` advisory, `8011` is a `C2S` cancel-team-match push, and `7002` does not exist. The actual carriers are `C2S 6040` (map cycle) ↔ `S2C 6041` (Court Map Cycle Sync) | **citation / documentation synchronization** | fixed |
| 53 | **Vol `09` cited `S2C 6880`–`6889` and `C2S 6882` as the mission/quest wire IDs** (`mission.pak` row). The `S2C 6880`–`6889` band does not exist in any wire master (`6880`/`6882` are `C2S`). The real family is `C2S 15007`/`C2S 15009`/`C2S 15011` ↔ `S2C 15008`/`S2C 15010`/`S2C 15012` | **citation / documentation synchronization** | fixed |
| 54 | **Vol `09` cited `S2C 8490`–`8499` / `C2S 8491`–`8496` as the Coach Card texture wire IDs** (`coachcard.pak` row). That band is `3D VSLobby Plaza`/`Global Session` signals (`8496` `T_MSG_MATCH_058` advisory, `8498` `2`-Field Sync) and `8499` an unlabelled `In-Game Match` push — none carries a `CardCode`. The real band is `S2C 6803`–`S2C 6828` / `C2S 6800`–`C2S 6830` | **citation / documentation synchronization** | fixed |
| 55 | **Vol `09` cited `S2C 6001`, `S2C 7004`, `S2C 8008`, `S2C 6890`–`6899` as the `title.pak` `titleId` carriers.** `6001` and `6899` do not exist, `7004`/`6890` are `C2S`, `8008` is a `3D VSLobby Plaza` advisory. No documented wire opcode carries `titleId`; titles render through the Achievement & Baller Title emblem system (`opt_idx_172`, `ui_achievement.bml` / `sprite_title_icon`) | **citation / documentation synchronization** | fixed |
| 56 | **Vol `09` §6.5A cited `C2S 3411`, `S2C 3006`, `S2C 6001`, `S2C 7004`, `S2C 8008` as the `FaceID >= 9` carriers.** `3411` and `6001` do not exist, `3006` is Paper Mail Delivery Result, `7004` is a `C2S` `In-Game Match` push, `8008` is the `3D VSLobby Plaza` advisory — none carries a `FaceID`. The real carriers are the special-char creation family `C2S 8043`/`C2S 8051`/`C2S 8053`/`C2S 8716` ↔ `S2C 8044`/`S2C 8052`/`S2C 8054`/`S2C 8717` and the roster syncs `P2P 1101` (explicit `3 × int32 (charId, charType, faceId)` at `+0x0C+nameLen`) / `P2P 1103` | **citation / documentation synchronization** | fixed |
| 57 | **Vol `09` §6.5 cited `C2S 6113`–`6121`, `S2C 6112`–`6122` and `S2C 8008` skill bitmasks as the `skillshop.txt` carriers.** `6112` does not exist; `8008` is not a skill-bitmask carrier. Actual: `C2S 6113`–`6121` buy requests, `S2C 6114`–`6122` shop result syncs, `S2C 6030` member skill bitmasks (`skillMaskA`–`skillMaskE`, Layer `0x178E`), `P2P 1026` (SkillTrigger / FreestyleActivate) retained | **citation / documentation synchronization** | fixed |
| 58 | **Vol `09` §6.5 cited `C2S 6131`–`6137` / `S2C 6130`–`6138` as the `trainingshop.txt` carriers.** `6137`/`6138` are unassigned, `6136` is unassigned, `6134` is `C2S`. The only documented training-shop buy triggers are `C2S 6131`/`C2S 6133`, with result syncs `S2C 6130`/`S2C 6132`/`S2C 6135` | **citation / documentation synchronization** | fixed |
| 59 | **Vol `09` §6.5 cited `C2S 6861`–`C2S 6871` / `S2C 6860`–`S2C 6872` as the `actionslot.txt` carriers, and §6.5 printed `Code` upper bound `20100111`.** The `6860`–`6872` band is unassigned in both directions in every wire master; the only documented wire carrier is `C2S 9110` (`emoteOrActionID`, Vol `04` §9110). And the `Code` span is `10000001`–`20200016` — the `20200011`–`20200016` block holds the `6` `基本連動示威` linked-taunt records (verified against the extracted `actionslot.txt`), which `20100111` omitted | **citation / documentation synchronization** | fixed |
| 60 | **Vol `09` §6.5 cited `S2C 6803`–`6809`, `S2C 8490`–`8499` and `C2S 8491`–`8496` as the `coachcardshop.txt` carriers** (and the `coachcard.pak` row and `coachcard.pak` carrier repeated the `849x` band). None of the `849x` band carries a `CardCode`: `8496` is `T_MSG_MATCH_058` advisory, `8498` `2`-Field Sync, `8499` an unlabelled `In-Game Match` push. Actual: `S2C 6803`–`S2C 6828` coach-card bag/shop syncs (`6803`/`6807` are `Coach Card Bag Sync` `cmdId=0/1`, `6805` a `10`-Field Sync) and `C2S 6800`–`C2S 6830` coach-card shop requests (`6800` `u32,u32,bytes` push, `6826` `button_use_` equip, `6830` `button_back` exit, paired `S2C 6831`) | **citation / documentation synchronization** | fixed |
| 61 | **Vol `01` cited `S2C 1004` / `S2C 6007` as the Game Server IP/Port handoff.** `1004` is `Account Login & Zone Handoff Auth Result` — its success path issues the `char[21]` UKey and the `szSessionKey[37]`, not an address; `6007` is the `C2S 6006` Channel Select result — a channel-list table of `char name[41]` rows with a `uint16` port per row, no server IPv4 field. The handoff is `S2C 9185` (`+0x04 char[16] serverIP` + `+0x14 int32 serverPort` on `resultCode == 0`) | **narrative** | fixed |
| 62 | **Vol `07` documented `S2C 9185` as `Advisory T_MSG_LEAGUE_004` with `0x005FBF60`/`0x00617820` as `byte-identical copies` and `CLogicLayer_VSLobby::TCP` as a registered decode site.** The opcode is the Game→Zone handoff: on `resultCode == 0` the client stores the IP/port (`CInfoSys+1116/+1372`, 4th server slot), sets `CInfoSys+5708 = 2`, reopens TCP and re-handshakes (`sub_5A7E40` / `sub_5E9130`); `10` ⇒ `T_MSG_MATCH_034`; any other non-zero code ⇒ `T_MSG_LEAGUE_004`. `sub_5FBF60` (registered in shared switch `sub_5EB290`) additionally opens channel-list layer `62` (`sub_A8DE30`) on `resultCode == 1` — `sub_617820` (registered in `CInterfaceLayer_Channel::sub_617160`) has **no** `==1` branch (`1` folds into `T_MSG_LEAGUE_004`), so the two are not byte-identical. `CLogicLayer_VSLobby::TCP@0x00A60CD0` never decodes `0x23E1`: it falls into `LABEL_133`, which forwards the raw opcode+payload via `vtable+172` to layer `62`. A third near-duplicate, `sub_A8DED0` (`0x00A8DED0`), has zero references anywhere in the image (dead code) | **narrative** | fixed |
| 63 | **Vol `02`'s `IPv4String` row listed `S2C 6007`, `S2C 7014`, `S2C 8060`, `C2S 32102`, `S2C 15402` as dotted-quad carriers.** `7014` does not exist as `S2C` (it is `C2S 7014`, `0x1B66`, Practice Match `4` B push), `6007` is the Channel List Table (no IPv4 field), `S2C 8060` (`0x0080F490`) copies a `15` B field into `this+2148` — an opaque endpoint string, not dotted-quad ASCII, `15402` is a localized advisory, and `32102` is `S2C`-only. Real carriers: `C2S 1003` (`szLocalIP[16]`), `C2S 32103` (`publicIP`/`localIP`), `S2C 32102` (`stunEchoIP`), `S2C 32114` (`+0x04 hostIP[16]`), `S2C 9185` (`+0x04 serverIP[16]`) | **citation / documentation synchronization** | fixed |
| 64 | **Vol `02` option rows `20` (`m_Extendroompositionset`) and `74` (`m_Versioncheck`) cited effects in opcodes that do not exist or are not theirs.** Opt `20` was documented as "extended position filter / slot fields in room creation & room info packets (`C2S 7004`, `S2C 6022`, `S2C 7005`)" — `6022`/`7005` do not exist and `7004` is an unlabelled `In-Game Match` push carrying no slot-position field; the real effect is the `S2C 8002` slot-position remap in `sub_A8B1B0` (`0x00A8B1B0`, positions `20`/`30` → `18`, `21`/`31` → `19`). Opt `74` was documented as "gates `C2S 3`" — opcode `3` does not exist; it gates the version handshake `C2S 3407` → `S2C 3408` | **citation / documentation synchronization** | fixed |
| 65 | **Vol `02`'s string-buffer rows cited wrong opcodes across the table.** `RoomName` cited `C2S 7004`/`S2C 6022`/`S2C 7005` — the room title is `char[33]` at `+0x08` of `S2C 8002` (`0x00A8B1B0` case `1`/`2`). `RoomPass` cited `C2S 7004`/`C2S 7006` — both unlabelled `In-Game Match` pushes with no password field; the only documented room-password field is `char szRoomPassword[17]` in `C2S 6053` (`0x0081BD40`). `UKey` cited `S2C 6007` — it carries no UKey (Channel List Table); the issuer is `S2C 1004`'s success path (`char[21]`). `ClubName` cited `S2C 7052` — it is `Extended Match Box-Score & Reward Result`. `URLString` cited nonexistent `S2C 10007` — the base URL is built by `0x005B7A60` from `T_URL_EMBLEM_02`/`T_URL_LOGO_02` string-table entries; `10007` is a `vtable+160` UI-command id in `CInterfaceLayer_Lobby` (`0x006F1310`) and `CInterfaceLayer_VSLobby` (`0x00A91D30`) | **citation / documentation synchronization** | fixed |
| 66 | **Vol `09`'s `[CLUBLINK]` row and §5.1's emblem/logo downloader cited `0x005B7A60` as consuming `Option.ini` `[CLUBLINK]` `CLUBMARK`/`CLUBLOGO` and invented a "Directory-Sharded Static CDN Mode (`dword_11B6968` `m_Clubmarkdir == 1`)" sharding under `./Club/Mark` and `./Club/Logo`.** The binary contains no `Option.ini` literal anywhere. `0x005B7A60` reads `T_URL_EMBLEM_02` (`a2 == 1`) / `T_URL_LOGO_02` (`a2 == 2`) **from the text string table** (`text_data.pak/text.txt` via `sub_42FF80` + `sub_9B9890`) and passes the result verbatim to `sprintf(Buffer, Format)` — no format argument; in `TW 2013-04-16` those keys resolve to the bare tokens `EMBLEM_02`/`LOGO_02`, `URLDownloadToFileA` fails, and the UI falls back to the bundled `ui_club/clubmark.png`. The local cache is `./clubres/<s1>/<s2>/<s3>/<id>.png` with `s1 = (id >> 20) + 1` (unmasked), `s2 = ((id >> 14) & 0x3F) + 1`, `s3 = ((id >> 8) & 0x3F) + 1` (`sub_5B79B0`; directories via `sub_5B7BB0`). `dword_11B6968` is `m_Eportscardoff` (`opt_idx_94`, e-Sports card UI disable) — not a CDN-shard flag. `[CLUBLINK]`'s `CLUBMARK`/`CLUBLOGO` are club portal web deep links (`mark.ashx?id=%d` / `logo.ashx?id=%d`), opened by the Club UI — not consumed by `0x005B7A60` | **narrative** | fixed |
| 67 | **Vol `01` §1.1 and Vol `02` §2 documented `0x005C8FB0` as an empty `return this;` / `{ ; }` stub.** The function is the client's **unencrypted `.\clientoption.opt` `[CLIENTOPTION]` loader**: a `GetPrivateProfileIntA` loop re-reading `119` `int32` option slots at every startup with the constructor value as `nDefault`, called first by `WinMain` (`0x005C9EF0`, call at `0x005C9F03`). The listing renders it as an empty body; `tools/option-loader-keys.py` verifies `119` sites from machine code (section string pinned to `CLIENTOPTION`, file string to `.\clientoption.opt`; nothing pins slot `158`) | **narrative / machine-code under-decode** | fixed |
| 68 | **Vol `01` §4.2.1 and Vol `02` §2 stated the option block is `207`-of-`208` immutable and that neither gate global "has a runtime mutator", effectively as a universal claim.** A custom `.\clientoption.opt` can retune any of the `119` loader slots at startup (including slot `95` `m_Udpsizepacking`, the float16 gate; stock `TW 2013-04-16` ships no such file, so behavior is unchanged); slot `158` is never written by the loader. The claim is now scoped to a stock install | **narrative** | fixed |
| 69 | **Vol `07` §8002 Schema 2 quote transcribed `result = memcpy(&v44, (const void *)a2, 4);`** — the listing reads `result = memcpy(&v44, (const void *)a2, sizeof(v44));` (`sub_A8B1B0`, line `788143`). The sole not-found row under `tools/vol07-8002-quote-check.py`'s first run; tool now exits `0` with `72`/`72` quoted lines verbatim | **transcription** | fixed |
| 70 | **Vol `07` §8002 Schema 1 merged two handlers that are not the same body into one unannotated schema with one signature.** They share the wire layout (`v24`-frame in `0x00649F70` / `v45`-frame in `0x00719430`: `char[33]` + `char[17]` + `5 x u16` + `100` B `qmemcpy` build) but diverge in the gate layer: remap gate `+356` vs `+188`, `this+644` outer guard, `dword_11B6904` (slot 69) tests, `this+644/648/652` stores, nested `switch (v48)` / `switch (v50)`, and `2`/`2` vs `3`/`3` `while ( 1 )` / `qmemcpy` counts. The divergence is now stated in place as a handler-divergence note; the wire rows are unchanged | **citation / documentation synchronization** | fixed |
| 71 | **`tools/pe-gate-compare-forms.py` printed `FAIL:` but always exited `0`** (`def bad` rebound a module-global `ok` while `main()` checked a function-local `ok`), so the `60`-case suite's one case aimed at it — `pe-gate-compare-forms: gate compare $0x0 -> $0x1` (flip the `imm8` of the gate compare at line `0x991052` to `1`) — was not caught. Caught by running the suite, not by reading the code; fixed with `nonlocal`, and the case now fails the tool (`imm=0x0 next=je x12` / `imm=0x1 next=je x1`, exit `1`). This falsifies Pass 110's "all `60` caught" claim; the suite is genuinely `60/60` only after this pass | **tool** | fixed |
| 72 | **The Vols 03–07 `ADV`-notation note's counts did not re-derive from the tables they head.** The note printed `1,078` absolute / `568` stepping / `1,806` rows (and `AUDIT-pass27.md` §12.4 the `1,646`-row rewrite estimate); the five header notes carry no scope, and `Vols 03–04` (C2S) carry `0` `ADV` rows, while `Vols 05–07` carry `4,427` — `4,229` assign the byte cursor with a constant-tail advance, `47` assign it with a runtime-dependent increment (`strlen(...)`, `vNN`, `Size`; no absolute position exists), and `151` assign a second variable (`AUDIT-inventory.md` §7 row `2`, same story). The note in all five volumes now prints exactly these tool-derived numbers and names `tools/adv-convention-check.py`, which pins all five and exits `1` on drift; new mutation case `adv-convention-check: byte-cursor ADV quote flipped to second cursor` (suite `60 → 61`, all caught) | **numeric** | fixed |
| 73 | **Vols 01 & 02 stated as established machine-code fact that `dword_11B67F0` (the TW `CClientOption`) is initialised at startup by "the CRT dynamic initializer `sub_105CE60`". The image is VM-packed** (entry `0xFE1556` dispatches through an absolute jump table; `EXCEPTION`/`LOAD_CONFIGURATION` directories absent; `.reloc` absent), so no startup call chain can be traced from x86 disassembly at all — the attribution rests on the `.rdata` static-ctor table evidence and must be labelled as inference. The entry is real and consistent: the VA `0x0105CE60` occurs exactly once in the file, at `.rdata` `0x0106DC00` (file offset `0xC6DC00`), inside a zero-terminated run of aligned `.text` ctors (group `0x0106DBB0`: `0x0105BB40`/`0x0105BB60`/`0x0105BBB0`/`0x0105BC00`/`0x0105BC30` — CLogicBall family; the next dword is `0x0105D370`, `CSecureManager`), and the listing body of `sub_105CE60` is exactly `return sub_AE8E10(&dword_11B67F0);`. Both volumes now state the inference, the evidence, and the packed-image limit explicitly, and `tools/crt-init-table.py` pins every element (new mutation case: the `.rdata` entry dword flipped from `0x0105CE60` to `0x0105CE61` must be refused; suite `61 → 62`, all caught) | **narrative** | fixed |
| 74 | **The `AUDIT-inventory.md` §6 current-state table still claimed `"/ASRY"` has `` `0` `` occurrences anywhere ("unresolved — §3.2")**, contradicting §3.2/§27.2 (Pass 57), which pinned the six `movb $imm8,-0x534..-0x52f(%ebp)` immediates at `0x00CCEF45` spelling `2F 41 53 52 59 00` (`/ASRY\0`) in `sub_CCD686` (entry `0x00CCD686`) — the HackShield self-recovery relaunch switch for `<ExeDir>\Update\autoup.exe`, present as immediates only, which is exactly why every byte scan returns `-1`. Confirmed byte-for-byte in Pass 114 and pinned by `tools/asry-check.py` (+1 mutation case: one flipped immediate byte in the replica must be refused; suite `62 → 63`, all caught) | **narrative** | fixed |
| 75 | **Vol `02` §5.1 carried a parenthetical repeating the same withdrawn verdict, found after Defect `74` was declared fixed**: `0x00CCD686` was called "a code address inside `.text` (prologue `55 8B EC`), not a string location" — true — followed by "the self-relaunch switch `"/ASRY"` previously attributed to it **could not be located in any binary in this tree** (`0` occurrences of `ASRY`) **and should not be relied upon**" — the same false negative, in a volume my Pass 114 sweep had already verified. Pass 55/57 established, and Pass 114 machine-checks (`tools/asry-check.py`), that the literal **is** compiled as six `movb $imm8` immediates at `0x00CCEF45`–`0x00CCEF68` (`sub_CCD686`, entry `0x00CCD686`); "should not be relied upon" was stale and the cell contradicted §1 of the same volume. Vol `02` §5.1 parenthetical corrected; the `0`-occurrences figure remains true only of raw byte scans, which cannot see stack immediates. See `AUDIT-inventory.md` §3.2 | **narrative** | fixed |
| 76 | **`AUDIT-inventory.md` front-matter carried a Pass-42/43-era current-state table with two stale cells, found post-117**: (a) `§1 Summary` said **Confirmed defects (fixed) = `12`**, long contradicted by its own `§8` defect-tally row and the register (`73` at the time of writing) — `§2` holds only the Pass-30/45/46/54/63 window, and defects `17`–`75` live solely in the register; (b) `§1` said `§3.2` was "withdrawn as a false positive (Pass 55)" and `§3.2`'s heading called `/ASRY` a **FALSE POSITIVE** — terminology that Pass 57 inverted (the scanner was wrong, the spec was right; machine-verified Pass 114 by `tools/asry-check.py`). Both cells corrected to the current state (defects `17`–`76` now tracked in `§8`/register; `§3.2` heading now **RESOLVED (Pass 57)**); a standing boundary note was added to `§1` stating that `§2`, `§5`, `§11`, `§26` are dated to their originating passes and the standing tallies are `§8`'s and the register's | **narrative** | fixed |
| 77 | **`32` of the `24,066` quoted code rows in Vols `05`-`07` were not verbatim listing text**, found by `tools/vol-quote-census.py` — the first instrument to check *every* quoted row against the cited bodies rather than `2` hand-picked sections (`vol07-8002-quote-check.py`, `vol07-9142-quote-check.py`). Classes: `24` were a different statement than the one cited (`if ( a2[5] == -1 && v7 >= v8 )` in §`5042` is not in any cited body — the listing is `if ( v6 == 1 ) { v5 = a2[5]; v4 = a2[6]; }`, which changes *when* `+0x14`/`+0x18` are read); `5` named a callee the body never calls (§`5205` cited `sub_5BD390(infoSys, *a2)`, the handler calls `sub_5B8D00`; §`6064` cited `sub_5B8380(infoSys, *a2)`, the handler is a `*a2 == 0` layer switch); `2` invented shared locals that do not exist (§`40000`'s `status`/`newValue`; each `case` binds `v100`/`v102`); `1` wrote a range test as code (§`40000`'s `v103 in {1..5, 11} && status_ok`); `1` mis-typed a parameter (§`6030` `const char (*a2)[16]` vs `__int128 *a2`); `1` widened a byte write to an `int32` store (§`8050`'s `*(_DWORD *)(CInfoSys + 4264)` is `*(_BYTE *)(result + 4264)`); and `6` were listing *declarations* pasted into a wire row (`__int16 v4; // ax`, `char NumBorrowedCores; // al`). All `32` rows now quote the listing exactly, and the tool — which derives each section's citation set from the section itself (header block, every `####` heading's VA list, `⇒` leaf rows, and the `**↳** Sub-Handler` anchors that switch context for the rows below) — exits `0` on the corrected tree and `1` on a single altered token. Two mutation cases (suite `73 -> 75`, all caught). No wire offset, length or opcode changes; what changes is that a re-implementation copying a quote now gets a statement the binary actually contains | **narrative** | fixed |
| 78 | **two of the `43` tools in `tools/` could not refuse anything: `gate-site-census.py` and `slot-disp-scan.py` printed `FAIL`-shaped output and a census table, then always returned `0`** — the same shape as defect `71` (a tool whose report is decorative) and, before Pass 124, deliberately excluded from the mutation suite on that ground, so the exclusion was documented instead of fixed. Every number they print had been re-derived by hand in Passes 111/119 and pinned only in prose (`125` cmp / `0` other / `117` functions for `0x011B6A68`; `13` / `2` / `12` for `0x011B696C`; `58` / `48` / `53` / `32` refs for slots `95` / `96` / `112` / `158`). Both tools now carry their measured constants as `EXPECT` tables, print `OK`/`FAIL` per row, and exit `1` on any drift — the *finding* stays an inspection task (whether a register holds the singleton base is a judgement), the *census* is a number. Two mutation cases prove it (`gate2` `imm32` retargeted, slot-`95` store moved to slot `94`); suite `75` → `77`. A third case would have been needed to prove the `0x011B696C` arm, which no single-byte edit can disturb without an instruction rewrite, so that arm is pinned but **not** mutation-covered — stated in §5AM rather than left implicit | **tool** | fixed |
| 79 | **the `§3` hardcoded-constant table gave occurrence counts with no stated byte width, and the gate that owns it only asked `n > 0`** — so a count could be wrong by any amount and still pass, and a reader re-deriving the row at the obvious width got a different number. Recomputed: telemetry `0x7D76` is `968` at `2` B but `954` at `4` B; the lag ceiling `0x2710` is `86` at `2` B but `57` at `4` B; the `float16` magic `0x3F9` is `423` at `2` B but `37` at `4` B — three of the six rows do not reproduce at `4` B, and nothing in the tree said which width had been counted. The grid sentinel's `60` was already explained (§3.1, "a uniqueness claim must name what it counted"); the same lesson was never applied to the other five rows. Table now carries a `Width` column and `float16`'s decimal form (`1017`); `tools/gap-register-verify.py` `[C]` re-derives all six counts **exactly**, at the stated width, and additionally requires the register's own §3 row to state that width and count cell-wise. One mutation case (`968` → `969`) proves it — suite `77` → `78` | **numeric / tool** | fixed |
| 80 | **Vol `08` §`6619` advertised a flat `0` B active payload while its own tables and the binary give `0` B (Peer → Host) / `4` B (Host → All Peers)** — the section's `Host TX Builder (0x00A46070)` row already carried a `4` B `uint32` write (`sub_C6F800((int)v4, a2);`) and its RX schema (`sub_A31C90` → `sub_C6F260(a1, &v2);`) reads the same `4` B back, so the header contradicted two tables below it. `sub_A37C40` opens a composer session, writes **nothing** and sends; `sub_A46070` writes one `uint32` and broadcasts. The flat figure is right for the peer arm only. Header line corrected to the two arms. Found by machine, not by reading: the builder census now reports `machine [0, 4]`, and `tools/pe-all-builders.py` fails on a machine arm the volume does not state (this row) **or** a volume arm it cannot witness (§`6633`'s `0` B echo arm, recorded rather than assumed). One mutation case (delete the `19` B arm of §`6633` from Vol `08`) proves the arm-set check is live — suite `78` → `79` | **numeric / narrative** | fixed |
| 81 | **`tools/` had five modules importing a third-party package (`capstone`) that no file in the tree declared**, so when the interpreter lacked it the whole binary-patching half of the suite reported `BASELINE RED - case invalid` — which reads as "the tools are broken" when the truth is "the environment is". Nothing in the repo said what to install, and `mutation-test.py` reported the absence of a module as a test result. Fixed: `tools/requirements.txt` declares the dependency and names the five importers; `mutation-test.py` runs a `preflight()` that exits `2` with the exact install line instead of scoring a run. This is the same class as defects `25`/`71`/`78`/`79` — a surface that reports a verdict it cannot actually reach — applied to the harness's own runtime | **tool** | fixed |
| 82 | **register §4's `1019` row said "`1019` is never client-originated" — which deletes the host's mandatory rebroadcast.** Vol `08` §5.3 states the correct, narrower rule: `1019` is never composed by a **non-host** client. The host composes it on every receipt: `sub_A52CC0` (the `case 1019` handler in `0x00A4BE60`) reads all `7` fields via `sub_C6F0E0`/`sub_C6F140`, re-stamps the opcode with `sub_C6EFF0`, re-writes the same `7` fields, and broadcasts via `sub_A57890` — `13` B on the TW (`opt_idx_158 == 0`) arm, `9` B on the other. It is also an **echo builder**, which is why the literal-opcode scan never saw it: the opcode is never a constant in that function. Row now states the non-host rule and the host echo, and `tools/pe-all-builders.py` carries the claim in `ECHO_PROVEN` so it is re-derived on every run | **narrative** | fixed |
| 83 | **`tools/pe-all-builders.py` under-counted echo builders by `2` because its opcode matcher required `ctor_0(identifier, op)`.** Two real echo builders pass an **offset buffer** — `possible_ctor_or_dtor_0((char *)v7 + 1, v2)` in `sub_A4F6B0`, `((char *)v6 + 1, v2)` in `sub_A4F820` — so a textual pattern could not see them and the census read `52` where the truth is `54`. The matcher now parses the argument list with balanced parentheses (`ctor0_sites()`), which is the only form that cannot be fooled by a cast or an offset. `BUILDERS` echo assertion pinned at `54`. Side-finding while proving it: `ctor_0` has a **1-argument overload** `ctor_0(v)` that appears `563` times and, in three functions, precedes the opcode-bearing session — so "take the first `ctor_0`" picks the wrong session. That affects the debug helper only; the `6600`/`6601` builders are correctly excluded from the census because they really do use `0xC6EDA0`/`0xC6EE60` (§4), exactly as documented | **tool** | fixed |
| 84 | **register §4's "two gated opcodes with no paired decomposer (`1000` among them)" was produced by a bad pairing test.** The test was "the decomposer opens with `sub_C6F0E0`/`sub_C6F140`"; `1000`'s handler `sub_A4E430` opens with `sub_C6F260`/`sub_C6F1A0`/`sub_C6F2C0` and reads `5` fields before re-composing — a complete echo path, not a missing one. A row that labels a functioning handler "unimplemented" is the most expensive kind of error here, because an emulator author would skip it. The count of two is retired; §4 states what is actually true (lengths that the TX/RX cross-check cannot pair, for reasons of *arm selection*, not absence) | **narrative** | fixed |
| 85 | **Vol `08` §2.1 stated the `9009` stream-end send flatly — "when the match ends, the Broadcaster sends `OBS C2S 9009`" — while the code gates it twice.** `sub_B0BE50` is one line: `if ( *(this + 1) != 0 ) return sub_C6E8E0(9009, 0, nullptr);`, and `*(this+1)` is only set by `OBS S2C 9001`. Its sole call site (`sub_A0C6D0`) additionally requires `dword_11B687C != 0` **and** the spectator flag `CInfoSys + 6744 != 0`. An operator whose stream never registered therefore never sends `9009`. §4 already told a server not to treat `9009` as mandatory, but §2.1 — the narration an implementer actually follows — said the opposite. Sentence now carries the condition, the gate field and the call-site requirements, and `tools/observer-tcp-verify.py` section `[E]` re-derives all `8` of those facts from the listing plus the sentence. One mutation case (delete the condition clause) proves `[E]` can refuse — suite `79` → `80` | **narrative / tool** | fixed |
| 86 | **register §4 declared the HackShield engine path *not taken* by writing `m_hackShield_off == 0` → "the whole engine path is skipped" — the polarity is inverted.** The field is `dword_11B69E8` (slot `126`, `CClientOption +504`), and Vol `02` §2 had already documented it correctly as **`0` (HackShield ENABLED)**. The code agrees with Vol `02`: `sub_5C9EF0` runs `if ( dword_11B69E8 == 0 ) sub_5C87D0();` — the startup work happens on a stock install, which is why `/ASRY` is reachable at all. Two surfaces described one boolean in opposite directions for several passes and nothing compared them. Row corrected; `tools/gap-register-verify.py` section `[G]` now re-derives the polarity from the listing (exactly two occurrences of `dword_11B69E8`, the `== 0` branch calling `sub_5C87D0`), from Vol `02`'s cell, and from the register's own row. One mutation case (flip Vol `02`'s `ENABLED` to `DISABLED`) proves `[G]` can refuse — suite `80` → `81` | **narrative / tool** | fixed |
| 87 | **Volume 02 documented HackShield Stage B's engine start but not the return-code table `0x0072CB10` derives from it — an 11-row mapping with an off-by-258 rebase that no surface stated.** Stage B stores `sub_5A4F80`'s result in `dword_11B13D4`, sleeps `100` ms, and maps the code to `T_MSG_HS_xxx`. The mapping lives in three `switch` arms; the `258..516` arm runs on `v31 - 258`, so `case 3` there means code `261` → `T_MSG_HS_003`, while code `3` in the `<= 257` arm means `T_MSG_HS_035`. The two arms overlap in raw value and the prose said nothing about it, so a reader re-deriving the table from the code by eye lands on the wrong message for `3` / `261`. Also undocumented: `0` and `66819` / `67332` return `1` with no message at all, and `805306512` (`0x30000090`) is the same `LastError` that drives the `/ASRY` relaunch. Table added to Vol `02` §1.1 (one row per code, no abbreviations — the first draft's `_001`/`_003`/`_004` shorthand was itself unparseable). New tool `tools/hs-returncode-check.py` parses the three arms structurally and refuses unless the documented table equals the parsed one; one mutation case proves it can fail. Row count `84` → `85`, suite `81` → `82` | **doc / tool** | fixed |
| 88 | **Volume 09 §10.3.1 described `Update/patch/` and `Update/win/` as "empty in this snapshot"; they hold `9` + `27` files and `7.3` MB, and the staging is already applied.** `patch/39/` has `8` bzip2 streams (`BZh91AY&SY…`) whose final extension character is replaced by `-`; `psapi.dl-`, `ahnrpt.ex-` and `hslogmgr.ex-` inflate **byte-identical** to the installed `psapi.dll` / `ahnrpt.exe` / `hslogmgr.exe` (`29d44581…`, `aaee15f5…`, `ceb6c2c0…`). Sizes recorded are file-byte sums (`5,152,838` / `2,180,351`) — the first draft used `du -sb`, which adds directory headers and gave `5,156,994` / `2,185,123`; the tool caught that too | **doc / tool** | fixed |
| 89 | **The installed `HackShield/ehsvc.dll` is a third-party bypass shim, and §10.3 called it "the `EhSvc` interlock service".** The genuine module exists only as the bzip2 payload of `patch/39/ehsvc.dl-` — `3,917,520` B with AhnLab's packed sections (`bhahmhmw`, `qsgoyutm`) and an `EHSvc.dll` import. The installed file is `196,608` B with a plain MSVC layout, imports `imagehlp.dll`, strings `\hshield\ehsvc_old.dll`, and its PDB is `…\HackShield-bypass-master\Release\ehsvc.pdb`; `HSUpdate.exe` carries the matching `…\Release\hsupdate.pdb`. §4's `HSUpdate.exe` row also implied "progress-only stub" — it has no network surface (verified: `109` imports across `10` DLLs, zero file/registry/socket APIs) but `sub_CCD686` `CreateProcessA`s it and on exit `0` reads `<cwd>\Update` as a directory, so `/ASRY` has a real file-system side effect. New §10.3.4 | **doc / tool** | fixed |
| 90 | **Volume 09 §6.2 described the `PGFN` cipher as a per-extension rule and never mentioned `camera.pak`, whose `11` `.xml` entries are `0xFF`-obfuscated while the other `64` `.xml` in the same archive are plaintext.** The extension table listed only `*.bml` → `^0xFF`, `*.mp3` → `^0x98` and `*.txt` → plain, and `camera.pak` appeared in no volume at all. An implementer keying off the extension emits mojibake for those `11`; one keying off "camera archives are compressed" corrupts the other `64`. Measuring it also exposed a method trap: byte-value heuristics mis-score cp950 payloads in **both** directions (`0xFF` maps space to `0xDF`, while cp950 trail bytes occupy `0xF2`/`0xF5`), which produced `6,345` false "ambiguous" entries on the first attempt. Scoring by text-structure markers instead gives a clean split of `10,947` obfuscated / `150` plaintext / `1` undecidable (`item32.pak`'s `0`-byte `bml`). §6.2 now states the exception, the method and the totals; `tools/pak-census-check.py` re-derives all of it from the `811` archives | **doc / tool** | fixed |
| 91 | **Volume 01 §7's variable-opcode `B_COM_SEND` list named a non-function and two vague "`sub_4xxxx`" wrappers.** The census it summarises is otherwise exact — re-derived independently: `946` literal call sites and `410` distinct opcodes both match to the digit, and the opcode range is `2..40002`. What was wrong is the `5`-site claim: there are `4` variable-opcode sites, all `sub_C6E600`, namely `sub_647D60` (`a1`), its byte-identical sibling `sub_836BF0` (`a1`), and the two P2P dispatch decomposers `sub_9898B0` / `sub_A28000` (`v8`, taken from the received frame's `v12 == 7` arm). The text's `sub_647E80` **is not a function boundary at all** — `0x647E80` falls inside `sub_647D60`, whose single `sub_C6E600(a1, …)` call is the very site the text was describing, so the correct name and the phantom name refer to the same call. "two `sub_4xxxx` wrappers" pointed at nothing: the remaining addresses are `0x836BF0`, `0x9898B0` and `0xA28000`, none of which is in the `0x4xxxx` range. Corrected in §7 with the reason; `tools/bcomsend-census-check.py` re-derives the counts, the four boundaries, and the fact that `0x647E80` has no boundary | **doc / tool** | fixed |
| 92 | **Volume 01 §4's shipped `encode_fssb_f16` snippet did not match `sub_9A7F70`, and contradicted the table printed on the same page.** The encoder masked the exponent with `(exp4 & 0x0F) << 11`; the binary does `(v2 + 7) << 11` **unmasked**, so `e4 >= 16` spills into bit 15 and flips the **sign** bit instead of wrapping to a small positive value. Concretely the snippet returned `0x0000` for `512.0` where the binary returns `0x8000` (and `0x0160` vs `0x8160` for `600.0`, `0x1FFF` vs `0x9FFF` for `8191.0`). The specimen table eight lines below already printed the correct `0x8000` / `0x8160` / `0x9FFF`, so the page disagreed with itself: copying the code gave different bytes from reading the table. Over a `20,000`-sample sweep in `±2000`, the masked snippet disagreed with the binary on `7,402` inputs. The 12 court-bound constants were correct throughout, as was the `decode_fssb_f16` decoder. Encoder fixed and annotated; `tools/float16-check.py` execs the snippet **out of the document**, transliterates both binary functions, and requires agreement on the table, the envelope, eight decode points and a random sweep | **doc / tool** | fixed |
| 93 | **Volume 11 §3 labelled its `compose()` with `sub_C6F3E0`, which is only the `CPacketComposer` constructor and never touches the checksum.** The *semantics* were right — re-derived against the real three-stage path, the documented `compose()` emits byte-identical frames for every case tried (`1019`/3 B, `1023`/0 B, `20006`/20 B, `9004`/2 B, `1000`/100 B, `6600`/2 B) — but the address pointed at a function whose entire body is `*this = &vftable; sub_C6F480(this, a2); return this;`. The seal is `sub_C6F4C0` (`len = cursor - 5`, zero the checksum, then sum bytes `1..len+5`), fed by `sub_C6F480` (init: `[this+5]=op`, `[this+7]=0`, cursor `5`) and `sub_C6F530` (append at `unknown_libname_828(this) + cursor`, i.e. `this+4+cursor`). The §2 table repeated the same wrong pairing. Both corrected; `tools/composer-check.py` transliterates all three functions, proves the documented `compose`/`decompose` round-trip, and pins the address label attached to the code | **doc / tool** | fixed |
| 94 | **Volume 02 cited two helper addresses for the `game.cfg` XML path that hold neither a node lookup nor a `BSTR` converter: `sub_4F540` does not exist, and `0x00479A20` is interior to a card-slot method.** The sentence read "`sub_4F540` node lookup, `sub_479A20` `BSTR` → `bool`/`int`". In the listing `sub_4F540` has **no function boundary at all** and `0x004F540` is not even inside `.text` (`0x00401000`–`0x0106C900`) — it is a bare `0x4F540`, below the image base. `0x00479A20` is `+0x140` into `sub_4798E0`, which the decompiler annotates `CRandomCardSlot::sub_4798E0` and which manipulates card-slot state (`this+932`, `this+1108`, `NumBorrowedCores`, `sub_47A450`) with **no** `BSTR`/`WideCharToMultiByte`/`SysStringLen` anywhere in `2,596` bytes. The node lookup is done through the `IXMLDOMDocument` vtable, so neither address was needed. Found by a new whole-document census: of `1,163` distinct cited `sub_` addresses, `1,139` are exact function boundaries, `10` are interior addresses that the documents annotate as such (`+0xNN of sub_Y`, vtable tables), `4` are `HSInst.dll`/`hsdevc` `0x1000xxxx` addresses, and exactly the `sub_4F540` / `sub_479A20` pair was wrong. `tools/addr-boundary-census.py` re-runs that census and fails on any new unannotated phantom | **doc / tool** | fixed |
| 95 | **`AUDIT-inventory.md`'s summary cell hard-coded an upper bound that had gone stale: it said the register held "defects `17`–`76`" while the register had reached `94`, and advertised `74` fixed against a live `92`.** The cell *did* defer to the register in prose ("the authoritative figure is the register's tally line"), so the intent was right — but a **closed range is a claim**, and it expired eighteen defects ago with nothing to notice. A reader checking coverage would conclude the register documented `17`–`76` and that `77`–`94` were unaccounted for. Fixed by replacing the range with open-ended wording (`17` onward), labelling the `74` explicitly as a frozen Pass-63 snapshot rather than a count, and keeping the live figure in a "currently N" note that the new tool re-derives. `tools/audit-doc-sync.py` now checks that this cell carries snapshot wording, that no closed range survives, that the frozen number is genuinely below the live tally, and that `AUDIT-pass27.md` remains a dated record with no live tally of its own | **doc / tool** | fixed |
| 96 | **`AUDIT-inventory.md` §5.1's literal census was not reproducible and its provenance table named the wrong files.** The heading read `274` distinct documented, which no corpus rule reproduces; the table under it carried sub-counts that summed to `30` but enumerated fewer literals than that; the `4.12` value was routed to a `camera.pak`/`skill2.pak` "fragment" when both archives only contain longer floats such as `4.1238` and the value actually ships in `ui_login.pak` entry `skin.bml` (`<version>Ver4.12</version>`, `0xFF`-xored); and `//rt <gameID>` was missing from the corpus entirely because a span regex stops at the `>`. Re-derived: `280` distinct, `245` located by the raw-byte rule (`244` published, the one-literal difference being this pass's own full quotation of the gateway URL), `26` absent once table escaping is allowed for. §5.1 is now one machine-checked row per absent literal. | **doc / tool** | fixed |
| 97 | **`AUDIT-inventory.md` §5.3 put four security literals in `.data` and reported the listing's occurrence count as the image's.** The image's own section table places `0x0108822C`, `0x01084174`, `0x010B9F20` and `0x010B9F38` in `.rdata` (`0x0106D000`–`0x01181000`; `.data` starts at `0x01181000`), and the string bytes verify at each named VA. The protocol build token is `1×` in the image, not `13×` — `13` is the count in the decompiled listing. `tools/literal-provenance-census.py [D]` re-classifies the §5.2 table against the section table on every run. | **numeric** | fixed |
| 98 | **`AUDIT-inventory.md` §5.1's "Another PE or `HackShield.hsb`" row claimed the `mtx_hsupdate` mutex pair lived only in the updater, with a count of `2` that matched neither file.** `"mtx_hsupdate"` is absent from `FreeStyleU_DEVM.exe` and `1×` in `HackShield/HSUpdate.exe`; `"Global\EF81BA4B-…"` is `1×` in *both* — at `.data` `0x01191504` in the game client, referenced from `0x00CCDD43` inside `sub_CCD686` (the same HackShield self-recovery driver that owns `/ASRY`) immediately before a `CreateMutexA`-shaped call. Neither literal is written as a span in Vols `01`–`09`, so neither belonged in the table at all; the row is replaced by a statement of where they really are. | **doc** | fixed |
| 99 | **Two volumes cited `0x00811150` as the site of the `//rt` operator command's operator gate, and three volumes presented `"//rt <gameID>"` as the compiled command string.** `0x00811150` is not a function boundary: it lies `0xE60` bytes into the function that starts at `0x008102F0`, whose body contains neither `40002` nor `"rt"`. The command really is matched by `strcmp(v, "rt")` at `0x00702D30` and `0x00825E40`, and the image contains no `//rt` byte sequence anywhere — the leading slash is consumed by the chat parser before the comparison. Vols 02/04/07 now state the token the image holds, and request `40002`'s details name both real senders. | **numeric** | fixed |
| 100 | **Vol 04 §2's `$OMT` row cited `0x00AE80A0` as the site of the `"$OMT %d"` format string, but that function contains no `$OMT` text.** The format strings are at `.rdata` `0x010B6058` (`"$OMT %d"`) and `0x010B6060` (`"$OMT "`), pushed from `0x00AE7533` and `0x00AE74F6` inside `sub_AE71D0`, which is the command parser (`sscanf(Str1, "$OMT %d", &v14)`). `sub_AE80A0` is the function that *does the work* — it sets `dword_11B6970` and sends `C2S 40001` — but holds no literal, and the on/off server strings `"OneManTeam On!!"` / `"OneManTeam Off!!"` live in `sub_AE81E0`. The row also described it as `40001`'s toggle without naming `40001`. | **numeric** | fixed |
| 101 | **Vol 09's dormant-artifact table quoted the JP gateway URL as `...` and the inventory's §5.1 filed it as "absent".** Both were partially true and jointly misleading: the URL *is* absent as a bare literal because the image stores it escaped, but it is present in full at `.rdata 0x0108B780` — `http://gateway.fsbb.jp/game/sso.asp?session=%s&redirect=http%%3A%%2F%%2Fclub%%2Efsbb%%2Ejp%%2F`, one occurrence, with a trailing `%%2F` before the NUL. Vol 09 now quotes it at that VA; §5.1 lists it among the `26` literals that need one un-escape pass, not among the `26` that are genuinely absent. Probing without the trailing `%%2F` fails, which is how the row stayed `...` for so long | **doc** | fixed |
| 102 | **§4.1's "stub-declared opcodes" row said `7` opcodes — `6036`, `7095`, `8204`, `8206`, `8264`, `8302`, `9000` — "may be accepted and discarded; they change no state", and it named the wrong seven besides.** What the volumes declare empty is a **vtable slot in one class**, not the opcode: `CLogicLayer_Game`'s base handlers at `0x00978AD0`–`0x00978B20` / `0x009850D0`–`0x00985100` are `{ ; }`, and `CLogicLayer_GamePractice` / `CLogicLayer_GamePlayGround` override them with real deserialisers — `8204`'s override `sub_9A7590` `memcpy`s a challenge blob and sends `C2S 8201`, `8264`'s `sub_99F700` reads a `17`-B completion record, `6036`'s `sub_984A30` is a `200`-line `8 + 8·N` lineup deserialiser, `6017`'s `sub_982800` `memcpy`s team-member info. Discarding those loses state in exactly the mode they exist for. The genuinely empty set is **three** — `7095` (forwarded to a handler with no `0x1BB7` arm), `8302` (`{ ; }` once, nowhere overridden), `9000` (empty *payload*, but the handler is the state change: `this[2]=1`, `this[3]=0`, the `12 × 12` slot clear). §4.1 now splits the two, with a per-opcode table of override → effect; `tools/stub-override-census.py` re-derives the empty base bodies, the override bodies and their effects, and fails if a discardable claim lands on an overridden opcode | **narrative / tool** | fixed |
| 103 | **Vols 03–04, the whole C2S surface, had no transcription verifier — and four rows in it quoted a wrapper's parameter names that the listing does not use.** `vol-quote-census.py` checks `24,064` quoted rows in Vols 05–07; Vols 03–04 were skipped because their reader tables carry no `Op` classification column, leaving `829` offset rows of transcribed decompiler output unchecked — the largest such surface in the specification. `tools/c2s-quote-census.py` now resolves every row against a function the section cites and classifies it: `770` verbatim, `44` a resolved `sizeof` substitution (“`memcpy(v3, Destination, sizeof(v3))`” written “`…, 15`”), `15` reader-facing pseudocode (“`v2[0] = cmdType;`” for “`v2[0] = 1;`”), `0` unresolved. Two kinds of row were real defects: `§6147` quoted `v62[0] = v63[0];` where the listing writes `*(_BYTE *)v62 = v63[n];` inside the two-slot loop (dot-notation read as indexed), and `§6316` variant 2 cited `v149 = v167;`, which is `memcpy(&v149, &v167, sizeof(v149))` in `sub_7AE380` where `v149` is a `char` — not the `_DWORD *v149` of the same name in `sub_7AB0D0`. `§4001` variant 2 and `§6121` variant 2 also printed `sub_836BF0` / `sub_647D60` as `(unsigned __int16 usPacketNum, int iArg)`; both bodies are `(__int16 a1, int Src)` with `v3 = Src;`. Three mutation cases pin the checker (off-by-one size, fabricated `vNN`, citation removed) | **doc / tool** | fixed |
| 104 | **Vol 08 — `111` P2P opcode sections and the entire P2P wire layout — had no transcription verifier either.** `vol-quote-census.py` covers Vols 05–07, defect `103` added Vols 03–04; Vol 08 was the last unchecked surface, and it is the one that matters most for the wire: each of its `111` sections is a table of *composer calls* (`sub_C6F680((int)v8, a2)`) that is the sole evidence for the P2P layout. `tools/p2p-quote-census.py` attributes every row to the TX builder its own section names and requires it verbatim: `772` rows across `83` sections with real tables, `0` unresolved, `28` header-only sections (empty payload, no rows to check). The attribution is per-*table*, not per-section — `1027` carries two TX builders with different signatures and two RX decomposer tables, and a per-section rule attributed the second builder's `19`-byte table to the first, which is how four sections initially looked like their builder was missing from the listing. Two mutation cases (a misquoted composer local, a builder VA moved off its function) | **doc / tool** | fixed |
| 105 | **Vol 09 §11's opening notice named a corpus that does not exist (`848`) and paired a shipped value with a zero-occurrence claim.** The sentence read: *"`23514` …, `203.73.22.71` (ships in `Option.ini`), `patch2k8.fsonline.com.tw`, and the `HSUpdate` version strings are external or runtime-derived — `0` byte-level occurrences across all `848` binaries and archives in the tree."* The tree holds `871` modules and archives (`60` `PE`/`.hsb` + `811` `.pak`), or `1,029` counting the shipped configs — never `848`. And `203.73.22.71` **is** in the tree: it occurs exactly once, in `Option.ini` `[GAME] IP=`, which the same sentence says it ships in. The zero claim is true only of the executables. Re-derived: `23514` occurs nowhere in `1,029` files; `patch2k8.fsonline.com.tw` and `203.73.22.71` occur only in `Option.ini`; the two `wasabii` URLs occur `4` times in `text_data.pak` and never in a module. The notice now states all of that with the measured counts. `tools/corpus-occurrence-census.py` re-counts the corpus, re-runs each literal search, and reads only the *live* claim so the correction note recording `848` does not re-flag itself | **numeric** | fixed |
| 106 | **The vtable-slot citations — `60` matrix cells, `11` override headings, two P2P slot cites — had no verifier, and the one checker that reads those lines asks a weaker question.** `cited-vtable-verify.py` asks "is the cited address a `.text` pointer site?"; every slot is one, so a citation that is **one slot off** passes. `stub-override-census.py` reads the `10` base `{ ; }` slots and their overrides, but only `20` of the matrix's `60` cells. Nobody had compared a cited slot to the dword at `vtable_base + N`. `tools/vtable-slot-census.py` does: `[A]` the four tables are real (slot 0 in `.text`, three distinct bases); `[B]` all `60` matrix cells equal the dword at base+slot; `[C]` every `no-op` mark is an empty `{ ; }` body and every unmarked cell resolves to real code (`20` no-op / `40` real / `0` unverifiable) — this is what makes the `40` override cells meaningful, since a `no-op` mark on real code sends a reader looking for a stub that is not there; `[D]` all `11` override headings match, including the `3` that name two classes and the `6` that print no VA at all; `[E]` Vol 08's two `vtable + 244` P2P cites parse class→handler→slot from the prose and resolve to `0x00A1CBE0` (`Game`) and `0x00989B00` (`Practice`), plus the Host layer's `0x010B0A18` interface pointer `0x00A58E70`; `[F]` the `6` `Forwards … cmdId = N … Layer M` rows carry the same two literals as their bodies; `[G]` all `44` cited VAs are `//----- (VA)` boundaries, with a `+1` probe proving the test can fail. **The result is clean** — all `60` cells, all `11` headings, both P2P cites. Five mutation cases pin it, and one of them corrected the checker: the P2P case first died on the "the cite is still printed" guard rather than on the slot comparison, because `[E]` compared a hardcoded handler against a hardcoded base; it now parses both from the line it is checking | **tool** | fixed |
| 107 | **The `668` `Paired Counterpart` lines, the five per-volume opcode counts, and the volume ranges had no reader — and Vol `06` documents an opcode its own title disowns.** Every checker here reads the *body* of an opcode section; none reads the sections as a set. `tools/opcode-pairing-census.py` does: `939` distinct wire opcodes in `940` sections across `668` pairing lines. `[0]` each volume's title range matches the range its contents are checked against; `[A]` each header's `Opcodes in this Volume: N` equals the number of distinct **in-range** opcodes it documents, and the five sum to `939` — which is why all five headers were already right while Vol `06` carried an extra section, since the count is of opcodes, not of `###` headings; `[B]` all `668` pairing lines parse, cross planes, and name a section that exists (`0` dangling) — `12` of the edges are one-directional *by design*, because a C2S section names the S2C that answers it and many C2S can share one S2C (`7070` and `7072` both name `S2C 7071`), so a reciprocity gate would fail on correct text and is deliberately not written; `[C]` exactly one section is out of range — `S2C 6030` in Vol `06` (titled `6300`–`7999`) — and it is accepted only while the volume still carries the note explaining it, so deleting the explanation fails the check instead of silently widening the exception; `[D]` `940` sections, `939` distinct opcodes, that one duplicate and no other; `[E]` Vol `05`'s `Internal Event 5` is counted separately from its `139` wire opcodes. `6030` itself is correct text and stays: Vol `06`'s copy is the more detailed of the two and is cross-linked, with Vol `05` authoritative. Six mutation cases (header drift, title range, dangling counterpart, a second undocumented duplicate, the `6030` note deleted, internal event counted as wire) | **tool** | fixed |
| 108 | **Vol `09` §12.1 said the header writer makes "exactly six calls through `vtable + 4`" — it makes four.** `sub_A012D0` (`0x00A012D0`) issues **four** inline `vtable + 4` writes (`this+0x00`, `+0x04`, `+0x20`, `+0x24`) and then two **container walks** (`sub_A03670(a2, this+0x14)`, `sub_A039F0(a2, this+0x08)`), which issue their own writes. The six-call order and the six wire fields were right; only the attribution was wrong, and it is the kind that misleads a re-implementer into writing six scalars where four belong. Corrected. The doubt under this section also got a checker: the register's **only** live doubt is that no `.rep` sample exists, so the layout is a reading of the writer rather than an observation — and §12.1's reachability claims had no reader at all. `tools/rep-writer-premise-verify.py` closes everything that is not about bytes: `[A]` the sample really is absent (`0` `.rep` entries across `811` archives, `replay/` holds one empty `FS.txt`, the patch manifest names none, and the image's two `.rep` literals are the save-dialog filter); `[B]` the state setter is `*(this + 67) = a2`; `[C]` state `2` is set at exactly one site, `0x007EC390`, and that site calls the loader by its decompiler name `DArchive::possible_ctor_or_dtor` (`0x00A01750`); `[D]` the four gate conditions in §12.1's table are the four the listing tests, **compared row-by-row against the printed table**, in both recording decisions (`0x00AAB840`, `0x00818590`), with every failing branch writing state `0` and the `else` writing `1`; `[E]` the container-A fill (`sub_A023C0`) sits inside `if (sub_A01000(...) == 1)` and iterates with `sub_5A8B70`/`sub_5A8BC0`; `[F]` the header writer's four scalars and two walks are printed by the volume in the same order the listing emits them. The byte-level doubt **stays open** — that is the honest answer, and the tool now fails loudly if a sample ever appears, so the record cannot go stale | **numeric / tool** | fixed |
| 109 | **The one shipped binary the corpus prints byte-for-byte had no checker at all.** Vol `09` §10 quotes `HackShield.hsb` value by value — file size, magic, a `16`-B digest, the container flags, the entry count, the `5`-entry section directory with five offsets and five sizes, the full `TOOLINFO` and `SVRCONF` payloads as hex, the `MEMCRC` header's five words, the `2,197 × uint32` count with both closed forms (`20 + 4·2197 = 8,808` and `ceil(0x008937A5 / 0x1000) + 1`), and both `FILEHASH` records (`100 × 24 = 2,400`) — roughly `40` numeric claims, and **not one** of them was read back by a tool. `grep` for the section tags found only Vol `02`/`09` prose and five `AUDIT-inventory.md` rows; `docs/protocol/tools/` had `61` verifiers and none opened the file. `tools/hsb-container-verify.py` now does, in seven arms: `[A]` size/magic/flags/count/directory-end, `[B]` the digest bytes plus an explicit refusal to name an algorithm, `[C]` the five entries and their contiguity, `[C2]` the **printed** directory table, `[D]` `TOOLINFO`/`SVRCONF`, `[E]` the `MEMCRC` header and both closed forms, `[F]`/`[F2]` the `FILEHASH` shape and the two **printed** records, `[G]` "no byte is unreferenced". Four of those arms had to be read over to be worth anything: the first draft compared the file to constants typed into the tool — a second copy of the claim — so the size sentence, the five-row directory table and the two `FILEHASH` records are now parsed out of §10 and compared to the bytes, which is what makes the five new mutations die for the right reason (`11,368`→`11,376`, one flipped digest byte, `2,197`→`2,196`, `0x002ED2A8`→`0x002ED2A9`, `SVRCONF` `0x90`→`0x92`). The `+0x04` digest is **not** `md5` of the container under any of five obvious constructions (whole, field zeroed, field removed, payload-after-directory, directory-removed) — the tool asserts the `16` bytes and says the algorithm is **unestablished**, because a guess here would be the same defect in the other direction | **numeric / tool** | fixed |
| 110 | **Vol `09` §10.3 miscounted the `HackShield/` tree and hid a quarter of it.** The section opened by saying the shipped tree "is `18` PE32 modules totalling `3,238,152` B". The `18` per-file rows directly beneath it sum to **`3,220,084` B**, so the headline was `18,068` B larger than its own table — and neither number described the tree, which holds **`34` PE32 modules / `4,326,332` B**. The `22` files under `HackShield/asc/` (`16` scanner plug-ins / `1,106,248` B plus `6` `*.scd` signature databases / `2,408,383` B — together `3,514,631` B, nearly a quarter of the `14.6` MB subtree) had **no row anywhere in any volume**; the only reason they were visible at all was that the staging table mentioned `e/b/b_echo_sl/` and `e/b/b_sign_hs/` as *staging* directories. A second sentence in the same section claimed `ehsvc.dl-` was "the **only** file that does not match" its installed copy: three do not (`ehsvc.dl-`, `3n.mh-`, and one of the two `v3pro32s.dl-` copies), `2` more differ only by CRLF, and the old `25`-of-`35` accounting had silently treated the `6` `.sc-` databases as non-payloads when they are ordinary bzip2 members. Corrected to `30` byte-identical / `2` CRLF / `3` genuinely different / `1` non-bzip2 UI resource. `tools/hackshield-tree-check.py` now re-derives all of it from disk in nine arms — the printed rows are **parsed** (including the merged `| `a.dll` / `b.dll` |` rows that hold `6` of the `18` modules), the subtree headline is parsed, the `14`-symbol ABI is parsed, the `6` databases are hashed and their trailing tags read, and the staging census is recomputed byte by byte — and `5` mutations (scope `34`→`18`, one module size, one `.scd` MD5, one ABI symbol, the staging count) each kill it for the right reason. Four of those five survived the first two drafts because the tool compared the disk against literals typed into itself, which is the third time this audit has found that exact shape | **numeric / tool** | fixed |
| 111 | **Vol `09` §2.3 quoted `project.xml` as markup the file does not contain, and the pass that found it nearly broke `Launcher.mst` the same way.** The `440` B `project.xml` was described with two bullets: `` `<Packer><Network port="15555" /><Compress algorithm="1" /></Packer>` `` and `` `<Delta max_file_number="10"><Folder><Delta>Delta</Delta><Backup>Backup</Backup><Client>Client</Client></Folder></Delta>` ``. Neither exists. The file holds one self-closing `<Packer port="15555" algorithm="1"/>` and one self-closing `<Delta max_file_number="10" isDeltaCreateOnlyOpen="1"/>`; there is no `<Network>`, no `<Compress>`, and no `<Folder>`/`<Backup>`/`<Client>` subtree anywhere in it. The port and algorithm values were right — the element structure around them was reconstructed from memory. The same pass then tried to "correct" `Launcher.mst`'s three multi-line strings from `\\n` to `\\\\n`, because the rendered page shows `\n` and the file holds `5C 6E`; the `\\n` was already correct and the change would have introduced the falsehood it claimed to remove. A second wrong statement in the same family: the file does contain `0x0A`/`0x0D`, exactly `3` times, as single-byte `textLen` values — "no raw newline" is true of the strings and false of the file. All of it is now pinned by `tools/launcher-config-verify.py`, which decodes the whole `613` B table (`12` records, `EOF` at `613`, zero residual), compares every printed text cell to the file **escape-aware**, checks the `13` `game.cfg` gates and the `57`-entry key map, decrypts all `18` `HSUpdate.env` records and re-encrypts them to the original `348` B, and parses the quoted `<Packer>`/`<Delta>` elements rather than looking for them. `5` mutations, all caught. The lesson is recorded rather than hidden: a rendered page is not a byte-exact source, and a checker that fails on a mutation must be shown to fail for the right reason — this one caught the tool's own regression before the commit | **numeric / documentation synchronization** | fixed |
| 112 | **Vol `09`/`10` packed text inventories conflated rows, keys and archive counts and mislabelled encodings.** `T_MSG_VL_MINIGAME_*` matches `63` keys, not `57` (the latter omits `6` `_REWORD_` keys); two manager TSVs decode strictly as `cp932`, not `cp950`; `itemshop.txt` has `6,414` rows but `6,413` distinct `ItemCode` values (`2115051` is duplicated), and `290` is the count of non-empty `PakNum` values, not an independently verified count of archives. The text table has `4,100` rows, `4,099` distinct keys (duplicate `T_EVENT_TYPE_UNION_02`). Vol `09`/`10` corrected; `packed-text-inventory-verify.py` extracts both PGFN payloads, rechecks selected counts, strict encodings and document claims, without inferring runtime duplicate resolution or archive existence. | **numeric / encoding / documentation** | fixed |

| 113 | **The S2C census and framing harness overstated what width counts establish; 25 payload-bearing section titles said header-only.** The `296` test-width bucket contains `293` plain nonzero cells plus three fixed portions of string-tail cells, not `296` complete fixed payloads; `6314`/`6315`/`6712` have `u8 + char[15] + char[21] + u32` rather than `6174`’s `u32 + u32 + char[33]`. Variable-width labels enumerate individual reads, not a universal record or count rule; `487` is a prefix, not a proven body maximum. `9157` reads an extra `4` bytes plus a NUL string only on `v26 == 0`. Vol `05`–`07` headings, Vol `07` `9157`, Vol `10`, Vol `11` and SPEC were corrected. Historical frame test counts stay unchanged and are no proof of valid payloads; `s2c-payload-census.py` now compares headings, precise caveats and listing functions, with five mutations. | **protocol semantics / tooling scope / documentation** | fixed |

**Load-bearing observation:** defects 10, 11 and 12 are *narrative* — plausible prose the code
does not implement. They survived eight passes because they read correctly. Defects 17, 18 and 19 are *tooling* — found only by mutation testing (Passes 76–81), never by reading code. Defects 20 and 21 are the same class applied to addresses themselves: Pass 82–84 found **seven interior `sub_` names** and then **two dozen bare hex citations** that could not be what they were written as. Defect 22 is the warning shot for the next pass: it was **introduced by the edit that fixed defect 21**, and caught only by the listing re-check that pass had left outstanding — the objdump decode contradicts both addresses the rewrite cited. A rewrite is a change like any other; it gets the same three-way check as the original claim. Defect 23 hid behind the one blanket exemption Pass 84 left open (vol `09` excluded wholesale because it cites two PEs); an exemption is a choice never to look, and the citations it hid were a residue of the very defect Pass 84 was fixing. Defect 24 is the same shape at the next boundary — two launcher-family PEs with the same `ImageBase 0x00400000`: the volume had the Updator beside it and still described the wrong instructions, the wrong comparison order, and the wrong file-swap eligibility. Defect 25 is the synchronization surface itself: the check that claimed to own the tally did not read it, while the SPEC advertised an older pass’s count. Defect 26 is the same failure in the mutation ledger: the inventory called a tool tested that no case exercised, while the gate check had no case at all. Defect 27 is the smaller cousin: an exemption written instead of a test. Defect 28 is the census itself lying about what it had found. Defect 29 is the proof that said it had checked more than it had. Defect 30 is the census being right everywhere it was derived and wrong everywhere it was reported — every one of the four surfaces that quote the Vol 11 totals added the `38` in twice, in three different wrong numbers (`372`, `9,530` B, `767`/`730`). Defect 31 is the same drift one layer down: `82` where the binary was always `83`, and a coverage witness that believed a table cell rather than a documented opcode. Defect 32 is the witness being a list again, one level down — this time the omissions were the very files the volumes hash and cite. Defect 33 is the verifier that could not refuse — its two load-bearing premises (branch-free constructor, mutator set `{96,112}`) both downgraded to printouts. Defects 39–47 are the §1 **summary** tables transcribed from an earlier, unmeasured draft and never re-derived — the detail sections they summarize had already been beaten into agreement with the binary in Passes 81–104; only the front table was stale, and it is where a reader skims first. Defect 48 is the same class aimed at this file’s own bookkeeping, one document further out — the ledger row that certifies the tally was itself a stale tally. Defect 49 is the class’s purest specimen: a self-flagged “closed form” whose own justification didn’t add up — the three integers in the parenthetical had never been multiplied.
Defects 50–66 are the same failure at the wire-citation layer: every `.pak` catalog and most byte-string rows in the volumes named opcode bands as the carriers of their packed IDs — none of the bands existed. The pak catalogs were written from “which opcodes sound right” instead of from the sender/dispatcher census; the `S2C 9185` advisory retitle (defect 62) is the same class applied to a handler pair this pass had already annotated twice — the `resultCode == 1` branch is in exactly one of the two, and the two had been introduced as “byte-identical copies”.
Defects 67–71 are one layer further down (Pass 111): prose that the code does not support (67), a determinism conclusion stated as universal when it was only derivable for a stock install (68), a transcription rejected by the quote checker added the same pass (69), a two-function schema whose divergence had never been written down (70), and the new gate census tool itself printing FAIL while exiting `0` — caught only because the mutation suite is run, not read (71). Defect 72 is the same class one level further out (Pass 112): the `ADV`-notation reading note — itself the fix for the notation ambiguity — printed counts that no partition of the shipped tables reproduces; the header note, the volumes and the inventory now carry the census the tool verifies. Defect 73 is the same class applied to Vol `01`/`02` (Pass 113): the startup-reachability claim for the TW `CClientOption` ctor was stated flat, but the image is VM-packed, so at rest it is inference from the `.rdata` static-ctor table — now stated as such, with the machine-checkable bounds pinned by `tools/crt-init-table.py`. Defect 74 is the same class one document further out (Pass 114): the current-state `§6` table kept the pre-Pass-57 `"/ASRY"` verdict — the same "surface stale while detail section was fixed" failure the register already records for defects `39`–`50` — and a re-implementation author scanning current-state tables would have concluded `/ASRY` is absent from the image when it is compiled in as stack immediates. Defect 75 is the same class one volume later (Pass 116): a parenthetical in Vol `02` §5.1 carried the withdrawn verdict after Pass 114 had already stamped Vol `02` as correct — the surface sweep missed a cell the detail sections did not mention. All four defects (72–75) are of that one shape. None of the defects here changes a byte of the documented wire formats; what they change is what an implementer may trust at startup, and what a suite report is worth.
Defect 34 is the deriver that read every composer window from the start of the function — the `6708` `0` B Req was “derived” as the `20005` Ping’s `4` bytes.
Defect 35 is the front-end table counting the duplicate section, one surface away from the corrected headline.
Defect 36 is the sum that never added up in the very row it lived in; defect 37 is the tally that was never re-derived from the table that holds it.
Defect 38 is the formula that was never added up from the rows printed beneath it.
Pass 99 found nothing wrong in the §1 volume coverage cells (`247`/`166`/`139`/`152`/`235` all reproduce) — but after defect 35, a front-end table is no longer trusted until it is read by a tool.
Pass 100 reads the S2C §1 master tables for the first time — every number in Vol `10` §9.2 reproduces exactly; nothing was wrong.
---

## 2. Live doubt — exactly one

| Doubt | Why it cannot be closed | What *is* established |
| :--- | :--- | :--- |
| **`.rep` on-disk layout** | no `.rep` sample exists in the workspace; it is not searchable | header `16` B, element A `138` B, element B `12+L` — all three re-derived from the writer's own instructions, each bounded by its `ret` (§42–43) |

The residual risk is stated precisely in §43.2 and is worth repeating here: the listing's hand
count, the encoder/decoder round-trip, and the instruction-level derivation **all read the same
writer function**. If that function is not the one that produces shipping `.rep` files, all
three are wrong together and none would notice. Only a real file can rule that out.

---

## 3. Hardcoded constants — verified in the image

| Constant | Value | Width | Where | Occurrences in image |
| :--- | :--- | :---: | :--- | ---: |
| `skey` XOR | `0x453AB2F9` | `4` B | `sub_5C8D60` | `1` |
| `ckey` XOR | `0x177EEA12` | `4` B | `sub_5C8D60` | `1` |
| Observer grid sentinel | `720895` (`0x000AFFFF`) | `4` B | `sub_B0AEE0` | `60` (see §3.1) |
| Error telemetry opcode | `0x7D76` (`32118`) | `2` B | `sub_C72940` | `968` |
| Lag controller ceiling | `0x2710` (`10000` ms) | `2` B | `sub_B0B290` | `86` |
| `float16` magic | `0x3F9` (`1017`) | `2` B | decoder | `423` |

**The `Width` column is load-bearing, not decoration (Pass 125, defect `79`).** Until
Pass 125 the table gave a value and a count but no width, and the four gates below only
asked whether the value appeared *at all* (`n > 0`). Recomputed at `4` B — the natural
guess for a "constant" — three of the six rows do not reproduce: telemetry is `954`,
the lag ceiling `57`, the `float16` magic `37`. All six reproduce **exactly** at the
narrowest width that fits the value, which is what the table now states:
`tools/gap-register-verify.py` section `[C]` re-derives every row at its stated width
and requires equality, so a wrong count, a wrong width, or a table edited without
re-measuring all fail the tool.

Additional hardcoded values recorded in the volumes but *not* located by literal search
because they are computed rather than stored:

| Value | How it is produced |
| :--- | :--- |
| `tx_k4` = `((c_enc << 11) \| (ckey >> 21)) & 0xFFFFFFFF` | **computed**, not a stored seed |
| `rx_k4` = `((s_dec << 27) \| (skey >> 5)) & 0xFFFFFFFF` | **computed**, not a stored seed |
| `c_enc = (skey ^ ckey) ^ 0xAAAAAAAA` | stored operands `0xAAAAAAAA` / `0x55555555` |
| `s_dec = (skey ^ ckey) ^ 0x55555555` | same |

> **Correction to a widely-repeated misreading.** `0x9A11E891` and `0x16F56DF7` appear **zero
> times** in the image. They are not seeds of this client. The rolling-key ladder is seeded from
> `skey`/`ckey` negotiated at runtime; only the two XOR masks above are literal.

### 3.1 Why `720895` shows `60` occurrences but the volume says "only occurrence"

Vol `08` §2.2.1 says `0x000AFFFF` is *"the only occurrence of that literal in the entire `55 MB`
listing"*. That is **exactly right** — the decompiled listing (`FreeStyleU_DEVM.exe.c`,
`55,966,173` bytes) contains `720895` **once**. The *binary* contains the byte pattern
`FF FF 0A 00` **60** times, but those are coincidental 4-byte alignments in unrelated data, not
that constant.

**The lesson is about scope, not accuracy:** a uniqueness claim must name what it counted. "Only
occurrence in the listing" and "only occurrence in the image" are different and both can be true.

---

## 4. Unimplemented surfaces — the client does not execute these

| Surface | Evidence | Consequence for an emulator |
| :--- | :--- | :--- |
| `9003` (Observer) | absent from the binary entirely (`9` of `10` exist) | must not be sent |
| `9009` terminator | `sub_B0BE50` sends **only if** `*(this+1) != 0` | a server must **not** treat it as mandatory |
| `1019` local fabrication | a **non-host** client that fabricates `1019` is desynced by the next host `1023`; the host itself *echoes* every `1019` it receives (`sub_A52CC0`: read `7` fields → `sub_C6EFF0` → re-compose → `sub_A57890` broadcast) | `1019` must not be **originated** by a non-host client — the host rebroadcast is mandatory, not forbidden |
| HackShield engine | **inverted in this row until Pass 128.** `m_hackShield_off` is `dword_11B69E8` (slot `126`, `CClientOption +504`) and `0` means **ENABLED**: `sub_5C9EF0` runs `if ( dword_11B69E8 == 0 ) sub_5C87D0();`, and Vol `02` §2 already documented the field as "`0` (HackShield ENABLED)". The engine path is taken on a stock install | an emulator must expect the `/ASRY` startup work; stubbing startup alone will not reproduce it |
| `HSUpdate.exe` | no network imports (`0` hits for `WININET`/`WS2_32`/`WSOCK32`, and the full PE import table is `109` functions across `10` DLLs: `KERNEL32`/`USER32`/`GDI32` + CRT only) — **but it is not "a progress-only stub" in the sense this row first implied.** `sub_CCD686` `CreateProcessA`s it, waits on a named event, and on exit code `0` reads `<cwd>\Update` as a directory, so the `/ASRY` path has a real file-system side effect. Its PDB is `...\HackShield-bypass-master\Release\hsupdate.pdb`, and the installed `ehsvc.dll` is a bypass shim (`...\HackShield-bypass-master\Release\ehsvc.pdb`, imports `imagehlp.dll`, strings `\hshield\ehsvc_old.dll`) replacing AhnLab's `3,917,520` B module | no network to emulate, but the `Update/` directory and the relaunch must be tolerated; the tree is a bypass-hardened drop (§10.3.4) |
| P2P `6600` / `6601` | use `0xC6EDA0` / `0xC6EE60`, not the composer session pair | not composer-session messages (§P70) |
| Gated opcodes whose length the TX/RX cross-check cannot pair | the *pairing test* was "the decomposer opens with `sub_C6F0E0`/`sub_C6F140`", which is wrong: `1000`'s handler `sub_A4E430` reads 5 fields via `sub_C6F260`/`sub_C6F1A0`/`sub_C6F2C0` and re-composes, so it is a full echo path, not a missing one | these are **not** unimplemented; the earlier count of "two" came from the faulty pairing test and is retired (§5AP) |

### 4.1 Stub-declared opcodes — and what a stub is scoped to

**Corrected Pass 130 (defect `102`).** The row above used to read: *"`7` opcodes carry an
explicit no-op / empty stub declaration in the volumes: `6036`, `7095`, `8204`, `8206`,
`8264`, `8302`, `9000`. A re-implementation may accept and discard these; they change no
state."* Both halves of that were wrong, and the second half is the one an emulator author
pays for.

**What is actually empty is a vtable *slot*, in one class, not the opcode.** The listing
really does give ten `CLogicLayer_Game` / `CLogicLayer_GamePlayGround` dispatcher slots a
body that is nothing but `;` — `0x00978AD0`–`0x00978B20` and `0x009850D0`–`0x00985100`,
matching the volumes' "base-class no-op stubs". But `CLogicLayer_GamePractice` and
`CLogicLayer_GamePlayGround` **override** those same slots with real deserialisers. Discarding
`8204`, `8206`, `8264`, `8803`, `6036`, `6017`, `4002` or `6030` loses state in exactly the
mode it matters:

| Opcode | Empty base slot | Real override | What the override does |
| :---: | :--- | :--- | :--- |
| `8204` | `CLogicLayer_Game@0x00978AF0` | `CLogicLayer_GamePractice@0x009A7590` | `memcpy`s a `a4`-byte challenge blob into `+0x824`, then sends `C2S 8201` |
| `8206` | `CLogicLayer_Game@0x00978B00` | `CLogicLayer_GamePractice@0x009A7750` | stores `dwPracticeLiveScore` |
| `8264` | `CLogicLayer_Game@0x00978B10` | `CLogicLayer_GamePractice@0x0099F700` | reads a `17`-B completion record (result, rewards, success flag) |
| `8803` | `CLogicLayer_Game@0x00978B20` | `CLogicLayer_GamePractice@0x0099F910` | calls `sub_99DEB0` to reset/advance Practice court state |
| `6036` | `CLogicLayer_Game@0x00985100` | `CLogicLayer_GamePlayGround@0x00984A30` | `8 + 8·N` team-lineup deserialiser (`200` lines) |
| `6017` | `CLogicLayer_Game@0x009850D0` | `CLogicLayer_GamePlayGround@0x00982800` | `memcpy`s team-member info (`176` lines) |
| `4002` | `CLogicLayer_Game@0x009850E0` | `CLogicLayer_GamePlayGround@0x00982FE0` | `4`-B court-exit |
| `6030` | `CLogicLayer_Game@0x009850F0` | `CLogicLayer_GamePlayGround@0x009822F0` | `4 + 113·N` roster load |

**The three genuine ones are `7095`, `8302` and `9000`** — each verified once, nowhere
overridden:

* `7095` — forwarded to `CInterfaceLayer_VSLobby::ProcessTCPPacket` (`0x00A879E0`), which has
  no `0x1BB7` arm at all; `0` B.
* `8302` — `CInterfaceLayer::CommonTCP` (`0x005EEF90` → `unknown_libname_180`), whose body is
  `{ ; }`; `0` B.
* `9000` — Observer broadcaster register: the payload is empty by construction, but the
  handler **is** the state change (`this[2]=1`, `this[3]=0`, then the `12 × 12` slot clear).
  "Discard it" is right for the parse and wrong for the state; the row says so now.

`tools/stub-override-census.py` re-derives all of this from the listing: the ten empty base
bodies, every override VA the volumes cite for them, and the three real stubs. A row that
calls an overridden opcode discardable, or a genuinely empty stub stateful, fails.

---

## 5. Structural gaps — all now explained, and each verified

These were open questions in Pass 81's first draft. Each is now resolved into a
**documented reason**, and `gap-register-verify.py` asserts the reason rather than the
count.

### 5.1 Five P2P opcodes with no composer session

| Opcode | Why it has no `possible_ctor_or_dtor_0` | Verified by |
| :--- | :--- | :--- |
| `6616` | **zero literal occurrences** in the listing; reachable only by arithmetic/vtable | `\b6616\b` count `== 0` |
| `6707` | built by `sub_C6E600(6707, …)`, a different send helper | the call is present |
| `20006` | built by `sub_C6F480(a3, 20006)`, not the session pair | the call is present |
| `1200` | the number is an **object offset** (`this + 1200`), not an opcode literal | offset form present |
| `6706` | the number is a **byte-field offset** (`*(_BYTE*)x + 6706`) | offset form present |

None is a failure. Each is a number that means something else, or a message built by a
path outside the composer-session family.

### 5.2 The two gated opcodes whose RX is not cross-checked

`1027` and `1031` — both have **two TX builders of different length** (`15`/`19` and
`17`/`21`), so a single RX figure cannot be paired against them. These are the same two
opcodes as defect 16 and §44. `p2p-tx-rx-crosscheck.py` now prints them under an explicit
`EXCLUDED` heading; before Pass 81 the exclusion was a bare `continue` and therefore
invisible — the same "computed then discarded" shape as the unprinted `impls disagree` list.

### 5.3 Tools that were outside mutation testing

All four are now covered; the suite is **`33/33`, all caught**:

| Tool | Mutation that proves the check is live |
| :--- | :--- |
| `pe-gate-bytecode-verify` | force slot 95's final store `1 → 0` |
| `pe-gate-compare-forms` | turn one gate compare immediate `$0x0 → $0x1` |
| `pe-call-sequence` | widen a writer in **both** gated `1001` builders |
| `opcode-spelling-census` | truncate the source to a stub |

`opcode-spelling-census` **was** the "asserts nothing" case: it ended with an
unconditional `return 0`. It now asserts that the spelling buckets sum to the opcode
count and that the non-literal residual stays small. That is defect 19.

### 5.4 Specification coverage

`1,051` section headings (`1,050` distinct — `S2C 6030` is documented twice), and **every
one cites at least one code address**. There are no purely-prose opcode sections.

## 5A. Cited function names that were not function entries

Pass 83 added the first check of a property nobody had tested: **does every `sub_XXXXXX` the
volumes cite point at a function entry?** Of `1,697` distinct cited names, **seven were interior
addresses** — branch targets written up as if they were standalone routines.

| Cited | Actually inside | Delta |
| :--- | :--- | ---: |
| `sub_5B84B0` | `sub_5B8380` | `+0x130` |
| `sub_5BD3E0` | `sub_5BD390` | `+0x50` |
| `sub_601DE0` | `sub_601480` | `+0x960` |
| `sub_8EEFE0` | `sub_8EEFA0` | `+0x40` |
| `sub_953BE0` | `sub_953790` | `+0x450` |
| `sub_B0BE70` | `sub_B0BE50` | `+0x20` |
| `sub_B0C140` | `sub_B0BE80` | `+0x2C0` |

**Why it matters beyond tidiness.** A re-implementation that copies `sub_B0C140` looks for a
routine at `0x00B0C140` and finds the middle of `sub_B0BE80`. The behaviour is real, but it lives
in the enclosing function reached through a branch — not callable from outside, and not
independently testable.

All seven now name the enclosing function and state the branch offset, e.g.
`` `sub_B0BE80(...)` (branch at `+0x2C0`) ``. `docs/protocol/tools/cited-va-resolve.py` asserts the
property and fails if any returns; it is mutation-tested (`33/33`).

Vol `08` was self-contradictory on one of them before the fix: line `152` presented `sub_B0C140`
as a function at `0x00B0C140`, while the table at line `190` already recorded the same address as
`+0x2C0` inside `sub_B0BE80`.

## 5B. Cited bare hex addresses that were not instruction entries or boundaries

Pass 84 asked the question of every **bare** `0x00XXXXXX` the volumes write inline —
`7,532` citations, `2,778` distinct, after excluding vol `09` (its `0x004xxxxx` citations
describe **FSLauncher.exe**, a different PE) and the `9` lines citing *file offsets*.
`docs/protocol/tools/cited-addr-classify.py` classifies each as **entry** (a `//----- (…)`
marker, `7,353`), **boundary** (an instruction boundary, `79`), or **annotated interior**
(`+0xNN` on the same line, `110`) — anything else is a hard failure. Part B re-verifies the
wrapper call-site table from the PE bytes (`12/12`). It is mutation-tested (`33/33`).

This pass also repaired the register of the previous pass: `AUDIT-pass27.md` cited six
interior addresses without the enclosing-function delta, and `AUDIT-gap-register.md` itself
cited fifteen more — the section now annotates every one with `+0xNN` of its containing entry.

Defect 21, the class this closes:

- **Invented routines.** The "Loaded Module & Hook Scanner" (`0x00B0FA10` `+0xF0` of `0x00B0F920`–`0x00B0FED0`)
  contained no module/Toolhelp32/prologue code at all — twelve inlined math helpers. The only
  `CreateToolhelp32Snapshot` in the image is `sub_5C85B0` (`0x005C85B0`), `TH32CS_SNAPPROCESS`
  — a single-instance guard. `_AhnHS_HSUpdateEx` (`0x00CCCF10`, `+0x224` of `sub_CCCCEC`) does
  not exist in this statically-linked image; the real pre-update path is `sub_5C87D0` →
  `sub_CCFEE1` (`GameCode = 1017`, timeout `600000`) → `sub_CCD686` → `CreateProcessA` of
  `HackShield\HSUpdate.exe`.
- **Mid-instruction citations written as functions.** `0x00C6E520` (`+0xD0` of
  `sub_C6E450`) as "`TCPClientConnect`"; `0x00C39900` (`+0x110` of `0x00C397F0`)/`0x00C398E0` as "base stubs" for the
  base `CInterfaceLayer` (its vtable `0x01087744` slots `40`/`43` hold the import jump thunk
  `0x00FE0D9C` — both methods are pure virtual; no stub exists); `0x00A2D910` (`+0xB0` of `0x00A2D860`) as the
  `S2C 7052` handler (the real route is `sub_A28430` `case 33` → Game vtable slot `+272` →
  `CLogicLayer_Game::sub_A2E090`, whose slot-40 call passes `cmdId = 8`); `0x00A5E6E0` (`+0x200` of `0x00A5E4E0`) as the
  "VSLobby TCP dispatcher" (`+0x200` of `sub_A5E4E0`); `0x00B0F700` as the `CSecureManager`
  destructor (the virtual dtor is `sub_B0F6F0`).
- **Not a vtable.** `0x010B3C24` (VSLobby) reads as ASCII; the real guessed vtable is
  `0x010B0D94` (five slots, all verified entries). The Game row's `P2P` cell survived because
  its vtable (`0x010B00D4`) does contain the cited pointer.
- **Unverifiable or unreachable ends.** Range ends `0x00C84000` (`+0x2B0` of `0x00C83D50`) and `0x00CCCF00` (`+0x214` of `0x00CCCCEC`) had no clean
  endpoint and were dropped in Pass 84; `0x00CCFF50` (`+0x6F` of `0x00CCFEE1`) likewise. Section-extent citations
  (`0x00401000` `.text` base) and **values cited as if addresses** (`0x000AFFFF` 720895,
  `0x00800000` = `128 << 16`, the CryptoAPI flag) are whitelisted by name as *values, never
  sites*.
- **Address cited as a data constant.** `0x00C70710` (vol `08`) was cited as if it were the
  address of the five zero hole-punch bytes. Those bytes do not exist at that address — they
  are built on the stack inside `IFSP2PNetServer::sub_C70710` (`0x00C70710`, an entry) and sent
  by `sendto(…, 5, …)`; the citation named the builder as if it were the storage.
- **Kept, with deltas.** `0x00C78CF0` (`+0x150` of `0x00C78BA0`)/`0x00C78BE0` (`+0x40` of `0x00C78BA0`) (coder halves), `0x00C6E560` (`+0x20` of `0x00C6E540`),
  `0x00C6E8F0` (`+0x10` of `0x00C6E8E0`), `0x00AE8040` (`+0xC0` of `0x00AE7F80`), `0x009815B6` (`+0x36` of `0x00981580`), `0x00AE8D1C` (`+0xB3C` of `0x00AE81E0`), `0x00CD2000` (`+0x40` of `0x00CD1FC0`) are cited only with
  an explicit `+0xNN` of their containing entry.

Every row above was fixed in vols 01, 02, 03, 04, 06, 08, 09, 10 and `AUDIT-inventory.md` /
`AUDIT-pass27.md`. Vol `07`'s case-10 fall-through row was rewritten in Pass 84 and the
rewrite was wrong (defect 22): the `je 0x00AE8DC4` at `0x00AE8D18` is case 11's own
`if (v55[21] == 0)` guard jumping to the epilogue, and `0x00AE8D1E` is the second member
read inside case 11, not "the case-11 arm". Pass 85 re-derived the arm from a fresh
objdump decode plus the C listing (`0x00AE8C4D` case-10 member read → `je 0x00AE8CF3`;
print block `0x010B6140` "Tournament Setting Complete"; fall into case 11 at `0x00AE8CF3`;
dead string arm `0x010B6124` "Tournament Setting failed!" at `0x00AE8C74`) and rewrote the
row to that.

## 5C. Cited vtable-line data addresses that were not function-pointer sites

Pass 85 aimed Pass 84's check at the other half of the PE: every `.rdata`/`.data` address
cited **on a line that mentions a vtable** (`vtable` / `vtbl` / `vftable`, case-insensitive),
in every volume and in the SPEC, excluding only `file offset` lines. (Vol `09` was exempted
from this check before Pass 86; its few vtable-line citations are all game-side
`CReplayDataHandle` sites and are now verified like any other. Launcher-context citations
without any `vtable` word are the business of §5D.) `docs/protocol/tools/cited-vtable-verify.py`
parses the PE section headers and puts each such citation in exactly one bucket:

- **`.text` pointer site** — the dword at the address lies in `.text`. Covers vtable bases
  (slot 0 is a function pointer — even a single-slot table like `CMacroChat`'s, whose slot 0
  is `sub_AE9DA0` `0x00AE9DA0`, directly followed in `.rdata` by unrelated `"animename.txt"`
  / `"macroanim"` strings), slot cites (`vtable+432`, e.g. `0x010AD634` = `0x010AD484+0x1B0`),
  and the IAT (`0x0106D4C8`).
- **annotated** — the same line carries an explicit hatch (`+0xNN`, `ASCII`, `not a vtable`,
  `non-vtable`): the cite is the documented mis-typed address itself (e.g. `0x010B3C24` in the
  vol 02 correction note, whose dwords read as ASCII).
- **BSS storage** — the address lies in `.data`'s `0x60000`-byte virtual tail beyond its raw
  bytes; the file holds no bytes to judge, and these lines cite storage (e.g. the SPEC's
  `CSecureManager` singleton `0x011B6B30`).
- **anything else fails** with `file:line` — an address outside every section, or one whose
  dword is not a `.text` pointer (the defect-21 VSLobby failure).

Result on the current texts: `45` citations — `30` `.text` pointer sites, `14` annotated,
`1` BSS storage, **`0` failures**. A first draft of this check demanded `>= 4` `.text` pointers
in the first six dwords and would have rejected `0x010B641C` (the `CMacroChat` vtable) for the
wrong reason; the uniform rule is slot 0 only, because slot 0 is all the class declares.
It is mutation-tested (`33/33`, case “cited-vtable-verify: ASCII vtable claim” — the case appends
an unannotated `0x010B3C24` ASCII-as-vtable line, the defect-21 failure exactly).

## 5D. Volume 09 — the last blanket exemption, and what it was hiding

Pass 84 exempted `09-launcher-bootstrap-http-and-pak-formats.md` from both citation checkers
because it cites different executables. Pass 86 removed the original game/launcher exemption
and re-derived the claims against `FSLauncher.exe` (`ImageBase 0x00400000`; `.text` at `0x00401000`, vsize `0x173F2`, instruction
bytes end at `0x004183F2` (`+0x173F2` from the `.text` base) — everything after that is zero
padding in the raw section; `.rdata` `0x00419000` (`+0x0`) through `0x0041E2BE` (`+0x52BE`);
`.data` `0x0041F000` (`+0x0`) through `0x004217AC` (`+0x27AC`); `.rsrc` `0x00422000` (`+0x0`)
through `0x006499B0` (`+0x2279B0`); no exports; entry `0x00415DBA` (`+0x15DBA`, the RVA)),
while its `0x005xxxxx`+ citations describe `FreeStyleU_DEVM.exe`. Pass 87 widens that same
split to the third executable, `FSLauncherUpdator.exe`; see §5E.

`docs/protocol/tools/cited-launcher-classify.py` assigns each citation to a **context** — the
governing markdown heading (`#`…) is Updator context when it names
`FSLauncherUpdator`/`Updator.exe` (checked first), launcher context when it names the launcher
(`FSLauncher`, `launcher`, `makefsarg`, `CreateProcess`, `Option.ini`, `JCPatchLib`, `.vck`,
`Launcher.mst`, `wasabii`, `update`, case-insensitive), and game context otherwise — and
verifies it against the PE that context describes:

- **Launcher context.** `.text` citations must be instruction starts in an `objdump` sweep of
  `.text` (`0x00401000`–`0x004183F1` (`+0x173F1` from the `.text` base); anything at
  `0x004183F2` (`+0x173F2`) or later is zero padding), or carry
  `+0xNN`. `.rdata`/`.data`/`.rsrc` citations must lie inside the cited section — and a data
  citation paired with a double-quoted `[ -~]{4,}` literal on the same line must have the
  literal as a **byte-for-byte prefix** of the bytes at the site. That byte-for-byte rule fires
  only when no other launcher-family data citation is on the line. In the current text only
  `"FreeStyle.exe"` at `0x0041F104` (`+0x104` from the `.data` base) is machine-string
  verified. `"%s:%s"` at `0x0041F358` (`+0x358`) and `"already game is on running"` at
  `0x0041F7F8` (`+0x7F8`) are byte-verified by hand (`%s:%s\0` at raw `0x1F358`;
  `already game is on running\0` at raw `0x1F7F8`) but not by the tool — the former line
  overlaps the Updator `.rdata` in three places, and the latter line also cites the launcher
  import address table; in either case the rule requires the string site to be the line's sole
  launcher-family data citation. The abort message of the single-instance guard stands.
- **Game context.** The game-`.text` rule of §5B (marker / instruction boundary of the
  containing function / `+0xNN`) — this closes the second blind spot, since vol `09`'s game-side
  citations (the `WinMain` table, `0x005C9EF0` et al.) had never been classified at all:
  `144` entries, `7` boundaries, `9` annotated interiors. Game data citations must lie in
  `.rdata`/`.data`/`.rsrc` (or be BSS storage).
- `0x00800000` (`128 << 16`, the CryptoAPI `dwFlags` value) is whitelisted by name as a
  *value, never a site*, exactly as in §5B.

Defect 23, the class this closes — **an exemption is a choice never to look.** The exemption
hid three citations: the `Tricod` region end `0x00CCCF00` (`+0x214` of `0x00CCCCEC`, mid-instruction —
the same unterminated end Pass 84 removed from vols 01/10), and `0x00402ECB` (`+0x1ECB` from the
launcher `.text` base) cited as the address holding `http://patch2k8.fsonline.com.tw/TWN/`.
That address is a `push 0x0041F2C8` site; the URL is runtime-formatted at load time from
`Option.ini` (`[PATCH]` `HTTPIP`/`HTTPPATH`, the shipped file yields
`http://patch2k8.fsonline.com.tw/TWN/`) and **does not exist anywhere in `FSLauncher.exe`** —
a literal scan finds no `patch2k8` or `fsonline` bytes. The doc now cites `0x0041F2C8`
(`+0x2C8` from the `.data` base, the `%s%s/` format string) and says what it is. The third:
`0x0040B862` was cited as the `CreateToolhelp32Snapshot` call site when it is the
`push $0x2` of the `TH32CS_SNAPPROCESS` argument; the actual call is `0x0040B86F` (`+0x86F` from the launcher `.text` base)
(verified against the import thunk table: `0x00415F5E` = `jmp *0x00419058` → `KERNEL32!CreateToolhelp32Snapshot`,
and `movl $0x128, 0x18(%esp)` at `0x0040B883` confirms the `dwSize = 0x128` the doc claims).

Vol `09`'s vtable-line citations (`CReplayDataHandle`, §12) are now checked by §5C's tool as
well: `0x010AFEC0` / `0x010AFE6C` hold `.text` pointers, `0` failures. The full census for the
current tree (the tool's own buckets): `144` game entries, `7` game boundaries, `9` annotated game
interiors, `22` game-data citations contained in `.rdata`/`.data`/`.rsrc`; `12` Updator
`.text` boundary citations and `20` Updator data citations contained in its sections; `93` launcher
`.text` boundary citations, `1` string-verified launcher string site, `15` other contained
launcher data citations, `100` counted values, `0` unexplained. The suite is mutation-tested
for this path too (`33/33`, case “cited-launcher-classify: interior cite, no delta” — a bare
`0x00C6E560` (`+0x20` of `0x00C6E540`) appended to vol `09` must fail; plus “cited-launcher-classify:
Updator string-site mismatch” — a deliberately wrong literal at that Updator site must fail).

## 5E. Volume 09 — the updater PE that the launcher spawns

Pass 87 followed vol `09`'s own target-binary table to a PE it had not checked:
`FSLauncherUpdator.exe` (`24,576` B, MD5 `b2abe8452317a03ea6b5b7af33d4221d`, `PE32`,
`ImageBase 0x00400000`, MFC42, no exports). The address-exact derivation lives in
vol `09` §2.2a; this section records what the re-derivation established and which
prior claims moved.

- **`FSLauncherVck_TWN.vck` is `48` B**: `/FSLauncher.exe` `LF`, then the `32`-hex MD5 of
  the checked-in `FSLauncher.exe` **file bytes**; `md5sum FSLauncher.exe` prints
  `8a330e42b6e7650a3b15923f1e4e1ef5`. The digest of the literal ASCII bytes
  `FSLauncher.exe` is `1de12792e198601940aa2fa915e2b3f9` and is not the manifest value.
  Vol `01` line `29` now says the same thing.
- **The launcher-side spawn block removes/renames the suffixed `_` companion, pushes the
  updater path, and calls `CreateProcessA`.** Its startup-info block has
  `dwFlags = 1` (`STARTF_USESHOWWINDOW`) and `wShowWindow = 5` (`SW_SHOW`), the
  `GetStartupInfoA` argument thunk is used for the startup-info argument, and
  `lpProcessInformation` is a stack-slot pointer. On success the launcher calls a
  pass-through shim to `MFC42.DLL` ordinal `4376`; the cited range does not contain a
  direct process-exit instruction.
- **The Updator timer compares the pre-increment counter**, not the post-increment value.
  Below the threshold, the handler jumps to the outer routine that checks/kills the old
  launcher and performs the swap. Above it, the handler kills the timer and issues
  `Update Fail!` through MFC42 ordinal `#1200`; it still reaches the outer routine once
  more before returning to the dispatcher.
- **The worker result controls the swap.** The worker scans the Toolhelp list, normalizes
  `szExeFile` through imported `toupper`, and searches it with `strstr`. If the wedged
  launcher is found it is force-killed and the worker returns `1`; the caller skips the
  file swap on that tick. If the worker returns `0`, the caller stops the timer and runs
  two `fopen`/`fclose`/`remove`/`rename` pairs, proving the two pairs
  `FSLauncher.exe`/`FSLauncher.exe_` and `interface.dll`/`interface.dll_`.
- **`_splitpath` and `sprintf` are not in the swap path.** They process the Toolhelp
  `szExeFile` copy when it contains a drive separator.
- **The named import set is exact**, not sampled: `9` `KERNEL32.dll` imports, `25` `MSVCRT.dll`
  imports, `9` `USER32.dll` imports, `SHELL32.dll!ShellExecuteA` (`1`), plus `91` ordinal-imported
  `MFC42.DLL` symbols — `135` imports total, no exports. The `.data` string bytes are exactly
  `Update Fail!`, `interface.dll`, `open`, `s`, `r`, `_`, `FSLauncher.exe`, and `%s%s`;
  the one-byte `s` literal is the `lpParameters` argument at both `ShellExecuteA` calls.
- **`cited-launcher-classify.py` now knows all three PEs.** It checks launcher-context claims
  against `FSLauncher.exe`, Updator-context claims against `FSLauncherUpdator.exe`, and
  game-context claims against the game PE; both launcher-family images are accepted in
  either context because they overlap in address space. The mutation harness previously
  copied only `FSLauncher.exe` into its replica, so the current baseline exited `2`
  (`missing FSLauncherUpdator.exe`) rather than running; it now copies both, and the
  `cited-launcher-classify` suite was `26` cases at Pass 87; it is `33/33` now, including the new Updator string-site case.
- **Checks on this pass:** `cited-launcher-classify.py` PASS, `mutation-test.py` PASS
  (`26` cases at Pass 87), `cited-addr-classify.py` PASS, `gap-register-verify.py` PASS,
  `totals-reconcile.py` PASS. The `.rep` file was not opened, and the `FSLauncherVck_TWN.vck`
  bytes were untouched.

## 5F. The register was not being checked by the check that claims to own it

Pass 88 audited the audit’s own synchronization surface. `PROTOCOL_SPECIFICATION.md` §3A
still advertised **`14` fixed defects** with an `11` documentation / `3` tooling split long
after the register had advanced to `20`; `docs/protocol/AUDIT-gap-register.md` §5.3 still
advertised the old `21`-of-`21` suite total; and `gap-register-verify.py` described itself
as re-verifying the register even though it never opened it, the SPEC’s tally line, or the
mutation-test case list. The only cross-file guarantee was human memory.

The current check now enforces the synchronization that can be checked mechanically:

- the register’s tally line must be machine-readable;
- the SPEC’s §3A current-tally line must match its `fixed` / `open` / `doubt` counts;
- the register’s mutation count must equal the `CASES` list length parsed from
  `mutation-test.py`;
- the stale slash-form suite totals for `21`, `25` and `26` were rejected at Pass 88;
  Pass 89 adds `28` (the same number twice, separated by a slash).

It does **not** invent or re-derive the defect-table accounting — the register remains the
authority for that, as intended. Its contribution is narrower and stronger: the SPEC and the
executable suite cannot silently disagree with the register’s advertised numbers.

The mutation suite covers both directions of the drift: `gap-register-verify: SPEC tally drift`
corrupts the SPEC’s `fixed defects` count, and `gap-register-verify: register mutation-count drift`
corrupts the register’s `mutation cases` count. Either must make the verifier exit `1`.
The two cases brought the suite to `28` at Pass 88; Pass 89 extends the ledger itself.

## 5G. The mutation ledger claimed coverage that did not exist

Pass 89 audited the tool list against `mutation-test.py`’s `CASES`. `AUDIT-inventory.md`
had carried `rep-roundtrip-verify.py` as mutation-tested in Pass 76 and repeated that status
into Passes 77–80, but the harness never contained a case for it. Separately,
`p2p-gate-verify.py` — the check that the P2P arms are constructor-fixed and not reachable by
a write through the `CClientOption` singleton — was not mutation-tested at all.

The current suite now covers both; `rep-roundtrip-verify.py` mutates its transcribed A-wire
size, and `p2p-gate-verify.py` has both a constructor-store mutation (`*(this + 95) = 1` → `0`)
and a synthetic same-object write through `dword_11B67F0` appended to the listing. Either must
make the relevant tool exit `1`.

The suite was `31` at Pass 89. This pass adds defect `26`; it does **not** rewrite the
historical inventory—its tallies remain an appendix of what each pass believed at the time.

At Pass 89, two tool files remained outside the mutation suite. Pass 90 re-examines the first
of them in §5H; the second remains deliberately outside:

- `byte-semantics.py` was listed as untestable, but its claim is pass/fail and is falsifiable by
  appending one decomposed byte used as a mask (§5H).
- `field-writer-census.py` is a manual census whose exit status is the number of writes it
  finds, not a pass/fail verdict; it stays documented, not counted.

## 5H. The “untestable” verifier was not untestable

Pass 90 challenged the one remaining pass/fail tool excused in §5G. `byte-semantics.py`
prints whether any decomposer destination is later used with `& 0xNN` inside its own
function. That predicate can be falsified with a dead function; realism is not required for
a mutation case, only that the tool reaches the same code path it exists to check.

The case appends a synthetic `sub_FADE00` that calls `sub_C6F0E0`, then combines the result
with `0x80`. The tool’s `[1]` masked-destination census must become non-empty and the tool
must exit `1`. The mutation is caught.

The suite was `32` at Pass 90. This pass adds defect `27`. At that time `field-writer-census.py`
remained documented as a non-verifier; Pass 91 re-audits it in §5I.

## 5I. The one remaining census was not trustworthy

Pass 91 audited `field-writer-census.py`, the only file still outside the suite after Pass 90.
It was not merely non-verifier; it was an incorrect verifier that never had to answer for its
answer. A run showed the same root failure: comparisons such as `a + 536 == 1` were counted as
writers, multi-line right-hand sides were printed as if they were assignments, the listing was
opened relative to the caller’s current directory with the wrong encoding, and the number of
writers was returned as the process exit status.

The tool now:

- resolves `FreeStyleU_DEVM.exe.c` relative to itself and reads cp936;
- accepts an assignment only when `=` is not the start of a comparison (`==` is rejected);
- keeps right-hand sides on one line and suppresses zero/`nullptr` stores;
- exits `0` for a completed census and `1` when `--expect N` does not match the found count.

The mutation case appends a dead function with one extra writer to the CClientOption slot-158
byte offset and supplies `--expect 16`; the tool must go red. The suite is `33/33`, all caught.
Every pass/fail verifier in `tools/` is in the mutation suite.

## 5J. The harness’s byte-identical witness was too narrow

Pass 92 audited `mutation-test.py`’s own claim. The harness is not itself in the suite; it is
the runner. Its closing proof, however, rested on a watched subset. The subset covered the
game PE/listing, `PROTOCOL_SPECIFICATION.md`, this register, two volumes and the Lua constants,
but omitted `FSLauncher.exe`, `FSLauncherUpdator.exe`, the rest of `docs/`, the tool sources and
the remaining top-level Markdown. The process would still have printed a clean result for a
modification anywhere outside that subset.

The watch now covers all documentation and script evidence, the launcher-family PEs, the game
PE/listing, and top-level Markdown. The multi-gigabyte `.pak`/`.zip` asset archives are not
present in the mutation replica and no tool under test reads them; they are excluded rather
than silently claimed as hashed. The final line now says `evidence files byte-identical`, which
is what the witness actually proves.

The first expanded-witness run also caught `_spec_tally` still pinned to the previous SPEC
fixed-defect literal, so it no longer mutated the SPEC at all. The SPEC and register corruption
cases now use regular expressions over the current numbers rather than fixed literals.

The mutation suite remains `33/33`, all caught. This pass adds defect `29`.


## 5K. The Vol-11 harness accounting was inflated by counting the header-only set twice

Pass 93 re-derived the Volume 11 numbers from the census in Vol 10 §9.2 and from the three `S2C`
master tables. The census is self-consistent and mechanically reproducible:

- `526` handlers: `296` exact fixed non-zero (`293` pure `` `N` B `` cells + `6212`/`9157`/`9158`,
  whose `N B + NUL-terminated string` shape is read through `READ` rows of fixed width),
  `38` proven header-only (`` `0` B ``), `186` prefix + variable rows,
  `4` length-parameterised (`a3`/`a4`), `2` conditional/formula (`6496`, `8713`).
- The fixed non-zero payload bytes sum to `3,950` B — the same figure Vol 10 prints as a coverage
  metric — and `334 × 15 + 3,950 = `8,960` B`.

Vol 11 §2 quoted this split correctly. Every other surface that quoted the totals quoted them wrong,
all in the same direction — the `38` header-only handlers were counted twice:

- **Vol 11** §3 annotated `S2C_SIZES` as `# 334 entries` and reported `334 / 334` non-zero round-trips;
  §3.3 fed `372` sized bodies (`334` “non-zero” + `38` header-only) and billed the synthetic `.rep` at
  `9,530` B (`372 × 15 + 3,950`); §4 served `372` frames from the armed pair; §7.2 recorded `372`
  records / `9,530` B.
- **Vol 10** §6’s confidence table advertised `334/334` + `38/38` + `395/395` and `372` records /
  `9,530` B (double-adding the `38` to the `334`).
- **Vol 01** §2.6 advertised `767/767` round-trips.
- **The SPEC** front page advertised `730` opcode round-trips in the Vol-11 row while its §34
  advertised `767/767`, `334/334` + `38/38`, `372` sized bodies and `9,530` B — and still claimed
  `10` modular volumes while listing Vol `11`.
- **The inventory** confidence ledger advertised `767/767` harness frames. That one token was
  corrected to `729/729`; the inventory remains otherwise unchanged, as historical.

The corrected figures are forced by the census: **`296/296` fixed `S2C`, `38/38` header-only and
`395/395` `C2S` — `729/729` in total**; **`334` sized bodies** through the `.rep` writer;
**`334 × 15 + 3,950 = `8,960` B`**; **`334` records**, `0` cursor desynchronisations.

A new tool, `harness-accounting-verify.py`, re-derives the census from the three master tables,
asserts the arithmetic identities, and then requires the corrected literals in the SPEC (front
page, Vol-11 row, §34), Vols 01/10/11 and the inventory ledger while forbidding the stale ones —
including the front-page volume count (`11` table rows == `11` numbered volumes == the stated
`11`). It reads no binary; these numbers are documentation accounting, and the tool says so. Its
mutation case corrupts the SPEC’s round-trip total (`729` → `730`); the tool must exit `1`.

The suite is now `34/34`, all caught. This pass adds defect `30`.


## 5L. The dispatcher census was stale in the volumes and unproven as a witness

Pass 94 started from the open `1079`-vs-`1074` reconciliation lead and landed two findings on the
dispatcher surface.

**Stale in the volumes.** Three surfaces still claimed `CLogicLayer_Game` (`0x00A25300`) dispatches
`82` opcodes: Vol `01` §5’s dispatch summary — which also credited Game with `5014..5015`, opcodes the
documented top-end disjointness assigns to Host — and the SPEC Vol-08 row and §14 item. The reconciled
authority is `83` (`47` `1001`-based + `29` `6501`-based + `4` direct-switch `1305`/`5011`/`5013`/`6500`
+ `1300`, `20005`, `20006`), stated three times in Vol `08` §4.0/§4.0.1 and reproduced from the listing
by `dispatch-coverage.py` (Game `83`, union `168`). All three surfaces now say `83` and enumerate the split.

**Unproven as a witness.** `dispatch-coverage.py` certifies that every dispatched opcode is documented,
so its notion of “documented” must not admit non-opcode cells. Its regex did: `^\|\s*\*?\*?`?(\d{1,5})`?.*$`
passed the `$lv..$OMT` cheat-command ids (`1..41`) and the Vol `08` wire-layout field ordinals, so its printed
denominator `1,079` was `36` non-opcode cells over `1,043` opcode-bearing ones, and a dispatched opcode
could in principle have been certified by an unrelated table row. The witness now admits only:

- `### C2S`/`### S2C`/`### P2P` heading numbers (`1,033` distinct),
- bold master-table opcode rows (`| **`N`** |`) — which is where the nine Observer opcodes live; they have
  no `###` headings by design, and their dispatcher (`sub_B0B290`) is under test here,
- local disconnect event `5` (Vol `05` master-table row, italic).

`dispatched but NOT documented: 0 -> []` still holds under the tightened set. The inventory §23.3 sentence
(`168 ⊂ 1,079` → `168 ⊂ 1,043`) and its “numeric opcode rows” wording were corrected to match.

Two mutation cases pin the witness. `_disp_doc` (op `1000`) must now also delete the `### P2P `1000``
section heading, because the tightened witness honours headings; `_disp_obs9001` deletes Vol `08`’s bold
`9001` row — the entirety of that opcode’s documentation — and the tool must report it dispatched but
undocumented and exit `1`.

The suite is now `35/35`, all caught. This pass adds defect `31`.


## 5M. The witness was a list, not an enumeration

Pass 95 closed the hole Pass 92 left one level down. `watched()` nominated specific roots (`docs/`,
`work_dreamAI/`) and top-level `*.md` — and missed everything else the volumes cite:

- `dreamAI/` — the `32` shipped `.lub` bytecode files. Vol `08` prints their `a2` values and a
  mode-dword-to-`.lub` table keyed on exactly these files; Vol `02` quotes `dreamAI/Script/system_functions.lua`.
- `HackShield/` — Vol `09` §10.2/§10.3 print the file size and MD5 of **every** file in the update stack
  (`HSUpdate.env`, `ehsvc.dll`, `HSInst.dll`, `AhnUpCtl.dll`, `AhnUpGS.dll`, `HSUpdate.exe`, `autoup.exe`, `3n.mhe`,
  `v3hunt.dll`, …). Those are exact-byte claims; a one-byte change anywhere under `HackShield/` falsifies them and
  nothing would have noticed.
- Root-level configuration the volumes quote: `Option.ini` (`[GAME]`/`[PATCH]`/`[LINK]`), `game.cfg`, `project.xml`,
  `Launcher.mst`, `Fullfileinfo.patch` (`23514`), `HackShield.hsb`, plus every cited DLL (`JCPatchLib.dll`,
  `libdfp.dll`, `errorreport.dll`, `BugTrap.dll`, `DSETUP.dll`, `cwebpage.dll`, `minizip.dll`, `mss32.dll`, `msxml4*.dll`,
  `dbghelp.dll`, `MFC71.dll`, `msvcr71.dll`, `msvcp71.dll`, `msvcr100.dll`, `msvcp100.dll`, `mfc100.dll`, `d3dx9_*.dll`).

`watched()` now enumerates `git ls-files -z` and hashes every tracked file, excluding only `.pak`/`.zip` archives
and the `res.zip.NNN` multi-part bundle (multi-GB asset archives, never in the mutation replica, never read by any
tool), and files larger than `16 MB` — the game listing exceeds that bound and is always watched explicitly. A failed
enumeration, or a tracked file vanishing mid-run, is a hard error, never a fallback to a narrower witness. The run
prints `evidence files watched: N` (currently **`1,980`** files, ~`458` MB, digest ~`1.5 s`).

The mutation suite remains `35/35`, all caught. This pass adds defect `32`.


## 5N. The option-table verifier could neither finish nor fail

Pass 96 audited `option-table-verify.py` on two axes: could it run, and would it ever refuse.

**It could not run usefully.** The runtime-mutator scan issued one regex pass over the `55` MB listing per
constructor slot — `208` passes — then counted newlines from position `0` for every match. A full tool run never
finished inside a `120 s` timeout, and the tool’s two suite baselines dominated the mutation suite (it was ~`4×`
slower with them). The scan is now a single pass with a newline index (`bisect`); the whole tool runs in ~`1.3 s`.

**It would not refuse on its load-bearing premises.** Vol `02` §2 fixes the runtime-mutable slots at exactly
`{96`, `112}`; the tool computed the actual set and, on finding anything else, printed `NOTE:` and exited `0`.
Likewise a branchy constructor — the premise last-write-wins depends on — only printed `WARNING:` and certified the
row set anyway. Both are hard failures (`return 1`), matching every other pass/fail tool in the suite.

A new mutation case appends a dead `dword_11B6A68 = 1;` store (slot `158`, byte offset `632`) at top level of the
listing; the verifier must report `{96,112,158}` and exit `1` — a third mutable slot is a specification bug to
surface, not a remark to skip. The suite is now `36/36`, all caught, and ~`4×` faster (`107 s`).

This defect is load-bearing for Vol `02` §2’s headline: “every packet-handler branch gated on `dword_11B6xxx` is
deterministic for TW `2013-04-16` **except the two mutable slots**.” An advisory-only check meant a third slot could
be introduced by any build change and the determinism claim would have stayed in the SPEC unchanged.

The suite is now `36/36`, all caught. This pass adds defect `33`.


## 5O. The deriver read the function, not the window

Pass 97 audited `payload-length-derive.py` against Vol `08`’s per-opcode tables, and every one of the seven entries the
Pass-62 fix left standing was a tool artifact, not a documentation error:

**The `6708` Req (`0` B) was never reachable.** The per-opcode span was computed from the **first** ctor match in the
function to the first `possible_ctor_or_dtor_2`, for **every** ctor in that function. `sub_A15760` holds the `20005` Ping
(one `sub_C6F800`, `4` B) and the `6708` snapshot (built via `sub_A39B30`, no composer writes of its own). The tool
attributed the `20005` window to `6708`, so `6708` “differed” from Vol `08`’s documented `0` B — and `6621` looked like
a `48`-vs-`8` documentation error when it was a `for ( i = 0; i < 6; ++i )` around two `int32` writes.

**Zero-write builders vanished.** The old code emitted an entry only when a window contained at least one writer call,
so `24` opcodes whose only builders send empty packets never appeared in the census at all — `83` derived against the
`106` distinct literal opcodes that the corpus demonstrably contains (§41.1 already said `106`). The zero-write builders
are the `0` B halves of the dual-builder opcodes (`6619` Peer, `6708` Req, `1244` Host relay) and they are the reason
Vol `08` documents `6619` as `0` B (Peer) with a `4` B Host relay on the same line.

**Variable-width writes were uncountable.** `sub_C6F530(…, Src, Size)` is a `memcpy` whose size is a call-site
argument — `6704`’s `char[15]` — so the fixed writer table under-counted that arm to `7` B. The width is now read from
the literal argument at the call site (`0xFu` → `15`), which brings `6704` to the documented `22` B.

**Runtime-variable arms are now labelled, not counted.** `6601` (`12 + 8·N … 12 + 12·N`), `6633` (`2`/`19`/`0`) and
`6704` (`3`/`22`, runtime `this+878`) are not fixed lengths and are no longer forced through the fixed-number
comparison — they are reported as `undecidable arm`, which is a census bucket, not a failure.

The bucket identity still holds (`106 = 95 + 0 + 3 + 5 + 3`), and the zero-agreement guard is unchanged. The suite is now
`37/37`, all caught. This pass adds defect `34`.


## 5P. The front-end table counted the duplicate, not the opcodes

`S2C 6030` is documented twice — Vol `05` (`Process_LoadGame`, authoritative) and Vol `06` (a Pass-50 section retained
for its detail, cross-linked). That yields `527` section headings over `139 + 153 + 235`, of which `526` are distinct
opcodes. Every census that matters knew this: Vol `10` §9.2 (`526/526`), the inventory (§30.2, §40.2), the SPEC headline
sentence (`526` distinct, with the `527` explicitly scoped to headings), and `totals-reconcile.py` (which whitelists the
`6030` dup and measures `526`).

Two surfaces in the SPEC did not know it: the **§2 plane table** (`Distinct Wire Opcodes` column — `527`) and **§14 item
`33`** (“All `527` Are Now Classified”, arguing against its own arithmetic `296 + 186 + 38 + 4 + 2 = 526`). Both have been
corrected, with `527` retained only where it means *section headings*.

The omission survived because `totals-reconcile.py` asserted only the grand total against its enumerated parts; the §2
cell was never read. The tool now parses that cell (`§2 plane table S2C distinct`) and fails if it ever disagrees with
the measured headings again — and a new mutation case (`527`) proves the guard is live. The suite is now `38/38`, all
caught. This pass adds defect `35`.


## 5Q. The pass after a defect checks the adjacent surface, and reads it this time

Defect 35 was born in a table the grand-total check never opened. Pass 99 applied the same reading to the table
**next to** it — §1’s per-volume coverage column — and found it clean: Vol `03` `247`, Vol `04` `166`, Vol `05` `139`,
Vol `06` `152` (measured `153` headings minus the whitelisted `6030` duplicate), Vol `07` `235`, all equal to what the
headings measure.

“Found correct” is not a reason to leave a surface unread, so `totals-reconcile.py` now parses those five cells too
(`§1 volume table`) and fails if any ever disagrees with the measured heading counts or the known `6030` duplicate
subtraction; `Mutation 39` reverts the Vol `06` cell to `153` and verifies the guard is live.

This is a **hardening, not a defect**: no figure in the §1 table was wrong, and this pass adds no defect. The SPEC
and register defect tally are unchanged at `31 fixed · 0 open · 1 live doubt`; the suite is now `39/39`, all caught.


## 5R. The largest derived census in the specification is now a tool

Vol `10` §9.2 is the specification’s densest accounting claim: `526` distinct S2C handlers in `7` classes
(`296`/`186`/`38`/`4`/`1`/`1`), a width-distribution table (`4` B → `100`, `8` B → `42`, `0` B → `38`, …), a `3,950` B
sum of fixed non-zero payloads, an explicit `38`-opcode header-only list, the `293` vs `3` decomposition of the fixed
non-zero `296` (`6212`/`9157`/`9158` carry a trailing NUL-terminated string), `44` distinct widths (`43` non-zero), and
the `char[33]` landmarks (`4` pure `41` B cells: `6174`/`6314`/`6315`/`6712`; `28` more with var rows). **Not one of
those numbers had ever been checked by a tool.**

Pass 100 adds `s2c-payload-census.py`: it parses the three §1 master tables, classifies every `Payload` cell, and
asserts — per volume header count, hex⇔opcode, `527` headings vs `526` rows with the whitelisted `6030` duplicate — every
number above, then parses Vol `10`’s own class and distribution tables so the two can never drift in either direction.
Everything reproduces: `139`/`152`/`235` rows, `293` pure `N` B + `3` string-tail cells = `296`, `3,906` B pure + `44` B
string fixed parts = **`3,950` B**, the documented `38`-opcode zero list verbatim, both Vol `10` §9.2 tables, and zero
unclassifiable cells. This is a **hardening, not a defect**; the tally is unchanged.

Two new mutation cases prove the guard is live: `1302` flipped to `4` B (header-only corruption) and Vol `10`’s
`296` → `297` (document drift). The suite stood at `41` then, all caught. This pass adds no defect.

## 5S. The C2S 395-handler premise is now a tool as well

Vol `11` round-trips “the `395` handlers whose master-table cell is a plain `` `N` B ``” and never checks one: `395`
entries (“`395 entries, Vol 3-4 sec 1`”), `395/395` round-trips, the largest body `2,049` B (`C2S 20002`,
`2049` B / `0x801` ⇒ `2,057` B frame), the uncoded `0`-B handshake pair `C2S 2/10/12`, and the (then `18`, now `19` since Pass 105 reclassified `9156`) excluded senders
whose cell is `K + ΣM_i·count_i` (`5001`…`32109`). Vol `10`’s frame-layer-harness row and the SPEC’s `729/729` rest on
the same number. **Nothing had ever verified that the cell classification it relies on is correct.**

Pass 101 adds `c2s-payload-census.py`: it parses the Vol `03`/`04` §1 master tables (`247` + `166`, header-matching),
requires `413` rows / `413` distinct opcodes, hex⇔opcode, and an exact match between the documented detail headings and
the master opcode set — then classifies every `Payload Size` cell. Exactly `395` are plain `` `N` B `` (including
`2`/`10`/`12` at `0` B) and exactly `18` are variant/formula cells, their opcode set pinned to
`{5001, 5509, 6035, 6143, 6147, 6211, 6310, 6316, 6382, 6440, 6444, 6450, 7900, 8019, 9302, 10021, 32107, 32109}` —
the four Vol `11` does not spell out (`6316`, `6440`, `6444`, `6450`) being hidden in its own “…”, and every named op
accounted for. The worked numbers reproduce: the largest plain body is `2,049` B (`C2S 20002`), frame `2,057` B;
`0x801 = 2,049` ✓. Everything reproduces exactly — this is a **hardening, not a defect**; the tally is unchanged.

Two new mutation cases prove the guard is live: `7900`’s variant cell flipped to a plain `4` B cell (counts `395`→`396`)
and `15001`’s hex nudged `0x3A99`→`0x3A9A` (hex⇔opcode). The suite stood at `43` then, all caught. This pass adds no defect.

*(Pass 105: the census gained two further checks — `[E]` every backtick-anchored literal in a master cell must appear in its detail section, and `[F]` every formula in a subsystem cell must match its section modulo the `N` ↔ `count`/`peerCount` alias — and `9156` was reclassified (plain `395 → 394`, variant `18 → 19`); the `7900` mutation’s baseline moved with it (`394 → 395`). See `§5V`.)*

## 5T. The `6708` closed form is now re-derived, not asserted

Vol `08` §4.0.2 printed forty-one RX rows that sum to `102 + 48·N` (`+ 8` in TW) — while its own master
table, the §4.0.2 summary row, the invariant box, Vol `01` and SPEC §14 all said `98 + 44·N` with a
`>= 118` B floor that nothing could produce. `p2p-6708-verify.py` re-derives the closed form from those
rows (prefix, stride, tail) and requires every surface to agree on the corrected one; `AUDIT-pass27.md`
keeps the historical figure, and the in-volume correction note is marked `formerly documented`. The
suite stood at `45` going in; two new cases bring it to `47`, all caught. This pass adds defect `38`.

## 5U. The deriver’s runtime-width residual is now printed and pinned

The payload-length deriver has always *collected* the writer calls whose size is not a literal; it
just never said so, and nothing could fail if that list changed. Pass 104 measures it: exactly **`4`**
uncounted widths in **2** builders — `1101` (fn `0x00A30000`, two `sub_C6F530` calls) is `L_s` (stage
blob) and `L_p` (per-lobby path), the runtime terms of Vol `08`’s `40 + L_s + Σ(4 + L_p)`; `1244`
(fn `0x00A4C900`, two `sub_C6F0E0` RX-family reads inside a TX window) is the echo builder that opens
a composer, stashes two bytes of the incoming frame in `this+64` and emits zero composer writes. The
deriver now prints the residual table, carries a falsifiable `--expect-uncounted N` guard (`1` on
drift), and a new mutation case appends a dead builder whose only writer is a runtime-width
`sub_C6F530` (residual `4 → 5`). Hardening, not a defect — the suite stood at `47` going in and is
now `48`, all caught. The defect tally is unchanged at `36`.

## 5V. The C2S §1 summary cells are now checked against their own detail sections

Every pass re-derived the detail sections from the listing; every pass left the
§1 summary tables — the page a reviewer skims first — unexamined, and they had
drifted from their own sections. Pass 105 ran the census’s new coverage checks
(`[E]`: every backtick-anchored literal in a master cell must appear in the
section’s `Payload Length:` lines — a cell may not promise sizes its section
cannot back; `[F]`: every formula in a subsystem cell must match its section
outside the heading line, modulo the `N` ↔ `count`/`peerCount` alias used by the
summaries) and found **nine** disagreements, each corrected and re-verified
against the binary:

- `Vol 03` `1003` — `250` B / `262` B w/ PCBang existed nowhere (`246`/`226`/`176`) (defect `39`)
- `Vol 03` `6053` — `15`/`19` → `17`/`21` B, both senders’ staging buffers are `17` B (defect `40`)
- `Vol 03` `6440` — `7 + strLen` → `8 + strLen` B (defect `41`)
- `Vol 03` `6892` — `12`/`16` → `6`/`7` B (defect `42`)
- `Vol 04` `8005` — phantom `9` B dropped; `8`/`12`/`13`/`14`/`21` B documented forms only (defect `43`)
- `Vol 04` `8007` — phantom `` `0 + 4*1` B (Dynamic) `` clause dropped; all four paths send fixed `4` B (defect `44`)
- `Vol 04` `9156` — `15`/`19` B (the `+0x0F`/`+0x13` offsets misread as sizes) → `20 + msgLen` B; the row was reclassified formula/variant, census plain `395 → 394`, variant `18 → 19`; Vol `11`’s executed `395 / 395` is retained as the historical record (defect `45`)
- `Vol 03` `6069` — flat `21` B implies a discrete variant that does not exist; cell rewritten as the full sub-form enumeration (defect `46`)
- `Vol 04` `32107` — `12 + 23*N` → `12 + 41*N` B in both the subsystem cell and the `### C2S `32107`` heading (41-B per-peer records; Vol `10` and the master cell already agreed) (defect `47`)

…and the inventory’s Defect-tally ledger row, still advertising `35` through
Passes 103–104, now reads `46` (defect `48`). The census prints the two new
coverage tables and fails on any it cannot satisfy; the evidence files are
byte-identical and all prior figures stand. Two new mutation cases pin the
checks: `6053`’s cell re-promising `15` B must make `[E]` exit `1`, and
`32107`’s heading reverting to `12 + 23*N` must make `[F]` exit `1`. The suite
stood at `48` going in and is now `50`, all caught. The defect tally moves
`36 → 46`.

## 5W. The P2P closed forms are now verified on every surface

Pass 105 left the five non-`6708` closed forms in Vol `08` §4.0.2 unpaired with
any tool (Pass 103’s `p2p-6708-verify.py` covered only `6708`). Pass 106
added `tools/p2p-closedforms-verify.py`: it pins `1101`/`1300`/`6601`/`6704`/
`6707` across the five surfaces that quote them (Vol `08` master row, Vol `08`
§4.0.2 row, Vol `08` detail section — token-normalised, so `2 * slotCount`,
`2 × slotCount` and `2 · slotCount` compare equal — plus Vol `01`’s
frame-table note and SPEC item `35`), re-derives the `6707` record from its
RX rows (`26` fields of `4` B each tiling `+0x04+104*i+0x00..+0x64`, `24`
`float32`, one `int32` prefix), and bans the worked example that broke.

It found one: the §4.0.2 `6707` row explained `104` B per player as
`u32 playerId + u32 flag + 23 × u32 stats` — an arithmetic contradiction
(`100` ≠ `104`) and a schema contradiction (the rows say `24 × float32`).
Corrected (defect `49`). The other four decompositions re-check clean.

Two new mutation cases pin the guard: re-adding `23 × u32 stats` must make
`[A]` exit `1`, and Vol `01`’s `6707` closed form flipping to `4 + 100·N`
must make `[C]` exit `1`. The suite stood at `50` going in and is now `52`,
all caught. The defect tally moves `46 → 47`.

## 5X. Hardening: every detail heading states its own opcode, cross-document

Pass 106 left one transcription of the opcode space unchecked: the detail
headings themselves (`### S2C `1302` (`0x0516`)`). The §1 master tables’
`hex == opcode` guard covers the table; the headings are a second,
independent transcription nothing read. Pass 107 adds
`tools/heading-hex-verify.py`: it censuses all `1051` headings by plane
(`413`/`527`/`111`), requires `hex == opcode` on each, requires the distinct
`(plane, opcode)` heading set to equal each master table’s set (P2P := Vol
`08` rows whose plane cell is not `C2S`/`S2C`; the `6030` duplicate stands),
requires every TCP-tagged Vol `08` master row to name an opcode documented
somewhere (`Vols 03–07`, or Vol `08` §2.2 for the `9000`–`9009` Observer
range), and requires every Vol `08` master-row hex to be its opcode — the
only master table nothing else hex-checked. All `1051` headings and `135`
Vol `08` rows re-verify clean; this pass adds **no** defect.

Two new mutation cases prove the guard is live: a C2S heading’s hex nudged
`0x03EB → 0x03EC` fails `[B]`, Vol `08`’s Observer `9001` row nudged
`0x2329 → 0x232A` fails `[E]`. The suite stood at `52` going in and is now
`54`, all caught. The defect tally is unchanged at `47`.

## 5Y. Hardening: Vol 09's wire identities, cross-document

The two out-of-band binary protocols in Vol 09 — the `errorreport.dll`
crash-upload TCP (`10001..24003`) and the `CTricodClient` IGA `STATUS`
opcodes (`2, 4, 5, 6`) — had never been re-derived or cross-checked against
SPEC, whose component accounting (`413+526+1+9+6+4+111+4 = 1,074`) rests on
both. Pass 108 adds `tools/vol09-wire-verify.py`: the crash-TCP table is
exactly the documented six (directions `C2S`/`S2C`, `hex == opcode`, prose
`ERR` pairs agree, `errorreport.dll` S2C switch `0x10003720` cited by both
SPEC and Vol 09), the IGA `STATUS` table is exactly `{2, 4, 5, 6}` (matching
the §9.2 prose and SPEC's headline), SPEC's transport-table row lists the
six with the 3+3 split and item 12's walkthrough names all six, and Vol 09's
hardcoded constants are self-consistent (`108`=`0x6C`, `4101`=`0x1005`,
`19001`=`0x4A39`, `16384`=`0x4000`, `268`=`0x10C`, `16116`=`0x3EF4`,
`5202`=`0x1452`). All clean: hardening, not a defect. The component-total
math stays where Pass 57 put it (`totals-reconcile.py`).

Two new mutation cases prove the guard is live: `24001`'s hex nudged
`0x5DC1 → 0x5DC2` fails `[A]`, the IGA `STATUS` table's `6` promoted to `7`
fails `[C]`. The suite stood at `54` going in and is now `56`, all caught.
The defect tally is unchanged at `47`.

## 5Z. Hardening: the Observer TCP plane, verified on every live surface

The Observer plane (`9000`–`9009`) is the only transport whose component
accounting lived entirely in one Vol `08` table plus two SPEC rows. Pass 109
adds `tools/observer-tcp-verify.py`: Vol `08` §2.2's table is exactly the
documented nine (the reserved gap `9003` is absent, directions `C2S`
`{9000, 9002, 9004, 9009}` / `S2C` `{9001, 9005–9008}`, size cells `0/8/
5 + frameLen` and `12/5 + frameLen/0`, `hex == opcode`), SPEC's transport
table lists the same two sets verbatim (`4` + `5`, matching the headline's
`4` Observer `C2S` / `5` Observer `S2C` and the Vol `08` component line's
`9`), §2.2.1's `12 × 12` slot-clear identity holds (`720895` == `0x000AFFFF`,
`FF FF 0A 00` little-endian), and SPEC / Vol `08` name the same RX family
(`0x00B0BE80` switch + `0x00B0B290` receive loop). All clean: hardening,
not a defect. The withdrawn Pass-27 `900x` "absent opcodes" claim stands
withdrawn — the check-2 table (VA attribution, not presence) is what
remains flagged.

Two new mutation cases pin the guard: `9001`'s hex nudged `0x2329 → 0x232A`
fails `[A]`, SPEC's Observer `S2C` cell shrunk `5 → 4` fails `[B]`. The
suite stood at `56` going in and is now `58`, all caught. The defect tally
is unchanged at `47`.

## 5AA. Hardening: Vol 09's packed-table wire carriers, cross-document

The pak catalogs in Vol `09` §6.5 are the specification's table of which
wire opcodes carry each packed-table ID, and every carrier band in it was
wrong: nonexistent opcodes (`S2C 6112`, `S2C 6134/6136/6138`, `S2C 6860`–`6872`,
`S2C 6880`–`6889`, `S2C 8490`–`8499`, `S2C 6022`, `S2C 7005`, `S2C 5003`/`5004`,
`S2C 6001`, `S2C 6899`, `S2C 3411`), wrong directions (`6025` is `S2C`, `6880`
and `6882` are `C2S`, `32102` is `S2C`), or advisories and pushes that carry
no such field (`8008`, `7004`, `7006`). Defects `50`–`60` fix them all from
the sender/dispatcher census: `C2S 7303`/`S2C 7304` (load progress, Vol `10`
§6.1), `C2S 6892` + `S2C 6017`/`7084`/`7090` + the `6065`/`6351`/`6361`
purchase family (ItemCode), `C2S 6040`/`S2C 6041` (StageIndex), `C2S 15007`… ↔
`S2C 15008`… (quest family), `S2C 6803`–`6828` / `C2S 6800`–`6830` (coach
cards), `S2C 6114`–`6122` + `S2C 6030` bitmasks (skills), `C2S 6131`/`6133` +
`S2C 6130`/`6132`/`6135` (training), `C2S 9110` (action/emote), `C2S 8043`… ↔
`S2C 8044`… + `P2P 1101`/`1103` (FaceID ≥ 9). Defect `59` also corrects the
`actionslot.txt` `Code` upper bound (`20100111` → `20200016`), verified
against the extracted `text_data.pak` (`87` rows, `20200011..20200016` = the
`6` `基本連動示威` linked-taunt records).

Vol `01`/`02`/`07`/`10` carry the same class at the prose layer (defects
`61`–`66`): the Game→Zone handoff was documented as `S2C 1004`/`S2C 6007`
(neither carries an IP/port — `1004` issues the `char[21]` UKey on its success
path, `6007` is the Channel List Table) and `S2C 9185` as a bare advisory with
two "byte-identical" handlers; the `IPv4String`/`RoomName`/`RoomPass`/`UKey`/
`ClubName`/`URLString` rows named opcodes that do not exist, in the wrong
direction, or are not carriers; Vol `09` §2.1/§5.1 attributed the club
emblem/logo download (`0x005B7A60`) to `Option.ini` `[CLUBLINK]` and invented a
"Directory-Sharded Static CDN Mode" — the binary contains no `Option.ini`
literal, and the real path reads `T_URL_EMBLEM_02`/`T_URL_LOGO_02` from the
text string table (bare tokens in `TW 2013-04-16`), so `URLDownloadToFileA`
fails and the UI falls back to `ui_club/clubmark.png`.

Pass 110 adds `tools/pak-carrier-verify.py`: `[A]` Vol `09` pak-catalog rows
carry the corrected carriers; `[B]` §5.1 documents the `T_URL_EMBLEM_02`/
`T_URL_LOGO_02` string-table path with the bundled `clubmark.png` fallback
(the invented CDN-shard section is gone); `[C]` the `[CLUBLINK]` row never
attributes `0x005B7A60`; `[D]` Vol `07`'s `S2C 9185` heading is Game Server
IP/Port Redirect; `[E]` Vol `01` cites `S2C 9185` for the handoff; `[F]` Vol
`10` §6.1 cites `C2S 7303`/`S2C 7304`; `[G]` Vol `02`'s string-buffer rows
cite direction-correct opcodes. Two new mutation cases pin the guard:
`S2C 6135` → `S2C 6138` (nonexistent carrier) fails `[A]`, the `S2C 9185`
heading reverted to `Advisory` fails `[D]`. The suite stood at `58` going in
and is now `60`, all caught. The defect tally is `64`.

## 5AB. The `0x005C8FB0` "stub" was the option loader (Pass 111)

The audit kept coming back to the same two functions, and both times the volumes had written
prose the binary could not support:

**`0x005C8FB0`** — cited since Pass 42 as an empty `return this;` stub. In the listing the
body is `{ ; }`, so every listing-level sweep this session ran treated it as dead. The binary
is a `GetPrivateProfileIntA` loop: it reads `.\clientoption.opt` `[CLIENTOPTION]` and re-stores
**`119`** `int32` slots, each with its constructor value as `nDefault` (e.g. slot `95`
`m_Udpsizepacking` is re-read with default `1`). `tools/option-loader-keys.py` verifies this
from machine code: `119` `call dword ptr [0x106D16C]` (the IAT entry) sites, section string
pinned to `CLIENTOPTION` and file string to `.\clientoption.opt`, stores mapped to the
`CClientOption` block. `WinMain` (`0x005C9EF0`) calls it **first** (call site `0x005C9F03`).
This refutes the "immutable after construction" phrasing in Vol `01`/`02` (defects 67, 68):
on a stock install (the audited `TW 2013-04-16` tree, which ships no such file) the block keeps
every constructor value; a developer opt file can retune any of the `119` at startup.
Slot `158` (`opt_idx_158`, the float32 gate) is never written by the loader — the only
absolute store in `.text` is the constructor's `mov dword ptr [ecx + 0x278], 0` at
`0x00AE9567` — so gate 2 survives any such file. Gate 1 (slot `95`) is opt-reloadable but
defaults to `1`.

**Vol `07` §8002** — this pass also added `tools/vol07-8002-quote-check.py`, which verifies
every quoted listing line in the §8002 tables against the cited function. Its first run found
one not-found row (defect 69): the doc claimed `memcpy(&v44, (const void *)a2, 4)`; the listing
reads `sizeof(v44))`. Corrected, and the checker now exits `0` (`72`/`72` rows verbatim).
Reading the cited handler bodies side by side also showed Schema 1 had silently merged two
non-identical functions behind one schema (defect 70); the divergence is now documented in
place instead of implied.

**Gate census, closed in machine code** — `tools/pe-gate-compare-forms.py` enumerates every
absolute reference to both gate globals and classifies it. Gate 1 (`dword_11B696C`,
`m_Udpsizepacking`): `15` references — `13` `cmp dword ptr [0x11b696c], 0` + `je`, and exactly
`2` `mov`s in the loader (`0x005C9A87` address-of, `0x005C9A9E` store). Gate 2
(`dword_11B6A68`, `opt_idx_158`): `125` references, **all** `cmp $0x0` + `je`. **`138`/`138`**
comparisons are against `0` and branch `je`; **zero** stores to either gate exist outside the
loader. The `4`-site gap between the listing's `121` and the machine code's `125` is four
byte-identical folded arms the decompiler does not print — `sub_A1DE50`, `sub_A38F80`,
`sub_A547D0`, `sub_A54900`, each confirmed to carry a gate test the listing omits. The arm
rule needs only the constructor values: `11B696C = 1` → `if` (float16), `11B6A68 = 0` →
`else` (full float32). The §36.4 caveat in `AUDIT-inventory.md` (arm form verified against the
listing only) is closed, and the `135`/"`122` cmp" windowed-scan numbers there are superseded
in place.

Defect tally goes **`64 → 69`** (defects `67`–`71`; `71` is the `pe-gate-compare-forms.py` exit-code bug Pass 111 found by running the suite before trusting its "all caught" line — defect `71` means only one of Pass 110's `60` was not actually caught, and it is now). The mutation suite is unchanged at
**`60`**, genuinely all caught (re-run after the fix: `60` `caught`, `exit 0`).

## 5AC. The `ADV` row census, re-derived (Pass 112)

Pass 36 §12.4 left one task deliberately undone: *tag each `ADV` row as absolute or stepping*
(`1,646` rows; "a mechanical edit of `1,646` rows… should be done in one pass with a reviewer,
not folded into an audit"). This pass does the blocker-free half of that — it proves,
mechanically, what the `ADV` census actually is, and it fixes the one number the spec
printed that did not reproduce (defect `72`). It does **not** do the blanket per-row rewrite;
that edit is still open, with full review, if the spec audience wants per-row markers.

What changed:

- **New tool `tools/adv-convention-check.py`.** Classifies every `ADV` detail-table row in
  Vols 5–7 (`Vol 03`/`04` are C2S and carry one occurrence in prose each — their headers, not
  their tables, mention `ADV`) from the **quoted assignment's left-hand side** — the exact
  rule the volumes' header note states — as `ABS` (`Src` with a constant-tail increment,
  `4,229`), `DYN` (`Src` with a runtime-dependent increment — `strlen(...)`, `vNN`, `Size`,
  `4,427` total ⇒ `→ +0xNN` is only the constant tail; no absolute position exists there; the
  tool prints all `47` rows), `STEP` (second variable — `151`) or `UNCLASSIFIED` (`0`).
  All five numbers are pinned; any drift exits `1`. The quote anchor is the **last non-empty
  cell** of the row (first backtick inside it), so a trailing parenthetical containing
  backticks (Vol `07`'s `Src = a2 + 1;` (`a2` is …)` row) cannot misclassify.
- **New mutation case.** `adv-convention-check: byte-cursor ADV quote flipped to second
  cursor` — Vol `07`'s lone parenthetical `ADV` row has its quoted LHS flipped
  (`Src = a2 + 1;` → `v99 = a2 + 1;`); the pinned census refuses (ABS `4,229→4,228`,
  STEP `151→152`). Suite `60 → 61`, all caught (re-run).
- **The five Vol headers now state the tool-derived split** instead of the Pass-35 figures
  `1,078`/`568`/`1,646`, which no partition of the shipped tables reproduces — see
  `AUDIT-inventory.md` row `7.2` ("Field-semantics ambiguities", ambiguity `2`), updated likewise.
- **`AUDIT-pass27.md` is kept verbatim.** Its §11.2/§12.4 figures are the record of what
  Pass 35/36 measured; the volumes' headers, which are the live reading note, were wrong — not
  the pass log's history. Pass 36's conclusion stands untouched: the offsets are right, the
  notation was under-specified, and the under-specification is what produced the phantom
  discrepancies; the only new fact Pass 112 adds is that the *numbers printed in the reading
  note itself* were never measured on the shipped tables.
- The advertised defect tally goes **`69 → 70`** (defect `72`, numeric); the offset axis itself
  is untouched — `97.0 %` coverage stands and the `55` runtime-cursor rows remain the
  documented theoretical limit from Pass 36. The blanket `4,427`-row tagging remains the one
  carried-forward annotation TODO, now with a checker that will enforce it if it is done.

## 5AD. The "CRT dynamic initializer" claim, bounded (Pass 113)

Vols 01 and 02 had stated — in plain prose — that the TW `CClientOption`
(`dword_11B67F0`) is initialised at startup "by the CRT dynamic initializer
`sub_105CE60` (`0x0105CE60`)". Traced startup order in this image does not
exist: `FreeStyleU_DEVM.exe` is VM-packed (AddressOfEntryPoint `0xBE1556`
dispatches through an absolute `jmp [table]` sequence at `0xFE1556`; the
`EXCEPTION` and `LOAD_CONFIGURATION` directories are empty; `.reloc` is
absent; the first `.rdata` bytes are a packed jump-stub array), and no x86
instruction anywhere references the static-ctor table. What is measurable at
rest is the table itself, and that is now pinned by
`tools/crt-init-table.py` (exit `0`):

- the VA `0x0105CE60` occurs exactly once in the file, at `.rdata` `0x0106DC00`
  (file offset `0xC6DC00`);
- the zero-terminated group at `0x0106DBB0` holds aligned `.text` ctors —
  `0x0105BB40`, `0x0105BB60`, `0x0105BBB0`, `0x0105BC00`, `0x0105BC30`
  (CLogicBall family, decompiled as global-object ctors) — and the dword after
  the entry is `0x0105D370` (`CSecureManager` ctor);
- the listing body of `sub_105CE60` is exactly `return sub_AE8E10(&dword_11B67F0);`
  — the `CClientOption` ctor call on `dword_11B67F0`;
- the image is not a headers-validated MSVC layout (entry replay table,
  absent directories) — consistent with VM packing, under which the startup
  walker is VM bytecode, not x86.

So the attribution is **correct as an inference and unprovable as a traced
fact**, and the volumes now say exactly that (defect `73`). Two caveats an
emulator author must internalise: (1) every "startup order" property this
file asserts about the game comes from the same static analysis of a
VM-packed image, and none of it is recoverable by watching a call chain at
runtime either — only the wire behaviour and the pinned evidence survive;
(2) the VM packer is the reason several previously-verified claims are
*statable only from machine code* — the option-loader, gate census and this
table are the pinned ones. The defect tally goes **`70 → 71`**; the mutation
suite is now **`62`**, all caught.

## 5AE. The `/ASRY` leftover echo, hunted down (Pass 114)

`AUDIT-inventory.md` §3.2/§27.2 have correctly documented the self-recovery
switch since Pass 57 — the string never exists as bytes in the file; it is
six `movb $imm8` immediates assembled on the stack at
`0x00CCEF45`–`0x00CCEF68` — but the inventory's own §6 current-state table
kept the pre-Pass-57 verdict (\`0\` occurrences anywhere, "unresolved") —
exactly the stale-surface shape as defects `48`, `72`. Verified byte-for-byte
(`0xC6 0x85 … 0x2f/0x41/0x53/0x52/0x59/0x00` → `/ASRY\0` at
`-0x534..-0x52F(%ebp)`) and pinned by `tools/asry-check.py` (new mutation
case: immediate `2F` flipped to `30` in the replica must be refused — the
`.imm8` pair no longer spells `/`; suite `62 → 63`, all caught). Vol `02`
and Vol `09` already carried the correct text; only the inventory cell was
stale. The defect tally goes **`71 → 72`**.

A sweep of the other current-state scarcity claims ("`0` occurrences",
"absent from every binary", "not compiled anywhere", "fabricated") found
no further stale cells outside pass-log history; every remaining statement of
that shape is accurate against its own detail section.

## 5AF. The mutation suite grows again (Pass 115)

The `tools/` inventory (`43` Python files) went into Pass 115 with six tools
carrying no mutation coverage: `gate-site-census.py` and `slot-disp-scan.py`
(informational by design — `return 0` everywhere, a mutation case cannot turn
them red, so they stay out), and the four exclusion-worthy verifiers below.
Each new case corrupts exactly one piece of evidence and requires the tool to
exit `1`:

| case | corrupts | caught by |
| --- | --- | --- |
| `_vol07_8002_quote` | `Vol 07` §`8002` first `READ` quote rewritten to an unlisted form | `vol07-8002-quote-check.py` — NOT FOUND → exit `1` |
| `_vol07_9142_quote` | `Vol 07` §`9142` `v6 = *a2;` quote rewritten | `vol07-9142-quote-check.py` — NOT FOUND → exit `1` |
| `_optkey_pak` | one `.rdata` byte of the `m_Client_pak_use` key string (`fo` `0xC85DB8`, `'m'`→`'n'`) | `option-loader-keys.py` — `slot 0` mismatch → exit `1` |
| `_singleton_loader_redirect` | loader store at `0x005C8FDB` redirected `0x011B67F4` → `0x011B7FF4` (out of the `828`-B CClientOption block (`0x011B67F0`–`0x011B6B3F`)) | `singleton-store-scan.py` — loader census `119 → 118` → exit `1` |

The `.rdata` flip uses a direct file offset, not the `patch()` `.text`
`va-0x400000` convention, precisely because that convention only holds for
`.text`. All four cases were probed against scratch copies
(`/tmp/poc115*`) before inclusion: each turned the target tool red with the
expected failure; none was included unverified. The suite is now
**`71`, all caught**; the tally line at the end of this file is authoritative.

Two of the six remain informational; the suite stays honest about which tools
can refuse and which only report. *(Pass 124, §5AM: both of those two now refuse
on a census drift, so this sentence describes the tree only up to Pass 123.)*

## 5AG. A fourth cell of the `/ASRY` class (Pass 116)

Pass 114 corrected the `AUDIT-inventory.md` §6 cell, stated in its own report that
Vol `02`/`09` already carried the right text, and added defect `74`. **That
statement was wrong.** A follow-up sweep found Vol `02` §5.1 still carrying the
pre-Pass-57 verdict in a parenthetical: correct that `0x00CCD686` is a code VA,
then the withdrawn claim — `0` occurrences in every binary,
"should not be relied upon” — which directly contradicts §1 of the same volume
(verified Pass 55) and `tools/asry-check.py`. The cell is now corrected.

This is recorded as defect `75`, the same class as `39`–`50`, `72` and `74`
(surface stale while detail section was fixed), and it is logged here rather
than folded into `74` so that the defect table re-derivation stays honest.
The registry sweep also confirmed every remaining `/ASRY` occurrence is now
correct (Vol 02 §1, Vol 09 hardcoded-constants row — function-entry attribution
consistent with `§3.2` — and the historical `AUDIT-pass27.md` line, retained
verbatim by rule). The registry-stated Vol `02` coverage in Pass 114's commit
text is superseded by this note.

## 5AH. The inventory front-matter was four passes stale (Pass 118)

The same sweep that produced defects `74`/`75`, run one level further out,
found `AUDIT-inventory.md` `§1 Summary` still advertising its Pass-42-era state:

1. **Confirmed defects (fixed) = `12`** — the §2 window only. Defects `17`–`75`
   live in this register; the standing figure is re-derived by
   `tools/gap-register-verify.py` from the table above and cross-checked
   against SPEC §3A. The cell now reads `74` (73 at the time of the find, plus
   this defect).
2. **§3.2 was labelled "withdrawn as a false positive (Pass 55)"** in §1's
   open-defect cell and `§3.2`'s own heading called `ASRY` a **FALSE POSITIVE** —
   Pass 55 was not a false positive; Pass 56 (failed to reproduce, 4 KB search
   window) was the wrong pass, Pass 57 re-established Pass 55, and Pass 114
   machine-pinned the immediates. Both surfaces now read resolved.

The front-matter now carries a standing boundary note (Pass 118): `§2`, `§5`,
`§11`, `§26` are dated to their originating passes and retained as records; the
standing tallies are `§8`'s and this register's. Nothing else was found stale.

## 5AI. The shipped patch manifest is now transcribed and machine-checked (Pass 120)

`Vol 09` documented the `Fullfileinfo.patch` `RC4`-`MD5` two-stage envelope
and transcribed five sample `<File>` pins — but nothing decoded it. The
shipped manifest decodes byte-exactly as documented (`K1 = 92dbde95…`,
`pw2 = "23514"`, `K2 = 0a743fa0…`) and carries exactly `2,655` unique rooted
`<File>` entries; the five documented pins match verbatim. No `.rep` entry
exists anywhere in the `2,655`-file distribution manifest — a confirmed
boundary, not a closure: replays are created at runtime, so the live doubt
remains open. `tools/patch-manifest-verify.py` pins all of it and is wired
into the mutation suite. Honest admissions, in order: (1) the first-draft
mutation case flipped a mid-manifest ciphertext byte (`offset 3064`) and
correctly **SURVIVED** (`base=0 mut=0`, caught by the suite itself) — the
envelope checks don't depend on that byte; (2) the retargeted case flips
the ciphertext byte at `offset 64+84` (the RC4 stream offset of the
`/ActionSlot.pak` crc's first hex digit) and IS caught; (3) the suite then
ran green with repo files byte-identical (the suite was at 68 cases at that point;
§5AJ advances it to `71`).
`replica()` now copies `Fullfileinfo.patch` so the tool sees the same
evidence in the mutated replica.

## 5AJ. Pass 121 — the `ADV` census is inline now, and the two excluded multi-TX opcodes are checked

This pass closes the last two items the register and inventory both flagged as *labelled but not
enforced*, and one tooling robustness gap the suite itself exposed.

**1. Every one of the `4,427` `ADV` rows now carries its class inline.** Vols `05`–`07` used to rely
on `tools/adv-convention-check.py` being run to know which of the three conventions a row followed.
Since Pass 121, each row ends its last cell with ` **[ABS]**` / ` **[DYN]**` / ` **[STEP]**` —
`1,587`/`1,018`/`1,624` `ABS`, `19`/`18`/`10` `DYN`, `30`/`100`/`21` `STEP` — a marker for every
row, not a note about most of them. The tool now *requires* the marker, requires it to match the
class its own quote implies, and keeps the Pass-112 pinned totals (`4,229`/`47`/`151`/`0`/`4,427`)
unchanged. `vol07-8002-quote-check.py` and `vol07-9142-quote-check.py` were updated to tolerate the
marker (their quoted-row regexes now accept an optional trailing ` **[CLASS]**`); both still report
the Pass-111 numbers verbatim (`122` rows; `1,225` rows / `1,175` aligned labels).

**2. The two opcodes excluded from TX/RX pairing are no longer excluded from checking.**
`1027` (`15` B Peer TX vs `19` B Game TX) and `1031` (`17` B vs `21` B) cannot be paired against a
single RX figure, so `p2p-tx-rx-crosscheck.py` reports them as `EXCLUDED`. Until now the RX side was
never measured for them at all — silence, not a result. The tool now measures the named decomposers
for both ops and **fails** if none is located or if no RX figure agrees with at least one TX arm.
Current truth, now printed every run: `1027` RX `19` B (`sub_A22860`, `sub_A542D0` — both `float32`
`else` arms, agreeing with the `0x00A225E0` builder only); `1031` RX `21` B (`sub_A23BE0`, `sub_A54CB0`
— agreeing with the larger arm only). The headline is unchanged (`30` of `32` gated opcodes confirmed
by an independent RX decomposer) — but the excluded two are checked, not waived.

**3. The mutation-suite harness filled the disk and died mid-run.** A full suite run rebuilds a fresh
repository replica per case (the `55` MB listing included) and never deleted the per-case replicas
until the very end; `/tmp/.mut-*` accumulated to `14.9` GB on this host and, with the workspace volume
at `100 %`, the rerun died silently after roughly the first `68` cases with exit `120` and an empty
log. All stale replicas were removed (`15` GB reclaimed), and `mutation-test.py` now deletes each
case's replica as soon as its verdict is printed, so a full run peaks at roughly two replica trees.

**4. Honest admissions, in order.** (a) The ADV per-row tag pass initially broke `_adv_quote_flip` —
the mutation case asserted a byte pattern the tag then rewrote — and the suite crashed at `setup()`
with an `AssertionError` *before* touching the replica (the repo was unaffected; the assert fires on
the read, not the write). The case now anchors on the tagged row. (b) The first `68 → 71` rerun then
reported three `gap-register-verify` cases as `BASELINE RED - case invalid`, because the untouched
replica failed its own `CASES length == register tally` check once the suite grew — correctly refusing
to let the register drift. The tallies were updated in the same pass. (c) The suite's previously stale
case label for `patch-manifest-verify` (`3064 → 0x01`) was corrected to what the case actually flips,
even though the register keeps the Pass-120 SURVIVED-draft narrative verbatim. (d) ADV `STEP` rows are
**labelled, not re-derived** — `151` rows step a second variable and their semantics remain exactly
what Pass 112 recorded (arm-relative, reader chooses the variable). (e) The markers assert the
classifier's own reading of the row's quote; they are not independent confirmation of the decompiler
or of the listing. The classifier reads the row's quote only.

**What did not change, honestly:** the `.rep` live doubt (§2) is untouched — this pass produced no new
`.rep` artifact and none can be synthesized from the tree; the `886`-of-`939` sections without a
mechanically re-derived offset and the `42` opcodes with at least one unlocated offset are unchanged —
closing those needs a general offset-derivation engine, which does not exist and would itself have to
be built and mutation-tested; pushing/PR remains unauthorized. The suite is now **`71`, all caught**
(`3` new cases — the two excluded-opcode guards and the ADV marker flip — every case verified caught
on scratch replicas before inclusion; repo files byte-identical).

## 5AK. Pass 122 — the offset-axis instrument is committed, and two stale records corrected

Pass 36 closed its own instrument by hand and left two debts behind: the measurement lived only in
`AUDIT-pass27.md`’s prose (never committed as a tool), and the ad-hoc figure it recorded still had
not displaced the Pass-32/34 numbers quoted in the register and the inventory. This pass commits
the instrument, re-measures, and marks the stale records accordingly.

**1. `tools/offset-handler-check.py` re-derives the offset axis, every run.** Scope, explicitly:
only Vols `05`–`07` (S2C) carry non-zero `READ` offset rows (`731`/`452`/`666` = `1,849`; Vols
`03`/`04`/`08` carry none). For each row the tool asks the pass-34 question — does the value appear
in the decompiled body of a handler the owning section names? — with the pass-35/36 model lessons
baked in: element size from the parameter’s own type (`_BYTE`/`_WORD`/`_DWORD` are byte/word/dword;
`_DWORD` is not "`WORD`"), multi-buffer cursor walks (`Src`, byte-exact `(char *)Src + N` chains,
`a2`/`a3` scaled and indexed forms), and a weakest bare-literal signal that is **reported separately
and excluded from the strong floor** (`301` rows rely on it; for small offsets any decimal literal
matches). Measured and pinned this pass: **`1,834` of `1,849` located (`99.2 %`); `1,533` by the
strong models alone**; `15` rows in `10` opcodes (`6306`, `6308`, `6341`, `6740`, `6811`, `6813`,
`8060`, `8430`, `9143`, `15016`) remain **unlocated** — they sit behind runtime-dependent cursor
starts or in sections whose cited handlers have no frame access at all (`6740`, `6811`, `6813`,
`8060`, printed by name). The run exits `1` if any per-volume tested count drifts from its pin or a
located total regresses below its floor; unlocated rows are printed as reported-not-wrong. Located by
model: `a2 783 · cursor 401 · literal 301 · a2idx 137 · a3 115 · a2-b 47 · src 16 · a3-b 25 · a3idx 6
· raw 3`. Section census: `303` sections carry ≥`1` non-zero `READ` offset; `296` have ≥`1` located;
`293` fully located. The tool is cwd-independent and its red path was verified on a stub listing
(exit `1`); the two new mutation cases below cover both guards in the suite.

The Pass-34→36 progression is now a single re-checkable instrument: `1,687` → `1,743` → `1,794` →
`1,834` located. The `42`-opcode figure (Pass 34) and the `29`-opcode figure (Pass 36) are both
superseded by the committed measurement (`10` opcodes with ≥`1` unlocated non-zero `READ` offset).
Nothing here re-opens the correctness question: **zero offsets have been found wrong except `S2C 8012`
(Pass 33)**; the tool checks located-ness, not arm-correctness. The `548` branching sub-sections
remain unverified by chain (Pass 33), and the runtime-dependent starts (`6306`/`6341`-class) remain
unverifiable by any constant method — the tool reports them unlocated rather than guess.

**2. The mutation suite grew `71 → 73`, and the register’s own guard caught the interim drift.** Two
cases were added for the new verifier; both were green on the untouched replica and red on the
mutated one in the suite's own replica harness on first inclusion:
`offset-handler-check: listing evidence removed` (the gutted-listing red path) and
`offset-handler-check: Vol 06 READ row offset no longer parses` (the pinned tested-count guard). The
first full run then reported the three `gap-register-verify` cases as `BASELINE RED - case invalid` —
correctly: the register still advertised a `71`-case suite against a `73`-case `CASES`, exactly the
drift Pass 121(b) rehearsed. The standing lines were updated to `73` and the suite re-run to a clean
finish; `gap-register-verify.py`’s stale tuple now also rejects the Pass-121 slash
form, the same way it already rejected the earlier totals.

**3. Two stale inventory records corrected as dated notes, not rewritten.** §49.3/§49.4’s
"`opcode-spelling-census` cannot be mutated / `byte-semantics` untested" tables described the
Pass-79/80 era and have been false since Pass 81 (defect `19`) and Pass 89 (defect `27`): both tools
exit `1` on their guarded findings and both are in the suite today. §9’s `42`-opcode /
`886`-of-`939` limitation line is superseded by the Pass-122 instrument as recorded above. The dated
tables are kept verbatim with correction notes, per the standing practice; the register tally line is
authoritative.

**4. Honest admissions, in order.** (a) The committed tool can report a branch-guarded position as
located from a **linear** `Src` walk that merges arms; it shares Pass 36’s definition of
"located" (the constant appears in the body as some reachable cursor position) and inherits its
weaknesses, including arm-merging. (b) The bare-literal model (`301` rows) over-matches for small
offsets and is deliberately **excluded** from the strong floor; removing it would inflate the
unlocated list to `316` without adding a single true finding, so it is reported, not pinned to zero.
(c) An earlier draft of the element-size model treated `_DWORD` as "`WORD`" (shell-substring bug),
which *over*-located by attributing dword offsets to a word-scaled `a2` — caught by the `6704`
`a2[6..10]` rows reading as unlocated, fixed, and the pins re-measured (`1,834`/`1,533`); the first
pinned floors were discarded, not ratcheted down. (d) The first suite run of this pass is recorded
above as red (`3` `gap-register-verify` baseline-invalid cases) with its real cause; the byte-identical
failure was caused by the same-turns edit of the inventory — the re-run is the one that counts.
(e) The new verifier is **not** a correctness proof of the tables; it is a transcription guard.
`.rep` live doubt (§2) is untouched; pushing/PR remains unauthorized.

**What did not change, honestly:** §5AJ’s "`886`-of-`939` sections without a mechanically re-derived
offset and the `42` opcodes … are unchanged" sentence described the state at Pass 121 and is kept
verbatim above as the dated record; §5AK supersedes it as a measurement (`1,834/1,849` located;
`10` opcodes with any unlocated non-zero `READ` offset; `293` sections fully located). The `.rep`
doubt, the `548` branching sub-sections, the `S2C 32118` dead path, and the push-authorization
boundary are unchanged. The suite is now **`73`, all caught** (`2` new cases; repo files
byte-identical on the clean re-run). *(Dated: the suite is `77` as of Pass 124, §5AM.)*


## 5AL. Pass 123 — the transcription axis, checked whole instead of by sample (defect `77`)

Every pass since Pass 55 has verified *values*: offsets, lengths, opcodes, gate
constants. Every one of them checks numbers against the binary. Nothing until
now checked the **sentences quoted beside those numbers** across the whole
surface — and `2` of `789` handler sub-sections had a quote checker at all,
each carrying a hand-written list of "the functions this section cites".

That is the same shape as defect `23` (a blanket exemption is a choice never to
look) and defect `27` (an exemption written instead of a test), one axis over.
`tools/vol-quote-census.py` removes both: it derives each section's citation
set **from the section** — the header block (`Handler (…)`,
`Registered Dispatchers`, fenced listings), every `####` heading's own VA list,
the `⇒` resolution rows naming the leaf body, and the `**↳** Sub-Handler`
anchors that switch context for the rows below them — and then requires every
quoted code row to appear, after a shared normalisation, in that context.

`32` of `24,066` rows did not. The classes matter, because only four of them
are typographical:

| class | n | example |
| --- | ---: | --- |
| a **different statement** than the one cited | `24` | `§5042` printed `if ( a2[5] == -1 && v7 >= v8 )`; the body is `if ( v6 == 1 ) { v5 = a2[5]; v4 = a2[6]; }` — which changes *when* `+0x14`/`+0x18` are read |
| a **callee the body never calls** | `5` | `§5205` printed `sub_5BD390(infoSys, *a2)`; the handler calls `sub_5B8D00`, and has no `infoSys` local |
| **invented shared locals** | `2` | `§40000` printed `status`/`newValue`; each `case` binds its own `v100`/`v102` |
| a **range test written as code** | `1` | `§40000` printed `if ( v103 in {1..5, 11} && status_ok )`; the body is a `switch` whose `case 1` alone tests `== 1` |
| a **mis-typed parameter** | `1` | `§6030` printed `const char (*a2)[16]`; the signature is `__int128 *a2` |
| a **narrower write widened to `int32`** | `1` | `§8050` printed `*(_DWORD *)(CInfoSys + 4264) = *a2`; the body writes `*(_BYTE *)(result + 4264)` |
| **declarations pasted into a wire row** | `6` | `__int16 v4; // ax`, `char NumBorrowedCores; // al`, `__int16 result; // ax` |

None of the `32` moved a documented offset, length or opcode. What they moved is
what an implementer copies: `§8050` advertised a 4-byte store where the client
writes one byte — a re-implementation following the table would have written
`0`/`1` into `CInfoSys + 4267` as well. `§5042` advertised an unconditional
read of `a2[5]` where the client reads it only when `a2[4] == 1`.

All `32` now quote the listing exactly, and the census exits `0`. Two mutation
cases make the gate real: one altered token in any Vol `05` quote must turn it
red, and deleting one `↳` anchor must do the same by pushing its rows back into
the outer context. Both were probed on scratch copies before inclusion; the
suite is **`75`, all caught**, and the tally line at the end of this file is
authoritative.

**What this pass does *not* claim.** A quote that is verbatim is a quote the
binary contains *somewhere in the cited function* — not proof that the row's
offset assignment is the right one (that is `offset-handler-check.py`'s axis),
nor that the annotation beside it is complete. And the `↳` anchor mechanism is
itself an interpretive act: where a section's anchor is absent, the rows below
fall back to the outer body, which is why one of the two mutation cases is
exactly that deletion.

## 5AM. Pass 124 — the two tools that could not refuse (defect `78`)

Pass 115 wrote down, rather than fixed, that two of the `43` tools in `tools/`
resolve to `return 0` on every path: `gate-site-census.py` and `slot-disp-scan.py`.
The exclusion was honest, and it was still an exemption — the class of defect this
register keeps finding (defect `27` "an exemption written instead of a test",
defect `71` "printed `FAIL:` and always exited `0`").

Both tools already computed numbers that passes `111`/`119` re-derived by hand and
pinned only in prose. Those numbers are now in the tools:

| tool | pinned census | value |
| --- | --- | --- |
| `gate-site-census.py` | `0x011B6A68` cmp/test · non-compare · functions | `125` · `0` · `117` |
| `gate-site-census.py` | `0x011B696C` cmp/test · non-compare · functions | `13` · `2` · `12` |
| `slot-disp-scan.py` | refs at `0x17C` · `0x180` · `0x1C0` · `0x278` | `58` · `48` · `53` · `32` |

Each row prints `OK`/`FAIL` and a `FAILURE(S)` block with exit `1`, so a scanner
that silently stops decoding can no longer pass for a scanner that found everything.

**Mutation coverage, and where it stops.** Two new cases (`suite 75 → 77`):
`_gate_site_census_flip` retargets the `imm32` of one `cmp dword ptr [0x11b6a68], 0`
in `sub_992130` → census `125`/`117` → `124`/`116`, tool exits `1`;
`_slot_disp_census` moves the `disp32` of one `mov byte ptr [ecx+0x17c], 0` in
`sub_44B7B0` (`+0x522`) to `0x178` → slot-95 census `58` → `57`, tool exits `1`. Both were
probed on scratch copies (`/tmp/probe_gate2`, `/tmp/probe_slot`) before inclusion.

The `0x011B696C` arm is **pinned but not mutation-covered**. Its `13`/`2`/`12` are
re-derived on every run, so a decoding regression there still turns the tool red,
but no single-byte mutation was found that disturbs the gate-1 census without
rewriting an instruction — and a mutation case that has to synthesise code proves
nothing about the tool. That is the one place in `tools/` where "pinned" and
"mutation-tested" are not the same thing, and it is stated here rather than left for
a reader to infer from the case list.

**A byte offset trap, recorded.** `patch()` in `mutation-test.py` offsets by
`VA - 0x400000`, which holds for a mapped image; this binary's file offsets for
`.text` are `VA - 0x401000` (the two coincide only past the first section). The
gate case therefore edits the file directly and asserts the `83 3d` opcode pair
before touching it. The first draft of the case silently patched the wrong bytes
and the tool stayed green — the same "verified against the wrong address" shape as
defect `22`.

**Caught by the tree's own tools, twice.** The first draft of §5AM wrote the two edited
addresses as bare hex; `cited-addr-classify.py` rejected one of them — the `cmp` sits at
`+0xAC` inside `sub_992130`, and a bare citation of a mid-instruction address is exactly
the defect class of Passes 82–84. Both are now written as named functions with `+0xNN`
deltas, and the classifier is green again. The same draft's slot case passed `patch()` its
arguments in the wrong order (`patch(root, va, new, old)`), so the clean run aborted with
`patch missed 0x44BCD4` — the harness refusing to lie about what it had done.

**What this pass does not claim.** The two tools' *findings* are still inspection
tasks: whether a register holds the singleton base, or whether a `cmp` chain is one
logical gate, is a judgement no census can make. What is now machine-enforced is
that the census those judgements rest on cannot drift unnoticed. The `.rep` doubt
(§2) is untouched.

## 5AN. Pass 125 — the counts that never said what they counted (defect `79`)

The `§3` table is the register's most-quoted table: six constants, six occurrence
counts. Pass 125 recomputed all six and only four reproduced.

| constant | at `2` B | at `4` B | register said |
| --- | ---: | ---: | ---: |
| telemetry `0x7D76` | `968` | `954` | `968` |
| lag ceiling `0x2710` | `86` | `57` | `86` |
| `float16` magic `0x3F9` | `423` | `37` | `423` |
| grid sentinel `0xAFFFF` | — | `60` | `60` |
| `skey` / `ckey` XOR | — | `1` / `1` | `1` / `1` |

Every row is right at the **narrowest width that holds the value**, and three of them
are wrong at `4` B. The table never said which width it had counted, so a reader who
re-derived it the obvious way concluded the table had three errors — and `§3.1` had
already written the lesson down for one row ("a uniqueness claim must name what it
counted") without applying it to the other five.

Two things were wrong at once, and only the second is the defect:

1. the missing width, which is a **presentation** fault and would alone be minor;
2. `tools/gap-register-verify.py` `[C]` asserted only `n > 0` — so `968` could have
   been typed as `9,000` and the gate that owns this table would have passed it. That
   is the same shape as defects `25`, `37`, `48`, `71` and `78`: a check that cannot
   fail, guarding a number nothing else reads.

Both are fixed. `§3` now carries a `Width` column (and `0x3F9`'s decimal form). `[C]`
re-derives all six counts **exactly**, at the stated width, and then reads the
register's own table cell-wise — `Width` cell `2` B, `Occurrences` cell `968` — so a
number cannot be changed in one place and survive in the other. One mutation case
(`968` → `969`) holds it; suite `77` → `78`, all caught, evidence byte-identical.

**What this pass does not claim.** The widths are the widths the values are *stored*
at in the image; whether a `2` B immediate means the same thing at a given site is the
usual instruction-level question, unchanged here. The `.rep` doubt (§2) is untouched.

## 5AO. Pass 126 — the census that could not see half its own subject (defect `80`)

`tools/pe-all-builders.py` is the tool that derives every P2P payload length from
machine code. Its headline was "Every fixed-length P2P builder matches its documented
length". That sentence was true and the tool was still wrong, in five separate ways,
all found in one sitting:

1. **It could not partition its own subject.** The printed totals were `106`, `93`,
   `4`, `5`, `2`, `2` — five buckets that did not add up to the `111` documented P2P
   opcodes, because the `5` opcodes with no builder at all were a silent sixth bucket.
2. **`no documented length: 2` contained nothing of the sort.** Both opcodes had a
   length; the regex required a backtick immediately after the colon and so missed
   the bold-first form ``**`19` B**``. The bucket name was a claim the parser made up.
3. **`sub_C6F530` (variable-length memcpy) was absent from the weight table**, so
   every call to it was dropped rather than counted. §`6633`'s 15 B `char[15]` write
   vanished, and the tool reported `4` B against a documented `2`.
4. **A builder that branches on its own arguments was summed, not split.** `6633`'s
   `if ( a2 == 1 )` is a payload-shape switch the caller decides; machine code cannot
   say which arm runs, so the honest answer is the set `{2, 19}`, not a sum.
5. **`52` builders were never examined at all** — the ones whose opcode arrives at run
   time (`v = sub_C6EFF0(reader); ctor_0(buf, v)`). They re-emit whatever opcode they
   were handed, so no literal scan can key on them, and no bucket counted them.

Fixing all five changed one document: **§`6619`'s header claimed a flat `0` B** while
its own `Host TX Builder` table wrote a `4` B `uint32` and its RX schema read `4` B
back. `sub_A37C40` (peer) writes nothing; `sub_A46070` (host) writes one `uint32`.
Defect `80`, corrected to the two arms.

The tool now enforces the partition (`buckets sum to 111`, `no ctor_0 builder ==
[1200, 6616, 6706, 6707, 20006]`, `echo builders == 52`) and checks arm sets **both
ways**: a volume arm the machine cannot witness fails, and a machine arm the volume
does not state fails. Echo arms are the one recorded exception — `6633`'s `0` B
Host → All Peers arm is real and lives in `sub_A580D0`, where the opcode is re-stamped
from `sub_C6EFF0(a2)` — and that exception is a named table (`ECHO_ARMS`), not a
comment.

**What this pass does not claim.** The echo path still cannot be measured statically:
a builder that copies an opcode it was handed has no fixed length of its own, and the
`52` of them are counted, not derived. `1101` joined the `not a composer-session
builder` bucket because its memcpy length is not a literal — that is reported, not
resolved. The `.rep` doubt (§2) is untouched.

## 5AP. Pass 127 — three claims about "what the client never does" (defects `82`–`84`)

Every row in §4 answers the question "what does the client *not* do", and all three
survivors of this pass were wrong in the same direction: **they declared something
absent that the client actually does**, which is the error an emulator author pays for
by omitting a path.

**`1019` (defect `82`).** The row read "`1019` is never client-originated". Vol `08`
§5.3 had the narrow, correct rule — never composed by a **non-host** client — and the
host's rebroadcast is the mechanism by which the verdict reaches peers at all.
`sub_A52CC0` reads `7` fields, re-stamps the opcode with `sub_C6EFF0`, re-writes the
same `7`, and broadcasts. `13` B on the TW arm (`opt_idx_158 == 0`), `9` B on the
other. Machine-derived: `length(0xA1FC90) == 13, gated=True`.

**Echo census (defect `83`).** Proving the above required finding `sub_A52CC0` in the
builder census, and it was not there — nor were two more. The matcher required
`ctor_0(ident, op)`; two builders pass an offset buffer
(`possible_ctor_or_dtor_0((char *)v7 + 1, v2)`). Census `52` → `54`. The fix is
structural rather than another pattern: parse the argument list with balanced
parentheses.

**"No paired decomposer" (defect `84`).** The pairing test was "the decomposer opens
with `sub_C6F0E0`/`sub_C6F140`". `1000`'s handler `sub_A4E430` opens with
`sub_C6F260`/`sub_C6F1A0`/`sub_C6F2C0` instead and reads `5` fields before
re-composing — a complete echo path. The row said "unimplemented". It is retired.

**What went wrong in this pass, recorded.** While checking `6600`/`6601` I searched the
listing for `0xC6EDA0` in **upper case**, found zero hits, and concluded §4's row was
fabricated — then edited the register *and* the inventory to say so. The listing prints
the target in lower case (`call 0xc6eda0`), and `objdump` shows the call plainly in
`sub_A46110`. Both edits were reverted in full. The lesson is the register's own: a
zeroth-result from a case-sensitive search is not evidence of absence, and a correction
is a change like any other — it needs the same three-way check as the claim it replaces.

**What this pass does not claim.** `1000` being a functioning echo path does **not**
mean its length is verified: its handler re-reads whatever it received, so its wire
length is whatever the sender wrote. That remains in the "cannot be paired" set. The
`.rep` doubt (§2) is untouched.

## 6. What this register does *not* claim

**Date note on suite sizes.** The `33`-of-`33` (and the earlier `26`-of-`26`) annotations in §5 are dated to the passes that wrote them (Passes 85–95 era); they are not the standing suite size. The suite is now **`133`, all caught** (re-verified Pass 138); `tools/requirements.txt` declares the one third-party dependency, and the tally line at the end of this file is authoritative. Rewriting the historical lines would falsify the record; the standing figure is the one in the tally.

It is not a correctness proof. A row absent from §1 does not mean the claim is verified; it
means no three-way check has yet contradicted it. The `.rep` doubt (§2) is the only item that
cannot move without new input; every pass/fail verifier in `tools/` is now mutation-tested, with one
bounded exception stated in §5AM (the `0x011B696C` arm of `gate-site-census.py` is pinned on every
run but has no single-byte mutation that would disturb it).

**Tally: `111` fixed defects · `0` open defects · `1` live doubt · `143` mutation cases, all caught.**

Of the `143` cases, `143` are proven, plus the `ECHO_PROVEN` re-derivation inside `pe-all-builders.py` by a mutation that turns its tool red; the `0x011B696C` arm of
`gate-site-census.py` is pinned but **not** mutation-covered (§5AM) — the one bounded exception in the
"every pass/fail verifier is mutation-tested" sentence in §6 above.

## §5AQ Pass 128 — the HackShield return-code table

Two defects came out of asking one question about a column that had been on the
page since Pass 55: Vol `02` §1.1 documented Stage B as "`0x0072CB10` → `sub_5A4F80`"
and stopped there. What the function does with `sub_5A4F80`'s return value was
never written down anywhere, in any volume.

Defect **86** was the polarity row in §4 — `m_hackShield_off == 0` described as
"the engine path is skipped" when `0` means ENABLED and Vol `02` had said so all
along. The interesting part is not the word, it is that **two surfaces described
one boolean in opposite directions and nothing compared them**. `[G]` in
`gap-register-verify.py` now reads the listing, Vol `02` and the register row
independently and requires all three to agree.

Defect **87** was the missing table. Eleven codes map to messages across three
`switch` arms, and the `258..516` arm runs on `v31 - 258`, so `case 3` there is
code `261` (`T_MSG_HS_003`) while bare code `3` in the `<= 257` arm is
`T_MSG_HS_035`. Reading the two arms as one list gives a plausible table that is
wrong for two of eleven rows. My own first draft of the prose made the same class
of mistake in a different way: it wrote the `258..263` rows as
"`_006` / `_001` / `_003` / `_004`", which no reader can look up and which the new
tool could not parse — the tool caught that, and the table became one row per code.

`tools/hs-returncode-check.py` parses the three arms structurally, compares against
the documented table cell by cell, and also pins the two early-return codes
(`0`, `66819`, `67332`) and the fact that `805306512` (`0x30000090`) is the same
`LastError` that drives the `/ASRY` relaunch. Its mutation case changes documented
row `261` to a message that appears nowhere in the function, and the tool refuses.

Two tool bugs were found by attempting the mutation, not by running the suite:
the first `[E]` used a substring test that the prose bullets satisfied, and the
first table parser rejected the `\`805306416\` (\`0x30000030\`)` cell form. Neither
would have surfaced without deliberately trying to break the checker.

## §5AR Pass 128 — the HackShield directory is a bypass drop, not a stock install

§4's `HSUpdate.exe` row said "progress-only stub", and it was the only member of
`HackShield/` that had ever been checked. Pulling that thread found two defects.

**Defect 88** — Vol `09` §10.3.1 called `Update/patch/` and `Update/win/` "empty in
this snapshot". They hold `9` + `27` files, `7.3` MB. `patch/39/` members are bzip2
streams with the last extension character replaced by `-`, and three of them —
`psapi.dl-`, `ahnrpt.ex-`, `hslogmgr.ex-` — inflate **byte-identical** to the
installed binaries. The staging has already been applied; the directories are the
evidence of a completed update, not an empty staging area. My first size figures
(`5,156,994` / `2,185,123`) came from `du -sb`, which counts directory headers; the
tool caught that and the correct file-byte sums are `5,152,838` / `2,180,351`.

**Defect 89** — the installed `ehsvc.dll` is not AhnLab's `EhSvc` service. The
genuine module is only present as the bzip2 payload of `patch/39/ehsvc.dl-`:
`3,917,520` B with AhnLab's packed sections (`bhahmhmw`, `qsgoyutm`). The installed
file is `196,608` B with a plain MSVC layout, imports `imagehlp.dll`, strings
`\hshield\ehsvc_old.dll`, and its PDB reads
`…\HackShield-bypass-master\Release\ehsvc.pdb`. `HSUpdate.exe` carries the matching
`hsupdate.pdb` from the same directory. Both binaries were built from one
third-party bypass project, so the whole `HackShield/` tree is a bypass-hardened
drop — and any claim about interlock behaviour taken from the installed file
describes the shim.

What survived: `HSUpdate.exe` really has no network surface (full import table:
`109` functions across `10` DLLs, zero file/registry/socket APIs). What the row got
wrong is the *conclusion* — `sub_CCD686` `CreateProcessA`s it and, on exit code `0`,
reads `<cwd>\Update` as a directory, so `/ASRY` has a real file-system side effect
that an emulator must tolerate or fail cleanly. "No network" is not "nothing to do".

`tools/hs-staging-check.py` re-inflates every bzip2 payload, compares against the
installed copies, re-derives both PE section layouts, and checks Vol `09` states all
of it — including the §10.3.4 heading, which the first version of the check missed
and the mutation run exposed.

## §5AS Pass 128 — the .pak cipher is per entry, not per extension

The previous two passes kept finding defects in surfaces that *were* documented.
This pass started from the opposite end: which tracked files had never been
mentioned in any volume. `811` of them are `.pak` archives — `1.9` GB, `46,369`
entries — and although Vol `09` §6.1 describes the container correctly, nothing
had ever parsed all of them at once.

The container holds up perfectly. All `811` files are `PGFN` v2, the reserved
header bytes are zero, every `dataStart == pos + 0x10 + nameLen`, every
`nextEntryOffset == dataStart + dataSize`, every archive ends with the `ICUS`
trailer, and the declared `entryCount` equals the real entry count in `811` of
`811` cases. The extension census also matches (§6.4's per-archive counts are
right). Two claims did not survive:

**Defect 90** — §6.2's cipher table is keyed by extension (`*.bml` → `^0xFF`,
`*.mp3` → `^0x98`, `*.txt` → plain) and `camera.pak` appears in no volume. But
`camera.pak` holds `11` `.xml` entries that are `0xFF`-obfuscated *and* `64`
`.xml` entries that are plaintext, in the same archive. Extension-keyed code
mangles one group or the other; archive-keyed code does the same. Only sniffing
each entry works.

Measuring it took three attempts, and the first two were wrong in instructive
ways. A printable-ratio test scored `137` plaintext / `10,940` obfuscated and
looked clean — until `camera.pak` showed `58` obfuscated entries, which turned
out to be `45` `.bml` + `2` `.bml_old` + `11` `.xml`, i.e. my own arithmetic, not
the data. A cp950-aware scorer then produced `6,345` "ambiguous" entries, because
XOR-`0xFF` turns cp950 text into bytes that also parse as cp950 — Chinese defeats
byte-value scoring in **both** directions. Scoring by text-structure markers
(`<?xml`, `<root`, `</`, tab, `=`, `[`, `;`) settles it: `10,947` obfuscated,
`150` plaintext, and one genuinely undecidable entry — `item32.pak`'s
`i0»èÁ¦±ÝÁö.bml`, which is `0` bytes long.

`tools/pak-census-check.py` re-derives the container invariants, the extension
census, the cipher split, `camera.pak`'s internal mix, and the `hs_config.pak`
decode (`<gamekey>1017</gamekey>`, licence `8AC69DCB2DC90E845A573344`) from the
archives themselves. The mutation harness now symlinks the `.pak` set into each
case's sandbox — linking, because copying `1.9` GB per case is not viable.

Recorded as a method note: a structural claim ("all archives are v2") and a
representative-list claim ("`ActionSlot.pak`, `hs_config.pak`, … use v2") look
identical on the page but only the second is checkable by spot-reading. The
enumeration in §6.1 listed small archives and omitted `skill.pak` (`40` MB, the
largest in the tree); it happened to be true anyway, which is exactly why the
census had to be run rather than reasoned about.

## §5AT Pass 128 — auditing the census numbers themselves

The request this pass came from names hardcoded values and unimplemented surfaces.
Working that list produced one real defect and, more usefully, two negative results
worth recording so they are not re-litigated.

**Two false alarms, run to ground and discarded.** A grep for `case N:` labels whose
values appear in no volume turned up `18` candidates (`1071`, `1075`, `1076`, `1081`,
`1082`, `1111`, `2031`, `2033`–`2036`, `2061`, `2063`–`2066`, `3107`, `3108`). All
`18` live in three functions — `sub_994950`, `sub_946A10`, `sub_6F1310` — whose
`switch` expressions are `*(v111 + 1644)`, `a3` and `v23`, with case values `0..111`,
i.e. animation/state-machine dispatchers, not opcode dispatch. **Not a defect**, and
recorded here so a future pass does not "discover" them again.

Likewise the hardcoded-string sweep found only `4` IPv4 literals (`1.0.0.0`,
`10.255.255.153`, `127.0.0.1`, `203.73.22.88`), `3` real URLs
(`gateway.fsbb.jp/game/sso.asp`, the `flash` builtins) and `4` game domains
(`report.fsonline.com.tw`, `worker.igaworks.com`, `club.fsbb`…), and every one of them
is already documented (`10.255.255.153` is the `QuickConnection.bml` dev-LAN override
in Vol 09 §8; `203.73.22.88` is the HackShield update server in Vol 02 §1.1).

**Defect 91** came from checking a number rather than a prose claim. Vol `01` §7
summarises a `B_COM_SEND` census: `946` literal-opcode invocations covering `410`
distinct opcodes, plus some variable-opcode sites. Re-derived from scratch, `946`
and `410` are both exact, and the opcode range is `2..40002` — the census was sound.
The variable-site list was not: it claimed `5` sites, naming `sub_647D60` (`a1`),
`sub_647E80` (`v8`), and "two `sub_4xxxx` wrappers". There are `4`, and `sub_647E80`
is **not a function boundary** — `0x647E80` sits inside `sub_647D60`, whose one
`sub_C6E600(a1, …)` call is the site being described, so the phantom and the real
name denote the same call. The remaining addresses are `sub_836BF0` (`a1`) and
`sub_9898B0` / `sub_A28000` (`v8`, opcode taken from the received frame's `v12 == 7`
arm) — none in the `0x4xxxx` range.

The lesson is the same one this whole pass series keeps re-teaching: a document that
states a count is auditable, and a document that sketches addresses in prose is not.
Had §7 written all four addresses the error would have been impossible; had it
written only the count, nothing would have been wrong.

> Note: `capstone` was missing from this container and the mutation harness refused
> to run rather than report failures — "a missing module is not a failing test" is
> the right behaviour, and it is why the first suite run this pass exited `2` with
> zero cases reported instead of a wall of false negatives.

## §5AU Pass 128 — the float16 snippet disagreed with its own table

Vol `01` §4 is the most executable section of the whole specification: it defines
the custom `[1s | 4e (bias 7) | 11m]` format, ships a Python encoder and decoder,
and prints a specimen table with encoded **and** decoded values. That is exactly
the shape that can be verified mechanically instead of read.

The 12 court-bound constants (`X_Rim` `12.0` → `0x5400` … `TZMinX` `4.0` → `0x4800`)
and all 14 rows of the numeric envelope are arithmetically correct, verified both
from first principles and against a transliteration of `sub_9A7F70` / `sub_A424B0`.

**Defect 92** was in the code, not the tables. The shipped encoder masked the
exponent:

```python
return ((sign << 15) | ((exp4 & 0x0F) << 11) | mant11) & 0xFFFF   # wrong
```

`sub_9A7F70` does not mask — it computes `(v2 + 7) << 11`, so any `e4 >= 16`
spills into bit 15 and **flips the sign**. The page's own table eight lines below
already showed the consequence (`512.0` → `0x8000` → `-0.0078125`, annotated
"sign flip, not zero"), so the document contradicted itself: a reader copying the
snippet got `0x0000` while a reader trusting the table got `0x8000`. The blast
radius is not academic — over `20,000` random distances in `±2000` the masked
snippet disagreed with the binary on **`7,402`** of them, i.e. any position beyond
`±512` m encodes differently than the client sends it.

`tools/float16-check.py` does not carry a copy of the snippet. It **execs the
Python fence out of the document** and compares that against transliterations of
both binary functions, so the document cannot drift from the tool: editing either
one breaks the check. It pins the encoder shape (no mask, truncating `>>12`, the
`e4 < 0` flush), all 12 constants, all 14 envelope rows, eight decode points and
a 20,000-sample sweep. The mutation case re-introduces the mask and is caught.

Worth stating plainly, because it cuts against the instinct to trust prose: on
this page the *tables* were right and the *code* was wrong, and the code is what
an implementer copies. Executable spec text needs an executable check.

## §5AV Pass 128 — right code, wrong address, again

Having found in §5AU that an executable snippet can be wrong, the next question is
the opposite failure: what if the code is right and only its *label* is wrong? That
is harder to notice, because running the snippet produces correct bytes.

Vol `11` §3 ships `compose()` / `decompose()` for the `CPacketComposer` 5-byte
frame. **Defect 93**: `compose()` was labelled `sub_C6F3E0`, which is the
`CPacketComposer` constructor and nothing else —

```c
_DWORD *__thiscall CPacketComposer::possible_ctor_or_dtor_0(_DWORD *this, __int16 a2) {
  *this = &CPacketComposer::`vftable';
  sub_C6F480((int)this, a2);
  return this;
}
```

— no checksum loop, no cursor arithmetic. The actual seal is a three-stage path:

| Stage | Function | What it does |
| :--- | :--- | :--- |
| init | `sub_C6F480` | `[this+5] = op`, `[this+7] = 0`, cursor `[this+16388] = 5` |
| append | `sub_C6F530` | `memcpy(this+4+cursor, Src, Size)`, `cursor += Size` |
| seal | `sub_C6F4C0` | `[this+7] = cursor - 5`, zero checksum, sum bytes `1..len+5` |

The `this+4` in the append comes from `unknown_libname_828(this) { return this + 4; }`,
which is why the frame starts four bytes into the object.

Crucially the documented Python was **correct**: transliterating all three binary
functions and comparing byte-for-byte, `compose()` matches for `1019`/3 B,
`1023`/0 B, `20006`/20 B, `9004`/2 B, `1000`/100 B and `6600`/2 B. So an
implementer who ran the snippet got working code and a wrong provenance — they
would go looking for the checksum in `sub_C6F3E0` and not find it, which is exactly
the dead end that wastes an afternoon. The §2 address table repeated the pairing.

`tools/composer-check.py` pins the shape of all three functions, proves the
documented `compose`/`decompose` round-trip (including rejection of a bad checksum
and of a frame shorter than `5` bytes), and — the part the first version of the
tool missed — asserts the address label attached to the `def compose` line itself.
The mutation run caught that omission: restoring `# sub_C6F3E0` passed the first
draft of the checker.

Two passes, two defects, one pattern: in an executable spec, the *provenance* and
the *behaviour* need separate checks, because either can be wrong while the other
is right.

## §5AW Pass 128 — a whole-document address census

The last two passes each found one mislabelled address by following a thread.
That is not a method; it is luck with extra steps. This pass inverted it: extract
**every** `sub_XXXXXXX` address cited anywhere in the volumes and check each one
against the listing's function boundaries (`//----- (00XXXXXX)`), of which there
are `59,141`.

The result, over `1,165` distinct cited short-form addresses:

| Class | Count | Verdict |
| :--- | ---: | :--- |
| Exact function boundary | `1,139` | correct |
| Interior, and the document says so (`+0xNN of sub_Y`, or a `\| sub_X \| sub_Y \| +0xNN \|` vtable row) | `10` | correct |
| `0x1000xxxx` — `HSInst.dll` / HackShield shim addresses | `4` | correct, different module |
| **Wrong** | **`2`** | **defect 94** |

**Defect 94** is one sentence in Vol `02`: *"`sub_4F540` node lookup, `sub_479A20`
`BSTR` → `bool`/`int`"*. Neither holds.

* `sub_4F540` has **no function boundary anywhere in the listing**, and `0x004F540`
  is not even inside `.text` (`0x00401000`–`0x0106C900`) — it sits *below* the image
  base, which means the address as written names nothing at all.
* `0x00479A20` is `+0x140` into `sub_4798E0`, which the decompiler annotates
  `CRandomCardSlot::sub_4798E0`. Its `2,596` bytes manipulate card-slot state
  (`this+932`, `this+1108`, `NumBorrowedCores`, `sub_47A450`) and contain no
  `BSTR`, no `WideCharToMultiByte`, no `SysStringLen`. It is not a string converter.
* The lookup is done through the `IXMLDOMDocument` vtable, so the sentence never
  needed either address. Both were decoration that happened to be false.

`tools/addr-boundary-census.py` makes the census repeatable. It normalises the
short forms the documents use (`sub_5C87D0` → `005C87D0`), refuses identifier
tails that only look like addresses (`sub_A993AA0`, which is a mangled name pasted
next to a real `0x00993AA0`), keeps an explicit allowlist of the interior addresses
the documents legitimately annotate, and fails on any new unannotated phantom.

Getting the tool honest took four iterations, each caught by running it rather
than by reading it: ASCII-vs-address confusion, a `zfill` that turned a name into
a fake address, a threshold that did not match the real distinct count, and — the
interesting one — the tool's own defect row in this register citing `sub_479A20`,
which made the census flag the register that documents the census. That last case
is a genuine hazard of self-referential verification and is why the allowlist
names the address explicitly instead of widening the rule.

## §5AX Pass 128 — the snapshot that expired

`AUDIT-inventory.md` and `AUDIT-pass27.md` are date-stamped snapshots; the register
is the live document. That split is deliberate and fine. It fails in one specific
way: **a closed range is a claim**, and a claim about a growing list expires
silently.

**Defect 95.** The inventory's summary cell said the register held *"defects
`17`–`76`"*, and advertised `74` fixed. The register was at `94` / `92`. The cell
already deferred in prose — *"the authoritative figure is the register's tally
line"* — so the intent was right, which is exactly why nothing caught it: a reader
skimming for coverage would conclude that `77`–`94` were unaccounted for, while a
reader trusting the deferral would be fine. Both behaviours are reasonable and only
one is correct.

The fix is not to update `76` to `94`, because that rots again next pass and every
pass after. It is to remove the closed range entirely:

* `74` is relabelled **"as of Pass 63 — a frozen snapshot, not the current figure"**;
* the range becomes **"defects `17` onward"**;
* the live figure moves into a *"currently N"* note that the tool re-derives.

`tools/audit-doc-sync.py` enforces all three, plus two neighbouring invariants that
were previously unchecked: that the register's own `fixed` rows (summing multi-defect
ranges like `| 82–84 |`) equal its advertised tally, and that `AUDIT-pass27.md`
stays a dated record — it must not acquire a live tally line, and every `sub_`
address it cites must still be a real boundary.

Two things this pass got wrong first, both caught by running:

* the row-count check counted lines, so `85` rows read as a failure against `92`
  defects — the register uses `82–84` spans, so the check had to sum spans;
* bumping the register to `93` left the inventory's *"currently `92`"* stale, and
  the mutation harness reported **BASELINE RED** rather than a false pass. That is
  the harness working: an invalid case is refused, not counted as caught.

The general lesson, which is the third variation on this pass series' theme: prose
that points at the right place can still carry a number that points at the wrong
place, and only a tool that re-derives the number can tell the difference.


## §5AY Pass 129 — the yardstick moved with the thing it measured

Passes 113–128 checked *addresses*: that every `sub_XXXX` cited is a function
boundary, that every literal cited at a `.rdata` VA is at those bytes. Pass 129
turned the same instrument on the one surface no tool had yet re-derived whole:
`AUDIT-inventory.md` §5.1, the census of **what the specification documents that
the image does not contain**. Six defects came out of it, and one of them was in
the instrument itself.

**Defect 96 — the census was not reproducible by any rule.** The heading read
`274` distinct documented. Counting spans that look like literals in Vols `01`–`09`
gives `280`, and of those the raw-byte rule locates `245`, not `274`. The table
beneath the heading carried sub-counts summing to `30` while enumerating fewer rows
than that. Two rows were outright wrong: `4.12` was routed to a `camera.pak`/
`skill2.pak` "fragment" when both archives hold only longer floats (`4.1238`) and
the value actually ships in `ui_login.pak` entry `skin.bml`; and `//rt <gameID>` was
missing from the corpus entirely because the span regex stops at the `>`.

**The instrument was wrong in the interesting way.** The checker originally
re-derived its expected corpus *from the documents it was checking*. Fixing a row
therefore moved the yardstick: quoting the gateway URL in full (defect `101`) moved
the located count and turned previously-green checks red for a reason that had
nothing to do with a defect. The corpus is now **frozen** at
`tools/corpus-vols01-09-pass128.txt` — `280` literals as the documents read *before*
this pass — and every check measures today's volumes against that snapshot. A
document that stops quoting a snapshot literal fails; a document that adds accurate
detail does not.

**The published `244` does not reproduce, and the document now says so.** Raw bytes
over the frozen snapshot: `247` located. Dropping all-digit literals: `245`. One
un-escape pass (markdown doubles backslashes): `254`, leaving `26` absent. None is
`244`. Rather than back-fit a rule to the published number, §5.1 states both figures
and labels one **published**, the other **measured**. Back-fitting a rule to a number
is how a census stops being one.

**Defects 97–101 — five claims the section table and the listing settled.**

* `97`: §5.3 put four security literals in `.data`. The image's section table puts
  `0x0108822C`, `0x01084174`, `0x010B9F20`, `0x010B9F38` in `.rdata`, and the bytes
  verify at each VA. The `13×` was the listing's occurrence count; the image has `1`.
* `98`: §5.1 filed the `mtx_hsupdate` mutex pair under "another PE". `"mtx_hsupdate"`
  is absent from the game client and `1×` in `HSUpdate.exe`; the `Global\EF81BA4B-…`
  GUID is `1×` in *both*, at `.data 0x01191504` here, referenced from `0x00CCDD43`
  inside the same HackShield self-recovery driver that owns `/ASRY`. Neither appears
  as a span in Vols `01`–`09`, so neither belonged in the table.
* `99`: `0x00811150` is not a function boundary — it is `0xE60` bytes into the
  function starting at `0x008102F0`, which never mentions `40002` or `"rt"`. The
  command is matched by `strcmp(v, "rt")` at `0x00702D30` and `0x00825E40`, and the
  image holds **no `//rt` byte sequence at all**: the leading slash is consumed by the
  chat parser before comparison. Three volumes presented `"//rt <gameID>"` as a
  compiled literal.
* `100`: Vol 04 cited `0x00AE80A0` for `"$OMT %d"`; that function holds no `$OMT`
  text. The formats are `.rdata 0x010B6058` / `0x010B6060`, pushed from `0x00AE7533`
  / `0x00AE74F6` inside `sub_AE71D0`, which is the parser
  (`sscanf(Str1, "$OMT %d", &v14)`). `sub_AE80A0` is the worker that sends `40001`.
* `101`: Vol 09's dormant-JP-gateway row quoted the URL as `...`. It is
  `http://gateway.fsbb.jp/game/sso.asp?session=%s&redirect=http%%3A%%2F%%2Fclub%%2Efsbb%%2Ejp%%2F`
  at `.rdata 0x0108B780`, one occurrence, with a trailing `%%2F` before the NUL.

**Five mutation cases, and the harness bug they found.** On the first full run all
five literal-provenance cases reported **BASELINE RED** — the untouched replica
already failed. The replica copied `docs/`, the PEs and the paks, but not
`Option.ini`, `HackShield.hsb` or `JCPatchLib.dll`, which §5.1's rows name as
evidence. Worse, three of the five cases stayed green *even when the mutation
applied*, because the checks were substring greps: `'0x00AE71D0' in vol4` stays true
when the same file cites a different function elsewhere. The checks now **parse** the
row and compare the parsed value, and the replica copies every tracked top-level file
the repo has, so a case that goes red goes red because of the mutation.

The pattern across `96`–`101` is one shape: **a document that describes its own
coverage is the last place anyone re-derives the number from the evidence.** §5.1
described the whole audit's negative space, and it had drifted in six independent
ways at once — a count no rule reproduces, a table that does not sum, two literals in
the wrong archive, a mutex in the wrong file, a phantom function address cited by
three volumes, a format string attributed to the function that used it rather than
the one that held it. All six were invisible to every address-boundary and
literal-byte check, because those check the addresses the documents *do* cite. Only a
census of what the documents claim is *absent* — measured against a frozen corpus —
surfaced them.

## §5AZ Pass 130 — the rows that say "nothing here", audited

The register's §4 and §4.1 are the two tables an emulator author reads first:
*what does the client not do*. Passes 126–129 audited §4's individual rows. This
pass audited the **shape** of the answers, and found that a summary table had
collapsed three different things into one — an empty vtable slot, an empty
payload, and an unimplemented opcode — and printed them as a single "discard
these" list.

**Defect `102` — "stub" meant a slot, not an opcode.** §4.1 listed seven opcodes
as carrying "an explicit no-op / empty stub declaration" and concluded they "may
be accepted and discarded; they change no state". The volumes are right; the
summary was not. `CLogicLayer_Game`'s base handlers at `0x00978AD0`–`0x00978B20`
and `0x009850D0`–`0x00985100` are indeed `{ ; }` — ten of them, each eight lines
of nothing but a semicolon, verified against the listing. But
`CLogicLayer_GamePractice` and `CLogicLayer_GamePlayGround` **override those
slots**, and the overrides are real:

| Opcode | Base slot | Override | What discarding it loses |
| :---: | :--- | :--- | :--- |
| `8204` | `sub_978AF0` `{ ; }` | `sub_9A7590` | `memcpy`s a challenge blob to `+0x824`, sends `C2S 8201` |
| `8206` | `sub_978B00` `{ ; }` | `sub_9A7750` | stores `dwPracticeLiveScore` |
| `8264` | `sub_978B10` `{ ; }` | `sub_99F700` | reads a `17`-B completion record |
| `8803` | `sub_978B20` `{ ; }` | `sub_99F910` | resets Practice court state |
| `6036` | `sub_985100` `{ ; }` | `sub_984A30` | `200`-line `8 + 8·N` lineup deserialiser |
| `6017` | `sub_9850D0` `{ ; }` | `sub_982800` | `memcpy`s team-member info |
| `4002` | `sub_9850E0` `{ ; }` | `sub_982FE0` | `4`-B court exit |
| `6030` | `sub_9850F0` `{ ; }` | `sub_9822F0` | `4 + 113·N` roster load |

Only three opcodes are genuinely empty: `7095` (forwarded to a handler with no
`0x1BB7` arm at all), `8302` (`{ ; }` once, nowhere overridden), and `9000` —
whose *payload* is `0` B but whose handler **is** the state change (`this[2]=1`,
`this[3]=0`, the `12 × 12` slot clear at `720895`). "Discard `9000`" is right for
the parse and wrong for the state, and the row now says so.

`tools/stub-override-census.py` re-derives all of it: the ten empty base bodies,
each override's body and a summary of what it does, the three real stubs, and —
the check that would have caught the original error — that no sentence in §4.1
makes an overridden opcode discardable.

**Defect `103` — the C2S surface had no transcription verifier, and four of its
rows were wrong.** `vol-quote-census.py` verifies `24,064` quoted rows across
Vols 05–07. Vols 03–04 were never covered, and the reason was structural rather
than an oversight: their reader tables have no `Op` classification column, so a
checker keyed on `| READ |` sees zero rows and reports success. `829` rows of
transcribed decompiler output — the largest unchecked transcription surface in
the specification — sat behind that zero.

`tools/c2s-quote-census.py` now resolves every row against a function its section
cites. The first run classified `0` of `829`, because the citation regex only
recognised `sub_XXXXXX` and these volumes name senders as `0x005F5330`. That
false negative is the tool's own subject matter, so it is now the first thing the
tool proves about itself.

With citations resolving, the rows fall into four classes, and the classification
is the contribution: `770` verbatim, `44` a *resolved* `sizeof` substitution
(the listing's `memcpy(v3, Destination, sizeof(v3))` written as `…, 15`), `15`
reader-facing pseudocode (`v2[0] = cmdType;` for the listing's `v2[0] = 1;`), and
`0` unresolved. Four rows were real errors and are fixed:

* `§6147` quoted `v62[0] = v63[0];` — dot-notation read as an indexed write. The
  listing writes `*(_BYTE *)v62 = v63[n];` inside the two-slot loop, and the
  volume's own `+0x01` row already used the pointer form.
* `§6316` variant 2 cited `v149 = v167;`. In `sub_7AE380` that statement is
  `memcpy(&v149, &v167, sizeof(v149))` and `v149` is a `char`; `v149` is a
  `_DWORD *` in `sub_7AB0D0`, a different function, which is what the row had
  silently borrowed.
* `§4001` and `§6121` printed the wrapper prototypes as
  `(unsigned __int16 usPacketNum, int iArg)`. Both `sub_836BF0` and `sub_647D60`
  are `(__int16 a1, int Src)` with `v3 = Src;` — the names came from the caller,
  not the callee.

**Three checks that had to be rewritten because they passed everything.** This is
the part worth recording. The first `sized_variant` wildcarded every number, so
`memcpy(v13, Src, 0x2Au)` — an off-by-one in the most repeated quote form in
these volumes — matched as a "size substitution". The first `pseudocode` treated
any identifier absent from the cited body as prose, so a mistyped argument
(`Src2`) and a fabricated local (`v999`) both passed. And the comment-scanning
version of "declared" matched `_DWORD *v149;` in the *declaration block* of
`sub_7AB0D0`, which is exactly the function that does not contain the
transcription. Each was found the same way: write the mutation first, watch it
survive, then fix the rule. The three cases are in the suite now.

The pattern this pass completes: **every table that summarises absence had been
written from a narrower observation than its wording claims.** §5.1 said
"absent from the image" and meant "absent from a literal scan". §4.1 said
"stub" and meant "empty in one class's vtable". Vols 03–04 said "verified 0-byte"
in prose and had no tool at all. All three are now scoped in their own wording
and re-derived by something that runs.

## §5BA Pass 131 — the last unchecked opcode table

Pass 130 noticed that Vols 03–04 had no transcription verifier because their
tables lack the `Op` column the S2C checker keys on. Asking the same question of
every volume left exactly one surface uncovered, and it was the largest: **Vol
08, `111` P2P sections, `1,726` table rows, and the entire P2P wire layout.**

Vol 08 is harder to check than the others for a structural reason. Its tables are
not field reads; they are *composer calls* — `sub_C6F680((int)v8, a2);` — and
they are the sole evidence for what goes on the P2P wire. A row is not "does this
struct offset match", it is "does this function really write this argument here".
So the checker attributes each row to the TX builder its own section names, and
demands the row appear verbatim inside it.

**The result is clean, and worth stating plainly because clean results usually
mean a broken tool.** `772` rows in `83` sections resolve verbatim; `28` sections
are header-only (empty payload, nothing to check); `0` unresolved.

Getting there took three corrections, all of which had produced a *green* result
at some point:

* **The builder regex searched the whole section.** Vol 08 sections continue past
  the TX table into RX dispatcher and decomposer lines naming *other* functions.
  Whenever a section had no TX builder line, the search found an RX address and
  reported the builder "present". Four sections — `1200`, `6616`, `6706`,
  `6707` — looked like their builder was missing from the listing; they were the
  ones my earlier passes had already established use offsets or vtable dispatch
  instead of a literal. The search is now bounded to the TX part of the section.
* **Attribution was per-section, not per-table.** `1027` carries two TX builders
  with different signatures (`sub_993AA0` with `char a2..a4`, `sub_A225E0` with
  `int a2`) and two RX decomposer tables. Attributing every row to the first
  builder made the second builder's `19`-byte table look like a miscitation —
  `47` rows of false positives against a volume that, since defect 16, has been
  correct. The walker now resets its body at every `Builder` line and stops
  attributing at the first RX line.
* **A tolerance class that could never fire.** I wrote a `CASTED` class on the
  assumption that `sub_C6F680((int)v8, a2)` was the volume casting a pointer for
  the reader's benefit, and it resolved zero rows: the decompiler emits that cast
  itself, so the row is verbatim. The class is gone rather than kept at zero, and
  section `[A]` now asserts the fact instead — a tolerance that never fires is a
  checker quietly not checking, which is the failure mode of the whole pass
  series.

The four mutation cases that pin it (misquoted composer local, moved builder VA,
wrong argument, wrong callee) were written before the rules were final, and two
of them survived the first version — which is how the per-table attribution bug
was found.

**A note on what this completes.** Four checkers now cover every opcode table in
the specification:

| Surface | Volume | Rows | Checker |
| :--- | :--- | ---: | :--- |
| C2S | `03`–`04` | `829` | `c2s-quote-census.py` |
| S2C | `05`–`07` | `24,064` | `vol-quote-census.py` |
| P2P | `08` | `772` | `p2p-quote-census.py` |
| Observer | `08` §2.2 | `9` | `observer-tcp-verify.py` |

Between them, every code expression the specification quotes is now compared to
the listing it claims to come from. That was not true of any volume before Pass
129, and of two of the four before this pass.

## §5BB Pass 132 — a negative claim in a volume nobody had counted

Passes 129–131 asked which *code* the volumes quote and whether it matches the
listing. That question has an answer in four checkers now. This pass asked a
different one: **which claims in the volumes are about the corpus rather than
about the code?** Counting file totals and literal occurrences rather than
instructions.

The surface it lands on is Vol 09 §11, the master table of hardcoded constants,
seeds, URLs and backdoors. Its opening notice exists to stop a reader from
grepping the executables for values that are not in them, and it does that with a
negative claim — *"these values are external or runtime-derived, `0` byte-level
occurrences across all `848` binaries and archives in the tree."*

That sentence contains two errors, and the second is the interesting one.

**`848` is not a corpus this tree has.** The counts are `60` `PE`/`.hsb` +
`811` `.pak` = `871`, or `1,029` with the `158` shipped configs. `848` matches no
partition of the tree under any reading I could construct. Vol 09 states `10`
PE and `811` `.pak` correctly elsewhere, so the number was not derived from the
volume's own tables either.

**`203.73.22.71` is in the tree.** The same sentence lists it as
`203.73.22.71` *(ships in `Option.ini`)* and then claims `0` occurrences for the
list it belongs to. Both halves cannot hold. It occurs exactly once, in
`Option.ini` `[GAME]`, as the value of `IP=` — which is precisely why the volume
says it ships there. The zero claim is true only of the executables, and the
sentence never said so.

Re-derived over the corpus, excluding `docs/` so the volumes' own quotations do
not count as the corpus containing a literal:

| Literal | Occurrences | Where |
| :--- | ---: | :--- |
| `23514` | `0` | — (runtime-derived by `RC4-MD5`) |
| `patch2k8.fsonline.com.tw` | `1` | `Option.ini` (`[PATCH]`) |
| `203.73.22.71` | `1` | `Option.ini` (`[GAME] IP=`) |
| `203.73.22.71:10001` | `0` | — (the `IP=`/`PORT=` pair is the rendering) |
| `http://fs.wasabii.com.tw` | `4` | `text_data.pak` |
| `http://www.wasabii.com.tw` | `4` | `text_data.pak` |

The `HSUpdate` version strings are not in the corpus at all: they live in
`HSUpdate.env`, which is encrypted (§10.2). The notice now carries this table's
numbers instead of `848`, and states that the two endpoints occur once each in
`Option.ini` rather than not at all.

`tools/corpus-occurrence-census.py` is the instrument: `[A]` counts the corpus
(`60`/`811`/`158`), `[B]`–`[C3]` re-runs each literal search and checks the
placement, `[C2]` verifies the colon-joined endpoint is absent from all `60`
modules by checking the two `[GAME]` keys separately, and `[D]` requires the
live notice's file count to equal the measured corpus. `[D]` reads only the
paragraph *before* the correction note, because a tool that re-scans the whole
document would flag its own record of the old number and could never exit `0`.

**What this pass cost was the harness, not the checker.** The new cases came back
as "survived" on a full suite run while the same mutations hand-run in a scratch
replica exited `1` — the signature of a harness bug, and it was: the two helpers
read `open(os.path.join(REPO, p))`, the live repository, while every other helper
takes the replica path. They mutated the workspace, not the copy under test. That
was fixed first, and the workspace was confirmed clean afterwards.

Then three more survived, each for its own reason, and each is a lesson about
mutation testing rather than about the tool:

* **The replica was not the corpus.** Replicas symlink the `811` `.pak` files for
  `pak-census-check`'s benefit and copy the rest of `assets/` only if asked. The
  census counts *files*, so in a replica missing `work_dreamAI/*.txt` and the
  `HackShield/` configs it measured `955` files against a claim of `1,029` — the
  baseline was red for the harness's reason, which a suite reports as the checker
  being broken. `portfolio()` now copies every tracked config file by extension
  (`5` MB; the over-`16` MB files are hard-linked, not copied).
* **A mutation must restore the defect, not rewrite the fix.** The zero-claim case
  was written as "take the corrected sentence and reinsert `0` occurrences" — but
  the corrected sentence no longer contains the phrase the guard keys on, so
  nothing was tested. It now puts the historical sentence back verbatim.
* **The guard keyed on wording, then split on the wrong character.** An
  exact-phrase guard sees only the phrasing it was written against; and
  `[^.]+\.` cuts inside `Option.ini`, leaving "`Option." in one piece and
  "ini`" in the next — the one straddling case the check would miss. It now splits
  after a period only when whitespace follows, and matches any of
  `byte-level occurrences` / `occurrences` / `times` after a `` `0` ``.

Two rounds were lost to a plain tooling trap as well: a shell heredoc halves every
doubled backslash, so `[^.]+\.` arrived in the file as a literal backslash plus
"any character", and the sentence splitter never split. The fix avoids the escape entirely (`[.]`, `(?<=[.])\s+`) and asserts
the split count.

Suite: `102 → 104` cases, all caught, evidence byte-identical. Register `105`,
tally `103` fixed · `0` open · `1` doubt · `104` cases.

## §5BC Pass 133 — the layer of claims that is one pointer deep

Every pass since 129 has verified *text*: the volumes quote a decompiled line,
and a checker finds that line in the function the volume says it came from. Vols
`03`–`08` are now covered that way, `25,665` rows. This pass asked what else the
volumes assert that no checker reads, and the answer was one indirection away
from that text: **the claim that a virtual slot holds a particular function.**

Three surfaces make it, and all three are load-bearing:

* **Vol 01's dispatcher matrix** — `20` rows × `3` columns. Each cell says slot
  `+NNN` of `CLogicLayer_Game` / `GamePlayGround` / `GamePractice` is a specific
  function. It is the only place the specification says which class handles
  which of the `20` in-match S2C opcodes.
* **`11` `#### Polymorphic … Override (`vtable+N` → `0x00…`)` headings** across
  Vols `05` and `07`, one per overridden opcode.
* **Vol 08's P2P peer-RX dispatch**, which cites `vtable 0x010B00D4 + 244` and
  `vtable 0x010AD484 + 244` for `P2P 1300`.

Two existing tools read those lines and neither asks the right question.
`cited-vtable-verify.py` asks *"is the cited address a `.text` pointer site?"* —
and every slot of a vtable is one, so a citation that is **one slot off** passes
it. `stub-override-census.py` does compare slot contents, but only for the `10`
base `{ ; }` slots and their overrides: `20` of the matrix's `60` cells. The
other `40`, and every heading, had never been compared to the bytes.

`tools/vtable-slot-census.py` asks the question the prose asks — **is the dword
at `vtable_base + N` the function the row names?** — and the answer is clean
across all of it:

| Surface | Claims | Result |
| :--- | ---: | :--- |
| Vol 01 matrix cells | `60` | all match the image |
| `no-op` / real classification | `60` | `20` no-op / `40` real / `0` unverifiable |
| Override headings | `11` (→ `14` class-slot pairs) | all match |
| Vol 08 P2P slot cites | `2` | `0x00A1CBE0`, `0x00989B00` |
| Vol 08 Host interface pointer | `1` | `0x010B0A18` → `0x00A58E70` |
| `Forwards … cmdId / Layer` rows | `6` | both literals in the body |
| Cited VAs that are function boundaries | `44` | all are `//-----` entries |

The `no-op`/real classification is the part worth arguing for. Half the matrix
is overrides that do real work and half is stubs, and the only thing telling a
reader which is which is the annotation in the cell. A `no-op` mark on a cell
that dispatches `sub_9A4BE0` would send someone looking for a `{ ; }` body that
does not exist — the same failure as defect 102, in the other direction. The
check pairs each mark with the body: `20` cells say no-op and are empty, `40` say
nothing and are not.

`[E]` is where the tool was wrong first. It compared a hardcoded handler against
a hardcoded base, so when the P2P mutation swapped the base class in the prose
the case died on *"is the cite still printed?"* rather than on the slot
comparison — caught for the wrong reason, which is indistinguishable from not
being caught at the next edit. It now parses the dispatcher class, the target
class, the handler VA, the base and the slot **out of the line it is checking**,
and asserts both that `base + slot` holds the handler and that the target class's
own table puts it there.

Five mutation cases pin the tool: a matrix row moved one slot, an override cell
marked `no-op`, a heading naming the wrong slot, a `Forwards` `cmdId` altered,
and the P2P cite pointed at the base class. Each fails on the check that names
the defect.

The deferred item from Pass 132 closes here as well: `BASE_SLOTS`' `8202` /
`8252` override addresses (`0x009A4BE0`, `0x009A4DD0`) were the only two entries
in that table matching *neither* the Vol 01 matrix's Practice column *nor* an
override heading — because those two opcodes have their overrides documented in
Vol 07 §`8202`/§`8252` instead. Both are now verified from the image
(`Practice + 304` → `0x009A4BE0`, `Practice + 308` → `0x009A4DD0`) and by `[D]`.

Suite `104 → 109` cases, all caught, evidence byte-identical. Register `106`,
tally `104` fixed · `0` open · `1` doubt · `109` cases.

## §5BD Pass 134 — reading the sections as a set

Every checker in this directory reads the *body* of an opcode section: its offset
rows, its quoted decompiler lines, its slot citations. That is a per-section
question, and it is now answered for all `940` sections. This pass asked a
per-corpus question — **are the volumes internally consistent about which opcode
lives where?** — and nothing had ever asked it.

Four kinds of claim live at that level:

* each volume's title declares an opcode **range**;
* each volume's header declares a **count** — `Opcodes in this Volume: N`;
* each section may carry a `Paired … Counterpart` line pointing at the other plane;
* no opcode is documented **twice**.

`tools/opcode-pairing-census.py` reads all four. The measurements: `939`
distinct wire opcodes, `940` sections, `668` pairing lines.

**[A] is where the corpus is quietly self-consistent in a way that hides a
duplicate.** All five header counts were already correct — `247 + 166 + 139 + 152
+ 235 = 939`, exactly the number of distinct opcodes — while Vol `06` carries an
extra `### S2C 6030` section. Both facts are true because the header counts
*opcodes*, not `###` headings. That is the right choice (a duplicate should not
inflate a wire-opcode count), and it is also why the duplicate went three passes
without being noticed: the arithmetic that would have caught it is arithmetic
nobody was doing.

**[B] documents an asymmetry that looks like a bug and is not.** `12` of the
`668` pairing edges are one-directional. That is by design: a C2S section names
the S2C that answers it, and many C2S can share one S2C — `7070` and `7072` both
name `S2C 7071`, while `S2C 7071` names only `C2S 7072`; `C2S 12` names
`S2C 11`, while `S2C 11` names `C2S 10`. A reciprocity gate would fail on
correct text, so the census asserts the asymmetry *exists* at exactly `12`
instead — a tool that started demanding symmetry would trip over that assertion
first, with a message pointing at why.

**[C] is the one that turns an exception into a check.** `S2C 6030` in Vol `06`
(titled `6300`–`7999`) is out of range and is already documented in Vol `05`.
It is deliberate: Vol `06`'s copy is the more detailed of the two, Vol `05`'s is
authoritative, and a note in the section has said so since Pass 60. Rather than
accept "one out-of-range section" as a fact, the census requires the note to
still be there — delete the explanation and the exception stops being accepted.
An exception with no memory of why it exists is how the next one gets waved
through.

The `6030` text itself is correct and stays unchanged. This pass records the
structure, not a defect in the volume.

Six mutation cases pin the tool, each aimed at one of the claims: a header count
drifted by one, a title range moved off its contents, a counterpart retargeted at
a section that does not exist, a second undocumented duplicate copied into
Vol `06`, the `6030` explanation deleted, and the internal event counted as wire
traffic. The duplicate case was wrong first — pasting a section that carries a
`Paired` line made the edge count move, so `[B]` fired before `[D]` could say
"two sections document `S2C 6206`"; it now strips the pairing line so the only
thing under test is the duplicate.

Suite `109 → 115` cases, all caught, evidence byte-identical. Register `107`,
tally `105` fixed · `0` open · `1` doubt · `115` cases.

## §5BE Pass 135 — the one live doubt gets a reader (defect `108`)

This pass was asked for an inventory rather than a check, and it produced both:
`AUDIT-master-catalogue.md` (Traditional Chinese) now states what is fixed, what
is doubtful, what is hardcoded and what is unimplemented, with the instrument for
each. Three things came out of writing it down.

**Vol `09` §12.1 overstated a call count (defect `108`).** The sentence read
"`sub_A012D0` makes exactly **six** calls through `vtable + 4`". It makes
**four** — `this+0x00`, `+0x04`, `+0x20`, `+0x24` — and then calls two *container
walks* (`sub_A03670`, `sub_A039F0`) that issue their own writes. The six-call
order, the six wire fields, and the non-monotonic offsets were all right; only
the attribution was wrong. It matters because a re-implementer reading "six
`vtable+4` calls" writes six scalars where four belong and two walks follow.

**The `.rep` doubt can be closed in everything except bytes.** §2's single doubt
says no `.rep` sample exists, so the layout is a reading of the writer. That stays
true — `[A]` of the new tool re-confirms it every run: `0` `.rep` entries across
`811` archives, `replay/` holds one empty `FS.txt`, the patch manifest names none,
and the image's two `.rep` literals are the save-dialog filter. What *was*
untested is the part that is not about bytes: §12.1's four gate conditions were
prose. `tools/rep-writer-premise-verify.py` now requires the volume's gate table
and the listing to name the **same** offsets (`+4830`, `+4760`, `+6744`), the
same direction (`!= 0`, `== 0`, `== 0`), the same state write on every failing
branch, and the same order for the header's four scalars and two walks.

**Two mutation cases were caught for the wrong reason first, which is the useful
part of the record.** Inverting the volume's `6744` row left the tool green,
because `[D]` was checking the listing against a list of offsets typed into the
tool; `[D2]` now compares against the printed table. Swapping two rows of the
volume's header code block left it green for the same reason; `[F2]` now parses
the printed block. Both were "the checker had a second copy of the claim instead
of reading the claim" — the same shape as defect `19`.

Suite `115 → 118` cases, all caught, evidence byte-identical. Register `108`,
tally `106` fixed · `0` open · `1` doubt · `118` cases.

## §5BF Pass 136 — the printed `HackShield.hsb` acquires a reader (defect `109`)

**The corpus prints one binary byte-for-byte and nothing ever read it back.**
Vol `09` §10 is unusual: instead of a table of *sizes derived from a struct*, it
prints the actual file — `11,368` B, magic `0x000F7045`, a `16`-B digest, flags
`0`, `5` directory entries, both container payload strings in hex, the five-word
`MEMCRC` header, its `2,197`-word count with two independent closed forms, and the
first two `FILEHASH` records out of `100`. Call it forty numeric claims. Every
checker in `tools/` reads the listing, the Markdown, or the `.rep` premise; the
one file whose every byte is quoted had none. `tools/hsb-container-verify.py`
now opens it.

**The first draft passed for the wrong reason, which is the point of recording
it.** `[A]`, `[C]` and `[F]` compared the file against `EXPECTED`, `11368` and a
hand list — constants typed into the checker. Mutating the volume therefore left
the tool green while the tool claimed to verify the volume. Three arms were
rewritten to parse the *printed* claims: the size sentence
(`**`HackShield.hsb` (`11,368` bytes)**`), the five-row directory table
(`| **[n]** | `"NAME"` | `0xOFFSET` | `N` B |`), and the two `FILEHASH` record
lines. Only then did the five mutations die for the right reason. This is the
third time in this audit that "the checker held a second copy of the claim" was
the found defect (see `19`, `108`); it is now the first thing checked when a
mutation survives.

**The digest is asserted but not identified.** `+0x04` holds
`47 D6 17 BD C9 EA C1 4F A9 FC 6F AA 87 5F E3 94`. It is not `md5` of the whole
file, not `md5` with the field zeroed, not `md5` with the field removed, not
`md5` of the bytes after the directory, and not `md5` of the directory-and-payload
with a zeroed header. `[B]` therefore asserts the sixteen bytes and prints that
the algorithm is **unestablished**. Naming a plausible-but-unchecked hash would
have been worse than the gap it replaced.

**What the file now re-derives, arm by arm.** `[E]`: `(8808 - 20) / 4 = 2197`
and `ceil(0x008937A5 / 0x1000) + 1 = 2197` are the same number, and the CRC table
is neither zero padding nor mostly zeros (a quarter of the words at most). `[F]`:
`100 × 24 = 2,400` exactly, all `100` ids distinct, no record with a zero digest.
`[G]`: the five sections are contiguous from `0x6A` and the last ends at EOF
`0x2C68` — no unreferenced byte range, so nothing is hiding between them.

Suite `118 → 123` cases, all caught, evidence byte-identical. Register `109`,
tally `107` fixed · `0` open · `1` doubt · `123` cases.

## §5BG Pass 137 — the `HackShield/` tree was counted wrong and a quarter of it was invisible (defect `110`)

**One sentence, three numbers, none of them the tree.** §10.3 opened with "the tree is
`18` PE32 modules totalling `3,238,152` B". The `18` rows below it sum to `3,220,084`;
the tree holds `34` modules / `4,326,332` B. So the headline exceeded its own table by
`18,068` B and under-described the directory by `16` modules. Nothing re-derived any of
it — `hs-staging-check.py` counts the two staging trees and hashes four modules, but no
tool ever walked `HackShield/` as a whole.

**The invisible quarter.** `HackShield/asc/` is `22` files / `3,514,631` B: `16` PE32
plug-ins (`asc_*`, `fse_*`, `gfs_*`, `1,106,248` B) and `6` `*.scd` signature databases
(`2,408,383` B). No volume row mentioned them. They were reachable only as *staged* names
inside `Update/win/e/b/`, which is how a directory the size of the game's own `sound.pak`
stayed outside the inventory for a hundred passes. §10.3.5 now inventories all `22` with
sizes, MD5s and the one structural fact worth having: every plug-in exports the same `14`
memory-manager symbols, which is what makes them one family rather than `16` services. The
`6` databases are labelled **opaque**, because they are — nothing in the tree documents a
`.scd` container the way `HSInst.dll` documents `.env`, and guessing would repeat §2's sin.

**"The only file that does not match" was not one file.** Correcting the count exposed the
prose. Of `35` staged members, `30` inflate byte-identical, `2` differ only by `\r\n`, `3`
genuinely differ (`ehsvc.dl-` is the bypass story of §10.3.4; `3n.mh-` is an older module
revision; one of two `v3pro32s.dl-` copies is a different build), and `1` (`ahn.ui`) is a
UI resource. The old `25`-of-`35` figure had treated the `6` `.sc-` databases as non-payloads.

**Four of five mutations survived the first draft, which is the finding.** The tool opened
by comparing the disk to `STACK = [('ehsvc.dll', 196608, '7577b7e3'), …]` — a second copy of
the claim. Editing the volume left it green. It now parses `§10.3`/`§10.3.5` and compares
disk to *text*, including the merged `| `v3pro32s.dll` / `Update/v3bz32.dll` / `Bz32Ex.dll` |`
rows (which hold `6` of the `18` modules and which the first parser silently skipped), and
the `.scd` rows whose MD5 is printed in full — a `startswith` on `8` hex chars is exactly
how a flipped byte at position `30` survives. This is the third appearance of the shape
(`19`, `108`, `109`); it is now the first thing checked when a mutation survives.

Suite `123 → 128` cases, all caught, evidence byte-identical. Register `110`,
tally `108` fixed · `0` open · `1` doubt · `128` cases.

## §5BH Pass 138 — the config files were quoted, not read (defect `111`)

Four files in the client root had been quoted for a hundred passes and none of them
had a reader: `Launcher.mst` (`613` B), `project.xml` (`440` B), `game.cfg`
(`3,462` B), `HackShield/HSUpdate.env` (`348` B). The `.env` one at least had a
prose derivation with a proof (`348/348` re-encrypt) and a specification rule
devoted to it. The other three were cited only as evidence inside §2.3.

**Two of them were described with text the file does not contain.** `project.xml`
was written as `<Packer><Network port="15555" /><Compress algorithm="1" /></Packer>`
plus a `<Delta><Folder>…` tree. The file is one line with two *self-closing*
elements; `<Network>`, `<Compress>`, `<Folder>`, `<Backup>` and `<Client>` do not
occur in it at all. The port and algorithm values were right, which is why nobody
noticed — a reader who needed the element structure would have written a parser for
a document that does not exist.

**The pass nearly repeated the defect while fixing it.** Reading the rendered page,
`Launcher.mst`'s three multi-line strings appeared to hold `\n`, so they were
rewritten to `\\n`. The bytes are `5C 6E` — a backslash and an `n` that the MFC
control paints as a line break — and raw Markdown `\\n` renders as `\n`, so the
original table was already exact and the "fix" would have introduced the
falsehood it claimed to remove. `launcher-config-verify.py` caught it before the
commit, which is the only reason it is a note and not a regression.

**And a related claim was simply backwards.** The pass first wrote that `0x0A`/`0x0D`
occur zero times in `Launcher.mst`. They occur three times, as single-byte
`textLen` values (`13` at `+0x86`, `13` at `+0xE8`, `10` at `+0x17E`); what is true
is that no *text field* contains one. The distinction matters because the length
byte and the string are what a re-implementer reads.

**What the new tool pins.** `[A]` the whole table decodes to `EOF` at `613` with
zero residual, `12` records, `wTableVersion == recordCount`, `dwStyle = 100`
everywhere, record `0` the only `0xFFFF` class definition. `[B]` every printed text
cell equals the file's bytes after undoing exactly one markdown escape — the
comparison a reviewer cannot do by eye. `[C]` the quoted `<Packer>`/`<Delta>`
elements are substring-equal to the file's own, and the section's denial sentence
is what gets pinned, not a bare "must not appear". `[D]` `13` `game.cfg` gates, the
`57`-entry key map and the `28` `255` sentinels. `[E]` all `18` `.env` records
decrypt to the printed rows and re-encrypt to `348/348`. `5` mutations, each dying
on the assertion it targets.

Suite `128 → 133` cases, all caught, evidence byte-identical. Register `111`,
tally `109` fixed · `0` open · `1` doubt · `133` cases.


## §5BI Pass 139 — packed text rows are not distinct IDs (defect `112`)

The two PGFN archives contain ten plain-text payloads. Strict decoding confirms
seven of nine `text_data.pak` tables are CP950 and the two manager tables are
CP932; `itemshop.txt` is CP950. Counting nonblank CRLF-delimited data rows after
the header yields `4,100` text rows and `4,099` distinct `T_*` keys; the duplicate
is `T_EVENT_TYPE_UNION_02`. The `T_MSG_VL_MINIGAME_*` prefix includes `57`
numbered keys and six `_REWORD_` keys, total `63`, not `57`.

The item table has `6,414` rows, not `6,414` unique IDs: `2115051` appears
with PakNum `72` and with PakNum `73` (empty name/comment). There are `290`
non-empty PakNum values plus blank, with four blank rows. A value count is not
an independent census of actual archives; the duplicate's runtime resolution
and the meaning of the blank fields are not established by this extraction.

`packed-text-inventory-verify.py` parses the PGFN index with bounds checks,
strictly decodes each table, compares the claimed text prefix frequencies,
selected row/range and item distributions against the source and the Vol 09/10
ledger, and checks that the Markdown table rows remain intact. Five mutations
cover a prefix count, encoding, Vol 10 distinct count, training count, and a
changed archive key on a private replica. The parser does not prove wire
semantics, actual archive availability or all remaining catalogue prose.

Verification: `138/138` mutation cases caught; the harness reported `2,023`
watched non-PAK evidence files byte-identical before/after. PAK archives are
excluded from that digest; the archive mutation unlinks the replica symlink and
writes a private copy. `gap-register-verify.py` and `audit-doc-sync.py` exit `0`.
`field-writer-census.py` is a parameterized query tool: no arguments prints usage
and exits `2`, whereas the example query `536` exits `0`; this is not a failed
baseline check.


## §5BJ Pass 140 — a width census is not a packet schema (defect `113`)

The former `296 exact fixed` category is a legacy test-width bucket: `293`
plain nonzero cells and `3` prefixes (`4`, `20`, `20` B) of NUL-string cells
`6212`, `9157`, `9158`. Their string data is not included in the test widths.
The `3,950` B sum and `8,960` B synthetic replay remain correct arithmetic for
the historical sample but do not establish that its patterns are legal inputs
to the actual handlers. Vol 11 runs reference functions, not the client.

A `41`-byte length is not a schema: `6174` reads two `u32` then `33` bytes,
but `6314`, `6315`, `6712` read `1 + 15 + 21 + 4` bytes. The `28` variable
cells with `41`-byte prefixes are a numeric group only, not proven identical
layouts. A `memcpy` alone also does not prove whether a field contains a NUL.
The `var rows` width lists are individual read widths, not proven full rows or
necessarily count-driven lists. `487` B is a maximum reported prefix, not a
maximum complete variable payload.

`9157`'s handler `sub_A68BA0` reads a `20` B prefix; for `v26 != 0` it takes
the error branch without reading the remaining fields, whereas `v26 == 0`
reads a further `4` bytes and a NUL string starting at `+0x18` (`24 + strlen
+ 1` B). The master row and detailed section now state this branch.

A sweep of the three master tables against their headings also found `25`
nonzero or variable entries labelled `Header-Only Signal` in detail headings:
`5205`, `6087`, `6214`, `6315`, `6712`, `6753`, `6757`, `6762`, `6763`,
`6771`, `6811`, `6894`, `7043`, `7090`, `8050`, `8212`, `8433`, `8497`,
`8719`, `9101`, `9147`, `9263`, `9273`, `15006`, `15016`. These headings now
say `Payload-Bearing Signal`; this is a correction to the heading against the
existing table, not a proof every listed payload schema is complete.

The extended checker verifies the headings, scope cautions, the `9157` branch
and the listed decompiler function counterexamples; five mutations exercise
the heading, layout claim, harness scope, conditional and listing evidence.
Earlier pass narratives are historical: in particular defect 30's phrase
“exact fixed” should be read as the old test-bucket name, not packet validity.
