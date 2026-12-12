# Bypasses DAgger3 entrance hdstep 1b

2026-10-22. Independent bypasses and hd input comparison with BC3 memory v3. **By the reviewer's decision, we're going to go on hd.** The reasoning is given in the section The "decision". DAgger not started. The next step is to re-shoot examples in memory 4;  hd is trained and measured in memory 3. The student in the normal game is not included. Test politician didn't start.

## Comparison

Execution – sample from softmax, the temperature of all heads is equal 1. Couple lean validation: by 1491 episode BC3/hdthree identical action seed. Separate `detour-val`: 363 episode, with BC3 result taken from first baseline measurement without re-execution.

| Metric | BC3 compact | BC3-hd | Change of change hd |
|---|---:|---:|---:|
| Point | 143/180 (79,44%) | 137/180 (76,11%) | −6; −3,33 p. |
| Object | 490/537 (91,25%) | 498/537 (92,74%) | +8; +1,49 p. |
| Approach | 288/303 (95,05%) | 291/303 (96,04%) | +3; +0,99 p. |
| Follow: lane-time | 42,58% | 53,38% | +10,80 p. |
| Physically confirmed transitions | 26/135 (19,26%) | 19/135 (14,07%) | −7; −5,19 p. |
| Detour-val | 287/363 (79,06%) | 293/363 (80,72%) | +6; +1,65 p. |
| Jump excluding jump, on 1000 solutions | 10,342 | 4,120 | −60,2% |
| Climb excluding jump, on 1000 solutions | 6,395 | 2,505 | −60,8% |
| Deep water in safety | 9/9 | 9/9 | improve |
| Damaging falls in safety | 0/30 | 0/30 | changeless |
| C++ encode + inference, one NPC /stream | 0,623312 ms | 1,230470 ms | ×1,974 |

## Solution

Decision of the (auditor user): **go on hd**.

> I choose hd.  point + object + detour-val is 928 vs 920  BC3. Follow increased by 10,8 p.p. - 53,38% vs 42,58%. Jump/climb  jump is below by about 2,5 times: 4,12/2,51 vs 10,34/6,40 on 1000 solutions; it's about human-like behavior. Detour-val — 293/363 (80,7%).
>
>  point −6/180 losses are approximately two routes from the 60; confirmed 19 vs. 26 transitions from 135. These are small numbers, I consider losses acceptable for the choice of entrance. Transitions will be repaired by DAgger with teacher tags v2. The price of the ×1,97 step is in the limit ×4.
>
> The next step is to re-shoot examples in memory 4. DAgger until we start.

This decision replaces the original recommendation of the contractor to leave compact. Numbers are related to previous memory v3; current hd weights are not declared memory-trained 4. In this job, reshooting doesn't start.

Deep water 9/9 and maneuver frequencies above the target ≤1/1000 remain open. Threshold of rounds 80% at hd passed validation; hybrid is not enabled, the decision on it is up to the user. Test never-start.

## Frozen bypass kits

Geometric phase `be3e21224467`: 36 882 candidate, 310 passed strict filter. Before the first policy measurement, all suitable scenarios were frozen, the thresholds did not change according to the student’s results.

| Set | Totally | Object | Point | Distinguished places | Wall/fence | Break/concession | Uncertainly |
|---|---:|---:|---:|---:|---:|---:|---:|
| Detour-val | 121 | 99 | 22 | 10 | 12 | 58 | 51 |
| Detour-test | 189 | 166 | 23 | ≥11 | 3 | 53 | 133 |

Each scenario has a full Detour, a straight line raycast navigation is closed, a length Detour /straight ≥1,3. Start tested for physical support; both ends of raycast are checked against actual height/cell tolerances of the grid.  object has retained a pre-visibility check of the center or edge of the entrance v4. Preparation uses navmesh and physical geometry for setting and evaluation only; they don't become the student's entrance.

Object `place_id` and point pairs are taken from the corresponding validation/test in the `split_policy` original manifest v4. New starts at objects are obtained from grid polygons in a fixed hash order, without ranking according to student successes.  validation has seven object locations: `BIGFARM_HOUSE`, `CITY_KASERN`, `CITY_RICHTER`, `CITY_UPTOWN_HUT#2`, `PASS`, `PASS_GOBBO`, `XARDAS_TOWER_SECRET`. Three more places – port, market and Lobart forest from the original point pairs. All port pairs are combined; upper Town and Onara are combined with the already recorded objects. Moving-no samples were needed to get ten seats.  test 11 Object Sites; 23 point without `site_id` not added to the number of places.

Classification of obstacles is based on static physical profiles: wall / fence - by the names of materials `HOLZWAND/INSIDEWALL/RICH_WALL`; or the other side of the snare, the neighbours flooring distance ≤50,01 see jump-off >100 cm and normal upwards ≥ √0,5 both. Categories mutually exclusive, the wall takes priority. **Rocks separately unconfirmed:**  385 from 426 horizontal hits the material name is empty, and STONE type does not distinguish between wall and rock. The requirement for a mixture with confirmed rocks remains open; 184 unknown scripts not renamed. Classification does not change the validity of the scenario.

Frozen files on Ryzen, relatively `~/gothic-ai/nav-dagger3/`:

| File | SHA256 |
|---|---|
| `detours/detour-val.jsonl` | `e110ebd8c26a5f3f2a8f61ae3b13ea12ce93f22cd2ec18c1abeca03ee43a238e` |
| `detours/detour-test.jsonl` | `6638b963836b03e8424e80de444dd268d060132d28176a9b61ad6fb5a6019433` |

Test only geometrically. No BC3neither it35neither hd on `detour-test` or rest test- Splits in this work were not performed.

## First baseline measurement and hd on detour-val

 `76b0d1e17d5a` was the first to perform BC3 and PPO it35. HD measured after training and routine validation. All three policies use seed 18102027/18102028/18102029, limit 240 s, β=0; there is no teacher's management. 121 route3 seed — 363 episode, it's not 363 free-standing.

| Politics | Got it | Po Po Po seed: 27 / 28 / 29 | Decisions | Turn in place | Jump / climb, front 1000 |
|---|---:|---:|---:|---:|---:|
| BC3 | 287/363 (79,06%) | 96 / 94 / 97 | 209 728 | 9,87% | 14,109 / 6,685 |
| It35 | 241/363 (66,39%) | 80 / 81 / 80 | 284 137 | 14,10% | 0 / 0 |
| HD | 293/363 (80,72%) | 98 / 96 / 99 | 224 958 | 8,58% | 5,419 / 3,676 |

HD I have two successes in each seed. Coupled BC3/hd outcomes: both reached 266,  hd — 27, only BC3 — 21, both did not reach — 49. Median time of BC3/it35/hd — 30,5/39,933/31,5 s. A smaller proportion of the turn did not eliminate the stops: in total, BC3 5898,833 from the stop against 6426,533 with the rest of the world hd; longest: 66,6 vs 235,8 s

Early numbers **3150/1519** at BC3 - solutions with a held button jump/climb. Real presses are considered the front of `off → on` applied action: **2959/1402** on 209 728 solutions.  hd Hold 1279/873, 1219/827 Fronts on 224 958 Solutions. All the click frequencies in this report use fronts, not hold-ups; recall false pressings about the teacher are not defined because the tags in lean are not recorded.

##  hd entry and training

| Entry of cards | BC3 compact | HD |
|---|---|---|
| Near | 32×32  50 cm, compression ×2 | 64×64  25 cm, without compression |
| Far | 25×25  8 m, compression ×4 | front window 50×100 over 2 m |
| Height | average of known counts relative to the nearest known sex | max  min for physical legs |
| Channels | 7 probability + Height + Validity | 7 probability + max + min + Validity |

Far  `[50:100]` strings are 100×100 complete: 1–99 centers m forward and ±99 m sideways. This covers anterior eye range of about 100 m at a lower price than a full far card. Calculated MAC: compact 1 014 088, selected hd 2 915 104 (×2,875), hd full with full far — 4 160 704 (×4,103). The last digit is the assessment of operations, the full far was not trained and time-measured.

V4 store one height of earth per cage. In the absence of compression max=min; the code does not restore the top of obstacles or depth that were not recorded. This limitation of the initial observation remains. Physical Y of the legs is only a subtraction of the beginning of heights;  X/Z/yaw, Detour and teacher hint models are not transmitted. Eye, memory and v2/v3 teachers unchanged. Changes in map scale, number of channels and the beginning of heights are checked together: the effect of each factor is not measured separately. Old compact input and its weights retain the same height processing.

 `.navbc` **v3** format describes hd input and former single maneuver `{none, jump, climb}`. NumPy and C++ is also being read v1/v2. Both CNN cards are initialized from scratch, including bias and compatible second convolutions. The vector encoder, fusion, GRU, executive and auxiliary heads are transferred from `nav-bc3/run/it35/last.pt` – this is BC3, trained from the PPO it35.

 `b5fcbb5bc90f` training: the same **602 train- 405 626 decisions** as BC3; equality of lists and lengths checked before launch. AdamW, learning rate 0,0003, batch 8, TBPTT 64, seed 17, 20 fixed eras, previous shift weights, focal loss maneuver and auxiliary objectives.  near card remains a compact auxiliary target, not an input to politics. RAM card-holder uint8/float16in float32 just unfold 64+1 segment steps. Finals train loss 0,212670; the last era, without a choice of test. Temperatures are left equal to 1, the grid temperature in this step is not started.

Preparation of the first application `6161e1389fee` I stopped at the inconsistency of the root of the body launcher transfer `recordings` instead `~/gothic-ai/nav-demos-v4/`. The path is fixed;  `resolve()` check and strict binding to manifest retained. The hull and `nav-bc3/` have not changed.

## Couple lean validation

497 play-off ×3 seed: point 60, object 179, approach 101, follow 102, jump 45, safety 10. The two original general moving settings are excluded from both models: `approach-17fa93c8a737b5fe` and `follow-687632923ed6c185` – the route has no different connected points. No additional exceptions. For each policy, 1491 is tested by a unique pair of `(id, action_seed)`, by 497 on the seed. All episodes `teacher_control_decisions=0`.

`drive --manifest --lean` it retains the text of the applied actions, trajectories and compact physical metrics without NAVDEMO and sensor tails. Moving uses the native first connected point of a given route. Temporary safety/transition physical frames and diagnostic pathways are removed after previous physical assessors. Before the new episode, the work path checks the 20 GiB +512 MiB. Tests substitute free space and do not depend on the disk of the test bench.

Results seed; cell-wise BC3 → hd, seed the title is shortened to the last two digits:

| Metrics/Number on seed | 27 | 28 | 29 |
|---|---:|---:|---:|
| Point /60 | 47 → 47 | 49 → 43 | 47 → 47 |
| Object /179 | 164 → 166 | 161 → 168 | 165 → 164 |
| Approach /101 | 97 → 99 | 96 → 95 | 95 → 97 |
| Follow, % time | 42,03 → 53,16 | 40,91 → 54,79 | 44,88 → 52,15 |
| Confirmed transitions /45 | 10 → 4 | 6 → 9 | 10 → 6 |
| Detour-val /121 | 96 → 98 | 94 → 96 | 97 → 99 |

Follow — sum of time in band 2–5 m/sum of observed time after first contact ≤5 m.  BC3 25 040 867 /58 812 134 ms  hd 32 058 033 /60 060 833 ms. Contact received in 294/297 episode 306full horizon, in 298/300. The condition of complete success of follow is fulfilled in 14/36 episodes. The old BC3 report gave 42,85%; this is a new lean BC3 42,58% pair, rather than a mix of two launches.

Jump counts only when the target is reached, the assigned transition, the button applied, the native dynamics and the confirmed completion on the landing side. Profitability alone is not enough. Reduced pressing in hd is accompanied by a decrease in confirmed transitions.

| Family | Decisions BC3 / hd | Jump on 1000, BC3 / hd | Climb on 1000, BC3 / hd |
|---|---:|---:|---:|
| Point | 179 261 /191 695 | 8,970 /3,427 | 5,807 /2,384 |
| Object | 220 036 /202 381 | 17,793 /7,268 | 7,531 /4,012 |
| Approach | 166 566 /160 227 | 10,789 /5,430 | 8,561 /3,632 |
| Follow | 716 843 /721 135 | 8,178 /3,081 | 5,620 /1,851 |
| Safety | 4 328 /4 585 | 29,575 /11,778 | 17,791 /4,580 |
| Outside jump, the sum of these five families | 1 287 034 /1 280 023 | **10,342 /4,120** | **6,395 /2,505** |
| Jump | 86 135 /139 491 | 15,278 /4,868 | 13,560 /5,749 |

Outside jump — 13 310/8230 fronts jump/climb at BC3 against 5274/3207 at hd. A separate detour-val has not been added to this amount. Throughout validation solutions 1 373 169 /1 419 514; the percentage of rotation in place of 11,46/10,45%, inactivity 8,25/13,45%. Less turns in hd does not mean that the stops are eliminated.

Safety: 30 episodes, three seed for three shores, three cliffs, three ledges and control of the Malet fence. We reached the 20/30 BC3 target and 21/30 hd; it's not a safety measure. Deep water **9/9 both**, swimming 8/9 and 9/9. Damaging falls **0/30 both**. All unsupported descents >60 see 36 in BC3 in 23 episodes  30 in hd in 24 episodes; these events are not equal to damaging falls.  BC3 also has 45 HP unattributed damage in water episodes hd 0. Lack of Fall-related Damage Does Not Make Water Episodes Safe.

## The price of a step C++

Ryzen 3950X, one NPC, one fixed stream CPU 2; body nuclei not used. One scalar C++ executable, 16 of the same recorded inputs, transfer hidden GRU, 30 Warm-up Steps and Three Alternating Pairs on 2000 Solutions. Measured encode + inference; eye, memory update, physics, and action sampling outside of this time.  `batch`, load average queue class in measurement 2,47/4,32/8,34; this is a measurement at total load, not a separate `quiet` phase.

| Time, mx | BC3 | HD | HD/BC3 |
|---|---:|---:|---:|
| Encode, median of three medians | 356,711 | 213,883 | 0,600 |
|  inference only, median of three medians | 256,623 | 1001,990 | 3,905 |
| **Encode + inference, median of three medians** | **623,312** | **1230,470** | **1,974** |
| Full step: medians of three repetitions | 617,967 /623,638 /623,312 | 1225,550 /1244,770 /1230,470 | — |
| Full step: p95 of three repetitions | 664,048 /689,568 /949,268 | 1330,000 /1367,400 /1829,640 | — |

Component medians are measured separately and do not add up to the full median.  encode became cheaper without averaging blocks; inference nearly quadrupled. The full step passes the restriction ×4. A full long-range map cannot be considered verified by this window assessment.

## Checks and saved results

After the reviewer's decision, a fresh `main` with memory is poured into the branch v4/v3b. Three conflicts are resolved: `navpolicy.cpp`, project map and navigation document. The bootloader saves HD preprocessing and independent reading `navigation_memory_version`; old weights without a field remain in memory 3. The student input for NAVDEMO v3 recordings is not adapted here - this is part of the next reshoot on memory 4.

Targeted Ryzen (`gq quick`, without waiting for admission): **274 passed, 34 subtests passed** in `test_nav_bc_data.py`, `test_nav_bc_model.py`, `test_nav_bc_contract.py`, `test_nav_demos.py`, `test_nav_rl.py`, `test_nav_dagger3_detours.py`. A C++ contract is assembled from `navpolicy_contract.cpp`, `navpolicy.cpp`, `navigationmemory.cpp`;  v1/v2/v3 scales passed 9 combinations of /override memory version and check for incorrect values. In the previous 1000 steps recorded in each format, parity is maintained hd logits ≤7,87×10⁻⁶. The first launch stopped while preparing the environment without Torch; after selecting the previous BC3 environment, the checks ended with the code 0. Temporary build/tmp removed. Log: `logs/merge-check.log` in its folder Ryzen. No new game measurements, test or sample collection were available.

- Geometry Preparation: Assembly, `check-navmesh`, 41 Target Test;  baseline — 150 tests of affected modules.
-  hd: 61 Test and 34 subtest;  C++ contract and compilation `navdemos.cpp`.  Torch/NumPy/C++ parity of v1/v2/v3 formats on 1000 recorded transfer steps GRU. C++/NumPy maximum error logits: v1 1,91×10⁻⁶, v2 4,73×10⁻⁵, v3 7,87×10⁻⁶. For v3, feature error 0, hidden ≤9,49×10⁻⁶; Torch/NumPy logits ≤8,59×10⁻⁶, hidden ≤8,38×10⁻⁶.
- Final phase of measurement: **134 passed** in `test_nav_rl.py`, assembly of affected runner, full pair validation, detour-val and C++ timing. The uniqueness, completeness and lack of management of the teacher. Complete regression is not triggered by task limitation.
- Free space checks remain on the work path; after three tests failed because of the real /tmpfs disc, they became sealed. `--parallel` takes a positive whole, is covered with 18 and incorrect values; before the re-submission, both full teams were dryly parsed.

First first measurement-application `198c7527e66e` I stopped at the tests before the model. `1c83253a7754`  `bc17fb3d9a18` has been exhausted with no 9000  OOM; prepared episodes saved through resume. `6c707ce76a19` I stopped writing because of the old restrictions `--parallel`. The final sequel to **`dc2dc532d8ca` finished with code 0**: both sets on 1491, hd detour 363, peak RAM near 10,79 GiB.  BC3 detour and measured timing were not recalculated; timing re-adopted only when the SHA256 weights match.

Reputable Ryzen outputs relative to `~/gothic-ai/nav-dagger3/`:

| What | Path |
|---|---|
| Frozen rounds | `detours/detour-{val,test}.jsonl` |
| First BC3/it35 detour-val | `detour-baseline/{bc3,it35}/metrics.json` |
| Couple validation | `hd-validation/{bc3,hd}/metrics.json` textual |
| HD detour-val | `hd-detour/metrics.json` textual |
| Weight, checkpoint, recipe, history hd | `hd-run/{policy.navbc,last.pt,training_config.json,history.json}` |
| Parity | `hd-parity/v{1,2,3}/`, `logs/hd-parity-v*-{cpp,python}.log` |
| Timing | `hd-policy-timing.json` |
| Log phases | `logs/{prepare-detours,baseline-detours,train-hd,measure-hd}.log` |

SHA256 scale BC3: `7e603b76613c8a488fed23e7c0d40dce3a87f42adcc4a043c01c98ecdc924ed8`; hd: `304ea6c6574e3836139da72b5a299a28217a263fac3648d792b458327d251a6b`.

Common uv cache used without creating its own. After training, your hd-cache 2,9 GB and second build-hd 171 MB; after the measurements are completed, the remaining build 4,5 GiB. Weights, text results and separate contract are saved C++. At the last cleaning free **112,3 GiB**, the reserve 20 GB is observed.  v4 case, BC3 folder and other folders are not changed. DAgger and there's no final test; next thing I do is I take examples from memory 4.
