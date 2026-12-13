#  9.2 Stage: Selection of the Best Runs (filtered self-imitation)

15 october 2026, Ryzen 9 3950X. Two rounds: collect episodes of current policy with
the best of them are the best of them, and they are the best of them
BC-data.  ** significantly stronger than BC in duels with native AI without loss on others
task**. The weights are on Ryzen (`~/gothic-ai/body/rl/round{1,2}-train/best.pt`), in
repository not included.

## Design

- **The collector** [`scripts/body_rl_collect.py`](../../../scripts/body_rl_collect.py): 14 workshops
  each of its runner (`--fork-reset`, 9.1 learning flags) and CPU-runtime in one stream.
  The memory of the policy is updated at each periodic observation, just as in the evaluation.
  At the moment of decision, the action is sampled from runtime logs with temperature (T=0 —
  argmax evaluation) among actions permitted by both the mask of the model and the mask of the engine.
  Speed: about 100 decisions/s and 190 episodes/min.
- **Episode count:**  +1 victory/ −1 defeat, plus 0,5 × (his HP − HP)
  the shortest time is 0,2 × the longest time (faster is better).
- **Continuing education** [`scripts/body_rl_selfimitate.py`](../../../scripts/body_rl_selfimitate.py):
  from the parent scales on the best 25% wins without fallback (504 of the 2016); marker —
  self-sampled actions in real-world solutions. Half with BC-chunks
  (598 train) same class weight loss, AdamW 1e-4, 4 era. Validation BC
  (78 CHANKS) watches over the teacher's forgetting.
- Training in training seed (30000+, 40000+). Evaluation is greedy (T=0) on deferred
  seed: 448  90000 and 336 duels with short-term problems 95000; the models are compared on the same and
  same-scenario.

## Results on Deferred Duels (448, native AI – opponent)

| Model | Victories | Defeat | HP end-of-life 300 | Duration | Account |
|---|---:|---:|---:|---:|---:|
| BC (gate v16) | 431 | 17 | 216,3 | 17,0 s | 1,225 |
| Round 1 (`c3dafa00…`) | 442 | 6 | 219,9 | 16,2 s | 1,282 |
| **Round 2** (`fc6de05e…`) | **442** | **6** | **228,2** | **14,7 with** | **1,301** |

Comparisons of the same scenarios (95% intervals):

| | Only A won/only B | McNemar p | Δ invoice | Δ HP | Δ duration |
|---|---:|---:|---:|---:|---:|
| BC → round-trip 1 | 5 / 16 | 0,027 | +0,058 [0,006; 0,109] | +3,6 ± 8,3 | −0,80 ± 0,63 s |
| BC → round-trip 2 | 6 / 17 | 0,035 | +0,076 [0,022; 0,131] | +11,9 ± 8,9 | −2,34 ± 0,61 s |
| Round 1 round 2 | 5 / 5 | 1,0 | +0,019 [−0,019; 0,056] | +8,3 ± 7,2 | −1,54 ± 0,50 s |

Three times less than after the first round; the second adds health and speed.
Politics has become more aggressive: frontal strikes 23% → 31%, approaches 27% → 31%, less
streaks and expectations; dueling 31,8 → 26,3.

**No sign of exploits:** no timeout, the longest duel 41 s (ooh BC 47 s),
the block is not spammy (5,6%), rebounds are less (1,9%), fallback — 0.

## Other tasks (336, by 112)

| Model | Distance | Attack | Neutral block |
|---|---:|---:|---:|
| BC | 112/112 | 112/112 | 0/112 |
| Round 1 | 112/112 | 112/112 | 0/112 |
| Round 2 | 112/112 | 112/112 | 0/112 |

Neutral block (the enemy hits from the rack without preparation) GRU did not solve before
(failure v6). In gate, the block is checked by the prepared reaction, where GRU
cope. No regression. The first count mistakenly counted the murder in the block
counter-fighter; the collector is corrected, the figures above - by `task_success`.

## Limitations

- **Realtime-checking the winnings did not confirm** ([report](../2026-10-15-stage9-realtime/README.md)).
  On the same delayed duels in realtime, 2 round is weaker than BC: 59 wins vs 64. The collector
  started on a tick later realtime and sent TTL 1000 ms instead 100. With the amended schedule on
   448 duels: BC 444, 1 — 442 round, round 2 — 426
  ([report](../2026-10-15-schedule-equivalence/README.md)). The second reason is the weight of classes in the function
  loss on their own samples; without them, two rounds are stronger BC
  ([rectification](../2026-10-15-self-imitation-v2/README.md)).
- The enemy is the same: native AI in a one-on-one duel. Self-play, several
  enemies and monsters, in 9.3.
- Fights not yet seen in the test environment video.
- There is no penalty for style in the bill: aggression has grown, and it is worth assessing with your eyes.
