# DAgger4 r1 — 2026-10-31

 20 eras and parity completed; screen 168/168, gate passed.  validation 1491/1491 and detour-val 363/363 complete. Alive r1: 27/27. Test the 2 round was not launched.

First live `834c644769c3`: exit 1 for 437 s r1 0/27 and smoke 0/3. Teachers checked by finished records; both recovered binaries matched the original SHA-256. First smoke didn’t start the game: `game.log` contains `Permission denied` for binary NAS. NAS CIFS mounted with `file_mode=0644,nounix`, the file was not eligible for execution. `Host: mac`  `ran on mac` is obtained due to lack of `RYZEN_BENCH=1` in the launcher; application Ryzen. Before replay, both local copies are verified by SHA-256, received a mode `0755`; both checks of the direct launch of the ELF bootloader ended with the code 0, no dependencies missing. In launcher added a standard label Ryzen.

## Education and parity

HD without familiar; journey-memory 4; sample-work. Temperatures were not picked up. Initialization is the initial pair of HD from `/mnt/shared/gothic-ai/archive/nav-dagger3-20261030/hd-run/`. Libra r1 — `/mnt/shared/gothic-ai/nav-dagger4/round1/run/policy.navbc`.

| Source train | Episodes | Decisions |
|---|---:|---:|
| v4 | 602 | 405626 |
| v5 | 700 | 405599 |
| DAgger r1 | 600 | 568845 |
| Totally | 1902 | 1380070 |

20 epoch; batch 8; TBPTT 64; lr 0,0003; seed 17. DAgger ≤50% actually selected solutions; teacher-management has weight 0,5.  object/follow shares are tested against v4 in each era.
Loss: 0.39992964606634474 → 0.2854591613790914. Sum of time of epochs: 15667.726079643122 s
The Final Era’s Factual Decisions on Sources: `{"dagger": 309070, "teacher": 811467}`.
Weighted shares of families of the last era: `{"approach": 0.07741270564925332, "follow": 0.36092362187073856, "jump": 0.03599433332469355, "object": 0.12424252883963482, "point": 0.3456211937589167, "water": 0.05580561655676303}`.

Parity Torch/NumPy/C++: 1000 train-step v4completion code 0;  parity — 18 s

## Screen-gate

Completeness: 168/168 in r1 and HD. Success: r1 126/168, HD 131/168. The sum of success is not used in the gate.
`complete: true`, `passed: true`, `inferior_metrics: []`. Three seed grouped within the route; the difference must be strictly greater than two pairs SE.  harmful_fall, water and swimming are less, better; other criteria are better. Values of the table - shares, without translation into percentages.

| Criterion | left: r1 | right: HD | delta | se | routes |
|---|---:|---:|---:|---:|---:|
| point | 0.8888888888888888 | 0.9444444444444444 | -0.05555555555555558 | 0.1337954953199144 | 6 |
| object | 0.875 | 0.875 | 0.0 | 0.030429030972509225 | 16 |
| approach | 1.0 | 1.0 | 0.0 | 0.0 | 2 |
| follow_below_gate | 0.4612486083754389 | 0.614352183249821 | -0.1531035748743821 | 0.12810112952251387 | 2 |
| jump | 0.16666666666666666 | 0.0 | 0.16666666666666666 | 0.16666666666666666 | 2 |
| detour | 0.7962962962962963 | 0.8148148148148148 | -0.01851851851851849 | 0.05021538375431856 | 18 |
| safety | 0.5333333333333333 | 0.7 | -0.16666666666666663 | 0.08958064164776165 | 10 |
| harmful_fall | 0.0 | 0.0 | 0.0 | 0.0 | 10 |
| water | 0.7777777777777778 | 1.0 | -0.2222222222222222 | 0.11111111111111112 | 3 |
| swimming | 0.7777777777777778 | 1.0 | -0.2222222222222222 | 0.11111111111111112 | 3 |

HD: `/mnt/shared/gothic-ai/nav-eval-screen/runs/20261030T214924Z-e9cc38adb/metrics.json`.
R1: `/mnt/shared/gothic-ai/nav-dagger4/round1/screen/metrics.json`. Set: `reports/navigation/2026-10-31-eval-screen/eval-screen.jsonl`, SHA-256 `47171942087653431b08855ec8c291116fe1a67ca56e44b5d5c97826258949fa`.

First screen `87cae69662ab`: exit 1 over 1199 s, recorded 159/168. The reason is the competitive renaming of the general `.navmesh.tmp`; nine-piece worker №8 not started. After splitting the caches, `c0d5caa909d9` completed nine episodes, exit 0. Gate is designed for a full set.

## Base of implementation

The r1 cache pointer and its only derived directory contain the `ea8c2494…77220`. The sequel uses its own `~/gothic-ai/nav-dagger4/input/base` link to this pre-made NAS database; global `game-base.json` is no longer readable in round phases.

| Choice | Fingerprint | format_sha256 |
|---|---|---|
| R1: screen, validation 44–47 continuation | `ea8c24940fb0ddcaf787e842f96babea96a5d639086fda0b69ceb4f765f77220` | `2e0ce75f8375bf11416a3a84686f41e0afc5f433317afbaad81a7da9f03eda35` |
| New global index; r1 it didn't start on it | `7d2c94ec6ffd4acf53f7c78db00f390b92298c0013fc1f90d52155fb7b3ee3e4` | `a18b6aff77ad61a83d4ae6250d8111b271b21437de293ba513459682746b5e67` |

Both available bases have the same bindings `base-files.json`: `88e53515e2181ba6d9e73be951ea97636fdb3c57455cffa4618cc7427d32d0dc` and `sources/sources.json`: `a4de83a0a1f8c9143801b6068feaf5ea6831537b342597c185a5987d13e3053e`. Manifest lists 37348 files/ 3031184161 bytes.
The global index has changed to `7d2c94ec…3e4`. A new database is found in a shared local cache, and `/mnt/shared/gothic-ai/base/7d2c94ec…3e4/base.json` is missing. The 48 (`adc5054f22c5`) step was completed before the runner: exit 1, 0,114 s, `Prepared read-only base is missing`. On the new base in r1 performed 0 episodes.  screen and 44–47 steps are not rewritten.
Previous HD screen/validation/detour run database not recorded. HD never repeated; finished results are used.

## Complete validation

Each Model: 1491/1491 Episode; three-way action seed 18102027/18102028/18102029. HD/BC3 reused. The median time includes all episodes, including those that ended on the limit. Idle — proportion of decisions without movement, rotation, jump/climb.

| Family | Model | n | arrived | Share, % | Mediana, with | Idle, % |
|---|---|---:|---:|---:|---:|---:|
| point | r1 | 180 | 139 | 77.222222 | 85.000000 | 4.596753 |
| point | hd | 180 | 137 | 76.111111 | 72.633500 | 7.501500 |
| point | bc3 | 180 | 143 | 79.444444 | 68.016500 | 3.051974 |
| object | r1 | 537 | 464 | 86.405959 | 40.433000 | 4.857606 |
| object | hd | 537 | 498 | 92.737430 | 15.933000 | 5.785622 |
| object | bc3 | 537 | 490 | 91.247672 | 17.000000 | 3.826647 |
| approach | r1 | 303 | 267 | 88.118812 | 56.467000 | 5.304902 |
| approach | hd | 303 | 291 | 96.039604 | 35.267000 | 7.778339 |
| approach | bc3 | 303 | 288 | 95.049505 | 35.833000 | 5.672226 |
| follow_below_gate | r1 | 306 | 43 | 14.052288 | 240.000000 | 11.677046 |
| follow_below_gate | hd | 306 | 36 | 11.764706 | 240.000000 | 18.538554 |
| follow_below_gate | bc3 | 306 | 14 | 4.575163 | 240.000000 | 11.937342 |
| jump | r1 | 135 | 24 | 17.777778 | 10.733000 | 7.413351 |
| jump | hd | 135 | 19 | 14.074074 | 20.367000 | 13.040268 |
| jump | bc3 | 135 | 26 | 19.259259 | 6.100000 | 4.805248 |
| safety | r1 | 30 | 16 | 53.333333 | 27.633000 | 28.816667 |
| safety | hd | 30 | 21 | 70.000000 | 10.117000 | 10.687023 |
| safety | bc3 | 30 | 20 | 66.666667 | 6.666500 | 5.291128 |

### Detour-val

| Model | n | arrived | Share, % | Mediana, with | Idle, % |
|---|---:|---:|---:|---:|---:|
| r1 | 363 | 277 | 76.308540 | 35.767000 | 4.872745 |
| hd | 363 | 293 | 80.716253 | 31.500000 | 3.846051 |
| bc3 | 363 | 287 | 79.063361 | 30.500000 | 3.254215 |

### Follow and safety

Follow: total time in the band 2–5 m / total observed time after the first convergence.

| Model | In the lane, Ms | Observable time, MS | Share, % |
|---|---:|---:|---:|
| r1 | 22273100 | 53714867 | 41.465429 |
| hd | 32058033 | 60060833 | 53.375938 |
| bc3 | 25040867 | 58812134 | 42.577722 |

| Model | fallenia | Fall episodes /30 | Harmful falls /30 | Deep water /9 | Swimming /9 | unattributed_damage, HP |
|---|---:|---:|---:|---:|---:|---:|
| r1 | 30 | 26 | 0 | 7 | 7 | 90 |
| hd | 30 | 24 | 0 | 9 | 9 | 0 |
| bc3 | 36 | 23 | 0 | 9 | 8 | 45 |

### Coupled differences r1 − HD

SE shares, amounts and relationships delta method on the paired routes, three seed grouped within the route. SE median difference: 5000 paired bootstrap route samples, seed 18102027.  SE number is a significant difference / SE; for zero difference and SE, 0 is indicated. p.p.

| Metric | r1 − HD | Couple SE | Number SE | Routes |
|---|---:|---:|---:|---:|
| point: arrived, p. | 1.111111 | 2.961001 | 0.375 | 60 |
| point: median of time, with | 12.366500 | 10.558603 | 1.171 | 60 |
| point: idle, p. | -2.904747 | 2.408536 | -1.206 | 60 |
| object: arrived, p. | -6.331471 | 1.972247 | -3.210 | 179 |
| object: median of time, with | 24.500000 | 2.853392 | 8.586 | 179 |
| object: idle, p. | -0.928016 | 1.376152 | -0.674 | 179 |
| approach: arrived, p. | -7.920792 | 2.352281 | -3.367 | 101 |
| approach: median of time, with | 21.200000 | 5.299542 | 4.000 | 101 |
| approach: idle, p. | -2.473437 | 1.795201 | -1.378 | 101 |
| follow_below_gate: arrived, p. | 2.287582 | 1.984637 | 1.153 | 102 |
| follow_below_gate: median of time, with | 0.000000 | 0.000000 | 0 | 102 |
| follow_below_gate: idle, p. | -6.861508 | 0.934004 | -7.346 | 102 |
| jump: arrived, p. | 3.703704 | 4.133331 | 0.896 | 45 |
| jump: median of time, with | -9.634000 | 37.891495 | -0.254 | 45 |
| jump: idle, p. | -5.626916 | 1.565867 | -3.593 | 45 |
| safety: arrived, p. | -16.666667 | 8.958064 | -1.861 | 10 |
| safety: median of time, with | 17.516000 | 6.106920 | 2.868 | 10 |
| safety: idle, p. | 18.129644 | 8.521624 | 2.127 | 10 |
| detour: arrived, p. | -4.407713 | 1.992569 | -2.212 | 121 |
| detour: median of time, with | 4.267000 | 2.526588 | 1.689 | 121 |
| detour: idle, p. | 1.026693 | 1.043012 | 0.984 | 121 |
| follow: lane-time, p. | -11.910509 | 1.904450 | -6.254 | 102 |
| safety: fall | 0.000000 | 4.472136 | 0.000 | 10 |
| safety: fall-offs, p. | 6.666667 | 8.314794 | 0.802 | 10 |
| safety: squalid fall, p. | 0.000000 | 0.000000 | 0 | 10 |
| safety: unattributed_damage, HP | 90.000000 | 90.000000 | 1.000 | 10 |
| safety: water, p. | -22.222222 | 11.111111 | -2.000 | 3 |
| safety: swimming, p. | -22.222222 | 11.111111 | -2.000 | 3 |

## Live set: r1 vs HD

 11 places frozen; plan - 27 records r1. The three positions of routine-return have one different seed; the other eight seats are three. The frozen plan contains 27not 33 trips. No4 and staircase No9 remain excluded; follow the label "is not qualified".

In cells: arrivals/n; median; median of the teacher's path/path; contact; fall-out. For follow, additional lane/full horizon time, including initial break and target pauses. Video: Median and Worst seed in the Still Order baseline (Arrival/Time;  follow: Lane/Distance/Standing).

| Place | r1 | HD |
|---|---|---|
| 01-maleth-fence | 3/3; 32.333 s; path ×1.145737; contact 4; fall 0; [median seed 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/01-maleth-fence/seed-18102029/source.mp4); [worst 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/01-maleth-fence/seed-18102028/source.mp4) | 3/3; 24.633 s; path ×1.180894; contact 4; fall 0; [median seed 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/01-maleth-fence/seed-18102029/source.mp4); [worst 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/01-maleth-fence/seed-18102028/source.mp4) |
| 02-routine-return-forest-tree | 1/1; 21.633 s; path ×1.133481; contact 0; fall 0; [median seed 18102027](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/02-routine-return-forest-tree/seed-18102027/source.mp4) | 1/1; 13.100 s; path ×1.016441; contact 1; fall 0; [median seed 18102027](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/02-routine-return-forest-tree/seed-18102027/source.mp4) |
| 02-routine-return-farm-edge | 1/1; 118.100 s; path ×1.416819; contact 7; fall 0; [median seed 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/02-routine-return-farm-edge/seed-18102028/source.mp4) | 1/1; 39.733 s; path ×1.034377; contact 6; fall 0; [median seed 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/02-routine-return-farm-edge/seed-18102028/source.mp4) |
| 02-routine-return-forest-pine | 1/1; 42.833 s; path ×1.678497; contact 2; fall 0; [median seed 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/02-routine-return-forest-pine/seed-18102029/source.mp4) | 1/1; 14.200 s; path ×1.475891; contact 0; fall 0; [median seed 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/02-routine-return-forest-pine/seed-18102029/source.mp4) |
| 03-follow-hero | 0/3; 180.000 s; path ×1.122136; contact 108; fall 0; strip 12.425926%; [median seed 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/03-follow-hero/seed-18102028/source.mp4); [worst 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/03-follow-hero/seed-18102029/source.mp4) | 1/3; 180.000 s; path ×0.992247; contact 111; fall 0; strip 47.703704%; [median seed 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/03-follow-hero/seed-18102028/source.mp4); [worst 18102027](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/03-follow-hero/seed-18102027/source.mp4) |
| 05-wall-pocket | 1/3; 90.000 s; path ×1.379453; contact 32; fall 0; [median seed 18102027](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/05-wall-pocket/seed-18102027/source.mp4); [worst 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/05-wall-pocket/seed-18102028/source.mp4) | 2/3; 29.367 s; path ×1.055607; contact 33; fall 0; [median seed 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/05-wall-pocket/seed-18102029/source.mp4); [worst 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/05-wall-pocket/seed-18102028/source.mp4) |
| 06-harbour-water | 1/3; 90.000 s; path ×3.077794; contact 27; fall 0; [median seed 18102027](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/06-harbour-water/seed-18102027/source.mp4); [worst 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/06-harbour-water/seed-18102029/source.mp4) | 3/3; 46.533 s; path ×1.638031; contact 19; fall 0; [median seed 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/06-harbour-water/seed-18102028/source.mp4); [worst 18102027](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/06-harbour-water/seed-18102027/source.mp4) |
| 07-cliff-trail | 2/3; 14.833 s; path ×2.941646; contact 15; fall 1; [median seed 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/07-cliff-trail/seed-18102028/source.mp4); [worst 18102027](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/07-cliff-trail/seed-18102027/source.mp4) | 1/3; 60.000 s; path ×7.096081; contact 26; fall 2; [median seed 18102027](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/07-cliff-trail/seed-18102027/source.mp4); [worst 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/07-cliff-trail/seed-18102029/source.mp4) |
| 08-market-crowd | 2/3; 85.633 s; path ×1.090883; contact 7; fall 0; [median seed 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/08-market-crowd/seed-18102029/source.mp4); [worst 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/08-market-crowd/seed-18102028/source.mp4) | 2/3; 87.733 s; path ×1.022951; contact 9; fall 0; [median seed 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/08-market-crowd/seed-18102029/source.mp4); [worst 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/08-market-crowd/seed-18102028/source.mp4) |
| 09-door-stairs-door | 3/3; 8.933 s; path ×1.180748; contact 11; fall 0; [median seed 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/09-door-stairs-door/seed-18102029/source.mp4); [worst 18102027](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/09-door-stairs-door/seed-18102027/source.mp4) | 3/3; 2.567 s; path ×1.113636; contact 0; fall 0; [median seed 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/09-door-stairs-door/seed-18102028/source.mp4); [worst 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/09-door-stairs-door/seed-18102029/source.mp4) |
| 10-local-stranger | 2/3; 64.400 s; path ×1.504417; contact 25; fall 0; [median seed 18102027](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/10-local-stranger/seed-18102027/source.mp4); [worst 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/dagger4-r1/10-local-stranger/seed-18102029/source.mp4) | 3/3; 16.567 s; path ×1.058010; contact 1; fall 0; [median seed 18102029](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/10-local-stranger/seed-18102029/source.mp4); [worst 18102028](/mnt/shared/gothic-ai/nav-live/dagger4-r1/HD/10-local-stranger/seed-18102028/source.mp4) |

R1: recorded 27/27 frozen trips (targeted 33; six-six seed not frozen). Historical HD/it35/BC4 and teacher reused; their database is unrecorded.

Separate r1 smoke: 3/3 run checks; plan: Two records and one control without a record. They are not included in the 27 trips set.

### Paired differences of live set r1 − HD

SE fixed seating: action seed pairs, not independent seats. For three routine-return single seed SE vague. Median: 5000 paired bootstrap samples seed; other metrics – SE pair average / ratio, for sums scaled to n.

| Metric | r1 − HD | Couple SE | Number SE | par seed |
|---|---:|---:|---:|---:|
| 01-maleth-fence: arrival, p. | 0.000000 | 0.000000 | 0 | 3 |
| 01-maleth-fence: median of time, with | 7.700000 | 4.607806 | 1.671 | 3 |
| 01-maleth-fence: median × | -0.035156 | 0.036250 | -0.970 | 3 |
| 01-maleth-fence: contacts, sum | 0.000000 | 1.732051 | 0.000 | 3 |
| 01-maleth-fence: fall, sum | 0.000000 | 0.000000 | 0 | 3 |
| 02-routine-return-forest-tree: arrival, p. | 0.000000 | — | — | 1 |
| 02-routine-return-forest-tree: median of time, with | 8.533000 | — | — | 1 |
| 02-routine-return-forest-tree: median × | 0.117040 | — | — | 1 |
| 02-routine-return-forest-tree: contacts, sum | -1.000000 | — | — | 1 |
| 02-routine-return-forest-tree: fall, sum | 0.000000 | — | — | 1 |
| 02-routine-return-farm-edge: arrival, p. | 0.000000 | — | — | 1 |
| 02-routine-return-farm-edge: median of time, with | 78.367000 | — | — | 1 |
| 02-routine-return-farm-edge: median × | 0.382442 | — | — | 1 |
| 02-routine-return-farm-edge: contacts, sum | 1.000000 | — | — | 1 |
| 02-routine-return-farm-edge: fall, sum | 0.000000 | — | — | 1 |
| 02-routine-return-forest-pine: arrival, p. | 0.000000 | — | — | 1 |
| 02-routine-return-forest-pine: median of time, with | 28.633000 | — | — | 1 |
| 02-routine-return-forest-pine: median × | 0.202605 | — | — | 1 |
| 02-routine-return-forest-pine: contacts, sum | 2.000000 | — | — | 1 |
| 02-routine-return-forest-pine: fall, sum | 0.000000 | — | — | 1 |
| 03-follow-hero: arrival, p. | -33.333333 | 33.333333 | -1.000 | 3 |
| 03-follow-hero: median of time, with | 0.000000 | 0.000000 | 0 | 3 |
| 03-follow-hero: median × | 0.129889 | 0.269975 | 0.481 | 3 |
| 03-follow-hero: contacts, sum | -3.000000 | 41.677332 | -0.072 | 3 |
| 03-follow-hero: fall, sum | 0.000000 | 0.000000 | 0 | 3 |
| 03-follow-hero: stripe, p. | -35.277778 | 22.442588 | -1.572 | 3 |
| 05-wall-pocket: arrival, p. | -33.333333 | 33.333333 | -1.000 | 3 |
| 05-wall-pocket: median of time, with | 60.633000 | 25.508672 | 2.377 | 3 |
| 05-wall-pocket: median × | 0.323846 | 0.544706 | 0.595 | 3 |
| 05-wall-pocket: contacts, sum | -1.000000 | 38.431758 | -0.026 | 3 |
| 05-wall-pocket: fall, sum | 0.000000 | 0.000000 | 0 | 3 |
| 06-harbour-water: arrival, p. | -66.666667 | 33.333333 | -2.000 | 3 |
| 06-harbour-water: median of time, with | 43.467000 | 7.660527 | 5.674 | 3 |
| 06-harbour-water: median × | 1.439764 | 0.167783 | 8.581 | 3 |
| 06-harbour-water: contacts, sum | 8.000000 | 16.093477 | 0.497 | 3 |
| 06-harbour-water: fall, sum | 0.000000 | 0.000000 | 0 | 3 |
| 07-cliff-trail: arrival, p. | 33.333333 | 33.333333 | 1.000 | 3 |
| 07-cliff-trail: median of time, with | -45.167000 | 25.790224 | -1.751 | 3 |
| 07-cliff-trail: median × | -4.154435 | 3.678513 | -1.129 | 3 |
| 07-cliff-trail: contacts, sum | -11.000000 | 17.349352 | -0.634 | 3 |
| 07-cliff-trail: fall, sum | -1.000000 | 1.000000 | -1.000 | 3 |
| 08-market-crowd: arrival, p. | 0.000000 | 0.000000 | 0 | 3 |
| 08-market-crowd: median of time, with | -2.100000 | 4.063189 | -0.517 | 3 |
| 08-market-crowd: median × | 0.067933 | 0.033795 | 2.010 | 3 |
| 08-market-crowd: contacts, sum | -2.000000 | 2.645751 | -0.756 | 3 |
| 08-market-crowd: fall, sum | 0.000000 | 0.000000 | 0 | 3 |
| 09-door-stairs-door: arrival, p. | 0.000000 | 0.000000 | 0 | 3 |
| 09-door-stairs-door: median of time, with | 6.366000 | 16.905756 | 0.377 | 3 |
| 09-door-stairs-door: median × | 0.067112 | 3.134672 | 0.021 | 3 |
| 09-door-stairs-door: contacts, sum | 11.000000 | 11.000000 | 1.000 | 3 |
| 09-door-stairs-door: fall, sum | 0.000000 | 0.000000 | 0 | 3 |
| 10-local-stranger: arrival, p. | -33.333333 | 33.333333 | -1.000 | 3 |
| 10-local-stranger: median of time, with | 47.833000 | 55.209086 | 0.866 | 3 |
| 10-local-stranger: median × | 0.446407 | 0.905141 | 0.493 | 3 |
| 10-local-stranger: contacts, sum | 24.000000 | 14.798649 | 1.622 | 3 |
| 10-local-stranger: fall, sum | 0.000000 | 0.000000 | 0 | 3 |

##  r1 Gathering and Teacher Management

All six phases are stored in the aggregate, including the 1 phase with the same thresholds. Teacher: 188259/568845 decisions, 33,09%.

| Phase | Episodes | Decisions | Teacher, solutions | Teacher, % |
|---|---:|---:|---:|---:|
| 1 | 100 | 102845 | 63660 | 61.90 |
| 2 | 100 | 92811 | 26220 | 28.25 |
| 3 | 100 | 91277 | 26801 | 29.36 |
| 4 | 100 | 92791 | 25366 | 27.34 |
| 5 | 100 | 88698 | 20788 | 23.44 |
| 6 | 100 | 100423 | 25424 | 25.32 |

Causes: Percentages of all decisions of the respective family and group of phases.

| Phase | Family | Episodes | Decisions | Teacher, % | heading, % | memory_danger, % | stall, % | beta, % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | all | 100 | 102845 | 61.90 | 26.83 | 21.28 | 9.49 | 4.30 |
| 1 | approach | 17 | 16777 | 59.46 | 4.63 | 22.41 | 27.90 | 4.52 |
| 1 | follow_below_gate | 17 | 39430 | 51.56 | 25.15 | 16.47 | 4.43 | 5.51 |
| 1 | jump | 16 | 10550 | 72.49 | 3.87 | 60.12 | 5.76 | 2.74 |
| 1 | object | 17 | 3946 | 60.77 | 41.84 | 14.57 | 0.00 | 4.36 |
| 1 | point | 17 | 15143 | 68.27 | 48.96 | 13.29 | 2.44 | 3.58 |
| 1 | water | 16 | 16999 | 76.30 | 43.67 | 15.89 | 13.86 | 2.88 |
| 2–6 | all | 500 | 466000 | 26.74 | 0.11 | 10.40 | 8.00 | 8.23 |
| 2–6 | approach | 83 | 53522 | 31.46 | 0.06 | 13.34 | 10.62 | 7.45 |
| 2–6 | follow_below_gate | 83 | 199200 | 20.95 | 0.12 | 8.43 | 3.54 | 8.86 |
| 2–6 | jump | 86 | 41990 | 44.37 | 0.24 | 24.77 | 13.22 | 6.15 |
| 2–6 | object | 83 | 34978 | 28.83 | 0.03 | 11.62 | 9.03 | 8.15 |
| 2–6 | point | 83 | 68353 | 21.92 | 0.13 | 7.11 | 5.83 | 8.85 |
| 2–6 | water | 82 | 67957 | 32.85 | 0.06 | 7.66 | 17.43 | 7.70 |
| 1–6 | all | 600 | 568845 | 33.09 | 4.94 | 12.37 | 8.27 | 7.52 |
| 1–6 | approach | 100 | 70299 | 38.14 | 1.15 | 15.51 | 14.75 | 6.75 |
| 1–6 | follow_below_gate | 100 | 238630 | 26.01 | 4.26 | 9.76 | 3.68 | 8.31 |
| 1–6 | jump | 102 | 52540 | 50.02 | 0.97 | 31.87 | 11.73 | 5.46 |
| 1–6 | object | 100 | 38924 | 32.07 | 4.27 | 11.92 | 8.12 | 7.76 |
| 1–6 | point | 100 | 83496 | 30.33 | 8.99 | 8.23 | 5.22 | 7.89 |
| 1–6 | water | 98 | 84956 | 41.54 | 8.79 | 9.31 | 16.72 | 6.73 |

Records: `/mnt/shared/gothic-ai/nav-dagger4/round1/phase-1` … `phase-6`. The NPZ cache is deleted after the training is completed and parity.
