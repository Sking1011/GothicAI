# D4.  D: overhead – Native Binding, Not Shadow Simulation

Date: 2026-11-26. Status: profile of the mechanism, clarifies [D3](../2026-11-26-society-fix/README.md).  `main` `1300b74ef`, `aff787d037f0` build, city, 3638 personnel, permanent pilot (69 sleepers).

## Goal

Overcome the D architectural barrier (at the user's request): find and remove fixed overhead projections. Profile of internal `society.csv` (timers MS/frame):

| Component | ms/frame | Purpose |
|---|---:|---|
| advance (shadow-simulation Society) | **0,0004** | rollout sim — dismissively |
| eligibility (`societyHoldsRoutine`) | 0,031 | ~130 inspections/frames (blocker + visibility) |
| bridge sleep (`sleep`) | 0,046 | ~0,54 sleep/frame × ~86 µs (cell bounds, schedule, dispatch) |
| interest/deadlines (`runDeadlines`+`updateInterest`) | 0,011 | sleep-cage-passing |
| sample | 0,004 | |
| wake | 0,0004 | |
| **Totally measured** | **0,093** | |

## Conclusion

1. **The shadow simulation is not overhead** (0,0004 ms/frame:)events are rare, advance is cheap.  D3 hypothesis of "fixed overhead shadow simulation" refined — overhead grant **native-bound** (eligibility + bridge sleep interest) rather than parallel sim. Replacing sim with a lightweight scheduler would not have taken off overhead.
2. **Savings in the city are small:** 6043 o omission / 3638 frames = 1,66 pass/frame; each is a cheap long-range idle tick (cadence 30 Hz). Estimated savings of ~0,008 ms/frame — **order of magnitude less than overhead 0,093 ms**.
3. Churn: 1969 waking up/falling asleep for running (gestures wake up and put to sleep again), bridge sleep ~86 μx each. Even a radical decline in overhead (2 times → 0,045) does not cover the savings 0,008.

**The barrier is a fundamental mismatch of purpose, not an avoidable architectural error.** D euthanizes only the proven idle long-range AiFar2 (already cheap: cadence + LOD posture + hold). CPU the cities/market eat near active Full-tier NPC (~0,55 ms full-tics) that D cannot put to sleep they are in frame/interaction (visible degradation rejected by the user in N4) or active (behavior, parity). You can’t increase D savings in a city without breaking invisibility/parity; to reduce overhead by an order of magnitude - it is (impossible this is native tests and sleep).

Removing the D1–D3 barriers (cadence retention, 6 gate, event retain) reduced regression, but did not change the sign: saving << overhead. **D it is not a city/market leverage in any combination.** The only positive case is that the hero is stationary away from all NPC (valley D1: −8,5% Tics), not a game target scenario.

## Solution

Architectural barrier is investigated and measured at the level of the mechanism; overcoming D is not possible without violating invisibility/parity or negative-impact redesign. No edits are added (engine = main). Priority: **C (parallel encode, ~1,6–2,0 ms)** addresses the value that is present in each frame, does not depend on the idle pool and does not affect behavior NPC.

Artifact: `.bench/profile-city-on/society.csv` (timers), `frameprofile.csv`.