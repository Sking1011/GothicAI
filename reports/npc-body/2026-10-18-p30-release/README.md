# P30 in the live game: release-report of the first version

18 october 2026. This is the 4 step of 10 [plan](../../../docs/npc-body-control-plan.md): all evidence that
the P30 combat model can be kept on in a regular game, plus what it doesn't yet know.

**Outcome.** P30 is turned on by default and leads a close battle of people with one-handed weapons against the hero and
companion. Model passed gate and 2048 duels, solutions in realtime coincide with lockstep, service
 Ryzen keeps the delay under load. The user played two live fights in the second P30 led to the
thug. Review: "The fight as a whole looks alive and interesting". Found in live game glitches
corrected: Companion Target ([#186](https://github.com/kaifaty/GothicAI/pull/186)) and Hanging
game ([#231](https://github.com/kaifaty/GothicAI/pull/231)). Any failure gives battle to native AI
game.

## Model

- **P30** (`edcb77c3…`) — 30-I am an iteration of the first PPO run with self-play started from R3m
  ([report](../2026-10-16-ppo/README.md)).
  - Network: GRU-256, 184 sign at input, 12 combat primitives at output, about 477 thousand parameters.
  - One-step time on CPU: ~1,2 ms.
  - The working model with 17 october `~/gothic-ai/body/models/working` → `p30` on Ryzen and dev-ubuntu.
- **Force, lockstep, 2048 fresh duels against native AI:**
  - open arena 2048 victory 2048average 294,5 HP from 300;
  - on the wall: 2048 of 2048, 281,4 HP;
  -  R3m and R3u — 2047 from 2048 in every place.
  - BC-the gate v16 model lost 40 duels on the same sids 2048.

## Gate and realtime

| Verification | Outcome | Report |
|---|---|---|
| Gate v16,  v4 run (before merging with the Jolt) | doorstep; screening 20/20, HP 280 (BC — 232) | [gate R3m and P30](../2026-10-16-gate-r3m-p30/README.md) |
| 64 + 64 duels realtime | 64/64 open (294 HP), 64/64 at the wall (282 HP); lockstep = realtime in 127/128 | there |
| Post-merger engine Jolt, lockstep | 2048/2048 open (294,7 HP), 2048/2048 at the wall (284,1 HP) | plan, section 9.3 |
| Rechecking on the new engine |  realtime = lockstep solutions, outcomes 128/128; but step runner +4,6 ms | [check-up](../2026-10-17-merged-engine-recheck/README.md) |
| Gate v5 (new-engine) | all thresholds except 4 NPC: 0,918 load at threshold 0,95 | there |
| Jolt bottom x86-64-v3, gate v6 | **doorstep**, load 4 NPC — 0,985;  2 teams' failures 2188 | [step-figure](../2026-10-18-runner-step-jolt/README.md) |

## Service and the way to play

- **Service.** `gothic-body serve-net` on Ryzen, cores 0–1 (`CPUAffinity=0 1 16 17`), linger
  enabled. dev-ubuntu — hand-back.
  - The server to Mac only forwards engine observations and model solutions.
  - Address - `body_url` in launcher.
- **Load run, 10 minutes, 4 stream with Mac** ([report](../2026-10-18-p30-service-load/README.md)).
  - Ryzen  lockstep full collection: p50/p95/p99 — 4,2/9,1/17,3 ms, no response older than 100 ms.
  - dev-ubuntu under real CI: p99 134 ms. So the main host — Ryzen.
- **Single fight:** p95  3,3–5,8 ms.

## E2e on Ryzen

| Scenario | Runs | Decisions | fallback | Outcome |
|---|---|---|---|---|
| `neural` — opportunist ([#170](https://github.com/kaifaty/GothicAI/pull/170)) | 3 green, then green after each edit | 17–256 | 0 | `hero_down`, body returned for 0,4–1,2 s |
| `neural-companion` — sword-shooter ([#186](https://github.com/kaifaty/GothicAI/pull/186)) | 3 green, then after the green, then after the | 16–74 | 0 | `target_down`, body |
| both after the slugs ([#231](https://github.com/kaifaty/GothicAI/pull/231)) | one-on-one | 65 and 63 | 0 | staffed |

## Live game on Mac

** 1 fight, at Cavalorne's hut, morning.**
- The bandits fought Cavalorne, not a hero. The pilot took only a fight with the hero:
  70 rejection `target_not_hero`.
- P30 he made one decision, the rest was led by his native AI.
- The user praised the fight, but it was mostly not P30. Lesson: Before the conclusions look log
  pilot (`~/Library/Logs/GothicAI/<сессия>/server.log`, lines `neural-body end`).
- Correction: [#186](https://github.com/kaifaty/GothicAI/pull/186) – companion may be the target
  hero.

** 2 fight, ibid., evening.**
- P30 three times took the bandit who fought with the hero: 15 decisions, about 18 with the control of the model.
- Two seizures broke through 3–7 with cause `observation_too_old`. Load average Mac time
  the game was 265–338 because of other people's tasks. The game hung, after the jerk of the frame came a pack of lines,
  and the older one was older than 100 ms game time. The pilot broke off the fight on the first line of this.
- User review: the fight looks lively and interesting.
- Correction: [#231](https://github.com/kaifaty/GothicAI/pull/231). The lines of the pack go to P30 only
  in memory, fresh acting. The old solitary line fights never stop.

## Known limitations

- **Leading P30.** Only People with Single-Handed Weapons in Home Combat (`ZS_ATTACK`) vs. Hero
  or his companion. Two-handed weapons, bows, magicians, monsters and companions themselves are the native AI.
- **One NPC at a time.** The other attackers in the same fight fight on scripts. Four
  step-by-step 5.
- **Change of purpose.** The pilot releases the body and 2 c can take it back, with a clear memory. In this
  seconds fight is native AI.
- **Narrow style.** P30 wins one loop Come up "→ attack from the front". Finks, waste and
  circumvention hardly ever occurs. After PPO lost the bounce sideways against the wall, but P30 less likely to get hits.
- **Network.** Without Ryzen, with an unavailable address or a service failure, the fight remains native: the pilot does not have a pilot
  start or return the body at a safe border.
- **The load Mac.**  load average in hundreds of games hangs. After #231 the pilot's going through it, but
  during the suspension, P30 commands do not go.
- **Release gate no 100 -based seats made.** Total release gate plan (100 paired per per
   95 % intervals are) replaced by 2048 duels of two geometries and gate v6. New scenarios
  (several opponents, obstacles, the) following stages.

## Next steps

Step 5 stage 10:
- four NPC immediately;
- the Talk "→ Threat → Fight → Return";
- half-hour run of the full world on Ryzen under load.
