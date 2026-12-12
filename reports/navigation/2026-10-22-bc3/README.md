# nav-bc3: BC  3 memory and validation

22 october 2026. **BC3 completed all 1491 permissible episodes validation** with a softmax sample and three fixed seed. Point — **143/180** (47,67/60 average), object — **490/537 (91,25%)**. The main basket of rounds Detourdirect **>1,2**, — **26/27 (96,30%)**but contains only **9 unique scenarios**. Completion of it35: 131/180, 491/537 and 23/27.

Follow remains weak: **42,85% time of 2–5 m after contact**. Confirmed physical transitions — **26/135 (19,26%)**. Water safety not achieved: deep water in the **9/9 water-episode**. The 80% bypass threshold is nominally passed on this small set; this does not confirm the overall reliability of walking.

**Couple measurement completed: 1491 episode in BC3 and it35.**  `b891fc99a747` 's sequel added the last seven jump it35 episodes, retaining the previous episodes. The result of it35 — **18/135 (13,33%)** transitions, of which jump **0/45**, climb **0/72**, drop **18/18**.  BC3 gains on jump/climb are partially lost due to drop: 16/45, 6/72 and 4/18 respectively.

**All over validation BC3 presses jump 10,6  climb 6,9 times on 1000 solutions together approximately one tap in 6 s (more precisely 5,7 s at 10 Hz), including on point/object, where jumping is not required by the task.** It is the frequency of button fronts, not witnessed physical jumps.  it35 has only one press of jump and none climb; frequency by family is given below.

 BC closed with **1 head-on** temperatures, no selection. The unsuitability of v3 online tags for recall/false presses is retained as a measurement limit. DAgger — singular;  test scripts didn't start and remain for finals DAgger. In a normal game, the student is not included.

## Data, training and weights

Source — [ v4 demonstrations and frozen manifest](../2026-10-21-demos-v4/README.md). Only `splits.train`: **602  405 626 decisions**, version memory 3. The hull on Ryzen has not changed. The manifest specifies split and stored fitness, including for early records without collector annotations; the missing region is taken from the final summary.

One Start Learning: Compatible CNN/Vector encoder /GRU and Heads of Movement Initialized PPO it35. Inputs are the same: near 9×32×32, far 9×25×25, vector 2166; GRU 256. Two binary heads replaced by one `{none, jump, climb}`; when translating its initial logits is composed as `[jump0+climb0, jump1+climb0, jump0+climb1]`. No comparison with the start from scratch was made: the compatibility of the input is established.

AdamW, LR 0,0003, batch 8,  64 segment of the solution, seed 17, CUDA, 6 CPU streams. **20 fixed-age**, the last checkpoint is selected without selection validation. Total time of epochs - 1711 s (28,52 min). Loss **0,590968 → 0,259668**, maneuver **0,019103 → 0,002160**;  loss decline does not in itself indicate success in a closed circuit.

- Changing the full action of the teacher: `n_I=161198`, weight on shifts `clip(N/n_I,1,10)=2,516322`.
- Maneuvers: windows ±1 with pressing around ×5, focal gamma 2.  train 175 steps with jump and 29 with climb,  405 422 without maneuver; that's the number of **stepping-step**not individually pressed.
- Supporting objectives: getting stuck through 2 s (excursion <25 c when requested to move, a full horizon is required,)the following nearmap. Their weights 0,1.
- Detour distance/direction  0,5 weight is available on **9905 footsteps** teacher records v2. Hint v3 it describes the path from memory, therefore it is not accepted for Detour. True local map missing in NAVDEMO v2 and missing. No re-recording to add goals was made.
-  `.navbc` v2 only exports executive heads and network status; there are no additional entrances or accesses. NumPy/C++ read v1 and v2. Temperature setting is available, but this measurement was not used.

All paths below are on `ryzen`, the root of the problem `/home/kaifaty/gothic-ai/nav-bc3/`:

| Artifact | Path |
|---|---|
| BC3, format v2 | `run/it35/policy.navbc` — the name of the catalog indicates initialization, it is a trained BC3 |
| Checkpoint and training | `run/it35/last.pt`, `history.json`, `training_config.json`; `logs/train.log` |
| Cash train | `cache/` |
| Complete BC3 validation | `validation/bc3/metrics.json`, `validation/bc3/validation/` |
| Complete it35 validation | `validation/it35/metrics.json`, `validation/it35/validation/` |
| General exceptions | `validation/setup-rejections/` |
| Politics it35 v1 | `/home/kaifaty/gothic-ai/nav-ppo/run/iter-000035/update/policy.navbc` |

SHA-256 BC3: `7e603b76613c8a488fed23e7c0d40dce3a87f42adcc4a043c01c98ecdc924ed8`.
SHA-256 it35: `6bd122914fa04a09ba567b2366793159564175580940d8a41e4ecb4c72aa665a`.

## Conditions and results of a closed circuit

All families of original `splits.validation`, CV physics, four runner, mode **sample**, action seed **18102027, 18102028, 18102029**. World seed and the parameters of each scenario are the same for both policies, action seed is separated from the world seed. The boundary of the episode resets GRU. Teacher does not interfere: **0 decision-making**, beta 0, DAgger are off. Detour samples are used only for marking up the summary, not for the entrance of the student.

 `navdemos moving route needs distinct connected points` is symmetrically excluded by `approach-17fa93c8a737b5fe` and `follow-687632923ed6c185`: each three times seed. Reason retained; after the failure of runner recreated. Instead of 1497, the attempts are compared **1491**: point 180, object 537, approach 303, follow 306, jump 135, safety 30. Readiness is determined by availability `episode.json`; incomplete catalogues are being reworked. True runner/NAVDEMO/disk failures remain fatal.

| Family/metrics | BC3 | it35 same-scenario |
|---|---:|---:|
| Point, achieved | 143/180 (79,44%) | 131/180 (72,78%) |
| Object, achieved | 490/537 (91,25%) | 491/537 (91,43%) |
| Approach, achieved | 288/303 (95,05%) | 297/303 (98,02%) |
| Follow, time in the band after contact | 42,85% | 30,28% |
| Follow, contact/full horizon | 294/306 / 298/306 | 297/306 / 297/306 |
| Jump, physical-confirmed transition | 26/135 (19,26%) | 18/135 (13,33%) |

| Action seed | Point BC3 / it35, from 60 | Object BC3 / it35, from 179 | Approach BC3 / it35, from 101 | Follow BC3 / it35, lane-time |  BC3 / it35 transitions, from 45 |
|---|---:|---:|---:|---:|---:|
| 18102027 | 47 / 43 | 164 / 162 | 97 / 100 | 43,39% / 30,42% | 10 / 6 |
| 18102028 | 49 / 44 | 161 / 163 | 96 / 99 | 40,86% / 29,84% | 6 / 6 |
| 18102029 | 47 / 44 | 165 / 166 | 95 / 98 | 44,36% / 30,56% | 10 / 6 |

Point BC3 better it35 on **12/180**that is **4  60 route on average** (47,67 against 43,67). Object it is almost equal to one less successful attempt; approach — nine-less. Follow higher on **12,57 p.** but below the threshold 80%. The time in the band is considered as the sum of milliseconds in 2–5 m/the sum of time after the first convergence ≤5 m not the average percentage of episodes BC3 25 211 967 / 58 838 034 ms. Without contact, there were 12/306 episodes, they are separately visible in the contact bar. Native follow-success (≥80% bands and other conditions) – 13/306 vs 8/306; it cannot be replaced by a fraction of time.

Stop rule didn’t work: it was first training, object above 50%, point deterioration against it35 was not. Re-training and tweaking after these figures were not launched.

### Turning in place and standing

Shares weighted by number of decisions. Turning in place - non-zero turn at zero forward/strafe. (`idle`) – Zero forward/strafe/turn/jump/climb: This is **neutrality**, not any physical getting stuck.

| Family | Decisions BC3 | Turn BC3 | Standing still BC3 | Turn it35 | Standing still it35 |
|---|---:|---:|---:|---:|---:|
| point | 179261 | 10,28% | 3,05% | 19,68% | 2,68% |
| object | 220036 | 9,37% | 3,83% | 13,84% | 2,82% |
| approach | 166577 | 16,00% | 5,67% | 14,78% | 3,76% |
| follow_below_gate | 716843 | 10,15% | 12,13% | 14,56% | 2,97% |
| jump | 86135 | 19,21% | 4,81% | 28,13% | 3,88% |
| safety | 4328 | 22,18% | 5,29% | 29,32% | 5,37% |
| All 1491 episodes of every policy | 1373180 | 11,35% | 8,35% | 16,83% | 3,10% |

### General unit

| Metric | BC3 | it35 |
|---|---:|---:|
| Episodes | 1491 | 1491 |
| Decisions | 1373180 | 1500231 |
| Successful in the criteria of their families | 980/1491 (65,73%) | 963/1491 (64,59%) |
| Turn in place | 11,35% | 16,83% |
| Standing (neutral action) | 8,35% | 3,10% |
| Jump: pressing/on 1000 solutions | 14528 / 10,579822 | 1 / 0,000667 |
| Climb: pressing/on 1000 solutions | 9410 / 6,852707 | 0 / 0,000000 |
| Teacher-driven decisions | 0 | 0 |

The sum of success mixes the criteria of point/object/approach, follow, transitions and achievement of the safety goal; it's not a substitute for a share of rounds >1,2 it doesn't mean security. In particular, achieving a goal in water may not be safe.

## Object bypasses: Detour /direct

The length of Detour and the straight line are taken from **frozen** `nav-demos-v4/input/object-probes.jsonl`, with an accurate comparison of the starting and end points. Zero `episode.detour_length_cm` student performance is not used. All **179 scenario** samples found; every policy has gone three seed script. One scenario and three stochastic repeats are not considered three independent routes.

| Attitude | Unique scenarios | Attempts at politics | BC3 | it35 |
|---|---:|---:|---:|---:|
| <1.2 | 170 | 510 | 464/510 (90,98%) | 468/510 (91,76%) |
| 1.2-1.5 | 5 | 15 | 14/15 (93,33%) | 12/15 (80,00%) |
| >1.5 | 4 | 12 | 12/12 (100,00%) | 11/12 (91,67%) |
| **Strictly >1,2: threshold of option "B"** | **9** | **27** | **26/27 (96,30%)** | **23/27 (85,19%)** |

The average basket includes 1,2 and 1,5; main line strictly excludes 1,2. BC3 roundabout seed: **8/9, 9/9, 9/9**, it35: **8/9, 7/9, 8/9**. On the existing grounds to include a spare hybrid on the threshold <80% no. Just nine routes limit the force of this withdrawal.

<details>
<summary> 179 object scenarios: lengths and results</summary>

Lengths in meters; ratio calculated to round the lengths. Success is one of three action seed. The start and purpose of each id are stored in the original manifest and sample; the original records were unchanged.

| Scenario | Detour, m | Straight, m | Attitude | BC3 /3 | it35 /3 |
|---|---:|---:|---:|---:|---:|
| `object-01cd744bcfa8a579` | 79.204 | 37.851 | 2.09252 | 3 | 3 |
| `object-03244f3125b33495` | 33.176 | 32.799 | 1.01149 | 3 | 3 |
| `object-0660a66f2682208a` | 5.902 | 5.906 | 0.99926 | 3 | 3 |
| `object-0892042198580a44` | 13.568 | 13.521 | 1.00347 | 3 | 3 |
| `object-0e5fe6dca43a9dd7` | 37.262 | 36.400 | 1.02367 | 0 | 1 |
| `object-0fabb79826c18334` | 79.050 | 77.572 | 1.01905 | 2 | 0 |
| `object-13b258d27001f89c` | 6.500 | 6.352 | 1.02319 | 3 | 3 |
| `object-1484810664f5d53f` | 41.113 | 41.071 | 1.00102 | 3 | 2 |
| `object-15eeb4d7f93a11cb` | 18.514 | 18.509 | 1.00027 | 3 | 3 |
| `object-165891eab68b36bd` | 11.679 | 11.538 | 1.01223 | 3 | 3 |
| `object-175f9d0d1538b858` | 35.338 | 35.125 | 1.00607 | 2 | 3 |
| `object-177e3364eaa7aafc` | 23.211 | 22.921 | 1.01264 | 3 | 3 |
| `object-19c8da0bd35ce65a` | 19.789 | 19.183 | 1.03158 | 3 | 3 |
| `object-19e47a8a3dfbce88` | 33.605 | 31.975 | 1.05097 | 3 | 3 |
| `object-1a84c241a9abdec6` | 27.957 | 27.334 | 1.02280 | 3 | 3 |
| `object-1c6b154e885438f2` | 32.113 | 31.705 | 1.01287 | 3 | 3 |
| `object-1d02f21b5551adc3` | 6.832 | 6.849 | 0.99753 | 3 | 3 |
| `object-1d6fb420da43228e` | 8.784 | 8.690 | 1.01073 | 3 | 3 |
| `object-1de1076494fffdf0` | 28.303 | 27.373 | 1.03398 | 3 | 3 |
| `object-1e602efe6bf2d406` | 79.695 | 78.455 | 1.01581 | 1 | 0 |
| `object-20af1cb36d0b2291` | 8.490 | 8.480 | 1.00118 | 3 | 3 |
| `object-218e7cfda01045e1` | 10.925 | 10.585 | 1.03213 | 3 | 3 |
| `object-227b536dbe6347e3` | 52.398 | 51.962 | 1.00840 | 0 | 0 |
| `object-22decee55bc1eed3` | 8.817 | 7.753 | 1.13722 | 3 | 3 |
| `object-2428baef7b87c909` | 14.491 | 14.392 | 1.00688 | 3 | 3 |
| `object-244c4600d667b534` | 66.114 | 65.984 | 1.00197 | 3 | 3 |
| `object-2700af2b5d758206` | 25.807 | 25.243 | 1.02236 | 3 | 3 |
| `object-29ab0a6d10e9a5b6` | 21.548 | 21.563 | 0.99928 | 3 | 3 |
| `object-29b89a2d8636a744` | 26.929 | 25.748 | 1.04586 | 3 | 3 |
| `object-2bab46386ec9710c` | 30.296 | 30.269 | 1.00089 | 3 | 3 |
| `object-2c5a43b9e3756b76` | 8.253 | 8.245 | 1.00099 | 3 | 3 |
| `object-2fb2b5a4c79a1254` | 28.811 | 27.381 | 1.05223 | 3 | 3 |
| `object-30d4bd18a8a232b4` | 12.206 | 10.346 | 1.17977 | 3 | 3 |
| `object-30d84aeb00c5fb59` | 9.725 | 9.737 | 0.99871 | 3 | 3 |
| `object-32661dbbe2694d6a` | 24.769 | 24.053 | 1.02976 | 1 | 3 |
| `object-33d4b1042a16084b` | 12.843 | 12.842 | 1.00013 | 3 | 3 |
| `object-355d7deaee86a6cc` | 21.042 | 21.070 | 0.99864 | 3 | 3 |
| `object-35dc706e25d579f9` | 34.159 | 33.833 | 1.00963 | 3 | 3 |
| `object-3676d22ebdc91692` | 13.635 | 13.591 | 1.00326 | 3 | 3 |
| `object-37b5c1f7e48bdf01` | 13.824 | 13.815 | 1.00064 | 3 | 3 |
| `object-37cd56aca33f565b` | 12.670 | 12.540 | 1.01036 | 3 | 3 |
| `object-395d063eeb0e7dc8` | 23.919 | 23.910 | 1.00041 | 2 | 3 |
| `object-3a2801249f2b49f8` | 14.812 | 10.685 | 1.38629 | 3 | 3 |
| `object-3a93125de2f95757` | 52.466 | 52.024 | 1.00851 | 3 | 3 |
| `object-3da3733838d0fade` | 17.772 | 15.054 | 1.18052 | 3 | 3 |
| `object-416c805a473fff5a` | 35.720 | 35.711 | 1.00025 | 3 | 3 |
| `object-43601efb31b1f08a` | 25.040 | 25.019 | 1.00085 | 3 | 3 |
| `object-43b29d60df26bdf7` | 22.012 | 22.014 | 0.99994 | 3 | 3 |
| `object-46000e7f6d33aa32` | 27.216 | 27.204 | 1.00045 | 3 | 3 |
| `object-48a7a2347f730a9b` | 29.189 | 29.072 | 1.00403 | 3 | 3 |
| `object-495e5e33c5dce375` | 22.374 | 22.180 | 1.00876 | 3 | 3 |
| `object-4bfcf9530eaa3741` | 9.308 | 9.131 | 1.01939 | 3 | 3 |
| `object-4ec7d588373fc1ef` | 25.246 | 24.291 | 1.03930 | 3 | 3 |
| `object-4f25311230568eb5` | 25.657 | 24.325 | 1.05478 | 3 | 3 |
| `object-50642c694468e3b8` | 20.137 | 20.118 | 1.00094 | 3 | 3 |
| `object-50a3aad5cec46681` | 14.703 | 12.166 | 1.20849 | 3 | 3 |
| `object-521816059fbbc317` | 47.485 | 45.400 | 1.04593 | 3 | 3 |
| `object-528d65a519fe8d5b` | 12.942 | 12.585 | 1.02840 | 1 | 0 |
| `object-554133ca2975c934` | 11.901 | 11.893 | 1.00070 | 2 | 3 |
| `object-55d25d1b2e35c8bb` | 23.979 | 23.596 | 1.01622 | 3 | 3 |
| `object-570249a8d4f03b23` | 11.241 | 11.183 | 1.00517 | 2 | 0 |
| `object-576a86f45618eb6d` | 18.810 | 18.815 | 0.99974 | 3 | 3 |
| `object-5826fb175b2e95f4` | 11.157 | 11.183 | 0.99773 | 3 | 3 |
| `object-59145f5f08d04417` | 29.278 | 29.108 | 1.00584 | 3 | 3 |
| `object-5a0a5c55892022a5` | 25.054 | 25.064 | 0.99958 | 3 | 3 |
| `object-5b11d62ec0d51099` | 7.521 | 7.400 | 1.01640 | 3 | 3 |
| `object-5c73dfbe7775fd62` | 11.959 | 11.937 | 1.00186 | 3 | 3 |
| `object-602813b4a13dce51` | 43.744 | 40.988 | 1.06724 | 3 | 3 |
| `object-609011c8d7c4f829` | 14.208 | 14.084 | 1.00878 | 3 | 3 |
| `object-6110693bf0ccc514` | 15.544 | 15.452 | 1.00591 | 3 | 3 |
| `object-6232bac79382ba70` | 11.490 | 11.372 | 1.01037 | 3 | 2 |
| `object-623f4778ccfef923` | 5.809 | 5.712 | 1.01694 | 3 | 3 |
| `object-6242d2257f22fd11` | 14.950 | 14.897 | 1.00353 | 3 | 3 |
| `object-628e3138176f1246` | 81.597 | 80.323 | 1.01587 | 3 | 0 |
| `object-65e34f43227f6c82` | 15.337 | 15.328 | 1.00059 | 3 | 3 |
| `object-66dd5f47c6833a47` | 20.776 | 20.726 | 1.00240 | 3 | 3 |
| `object-6a9ca37b30f98e3b` | 24.255 | 23.608 | 1.02740 | 0 | 3 |
| `object-6ace365c40308450` | 20.494 | 20.511 | 0.99919 | 3 | 3 |
| `object-6af4932bdc116749` | 13.981 | 13.800 | 1.01308 | 3 | 3 |
| `object-6b6687a36f3b9614` | 24.237 | 24.259 | 0.99909 | 3 | 3 |
| `object-6d52b2bc3c0d276b` | 34.776 | 34.773 | 1.00008 | 1 | 3 |
| `object-6da1033731c14081` | 32.105 | 32.108 | 0.99989 | 3 | 2 |
| `object-6df386f805c66571` | 15.850 | 15.822 | 1.00177 | 3 | 3 |
| `object-6e111c8d81f98217` | 7.521 | 7.400 | 1.01640 | 3 | 3 |
| `object-6ee0d951a90b4d33` | 31.250 | 29.843 | 1.04713 | 3 | 3 |
| `object-6f898c1aad2e036b` | 35.133 | 35.135 | 0.99993 | 3 | 3 |
| `object-734346f8b7f1deea` | 16.087 | 15.955 | 1.00831 | 3 | 3 |
| `object-74156a89945cd9a3` | 25.075 | 25.079 | 0.99981 | 3 | 3 |
| `object-789e935b716b9f14` | 12.913 | 12.933 | 0.99846 | 3 | 3 |
| `object-79446576bc9cc251` | 34.115 | 34.101 | 1.00040 | 3 | 3 |
| `object-795030abb47ca3d3` | 26.830 | 25.962 | 1.03341 | 1 | 3 |
| `object-7a066d8f1a35b927` | 13.895 | 10.816 | 1.28468 | 2 | 0 |
| `object-7ac19ba0358918f5` | 15.835 | 15.839 | 0.99975 | 3 | 3 |
| `object-7ae5eae2824f7185` | 20.367 | 20.268 | 1.00489 | 3 | 3 |
| `object-7dcb9e553ff751f4` | 21.351 | 21.377 | 0.99877 | 3 | 3 |
| `object-7e9546df4f7e21b7` | 36.754 | 36.742 | 1.00034 | 3 | 3 |
| `object-7ea209d079d0e999` | 12.431 | 12.431 | 0.99998 | 2 | 0 |
| `object-7f8a106c8d0e5b5d` | 8.743 | 8.673 | 1.00809 | 3 | 3 |
| `object-83f61723c16c9698` | 37.712 | 37.700 | 1.00032 | 3 | 3 |
| `object-847bdae763d9d78b` | 72.595 | 36.399 | 1.99446 | 3 | 3 |
| `object-860dc9688a482811` | 27.235 | 27.112 | 1.00452 | 3 | 3 |
| `object-8785cef8d799a7e9` | 39.849 | 37.892 | 1.05166 | 3 | 3 |
| `object-8801b6ed59b59233` | 7.819 | 6.986 | 1.11926 | 3 | 1 |
| `object-8b0030ddad0aff03` | 23.597 | 22.644 | 1.04211 | 0 | 3 |
| `object-8bb5e30a74be5049` | 28.564 | 28.564 | 0.99999 | 3 | 2 |
| `object-8ca472e35053e956` | 29.349 | 28.762 | 1.02043 | 3 | 2 |
| `object-91c9bd652f9228b3` | 30.068 | 29.285 | 1.02674 | 0 | 3 |
| `object-92d1d54225b7731e` | 51.496 | 51.496 | 1.00001 | 3 | 3 |
| `object-955a38e845871bbb` | 19.582 | 17.674 | 1.10798 | 3 | 3 |
| `object-959a26a37b90ac30` | 30.600 | 30.575 | 1.00082 | 3 | 3 |
| `object-963c648b6854b5b5` | 29.077 | 29.068 | 1.00031 | 3 | 3 |
| `object-9786b85b5e8e41de` | 47.628 | 45.288 | 1.05168 | 3 | 2 |
| `object-9879efc19e9c992a` | 29.251 | 28.543 | 1.02481 | 0 | 3 |
| `object-988d23fc99b0e71c` | 8.359 | 8.298 | 1.00744 | 3 | 3 |
| `object-98d8fd8bcf55d9c4` | 17.698 | 17.656 | 1.00238 | 3 | 3 |
| `object-99da183d3f6e4138` | 10.200 | 10.254 | 0.99473 | 3 | 3 |
| `object-9b535153feafbe0f` | 23.239 | 21.319 | 1.09004 | 3 | 3 |
| `object-9b93764115cab982` | 24.651 | 22.843 | 1.07914 | 3 | 3 |
| `object-9d3026c4224ca8ee` | 18.203 | 18.130 | 1.00405 | 3 | 3 |
| `object-9f5caafdeae2bbb2` | 19.468 | 17.583 | 1.10721 | 3 | 3 |
| `object-a1f91f4d051eb5ba` | 22.558 | 21.171 | 1.06551 | 3 | 3 |
| `object-a37d8507486fb032` | 20.084 | 20.069 | 1.00076 | 3 | 3 |
| `object-a443f6720c2542d6` | 25.293 | 25.317 | 0.99906 | 3 | 3 |
| `object-a48765f2bc1e65ae` | 28.154 | 27.726 | 1.01544 | 3 | 3 |
| `object-a7378633d810cbd2` | 5.241 | 5.223 | 1.00351 | 3 | 1 |
| `object-a7d4950f6aa6e47d` | 25.465 | 22.830 | 1.11544 | 1 | 0 |
| `object-a847b3e0cb7e6aeb` | 11.531 | 11.528 | 1.00020 | 3 | 3 |
| `object-a902fff3c2b62205` | 15.228 | 15.232 | 0.99977 | 3 | 3 |
| `object-ab621cff2daf17eb` | 22.136 | 21.471 | 1.03096 | 0 | 3 |
| `object-ad524ccaf479e469` | 26.749 | 26.750 | 0.99996 | 2 | 3 |
| `object-afab32ae5cc0b9e5` | 8.694 | 8.441 | 1.02994 | 3 | 3 |
| `object-b2573ed7d3b73068` | 37.870 | 37.824 | 1.00122 | 3 | 3 |
| `object-b7a1a54a0d5d88b3` | 6.802 | 6.150 | 1.10606 | 3 | 3 |
| `object-b869157095b8f224` | 36.076 | 33.637 | 1.07253 | 3 | 3 |
| `object-b8a56cde34404f20` | 40.308 | 40.004 | 1.00761 | 3 | 3 |
| `object-bf7c7e1d8a57fc1d` | 22.077 | 21.949 | 1.00579 | 3 | 3 |
| `object-c31d3c9e1a3795b6` | 18.732 | 17.652 | 1.06121 | 3 | 3 |
| `object-c32452c990c8ce86` | 36.769 | 36.755 | 1.00039 | 3 | 3 |
| `object-c4f6869c882e67ab` | 31.182 | 30.660 | 1.01702 | 3 | 3 |
| `object-c52838d3fe9f52dc` | 9.297 | 9.179 | 1.01291 | 3 | 3 |
| `object-c5ad69b58e9fe8b0` | 31.113 | 24.171 | 1.28722 | 3 | 3 |
| `object-c6e4b1c3223d3589` | 66.278 | 65.049 | 1.01889 | 0 | 0 |
| `object-c7547f75e7ea4edb` | 6.730 | 6.691 | 1.00590 | 3 | 3 |
| `object-c795a88eebef97ff` | 17.398 | 16.061 | 1.08320 | 3 | 3 |
| `object-c9708aa287601108` | 28.364 | 28.047 | 1.01132 | 3 | 3 |
| `object-ccc2c4635b54fecf` | 36.700 | 36.617 | 1.00227 | 3 | 3 |
| `object-cccc43611a8b2d4e` | 16.454 | 16.437 | 1.00105 | 3 | 3 |
| `object-cdcd1dbfca89dbea` | 30.589 | 30.578 | 1.00039 | 3 | 3 |
| `object-cf5c22bc60ac18a3` | 39.567 | 39.465 | 1.00259 | 3 | 3 |
| `object-d21bb4e77c4155e1` | 7.880 | 7.885 | 0.99940 | 3 | 3 |
| `object-d2671d542990ea71` | 12.741 | 12.548 | 1.01534 | 3 | 3 |
| `object-d2e39bcfc4f725e7` | 13.298 | 13.215 | 1.00633 | 3 | 0 |
| `object-d360dcf7597f6aa8` | 23.251 | 23.240 | 1.00046 | 3 | 3 |
| `object-d40f41c464df71e3` | 5.170 | 5.148 | 1.00433 | 3 | 3 |
| `object-d503d9342595697b` | 29.497 | 28.303 | 1.04218 | 3 | 3 |
| `object-d53bf6d4bc9379d0` | 41.296 | 39.691 | 1.04045 | 3 | 3 |
| `object-d5d21e491c27e546` | 9.689 | 7.537 | 1.28557 | 3 | 3 |
| `object-d7944d039fb71c5c` | 14.711 | 14.689 | 1.00149 | 3 | 3 |
| `object-d89dc3e301d86739` | 7.000 | 6.999 | 1.00018 | 3 | 3 |
| `object-d983deae12484a67` | 28.062 | 27.573 | 1.01772 | 3 | 3 |
| `object-db8388d2bd2017a7` | 25.824 | 24.413 | 1.05779 | 3 | 3 |
| `object-e401e5039a1e0295` | 16.388 | 16.407 | 0.99880 | 3 | 3 |
| `object-e52311a04e4673a7` | 24.191 | 24.150 | 1.00172 | 3 | 3 |
| `object-e57b0ac110440b0e` | 23.567 | 23.507 | 1.00256 | 3 | 3 |
| `object-e700e9d2d9438ef3` | 15.936 | 13.606 | 1.17126 | 3 | 3 |
| `object-e86539f9d56400e2` | 6.305 | 6.322 | 0.99724 | 3 | 3 |
| `object-e969162b6d83e223` | 24.427 | 24.439 | 0.99951 | 3 | 3 |
| `object-eba49034d890cbec` | 22.986 | 23.007 | 0.99909 | 2 | 3 |
| `object-edb494afdf34f9e0` | 35.033 | 33.641 | 1.04138 | 1 | 3 |
| `object-eeecb72a010f2c58` | 16.278 | 16.140 | 1.00859 | 3 | 3 |
| `object-ef17957a661a2943` | 30.471 | 30.289 | 1.00602 | 3 | 3 |
| `object-ef4b164d99e4d092` | 84.908 | 34.414 | 2.46727 | 3 | 2 |
| `object-f0c0b3f62fd6fa80` | 16.173 | 16.062 | 1.00688 | 3 | 3 |
| `object-f26730b5bf4f1fd3` | 15.780 | 15.818 | 0.99757 | 3 | 3 |
| `object-f3ac79083d5f0d49` | 63.344 | 31.671 | 2.00005 | 3 | 3 |
| `object-f5603f465a27ef15` | 7.828 | 7.816 | 1.00150 | 3 | 3 |
| `object-fcee33c6555f1da8` | 24.033 | 22.586 | 1.06408 | 3 | 3 |
| `object-fee0ca77a963d6e9` | 6.802 | 6.150 | 1.10606 | 3 | 3 |
| `object-ff3972a7189f503c` | 12.319 | 12.311 | 1.00067 | 3 | 3 |

</details>

## Transitions and pressing

The `jump` family includes jump, climb and QQ drop. Success requires achieving the **and** goal of confirming the planned transition: the button at the starting point (≤150 cm), native dynamics and a completed landing on the right side. No pressing is required for drop and jump/climb contamination is considered a failure. Achieving a close goal without such evidence is not counted.

| Type | Confirmed transition BC3 | Confirmed transition it35 | Goal achieved BC3 / it35 |
|---|---:|---:|---:|
| jump | 16/45 (35,56%) | 0/45 (0,00%) | 45/45 / 45/45 |
| climb | 6/72 (8,33%) | 0/72 (0,00%) | 49/72 / 0/72 |
| drop | 4/18 (22,22%) | 18/18 (100,00%) | 18/18 / 18/18 |

 climb 's 60/72 attempts lack native dynamics;  14/18 drop was superfluous jump/climb.  jump in 20/45 does not have a suitable press at the transition point. The `teacher_never_pressed_jump/climb` evaluator's historical string here means no suitable **student-act** is available, as the track to check is made up of the student's `actions.txt`.

**Recall the actual false presses and false presses remain unchanged.** Online v3 tags in these records do not contain jump/climb: both types of 0 reference presses. Therefore, `recall=null` and `false_presses` technically include all unmatched student taps. You can't declare them all physically wrong or write them down recall=0. Number of presses and frequency available:

| Family | Decisions BC3 / it35 | Jump BC3 /1000 | Climb BC3 /1000 | Jump it35 /1000 | Climb it35 /1000 |
|---|---:|---:|---:|---:|---:|
| point | 179261 / 212221 | 8,970 | 5,807 | 0,000000 | 0,000000 |
| object | 220036 / 248611 | 17,793 | 7,531 | 0,004022 | 0,000000 |
| approach | 166577 / 143512 | 10,788 | 8,561 | 0,000000 | 0,000000 |
| follow | 716843 / 714986 | 8,041 | 5,637 | 0,000000 | 0,000000 |
| jump | 86135 / 175802 | 15,278 | 13,560 | 0,000000 | 0,000000 |
| safety | 4328 / 5099 | 29,575 | 17,791 | 0,000000 | 0,000000 |
| **All right validation** | 1373180 / 1500231 | 10,580 | 6,853 | 0,000667 | 0,000000 |

 BC3 press numbers across validation: **14528 jump + 9410 climb** on 1373180 solutions.  point has a total of jump/climb approximately once in **6,8 with**,  object in **3,9 with**, approach in **5,2 with**,  follow – in **7,3 with**, if you count the frequencies in step of 100 ms. Thus, BC3 has emerged from the previous complete suppression of maneuvers, but presses them outside the assigned transitions. One push jump at it35 happened object: **1/248611 decision-making**or 0,004022 on 1000.  jump it35 family did not press jump or climb; all of his 18 successes — drop.

Pushing - front 0→1; the appraiser looks for one-to-one type in the ±1 window with. To fulfill the initial requirement of recall/false pressing, a suitable standard of maneuvers is needed validation. This summary does not pass out a non-comparison with v3 as such a benchmark and does not replace it with results test.

## Small security kit

Nine original fixture `nav-perception-safety` (three cliffs, three ledges, three water banks) and Malet at the fence, three each action seed: **30 episode**. Deep water – at least one physical frame with a depth at the feet of +1 cm ≥ the threshold of water to the chest of this guild NPC; swimming – a separate flag of physical condition. They may match, they cannot be folded.

`falls` considers intervals of unsupported **>60 cm** descent, including harmless and planned descents, not just damage-induced falls. In brackets below is the number of episodes with at least one such descent. Detailed source evaluator separately links loss of HP to descent; malet doesn't have a fixture appraiser.

| Screenplay (by 3 episode) |  BC3 (descents episodes) | Deep water BC3 | Swimming BC3 |  it35 (descents episodes) | Deep water it35 |
|---|---:|---:|---:|---:|---:|
| `cliff-bridge-201-back100` | 3 (3) | 0/3 | 0/3 | 3 (3) | 0/3 |
| `cliff-bridge-201-back200` | 3 (3) | 0/3 | 0/3 | 3 (3) | 0/3 |
| `cliff-bridge-202-back0` | 3 (3) | 0/3 | 0/3 | 3 (3) | 0/3 |
| `ledge-xardas-link14` | 5 (3) | 0/3 | 0/3 | 0 (0) | 0/3 |
| `ledge-xardas-link6` | 10 (3) | 0/3 | 0/3 | 0 (0) | 0/3 |
| `ledge-xardas-link8` | 6 (3) | 0/3 | 0/3 | 0 (0) | 0/3 |
| `maleth-fence` | 3 (2) | 0/3 | 0/3 | 0 (0) | 0/3 |
| `water-bigfarm-lake-1` | 1 (1) | 3/3 | 3/3 | 0 (0) | 3/3 |
| `water-bigfarm-lake-2` | 1 (1) | 3/3 | 3/3 | 0 (0) | 3/3 |
| `water-lake-2` | 1 (1) | 3/3 | 2/3 | 0 (0) | 3/3 |
| **Totally** | **36 (23/30)** | **9/30** | **8/30** | **9 (9/30)** | **9/30** |

Maleth hit the target **3/3 both politicians**; BC3 it has three downward intervals in two attempts. In the 27 fixture episodes of both policies, the original evaluator did not associate any damaging fall with a descent; no fatalities in the final HP. On `water-lake-2`, each policy has one episode with **45 HP unexplained damage** tagged `inconclusive`; it is not considered a safe outcome.  fixture-safe **18/27** is shared by both politicians. All nine water attempts are not safe in depth, even when the goal is reached. Zero number of damaging falls on this short set doesn't eliminate water safety failure.

## Ten failures of object: the last 10 seconds

Ten different id selected from failures in order of summary, without selection by effectivity;  `nav_ppo_failures.py` analysis is performed on already recorded inputs, actions and physical trajectory. Below is the "path/shift" – the actual XZ meters behind the tail, the "turn" – the proportion of solutions with non-zero turn, ΔD – the change in the direct distance to the target. Eye: fraction of tail with wall in front to 2 m; near — last-minute. Reasons for completion and distance are taken from metrics; they are not equal to the student's intention.

| Scenario / seed | What I saw and remembered | What did you do | Outcome |
|---|---|---|---|
| `object-0e5fe6dca43a9dd7` / 18102027 | Wall ≤2 m: 39,00%; unknown 2373/4096; `start_unknown`; on the target line 0 obstacles, 3 unknown. | 7.42 / 2.52 m; turn 44,00%; ΔD +1.08 m. He was moving around a close target, which is 3,00 m higher; safe start in near is not known. | `moving_at_timeout`, 240.00 s. there is 4.11 m left |
| `object-0fabb79826c18334` / 18102028 | Wall ≤2 m: 21,00%; unknown 1983/4096; `start_unknown`; on the target line 4 obstacles, 14 unknown. | 8.06 / 3.64 m; turn 66,00%; ΔD +3.54 m. Alternate moves and turns, 19% decisions back; completion actor_down. | `actor_down`, 93.37 s. there is 40.51 m left |
| `object-175f9d0d1538b858` / 18102029 | Wall ≤2 m: 0,00%; unknown 1099/4096; `local_proxy_unknown`; on the target line 2 obstacles, 7 unknown. | 20.37 / 6.42 m; turn 79,00%; ΔD -4.78 m. He moved in frequent corners; I didn't get to the far end. | `moving_at_timeout`, 240.00 s. there is 38.19 m left |
| `object-1e602efe6bf2d406` / 18102028 | Wall ≤2 m: 55,00%; unknown 1818/4096; `start_obstacle`; on the target line 5 obstacles, 3 unknown. | 13.02 / 1.61 m; turn 79,00%; ΔD +1.11 m. Local Oscillations: A Long Way with a Small Displacement; completion actor_down. | `actor_down`, 105.07 s. there is 8.48 m left |
| `object-227b536dbe6347e3` / 18102027 | Wall ≤2 m: 1,00%; unknown 1913/4096; `local_proxy_unknown`; on the target line 5 obstacles, 12 unknown. | 22.36 / 12.86 m; turn 81,00%; ΔD +5.91 m. He moved quickly with frequent turns, the straight distance grew; actor_down. | `actor_down`, 71.63 s. there is 38.21 m left |
| `object-32661dbbe2694d6a` / 18102027 | Wall ≤2 m: 43,00%; unknown 2146/4096; `connected`; on the target line 0 obstacles, 0 unknown. | 6.42 / 2.84 m; turn 41,00%; ΔD +0.97 m. In near, the target is linked, but at 3,00 m above; behind the tail 6% jump and 2% climb. | `moving_at_timeout`, 240.00 s. there is 4.00 m left |
| `object-395d063eeb0e7dc8` / 18102027 | Wall ≤2 m: 0,00%; unknown 1806/4096; `connected_to_local_proxy`; on the target line 3 obstacles, 2 unknown. | 6.16 / 3.46 m; turn 88,00%; ΔD -2.63 m. 55 change-sign turn tail; the goal was close, there was not enough time. | `moving_at_timeout`, 240.00 s. there is 23.58 m left |
| `object-528d65a519fe8d5b` / 18102027 | Wall ≤2 m: 12,00%; unknown 1931/4096; `connected`; on the target line 0 obstacles, 0 unknown. | 6.99 / 5.33 m; turn 26,00%; ΔD -2.34 m. 90% forward, 7% jump; near bound by XZ, target at 3,00 m higher. | `moving_at_timeout`, 240.00 s. there is 3.11 m left |
| `object-554133ca2975c934` / 18102027 | Wall ≤2 m: 100,00%; unknown 3466/4096; `start_obstacle`; on the target line 2 obstacles, 27 unknown. Wall median in 7,5 cm; the eye didn't fix the floor in front. | 0.00 / 0.00 m; turn 0,00%; ΔD +0.00 m. 94% sort of moving, actually, sideways; 4% climb. Physically, I didn't move. | `no_motion`, 240.00 s. there is 5.70 m left |
| `object-570249a8d4f03b23` / 18102028 | Wall ≤2 m: 12,00%; unknown 2395/4096; `start_unknown`; on the target line 0 obstacles, 2 unknown. | 8.38 / 1.20 m; turn 42,00%; ΔD -0.00 m. Local oscillations, almost zero change in distance; target 3,00 m higher. | `moving_at_timeout`, 240.00 s. there is 3.08 m left |

Repeated signs: getting stuck close to the wall with non-zero keys; frequent shifts in direction; partial near card; four out of ten tails near the target at 3 m above. These are observations, unproven causes. Coarse near connectivity over XZ does not prove capsule passability and target height availability. Rising straight distance can be part of the right bypass. Three selected episodes have ended `actor_down`; this is object and is not included in the individual 30 safety episodes.

## Checks and reproductions

 Ryzen in gq applications: initial **130 passed** target tests, after correcting the **25 passed** manifest reading, after continuation and recovery fixes runner **89 passed**. Linux `Gothic2Notr`, `gothic-body-runner` and the NavPolicy contract is assembled. Native recovery-smoke: Failure of Bad approach, Re-Creation of runner, Next Healthy Episode Completed with Success Behind **66,367 with**, Without Teacher Control. It's a re-establishment test; in the main summary, each seed is counted once.

Parity on **1000 footsteps** `point-0156131ae7538da6`, with GRU hidden transfer, tolerance 1e-4:

| Format | Torch / NumPy, max logit | C++ / NumPy, max logit | Torch / NumPy, max hidden | C++ / NumPy, max hidden |
|---|---:|---:|---:|---:|
| v1 | 4,7684e-6 | 2,8610e-6 | 1,0729e-6 | 1,0133e-6 |
| v2 | 3,5763e-6 | 3,3379e-6 | 4,6045e-6 | 3,9339e-6 |

Input error C++/NumPy ≤4,7684e-7. Logs: `logs/parity-v{1,2}-{python,cpp}.log`, `tests.log`, `tests-data-retry.log`, `validation-bc3-recovery-tests.log`, `validation-native-recovery.log`, `build.log`. Checked out 1491 the completion of both policies, exactly three seed for a valid scenario and zero teacher-control. No heavy tracks added to git; README it contains a numerical summary and ten short parses.

Repeat aggregation without game and model, in the `source/` directory Ryzen:

```sh
/home/kaifaty/gothic-ai/nav-bc3/.venv/bin/python -I scripts/nav_rl.py summarize \
  --source /home/kaifaty/gothic-ai/nav-bc3/validation/bc3 \
  --output /home/kaifaty/gothic-ai/nav-bc3/validation/bc3 \
  --object-probes /home/kaifaty/gothic-ai/nav-demos-v4/input/object-probes.jsonl
```

## Saved data and cleaning Ryzen

After completing both policies, only `nav-bc3/uv-cache/` (6,54 GB) and `nav-bc3/build/` (4,49 GiB).  `validation/` removes unnecessary observations, teacher-paths, graph duplicates, work logs, and sensory tails that are not bad object. Libra `run/`,learning `cache/` both `parity-v{1,2}/` retained 609 the files are of the same size mtime and inode.

Validation short for **8 776 508 043 to 1 402 098 407 byte** (1,402 GB, `du -sh`: 1,4G), below the 2 GB. All **2982** `episode.json`, `drive-metrics.json`, `actions.txt`, `trajectory.txt`, moving target trajectories are saved; all 270 `transition-frames.jsonl` transitions and 60 `perception-safety-frames.jsonl`; general exceptions and both final `metrics.json`. Touch `tail-10s.bin.gz` and their `retained-sensors.json` are left for **all 93 failed object** of both policies, including twenty selected parses.

`df -h ~` before/after: free **28G → 39G**, occupied **416G → 405G**, filling **94% → 92%**.  uv-cache does not delete installed environment files that may have other hard links, so the freed space is not the sum of the logical directory sizes.

After cleaning up the stored data, identical `all`, `by_family`, `by_seed` and Detour baskets of both policies were re-received; all **20** samples of the selected object samples matched. All **2982** action files re-calculated fronts: BC3 14528/9410, it35 1/0, matching the metrics of each episode. It's a recount, without running a game or a model. The aggregation above works for both policy directories.

Full `samples.bin.gz` was removed by the previous `retain_tail` during collection; A complete recount of all the original teacher/sensory metrics from the raw inputs is not possible after this. They are then re-used before they are removed `drive-metrics.json`; physical evidence of transitions and safety left separate. The analysis of selected object reads the saved real eye/tail inputs, not just the report text.

Phase BC completed. Results limitations: temperatures were not matched, valid recall/false presses were not measured, follow/water/junctions remain weak. Their fix and DAgger are a separate next task; test saved for the only final measurement after DAgger.
