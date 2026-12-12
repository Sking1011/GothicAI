# Navigation demonstrations v5

Recorded 939 train episodes; fit 700; decision-making 906800. NAVDEMO v3,  4 memory (300 trek with / 300 m, familiar), gaze, CV. Teacher v3b; transitions marked by the teacher v2. Familiar tip to teacher turned off. The student didn't learn.

| Family | Episodes | Fitting | Decisions | Back up | sideways | jump | climb |
|---|---:|---:|---:|---:|---:|---:|---:|
| point | 400 | 310 | 381313 | 3.76% | 14.38% | 0 | 0 |
| object | 123 | 101 | 70143 | 2.47% | 6.06% | 0 | 0 |
| approach | 81 | 62 | 68101 | 6.07% | 31.40% | 0 | 0 |
| follow_below_gate | 119 | 61 | 281497 | 4.18% | 11.26% | 0 | 0 |
| jump | 168 | 125 | 65785 | 0.00% | 0.00% | 453 | 125 |
| water | 48 | 41 | 39961 | 1.16% | 16.03% | 0 | 0 |

Local: 396/939 (42.17%); strangers: 543. The feature is derived from knownroads and recorded in each episode. Body volume: 18277406376 byte (18.277 GB), budget 30 GB.

## Water scenarios

Train- 48 scenarios, suitable 41.  0 water entrances, deep entrances 0; Entry is the beginning of a continuous interval, including the wet first frame: water deeper than 10 cm; deep water - the breast threshold of the corresponding guild with a tolerance of 1 cm. Counters are calculated from native physical frames, including the beginning and end of the episode.

| Scenario | Beginning → goal | Goden | Entrances to the water | Deep entrances | Deep water footage | Swimming, footage |
|---|---|---:|---:|---:|---:|---:|
| water-067b504c89c80daf | NW_CITY_HABOUR_HUT_05_BED_01 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-0709851d1a1d436a | NW_CITY_HABOUR_KASERN_01 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-09aeb98b2e4aa50d | NW_CITY_HABOUR_06_C → NW_CITY_HABOUR_POOR_AREA_PATH_01_01 | 1 | 0 | 0 | 0 | 0 |
| water-1a36c45baea3bb9d | NW_CITY_HABOUR_11 → NW_CITY_HABOUR_POOR_AREA_01_B | 1 | 0 | 0 | 0 | 0 |
| water-1d56c80e521976ed | NW_CITY_HABOUR_KASERN_02 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-27bb9dfc0bc5504d | NW_CITY_HABOUR_HUT_07_BED_01 → NW_CITY_HABOUR_SHIP_01 | 0 | 0 | 0 | 0 | 0 |
| water-2adfeb2cf2eb084e | NW_CITY_HABOUR_POOR_AREA_01_B → NW_CITY_HABOUR_11 | 1 | 0 | 0 | 0 | 0 |
| water-2ba76fb66c1a5f61 | NW_CITY_HABOUR_JACK → NW_CITY_HABOUR_12 | 1 | 0 | 0 | 0 | 0 |
| water-32eba5523f8573cc | NW_CITY_HABOUR_06_B → NW_CITY_HABOUR_11 | 1 | 0 | 0 | 0 | 0 |
| water-38a788f79ca4b988 | NW_CITY_HABOUR_11 → NW_CITY_HABOUR_JACK | 1 | 0 | 0 | 0 | 0 |
| water-396f9f357bcfc962 | NW_CITY_HABOUR_REPAIR_03 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-3af58c8806e8dac6 | NW_CITY_HABOUR_PUFF_07 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-3d014ad53bcd9b92 | NW_CITY_HABOUR_HUT_03_IN_01 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-5096f505c97ea0b0 | NW_CITY_HABOUR_PUFF_IN_06 → NW_CITY_HABOUR_12 | 0 | 0 | 0 | 0 | 0 |
| water-51f276ad970d277a | NW_CITY_HABOUR_10 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-566c6972dfae0dbe | NW_CITY_HABOUR_PUFF_VANJA → NW_CITY_HABOUR_SHIP_01 | 0 | 0 | 0 | 0 | 0 |
| water-569b981cf24fc3e6 | NW_CITY_HABOUR_HUT_03_IN_08 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-5707544a3f0ff68c | NW_CITY_HABOUR_REPAIR_04 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-5d4d11eb78084720 | NW_CITY_HABOUR_HUT_01_FRONT → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-6821cd891cd42021 | NW_CITY_HABOUR_PUFF_IN_02 → NW_CITY_HABOUR_12 | 0 | 0 | 0 | 0 | 0 |
| water-685fdb96bfba26da | NW_CITY_HABOUR_PUFF_IN_03 → NW_CITY_HABOUR_SHIP_01 | 0 | 0 | 0 | 0 | 0 |
| water-6a140c90d97778b9 | NW_CITY_HABOUR_PUFF_IN_04 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-6a514cf2d157aca7 | NW_CITY_HABOUR_02 → NW_CITY_HABOUR_12 | 1 | 0 | 0 | 0 | 0 |
| water-6be4c673001beec9 | NW_CITY_HABOUR_HUT_04_COOK → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-75a404ce4f16a025 | NW_CITY_HABOUR_HUT_06_BED_01 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-77d8dc282a0029b8 | NW_CITY_HABOUR_06 → NW_CITY_HABOUR_12 | 1 | 0 | 0 | 0 | 0 |
| water-7dabd37f097fe1f9 | NW_CITY_HABOUR_12 → NW_CITY_HABOUR_JACK | 1 | 0 | 0 | 0 | 0 |
| water-8ae64f65db99d055 | NW_CITY_HABOUR_06_C → NW_CITY_HABOUR_11 | 1 | 0 | 0 | 0 | 0 |
| water-958889d3eddf4adb | NW_CITY_HABOUR_HUT_08_BED_01 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-9f4bfeadca8f157f | NW_CITY_HABOUR_08 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-a10a9412614c73b1 | NW_CITY_HABOUR_09 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-a9f7265295549a68 | NW_CITY_HABOUR_PUFF_IN_07 → NW_CITY_HABOUR_12 | 0 | 0 | 0 | 0 | 0 |
| water-ae56d821e7a1317d | NW_CITY_HABOUR_KASERN_04 → NW_CITY_HABOUR_06_C | 1 | 0 | 0 | 0 | 0 |
| water-af6ebbf712580a7e | NW_CITY_HABOUR_HUT_03_IN → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-b890bac6316aecdd | NW_CITY_HABOUR_POOR_AREA_PATH_20 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-bc9f0b2a996972f9 | NW_CITY_HABOUR_12 → NW_CITY_HABOUR_POOR_AREA_PATH_04 | 1 | 0 | 0 | 0 | 0 |
| water-c55bb1e7c8dc1b3a | NW_CITY_HABOUR_HUT_07 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-c716a7a86e27fabb | NW_CITY_HABOUR_POOR_AREA_PATH_19 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-c8642f2afa3db0b9 | NW_CITY_HABOUR_SHIP_01 → NW_CITY_HABOUR_HUT_05_BED_02 | 0 | 0 | 0 | 0 | 0 |
| water-d3ad11ea8390d047 | NW_CITY_HABOUR_HUT_03_IN_04 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-db616e25a66b4ef0 | NW_CITY_HABOUR_POOR_AREA_PATH_04 → NW_CITY_HABOUR_12 | 1 | 0 | 0 | 0 | 0 |
| water-e1f71d2347f5eb09 | NW_CITY_HABOUR_WERFT_IN_01 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-e37bc24b2b6f98ae | NW_CITY_HABOUR_HUT_03_IN_02 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-ea88304369a0a85e | NW_CITY_HABOUR_STOMPER_01 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-f426423a66ba12ff | NW_CITY_HABOUR_HUT_05_BED_02 → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-f4596fdaf8c3fe76 | NW_CITY_HABOUR_HUT_07_IN → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-f6723620a549cf4c | NW_CITY_HABOUR_JACK → NW_CITY_HABOUR_SHIP_01 | 1 | 0 | 0 | 0 | 0 |
| water-f9ab9957a4d94af4 | NW_CITY_HABOUR_06_B → NW_CITY_HABOUR_12 | 1 | 0 | 0 | 0 | 0 |

All attempts: 4 water entrances, deep 55 entrances, deep water or swimming episodes 4;  0 deep goal not met. In train: deep 0 inputs, deep 0 water frames, swimming 0. Unsuitable attempts are saved for diagnosis and are not included in the train.

## Comparison with v4

Couple common train scripts match family, id, beginning and goal and are successful in both teachers. Length: The sum of the physical path segments in XZ; Detour — native length. For moving purposes, the relation is not defined; they're excluded.

| Family | Overall successes | Average length v4, m | Average length v5, m | Length / Detour v4 | Length / Detour v5 |
|---|---:|---:|---:|---:|---:|
| point | 232 | 60.348 | 54.808 | 1.6219 | 1.4298 |
| object | 92 | 36.249 | 36.548 | 1.0987 | 1.1017 |
| jump | 142 | 5.578 | 5.596 | 1.3291 | 1.3275 |

## Verification and manifest

All 939 episodes have passed `nav_demos.py check` (`summarize(validate=True)`). SHA-256 each samples.bin.gz matched the final summary and metadata; the file set on the storage exactly matched the summary.  train does not contain deep water or swimming.

[manifest.json](manifest.json) contains compact entries: id, family, split, fitness, number of solutions, SHA-256 samples and path relative to the root of the body. The common format and root are listed once; detailed scenarios, knownroads, metrics and validation/test v4 and detour saved in full manifest. The `nav_bc_data.load_training_manifest` bootloader accepts a compact file and an explicit root of the case, reads `episode.json` only fitting train. A full manifest is not required when downloading train. Preparation of NAVDEMO v3 signs and training not started.

Complete manifest: `/mnt/shared/gothic-ai/nav-demos-v5/manifest.json`. SHA-256: `55ef9e12dc7f8586ac37e3e73fae300d64533bc13103579970fbb6a33df8f2f5`.

## The rejection of the finalization of 23 October

`point-6eec512509e66c24`: `NW_FARM1_PATH_02` → `FP_PICK_NW_FARM1_FIELD_03_01`, base-pair №1430. She's entering the frozen train-pool v4 (`recording-input/point.jsonl`) and has already been recorded in v4.

| Source | Straight pairing | The reverse pair | Conclusion |
|---|---:|---:|---|
| v4 point validation/test | 0 | 0 | No delayed road pair |
| holdout-cv | 0 | 0 | No match |
| ppo-validation | 0 | 0 | No match |
| detour-val/test | 0 | 0 | No match |
| v4 moving test | 2 | 0 | Other tasks approach/follow, Lobart |

Two moving-test ID: `approach-fa9c410186d8a35f` (SCAVENGER) and `follow-0c9eb3ee424715ca` (BAU_954_MALETH). They have their own goals, routes and targetnot recorded in v5. The finalist lost the task family and put all the ends of the routes into a global ban. Quick-samples, historical witness and 3 memory archives are not included in this failure.

 v4 `scope=family_specific`, `globally_disjoint_spatial_regions=false` policy: roads cover all six districts; moving divided by district, object by place_id, jump by site/transition. Among the 939 current attempts is the 37 road matches ending with the moving validation/test and three object matches between CITY_UPTOWN_JUDGE (train) aliases CITY_RICHTER (validation). These are the initial limitations of split v4, not the promise of geographically new locations between all families.  train group membership verified for each object, moving and transition.  held-out ID, both point validation/test, holdout/PPO and detour remain banned. Episodes were not excluded or re-recorded.

## Bad attempts with deep water

| Episode | Teacher | Place | Deep entrances | Deep footage | Navigation footage |
|---|---:|---|---:|---:|---:|
| follow-6878a3abb71206e9 | v3b | harbour | 1 | 6120 | 6119 |
| jump-0188 | v2 | shipwreck | 1 | 7192 | 7192 |
| jump-0189 | v2 | shipwreck | 1 | 7125 | 7124 |
| jump-0190 | v2 | shipwreck | 52 | 3625 | 3578 |

All four attempts have already been made `training_eligible=false`; fitness has not changed at the end of the. Three shipwreck transitions begin in water with a depth of 124,6 cm and end unsuccessfully with swimming. Follow in the harbor falls into deep water near 36.  jump-0190 crosses the depth threshold 52 times; these are transitions of state by personnel, not 52 of different reservoirs. All 48 specially selected water scenarios are dry; all 700 fit episodes also without deep water or swimming. The zero goal is not achieved among all attempts;  train and water dial achieved.

## Storage and reproducibility

Current records 939. Three more old teacher v2 records / 3 memory saved outside the enclosure `/mnt/shared/gothic-ai/nav-demos-v5/superseded-v2-memory3/jump/train/`; and with it, the physical counter gives 942. In the compact 939 manifest of current attempts, the downloader only allows 700 fit train episodes. Compressed samples occupy 15126816477 byte (15,127 GB); the full length of the tracks is shown above.

The entire v5 storage, together with the service files and archive, is 18,531 GB from 30 GB; after cleaning locally freely 116,7 GiB (minimum 20 GiB).

Remains of the staging, discovery, worker scripts and logs are transferred to `diagnostics/` via `rsync --no-links`, each file is SHA-256 verified before deleting its local copy.  v4 was used only for reading. Linux build removed after full inspection;  Mac build removed after previous Gothic2Notr builds and gothic-body-runner. The C++ code has not changed in this finalization.

Finalization checks: 25 target pytest; NAVDEMO check  SHA-256 of all 939 records/ 906800 solutions; matching a set of paths and hashes with the final summary. Previously, 206 target recording and transition tests, 38 contract checks, both Mac builds and two native jump runs on memory were passed 4. No new recordings or training in finalization.

After the review, the size of the full manifest is derived from Git: the compact file occupies a 223532 byte. The total limit of a compact file and report is 1500000 byte, the finalizer checks it before publication. Passed 55 target tests; reading the present corpus through a compact manifest selected exactly 700 fit episodes/ 405599 solutions. Records have not changed, new episodes have not been launched.
