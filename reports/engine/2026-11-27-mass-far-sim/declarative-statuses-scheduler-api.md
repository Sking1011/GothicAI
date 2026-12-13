#  5 Architectural Step: Declarative Statuses (`data/statuses.json`), Zones/Spells, `tx:*_status` Transactions and `ModHost` Timers on the Internet `IndexedDeadlineHeap`

Date: 2026-12-03<br>
Basic committ: `f473fe561` (after PR #2006).

## 1. Task and context

In steps 3A–4B engine received `IndexedDeadlineHeap`, `WorldScheduler`, `SimEventBus`, rarefied `StatusEffectSystem` (with save/load and transfer via `ResidentDistrict`) and basic Luau API `status.*`. To create game mechanics (poisons, zone auras, spell effects, potions, periodic events) **fully declaratively** without edits C++ and without unnecessary frame-by-frame scanning in the game `ModHost`:

1. ** `data/statuses.json` in `ContentRegistry` (Data Stage Pass 1 + freeze validation):**
   - `StatusEffectDef` (on general `StatusSpec`) loaded from the `"statuses"` field of any `data/*.json` and automatically synchronized to `World::statuses()` in `ModHost::syncStatusDefs` *up to* Luau registrations.
   - `WorldZoneDef` receives optional `apply_status` and `remove_status_on_exit` fields (by default `true`) – the entry/exit of the hero from the zone (for example, a poisonous swamp, aura of the sanctuary) automatically applies / removes the status without a single line Luau.
   - `SpellDef` receives an optional `apply_status` field – a successful caste spell (`dispatchSpellCast`) automatically imposes status on the target or caster (when caster is castered `target_mode == "self"`).
   - `ContentRegistry::freeze()` checks all `WorldZoneDef::applyStatus` and `SpellDef::applyStatus` links for existence in `statusesById` (catches typos at the loading stage of the mod).
2. **Atomic statuses in `world.transaction`:**
   - `tx:apply_status(entity, statusId, opts?)`, `tx:remove_status(entity, statusId)`, `tx:dispel_status(entity, tags)` — for example, the use of an antidote atomically decomposes the subject + removes `poison` + hangs the immunity buff; when validation fails (no subject/no goal) rolls back entirely.
3. ** `ModHost` timers on `IndexedDeadlineHeap` + `timers.every` / `timers.cancel`:**
   - Instead of a time-lapse `O(T)` scan `std::vector<TimerEntry>` with two vector allocations, each frame 4-ar heap `IndexedDeadlineHeap<uint64_t, uint64_t, uint64_t>` on mod (`O(1)` check `topTime() > simTimeMs` without allocations, `O(log₄ T)` on planning and cancellation).
   - New Luau-methods `timers.every(interval_ms, fn) -> id` (periodic timer `interval_ms >= 1`) and `timers.cancel(id) -> boolean` (Safe when calling from inside your own colback), plus correct `lua_unref` timers in `closeModLua`.

## 2. Traps and solutions

- ** 1 Trap – Reenterable `SimEventBus` inside `TxPlan::commit`:**  `world.applyStatus` call from `TxPlan::commit` synchronously calls `ModHost::dispatchStatusChanged` if a mod listens `"status.changed"`. Before `plan.commit(...)` in `world.transaction` keeper `watchdog` shall be removed and returned after (as already done `queuedEvents`) `currentWorld`/`currentMod` preserved and restored.
- ** 2 Trap – Cancel the Timer from Inside Your Own Colback:** when `timers.every` is triggered, the record is marked `inCallback = true`; if the colback has caused `timers.cancel(id)`, the colback wrapper sees the cancellation flag and does not reschedule the timer, but releases `fnRef` immediately upon return.
- **The 3 Trap - Techdebt Ratchet (`debt.py`):** `modhost.cpp` — large-file; new tx- status binding, parsing tags and `syncStatusDefs` live `modhost_status.cpp`parsing JSON-status - in `modv2data.cpp`.

## 3. Acceptance criteria

- Expanded `gothic-modkit-status-contract`:
  -  `data/statuses.json` + `data/worlds.json` ( `apply_status`) + `data/spells.json` ( `apply_status`), including a negative freeze validation test of unknown `apply_status`;
  - atomic `world.transaction` (`tx:consume_item` + `tx:dispel_status` + `tx:apply_status`) with full rollback check in case of shortage of the item;
  - `timers.after`, `timers.every` (several tics + self-cancellation via `timers.cancel(id)` from inside the colback,) `timers.cancel` on delayed timer and hot-reload without link leakage.
- `gothic-modkit-v2-contract`, `gothic-modkit-phase4-contract`, `gothic-mechanics-contract`, `gothic-scheduler-contract`, `gothic-placeindex-contract`, `engine-platform-link`, `engine-rpg-link`.
- **100% parity:** Mac `day30` (`2ffbfc2987d0ec49` / `05b2ec40e6a58e1d`)  24 h `dev-ubuntu` `npc-day-parity` (`5dcf93ad69210be0` / `7c700f8a7530de76`).
- `engine_layers.py` (`+0`), `debt.py`, `commit_identity.py`, `scripts/check.py run --all`.

## 4. Measurement results

### Contracts and assemblies
- `gothic-modkit-status-contract`: **PASS** (Luau `status.*` + `SimEventBus` + read-only guard +  `data/statuses.json`/`worlds.json`/`spells.json` with negative freeze-validation + atomic `tx:apply_status`/`tx:remove_status`/`tx:dispel_status` with recoil and reenterable `status.changed` + `IndexedDeadlineHeap`-timers `timers.after`/`timers.every`/`timers.cancel`, self-cancellation inside the colback and `reloadScripts`).
- `gothic-modkit-v2-contract`: **PASS** (`buildWorldFromGlb` + standalone `GameSession` + protected hooks).
- `gothic-modkit-phase4-contract`: **PASS** (sync hook mean `1096.1 ns/call`, budget `250000 ns`; 250 us watchdog cutoff `354 us`).
- `gothic-mechanics-contract`: **PASS** (`100k` NPC world / `1k` active DOT: `1.60 us/frame`).
- `gothic-scheduler-contract`: **PASS** (`1M` timers: `18.32×`  `2.29×` is less than RAM vs. faster `std::set`).
- `gothic-placeindex-contract`: **PASS** (copying `129.54×`, requests `1.96×`).
- `engine-platform-link` (`25/25 platform`), `engine-rpg-link` (`26/26 platform|rpg`): **PASS**.
- `scripts/engine_layers.py check --base origin/main`: **0 new-layer** (`2 → 2`, rogue `3 → 3`).
- `scripts/debt.py check --base origin/main`: **PASS** (`modhost.cpp` shortened by ~36 lines).
- `scripts/check.py run --all`: **21 passed** (`0.27s`).

### Simulation parity (100% byte)
- **Mac `day30`** (`NEWWORLD.ZEN`, headless lockstep):
  - `npc-day.csv`: `2ffbfc2987d0ec493e6a6d59a27dc2d46f9af08729440245a5f73a2f918553a1` (100% coincidence).
  - `npc-day-events.csv`: `05b2ec40e6a58e1d5b6c2f51eacf96c1e9c2f7d261978afeab89ab4757b4dd8b` (100% coincidence).
- **24 h `dev-ubuntu` `npc-day-parity`** (`NEWWORLD.ZEN`, Linux GCC, headless lockstep, `202 s` wall time):
  - `npc-day.csv`: `5dcf93ad69210be012774146663b8a1aa95623f1c065268e108018d669984d7d` (100% coincidence).
  - `npc-day-events.csv`: `7c700f8a7530de76c83d19bea43d147da1abbb9d41141009677bb08cb86b53fb` (100% coincidence).
