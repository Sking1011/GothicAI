#  9.2 Stage Again: self-imitation on the corrected test bench

15 october 2026, Ryzen 9 3950X. Self-imitation repeated at the test bench where lockstep coincides with
realtime tick to tick: frozen world, your generator at the arena, light Python, the beginning of the script in the
pattern. ** 9.2 protocol is worse than that BC.** The reason is that the weights of BC classes were applied to
own sample of politics. **Without them, two rounds are stronger BC**: HP +40 ± 8 score +0,105 ± 0,039
on 448 postponed duels. In realtime, the same is true: 64 duels from 64, tick to tick with lockstep.

## Protocol

It's like [first-hand 9.2](../2026-10-15-self-imitation/README.md), only the test bench has been changed:

- round 1: 2016 dueling BC with T=1 training-place seed 30000+;  2 round - new
  policy 40000+;
- selection: Best 25% wins without fallback score (Winning ±1, 0,5 × difference HP, −0,2 × duration);
- supplement: in half with BC-Change 4 epoch, AdamW 1e-4;
- evaluation: greedy (T=0) on the same deferred 448 duels (seed 90000+) and 336 short-term tasks
  (95000+).

The assessment collector matches the realtime driver gate tick in tick
([equivalence](../2026-10-15-schedule-equivalence/README.md),
[frozen-world](../2026-10-15-frozen-world/README.md)). BC recalculated at this test bench
it has 439 wins, not 444, as with the general.

The round takes about 11 minutes: collecting 2016 duels – 65–72 s (830–880 solutions / s), training
 CPU in 16 streams – about 9 minutes.

## Results on 448 Deferred Duels

| Model | Victories | Defeat | HP from 300 | Duration of victories | Dueling decisions | Account |
|---|---:|---:|---:|---:|---:|---:|
| BC | 439 | 9 | 217,5 | 14,8 s | 27,0 | 1,268 |
| Round 1, class weights (as in the 9.2) | 424 | 24 | 192,0 | 17,0 s | 31,0 | 1,146 |
| Round 2, class weights | 435 | 13 | 197,1 | 16,6 s | 29,7 | 1,209 |
| Round 1, no weights | 441 | 7 | 239,5 | 13,2 s | 24,4 | 1,322 |
| **Round 2, no weights** (`5b3e8c37…`) | **445** | **3** | **257,6** | **12,0 with** | 22,0 | **1,373** |

Paired, on the same scenarios (95% intervals):

| A → B | Only A/only B | McNemar p | ΔHP | Δ accounts |
|---|---:|---:|---:|---:|
| BC →  1 round, class weights | 22 / 7 | 0,008 | −25,5 ± 8,7 | −0,122 ± 0,059 |
| BC →  2 round, class weights | 12 / 8 | 0,50 | −20,4 ± 8,4 | −0,060 ± 0,051 |
| BC →  1 round without weights | 5 / 7 | 0,77 | +22,0 ± 7,2 | +0,053 ± 0,039 |
| **BC →  2 round without weights** | **2 / 8** | 0,11 | **+40,1 ± 7,8** | **+0,105 ± 0,039** |
| Round 1 round 2 weightless | 2 / 6 | 0,29 | +18,0 ± 6,6 | +0,051 ± 0,034 |

Distance and attack – 112 from 112 on all models, neutral block – 0 from 112, like on the other models BC.

## Why the 9.2 protocol has made policy worse

The loss function took the class weights from the normalizer BC. For teachers, this is correct: rare
errant. But self-imitation tags - own sample policies in the T=1and weight
they systematically pull her into rare activities.  1 round became more passive: 24,6% convergences vs 30,2%
 BC, 24,9% frontal strikes against 29,1%, 13,5% right streaks against 9,8%, expectations 14,8%
against 11,2%.  `--self-weighting none` counts each row once and the strings
BC weight-bearing. Politics went in the opposite direction – to a quick aggressive victory:

| Proportion of decisions | BC | Round 1, weights |  1 round without weights |  2 round without weights |
|---|---:|---:|---:|---:|
| `approach` | 30,2% | 24,6% | 33,8% | 38,2% |
| `attack_front` | 29,1% | 24,9% | 31,8% | 35,5% |
| `strafe_right` | 9,8% | 13,5% | 7,1% | 4,0% |
| `wait_200` | 11,2% | 14,8% | 11,1% | 8,5% |
| `block` | 6,1% | 6,3% | 4,9% | 4,2% |

First 9.2 the same protocol on a different schedule gave a plus in lockstepeh realtime
worse. The conclusions of that report are removed by both corrections: test bench and loss functions.

## Exploitation

The 2 round without weights has no timeouts and fallback. The longest duel is 36,2 s (BC 34,8), 95
percentyl - 18,6 s (y BC 24,5). Blocks (4,2%) and rebounds (1,3%) are smaller than BC, no
fixing up on one safe action.

## Realtime

64 delayed duels (seed 90000–90063) by a gate driver in the living world with an isolated generator,
standard BC.

| | BC |  2 round without weights |
|---|---:|---:|
| Victories | 63/64 | **64/64** |
| HP from 300 | 226,6 | **266,4** |
| Duration of victories | 14,6 s | **12,1 with** |
| Fallback / neural control | 0 / 1,0 | 0 / 1,0 |

The same 64 collector duels in lockstep coincided with realtime tick in 64 from 64, without delay and with a slug
tick-pass realtime.

## Limitations

- The difference in victory BC - while insignificant (8 against 2, p = 0,11).  HP and score are important. For victory
  you need a sample of thousands of duels.
- Opponent One: Native AI one-on-one, open arena. Duels against the Wall (`near_wall`) in the evaluation
  never entered.
- Diversity of action narrows: `strafe_left` 0,6%, `wait_300` 0%. Politics has become more direct,
  the style of "Gothic" combat should be watched on the video.
-  gate (delays, 4 NPC load) thresholds for new weights were not measured. The architecture is the same
  realtime- neural control 1,0 series and fallback 0.

## Next steps

- Third round without weights and a big score (2000+ duels) for significance in victories.
- Video fights in the test environment: evaluate the style.
- To advance the weights, complete gate procedure in realtime, including `near_wall` and load.

Weights on Ryzen: `~/gothic-ai/body/rl/v2-r2u-train/best.pt` (`5b3e8c37…`), rounds —
`v2-{r1,r2,r1u,r2u}-train`. Evaluations — `v2-eval-*`, `v2-tasks-*`. Realtime —
`rt-duels-v2/r2u` and `compare-bc-r2u.json`. Comparison —
[`scripts/body_rl_compare.py`](../../../scripts/body_rl_compare.py).
