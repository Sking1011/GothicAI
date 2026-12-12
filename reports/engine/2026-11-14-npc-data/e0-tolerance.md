# Eh0 - allowances for reconciliation of classes NPC

## How it works now

`scripts/npc_day_parity.py` compare classes on general samples, where the standard A `ta != -`. The Markdown and JSON table always contains all the states of the `zs` standard; `--activity-states A,B,…` it limits only the summary of classes and its verification. Hero excluded. Old metrics, checks and profiles saved.

For each group, the number of samples, the coincidence of `zs`, the `mob` scheme (the denominator is the occupied marks A), `wp`, the inverse fraction (B of an object among the marks without an object A), the number of occupied marks A/B and their ratio are considered. Coming is the first mark with any `mob != -` in a continuous segment of one line `ta` **standard**.  B-A difference is significant, in game minutes. The segment refers to `zs` of the first occupied mark A. If there is no occupied mark in B, the segment falls into the list of stuck; the test is unique NPCNot the cuts. These segments are not included in the quantiles of lateness.

 `scripts/bench/npc-day-parity.tolerances-activity.json` — **draft**, final numbers are claimed by the lead. It saves four completeness checks from 6c and includes seven new boundaries. The 2026-11-20 lead should be stuck 0; p95 and maximum lateness is limited to one log step, 5 minutes each. Old profiles are applied according to the same rules: strict - for byte control, 6c - for the accepted approximation of Simplified/auto with the same seed. Profile of classes is needed when changing the total flow of random numbers.

## How it's taken

- Date: 2026-11-20 (Moscow). Exactly **day-drive**, no repetitions. Engine from `main` **`ce253e336`**, engine source did not change; build-print `70890b8bd7d2`.
- Screenless lockstep, fresh `NEWWORLD.ZEN`, `auto`, streaming, seed **73107**, `shared`without `probe` and `trace`. The temporary copy of the staff script changes only seed and adds a new version `shared`; `scripts/bench/npc-day-parity.bench`  git hasn't changed.
- On dev-ubuntu `/mnt/shared` unmounted; launcher  `RYZEN_BENCH_ARCHIVE` is prohibited, so Ryzen is used in `scripts/bench.sh` and `gq`, without windows and GPU.
- Preparatory Assembly – **116 with**, application `a397c3f55ab0`; day – **`d4e85125ed8c`**, `batch`, 4 stream / 6 GB. Expectation of build and admission of the game - about 20 minutes, applications have not been canceled.
- Stand: **1026 s (17,1 min)** instead of the expected 12 min; journal-size — **1016,462 with**.  **0**, `end_reason=done`, **289 sample / 304317 lines**, 1053 NPC with a hero. Beginning/End of the World `28800478..115200657` MS, 1440,003 Game Minutes; insertions, deletions and deaths — **0**.
- The result is moved by `gq --archive` with reconciliation: **90013372 byte** in `/mnt/shared/gothic-ai/npc-events-e0/seed-73107/`. The archived copy was transmitted as `/home/kaifaty/gothic-ai/npc-events-e0/seed-73107`. Active folder of the test bench removed `scripts/ryzen.sh clean`.

Single-start command (output folder local, temporary):

```sh
BENCH_HOST=ryzen RYZEN_BENCH_ARCHIVE=/home/kaifaty/gothic-ai/npc-events-e0/seed-73107 \
  RYZEN_LOCK_WAIT=14400 RYZEN_CLEAN_IDLE_HOURS=0 BENCH_PROGRESS=60 \
  scripts/bench.sh "$PWD/.bench-out/npc-events-e0/scenario/npc-day-parity.bench" \
  "$PWD/.bench-out/npc-events-e0/seed-73107"
```

## Three pairs

All checks below are performed by **without `--activity-states`**, for all states. The original Markdown/JSON and two substitutions are saved in `/mnt/shared/gothic-ai/npc-events-e0/evidence/`. Recalculation with corrected thresholds, including the third substitution of +15 minutes, is `/mnt/shared/gothic-ai/npc-events-e0/review-thresholds/`; **play-off — 0**.  CSV source not added to git.

| Pair | Results of occupational profile | Same ones MOB / WP | Time B/A | Late p50 / p95 / max, mine | Stuck NPC |
|---|---|---|---|---|---|
| Controlling yourself | 11/11, exit 0 | 100% / 100% | 1 | 0 / 0 / 0 | 0 |
| Seed 73106 → 73107 | 11/11, exit 0 | 99.993079% / 99.362257% | 1.003425843 | 0 / 0 / 0 | 0 |
| Substitution: object removed | 9/11, exit 1 (`min_activity_same_mob`, `max_activity_stuck`) | 99,422105% / 100% | 0,994221053 | 0 / 0 / 0 | 1 |
| Substitution: arrival of +30 min | 9/11, exit 1 (`min_activity_same_mob`, `max_activity_arrival_max`) | 99,979237% / 100% | 0,999792373 | 0 / 0 / 30 | 0 |
| Substitution: arrival of +15 min | 10/11, output 1 (only `max_activity_arrival_max`) | 99,989619% / 100% | 0,999896187 | 0 / 0 / 15 | 0 |

### Controlling yourself

A — `/mnt/shared/gothic-ai/npc-data-d4h/day-shared/`, B — `/mnt/shared/gothic-ai/npc-data-d42a/day-records/`. Both CSV equal to the bait, including the lines of the hero:

| File | SHA-256 copy-both |
|---|---|
| `npc-day.csv` | `baea25b82e8bbe7d1029699e8000c18413ab95268e48093e1288bf80107cd2cd` |
| `npc-day-events.csv` | `ded0b5c1051a7ce59383b47a8b7b78c10b042b477b11bc2b69baa4c25e1d4ee3` |

 **304028** -checked marks without a hero. Classes: **93925** marks, **28898 / 28898** at object, **905** segments with arrival. All the matches are 100%, the reverse is 0%, the ratio is 1, lateness and stuck — 0. Strict profile passes **16/16**;  6c — **15/15** profile, as before the tool change.

### Noise seed 73106 → 73107

A is the same control, B is a new archive `seed-73107/`. Common **304028** scores, only in one side - **0** missing NPC at end — **0**; both journals are completed before t=1440. Classes: **93925** marks, at the object **28898 / 28997**. The same ZS — **99.775353%**, the reverse share is **0.155320%**: 101 additional occupied B mark among 65027 unoccupied A. Disparate schemes among employed A – **2**, points — **599**. All right **905** first parishes coincide.

 `-` string below is the empty current state of `zs` with `ta` not empty, so it is included in the sample. `—` means no denominator or parishes: such value is not substituted for 100% and does not pass the included numerical check.

| ZS standard | Samples | Same one ZS | Same one MOB | The reverse fraction | Same one WP | MOB A / B | Time B/A | Coming p50 / p95 / max, min | Stuck |
|---|---|---|---|---|---|---|---|---|---|
| `-` | 152 | 60.5263% | 100.0000% | 0.0000% | 98.0263% | 50 / 50 | 1.000000 | 0.000 / 0.000 / 0 | 0 |
| `ZS_ANNOUNCE_HEROLD` | 289 | 100.0000% | — | 0.0000% | 100.0000% | 0 / 0 | — | — / — / — | 0 |
| `ZS_COOK_CAULDRON` | 423 | 100.0000% | 100.0000% | 0.0000% | 100.0000% | 421 / 421 | 1.000000 | 0.000 / 0.000 / 0 | 0 |
| `ZS_COOK_STOVE` | 1619 | 99.9382% | 100.0000% | 0.0000% | 99.6294% | 1566 / 1566 | 1.000000 | 0.000 / 0.000 / 0 | 0 |
| `ZS_DANCE` | 138 | 100.0000% | — | 0.0000% | 99.2754% | 0 / 0 | — | — / — / — | 0 |
| `ZS_GOTOBED` | 242 | 55.7851% | — | 40.0826% | 49.5868% | 0 / 97 | — | — / — / — | 0 |
| `ZS_GUARD_HAMMER` | 289 | 100.0000% | — | 0.0000% | 100.0000% | 0 / 0 | — | — / — / — | 0 |
| `ZS_GUARD_PASSAGE` | 3171 | 100.0000% | — | 0.0000% | 100.0000% | 0 / 0 | — | — / — / — | 0 |
| `ZS_PEE` | 231 | 99.5671% | — | 0.0000% | 100.0000% | 0 / 0 | — | — / — / — | 0 |
| `ZS_PICK_FP` | 2060 | 100.0000% | — | 0.0000% | 95.6311% | 0 / 0 | — | — / — / — | 0 |
| `ZS_PLAY_LUTE` | 289 | 100.0000% | — | 0.0000% | 100.0000% | 0 / 0 | — | — / — / — | 0 |
| `ZS_POTION_ALCHEMY` | 746 | 100.0000% | 100.0000% | 0.0000% | 100.0000% | 743 / 743 | 1.000000 | 0.000 / 0.000 / 0 | 0 |
| `ZS_PRACTICE_SWORD` | 2033 | 100.0000% | — | 0.0000% | 99.9508% | 0 / 0 | — | — / — / — | 0 |
| `ZS_PRAY_INNOS` | 289 | 100.0000% | 100.0000% | 0.0000% | 100.0000% | 288 / 288 | 1.000000 | 0 / 0.000 / 0 | 0 |
| `ZS_PRAY_INNOS_FP` | 579 | 99.8273% | — | 0.0000% | 99.8273% | 0 / 0 | — | — / — / — | 0 |
| `ZS_PREACH_VATRAS` | 182 | 100.0000% | — | 0.0000% | 100.0000% | 0 / 0 | — | — / — / — | 0 |
| `ZS_RAKE_FP` | 1526 | 100.0000% | — | 0.0000% | 100.0000% | 0 / 0 | — | — / — / — | 0 |
| `ZS_READ_BOOKSTAND` | 1849 | 99.8378% | 100.0000% | 0.0000% | 100.0000% | 1838 / 1838 | 1.000000 | 0 / 0.000 / 0 | 0 |
| `ZS_REPAIR_HUT` | 892 | 99.8879% | 100.0000% | 0.0000% | 100.0000% | 886 / 886 | 1.000000 | 0 / 0.000 / 0 | 0 |
| `ZS_SAW` | 1412 | 100.0000% | 99.9285% | 0.0000% | 99.7167% | 1399 / 1398 | 0.999285 | 0 / 0.000 / 0 | 0 |
| `ZS_SIT_BENCH` | 3943 | 99.9746% | 100.0000% | 1.7241% | 99.7971% | 3885 / 3886 | 1.000257 | 0 / 0.000 / 0 | 0 |
| `ZS_SIT_CAMPFIRE` | 4946 | 99.9798% | — | 0.0202% | 99.7574% | 0 / 1 | — | — / — / — | 0 |
| `ZS_SIT_CHAIR` | 2893 | 100.0000% | 100.0000% | 6.0606% | 99.8963% | 2860 / 2862 | 1.000699 | 0 / 0.000 / 0 | 0 |
| `ZS_SIT_THRONE` | 3209 | 100.0000% | 100.0000% | 0.0000% | 99.9377% | 3152 / 3152 | 1.000000 | 0.000 / 0.000 / 0 | 0 |
| `ZS_SLEEP` | 9962 | 99.9699% | 99.9898% | 0.0000% | 99.0564% | 9852 / 9851 | 0.999898 | 0.000 / 0.000 / 0 | 0 |
| `ZS_SMALLTALK` | 14197 | 99.9930% | — | 0.0000% | 99.9366% | 0 / 0 | — | — / — / — | 0 |
| `ZS_SMITH_ANVIL` | 331 | 100.0000% | 100.0000% | — | 100.0000% | 331 / 331 | 1.000000 | 0.000 / 0.000 / 0 | 0 |
| `ZS_SMITH_COOL` | 111 | 99.0991% | 100.0000% | — | 100.0000% | 111 / 111 | 1.000000 | 0.000 / 0.000 / 0 | 0 |
| `ZS_SMITH_FIRE` | 225 | 99.5556% | 100.0000% | 0.0000% | 99.5556% | 218 / 218 | 1.000000 | 0 / 0.000 / 0 | 0 |
| `ZS_SMITH_SHARP` | 557 | 100.0000% | 100.0000% | 0.0000% | 100.0000% | 550 / 550 | 1.000000 | 0.000 / 0.000 / 0 | 0 |
| `ZS_SMOKE_JOINT` | 684 | 100.0000% | — | 0.0000% | 99.8538% | 0 / 0 | — | — / — / — | 0 |
| `ZS_SMOKE_WATERPIPE` | 111 | 100.0000% | 100.0000% | 0.0000% | 100.0000% | 106 / 106 | 1.000000 | 0 / 0.000 / 0 | 0 |
| `ZS_STAND_ARMSCROSSED` | 9076 | 99.9669% | — | 0.0000% | 99.8017% | 0 / 0 | — | — / — / — | 0 |
| `ZS_STAND_DRINKING` | 2611 | 99.8851% | — | 0.0000% | 99.7319% | 0 / 0 | — | — / — / — | 0 |
| `ZS_STAND_EATING` | 2371 | 99.9156% | — | 0.0000% | 99.4517% | 0 / 0 | — | — / — / — | 0 |
| `ZS_STAND_GUARDING` | 15385 | 99.8700% | — | 0.0000% | 98.6935% | 0 / 0 | — | — / — / — | 0 |
| `ZS_STAND_SWEEPING` | 989 | 100.0000% | — | 0.0000% | 99.7978% | 0 / 0 | — | — / — / — | 0 |
| `ZS_STAND_WP` | 1937 | 99.9484% | — | 0.0000% | 100.0000% | 0 / 0 | — | — / — / — | 0 |
| `ZS_STOMP_HERB` | 653 | 100.0000% | 100.0000% | 0.0000% | 100.0000% | 642 / 642 | 1.000000 | 0 / 0.000 / 0 | 0 |
| `ZS_STUDY_WP` | 1156 | 100.0000% | — | 0.0000% | 100.0000% | 0 / 0 | — | — / — / — | 0 |
| `ZS_SWEEP_FP` | 167 | 100.0000% | — | 0.0000% | 100.0000% | 0 / 0 | — | — / — / — | 0 |

### Switching

These are three independent copies of the control log; except `mob`, all columns, titles and events are saved.

- **No object:** `VLK_471_EDDA#0`, `ZS_COOK_CAULDRON`,  `0 08:00-22:00 ZS_COOK_CAULDRON NW_CITY_HABOUR_POOR_AREA_CAULDRON`, segment t=**0.835**. All her `mob` substitute `-`: modified **167** the busy marks, left **28731** instead 28898. The list of stuck persons indicates this NPC, state, string, boundaries and first arrival of A on the t=5. Profile rejects substitution by coincidence of MOB and by `max_activity_stuck` (1 > 0).
- **Late +30 minutes:** `VLK_481_BUERGER#0`, `ZS_COOK_CAULDRON`,  `0 05:05-12:05 ZS_COOK_CAULDRON NW_CITY_PATH_HABOUR_13_C`, segment t=**0.240**. The `mob` tape inside the segment is shifted to **30 minute**, missing backstory filled `-`. First object t=**5 → 35**, modified **6** markings, occupied became **28892**. The table of late parishes indicates this NPC, state and +30. Profile rejects substitution by coincidence of MOB and by `max_activity_arrival_max` (30 > 5).
- **Late +15 minutes:** same `VLK_481_BUERGER#0`, same state line segment t=**0.240**, copy-in-control. Shifting the `mob` tape to **15 minute** changer **3** markings t=**5 → 20**, employed **28895**. The share of the object **99,989619% ≥ 99,985%** pass; substitution **only** by `max_activity_arrival_max` (15 > 5).  NPC, condition and +15 are present in the table of late parishes.

Total p95 in each substitution remains late **0**: one late arrival among 905 below the 5% tail. Therefore, p95 is saved, and a new maximum, regardless of the share of the object, catches a single late arrival. For a missing parish, the maximum does not determine the delay - it is independently caught by a zero tolerance of stuck people. `--activity-states` limits both checks to the same summary; the status table and NPC lists remain complete.

## Measured → Threshold → Stock

Thresholds are designed for a general sample of all conditions. With another `--activity-states`, you need to recheck the stock on the same pair of journals; A new game run is not needed for this. For example, one lost `ZS_SAW` score gives 99,9285% in its state, although the total value is — 99,9931%.

| Verification | Measurement seed | Black Threshold | Reserve |
|---|---|---|---|
| `max_activity_mob_mismatch` (instead `min_activity_same_mob`Uh1user decision 2026-11-20) | 2 discrepancy 28898 | ≤4 mark | the same 4 integer inconsistencies that allowed the proportion of ≥0,99985 on 28898 marks; stockpile 100% noiselessly. Share replaced by number: in a sample of one set of occupations (`--activity-states`, 3796 markings in seven E classes1) the same share does not allow any discrepancy. Share left in the report and code, removed from the profile. Recalculation without new runs: Control and seed pass all 11 applicable profile checks; four checks on the health of the archives of E0 not applicable - counters `activity_events` they're not, and the check on without the counters falls. Three substitutions are still rejected (Branned object - 167 mismatches and stuck, +30 min - 6 and late 30, +15 min - late 15) |
| `min_activity_same_wp` | 0,993622571200 = 93326/93925, 599 discrepancies | ≥0,99 | 0,003622571200  = 0,3622571 shares p.p.;  939 allows for incompatibility, 340 allows more |
| `min_activity_mob_time_ratio` | 1,003425842619 | ≥0,99 | 0,013425842619 relationship; lower edge of symmetric tolerance ±1% of equality |
| `max_activity_mob_time_ratio` | 1,003425842619 | ≤1,01 | 0,006574157381 relationship; ±1%  3 times the measured drift 0,3425843% |
| `max_activity_arrival_p95` | 0 min | ≤5 min | 5 play minutes, one step of the magazine |
| `max_activity_arrival_max` | 0 min | ≤5 min | 5 play minutes, one step of the magazine; captures a single +15/+30 minute |
| `max_activity_stuck` | 0 unique NPC | ≤0 | 0: A stuck NPC always means failure |
| Completeness of 6c | both `done`, t=1440/1440; one-way 0; absentee 0 | `require_done=true`, `require_full_length=true`, `max_only_samples=0`, `max_missing_end=0` | without admission: This is the suitability of the couple to compare |

All numbers and source of stock are repeated in `comment` profile. One seed pair is a calibration for a draft, not an estimate of the entire randomness distribution.

## Verification and limitations

- `python3 scripts/check.py run`: **16 test** existing `scripts/tests/test_npc_day_parity.py`; checked all new metrics, seven boundaries with passage and failure, filter and previous results of both old profiles.
- The full reconciliations are called as `python3 scripts/npc_day_parity.py A B --tolerances scripts/bench/npc-day-parity.tolerances-activity.json --out report.md --json report.json`;  1 code is expected to be replaced, and seed — 0.
- **Resolution – 5 minutes of play.** Short exit from the class between the marks is not visible. Quantiles can be fractional due to the general linear interpolation function of the instrument.
- **A circuit instead of a specific object:** `mob` does not contain the object identifier. The wrong object of the same scheme passes this comparison. `wp` — nearest point, not the armor counter or the exact slot of the class.
- The entrance is sought for any empty `mob`; the wrong metric is checked by another metric. The edge segments of the day can be partial, their time is considered from the first observed mark. Interior TA changes between marks are not visible.
- Total Shares and p95 Can Hide a Single Error; the report keeps all the stuck segments and late parishes with names. Maximum catches any observed delay more than 5 minutes, zero tolerance stuck - any completely missing parish. Loss of a separate mark after the first arrival may remain within the tolerance of the share MOB.
- **No armor counters**: "reservation without an"owner, double seating and watch timer will come from the engine to the **Eh1**. The magazine, the magazine and its format have not changed.

## Plan and log

- 2026-11-20: Eh0 Class and inspection metrics, one calibration seed 73107, draft profile and two independent substitutions. Strict profile and 6c maintained. The next step is to approve the numbers leading before E1.

- 2026-11-20, review note: by decision of the host `max_activity_stuck` reduced from 1 to 0, added `max_activity_arrival_max=5`; control, seed and three substitutions recalculated on previous archives, with no new game runs.
