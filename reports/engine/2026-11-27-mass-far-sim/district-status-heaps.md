# Architectural step 4ATransfer of statuses through materialization `ResidentDistrict` and replacement RB-Trees of migration on `IndexedDeadlineHeap`

Date: 2026-12-03<br>
Basic committ: `4aa0cf653` (after PR #2004).

## 1. Task and context

 [`million-at-120.md`](million-at-120.md#how-should-i-live-alone-npc) requires continuity of the resident when transitioning between the native body and the background simulation `ResidentDistrict`:
> "When materialization is transmitted ID, site / floor, state of action and its clock, purpose, armor and **effects**; when leaving - change back."

Now in `ResidentDistrict`:
1. When dematerialized (`dematerializeResident` → `owner.removeNpc`), the active status of the resident in `StatusEffectSystem` is lost (`forget`),? `ResidentOverride` retain `hp`, `dead` and `inventoryDelta`.
2. Four queues of interregional transitions and migrations (`borderDue`, `transitDue`, `returnDue`, `migrationDue`) is implemented on `std::set<std::pair<Society::Time,uint32_t>>`, a red-black tree with a separate heap allocation (~48 B) for each traveling resident.

## 2. Solution and traps

1. **Accurate scrolling of statuses during absence (`StatusEffectSystem::snapshotFor` + `fastForwardAndRestore`):**
   - `snapshotFor(const Npc*, nowSimMs)` removes active statuses of one NPC per `O(k)` without bypassing the other actors;  `dematerializeResident` is retained in `ResidentOverride::statuses` + `statusSavedAtMs` (**0 byte** for pristine residents).
   - On `materializeResident` calculated `elapsedMs = nowSimMs - statusSavedAtMs`and `fastForwardAndRestore(...)` exactly (according to the rule `StatusEffectSystem` "ticking is strictly at work when `t < expiresAtMs`"):
     - calculates the number of periodic DOT/HoT tics during absence (`ticksFired`) and applies the total delta via `tickSink` (with safe clumping for long-winding hours);
     - drops out expired statuses;
     - restores remaining statuses with exact `remainingMs - elapsedMs` and the next tick phase `firstDelay + ticksFired * interval - elapsedMs`.
   - Area save upgraded to `CheckpointV9` (full backwards compatibility when read `v1–v8`; for residents without status, only a counter is written `0`).
2. ** 4 RB trees migrate to `ResidentDistrict` trees `IndexedDeadlineHeap<Society::Time, uint32_t, uint32_t>`:**
   -  `IndexedDeadlineHeap` adds zero-allocation method `forEachDue(now, limit, fn)` (bypassing the 4-ar heap with cutting off the subtrees `due > now` on the stack buffer `128` elements - `O(1)` in the absence of expired, `O(limit)` in the presence of).
   - `borderDue`, `transitDue`, `returnDue`, `migrationDue` transfer to `IndexedDeadlineHeap` with intrusive 4-byte handle to `JourneyPlan`, `TransitEntry`, `ReturnEntry`, `MigrationStream` and former deterministic tie-breaking `(due, id)`.

## 3. Acceptance criteria

- `gothic-scheduler-contract`:  `IndexedDeadlineHeap::forEachDue` (empty, without due, with limit, against the benchmark 24k fuzz).
- `gothic-mechanics-contract`:  `snapshotFor` and `fastForwardAndRestore` (partial run of mid-phase, DOT expiration in absence, `t == expiresAtMs` boundary case, permanent buff, unknown `statusId`).
- `gothic-modkit-status-contract`, `gothic-modkit-phase4-contract`, `gothic-modkit-v2-contract`, `gothic-society-core-contract`, `engine-platform-link`, `engine-rpg-link`.
- **100% parity:** Mac `day30` (`2ffbfc2987d0ec49` / `05b2ec40e6a58e1d`)  24 h `dev-ubuntu` `npc-day-parity` (`5dcf93ad69210be0` / `7c700f8a7530de76`).
- `engine_layers.py` (`+0`), `debt.py`, `commit_identity.py`, `scripts/check.py run --all`.

## 4. Measurement results

### Contracts and Verifications (Mac arm64 + Linux GCC  `dev-ubuntu`)
- `gothic-scheduler-contract`: **PASS** — including `testForEachDue()` (empty pile, early output, complete match set with `std::set` on 5 000 random records limit-keeping 16) and scale 1M timers (`15.27×` quick `2.29×` less RAM against `std::set`).
- `gothic-mechanics-contract`: **PASS** — including `testOffScreenFastForward()`:
  - partial scrolling of mid-phase (`elapsed = 2000 ms`, 2 = `-16 HP`, exact continuation of the tick exactly in `5200 ms` and expiration in `6200 ms`);
  - complete expiration in absence (`elapsed = 10000 ms`, strictly 3 tick to `expiresAtMs` = `-24 HP`, exact ordering `WorldScheduler`);
  - preservation of permanent status (`armorFlat == 12`) and soft pass of unknown `statusId`;
  - scale 100k NPC (1k active DOT × 620 frames @ 120 FPS, 9 000 tics): `apply 0.22 ms`, `1.63 us/frame`.
- `gothic-modkit-status-contract`, `gothic-modkit-v2-contract`, `engine-platform-link`, `engine-rpg-link`: **PASS**.
- `scripts/engine_layers.py check --base origin/main`: **0 new-layer** (`2 → 2`, rogue `3 → 3`).
- `scripts/debt.py check --base origin/main`: **PASS** (hot files didn't grow).
- `scripts/check.py run --all`: **21 passed**.

### Simulation parity (100% byte)
- **Mac `day30`** (`NEWWORLD.ZEN`, lockstep):
  - `npc-day.csv`: `2ffbfc2987d0ec493e6a6d59a27dc2d46f9af08729440245a5f73a2f918553a1` (100% coincidence).
  - `npc-day-events.csv`: `05b2ec40e6a58e1d5b6c2f51eacf96c1e9c2f7d261978afeab89ab4757b4dd8b` (100% coincidence).
- **24 h `dev-ubuntu` `npc-day-parity`** (`NEWWORLD.ZEN`, Linux GCC, headless lockstep, `198 s`):
  - `npc-day.csv`: `5dcf93ad69210be012774146663b8a1aa95623f1c065268e108018d669984d7d` (100% coincidence).
  - `npc-day-events.csv`: `7c700f8a7530de76c83d19bea43d147da1abbb9d41141009677bb08cb86b53fb` (100% coincidence).
