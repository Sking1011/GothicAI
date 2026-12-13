# Architectural step 3C: save/download active statuses and Luau `ModHost` API (`status.*` + subscriptions `SimEventBus`)

Date: 2026-12-02<br>
Basic committ: `40437f2e0` (after PR #2000, #2001).

## 1. Challenge and boundaries

In the steps 3A–3B added `IndexedDeadlineHeap`, `WorldScheduler`, `SimEventBus` and rarefied `StatusEffectSystem`. So that game mechanics and Luau-mods can fully use them in live play and saves without edits C++:

1. **Persistence of active statuses (`save` / `load`):**
   - Preserve/restore active `StatusEffectSystem` instances to within milliseconds of duration residue (`remainingMs`) and periodic tick phase (`nextTickInMs`), without changing the format of vanilla saves when `activeInstanceCount() == 0`.
2. **Luau `ModHost` API (`status.*`):**
   - `status.register(spec)` —  `StatusDef` declarative registration from Luau (when downloading a mod or in a runtime, with automatic synchronization in `World::statuses()` when starting and loading the world).
   - `status.apply(entity, id, opts?)`, `status.remove(entity, id)`, `status.dispel(entity, tags)` — mutations (forbidden in read-only synchronous hooks, as `world.transaction`).
   - `status.has(entity, id)`, `status.has_tag(entity, tags)`, `status.stacks(entity, id)`, `status.modifiers(entity)` — O(1) read-only requests available everywhere.
3. **Bridge `SimEventBus` → `ModHost` (`events.on(...)`):**
   - Subscriptions Luau on `"status.changed"`, `"sim.damage"`, `"sim.npc_lifecycle"` for fast flags `ModHost::FastFlag` — **0 subscriptions and 0 not per frame**, if no mode listens to the channel.

## 2. Implementation and traps

- ** 1 Trap – Order of Mod Downloads and World Saves:** status determinations from Luau modes must be included in `World::statuses()` *up to* `WorldObjects::loadStatusEffects(fin)` (or after `GameSession::load` – so `syncStatusDefs` is called immediately at the start / creation of `World` to `load()`, and unknown `statusId` in remote mode are gently skipped without exception).
- ** 2 Trap – Preservation of DOT phase save/load:** `ActiveInstance`  `nextTickAtMs` is stored (updated on each tick), so `snapshot(now)` records `nextTickInMs = nextTickAtMs > now ? nextTickAtMs - now : 1`, and `restore(rec, now)` plans the first tick through `nextTickInMs` with a period `def.tickIntervalMs`.
- **The 3 — `HeadlessWorldAdapter` without mosks:** `HeadlessWorldAdapter` contains real `WorldScheduler` + `SimEventBus` + `StatusEffectSystem` (promoted from `ModHost::tick`),  `gothic-modkit-status-contract` and `gothic-mod-runner` test the real-world mechanics of statuses, DOT tics, elements and event busses directly from the inside Luau.
- **The 4 Trap: The Boundaries of Layers (`engine_layers.py`):** `common/modkit/*` and `common/world/{statuseffects,simeventbus,simscheduler}.*` are in the same layer `rpg`; new-layer `+0`.

## 3. Acceptance criteria

- `gothic-mechanics-contract` (including round-trip `snapshot`/`restore` with duration and phase residue DOT).
- `gothic-modkit-status-contract` (live Luau mode in `ModHost` + `HeadlessWorldAdapter`: `status.register/apply/remove/dispel/has/has_tag/stacks/modifiers`, elemental interactions DOT-Ticky `events.on("status.changed" | "sim.damage" | "sim.npc_lifecycle")`prohibition of mutations in read-only huque) + existing `gothic-modkit-phase4-contract` and `gothic-modkit-v2-contract`.
- **100% parity:** Mac `day30` (`2ffbfc2987d0ec49` / `05b2ec40e6a58e1d`, `0` non-tyming diffs) and 24 h `dev-ubuntu` `npc-day-parity` (`5dcf93ad69210be0` / `7c700f8a7530de76`).
- `debt.py`, `engine_layers.py` (`+0`), `commit_identity.py`, `scripts/check.py run --all`.

## 4. Measurement results

### Contracts and Verifications (Mac arm64 + Linux GCC  `dev-ubuntu`)
- `gothic-mechanics-contract`: **PASS** — including round-trip `snapshot`/`restore` (`remainingMs=3700`, phase of periodic DOT `nextTickInMs=700`, stack, magnitude transfer to another temporary base, permanent status, soft pass unknown `statusId`); 100k-world (1k active DOT × 620 frames @ 120 FPS, 9 000 tics): `apply 0.53 ms`, `3.83 us/frame`.
- `gothic-modkit-status-contract`: **PASS** — live Luau mod on `ModHost` + `HeadlessWorldAdapter`:
  - `status.register` / `status.apply` / `status.stacks` / `status.has` / `status.has_tag` / `status.modifiers` / `status.dispel` / `status.remove`;
  - interactions of elements (`burn` removes `frost`; `wet` block `burn` → `false, "blocked"`);
  - periodic DOT via `ModHost::tick` (`HP 100 → 90 → 80 → 70`, auto-exhaustion to 3.5 s, permanent buff retained);
  -  `SimEventBus` → Luau `events.on("status.changed" | "sim.damage" | "sim.npc_lifecycle")` event delivery, including reenterable `status.apply` from the handler `status.changed`;
  - zero overhead in the absence of subscribers (`hasStatusListeners() == false`, `hasDamageListeners() == false`, `hasLifecycleListeners() == false`);
  - read-only synchronous hook protection (`status.has` / `status.modifiers` allowed in `damage.calculate`, `status.apply` rejected as fault fashion).
- `gothic-modkit-phase4-contract`: **PASS** (`sync hook mean 1520.2 ns/call`, budget `250000 ns`).
- `gothic-modkit-v2-contract`: **PASS** (lively standalone `GameSession`).
- `gothic-scheduler-contract`, `engine-platform-link`, `engine-rpg-link`: **PASS**.
- `scripts/engine_layers.py check --base origin/main`: **0 new-layer** (`2 → 2`, rogue `3 → 3`).
- `scripts/debt.py check --base origin/main`: **PASS** (hot files didn't grow; new implementations are made in `modhost_status.cpp`, `worldadapter_status.cpp`, `worldobjects_status.cpp`).
- `scripts/check.py run --all`: **57 passed**.

### Simulation parity (100% byte)
- **Mac `day30`** (`NEWWORLD.ZEN`, lockstep):
  - `npc-day.csv`: `2ffbfc2987d0ec493e6a6d59a27dc2d46f9af08729440245a5f73a2f918553a1` (100% coincidence).
  - `npc-day-events.csv`: `05b2ec40e6a58e1d5b6c2f51eacf96c1e9c2f7d261978afeab89ab4757b4dd8b` (100% coincidence).
- **24 h `dev-ubuntu` `npc-day-parity`** (`NEWWORLD.ZEN`, Linux GCC, headless lockstep, `200 s`):
  - `npc-day.csv`: `5dcf93ad69210be012774146663b8a1aa95623f1c065268e108018d669984d7d` (100% coincidence).
  - `npc-day-events.csv`: `7c700f8a7530de76c83d19bea43d147da1abbb9d41141009677bb08cb86b53fb` (100% coincidence).
