#  9.3 stage: first run of recurrent PPO with self-play

16 october 2026, dev-ubuntu (collection, training, assessment, video). Ryzen busy all day
session. PPO started with R3m scales and trained against a mixture of opponents: native AI and pool
own-proof. Half the duels were against the wall. New weights – P30 (`edcb77c3…`, 30 iteration).

**Outcome. P30 more than any previous model.** On 2048 fresh duels against native AI
P30 he has not lost a single one in the open arena or against the wall. HP at the end of the battle, 294,5 and 281,4  300
(R3m — 265,4 and 270,5), without a single missed stroke 1814 and 1392 duels from 2048 (R3m — 965 and QQ
1000). Against R3m and R3u P30 wins 2047 duels from 2048 in each pair, in both roles.
R3m vs. R3u — 999 of 2048. On the delayed opponent (MLP-baseline stage 7, in the pool it is not
) 20 iteration wins 246 from 256, R3m — 160.

Later that day, P30 underwent realtime testing and the full gate Ryzen procedure: all thresholds,
128 from 128 duel realtime ([report](../2026-10-16-gate-r3m-p30/README.md)).  P30 style at the same time
then he went to the side after the missed blow (below).

## What was built

- **Network-controlled adversary.** Arena option `opponent_owned` (`BodyArena::Config::opponentOwned`,
   runner)reset field: in duel, both fighters belong to body authority, native `ZS_ATTACK` does not
  put. Loss of control ends an episode just like loss of control primary.
  Arena status reports `opponent_owned`, `bodyreplay` repeats commands of both fighters.
- **The collector** ([`body_rl_collect.py`](../../../scripts/body_rl_collect.py)): `--opponent` (pool
  frozen scales, the enemy has its runtime and its sampling), `--native-share`,
  `--wall-share` (geometry for each episode), `--learner-seat`. Each line of the student keeps
  game time and HP of both fighters, solution - log probability sampled action.
  The normal duels have not changed: 64 from 64 open and 64 from 64 on the wall matched the previous records.
- **PPO** ([`body_rl_ppo.py`](../../../scripts/body_rl_ppo.py)). The award spreads the 9.2 score by
  half change in HP difference between solutions, ±1 for outcome and speed premium
  victory. The amount of awards equals the count of the episode. GAE considered by decisions at a discount for a second
  (γ = 0,99/s, λ = 0,95). The actor goes through all the periodic lines, as in runtime, and loss stands for
  decision-only. The rest: clipping 0,2, entropy 0,003, KL penalty to 0,02  BC. Critic — MLP
  on the basis of the decision and the state of the actor's GRU without (a gradient in the actor).
- **Checking before updating.** The recalculated log probabilities of the parent must match the recorded
  assembly-wise. All of them 40 iterations of maximum divergence 8,9·10⁻⁶, attitude no-upgrade 1.
- **Cycle and evaluation**: [`body-rl-ppo-loop.sh`](../../../scripts/body-rl-ppo-loop.sh) (collection,
  pool shot of each 5 iteration, score each 5 iteration),
  [`body-rl-ppo-eval.sh`](../../../scripts/body-rl-ppo-eval.sh) (2048 + 2048 + shorthand +
  duels against rivals in both roles), [`body_rl_ppo_report.py`](../../../scripts/body_rl_ppo_report.py),
  dueling rival [`body_rl_compare.py`](../../../scripts/body_rl_compare.py).

## The role of the two networks in the duel is unequal

The engine launches the team in its NPC tick, and the opponent ticks earlier primary. If both decide on
one tick, the enemy strikes manage to start and closes the mask primary. Then team up primary
cancelled (`mask_changed_before_start`in 80 duels 170 cancellation primary and none
counter-fighter). R3m against itself in a greedy choice wins 138 from 320 as primary and
182 from 320 as an opponent. The order of sending commands has nothing to do with it: with the reverse order everything 320
episodes identical. Against native AI, it has always been so, networks learned in this role.

Therefore, in self-play, the role of the learning network is chosen randomly (`--learner-seat random`), and the result is,
HP and the bill is counted on her side. R3m against himself with a random role - 156 from 320.
The evaluation against the opponents is carried out in both roles on one seed.

## Run

- Start: R3m (`af012975…`), KL standard — BC gate v16 (`e9a605…`). Pool: R3m, R3u, R2u, BC, then
  iteration 5, 10, …, 40. The Pool Opponent Samples at the T = 1.
- Iteration: 1024 duels in T = 1 (seed 200000+). Half against native AI, half against pool,
  half-way. The first two iterations teach only criticism.
- Speed of learning 3·10⁻⁵ iteratively 3–5then 10⁻⁴. At a lower approx KL, the 0,002
  for iteration, with a larger 0,003–0,006 (0,02 limiter did not work).
- 40 iterations in 73 minutes on 10 workers 40 960 duels, 826 765 solutions. The collection took 32 minutes,
  update — 33.

Assessment during training: greedy, delayed seed 110000+, over 256 duels. Iteration curve —
in [`iterations.json`](iterations.json).

| Iteration | Pool at T=1 | KL to BC | Open arena, HP | The wall, HP | Against R3m |
|---:|---:|---:|---:|---:|---:|
| R3m | — | 0,29 | 266,5 | 271,0 | 117/256 |
| 5 | 57% | 0,34 | 269,2 | 275,5 | 128/256 |
| 10 | 68% | 0,37 | 276,5 | 278,0 | 183/256 |
| 15 | 74% | 0,44 | 281,9 | 280,7 | 195/256 |
| 20 | 86% | 0,53 | 286,3 | 280,8 | 256/256 |
| 25 | 86% | 0,57 | 286,3 | 284,7 | 256/256 |
| **30** | 87% | 0,68 | **294,8** | **283,5** | 256/256 |
| 35 | 92% | 0,82 | 295,1 | 264,5 | 256/256 |
| 40 | 90% | 0,83 | 294,6 | 268,8 (1 defeat) | 256/256 |

After the 30 iteration, the game against the wall deteriorated. The network began to wait there more often and beat on the side, that is
apply tactics learned against their versions against native AI. There were heavy duels with
HP 14–20 one defeat. KL  BC increased to 0,8–0,9: 0,02 penalty does not hold it.
Candidate - P30, the best in qualifying seed. The final score below goes to others seed.

## Final evaluation P30

Greedy, fresh seed: 2048 duels 100000–102047 (like the 9.2 rounds), against rivals — 1024
seed 120000+ every role. None of these sets overlap with training and selection.

| | BC | R3u | R3m | P30 |
|---|---:|---:|---:|---:|
| **Open arena**: victory | 2008 | 2045 | 2042 | **2048** |
| — HP from 300 | 218,2 | 270,8 | 265,4 | **294,5** |
| — damageless | 78 | 1132 | 965 | **1814** |
| — win-win | 15,3 s | 11,5 s | 11,5 s | **9,7 with** |
| — most duel | 47,2 s | 30,4 s | 37,9 s | 24,2 s |
| **The wall**: victory | 1990 | 2043 | 2045 | **2048** |
| — HP from 300 | 253,7 | 267,7 | 270,5 | **281,4** |
| — damageless | 771 | 970 | 1000 | **1392** |
| — cliffs in appearance / limit | 22 / 0 | 3 / 1 | 2 / 0 | 0 / 0 |
| — most duel | 39,0 s | 60,0 s | 36,4 s | 24,1 s |
|  112 short tasks: distance · attack · neutral block | 112 · 112 · 0 | 112 · 112 · 0 | 112 · 112 · 0 | 112 · 112 · 0 |

Couples, 95% intervals: R3m → P30 in the open arena 0 / 6 (p = 0,031), **+29,1 ± 2,2 HP**; wall
0 / 3, **+10,9 ± 2,0 HP**. R3u → P30: 0 / 3 and +23,7 ± 2,0 HP, 0 / 5 and +13,7 ± 2,1 HP.

Duels vs. rivals (by 1024 seed in each role):

| | P30 primary | P30 counter-fighter | R3m primary | R3m counter-fighter |
|---|---:|---:|---:|---:|
| against R3m | 1024 (HP 283) | 1023 (HP 287) | — | — |
| against R3u | 1023 (HP 279) | 1024 (HP 284) | 382 | 617 |

## Style

Proportion of decisions:

| | Convergence | Front-end impact | Side impacts | Strayf | Block | Waiting |
|---|---:|---:|---:|---:|---:|---:|
| R3m, open-area | 40,4% | 37,1% | 4,0% | 3,7% | 3,5% | 6,9% |
| P30, open-area | 47,0% | 38,5% | 7,8% | 0,0% | 0,1% | 5,9% |
| R3m wall | 41,9% | 45,0% | 1,4% | 1,3% | 1,7% | 5,9% |
| P30 wall | 45,0% | 42,2% | 6,8% | 0,8% | 0,0% | 4,1% |
| P30 against R3m (primary) | 40,6% | 0,6% | 46,7% | 0,4% | 0,3% | 6,5% |

Against native AI P30 plays the same bundle of "convergence – strike from the front" as R3m, but more precisely. Almost
streiff-free and block-free: Native AI strikes interrupt only 1,5% of its attacks in the open arena (R3m —
3,6%). The tactics are different against their versions: side kicks (`attack_left`/`attack_right`) and turns
(against R3u as the opponent of the turns 19,5%). The type of enemy the network probably recognizes by his
memory-behavior GRU.

After a missed kick ([`body_rl_after_hit.py`](../../../scripts/body_rl_after_hit.py), 512 duels
geometry, seed 100000–100511):

| | Strikes interrupted by the enemy | Missed strikes | Streif after impact | Convergence | Hit right away | The next blow is interrupted again |
|---|---:|---:|---:|---:|---:|---:|
| R3m wall | 6,7% | 354 | 21% | 27% | 25% | 15% |
| P30 wall | **5,2%** | 213 | **0%** | 54% | 36% | **10%** |
| R3m, open-area | 3,6% | 381 | 49% | 10% | 1% | 18% |
| P30, open-area | **1,5%** | 65 | 0% | 88% | 6% | **2%** |

Sideways care that brought back R3m round, P30 gone. He does not need it: P30 is less likely to get hit
after the impact immediately comes back together, and the next blow is interrupted less often than any previous one
model. There are no visible or stuck walls. But the behavior is more uniform than the BC,
 KL to BC has grown from 0,29 to 0,68 – this is an occasion to watch the video and think about the strength of the penalty.

## Video

Repeated recordings (`bodyreplay`) as in 9.2. Self-play  `bodyreplay` duel is now being repeated
whole: teams of both fighters, in order of reception. All three replays coincided with the tick-to-tick recording
(`body_schedule_equivalence.py`:  primary, all observations,)finals, self-play matched and
51 counter-mand.

- The duel against the 90006, R3m and P30 wall is next to P30 wins for 11,4 with no damage, R3m wins for 16,9 with no damage
  160 HP (R3u slain, [analysis](../2026-10-16-wall-duel/README.md)).
- Self-play  120009, P30 (yellow dot) vs. R3m, on two sides: P30 hits sideways and
  wins with 154 HP over 12,8 s

Files on dev-ubuntu: `~/gothic-ai/body-video/out/wall-90006-r3m-p30.mp4`, `out/sp-120009-p30-r3m.mp4`.

## Conclusions

- Recurrent PPO  self-play works: in 73 minutes on dev-ubuntu, the network went far from the ceiling
  self-imitation. Against native AI defeats no, against the previous versions almost no.
- The role of the two networks in the duel is unequal due to the order of tics NPC. Self-play scoring
  rivals must alternate roles.
- Long run worsens the game against the wall: after the 30 iteration, KL to BC grows and tactics against the wall
  the version is being converted to native AI. Selection of weights during training is mandatory.
  Next run – stronger KL penalty or selection on the wall.
- Realtime- gate test and procedure passed ([report](../2026-10-16-gate-r3m-p30/README.md)).
  17 in October, the user made P30 a working model of the phase of the phase phase 9.

Data: dev-ubuntu `~/gothic-ai/body-video/ppo/` (`run1/iter-*`, `final`, `final-r3m`, `j-*-p30`,
`sym-*`, `mlp-*`), `rec-wall/p30`, `rec-sp/p30-r3m`, `film-wall/p30-a`, `film-sp/`.
