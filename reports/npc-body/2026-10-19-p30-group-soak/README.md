# P30: half-hour

**The result is `done`, 19 October 2026 .** Run `soak5-p30` on Ryzen,
`edc32749` after merge `main` with #279, #280, #286, #287 and #288. All 10 checks have been completed.
Duration **1823,6 with**: the usual world of the new game, `LLM=fake`, 30 FPS, hero and swordsman companion.
Waves of 3–4 bandits alternated at Cavalorne and under the tower; world is not frozen.

Total 21 Wave and 71 fight with lease, up to four at once. Hero killed 15 times;
17  15 after death and two scheduled in the middle of battle. Three waves are over
normal care after 75 s Short 21 wave tested fresh lease/reset after
last-minute; this is why the measurement is longer than 30 minutes. Companion didn't die.

[Outcome of the script, gzip](full-result.json.gz), [full-fledged JSONL, gzip](full.jsonl.gz),
[71 combat: Teams, rejections, goals, delays and stagnation](fights.csv).
The lines are numbered in the unpacked JSONL; final — **1011**.

## Thresholds

| Verification | Threshold | It worked | Outcome |
|---|---|---|---|
| Failures, fallback, politics timeouts, orphans release | 0 | All right 0 | done |
| Capture suitable attackers in a free place | ≥95% | **71/73 = 97,26%** | done |
| Accepted teams/decisions | ≥95% | **6800/6909 = 98,42%** | done |
| Release post-fight | ≤2 s; without lease and `body` without lease | **71/71**, maximum **0,506 with**, residual owners 0 | done |
| RSS playing games in the last 20 minutes | Controlling 182,8 + 10% = **201,08 MiB** | **26,55 MiB/loading** | done |
| RSS servers in the last 20 minutes | Growth ≤5% | **+1,74%** | done |
| Service p95 / p99 | Both ≤20 ms | **5,08 / 6,06 ms**, 58 828 challenge `step` | done |
| Server log | 0 tracing and bridge errors | 0 | done |
| Downloads, fresh lease and reset | All checks | **17/17**, fresh-check **67/67** | done |
| Talking between waves | Response received | **21/21** | done |

Eight single poll timeouts were tolerable; `accept_wait_timeouts` and
`setup_timeouts` — 0. `finish_deadline`, late release and `release_orphan_timeout` — 0.

## Memory and active fights

![RSS games and servers for the entire run](rss.png)

![Active combat and lease for the entire run](active.png)

Gray lines - downloads, green background - window RSS **625,360–1823,529 with**
(line **353 → 1010**). Game: **1307,73 → 1573,20 MiB**, +20,30%; growth
265,47 MIB/ 10 downloads = **26,55 MiB/loading**. Server: **242,02 → 246,22 MiB**.
Graphs use 229 counts before recording the result; `active_count` observation
and awaiting capture. Maximum lease — 4.

Controlling **182,8 MiB/loading** taken `soak2-control` without P30, **up to #280**.
This is a historical database left by the 19 user decision of October with the security clearance 10%.
Previous Threshold "of 5% in 20 Minutes" Removed; it's saved for the server.

## End of battle and capture

| The endgame | S lease | Without lease: Observation and Applications |
|---|---:|---:|
| `loading` | 40 | 3 |
| `hero_down` | 13 | 0 |
| `npc_unavailable` | 12 | 4 |
| `native_restored` | 3 | 0 |
| `target_lost` | 2 | 21 |
| `npc_down` | 1 | 0 |
| `acquire_exhausted` | 0 | 18 |
| `attached` | 0 | 17 |
| **Totally** | **71** | **63** |

Two passes remained in the denominator 73. Both are in the short 21 wave,
A window of the appropriate **0,631 with** state, then the hero went beyond the reach of the.

| NPC | Reason for the omission | Line JSONL |
|---|---|---:|
| `BANDIT_1` | `body acquire cancelled: target_invalid`; yet another `target_invalid` | 1003 |
| `BANDIT_3` | `native_queue_busy` | 1005 |

`BANDIT_N` shortened `DIR_NPC_SOAK_BANDIT_N`. More 10 candidates - Cavalorne,
assaulting an outsider: all excluded as `target_not_allowed`, not included in the denominator
(line 49, 152, 247, 349, 445, 540, 638, 741, 835, 932).

Team rejections: `masked` 31, `target_invalid` 30, `locked` 28, `not_owned` 2,
`TimeoutError` 1. For 17 solutions there is no separate reason in the summary;
all 109 unaccepted decisions are saved in the denominator 6909.

## Stagnation and outcomes

`stall_broken` — **19**, one in 19 battles: the hero hit after **15,01–15,21 with**
no-goal. Total 28 intervals without damage: **16,01–56,00 with**, sum **741,38 with**.
 52 has 0, 10 has one, and 9 has two. `wait_200` — **5162/6909 = 74,71%** decision-making.
The details of each fight are in CSV.

More 60 with 19 fights lasting; **13 drop off**:

| Wave/target | Fighting | Duration, with |
|---|---:|---:|
| 2 / companion | 1 | 63,50 |
| 10 / companion | 1 | 69,15 |
| 12 / hero | 4 | 73,79–74,71 |
| 16 / hero | 3 | 74,61–75,24 |
| 18 / hero | 4 | 73,79–74,71 |

The fall of one target is counted for all its battles in the same world and wave: a separate fight
could have ended up loading without having time to record the fall. Both features are retained in CSV.
The outcome is counted once per target, at the peak of simultaneous lease:

| Target attackers | Goal | Meeting | Target fell | The rest of the wave outcomes |
|---|---|---:|---:|---|
| 3 | Hero | 20 | 15 | 2 scheduled downloads, 3 care |
| 1 | Companion | 10 | 0 | 7 downloads, 3 care |
| 1 | Hero, short check | 1 | 0 | Duration of care |

The goals are different: the hero is passive, the companion hits itself; outcomes are influenced by the living world.
[Video of the first wave](wave.mp4) — fragment **25 with**, 480×270, H.264, **389 217 byte**.
Staff bench recording without sound, cropped and compressed from `soak5-p30/soak-wave.mp4`.

## What they found on the way

- Return of the body and stop of movement: [#253](https://github.com/kaifaty/GothicAI/pull/253);
  return of NPC after the hero's departure: [#279](https://github.com/kaifaty/GothicAI/pull/279).
- Single poll timeout no longer completes fight: [#259](https://github.com/kaifaty/GothicAI/pull/259).
- RSS  P30: glibc held free memory after the world loaded.
  `malloc_trim` — [#280](https://github.com/kaifaty/GothicAI/pull/280),
  plateau confirmation on 24 downloads — [#288](https://github.com/kaifaty/GothicAI/pull/288).
- Slow initialization and indefinite capture: processing and recovery in
  [#286](https://github.com/kaifaty/GothicAI/pull/286).
- `stale_observation`  30 FPS: the order of sending/receiving the command is corrected in
  [#287](https://github.com/kaifaty/GothicAI/pull/287).
- In the scenario corrected the death of the companion, the change of weapons without resetting the common subscription,
  load check race, capture accounting by completed summary and exclusion of inappropriate goals.
- After the review, terminal `acceptance_timeout` was added to the failure threshold (also through the
  `end_trigger`), video recording saved when hitting the common Ryzen cache without local build.
  In the reception archive of such ends and `accept_wait_timeouts` is not; the original data did not change.

Previous short and complete attempts have been used to correct these problems; reception
above are taken only from `soak5-p30`. There were no new runs in this process.
Step 5 accepted. Live battle at Cavalorne (6 step) remains open.
